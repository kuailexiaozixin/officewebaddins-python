@echo off
REM MarkdownConverter launcher: prefer dist\*.exe, fallback to venv python dev mode.
REM Certs are pre-trusted (shared with PiForExcel), so normal double-click works.
REM This script cd to its own dir so relative paths work from anywhere.
cd /d "%~dp0"
setlocal
set "PYTHONHOME="

REM ---- kill stale backend on port 3142 (same pattern as viz-excel) ----
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "LISTENING" ^| findstr ":3142 "') do (
    echo [INFO] Killing stale backend on port 3142: PID %%p
    taskkill /PID %%p /F >nul 2>nul
)
set "PY="
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not defined PY (
    echo [INFO] First run: creating venv and installing dependencies ...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create venv. Is Python installed? & pause >nul & exit /b 1
    )
    ".venv\Scripts\python.exe" -m pip install --quiet -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Dependency install failed. Check your network. & pause >nul & exit /b 1
    )
    set "PY=.venv\Scripts\python.exe"
)
set "EXE="
for /f "delims=" %%f in ('dir /b dist\*.exe 2^>nul') do (
    if not defined EXE set "EXE=dist\%%f"
)
if defined EXE (
    "%EXE%"
) else (
    "%PY%" src/main.py
)
if errorlevel 1 (
    echo.
    echo [ERROR] Launch failed, see messages above. Press any key to close...
    pause >nul
)
