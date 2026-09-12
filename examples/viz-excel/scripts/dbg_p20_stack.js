// 定位主测试 onReady 初始化失败根因：patch app-core 的 catch 以打印堆栈
const fs = require("fs"), path = require("path"), vm = require("vm");
const base = "webroot/js/";
let code_core = fs.readFileSync(base + "app-core.js", "utf8");
code_core = code_core.replace(
  'setStatus("初始化失败：" + e.message, "error");',
  'console.error("INIT_ERR_STACK:", e && e.stack); setStatus("初始化失败：" + e.message, "error");'
);
const code_samples = fs.readFileSync(base + "app-samples.js", "utf8");
const code_render = fs.readFileSync(base + "app-render.js", "utf8");

// —— 复制主测试的 mock ——
const DB = { cells: [], shapes: [], worksheets: [] };
const selected = [["类别", "A", "B", "C", "D", "E"]];
const SAMPLES = {
  list: [{ key: "iris", file: "iris.csv", source: "UCI", rows: 150, columns: ["sepal_length", "sepal_width", "petal_length", "petal_width", "species"], recommended: { box: { x: 4, y: [0,1,2,3] } } }],
  iris: { key: "iris", file: "iris.csv", source: "UCI", columns: ["sepal_length", "sepal_width", "petal_length", "petal_width", "species"], rows: [["5.1","3.5","1.4","0.2","setosa"]], recommended: { box: { x: 4, y: [0,1,2,3] } } },
};
const Office = {
  HostType: { Excel: 1 }, AsyncResultStatus: { Succeeded: 1 },
  onReady: (cb) => cb({ host: 1 }), actions: { associate: () => {} },
  context: { document: { settings: { _s: { vizTheme: "ggplot2" }, get: k => Office.context.document.settings._s[k] || null, set: (k,v)=>{}, saveAsync: cb => cb && cb() } }, ui: {} }
};
const Excel = { run: async (fn) => { const ctx = { workbook: { getSelectedRange: () => ({ values: selected, load: () => {} }), getUsedRange: () => ({ load: () => {}, get columnCount() { return 1; } }), worksheets: { getActiveWorksheet: () => ({ shapes: { items: DB.shapes } }), add: (n) => ({ name: n }) } }, sync: async () => {} }; return await fn(ctx); } };
function fetch(url, opts) {
  const u = String(url);
  if (u.indexOf("/api/samples/") >= 0) { const m = /\/api\/samples\/([^/?]+)/.exec(u); return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(SAMPLES[m ? m[1] : ""] || { error: "nf", columns: [], rows: [], recommended: {} }) }); }
  if (u.indexOf("/api/samples") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(SAMPLES.list) });
  if (u.indexOf("/api/chart") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({ chart_type: JSON.parse(opts.body).chart_type, format: "png", base64: "FAKE", png_base64: "FAKE" }) });
  if (u.indexOf("/api/theme") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve([{ key: "ggplot2", name: "ggplot2" }]) });
  if (u.indexOf("/api/chart-types") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve([{ type: "box", name: "箱线图", cat: "分布", engine: "matplotlib" }]) });
  if (u.indexOf("/api/pending") >= 0) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({}) });
  return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({}) });
}
function makeEl() { const l = {}; return { _listeners: l, value: "", innerHTML: "", textContent: "", style: {}, checked: false, options: [], className: "", classList: { add(){}, remove(){}, toggle(){} }, addEventListener: (ev, cb) => { l[ev] = cb; }, appendChild: () => {}, querySelector: () => null, querySelectorAll: () => [], get selectedOptions() { return []; }, get dataset() { return this._dataset || (this._dataset = {}); }, set dataset(v) { this._dataset = v; }, get multiple() { return false; }, set display(v) { this.style.display = v; } }; }
const elCache = {};
function getEl(id) { if (!elCache[id]) elCache[id] = makeEl(); return elCache[id]; }
const documentMock = { getElementById: (id) => getEl(id), createElement: () => makeEl(), querySelector: () => makeEl(), querySelectorAll: () => [] };
const sandbox = { Office, Excel, fetch, console, Promise, setTimeout, clearTimeout, document: documentMock, localStorage: { _s:{}, getItem:()=>null, setItem:()=>{} }, window: {}, location: { href: "https://127.0.0.1:3141/" } };
vm.createContext(sandbox);
vm.runInContext("window = globalThis;", sandbox);
vm.runInContext(code_core, sandbox);
vm.runInContext(code_render, sandbox);
vm.runInContext(code_samples, sandbox);
const delay = (ms) => new Promise(r => setTimeout(r, ms));
(async () => {
  await delay(100);
  console.log("status:", JSON.stringify(getEl("status").textContent));
  process.exit(0);
})();
