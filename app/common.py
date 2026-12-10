"""Shared paths, settings and logging for Claude Wake."""

import json
import logging
import logging.handlers
import os
import sys

VERSION = "1.0.1"
REPO = "blackrowan-studio/claude-wake"
RELEASES_PAGE = f"https://github.com/{REPO}/releases"
ISSUES_PAGE = f"https://github.com/{REPO}/issues"
SUPPORT_EMAIL = "blackrowan.studio@gmail.com"   # Report a problem > Email it

LOCALAPPDATA = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
DATA_DIR = os.path.join(LOCALAPPDATA, "ClaudeWake")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
CALIBRATION_FILE = os.path.join(DATA_DIR, "calibration.json")
LOG_FILE = os.path.join(DATA_DIR, "claude-wake.log")

# Speech model: downloaded by the setup program (or by the app if setup couldn't), never shipped in the repo.
MODEL_NAME = "vosk-model-small-en-us-0.15"
MODEL_DIR = os.path.join(DATA_DIR, MODEL_NAME)
MODEL_URL = f"https://alphacephei.com/vosk/models/{MODEL_NAME}.zip"
MODEL_SHA256 = "30f26242c4eb449f948e42cb302dd7a686cb29a3423a8367f99ff41780942498"

# Claude Account Switcher (optional companion app). "Hey switch" only exists when it's installed.
SWITCHER_DIR = os.path.join(LOCALAPPDATA, "ClaudeSwitcher")
SWITCHER_SCRIPT = os.path.join(SWITCHER_DIR, "ClaudeSwitcher.ps1")
SWITCHER_CONFIG = os.path.join(SWITCHER_DIR, "config.json")
DEFAULT_SWITCH_HOTKEY = "Ctrl+Alt+F8"

DEFAULTS = {
    "wake_hey": True,           # "Hey Claude"
    "wake_hello": True,         # "Hello Claude"
    "wake_hi": True,            # "Hi Claude"
    "new_chat": True,           # "Claude, new chat" during a voice call
    "switch_enabled": True,     # "Hey switch" (only used when the switcher is installed)
    "mode": "voice",            # "voice" = voice mode, "dictation" = the microphone button
    "microphone": "",           # "" = Windows default input
    "sensitivity": 6,           # 1 = strictest ... 10 = loosest
    "sound": "beep",            # "beep", "off", or a path to a .wav file
    "paused": False,
    "log_heard": False,         # (1.0.0) replaced by detailed_logging; kept so old settings files load
    "detailed_logging": False,  # extra detail in the log for bug reports, including everything heard
    "update_checks": True,
    "last_update_check": 0,
    "postponed_until": 0,
    "skipped_version": "",
}

log = logging.getLogger("claude-wake")


def app_dir():
    """Folder of the running program (the install folder when frozen)."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def setup_logging():
    os.makedirs(DATA_DIR, exist_ok=True)
    handler = logging.handlers.RotatingFileHandler(LOG_FILE, maxBytes=512 * 1024, backupCount=2, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s  %(message)s", "%Y-%m-%d %H:%M:%S"))
    log.addHandler(handler)
    log.setLevel(logging.INFO)
    try:   # detailed logging (Settings) turns on debug lines from the start
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            if json.load(f).get("detailed_logging"):
                log.setLevel(logging.DEBUG)
    except Exception:
        pass
    if sys.stdout is not None:  # running from a console (development)
        log.addHandler(logging.StreamHandler(sys.stdout))


def load_settings():
    s = dict(DEFAULTS)
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            saved = json.load(f)
        if isinstance(saved, dict):
            s.update({k: v for k, v in saved.items() if k in DEFAULTS})
    except FileNotFoundError:
        pass
    except Exception as e:  # a damaged file shouldn't stop the app
        log.info(f"settings.json couldn't be read ({e}) - using defaults")
    try:
        s["sensitivity"] = min(10, max(1, int(s["sensitivity"])))
    except (TypeError, ValueError):
        s["sensitivity"] = DEFAULTS["sensitivity"]
    return s


def set_detailed_logging(on):
    log.setLevel(logging.DEBUG if on else logging.INFO)


def save_settings(s):
    os.makedirs(DATA_DIR, exist_ok=True)
    tmp = SETTINGS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=2)
    os.replace(tmp, SETTINGS_FILE)


def switcher_installed():
    return os.path.isfile(SWITCHER_SCRIPT)


def switcher_hotkey():
    """The switcher's next-account shortcut, from its own settings (PowerShell writes them with a BOM)."""
    try:
        with open(SWITCHER_CONFIG, encoding="utf-8-sig") as f:
            hk = json.load(f).get("Hotkey")
        if isinstance(hk, str):
            return hk.strip()
    except Exception:
        pass
    return DEFAULT_SWITCH_HOTKEY


def threshold_for(sensitivity):
    """Minimum word confidence for a command. Sensitivity 1 -> 0.95 (strict) ... 10 -> 0.50 (loose)."""
    return round(0.95 - (int(sensitivity) - 1) * 0.05, 2)
