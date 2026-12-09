/* VizExcel 前端模块 - 核心：初始化/数据读取/字段映射/切片器（P19 模块化拆分，按序加载）*/

/* VizExcel 前端逻辑：
   1. Office.onReady 后加载图表类型与主题
   2. 读取 Excel 选区/整表数据
   3. 选择图表类型 → 字段映射
   4. POST /api/chart → SVG(ECharts) 渲染
   5. 回写 Excel / 导出 PNG
*/
"use strict";

const API = ""; // 同源（任务窗格由后端服务加载）
let chartTypes = [];
let themes = [];
let excelData = { columns: [], rows: [] }; // 读取到的数据
let currentType = null;
let echartsInstance = null;
let mapPromises = {}; // 地图 geojson 注册缓存（声明置顶，避免 TDZ 时序问题）
let autoInsertPending = false; // Ribbon 命令触发的渲染：成功后自动插入 Excel（任务窗格手动不自动插入）

// 字段参数 → 中文标签
const PARAM_LABELS = {
  x: "X 轴 / 类别列",
  y: "数值列（可多选）",
  y2: "第二组数值列（Mantel，可多选）",
  z: "大小列",
  series: "系列列",
  value: "数值列",
  names: "名称 / 类别列",
  open: "开盘价列",
  close: "收盘价列",
  low: "最低价列",
  high: "最高价列",
  err: "误差列",
  line: "折线列",
  compare: "对比列（可选）",
  group: "子组列（分组列）",
  agg: "聚合方式",
};

function $(id) { return document.getElementById(id); }

async function fetchJSON(url, opts) {
  const r = await fetch(API + url, opts);
  if (!r.ok) {
    let msg = r.statusText;
    try { msg = (await r.json()).error || msg; } catch (e) {}
    throw new Error(msg);
  }
  return r.json();
}

function setStatus(msg, cls) {
  const el = $("status");
  el.textContent = msg;
  el.className = "statusbar " + (cls || "");
}

// ---------------- 初始化 ----------------
Office.onReady(async (info) => {
  if (info.host !== Office.HostType.Excel) {
    setStatus("VizExcel 仅支持 Excel", "error");
    return;
  }
  try {
    themes = await fetchJSON("/api/theme");
    chartTypes = await fetchJSON("/api/chart-types");
    fillThemeSelect();
    renderChartGroups();
    // 应用 Ribbon「主题」菜单设置的主题偏好
    const vt = Office.context.document.settings.get("vizTheme");
    if (vt && themes.find(t => t.key === vt)) $("cfg-theme").value = vt;
    // 首次启动：消费后端命令队列（Ribbon 命令 → 后端 /api/pending → 本窗格读取）
    const pendingType = await consumePending();
    if (pendingType) {
      if (pendingType === "__read__") {
        await readData();
      } else {
        await handlePending(pendingType);
      }
    } else {
      setStatus("就绪：请选中数据区域后点击「读取数据」", "ok");
    }
    // 监听 Ribbon 命令：任务窗格已打开时也能响应后端命令队列变化（轮询）
    watchPending();
    // P20 示例数据：chartTypes 已就绪后再加载 ⑨ 面板（依赖 chartTypes 填充推荐图表下拉）
    if (window.loadSamples) await loadSamples();
  } catch (e) {
    setStatus("初始化失败：" + e.message, "error");
  }
});

// ---------------- ④-⑨ 辅助功能折叠区（P23 问题C） ----------------
function toggleAuxSection() {
  const sec = $("aux-section");
  if (!sec) return;
  const open = sec.classList.toggle("open");
  const t = $("aux-toggle");
  if (t) t.textContent = open ? "收起" : "展开";
}

// 功能区命令定位 ④-⑨ 面板前，先展开折叠区再滚动
function ensureAuxOpenAndScroll(panelId) {
  const sec = $("aux-section");
  if (sec && !sec.classList.contains("open")) {
    sec.classList.add("open");
    const t = $("aux-toggle");
    if (t) t.textContent = "收起";
  }
  const p = $(panelId);
  if (p && p.scrollIntoView) {
    try { p.scrollIntoView({ behavior: "smooth", block: "start" }); } catch (e) {}
  }
}

// ---------------- Ribbon 命令 pending 处理（可被 onReady 与轮询复用） ----------------
let lastPending = "";

