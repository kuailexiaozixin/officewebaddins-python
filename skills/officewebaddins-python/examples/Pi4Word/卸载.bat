@echo off
REM VizExcel uninstaller: removes registry WEF entry, copied manifest, cert trust and loopback.
REM Run as Administrator once. Options: --what-if / --deep / --purge-data / --remove-program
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
    "%EXE%" --uninstall %*
) else (
    "%PY%" src/main.py --uninstall %*
)
echo.
echo [INFO] Uninstall flow finished. Press any key to close...
pause >nul
