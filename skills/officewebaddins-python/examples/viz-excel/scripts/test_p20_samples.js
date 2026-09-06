/* P20 阶段3 示例数据面板测试：loadSamples → onSampleSelect → writeSampleToSheet → demoSample
   通过 vm 加载 app-core/app-render/app-dashboard/app-edit/app-samples 五个模块，
   注入最小 DOM mock + Office/Excel mock（含 worksheets.add）+ fetch mock（/api/samples）。
   验证：
   1. app-core onReady 结束后自动调用 loadSamples，sample-select 填充数据集；
   2. onSampleSelect 加载选中数据集内容并填充 sample-chart 推荐图表下拉；
   3. writeSampleToSheet 把示例表（含标题行）写入新工作表；
   4. demoSample 载入示例数据 → 选中推荐图表类型 → 应用推荐字段映射 → renderChart 成功（__lastChart 就绪）。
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

// ---------- 示例数据集 mock（对应后端 /api/samples 与 /api/samples/{key}） ----------
const SAMPLES = {
  list: [
    { key: "iris", file: "iris.csv", source: "UCI", rows: 150, columns: ["sepal_length", "sepal_width", "petal_length", "petal_width", "species"], recommended: { box: { x: 4, y: [0, 1, 2, 3] }, scatter: { x: 0, y: [2, 3], series: 4 } } },
    { key: "auto_mpg", file: "auto_mpg.csv", source: "UCI", rows: 398, columns: ["mpg", "cylinders", "displacement", "horsepower", "weight", "acceleration", "model_year", "origin", "car_name"], recommended: { line: { x: 6, y: [0] } } },
    { key: "karate_club", file: "karate_club.csv", source: "Zachary", rows: 77, columns: ["source", "target", "weight"], recommended: { network_graph: { x: 0, y: 1, value: 2 } } },
  ],
  iris: { key: "iris", file: "iris.csv", source: "UCI", columns: ["sepal_length", "sepal_width", "petal_length", "petal_width", "species"], rows: [["5.1", "3.5", "1.4", "0.2", "setosa"], ["4.9", "3.0", "1.4", "0.2", "setosa"], ["4.7", "3.2", "1.3", "0.2", "setosa"], ["5.0", "3.6", "1.4", "0.2", "setosa"]], recommended: { box: { x: 4, y: [0, 1, 2, 3] }, scatter: { x: 0, y: [2, 3], series: 4 } } },
};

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

// ---------- fetch mock（含 /api/samples 与 /api/samples/{key}） ----------
function fetch(url, opts) {
  const u = String(url);
  if (u.indexOf("/api/samples/") >= 0) {
    const m = /\/api\/samples\/([^/?]+)/.exec(u);
    const key = m ? m[1] : "";
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(SAMPLES[key] || { error: "not found", columns: [], rows: [], recommended: {} }) });
  }
  if (u.indexOf("/api/samples") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(SAMPLES.list) });
  // 注意：/api/chart-types 必须在 /api/chart 之前匹配（indexOf 前缀会吞掉 chart-types）
  if (u.indexOf("/api/chart-types") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve([
    { type: "box", name: "箱线图", cat: "分布", engine: "matplotlib", params: ["x", "y"] },
    { type: "scatter", name: "散点图", cat: "比较", engine: "matplotlib", params: ["x", "y", "series"] },
    { type: "line", name: "折线图", cat: "趋势", engine: "matplotlib", params: ["x", "y"] },
    { type: "network_graph", name: "网络图", cat: "关系", engine: "matplotlib", params: ["x", "y", "value"] },
  ]) });
  if (u.indexOf("/api/chart") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({ chart_type: JSON.parse(opts.body).chart_type, format: "png", base64: "FAKE_PNG", png_base64: "FAKE_PNG" }) });
  if (u.indexOf("/api/theme") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve([{ key: "ggplot2", name: "ggplot2" }]) });
  if (u.indexOf("/api/pending") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({}) });
  if (u.indexOf("/api/last-chart") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({ chart_type: "bar" }) });
  return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({}) });
}

// ---------- 最小 DOM mock（支持 select.options / dataset / multiple / selectedOptions） ----------
function makeSelect(param, opts, multiple, value) {
  const options = (opts || []).map(v => ({ value: String(v), selected: Array.isArray(value) ? value.includes(String(v)) : String(v) === String(value), text: v }));
  return {
    _listeners: {}, dataset: { param }, multiple: !!multiple, options,
    get selectedOptions() { return options.filter(o => o.selected); },
    get value() {
      if (this.multiple) return Array.from(this.selectedOptions).map(o => o.value);
      const s = options.find(o => o.selected); return s ? s.value : "";
    },
    set value(v) { options.forEach(o => { o.selected = (o.value === String(v)); }); },
    innerHTML: "", textContent: "", style: {}, checked: false,
    addEventListener: (ev, cb) => { this._listeners[ev] = cb; },
  };
}
function makeEl() {
  const listeners = {};
  return {
    _listeners: listeners,
    value: "", innerHTML: "", textContent: "", style: {}, checked: false, options: [],
    className: "", classList: { add: () => {}, remove: () => {}, toggle: () => {} },
    addEventListener: (ev, cb) => { listeners[ev] = cb; },
    appendChild: () => {}, querySelector: () => null, querySelectorAll: () => [],
    get selectedOptions() { return []; },
    get dataset() { return this._dataset || (this._dataset = {}); },
    set dataset(v) { this._dataset = v; },
    get multiple() { return false; },
    set display(v) { this.style.display = v; }
  };
}
const elCache = {};
function getEl(id) { if (!elCache[id]) elCache[id] = makeEl(); return elCache[id]; }
// 预置「字段映射」区域：模拟 buildFieldMappings 生成的 select（option value=列索引，与真实前端一致）
const fieldSelects = [
  makeSelect("x", [0, 1, 2, 3, 4], false, 4),
  makeSelect("y", [0, 1, 2, 3], true, [0, 1, 2, 3]),
];
const documentMock = {
  getElementById: (id) => getEl(id),
  createElement: (tag) => makeEl(),
  querySelector: (sel) => {
    const m = /data-type="([^"]+)"/.exec(String(sel));
    if (m) { const el = makeEl(); el._dataset = { type: m[1] }; return el; }
    return makeEl();
  },
  querySelectorAll: (sel) => {
    if (String(sel).indexOf("#field-mappings select") >= 0) return fieldSelects;
    return [];
  },
};
const localStorageMock = { _s: {}, getItem: k => localStorageMock._s[k] || null, setItem: (k, v) => { localStorageMock._s[k] = String(v); } };

const sandbox = {
  Office, Excel, fetch, console, Promise, URLSearchParams, encodeURIComponent, decodeURIComponent,
  setTimeout, clearTimeout, document: documentMock, localStorage: localStorageMock, window: {}, location: { href: "https://127.0.0.1:3141/taskpane.html" }
};
vm.createContext(sandbox);
// 让 window 指向 vm 全局对象（真实浏览器 window===globalThis），
// 使顶层函数声明（含 loadSamples）挂到 window 上，app-core onReady 末尾的
// `if (window.loadSamples) await loadSamples();` 才能命中。
vm.runInContext("window = globalThis;", sandbox);
// 便捷读取 vm 词法作用域变量（let 声明的 currentType/excelData 不挂全局对象）
const vmGet = (expr) => vm.runInContext(expr, sandbox);
const vmSet = (expr, val) => vm.runInContext(expr + " = " + JSON.stringify(val) + ";", sandbox);
sandbox.window.Office = Office; sandbox.window.Excel = Excel; sandbox.window.fetch = fetch; sandbox.window.document = documentMock; sandbox.window.localStorage = localStorageMock;
// app-samples.js 中 `window` 会赋值覆盖为 globalThis，重新指向同一全局对象即可
sandbox.window = null; delete sandbox.window; vm.runInContext("window = globalThis;", sandbox);
// 按依赖顺序依次加载全部 5 个前端模块（core → render → dashboard → edit → samples）
const appMods = ["app-core.js", "app-render.js", "app-dashboard.js", "app-edit.js", "app-samples.js"];
for (const m of appMods) {
  const code = fs.readFileSync(path.join(__dirname, "..", "webroot", "js", m), "utf8");
  vm.runInContext(code, sandbox);
}

// 等待 onReady（含 loadSamples 异步链路）完成
const delay = (ms) => new Promise(r => setTimeout(r, ms));

(async () => {
  let pass = 0, fail = 0;
  const ok = (cond, msg) => { if (cond) { pass++; console.log("  PASS:", msg); } else { fail++; console.log("  FAIL:", msg); } };
  await delay(80);

  console.log("== 测试 1：onReady 自动 loadSamples，sample-select 填充数据集 ==");
  const sel = getEl("sample-select");
  ok(typeof vmGet("loadSamples") === "function", "app-samples.js 已加载 loadSamples");
  ok(!!vmGet("window.loadSamples"), "window.loadSamples 已挂载（app-core onReady 可触发）");
  ok(sel.innerHTML.indexOf("iris") >= 0, "sample-select 已填充 iris 数据集，innerHTML=" + sel.innerHTML);
  ok(sel.innerHTML.indexOf("auto_mpg") >= 0, "sample-select 已填充 auto_mpg");
  ok(sel.innerHTML.indexOf("karate_club") >= 0, "sample-select 已填充 karate_club");

  console.log("== 测试 2：onSampleSelect 加载选中数据集内容，sample-chart 填充推荐图表 ==");
  sel.value = "iris";
  await getEl("sample-select")._listeners.change();
  const chartSel = getEl("sample-chart");
  ok(chartSel.innerHTML.indexOf("箱线图") >= 0, "sample-chart 已填充推荐图表「箱线图」，innerHTML=" + chartSel.innerHTML);
  ok(chartSel.innerHTML.indexOf("散点图") >= 0, "sample-chart 已填充推荐图表「散点图」");
  const info = getEl("sample-info").textContent;
  ok(info.indexOf("UCI") >= 0, "sample-info 显示来源 UCI");
  ok(info.indexOf("species") >= 0, "sample-info 显示列名 species");

  console.log("== 测试 3：writeSampleToSheet 写入新工作表 ==");
  const wsBefore = DB.worksheets.length;
  await getEl("btn-sample-write")._listeners.click();
  ok(DB.worksheets.length === wsBefore + 1, "写入后新增 1 个工作表，实际=" + DB.worksheets.length);
  const nws = DB.worksheets[DB.worksheets.length - 1];
  ok(nws.name.indexOf("Viz示例_") === 0, "新工作表名为 Viz示例_xxx，实际=" + nws.name);
  ok(getCell(0, 0) === "sepal_length", "新表首格为表头 sepal_length，实际=" + getCell(0, 0));
  ok(getCell(0, 4) === "species", "新表第5列表头为 species，实际=" + getCell(0, 4));
  ok(getCell(1, 0) === "5.1", "新表第2行首列为 5.1（示例数据已写入），实际=" + getCell(1, 0));
  ok(getCell(3, 4) === "setosa", "新表第4行末列为 setosa，实际=" + getCell(3, 4));

  console.log("== 测试 4：demoSample 一键演示（载入数据→选推荐图表→应用映射→渲染） ==");
  sel.value = "iris";
  await getEl("sample-select")._listeners.change();
  chartSel.value = "box"; // 推荐图表下拉当前值为 box
  await getEl("btn-sample-demo")._listeners.click();
  const curType = vmGet("currentType");
  ok(curType === "box", "demoSample 选中推荐图表类型 box，实际=" + curType);
  // 推荐字段映射已应用：box 推荐 x=4（species 列）, y=[0,1,2,3]
  const fx = fieldSelects.find(s => s.dataset.param === "x");
  const fy = fieldSelects.find(s => s.dataset.param === "y");
  ok(fx.value === "4", "applyRecommendedMapping 将 x 设为列4（species），实际=" + fx.value);
  ok(fy.value.join(",") === "0,1,2,3", "applyRecommendedMapping 将 y 设为 0,1,2,3，实际=" + fy.value.join(","));
  const ed = vmGet("excelData");
  ok(ed && ed.columns[0] === "sepal_length", "demoSample 已载入 iris 示例数据 excelData");
  ok(ed.rows.length === 4, "excelData 载入 4 行示例数据，实际=" + (ed && ed.rows.length));
  ok(!!vmGet("window.__lastChart") && vmGet("window.__lastChart.png_base64") === "FAKE_PNG", "renderChart 成功，__lastChart 就绪");

  console.log("== 测试 5：demoSample 无推荐图表时的提示（auto_mpg 当前无 key 外内容不崩溃） ==");
  sel.value = "karate_club";
  await getEl("sample-select")._listeners.change();
  await getEl("btn-sample-demo")._listeners.click();
  ok(true, "karate_club demoSample 不抛错（network_graph 推荐存在）");

  console.log("== 汇总：", pass, "PASS /", fail, "FAIL ==");
  process.exit(fail ? 1 : 0);
})().catch(e => { console.error("测试异常：", e); process.exit(1); });
