# 生成 webroot/_test_p21_live.html：复用真实 taskpane.html DOM，把 office.js 换成 Office mock，
# 供真实 Edge 验证 P21 修改：chip 图标渲染 / 面板标题去术语 / flow-guide 说明条（用完即删）。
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
                  "<!-- echarts 本地存在，测试保留 -->\n  <script src='lib/echarts.min.js'></script>")

auto = """
<script>
(async function autoTest() {
  const out = { steps: [], ok: true };
  const rec = (s) => { out.steps.push(s); console.log("[LIVE]", JSON.stringify(s)); };
  try {
    await new Promise(r => setTimeout(r, 600));
    // 1) chartTypes 是否就绪 + chip 渲染
    const chips = document.querySelectorAll("#chart-groups .chip");
    rec({ step: "chartTypes", len: typeof chartTypes !== "undefined" ? chartTypes.length : -1 });
    rec({ step: "chipCount", n: chips.length });
    rec({ step: "chipWithIcon", n: document.querySelectorAll("#chart-groups .chip .chip-icon").length });
    const first = chips[0] ? chips[0].querySelector(".chip-icon") : null;
    rec({ step: "firstIconSrc", src: first ? first.getAttribute("src") : null,
          loaded: first ? (first.complete && first.naturalWidth > 0) : null });
    // 2) 面板标题术语检查
    const titles = [...document.querySelectorAll(".panel-title")].map(t => t.innerText);
    rec({ step: "panelTitles", titles });
    rec({ step: "hasTerm", has: titles.some(t => /P19|P20|对标/.test(t)) });
    // 3) flow-guide 说明条
    const fg = document.querySelector(".flow-guide");
    rec({ step: "flowGuide", text: fg ? fg.innerText.replace(/\\n/g, " | ") : null });
    // 4) 图片是否真实加载成功
    const imgs = [...document.querySelectorAll("#chart-groups .chip .chip-icon")];
    const loadedOk = imgs.filter(i => i.complete && i.naturalWidth > 0).length;
    rec({ step: "iconLoaded", loaded: loadedOk, total: imgs.length });
    out.ok = loadedOk > 0;
  } catch (e) {
    out.ok = false; out.err = e.message; out.stack = e.stack;
  }
  out.done = true;
  window.__LIVE_RESULT = out;
  console.log("[LIVE-FINAL]", JSON.stringify(out, null, 2));
})();
</script>"""
out = out.replace("</body>", auto + "\n</body>")

Path("webroot/_test_p21_live.html").write_text(out, encoding="utf-8", newline="\n")
print("已生成 webroot/_test_p21_live.html 字节数:", len(out))
print("office.js 是否已被替换:", "hosted/office.js" not in out)
