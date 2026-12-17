<p align="center">
  <img src="docs/images/banner.png" alt="Claude Wake: Say Hey Claude, start talking. A Blackrowan Studio project." width="100%">
</p>

<h1 align="center">Claude Wake</h1>

<p align="center"><b>A free wake word for the Claude desktop app on Windows: it opens Claude and starts voice mode, hands-free.</b></p>

<p align="center">
  <a href="https://github.com/blackrowan-studio/claude-wake/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/blackrowan-studio/claude-wake?label=release&style=flat-square&labelColor=16171b&color=3a3b42&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9Ii0zNyAtMzcgNzMgNzMiPjxwYXRoIGQ9Ik0wLjkgNC4xIDUuNSAzLjEgOS42IDEuMSAxMy4xIC0xLjcgMTUuNyAtNS4yIDE3LjQgLTkuMSAxOC4xIC0xMy4yIDE3LjggLTE3LjMgMTYuNiAtMjEuMCAxNC42IC0yNC4zIDEyLjAgLTI3LjAgOC45IC0yOC45IDUuNSAtMzAuMCAyLjAgLTMwLjIgLTEuMyAtMjkuNyAtNC4yIC0yOC40IC02LjggLTI2LjUgLTguNyAtMjQuMSAtOS45IC0yMS41IC0xMC41IC0xOC43IC0xMC40IC0xNS45IC05LjcgLTEzLjQgLTguNCAtMTEuMiAtNi43IC05LjQgLTQuNyAtOC4yIC0yLjYgLTcuNSAtMC40IC03LjMgMS42IC03LjcgMy40IC04LjQgNC44IC05LjYgNS45IC0xMS4wIDYuNSAtMTIuNSA2LjggLTE0LjAgNi42IC0xNS41IDYuMSAtMTYuNyA1LjQgLTE3LjggNC41IC0xOC41IE0wLjkgNC4xIC0wLjUgOC41IC0wLjkgMTMuMSAtMC4xIDE3LjUgMS42IDIxLjUgNC4xIDI0LjkgNy4zIDI3LjYgMTAuOSAyOS40IDE0LjggMzAuMiAxOC43IDMwLjIgMjIuMyAyOS4yIDI1LjUgMjcuNSAyOC4xIDI1LjEgMzAuMSAyMi4yIDMxLjMgMTkuMSAzMS42IDE1LjggMzEuMiAxMi43IDMwLjIgOS45IDI4LjUgNy40IDI2LjMgNS41IDIzLjkgNC4zIDIxLjMgMy42IDE4LjggMy42IDE2LjQgNC4yIDE0LjMgNS4zIDEyLjcgNi44IDExLjUgOC42IDEwLjggMTAuNSAxMC41IDEyLjQgMTAuOCAxNC4zIDExLjUgMTUuOSAxMi41IDE3LjIgMTMuNyAxOC4yIDE1LjAgMTguOCAxNi40IDE5LjAgMTcuNiAxOC45IDE4LjcgMTguNSBNMC45IDQuMSAtMi4yIDAuNiAtNi4wIC0yLjAgLTEwLjIgLTMuNiAtMTQuNSAtNC4xIC0xOC43IC0zLjYgLTIyLjYgLTIuMiAtMjYuMCAwLjEgLTI4LjcgMy4wIC0zMC41IDYuNCAtMzEuNSAxMC4wIC0zMS42IDEzLjcgLTMwLjkgMTcuMiAtMjkuNCAyMC4zIC0yNy4yIDIyLjggLTI0LjYgMjQuOCAtMjEuNyAyNi4wIC0xOC43IDI2LjUgLTE1LjggMjYuMyAtMTMuMSAyNS40IC0xMC43IDIzLjkgLTguOSAyMi4wIC03LjYgMTkuOCAtNi45IDE3LjQgLTYuOSAxNS4xIC03LjMgMTIuOSAtOC4yIDEwLjkgLTkuNiA5LjQgLTExLjEgOC4yIC0xMi45IDcuNSAtMTQuNiA3LjMgLTE2LjIgNy41IC0xNy43IDguMSAtMTguOSA4LjkgLTE5LjcgMTAuMCAtMjAuMiAxMS4xIC0yMC40IDEyLjMiIGZpbGw9Im5vbmUiIHN0cm9rZT0iI2ZmZiIgc3Ryb2tlLXdpZHRoPSI5IiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4="></a>
  <a href="https://github.com/blackrowan-studio/claude-wake/actions"><img alt="Build" src="https://img.shields.io/github/actions/workflow/status/blackrowan-studio/claude-wake/build.yml?branch=main&label=build&style=flat-square&labelColor=16171b&color=3a3b42&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9Ii0zNyAtMzcgNzMgNzMiPjxwYXRoIGQ9Ik0wLjkgNC4xIDUuNSAzLjEgOS42IDEuMSAxMy4xIC0xLjcgMTUuNyAtNS4yIDE3LjQgLTkuMSAxOC4xIC0xMy4yIDE3LjggLTE3LjMgMTYuNiAtMjEuMCAxNC42IC0yNC4zIDEyLjAgLTI3LjAgOC45IC0yOC45IDUuNSAtMzAuMCAyLjAgLTMwLjIgLTEuMyAtMjkuNyAtNC4yIC0yOC40IC02LjggLTI2LjUgLTguNyAtMjQuMSAtOS45IC0yMS41IC0xMC41IC0xOC43IC0xMC40IC0xNS45IC05LjcgLTEzLjQgLTguNCAtMTEuMiAtNi43IC05LjQgLTQuNyAtOC4yIC0yLjYgLTcuNSAtMC40IC03LjMgMS42IC03LjcgMy40IC04LjQgNC44IC05LjYgNS45IC0xMS4wIDYuNSAtMTIuNSA2LjggLTE0LjAgNi42IC0xNS41IDYuMSAtMTYuNyA1LjQgLTE3LjggNC41IC0xOC41IE0wLjkgNC4xIC0wLjUgOC41IC0wLjkgMTMuMSAtMC4xIDE3LjUgMS42IDIxLjUgNC4xIDI0LjkgNy4zIDI3LjYgMTAuOSAyOS40IDE0LjggMzAuMiAxOC43IDMwLjIgMjIuMyAyOS4yIDI1LjUgMjcuNSAyOC4xIDI1LjEgMzAuMSAyMi4yIDMxLjMgMTkuMSAzMS42IDE1LjggMzEuMiAxMi43IDMwLjIgOS45IDI4LjUgNy40IDI2LjMgNS41IDIzLjkgNC4zIDIxLjMgMy42IDE4LjggMy42IDE2LjQgNC4yIDE0LjMgNS4zIDEyLjcgNi44IDExLjUgOC42IDEwLjggMTAuNSAxMC41IDEyLjQgMTAuOCAxNC4zIDExLjUgMTUuOSAxMi41IDE3LjIgMTMuNyAxOC4yIDE1LjAgMTguOCAxNi40IDE5LjAgMTcuNiAxOC45IDE4LjcgMTguNSBNMC45IDQuMSAtMi4yIDAuNiAtNi4wIC0yLjAgLTEwLjIgLTMuNiAtMTQuNSAtNC4xIC0xOC43IC0zLjYgLTIyLjYgLTIuMiAtMjYuMCAwLjEgLTI4LjcgMy4wIC0zMC41IDYuNCAtMzEuNSAxMC4wIC0zMS42IDEzLjcgLTMwLjkgMTcuMiAtMjkuNCAyMC4zIC0yNy4yIDIyLjggLTI0LjYgMjQuOCAtMjEuNyAyNi4wIC0xOC43IDI2LjUgLTE1LjggMjYuMyAtMTMuMSAyNS40IC0xMC43IDIzLjkgLTguOSAyMi4wIC03LjYgMTkuOCAtNi45IDE3LjQgLTYuOSAxNS4xIC03LjMgMTIuOSAtOC4yIDEwLjkgLTkuNiA5LjQgLTExLjEgOC4yIC0xMi45IDcuNSAtMTQuNiA3LjMgLTE2LjIgNy41IC0xNy43IDguMSAtMTguOSA4LjkgLTE5LjcgMTAuMCAtMjAuMiAxMS4xIC0yMC40IDEyLjMiIGZpbGw9Im5vbmUiIHN0cm9rZT0iI2ZmZiIgc3Ryb2tlLXdpZHRoPSI5IiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4="></a>
  <img alt="Windows 10 and 11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-3a3b42?style=flat-square&labelColor=16171b&color=3a3b42&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9Ii0zNyAtMzcgNzMgNzMiPjxwYXRoIGQ9Ik0wLjkgNC4xIDUuNSAzLjEgOS42IDEuMSAxMy4xIC0xLjcgMTUuNyAtNS4yIDE3LjQgLTkuMSAxOC4xIC0xMy4yIDE3LjggLTE3LjMgMTYuNiAtMjEuMCAxNC42IC0yNC4zIDEyLjAgLTI3LjAgOC45IC0yOC45IDUuNSAtMzAuMCAyLjAgLTMwLjIgLTEuMyAtMjkuNyAtNC4yIC0yOC40IC02LjggLTI2LjUgLTguNyAtMjQuMSAtOS45IC0yMS41IC0xMC41IC0xOC43IC0xMC40IC0xNS45IC05LjcgLTEzLjQgLTguNCAtMTEuMiAtNi43IC05LjQgLTQuNyAtOC4yIC0yLjYgLTcuNSAtMC40IC03LjMgMS42IC03LjcgMy40IC04LjQgNC44IC05LjYgNS45IC0xMS4wIDYuNSAtMTIuNSA2LjggLTE0LjAgNi42IC0xNS41IDYuMSAtMTYuNyA1LjQgLTE3LjggNC41IC0xOC41IE0wLjkgNC4xIC0wLjUgOC41IC0wLjkgMTMuMSAtMC4xIDE3LjUgMS42IDIxLjUgNC4xIDI0LjkgNy4zIDI3LjYgMTAuOSAyOS40IDE0LjggMzAuMiAxOC43IDMwLjIgMjIuMyAyOS4yIDI1LjUgMjcuNSAyOC4xIDI1LjEgMzAuMSAyMi4yIDMxLjMgMTkuMSAzMS42IDE1LjggMzEuMiAxMi43IDMwLjIgOS45IDI4LjUgNy40IDI2LjMgNS41IDIzLjkgNC4zIDIxLjMgMy42IDE4LjggMy42IDE2LjQgNC4yIDE0LjMgNS4zIDEyLjcgNi44IDExLjUgOC42IDEwLjggMTAuNSAxMC41IDEyLjQgMTAuOCAxNC4zIDExLjUgMTUuOSAxMi41IDE3LjIgMTMuNyAxOC4yIDE1LjAgMTguOCAxNi40IDE5LjAgMTcuNiAxOC45IDE4LjcgMTguNSBNMC45IDQuMSAtMi4yIDAuNiAtNi4wIC0yLjAgLTEwLjIgLTMuNiAtMTQuNSAtNC4xIC0xOC43IC0zLjYgLTIyLjYgLTIuMiAtMjYuMCAwLjEgLTI4LjcgMy4wIC0zMC41IDYuNCAtMzEuNSAxMC4wIC0zMS42IDEzLjcgLTMwLjkgMTcuMiAtMjkuNCAyMC4zIC0yNy4yIDIyLjggLTI0LjYgMjQuOCAtMjEuNyAyNi4wIC0xOC43IDI2LjUgLTE1LjggMjYuMyAtMTMuMSAyNS40IC0xMC43IDIzLjkgLTguOSAyMi4wIC03LjYgMTkuOCAtNi45IDE3LjQgLTYuOSAxNS4xIC03LjMgMTIuOSAtOC4yIDEwLjkgLTkuNiA5LjQgLTExLjEgOC4yIC0xMi45IDcuNSAtMTQuNiA3LjMgLTE2LjIgNy41IC0xNy43IDguMSAtMTguOSA4LjkgLTE5LjcgMTAuMCAtMjAuMiAxMS4xIC0yMC40IDEyLjMiIGZpbGw9Im5vbmUiIHN0cm9rZT0iI2ZmZiIgc3Ryb2tlLXdpZHRoPSI5IiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4=">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-3a3b42?style=flat-square&labelColor=16171b&color=3a3b42&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9Ii0zNyAtMzcgNzMgNzMiPjxwYXRoIGQ9Ik0wLjkgNC4xIDUuNSAzLjEgOS42IDEuMSAxMy4xIC0xLjcgMTUuNyAtNS4yIDE3LjQgLTkuMSAxOC4xIC0xMy4yIDE3LjggLTE3LjMgMTYuNiAtMjEuMCAxNC42IC0yNC4zIDEyLjAgLTI3LjAgOC45IC0yOC45IDUuNSAtMzAuMCAyLjAgLTMwLjIgLTEuMyAtMjkuNyAtNC4yIC0yOC40IC02LjggLTI2LjUgLTguNyAtMjQuMSAtOS45IC0yMS41IC0xMC41IC0xOC43IC0xMC40IC0xNS45IC05LjcgLTEzLjQgLTguNCAtMTEuMiAtNi43IC05LjQgLTQuNyAtOC4yIC0yLjYgLTcuNSAtMC40IC03LjMgMS42IC03LjcgMy40IC04LjQgNC44IC05LjYgNS45IC0xMS4wIDYuNSAtMTIuNSA2LjggLTE0LjAgNi42IC0xNS41IDYuMSAtMTYuNyA1LjQgLTE3LjggNC41IC0xOC41IE0wLjkgNC4xIC0wLjUgOC41IC0wLjkgMTMuMSAtMC4xIDE3LjUgMS42IDIxLjUgNC4xIDI0LjkgNy4zIDI3LjYgMTAuOSAyOS40IDE0LjggMzAuMiAxOC43IDMwLjIgMjIuMyAyOS4yIDI1LjUgMjcuNSAyOC4xIDI1LjEgMzAuMSAyMi4yIDMxLjMgMTkuMSAzMS42IDE1LjggMzEuMiAxMi43IDMwLjIgOS45IDI4LjUgNy40IDI2LjMgNS41IDIzLjkgNC4zIDIxLjMgMy42IDE4LjggMy42IDE2LjQgNC4yIDE0LjMgNS4zIDEyLjcgNi44IDExLjUgOC42IDEwLjggMTAuNSAxMC41IDEyLjQgMTAuOCAxNC4zIDExLjUgMTUuOSAxMi41IDE3LjIgMTMuNyAxOC4yIDE1LjAgMTguOCAxNi40IDE5LjAgMTcuNiAxOC45IDE4LjcgMTguNSBNMC45IDQuMSAtMi4yIDAuNiAtNi4wIC0yLjAgLTEwLjIgLTMuNiAtMTQuNSAtNC4xIC0xOC43IC0zLjYgLTIyLjYgLTIuMiAtMjYuMCAwLjEgLTI4LjcgMy4wIC0zMC41IDYuNCAtMzEuNSAxMC4wIC0zMS42IDEzLjcgLTMwLjkgMTcuMiAtMjkuNCAyMC4zIC0yNy4yIDIyLjggLTI0LjYgMjQuOCAtMjEuNyAyNi4wIC0xOC43IDI2LjUgLTE1LjggMjYuMyAtMTMuMSAyNS40IC0xMC43IDIzLjkgLTguOSAyMi4wIC03LjYgMTkuOCAtNi45IDE3LjQgLTYuOSAxNS4xIC03LjMgMTIuOSAtOC4yIDEwLjkgLTkuNiA5LjQgLTExLjEgOC4yIC0xMi45IDcuNSAtMTQuNiA3LjMgLTE2LjIgNy41IC0xNy43IDguMSAtMTguOSA4LjkgLTE5LjcgMTAuMCAtMjAuMiAxMS4xIC0yMC40IDEyLjMiIGZpbGw9Im5vbmUiIHN0cm9rZT0iI2ZmZiIgc3Ryb2tlLXdpZHRoPSI5IiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4="></a>