async function handlePending(pendingType) {
  if (!pendingType) return;
  if (pendingType === "__transform__") {
    ensureAuxOpenAndScroll("panel-transform");
    setStatus("数据整理面板就绪：请先读取数据，再做宽表↔长表转换", "ok");
    return;
  }
  if (pendingType === "__dashboard__") {
    ensureAuxOpenAndScroll("panel-dashboard");
    setStatus("数据大屏面板就绪：请先读取数据，再添加图表到大屏", "ok");
    return;
  }
  if (pendingType === "__dash_export__") {
    ensureAuxOpenAndScroll("panel-dashboard");
    setStatus("数据大屏导出就绪：请先添加图表，再点「导出 HTML 大屏」", "ok");
    return;
  }
  if (pendingType === "__aux_size__") {
    ensureAuxOpenAndScroll("panel-aux");
    setStatus("图表辅助-尺寸就绪：填宽高后点「应用尺寸到全部图表」（作用于当前工作表 VizExcel 图片）", "ok");
    return;
  }
  if (pendingType === "__aux_color__") {
    ensureAuxOpenAndScroll("panel-aux");
    setStatus("图表辅助-取色就绪：点色块选色后点「应用到最近图表背景」", "ok");
    return;
  }
  if (pendingType === "__edit_style__") {
    // P19 可编辑性-样式通道：打开「⑦ 图表编辑」面板，改样式后应用到最近图
    ensureAuxOpenAndScroll("panel-edit");
    setStatus("图表编辑就绪：可改标题/主题/背景/尺寸/显示数值，改后点「应用到最近图」", "ok");
    return;
  }
  if (pendingType === "__interact__") {
    // P23 问题C：⑧ 交互增强（数据写回 + 图表信息）
    ensureAuxOpenAndScroll("panel-interact");
    setStatus("交互增强就绪：可数据写回新工作表 / 读取最近图信息", "ok");
    return;
  }
  if (pendingType === "__samples__") {
    // P23 问题C：⑨ 示例数据（写入工作表 + 一键演示）
    ensureAuxOpenAndScroll("panel-samples");
    setStatus("示例数据就绪：可选内置权威数据集写入工作表或一键演示", "ok");
    return;
  }
  // 具体图表类型（含所有交互图/静态图按钮）
  const chip = document.querySelector(`.chip[data-type="${pendingType}"]`);
  if (chip) {
    // Ribbon 交互图/静态图命令：渲染成功后自动插入 Excel。
    // 仅当数据读取成功、即将渲染时才置位；若 readData 失败（无选区数据）则保持 false，
    // 避免 autoInsertPending 残留导致后续手动渲染误触发 Excel.run 拖垮宿主。
    selectChartType(chip);
    const ok = await readData();
    if (ok) {
      autoInsertPending = true;
      setStatus("已按 Ribbon 预设生成：" + (chartTypes.find(c => c.type === pendingType) || {}).name, "ok");
      await renderChart();
    }
  }
}

// 消费后端命令队列：读取 Ribbon 命令并清除。
// 关键：真实 Office 中 FunctionFile 与任务窗格是独立 Office.js 实例，document.settings
// 跨实例不实时同步（且 Settings 无 setAsync）；故命令传递统一走后端 /api/pending 队列。
async function consumePending() {
  try {
    const r = await fetch(API + "/api/pending", { method: "GET" });
    if (!r.ok) return "";
    const j = await r.json();
    if (j && j.pending) {
      await fetch(API + "/api/pending", { method: "DELETE" }).catch(() => {});
      return j.pending;
    }
    return "";
  } catch (e) { return ""; }
}

// 任务窗格已打开时，轮询感知 Ribbon 命令写入的后端命令队列（每 500ms）
function watchPending() {
  setTimeout(async () => {
    try {
      const p = await consumePending();
      if (p && p !== lastPending) {
        lastPending = p;
        handlePending(p);
      } else if (!p) {
        lastPending = "";
      }
    } catch (e) { /* 忽略，下轮重试 */ }
    watchPending();
  }, 500);
}

function fillThemeSelect() {
  const sel = $("cfg-theme");
  sel.innerHTML = themes.map(t => `<option value="${t.key}">${t.name}</option>`).join("");
  // P19：图表编辑面板主题下拉同步填充
  const ed = $("edit-theme");
  if (ed) ed.innerHTML = themes.map(t => `<option value="${t.key}">${t.name}</option>`).join("");
}

function renderChartGroups() {
  const wrap = $("chart-groups");
  const groups = {};
  chartTypes.forEach(ct => {
    (groups[ct.cat] = groups[ct.cat] || []).push(ct);
  });
  wrap.innerHTML = Object.keys(groups).map(cat => `
    <div class="group">
      <div class="group-name">${cat}</div>
      <div class="chips">
        ${groups[cat].map(ct => `<span class="chip" data-type="${ct.type}" data-engine="${ct.engine}"><img class="chip-icon" src="/assets/icons/chart_${ct.type}_16.png" alt="" loading="lazy" />${ct.name}</span>`).join("")}
      </div>
    </div>`).join("");
  wrap.querySelectorAll(".chip").forEach(chip => {
    chip.addEventListener("click", () => selectChartType(chip));
  });
}

function selectChartType(chip) {
  document.querySelectorAll(".chip").forEach(c => c.classList.remove("active"));
  chip.classList.add("active");
  currentType = chip.dataset.type;
  buildFieldMappings();
}

