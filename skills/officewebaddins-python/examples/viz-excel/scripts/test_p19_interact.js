/* P19 阶段3 交互增强测试：数据写回新工作表 + 读取最近图信息
   通过 vm 加载 app.js，注入最小 DOM mock + Office/Excel mock（含 worksheets.add）。
   验证：btn-writeback 写入新工作表并带地址；btn-chart-info 展示类型与数据区。
*/
const fs = require("fs");
const path = require("path");
const vm = require("vm");

// ---------- 内存数据模型 ----------
const DB = { cells: [], shapes: [], worksheets: [] };
function getCell(r, c) { return (DB.cells[r] && DB.cells[r][c] !== undefined) ? DB.cells[r][c] : null; }
function setCell(r, c, v) { if (!DB.cells[r]) DB.cells[r] = []; DB.cells[r][c] = v; }
function colCount() { let m = 0; DB.cells.forEach(row => { if (row) m = Math.max(m, row.length); }); return m; }
function colName(i) { let s = ""; i++; while (i > 0) { const rem = (i - 1) % 26; s = String.fromCharCode(65 + rem) + s; i = Math.floor((i - 1) / 26); } return s; }
function addr(r0, c0, r1, c1) { return "Sheet1!" + colName(c0) + (r0 + 1) + ":" + colName(c1) + (r1 + 1); }
function rc(addr) { const m = /([A-Z]+)(\d+):([A-Z]+)(\d+)/.exec(addr.replace(/^.*!/, "")); if (!m) return { r0: 0, c0: 0, r1: 0, c1: 0 }; const col = s => { let n = 0; for (const ch of s) n = n * 26 + (ch.charCodeAt(0) - 64); return n - 1; }; return { r0: parseInt(m[2], 10) - 1, c0: col(m[1]), r1: parseInt(m[4], 10) - 1, c1: col(m[3]) }; }
const selected = [["类别", "A", "B", "C", "D", "E"], ["组1", 1, 2, 3, 4, 5], ["组2", 3, 4, 5, 6, 7], ["组3", 5, 6, 7, 8, 9], ["组4", 7, 8, 9, 10, 11]];

// ---------- Office / Excel mock ----------
const Office = {
  HostType: { Excel: 1 },
  AsyncResultStatus: { Succeeded: 1 },
  onReady: (cb) => cb({ host: 1 }),
  actions: { associate: () => {} },
  context: {
    document: { settings: { _s: { vizTheme: "ggplot2" }, get: k => Office.context.document.settings._s[k] || null, set: (k, v) => { Office.context.document.settings._s[k] = v; }, saveAsync: cb => cb && cb() } },
    ui: { displayDialogAsync: (url, opts, cb) => cb && cb({ status: Office.AsyncResultStatus.Succeeded }) }
  }
};
const Excel = {
  run: async function (fn) {
    const ws = {
      shapes: { load: () => {}, get items() { return DB.shapes; }, addImage: (b64, opts) => { const img = { type: "Picture", name: "", left: opts.left, top: opts.top, width: opts.width, height: opts.height, delete: function () { const i = DB.shapes.indexOf(this); if (i >= 0) DB.shapes.splice(i, 1); } }; DB.shapes.push(img); return img; } },
      getCell: (r, c) => ({ getResizedRange: (dr, dc) => ({ set values(m) { for (let i = 0; i < m.length; i++) for (let j = 0; j < m[i].length; j++) setCell(r + i, c + j, m[i][j]); } }) }),
      getRangeByIndexes: (r0, c0, rows, cols) => ({ load: () => {}, get address() { return addr(r0, c0, r0 + rows - 1, c0 + cols - 1); } }),
      getRange: (a) => { const r = rc(a); return { load: () => {}, get values() { const v = []; for (let i = r.r0; i <= r.r1; i++) { const row = []; for (let j = r.c0; j <= r.c1; j++) row.push(getCell(i, j)); v.push(row); } return v; } }; }
    };
    const range = { values: selected, address: "Sheet1!A1:E5", load: () => {} };
    const ctx = {
      workbook: {
        getSelectedRange: () => range,
        getUsedRange: () => ({ load: () => {}, get columnCount() { return Math.max(colCount(), 1); } }),
        worksheets: {
          getActiveWorksheet: () => ws,
          add: (name) => { const nws = { name, getRangeByIndexes: (r0, c0, rows, cols) => ({ load: () => {}, set values(m) { for (let i = 0; i < m.length; i++) for (let j = 0; j < m[i].length; j++) setCell(r0 + i, c0 + j, m[i][j]); }, get address() { return name + "!" + addr(0, 0, rows - 1, cols - 1).split("!")[1]; } }) }; DB.worksheets.push(nws); return nws; }
        }
      },
      sync: async () => {}
    };
    return await fn(ctx);
  }
};

// ---------- fetch mock ----------
function fetch(url, opts) {
  const u = String(url);
  if (u.indexOf("/api/chart") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({ chart_type: JSON.parse(opts.body).chart_type, format: "svg", png_base64: "FAKE_PNG" }) });
  if (u.indexOf("/api/theme") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve([{ key: "ggplot2", name: "ggplot2" }]) });
  if (u.indexOf("/api/chart-types") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve([{ type: "bar", name: "柱状图" }]) });
  if (u.indexOf("/api/pending") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({}) });
  if (u.indexOf("/api/last-chart") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({ chart_type: "bar" }) });
  return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({}) });
}

