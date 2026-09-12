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
  } catch (e) {
    setStatus("初始化失败：" + e.message, "error");
  }
});

// ---------------- Ribbon 命令 pending 处理（可被 onReady 与轮询复用） ----------------
let lastPending = "";

async function handlePending(pendingType) {
  if (!pendingType) return;
  if (pendingType === "__transform__") {
    $("panel-transform").scrollIntoView({ behavior: "smooth" });
    setStatus("数据整理面板就绪：请先读取数据，再做宽表↔长表转换", "ok");
    return;
  }
  if (pendingType === "__dashboard__") {
    $("panel-dashboard").scrollIntoView({ behavior: "smooth" });
    setStatus("数据大屏面板就绪：请先读取数据，再添加图表到大屏", "ok");
    return;
  }
  if (pendingType === "__dash_export__") {
    $("panel-dashboard").scrollIntoView({ behavior: "smooth" });
    setStatus("数据大屏导出就绪：请先添加图表，再点「导出 HTML 大屏」", "ok");
    return;
  }
  if (pendingType === "__aux_size__") {
    $("panel-aux").scrollIntoView({ behavior: "smooth" });
    setStatus("图表辅助-尺寸就绪：填宽高后点「应用尺寸到全部图表」（作用于当前工作表 VizExcel 图片）", "ok");
    return;
  }
  if (pendingType === "__aux_color__") {
    $("panel-aux").scrollIntoView({ behavior: "smooth" });
    setStatus("图表辅助-取色就绪：点色块选色后点「应用到最近图表背景」", "ok");
    return;
  }
  if (pendingType === "__edit_style__") {
    // P19 可编辑性-样式通道：打开「⑦ 图表编辑」面板，改样式后应用到最近图
    $("panel-edit").scrollIntoView({ behavior: "smooth" });
    setStatus("图表编辑就绪：可改标题/主题/背景/尺寸/显示数值，改后点「应用到最近图」", "ok");
    return;
  }
  // 具体图表类型（含所有交互图/静态图按钮）
  const chip = document.querySelector(`.chip[data-type="${pendingType}"]`);
  if (chip) {
    autoInsertPending = true; // Ribbon 交互图/静态图命令：渲染成功后自动插入 Excel
    selectChartType(chip);
    const ok = await readData();
    if (ok) {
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
        ${groups[cat].map(ct => `<span class="chip" data-type="${ct.type}" data-engine="${ct.engine}">${ct.name}</span>`).join("")}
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
      const range = mode === "used" ? ctx.workbook.getUsedRange() : ctx.workbook.getSelectedRange();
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

// ---------------- 渲染 ----------------
function collectConfig() {
  // 收集当前控件 + 字段映射为后端 config（供渲染与属性模板共用）
  const config = {
    ...readMappings(),
    title: $("cfg-title").value,
    theme: $("cfg-theme").value,
    bg_style: $("cfg-bg").value,
    width: parseInt($("cfg-width").value, 10),
    height: 380,
    dpi: 120,
    show_values: true,
  };
  // 分析增强（折线/散点：趋势线/均值线/参考线/异常检测，对标 Power BI 分析窗格）
  const analysis = $("cfg-analysis").value;
  if (analysis.includes("trend")) config.trendline = true;
  if (analysis.includes("mean")) config.mean_line = true;
  if (analysis.includes("anomaly")) config.anomaly = true;
  const refText = $("cfg-reference").value.trim();
  if (refText) {
    config.reference = refText.split(",").map(s => parseFloat(s.trim())).filter(v => !isNaN(v));
    if (config.reference.length === 1) config.reference = config.reference[0];
  }
  // 折线预测外推（对标 Power BI 分析窗格·预测）
  const predict = parseInt($("cfg-predict").value, 10);
  if (predict > 0) config.predict = predict;
  // 地图范围（echarts_map：中国/世界）
  // 地图范围：下拉为空/未初始化时回退默认中国地图，避免 map="" 导致渲染失败
  if ($("cfg-map")) config.map = $("cfg-map").value || "china";
  // 插值算法（echarts_map_heat：idw/kde）
  if ($("cfg-algorithm")) config.algorithm = $("cfg-algorithm").value;
  return config;
}

async function renderChart() {
  if (!currentType) { setStatus("请先选择图表类型", "error"); return false; }
  if (!excelData.columns.length) { setStatus("请先读取数据", "error"); return false; }
  const meta = chartTypes.find(ct => ct.type === currentType);
  const config = collectConfig();
  setStatus("正在生成图表…");
  try {
    const res = await fetchJSON("/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chart_type: currentType, data: getFilteredData(), config }),
    });
    renderResult(res);
    setStatus("图表已生成", "ok");
    return true;
  } catch (e) {
    setStatus("渲染失败：" + e.message, "error");
    return false;
  }
}

$("btn-render").addEventListener("click", () => { renderChart(); });

function renderResult(res) {
  const canvas = $("chart-canvas");
  canvas.innerHTML = "";
  // 保存最近一次结果（供导出/回写；echarts 的 PNG 由 finalizePng 渲染完成后补齐）
  window.__lastChart = res;
  if (res.format === "html") {
    const div = document.createElement("div");
    div.className = "echart";
    div.style.width = "100%";
    div.style.height = "360px";
    canvas.appendChild(div);
    if (echartsInstance) echartsInstance.dispose();
    echartsInstance = echarts.init(div);
    // 地图类型需先注册 geojson（本地内置，离线可用）
    const mapNames = collectMapNames(res.content);
    const applyOption = () => {
      echartsInstance.setOption(res.content);
      window.addEventListener("resize", () => echartsInstance && echartsInstance.resize());
      // P13：截断效果图挂载 axisBreak 交互（展开/折叠截断区间 + 重置按钮）
      attachAxisBreakInteraction(res.content);
      // P13：堆积柱颜色引导图挂载柱间半透明引导带（graphic polygon）
      attachStackGuide(echartsInstance, res);
      // echarts canvas 绘制完成后补 PNG（供「插入到 Excel」/ Ribbon 自动插入）
      setTimeout(() => finalizePng(res), 250);
    };
    if (mapNames.length) {
      Promise.all(mapNames.map(n => ensureMapRegistered(n))).then(applyOption).catch(() => applyOption());
    } else {
      applyOption();
    }
  } else {
    const img = document.createElement("img");
    img.src = res.base64;
    img.alt = "图表";
    img.style.width = "100%";
    img.style.height = "auto";
    canvas.appendChild(img);
    finalizePng(res);
  }
}

// P13：截断效果图（echarts_truncated / echarts_truncated_barh）挂载 axisBreak 交互
// ECharts 6.0 坐标轴截断：点击顶部「重置截断」按钮折叠所有断点，恢复原始比例。
function attachAxisBreakInteraction(option) {
  if (!echartsInstance) return;
  const hasBreak = (option.yAxis && option.yAxis.breaks && option.yAxis.breaks.length)
    || (option.xAxis && option.xAxis.breaks && option.xAxis.breaks.length);
  if (!hasBreak) return;
  let _currentBreaks = option.yAxis && option.yAxis.breaks ? option.yAxis.breaks : option.xAxis.breaks;
  let _bindName = "_vz_axisbreak_btn";
  // 移除旧监听避免重复绑定
  try { echartsInstance.off("click", _bindName); } catch (e) {}
  const btnHandler = (p) => {
    if (p && p.event && p.event.target && p.event.target.attr === "axisbreakbtn") {
      try { echartsInstance.dispatchAction({ type: "collapseAxisBreak", axisIndex: 0, breaks: _currentBreaks }); } catch (e) {}
    }
  };
  echartsInstance.on("click", btnHandler, _bindName);
  echartsInstance.setOption({
    graphic: [{
      type: "group",
      right: 12, top: 4,
      children: [{
        type: "rect",
        shape: { width: 84, height: 24, r: 3 },
        style: { fill: "rgba(238,238,238,0.92)", stroke: "#bbb", lineWidth: 1 },
        onclick: btnHandler,
        silent: false
      }, {
        type: "text",
        style: { text: "重置截断", fontSize: 12, fill: "#555", fontWeight: "bold" },
        left: "center", top: "middle"
      }]
    }]
  });
}

// P13：堆积柱颜色引导图（echarts_stack_guide）——按柱间分段计算半透明引导带
// 用 convertToPixel 把数据坐标转像素，为相邻两根柱子同高度分段连成多边形（opacity 0.2），
// 直观呈现各系列在相邻类别间的量值过渡（对标 EasyShu 堆积柱状图柱间颜色引导）。
function attachStackGuide(inst, res) {
  const t = res && res.chart_type;
  if (t !== "echarts_stack_guide" || !inst) return;
  setTimeout(() => {
    try {
      const opt = inst.getOption();
      const cats = (opt.xAxis[0] && opt.xAxis[0].data) || [];
      const seriesList = opt.series || [];
      if (cats.length < 2 || seriesList.length < 2) return;
      const elements = [];
      for (let j = 0; j < cats.length - 1; j++) {
        let leftSum = 0, rightSum = 0;
        for (let i = 0; i < seriesList.length; i++) {
          const dv = seriesList[i].data[j] || {};
          const dv2 = seriesList[i].data[j + 1] || {};
          const leftVal = parseFloat(dv.value) || 0;
          const rightVal = parseFloat(dv2.value) || 0;
          const x0 = inst.convertToPixel({ xAxisIndex: 0 }, j);
          const x1 = inst.convertToPixel({ xAxisIndex: 0 }, j + 1);
          const barW = Math.abs(x1 - x0) * 0.6;
          const leftX = x0 + barW / 2;
          const rightX = x1 - barW / 2;
          const yLB = inst.convertToPixel({ yAxisIndex: 0 }, leftSum);
          const yLT = inst.convertToPixel({ yAxisIndex: 0 }, leftSum + leftVal);
          const yRB = inst.convertToPixel({ yAxisIndex: 0 }, rightSum);
          const yRT = inst.convertToPixel({ yAxisIndex: 0 }, rightSum + rightVal);
          const color = (opt.color && opt.color[i % opt.color.length]) || "#999";
          elements.push({
            type: "polygon",
            shape: { points: [[leftX, yLB], [leftX, yLT], [rightX, yRT], [rightX, yRB]] },
            style: { fill: color, opacity: 0.18 },
            silent: true, z: 1
          });
          leftSum += leftVal;
          rightSum += rightVal;
        }
      }
      if (elements.length) {
        inst.setOption({ graphic: elements });
      }
    } catch (e) { /* 布局未就绪则跳过引导带，不影响图表主体 */ }
  }, 120);
}

// 渲染完成后补齐可插入的 PNG base64（echarts 用 getDataURL），并按需自动插入 Excel
// 真实 WebView2 中 echarts canvas 绘制（尤其地图 geojson 异步加载）可能慢于固定延时，
// 故对取 PNG 做最多 5 次、间隔 300ms 的重试，确保拿到非空 base64 才插入。
function finalizePng(res, retry) {
  let b64 = res.png_base64;
  if (!b64 && echartsInstance) {
    try {
      const url = echartsInstance.getDataURL({ type: "png", pixelRatio: 2, backgroundColor: "#ffffff" });
      b64 = url.replace(/^data:image\/png;base64,/, "");
      if (b64 && b64.length < 100) b64 = ""; // 空/过短 base64 视为 canvas 未绘制完成
    } catch (e) { b64 = ""; }
  }
  if (!b64) {
    const n = (retry || 0) + 1;
    if (n <= 5) { setTimeout(() => finalizePng(res, n), 300); return; }
    return; // 多次仍拿不到则放弃自动插入（手动「插入到 Excel」仍可用）
  }
  res.png_base64 = b64;
  window.__lastChart = res;
  if (autoInsertPending) {
    autoInsertPending = false;
    // P19：自动插入同样记录类型+数据区，保持可编辑
    insertImageToSheet(b64, "已按功能区命令自动插入图表到 Excel", res.chart_type || currentType, getFilteredData());
  }
}

// 把 PNG base64 插入当前 Excel 工作表（Ribbon 命令自动插入 与 任务窗格「插入到 Excel」共用）
// P19：传入 type+data 时同时写入可编辑数据区并记录 name（任务窗格插入的图同样可被数据/样式双通道编辑）
async function insertImageToSheet(pngBase64, okMsg, type, data) {
  try {
    await Excel.run(async (ctx) => {
      const ws = ctx.workbook.worksheets.getActiveWorksheet();
      let imgName = "VizExcel 图表";
      if (type && data && data.columns && data.columns.length && data.rows) {
        // 写入可编辑数据区：当前 usedRange 右侧空 2 列，图片 name 记录 VizExcel|<type>|<address>
        const used = ctx.workbook.getUsedRange();
        used.load("columnCount");
        await ctx.sync();
        const startCol = (used.columnCount || 0) + 2;
        const matrix = [data.columns].concat(data.rows);
        const target = ws.getCell(0, startCol);
        target.getResizedRange(matrix.length - 1, data.columns.length - 1).values = matrix;
        const dr = ws.getRangeByIndexes(0, startCol, matrix.length, data.columns.length);
        dr.load("address");
        await ctx.sync();
        imgName = "VizExcel|" + type + "|" + dr.address;
      }
      const img = ws.shapes.addImage(pngBase64, { left: 20, top: 20, width: 500, height: 320 });
      img.name = imgName;
      await ctx.sync();
    });
    setStatus(okMsg || "已插入图片到 Excel 工作表", "ok");
  } catch (e) {
    setStatus("插入 Excel 失败：" + e.message, "error");
  }
}

// ---------------- 回写 Excel 与导出 ----------------
$("btn-export-excel").addEventListener("click", async () => {
  const res = window.__lastChart;
  if (!res || !res.png_base64) { setStatus("请先渲染图表（回写 Excel 需 PNG）", "error"); return; }
  // P19：插入到 Excel 时记录类型+数据区，保持可编辑
  await insertImageToSheet(res.png_base64, undefined, currentType, getFilteredData());
});

$("btn-export-png").addEventListener("click", () => {
  const res = window.__lastChart;
  if (!res || !res.png_base64) { setStatus("请先渲染图表", "error"); return; }
  const a = document.createElement("a");
  a.href = "data:image/png;base64," + res.png_base64;
  a.download = "vizexcel-chart.png";
  a.click();
  setStatus("PNG 已导出", "ok");
});

// ---------------- 数据整理（宽表 ↔ 长表，对标 Power Query 逆透视/透视） ----------------
$("tf-op").addEventListener("change", (e) => {
  const pivotMode = e.target.value === "pivot";
  document.querySelector("#tf-id-wrap .form-label").textContent =
    pivotMode ? "行标识列索引（逗号分隔）" : "标识列索引（逗号分隔）";
  document.querySelector("#tf-val-wrap .form-label").textContent =
    pivotMode ? "值列索引" : "值列索引（逗号分隔）";
  $("tf-col-wrap").style.display = pivotMode ? "" : "none";
  $("tf-agg-wrap").style.display = pivotMode ? "" : "none";
});

async function runTransform() {
  if (!excelData.columns.length) { setStatus("请先读取数据", "error"); return; }
  const op = $("tf-op").value;
  const parseIdx = (s) => s.split(",").map(x => parseInt(x.trim(), 10)).filter(v => !isNaN(v));
  const config = op === "unpivot"
    ? { id_cols: parseIdx($("tf-id").value), value_cols: parseIdx($("tf-val").value) }
    : {
        row_cols: parseIdx($("tf-id").value),
        col_col: parseInt($("tf-col").value, 10),
        value_col: parseInt($("tf-val").value, 10),
        agg: $("tf-agg").value,
      };
  setStatus("正在转换数据…");
  try {
    const res = await fetchJSON("/api/transform", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ operation: op, data: excelData, config }),
    });
    window.__transformResult = res;
    setStatus(`转换完成：${res.rows.length} 行 × ${res.columns.length} 列`, "ok");
  } catch (e) {
    setStatus("转换失败：" + e.message, "error");
  }
}
$("btn-transform").addEventListener("click", runTransform);

