"""统一入口：证书信任 → 环回豁免 → 注册加载项(WEF/Developer) → 起 HTTPS 服务 → 用 sideload 容器打开宿主。

这是「单一工作流」的 EXE 入口（被 build_exe.py 冻结为 dist/<Name>.exe）。
开发模式也可直接 ``python src/main.py`` 跑完整安装+服务。

无论后端用 FastHTML 还是 Flask/FastAPI，这条入口链完全一致——差异只在
``src/app.py`` 的具体框架代码。安装链本身与框架无关。
"""
import os
import sys
import threading
import time
from pathlib import Path

import uvicorn

from app import app
from cert_manager import add_loopback_exemption, ensure_certs, ensure_cert_trusted
from installer import install_addin, launch_host

PORT = int(os.environ.get("PORT", "3141"))
HOST = os.environ.get("HOST", "127.0.0.1")


def run_server():
    key_path, cert_path = ensure_certs()
    uvicorn.run(
        app,
        host=HOST,
        port=PORT,
        reload=False,
        ssl_keyfile=str(key_path),
        ssl_certfile=str(cert_path),
        log_level="info",
    )


def wait_for_server(url: str, timeout: int = 30) -> bool:
    import urllib.request
    import urllib.error

    for _ in range(timeout):
        try:
            urllib.request.urlopen(url, timeout=1)
            return True
        except urllib.error.HTTPError:
            # 服务器已在监听，只是路径不对——视为就绪（避免 404 误判超时）
            return True
        except Exception:
            time.sleep(1)
    return False


def main():
    print("[INFO] Office Web Add-in (Python) starting...")
    key_path, cert_path = ensure_certs()
    print(f"[INFO] 证书: {cert_path}")

    # 1) 证书信任（无管理员权限则退出，提示用户以管理员重跑）
    if not ensure_cert_trusted(cert_path):
        print("\n[FAIL] 证书未安装到 ROOT 信任库。")
        print("       首次使用请以管理员身份运行一次；证书信任后普通双击即可。")
        sys.exit(1)
    # 2) WebView2 环回豁免
    add_loopback_exemption()
    # 3) 注册加载项到宿主（官方 sideload 机制）：install_addin() 写
    #    HKCU\...\WEF\Developer 注册表值（值名=manifest Id，值=manifest 路径）；
    #    launch_host() 用官方模板生成 sideload 容器（store="developer"）并以容器
    #    启动宿主——Ribbon 命令渲染的必要条件。不新建 TrustedCatalog 条目
    #    （新建条目曾触发 Office 清空整键殃及其他加载项，真机实测）。
    if install_addin():
        print("[OK] Office 加载项已注册")
    else:
        print("[WARN] 加载项注册失败，可手动上传 manifest.xml")

    # 4) 起 HTTPS 服务（守护线程）
    t = threading.Thread(target=run_server, daemon=True)
    t.start()

    url = f"https://{HOST}:{PORT}/api/health"
    if wait_for_server(url):
        print(f"[OK] 服务已就绪: {url}")
        if os.environ.get("ADDIN_NO_HOST", "0") != "1":
            launch_host()
        else:
            print("[INFO] 已设置 ADDIN_NO_HOST=1，跳过自动打开宿主（冒烟测试模式）")
    else:
        print("[WARN] 服务启动超时，请手动打开宿主并侧载 manifest")

    # 保持主线程存活
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[INFO] 收到 Ctrl+C，退出")


if __name__ == "__main__":
    if "--uninstall" in sys.argv:
        # 路由用的 --uninstall 必须先从 sys.argv 摘掉，否则转发给 uninstall.main() 的
        # argparse 时会报 “unrecognized arguments: --uninstall” 而直接退出（卸载失败首因）。
        sys.argv = [a for a in sys.argv if a != "--uninstall"]
        from uninstall import main as _uninstall_main

        _uninstall_main()
    else:
        main()
