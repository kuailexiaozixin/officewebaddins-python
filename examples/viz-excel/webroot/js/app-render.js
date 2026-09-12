/* VizExcel 前端模块 - 渲染：图表渲染/回写导出/数据整理/地图/属性模板（P19 模块化拆分，按序加载）*/

// 诊断用：前端把关键步骤/错误上报到后端 /api/log（P23 排查「插入到 Excel 无反应」）
function feLog(msg, level) {
  try {
    fetch("/api/log", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ msg: String(msg).slice(0, 500), level: level || "info" }),
    }).catch(() => {});
  } catch (e) { /* 忽略上报失败 */ }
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
    feLog("finalizePng -> autoInsertPending branch, b64len=" + b64.length);
    // P19：自动插入同样记录类型+数据区，保持可编辑
    insertImageToSheet(b64, "已按功能区命令自动插入图表到 Excel", res.chart_type || currentType, getFilteredData());
  } else {
    feLog("finalizePng done, b64len=" + b64.length + " (no autoInsert)");
  }
}

// 把 PNG base64 插入当前 Excel 工作表（Ribbon 命令自动插入 与 任务窗格「插入到 Excel」共用）
// P19：传入 type+data 时同时写入可编辑数据区并记录 name（任务窗格插入的图同样可被数据/样式双通道编辑）
async function insertImageToSheet(pngBase64, okMsg, type, data) {
  feLog("insertImageToSheet ENTER png=" + (pngBase64 ? pngBase64.length : 0) + " type=" + type + " rows=" + (data && data.rows ? data.rows.length : 0));
  try {
    await Excel.run(async (ctx) => {
      const ws = ctx.workbook.worksheets.getActiveWorksheet();
      let imgName = "VizExcel 图表";
      if (type && data && data.columns && data.columns.length && data.rows) {
        // 写入可编辑数据区：当前 usedRange 右侧空 2 列，图片 name 记录 VizExcel|<type>|<address>
        // 注意：用活动工作表的 getUsedRange()（Worksheet 方法，ExcelApi 1.1+），
        // 不用 ctx.workbook.getUsedRange()（Workbook 方法需 ExcelApi 1.5，宿主未声明 Requirement 集时不可用，
        // 真机报错 ctx.workbook.getUsedRange is not a function——P24 定位）。
        const used = ws.getUsedRange();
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
    feLog("insertImageToSheet OK");
    setStatus(okMsg || "已插入图片到 Excel 工作表", "ok");
  } catch (e) {
    feLog("insertImageToSheet FAIL: " + e.message + " | stack=" + (e.stack || "").split("\n").slice(0,3).join(";"), "error");
    setStatus("插入 Excel 失败：" + e.message, "error");
  }
}

// ---------------- 回写 Excel 与导出 ----------------
$("btn-export-excel").addEventListener("click", async () => {
  const res = window.__lastChart;
  feLog("btn-export-excel clicked, __lastChart=" + (res ? "yes" : "no") + " png=" + (res && res.png_base64 ? res.png_base64.length : 0));
  if (!res || !res.png_base64) { setStatus("请先渲染图表（回写 Excel 需 PNG）", "error"); return; }
  // P19：插入到 Excel 时记录类型+数据区，保持可编辑。getFilteredData 若抛错也要可见，不能静默无反应。
  let data;
  try { data = getFilteredData(); } catch (e) { feLog("getFilteredData threw: " + e.message, "error"); data = excelData; }
  await insertImageToSheet(res.png_base64, undefined, currentType, data);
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
