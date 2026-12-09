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


# ---------------------------------------------------------------
# VizExcel 图表 API：/api/chart  /api/chart-types  /api/theme  /api/last-chart
# ---------------------------------------------------------------
from charting import render_chart, chart_list, theme as viz_theme  # noqa: E402
from charting import transform  # noqa: E402
from charting.icons_meta import icons_summary, get_icon_meta  # noqa: E402  (P19 模块化：图标元数据)

# 最近一次生成的图表（供 Ribbon「导出 PNG / 插入 Excel」命令取用；进程内缓存）
_last_chart: dict | None = None
_last_chart_lock = None
import threading  # noqa: E402
_last_chart_lock = threading.Lock()

@app.get("/api/chart-types")
def chart_types():
    return Response(json.dumps(chart_list(), ensure_ascii=False),
                    media_type="application/json")


@app.get("/api/icons")
def api_icons():
    """P19 模块化：返回 138 个命令的图标元数据（command/shape/kind/icon16）。"""
    return Response(json.dumps(icons_summary(), ensure_ascii=False),
                    media_type="application/json")

# ---------------------------------------------------------------
# P20 示例数据 API：/api/samples（列表）  /api/samples/{key}（内容+推荐映射）
# 内置 6 张权威真实示例表（UCI / 国家统计局 / Zachary 社交网络），
# 供任务窗格「示例数据」面板一键写入工作表 + 一键渲染演示。
# ---------------------------------------------------------------
import csv as _csv  # noqa: E402

_SAMPLES_DIR = DATA_DIR / "samples"
_SAMPLES_META: dict | None = None
_SAMPLES_META_LOCK = threading.Lock()

def _load_samples_meta() -> dict:
    global _SAMPLES_META
    with _SAMPLES_META_LOCK:
        if _SAMPLES_META is None:
            meta_path = _SAMPLES_DIR / "samples_meta.json"
            if meta_path.exists():
                _SAMPLES_META = json.loads(meta_path.read_text(encoding="utf-8"))
            else:
                _SAMPLES_META = {"tables": {}, "sources": {}, "charts": {}}
    return _SAMPLES_META

def _read_sample_csv(key: str) -> dict | None:
    if not _SAMPLES_DIR.is_dir():
        return None
    f = _SAMPLES_DIR / f"{key}.csv"
    if not f.exists():
        return None
    with open(f, encoding="utf-8") as fh:
        rows = list(_csv.reader(fh))
    if not rows:
        return None
    return {"columns": rows[0], "rows": rows[1:], "file": f.name}

def _recommended_charts(key: str) -> dict:
    meta = _load_samples_meta()
    charts = meta.get("charts", {})
    return {ct: rec.get("params", {}) for ct, rec in charts.items() if rec.get("table") == key}

@app.get("/api/samples")
def list_samples():
    """返回示例数据集列表：key/file/来源/行列/列名/推荐图表。"""
    meta = _load_samples_meta()
    tables_meta = meta.get("tables", {})
    sources = meta.get("sources", {})
    items = []
    if _SAMPLES_DIR.is_dir():
        for f in sorted(_SAMPLES_DIR.glob("*.csv")):
            if f.name.startswith("_"):
                continue
            key = f.stem
            src = sources.get(key, {})
            cols = tables_meta.get(key, [])
            items.append({
                "key": key,
                "file": f.name,
                "source": src.get("source", ""),
                "rows": src.get("rows", 0),
                "columns": cols,
                "recommended": _recommended_charts(key),
            })
    return Response(json.dumps(items, ensure_ascii=False),
                    media_type="application/json")

@app.get("/api/samples/{key}")
def get_sample(key: str):
    """返回指定示例表内容：columns + rows + 来源 + 推荐图表映射。"""
    data = _read_sample_csv(key)
    if data is None:
        return Response(json.dumps({"error": f"示例数据集 {key} 不存在"}),
                        status_code=404, media_type="application/json")
    meta = _load_samples_meta()
    sources = meta.get("sources", {})
    src = sources.get(key, {})
    return Response(json.dumps({
        "key": key,
        "file": data["file"],
        "source": src.get("source", ""),
        "columns": data["columns"],
        "rows": data["rows"],
        "recommended": _recommended_charts(key),
    }, ensure_ascii=False), media_type="application/json")

@app.get("/api/last-chart")
def last_chart():
    """返回最近一次生成的图表（供 Ribbon 导出/插入命令取用）；无缓存则 404。"""
    with _last_chart_lock:
        data = dict(_last_chart) if _last_chart else None
    if data is None:
        return Response('{"error":"no chart generated yet"}', status_code=404,
                        media_type="application/json")
    return Response(json.dumps(data, ensure_ascii=False),
                    media_type="application/json")

# Ribbon 命令 → 任务窗格 命令队列。
# 关键设计：真实 Office 中 FunctionFile 与任务窗格是两个独立 WebView/Office.js 实例，
# document.settings 跨实例不实时同步（且 Settings 无 setAsync，只有 set+saveAsync），
# 故命令传递一律走后端进程内队列，任务窗格轮询消费。
_pending_command: str | None = None
_pending_lock = threading.Lock()

@app.get("/api/pending")
def pending_get():
    """返回待处理命令（不消费）。任务窗格轮询此端点感知 Ribbon 命令。"""
    with _pending_lock:
        return Response(json.dumps({"pending": _pending_command, "ok": True}),
                        media_type="application/json")

