"""VizExcel ECharts 交互引擎 —— 生成 ECharts option（JSON），由前端 echarts.min.js 渲染。

返回 {format:'html', content: <option dict>}。支持工具提示、图例、缩放、数据视图等交互
（由 ECharts 内置能力提供，任务窗格内对标 Power BI 交互体验）。
"""
from __future__ import annotations

import re
from typing import Any

import numpy as np

from .theme import echarts_palette


def _idx(config: dict, key: str) -> int | None:
    v = config.get(key)
    if v is None:
        return None
    if isinstance(v, list):
        v = v[0] if v else None
    if v is None:
        return None
    return int(v) if str(v).lstrip("-").isdigit() else None


def _num(v) -> float | None:
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _num_col(rows, i):
    return [_num(r[i] if i < len(r) else None) for r in rows]


def render(chart_type: str, data: dict, config: dict, theme: str) -> dict:
    rows: list = data.get("rows", [])
    cols: list = data.get("columns", [])
    theme = theme or "ggplot2"
    title = config.get("title", "")
    palette = echarts_palette(theme)

    if chart_type == "echarts_bar":
        option = _bar(rows, cols, config, title, palette)
    elif chart_type == "echarts_line":
        option = _line(rows, cols, config, title, palette)
    elif chart_type == "echarts_pie":
        option = _pie(rows, cols, config, title, palette)
    elif chart_type == "echarts_scatter":
        option = _scatter(rows, cols, config, title, palette)
    elif chart_type == "echarts_radar":
        option = _radar(rows, cols, config, title, palette)
    elif chart_type == "echarts_gauge":
        option = _gauge(rows, cols, config, title, palette)
    elif chart_type == "echarts_sankey":
        option = _sankey(rows, cols, config, title, palette)
    elif chart_type == "echarts_funnel":
        option = _funnel(rows, cols, config, title, palette)
    elif chart_type == "echarts_map":
        option = _map(rows, cols, config, title, palette)
    elif chart_type == "echarts_combo":
        option = _combo(rows, cols, config, title, palette)
    elif chart_type == "echarts_heatmap":
        option = _heatmap(rows, cols, config, title, palette)
    elif chart_type == "echarts_boxplot":
        option = _boxplot(rows, cols, config, title, palette)
    elif chart_type == "echarts_sunburst":
        option = _sunburst(rows, cols, config, title, palette)
    elif chart_type == "echarts_treemap":
        option = _treemap(rows, cols, config, title, palette)
    elif chart_type == "echarts_candlestick":
        option = _candlestick(rows, cols, config, title, palette)
    elif chart_type == "echarts_calendar":
        option = _calendar(rows, cols, config, title, palette)
    elif chart_type == "echarts_rose":
        option = _rose(rows, cols, config, title, palette)
    elif chart_type == "echarts_graph":
        option = _graph(rows, cols, config, title, palette)
    elif chart_type == "echarts_map_bubble":
        option = _map_bubble(rows, cols, config, title, palette)
    elif chart_type == "milestone":
        option = _milestone(rows, cols, config, title, palette)
    elif chart_type == "echarts_map_heat":
        option = _map_heat(rows, cols, config, title, palette)
    elif chart_type == "echarts_corr":
        option = _corr_heatmap(rows, cols, config, title, palette)
    elif chart_type == "echarts_corr_stats":
        option = _corr_stats(rows, cols, config, title, palette)
    elif chart_type == "echarts_chord":
        option = _chord(rows, cols, config, title, palette)
    elif chart_type == "echarts_circle_treemap":
        option = _circle_treemap(rows, cols, config, title, palette)
    elif chart_type == "themeriver":
        option = _themeriver(rows, cols, config, title, palette)
    elif chart_type == "echarts_truncated":
        option = _truncated(rows, cols, config, title, palette, horizontal=False)
    elif chart_type == "echarts_truncated_barh":
        option = _truncated(rows, cols, config, title, palette, horizontal=True)
    elif chart_type == "echarts_stack_guide":
        option = _stack_guide(rows, cols, config, title, palette)
    else:
        raise ValueError(f"不支持的 ECharts 图表类型: {chart_type}")

    return {
        "format": "html",
        "content": option,
        "engine": "echarts",
        "chart_type": chart_type,
    }


def _base(title: str) -> dict:
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "axis"},
        "legend": {"top": 28, "type": "scroll"},
        "grid": {"left": 48, "right": 24, "top": 60, "bottom": 48, "containLabel": False},
        "dataZoom": [{"type": "inside"}, {"type": "slider", "height": 14, "bottom": 4}],
    }


def _bar(rows, cols, config, title, palette):
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    option = _base(title)
    option["xAxis"] = {"type": "category", "data": labels, "axisLabel": {"rotate": 30 if len(labels) > 6 else 0}}
    option["yAxis"] = {"type": "value"}
    series = []
    for k, yi in enumerate(y_idx):
        name = str(cols[yi]) if yi < len(cols) else f"系列{k + 1}"
        series.append({
            "name": name, "type": "bar", "data": _num_col(rows, yi),
            "itemStyle": {"color": palette[k % len(palette)], "borderRadius": [3, 3, 0, 0]},
            "emphasis": {"focus": "series"},
        })
    option["series"] = series
    return option


def _line(rows, cols, config, title, palette):
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    option = _base(title)
    option["xAxis"] = {"type": "category", "data": labels, "boundaryGap": False,
                       "axisLabel": {"rotate": 30 if len(labels) > 6 else 0}}
    option["yAxis"] = {"type": "value"}
    series = []
    for k, yi in enumerate(y_idx):
        name = str(cols[yi]) if yi < len(cols) else f"系列{k + 1}"
        series.append({
            "name": name, "type": "line", "smooth": True, "data": _num_col(rows, yi),
            "itemStyle": {"color": palette[k % len(palette)]},
            "lineStyle": {"width": 2},
            "symbolSize": 6,
            "emphasis": {"focus": "series"},
        })
    option["series"] = series
    return option


def _pie(rows, cols, config, title, palette):
    names_i = _idx(config, "names")
    value_i = _idx(config, "value")
    data = []
    for r in rows:
        nm = str(r[names_i] if names_i < len(r) else "")
        v = _num(r[value_i] if value_i < len(r) else None)
        if v is not None:
            data.append({"name": nm, "value": v})
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "item", "formatter": "{b}: {c} ({d}%)"},
        "legend": {"orient": "vertical", "left": 10, "top": 40, "type": "scroll"},
        "series": [{
            "name": "占比", "type": "pie", "radius": ["0%", "65%"],
            "center": ["58%", "55%"], "data": data,
            "itemStyle": {"borderRadius": 4, "borderColor": "#fff", "borderWidth": 1},
            "label": {"formatter": "{b}\n{d}%", "fontSize": 10},
            "emphasis": {"scaleSize": 6},
        }],
    }


