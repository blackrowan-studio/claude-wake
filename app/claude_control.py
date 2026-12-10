"""Finding the Claude desktop window and pressing its buttons (Windows UI Automation via pywinauto).

Everything here runs on Claude Wake's single "action" thread, which initializes COM for it.
"""

import ctypes
import ctypes.wintypes as wt
import json
import os
import subprocess
import time

from common import CALIBRATION_FILE, log

user32 = ctypes.windll.user32
SW_RESTORE = 9
KEYEVENTF_KEYUP = 0x2
CREATE_NO_WINDOW = 0x08000000

WINDOW_TITLE_RE = r"^Claude$"   # title of the Claude desktop main window

# Button names to look for (the start of the button's name, lowercase), best first.
BUTTON_NAMES = {
    "voice": ["use voice mode", "voice mode", "start voice", "voice"],
    "dictation": ["dictat", "microphone", "speech to text", "record"],
    # Ends the running voice call (best first; plain "stop" last).
    "stop": ["end the voice", "end voice", "stop voice", "end call", "hang up", "stop"],
    "new_chat": ["new chat"],
}
# Button names that mean a voice call is already running - never pressed by accident.
IN_CALL_WORDS = ("end the voice", "end voice", "stop voice", "end call", "hang up")
# Buttons whose names come from chat text or session titles (message actions, sidebar entries).
# Their names can contain any words, so they are never pressed.
CHAT_CONTENT_PREFIXES = ("read aloud", "show message actions", "copy", "edit", "retry",
                         "more options", "rename", "delete", "share")
MAX_CONTROL_NAME = 40     # app controls have short names; message/session buttons are long
NEW_CHAT_HOTKEY = (0x11, 0x4E)  # Ctrl+N - only used if no "New chat" button is found

_store_app_id = None


# ------------------------------------------------------------------ keyboard ---
VK_NAMES = {"ctrl": 0x11, "control": 0x11, "alt": 0x12, "shift": 0x10, "win": 0x5B}


def parse_hotkey(text):
    """'Ctrl+Alt+F8' -> [VK codes], modifiers first. Returns None if it can't be read."""
    keys, main = [], None
    for part in [p.strip().lower() for p in text.split("+") if p.strip()]:
        if part in VK_NAMES:
            keys.append(VK_NAMES[part])
        elif part.startswith("f") and part[1:].isdigit() and 1 <= int(part[1:]) <= 24:
            main = 0x70 + int(part[1:]) - 1
        elif len(part) == 1 and part.isalnum():
            main = ord(part.upper())
        else:
            return None
    if main is None or not keys:
        return None
    return keys + [main]


def press_keys(keys):
    for k in keys:
        user32.keybd_event(k, 0, 0, 0)
    for k in reversed(keys):
        user32.keybd_event(k, 0, KEYEVENTF_KEYUP, 0)


# -------------------------------------------------------------- Claude window ---
def find_claude_window():
    from pywinauto import Desktop
    wins = Desktop(backend="uia").windows(title_re=WINDOW_TITLE_RE, visible_only=False)
    return wins[0] if wins else None


def _store_app_aumid():
    """App ID of the Microsoft Store / MSIX install of Claude, from the Start menu's app list."""
    global _store_app_id
    if _store_app_id is None:
        _store_app_id = ""
        try:
            out = subprocess.run(
                ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                 "(Get-StartApps | Where-Object { $_.Name -eq 'Claude' } | Select-Object -First 1).AppID"],
                capture_output=True, text=True, timeout=20, creationflags=CREATE_NO_WINDOW)
            _store_app_id = out.stdout.strip()
        except Exception as e:
            log.info(f"Couldn't look up Claude in the Start menu: {e}")
    return _store_app_id


def launch_claude():
    """Start Claude if it isn't running: the classic per-user install, its shortcut, or the MSIX app."""
    started = False
    for path in (os.path.expandvars(r"%LOCALAPPDATA%\AnthropicClaude\claude.exe"),
                 os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Claude.lnk"),
                 os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Anthropic\Claude.lnk")):
        if os.path.exists(path):
            os.startfile(path)
            started = True
            break
    if not started:
        aumid = _store_app_aumid()
        if aumid:
            subprocess.Popen(["explorer.exe", f"shell:AppsFolder\\{aumid}"])
            started = True
    if not started:
        log.info("Couldn't find Claude's install - open it once yourself and leave it running.")
        return None
    for _ in range(30):
        time.sleep(1)
        w = find_claude_window()
        if w:
            return w
    return None


def bring_to_front(win):
    hwnd = win.handle
    # SW_RESTORE also un-maximizes a maximized window, so only use it when minimized.
    if user32.IsIconic(hwnd):
        user32.ShowWindow(hwnd, SW_RESTORE)
    # Tapping Alt lets Windows allow SetForegroundWindow from a background process.
    press_keys((0x12,))
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.4)


def is_app_control(name):
    return (bool(name) and len(name) <= MAX_CONTROL_NAME and ":" not in name
            and "rename session" not in name and not name.startswith(CHAT_CONTENT_PREFIXES))


