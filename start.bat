@echo off
REM Transkriptor aus dem Quellcode starten (vorher install.bat ausfuehren)
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
  echo [FEHLER] Bitte zuerst install.bat ausfuehren.
  pause & exit /b 1
)
set "PYTHONPATH=%~dp0src"
start "" ".venv\Scripts\pythonw.exe" -X utf8 -m transkriptor %*
