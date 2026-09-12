# 生成 webroot/_test_p20_live.html：复用真实 taskpane.html 的 DOM，把 office.js 换成 Office mock，
# 供 Edge CDP 打开真实点击「一键演示」验证（用完即删）。
import re
from pathlib import Path

src = Path("webroot/taskpane.html").read_text(encoding="utf-8")

# 1. 用 Office mock 替换 office.js 引用（真实 taskpane 的 DOM 结构保持不变）
office_mock = """<script>
  window.__TASKPANE_LIVE = true;
  window.Office = {
    HostType: { Excel: 1 },
    AsyncResultStatus: { Succeeded: 1, Failed: 2 },
    onReady: (cb) => cb({ host: 1 }),
    context: { document: { settings: { get: () => null, set: () => {}, saveAsync: () => {} } }, ui: {} },
  };
  window.Excel = { run: async (fn) => { throw new Error("LIVE测试不应触发 Excel.run 写表"); } };
</script>"""
out = src.replace(
    '<script src="https://appsforoffice.microsoft.com/lib/1/hosted/office.js"></script>',
    office_mock,
)

# 2. 移除 echarts 引用（仅非 echarts 引擎的 demo 会用到，避免 CDN 依赖）
out = out.replace('<script src="lib/echarts.min.js"></script>', "<!-- echarts 本地存在，测试保留 -->\n  <script src='lib/echarts.min.js'></script>")

# 3. 追加自动验证脚本：调用 loadSamples → 默认选中第一个数据集 → 一键演示 → 汇报结果到 window.__LIVE_RESULT
auto = """
<script>
(async function autoTest() {
  const out = { steps: [], ok: true };
  const rec = (s) => { out.steps.push(s); if (!String(s.ok === undefined ? s : s).includes("ERROR")) { } console.log("[LIVE]", JSON.stringify(s)); };
  try {
    if (!window.loadSamples) { out.ok = false; out.err = "window.loadSamples 未定义（app-samples.js 未加载）"; }
    else {
      await window.loadSamples();
      const sel = document.getElementById("sample-select");
      rec({ step: "loadSamples", optCount: sel ? sel.options.length : -1 });
      if (sel && sel.options.length) {
        const btn = document.getElementById("btn-sample-demo");
        rec({ step: "btn-exists", demo: !!btn, write: !!document.getElementById("btn-sample-write") });
        btn.click();
        await new Promise(r => setTimeout(r, 800));
        const st = document.getElementById("status");
        rec({ step: "demo-clicked", status: st ? st.textContent : "(无status)", cls: st ? st.className : "" });
        rec({ step: "lastChart", has: !!window.__lastChart, type: window.__lastChart ? window.__lastChart.chart_type : null });
      } else {
        out.ok = false; out.err = "sample-select 无选项（loadSamples 失败）";
      }
    }
  } catch (e) {
    out.ok = false; out.err = e.message; out.stack = e.stack;
  }
  out.done = true;
  window.__LIVE_RESULT = out;
  console.log("[LIVE-FINAL]", JSON.stringify(out, null, 2));
})();
</script>"""
out = out.replace("</body>", auto + "\n</body>")

Path("webroot/_test_p20_live.html").write_text(out, encoding="utf-8", newline="\n")
print("已生成 webroot/_test_p20_live.html 字节数:", len(out))
print("office.js 是否已被替换:", "hosted/office.js" not in out)
