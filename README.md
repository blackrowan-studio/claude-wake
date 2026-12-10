<p align="center">
  <img src="docs/images/banner.png" alt="Claude Wake: Say Hey Claude, start talking. A Blackrowan Studio project." width="100%">
</p>

<h1 align="center">Claude Wake</h1>

<p align="center"><b>A free wake word for the Claude desktop app on Windows: it opens Claude and starts voice mode, hands-free.</b></p>

<p align="center">
  <a href="https://github.com/blackrowan-studio/claude-wake/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/blackrowan-studio/claude-wake?style=for-the-badge&label=release&color=c42824"></a>
  <a href="https://github.com/blackrowan-studio/claude-wake/releases"><img alt="Downloads" src="https://img.shields.io/github/downloads/blackrowan-studio/claude-wake/total?style=for-the-badge&color=3a3b42"></a>
  <a href="https://github.com/blackrowan-studio/claude-wake/actions"><img alt="Build" src="https://img.shields.io/github/actions/workflow/status/blackrowan-studio/claude-wake/build.yml?branch=main&style=for-the-badge&label=build"></a>
  <a href="#-download-and-install"><img alt="Windows 10 and 11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?style=for-the-badge"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-c9a249?style=for-the-badge"></a>
  <a href="https://github.com/sponsors/TheRealBlackrowan"><img alt="Sponsor" src="https://img.shields.io/badge/%E2%99%A5%20Sponsor-TheRealBlackrowan-ec6cb9?logo=githubsponsors&logoColor=white&style=for-the-badge"></a>
</p>

<p align="center">
  <a href="https://github.com/blackrowan-studio/claude-wake/releases/latest"><b>⬇ Download for Windows</b></a> &nbsp;·&nbsp;
  <a href="docs/GUIDE.md">Guide</a> &nbsp;·&nbsp;
  <a href="CHANGELOG.md">What's new</a> &nbsp;·&nbsp;
  <a href="https://github.com/blackrowan-studio/claude-wake/issues/new/choose">Report a problem</a>
</p>

> This is a free community tool. It is NOT made or supported by Anthropic.

**Who it's for:** anyone who uses the Claude desktop app on Windows and wants it hands-free. At an architecture or engineering firm, that means asking Claude a question without leaving Revit, Bluebeam or a markup. It runs entirely on the PC, needs no admin rights, and IT can deploy it like any other per-user app.

---

Claude Wake sits by the clock and listens for a few short phrases. Speech is recognized **on your PC** with the open-source [Vosk](https://alphacephei.com/vosk/) engine, so nothing you say is sent anywhere by Claude Wake. Only when it starts Claude's own voice mode does Claude take over.

| Say | What happens |
|---|---|
| **"Hey Claude"** (or "Hello Claude", "Hi Claude") | Brings Claude to the front — starting it if needed — and presses its voice mode button |
| **"Claude, new chat"** (during a voice call) | Ends the call, opens a new chat and starts voice mode again |
| **"Hey switch"** | Switches Claude accounts — only if [Claude Account Switcher](https://github.com/TheRealBlackrowan/claude-account-switcher) is installed, and you can turn it off |

## ⬇ Download and install

**Needs:** Windows 10 or 11, a microphone, the Claude desktop app from [claude.ai/download](https://claude.ai/download), and an internet connection during setup.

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

## ✦ The tray icon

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

## Privacy

- Listening and recognition happen on your PC. Claude Wake sends nothing you say anywhere.
- It only goes online to download the speech model (once) and, if you leave it on, to check GitHub for updates once a day.
- The log records commands it acted on, not everything it hears — unless you turn on *Log everything heard* in Settings for troubleshooting.
- **Pause listening** closes the microphone completely.

## Updates

Claude Wake checks this repository's Releases page once a day and never installs anything without your click: **Update now**, **Postpone 1–30 days**, or **Skip** a version. An update is downloaded only from this repository over HTTPS and run only if it matches the SHA-256 checksum GitHub publishes for it.

## Uninstall

Start menu → **Claude Wake** → **Uninstall Claude Wake** (or Windows Settings → Apps). It removes the app, its settings, its log and the speech model.

## Problems?

Tray → **View log** shows what Claude Wake heard and did. [Open an issue](https://github.com/blackrowan-studio/claude-wake/issues) and describe what happened, with the relevant part of the log.

## ♥ Support

Claude Wake is free, and always will be. If it's useful to you, you can help keep it maintained by **[sponsoring the project on GitHub](https://github.com/sponsors/TheRealBlackrowan)**. Thank you!

## About

Claude Wake is a [Blackrowan Studio](https://github.com/blackrowan-studio) project, designed and directed by **Noel Mabry** and built with AI assistance (developed in collaboration with Claude). All design, feature and release decisions are the author's.

Speech recognition: [Vosk](https://github.com/alphacep/vosk-api) and its `vosk-model-small-en-us-0.15` model (Apache 2.0), downloaded during setup. "Claude" and "Anthropic" are trademarks of Anthropic, PBC. This project isn't affiliated with or endorsed by Anthropic.

## License

[MIT](LICENSE) — free to use, copy, modify and share.
