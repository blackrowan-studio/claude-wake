"""
Claude Wake - say "Hey Claude" to open the Claude desktop app and start voice mode, hands-free.

  "Hey Claude" / "Hello Claude" / "Hi Claude"  bring Claude to the front (starting it if needed)
                                               and press its voice mode button
  "Claude, new chat"  (during a voice call)    end the call, open a new chat, start voice mode again
  "Hey switch"                                 switch Claude accounts (only when Claude Account
                                               Switcher is installed, and only if turned on)

Speech is recognized on this PC with Vosk; nothing you say is sent anywhere by Claude Wake.
Free community tool, MIT license. Not made or supported by Anthropic.
https://github.com/blackrowan-studio/claude-wake
"""

import sys

sys.coinit_flags = 0  # COM in multi-threaded mode for pywinauto (must be set before comtypes is imported)

import ctypes
import glob
import os
import queue
import threading
import time
import webbrowser

from common import (DATA_DIR, LOG_FILE, RELEASES_PAGE, SUPPORT_EMAIL, VERSION, app_dir, load_settings, log,
                    save_settings, set_detailed_logging, setup_logging, switcher_hotkey, switcher_installed)

MUTEX_NAME = "ClaudeWake"           # stops a second copy from starting
ERROR_ALREADY_EXISTS = 183
DAY = 24 * 3600


def make_icon_image(paused=False):
    """The tray icon: the Blackrowan-style microphone (assets/claude-wake.png), greyed out when paused."""
    import base64
    import io
    from PIL import Image, ImageEnhance
    from icon_data import ICON_64
    img = Image.open(io.BytesIO(base64.b64decode(ICON_64))).convert("RGBA")
    if paused:
        alpha = img.getchannel("A")
        grey = ImageEnhance.Color(img).enhance(0).convert("RGBA")
        grey = Image.blend(grey, Image.new("RGBA", grey.size, (150, 150, 150, 255)), 0.45)
        grey.putalpha(alpha)
        img = grey
    return img


def set_window_icon(root):
    """Give every Tk window the app icon instead of the default feather."""
    try:
        import tkinter as tk
        from icon_data import ICON_256
        root._app_icon = tk.PhotoImage(data=ICON_256)   # keep a reference or Tk drops it
        root.iconphoto(True, root._app_icon)
    except Exception:
        pass