$("btn-transform-excel").addEventListener("click", async () => {
  const res = window.__transformResult;
  if (!res) { setStatus("请先执行转换", "error"); return; }
  try {
    await Excel.run(async (ctx) => {
      const ws = ctx.workbook.worksheets.getActiveWorksheet();
      const data = [res.columns].concat(res.rows);
      const target = ws.getCell(0, 0);
      target.getResizedRange(data.length - 1, res.columns.length - 1).values = data;
      await ctx.sync();
    });
    setStatus("转换结果已写回 Excel A1", "ok");
  } catch (e) {
    setStatus("写回失败：" + e.message, "error");
  }
});

// ---------------- 地图数据包（中国省级 geojson，离线内置） ----------------
function ensureMapRegistered(mapName) {
  mapName = mapName || "china";
  try {
    if (echarts.getMap && echarts.getMap(mapName)) return Promise.resolve();
  } catch (e) {}
  if (!mapPromises[mapName]) {
    const file = mapName === "world" ? "/assets/world-geojson.json"
      : mapName === "regions" ? "/assets/china-regions-geojson.json"
      : mapName === "china" ? "/assets/china-geojson.json"
      : `/assets/maps/${mapName}.json`;
    mapPromises[mapName] = fetch(file)
      .then(r => r.json())
      .then(geo => { echarts.registerMap(mapName, geo); return geo; })
      .catch(e => { delete mapPromises[mapName]; throw e; });
  }
  return mapPromises[mapName];
}
function collectMapNames(option) {
  // 从 option 提取需要注册的地图名（series.map / geo.map）
  const names = new Set();
  (option.series || []).forEach(s => {
    if (s.map) names.add(s.map);
    if (s.coordinateSystem === "geo") names.add((option.geo && option.geo.map) || "china");
  });
  if (option.geo && option.geo.map) names.add(option.geo.map);
  return Array.from(names);
}

