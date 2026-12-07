@echo off
chcp 65001 >nul
rem Baut Programm und Installer lokal. Braucht Python, Git und Inno Setup 6.
cd /d "%~dp0"
set VER=1.3.0
if not exist library\firmware (
  git clone --depth 1 https://github.com/bensuperpc/rtl9210 _lib || goto :fehler
  mkdir library
  xcopy /E /I /Y _lib\firmware library\firmware >nul
  xcopy /E /I /Y _lib\configure library\configure >nul
  xcopy /E /I /Y _lib\dump library\dump >nul
  xcopy /E /I /Y _lib\tools library\tools >nul
)
python -m pip install pyinstaller pywebview || goto :fehler
python tests_core.py || goto :fehler
pyinstaller --noconfirm --noconsole --onedir --name RTL9210Studio --icon assets\icon.ico --paths app --collect-submodules webview --hidden-import webview.platforms.edgechromium --add-data "app\web;web" --add-data "app\docs;docs" --add-data "app\data;data" app\main.py || goto :fehler
if not exist assets\MicrosoftEdgeWebview2Setup.exe curl -L -o assets\MicrosoftEdgeWebview2Setup.exe "https://go.microsoft.com/fwlink/p/?LinkId=2124703"
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" /DAppVersion=%VER% installer\RTL9210Studio.iss || goto :fehler
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" /DAppVersion=%VER% /DLite=1 installer\RTL9210Studio.iss || goto :fehler
echo Fertig: dist\RTL9210Studio-Setup-%VER%.exe (voll) und dist\RTL9210Studio-Update-%VER%.exe (schlank)
pause
goto :eof
:fehler
echo Fehler beim Bauen.
pause
