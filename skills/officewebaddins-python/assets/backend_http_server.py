"""标准库 http.server 版后端（零第三方依赖，适合受限环境或教学）。

满足本技能的「通用后端契约」：
  GET /taskpane     → 返回任务窗格 HTML（页面里引用了 office.js）
  GET /api/health   → 返回 200（存活探针）

它不走 assets/server_runner.py（那个是给 ASGI/WSGI 框架用的），而是自己
处理 HTTPS 与路由。直接运行即可：
  python assets/backend_http_server.py
证书由 scripts/cert_manager.py 生成（首次运行会自动生成并信任）。

说明：http.server 是最朴素的「一个 HTTP 服务」，能说明加载项后端的本质——
「在 127.0.0.1 上用 HTTPS 把页面送出来」。日常项目更推荐 FastHTML/Flask/FastAPI，
但理解这一层有助于排错。
"""
import os
import ssl
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

# 让本文件能 import cert_manager（无论在 assets/ 还是 src/ 下运行）
HERE = Path(__file__).resolve().parent
for cand in (HERE, HERE.parent / "scripts", HERE.parent.parent / "scripts"):
    if (cand / "cert_manager.py").exists():
        sys.path.insert(0, str(cand))
        break
from cert_manager import ensure_certs  # noqa: E402

PORT = int(os.environ.get("PORT", "3141"))

TASKPANE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<title>我的加载项</title>
<script src="https://appsforoffice.microsoft.com/lib/1/hosted/office.js"></script>
<style>
  body { font-family: sans-serif; padding: 12px; }
  button { margin: 4px; padding: 6px 10px; }
  #out { white-space: pre-wrap; background: #f5f5f5; padding: 8px; min-height: 60px; }
</style>
</head>
<body>
<h3>我的加载项（标准库 http.server 制作）</h3>
<button onclick="readSelection()">读取选中区域</button>
<button onclick="writeHello()">向选中区域写入“你好”</button>
<button onclick="boldSelection()">把选中区域加粗</button>
<pre id="out">点击上方按钮试试。</pre>

<script>
  Office.onReady(() => console.log("Office.js 就绪"));

  async function readSelection() {
    const out = document.getElementById("out");
    try {
      await Excel.run(async (ctx) => {
        const range = ctx.workbook.getSelectedRange();
        range.load("values");
        await ctx.sync();
        out.textContent = "选中区域的值:\\n" + JSON.stringify(range.values, null, 2);
      });
    } catch (e) { out.textContent = "错误: " + e; }
  }

  async function writeHello() {
    const out = document.getElementById("out");
    try {
      await Excel.run(async (ctx) => {
        const range = ctx.workbook.getSelectedRange();
        range.values = [["你好"]];
        await ctx.sync();
        out.textContent = "已写入。";
      });
    } catch (e) { out.textContent = "错误: " + e; }
  }

  async function boldSelection() {
    const out = document.getElementById("out");
    try {
      await Excel.run(async (ctx) => {
        const range = ctx.workbook.getSelectedRange();
        range.format.font.bold = true;
        await ctx.sync();
        out.textContent = "已加粗。";
      });
    } catch (e) { out.textContent = "错误: " + e; }
  }
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/taskpane":
            self._send(200, TASKPANE.encode("utf-8"), "text/html; charset=utf-8")
        elif self.path == "/api/health":
            self._send(200, b"ok", "text/plain; charset=utf-8")
        else:
            self._send(404, b"not found", "text/plain; charset=utf-8")

    def log_message(self, *args):  # 静默访问日志
        pass


if __name__ == "__main__":
    key, cert = ensure_certs()
    httpd = HTTPServer(("127.0.0.1", PORT), Handler)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile=str(cert), keyfile=str(key))
    httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
    print(f"[OK] 标准库 HTTP 服务已在 https://127.0.0.1:{PORT} 启动")
    httpd.serve_forever()
