@echo off
REM Transkriptor - aus dem Quellcode einrichten (Python 3.12, 64 Bit, im PATH)
REM Fuer normale Nutzung genuegt der Installer aus den GitHub-Releases.
setlocal
cd /d "%~dp0"
python --version >nul 2>&1 || (
  echo [FEHLER] Python wurde nicht gefunden: https://www.python.org/downloads/
  pause & exit /b 1
)
python -m venv .venv || (pause & exit /b 1)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt || (pause & exit /b 1)
echo.
echo Fertig. Starten mit: start.bat
pause