class App:
    def __init__(self):
        self.settings = load_settings()
        self.stopping = threading.Event()
        self.ui_queue = queue.Queue()
        self.actions = queue.Queue()
        self.switcher_present = switcher_installed()
        self.update = None
        self.icon = None
        self.root = None
        self.settings_win = None
        self.update_win = None
        self.mutex = None
        from listener import ClaudeVoiceMonitor, Listener
        self.voice_monitor = ClaudeVoiceMonitor()
        self.listener = Listener(self)

    # ------------------------------------------------------------ threads/UI ---
    def ui(self, func, *args):
        """Run func on the Tk (main) thread."""
        self.ui_queue.put((func, args))

    def _pump(self):
        try:
            while True:
                func, args = self.ui_queue.get_nowait()
                try:
                    func(*args)
                except Exception as e:
                    log.info(f"Window error: {e}")
        except queue.Empty:
            pass
        try:
            self.root.after(100, self._pump)   # keeps running until root.destroy (queued by exit) ends the loop
        except Exception:
            pass

    def notify(self, message):
        log.info(message)
        try:
            if self.icon:
                self.icon.notify(message, "Claude Wake")
        except Exception:
            pass

    def refresh_tray(self):
        if self.icon:
            try:
                self.icon.icon = make_icon_image(self.settings.get("paused"))
                self.icon.update_menu()
            except Exception:
                pass

    def save(self):
        save_settings(self.settings)

    # ----------------------------------------------------------------- actions ---
    def run_action(self, name):
        self.actions.put(name)

    def _action_thread(self, ready):
        # All Claude window automation happens here, one action at a time.
        import comtypes
        try:
            comtypes.CoInitializeEx(comtypes.COINIT_MULTITHREADED)
        except OSError:
            pass
        import claude_control as cc
        ready.set()
        while not self.stopping.is_set():
            try:
                name = self.actions.get(timeout=0.5)
            except queue.Empty:
                continue
            mode = self.settings.get("mode", "voice")
            try:
                if name == "wake":
                    cc.wake(mode)
                elif name == "new_chat":
                    cc.new_chat(mode)
                elif name == "switch":
                    hk = switcher_hotkey()
                    keys = cc.parse_hotkey(hk) or cc.parse_hotkey("Ctrl+Alt+F8")
                    cc.press_keys(keys)
                    log.info(f"Pressed the switcher's shortcut ({hk}).")
                elif name == "calibrate":
                    result = cc.save_calibration()
                    self.ui(self._calibrate_done, result)
            except Exception as e:
                log.info(f"{name} failed: {e}")
                if name == "calibrate":
                    self.ui(self._calibrate_done, None)

    def play_wake_sound(self):
        import winsound
        sound = self.settings.get("sound", "beep")
        try:
            if sound == "off":
                return
            if sound != "beep" and os.path.isfile(sound):
                winsound.PlaySound(sound, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
            else:
                winsound.Beep(880, 120)
        except Exception as e:
            log.info(f"Wake sound failed: {e}")

    # -------------------------------------------------------------------- tray ---
    def status_text(self):
        if self.settings.get("paused"):
            return "paused"
        return {"listening": "listening", "downloading": "downloading speech model",
                "error": "not listening (see log)"}.get(self.listener.status, "starting")

    def toggle_pause(self):
        self.settings["paused"] = not self.settings.get("paused")
        self.save()
        self.listener.wakeup.set()
        log.info("Listening paused." if self.settings["paused"] else "Listening resumed.")
        self.refresh_tray()

    def toggle_switch(self):
        self.settings["switch_enabled"] = not self.settings.get("switch_enabled")
        self.save()
        log.info(f'"Hey switch" turned {"on" if self.settings["switch_enabled"] else "off"}.')
        self.refresh_tray()

    def build_menu(self):
        import pystray
        item, Menu = pystray.MenuItem, pystray.Menu
        return Menu(
            item(lambda i: f"Claude Wake {VERSION} - {self.status_text()}", None, enabled=False),
            item(lambda i: f"Update to {self.update['version']}..." if self.update else "Update",
                 lambda: self.ui(self.show_update_dialog, self.update),
                 visible=lambda i: self.update is not None),
            Menu.SEPARATOR,
            item("Pause listening", self.toggle_pause, checked=lambda i: bool(self.settings.get("paused"))),
            item('"Hey switch" voice command', self.toggle_switch,
                 checked=lambda i: bool(self.settings.get("switch_enabled")),
                 visible=lambda i: self.switcher_present),
            item("Settings...", lambda: self.ui(self.open_settings), default=True),
            Menu.SEPARATOR,
            item("Test: press Claude's voice button now", lambda: self.run_action("wake")),
            item("Calibrate voice button...", lambda: self.ui(self.open_calibrate)),
            Menu.SEPARATOR,
            item("Check for updates", lambda: self.check_updates(manual=True)),
            item("What's new", self.open_whats_new),
            item("View log", lambda: os.startfile(LOG_FILE) if os.path.exists(LOG_FILE) else None),
            item("Report a problem...", lambda: self.ui(self.open_report)),
            item("Exit", self.exit),
        )

    def open_whats_new(self):
        notes = os.path.join(app_dir(), "CHANGELOG.txt")
        if os.path.exists(notes):
            os.startfile(notes)
        else:
            webbrowser.open(RELEASES_PAGE)

    def exit(self):
        log.info("Exiting.")
        self.stopping.set()
        self.listener.wakeup.set()
        self.voice_monitor.stopping.set()
        if self.icon:
            self.icon.stop()
        self.ui(self.root.destroy)

    # ---------------------------------------------------------------- settings ---
    def open_settings(self):
        import tkinter as tk
        from tkinter import filedialog, ttk
        if self.settings_win is not None and self.settings_win.winfo_exists():
            self.settings_win.lift()
            self.settings_win.focus_force()
            return
        self.switcher_present = switcher_installed()
        s = self.settings
        w = tk.Toplevel(self.root)
        self.settings_win = w
        w.title("Claude Wake - Settings")
        w.resizable(False, False)
        w.attributes("-topmost", True)
        pad = {"padx": 12, "pady": 4}
        frm = ttk.Frame(w, padding=12)
        frm.grid(sticky="nsew")
        row = 0

        def section(text):
            nonlocal row
            ttk.Label(frm, text=text, font=("Segoe UI", 10, "bold")).grid(row=row, column=0, columnspan=3, sticky="w", pady=(10, 2))
            row += 1

        section("Wake phrases")
        v_hey, v_hello, v_hi = (tk.BooleanVar(value=bool(s[k])) for k in ("wake_hey", "wake_hello", "wake_hi"))
        for var, label in ((v_hey, '"Hey Claude"'), (v_hello, '"Hello Claude"'), (v_hi, '"Hi Claude"')):
            ttk.Checkbutton(frm, text=label, variable=var).grid(row=row, column=0, columnspan=3, sticky="w", **pad)
            row += 1
        v_new = tk.BooleanVar(value=bool(s["new_chat"]))
        ttk.Checkbutton(frm, text='"Claude, new chat" during a voice call', variable=v_new).grid(row=row, column=0, columnspan=3, sticky="w", **pad)
        row += 1
        v_switch = tk.BooleanVar(value=bool(s["switch_enabled"]))
        if self.switcher_present:
            ttk.Checkbutton(frm, text='"Hey switch" switches Claude accounts', variable=v_switch).grid(row=row, column=0, columnspan=3, sticky="w", **pad)
        else:
            ttk.Label(frm, text='"Hey switch" needs Claude Account Switcher (not installed).', foreground="#666").grid(row=row, column=0, columnspan=3, sticky="w", **pad)
        row += 1

        section("When woken, press")
        v_mode = tk.StringVar(value=s.get("mode", "voice"))
        ttk.Radiobutton(frm, text="Voice mode (talk with Claude)", value="voice", variable=v_mode).grid(row=row, column=0, columnspan=3, sticky="w", **pad)
        row += 1
        ttk.Radiobutton(frm, text="Dictation (speech to text in the message box)", value="dictation", variable=v_mode).grid(row=row, column=0, columnspan=3, sticky="w", **pad)
        row += 1

        section("Microphone")
        mics = ["Windows default"]
        try:
            import sounddevice as sd
            default_api = sd.default.hostapi
            for d in sd.query_devices():
                if d.get("max_input_channels", 0) > 0 and d.get("hostapi") == default_api and d["name"] not in mics:
                    mics.append(d["name"])
        except Exception as e:
            log.info(f"Couldn't list microphones: {e}")
        v_mic = tk.StringVar(value=s.get("microphone") or "Windows default")
        ttk.Combobox(frm, textvariable=v_mic, values=mics, state="readonly", width=44).grid(row=row, column=0, columnspan=3, sticky="w", **pad)
        row += 1

        section("Sensitivity")
        v_sens = tk.IntVar(value=int(s.get("sensitivity", 6)))
        sens = ttk.Frame(frm)           # its own row frame, so it lines up with the other sections
        sens.grid(row=row, column=0, columnspan=3, sticky="w", padx=(12, 0))
        ttk.Label(sens, text="Stricter").pack(side="left", padx=(0, 6), anchor="s", pady=(0, 4))
        tk.Scale(sens, from_=1, to=10, orient="horizontal", variable=v_sens, length=240,
                 showvalue=True).pack(side="left")
        ttk.Label(sens, text="Looser").pack(side="left", padx=(6, 0), anchor="s", pady=(0, 4))
        row += 1
        ttk.Label(frm, text="Starts by itself when nobody said it? Move left. Often misses you? Move right.",
                  foreground="#666", wraplength=380).grid(row=row, column=0, columnspan=3, sticky="w", **pad)
        row += 1

        section("Wake sound")
        media = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "Media")
        sounds = {"Short beep (default)": "beep", "No sound": "off"}
        for f in sorted(glob.glob(os.path.join(media, "*.wav"))):
            sounds[os.path.splitext(os.path.basename(f))[0]] = f
        cur = s.get("sound", "beep")
        if cur not in sounds.values() and os.path.isfile(cur):
            sounds[f"My file: {os.path.basename(cur)}"] = cur
        label_for = {v: k for k, v in sounds.items()}
        v_sound = tk.StringVar(value=label_for.get(cur, "Short beep (default)"))
        box = ttk.Combobox(frm, textvariable=v_sound, values=list(sounds), state="readonly", width=30)
        box.grid(row=row, column=0, sticky="w", **pad)

        def browse():
            path = filedialog.askopenfilename(parent=w, title="Choose a sound", filetypes=[("WAV sound", "*.wav")])
            if path:
                label = f"My file: {os.path.basename(path)}"
                sounds[label] = path
                box["values"] = list(sounds)
                v_sound.set(label)

        def preview():
            old = self.settings.get("sound")
            self.settings["sound"] = sounds.get(v_sound.get(), "beep")
            self.play_wake_sound()
            self.settings["sound"] = old

        ttk.Button(frm, text="Browse...", command=browse).grid(row=row, column=1, sticky="w")
        ttk.Button(frm, text="Play", command=preview).grid(row=row, column=2, sticky="w")
        row += 1

        section("Other")
        v_upd = tk.BooleanVar(value=bool(s.get("update_checks", True)))
        ttk.Checkbutton(frm, text="Check for updates automatically (once a day)", variable=v_upd).grid(row=row, column=0, columnspan=3, sticky="w", **pad)
        row += 1
        v_detail = tk.BooleanVar(value=bool(s.get("detailed_logging") or s.get("log_heard")))
        ttk.Checkbutton(frm, text="Detailed logging (for bug reports)", variable=v_detail).grid(row=row, column=0, columnspan=3, sticky="w", **pad)
        row += 1
        ttk.Label(frm, text=("Writes extra detail to the log, including everything Claude Wake hears, so a problem "
                             "can be tracked down. Turn it on, make the problem happen again, then use Report a "
                             "problem in the tray menu. Turn it off afterwards."),
                  foreground="#666", wraplength=380).grid(row=row, column=0, columnspan=3, sticky="w", **pad)
        row += 1

        def save_and_close():
            s.update({
                "wake_hey": v_hey.get(), "wake_hello": v_hello.get(), "wake_hi": v_hi.get(),
                "new_chat": v_new.get(), "switch_enabled": v_switch.get(), "mode": v_mode.get(),
                "microphone": "" if v_mic.get() == "Windows default" else v_mic.get(),
                "sensitivity": int(v_sens.get()), "sound": sounds.get(v_sound.get(), "beep"),
                "update_checks": v_upd.get(), "detailed_logging": v_detail.get(), "log_heard": False,
            })
            set_detailed_logging(s["detailed_logging"])
            self.save()
            log.info("Settings saved.")
            self.listener.restart.set()     # reopen the microphone with the new settings
            self.refresh_tray()
            w.destroy()

        btns = ttk.Frame(frm)
        btns.grid(row=row, column=0, columnspan=3, sticky="e", pady=(14, 0))
        ttk.Button(btns, text="Save", command=save_and_close).pack(side="left", padx=4)
        ttk.Button(btns, text="Cancel", command=w.destroy).pack(side="left", padx=4)
        w.focus_force()

    # ---------------------------------------------------------- report a problem ---
    def open_report(self):
        import tkinter as tk
        from tkinter import messagebox, ttk
        import bugreport
        if getattr(self, "report_win", None) is not None and self.report_win.winfo_exists():
            self.report_win.lift()
            return
        detailed = bool(self.settings.get("detailed_logging"))
        w = tk.Toplevel(self.root)
        self.report_win = w
        w.title("Claude Wake - Report a problem")
        w.resizable(False, False)
        w.attributes("-topmost", True)
        frm = ttk.Frame(w, padding=14)
        frm.pack()
        tip = ("Detailed logging is on, so the report has the most information." if detailed else
               "Tip: for the most useful report, click \"Turn on detailed logging\", make the problem happen "
               "again, then come back here.")
        ttk.Label(frm, wraplength=440, justify="left", text=(
            "This makes one text file on your Desktop with Claude Wake's version, settings, microphones and "
            "recent log, so the problem can be found and fixed.\n\n"
            "It never includes recordings of your voice. Your Windows user name, PC name and email addresses are "
            "blanked out, and web addresses are cut to the site name. You can open the file and read it before sending.\n\n"
            f"Email it: opens a new email to {SUPPORT_EMAIL} with the report ready to attach.\n"
            "Open on GitHub: report it publicly so others can see the fix.\n\n" + tip)).pack(anchor="w")

        def run(how):
            try:
                path = bugreport.make_report(self.settings, f"{self.status_text()}")
                if how == "email":
                    if bugreport.email_report(path):
                        self.notify("Your email is ready with the report attached. Add what happened, then send it.")
                    else:
                        self.notify("Your email is ready. Drag the selected report file into it, add what happened, "
                                    "then send it.")
                elif how == "github":
                    bugreport.github_report(path)
                    self.notify("Drag the selected report file into the GitHub issue form.")
                else:
                    bugreport.show_in_folder(path)
                    self.notify(f"Saved on your Desktop: {os.path.basename(path)}")
            except Exception as e:
                log.info(f"Bug report failed: {e}")
                messagebox.showerror("Claude Wake", f"Couldn't create the bug report: {e}", parent=w)
            w.destroy()

        def turn_on():
            self.settings["detailed_logging"] = True
            self.save()
            set_detailed_logging(True)
            log.info("Detailed logging turned on (from Report a problem).")
            w.destroy()
            self.notify("Detailed logging is on. Make the problem happen again, then choose Report a problem.")

        if not detailed:
            ttk.Button(frm, text="Turn on detailed logging", command=turn_on).pack(anchor="w", pady=(10, 0))
        btns = ttk.Frame(frm)
        btns.pack(fill="x", pady=(14, 0))
        ttk.Button(btns, text="Email it", command=lambda: run("email")).pack(side="left", padx=(0, 6))
        ttk.Button(btns, text="Open on GitHub", command=lambda: run("github")).pack(side="left", padx=6)
        ttk.Button(btns, text="Just save the file", command=lambda: run("save")).pack(side="left", padx=6)
        ttk.Button(btns, text="Cancel", command=w.destroy).pack(side="right")
        w.focus_force()

    # --------------------------------------------------------------- calibrate ---
    def open_calibrate(self):
        import tkinter as tk
        from tkinter import ttk
        w = tk.Toplevel(self.root)
        self.cal_win = w
        w.title("Claude Wake - Calibrate voice button")
        w.resizable(False, False)
        w.attributes("-topmost", True)
        frm = ttk.Frame(w, padding=14)
        frm.pack()
        ttk.Label(frm, wraplength=380, justify="left", text=(
            "Only needed if \"Hey Claude\" opens Claude but doesn't start voice mode.\n\n"
            "1. Open Claude and a chat, so the voice mode button is showing.\n"
            "2. Click Start below, then within 5 seconds rest the mouse pointer on Claude's voice mode button "
            "and keep it still.\n\n"
            "The spot is saved relative to the window's bottom-right corner, so resizing Claude is fine. "
            "Do it again if Claude's layout changes.")).pack(anchor="w")
        self.cal_label = ttk.Label(frm, text="", font=("Segoe UI", 11, "bold"))
        self.cal_label.pack(pady=8)
        start = ttk.Button(frm, text="Start")
        start.pack()

        def tick(n):
            if not w.winfo_exists():
                return
            if n > 0:
                self.cal_label.config(text=f"Point at the voice button... {n}")
                w.after(1000, tick, n - 1)
            else:
                self.cal_label.config(text="Saving...")
                self.run_action("calibrate")

        start.config(command=lambda: (start.config(state="disabled"), tick(5)))

    def _calibrate_done(self, result):
        if not getattr(self, "cal_win", None) or not self.cal_win.winfo_exists():
            return
        if result is None:
            text = "Claude's window wasn't found. Open Claude and try again."
        elif result == "outside":
            text = "The pointer wasn't over Claude's window. Try again."
        else:
            text = "Saved. \"Hey Claude\" will click that spot when it can't find the button by name."
        self.cal_label.config(text=text, wraplength=380)

    # ----------------------------------------------------------------- updates ---
    def check_updates(self, manual=False):
        def work():
            import updater
            self.settings["last_update_check"] = time.time()
            self.save()
            try:
                cand = updater.check()
            except Exception as e:
                log.info(f"Update check failed: {e}")
                if manual:
                    self.notify("Couldn't reach GitHub to check for updates. Try again later.")
                return
            self.update = cand
            self.refresh_tray()
            if not cand:
                if manual:
                    self.notify(f"You have the latest version ({VERSION}).")
                return
            if not manual:
                if self.settings.get("skipped_version") == cand["version"]:
                    return
                if time.time() < float(self.settings.get("postponed_until") or 0):
                    return
            self.ui(self.show_update_dialog, cand)
        threading.Thread(target=work, name="update-check", daemon=True).start()

    def _update_scheduler(self):
        self.stopping.wait(60)          # first look a minute after start
        while not self.stopping.is_set():
            if self.settings.get("update_checks", True) and \
                    time.time() - float(self.settings.get("last_update_check") or 0) >= DAY:
                self.check_updates(manual=False)
            self.stopping.wait(3600)

    def show_update_dialog(self, cand):
        import tkinter as tk
        from tkinter import messagebox, ttk
        if not cand:
            return
        if self.update_win is not None and self.update_win.winfo_exists():
            self.update_win.lift()
            return
        w = tk.Toplevel(self.root)
        self.update_win = w
        w.title("Claude Wake update")
        w.resizable(False, False)
        w.attributes("-topmost", True)
        frm = ttk.Frame(w, padding=14)
        frm.pack()
        ttk.Label(frm, wraplength=400, justify="left", text=(
            f"Claude Wake {cand['version']} is available. You have {VERSION}.\n\n"
            "Updating downloads it from GitHub, checks it against GitHub's checksum, installs it and "
            "restarts Claude Wake. Your settings are kept.")).pack(anchor="w")

        def update_now():
            w.destroy()
            self.notify(f"Downloading Claude Wake {cand['version']}...")

            def work():
                import updater
                try:
                    path = updater.download_verified(cand)
                except Exception as e:
                    log.info(f"Update failed: {e}")
                    self.ui(messagebox.showerror, "Claude Wake update", f"{e}\n\nYou can also download it from {RELEASES_PAGE}")
                    return
                self.ui(self._install_and_exit, path)
            threading.Thread(target=work, name="update-download", daemon=True).start()

        ttk.Button(frm, text="Update now", command=update_now).pack(fill="x", pady=(12, 6))
        row = ttk.Frame(frm)
        row.pack(fill="x", pady=4)
        ttk.Label(row, text="Postpone for").pack(side="left")
        days = tk.StringVar(value="7 days")
        ttk.Combobox(row, textvariable=days, state="readonly", width=9,
                     values=["1 day"] + [f"{d} days" for d in range(2, 31)]).pack(side="left", padx=6)

        def postpone():
            n = int(days.get().split()[0])
            self.settings["postponed_until"] = time.time() + n * DAY
            self.save()
            log.info(f"Update {cand['version']} postponed {n} days.")
            w.destroy()
        ttk.Button(row, text="Postpone", command=postpone).pack(side="left", fill="x", expand=True)

        def skip():
            self.settings["skipped_version"] = cand["version"]
            self.save()
            log.info(f"Update {cand['version']} skipped.")
            w.destroy()
        ttk.Button(frm, text=f"Skip {cand['version']} (ask again when a newer version comes out)", command=skip).pack(fill="x", pady=(6, 0))

    def _install_and_exit(self, path):
        import updater
        if self.mutex:
            ctypes.windll.kernel32.CloseHandle(self.mutex)   # let setup see that Claude Wake has closed
            self.mutex = None
        updater.run_installer(path)
        self.exit()

    # --------------------------------------------------------------------- run ---
    def run(self):
        import tkinter as tk
        import pystray
        self.root = tk.Tk()
        set_window_icon(self.root)
        self.root.withdraw()
        ready = threading.Event()
        threading.Thread(target=self._action_thread, args=(ready,), name="actions", daemon=True).start()
        ready.wait(30)
        self.voice_monitor.start()
        self.listener.start()
        self.icon = pystray.Icon("ClaudeWake", make_icon_image(self.settings.get("paused")),
                                 "Claude Wake", menu=self.build_menu())
        self.icon.run_detached()
        threading.Thread(target=self._update_scheduler, name="update-scheduler", daemon=True).start()
        log.info(f"Claude Wake {VERSION} started.")
        if self.settings.get("detailed_logging"):
            import platform
            log.info(f"  [detail] Windows {platform.platform()}; settings: "
                     f"{ {k: v for k, v in self.settings.items() if k not in ('last_update_check',)} }")
        self.root.after(100, self._pump)
        self.root.mainloop()
        self.stopping.set()


