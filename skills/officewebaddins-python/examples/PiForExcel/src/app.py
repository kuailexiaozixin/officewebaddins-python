"""统一后端模板（FastHTML）——单一工作流的唯一后端形态。

本文件是「前后端分离」架构的后端（src/app.py）。它只做两件事：
  1. 用 HTTPS 把前端静态目录 webroot/ 送出来（入口页 = webroot/taskpane.html）；
  2. 提供薄 API：/api/health、/api/config、/api/proxy。

前端 HTML（webroot/taskpane.html）自己引用 office.js（CDN 或内置），后端绝不注入。
无论「复制仓库前端」还是「从零手写」，后端都是这一份——差异只在 webroot/ 内容来源，
以及你换用 backend_flask.py / backend_fastapi.py 时具体框架代码不同。功能与契约完全一致。

IMPORTANT：StaticFiles 必须最后挂载，否则会遮蔽 /api/* 路由。
manifest 的 SourceLocation = https://127.0.0.1:3141/taskpane.html（与 webroot/taskpane.html 对应）。
"""
import json
import os
import sys
from pathlib import Path

import requests
from fasthtml.common import *
from starlette.staticfiles import StaticFiles


def get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).parent.parent


BASE_DIR = get_base_dir()
# Frozen mode: --add-data "webroot;webroot" puts webroot under _MEIPASS/webroot.
# Dev mode: webroot is at the project root. Keep this folder out of any rm cleanup.
WEBROOT_DIR = (
    Path(sys._MEIPASS) / "webroot" if getattr(sys, "frozen", False)
    else BASE_DIR / "webroot"
)
DATA_DIR = (
    Path(sys.executable).parent / "data" if getattr(sys, "frozen", False)
    else BASE_DIR / "data"
)
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 遵循 fasthtml-desktop 规范：用 fast_app() 创建应用（不是 FastHTML()）。
# app 对象支持 @app.get/@app.post 等装饰器；@rt 亦可（见 from_scratch_app.py）。
app, rt = fast_app(
    live=False,
    pico=False,
    htmx=False,
    max_payload_size=50 * 1024 * 1024,
)

# 关键修复：fast_app() 会无条件注入一条 catch-all 静态路由
#   /{fname:path}.{ext:static}
# 它会抢在我们自己的 StaticFiles 挂载之前，把任何 .html/.css/.js/.png 请求
# 指向 fast_app 默认的 ./static 目录并返回 404，导致前端（webroot/taskpane.html
# 及其资源）加载不出来。删掉它，改由末尾的 StaticFiles Mount 统一托管 webroot/。
app.router.routes = [
    r for r in app.router.routes
    if not (getattr(r, "path", "") == "/{fname:path}.{ext:static}")
]


@app.get("/api/health")
def health():
    return Response('{"status":"ok"}', media_type="application/json")


# --- CORS proxy (compatible with frontends that call /api/proxy?url=...) ---
ALLOWED_PRIVATE_TARGETS = os.environ.get("ALLOW_PRIVATE_TARGETS", "1") == "1"


def _proxy_request(method: str, url: str, body: bytes, headers: dict):
    if not url:
        return Response('{"error":"missing url"}', status_code=400,
                        media_type="application/json")
    try:
        clean_headers = {
            k: v for k, v in headers.items()
            if k.lower() not in ("host", "origin", "referer", "content-length")
        }
        r = requests.request(method, url, headers=clean_headers,
                             data=body, timeout=120, stream=True)
        return Response(r.content, status_code=r.status_code,
                        media_type=r.headers.get("content-type",
                                                 "application/octet-stream"))
    except Exception as e:
        return Response(json.dumps({"error": str(e)}), status_code=502,
                        media_type="application/json")


async def _proxy_handler(request, method: str):
    url = request.query_params.get("url", "")
    body = await request.body() if method != "GET" else b""
    return _proxy_request(method, url, body, dict(request.headers))


@app.get("/api/proxy")
async def proxy_get(request):
    return await _proxy_handler(request, "GET")


@app.post("/api/proxy")
async def proxy_post(request):
    return await _proxy_handler(request, "POST")


@app.put("/api/proxy")
async def proxy_put(request):
    return await _proxy_handler(request, "PUT")


@app.patch("/api/proxy")
async def proxy_patch(request):
    return await _proxy_handler(request, "PATCH")


@app.delete("/api/proxy")
async def proxy_delete(request):
    return await _proxy_handler(request, "DELETE")


# --- config persistence (API key / model / base_url) ---
CONFIG_FILE = DATA_DIR / "config.json"


@app.get("/api/config")
def get_config():
    if CONFIG_FILE.exists():
        return Response(CONFIG_FILE.read_text(encoding="utf-8"),
                        media_type="application/json")
    return Response("{}", media_type="application/json")


@app.post("/api/config")
async def save_config(request):
    try:
        cfg = json.loads((await request.body()).decode("utf-8"))
        CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2),
                               encoding="utf-8")
        return Response('{"ok":true}', media_type="application/json")
    except Exception as e:
        return Response(json.dumps({"error": str(e)}), status_code=400,
                        media_type="application/json")


# Static files LAST (after all /api routes).
app.mount("/", StaticFiles(directory=str(WEBROOT_DIR), html=True), name="static")