// ---------------- 属性模板（对标 EasyShu 属性模板，localStorage 持久化） ----------------
const TPL_KEY = "vizexcel_templates";
function getTemplates() {
  try { return JSON.parse(localStorage.getItem(TPL_KEY) || "{}"); } catch (e) { return {}; }
}
function saveTemplates(t) { localStorage.setItem(TPL_KEY, JSON.stringify(t)); }
function refreshTplList() {
  const t = getTemplates();
  $("tpl-list").innerHTML = Object.keys(t).map(n => `<option value="${n}">${n}</option>`).join("");
}
function applyConfig(cfg) {
  // 回填样式控件
  $("cfg-title").value = cfg.title || "";
  $("cfg-theme").value = cfg.theme || "default";
  $("cfg-bg").value = cfg.bg_style || "白";
  $("cfg-width").value = cfg.width || 640;
  const hasT = !!cfg.trendline, hasM = !!cfg.mean_line, hasA = !!cfg.anomaly;
  $("cfg-analysis").value = hasT && hasM ? "trend_mean"
    : hasT ? "trend" : hasM ? "mean" : hasA ? "anomaly" : "";
  $("cfg-reference").value = Array.isArray(cfg.reference) ? cfg.reference.join(",")
    : (cfg.reference !== undefined ? String(cfg.reference) : "");
  $("cfg-predict").value = cfg.predict || "";
  if ($("cfg-map") && cfg.map) $("cfg-map").value = cfg.map;
  // 回填字段映射
  document.querySelectorAll("#field-mappings select[data-param]").forEach(sel => {
    const p = sel.dataset.param;
    if (cfg[p] === undefined) return;
    if (p === "agg") { sel.value = String(cfg[p]); return; }
    if (sel.multiple) {
      const arr = (Array.isArray(cfg[p]) ? cfg[p] : [cfg[p]]).map(String);
      Array.from(sel.options).forEach(o => { o.selected = arr.includes(o.value); });
    } else {
      sel.value = String(cfg[p]);
    }
  });
}
$("btn-tpl-save").addEventListener("click", () => {
  const name = $("tpl-name").value.trim();
  if (!name) { setStatus("请输入模板名称", "error"); return; }
  const t = getTemplates();
  t[name] = collectConfig();
  saveTemplates(t);
  refreshTplList();
  setStatus(`模板「${name}」已保存`, "ok");
});
$("btn-tpl-load").addEventListener("click", () => {
  const name = $("tpl-list").value;
  const t = getTemplates();
  if (!name || !t[name]) { setStatus("请先选择模板", "error"); return; }
  applyConfig(t[name]);
  setStatus(`模板「${name}」已加载，可重新渲染`, "ok");
});
$("btn-tpl-del").addEventListener("click", () => {
  const name = $("tpl-list").value;
  const t = getTemplates();
  if (!name || !t[name]) { setStatus("请先选择模板", "error"); return; }
  delete t[name];
  saveTemplates(t);
  refreshTplList();
  setStatus(`模板「${name}」已删除`, "ok");
});
refreshTplList();

