@echo off
REM Gera o GeradorDemos.exe e o instalador no seu PC (precisa do Python e do Inno Setup instalados).
cd /d "%~dp0\.."
py -m pip install --upgrade pyinstaller
py -m PyInstaller --noconfirm --onefile --windowed --name GeradorDemos --icon build\icone.ico app.py
"%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" build\instalador.iss
echo.
echo Pronto: o instalador esta na pasta dist.
pause