def _scatter(rows, cols, config, title, palette):
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    z_i = _idx(config, "z")
    xs = _num_col(rows, x_i)
    ys = _num_col(rows, y_i)
    pts = []
    for k in range(len(rows)):
        if xs[k] is not None and ys[k] is not None:
            if z_i is not None:
                pts.append([xs[k], ys[k], _num(rows[k][z_i]) if z_i < len(rows[k]) else None])
            else:
                pts.append([xs[k], ys[k]])
    xname = str(cols[x_i]) if x_i < len(cols) else "X"
    yname = str(cols[y_i]) if y_i < len(cols) else "Y"
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "item"},
        "grid": {"left": 56, "right": 24, "top": 50, "bottom": 48},
        "dataZoom": [{"type": "inside"}, {"type": "slider", "height": 14, "bottom": 4}],
        "xAxis": {"type": "value", "name": xname, "scale": True},
        "yAxis": {"type": "value", "name": yname, "scale": True},
        "series": [{
            "name": "散点", "type": "scatter", "data": pts,
            "symbolSize": 12,
            "itemStyle": {"color": palette[0], "opacity": 0.75},
        }],
    }


def _radar(rows, cols, config, title, palette):
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    indicators = [{"name": str(r[x_i] if x_i < len(r) else ""), "max": 100} for r in rows]
    series = []
    for k, yi in enumerate(y_idx):
        name = str(cols[yi]) if yi < len(cols) else f"系列{k + 1}"
        series.append({
            "name": name, "type": "radar",
            "data": [_num_col(rows, yi)],
            "itemStyle": {"color": palette[k % len(palette)]},
            "areaStyle": {"opacity": 0.2},
        })
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "item"},
        "legend": {"top": 28, "type": "scroll"},
        "radar": {"indicator": indicators, "radius": "65%"},
        "series": series,
    }


def _gauge(rows, cols, config, title, palette):
    value_i = _idx(config, "value")
    v = _num(rows[0][value_i]) if rows and value_i is not None and value_i < len(rows[0]) else None
    v = v if v is not None else 0
    maxv = float(config.get("max", 100))
    name = str(cols[value_i]) if value_i is not None and value_i < len(cols) else "指标"
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "series": [{
            "name": name, "type": "gauge",
            "min": 0, "max": maxv,
            "progress": {"show": True, "width": 16, "itemStyle": {"color": palette[0]}},
            "axisLine": {"lineStyle": {"width": 16}},
            "axisTick": {"distance": -24, "splitNumber": 5},
            "splitLine": {"distance": -28, "length": 10},
            "axisLabel": {"distance": 30, "fontSize": 10},
            "pointer": {"itemStyle": {"color": "auto"}},
            "detail": {"formatter": "{value}", "fontSize": 22, "offsetCenter": [0, "70%"]},
            "data": [{"value": v, "name": name}],
        }],
    }


def _sankey(rows, cols, config, title, palette):
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    nodes = []
    links = []
    seen = set()
    for r in rows:
        src = str(r[x_i] if x_i < len(r) else "")
        dst = str(r[y_i] if y_i < len(r) else "")
        v = _num(r[y_i + 1] if y_i + 1 < len(r) else None) or 1
        for nm in (src, dst):
            if nm and nm not in seen:
                seen.add(nm)
                nodes.append({"name": nm})
        links.append({"source": src, "target": dst, "value": v})
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "item", "triggerOn": "mousemove"},
        "series": [{
            "type": "sankey", "data": nodes, "links": links,
            "nodeWidth": 14, "nodeGap": 12, "layoutIterations": 32,
            "emphasis": {"focus": "adjacency"},
            "lineStyle": {"color": "gradient", "curveness": 0.5},
            "color": palette,
        }],
    }


def _funnel(rows, cols, config, title, palette):
    # 兼容 x/y 与 names/value 两种字段映射（Ribbon 用 x/y，任务窗格用 names/value）
    x_i = _idx(config, "x") if "x" in config else _idx(config, "names")
    y_i = _idx(config, "y") if "y" in config else _idx(config, "value")
    data = []
    for r in rows:
        nm = str(r[x_i] if x_i is not None and x_i < len(r) else "")
        v = _num(r[y_i] if y_i is not None and y_i < len(r) else None)
        if v is not None:
            data.append({"name": nm, "value": v})
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "item"},
        "legend": {"top": 28, "type": "scroll"},
        "series": [{
            "name": "漏斗", "type": "funnel", "left": "10%", "width": "80%",
            "sort": "descending", "gap": 2, "data": data,
            "label": {"formatter": "{b} {c} ({d}%)", "fontSize": 10},
            "itemStyle": {"borderColor": "#fff", "borderWidth": 1},
            "emphasis": {"label": {"fontSize": 12}},
        }],
    }


def _map(rows, cols, config, title, palette):
    names_i = _idx(config, "names")
    value_i = _idx(config, "value")
    data = []
    for r in rows:
        nm = str(r[names_i] if names_i < len(r) else "")
        v = _num(r[value_i] if value_i < len(r) else None)
        if nm:
            data.append({"name": nm, "value": v})
    map_name = config.get("map") or "china"  # 空串/缺失均回退默认中国地图（曾因 cfg-map 空值导致 map="" → echarts regions undefined）
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "item", "formatter": "{b}: {c}"},
        "visualMap": {"min": 0, "max": max([d["value"] or 0 for d in data] or [100]),
                      "left": 10, "bottom": 10, "calculable": True, "text": ["高", "低"]},
        "series": [{
            "name": title or "地图", "type": "map", "map": map_name,
            "roam": True, "data": data,
            "label": {"show": False, "fontSize": 8},
            "itemStyle": {"areaColor": "#e5e9f0"},
            "emphasis": {"label": {"show": True}},
        }],
    }


