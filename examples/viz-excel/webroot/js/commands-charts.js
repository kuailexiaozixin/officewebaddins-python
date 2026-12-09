/* VizExcel 前端模块 - 命令函数：图表/交互/辅助/可编辑性（P19 模块化拆分，按序加载）*/

// ---------------- 命令：静态图（读选区 → 后端 → 插入 PNG） ----------------
async function renderStatic(type, event) {
  try {
    const values = await getSelection();
    if (!values || values.length < 2) {
      showMessage("VizExcel", "请先选中包含标题行与数据行的区域（至少 2 行 2 列）。");
      event.completed();
      return;
    }
    const data = buildData(values);
    const config = Object.assign({}, adaptConfig(type, data), {
      title: TYPE_LABEL[type] || type,
      theme: getTheme(),
      bg_style: "white",
      width: 600, height: 380, dpi: 120, show_values: true,
    });
    const res = await fetch(API + "/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chart_type: type, data, config }),
    });
    if (!res.ok) {
      const e = await res.json().catch(() => ({}));
      showMessage("VizExcel", "生成" + (TYPE_LABEL[type] || type) + "失败：" + (e.error || res.statusText));
      event.completed();
      return;
    }
    const r = await res.json();
    // P19：插入时同时写入可编辑数据区（图片 name 记录类型+数据区，供后续数据/样式双通道更新）
    await insertPngWithDataArea(r.png_base64, type, data);
    showMessage("VizExcel", "已生成并插入「" + (TYPE_LABEL[type] || type) + "」到当前工作表。");
    event.completed();
  } catch (e) {
    showMessage("VizExcel", "命令执行失败：" + e.message);
    event.completed();
  }
}

// ---------------- 命令：交互图（打开面板并预设类型） ----------------
async function openInteractive(type, event) {
  try {
    await setPending(type);
    await showTaskpaneBestEffort();
    event.completed();
  } catch (e) {
    showMessage("VizExcel", "打开面板失败：" + e.message);
    event.completed();
  }
}

// ---------------- 命令：读取选区并打开面板 ----------------
async function readSelection(event) {
  try {
    await setPending("__read__"); // 面板启动时自动读取当前选区
    await showTaskpaneBestEffort();
    event.completed();
  } catch (e) {
    showMessage("VizExcel", "打开面板失败：" + e.message);
    event.completed();
  }
}

// ---------------- 命令：辅助（导出 PNG / 插入 Excel / 主题） ----------------
async function exportPng(event) {
  try {
    const res = await fetch(API + "/api/last-chart");
    if (!res.ok) {
      showMessage("VizExcel", "还没有生成过图表。请先选中数据，点任意图表按钮生成一张。");
      event.completed();
      return;
    }
    const r = await res.json();
    const url = API + "/export-dialog.html?type=" + encodeURIComponent(r.chart_type || "");
    Office.context.ui.displayDialogAsync(url, { height: 60, width: 46, displayInIframe: true },
      (res2) => {
        if (res2.status !== Office.AsyncResultStatus.Succeeded) {
          showMessage("VizExcel", "导出窗口打开失败：" + (res2.error && res2.error.message));
        }
      });
    event.completed();
  } catch (e) {
    showMessage("VizExcel", "导出失败：" + e.message);
    event.completed();
  }
}

async function insertExcel(event) {
  try {
    const res = await fetch(API + "/api/last-chart");
    if (!res.ok) {
      showMessage("VizExcel", "还没有生成过图表。请先选中数据，点任意图表按钮生成一张。");
      event.completed();
      return;
    }
    const r = await res.json();
    await insertPngToSheet(r.png_base64);
    showMessage("VizExcel", "已把最近图表插入当前工作表。");
    event.completed();
  } catch (e) {
    showMessage("VizExcel", "插入失败：" + e.message);
    event.completed();
  }
}

async function setThemeCommand(themeName, event) {
  try {
    await setTheme(themeName);
    showMessage("VizExcel", "已设置主题：\n" + themeName + "\n（下次生成图表生效；面板内可即时预览）");
    event.completed();
  } catch (e) {
    showMessage("VizExcel", "设置主题失败：" + e.message);
    event.completed();
  }
}

