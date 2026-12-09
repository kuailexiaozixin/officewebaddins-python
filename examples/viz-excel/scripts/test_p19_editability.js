/* P19 可编辑性端到端测试（Node + mock）
   验证链路：insertPngWithDataArea（插入+写数据区）→ 改数据区值 → updateChartFromDataArea（读当前值→重渲→替换）。
   通过 vm 加载 commands.js，注入 mock 的 Office/Excel/fetch。
*/
const fs = require("fs");
const path = require("path");
const vm = require("vm");

// ---------- mock：内存数据模型 + 图片 ----------
const DB = { cells: [], shapes: [] };
function getCell(r, c) { return (DB.cells[r] && DB.cells[r][c] !== undefined) ? DB.cells[r][c] : null; }
function setCell(r, c, v) { if (!DB.cells[r]) DB.cells[r] = []; DB.cells[r][c] = v; }
function colCount() { let m = 0; DB.cells.forEach(row => { if (row) m = Math.max(m, row.length); }); return m; }
function colName(i) { let s = ""; i++; while (i > 0) { const rem = (i - 1) % 26; s = String.fromCharCode(65 + rem) + s; i = Math.floor((i - 1) / 26); } return s; }
function addr(r0, c0, r1, c1) { return "Sheet1!" + colName(c0) + (r0 + 1) + ":" + colName(c1) + (r1 + 1); }
function rc(addr) { const m = /([A-Z]+)(\d+):([A-Z]+)(\d+)/.exec(addr.replace(/^.*!/, "")); if (!m) return { r0: 0, c0: 0, r1: 0, c1: 0 }; const col = s => { let n = 0; for (const ch of s) n = n * 26 + (ch.charCodeAt(0) - 64); return n - 1; }; return { r0: parseInt(m[2], 10) - 1, c0: col(m[1]), r1: parseInt(m[4], 10) - 1, c1: col(m[3]) }; }
const selected = [["类别", "A", "B", "C", "D", "E"], ["组1", 1, 2, 3, 4, 5], ["组2", 3, 4, 5, 6, 7], ["组3", 5, 6, 7, 8, 9], ["组4", 7, 8, 9, 10, 11]];

const Office = {
  HostType: { Excel: 1 },
  AsyncResultStatus: { Succeeded: 1 },
  onReady: function (cb) { cb({ host: 1 }); },
  actions: { associate: function (name, fn) { Office._assoc = Office._assoc || {}; Office._assoc[name] = fn; } },
  context: {
    document: { settings: { _s: { vizTheme: "ggplot2" }, get: k => Office.context.document.settings._s[k] || null, set: (k, v) => { Office.context.document.settings._s[k] = v; }, saveAsync: cb => cb && cb() } },
    ui: { displayDialogAsync: (url, opts, cb) => cb && cb({ status: Office.AsyncResultStatus.Succeeded }) }
  }
};

const Excel = {
  run: async function (fn) {
    const ws = {
      shapes: {
        load: () => {},
        get items() { return DB.shapes; },
        addImage: (b64, opts) => { const img = { type: "Picture", name: "", left: opts.left, top: opts.top, width: opts.width, height: opts.height, delete: function () { const i = DB.shapes.indexOf(this); if (i >= 0) DB.shapes.splice(i, 1); } }; DB.shapes.push(img); return img; }
      },
      getCell: (r, c) => ({ getResizedRange: (dr, dc) => ({ set values(m) { for (let i = 0; i < m.length; i++) for (let j = 0; j < m[i].length; j++) setCell(r + i, c + j, m[i][j]); } }) }),
      getRangeByIndexes: (r0, c0, rows, cols) => ({ load: () => {}, get address() { return addr(r0, c0, r0 + rows - 1, c0 + cols - 1); } }),
      getRange: (a) => { const r = rc(a); return { load: () => {}, get values() { const v = []; for (let i = r.r0; i <= r.r1; i++) { const row = []; for (let j = r.c0; j <= r.c1; j++) row.push(getCell(i, j)); v.push(row); } return v; } }; }
    };
    const range = { values: selected, address: "Sheet1!A1:E5", load: () => {} };
    const ctx = {
      workbook: { getSelectedRange: () => range, getUsedRange: () => ({ load: () => {}, get columnCount() { return Math.max(colCount(), 1); } }), worksheets: { getActiveWorksheet: () => ws } },
      sync: async () => {}
    };
    return await fn(ctx);
  }
};

