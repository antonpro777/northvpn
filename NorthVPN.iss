#define AppVersion "0.3.0"
[Setup]
AppId={{7B5C7E7A-4B15-4F8A-9C20-61A90E5B2C33}
AppName=NorthVPN
AppVersion={#AppVersion}
DefaultDirName={autopf}\NorthVPN
DefaultGroupName=NorthVPN
OutputDir=installer
OutputBaseFilename=NorthVPN-Setup
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
UninstallDisplayIcon={app}\NorthVPN.exe

[Files]
Source: "dist\NorthVPN.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\wireguard-amd64-1.1.1.msi"; DestDir: "{tmp}"; Flags: deleteafterinstall

[Icons]
Name: "{group}\NorthVPN"; Filename: "{app}\NorthVPN.exe"
Name: "{autodesktop}\NorthVPN"; Filename: "{app}\NorthVPN.exe"

[Run]
Filename: "msiexec.exe"; Parameters: "/i ""{tmp}\wireguard-amd64-1.1.1.msi"" /qn /norestart"; StatusMsg: "Устанавливается официальный WireGuard..."; Flags: waituntilterminated
Filename: "{app}\NorthVPN.exe"; Description: "Запустить NorthVPN"; Flags: postinstall nowait
