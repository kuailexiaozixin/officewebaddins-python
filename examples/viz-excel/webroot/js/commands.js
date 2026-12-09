/* VizExcel Ribbon 命令（FunctionFile 运行时）
   对标 EasyShu 功能区：选中数据 → 点图表按钮 → 静态图直接插入工作表；
   交互图打开任务窗格展示；辅助按钮导出 PNG / 插入 Excel；主题菜单 14 种配色。

   注意：本脚本运行在与任务窗格隔离的 FunctionFile 页面，DOM 不共享；
   通过 /api/last-chart（后端缓存最近图表）与 document.settings（主题/pendingChartType）通信。
*/
"use strict";

const API = ""; // 同源（commands.html 由后端服务加载）

// 图表类型 → 默认字段映射（列索引；不依赖标题行）
const TYPE_CONFIG = {
  bar: { x: 0, y: [1] },
  barh: { x: 0, y: [1] },
  line: { x: 0, y: [1] },
  area: { x: 0, y: [1] },
  waterfall: { x: 0, y: 1 },
  funnel: { x: 0, y: 1 },
  pie: { names: 0, value: 1 },
  donut: { names: 0, value: 1 },
  treemap: { names: 0, value: 1 },
  scatter: { x: 0, y: 1 },
  bubble: { x: 0, y: 1, z: 2 },
  box: { y: [1] },
  hist: { y: 1 },
  heatmap: { x: 0, y: [1] },
  corr: { y: [1, 2, 3] },
  small_multiples: { x: 0, y: 1, group: 2 },
  combo: { x: 0, y: [1, 2] },
  radar: { x: 0, y: [1, 2, 3] },
  gantt: { x: 0, start: 1, end: 2 },
  bullet: { x: 0, value: 1, target: 2 },
  bar3d: { x: 0, y: 1 },
  diverging: { x: 0, y: [1, 2] },
  percent_stack: { x: 0, y: [1, 2] },
  percent_stack_area: { x: 0, y: [1, 2] },
  butterfly: { names: 0, left: 1, right: 2 },
  stack_bar: { x: 0, y: [1, 2] },
  stack_area: { x: 0, y: [1, 2] },
  pyramid: { names: 0, left: 1, right: 2 },
  slope: { names: 0, start: 1, end: 2 },
  waffle: { names: 0, value: 1 },
  wordcloud: { names: 0, value: 1 },
  venn: { y: [1, 2, 3] },
  mosaic: { names: 0, value: 1 },
  pareto: { x: 0, y: 1 },
  errorbar: { x: 0, y: 1 },
  density: { y: 1 },
  violin: { y: 1 },
  density2d: { x: 1, y: 2 },
  bcg: { x: 0, y: 1, names: 2, z: 3 },
  beeswarm: { y: 1 },
  scatter3d: { x: 1, y: 2, z: 3 },
  surface: { x: 1, y: 2, z: 3 },
  stream: { x: 0, y: [1, 2] },
  pca: { y: [1, 2, 3], names: 0 },
  kmeans: { y: [1, 2, 3], names: 0, k: 3 },
  dendrogram: { y: [1, 2, 3], names: 0 },
  elbow: { y: [1, 2, 3] },
  silhouette: { y: [1, 2, 3] },
  gmm: { y: [1, 2, 3], names: 0 },
  pam: { y: [1, 2, 3], names: 0 },
  echarts_corr: { y: [1, 2, 3] },
  fcm: { y: [1, 2, 3], names: 0 },
  gap_stat: { y: [1, 2, 3] },
  splom: { y: [1, 2, 3] },
  echarts_chord: { x: 0, y: [1] },
  echarts_circle_treemap: { names: 0, value: 1 },
  pca_biplot: { y: [1, 2, 3], names: 0 },
  tsne: { y: [1, 2, 3], names: 0 },
  bic_aic: { y: [1, 2, 3] },
  dbscan: { y: [1, 2, 3], names: 0 },
  mean_shift: { y: [1, 2, 3], names: 0 },
  themeriver: { x: 0, y: [1], series: 2 },
  echarts_truncated: { x: 0, y: [1], break: 4 },
  echarts_truncated_barh: { x: 0, y: [1], break: 4 },
  echarts_stack_guide: { x: 0, y: [1, 2] },
  kpi_card: { value: 1 },
  kpi_cards: { y: [1, 2, 3], agg: "sum" },
  gauge_mpl: { value: 1 },
  echarts_funnel: { x: 0, y: 1 },
  echarts_boxplot: { y: [1] },
  echarts_heatmap: { x: 0, y: [1] },
  milestone: { x: 0, y: [1, 2, 3] },
  // ---------- 统计检验与质量分析（EasyShu R 目录） ----------
  qq_plot: { y: 1 },
  pp_plot: { y: 1 },
  ecdf: { y: 1 },
  prob_dist: { y: [1, 2, 3] },
  run_chart: { y: 1 },
  xmr_chart: { y: 1 },
  xbar_r_chart: { y: 1, group: 0 },
  capability: { y: 1, value: 2, names: 3 },
  ridgeline: { y: [1, 2, 3] },
  lollipop: { x: 0, y: 1 },
  // ---------- P17 多维对比与统计分布（EasyShu R 作品集） ----------
  parallel_coords: { y: [1, 2, 3] },
  dumbbell: { names: 0, left: 1, right: 2 },
  lorenz: { y: 1 },
  marginal_scatter: { x: 1, y: 2 },
  hexbin: { x: 1, y: 2 },
  contour_density: { x: 1, y: 2 },
  roc_curve: { y: 1, value: 2 },
  forest_plot: { names: 0, y: 1, value: 2, err: 3 },
};