// fetch mock：/api/chart 返回假 PNG；/api/pending 返回空；/api/last-chart 返回最近类型
let chartCalls = 0;
function fetch(url, opts) {
  const u = String(url);
  if (u.indexOf("/api/chart") >= 0) {
    chartCalls++;
    const body = JSON.parse(opts.body);
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({ chart_type: body.chart_type, format: "svg", png_base64: "FAKE_PNG_" + chartCalls }) });
  }
  if (u.indexOf("/api/pending") >= 0) {
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({}) });
  }
  if (u.indexOf("/api/last-chart") >= 0) {
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({ chart_type: "bar" }) });
  }
  return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({}) });
}

// ---------- 加载 commands.js（vm 沙箱） ----------
// P19 模块化：按依赖顺序依次加载 commands-core → commands-charts → commands-register
const mods = ["commands-core.js", "commands-charts.js", "commands-register.js"];
const sandbox = { Office, Excel, fetch, console, Promise, URLSearchParams, encodeURIComponent, decodeURIComponent, setTimeout, clearTimeout, window: {} };
sandbox.window.Office = Office;
sandbox.window.Excel = Excel;
sandbox.window.fetch = fetch;
vm.createContext(sandbox);
for (const m of mods) {
  const code = fs.readFileSync(path.join(__dirname, "..", "webroot", "js", m), "utf8");
  vm.runInContext(code, sandbox);
}

const F = sandbox;

// ---------- 测试 ----------
(async () => {
  let pass = 0, fail = 0;
  const ok = (cond, msg) => { if (cond) { pass++; console.log("  PASS:", msg); } else { fail++; console.log("  FAIL:", msg); } };

  console.log("== 测试 1：插入时写数据区，name 记录类型+地址 ==");
  const data = { columns: ["类别", "A", "B"], rows: [["组1", 1, 2], ["组2", 3, 4]] };
  await F.insertPngWithDataArea("PNG1", "bar", data);
  ok(DB.shapes.length === 1, "插入 1 张图片");
  ok(DB.shapes[0].name.indexOf("VizExcel|bar|") === 0, "图片 name 记录 VizExcel|bar|地址，实际=" + DB.shapes[0].name);
  const da = DB.shapes[0].name.split("|")[2];
  ok(!!da, "name 含数据区地址");
  const r = rc(da);
  ok(getCell(r.r0, r.c0) === "类别", "数据区首单元格 = 表头「类别」");
  ok(getCell(r.r0 + 1, r.c0 + 1) === 1, "数据区(组1,A) = 1");
  ok(getCell(r.r0 + 2, r.c0 + 2) === 4, "数据区(组2,B) = 4");

  console.log("== 测试 2：改数据区 → updateChartFromDataArea 读当前值重渲替换 ==");
  setCell(r.r0 + 1, r.c0 + 1, 999);
  setCell(r.r0 + 2, r.c0 + 2, 888);
  const beforeCalls = chartCalls;
  const ev = { completed: () => {} };
  await F.updateChartFromDataArea(ev);
  ok(chartCalls === beforeCalls + 1, "触发一次 /api/chart 重渲");
  ok(DB.shapes.length === 1, "替换后仍为 1 张图片（删旧+插新）");
  ok(DB.shapes[0].name.indexOf("VizExcel|bar|") === 0, "替换后 name 仍记录类型+数据区");
  ok(DB.shapes[0].name.split("|")[2] === da, "替换后数据区地址保持不变（可继续编辑）");
  ok(getCell(r.r0 + 1, r.c0 + 1) === 999, "数据区新值 999 保留（用户编辑未丢失）");

  console.log("== 测试 3：applyStyleToLastChart 打开面板（pending 通道） ==");
  await F.applyStyleToLastChart(ev);
  ok(true, "applyStyleToLastChart 不抛错（pending 通道）");

  console.log("== 汇总：", pass, "PASS /", fail, "FAIL ==");
  process.exit(fail ? 1 : 0);
})().catch(e => { console.error("测试异常：", e); process.exit(1); });
