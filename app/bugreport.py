"""Report a problem (1.0.1): one text file with Claude Wake's version, settings, status and recent log,
sent by email or GitHub, with the Windows user name, PC name and email addresses blanked out."""

import ctypes
import glob
import json
import os
import platform
import re
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser

from common import (DATA_DIR, LOG_FILE, MODEL_DIR, REPO, SETTINGS_FILE, SUPPORT_EMAIL, VERSION, log,
                    switcher_installed)

URL_RE = re.compile(r"(?i)\b((?:https?|ftp)://[^/\s?#<>\"']+)[^\s\"']*")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
NEW_ISSUE = f"https://github.com/{REPO}/issues/new/choose"


def redact(text):
    """Blank out what could identify the person before a report leaves the PC."""
    # Web addresses keep only the site: a link's path or query can hold sign-in codes or private pages.
    text = URL_RE.sub(r"\1/...", text)
    text = EMAIL_RE.sub("<email>", text)
    for value, mask in ((os.environ.get("USERPROFILE"), "%USERPROFILE%"),
                        (os.environ.get("USERNAME"), "<user>"),
                        (os.environ.get("COMPUTERNAME"), "<pc>")):
        if value and len(value) >= 2:
            text = re.sub(re.escape(value), mask, text, flags=re.IGNORECASE)
    return text


def _desktop():
    buf = ctypes.create_unicode_buffer(260)
    try:
        if ctypes.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, buf) == 0 and os.path.isdir(buf.value):
            return buf.value     # follows OneDrive's Desktop if it's redirected
    except Exception:
        pass
    return DATA_DIR


def _log_tail(lines=1500):
    # claude-wake.log.2, .1, then the current log: oldest first, keep the newest lines.
    parts = []
    for path in sorted(glob.glob(LOG_FILE + ".*"), reverse=True) + [LOG_FILE]:
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                parts.extend(f.read().splitlines())
        except OSError:
            pass
    return "\n".join(parts[-lines:]) if parts else "(none)"


def _microphones():
    try:
        import sounddevice as sd
        default_in = sd.default.device[0]
        names = []
        for i, d in enumerate(sd.query_devices()):
            if d.get("max_input_channels", 0) > 0 and d.get("hostapi") == sd.default.hostapi:
                names.append(("* " if i == default_in else "  ") + d["name"])
        return "\n".join(names) or "(none found)"
    except Exception as e:
        return f"(couldn't list: {e})"


def make_report(settings, extra_status=""):
    """Write the report to the Desktop and return its path."""
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            saved = f.read().strip()
    except OSError:
        saved = json.dumps(settings, indent=2)
    claude_paths = [p for p in (os.path.expandvars(r"%LOCALAPPDATA%\AnthropicClaude\claude.exe"),
                                os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Claude.lnk"))
                    if os.path.exists(p)]
    win = sys.getwindowsversion()
    lines = [
        "Claude Wake bug report",
        f"Created:           {time.strftime('%Y-%m-%d %H:%M:%S %z')}",
        f"Claude Wake:       {VERSION}{' (installed)' if getattr(sys, 'frozen', False) else ' (from source)'}",
        f"Windows:           {platform.platform()} (build {win.build})",
        f"Detailed logging:  {'on' if settings.get('detailed_logging') else 'off'}",
        f"Speech model:      {'present' if os.path.isfile(os.path.join(MODEL_DIR, 'am', 'final.mdl')) else 'MISSING'}",
        f"Claude found at:   {', '.join(claude_paths) or '(classic install not found; may be the Store app)'}",
        f"Account Switcher:  {'installed' if switcher_installed() else 'not installed'}",
        "Your Windows user name, PC name and email addresses have been replaced with <user>, <pc> and <email>, "
        "and web addresses cut to the site name.",
        "",
    ]
    if extra_status:
        lines += ["==== Status ====", extra_status, ""]
    lines += ["==== Microphones (* = Windows default) ====", _microphones(), "",
              "==== Settings (settings.json) ====", saved, "",
              "==== Log (last 1500 lines) ====", _log_tail(), ""]
    path = os.path.join(_desktop(), f"ClaudeWake-bug-report-{time.strftime('%Y%m%d-%H%M')}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(redact("\n".join(lines)))
    log.info(f"Bug report saved: {path}")
    return path


def _show_in_folder(path):
    subprocess.Popen(["explorer.exe", "/select,", path])


def _classic_outlook():
    """Only classic Outlook can open an email with a file attached: installed, set up, not switched to new Outlook."""
    import winreg
    for ver in ("16.0", "15.0"):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, rf"Software\Microsoft\Office\{ver}\Outlook\Preferences") as k:
                if winreg.QueryValueEx(k, "UseNewOutlook")[0] == 1:
                    return False
        except OSError:
            pass
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, rf"Software\Microsoft\Office\{ver}\Outlook\Profiles") as k:
                if winreg.QueryInfoKey(k)[0] > 0:
                    return True
        except OSError:
            pass
    return False


def _outlook_email(subject, body, path, result):
    import comtypes
    import comtypes.client
    comtypes.CoInitializeEx(comtypes.COINIT_MULTITHREADED)
    try:
        ol = comtypes.client.CreateObject("Outlook.Application", dynamic=True)
        mail = ol.CreateItem(0)
        mail.To = SUPPORT_EMAIL
        mail.Subject = subject
        mail.Body = body
        mail.Attachments.Add(path)
        mail.Display(False)
        result.append(True)
    except Exception as e:
        log.info(f"Couldn't use Outlook for the bug report email ({e}) - using the default email app")
    finally:
        comtypes.CoUninitialize()


def email_report(path):
    """Classic Outlook: a new email with everything filled in and the report attached. Anything else:
    a new email with everything filled in, plus a folder window with the report selected to drag in.
    Returns True when the report was attached for them."""
    name = os.path.basename(path)
    subject = f"Claude Wake {VERSION} - bug report"
    body = ("What happened:\r\n\r\n\r\nWhat I expected to happen:\r\n\r\n\r\n"
            "Anything else (when it started, what I tried):\r\n\r\n\r\n")
    if _classic_outlook():
        result = []
        t = threading.Thread(target=_outlook_email, args=(subject, body + f"(The bug report file, {name}, is attached.)",
                                                          path, result), daemon=True)
        t.start()
        t.join(60)
        if result:
            log.info("Bug report email opened in Outlook with the report attached")
            return True
    body += (f"(Please attach the bug report file: {name}. It's on your Desktop and selected in the folder "
             "window that just opened.)")
    try:
        os.startfile(f"mailto:{SUPPORT_EMAIL}?subject={urllib.parse.quote(subject)}&body={urllib.parse.quote(body)}")
    except OSError as e:
        log.info(f"No default email app could be opened: {e}")
    _show_in_folder(path)
    return False


def github_report(path):
    webbrowser.open(NEW_ISSUE)
    _show_in_folder(path)


def show_in_folder(path):
    _show_in_folder(path)
