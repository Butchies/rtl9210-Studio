@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m pip install --quiet pywebview >nul 2>nul
where py >nul 2>nul && (py -3 app\main.py & goto :eof)
where python >nul 2>nul && (python app\main.py & goto :eof)
echo Python 3.9 oder neuer wird gebraucht. Bitte von https://www.python.org installieren.
pause