// ---------------- 命令：辅助（数据整理 / 数据大屏 / 导出HTML / 清空图表） ----------------
async function transformData(event) {
  try { await setPending("__transform__"); await showTaskpaneBestEffort(); event.completed(); }
  catch (e) { showMessage("VizExcel", "打开面板失败：" + e.message); event.completed(); }
}
async function dashboardCmd(event) {
  try { await setPending("__dashboard__"); await showTaskpaneBestEffort(); event.completed(); }
  catch (e) { showMessage("VizExcel", "打开面板失败：" + e.message); event.completed(); }
}
async function exportHtmlCmd(event) {
  try { await setPending("__dash_export__"); await showTaskpaneBestEffort(); event.completed(); }
  catch (e) { showMessage("VizExcel", "打开面板失败：" + e.message); event.completed(); }
}
// P23 问题C：⑧ 交互增强（数据写回 + 图表信息）面板入口
async function openInteract(event) {
  try { await setPending("__interact__"); await showTaskpaneBestEffort(); event.completed(); }
  catch (e) { showMessage("VizExcel", "打开面板失败：" + e.message); event.completed(); }
}
// P23 问题C：⑨ 示例数据（写入工作表 + 一键演示）面板入口
async function openSamples(event) {
  try { await setPending("__samples__"); await showTaskpaneBestEffort(); event.completed(); }
  catch (e) { showMessage("VizExcel", "打开面板失败：" + e.message); event.completed(); }
}
// ---------------- 辅助命令（对标 EasyShu「Excel图表辅助功能」菜单） ----------------
// 位置标定：把当前工作表最近一张 VizExcel 图表图片对齐到当前选区（含尺寸自适应）
async function alignChart(event) {
  try {
    await Excel.run(async (ctx) => {
      const ws = ctx.workbook.worksheets.getActiveWorksheet();
      const shapes = ws.shapes;
      shapes.load("items/type");
      await ctx.sync();
      const pics = shapes.items.filter(s => s.type === "Picture");
      if (!pics.length) {
        showMessage("VizExcel", "当前工作表没有图表图片，请先通过 VizExcel 生成图表。");
        return;
      }
      const rect = ctx.workbook.getSelectedRange().getBoundingRect();
      rect.load("left,top,width,height");
      await ctx.sync();
      const last = pics[pics.length - 1];
      last.left = rect.left;
      last.top = rect.top;
      last.width = rect.width;
      last.height = rect.height;
      await ctx.sync();
      showMessage("VizExcel", "已将最近一张图表对齐到当前选区。");
    });
    event.completed();
  } catch (e) { showMessage("VizExcel", "位置标定失败：" + e.message); event.completed(); }
}

// 图表尺寸：打开任务窗格「⑥ 图表辅助」面板（宽/高输入 + 应用到全部图片）
async function chartSize(event) {
  try { await setPending("__aux_size__"); await showTaskpaneBestEffort(); event.completed(); }
  catch (e) { showMessage("VizExcel", "打开面板失败：" + e.message); event.completed(); }
}

// 图表更新：用当前选区数据重新渲染最近图表类型并插入替换
async function refreshChart(event) {
  try {
    const values = await getSelection();
    if (!values || values.length < 2) {
      showMessage("VizExcel", "请先选中包含标题行与数据行的区域（至少 2 行 2 列）。");
      event.completed();
      return;
    }
    const last = await fetch(API + "/api/last-chart").then(r => r.ok ? r.json() : null).catch(() => null);
    if (!last || !last.chart_type) {
      showMessage("VizExcel", "尚无最近图表，请先通过 Ribbon 或任务窗格生成一张图表。");
      event.completed();
      return;
    }
    const type = last.chart_type;
    const data = buildData(values);
    const config = Object.assign({}, adaptConfig(type, data), {
      title: TYPE_LABEL[type] || type,
      theme: getTheme(),
      bg_style: "white", width: 600, height: 380, dpi: 120, show_values: true,
    });
    const res = await fetch(API + "/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chart_type: type, data, config }),
    });
    if (!res.ok) {
      const e = await res.json().catch(() => ({}));
      showMessage("VizExcel", "更新图表失败：" + (e.error || res.statusText));
      event.completed();
      return;
    }
    const r = await res.json();
    // P19：更新后同样写数据区，保持图表可继续编辑
    await insertPngWithDataArea(r.png_base64, type, data);
    showMessage("VizExcel", "已用当前选区数据更新「" + (TYPE_LABEL[type] || type) + "」。");
    event.completed();
  } catch (e) { showMessage("VizExcel", "图表更新失败：" + e.message); event.completed(); }
}