@app.post("/api/pending")
async def pending_set(request):
    """Ribbon FunctionFile 命令写入待处理命令。body: {"value": "..."}"""
    global _pending_command
    try:
        body = json.loads((await request.body()).decode("utf-8"))
        value = body.get("value")
        with _pending_lock:
            _pending_command = value
        return Response('{"ok":true}', media_type="application/json")
    except Exception as e:
        return Response(json.dumps({"error": str(e)}), status_code=400,
                        media_type="application/json")

@app.delete("/api/pending")
async def pending_clear():
    """任务窗格消费命令后清除。"""
    global _pending_command
    with _pending_lock:
        _pending_command = None
    return Response('{"ok":true}', media_type="application/json")

@app.get("/api/theme")
def list_themes():
    return Response(json.dumps(viz_theme.list_themes(), ensure_ascii=False),
                    media_type="application/json")

# 诊断用：任务窗格把前端错误/状态上报到后端日志（P23 排查「插入到 Excel 无反应」）
@app.post("/api/log")
async def frontend_log(request):
    try:
        body = json.loads((await request.body()).decode("utf-8"))
        msg = body.get("msg", "")
        level = body.get("level", "info")
        print(f"[FE {level}] {msg}")
    except Exception as e:
        print("[FE log error]", e)
    return Response('{"ok":true}', media_type="application/json")

@app.post("/api/chart")
async def make_chart(request):
    try:
        body = json.loads((await request.body()).decode("utf-8"))
        chart_type = body.get("chart_type", "")
        data = body.get("data", {"columns": [], "rows": []})
        config = body.get("config", {})
        result = render_chart(chart_type, data, config)
        # 缓存最近图表，供 Ribbon「导出 PNG / 插入 Excel」命令取用
        global _last_chart
        with _last_chart_lock:
            _last_chart = {
                "chart_type": chart_type,
                "format": result.get("format"),
                "png_base64": result.get("png_base64"),
                "engine": result.get("engine"),
                "generated_at": None,
            }
        return Response(json.dumps(result, ensure_ascii=False),
                        media_type="application/json")
    except ValueError as e:
        return Response(json.dumps({"error": str(e)}), status_code=400,
                        media_type="application/json")
    except Exception as e:
        return Response(json.dumps({"error": str(e)}), status_code=500,
                        media_type="application/json")



@app.post("/api/transform")
async def transform_data(request):
    """数据整理：宽表<->长表转换（逆透视 / 透视），对标 Power Query + EasyShu 数据整理。"""
    try:
        body = json.loads((await request.body()).decode("utf-8"))
        op = body.get("operation", "")
        data = body.get("data", {"columns": [], "rows": []})
        cfg = body.get("config", {})
        columns = data.get("columns", [])
        rows = data.get("rows", [])
        if op == "unpivot":
            out_cols, out_rows = transform.unpivot(
                columns, rows,
                id_cols=cfg.get("id_cols", [0]),
                value_cols=cfg.get("value_cols", []),
                var_name=cfg.get("var_name", "变量"),
                value_name=cfg.get("value_name", "值"),
            )
        elif op == "pivot":
            out_cols, out_rows = transform.pivot(
                columns, rows,
                row_cols=cfg.get("row_cols", [0]),
                col_col=cfg.get("col_col"),
                value_col=cfg.get("value_col"),
                agg=cfg.get("agg", "sum"),
            )
        else:
            return Response(json.dumps({"error": "不支持的操作: " + str(op)}),
                            status_code=400, media_type="application/json")
        return Response(json.dumps({"columns": out_cols, "rows": out_rows}, ensure_ascii=False),
                        media_type="application/json")
    except ValueError as e:
        return Response(json.dumps({"error": str(e)}), status_code=400,
                        media_type="application/json")
    except Exception as e:
        return Response(json.dumps({"error": str(e)}), status_code=500,
                        media_type="application/json")

# Static files LAST (after all /api routes).

# 静态资源禁用缓存：任务窗格 UI 曾因旧版 CSS 缓存出现重叠，强制每次拉最新。
# 注意：仅对 CSS/JS 强制 no-store；图标（/assets/icons、/assets/icon-*）必须保留可缓存响应
# （Office Ribbon 图标加载器可能因 no-store 丢弃已下载图标，导致显示内置占位六边形——真机验证 2026-08-31）。
class NoCacheStaticMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "")

        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                headers = dict(message.get("headers") or [])
                is_cssjs = path.startswith("/css/") or path.startswith("/js/")
                if is_cssjs:
                    headers[b"cache-control"] = b"no-cache, no-store, must-revalidate"
                message["headers"] = list(headers.items())
            await send(message)

        await self.app(scope, receive, send_wrapper)

app.add_middleware(NoCacheStaticMiddleware)

# 图标请求来源诊断：记录 /assets/icons 请求的 User-Agent/Referer，判断来自 EXCEL 主进程还是 WebView2
class IconUaLogMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "")
        if path.startswith("/assets/icons/") or path.startswith("/assets/icon-"):
            headers = dict(scope.get("headers") or [])
            ua = headers.get(b"user-agent", b"?").decode("utf-8", "replace")[:120]
            ref = headers.get(b"referer", b"?").decode("utf-8", "replace")[:120]
            print(f"[ICON-UA] {path} | UA={ua} | REF={ref}", flush=True)
        await self.app(scope, receive, send)

app.add_middleware(IconUaLogMiddleware)

app.mount("/", StaticFiles(directory=str(WEBROOT_DIR), html=True), name="static")