// ---------------- 数据大屏看板（对标 EasyShu DashBoard） ----------------
// ---------------- 看板联动筛选（点击 ECharts 数据点按类别过滤全看板） ----------------
let dashFilter = null;   // {colIdx, value}
let dashInsts = [];      // 已 init 的 ECharts 实例（重渲染前 dispose）

function getCategoryIdx(config) {
  if (!config) return null;
  for (const k of ["x", "names", "series"]) {
    const v = config[k];
    if (v !== undefined && v !== null && v !== "") return v;
  }
  return null;
}

function getDashData() {
  if (!dashFilter) return excelData;
  const i = dashFilter.colIdx;
  return {
    columns: excelData.columns,
    rows: excelData.rows.filter(r => String(r[i] === undefined || r[i] === null ? "" : r[i]) === dashFilter.value),
  };
}

function renderDashFilterBar() {
  const bar = $("dash-filter-bar");
  if (!bar) return;
  if (!dashFilter) { bar.style.display = "none"; bar.innerHTML = ""; return; }
  bar.style.display = "block";
  const colName = (excelData.columns[dashFilter.colIdx] !== undefined)
    ? excelData.columns[dashFilter.colIdx] : ("列" + (dashFilter.colIdx + 1));
  bar.innerHTML = `联动筛选：<b>${colName}</b> = <b>${dashFilter.value}</b>（当前 ${getDashData().rows.length} 行）`
    + ` <button id="dash-filter-clear" class="btn-mini">清除联动</button>`;
  $("dash-filter-clear").addEventListener("click", () => {
    dashFilter = null;
    renderDashboard();
  });
}

function bindDashLink(inst, d) {
  inst.on("click", params => {
    if (!params || params.componentType !== "series") return;
    if (params.seriesType === "map") return;                 // 地图区域点击不联动
    const name = params.name;
    if (name === undefined || name === null || name === "") return;
    const ci = getCategoryIdx(d.config);
    if (ci === null) return;
    dashFilter = { colIdx: parseInt(ci, 10), value: String(name) };
    renderDashboard();
  });
}

