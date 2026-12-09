/* VizExcel 前端模块 - 数据大屏：看板联动筛选/预设模板（P19 模块化拆分，按序加载）*/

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
