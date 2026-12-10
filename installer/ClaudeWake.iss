; Claude Wake - setup program
; Built by .github/workflows/build.yml with Inno Setup 6, after PyInstaller has made dist\ClaudeWake:
;   ISCC.exe /DAppVersion=1.0.0 installer\ClaudeWake.iss
; Installs for the current Windows user only (no admin rights). The speech model is downloaded during
; setup from the official Vosk site and checked against its SHA-256, so the setup file itself stays small.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#define RepoUrl "https://github.com/blackrowan-studio/claude-wake"
#define ModelName "vosk-model-small-en-us-0.15"
#define ModelUrl "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
#define ModelSha256 "30f26242c4eb449f948e42cb302dd7a686cb29a3423a8367f99ff41780942498"

[Setup]
AppId={{9064FC4E-81DC-4997-9AB8-5AA3ABE70FBE}
AppName=Claude Wake
AppVersion={#AppVersion}
AppVerName=Claude Wake {#AppVersion}
AppPublisher=Blackrowan Studio (free community tool, not made by Anthropic)
AppPublisherURL={#RepoUrl}
AppSupportURL={#RepoUrl}/issues
AppUpdatesURL={#RepoUrl}/releases
DefaultDirName={localappdata}\Programs\Claude Wake
DisableDirPage=yes
DisableProgramGroupPage=yes
UsePreviousAppDir=no
PrivilegesRequired=lowest
OutputDir=Output
OutputBaseFilename=ClaudeWake-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
WizardImageFile=images\wizard-large-100.bmp,images\wizard-large-150.bmp,images\wizard-large-200.bmp
WizardSmallImageFile=images\wizard-small-100.bmp,images\wizard-small-150.bmp,images\wizard-small-200.bmp
SetupIconFile=..\assets\claude-wake.ico
UninstallDisplayIcon={app}\ClaudeWake.exe
UninstallDisplayName=Claude Wake
; If Claude Wake is running, setup closes it for you (Windows Restart Manager).
CloseApplications=force
CloseApplicationsFilter=*.exe,*.dll,*.pyd
; The [Run] entry below starts it again, so Restart Manager doesn't have to.
RestartApplications=no
SetupLogging=yes

[Files]
Source: "..\dist\ClaudeWake\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\CHANGELOG.md"; DestDir: "{app}"; DestName: "CHANGELOG.txt"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; DestName: "LICENSE.txt"; Flags: ignoreversion

[Icons]
Name: "{userprograms}\Claude Wake\Claude Wake"; Filename: "{app}\ClaudeWake.exe"
Name: "{userprograms}\Claude Wake\Uninstall Claude Wake"; Filename: "{uninstallexe}"
; Starts at Windows sign-in, in the background (tray icon only).
Name: "{userstartup}\Claude Wake"; Filename: "{app}\ClaudeWake.exe"

[Run]
; Also runs after a silent update, so Claude Wake comes back by itself.
Filename: "{app}\ClaudeWake.exe"; Description: "Start Claude Wake now"; Flags: nowait postinstall

[UninstallRun]
; Stop Claude Wake first so its files can be removed.
Filename: "{sys}\taskkill.exe"; Parameters: "/F /IM ClaudeWake.exe"; Flags: runhidden; RunOnceId: "StopClaudeWake"

[UninstallDelete]
; Settings, log and the downloaded speech model.
Type: filesandordirs; Name: "{localappdata}\ClaudeWake"

[Code]
var
  DownloadPage: TDownloadWizardPage;
  ModelDownloaded: Boolean;

function ModelPresent: Boolean;
begin
  Result := FileExists(ExpandConstant('{localappdata}\ClaudeWake\{#ModelName}\am\final.mdl'));
end;

procedure InitializeWizard;
begin
  DownloadPage := CreateDownloadPage('Downloading the speech model',
    'Claude Wake recognizes speech on this PC. Setup is downloading its English speech model (about 40 MB).', nil);
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if (CurPageID = wpReady) and not ModelPresent then begin
    DownloadPage.Clear;
    // Downloaded to {tmp} and checked against its SHA-256; a file that doesn't match is refused.
    DownloadPage.Add('{#ModelUrl}', 'speech-model.zip', '{#ModelSha256}');
    DownloadPage.Show;
    try
      try
        DownloadPage.Download;
        ModelDownloaded := True;
      except
        Log('Model download failed or was cancelled: ' + GetExceptionMessage);
        // Not fatal: Claude Wake downloads (and checks) the model itself the first time it starts.
        SuppressibleMsgBox('The speech model couldn''t be downloaded right now. Setup will continue, and Claude Wake ' +
          'will download it the first time it starts.', mbInformation, MB_OK, IDOK);
      end;
    finally
      DownloadPage.Hide;
    end;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Params: String;
  Code: Integer;
begin
  if (CurStep = ssPostInstall) and ModelDownloaded then begin
    WizardForm.StatusLabel.Caption := 'Unpacking the speech model...';
    // Windows' own unzip (works with every Inno Setup 6 version). Runs hidden.
    // If it fails, Claude Wake downloads and unpacks the model itself on first start.
    ForceDirectories(ExpandConstant('{localappdata}\ClaudeWake'));
    Params := '-NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "Expand-Archive -LiteralPath ''' +
      ExpandConstant('{tmp}\speech-model.zip') + ''' -DestinationPath ''' +
      ExpandConstant('{localappdata}\ClaudeWake') + ''' -Force"';
    if not Exec(ExpandConstant('{sysnative}\WindowsPowerShell\v1.0\powershell.exe'), Params, '',
                SW_HIDE, ewWaitUntilTerminated, Code) or (Code <> 0) then
      Log('Unpacking the speech model failed (code ' + IntToStr(Code) + ')');
  end;
end;