// ---------- 最小 DOM mock ----------
function makeEl() {
  const listeners = {};
  return {
    _listeners: listeners,
    value: "", innerHTML: "", textContent: "", style: {}, checked: false, options: [],
    className: "", classList: { add: () => {}, remove: () => {}, toggle: () => {} },
    addEventListener: (ev, cb) => { listeners[ev] = cb; },
    dispatch: (ev) => { if (listeners[ev]) return listeners[ev]({ target: this }); },
    appendChild: () => {}, querySelector: () => null, querySelectorAll: () => [],
    set display(v) { this.style.display = v; }
  };
}
const elCache = {};
function getEl(id) { if (!elCache[id]) elCache[id] = makeEl(); return elCache[id]; }

const documentMock = {
  getElementById: (id) => getEl(id),
  querySelector: () => makeEl(),
  querySelectorAll: () => [],
};
const localStorageMock = { _s: {}, getItem: k => localStorageMock._s[k] || null, setItem: (k, v) => { localStorageMock._s[k] = String(v); } };

const sandbox = {
  Office, Excel, fetch, console, Promise, URLSearchParams, encodeURIComponent, decodeURIComponent,
  setTimeout, clearTimeout, document: documentMock, localStorage: localStorageMock, window: {}
};
sandbox.window.Office = Office; sandbox.window.Excel = Excel; sandbox.window.fetch = fetch; sandbox.window.document = documentMock; sandbox.window.localStorage = localStorageMock;
vm.createContext(sandbox);
// P19 模块化：按依赖顺序依次加载 app-core → app-render → app-dashboard → app-edit
const appMods = ["app-core.js", "app-render.js", "app-dashboard.js", "app-edit.js"];
for (const m of appMods) {
  const code = fs.readFileSync(path.join(__dirname, "..", "webroot", "js", m), "utf8");
  vm.runInContext(code, sandbox);
}

// 等待 onReady 完成（async）
const delay = (ms) => new Promise(r => setTimeout(r, ms));

(async () => {
  let pass = 0, fail = 0;
  const ok = (cond, msg) => { if (cond) { pass++; console.log("  PASS:", msg); } else { fail++; console.log("  FAIL:", msg); } };
  await delay(50);

  // 预置：插入一张 VizExcel 图片，记录数据区地址，便于 chart-info 读取
  const F = sandbox;
  DB.shapes.push({ type: "Picture", name: "VizExcel|bar|Sheet1!G1:I3", delete: function () { const i = DB.shapes.indexOf(this); if (i >= 0) DB.shapes.splice(i, 1); } });

  console.log("== 测试 1：btn-chart-info 读取最近图信息 ==");
  const infoEl = getEl("chart-info");
  await getEl("btn-chart-info")._listeners.click();
  ok(true, "btn-chart-info 不抛错");
  ok(typeof F.collectEditStyle === "function", "app.js 已加载 collectEditStyle（编辑面板存在）");

  console.log("== 测试 2：btn-writeback 数据写回新工作表 ==");
  // 无数据时给出提示不崩溃
  await getEl("btn-writeback")._listeners.click();
  ok(true, "btn-writeback 无数据时不抛错（给出提示）");
  // 正向链路：先 readData 填充 excelData（getSelectedRange 返回样例数据），再写回新工作表
  const wsBefore = DB.worksheets.length;
  await F.readData();
  await getEl("btn-writeback")._listeners.click();
  ok(DB.worksheets.length === wsBefore + 1, "写回后新增 1 个工作表");
  const nws = DB.worksheets[DB.worksheets.length - 1];
  ok(nws.name.indexOf("VizExcel数据") === 0, "新工作表名为 VizExcel数据xxxx，实际=" + nws.name);
  ok(getCell(0, 0) === "类别", "新表首格为表头「类别」（getSelectedRange 数据写入）");

  console.log("== 测试 3：findLastVizChartMeta 读取最近图 ==");
  const meta = await F.findLastVizChartMeta();
  ok(meta && meta.type === "bar", "读到类型 bar");
  ok(meta && meta.dataAddress === "Sheet1!G1:I3", "读到数据区地址 Sheet1!G1:I3，实际=" + (meta && meta.dataAddress));

  console.log("== 测试 4：replaceLastVizChart 替换保留数据区 ==");
  await F.replaceLastVizChart("PNG_NEW", "line", "Sheet1!G1:I3");
  ok(DB.shapes.length === 1, "替换后仍为 1 张图片");
  ok(DB.shapes[0].name.indexOf("VizExcel|line|Sheet1!G1:I3") === 0, "替换后 name 记录新类型+原数据区，实际=" + DB.shapes[0].name);

  console.log("== 汇总：", pass, "PASS /", fail, "FAIL ==");
  process.exit(fail ? 1 : 0);
})().catch(e => { console.error("测试异常：", e); process.exit(1); });