def name_matches(name, wanted):
    # Whole name, or the name starts with the wanted words - never "somewhere inside".
    return name == wanted or name.startswith(wanted)


def visible_buttons(win):
    buttons = win.descendants(control_type="Button")
    named = [(b, (b.window_text() or "").strip().lower()) for b in buttons if b.is_visible()]
    return [(b, name) for b, name in named if is_app_control(name)]


def call_is_active(win):
    return any(name_matches(name, w) for _, name in visible_buttons(win) for w in IN_CALL_WORDS)


def find_button(win, mode):
    named = visible_buttons(win)
    for wanted in BUTTON_NAMES[mode]:
        for b, name in named:
            if not name_matches(name, wanted):
                continue
            # Never hang up a call by accident while looking for a start button.
            if mode != "stop" and any(w in name for w in IN_CALL_WORDS):
                continue
            return b, name
    return None, None


def press(btn, name):
    try:
        btn.invoke()
    except Exception:
        btn.click_input()
    log.info(f'Pressed "{name}".')


def wait_for(check, seconds, step=0.25):
    end = time.time() + seconds
    while time.time() < end:
        result = check()
        if result:
            return result
        time.sleep(step)
    return None


def click_calibrated(win):
    if not os.path.exists(CALIBRATION_FILE):
        return False
    with open(CALIBRATION_FILE, encoding="utf-8") as f:
        cal = json.load(f)
    # Stored as an offset from the window's bottom-right corner (the input box lives at the bottom).
    rect = win.rectangle()
    x = rect.right - cal["from_right"]
    y = rect.bottom - cal["from_bottom"]
    from pywinauto import mouse
    mouse.click(coords=(x, y))
    log.info(f"Clicked the calibrated spot ({x}, {y}).")
    return True


def switch_to_chat_tab(win):
    """Voice mode only exists in the Chat tab; switch to it if Claude is on Code or another tab."""
    for tab in win.descendants(control_type="RadioButton"):
        if (tab.window_text() or "").strip().lower().startswith("claude"):
            try:
                tab.select()
            except Exception:
                tab.click_input()
            log.info("Switched Claude to the Chat tab.")
            return True
    return False


def start_voice(win, mode, wait_seconds=0):
    """Press the voice (or dictation) button, waiting up to wait_seconds for it to appear."""
    def look():
        found = find_button(win, mode)
        return found if found[0] else None

    found = wait_for(look, wait_seconds) if wait_seconds else look()
    if found:
        press(*found)
        return True
    if click_calibrated(win):
        return True
    log.info("No voice button found. Open a chat in Claude, then use tray menu > Calibrate voice button.")
    return False


# ---------------------------------------------------------------- commands ---
def wake(mode):
    """ "Hey Claude": bring Claude to the front (starting it if needed) and start voice mode."""
    win = find_claude_window()
    if not win:
        log.info("Claude isn't open - launching it.")
        win = launch_claude()
        if not win:
            log.info("Couldn't find the Claude window.")
            return False
        time.sleep(3)
    if call_is_active(win):
        log.info("A voice call is already running - ignoring the wake phrase.")
        return False
    bring_to_front(win)
    if not find_button(win, mode)[0]:
        switch_to_chat_tab(win)
    return start_voice(win, mode, wait_seconds=3)


def new_chat(mode):
    """ "Claude, new chat": end the voice call, open a new chat and start voice mode again."""
    win = find_claude_window()
    if not win:
        log.info("Claude isn't open - nothing to restart.")
        return False
    bring_to_front(win)
    if call_is_active(win):
        btn, name = find_button(win, "stop")
        if btn:
            press(btn, name)
            if not wait_for(lambda: not call_is_active(win), 3):
                log.info("The call still looks active - continuing anyway.")
        else:
            log.info("Couldn't find the button that ends the call - continuing anyway.")
    else:
        log.info("No voice call running - just opening a new chat.")
    time.sleep(0.5)
    btn, name = find_button(win, "new_chat")
    if btn:
        press(btn, name)
    else:
        log.info('No "New chat" button found - pressing Ctrl+N.')
        bring_to_front(win)
        press_keys(NEW_CHAT_HOTKEY)
    time.sleep(1.0)
    bring_to_front(win)
    return start_voice(win, mode, wait_seconds=3)


def claude_window_rect():
    """(left, top, right, bottom) of the Claude window, or None."""
    win = find_claude_window()
    if not win:
        return None
    r = win.rectangle()
    return r.left, r.top, r.right, r.bottom


def cursor_pos():
    pt = wt.POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y


def save_calibration():
    """Record where the mouse is, relative to the Claude window's bottom-right corner."""
    rect = claude_window_rect()
    if not rect:
        return None
    x, y = cursor_pos()
    left, top, right, bottom = rect
    if not (left <= x <= right and top <= y <= bottom):
        return "outside"
    cal = {"from_right": right - x, "from_bottom": bottom - y}
    with open(CALIBRATION_FILE, "w", encoding="utf-8") as f:
        json.dump(cal, f)
    log.info(f"Saved calibration {cal}")
    return cal