// ---------------- 读取 Excel 数据 ----------------
async function readData() {
  if (!Office.context) { setStatus("Office.js 未就绪", "error"); return false; }
  const mode = $("ds-mode").value;
  setStatus("正在读取 Excel 数据…");
  try {
    const values = await Excel.run(async (ctx) => {
      // 用活动工作表的 getUsedRange()（Worksheet 方法 ExcelApi 1.1+），不用
      // ctx.workbook.getUsedRange()（Workbook 方法需 ExcelApi 1.5，宿主未声明 Requirement 集时不可用，
      // 真机报错 is not a function——P24 定位）。
      const range = mode === "used"
        ? ctx.workbook.worksheets.getActiveWorksheet().getUsedRange()
        : ctx.workbook.getSelectedRange();
      range.load("values");
      await ctx.sync();
      return range.values;
    });
    if (!values || values.length === 0) { setStatus("未读取到数据", "error"); return false; }
    excelData = {
      columns: values[0].map(v => (v === null || v === undefined) ? "" : String(v)),
      rows: values.slice(1),
    };
    setStatus(`已读取 ${excelData.rows.length} 行 × ${excelData.columns.length} 列`, "ok");
    buildSlicerCols();
    if (currentType) buildFieldMappings();
    return true;
  } catch (e) {
    setStatus("读取失败：" + e.message, "error");
    return false;
  }
}

$("btn-read").addEventListener("click", () => { readData(); });

// ---------------- 字段映射 ----------------
function buildFieldMappings() {
  const meta = chartTypes.find(ct => ct.type === currentType);
  if (!meta) return;
  const cols = excelData.columns;
  const wrap = $("field-mappings");
  if (!cols.length) { wrap.innerHTML = "<div style='color:#b0bec5'>请先读取数据</div>"; return; }

  wrap.innerHTML = meta.params.map(p => {
    if (p === "agg") {
      const opts = [["sum", "求和"], ["count", "计数"], ["avg", "平均"], ["max", "最大"], ["min", "最小"], ["first", "首值"]]
        .map(([v, l]) => `<option value="${v}">${l}</option>`).join("");
      return `<div class="map-row"><span class="map-label">聚合方式</span><select data-param="agg">${opts}</select></div>`;
    }
    const isMulti = p === "y" || p === "y2";
    // 单选默认：x/names 选第 0 列，value 选第 1 列；多选 y 默认选第 1 列起全部
    const defaultIdx = (p === "value" || p === "y") ? 1 : 0;
    let optHtml;
    if (isMulti) {
      optHtml = cols.map((c, ci) => {
        const sel = ci >= defaultIdx ? "selected" : "";
        return `<option value="${ci}" ${sel}>${c || "列" + (ci + 1)}</option>`;
      }).join("");
    } else {
      optHtml = cols.map((c, ci) => {
        const sel = ci === defaultIdx ? "selected" : "";
        return `<option value="${ci}" ${sel}>${c || "列" + (ci + 1)}</option>`;
      }).join("");
    }
    return `
      <div class="map-row">
        <span class="map-label">${PARAM_LABELS[p] || p}</span>
        <select data-param="${p}" ${isMulti ? "multiple size=\"3\"" : ""}>${optHtml}</select>
      </div>`;
  }).join("");
}

function readMappings() {
  const map = {};
  document.querySelectorAll("#field-mappings select").forEach(sel => {
    const p = sel.dataset.param;
    if (p === "agg") { map[p] = sel.value; return; }
    if (sel.multiple) {
      map[p] = Array.from(sel.selectedOptions).map(o => parseInt(o.value, 10));
    } else {
      const v = parseInt(sel.value, 10);
      if (!isNaN(v)) map[p] = v;
    }
  });
  return map;
}

// ---------------- 切片器（数据筛选联动） ----------------
$("slicer-col").addEventListener("change", (e) => {
  buildSlicerVals(e.target.value);
});

function buildSlicerCols() {
  const sel = $("slicer-col");
  const cols = excelData.columns;
  const cur = sel.value;
  sel.innerHTML = `<option value="">不使用</option>` +
    cols.map((c, i) => `<option value="${i}">${c || "列" + (i + 1)}</option>`).join("");
  sel.value = cur;
  $("slicer-vals").innerHTML = "";
}

function buildSlicerVals(colIdx) {
  const wrap = $("slicer-vals");
  wrap.innerHTML = "";
  if (colIdx === "" || !excelData.rows.length) return;
  const i = parseInt(colIdx, 10);
  const uniq = [];
  const seen = new Set();
  excelData.rows.forEach(r => {
    const v = String(r[i] === undefined || r[i] === null ? "" : r[i]);
    if (!seen.has(v)) { seen.add(v); uniq.push(v); }
  });
  uniq.forEach(v => {
    const lab = document.createElement("label");
    lab.innerHTML = `<input type="checkbox" value="${v.replace(/"/g, "&quot;")}" checked> ${v || "(空)"}`;
    wrap.appendChild(lab);
  });
}

function getFilteredData() {
  const col = $("slicer-col").value;
  if (col === "") return excelData;
  const i = parseInt(col, 10);
  const selected = new Set();
  document.querySelectorAll("#slicer-vals input:checked").forEach(cb => selected.add(cb.value));
  return {
    columns: excelData.columns,
    rows: excelData.rows.filter(r => selected.has(String(r[i] === undefined || r[i] === null ? "" : r[i]))),
  };
}