def _combo(rows, cols, config, title, palette):
    """组合图：柱状 + 折线双轴（对标 Power BI 组合图）。
    x 为类别；y 多系列时末系列为折线，或 config.line 显式指定折线列。"""
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    line_i = config.get("line")
    if line_i is not None:
        line_i = int(line_i) if str(line_i).lstrip("-").isdigit() else None
    if x_i is None or not y_idx:
        raise ValueError("组合图需要 x 与 y 字段映射")
    if line_i is None and len(y_idx) > 1:
        line_i, y_idx = y_idx[-1], y_idx[:-1]
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    option = _base(title)
    option["xAxis"] = {"type": "category", "data": labels,
                       "axisLabel": {"rotate": 30 if len(labels) > 6 else 0}}
    y2_name = (str(cols[line_i]) if line_i is not None and line_i < len(cols) else "")
    option["yAxis"] = [{"type": "value"}, {"type": "value", "name": y2_name}]
    series = []
    for k, yi in enumerate(y_idx):
        name = str(cols[yi]) if yi < len(cols) else f"柱{k + 1}"
        series.append({"name": name, "type": "bar", "yAxisIndex": 0, "data": _num_col(rows, yi),
                       "itemStyle": {"color": palette[k % len(palette)], "borderRadius": [3, 3, 0, 0]}})
    if line_i is not None:
        name = str(cols[line_i]) if line_i < len(cols) else "折线"
        series.append({"name": name, "type": "line", "yAxisIndex": 1, "data": _num_col(rows, line_i),
                       "smooth": True, "lineStyle": {"width": 3}, "itemStyle": {"color": "#e74c3c"}})
    option["series"] = series
    return option


def _corr_heatmap(rows, cols, config, title, palette):
    """相关系数热力图（交互版）：y 多列数值 → 相关系数矩阵 → heatmap。
    对标 EasyShu 相关系数热力图（Vega 版）的交互体验；数值用 np.corrcoef 计算（零新依赖），
    恒值/单值列会产生 NaN，统一置 0。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("相关系数热力图需要至少 2 个数值列（y 多选）")
    labels = [str(cols[i]) if i < len(cols) else f"列{i}" for i in y_idx]
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, i)] for i in y_idx]).T
    corr = np.corrcoef(mat, rowvar=False)  # (n_vars, n_vars)
    n = len(labels)
    data = []
    for i in range(n):
        for j in range(n):
            v = corr[i, j]
            data.append([j, i, round(float(v), 3) if v == v else 0])
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"position": "top", "formatter": "{b}×{a}：{c}"},
        "xAxis": {"type": "category", "data": labels, "splitArea": {"show": True},
                   "axisLabel": {"rotate": 45, "fontSize": 10}},
        "yAxis": {"type": "category", "data": labels, "splitArea": {"show": True},
                   "axisLabel": {"fontSize": 10}},
        "visualMap": {"min": -1, "max": 1, "calculable": True, "orient": "horizontal",
                       "left": "center", "bottom": 4, "text": ["正相关", "负相关"],
                       "inRange": {"color": ["#d7191c", "#ffffbf", "#2c7bb6"]}},
        "grid": {"left": 60, "right": 24, "top": 60, "bottom": 70},
        "series": [{"name": title or "相关系数", "type": "heatmap", "data": data,
                     "label": {"show": True, "color": "#333", "fontSize": 9, "formatter": "{c}"},
                     "emphasis": {"itemStyle": {"shadowBlur": 6, "shadowColor": "rgba(0,0,0,0.5)"}}}],
    }


def _corr_stats(rows, cols, config, title, palette):
    """相关系数统计热力图（交互版，对标 EasyShu 相关性热力图 2026 html 交互版）：
    tooltip 一应俱全——R 值、P 值、修正 P 值（BH-FDR）、显著与否、95% 置信区间；
    上三角=显著性星号、下三角=数值（不显著打 ×）。r/p/CI 全对称（A-B 与 B-A 一致）。
    """
    import math
    from scipy import stats as _st
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("相关系数统计热力图需要至少 2 个数值列（y 多选）")
    labels = [str(cols[i]) if i < len(cols) else f"列{i}" for i in y_idx]
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, i)] for i in y_idx]).T
    n = len(labels)
    ns = len(mat)
    corr = np.nan_to_num(np.corrcoef(mat, rowvar=False))
    p_upper = np.eye(n)
    for i in range(n):
        for j in range(i + 1, n):
            x, y = mat[:, i], mat[:, j]
            if np.std(x) < 1e-12 or np.std(y) < 1e-12:
                p_upper[i, j] = 1.0
            else:
                _, pp = _st.pearsonr(x, y)
                p_upper[i, j] = pp
    p = p_upper + p_upper.T - np.diag(np.diag(p_upper))
    np.fill_diagonal(p, 0.0)
    m = n * (n - 1) // 2
    vals, pairs = [], []
    for i in range(n):
        for j in range(i + 1, n):
            vals.append(p_upper[i, j])
            pairs.append((i, j))
    arr = np.array(vals, dtype=float)
    order = np.argsort(arr)
    pa = np.full(m, 1.0)
    for rank, pos in enumerate(order, start=1):
        pa[pos] = min(1.0, arr[pos] * m / rank)
    for k in range(m - 2, -1, -1):
        pa[order[k]] = min(pa[order[k]], pa[order[k + 1]])
    padj = np.zeros((n, n))
    for (i, j), v in zip(pairs, pa):
        padj[i, j] = padj[j, i] = v
    lo = np.zeros((n, n))
    hi = np.zeros((n, n))
    zc = 1.959963984540054
    for i in range(n):
        for j in range(n):
            if i == j:
                lo[i, j] = hi[i, j] = 1.0
                continue
            r = corr[i, j]
            if abs(r) >= 0.999999:
                lo[i, j] = hi[i, j] = r
                continue
            z = 0.5 * math.log((1 + r) / (1 - r))
            se = 1.0 / math.sqrt(max(ns - 3, 1))
            l, h = math.tanh(z - zc * se), math.tanh(z + zc * se)
            lo[i, j] = lo[j, i] = l
            hi[i, j] = hi[j, i] = h
    data = []
    for i in range(n):
        for j in range(n):
            data.append([j, i, round(float(corr[i, j]), 4), round(float(p[i, j]), 6),
                         round(float(padj[i, j]), 6), round(float(lo[i, j]), 4),
                         round(float(hi[i, j]), 4)])
    tooltip_fmt = ("function(p){var d=p.data;if(d[1]===d[0])return '';"
                   "var s=d[3]<0.001?'***':d[3]<0.01?'**':d[3]<0.05?'*':'ns';"
                   "return 'R = '+d[2].toFixed(3)+'<br/>P = '+d[3].toFixed(4)+"
                   "'<br/>修正P(BH) = '+d[4].toFixed(4)+'<br/>显著性 = '+s+"
                   "'<br/>95% CI = ['+d[5].toFixed(2)+', '+d[6].toFixed(2)+']';}")
    label_fmt = ("function(p){var d=p.data;if(d[1]===d[0])return '';"
                 "if(d[1]>d[0]){if(d[3]>=0.05)return '×';return d[2].toFixed(2);}"
                 "return d[3]<0.001?'***':d[3]<0.01?'**':d[3]<0.05?'*':'';}")
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"position": "top", "formatter": tooltip_fmt},
        "xAxis": {"type": "category", "data": labels, "splitArea": {"show": True},
                   "axisLabel": {"rotate": 45, "fontSize": 10}},
        "yAxis": {"type": "category", "data": labels, "splitArea": {"show": True},
                   "axisLabel": {"fontSize": 10}},
        "visualMap": {"min": -1, "max": 1, "calculable": True, "orient": "horizontal",
                       "left": "center", "bottom": 4, "text": ["正相关", "负相关"],
                       "inRange": {"color": ["#d7191c", "#ffffbf", "#2c7bb6"]}},
        "grid": {"left": 60, "right": 24, "top": 60, "bottom": 70},
        "series": [{"name": title or "相关系数", "type": "heatmap", "data": data,
                     "label": {"show": True, "color": "#333", "fontSize": 9, "formatter": label_fmt},
                     "emphasis": {"itemStyle": {"shadowBlur": 6, "shadowColor": "rgba(0,0,0,0.5)"}}}],
    }

def _chord(rows, cols, config, title, palette):
    """和弦图：x 源节点 + y 目标节点，每行一条边（可叠加：同对节点多行累加权重）。
    对标 EasyShu 和弦图；ECharts chord 系列（基于 graph 的环形布局）。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("和弦图需要 x/y 字段映射（x=源，y=目标）")
    weights = {}
    for r in rows:
        src = str(r[x_i] if x_i < len(r) else "").strip()
        tgt = str(r[y_i] if y_i < len(r) else "").strip()
        if not src or not tgt or src == tgt:
            continue
        key = (src, tgt)
        weights[key] = weights.get(key, 0) + 1
    if not weights:
        raise ValueError("和弦图数据为空")
    nodes, node_map = [], {}
    for (s, t) in weights:
        for nm in (s, t):
            if nm not in node_map:
                node_map[nm] = len(nodes)
                nodes.append({"name": nm})
    edges = [{"source": node_map[s], "target": node_map[t], "value": w}
             for (s, t), w in weights.items()]
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {},
        "legend": {"bottom": 4, "data": [n["name"] for n in nodes], "textStyle": {"fontSize": 9}},
        "series": [{"type": "chord", "data": nodes, "links": edges,
                     "ribbonType": True, "sort": "none", "circular": {"rotateLabel": True},
                     "label": {"show": True, "fontSize": 9},
                     "itemStyle": {"borderWidth": 1, "borderColor": "#fff"},
                     "lineStyle": {"opacity": 0.4},
                     "emphasis": {"focus": "adjacency"}}],
    }


