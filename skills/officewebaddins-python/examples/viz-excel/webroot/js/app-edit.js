/* VizExcel 前端模块 - 辅助+编辑：图表辅助/可编辑性/交互增强（P19 模块化拆分，按序加载）*/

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
