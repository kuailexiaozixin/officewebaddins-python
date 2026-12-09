"""MarkdownConversion 案例后端（FastHTML）——与技能范式同构的薄静态后端。

职责只有两个：
  1. 用 HTTPS 把上游示例前端目录 Word-Add-in-JavaScript-MDConversionWeb/ 托管出来
     （入口页 = Home.html，office.js 由前端自行从微软 CDN 引用）；
  2. 提供薄 API：/api/health、/api/config（与技能其他案例契约一致）。

本案例是微软官方纯前端 JS 示例，无业务后端——此文件仅承担「托管 + 侧载」链路，
转换逻辑全在前端 Home.js（对照价值见 examples/ReadMe.md 案例章）。

manifest 的 SourceLocation = https://127.0.0.1:3142/Home.html。
"""
import sys
from pathlib import Path

from fasthtml.common import *
from starlette.staticfiles import StaticFiles

def get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).parent.parent

BASE_DIR = get_base_dir()
# 上游示例前端目录（相对项目根）
WEBROOT_DIR = (
    Path(sys._MEIPASS) / "webroot" if getattr(sys, "frozen", False)
    else BASE_DIR / "Word-Add-in-JavaScript-MDConversionWeb"
)

app, rt = fast_app(
    live=False,
    pico=False,
    htmx=False,
    max_payload_size=50 * 1024 * 1024,
)

# fast_app 自带静态路由 /{fname:path}.{ext:static}
# 它会抢在我们自己的 StaticFiles 挂载之前，把任何 .html/.css/.js/.png 请求
# 指向 fast_app 默认的 ./static 目录并返回 404，导致前端（webroot/Home.html
# 及其资源）加载不出来。删掉它，改由末尾的 StaticFiles Mount 统一托管上游前端目录。
# （同款处理见 Pi4Word / viz-excel 的 src/app.py）
app.router.routes = [
    r for r in app.router.routes
    if not (getattr(r, "path", "") == "/{fname:path}.{ext:static}")
]

@app.get("/api/health")
def health():
    return {"status": "ok", "addin": "Word-Add-in-MarkdownConversion"}

@app.get("/api/config")
def config():
    return {
        "name": "Word ↔ Markdown Converter",
        "entry": "/Home.html",
        "webroot": WEBROOT_DIR.name,
        "upstream": "https://github.com/OfficeDev/Word-Add-in-MarkdownConversion",
    }

# 静态托管必须最后挂载，否则会遮蔽 /api/* 路由。
# 入口页 = Home.html（与 manifest SourceLocation 对应）。
app.mount("/", StaticFiles(directory=str(WEBROOT_DIR), html=True), name="webroot")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=3142)
