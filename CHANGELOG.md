# Claude Wake - changelog

A running record of every release: the version, the date it was released
(YYYY-MM-DD), what changed, what each change fixed and why it was done.
Newest first. This file ships with every version and opens from the tray
menu > "What's new". A release can't be built unless its version has a
dated entry here.


## v1.0.1  (2026-12-10)

- NEW: Report a problem... in the tray menu. It makes one text file on your
  Desktop with Claude Wake's version, settings, microphones and recent log,
  and then either opens an email to blackrowan.studio@gmail.com, opens the
  GitHub issue form, or just saves the file. Your Windows user name, PC name
  and email addresses are blanked out of the file first, and web addresses
  are cut to the site name (a full link can hold sign-in codes).
  With classic Outlook, the email opens with the report already attached.
  With anything else (new Outlook, Gmail in a browser), the email opens with
  the address, subject and message filled in, and a folder window shows the
  report file to drag in. (Other apps can't attach files in new Outlook.)
  FIXES: reporting a problem meant finding the log and working out what to
  send and where.
- CHANGED: Settings > "Log everything heard" is now "Detailed logging (for
  bug reports)", with a note explaining what it's for. It also logs your
  Windows version and settings at start-up.


## v1.0.0  (2026-12-09)

First public release. Before this, Claude Wake was a Python script you ran
yourself.

- NEW: One setup program (ClaudeWake-Setup-1.0.0.exe) from the GitHub
  Releases page.
  FIXES: setting up meant installing Python, running setup.bat to install
  libraries, and starting the script from start.bat or a .vbs file. Now
  everything is in one installer: no Python, no scripts, no admin rights.
  It adds a Start menu entry, starts with Windows, and has an uninstaller.
- NEW: The speech model is downloaded during setup from the official Vosk
  site and checked against its SHA-256, instead of being placed by hand. If
  setup can't download it, the app downloads (and checks) it on first start.
  WHY: keeps the download small without making anyone fetch files manually.
- NEW: Tray icon with Pause listening, Settings, Test, Calibrate, Check for
  updates, What's new, View log and Exit.
  FIXES: stopping it meant ending pythonw.exe in Task Manager, and
  calibrating or testing meant typing commands in a Command Prompt.
- NEW: Settings window: wake phrases, voice mode or dictation, microphone,
  sensitivity, wake sound, update checks.
  FIXES: every setting had to be edited inside the script.
- NEW: Sensitivity slider (Settings).
  FIXES: detection was too strict for some voices and microphones (it could
  take several tries), and too loose in other rooms. Now you choose.
- NEW: "Pause listening" in the tray menu closes the microphone until you
  turn it back on.
- NEW: Wake sound choice: the short beep (default), any Windows sound, your
  own WAV file, or none. No sound files are shipped.
- NEW: "Hey switch" on/off in the tray menu and Settings, remembered across
  restarts. It only appears when Claude Account Switcher is installed, and
  presses whatever shortcut the switcher is set to.
  WHY: lets you turn off voice switching if it misfires while the rest of
  Claude Wake keeps working.
- FIX: An account switch fired during a voice call when the word "switcher"
  was said.
  FIXES: the switch command matched "switch" at the start of a longer word.
  "Hey switch" now has to be the whole thing said - nothing before or after.
- FIX: The switch fired on ordinary speech ("explain both of those") with no
  trigger word said.
  FIXES: the recognizer's list of phrases had no "anything else" entry, so any
  speech was forced onto the nearest phrase. The list now ends with a catch-all
  that takes ordinary talk, a command only counts when every word was heard
  clearly (the Sensitivity setting), and switching needs a clearer match than
  waking. (A full-vocabulary recognizer was tried first, but the small speech
  model can't spell "Claude" from open speech - it heard "a club".)
- FIX: Claude's own voice could trigger a wake phrase.
  FIXES: anything heard while the Claude app is playing sound is now ignored.
- FIX: A double "switch" could start two account switches in a row.
  FIXES: a second "switch" within 10 seconds is ignored (Claude Account
  Switcher 1.4 also ignores repeated requests on its side).
- KEPT: the fix for slow wake detection after a call ends (audio that
  queued up while a command ran is dropped, so listening starts fresh).
- CHANGE: Everything it heard is no longer written to the log by default;
  turn on "Log everything heard" in Settings for troubleshooting.
- CHANGE: Settings, calibration and the log live in %LOCALAPPDATA%\ClaudeWake.
- CHANGE: Also starts Claude when it was installed from the Microsoft Store
  or the newer Windows installer, not only the older per-user install.