// 类型显示名（与 /api/chart-types 对齐）
const TYPE_LABEL = {
  bar: "柱形图", barh: "条形图", line: "折线图", area: "面积图",
  waterfall: "瀑布图", funnel: "漏斗图", pie: "饼图", donut: "圆环图",
  treemap: "树状图", scatter: "散点图", bubble: "气泡图", box: "箱线图",
  hist: "直方图", heatmap: "热力图", corr: "相关系数矩阵",
  small_multiples: "多图神器",
  echarts_bar: "交互柱形图", echarts_line: "交互折线图", echarts_pie: "交互饼图",
  echarts_radar: "雷达图", echarts_gauge: "仪表盘", echarts_sankey: "桑基图",
  echarts_map: "中国地图",
  small_multiples: "多图神器",
  combo: "组合图", radar: "雷达图", gantt: "甘特图", bullet: "子弹图", bar3d: "3D柱形",
  diverging: "偏差图", percent_stack: "百分比堆积", percent_stack_area: "百分比堆积面积",
  butterfly: "蝴蝶图", stack_bar: "堆积柱", stack_area: "堆积面积", pyramid: "金字塔图", slope: "坡度图",
  waffle: "华夫饼", wordcloud: "词云", venn: "维恩图", mosaic: "马赛克图",
  pareto: "帕累托", errorbar: "误差线", density: "核密度", violin: "小提琴",
  density2d: "二维密度", bcg: "波士顿矩阵", beeswarm: "蜂群图", scatter3d: "3D散点",
  surface: "3D曲面", stream: "河流图", pca: "PCA主成分", kmeans: "KMeans聚类",
  dendrogram: "层次聚类树状图", kpi_card: "KPI卡片", kpi_cards: "KPI卡片组", gauge_mpl: "进度环",
  echarts_rose: "玫瑰图", echarts_graph: "关系图", echarts_combo: "交互组合图",
  echarts_scatter: "交互散点图", echarts_treemap: "交互树状图", echarts_candlestick: "K线图",
  echarts_calendar: "日历图", echarts_sunburst: "旭日图", echarts_map_bubble: "地图气泡",
  echarts_map_heat: "插值热力图",
  echarts_funnel: "交互漏斗图", echarts_boxplot: "交互箱线图", echarts_heatmap: "交互热力图",
  milestone: "里程碑图", fcm: "FCM模糊聚类", gap_stat: "Gap统计量图", splom: "矩阵散点图",
  echarts_chord: "和弦图", echarts_circle_treemap: "圆形树状图", pca_biplot: "PCA双标图",
  tsne: "t-SNE降维", bic_aic: "BIC/AIC准则图", dbscan: "DBSCAN密度聚类",
  mean_shift: "均值漂移聚类", themeriver: "主题河流图", echarts_truncated: "截断柱状图",
  echarts_truncated_barh: "截断条形图", echarts_stack_guide: "堆积柱颜色引导",
  // ---------- 统计检验与质量分析（EasyShu R 目录） ----------
  qq_plot: "QQ图", pp_plot: "PP图", ecdf: "经验累积分布图", prob_dist: "概率分布图",
  run_chart: "运行图", xmr_chart: "XmR控制图", xbar_r_chart: "均值-极差控制图",
  capability: "过程能力分析", ridgeline: "山脊线图", lollipop: "棒棒图",
  parallel_coords: "平行坐标图", dumbbell: "哑铃图", lorenz: "洛伦兹曲线",
  marginal_scatter: "边际分布散点图", hexbin: "六边形密度图", contour_density: "等高线二维密度图",
  roc_curve: "ROC曲线", forest_plot: "森林图",
};

