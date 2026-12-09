@echo off
chcp 65001 >nul
REM {{APP}} 一键卸载：撤销 office-addin-debugging 侧载，停止端口 {{PORT}} 的 Vite 服务。
cd /d "%~dp0"
setlocal

REM ---- 撤销侧载（office-addin-debugging stop）----
call pnpm {{STOP_SCRIPT}} 2>nul

REM ---- 停止 dev server 残留进程 ----
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "LISTENING" ^| findstr ":{{PORT}} "') do (
    echo [INFO] 停止端口 {{PORT}} 的进程：PID %%p
    taskkill /PID %%p /F >nul 2>nul
)

REM ---- 卸载=安装逆操作：清理 pnpm install 创建的 node_modules（根 + 各 workspace 子包）----
if exist "node_modules" (
    echo [INFO] 清理依赖: 根 node_modules ...
    rmdir /s /q "node_modules" 2>nul
    if exist "node_modules" (echo [WARN] 根 node_modules 未能删除，可能被占用。) else (echo [OK] 已删除根 node_modules。)
)
if exist "packages" (
    for /d %%d in ("packages\*") do (
        if exist "%%d\node_modules" (
            echo [INFO] 清理依赖: %%d\node_modules ...
            rmdir /s /q "%%d\node_modules" 2>nul
            if exist "%%d\node_modules" (echo [WARN] %%d\node_modules 未能删除。) else (echo [OK] 已删除 %%d\node_modules。)
        )
    )
)
echo.
echo [INFO] {{APP}} 卸载流程完成（依赖 node_modules 已清理）。按任意键关闭...
pause >nul
