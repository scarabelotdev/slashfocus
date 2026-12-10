@echo off
setlocal
cd /d "%~dp0"

where pythonw >nul 2>&1
if %ERRORLEVEL%==0 (
  start "" pythonw "%~dp0slashfocus_guard.py"
) else (
  start "" python "%~dp0slashfocus_guard.py"
)

timeout /t 1 /nobreak >nul
start "" "http://127.0.0.1:7742/"
endlocal
