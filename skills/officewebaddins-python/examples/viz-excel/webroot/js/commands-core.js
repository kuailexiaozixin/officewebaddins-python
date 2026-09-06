/* VizExcel 前端模块 - 核心：常量/工具函数/P19数据区（P19 模块化拆分，按序加载）*/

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
    // 用活动工作表的 getUsedRange()（Worksheet 方法 ExcelApi 1.1+），不用
    // ctx.workbook.getUsedRange()（Workbook 方法需 ExcelApi 1.5，宿主未声明 Requirement 集时不可用）。
    const used = ws.getUsedRange();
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
