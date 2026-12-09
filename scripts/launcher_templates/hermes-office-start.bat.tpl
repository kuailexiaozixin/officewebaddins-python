@echo off
chcp 65001 >nul
REM {{APP}} 一键启动（Caddy HTTPS 后端 :{{BACKEND_PORT}} + Excel 加载项 npm start :{{PORT}}）
REM 依赖：外部 Hermes agent 网关（API Server :8642）+ Caddy。本脚本先检测后端，再起加载项侧载。
REM 首次使用需管理员运行一次以信任 HTTPS 证书；本脚本 cd 到自身目录，可任意位置双击。
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] 需要管理员权限信任证书并侧载，正在请求提权...
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)
cd /d "%~dp0"
setlocal

REM ---- 外部依赖检测：Hermes API Server (:{{HERMES_PORT}}) ----
echo [INFO] 检测 Hermes API Server（http://localhost:{{HERMES_PORT}}/v1/health）...
powershell -NoProfile -Command "try { $r=Invoke-WebRequest -Uri 'http://localhost:{{HERMES_PORT}}/v1/health' -UseBasicParsing -TimeoutSec 3; if($r.StatusCode -eq 200){exit 0}else{exit 1}} catch {exit 1}"
if errorlevel 1 (
    echo.
    echo [WARN] 未检测到 Hermes API Server（:{{HERMES_PORT}}）。
    echo [WARN] 请先在你的 Hermes 网关 ~/.hermes/.env 里配置：
    echo [WARN]   API_SERVER_ENABLED=true
    echo [WARN]   API_SERVER_KEY=^<你自定义的密钥^>
    echo [WARN]   API_SERVER_CORS_ORIGINS=https://localhost:{{PORT}}
    echo [WARN] 然后运行：hermes gateway
    echo [WARN] 加载项可照常侧载打开，但对话/自定义函数会呼叫失败，直到后端就绪。
    echo.
)

REM ---- Caddy 后端（HTTPS :{{BACKEND_PORT}}，注入 Bearer token）----
if exist "Caddyfile" (
    where caddy >nul 2>&1
    if not errorlevel 1 (
        echo [INFO] 启动 Caddy 反向代理（https://localhost:{{BACKEND_PORT}}）...
        start "{{APP}} Caddy" cmd /c "caddy run"
    ) else (
        echo [WARN] 未找到 caddy 命令；若加载项需呼叫 Hermes，请安装 Caddy 并将 Caddyfile.example 复制为 Caddyfile 后填入 API_SERVER_KEY。
    )
) else (
    echo [WARN] 未找到 Caddyfile；请复制 Caddyfile.example 为 Caddyfile 并填入 API_SERVER_KEY。
)

REM ---- Excel 加载项：首次安装依赖 ----
cd /d "%~dp0{{APP_DIR}}"
if not exist "node_modules" (
    echo [INFO] 首次运行，npm install 安装加载项依赖...
    call npm install
    if errorlevel 1 (
        echo [ERROR] npm install 失败，请检查网络后重试。
        pause >nul
        exit /b 1
    )
)

REM ---- 清理端口 {{PORT}} 残留 ----
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "LISTENING" ^| findstr ":{{PORT}} "') do (
    echo [INFO] 清理端口 {{PORT}} 残留进程：PID %%p
    taskkill /PID %%p /F >nul 2>nul
)

REM ---- 启动：office-addin-debugging 起 webpack dev server 并侧载、打开 Excel ----
echo [INFO] 启动 {{APP}}（https://localhost:{{PORT}}）并侧载到 Excel...
call npm start
if errorlevel 1 (
    echo.
    echo [ERROR] 启动/侧载失败，详见上方信息。
    pause >nul
)
echo.
echo [INFO] {{APP}} 已启动并侧载。打开 Excel「开始→我的加载项→开发者加载项」启用。
echo [INFO] 该命令保持运行；结束调试按 Ctrl+C 或运行 卸载.bat。
pause >nul
