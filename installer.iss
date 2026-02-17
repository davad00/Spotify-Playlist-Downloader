; Inno Setup Script for Spotify Playlist Downloader
; Download Inno Setup from: https://jrsoftware.org/isdl.php

#define MyAppName "Spotify Playlist Downloader"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Spotify Playlist Downloader"
#define MyAppURL "https://github.com/yourusername/spotify-playlist-downloader"
#define MyAppExeName "SpotifyPlaylistDownloader.exe"

[Setup]
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=LICENSE
OutputDir=installer_output
OutputBaseFilename=SpotifyPlaylistDownloader_Setup_v{#MyAppVersion}
Compression=lzma
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "release\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "release\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "release\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "SETUP_GUIDE.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Setup Guide"; Filename: "{app}\SETUP_GUIDE.md"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
function InitializeSetup(): Boolean;
var
  ResultCode: Integer;
begin
  Result := True;
  
  // Check if FFmpeg is installed
  if Exec('cmd.exe', '/c ffmpeg -version', '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
  begin
    if ResultCode <> 0 then
    begin
      if MsgBox('FFmpeg is not installed. FFmpeg is required for this application to work.' + #13#10 + #13#10 +
                'Would you like to continue anyway? You will need to install FFmpeg manually.', 
                mbConfirmation, MB_YESNO) = IDNO then
      begin
        Result := False;
      end;
    end;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    MsgBox('Installation complete!' + #13#10 + #13#10 +
           'IMPORTANT: Before using the application:' + #13#10 +
           '1. Make sure FFmpeg is installed (winget install ffmpeg)' + #13#10 +
           '2. Get Spotify API credentials from developer.spotify.com/dashboard' + #13#10 +
           '3. Read the Setup Guide for detailed instructions', 
           mbInformation, MB_OK);
  end;
end;
