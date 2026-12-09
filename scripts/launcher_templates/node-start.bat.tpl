@echo off
chcp 65001 >nul
REM {{APP}} 一键启动（Node bridge + Office 侧载）
REM 首次使用：在本目录执行 npm install，并以管理员运行过 install\dev-cert.ps1 信任 HTTPS 证书。
REM 本脚本 cd 到自身目录，相对路径可在任意位置双击运行。
cd /d "%~dp0"
setlocal
set "NODE_EXE=node"
if exist "C:\Program Files\nodejs\node.exe" set "NODE_EXE=C:\Program Files\nodejs\node.exe"

REM ---- 清理端口 {{PORT}} 上残留的 bridge 进程 ----
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "LISTENING" ^| findstr ":{{PORT}} "') do (
    echo [INFO] 清理端口 {{PORT}} 残留进程：PID %%p
    taskkill /PID %%p /F >nul 2>nul
)

if not exist "node_modules" (
    echo [INFO] 首次运行，正在安装依赖 npm install ...
    call npm install
    if errorlevel 1 (
        echo [ERROR] npm install 失败，请检查网络后重试。
        pause >nul
        exit /b 1
    )
)

REM ---- 启动 Node bridge（HTTPS {{PORT}}），新开窗口保持运行 ----
start "{{APP}} bridge" cmd /c ""%NODE_EXE%" {{ENTRY}}"
echo [INFO] Bridge 已在 https://localhost:{{PORT}} 启动。

REM ---- 侧载加载项（不需要管理员）----
powershell -NoProfile -ExecutionPolicy Bypass -File "install\sideload.ps1" %*
if errorlevel 1 (
    echo.
    echo [ERROR] 侧载失败，详见上方信息。可手动运行 install\sideload.ps1。
    pause >nul
)
echo.
echo [INFO] {{APP}} 已启动并侧载。打开 Excel 即可使用；关闭 bridge 窗口或运行 卸载.bat 停止。
