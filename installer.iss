; installer.iss - Inno Setup script for Glide

[Setup]
AppName=Glide
AppVersion=1.0.0
AppPublisher=Your Name
DefaultDirName={pf}\Glide
DefaultGroupName=Glide
OutputDir=dist
OutputBaseFilename=GlideSetup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
SetupIconFile=Icon\Glide logo.ico

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
; Make sure dist\Glide.exe exists (run build_exe.bat first)
Source: "dist\Glide.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Glide"; Filename: "{app}\Glide.exe"; IconFilename: "{app}\Glide logo.ico"
Name: "{commondesktop}\Glide"; Filename: "{app}\Glide.exe"; IconFilename: "{app}\Glide logo.ico"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop icon"; GroupDescription: "Additional icons:"; Flags: unchecked

[Run]
Filename: "{app}\Glide.exe"; Description: "Run Glide"; Flags: nowait postinstall skipifsilent
