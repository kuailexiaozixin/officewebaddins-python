"""FastAPI 版后端（FastHTML 之外的另一个 ASGI 选项）。

满足本技能的「通用后端契约」：
  GET /taskpane     → 返回任务窗格 HTML（页面里引用了 office.js）
  GET /api/health   → 返回 200（存活探针，冒烟测试与打包门禁都依赖它）

保存为 src/app.py。起 HTTPS 两种方式：
  A. 用通用启动器：  python assets/server_runner.py
  B. 直接 uvicorn：  uvicorn src.app:app --port 3141 \
                       --ssl-keyfile key.pem --ssl-certfile cert.pem
（证书由 scripts/cert_manager.py 生成；server_runner.py 会自动调用它。）

FastAPI 适合「需要较复杂后端接口」的场景；若只想最简地把页面送出来，
默认模板 assets/from_scratch_app.py（FastHTML）样板更少。
"""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, PlainTextResponse

app = FastAPI()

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
<h3>我的加载项（FastAPI 制作）</h3>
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
    return HTMLResponse(TASKPANE)


@app.get("/api/health")
def health():
    return PlainTextResponse("ok")
