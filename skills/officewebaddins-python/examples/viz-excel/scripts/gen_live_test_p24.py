# -*- coding: utf-8 -*-
"""生成 webroot/_test_p24_insert.html：复用真实 taskpane.html DOM + 记录型 Office mock，
在真实 Edge 中完整复现「一键演示→点击插入到Excel」，上报 feLog 到真实后端 /api/log。
用于定位 P1「插入到 Excel 无反应」的前端链路断点（用完即删）。"""
from pathlib import Path

src = Path("webroot/taskpane.html").read_text(encoding="utf-8")

office_mock = """<script>
  window.__TASKPANE_LIVE = true;
  // 记录型 Excel mock：完整实现 ctx 链，记录每一步调用，捕获真实前端插入参数
  window.__FE_LOG = [];
  const log = (...a) => { const s = a.map(x => typeof x === 'string' ? x : JSON.stringify(x)).join(' '); window.__FE_LOG.push(s); console.log("[FE]", s); };
  const makeRange = (name) => ({ name, _v: undefined, values: undefined,
    load: function(k){ log("range.load", name, k); return this; },
    getResizedRange: function(r,c){ log("getResizedRange", name, r, c); return makeRange(name+"+resize"); },
  });
  const makeWs = () => ({
    name: "WS",
    getCell: function(r,c){ log("getCell", r, c); return makeRange("cell("+r+","+c+")"); },
    getRangeByIndexes: function(r,c,n,k){ log("getRangeByIndexes", r,c,n,k); return makeRange("idx("+r+","+c+","+n+","+k+")"); },
    shapes: { addImage: function(b64, opt){ log("shapes.addImage CALLED", "b64len="+(b64?b64.length:0), "opt="+JSON.stringify(opt)); return { name:"" }; } },
  });
  const makeCtx = () => ({
    workbook: { getActiveWorksheet: function(){ log("getActiveWorksheet"); return makeWs(); },
                getUsedRange: function(){ log("getUsedRange"); return makeRange("used"); },
                worksheets: { getActiveWorksheet: function(){ log("worksheets.getActiveWorksheet"); return makeWs(); } } },
    sync: async function(){ log("ctx.sync"); },
  });
  window.Office = {
    HostType: { Excel: 1 },
    AsyncResultStatus: { Succeeded: 1, Failed: 2 },
    onReady: (cb) => cb({ host: 1 }),
    context: { document: { settings: { get: () => null, set: () => {}, saveAsync: () => {} } }, ui: {} },
  };
  window.Excel = { run: async (fn) => { log("Excel.run CALLED"); return fn(makeCtx()); } };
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
  const rec = (s) => { console.log("[LIVE-P24]", JSON.stringify(s)); try { fetch("/api/log", {method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify({msg:"[LIVE-P24] "+JSON.stringify(s)})}).catch(()=>{}); } catch(e){} };
  const out = { steps: [], ok: true };
  try {
    await new Promise(r => setTimeout(r, 900));
    if (!window.loadSamples) { out.ok=false; out.err="loadSamples 未定义"; }
    else {
      await window.loadSamples();
      const sel = document.getElementById("sample-select");
      rec({ step:"samples", count: sel?sel.options.length:-1 });
      const demo = document.getElementById("btn-sample-demo");
      rec({ step:"demo-btn", exists: !!demo });
      if (demo) demo.click();
      await new Promise(r => setTimeout(r, 1800));
      const st = document.getElementById("status");
      rec({ step:"after-demo", status: st?st.textContent:"(无)", cls: st?st.className:"" });
      rec({ step:"lastChart", has: !!window.__lastChart, type: window.__lastChart?window.__lastChart.chart_type:null,
            png: window.__lastChart && window.__lastChart.png_base64 ? window.__lastChart.png_base64.length : 0 });
      // 点击「插入到 Excel」
      const btn = document.getElementById("btn-export-excel");
      rec({ step:"insert-btn", exists: !!btn });
      if (btn) btn.click();
      await new Promise(r => setTimeout(r, 1200));
      const st2 = document.getElementById("status");
      rec({ step:"after-insert", status: st2?st2.textContent:"(无)", cls: st2?st2.className:"" });
      rec({ step:"feLog-total", n: window.__FE_LOG.length });
      out.steps = window.__FE_LOG;
    }
  } catch(e){ out.ok=false; out.err=e.message; out.stack=e.stack; }
  out.done = true;
  window.__LIVE_RESULT = out;
  console.log("[LIVE-P24-FINAL]", JSON.stringify(out, null, 2));
  try { fetch("/api/log", {method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify({msg:"[LIVE-P24-FINAL] "+JSON.stringify(out)})}).catch(()=>{}); } catch(e){}
})();
</script>"""
out = out.replace("</body>", auto + "\n</body>")
out = out.replace("v=23", "v=24")

Path("webroot/_test_p24_insert.html").write_text(out, encoding="utf-8")
print("生成 webroot/_test_p24_insert.html", len(out))