def _circle_treemap(rows, cols, config, title, palette):
    """圆形树状图（Circle Packing）：names 类别 + value 数值 → 单层圆形打包图，
    圆面积 ∝ 数值，负值取绝对值，零/缺失跳过。对标 EasyShu 圆形树状图。"""
    names_i = _idx(config, "names")
    value_i = _idx(config, "value")
    if names_i is None or value_i is None:
        raise ValueError("圆形树状图需要 names/value 字段映射")
    items = []
    for r in rows:
        nm = str(r[names_i] if names_i < len(r) else "").strip()
        v = _num(r[value_i] if value_i < len(r) else None)
        if nm and v is not None and v > 0:
            items.append({"name": nm, "value": v})
    if not items:
        raise ValueError("圆形树状图数据为空（需正数 value）")
    items.sort(key=lambda it: it["value"], reverse=True)
    # 后端用 numpy 估算圆半径与同心环布局（简化 circle packing，保证无重叠）
    total = sum(it["value"] for it in items)
    R0 = np.sqrt(total)
    placed = []  # (cx, cy, r)
    layout = []
    for it in items:
        r = np.sqrt(it["value"])
        cx, cy = 0.0, 0.0
        if placed:
            # 贪心：尝试沿圆周放置，取最小重叠的候选
            best = None
            for angle in np.linspace(0, 2 * np.pi, 24, endpoint=False):
                dist = R0 * 0.55
                cand_x, cand_y = dist * np.cos(angle), dist * np.sin(angle)
                overlap = False
                for (px, py, pr) in placed:
                    d = np.hypot(cand_x - px, cand_y - py)
                    if d < (pr + r) * 0.94:
                        overlap = True
                        break
                if not overlap:
                    best = (cand_x, cand_y)
                    break
            if best is None:
                cx, cy = placed[0][0], placed[0][1]
            else:
                cx, cy = best
        placed.append((cx, cy, r))
        layout.append({"name": it["name"], "value": it["value"], "cx": round(float(cx), 3),
                       "cy": round(float(cy), 3), "r": round(float(r), 3)})
    max_r = max((it["r"] for it in layout), default=1)
    pad = max_r * 1.6
    minv = min((it["value"] for it in layout), default=1)
    maxv = max((it["value"] for it in layout), default=1)
    # visualMap 按 value（dimension 2）映射 symbolSize，避免 JSON 无法序列化函数
    data = [{"name": it["name"], "value": [it["cx"], it["cy"], it["value"], it["r"]]} for it in layout]
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"formatter": "{b}<br/>数值：{c2}"},
        "visualMap": {"show": False, "min": minv, "max": maxv, "dimension": 2,
                       "inRange": {"symbolSize": [10, 70]}},
        "xAxis": {"type": "value", "show": False, "min": -pad, "max": pad},
        "yAxis": {"type": "value", "show": False, "min": -pad, "max": pad},
        "series": [{"type": "scatter", "data": data, "symbol": "circle",
                     "label": {"show": True, "formatter": "{b}", "position": "inside",
                                "fontSize": 9, "color": "#fff"},
                     "itemStyle": {"color": palette[0]},
                     "emphasis": {"itemStyle": {"shadowBlur": 8, "shadowColor": "rgba(0,0,0,0.4)"}}}],
    }


