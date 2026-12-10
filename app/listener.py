"""Listening: microphone -> Vosk (offline speech recognition) -> wake commands.

How a command is recognized (1.0):
  * Vosk listens for the command phrases plus "[unk]" (anything else). Its small English model can't
    spell "Claude" from open speech (it hears "a club", "hello plot"), so the phrases are listed; the
    "[unk]" entry soaks up ordinary talk instead of forcing it onto the nearest phrase.
  * A command only counts when every word of it was heard with at least the confidence set by the
    Sensitivity slider.
  * "Hey switch" must be the WHOLE thing said, so "switch" inside other speech or a longer word
    ("switcher") can't fire it.
  * Anything heard while Claude's own voice is playing is ignored, so Claude can't wake itself.
"""

import hashlib
import json
import os
import queue
import re
import shutil
import tempfile
import threading
import time
import urllib.request
import zipfile

from common import (DATA_DIR, MODEL_DIR, MODEL_SHA256, MODEL_URL, VERSION, log, threshold_for)

SAMPLE_RATE = 16000

CLAUDE = r"(?:claude|claud|clod|cloud|clawed|clyde|claw|clause)"
ALL_GREETINGS = ("hey", "hello", "hi")
NEW_CHAT_RE = re.compile(rf"\b{CLAUDE}\s+(?:new|knew|nu)\s+(?:chat|chats|chap|that)\b")
SWITCH_RE = re.compile(rf"^(?:hey|hello|hi|{CLAUDE})\s+switch$")   # the whole utterance, nothing else
UNK = "[unk]"
SWITCH_EXTRA_CONFIDENCE = 0.10      # switching closes Claude, so it needs a clearer match than waking

COOLDOWN_SECONDS = 3                # ignore commands this long after one fired
SWITCH_COOLDOWN_SECONDS = 10        # and this long after a switch
CLAUDE_SPEAKING_HOLD = 1.0          # seconds after Claude's voice stops that we still ignore speech


# ------------------------------------------------------------------- matching ---
def _span_confidence(text, confs, m):
    first = len(text[:m.start()].split())
    n = len(m.group(0).split())
    span = confs[first:first + n]
    return min(span) if span else 0.0


def grammar_for(options):
    """The phrases Vosk listens for, as the JSON list KaldiRecognizer takes."""
    names = ("claude",)
    phrases = [f"{g} {n}" for g in options.get("greetings", ALL_GREETINGS) for n in names]
    if options.get("new_chat"):
        phrases += ["claude new chat", "hey claude new chat"]
    if options.get("switch"):
        phrases += ["hey switch"]
    return json.dumps(phrases + [UNK])


def find_command(text, confs, options):
    """Decide which command (if any) a final Vosk result is.

    text:    the recognized text, e.g. "hey claude"
    confs:   confidence of each word in text (same order), 0..1
    options: dict with greetings (list), new_chat (bool), switch (bool), sensitivity (1-10)
    Returns (command, matched_words, confidence) or (None, reason, confidence).
    """
    words = text.lower().split()
    if len(confs) != len(words):
        confs = [0.0] * len(words)            # can't line them up: don't trust it
    whole = " ".join(words)                   # with any [unk]: "hey switch" must be ALL that was said
    pairs = [(w, c) for w, c in zip(words, confs) if w != UNK]
    text = " ".join(w for w, _ in pairs)
    confs = [c for _, c in pairs]
    if not text:
        return None, "nothing heard", 0.0
    threshold = threshold_for(options.get("sensitivity", 6))

    if options.get("switch") and whole == text:
        m = SWITCH_RE.match(text)
        if m:
            c = _span_confidence(text, confs, m)
            if c >= min(0.98, threshold + SWITCH_EXTRA_CONFIDENCE):
                return "switch", m.group(0), c
            return None, f'"{text}" sounded like the switch command but too unclear ({c:.2f})', c

    if options.get("new_chat"):
        m = NEW_CHAT_RE.search(text)
        if m:
            c = _span_confidence(text, confs, m)
            if c >= threshold:
                return "new_chat", m.group(0), c
            return None, f'"{m.group(0)}" too unclear ({c:.2f})', c

    greetings = [g for g in options.get("greetings", ALL_GREETINGS) if g in ALL_GREETINGS]
    if greetings:
        wake_re = re.compile(rf"\b(?:{'|'.join(greetings)})\s+{CLAUDE}\b")
        m = wake_re.search(text)
        if m:
            c = _span_confidence(text, confs, m)
            if c >= threshold:
                return "wake", m.group(0), c
            return None, f'"{m.group(0)}" too unclear ({c:.2f})', c
    return None, "no command", 0.0