const dashboard = [];  // {type, config, title}
function refreshDashList() {
  const list = $("dash-list");
  list.innerHTML = dashboard.map((d, i) =>
    `<div class="dash-item">${i + 1}. ${d.title || d.type} <button class="btn-mini" data-rm="${i}">移除</button></div>`
  ).join("");
  list.querySelectorAll("[data-rm]").forEach(b => b.addEventListener("click", () => {
    dashboard.splice(parseInt(b.dataset.rm, 10), 1);
    refreshDashList();
  }));
}
$("btn-dash-add").addEventListener("click", () => {
  if (!currentType) { setStatus("请先选择图表类型", "error"); return; }
  dashboard.push({ type: currentType, config: collectConfig(), title: $("cfg-title").value || currentType });
  refreshDashList();
  setStatus(`已添加「${currentType}」到看板（共 ${dashboard.length} 张）`, "ok");
});
$("btn-dash-clear").addEventListener("click", () => {
  dashboard.length = 0;
  dashFilter = null;
  refreshDashList();
  $("dash-canvas").innerHTML = "";
  renderDashFilterBar();
  setStatus("看板已清空", "ok");
});
// 大屏嵌入本地图片（对标 EasyShu 6.6：可嵌本地图片如 Logo/国旗/背景，导出 HTML 时内嵌 base64 离线可用）
$("btn-dash-image").addEventListener("click", () => $("dash-image-file").click());
$("dash-image-file").addEventListener("change", (e) => {
  const file = e.target.files && e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    dashboard.push({ type: "__image__", title: file.name, img_base64: reader.result });
    refreshDashList();
    setStatus(`已嵌入本地图片「${file.name}」到看板（共 ${dashboard.length} 项）`, "ok");
  };
  reader.readAsDataURL(file);
  e.target.value = "";
});
// 大屏嵌入本地 geojson 地图（对标 EasyShu 6.6：大屏可嵌本地 geojson 地图文件）
$("btn-dash-geojson").addEventListener("click", () => $("dash-geojson-file").click());
$("dash-geojson-file").addEventListener("change", (e) => {
  const file = e.target.files && e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const geo = JSON.parse(reader.result);
      if (!geo || !geo.type) throw new Error("不是合法 geojson");
      dashboard.push({ type: "__geojson__", title: file.name.replace(/\.json$/i, ""), geojson: geo });
      refreshDashList();
      setStatus(`已嵌入本地地图「${file.name}」到看板（共 ${dashboard.length} 项）`, "ok");
    } catch (err) {
      setStatus("geojson 解析失败：" + (err.message || err), "error");
    }
  };
  reader.readAsText(file);
  e.target.value = "";
});
// 大屏添加 HTML 文本卡片（对标 EasyShu 6.7 电商销售分析_演示添加html文本：KPI 说明 / 分析结论 / 自定义富文本块）
$("btn-dash-html").addEventListener("click", () => {
  const box = $("dash-html-box");
  box.style.display = box.style.display === "none" ? "block" : "none";
  if (box.style.display === "block") $("dash-html-title").focus();
});
$("btn-dash-html-cancel").addEventListener("click", () => { $("dash-html-box").style.display = "none"; });
$("btn-dash-html-ok").addEventListener("click", () => {
  const html = $("dash-html-content").value.trim();
  if (!html) { setStatus("请输入 HTML 内容", "error"); return; }
  dashboard.push({ type: "__html__", title: $("dash-html-title").value.trim() || "HTML 文本", html });
  $("dash-html-box").style.display = "none";
  $("dash-html-title").value = "";
  $("dash-html-content").value = "";
  refreshDashList();
  setStatus(`已添加 HTML 文本卡片到看板（共 ${dashboard.length} 项）`, "ok");
});
function isGeoOption(opt) {
  return (opt.series || []).some(s => s.type === "map" || s.coordinateSystem === "geo" || (s.type === "effectScatter" && s.coordinateSystem === "geo"));
}
async function renderDashboard() {
  if (!dashboard.length) { setStatus("看板为空，请先添加图表", "error"); return; }
  if (!excelData.columns.length) { setStatus("请先读取数据", "error"); return; }
  const canvas = $("dash-canvas");
  dashInsts.forEach(i => { try { i.dispose(); } catch (e) {} });
  dashInsts = [];
  canvas.innerHTML = "";
  setStatus(`正在渲染看板 ${dashboard.length} 张图…`);
  const grid = document.createElement("div");
  grid.className = "dash-grid";
  for (let i = 0; i < dashboard.length; i++) {
    const d = dashboard[i];
    const cell = document.createElement("div");
    cell.className = "dash-cell";
    const titleEl = document.createElement("div");
    titleEl.className = "dash-title";
    titleEl.textContent = `${i + 1}. ${d.title || d.type}`;
    cell.appendChild(titleEl);
    if (d.type === "__image__") {
      const im = document.createElement("img");
      im.src = d.img_base64 || "";
      im.alt = d.title || "图片";
      im.style.width = "100%";
      im.style.height = "auto";
      im.style.borderRadius = "4px";
      cell.appendChild(im);
      grid.appendChild(cell);
      continue;
    }
    if (d.type === "__geojson__") {
      const div = document.createElement("div");
      div.style.width = "100%";
      div.style.height = "260px";
      cell.appendChild(div);
      const inst = echarts.init(div);
      dashInsts.push(inst);
      const name = "local_geo_" + (dashInsts.length);
      try {
        echarts.registerMap(name, d.geojson);
        inst.setOption({ geo: { map: name, roam: true } });
      } catch (err) {
        div.innerHTML = "<div style='color:#e74c3c;padding:8px'>geojson 渲染失败</div>";
      }
      grid.appendChild(cell);
      continue;
    }
    if (d.type === "__html__") {
      const box = document.createElement("div");
      box.className = "dash-html";
      box.innerHTML = d.html || "";
      cell.appendChild(box);
      grid.appendChild(cell);
      continue;
    }
    try {
      const res = await fetchJSON("/api/chart", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chart_type: d.type, data: getDashData(), config: d.config }),
      });
      if (res.format === "html") {
        const div = document.createElement("div");
        div.style.width = "100%"; div.style.height = "260px";
        cell.appendChild(div);
        const inst = echarts.init(div);
        dashInsts.push(inst);
        bindDashLink(inst, d);
        const apply = () => inst.setOption(res.content);
        const mapNames = collectMapNames(res.content);
        if (mapNames.length) {
          Promise.all(mapNames.map(n => ensureMapRegistered(n))).then(apply).catch(apply);
        } else { apply(); }
      } else if (res.format === "svg") {
        const wrap = document.createElement("div");
        wrap.className = "dash-svg";
        wrap.innerHTML = res.content;
        cell.appendChild(wrap);
      }
    } catch (e) {
      const err = document.createElement("div");
      err.className = "dash-err";
      err.textContent = "渲染失败：" + (e.message || e);
      cell.appendChild(err);
    }
    grid.appendChild(cell);
  }
  canvas.appendChild(grid);
  renderDashFilterBar();
  setStatus("看板渲染完成" + (dashFilter ? "（已联动筛选）" : ""), "ok");
}
$("btn-dash-render").addEventListener("click", renderDashboard);
$("btn-dash-export").addEventListener("click", async () => {
  if (!dashboard.length) { setStatus("看板为空，请先添加图表", "error"); return; }
  if (!excelData.columns.length) { setStatus("请先读取数据", "error"); return; }
  setStatus("正在生成 HTML 大屏…");
  try {
    const cards = [];
    for (const d of dashboard) {
      if (d.type === "__image__") { cards.push({ title: d.title || "图片", img: d.img_base64 }); continue; }
      if (d.type === "__geojson__") { cards.push({ title: d.title || "地图", geo: d.geojson }); continue; }
      if (d.type === "__html__") { cards.push({ title: d.title || "HTML 文本", html: d.html }); continue; }
      const res = await fetchJSON("/api/chart", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chart_type: d.type, data: excelData, config: d.config }),
      });
      cards.push({ title: d.title || d.type, res });
    }
    const echartsSrc = await fetch("/lib/echarts.min.js").then(r => r.text());
    let html = `<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8"><title>VizExcel 数据大屏</title>
<style>
body{margin:0;font-family:"Microsoft YaHei";background:linear-gradient(135deg,#0b1428 0%,#0f1b33 55%,#14253f 100%);color:#fff;min-height:100vh}
.header{text-align:center;padding:22px 16px 12px;border-bottom:1px solid rgba(120,160,220,.25)}
.header h1{margin:0;font-size:26px;letter-spacing:3px;font-weight:700}
.header .sub{font-size:12px;color:#7fa8d9;margin-top:6px;letter-spacing:1px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px;padding:18px}
.card{background:rgba(22,41,77,.88);border:1px solid rgba(120,160,220,.22);border-radius:10px;padding:12px;box-shadow:0 4px 14px rgba(0,0,0,.35)}
.card h3{margin:0 0 8px;font-size:14px;color:#9fd4ff;font-weight:normal;letter-spacing:1px}
.card svg{width:100%;height:auto}
.card .chart{width:100%;height:300px}
.card .dash-html,.card .html-card{color:#e6f0ff;font-size:13px;line-height:1.7}
.card .html-card b{color:#ffd479}
.card .html-card ul{margin:6px 0;padding-left:18px}
.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;padding:18px 18px 0}
.metric{background:rgba(22,41,77,.88);border:1px solid rgba(120,160,220,.22);border-radius:10px;padding:14px;text-align:center}
.metric .num{font-size:24px;font-weight:700;color:#ffd479}
.metric .lbl{font-size:12px;color:#9fd4ff;margin-top:4px}
.footer{text-align:center;padding:14px;font-size:11px;color:#5d7bab;letter-spacing:1px}
</style></head><body><div class="header"><h1>VizExcel 数据大屏</h1><div class="sub">Python 数据可视化大屏</div></div><div class="grid">`;
    let echartsCode = "";
    cards.forEach((c, i) => {
      if (c.img) {
        html += `<div class="card"><h3>${c.title}</h3><img src="${c.img}" style="width:100%;height:auto;border-radius:6px"></div>`;
      } else if (c.geo) {
        html += `<div class="card"><h3>${c.title}</h3><div class="chart" id="c${i}"></div></div>`;
        echartsCode += `<script>echarts.registerMap('m${i}', ${JSON.stringify(c.geo)});var el=document.getElementById('c${i}');var inst=echarts.init(el);inst.setOption({geo:{map:'m${i}',roam:true}});</script>`;
      } else if (c.html) {
        html += `<div class="card"><h3>${c.title}</h3><div class="html-card">${c.html}</div></div>`;
      } else if (c.res.format === "svg") {
        html += `<div class="card"><h3>${c.title}</h3>${c.res.content}</div>`;
      } else if (c.res.format === "html") {
        html += `<div class="card"><h3>${c.title}</h3><div class="chart" id="c${i}"></div></div>`;
        echartsCode += `<script>var el=document.getElementById('c${i}');var inst=echarts.init(el);inst.setOption(${JSON.stringify(c.res.content)});</script>`;
      }
    });
    html += `</div><div class="footer">VizExcel · 数据大屏（离线自包含）</div>`;
    html += `<script>${echartsSrc}</script>${echartsCode}</body></html>`;
    const blob = new Blob([html], { type: "text/html;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = "VizExcel-数据大屏.html"; a.click();
    URL.revokeObjectURL(url);
    setStatus("HTML 大屏已导出（共 " + cards.length + " 张图）", "ok");
  } catch (e) {
    setStatus("导出失败：" + (e.message || e), "error");
  }
});

