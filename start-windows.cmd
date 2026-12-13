@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto nopy
if not exist .venv\Scripts\python.exe (
 py -3 -m venv .venv || goto failed
)
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto failed
.venv\Scripts\python.exe run.py
if errorlevel 1 goto failed
exit /b 0
:nopy
echo Install Python 3.11 or later with the Windows py launcher, then reopen this file.
:failed
pause
exit /b 1
