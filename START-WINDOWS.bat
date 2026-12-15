@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
%PYTHON% -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe start.py
pause
exit /b 0
:fail
echo Setup failed. Install Python 3.11+ and check internet. OPEN-DEMO.html works without a backend.
pause
exit /b 1