// ---------------- 数据大屏预设模板（对标 EasyShu DashBoard 模板） ----------------
const DASH_TEMPLATES = {
  economy: {
    label: "经济看板",
    charts: [
      { type: "kpi_card", config: { value: 1, agg: "sum" }, title: "总量" },
      { type: "line", config: { x: 0, y: 1 }, title: "趋势" },
      { type: "pie", config: { names: 0, value: 1 }, title: "结构占比" },
      { type: "bar", config: { x: 0, y: 1 }, title: "对比" },
    ],
  },
  profit: {
    label: "利润看板",
    charts: [
      { type: "kpi_card", config: { value: 3, agg: "sum" }, title: "利润总额" },
      { type: "stack_bar", config: { x: 0, y: [1, 3] }, title: "收入/利润" },
      { type: "line", config: { x: 0, y: 3 }, title: "利润趋势" },
      { type: "percent_stack", config: { x: 0, y: [1, 3] }, title: "结构占比" },
    ],
  },
  salary: {
    label: "薪酬看板",
    charts: [
      { type: "kpi_card", config: { value: 3, agg: "sum" }, title: "薪酬总额" },
      { type: "box", config: { y: [3] }, title: "薪酬分布" },
      { type: "stack_bar", config: { x: 0, y: [3, 4] }, title: "部门薪酬" },
      { type: "percent_stack", config: { x: 0, y: [3, 4] }, title: "薪酬结构" },
      { type: "echarts_scatter", config: { x: 2, y: 3 }, title: "工龄 vs 薪酬" },
    ],
  },
  inventory: {
    label: "库存看板",
    charts: [
      { type: "kpi_card", config: { value: 1, agg: "sum" }, title: "库存总量" },
      { type: "line", config: { x: 0, y: 1 }, title: "库存趋势" },
      { type: "pie", config: { names: 0, value: 1 }, title: "品类占比" },
      { type: "stack_bar", config: { x: 0, y: [1, 2] }, title: "入库/出库" },
    ],
  },
  finance: {
    label: "财务能力分析",
    charts: [
      { type: "kpi_cards", config: { y: [1, 2, 3], agg: "sum" }, title: "关键财务指标" },
      { type: "line", config: { x: 0, y: 3 }, title: "利润趋势" },
      { type: "combo", config: { x: 0, y: [1, 3] }, title: "营收 vs 利润" },
      { type: "pie", config: { names: 0, value: 1 }, title: "收入结构" },
      { type: "percent_stack_area", config: { x: 0, y: [1, 3] }, title: "收支结构" },
    ],
  },
  sales: {
    label: "销售经营分析",
    charts: [
      { type: "kpi_card", config: { value: 1, agg: "sum" }, title: "销售额" },
      { type: "kpi_card", config: { value: 3, agg: "avg" }, title: "客单价" },
      { type: "bar", config: { x: 0, y: 1 }, title: "渠道对比" },
      { type: "line", config: { x: 0, y: 3 }, title: "销售趋势" },
      { type: "echarts_scatter", config: { x: 2, y: 3 }, title: "区域散点" },
    ],
  },
  link: {
    label: "联动柱形分析",
    charts: [
      { type: "echarts_bar", config: { x: 0, y: 1 }, title: "大类对比（点击联动）" },
      { type: "pie", config: { names: 0, value: 1 }, title: "结构占比" },
      { type: "line", config: { x: 0, y: 1 }, title: "趋势明细" },
      { type: "kpi_card", config: { value: 1, agg: "sum" }, title: "总量" },
    ],
  },
  ecommerce: {
    label: "电商大屏",
    charts: [
      { type: "kpi_card", config: { value: 1, agg: "sum" }, title: "销售额" },
      { type: "milestone", config: { x: 0, y: 1 }, title: "转化里程碑" },
      { type: "pie", config: { names: 0, value: 1 }, title: "品类结构" },
      { type: "bar", config: { x: 0, y: 1 }, title: "渠道对比" },
      { type: "line", config: { x: 0, y: 3 }, title: "增长趋势" },
    ],
  },
  // ---------- P16 新增（对标 EasyShu 6.7.5 数据大屏菜单） ----------
  world_econ: {
    label: "世界各国经济看板",
    charts: [
      { type: "echarts_map", config: { names: 0, value: 1, map: "world" }, title: "世界经济分布（世界地图）" },
      { type: "kpi_card", config: { value: 1, agg: "sum" }, title: "经济总量" },
      { type: "kpi_card", config: { value: 2, agg: "avg" }, title: "人均" },
      { type: "bar", config: { x: 0, y: 1 }, title: "国家对比" },
      { type: "pie", config: { names: 0, value: 1 }, title: "占比结构" },
      { type: "__html__", html: "<b>看板说明：</b>选中数据为<u>国家、经济总量、人均</u>三列；点「添加本地图片」可嵌入国旗（EasyShu 国旗文件夹或自备），点「添加本地地图」可嵌入自定义 geojson。", title: "使用说明" },
    ],
  },
  gd_econ: {
    label: "广东省经济看板",
    charts: [
      { type: "echarts_map", config: { names: 0, value: 1, map: "广东省" }, title: "广东各地级市经济（内置广东地图）" },
      { type: "kpi_card", config: { value: 1, agg: "sum" }, title: "经济总量" },
      { type: "bar", config: { x: 0, y: 1 }, title: "城市对比" },
      { type: "line", config: { x: 0, y: 3 }, title: "趋势" },
      { type: "__html__", html: "<b>数据要求：</b>第 1 列为<u>地级市名</u>（如广州市），第 2 列为经济指标数值；地图数据用市名匹配内置广东 geojson。", title: "数据说明" },
    ],
  },
  ecommerce_html: {
    label: "电商销售分析（含HTML文本）",
    charts: [
      { type: "kpi_card", config: { value: 1, agg: "sum" }, title: "销售额" },
      { type: "kpi_card", config: { value: 2, agg: "avg" }, title: "客单价" },
      { type: "milestone", config: { x: 0, y: 1 }, title: "转化里程碑" },
      { type: "pie", config: { names: 0, value: 1 }, title: "品类结构" },
      { type: "bar", config: { x: 0, y: 1 }, title: "渠道对比" },
      { type: "line", config: { x: 0, y: 3 }, title: "增长趋势" },
      { type: "__html__", html: "<b>经营分析结论：</b><ul><li>整体销售额<u>同比增长</u>，主要来自线上渠道拉动</li><li>客单价稳定，需提升复购率</li></ul>支持<b>加粗</b>/<i>斜体</i>/<span style='color:#ffd479'>彩色文字</span>等任意 HTML。", title: "经营分析结论" },
    ],
  },
  link_demo: {
    label: "联动柱形演示（图表联动）",
    charts: [
      { type: "echarts_bar", config: { x: 0, y: 1 }, title: "大类对比（点击柱条联动）" },
      { type: "pie", config: { names: 0, value: 1 }, title: "结构占比（随联动变化）" },
      { type: "line", config: { x: 0, y: 1 }, title: "趋势明细（随联动变化）" },
      { type: "kpi_card", config: { value: 1, agg: "sum" }, title: "总量（随联动变化）" },
      { type: "__html__", html: "<b>联动演示：</b>点击左侧柱形图任一柱条，全看板自动按该类别过滤并重渲染；顶部出现「联动筛选」状态条，点「清除联动」恢复全量。", title: "联动效果说明" },
    ],
  },
};
$("btn-dash-tpl").addEventListener("click", () => {
  const tpl = DASH_TEMPLATES[$("dash-tpl").value];
  if (!tpl) { setStatus("模板不存在", "error"); return; }
  dashboard.length = 0;
  tpl.charts.forEach(c => {
    if (c.type === "__html__") {
      dashboard.push({ type: "__html__", title: c.title, html: c.html });
      return;
    }
    dashboard.push({
      type: c.type,
      config: Object.assign({}, c.config, { theme: $("cfg-theme").value }),
      title: c.title,
    });
  });
  refreshDashList();
  setStatus(`已应用模板「${tpl.label}」（${tpl.charts.length} 张图，可调整字段映射后逐个重渲）`, "ok");
});

