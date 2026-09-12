# -*- coding: utf-8 -*-
"""只启动 HTTPS 服务（不起宿主、不注册），供官方 sideload 脚本单独使用。"""
import os
import sys
import uvicorn
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))
from app import app
from cert_manager import ensure_certs

PORT = int(os.environ.get("PORT", "3141"))
HOST = os.environ.get("HOST", "127.0.0.1")


def main():
    key_path, cert_path = ensure_certs()
    print(f"[serve_only] HTTPS 服务 https://{HOST}:{PORT} (ssl={key_path})")
    uvicorn.run(
        app,
        host=HOST,
        port=PORT,
        reload=False,
        ssl_keyfile=str(key_path),
        ssl_certfile=str(cert_path),
        log_level="info",
    )


if __name__ == "__main__":
    main()
