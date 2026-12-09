"""Flask 版后端（WSGI 经典框架）。

满足本技能的「通用后端契约」：
  GET /taskpane     → 返回任务窗格 HTML（页面里引用了 office.js）
  GET /api/health   → 返回 200（存活探针）

保存为 src/app.py。Flask 是 WSGI，本技能用通用启动器 assets/server_runner.py
（uvicorn + WsgiToAsgi 包装）起 HTTPS：
  python assets/server_runner.py
server_runner.py 会自动检测这是 WSGI 并包装，无需你手写包装代码。

若你坚持用 Flask 自带的开发服务器，也可：
  flask run --cert key.pem --key key.pem --port 3141
但生产/分发建议走 server_runner.py（与打包后的 EXE 行为一致）。
"""
from flask import Flask, Response

app = Flask(__name__)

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
<h3>我的加载项（Flask 制作）</h3>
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


@app.get("/taskpane")
def taskpane():
    return Response(TASKPANE, mimetype="text/html")


@app.get("/api/health")
def health():
    return Response("ok", mimetype="text/plain")
