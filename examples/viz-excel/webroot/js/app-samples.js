/* VizExcel 前端模块 - 示例数据（P20 新增，⑨ 面板）
 * 内置 6 张权威真实示例表（UCI / 国家统计局 / Zachary 社交网络，与鸢尾花同源），
 * 提供「写入工作表」与「一键演示」两个入口：
 *   - 写入工作表：把所选示例表（含标题行）写入一个新工作表；
 *   - 一键演示：读取示例表数据 → 自动选推荐图表类型 + 字段映射 → 渲染。
 * 依赖：app-core.js（excelData / selectChartType / buildFieldMappings / renderChart /
 *        setStatus / $ / fetchJSON / chartTypes）先于本模块加载。
 */
"use strict";

let sampleList = [];       // /api/samples 列表（含 recommended）
let sampleCurrent = null;  // 当前选中示例表的完整内容（columns/rows/recommended）

async function loadSamples() {
  try {
    const items = await fetchJSON("/api/samples");
    sampleList = items || [];
    const sel = $("sample-select");
    sel.innerHTML = sampleList
      .map(it => `<option value="${it.key}">${it.key}（${it.rows} 行）</option>`)
      .join("");
    if (sampleList.length) {
      await onSampleSelect();
    } else {
      $("sample-info").textContent = "未找到内置示例数据（data/samples 缺失？）";
    }
  } catch (e) {
    $("sample-info").textContent = "加载示例数据失败：" + e.message;
  }
}

async function onSampleSelect() {
  const key = $("sample-select").value;
  try {
    const res = await fetchJSON("/api/samples/" + key);
    sampleCurrent = res;
    // 填充推荐图表下拉（按推荐图表类型排序）
    const chartSel = $("sample-chart");
    const recKeys = Object.keys(res.recommended || {});
    if (recKeys.length) {
      chartSel.innerHTML = recKeys
        .map(ct => {
          const meta = chartTypes.find(c => c.type === ct);
          const name = meta ? meta.name : ct;
          return `<option value="${ct}">${name}</option>`;
        })
        .join("");
      chartSel.style.display = "";
    } else {
      chartSel.innerHTML = "";
      chartSel.style.display = "none";
    }
    $("sample-info").textContent =
      `来源：${res.source || "内置示例"}　列：${res.columns.length}　行：${res.rows.length}　` +
      (res.columns.length ? `列名：${res.columns.join(" / ")}` : "");
    return true;
  } catch (e) {
    $("sample-info").textContent = "加载示例表失败：" + e.message;
    return false;
  }
}

// 「写入工作表」：示例表（含标题行）写入新工作表
async function writeSampleToSheet() {
  if (!sampleCurrent || !sampleCurrent.columns) {
    setStatus("请先选择示例数据", "error"); return;
  }
  setStatus("正在写入示例数据到新工作表…");
  try {
    await Excel.run(async (ctx) => {
      const matrix = [sampleCurrent.columns].concat(sampleCurrent.rows);
      const sheet = ctx.workbook.worksheets.add("Viz示例_" + sampleCurrent.key.replace(/[^\w\u4e00-\u9fa5]/g, "_"));
      const range = sheet.getRangeByIndexes(0, 0, matrix.length, sampleCurrent.columns.length);
      range.values = matrix;
      range.load("address");
      await ctx.sync();
      setStatus(`已写入 ${sampleCurrent.key}：${sampleCurrent.rows.length} 行 × ${sampleCurrent.columns.length} 列 → ${sheet.name}（${range.address}）`, "ok");
    });
  } catch (e) {
    setStatus("写入示例数据失败：" + e.message, "error");
  }
}

// 按推荐映射设置字段下拉值
function applyRecommendedMapping(rec) {
  if (!rec) return;
  document.querySelectorAll("#field-mappings select").forEach(sel => {
    const p = sel.dataset.param;
    if (p === "agg" || !(p in rec)) return;
    const v = rec[p];
    if (sel.multiple) {
      const want = Array.isArray(v) ? v.map(x => String(x)) : [String(v)];
      Array.from(sel.options).forEach(o => { o.selected = want.includes(o.value); });
    } else {
      const target = String(Array.isArray(v) ? v[0] : v);
      sel.value = target;
    }
  });
}

// 「一键演示」：读取示例表 → 选推荐图表 + 应用映射 → 渲染
async function demoSample() {
  // 手动演示不自动插入 Excel：复位残留的 Ribbon 自动插入标记（若此前 Ribbon 图表
  // 命令在无数据时 readData 失败，autoInsertPending 会残留 true，导致本次演示渲染
  // 完成后误触发 insertImageToSheet(Excel.run) 而拖垮宿主/WebView2）。
  autoInsertPending = false;
  if (!sampleCurrent || !sampleCurrent.columns || !sampleCurrent.columns.length) {
    setStatus("请先选择示例数据", "error"); return;
  }
  const chartSel = $("sample-chart");
  const recType = chartSel.value || Object.keys(sampleCurrent.recommended || {})[0];
  if (!recType) {
    setStatus("该示例表无推荐图表，请手动在 ① 选择图表类型", "error"); return;
  }
  excelData = { columns: sampleCurrent.columns, rows: sampleCurrent.rows };
  // 触发图表类型选中（含字段映射重建）
  const chip = document.querySelector(`.chip[data-type="${recType}"]`);
  if (chip) {
    selectChartType(chip);
  } else {
    setStatus("未找到图表类型控件：" + recType, "error"); return;
  }
  // 应用推荐字段映射
  const rec = (sampleCurrent.recommended || {})[recType];
  if (rec) applyRecommendedMapping(rec);
  setStatus(`已载入示例数据 ${sampleCurrent.key}（${sampleCurrent.rows.length} 行），正在演示「${recType}」…`, "ok");
  await renderChart();
  if (window.feLog) window.feLog("demoSample renderChart done, __lastChart.png=" + (window.__lastChart && window.__lastChart.png_base64 ? window.__lastChart.png_base64.length : 0));
  // 渲染完成后滚动到③图表预览面板：演示按钮在底部⑨示例数据面板，若停留在原处
  // 用户看不到顶部③的渲染结果（曾反馈"点击一键演示后没有反应/无图像"）。
  const view = $("panel-view");
  if (view && view.scrollIntoView) {
    try { view.scrollIntoView({ behavior: "smooth", block: "start" }); } catch (e) {}
  }
}

// 事件绑定
$("sample-select").addEventListener("change", onSampleSelect);
$("btn-sample-write").addEventListener("click", writeSampleToSheet);
$("btn-sample-demo").addEventListener("click", demoSample);

// 初始化：不在本模块自触发，改由 app-core.js 的 onReady 在 chartTypes 就绪后统一调用 loadSamples()，
// 避免与 app-core 竞态（onSampleSelect 依赖 chartTypes 填充推荐图表下拉）且防止重复加载。