// ---------------- ⑥ 图表辅助（对标 EasyShu Excel图表辅助功能） ----------------
// 位置标定：把当前工作表最近一张 VizExcel 图表图片对齐到当前选区（含尺寸自适应）
$("btn-aux-align").addEventListener("click", async () => {
  try {
    await Excel.run(async (ctx) => {
      const ws = ctx.workbook.worksheets.getActiveWorksheet();
      const shapes = ws.shapes;
      shapes.load("items/type");
      await ctx.sync();
      const pics = shapes.items.filter(s => s.type === "Picture");
      if (!pics.length) { setStatus("当前工作表没有图表图片，请先通过 VizExcel 生成图表", "error"); return; }
      const rect = ctx.workbook.getSelectedRange().getBoundingRect();
      rect.load("left,top,width,height");
      await ctx.sync();
      const last = pics[pics.length - 1];
      last.left = rect.left; last.top = rect.top; last.width = rect.width; last.height = rect.height;
      await ctx.sync();
      setStatus("已将最近一张图表对齐到当前选区", "ok");
    });
  } catch (e) { setStatus("位置标定失败：" + e.message, "error"); }
});

// 图表更新：用当前选区数据重新渲染最近图表类型并插入替换
$("btn-aux-refresh").addEventListener("click", async () => {
  try {
    const values = await Excel.run(async (ctx) => {
      const range = ctx.workbook.getSelectedRange();
      range.load("values");
      await ctx.sync();
      return range.values;
    });
    if (!values || values.length < 2) { setStatus("请先选中包含标题行与数据行的区域", "error"); return; }
    const last = await fetchJSON("/api/last-chart").catch(() => null);
    if (!last || !last.chart_type) { setStatus("尚无最近图表，请先通过 Ribbon 或任务窗格生成一张图表", "error"); return; }
    const type = last.chart_type;
    const data = { columns: values[0].map(v => (v === null || v === undefined) ? "" : String(v)), rows: values.slice(1) };
    const cfg = Object.assign({}, collectConfig(), {
      title: (chartTypes.find(c => c.type === type) || {}).name || type,
      width: 600, height: 380, dpi: 120, show_values: true,
    });
    const res = await fetchJSON("/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chart_type: type, data, config: cfg }),
    });
    if (!res || !res.png_base64) { setStatus("更新图表失败：" + (res && res.error || "无返回"), "error"); return; }
    await insertImageToSheet(res.png_base64, "已用当前选区更新最近图表", type, data);
  } catch (e) { setStatus("图表更新失败：" + e.message, "error"); }
});

// 应用尺寸到全部图表：把当前工作表所有 VizExcel 图表图片统一为指定宽高
$("btn-aux-size").addEventListener("click", async () => {
  const w = parseInt($("aux-width").value, 10) || 520;
  const h = parseInt($("aux-height").value, 10) || 330;
  try {
    await Excel.run(async (ctx) => {
      const ws = ctx.workbook.worksheets.getActiveWorksheet();
      const shapes = ws.shapes;
      shapes.load("items/type");
      await ctx.sync();
      const pics = shapes.items.filter(s => s.type === "Picture");
      if (!pics.length) { setStatus("当前工作表没有图表图片，请先通过 VizExcel 生成图表", "error"); return; }
      pics.forEach(p => { p.width = w; p.height = h; });
      await ctx.sync();
      setStatus(`已将 ${pics.length} 张图表图片统一为 ${w}×${h}`, "ok");
    });
  } catch (e) { setStatus("应用尺寸失败：" + e.message, "error"); }
});

// 取色器：把选中颜色应用到最近图表的背景色（重新渲染最近图表类型 + 自定义背景色）
$("btn-aux-color").addEventListener("click", async () => {
  const color = $("aux-color").value || "#FFFFFF";
  try {
    const last = await fetchJSON("/api/last-chart").catch(() => null);
    if (!last || !last.chart_type) { setStatus("尚无最近图表，请先通过 Ribbon 或任务窗格生成一张图表", "error"); return; }
    const type = last.chart_type;
    const data = excelData.columns.length ? excelData : { columns: [], rows: [] };
    if (!data.columns.length) { setStatus("请先读取数据，再应用取色背景", "error"); return; }
    const cfg = Object.assign({}, collectConfig(), {
      title: (chartTypes.find(c => c.type === type) || {}).name || type,
      bg_style: color, // 自定义 hex 背景（mpl_engine _resolve_bg 支持）
      width: 600, height: 380, dpi: 120, show_values: true,
    });
    const res = await fetchJSON("/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chart_type: type, data, config: cfg }),
    });
    if (!res || !res.png_base64) { setStatus("应用取色失败：" + (res && res.error || "无返回"), "error"); return; }
    renderResult(res);
    await insertImageToSheet(res.png_base64, `已应用背景色 ${color} 到最近图表`, type, data);
  } catch (e) { setStatus("取色应用失败：" + e.message, "error"); }
});


// ---------------- ⑦ 图表编辑（P19 可编辑性：数据+样式双通道） ----------------
// 查找当前工作表最近一张 VizExcel 图片的元信息（type + 数据区地址）
async function findLastVizChartMeta() {
  return await Excel.run(async (ctx) => {
    const ws = ctx.workbook.worksheets.getActiveWorksheet();
    const shapes = ws.shapes;
    shapes.load("items/type,items/name");
    await ctx.sync();
    let last = null;
    for (const sh of shapes.items) {
      if (sh.type === "Picture" && sh.name && sh.name.indexOf("VizExcel|") === 0) {
        const parts = sh.name.split("|");
        if (parts.length >= 3) last = { type: parts[1], dataAddress: parts[2] };
      }
    }
    return last;
  });
}