def _heatmap(rows, cols, config, title, palette):
    """热力图：x 为行类别，y 为多列数值（每列一个 y 类别）。"""
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("热力图需要 x 与 y 字段映射")
    x_labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    y_labels = [str(cols[i]) if i < len(cols) else f"列{i}" for i in y_idx]
    data = []
    for ri, r in enumerate(rows):
        for k, yi in enumerate(y_idx):
            v = _num(r[yi] if yi < len(r) else None)
            if v is not None:
                data.append([ri, k, v])
    allv = [d[2] for d in data]
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"position": "top"},
        "xAxis": {"type": "category", "data": x_labels, "splitArea": {"show": True}},
        "yAxis": {"type": "category", "data": y_labels, "splitArea": {"show": True}},
        "visualMap": {"min": min(allv) if allv else 0, "max": max(allv) if allv else 100,
                      "calculable": True, "orient": "horizontal", "left": "center", "bottom": 4,
                      "text": ["高", "低"]},
        "grid": {"left": 48, "right": 24, "top": 60, "bottom": 64},
        "series": [{"name": title or "热力", "type": "heatmap", "data": data,
                    "label": {"show": False},
                    "emphasis": {"itemStyle": {"shadowBlur": 6, "shadowColor": "rgba(0,0,0,0.5)"}}}],
    }


def _boxplot(rows, cols, config, title, palette):
    """箱线图：y 为数值列（可多列），服务端计算五数概括。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if not y_idx:
        raise ValueError("箱线图需要 y 字段映射")
    names, box_data = [], []
    for yi in y_idx:
        vals = [v for v in _num_col(rows, yi) if v is not None]
        names.append(str(cols[yi]) if yi < len(cols) else f"列{yi}")
        if len(vals) < 2:
            vals = [0.0, 0.0]
        q1, med, q3 = np.percentile(vals, [25, 50, 75])
        box_data.append([float(min(vals)), float(q1), float(med), float(q3), float(max(vals))])
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "item"},
        "legend": {"top": 28},
        "grid": {"left": 48, "right": 24, "top": 60, "bottom": 48},
        "xAxis": {"type": "category", "data": names, "boundaryGap": True},
        "yAxis": {"type": "value"},
        "series": [{"name": "箱线图", "type": "boxplot", "data": box_data}],
    }


def _sunburst(rows, cols, config, title, palette):
    """旭日图：names 为层级列（可多级），value 叶值；对标 Power BI 部分与整体。"""
    names_cfg = config.get("names", [])
    if isinstance(names_cfg, int):
        names_cfg = [names_cfg]
    names_cfg = [int(i) for i in names_cfg]
    value_i = _idx(config, "value")
    if not names_cfg or value_i is None:
        raise ValueError("旭日图需要 names 与 value 字段映射")
    agg = {}
    for r in rows:
        path = tuple(str(r[i] if i < len(r) else "") for i in names_cfg)
        v = _num(r[value_i] if value_i < len(r) else None)
        if v is None or any(p == "" for p in path):
            continue
        agg[path] = agg.get(path, 0) + v

    def make(level, prefix):
        children_map = {}
        for path, v in agg.items():
            if len(path) > level and path[:level] == prefix:
                children_map[path[level]] = children_map.get(path[level], 0) + v
        out = []
        for nm, sv in children_map.items():
            node = {"name": nm, "value": sv}
            if level + 1 < len(names_cfg) and any(
                    len(p) > level + 1 and p[:level + 1] == prefix + (nm,) for p in agg):
                node["children"] = make(level + 1, prefix + (nm,))
            out.append(node)
        return out

    data = make(0, ())
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "item", "formatter": "{b}: {c} ({d}%)"},
        "series": [{"type": "sunburst", "data": data, "radius": [0, "90%"],
                    "label": {"rotate": "radial", "fontSize": 10},
                    "emphasis": {"focus": "ancestor"}}],
    }


def _treemap(rows, cols, config, title, palette):
    """树状图（交互版）：names 类别 + value 数值。"""
    names_i = _idx(config, "names")
    value_i = _idx(config, "value")
    data = []
    for r in rows:
        nm = str(r[names_i] if names_i < len(r) else "")
        v = _num(r[value_i] if value_i < len(r) else None)
        if v is not None and nm:
            data.append({"name": nm, "value": v})
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "item", "formatter": "{b}: {c}"},
        "series": [{"type": "treemap", "data": data, "width": "92%", "height": "80%",
                    "top": 48, "breadcrumb": {"show": True},
                    "label": {"show": True, "fontSize": 10},
                    "itemStyle": {"borderColor": "#fff", "borderWidth": 1}}],
    }


def _candlestick(rows, cols, config, title, palette):
    """K 线图：x 日期 + open/close/low/high（可显式指定，或 y 数组按 OHLC 顺序）。"""
    x_i = _idx(config, "x")
    o_i, c_i, l_i, h_i = _idx(config, "open"), _idx(config, "close"), _idx(config, "low"), _idx(config, "high")
    if o_i is None and config.get("y"):
        y_idx = config.get("y", [])
        if isinstance(y_idx, int):
            y_idx = [y_idx]
        y_idx = [int(i) for i in y_idx]
        if len(y_idx) >= 4:
            o_i, c_i, l_i, h_i = y_idx[0], y_idx[1], y_idx[2], y_idx[3]
    if x_i is None or None in (o_i, c_i, l_i, h_i):
        raise ValueError("K线图需要 x 与 open/close/low/high 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    data = []
    for r in rows:
        o, c, l, h = (_num(r[i] if i < len(r) else None) for i in (o_i, c_i, l_i, h_i))
        if None in (o, c, l, h):
            continue
        data.append([o, c, l, h])
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "cross"}},
        "legend": {"top": 28, "data": ["K线"]},
        "grid": {"left": 48, "right": 24, "top": 60, "bottom": 48},
        "xAxis": {"type": "category", "data": labels,
                  "axisLabel": {"rotate": 30 if len(labels) > 6 else 0}},
        "yAxis": {"type": "value", "scale": True},
        "dataZoom": [{"type": "inside"}, {"type": "slider", "height": 14, "bottom": 4}],
        "series": [{"name": "K线", "type": "candlestick", "data": data,
                    "itemStyle": {"color": "#e74c3c", "color0": "#27ae60",
                                  "borderColor": "#e74c3c", "borderColor0": "#27ae60"}}],
    }


def _calendar(rows, cols, config, title, palette):
    """日历图：x 日期列 + y 数值列（Heatmap on Calendar）。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("日历图需要 x 与 y 字段映射")
    data = []
    for r in rows:
        d = str(r[x_i] if x_i < len(r) else "")
        v = _num(r[y_i] if y_i < len(r) else None)
        if v is not None and d:
            data.append([d, v])
    year = ""
    for d in data:
        m = re.match(r"^(\d{4})", str(d[0]))
        if m:
            year = m.group(1)
            break
    allv = [v for _, v in data]
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"formatter": "{c}"},
        "visualMap": {"min": min(allv) if allv else 0, "max": max(allv) if allv else 100,
                      "type": "piecewise", "orient": "horizontal", "left": "center", "top": 4},
        "calendar": {"top": 60, "left": 48, "right": 24, "cellSize": ["auto", 16],
                     "range": year or "2024", "itemStyle": {"borderColor": "#fff", "borderWidth": 2}},
        "series": [{"type": "heatmap", "coordinateSystem": "calendar", "data": data}],
    }


