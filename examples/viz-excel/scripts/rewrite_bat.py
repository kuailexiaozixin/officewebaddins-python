# -*- coding: utf-8 -*-
"""重写 启动.bat / 卸载.bat：纯 ASCII 内容 + GBK 编码 + CRLF 行尾。
Windows cmd 以 ANSI(GBK) 解析 bat；UTF-8 或 LF 行尾或全角字符都会导致
注释被拆碎成命令。ASCII 内容 + CRLF 最稳妥。
"""
import os

START_BAT = """@echo off
REM VizExcel launcher: prefer dist\\*.exe, fallback to venv python dev mode.
REM First run as Administrator once to trust cert and enable loopback.
REM This script cd to its own dir so relative paths work from anywhere.
cd /d "%~dp0"
setlocal
set "PYTHONHOME="
set "PY="
if exist ".venv\\Scripts\\python.exe" set "PY=.venv\\Scripts\\python.exe"
if not defined PY set "PY=python"
set "EXE="
for /f "delims=" %%f in ('dir /b dist\\*.exe 2^>nul') do (
    if not defined EXE set "EXE=dist\\%%f"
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
"""

UNINSTALL_BAT = """@echo off
REM VizExcel uninstaller: removes registry WEF entry, copied manifest, cert trust and loopback.
REM Run as Administrator once. Options: --what-if / --deep / --purge-data / --remove-program
cd /d "%~dp0"
setlocal
set "PYTHONHOME="
set "PY="
if exist ".venv\\Scripts\\python.exe" set "PY=.venv\\Scripts\\python.exe"
if not defined PY set "PY=python"
set "EXE="
for /f "delims=" %%f in ('dir /b dist\\*.exe 2^>nul') do (
    if not defined EXE set "EXE=dist\\%%f"
)
if defined EXE (
    "%EXE%" --uninstall %*
) else (
    "%PY%" src/main.py --uninstall %*
)
echo.
echo [INFO] Uninstall flow finished. Press any key to close...
pause >nul
"""

def write_gbk(path: str, content: str):
    # CRLF 行尾
    content = content.replace('\n', '\r\n')
    data = content.encode('gbk')
    with open(path, 'wb') as f:
        f.write(data)
    print('WRITTEN', path, len(data), 'bytes, CRLF+GBK, ascii:', content.isascii())

for rel in ('assets', 'viz-excel'):
    write_gbk(os.path.join(rel, '启动.bat'), START_BAT)
    write_gbk(os.path.join(rel, '卸载.bat'), UNINSTALL_BAT)