// 替换最近一张 VizExcel 图片（记录原位置 → 删旧 → 插新，name 保留类型+数据区）
async function replaceLastVizChart(pngBase64, type, dataAddress) {
  return await Excel.run(async (ctx) => {
    const ws = ctx.workbook.worksheets.getActiveWorksheet();
    const shapes = ws.shapes;
    shapes.load("items/type,items/name,items/left,items/top,items/width,items/height");
    await ctx.sync();
    let last = null;
    for (const sh of shapes.items) {
      if (sh.type === "Picture" && sh.name && sh.name.indexOf("VizExcel|") === 0) last = sh;
    }
    let pos = { left: 20, top: 20, width: 520, height: 330 };
    if (last) {
      pos = { left: last.left, top: last.top, width: last.width, height: last.height };
      last.delete();
    }
    const img = ws.shapes.addImage(pngBase64, pos);
    img.name = "VizExcel|" + type + "|" + dataAddress;
    await ctx.sync();
  });
}

// 读取数据区当前值（用户可能已编辑）
async function readDataAreaValues(dataAddress) {
  return await Excel.run(async (ctx) => {
    const ws = ctx.workbook.worksheets.getActiveWorksheet();
    const addr = dataAddress.includes("!") ? dataAddress.split("!")[1] : dataAddress;
    const range = ws.getRange(addr);
    range.load("values");
    await ctx.sync();
    return range.values;
  });
}

// 组装「图表编辑」面板样式配置（与 collectConfig 的样式部分对齐）
function collectEditStyle() {
  const cfg = {
    title: $("edit-title").value.trim(),
    theme: $("edit-theme").value,
    bg_style: $("edit-bg").value || "#FFFFFF",
    width: parseInt($("edit-width").value, 10) || 600,
    height: parseInt($("edit-height").value, 10) || 380,
    dpi: 120,
    show_values: $("edit-values").value === "true",
  };
  return cfg;
}

// 「应用到最近图」：读最近图 name → 数据区当前值 → 用面板样式重渲 → 替换
$("btn-edit-apply").addEventListener("click", async () => {
  try {
    const meta = await findLastVizChartMeta();
    if (!meta) { setStatus("当前工作表没有可编辑的 VizExcel 图表，请先生成一张", "error"); return; }
    const values = await readDataAreaValues(meta.dataAddress);
    if (!values || values.length < 2) { setStatus("数据区没有有效数据（至少 2 行 2 列）", "error"); return; }
    const data = { columns: values[0].map(v => (v === null || v === undefined) ? "" : String(v)), rows: values.slice(1) };
    const type = meta.type;
    const cfg = Object.assign({}, collectEditStyle(), {
      title: $("edit-title").value.trim() || (chartTypes.find(c => c.type === type) || {}).name || type,
    });
    setStatus("正在重渲并替换最近图…");
    const res = await fetchJSON("/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chart_type: type, data, config: cfg }),
    });
    if (!res || !res.png_base64) { setStatus("重渲失败：" + (res && res.error || "无返回"), "error"); return; }
    await replaceLastVizChart(res.png_base64, type, meta.dataAddress);
    setStatus("已按面板样式应用到最近图并替换（数据区保留可继续编辑）", "ok");
  } catch (e) { setStatus("应用到最近图失败：" + e.message, "error"); }
});

// 「用数据区更新最近图」：读最近图 name → 数据区当前值 → 用当前面板样式重渲 → 替换（数据通道）
$("btn-edit-refresh").addEventListener("click", async () => {
  try {
    const meta = await findLastVizChartMeta();
    if (!meta) { setStatus("当前工作表没有可编辑的 VizExcel 图表，请先生成一张", "error"); return; }
    const values = await readDataAreaValues(meta.dataAddress);
    if (!values || values.length < 2) { setStatus("数据区没有有效数据（至少 2 行 2 列）", "error"); return; }
    const data = { columns: values[0].map(v => (v === null || v === undefined) ? "" : String(v)), rows: values.slice(1) };
    const type = meta.type;
    const cfg = Object.assign({}, collectEditStyle(), {
      title: (chartTypes.find(c => c.type === type) || {}).name || type,
    });
    setStatus("正在用数据区数据更新最近图…");
    const res = await fetchJSON("/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chart_type: type, data, config: cfg }),
    });
    if (!res || !res.png_base64) { setStatus("更新失败：" + (res && res.error || "无返回"), "error"); return; }
    await replaceLastVizChart(res.png_base64, type, meta.dataAddress);
    setStatus("已用数据区当前数据更新最近图并替换", "ok");
  } catch (e) { setStatus("用数据区更新失败：" + e.message, "error"); }
});

// ---------------- ⑧ 交互增强（P19）：数据写回 + 图表信息 ----------------

// 「数据写回新工作表」：把当前筛选后的数据集（含标题行）写入一个新工作表，便于在 Excel 侧改数据后回渲
$("btn-writeback").addEventListener("click", async () => {
  const data = getFilteredData();
  if (!data || !data.columns || !data.columns.length || !data.rows) {
    setStatus("请先读取 Excel 数据（当前没有可用数据集）", "error"); return;
  }
  setStatus("正在写回数据到新工作表…");
  try {
    await Excel.run(async (ctx) => {
      const sheet = ctx.workbook.worksheets.add("VizExcel数据" + Date.now().toString().slice(-4));
      const matrix = [data.columns].concat(data.rows);
      const range = sheet.getRangeByIndexes(0, 0, matrix.length, data.columns.length);
      range.values = matrix;
      range.load("address");
      await ctx.sync();
      setStatus("已写回 " + data.rows.length + " 行 × " + data.columns.length + " 列到 " + sheet.name + "（" + range.address + "）", "ok");
    });
  } catch (e) { setStatus("写回数据失败：" + e.message, "error"); }
});

// 「读取最近图信息」：遍历当前工作表 shapes，读最近一张 VizExcel 图片的 name（VizExcel|type|dataAddress），展示类型与数据区
$("btn-chart-info").addEventListener("click", async () => {
  try {
    const meta = await findLastVizChartMeta();
    const info = $("chart-info");
    if (!meta) {
      info.style.display = "";
      info.textContent = "当前工作表没有找到 VizExcel 图表（需先用本插件插入图表）。";
      setStatus("未找到 VizExcel 图表", "error"); return;
    }
    const name = (chartTypes.find(c => c.type === meta.type) || {}).name || meta.type;
    info.style.display = "";
    info.innerHTML = "最近图信息：<b>类型</b> " + name + "（" + meta.type + "）　<b>可编辑数据区</b> " + meta.dataAddress;
    setStatus("已读取最近图信息", "ok");
  } catch (e) { setStatus("读取图表信息失败：" + e.message, "error"); }
});
