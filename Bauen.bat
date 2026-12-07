@echo off
chcp 65001 >nul
rem Baut das Programm und den Installer lokal. Braucht Python, PyInstaller und Inno Setup 6.
cd /d "%~dp0"
set VER=1.0.0
python -m pip install pyinstaller || goto :fehler
python tests_core.py || goto :fehler
pyinstaller --noconfirm --noconsole --onedir --name RTL9210Studio --icon assets\icon.ico --paths app --add-data "app\web;web" --add-data "app\docs;docs" --add-data "app\data;data" app\main.py || goto :fehler
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" /DAppVersion=%VER% installer\RTL9210Studio.iss || goto :fehler
echo Fertig: dist\RTL9210Studio-Setup-%VER%.exe
pause
goto :eof
:fehler
echo Fehler beim Bauen.
pause
