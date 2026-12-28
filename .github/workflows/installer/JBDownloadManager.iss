
#define MyAppName "JB DOWNLOAD MANAGER"
#define MyAppVersion "1.0.0"

[Setup]
AppId={{B4B4F2E7-11C0-4B4A-9B21-9D44C0D10A12}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\JB Download Manager
DefaultGroupName=JB Download Manager
OutputDir=Output
OutputBaseFilename=JB_Download_Manager_Setup
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin

[Files]
Source: "..\dist\JBDownloadManager.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\extensions\*"; DestDir: "{app}\extensions"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\JB DOWNLOAD MANAGER"; Filename: "{app}\JBDownloadManager.exe"
Name: "{autodesktop}\JB DOWNLOAD MANAGER"; Filename: "{app}\JBDownloadManager.exe"

[Run]
Filename: "{app}\JBDownloadManager.exe"; Description: "Launch JB DOWNLOAD MANAGER"; Flags: postinstall nowait