</p>

<p align="center">
  <a href="https://github.com/blackrowan-studio/claude-wake/releases/latest"><b>Download for Windows</b></a> &nbsp;·&nbsp;
  <a href="docs/GUIDE.md">Guide</a> &nbsp;·&nbsp;
  <a href="CHANGELOG.md">What's new</a> &nbsp;·&nbsp;
  <a href="https://github.com/blackrowan-studio/claude-wake/issues/new/choose">Report a problem</a>
</p>

> This is a free community tool. It is NOT made or supported by Anthropic.

**Who it's for:** anyone who uses the Claude desktop app on Windows and wants it hands-free. At an architecture or engineering firm, that means asking Claude a question without leaving Revit, Bluebeam or a markup. It runs entirely on the PC and needs no admin rights.

<p align="center"><img src="docs/images/celtic/divider.svg" alt="" width="420"></p>

Claude Wake sits by the clock and listens for a few short phrases. Speech is recognized **on your PC** with the open-source [Vosk](https://alphacephei.com/vosk/) engine, so nothing you say is sent anywhere by Claude Wake. Only when it starts Claude's own voice mode does Claude take over.

<p align="center"><img src="docs/images/hey-claude.png" alt="The Claude app's message box in voice mode, showing Listening..." width="720"></p>

<p align="center"><i>Say "Hey Claude" and the Claude app starts listening. No clicking, no typing.</i></p>

| Say | What happens |
|---|---|
| **"Hey Claude"** (or "Hello Claude", "Hi Claude") | Brings Claude to the front — starting it if needed — and presses its voice mode button |
| **"Claude, new chat"** (during a voice call) | Ends the call, opens a new chat and starts voice mode again |
| **"Hey switch"** | Switches Claude accounts — only if [Claude Account Switcher](https://github.com/blackrowan-studio/claude-account-switcher) is installed, and you can turn it off |

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> Download and install

**Needs:** Windows 10 or 11, a microphone, the Claude desktop app from [claude.ai/download](https://claude.ai/download), and an internet connection during setup.

> **Use a headset with a microphone.** A headset (headphones and mic together) is the recommended and supported way to use Claude Wake, and it's how it has been tested. With a laptop's built-in microphone and speakers it may work, but it hasn't been tested: Claude's spoken replies come out of the speakers and can be picked up by the microphone.

1. **[Download the latest release](https://github.com/blackrowan-studio/claude-wake/releases/latest)** — the file is called ``ClaudeWake-Setup-<version>.exe``.
2. Run it and click through (Windows will show two safety prompts — [see below](#windows-will-warn-you-twice--thats-normal)). Setup downloads the speech model (about 40 MB) from the official Vosk site and checks it.
3. Done. Claude Wake starts right away and every time you sign in to Windows. Say **"Hey Claude"**.

<img src="docs/images/setup-finish.png" alt="The last page of Claude Wake setup, with Start Claude Wake now ticked" width="480">

No Python, no scripts, no command prompt, no admin rights.

### Windows will warn you twice — that's normal

Claude Wake is new and free, so it isn't code-signed (signing certificates cost hundreds of dollars a year), and not many people have downloaded it yet. Microsoft Defender SmartScreen warns about any file like that. **The warnings don't mean anything was found wrong with the file** — only that Windows hasn't seen it often. You'll usually see two prompts:

**1. While downloading, in Microsoft Edge:** *"`ClaudeWake-Setup-<version>.exe` isn't commonly downloaded. Make sure you trust `ClaudeWake-Setup-<version>.exe` before you open it."*
In Edge's Downloads panel, point at the file, click **…** (More actions) → **Keep** → **Show more** → **Keep anyway**. Other browsers often download it without asking.

**2. When you run it:** *"Windows protected your PC."*
Click **More info** → **Run anyway**.

<img src="docs/images/smartscreen-steps.png" alt="Windows protected your PC: click More info, then Run anyway" width="720">

These warnings fade as more people download each release. Each new version is a new file, so they can come back for a while after a release. Updates installed from inside the app usually don't show them, because the app downloads and checks the file itself.

**Want to check it's safe yourself?** All the source is in this repository. Paste it into any AI assistant (or have someone you trust read it) and ask what it does. Every installer on the Releases page is built from this source by GitHub itself — see [the build workflow](.github/workflows/build.yml) and each release's build log.

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> The tray icon

Right-click the microphone icon by the clock (look under the **^** arrow):

<p>
  <img src="docs/images/tray-menu.png" alt="Claude Wake's tray menu while listening" height="260">
  &nbsp;&nbsp;
  <img src="docs/images/tray-menu-paused.png" alt="Claude Wake's tray menu while paused; the tray icon is grey" height="260">
</p>

*Left: listening. Right: paused — the icon by the clock turns grey.*

- **Pause listening** — the microphone is closed until you turn it back on (remembered across restarts).
- **"Hey switch" voice command** — on/off; only shown when Claude Account Switcher is installed.
- **Settings…** — wake phrases, voice mode or dictation, microphone, **sensitivity**, wake sound, update checks.
- **Test: press Claude's voice button now** — checks it can find the button, without saying anything.
- **Calibrate voice button…** — only if "Hey Claude" opens Claude but doesn't start voice mode.
- **Check for updates**, **What's new**, **View log**, **Exit**.

<img src="docs/images/settings.png" alt="Claude Wake settings: wake phrases, voice mode or dictation, microphone, sensitivity, wake sound, updates" width="420">

**Sensitivity:** if it starts by itself when nobody said the phrase, move the slider toward *Stricter*. If you often have to repeat yourself, move it toward *Looser*.

**Wake sound:** a short beep by default. Pick any Windows sound, your own WAV file, or none.

Full guide, with how each feature works and why it's there: **[docs/GUIDE.md](docs/GUIDE.md)**.
What changed in each version: **[CHANGELOG.md](CHANGELOG.md)** (also tray menu → *What's new*).

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> Security and privacy

- Listening and recognition happen on your PC. Claude Wake sends nothing you say anywhere.
- It only goes online to download the speech model (once) and, if you leave it on, to check GitHub for updates once a day.
- The log records commands it acted on, not everything it hears — unless you turn on *Detailed logging* in Settings for a bug report.
- **Pause listening** closes the microphone completely.
- Updates are installed only if they match the SHA-256 digest GitHub publishes, and every installer is built from this source by GitHub Actions.

To report a security problem privately, see [SECURITY.md](SECURITY.md).

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> For IT and firms

- **Per user, no admin rights.** Installs to `%LOCALAPPDATA%\Programs\Claude Wake`; deploy in the user's context.
- **Silent install:** `ClaudeWake-Setup-<version>.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART`
- **Network:** `alphacephei.com` once for the speech model, and GitHub once a day for update checks, which you can turn off. No audio or usage data leaves the PC.
- **Intune** settings, detection rule, silent uninstall and everything it touches: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> Updates

Claude Wake checks this repository's Releases page once a day and never installs anything without your click: **Update now**, **Postpone 1–30 days**, or **Skip** a version. An update is downloaded only from this repository over HTTPS and run only if it matches the SHA-256 checksum GitHub publishes for it.

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> Uninstall

Start menu → **Claude Wake** → **Uninstall Claude Wake** (or Windows Settings → Apps). It removes the app, its settings, its log and the speech model.

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> FAQ

**Is it safe to use on a work PC?** It runs as your Windows user, needs no admin rights and collects nothing. Check with your IT team first; [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) lists everything it touches.

**Does it send what I say anywhere?** No. Speech is recognized on your PC. Only when Claude's own voice mode starts does the Claude app take over.

**Why does Windows warn when I install it?** The installer isn't code-signed. See [Windows will warn you twice](#windows-will-warn-you-twice--thats-normal).

**What if a Claude update moves the voice button?** Use **Calibrate voice button…** in the tray menu to show Claude Wake where it is, and [report it](https://github.com/blackrowan-studio/claude-wake/issues/new/choose) so the next version handles it.

**Can I use my laptop's built-in microphone and speakers?** It may work, but it hasn't been tested. A headset with a microphone is the recommended and supported setup, because it keeps Claude's spoken replies out of the microphone.

**Is it made by Anthropic?** No. It's a free community tool by Blackrowan Studio.

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> Tested with

| | |
|---|---|
| Windows 11 | Tested, December 2026 |
| Windows 10 | Should work; not tested yet |
| Headset with microphone | Tested and recommended (HyperX Cloud Alpha) |
| Built-in microphone and speakers | Not tested; may work |
| Claude desktop app | Claude for Windows 18.57950.2, December 2026 |

If you run it somewhere else, [tell us how it went](CONTRIBUTING.md).

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> Problems? Report them in two clicks

1. If you can, turn on **Detailed logging** first (tray → **Settings…** → **Detailed logging (for bug reports)** → **Save**) and make the problem happen again. It adds extra detail to the log; turn it off afterwards.
2. Right-click the tray icon → **Report a problem…** and choose:
   - **Email it**: opens an email to **blackrowan.studio@gmail.com** with the address, subject and a short form filled in. With classic Outlook the report is already attached. With anything else (new Outlook, Gmail in a browser) a folder window opens with the report selected, so you drag it into the email. Windows doesn't let other apps attach files in new Outlook.
   - **Open on GitHub**: opens the issue form, with the report ready to drag in.
   - **Just save the file**: puts it on your Desktop.

**What's in the report:** one text file with Claude Wake's version, your Windows version, its status and settings, and its recent log. It never includes passwords or sign-ins, and your Windows user name, PC name and email addresses are blanked out. Web addresses are cut to just the site name, since a full link can hold private pages or sign-in codes. Open it and read it before you send it if you like.

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> How it was built

Claude Wake is real, shipped software built with AI, with a person in charge of every decision.

- **Who did what.** Noel Mabry wrote the requirements and the build specs, made every design and release decision, and tested each build on a real Windows PC. Claude, Anthropic's AI assistant, wrote most of the code and documentation from those specs.
- **Decisions that came from testing:**
  - Speech is recognized on the PC with an offline engine, so no audio leaves it. That was chosen over cloud speech services for privacy.
  - At first, listening for a short list of phrases forced everyday talk ("explain both of those") onto the nearest command, which once switched accounts by accident. Listening for any English fixed that but couldn't recognize the word "Claude". Testing settled on the phrase list plus an "anything else" catch-all, which stops the accidental triggers and still hears "Hey Claude".
  - Bug reports blank out user names, emails and full web addresses, after a test report showed private links in a log.
- **How each release ships.** Every change is built by GitHub Actions from this source, test-installed on Windows, and recorded in the [changelog](CHANGELOG.md) with what it fixes and why.

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> Support

Claude Wake is free, and always will be. If it's useful to you, you can help keep it maintained by **[sponsoring the project on GitHub](https://github.com/sponsors/TheRealBlackrowan)**. Thank you!

<p align="center"><img src="docs/images/celtic/divider.svg" alt="" width="420"></p>

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> About

Claude Wake is a [Blackrowan Studio](https://github.com/blackrowan-studio) project, designed and directed by **Noel Mabry** and built with AI assistance (developed in collaboration with Claude). All design, feature and release decisions are the author's.

Speech recognition: [Vosk](https://github.com/alphacep/vosk-api) and its `vosk-model-small-en-us-0.15` model (Apache 2.0), downloaded during setup. "Claude" and "Anthropic" are trademarks of Anthropic, PBC. This project isn't affiliated with or endorsed by Anthropic.

## <img src="docs/images/celtic/mark.svg" alt="" width="20" height="20"> License

[MIT](LICENSE) — free to use, copy, modify and share.

<p align="center">
  <a href="https://github.com/blackrowan-studio"><img src="docs/images/celtic/blackrowan.png" alt="Blackrowan Studio" width="56"></a><br>
  <sub>A <a href="https://github.com/blackrowan-studio">Blackrowan Studio</a> project · Free and open source · Not made or supported by Anthropic</sub>
</p>
