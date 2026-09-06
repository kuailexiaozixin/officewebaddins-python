# 生成 webroot/_test_p22_demo.html：复用真实 taskpane.html DOM + Office mock，
# 在真实 Edge 中复现「一键演示」，观察 console 崩溃/异常（用完即删）。
from pathlib import Path

src = Path("webroot/taskpane.html").read_text(encoding="utf-8")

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
out = out.replace('<script src="lib/echarts.min.js"></script>',
                  "<!-- echarts 本地存在 -->\n  <script src='lib/echarts.min.js'></script>")

auto = """
<script>
(async function autoTest() {
  const out = { steps: [], ok: true };
  const rec = (s) => { out.steps.push(s); console.log("[LIVE]", JSON.stringify(s)); };
  try {
    await new Promise(r => setTimeout(r, 700));
    // 等示例数据面板就绪
    if (!window.loadSamples) { out.ok = false; out.err = "loadSamples 未定义"; }
    else {
      await window.loadSamples();
      const sel = document.getElementById("sample-select");
      rec({ step: "samples", count: sel ? sel.options.length : -1 });
      if (sel && sel.options.length) {
        // 触发第一个数据集 + 一键演示（与用户操作一致：不切换数据集，直接点一键演示）
        const demo = document.getElementById("btn-sample-demo");
        rec({ step: "demo-btn", exists: !!demo });
        demo.click();
        await new Promise(r => setTimeout(r, 1500));
        const st = document.getElementById("status");
        rec({ step: "after-demo", status: st ? st.textContent : "(无)", cls: st ? st.className : "" });
        rec({ step: "lastChart", has: !!window.__lastChart, type: window.__lastChart ? window.__lastChart.chart_type : null });
        rec({ step: "canvas-html", len: (document.getElementById("chart-canvas")||{}).innerHTML ? document.getElementById("chart-canvas").innerHTML.length : -1 });
      } else {
        out.ok = false; out.err = "sample-select 无选项";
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

Path("webroot/_test_p22_demo.html").write_text(out, encoding="utf-8", newline="\n")
print("已生成 webroot/_test_p22_demo.html 字节数:", len(out))
print("office.js 已替换:", "hosted/office.js" not in out)
