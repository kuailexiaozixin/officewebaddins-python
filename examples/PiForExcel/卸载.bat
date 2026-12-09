@echo off
REM VizExcel uninstaller: removes registry WEF entry, copied manifest, cert trust, loopback,
REM AND the virtualenv + dependencies created at install time (install/uninstall symmetry).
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

REM ---- 卸载=安装逆操作：清理安装时创建的 .venv（虚拟环境 + 依赖）----
REM --what-if 演练时不实际删除，仅报告；与 uninstall.py 的 dry-run 语义一致。
echo %* | findstr /i "what-if" >nul 2>&1
if not errorlevel 1 (
    if exist ".venv" echo [WHAT-IF] 将删除虚拟环境+依赖: .venv
) else (
    if exist ".venv" (
        echo [INFO] 清理安装时创建的虚拟环境+依赖 .venv ...
        rmdir /s /q ".venv" 2>nul
        if exist ".venv" (
            echo [WARN] .venv 未能删除（可能被占用），请关闭相关程序后手动删除。
        ) else (
            echo [OK] 已删除 .venv。
        )
    )
)
echo.
echo [INFO] Uninstall flow finished. Press any key to close...
pause >nul
