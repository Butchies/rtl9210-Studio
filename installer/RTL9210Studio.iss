; Inno Setup 6 - Installer für RTL9210 Studio
; Aufruf: iscc /DAppVersion=1.0.0 installer\RTL9210Studio.iss
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
; Lite = schlanke Update-Datei ohne Bibliothek (iscc /DLite=1), sonst vollständiger Installer mit Firmware-Bibliothek
#define AppName "RTL9210 Studio"
#define AppExe "RTL9210Studio.exe"

[Setup]
AppId={{6E1B7C54-3C0A-4B8E-9A5F-2B7D5E9A1F10}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=RTL9210 Studio
DefaultDirName={autopf}\RTL9210Studio
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=..\dist
#ifdef Lite
OutputBaseFilename=RTL9210Studio-Update-{#AppVersion}
#else
OutputBaseFilename=RTL9210Studio-Setup-{#AppVersion}
#endif
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\{#AppExe}
Compression=lzma2/fast
SolidCompression=no
DiskSpanning=no
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
CloseApplications=yes
RestartApplications=yes
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "Desktop-Symbol anlegen"; GroupDescription: "Zusätzliche Symbole:"
Name: "autostart"; Description: "Mit Windows starten (läuft im Hintergrund und prüft auf Updates)"; GroupDescription: "Start und Updates:"; Flags: unchecked
Name: "usbcheck"; Description: "USB-Treiber prüfen und Hardware neu einlesen (nur mit Administratorrechten)"; GroupDescription: "Treiber:"; Check: IsAdminInstallMode

[Files]
Source: "..\dist\RTL9210Studio\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
#ifndef Lite
Source: "..\assets\MicrosoftEdgeWebview2Setup.exe"; DestDir: "{tmp}"; Flags: deleteafterinstall
; Firmware-Bibliothek: firmware, configure, dump, tools aus bensuperpc/rtl9210 (wird vom Workflow in library\ gelegt)
Source: "..\library\*"; DestDir: "{app}\library"; Flags: ignoreversion recursesubdirs createallsubdirs
#endif

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{group}\{#AppName} entfernen"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "RTL9210Studio"; ValueData: """{app}\{#AppExe}"" --no-browser"; Flags: uninsdeletevalue; Tasks: autostart

[Run]
Filename: "{sys}\pnputil.exe"; Parameters: "/scan-devices"; Flags: runhidden waituntilterminated; StatusMsg: "USB-Geräte werden neu eingelesen ..."; Tasks: usbcheck
#ifndef Lite
Filename: "{tmp}\MicrosoftEdgeWebview2Setup.exe"; Parameters: "/silent /install"; StatusMsg: "Fensterkomponente (WebView2) wird eingerichtet ..."; Check: NeedsWebView2; Flags: waituntilterminated
#endif
Filename: "{app}\{#AppExe}"; Description: "{#AppName} jetzt starten"; Flags: nowait postinstall skipifsilent
; Bei stillen Updates (/SILENT) startet das Programm über RestartApplications wieder.

[UninstallDelete]
Type: filesandordirs; Name: "{app}"

[Code]
function WebView2Version(Root: Integer; const SubKey: String): String;
begin
  if not RegQueryStringValue(Root, SubKey, 'pv', Result) then Result := '';
end;

function NeedsWebView2: Boolean;
var
  K, V: String;
begin
  K := 'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}';
  V := WebView2Version(HKLM32, K);
  if (V = '') or (V = '0.0.0.0') then
    V := WebView2Version(HKCU, K);
  Result := (V = '') or (V = '0.0.0.0');
end;