// ---------------- 工具 ----------------
async function getSelection() {
  return await Excel.run(async (ctx) => {
    const range = ctx.workbook.getSelectedRange();
    range.load("values");
    await ctx.sync();
    return range.values;
  });
}

function buildData(values) {
  return {
    columns: values[0].map(v => (v === null || v === undefined) ? "" : String(v)),
    rows: values.slice(1),
  };
}

// 按实际列数自适应字段映射（列少时降级）
function adaptConfig(type, data) {
  const cfg = Object.assign({}, TYPE_CONFIG[type] || {});
  const ncol = data.columns.length;
  if (type === "corr") {
    cfg.y = ncol >= 4 ? [1, 2, 3] : (ncol >= 3 ? [1, 2] : [1]);
  }
  if (type === "bubble" && ncol < 3) delete cfg.z;
  if (type === "small_multiples" && ncol < 3) delete cfg.group;
  if (type === "radar" && ncol < 3) cfg.y = [1];
  if ((type === "density2d" || type === "scatter3d" || type === "surface") && ncol < 2) cfg.x = 0, cfg.y = 1;
  if (type === "candlestick" && ncol < 5) { throw new Error("K线图需要至少 5 列：日期、开盘、收盘、最低、最高"); }
  if ((type === "echarts_map_bubble" || type === "echarts_map_heat") && ncol < 4) { throw new Error("地图气泡/插值热力需要至少 4 列：地区、纬度、经度、数值"); }
  return cfg;
}

function getTheme() {
  return Office.context.document.settings.get("vizTheme") || "ggplot2";
}

function setTheme(themeName) {
  // 官方 Settings API：无 setAsync，只有 set（改内存缓存）+ saveAsync（持久化到文档）。
  // 主题是文档级持久化偏好；同一 FunctionFile 实例内 set 后 renderStatic 的 getTheme() 即可读。
  return new Promise((resolve) => {
    const s = Office.context.document.settings;
    s.set("vizTheme", themeName);
    s.saveAsync(() => resolve());
  });
}

function setPending(type) {
  // Ribbon 命令 → 任务窗格 命令队列：走后端 /api/pending（真实 Office 中 FunctionFile 与
  // 任务窗格是独立 Office.js 实例，document.settings 跨实例不实时同步；后端队列为唯一可靠通道）。
  return new Promise((resolve) => {
    fetch(API + "/api/pending", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ value: type }),
    })
      .then(() => resolve())
      .catch(() => resolve()); // 后端不可达也放行，避免阻塞命令回调（event.completed 必须调用）
  });
}