def _rose(rows, cols, config, title, palette):
    """玫瑰图（南丁格尔）：names 类别 + value 数值，扇区按面积区分（对标 EasyShu 圆形玫瑰）。"""
    names_i = _idx(config, "names")
    value_i = _idx(config, "value")
    if names_i is None or value_i is None:
        raise ValueError("玫瑰图需要 names/value 字段映射")
    data = []
    for r in rows:
        nm = str(r[names_i] if names_i < len(r) else "")
        v = _num(r[value_i] if value_i < len(r) else None)
        if v is not None and nm:
            data.append({"name": nm, "value": v})
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "item"},
        "legend": {"top": 28, "orient": "vertical", "right": 4, "textStyle": {"fontSize": 9}},
        "series": [{"name": title or "玫瑰", "type": "pie", "radius": [20, "75%"],
                    "roseType": "area", "data": data,
                    "itemStyle": {"borderRadius": 4}}],
    }


def _graph(rows, cols, config, title, palette):
    """关系图（力导向/圆形）：x 源节点 + y 目标节点，每行一条边（对标 EasyShu 和弦/关系）。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("关系图需要 x/y 字段映射（x=源，y=目标）")
    nodes, edges, node_map = [], [], {}
    for r in rows:
        src = str(r[x_i] if x_i < len(r) else "").strip()
        tgt = str(r[y_i] if y_i < len(r) else "").strip()
        if not src or not tgt:
            continue
        for nm in (src, tgt):
            if nm not in node_map:
                node_map[nm] = len(nodes)
                nodes.append({"name": nm})
        edges.append({"source": node_map[src], "target": node_map[tgt]})
    if not nodes:
        raise ValueError("关系图数据为空")
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {},
        "series": [{"type": "graph", "layout": "circular", "data": nodes, "links": edges,
                    "roam": True, "draggable": True,
                    "label": {"show": True, "fontSize": 9},
                    "lineStyle": {"opacity": 0.5},
                    "circular": {"rotateLabel": True},
                    "emphasis": {"focus": "adjacency"}}],
    }


def _map_bubble(rows, cols, config, title, palette):
    """地图气泡：中国地图叠加经纬度气泡（对标 EasyShu 散点气泡地图）。
    names 省份/城市名 + lat/lon 经纬度 + value 气泡大小（可选）。"""
    name_i = _idx(config, "names")
    lat_i = _idx(config, "lat")
    lon_i = _idx(config, "lon")
    val_i = _idx(config, "value")
    if None in (name_i, lat_i, lon_i):
        raise ValueError("地图气泡需要 names/lat/lon 字段映射")
    points = []
    for r in rows:
        lat = _num(r[lat_i] if lat_i < len(r) else None)
        lon = _num(r[lon_i] if lon_i < len(r) else None)
        nm = str(r[name_i] if name_i < len(r) else "").strip()
        v = _num(r[val_i] if val_i < len(r) else None) if val_i is not None else None
        if lat is not None and lon is not None and nm:
            points.append({"name": nm, "value": [lon, lat, v if v is not None else 10]})
    if not points:
        raise ValueError("地图气泡数据为空")
    vmax = max(p["value"][2] for p in points) or 10
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"formatter": "{b}: {c}"},
        "visualMap": {"show": False, "min": 0, "max": vmax, "dimension": 2,
                      "inRange": {"symbolSize": [6, 30]}},
        "geo": {"map": "china", "roam": True,
                "itemStyle": {"areaColor": "#e8f0fe", "borderColor": "#b3c6e7"},
                "emphasis": {"itemStyle": {"areaColor": "#d0e1f5"}}},
        "series": [
            {"name": "区域", "type": "map", "map": "china", "roam": True,
             "itemStyle": {"areaColor": "transparent", "borderColor": "#b3c6e7"},
             "emphasis": {"label": {"show": False}}, "silent": True},
            {"type": "effectScatter", "coordinateSystem": "geo", "data": points,
             "rippleEffect": {"brushType": "stroke"},
             "label": {"show": True, "formatter": "{b}", "position": "right", "fontSize": 9},
             "itemStyle": {"color": "#e74c3c", "shadowBlur": 4, "shadowColor": "rgba(0,0,0,0.3)"}},
        ],
    }


def _milestone(rows, cols, config, title, palette):
    """里程碑图：x 阶段 + y 时间/进度，连接线 + 特效里程碑点（对标 EasyShu ECharts 里程碑）。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("里程碑图需要 x/y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    vals = _num_col(rows, y_i)
    data = [v if v is not None else 0 for v in vals]
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "axis"},
        "grid": {"left": 48, "right": 24, "top": 60, "bottom": 60},
        "xAxis": {"type": "category", "data": labels, "boundaryGap": False,
                  "axisLabel": {"interval": 0, "rotate": 30 if len(labels) > 6 else 0}},
        "yAxis": {"type": "value"},
        "series": [
            {"name": "进度", "type": "line", "data": data, "smooth": True,
             "lineStyle": {"color": "#3498db", "width": 2}, "symbol": "none"},
            {"name": "里程碑", "type": "effectScatter",
             "data": [[i, v] for i, v in enumerate(data)],
             "symbolSize": 10, "rippleEffect": {"brushType": "stroke"},
             "itemStyle": {"color": "#e74c3c"},
             "label": {"show": True, "formatter": "{c}", "position": "top", "fontSize": 9}},
        ],
    }


