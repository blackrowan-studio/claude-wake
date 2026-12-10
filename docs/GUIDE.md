# Claude Wake – Guide

Claude Wake is a wake word for the Claude desktop app on Windows. Say **"Hey Claude"** and it brings Claude to the front, starting it if needed, and presses Claude's voice mode button. It is **not made or supported by Anthropic**. This guide covers version 1.0.

## Commands

| Say | What happens | Why it exists |
|---|---|---|
| "Hey Claude" / "Hello Claude" / "Hi Claude" | Brings Claude to the front (starting it if needed), switches to the Chat tab if Claude is on another tab, and presses voice mode | Starting a voice conversation without touching the keyboard or mouse |
| "Claude, new chat" (during a voice call) | Ends the call, opens a new chat, starts voice mode again | Moving to a new topic without the conversation history of the old one |
| "Hey switch" | Presses Claude Account Switcher's shortcut (Ctrl+Alt+F8 unless you changed it) | Switching Claude accounts hands-free. Only available when [Claude Account Switcher](https://github.com/blackrowan-studio/claude-account-switcher) is installed, and you can turn it off |

If a voice call is already running, "Hey Claude" does nothing, so it can never hang up a call by accident.

## Install

> **Use a headset with a microphone.** A headset (headphones and mic together) is the recommended and supported way to use Claude Wake, and it's how it has been tested. With built-in microphones and speakers it may work, but it hasn't been tested: Claude's spoken replies come out of the speakers and can be picked up by the microphone.