// 取色器：打开任务窗格「⑥ 图表辅助」面板（色板 → 应用到最近图表背景）
async function colorPicker(event) {
  try { await setPending("__aux_color__"); await showTaskpaneBestEffort(); event.completed(); }
  catch (e) { showMessage("VizExcel", "打开面板失败：" + e.message); event.completed(); }
}

// ---------------- P19 可编辑性：数据通道（用数据区更新最近图） ----------------
// 读取最近一张 VizExcel 图片 name 记录的数据区 → 读当前值（用户可能已改）→ 重渲 → 替换。
async function updateChartFromDataArea(event) {
  try {
    const meta = await findLastVizChartMeta();
    if (!meta) {
      showMessage("VizExcel", "当前工作表没有可编辑的 VizExcel 图表（需由本插件生成）。");
      event.completed();
      return;
    }
    const addr = meta.dataAddress.includes("!") ? meta.dataAddress.split("!")[1] : meta.dataAddress;
    const values = await Excel.run(async (ctx) => {
      const ws = ctx.workbook.worksheets.getActiveWorksheet();
      const range = ws.getRange(addr);
      range.load("values");
      await ctx.sync();
      return range.values;
    });
    if (!values || values.length < 2) {
      showMessage("VizExcel", "数据区没有有效数据（至少 2 行 2 列）。");
      event.completed();
      return;
    }
    const type = meta.type;
    const data = buildData(values);
    const config = Object.assign({}, adaptConfig(type, data), {
      title: TYPE_LABEL[type] || type,
      theme: getTheme(),
      bg_style: "white", width: 600, height: 380, dpi: 120, show_values: true,
    });
    const res = await fetch(API + "/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chart_type: type, data, config }),
    });
    if (!res.ok) {
      const e = await res.json().catch(() => ({}));
      showMessage("VizExcel", "更新图表失败：" + (e.error || res.statusText));
      event.completed();
      return;
    }
    const r = await res.json();
    await replaceLastVizChart(r.png_base64, type, meta.dataAddress);
    showMessage("VizExcel", "已用数据区当前数据更新「" + (TYPE_LABEL[type] || type) + "」并替换。");
    event.completed();
  } catch (e) { showMessage("VizExcel", "用数据区更新失败：" + e.message); event.completed(); }
}

// ---------------- P19 可编辑性：样式通道（打开任务窗格「⑦ 图表编辑」面板） ----------------
// Ribbon → setPending(__edit_style__) 打开面板；面板中改样式后点「应用到最近图」重渲替换。
async function applyStyleToLastChart(event) {
  try { await setPending("__edit_style__"); await showTaskpaneBestEffort(); event.completed(); }
  catch (e) { showMessage("VizExcel", "打开面板失败：" + e.message); event.completed(); }
}

async function clearCharts(event) {
  try {
    await Excel.run(async (ctx) => {
      const shapes = ctx.workbook.worksheets.getActiveWorksheet().shapes;
      shapes.load("items");
      await ctx.sync();
      let removed = 0;
      const items = shapes.items.slice();
      for (const sh of items) {
        if (sh.type === "Picture") { sh.delete(); removed++; }
      }
      await ctx.sync();
      showMessage("VizExcel", removed ? `已清除 ${removed} 张图表图片。` : "当前工作表没有可清除的图表图片。");
    });
    event.completed();
  } catch (e) { showMessage("VizExcel", "清空失败：" + e.message); event.completed(); }
}