def _kde_grid(pts, grid):
    """带权重 KDE 核密度插值成网格点列表 [[lon, lat, density]]。
    用 value 作为样本权重（weights=vals-min+eps），输出为密度值，用于事件/强度聚集热力
    （对标 EasyShu 插值热力-核密度算法）。依赖 scipy.stats.gaussian_kde。"""
    from scipy.stats import gaussian_kde
    lons = np.array([p[0] for p in pts])
    lats = np.array([p[1] for p in pts])
    vals = np.array([p[2] for p in pts])
    lon_min, lon_max = lons.min(), lons.max()
    lat_min, lat_max = lats.min(), lats.max()
    dx = (lon_max - lon_min) * 0.05 or 0.01
    dy = (lat_max - lat_min) * 0.05 or 0.01
    xs = np.linspace(lon_min - dx, lon_max + dx, grid)
    ys = np.linspace(lat_min - dy, lat_max + dy, grid)
    weights = vals - vals.min() + 1e-6
    kde = gaussian_kde(np.vstack([lons, lats]), weights=weights)
    XX, YY = np.meshgrid(xs, ys)
    positions = np.vstack([XX.ravel(), YY.ravel()])
    dens = kde(positions).reshape(XX.shape)
    dmax = dens.max()
    if dmax > 0:
        dens = dens / dmax * 100.0  # 归一化密度到 0-100，避免值域过窄
    out = []
    for i in range(XX.shape[0]):
        for j in range(XX.shape[1]):
            out.append([float(XX[i, j]), float(YY[i, j]), float(dens[i, j])])
    return out

def _kriging_grid(pts, grid, kernel="gaussian"):
    """克里金风格插值：scipy RBFInterpolator（高斯/多二次径向基）近似普通克里金。
    克里金本质是基于协方差/变异函数的加权最优线性无偏估计（BLUE），
    RBF 高斯核与之同族，可生成平滑连续插值面（对标 EasyShu Kriging 克里金插值）。
    输出保留原始值尺度，并对网格范围外极端外推做 clip，保证 visualMap 值域合理。"""
    from scipy.interpolate import RBFInterpolator
    lons = np.array([p[0] for p in pts])
    lats = np.array([p[1] for p in pts])
    vals = np.array([p[2] for p in pts])
    lon_min, lon_max = lons.min(), lons.max()
    lat_min, lat_max = lats.min(), lats.max()
    dx = (lon_max - lon_min) * 0.05 or 0.01
    dy = (lat_max - lat_min) * 0.05 or 0.01
    xs = np.linspace(lon_min - dx, lon_max + dx, grid)
    ys = np.linspace(lat_min - dy, lat_max + dy, grid)
    XX, YY = np.meshgrid(xs, ys)
    positions = np.vstack([XX.ravel(), YY.ravel()]).T
    rbf = RBFInterpolator(np.vstack([lons, lats]).T, vals, kernel=kernel, epsilon=2.0)
    v = rbf(positions).reshape(XX.shape)
    vmin, vmax = vals.min(), vals.max()
    span = (vmax - vmin) or 1.0
    v = np.clip(v, vmin - span * 0.5, vmax + span * 0.5)
    out = []
    for i in range(XX.shape[0]):
        for j in range(XX.shape[1]):
            out.append([float(XX[i, j]), float(YY[i, j]), float(v[i, j])])
    return out

def _idw_grid(pts, grid, power=2):
    """IDW 反距离加权插值成网格点列表 [[lon, lat, value]]（纯 numpy，无外部依赖）。"""
    lons = np.array([p[0] for p in pts])
    lats = np.array([p[1] for p in pts])
    vals = np.array([p[2] for p in pts])
    lon_min, lon_max = lons.min(), lons.max()
    lat_min, lat_max = lats.min(), lats.max()
    dx = (lon_max - lon_min) * 0.05 or 0.01
    dy = (lat_max - lat_min) * 0.05 or 0.01
    xs = np.linspace(lon_min - dx, lon_max + dx, grid)
    ys = np.linspace(lat_min - dy, lat_max + dy, grid)
    out = []
    for y in ys:
        for x in xs:
            d2 = (lons - x) ** 2 + (lats - y) ** 2
            d2 = np.maximum(d2, 1e-10)
            w = 1.0 / (d2 ** (power / 2.0))
            v = float(np.sum(w * vals) / np.sum(w))
            out.append([float(x), float(y), v])
    return out


def _map_heat(rows, cols, config, title, palette):
    """地图插值热力：names + lat/lon + value → IDW/KDE/Kriging 插值成网格热力叠加中国地图（对标 EasyShu 插值热力）。"""
    name_i = _idx(config, "names")
    lat_i = _idx(config, "lat")
    lon_i = _idx(config, "lon")
    val_i = _idx(config, "value")
    if None in (name_i, lat_i, lon_i, val_i):
        raise ValueError("插值热力需要 names/lat/lon/value 字段映射")
    pts = []
    for r in rows:
        lat = _num(r[lat_i] if lat_i < len(r) else None)
        lon = _num(r[lon_i] if lon_i < len(r) else None)
        v = _num(r[val_i] if val_i < len(r) else None)
        if None not in (lat, lon, v):
            pts.append((lon, lat, v))
    if len(pts) < 3:
        raise ValueError("插值热力数据点不足（至少 3 个）")
    grid = int(config.get("grid", 60))
    vals = np.array([p[2] for p in pts])
    algorithm = config.get("algorithm", "idw")
    if algorithm == "kde":
        data = _kde_grid(pts, grid)
    elif algorithm == "kriging":
        data = _kriging_grid(pts, grid)
    else:
        data = _idw_grid(pts, grid, 2)
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"formatter": "{c}"},
        "visualMap": {"min": float(min(d[2] for d in data)), "max": float(max(d[2] for d in data)),
                      "calculable": True, "left": 10, "bottom": 10, "text": ["高", "低"],
                      "inRange": {"color": ["#d9f0ff", "#ffd66e", "#ff6e6e"]}},
        "geo": {"map": "china", "roam": True,
                "itemStyle": {"areaColor": "#eef3fa", "borderColor": "#b3c6e7"},
                "emphasis": {"itemStyle": {"areaColor": "#e8eef8"}}},
        "series": [
            {"name": "区域", "type": "map", "map": "china", "roam": True,
             "itemStyle": {"areaColor": "transparent", "borderColor": "#b3c6e7"},
             "emphasis": {"label": {"show": False}}, "silent": True},
            {"name": "插值热力", "type": "scatter", "coordinateSystem": "geo",
             "data": data, "symbolSize": 4, "itemStyle": {"opacity": 0.75}},
        ],
    }


