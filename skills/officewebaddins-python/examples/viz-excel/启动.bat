@echo off
REM VizExcel launcher: prefer dist\*.exe, fallback to venv python dev mode.
REM First run as Administrator once to trust cert and enable loopback.
REM This script cd to its own dir so relative paths work from anywhere.
REM Stale-backend cleanup: when run as admin, kill the old backend process that
REM still holds port 3141 (fixes 'add-in not loading after manifest change' caused
REM by a half-dead backend occupying the port and refusing new connections).
REM Excel check: if Excel is already open, the new EXCEL.EXE will attach to the
REM existing process and the new Ribbon tab (CustomTab) will NOT refresh.
cd /d "%~dp0"
setlocal
set "PYTHONHOME="
set "PORT=3141"
set "PY="

REM ---- kill stale process listening on port 3141 (admin required) ----
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "LISTENING" ^| findstr ":3141 "') do (
    echo [INFO] Killing stale backend on port 3141: PID %%p
    taskkill /PID %%p /F >nul 2>nul
)

REM ---- check running Excel instances (avoid stale ribbon cache) ----
tasklist /FI "IMAGENAME eq EXCEL.EXE" 2>nul | findstr /I "EXCEL.EXE" >nul
if errorlevel 1 goto :no_excel
echo.
echo [WARN] Excel is running - the new VizExcel Ribbon tab may NOT refresh.
echo [WARN] Recommended: close ALL Excel windows, then re-run this script.
echo [WARN] Press any key to continue anyway (backend will start; you may need
echo [WARN] to fully restart Excel afterwards to see the new tab).
echo.
pause
:no_excel
echo [OK] Continuing VizExcel startup...

if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not defined PY set "PY=python"
set "EXE="
for /f "delims=" %%f in ('dir /b dist\*.exe 2^>nul') do (
    if not defined EXE set "EXE=dist\%%f"
)
if defined EXE (
    "%EXE%"
) else (
    set PI_NO_EXCEL=0
    "%PY%" src/main.py
)
if errorlevel 1 (
    echo.
    echo [ERROR] Launch failed, see messages above. Press any key to close...
    pause >nul
)