def self_test():
    """Used by the build: check that everything the app needs made it into the package."""
    report = os.path.join(os.environ.get("TEMP", "."), "claude-wake-selftest.txt")
    lines, ok = [], True
    for mod in ("vosk", "sounddevice", "pywinauto", "pystray", "PIL", "pycaw.pycaw", "comtypes",
                "tkinter", "winsound", "claude_control", "listener", "updater", "icon_data", "bugreport"):
        try:
            __import__(mod)
            lines.append(f"ok    {mod}")
        except Exception as e:
            ok = False
            lines.append(f"FAIL  {mod}: {e!r}")
    try:
        make_icon_image()
        make_icon_image(paused=True)
        lines.append("ok    tray icon")
    except Exception as e:
        ok = False
        lines.append(f"FAIL  tray icon: {e!r}")
    with open(report, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return 0 if ok else 1


def main():
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)   # crisp windows; physical pixels for calibration
    except Exception:
        pass
    setup_logging()
    mutex = ctypes.windll.kernel32.CreateMutexW(None, False, MUTEX_NAME)
    if ctypes.windll.kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
        ctypes.windll.user32.MessageBoxW(None, "Claude Wake is already running - look for its icon by the clock.",
                                         "Claude Wake", 0x40)
        return
    os.makedirs(DATA_DIR, exist_ok=True)
    app = App()
    app.mutex = mutex
    try:
        app.run()
    except Exception as e:
        log.exception(f"Claude Wake stopped: {e}")
        raise


if __name__ == "__main__":
    main()