# --------------------------------------------------------- Claude's own voice ---
class ClaudeVoiceMonitor(threading.Thread):
    """Watches the Windows audio sessions of claude.exe and remembers when it last made a sound."""

    def __init__(self):
        super().__init__(name="claude-voice-monitor", daemon=True)
        self.last_sound = 0.0
        self.stopping = threading.Event()
        self.working = False

    def speaking_recently(self):
        return time.time() - self.last_sound < CLAUDE_SPEAKING_HOLD

    def run(self):
        try:
            import comtypes
            comtypes.CoInitialize()
            from pycaw.pycaw import AudioUtilities, IAudioMeterInformation
        except Exception as e:
            log.info(f"Can't watch Claude's audio, so its voice isn't filtered out: {e}")
            return
        meters, refreshed = [], 0.0
        self.working = True
        while not self.stopping.is_set():
            try:
                if time.time() - refreshed > 2.0:
                    meters = []
                    for s in AudioUtilities.GetAllSessions():
                        p = s.Process
                        if p is not None and p.name().lower() == "claude.exe":
                            meters.append(s._ctl.QueryInterface(IAudioMeterInformation))
                    refreshed = time.time()
                for m in meters:
                    if m.GetPeakValue() > 0.02:
                        self.last_sound = time.time()
                        break
            except Exception:
                refreshed = 0.0   # a session went away - look again
            self.stopping.wait(0.1)


# ---------------------------------------------------------------- speech model ---
def model_ready():
    return os.path.isfile(os.path.join(MODEL_DIR, "am", "final.mdl"))


def download_model(progress=None):
    """Fallback when setup couldn't download the model: fetch it, check its SHA-256, unpack it."""
    os.makedirs(DATA_DIR, exist_ok=True)
    tmp = os.path.join(tempfile.gettempdir(), "claude-wake-model.zip")
    req = urllib.request.Request(MODEL_URL, headers={"User-Agent": f"ClaudeWake/{VERSION}"})
    sha = hashlib.sha256()
    with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        while True:
            chunk = r.read(1 << 16)
            if not chunk:
                break
            f.write(chunk)
            sha.update(chunk)
            done += len(chunk)
            if progress and total:
                progress(done, total)
    if sha.hexdigest() != MODEL_SHA256:
        os.remove(tmp)
        raise RuntimeError("The downloaded speech model didn't match its expected checksum, so it wasn't used.")
    partial = MODEL_DIR + ".partial"
    shutil.rmtree(partial, ignore_errors=True)
    with zipfile.ZipFile(tmp) as z:
        z.extractall(partial)
    inner = os.path.join(partial, os.path.basename(MODEL_DIR))
    shutil.rmtree(MODEL_DIR, ignore_errors=True)
    os.replace(inner, MODEL_DIR)
    shutil.rmtree(partial, ignore_errors=True)
    os.remove(tmp)
    log.info("Speech model downloaded and checked.")


