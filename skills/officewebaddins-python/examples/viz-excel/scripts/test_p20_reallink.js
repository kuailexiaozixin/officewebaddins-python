/* 真实链路复现：命中真实后端 127.0.0.1:3141，验证 demoSample 全流程
 * 目的：找出「一键演示」无反应的失效环节（loadSamples / onSampleSelect / demoSample / renderChart）
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const BASE = "http://127.0.0.1:3141";

// ---------- 真实 fetch（命中后端） ----------
function fetchReal(url, opts) {
  const u = String(url).startsWith("http") ? String(url) : BASE + url;
  opts = opts || {};
  const method = (opts.method || "GET").toUpperCase();
  const http = require("http");
  return new Promise((resolve, reject) => {
    const purl = new URL(u);
    const req = http.request({
      host: purl.hostname, port: purl.port, path: purl.pathname + purl.search,
      method, headers: Object.assign({ "Content-Type": "application/json" }, opts.headers || {}),
    }, res => {
      let body = "";
      res.on("data", c => body += c);
      res.on("end", () => {
        let json;
        try { json = JSON.parse(body); } catch (e) { json = body; }
        resolve({ ok: res.statusCode >= 200 && res.statusCode < 300, status: res.statusCode, json: () => Promise.resolve(json), text: () => Promise.resolve(body) });
      });
    });
    req.on("error", reject);
    if (opts.body) req.write(opts.body);
    req.end();
  });
}

// 记录 /api/chart 请求体（诊断）
const _origFetch = fetchReal;
function fetchRealLogged(url, opts) {
  if (String(url).indexOf("/api/chart") >= 0 && String(url).indexOf("/api/chart-types") < 0) {
    const full = opts.body ? opts.body : "(无)";
    // 打印 config 部分（去掉超长 data.rows）
    try {
      const j = JSON.parse(full);
      console.log("  [请求] chart_type:", j.chart_type, "| data.rows:", (j.data && j.data.rows) ? j.data.rows.length : 0, "| config:", JSON.stringify(j.config));
    } catch (e) {
      console.log("  [请求] POST /api/chart body(前800):", full.slice(0, 800));
    }
  }
  return _origFetch(url, opts);
}

// ---------- 精简 DOM mock ----------
// 解析 innerHTML 里的 <option value="...">...</option> 生成 options（模拟真实浏览器行为）
function parseOptions(html) {
  const opts = [];
  const re = /<option value="([^"]*)">([^<]*)<\/option>/g;
  let m;
  while ((m = re.exec(html)) !== null) opts.push({ value: m[1], text: m[2], selected: false });
  return opts;
}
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
  const el = {
    _listeners: listeners,
    value: "", _html: "", textContent: "", style: {}, checked: false, options: [], className: "", classList: { add: () => {}, remove: () => {}, toggle: () => {} },
    addEventListener: (ev, cb) => { listeners[ev] = cb; }, appendChild: () => {}, querySelector: () => null, querySelectorAll: () => [],
    get selectedOptions() { return this.options.filter(o => o.selected); },
    get dataset() { return this._dataset || (this._dataset = {}); }, set dataset(v) { this._dataset = v; },
    get multiple() { return false; }, set display(v) { this.style.display = v; },
    set innerHTML(html) { this._html = html; this.options = parseOptions(html); if (this.options.length) { this.options[0].selected = true; this.value = this.options[0].value; } },
    get innerHTML() { return this._html; },
    _isMappingSel: false,
  };
  return el;
}
// document.querySelector / querySelectorAll（维护 chip 池）
let CHIP_POOL = [];
function buildChipPool(html) {
  // 解析 <span class="chip" data-type="..." data-engine="...">name</span>
  const chips = [];
  const re = /<span class="chip" data-type="([^"]+)" data-engine="([^"]*)">([^<]*)<\/span>/g;
  let m;
  while ((m = re.exec(html)) !== null) {
    chips.push({
      _type: m[1], _engine: m[2], _name: m[3], dataset: { type: m[1], engine: m[2] },
      classList: { add: () => {}, remove: () => {}, toggle: () => {} },
      addEventListener: () => {},
    });
  }
  return chips;
}
const documentMock = {
  getElementById: (id) => {
    if (!documentMock._els[id]) documentMock._els[id] = makeEl();
    return documentMock._els[id];
  },
  _els: {},
  querySelector: (sel) => {
    const m = /\.chip\[data-type="([^"]+)"\]/.exec(sel);
    if (m) return CHIP_POOL.find(c => c._type === m[1]) || null;
    return null;
  },
  querySelectorAll: (sel) => {
    if (sel === "#field-mappings select") {
      const fm = documentMock._els["field-mappings"];
      return fm && fm._mappingSels ? fm._mappingSels : [];
    }
    if (sel === ".chip") return CHIP_POOL;
    if (sel === "#slicer-vals input:checked") return [];
    if (sel === ".chip.active") return [];
    return [];
  },
};
// 让 chart-groups / field-mappings 元素的 innerHTML 赋值时同步构建 chip 池 / 映射控件
(function patchEls() {
  const origGet = documentMock.getElementById;
  documentMock.getElementById = function (id) {
    const el = origGet.call(documentMock, id);
    if (id === "chart-groups") {
      if (!el._patched) {
        el._patched = true;
        Object.defineProperty(el, "innerHTML", {
          get: () => el._html,
          set: (html) => { el._html = html; CHIP_POOL = buildChipPool(html); },
          configurable: true,
        });
      }
    }
    if (id === "field-mappings") {
      if (!el._patched) {
        el._patched = true;
        Object.defineProperty(el, "innerHTML", {
          get: () => el._html,
          set: (html) => {
            el._html = html;
            // 解析 <select data-param="x">...</select> 生成映射控件
            const selRe = /<select data-param="([^"]+)"([^>]*)>([\s\S]*?)<\/select>/g;
            let m;
            const found = [];
            while ((m = selRe.exec(html)) !== null) {
              const param = m[1], multiple = /multiple/.test(m[2] || "");
              const opts = [];
              const optRe = /<option value="([^"]*)"( selected)?>([^<]*)<\/option>/g;
              let o;
              while ((o = optRe.exec(m[3])) !== null) opts.push({ value: o[1], text: o[3], selected: !!o[2] });
              const sel = makeSelect(param, opts.map(x => x.value), multiple);
              sel.dataset.param = param;
              sel.options = opts;
              sel.multiple = multiple;
              if (!multiple) { const s = opts.find(o => o.selected); sel.value = s ? s.value : (opts[0] ? opts[0].value : ""); }
              sel._isMappingSel = true;
              found.push(sel);
            }
            el._mappingSels = found;
            Object.values(documentMock._els).forEach(e => { if (e._isMappingSel) e._isMappingSel = false; });
            found.forEach(s => { s._isMappingSel = true; });
          },
          configurable: true,
        });
      }
    }
    return el;
  };
})();

const Office = {
  HostType: { Excel: 1 }, AsyncResultStatus: { Succeeded: 1 },
  onReady: (cb) => cb({ host: 1 }),
  context: { document: { settings: { get: () => null, set: () => {}, saveAsync: () => {} } }, ui: {} },
};
const Excel = { run: async (fn) => { throw new Error("真实测试不应触发 Excel.run（demoSample 不写表）"); } };

function loadModule(file, sandbox) {
  const code = fs.readFileSync(file, "utf-8");
  vm.runInContext(code, sandbox, { filename: file });
}

const sandbox = vm.createContext({
  console, fetch: fetchRealLogged, Office, Excel, document: documentMock, window: {},
  setTimeout, clearTimeout, Promise, JSON, Math, Date, Object, Array, String, Number, Error, Set, Map, parseInt, parseFloat, isNaN, isFinite, URL,
});
sandbox.window = sandbox;  // 顶层函数挂到 window 上，使 window.loadSamples 命中

(async () => {
  // 加载核心模块
  const webroot = path.join(__dirname, "..", "webroot");
  loadModule(path.join(webroot, "js", "app-core.js"), sandbox);
  loadModule(path.join(webroot, "js", "app-render.js"), sandbox);
  loadModule(path.join(webroot, "js", "app-dashboard.js"), sandbox);
  loadModule(path.join(webroot, "js", "app-edit.js"), sandbox);
  loadModule(path.join(webroot, "js", "app-samples.js"), sandbox);

  // 手动模拟 app-core onReady：先拉取 chart-types 并渲染 chip 池
  console.log("== 步骤0：拉取 /api/chart-types 并渲染 chip 池 ==");
  try {
    const ct = await fetchReal("/api/chart-types").then(r => r.json());
    vm.runInContext("chartTypes = " + JSON.stringify(ct), sandbox);
    sandbox.renderChartGroups();
    console.log("  chartTypes:", ct.length, "| CHIP_POOL:", CHIP_POOL.length);
  } catch (e) {
    console.log("  步骤0 抛错:", e.message);
  }

  // 手动模拟 app-core onReady 内的 loadSamples 调用
  console.log("== 步骤1：调用 loadSamples() ==");
  try {
    await sandbox.loadSamples();
    const sel = documentMock.getElementById("sample-select");
    console.log("  sample-select 选项数:", sel.options.length, "| 首个:", sel.options[0] && sel.options[0].value);
  } catch (e) {
    console.log("  loadSamples 抛错:", e.message);
  }

  console.log("== 步骤2：onSampleSelect（选 iris）==");
  const sel = documentMock.getElementById("sample-select");
  if (sel.options.length) { sel.value = sel.options[0].value; }
  try {
    const ok = await sandbox.onSampleSelect();
    console.log("  onSampleSelect:", ok, "| sample-chart 选项数:", documentMock.getElementById("sample-chart").options.length);
  } catch (e) {
    console.log("  onSampleSelect 抛错:", e.message);
  }

  console.log("== 步骤3：demoSample（一键演示）==");
  // 在 demoSample 执行前先注入钩子，观察 applyRecommendedMapping 后各映射 select 的值
  const fm = documentMock.getElementById("field-mappings");
  const logMap = () => {
    const sels = documentMock.querySelectorAll("#field-mappings select");
    const out = {};
    sels.forEach(s => { out[s.dataset.param] = s.multiple ? Array.from(s.selectedOptions).map(o => o.value) : s.value; });
    console.log("  [映射] field-mappings:", JSON.stringify(out));
  };
  try {
    // 观察 buildFieldMappings 生成的原始 HTML（demoSample 内 selectChartType 会调用它）
    const rawFm = vm.runInContext("excelData.columns", sandbox);
    console.log("  [预检] excelData.columns:", JSON.stringify(rawFm));
    await sandbox.demoSample();
    logMap();
    const fmHtml = fm._html || "";
    console.log("  [原始] field-mappings innerHTML 前400:", fmHtml.slice(0, 400));
    const st = documentMock.getElementById("status");
    console.log("  status:", st.textContent, "| className:", st.className);
    const last = vm.runInContext("window.__lastChart", sandbox);
    console.log("  __lastChart:", last ? (last.chart_type + " / png=" + (last.png_base64 ? last.png_base64.length : 0) + "字节") : "无");
  } catch (e) {
    console.log("  demoSample 抛错:", e.message);
    console.log("  stack:", e.stack && e.stack.split("\n").slice(0, 5).join("\n"));
  }
  process.exit(0);  // watchPending 无限轮询，测试结束主动退出
})().catch(e => { console.error("顶层异常:", e); process.exit(1); });
