# Deploying Claude Wake (for IT and firms)

Claude Wake installs per user, with no admin rights, using a standard [Inno Setup](https://jrsoftware.org/isinfo.php) installer. This page is for IT teams and MSPs rolling it out to more than one PC.

> **Tested so far:** interactive installs on Windows 11. Silent install follows Inno Setup's standard switches but hasn't yet been tested through Intune or another RMM. If you deploy it that way, please [open an issue](https://github.com/blackrowan-studio/claude-wake/issues/new/choose) with how it went.

## Requirements

- Windows 10 or 11, 64-bit
- The [Claude desktop app](https://claude.ai/download), installed for the same user
- A headset with a microphone (the recommended and supported setup; built-in microphones and speakers haven't been tested), with **Settings > Privacy & security > Microphone > Let desktop apps access your microphone** turned on
- Internet access to `alphacephei.com` during setup (for the speech model) and to `github.com` / `api.github.com` (for update checks, optional)

## Silent install

Download `ClaudeWake-Setup-<version>.exe` from the [Releases page](https://github.com/blackrowan-studio/claude-wake/releases/latest) and run it **in the user's context** (not as SYSTEM):

```
ClaudeWake-Setup-1.0.0.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG="%TEMP%\ClaudeWake-setup.log"
```

| Switch | What it does |
|---|---|
| `/VERYSILENT` | No wizard and no progress window |
| `/SUPPRESSMSGBOXES` | Answers any message box with its default |
| `/NORESTART` | Never restarts Windows (Claude Wake doesn't need a restart) |
| `/LOG="path"` | Writes Inno Setup's install log to that file |

What happens:

- Files go to `%LOCALAPPDATA%\Programs\Claude Wake`.
- The speech model (about 40 MB) is downloaded from `alphacephei.com` and checked against its SHA-256. If the download fails, setup carries on and Claude Wake downloads the model itself the first time it starts.
- Claude Wake starts when setup finishes, and at every Windows sign-in.
- Running a newer installer over an older one upgrades it and keeps the user's settings. Setup closes Claude Wake first if it's running.

**SmartScreen:** the installer isn't code-signed, so Windows SmartScreen warns when a user runs it by hand. Silent deployment through your RMM normally isn't affected. To allow it in Defender or WDAC, use the file's SHA-256, shown next to each file on the Releases page.

## Intune (Win32 app)

| Setting | Value |
|---|---|
| Install command | `ClaudeWake-Setup-1.0.0.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART` |
| Uninstall command | `"%LOCALAPPDATA%\Programs\Claude Wake\unins000.exe" /VERYSILENT /SUPPRESSMSGBOXES /NORESTART` |
| Install behavior | **User** |
| Detection rule | File exists: `%LOCALAPPDATA%\Programs\Claude Wake\ClaudeWake.exe` |

Package the installer with the Microsoft Win32 Content Prep Tool as usual. Not in WinGet yet.

## Turning off update checks

Claude Wake checks GitHub once a day for a newer release and asks the user before installing it. On managed PCs you may want to update through your own tools instead:

- **Per user:** tray icon > **Settings…** > untick **Check for updates automatically (once a day)**, then **Save**.
- **By file:** in `%LOCALAPPDATA%\ClaudeWake\settings.json`, set `"update_checks": false`, then restart Claude Wake.

## What it touches

| Where | What |
|---|---|
| `%LOCALAPPDATA%\Programs\Claude Wake` | The program |
| `%LOCALAPPDATA%\ClaudeWake` | `settings.json`, the log (`claude-wake.log`, capped at about 1.5 MB) and the speech model |
| Start menu > Claude Wake | Claude Wake and its uninstaller |
| The user's Startup folder | A shortcut, so it starts at sign-in |
| `HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall` | The standard uninstall entry (Windows Settings > Apps) |

**Network:** `alphacephei.com` once, for the speech model; `api.github.com` and `github.com` once a day for update checks (can be turned off). Nothing else. No audio, transcripts or usage data are sent anywhere.

**Microphone:** open while Claude Wake is listening; closed completely while **Pause listening** is on. Recognition runs on the PC.

**What it controls:** it brings the Claude desktop app to the front and clicks its voice mode button. If Claude Account Switcher is installed, "Hey switch" presses the switcher's hotkey. It doesn't read or change Claude's data.

## Uninstall

Windows Settings > Apps > **Claude Wake** > Uninstall, or silently:

```
"%LOCALAPPDATA%\Programs\Claude Wake\unins000.exe" /VERYSILENT /SUPPRESSMSGBOXES /NORESTART
```

This removes the program, its shortcuts and `%LOCALAPPDATA%\ClaudeWake` (settings, log and speech model).
