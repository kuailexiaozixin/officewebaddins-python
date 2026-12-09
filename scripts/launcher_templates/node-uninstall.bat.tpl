@echo off
chcp 65001 >nul
REM {{APP}} 一键卸载：撤销 Office 侧载注册，并停止端口 {{PORT}} 上的 bridge 进程。
REM 参数透传给 install\uninstall.ps1；默认仅移除当前用户的 WEF 开发者注册。
cd /d "%~dp0"
setlocal

REM ---- 撤销侧载注册 ----
powershell -NoProfile -ExecutionPolicy Bypass -File "install\uninstall.ps1" %*

REM ---- 停止 bridge 进程 ----
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "LISTENING" ^| findstr ":{{PORT}} "') do (
    echo [INFO] 停止端口 {{PORT}} 的 bridge：PID %%p
    taskkill /PID %%p /F >nul 2>nul
)
echo.
echo [INFO] {{APP}} 卸载流程完成。按任意键关闭...
pause >nul