// 尽力显示任务窗格：非共享运行时下 Office.addin.showAsTaskpane 可能不可用；
// 窗格已打开时它只是改变可见性（官方文档：不重载、不改状态），即使抛错也不影响后端队列链路。
async function showTaskpaneBestEffort() {
  try { await showTaskpaneBestEffort(); } catch (e) { /* 忽略：窗格已打开或不可用 */ }
}

// 错误/提示对话框（FunctionFile 无可见 UI，用 Dialog 展示）
function showMessage(title, msg) {
  const text = encodeURIComponent(`${title}\n\n${msg}`);
  const url = `about:blank`;
  try {
    Office.context.ui.displayDialogAsync(
      API + "/message-dialog.html?title=" + encodeURIComponent(title) + "&msg=" + encodeURIComponent(msg),
      { height: 32, width: 40, displayInIframe: true },
      (r) => { if (r.status !== Office.AsyncResultStatus.Succeeded) { /* 忽略 */ } }
    );
  } catch (e) { /* 静默 */ }
}

async function insertPngToSheet(pngBase64, name) {
  await Excel.run(async (ctx) => {
    const ws = ctx.workbook.worksheets.getActiveWorksheet();
    const img = ws.shapes.addImage(pngBase64, { left: 20, top: 20, width: 520, height: 330 });
    if (name) img.name = name; // 便于辅助命令（位置标定/尺寸/更新）定位 VizExcel 图片
    await ctx.sync();
  });
}

// ---------------- P19 可编辑性：数据区写入（图片 name 记录 VizExcel|<type>|<数据区地址>） ----------------
// 把图表数据（columns+rows）写入当前工作表 usedRange 右侧空列，作为可编辑数据区；
// 图片 name 携带「图表类型 + 数据区地址」，供「用数据区更新图表」读取当前值并重渲替换。
async function insertPngWithDataArea(pngBase64, type, data) {
  return await Excel.run(async (ctx) => {
    const ws = ctx.workbook.worksheets.getActiveWorksheet();
    // 计算数据区起始列：当前 usedRange 右侧空 2 列，避免覆盖已有内容
    const used = ctx.workbook.getUsedRange();
    used.load("columnCount");
    await ctx.sync();
    const startCol = (used.columnCount || 0) + 2;
    const matrix = [data.columns].concat(data.rows);
    const target = ws.getCell(0, startCol);
    target.getResizedRange(matrix.length - 1, data.columns.length - 1).values = matrix;
    const dataRange = ws.getRangeByIndexes(0, startCol, matrix.length, data.columns.length);
    dataRange.load("address");
    await ctx.sync();
    const img = ws.shapes.addImage(pngBase64, { left: 20, top: 20, width: 520, height: 330 });
    img.name = "VizExcel|" + type + "|" + dataRange.address;
    await ctx.sync();
  });
}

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

// 替换最近一张 VizExcel 图片：记录原位置 → 删除旧图 → 插入新图（name 保留类型+数据区）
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

