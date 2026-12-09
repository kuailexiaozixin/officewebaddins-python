@echo off
REM {{APP}} launcher: prefer dist\*.exe, fallback to venv python dev mode.
{{CERT_NOTE}}
REM This script cd to its own dir so relative paths work from anywhere.
cd /d "%~dp0"
setlocal
set "PYTHONHOME="
{{KILL_STALE}}set "PY="
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not defined PY (
{{AUTO_VENV}})
set "EXE="
for /f "delims=" %%f in ('dir /b dist\*.exe 2^>nul') do (
    if not defined EXE set "EXE=dist\%%f"
)
if defined EXE (
    "%EXE%"
) else (
{{EXTRA_ENV}}    "%PY%" {{ENTRY}}
)
if errorlevel 1 (
    echo.
    echo [ERROR] Launch failed, see messages above. Press any key to close...
    pause >nul
)
