; Instalador do Gerador de Demos da Grovan (Inno Setup)
#define Versao "1.0.0"
[Setup]
AppId={{6E1B2C7A-9C4E-4F0B-9A51-6A2D3E4F5B61}
AppName=Gerador de Demos Grovan
AppVersion={#Versao}
AppPublisher=Grovan
DefaultDirName={autopf}\Gerador de Demos Grovan
DefaultGroupName=Grovan
OutputDir=..\dist
OutputBaseFilename=Instalar-Gerador-de-Demos-Grovan
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
SetupIconFile=icone.ico
UninstallDisplayIcon={app}\GeradorDemos.exe

[Languages]
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "atalho"; Description: "Criar atalho na área de trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "..\dist\GeradorDemos.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Gerador de Demos Grovan"; Filename: "{app}\GeradorDemos.exe"
Name: "{autodesktop}\Gerador de Demos Grovan"; Filename: "{app}\GeradorDemos.exe"; Tasks: atalho

[Run]
Filename: "{app}\GeradorDemos.exe"; Description: "Abrir o Gerador de Demos agora"; Flags: nowait postinstall skipifsilent