// ---------------- 注册命令（Office.actions.associate） ----------------
Office.onReady(() => {
  Office.actions.associate("transformData", transformData);
  Office.actions.associate("dashboardCmd", dashboardCmd);
  Office.actions.associate("exportHtmlCmd", exportHtmlCmd);
  Office.actions.associate("clearCharts", clearCharts);
  // P18 辅助命令（对标 EasyShu Excel图表辅助功能）
  Office.actions.associate("alignChart", alignChart);
  Office.actions.associate("chartSize", chartSize);
  Office.actions.associate("refreshChart", refreshChart);
  Office.actions.associate("colorPicker", colorPicker);
  // P19 可编辑性命令（数据通道：用数据区更新；样式通道：打开面板）
  Office.actions.associate("updateChartFromDataArea", updateChartFromDataArea);
  Office.actions.associate("applyStyleToLastChart", applyStyleToLastChart);
});
// ---------------- 注册命令（Office.actions.associate） ----------------
Office.onReady(() => {
  Office.actions.associate("readSelection", readSelection);

  Office.actions.associate("chart_bar", (e) => renderStatic("bar", e));
  Office.actions.associate("chart_barh", (e) => renderStatic("barh", e));
  Office.actions.associate("chart_line", (e) => renderStatic("line", e));
  Office.actions.associate("chart_area", (e) => renderStatic("area", e));
  Office.actions.associate("chart_waterfall", (e) => renderStatic("waterfall", e));
  Office.actions.associate("chart_funnel", (e) => renderStatic("funnel", e));
  Office.actions.associate("chart_pie", (e) => renderStatic("pie", e));
  Office.actions.associate("chart_donut", (e) => renderStatic("donut", e));
  Office.actions.associate("chart_treemap", (e) => renderStatic("treemap", e));
  Office.actions.associate("chart_scatter", (e) => renderStatic("scatter", e));
  Office.actions.associate("chart_bubble", (e) => renderStatic("bubble", e));
  Office.actions.associate("chart_box", (e) => renderStatic("box", e));
  Office.actions.associate("chart_hist", (e) => renderStatic("hist", e));
  Office.actions.associate("chart_heatmap", (e) => renderStatic("heatmap", e));
  Office.actions.associate("chart_corr", (e) => renderStatic("corr", e));
  Office.actions.associate("chart_corr_signif", (e) => renderStatic("corr_signif", e));
  Office.actions.associate("chart_corr_ci", (e) => renderStatic("corr_ci", e));
  Office.actions.associate("chart_mantel_test", (e) => renderStatic("mantel_test", e));
  Office.actions.associate("chart_small_multiples", (e) => renderStatic("small_multiples", e));
  Office.actions.associate("chart_combo", (e) => renderStatic("combo", e));
  Office.actions.associate("chart_radar", (e) => renderStatic("radar", e));
  Office.actions.associate("chart_gantt", (e) => renderStatic("gantt", e));
  Office.actions.associate("chart_bullet", (e) => renderStatic("bullet", e));
  Office.actions.associate("chart_bar3d", (e) => renderStatic("bar3d", e));
  Office.actions.associate("chart_diverging", (e) => renderStatic("diverging", e));
  Office.actions.associate("chart_percent_stack", (e) => renderStatic("percent_stack", e));
  Office.actions.associate("chart_percent_stack_area", (e) => renderStatic("percent_stack_area", e));
  Office.actions.associate("chart_butterfly", (e) => renderStatic("butterfly", e));
  Office.actions.associate("chart_stack_bar", (e) => renderStatic("stack_bar", e));
  Office.actions.associate("chart_stack_area", (e) => renderStatic("stack_area", e));
  Office.actions.associate("chart_pyramid", (e) => renderStatic("pyramid", e));
  Office.actions.associate("chart_slope", (e) => renderStatic("slope", e));
  Office.actions.associate("chart_waffle", (e) => renderStatic("waffle", e));
  Office.actions.associate("chart_wordcloud", (e) => renderStatic("wordcloud", e));
  Office.actions.associate("chart_venn", (e) => renderStatic("venn", e));
  Office.actions.associate("chart_mosaic", (e) => renderStatic("mosaic", e));
  Office.actions.associate("chart_pareto", (e) => renderStatic("pareto", e));
  Office.actions.associate("chart_errorbar", (e) => renderStatic("errorbar", e));
  Office.actions.associate("chart_density", (e) => renderStatic("density", e));
  Office.actions.associate("chart_violin", (e) => renderStatic("violin", e));
  Office.actions.associate("chart_density2d", (e) => renderStatic("density2d", e));
  Office.actions.associate("chart_bcg", (e) => renderStatic("bcg", e));
  Office.actions.associate("chart_beeswarm", (e) => renderStatic("beeswarm", e));
  Office.actions.associate("chart_scatter3d", (e) => renderStatic("scatter3d", e));
  Office.actions.associate("chart_surface", (e) => renderStatic("surface", e));
  Office.actions.associate("chart_stream", (e) => renderStatic("stream", e));
  Office.actions.associate("chart_pca", (e) => renderStatic("pca", e));
  Office.actions.associate("chart_kmeans", (e) => renderStatic("kmeans", e));
  Office.actions.associate("chart_dendrogram", (e) => renderStatic("dendrogram", e));
  Office.actions.associate("chart_elbow", (e) => renderStatic("elbow", e));
  Office.actions.associate("chart_silhouette", (e) => renderStatic("silhouette", e));
  Office.actions.associate("chart_gmm", (e) => renderStatic("gmm", e));
  Office.actions.associate("chart_pam", (e) => renderStatic("pam", e));
  Office.actions.associate("chart_echarts_corr", (e) => openInteractive("echarts_corr", e));
  Office.actions.associate("chart_echarts_corr_stats", (e) => openInteractive("echarts_corr_stats", e));
  Office.actions.associate("chart_kpi_card", (e) => renderStatic("kpi_card", e));
  Office.actions.associate("chart_kpi_cards", (e) => renderStatic("kpi_cards", e));
  Office.actions.associate("chart_gauge_mpl", (e) => renderStatic("gauge_mpl", e));

  Office.actions.associate("chart_echarts_bar", (e) => openInteractive("echarts_bar", e));
  Office.actions.associate("chart_echarts_line", (e) => openInteractive("echarts_line", e));
  Office.actions.associate("chart_echarts_pie", (e) => openInteractive("echarts_pie", e));
  Office.actions.associate("chart_echarts_radar", (e) => openInteractive("echarts_radar", e));
  Office.actions.associate("chart_echarts_gauge", (e) => openInteractive("echarts_gauge", e));
  Office.actions.associate("chart_echarts_sankey", (e) => openInteractive("echarts_sankey", e));
  Office.actions.associate("chart_echarts_map", (e) => openInteractive("echarts_map", e));
  Office.actions.associate("chart_echarts_rose", (e) => openInteractive("echarts_rose", e));
  Office.actions.associate("chart_echarts_graph", (e) => openInteractive("echarts_graph", e));
  Office.actions.associate("chart_echarts_combo", (e) => openInteractive("echarts_combo", e));
  Office.actions.associate("chart_echarts_scatter", (e) => openInteractive("echarts_scatter", e));
  Office.actions.associate("chart_echarts_treemap", (e) => openInteractive("echarts_treemap", e));
  Office.actions.associate("chart_echarts_candlestick", (e) => openInteractive("echarts_candlestick", e));
  Office.actions.associate("chart_echarts_calendar", (e) => openInteractive("echarts_calendar", e));
  Office.actions.associate("chart_echarts_sunburst", (e) => openInteractive("echarts_sunburst", e));
  Office.actions.associate("chart_echarts_map_bubble", (e) => openInteractive("echarts_map_bubble", e));
  Office.actions.associate("chart_echarts_map_heat", (e) => openInteractive("echarts_map_heat", e));
  Office.actions.associate("chart_echarts_funnel", (e) => openInteractive("echarts_funnel", e));
  Office.actions.associate("chart_echarts_boxplot", (e) => openInteractive("echarts_boxplot", e));
  // ---------- 统计检验与质量分析（EasyShu R 目录） ----------
  Office.actions.associate("chart_qq_plot", (e) => renderStatic("qq_plot", e));
  Office.actions.associate("chart_pp_plot", (e) => renderStatic("pp_plot", e));
  Office.actions.associate("chart_ecdf", (e) => renderStatic("ecdf", e));
  Office.actions.associate("chart_prob_dist", (e) => renderStatic("prob_dist", e));
  Office.actions.associate("chart_run_chart", (e) => renderStatic("run_chart", e));
  Office.actions.associate("chart_xmr_chart", (e) => renderStatic("xmr_chart", e));
  Office.actions.associate("chart_xbar_r_chart", (e) => renderStatic("xbar_r_chart", e));
  Office.actions.associate("chart_capability", (e) => renderStatic("capability", e));
  Office.actions.associate("chart_ridgeline", (e) => renderStatic("ridgeline", e));
  Office.actions.associate("chart_lollipop", (e) => renderStatic("lollipop", e));
  Office.actions.associate("chart_parallel_coords", (e) => renderStatic("parallel_coords", e));
  Office.actions.associate("chart_dumbbell", (e) => renderStatic("dumbbell", e));
  Office.actions.associate("chart_lorenz", (e) => renderStatic("lorenz", e));
  Office.actions.associate("chart_marginal_scatter", (e) => renderStatic("marginal_scatter", e));
  Office.actions.associate("chart_hexbin", (e) => renderStatic("hexbin", e));
  Office.actions.associate("chart_contour_density", (e) => renderStatic("contour_density", e));
  Office.actions.associate("chart_roc_curve", (e) => renderStatic("roc_curve", e));
  Office.actions.associate("chart_forest_plot", (e) => renderStatic("forest_plot", e));

  Office.actions.associate("chart_echarts_heatmap", (e) => openInteractive("echarts_heatmap", e));
  Office.actions.associate("chart_milestone", (e) => openInteractive("milestone", e));
  Office.actions.associate("chart_fcm", (e) => renderStatic("fcm", e));
  Office.actions.associate("chart_gap_stat", (e) => renderStatic("gap_stat", e));
  Office.actions.associate("chart_splom", (e) => renderStatic("splom", e));
  Office.actions.associate("chart_echarts_chord", (e) => openInteractive("echarts_chord", e));
  Office.actions.associate("chart_echarts_circle_treemap", (e) => openInteractive("echarts_circle_treemap", e));
  Office.actions.associate("chart_pca_biplot", (e) => renderStatic("pca_biplot", e));
  Office.actions.associate("chart_tsne", (e) => renderStatic("tsne", e));
  Office.actions.associate("chart_bic_aic", (e) => renderStatic("bic_aic", e));
  Office.actions.associate("chart_dbscan", (e) => renderStatic("dbscan", e));
  Office.actions.associate("chart_mean_shift", (e) => renderStatic("mean_shift", e));
  Office.actions.associate("chart_themeriver", (e) => openInteractive("themeriver", e));
  Office.actions.associate("chart_echarts_truncated", (e) => openInteractive("echarts_truncated", e));
  Office.actions.associate("chart_echarts_truncated_barh", (e) => openInteractive("echarts_truncated_barh", e));
  Office.actions.associate("chart_echarts_stack_guide", (e) => openInteractive("echarts_stack_guide", e));

  Office.actions.associate("exportPng", exportPng);
  Office.actions.associate("insertExcel", insertExcel);

  Office.actions.associate("setTheme_ggplot2", (e) => setThemeCommand("ggplot2", e));
  Office.actions.associate("setTheme_Set1", (e) => setThemeCommand("Set1", e));
  Office.actions.associate("setTheme_Set2", (e) => setThemeCommand("Set2", e));
  Office.actions.associate("setTheme_Set3", (e) => setThemeCommand("Set3", e));
  Office.actions.associate("setTheme_Paired", (e) => setThemeCommand("Paired", e));
  Office.actions.associate("setTheme_Dark2", (e) => setThemeCommand("Dark2", e));
  Office.actions.associate("setTheme_Accent", (e) => setThemeCommand("Accent", e));
  Office.actions.associate("setTheme_bz1", (e) => setThemeCommand("商业周刊1", e));
  Office.actions.associate("setTheme_bz2", (e) => setThemeCommand("商业周刊2", e));
  Office.actions.associate("setTheme_hj1", (e) => setThemeCommand("华尔街日报1", e));
  Office.actions.associate("setTheme_hj2", (e) => setThemeCommand("华尔街日报2", e));
  Office.actions.associate("setTheme_hj3", (e) => setThemeCommand("华尔街日报3", e));
  Office.actions.associate("setTheme_jjxr1", (e) => setThemeCommand("经济学人1", e));
  Office.actions.associate("setTheme_jjxr2", (e) => setThemeCommand("经济学人2", e));
});
