@echo off
REM VizExcel launcher: prefer dist\*.exe, fallback to venv python dev mode.
REM First run as Administrator once to trust cert and enable loopback.
REM This script cd to its own dir so relative paths work from anywhere.
cd /d "%~dp0"
setlocal
set "PYTHONHOME="
set "PY="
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