1. Download `ClaudeWake-Setup-<version>.exe` from the [Releases page](https://github.com/blackrowan-studio/claude-wake/releases/latest). If Edge says it **"isn't commonly downloaded"**, point at the file in the Downloads panel and click **… → Keep → Show more → Keep anyway**.
2. Run it. If Windows shows **"Windows protected your PC"**, click **More info → Run anyway**.

   <img src="images/smartscreen-steps.png" alt="Windows protected your PC: More info, then Run anyway" width="640">

   Both warnings are normal for a new, free app. Microsoft Defender SmartScreen warns about programs that aren't code-signed (certificates cost hundreds of dollars a year) and that it hasn't seen downloaded often. They don't mean anything was found wrong with the file, and they fade as more people download each release; each new version is a new file, so they can come back for a while after a release. Updates installed from inside Claude Wake usually don't show them. All the source is in the repository; give it to any AI assistant or a person you trust and ask what it does. Every installer is built from that source by GitHub's own build machines.
3. Setup downloads the speech model (about 40 MB) from the official Vosk site, checks its SHA-256, and unpacks it. If that download fails, setup continues and Claude Wake downloads the model the first time it starts.
4. Claude Wake starts right away, and at every Windows sign-in.

It installs for your Windows user only (in `%LOCALAPPDATA%\Programs\Claude Wake`), needs no admin rights and never opens a console window.

## The tray menu

<img src="images/tray-menu.png" alt="Claude Wake's tray menu" height="260">

| Menu item | What it does |
|---|---|
| Claude Wake 1.0.0 - listening | Header: version and status (listening, paused, downloading speech model, or not listening) |
| Update to x.y.z... | Only shown when a newer release is on GitHub. Opens the update window |
| Pause listening | Closes the microphone until you untick it. Remembered across restarts. The icon turns grey |
| "Hey switch" voice command | Turns voice switching on or off. Only shown when Claude Account Switcher is installed |
| Settings... | The settings window (below). Clicking the tray icon opens it too |
| Test: press Claude's voice button now | Does what "Hey Claude" does, without listening. Use it to check Claude Wake can find the button |
| Calibrate voice button... | Teaches Claude Wake where the voice button is, for when it can't find it by name (below) |
| Check for updates | Checks GitHub now, even for a version you skipped or postponed |
| What's new | Opens the changelog: every version, its date and what changed |
| View log | Opens the log: what it heard (commands only, by default) and what it did |
| Exit | Stops Claude Wake until you start it from the Start menu or sign in again |

## Settings

<img src="images/settings.png" alt="Claude Wake settings window" width="420">

| Setting | What it does |
|---|---|
| Wake phrases | Tick the greetings you want: "Hey Claude", "Hello Claude", "Hi Claude". Fewer phrases means fewer accidental starts |
| "Claude, new chat" | On or off |
| "Hey switch" | On or off (also in the tray menu). Only shown when Claude Account Switcher is installed |
| When woken, press | **Voice mode** (talk with Claude) or **Dictation** (Claude's microphone button, speech to text in the message box) |
| Microphone | Windows default, or a specific microphone |
| Sensitivity | 1 (strictest) to 10 (loosest), default 6. See below |
| Wake sound | The short beep (default), any sound in `C:\Windows\Media`, your own WAV file, or none. **Play** previews it |
| Check for updates automatically | Once a day. Nothing installs without your click |
| Detailed logging (for bug reports) | Writes extra detail to the log, including every phrase heard and how sure the recognizer was. Turn it on, make the problem happen again, then use **Report a problem…** in the tray menu. Turn it off afterwards |

## How recognition works

- **On your PC.** Claude Wake uses [Vosk](https://alphacephei.com/vosk/) with its small US English model. Your voice never leaves the PC because of Claude Wake.
- **Phrase list with a catch-all.** The recognizer listens for the command phrases plus "anything else". Without the catch-all, ordinary talk ("explain both of those") was forced onto the nearest phrase and once triggered an account switch. Now everyday speech lands in "anything else" and is ignored. (The small offline speech model can't spell "Claude" from open speech, so the phrases have to be listed.)
- **Confidence.** For every word, the recognizer says how sure it is. A command only counts when every word of it is at least as sure as the Sensitivity setting requires (setting 1 needs 95%, setting 10 needs 50%; the default 6 needs 70%).
- **Switching is stricter.** "Hey switch" closes and reopens Claude, so it needs to be clearer than a wake phrase, and it has to be the *whole* thing you said. "Switch" inside a longer word ("switcher") or a sentence never triggers it.
- **Claude's own voice is ignored.** While the Claude app is playing sound, and for a second afterwards, anything heard is ignored, so Claude can't wake itself from your speakers.
- **Cooldowns.** After a command, others are ignored for 3 seconds; after a switch, another switch is ignored for 10 seconds. A double "switch" once started two account switches in a row.

**Tuning sensitivity:** if it starts by itself when nobody said the phrase, move the slider left. If you often have to repeat yourself, move it right. To see exactly what it hears, turn on *Log everything heard*, say the phrase a few times, and look at the log: each line shows the words and a confidence for each.

## Calibrating the voice button

Claude Wake finds Claude's buttons by name. If a Claude update renames the voice button and "Hey Claude" opens Claude without starting voice mode:

1. Open Claude and a chat, so the voice mode button is showing.
2. Tray → **Calibrate voice button...** → **Start**, then within 5 seconds rest the mouse pointer on the voice mode button and keep it still.

The spot is saved relative to the window's bottom-right corner, so resizing Claude is fine. Do it again if Claude's layout changes. Claude Wake still tries the button by name first and only clicks the saved spot when it can't find it.

## Updates

Claude Wake checks the [Releases page](https://github.com/blackrowan-studio/claude-wake/releases) once a day. When there's a newer version you get three choices: **Update now**, **Postpone for 1-30 days**, or **Skip** that version (you'll still hear about newer ones). Closing the window asks again at the next daily check, and the tray menu shows **Update to x.y.z...** while one is waiting.

**How a download is checked.** It only downloads from this repository's releases, over HTTPS. GitHub computes a SHA-256 checksum of every file attached to a release and publishes it. Claude Wake computes the downloaded file's checksum itself and only runs it if the two match; otherwise the file is deleted and nothing is installed. Setup then replaces the app and starts it again. Your settings are kept.

## Files

| Location | What's there |
|---|---|
| `%LOCALAPPDATA%\Programs\Claude Wake` | The app |
| `%LOCALAPPDATA%\ClaudeWake\settings.json` | Your settings |
| `%LOCALAPPDATA%\ClaudeWake\calibration.json` | The calibrated voice button spot, if you made one |
| `%LOCALAPPDATA%\ClaudeWake\claude-wake.log` | The log (kept small; older parts roll off) |
| `%LOCALAPPDATA%\ClaudeWake\vosk-model-small-en-us-0.15` | The speech model |

Uninstalling (Start menu → Claude Wake → Uninstall Claude Wake, or Windows Settings → Apps) removes all of these.

## Reporting a problem

Right-click the tray icon → **Report a problem…**. It makes one text file on your Desktop with Claude Wake's version, your Windows version, its settings, your microphones and its recent log. It never includes recordings of your voice, and your Windows user name, PC name and email addresses are blanked out. Web addresses are cut to just the site name.

- **Email it** opens an email to blackrowan.studio@gmail.com with the subject and a short form filled in. With classic Outlook the report is already attached. With anything else (new Outlook, Gmail in a browser) a folder window opens with the report selected, so you drag it into the email.
- **Open on GitHub** opens the issue form, with the report ready to drag in.
- **Just save the file** puts it on your Desktop.

For the most useful report, turn on **Detailed logging** in Settings first and make the problem happen again.

## Troubleshooting

| Problem | What to do |
|---|---|
| Nothing happens when I say "Hey Claude" | Check the tray header says *listening*, not *paused*. Check Settings → Microphone. Turn on *Detailed logging* and look at the log: if your phrase shows up with low confidence, move Sensitivity right |
| It starts by itself | Move Sensitivity left, or untick wake phrases you don't use |
| Claude opens but voice mode doesn't start | Open a chat in Claude, then tray → **Test**. If it still doesn't press the button, use **Calibrate voice button** |
| "Hey switch" isn't in the menu | Claude Account Switcher isn't installed |
| "Hey switch" switched when I didn't mean it | Turn it off in the tray menu, or move Sensitivity left. Then please report it with the log |
| "Claude Wake can't listen right now" | Usually the microphone is missing or in use by another app with exclusive access. Pick another one in Settings, or check Windows Settings → Privacy → Microphone allows desktop apps |
| The speech model won't download | Check your internet connection. Some networks block alphacephei.com; it retries every time Claude Wake starts |
| Edge says the setup file "isn't commonly downloaded" | Normal for a new free app. In Edge's Downloads panel, point at the file and click **… → Keep → Show more → Keep anyway** |
| "Windows protected your PC" when running setup | Normal for an app that isn't code-signed. Click **More info → Run anyway** |
| "Claude Wake is already running" | It is: look for the microphone icon by the clock (under the ^ arrow) |

To report a problem, [open an issue](https://github.com/blackrowan-studio/claude-wake/issues) with what you said, what happened, and the relevant part of the log.

## Building it yourself (developers)

The app is Python 3.12 in [`app/`](../app). To run from source on Windows:

```
pip install -r requirements.txt
python app\claude_wake.py
```

Releases are built by [the build workflow](../.github/workflows/build.yml): PyInstaller makes `dist\ClaudeWake`, the workflow checks the packaged app starts (`ClaudeWake.exe --self-test`), and Inno Setup makes the installer.

**Publishing a release:**

1. Raise `VERSION` in `app/common.py` (for example `"1.0.1"`).
2. Add a dated entry at the top of `CHANGELOG.md`, like `## v1.0.1  (2027-01-15)`, saying what changed, what it fixed and why.
3. Commit and push. The **Build installer** workflow builds and tests it.
4. On GitHub: **Releases > Draft a new release**, tag `v1.0.1`, publish. The workflow attaches `ClaudeWake-Setup-1.0.1.exe`; Claude Wake offers it at its next daily check.
