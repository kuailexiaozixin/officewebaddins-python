@echo off
chcp 65001 >nul
REM {{APP}} 一键卸载：撤销 Excel 加载项侧载，停止 Caddy 后端与 dev server 残留进程。
cd /d "%~dp0"
setlocal

REM ---- 撤销加载项侧载（excel 子目录 office-addin-debugging stop）----
if exist "{{APP_DIR}}" (
    pushd "{{APP_DIR}}"
    call npm stop 2>nul
    popd
)

REM ---- 停止 Caddy 后端（端口 {{BACKEND_PORT}}）----
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "LISTENING" ^| findstr ":{{BACKEND_PORT}} "') do (
    echo [INFO] 停止 Caddy 后端端口 {{BACKEND_PORT}} 进程：PID %%p
    taskkill /PID %%p /F >nul 2>nul
)

REM ---- 停止 dev server（端口 {{PORT}}）----
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "LISTENING" ^| findstr ":{{PORT}} "') do (
    echo [INFO] 停止端口 {{PORT}} 进程：PID %%p
    taskkill /PID %%p /F >nul 2>nul
)

REM ---- 卸载=安装逆操作：清理 npm install 创建的 node_modules（{{APP_DIR}}/）----
if exist "{{APP_DIR}}\node_modules" (
    echo [INFO] 清理依赖: {{APP_DIR}}\node_modules ...
    rmdir /s /q "{{APP_DIR}}\node_modules" 2>nul
    if exist "{{APP_DIR}}\node_modules" (echo [WARN] node_modules 未能删除，可能被占用。) else (echo [OK] 已删除 {{APP_DIR}}\node_modules。)
)
echo.
echo [INFO] {{APP}} 卸载流程完成（依赖 node_modules 已清理；不会删除你的 Hermes 配置/Caddyfile）。按任意键关闭...
pause >nul