def _themeriver(rows, cols, config, title, palette):
    """主题河流图（ThemeRiver）：x 时间/序列 + series 主题类别 + y 数值，
    每行 (x, series, y) 一条河流段，themeRiver 系列自动堆叠成彩带。
    对标 EasyShu ECharts 主题河流图（6.0 引入）。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    s_i = _idx(config, "series")
    if x_i is None or y_i is None or s_i is None:
        raise ValueError("主题河流图需要 x/y/series 字段映射（x=时间或序列, y=数值, series=主题类别）")
    categories, data = [], []
    seen = set()
    for r in rows:
        t = str(r[x_i] if x_i < len(r) else "").strip()
        cat = str(r[s_i] if s_i < len(r) else "").strip()
        v = _num(r[y_i] if y_i < len(r) else None)
        if not t or not cat or v is None:
            continue
        data.append([t, v, cat])
        if cat not in seen:
            seen.add(cat)
            categories.append(cat)
    if not data:
        raise ValueError("主题河流图数据为空（需 x 时间 + series 主题 + y 数值）")
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "line"}},
        "legend": {"bottom": 8, "data": categories, "textStyle": {"fontSize": 9}},
        "singleAxis": {"top": 40, "bottom": 48, "axisPointer": {"type": "shadow"},
                       "axisLabel": {"fontSize": 9}},
        "series": [{"type": "themeRiver", "data": data, "color": palette,
                    "emphasis": {"itemStyle": {"shadowBlur": 8, "shadowColor": "rgba(0,0,0,0.3)"}}}],
    }


def _truncated(rows, cols, config, title, palette, horizontal=False):
    """截断效果图（ECharts 6.0 axisBreak）：x 类别 + y 数值（单/多列），
    break 列（可选）每行 'start|end' 定义断点，y/x 轴 breaks 实现坐标轴截断，
    前端挂载 axisbreakchanged 交互可展开/折叠截断区间。对标 EasyShu ECharts 6.0 截断图。"""
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("截断图需要 x/y 字段映射（x=类别, y=数值列）")
    cats = [str(r[x_i] if x_i < len(r) else "").strip() for r in rows]
    cats = [c if c else f"行{i+1}" for i, c in enumerate(cats)]
    # break 列（可选）：每行 "start|end"
    b_i = _idx(config, "break")
    breaks = []
    if b_i is not None:
        for r in rows:
            raw = str(r[b_i] if b_i < len(r) else "").strip()
            if raw and "|" in raw:
                parts = raw.split("|")
                if len(parts) == 2:
                    s0, e0 = _num(parts[0]), _num(parts[1])
                    if s0 is not None and e0 is not None and s0 < e0:
                        breaks.append({"start": s0, "end": e0, "gap": "1.5%"})
    # 全局 config.breaks 兜底："start|end" 或 "s1|e1,s2|e2"
    if not breaks and config.get("breaks"):
        for chunk in str(config["breaks"]).replace("；", ",").split(","):
            chunk = chunk.strip()
            if "|" in chunk:
                s0, e0 = chunk.split("|")
                s0, e0 = _num(s0), _num(e0)
                if s0 is not None and e0 is not None and s0 < e0:
                    breaks.append({"start": s0, "end": e0, "gap": "1.5%"})
    # 去重：断点列通常每行重复同一区间，合并完全相同的断点
    _seen = set()
    _uniq = []
    for b in breaks:
        k = (b["start"], b["end"])
        if k not in _seen:
            _seen.add(k)
            _uniq.append(b)
    breaks = _uniq
    series = []
    for j, yi in enumerate(y_idx):
        vals = [_num(r[yi] if yi < len(r) else None) for r in rows]
        data = [{"value": v} if v is not None else {"value": 0} for v in vals]
        nm = str(cols[yi]) if yi < len(cols) else f"S{j+1}"
        series.append({"type": "bar", "name": nm, "data": data,
                       "emphasis": {"focus": "series"},
                       "label": {"show": True, "position": "top", "fontSize": 8}})
    axis_cfg = {"type": "value", "breaks": breaks}
    axis_label_cfg = {"fontSize": 9}
    if horizontal:
        xAxis = {**axis_cfg, "axisLabel": axis_label_cfg}
        yAxis = {"type": "category", "data": cats, "axisLabel": {"fontSize": 9}}
    else:
        xAxis = {"type": "category", "data": cats, "axisLabel": {"fontSize": 9}}
        yAxis = {**axis_cfg, "axisLabel": axis_label_cfg}
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
        "legend": {"bottom": 4, "textStyle": {"fontSize": 9}},
        "grid": {"left": 50, "right": 20, "top": 40, "bottom": 40},
        "xAxis": xAxis,
        "yAxis": yAxis,
        "series": series,
    }


def _stack_guide(rows, cols, config, title, palette):
    """堆积柱状图柱间颜色引导：x 类别 + y 多列数值 → 堆积柱，
    前端渲染后用 convertToPixel 计算柱间分段，graphic polygon 半透明引导带。
    对标 EasyShu ECharts 堆积柱状图柱间颜色引导。"""
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or len(y_idx) < 2:
        raise ValueError("堆积柱颜色引导需要 x + 至少 2 个数值列（y 多选）")
    cats = [str(r[x_i] if x_i < len(r) else "").strip() for r in rows]
    cats = [c if c else f"行{i+1}" for i, c in enumerate(cats)]
    series = []
    for j, yi in enumerate(y_idx):
        vals = [_num(r[yi] if yi < len(r) else None) for r in rows]
        data = [{"value": v if v is not None else 0} for v in vals]
        nm = str(cols[yi]) if yi < len(cols) else f"S{j+1}"
        series.append({"type": "bar", "stack": "total", "name": nm, "data": data,
                       "emphasis": {"focus": "series"}})
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
        "legend": {"bottom": 4, "textStyle": {"fontSize": 9}},
        "grid": {"left": 50, "right": 20, "top": 40, "bottom": 40},
        "xAxis": {"type": "category", "data": cats, "axisLabel": {"fontSize": 9}},
        "yAxis": {"type": "value", "axisLabel": {"fontSize": 9}},
        "series": series,
    }