# -------------------------------------------------------------------- listener ---
class Listener(threading.Thread):
    """Reads the microphone and sends recognized commands to on_command(name)."""

    def __init__(self, app):
        super().__init__(name="listener", daemon=True)
        self.app = app
        self.restart = threading.Event()   # settings changed: reopen the mic and recognizer
        self.wakeup = threading.Event()    # pause/unpause/exit
        self.last_fire = 0.0
        self.last_switch = 0.0
        self.status = "starting"

    def _options(self):
        s = self.app.settings
        return {
            "greetings": [g for g in ALL_GREETINGS if s.get(f"wake_{g}")],
            "new_chat": bool(s.get("new_chat")),
            "switch": bool(s.get("switch_enabled")) and self.app.switcher_present,
            "sensitivity": s.get("sensitivity", 6),
        }

    def _device(self):
        import sounddevice as sd
        name = self.app.settings.get("microphone") or ""
        if not name:
            return None
        for i, d in enumerate(sd.query_devices()):
            if d.get("max_input_channels", 0) > 0 and d.get("name") == name:
                return i
        log.info(f'Microphone "{name}" not found - using the Windows default.')
        return None

    def run(self):
        while not self.app.stopping.is_set():
            if self.app.settings.get("paused"):
                self.status = "paused"
                self.wakeup.wait(1.0)
                self.wakeup.clear()
                continue
            try:
                self._listen()
            except Exception as e:
                self.status = "error"
                log.info(f"Listening stopped: {e}")
                self.app.notify(f"Claude Wake can't listen right now: {e}")
                self.app.stopping.wait(10)

    def _listen(self):
        import sounddevice as sd
        from vosk import KaldiRecognizer, Model, SetLogLevel

        if not model_ready():
            self.status = "downloading"
            self.app.notify("Downloading the speech model (about 40 MB). Claude Wake starts listening when it's done.")
            download_model()
        SetLogLevel(-1)
        t0 = time.time()
        try:
            model = Model(MODEL_DIR)
        except Exception as e:
            # A half-unpacked model (e.g. setup was interrupted): fetch a fresh, checked copy.
            log.info(f"Speech model couldn't be loaded ({e}) - downloading it again.")
            self.status = "downloading"
            self.app.notify("Downloading the speech model again (about 40 MB).")
            shutil.rmtree(MODEL_DIR, ignore_errors=True)
            download_model()
            model = Model(MODEL_DIR)
        rec = KaldiRecognizer(model, SAMPLE_RATE, grammar_for(self._options()))
        rec.SetWords(True)              # gives a confidence for every word
        log.info(f"Speech model loaded in {time.time() - t0:.1f}s.")

        audio = queue.Queue()

        def on_audio(indata, frames, t, status):
            audio.put(bytes(indata))

        self.restart.clear()
        with sd.RawInputStream(samplerate=SAMPLE_RATE, blocksize=4000, dtype="int16", channels=1,
                               device=self._device(), callback=on_audio):
            try:
                mic = sd.query_devices(self._device(), kind="input")["name"]
            except Exception:
                mic = "?"
            log.info(f"Listening on: {mic}")
            self.status = "listening"
            self.app.refresh_tray()
            while not (self.app.stopping.is_set() or self.restart.is_set() or self.app.settings.get("paused")):
                try:
                    data = audio.get(timeout=0.5)
                except queue.Empty:
                    continue
                if not rec.AcceptWaveform(data):
                    continue
                self._handle(json.loads(rec.Result()), rec, audio)
        log.info("Microphone closed.")

    def _handle(self, result, rec, audio):
        text = (result.get("text") or "").strip()
        if not text:
            return
        confs = [float(w.get("conf", 0.0)) for w in result.get("result", [])]
        if self.app.settings.get("detailed_logging") or self.app.settings.get("log_heard"):
            log.info(f"  heard: {text!r}  confidence: {[round(c, 2) for c in confs]}")
        if self.app.voice_monitor.speaking_recently():
            if self.app.settings.get("detailed_logging") or self.app.settings.get("log_heard"):
                log.info("  (ignored - Claude was speaking)")
            return
        cmd, what, conf = find_command(text, confs, self._options())
        if not cmd:
            if what not in ("no command", "nothing heard"):
                log.info(f"Not a command: {what}")
            return
        now = time.time()
        if now - self.last_fire < COOLDOWN_SECONDS:
            return
        if cmd == "switch" and now - self.last_switch < SWITCH_COOLDOWN_SECONDS:
            log.info('Ignored a repeated "switch" - one just ran.')
            return
        self.last_fire = now
        if cmd == "switch":
            self.last_switch = now
        log.info(f'Heard "{what}" (confidence {conf:.2f}) -> {cmd}')
        self.app.play_wake_sound()
        self.app.run_action(cmd)
        # Start fresh: drop audio that queued up while the command was being recognized.
        while not audio.empty():
            audio.get_nowait()
        rec.Reset()
