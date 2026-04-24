; installer.iss  —  Inno Setup script for CC Bonus Processor
; Open in Inno Setup Compiler and press F9 to build

#define AppName      "CC Bonus Processor"
#define AppVersion   "1.0.0"
#define AppPublisher "Evolotek"
#define AppExeName   "CCBonusProcessor.exe"
#define AppId        "{{A3F2C1D4-8B5E-4F7A-9C2D-1E6B3A0F5D8C}"

[Setup]
AppId={#AppId}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL=https://www.evolotek.com
AppSupportURL=https://www.evolotek.com
AppUpdatesURL=https://www.evolotek.com

DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}

OutputDir=Output
OutputBaseFilename=CC_Bonus_Processor_Setup
SetupIconFile=assets\icon.ico

Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes

PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog

WizardStyle=modern
AllowNoIcons=yes

; Show the icon in Add/Remove Programs
UninstallDisplayIcon={app}\icon.ico

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional shortcuts:"

[Files]
; Main application files
Source: "dist\CCBonusProcessor\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

; Install the icon file into the app directory so shortcuts can reference it
Source: "assets\icon.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
; Start Menu shortcut — explicitly point to installed icon
Name: "{group}\{#AppName}";           Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\icon.ico"
Name: "{group}\Uninstall {#AppName}"; Filename: "{uninstallexe}"

; Desktop shortcut — explicitly point to installed icon
Name: "{autodesktop}\{#AppName}";     Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\icon.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Launch {#AppName}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}\CallCenterBonus"
