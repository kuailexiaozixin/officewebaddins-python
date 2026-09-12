"""VizExcel matplotlib 静态引擎 —— 生成 SVG 图表（可回写 Excel / 任务窗格展示）。

对齐 EasyShu PY 模板最佳实践：
  - matplotlib.use('Agg') 防止 GUI 后端卡死
  - 微软雅黑字体 + unicode_minus + svg.fonttype='none'（SVG 文本可复制、可替换）
  - 数据用列索引引用，不依赖标题行
"""
from __future__ import annotations

import base64
import io
import math
import os
import re
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .theme import BG_STYLES, get_palette

# ---------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------

def _num(v) -> float | None:
    """尽力转数字，失败返回 None。"""
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _col(rows: list, idx: int) -> list:
    """按列索引取列数据（未解析）。"""
    return [r[idx] if idx < len(r) else None for r in rows]


def _num_col(rows: list, idx: int) -> list[float | None]:
    return [_num(r[idx] if idx < len(r) else None) for r in rows]


def _resolve_bg(bg_style: str) -> dict:
    """解析背景风格：支持预设名或自定义 hex 色（#RRGGBB，取色器）。
    自定义色自动按亮度选文字/网格色（暗底亮字、亮底暗字）。"""
    if isinstance(bg_style, str) and bg_style.startswith("#") and len(bg_style) == 7:
        face = bg_style
        try:
            r, g, b = (int(face[i:i + 2], 16) for i in (1, 3, 5))
        except ValueError:
            return BG_STYLES["white"]
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        if lum < 128:
            return {"facecolor": face, "grid": "#555555", "text": "#EEEEEE"}
        return {"facecolor": face, "grid": "#CCCCCC", "text": "#333333"}
    return BG_STYLES.get(bg_style, BG_STYLES["white"])


def _setup(theme: str, bg_style: str) -> dict:
    """设置全局 rcParams，返回背景风格。"""
    bg = _resolve_bg(bg_style)
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["svg.fonttype"] = "none"
    plt.rcParams["axes.edgecolor"] = bg["grid"]
    plt.rcParams["axes.labelcolor"] = bg["text"]
    plt.rcParams["xtick.color"] = bg["text"]
    plt.rcParams["ytick.color"] = bg["text"]
    plt.rcParams["text.color"] = bg["text"]
    plt.rcParams["axes.titlecolor"] = bg["text"]
    return bg


def _style_ax(ax, bg: dict, grid: bool = True):
    ax.set_facecolor(bg["facecolor"])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid:
        ax.grid(axis="y", color=bg["grid"], linestyle="--", linewidth=0.6, alpha=0.7)
        ax.set_axisbelow(True)


def _fig_to_payload(fig, png_dpi: int | None = None) -> dict:
    """同一 figure 输出 SVG + PNG base64（SVG 任务窗格展示 / PNG 回写 Excel）。"""
    svg_buf = io.StringIO()
    fig.savefig(svg_buf, format="svg")
    svg = svg_buf.getvalue()
    svg_buf.close()
    png_buf = io.BytesIO()
    fig.savefig(png_buf, format="png", dpi=png_dpi or 144)
    png = png_buf.getvalue()
    png_buf.close()
    plt.close(fig)
    return {
        "svg": svg,
        "svg_base64": "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii"),
        "png_base64": base64.b64encode(png).decode("ascii"),
    }


# ---------------------------------------------------------------
# 渲染入口
# ---------------------------------------------------------------

def render(chart_type: str, data: dict, config: dict, theme: str) -> dict:
    """返回 {format:'svg', content: <svg>, base64: <data uri>}"""
    rows: list = data.get("rows", [])
    cols: list = data.get("columns", [])
    theme = theme or "ggplot2"
    bg_style = config.get("bg_style", "white")
    title = config.get("title", "")
    width = float(config.get("width", 600))
    height = float(config.get("height", 400))
    dpi = int(config.get("dpi", 100))
    show_values = bool(config.get("show_values", True))

    if chart_type == "bar":
        p = _bar(rows, cols, config, theme, bg_style, title, width, height, dpi, show_values, horizontal=False)
    elif chart_type == "barh":
        p = _bar(rows, cols, config, theme, bg_style, title, width, height, dpi, show_values, horizontal=True)
    elif chart_type == "line":
        p = _line(rows, cols, config, theme, bg_style, title, width, height, dpi, show_values)
    elif chart_type == "area":
        p = _area(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "waterfall":
        p = _waterfall(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "pie":
        p = _pie(rows, cols, config, theme, bg_style, title, width, height, dpi, donut=False)
    elif chart_type == "donut":
        p = _pie(rows, cols, config, theme, bg_style, title, width, height, dpi, donut=True)
    elif chart_type == "treemap":
        p = _treemap(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "funnel":
        p = _funnel(rows, cols, config, theme, bg_style, title, width, height, dpi, show_values)
    elif chart_type == "scatter":
        p = _scatter(rows, cols, config, theme, bg_style, title, width, height, dpi, bubble=False)
    elif chart_type == "bubble":
        p = _scatter(rows, cols, config, theme, bg_style, title, width, height, dpi, bubble=True)
    elif chart_type == "box":
        p = _box(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "hist":
        p = _hist(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "heatmap":
        p = _heatmap(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "corr":
        p = _corr(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "corr_signif":
        p = _corr_signif(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "corr_ci":
        p = _corr_ci(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "mantel_test":
        p = _mantel(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "small_multiples":
        p = _small_multiples(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "combo":
        p = _combo(rows, cols, config, theme, bg_style, title, width, height, dpi, show_values)
    elif chart_type == "radar":
        p = _radar(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "waffle":
        p = _waffle(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "violin":
        p = _violin(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "density2d":
        p = _density2d(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "pareto":
        p = _pareto(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "errorbar":
        p = _errorbar(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "kpi_card":
        p = _kpi_card(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "gantt":
        p = _gantt(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "bullet":
        p = _bullet(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "bcg":
        p = _bcg(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "beeswarm":
        p = _beeswarm(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "wordcloud":
        p = _wordcloud(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "bar3d":
        p = _bar3d(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "scatter3d":
        p = _scatter3d(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "diverging":
        p = _diverging(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "percent_stack":
        p = _percent_stack(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "percent_stack_area":
        p = _percent_stack_area(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "venn":
        p = _venn(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "butterfly":
        p = _butterfly(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "stack_bar":
        p = _stack_bar(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "stack_area":
        p = _stack_area(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "density":
        p = _density(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "surface":
        p = _surface(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "gauge_mpl":
        p = _gauge_mpl(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "kpi_cards":
        p = _kpi_cards(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "pyramid":
        p = _pyramid(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "slope":
        p = _slope(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "stream":
        p = _stream(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "mosaic":
        p = _mosaic(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "pca":
        p = _pca(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "kmeans":
        p = _kmeans(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "dendrogram":
        p = _dendrogram(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "elbow":
        p = _elbow(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "silhouette":
        p = _silhouette(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "gmm":
        p = _gmm(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "pam":
        p = _pam(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "fcm":
        p = _fcm(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "gap_stat":
        p = _gap_stat(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "splom":
        p = _splom(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "pca_biplot":
        p = _pca_biplot(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "tsne":
        p = _tsne(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "bic_aic":
        p = _bic_aic(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "dbscan":
        p = _dbscan(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "mean_shift":
        p = _mean_shift(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "qq_plot":
        p = _qq_plot(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "pp_plot":
        p = _pp_plot(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "ecdf":
        p = _ecdf(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "prob_dist":
        p = _prob_dist(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "run_chart":
        p = _run_chart(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "xmr_chart":
        p = _xmr_chart(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "xbar_r_chart":
        p = _xbar_r_chart(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "capability":
        p = _capability(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "ridgeline":
        p = _ridgeline(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "lollipop":
        p = _lollipop(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "parallel_coords":
        p = _parallel_coords(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "dumbbell":
        p = _dumbbell(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "lorenz":
        p = _lorenz(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "marginal_scatter":
        p = _marginal_scatter(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "hexbin":
        p = _hexbin(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "contour_density":
        p = _contour_density(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "roc_curve":
        p = _roc_curve(rows, cols, config, theme, bg_style, title, width, height, dpi)
    elif chart_type == "forest_plot":
        p = _forest_plot(rows, cols, config, theme, bg_style, title, width, height, dpi)
    else:
        raise ValueError(f"不支持的 mpl 图表类型: {chart_type}")

    return {
        "format": "svg",
        "content": p["svg"],
        "base64": p["svg_base64"],
        "png_base64": p["png_base64"],
        "engine": "mpl",
        "chart_type": chart_type,
    }


def _idx(config: dict, key: str) -> int | None:
    v = config.get(key)
    if v is None:
        return None
    if isinstance(v, list):
        v = v[0] if v else None
    if v is None:
        return None
    return int(v) if str(v).lstrip("-").isdigit() else None


# ---------------------------------------------------------------
# 各图表实现
# ---------------------------------------------------------------

def _bar(rows, cols, config, theme, bg_style, title, width, height, dpi, show_values, horizontal):
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("柱形图需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)

    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg)
    n = len(rows)
    n_series = len(y_idx)
    if n_series == 1:
        vals = _num_col(rows, y_idx[0])
        if horizontal:
            ax.barh(labels, vals, color=palette[0])
        else:
            ax.bar(labels, vals, color=palette[0])
        if show_values:
            for i, v in enumerate(vals):
                if v is None:
                    continue
                ax.text(v + abs(v) * 0.01, i if horizontal else v, f"{v:g}",
                        ha="left" if horizontal else "center",
                        va="center" if horizontal else "bottom", fontsize=8)
    else:
        series_names = [str(cols[i]) if i < len(cols) else f"系列{i}" for i in y_idx]
        x_pos = np.arange(n)
        bar_w = 0.8 / n_series
        for s, (yi, name, color) in enumerate(zip(y_idx, series_names, palette)):
            vals = _num_col(rows, yi)
            if horizontal:
                ax.barh(x_pos + s * bar_w, vals, bar_w, label=name, color=color)
            else:
                ax.bar(x_pos + s * bar_w, vals, bar_w, label=name, color=color)
        ax.set_yticks(x_pos + (n_series - 1) * bar_w / 2)
        ax.set_xticks(x_pos + (n_series - 1) * bar_w / 2)
        ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
        ax.legend(fontsize=8, frameon=False)
    if not horizontal:
        ax.set_xticks(range(n))
        ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _line(rows, cols, config, theme, bg_style, title, width, height, dpi, show_values):
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("折线图需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    series_names = [str(cols[i]) if i < len(cols) else f"系列{i}" for i in y_idx]
    for yi, name, color in zip(y_idx, series_names, palette):
        vals = _num_col(rows, yi)
        ax.plot(range(len(rows)), vals, marker="o", markersize=4, linewidth=2, label=name, color=color)
        if show_values:
            for i, v in enumerate(vals):
                if v is not None:
                    ax.text(i, v, f"{v:g}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    ax.set_xlim(-0.5, max(len(rows) - 0.5, 0.5))
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    horizon = int(config.get("predict") or 0)
    if y_idx:
        _apply_analysis(ax, list(range(len(rows))), _num_col(rows, y_idx[0]), config)
        if horizon > 0:
            _apply_forecast(ax, list(range(len(rows))), _num_col(rows, y_idx[0]), horizon, config)
        _apply_anomaly(ax, list(range(len(rows))), _num_col(rows, y_idx[0]), config)
    if horizon > 0:
        ax.set_xlim(-0.5, len(rows) + horizon - 0.5)
    ax.legend(fontsize=8, frameon=False)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _area(rows, cols, config, theme, bg_style, title, width, height, dpi):
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    x = np.arange(len(rows))
    series_names = [str(cols[i]) if i < len(cols) else f"系列{i}" for i in y_idx]
    for yi, name, color in zip(y_idx, series_names, palette):
        vals = _num_col(rows, yi)
        ax.fill_between(x, vals, alpha=0.35, color=color)
        ax.plot(x, vals, marker="o", markersize=3, linewidth=1.8, color=color, label=name)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.legend(fontsize=8, frameon=False)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _waterfall(rows, cols, config, theme, bg_style, title, width, height, dpi):
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("瀑布图需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    vals = [v if v is not None else 0 for v in _num_col(rows, y_i)]
    palette = get_palette(theme, 2)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg)
    running = 0.0
    x = np.arange(len(rows))
    for i, (label, v) in enumerate(zip(labels, vals)):
        color = palette[1] if v >= 0 else palette[0]
        if i == len(rows) - 1:
            color = "#666666"
        ax.bar(i, v, bottom=running, color=color, width=0.6, edgecolor="white")
        running += v
    ax.axhline(0, color="#999999", linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _pie(rows, cols, config, theme, bg_style, title, width, height, dpi, donut):
    names_i = _idx(config, "names")
    value_i = _idx(config, "value")
    if names_i is None or value_i is None:
        raise ValueError("饼图需要 names 与 value 字段映射")
    labels = [str(r[names_i] if names_i < len(r) else "") for r in rows]
    vals = _num_col(rows, value_i)
    palette = get_palette(theme, len(rows))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    wedges, texts, autotexts = ax.pie(
        vals, labels=labels, colors=palette, autopct="%1.1f%%",
        startangle=90, counterclock=False, textprops={"fontsize": 8},
    )
    if donut:
        centre_circle = plt.Circle((0, 0), 0.6, fc="white", linewidth=1, edgecolor=bg["grid"])
        ax.add_artist(centre_circle)
        total = sum(v for v in vals if v is not None)
        if total:
            ax.text(0, 0, f"总计\n{total:g}", ha="center", va="center", fontsize=10, color=bg["text"])
    for at in autotexts:
        at.set_fontsize(7)
        at.set_color("white")
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _treemap(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """树状图：slice-and-dice 递归切分（简洁实现，不引入 squarify）。"""
    names_i = _idx(config, "names")
    value_i = _idx(config, "value")
    if names_i is None or value_i is None:
        raise ValueError("树状图需要 names 与 value 字段映射")
    items = []
    for r in rows:
        nm = str(r[names_i] if names_i < len(r) else "")
        v = _num(r[value_i] if value_i < len(r) else None)
        if v is not None and v > 0:
            items.append((nm, v))
    items.sort(key=lambda t: -t[1])
    total = sum(v for _, v in items)
    palette = get_palette(theme, len(items))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    ax.set_axis_off()

    rects = []  # (x, y, w, h, label, value)
    def slice_rec(x, y, w, h, idxs, horizontal):
        if not idxs:
            return
        if len(idxs) == 1:
            rects.append((x, y, w, h, items[idxs[0]][0], items[idxs[0]][1]))
            return
        sub_total = sum(items[i][1] for i in idxs)
        if horizontal:
            cum = x
            for i, idx in enumerate(idxs):
                frac = items[idx][1] / sub_total
                ww = w * frac
                if i == len(idxs) - 1:
                    ww = w - (cum - x)
                rects.append((cum, y, ww, h, items[idx][0], items[idx][1]))
                slice_rec(cum, y, ww, h, [idx], False)  # 内部再细切（同构）
                cum += ww
        else:
            cum = y
            for i, idx in enumerate(idxs):
                frac = items[idx][1] / sub_total
                hh = h * frac
                if i == len(idxs) - 1:
                    hh = h - (cum - y)
                rects.append((x, cum, w, hh, items[idx][0], items[idx][1]))
                slice_rec(x, cum, w, hh, [idx], True)
                cum += hh

    # 用面积归一：递归时按子集比例分配即可
    slice_rec(0, 0, 1, 1, list(range(len(items))), True)

    from matplotlib.patches import Rectangle
    for (x, y, w, h, label, v) in rects:
        color = palette[rects.index((x, y, w, h, label, v))] if False else palette[min(int(math.log(v / total * len(items) + 1)), len(palette) - 1)]
        ax.add_patch(Rectangle((x, 1 - y - h), w, h, facecolor=color, edgecolor="white", linewidth=0.8))
        if w > 0.12 and h > 0.12:
            ax.text(x + w / 2, 1 - y - h / 2, label, ha="center", va="center",
                    fontsize=8, color="white", weight="bold")
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _funnel(rows, cols, config, theme, bg_style, title, width, height, dpi, show_values):
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("漏斗图需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    vals = _num_col(rows, y_i)
    palette = get_palette(theme, len(rows))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    ax.set_axis_off()
    n = len(rows)
    max_v = max((v for v in vals if v is not None), default=1)
    for i, (label, v) in enumerate(zip(labels, vals)):
        if v is None:
            continue
        frac = v / max_v
        y0 = i / n
        y1 = (i + 1) / n
        xw = frac
        tri = [[0.5 - xw / 2, y0], [0.5 + xw / 2, y0], [0.5 + xw / 2, y1], [0.5 - xw / 2, y1]]
        poly = plt.Polygon(tri, closed=True, facecolor=palette[i % len(palette)], edgecolor="white")
        ax.add_patch(poly)
        ax.text(0.5, (y0 + y1) / 2, f"{label}  {v:g}", ha="center", va="center",
                fontsize=9, color="white")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _scatter(rows, cols, config, theme, bg_style, title, width, height, dpi, bubble):
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    z_i = _idx(config, "z")
    if x_i is None or y_i is None:
        raise ValueError("散点图需要 x 与 y 字段映射")
    xs = _num_col(rows, x_i)
    ys = _num_col(rows, y_i)
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    if bubble and z_i is not None:
        zs = _num_col(rows, z_i)
        sizes = [(z * 60 if z is not None else 20) for z in zs]
        ax.scatter(xs, ys, s=sizes, color=palette[0], alpha=0.7, edgecolor="white")
    else:
        ax.scatter(xs, ys, s=40, color=palette[0], alpha=0.8, edgecolor="white")
    if _apply_analysis(ax, xs, ys, config):
        ax.legend(fontsize=8, frameon=False)
    _apply_anomaly(ax, xs, ys, config)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _box(rows, cols, config, theme, bg_style, title, width, height, dpi):
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if not y_idx:
        raise ValueError("箱线图需要 y 字段映射")
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg)
    names = [str(cols[i]) if i < len(cols) else f"列{i}" for i in y_idx]
    data = [[v for v in _num_col(rows, i) if v is not None] for i in y_idx]
    bp = ax.boxplot(data, tick_labels=names, patch_artist=True, widths=0.5)
    for patch, color in zip(bp["boxes"], palette):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    for element in ("whiskers", "caps", "medians"):
        for el in bp[element]:
            el.set_color("#333333")
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8, rotation=30)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _hist(rows, cols, config, theme, bg_style, title, width, height, dpi):
    y_i = _idx(config, "y")
    if y_i is None:
        raise ValueError("直方图需要 y 字段映射")
    vals = [v for v in _num_col(rows, y_i) if v is not None]
    bins = int(config.get("bins", 20))
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg)
    ax.hist(vals, bins=bins, color=palette[0], alpha=0.8, edgecolor="white")
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _heatmap(rows, cols, config, theme, bg_style, title, width, height, dpi):
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("热力图需要 x 与 y 字段映射")
    row_labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    col_labels = [str(cols[i]) if i < len(cols) else f"列{i}" for i in y_idx]
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, i)] for i in y_idx]).T
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    im = ax.imshow(mat, cmap="YlGnBu", aspect="auto")
    ax.set_xticks(range(len(col_labels)))
    ax.set_xticklabels(col_labels, rotation=30, ha="right", fontsize=8)
    ax.set_yticks(range(len(row_labels)))
    ax.set_yticklabels(row_labels, fontsize=8)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            ax.text(j, i, f"{mat[i, j]:g}", ha="center", va="center", fontsize=7, color="#333333")
    fig.colorbar(im, ax=ax, shrink=0.8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _corr(rows, cols, config, theme, bg_style, title, width, height, dpi):
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("相关系数矩阵至少需要 2 个数值列")
    labels = [str(cols[i]) if i < len(cols) else f"列{i}" for i in y_idx]
    df = pd.DataFrame({labels[k]: [v for v in _num_col(rows, i)] for k, i in enumerate(y_idx)})
    corr = df.corr()
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=8)
    for i in range(len(labels)):
        for j in range(len(labels)):
            ax.text(j, i, f"{corr.values[i, j]:.2f}", ha="center", va="center", fontsize=7)
    fig.colorbar(im, ax=ax, shrink=0.8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _corr_stats_calc(rows, cols, y_idx):
    """相关性统计核心（P14）：返回 (labels, corr, p, padj, ci_low, ci_high) 全对称矩阵。

    保证 A-B 与 B-A 的 r/p 完全一致（只算上三角后镜像，规避 EasyShu 曾遇到的
    「P 值不对称」问题）；多重比较用 Benjamini-Hochberg FDR 修正（修正 P 值）；
    置信区间用 Fisher z 变换（95%）。恒值列 corr/p 置安全值。
    """
    from scipy import stats as _st
    labels = [str(cols[i]) if i < len(cols) else f"列{i}" for i in y_idx]
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, i)] for i in y_idx]).T
    n = len(labels)
    n_samples = len(mat)
    corr = np.nan_to_num(np.corrcoef(mat, rowvar=False))
    # 上三角 p 值（只用唯一比较，保证对称）
    p_upper = np.eye(n)
    for i in range(n):
        for j in range(i + 1, n):
            x = mat[:, i]
            y = mat[:, j]
            if np.std(x) < 1e-12 or np.std(y) < 1e-12:
                p_upper[i, j] = 1.0
            else:
                _r, pp = _st.pearsonr(x, y)
                p_upper[i, j] = pp
    p = p_upper + p_upper.T - np.diag(np.diag(p_upper))
    np.fill_diagonal(p, 0.0)
    # FDR (Benjamini-Hochberg) 修正：对 n(n-1)/2 个唯一比较
    m = n * (n - 1) // 2
    vals, pairs = [], []
    for i in range(n):
        for j in range(i + 1, n):
            vals.append(p_upper[i, j])
            pairs.append((i, j))
    arr = np.array(vals, dtype=float)
    order = np.argsort(arr)
    padj_arr = np.full(m, 1.0)
    for rank, pos in enumerate(order, start=1):
        padj_arr[pos] = min(1.0, arr[pos] * m / rank)
    for k in range(m - 2, -1, -1):
        padj_arr[order[k]] = min(padj_arr[order[k]], padj_arr[order[k + 1]])
    padj = np.zeros((n, n))
    for (i, j), v in zip(pairs, padj_arr):
        padj[i, j] = padj[j, i] = v
    # Fisher z 95% 置信区间（对称）
    lo = np.zeros((n, n))
    hi = np.zeros((n, n))
    zcrit = 1.959963984540054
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
            se = 1.0 / math.sqrt(max(n_samples - 3, 1))
            l, h = math.tanh(z - zcrit * se), math.tanh(z + zcrit * se)
            lo[i, j] = lo[j, i] = l
            hi[i, j] = hi[j, i] = h
    return labels, corr, p, padj, lo, hi

def _sig_star(p: float) -> str:
    """显著性三等级符号：*** p<0.001  ** p<0.01  * p<0.05。"""
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return ""

def _corr_signif(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """相关系数显著性热力图（对标 EasyShu 相关性热力图 2026）：
    上三角=色块+显著性三等级符号（* ** ***），下三角=数值+不显著打叉（×），
    信息不重复、图信息量饱满；统计核心保证 r/p 对称（见 _corr_stats_calc）。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("相关系数显著性热力图至少需要 2 个数值列（y 多选）")
    labels, corr, p, _padj, _lo, _hi = _corr_stats_calc(rows, cols, y_idx)
    n = len(labels)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    for i in range(n):
        for j in range(n):
            if i == j:
                ax.text(j, i, labels[i], ha="center", va="center", fontsize=6,
                        rotation=45, color=bg["text"])
            elif i < j:  # 上三角：显著性符号
                star = _sig_star(p[i, j])
                if star:
                    ax.text(j, i, star, ha="center", va="center", fontsize=11,
                            fontweight="bold", color="#1a1a1a")
            else:  # 下三角：数值；不显著打叉
                if p[i, j] >= 0.05:
                    ax.text(j, i, "×", ha="center", va="center", fontsize=13,
                            color="#d32f2f", fontweight="bold")
                else:
                    ax.text(j, i, f"{corr[i, j]:.2f}", ha="center", va="center",
                            fontsize=7, color="#1a1a1a")
    ax.set_xticks(range(n))
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.text(0.5, -0.06, "上三角：* p<0.05  ** p<0.01  *** p<0.001 ｜ 下三角：相关系数，×=不显著",
            transform=ax.transAxes, ha="center", fontsize=7, color=bg["text"])
    if title:
        ax.set_title(title, fontsize=12, pad=12)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _corr_ci(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """相关系数置信区间热力图（对标 EasyShu 相关性热力图 2026 置信区间版）：
    上三角=95%置信区间（Fisher z 变换），下三角=数值+不显著打叉（×）。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("相关系数置信区间热力图至少需要 2 个数值列（y 多选）")
    labels, corr, p, _padj, lo, hi = _corr_stats_calc(rows, cols, y_idx)
    n = len(labels)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    for i in range(n):
        for j in range(n):
            if i == j:
                ax.text(j, i, labels[i], ha="center", va="center", fontsize=6,
                        rotation=45, color=bg["text"])
            elif i < j:  # 上三角：置信区间
                if p[i, j] >= 0.05:
                    ax.text(j, i, "×", ha="center", va="center", fontsize=13,
                            color="#d32f2f", fontweight="bold")
                else:
                    ax.text(j, i, f"[{lo[i, j]:.2f}, {hi[i, j]:.2f}]", ha="center",
                            va="center", fontsize=6, color="#1a1a1a")
            else:  # 下三角：数值；不显著打叉
                if p[i, j] >= 0.05:
                    ax.text(j, i, "×", ha="center", va="center", fontsize=13,
                            color="#d32f2f", fontweight="bold")
                else:
                    ax.text(j, i, f"{corr[i, j]:.2f}", ha="center", va="center",
                            fontsize=7, color="#1a1a1a")
    ax.set_xticks(range(n))
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.text(0.5, -0.06, "上三角：95% 置信区间（Fisher z）｜ 下三角：相关系数，×=不显著",
            transform=ax.transAxes, ha="center", fontsize=7, color=bg["text"])
    if title:
        ax.set_title(title, fontsize=12, pad=12)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _mantel(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """Mantel 检验（对标 EasyShu 高阶双重相关性）：两组变量矩阵 X（y）与 Y（y2）
    之间的整体关联。样本两两欧氏距离 Dx/Dy，Mantel r=corr(Dx,Dy 上三角)，排列检验 p。
    图：左=Dx 热力、中=Dy 热力、右=Mantel 散点+拟合线，标题标注 r 与 p。"""
    from scipy.spatial.distance import pdist, squareform
    from scipy import stats as _st
    y1 = config.get("y", [])
    y2 = config.get("y2", [])
    if isinstance(y1, int):
        y1 = [y1]
    if isinstance(y2, int):
        y2 = [y2]
    y1 = [int(i) for i in y1]
    y2 = [int(i) for i in y2]
    if len(y1) < 2 or len(y2) < 2:
        raise ValueError("Mantel检验需要两组数值列（组1=y 多选，组2=y2 多选，各至少 2 列）")
    X = np.array([[v if v is not None else 0 for v in _num_col(rows, i)] for i in y1]).T
    Y = np.array([[v if v is not None else 0 for v in _num_col(rows, i)] for i in y2]).T
    if len(X) != len(Y):
        raise ValueError("Mantel检验两组矩阵行数必须一致（同一批样本）")
    if len(X) < 4:
        raise ValueError("Mantel检验至少需要 4 行样本")
    dx = pdist(X, metric="euclidean")
    dy = pdist(Y, metric="euclidean")
    msk = ~(np.isnan(dx) | np.isnan(dy))
    dx_, dy_ = np.asarray(dx)[msk], np.asarray(dy)[msk]
    if len(dx_) < 3:
        raise ValueError("Mantel检验有效距离对数不足（<3），请检查数据")
    r_obs, _ = _st.pearsonr(dx_, dy_)
    perms = int(config.get("permutations", 999))
    rng = np.random.default_rng(42)
    cnt = 0
    for _ in range(perms):
        idx = rng.permutation(len(dx_))
        r_perm, _ = _st.pearsonr(dx_[idx], dy_)
        if abs(r_perm) >= abs(r_obs):
            cnt += 1
    pval = (cnt + 1) / (perms + 1)
    lab1 = [str(cols[i]) if i < len(cols) else f"列{i}" for i in y1]
    lab2 = [str(cols[i]) if i < len(cols) else f"列{i}" for i in y2]
    bg = _setup(theme, bg_style)
    palette = get_palette(theme, 1)
    fig, axes = plt.subplots(1, 3, figsize=(width / dpi, height / dpi), dpi=dpi)
    # 左：组1 距离矩阵
    ax = axes[0]
    ax.set_facecolor(bg["facecolor"])
    ax.imshow(squareform(dx_), cmap="viridis", aspect="auto")
    ax.set_title("组1 距离矩阵", fontsize=9, color=bg["text"])
    ax.set_xticks([])
    ax.set_yticks([])
    # 中：组2 距离矩阵
    ax = axes[1]
    ax.set_facecolor(bg["facecolor"])
    ax.imshow(squareform(dy_), cmap="viridis", aspect="auto")
    ax.set_title("组2 距离矩阵", fontsize=9, color=bg["text"])
    ax.set_xticks([])
    ax.set_yticks([])
    # 右：Mantel 散点 + 拟合线
    ax = axes[2]
    ax.set_facecolor(bg["facecolor"])
    ax.scatter(dx_, dy_, s=8, alpha=0.5, color=palette[0])
    if len(dx_) >= 2:
        z = np.polyfit(dx_, dy_, 1)
        xs = np.linspace(float(np.min(dx_)), float(np.max(dx_)), 50)
        ax.plot(xs, np.polyval(z, xs), color="#d32f2f", lw=1.5)
    ax.set_title(f"Mantel r = {r_obs:.3f}\\np = {pval:.4f}", fontsize=9, color=bg["text"])
    ax.set_xlabel("组1 距离", fontsize=7, color=bg["text"])
    ax.set_ylabel("组2 距离", fontsize=7, color=bg["text"])
    ax.tick_params(labelsize=6)
    if title:
        fig.suptitle(f"{title}（组1: {'/'.join(lab1)}；组2: {'/'.join(lab2)}）",
                     fontsize=11, color=bg["text"])
    fig.tight_layout()
    return _fig_to_payload(fig)


def _small_multiples(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """多图神器（小型序列图/分面）：按 group 列分组，每个子图绘制迷你图表。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    g_i = _idx(config, "group")
    if x_i is None or y_i is None or g_i is None:
        raise ValueError("多图神器需要 x、y、group 字段映射")
    sub_type = config.get("subplot_type", "bar")  # bar / line / area
    groups = {}
    for r in rows:
        g = str(r[g_i] if g_i < len(r) else "")
        groups.setdefault(g, []).append(r)
    n = len(groups)
    cols_grid = max(1, int(config.get("cols_grid", 3)))
    nrows = max(1, math.ceil(n / cols_grid))
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, axes = plt.subplots(nrows, cols_grid, figsize=(width / dpi, height / dpi), dpi=dpi,
                             squeeze=False)
    flat = axes.flatten()
    for i, (gname, sub) in enumerate(groups.items()):
        ax = flat[i]
        _style_ax(ax, bg)
        labels = [str(r[x_i] if x_i < len(r) else "") for r in sub]
        vals = [v if v is not None else 0 for v in _num_col(sub, y_i)]
        xx = np.arange(len(sub))
        if sub_type == "line":
            ax.plot(xx, vals, color=palette[0], marker="o", markersize=3, linewidth=1.5)
        elif sub_type == "area":
            ax.fill_between(xx, vals, color=palette[0], alpha=0.4)
            ax.plot(xx, vals, color=palette[0], linewidth=1.2)
        else:
            ax.bar(xx, vals, color=palette[0], width=0.6)
        if len(sub) <= 12:
            ax.set_xticks(xx)
            ax.set_xticklabels(labels, fontsize=6, rotation=45, ha="right")
        ax.set_title(gname, fontsize=9, color=bg["text"])
        ax.tick_params(labelsize=6)
    for j in range(n, len(flat)):
        flat[j].set_visible(False)
    if title:
        fig.suptitle(title, fontsize=12, color=bg["text"])
    fig.tight_layout()
    return _fig_to_payload(fig)

def _combo(rows, cols, config, theme, bg_style, title, width, height, dpi, show_values):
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
    palette = get_palette(theme, max(len(y_idx), 1))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    n = len(rows)
    x_pos = np.arange(n)
    handles, handle_labels = [], []
    for s, yi in enumerate(y_idx):
        vals = _num_col(rows, yi)
        name = str(cols[yi]) if yi < len(cols) else f"系列{s}"
        bars = ax.bar(x_pos + s * 0.15, vals, 0.3, color=palette[s % len(palette)], label=name)
        handles.append(bars)
        handle_labels.append(name)
        if show_values:
            for i, v in enumerate(vals):
                if v is not None:
                    ax.text(x_pos[i] + s * 0.15, v, f"{v:g}", ha="center", va="bottom", fontsize=7)
    if line_i is not None:
        ax2 = ax.twinx()
        vals = _num_col(rows, line_i)
        name = str(cols[line_i]) if line_i < len(cols) else "折线"
        ln, = ax2.plot(x_pos, vals, marker="o", markersize=4, linewidth=2, color="#e74c3c", label=name)
        handles.append(ln)
        handle_labels.append(name)
        ax2.grid(False)
        ax2.tick_params(axis="y", labelsize=8)
        if show_values:
            for i, v in enumerate(vals):
                if v is not None:
                    ax2.text(x_pos[i], v, f"{v:g}", ha="center", va="bottom", fontsize=7, color="#e74c3c")
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    if handles:
        ax.legend(handles, handle_labels, fontsize=8, frameon=False, loc="upper left")
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _radar(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """雷达图：x 为指标名（类别），y 为数值（单或多系列）。"""
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("雷达图需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    n = len(labels)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
    angles += angles[:1]
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi, subplot_kw=dict(polar=True))
    ax.set_facecolor(bg["facecolor"])
    for s, (yi, color) in enumerate(zip(y_idx, palette)):
        vals = [v if v is not None else 0 for v in _num_col(rows, yi)]
        vals += vals[:1]
        name = str(cols[yi]) if yi < len(cols) else f"系列{s}"
        ax.plot(angles, vals, color=color, linewidth=2, label=name)
        ax.fill(angles, vals, color=color, alpha=0.15)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylim(0, None)
    if title:
        ax.set_title(title, fontsize=12, pad=20)
    if len(y_idx) > 1:
        ax.legend(fontsize=8, frameon=False, loc="upper right", bbox_to_anchor=(1.25, 1.0))
    ax.tick_params(labelsize=7)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _waffle(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """华夫饼图：names 类别 + value 数值 → 10×10 网格方块按占比填色。"""
    names_i = _idx(config, "names")
    val_i = _idx(config, "value")
    if names_i is None or val_i is None:
        raise ValueError("华夫饼图需要 names 与 value 字段映射")
    names = [str(r[names_i] if names_i < len(r) else "") for r in rows]
    vals = [v if v is not None else 0 for v in _num_col(rows, val_i)]
    total = sum(vals) or 1
    palette = get_palette(theme, len(vals))
    bg = _setup(theme, bg_style)
    grid_cols = 10  # 10×10 = 100 格，每格 1%
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    ax.set_aspect("equal")
    ax.axis("off")
    acc = 0
    for i, (name, v, c) in enumerate(zip(names, vals, palette)):
        cnt = round(v / total * 100) if total else 0
        for k in range(cnt):
            pos = acc + k
            r_i, c_i = divmod(int(pos), grid_cols)
            ax.add_patch(plt.Rectangle((c_i, -(r_i + 1)), 0.95, 0.95,
                                       facecolor=c, edgecolor=bg["facecolor"], linewidth=1))
        acc += cnt
    ax.set_xlim(0, grid_cols)
    ax.set_ylim(-10, 0)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    from matplotlib.patches import Patch
    legend_handles = [Patch(facecolor=c, label=f"{name} {v / total * 100:.1f}%")
                      for name, v, c in zip(names, vals, palette)]
    ax.legend(handles=legend_handles, fontsize=8, frameon=False,
              loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=min(len(names), 3))
    fig.tight_layout()
    return _fig_to_payload(fig)


def _violin(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """小提琴图：y 为数值列（可多列，各列一把提琴）。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if not y_idx:
        raise ValueError("小提琴图需要 y 字段映射")
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    data, names = [], []
    for yi in y_idx:
        data.append([v for v in _num_col(rows, yi) if v is not None])
        names.append(str(cols[yi]) if yi < len(cols) else f"列{yi}")
    if not any(data):
        raise ValueError("小提琴图数据为空")
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    parts = ax.violinplot(data, showmeans=True, showmedians=True)
    for pc, color in zip(parts["bodies"], palette):
        pc.set_facecolor(color)
        pc.set_alpha(0.6)
        pc.set_edgecolor("none")
    ax.set_xticks(range(1, len(names) + 1))
    ax.set_xticklabels(names, rotation=15, ha="right", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _density2d(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """二维密度图：x、y 两列，hexbin 分箱密度（对标 Power BI 点图密度）。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("二维密度图需要 x 与 y 字段映射")
    xs, ys = [], []
    for r in rows:
        a, b = _num(r[x_i] if x_i < len(r) else None), _num(r[y_i] if y_i < len(r) else None)
        if a is not None and b is not None:
            xs.append(a)
            ys.append(b)
    if len(xs) < 3:
        raise ValueError("二维密度图数据点不足")
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=False)
    hb = ax.hexbin(xs, ys, gridsize=25, cmap="viridis", mincnt=1)
    cb = fig.colorbar(hb, ax=ax, shrink=0.8)
    cb.outline.set_visible(False)
    ax.set_xlabel(str(cols[x_i]) if x_i < len(cols) else "x", fontsize=9)
    ax.set_ylabel(str(cols[y_i]) if y_i < len(cols) else "y", fontsize=9)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _pareto(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """帕累托图：x 类别 + y 数值，降序柱 + 累计百分比折线 + 80% 参考线（二八法则）。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("帕累托图需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    vals = [v if v is not None else 0 for v in _num_col(rows, y_i)]
    order = sorted(range(len(vals)), key=lambda i: vals[i], reverse=True)
    labels = [labels[i] for i in order]
    vals = [vals[i] for i in order]
    total = sum(vals) or 1
    cum = np.cumsum(vals) / total * 100
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    n = len(vals)
    x_pos = np.arange(n)
    ax.bar(x_pos, vals, color=palette[0], width=0.6)
    ax2 = ax.twinx()
    ax2.plot(x_pos, cum, marker="o", markersize=4, linewidth=2, color="#e74c3c")
    ax2.axhline(80, color="#95a5a6", linestyle="--", linewidth=1)
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("累计占比 %", fontsize=9)
    ax2.grid(False)
    ax2.tick_params(axis="y", labelsize=8)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    ax.set_ylabel(str(cols[y_i]) if y_i < len(cols) else "数值", fontsize=9)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _errorbar(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """误差线柱图：x 类别 + y 均值 + err 误差列；无 err 列时按同类别重复值标准差。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("误差线柱图需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    vals = _num_col(rows, y_i)
    err_i = config.get("err")
    if err_i is not None:
        err_i = int(err_i) if str(err_i).lstrip("-").isdigit() else None
    if err_i is not None:
        errs = [v if v is not None else 0 for v in _num_col(rows, err_i)]
    else:
        groups = {}
        for label, v in zip(labels, vals):
            if v is not None:
                groups.setdefault(label, []).append(v)
        errs = []
        for label in labels:
            g = groups.get(label, [])
            if len(g) > 1:
                errs.append(float(np.std(g)))
            else:
                errs.append((g[0] if g else 0) * 0.05)
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    n = len(labels)
    x_pos = np.arange(n)
    ax.bar(x_pos, [v if v is not None else 0 for v in vals], yerr=errs, width=0.6,
           color=palette[0], capsize=4, error_kw=dict(elinewidth=1.2))
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _kpi_card(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """KPI 卡片：突出关键指标（大数字 + 同比），对标 Power BI 卡片/KPI 分类。
    config.value 指标列（默认 sum 聚合）；config.agg = sum/avg/max/min/first；
    config.compare 对比列（算同比%）；config.prefix/suffix 数字前后缀。"""
    value_i = _idx(config, "value")
    if value_i is None:
        raise ValueError("KPI 卡片需要 value 字段映射")
    vals = [v for v in _num_col(rows, value_i) if v is not None]
    if not vals:
        raise ValueError("KPI 卡片数据为空")
    agg = str(config.get("agg", "sum"))
    if agg == "avg":
        value = sum(vals) / len(vals)
    elif agg == "max":
        value = max(vals)
    elif agg == "min":
        value = min(vals)
    elif agg == "first":
        value = vals[0]
    else:
        value = sum(vals)
    compare_i = config.get("compare")
    if compare_i is not None:
        compare_i = int(compare_i) if str(compare_i).lstrip("-").isdigit() else None
    delta = None
    if compare_i is not None:
        cvals = [v for v in _num_col(rows, compare_i) if v is not None]
        base = sum(cvals) if cvals else None
        if base:
            delta = (value - base) / abs(base) * 100
    prefix = str(config.get("prefix", ""))
    suffix = str(config.get("suffix", ""))
    palette = get_palette(theme, 2)
    bg = _setup(theme, bg_style)
    fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi, facecolor=bg["facecolor"])
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(bg["facecolor"])
    ax.axis("off")
    if title:
        ax.text(0.5, 0.80, title, ha="center", va="center", fontsize=14,
                color=bg["text"], fontweight="bold")
    fmt = f"{prefix}{value:,.0f}{suffix}" if abs(value) >= 1000 else f"{prefix}{value:g}{suffix}"
    ax.text(0.5, 0.44, fmt, ha="center", va="center", fontsize=28,
            color=palette[0], fontweight="bold")
    if delta is not None:
        arrow = "▲" if delta >= 0 else "▼"
        dcolor = "#27ae60" if delta >= 0 else "#e74c3c"
        ax.text(0.5, 0.16, f"{arrow} {abs(delta):.1f}% vs 基准", ha="center", va="center",
                fontsize=11, color=dcolor)
    return _fig_to_payload(fig)


def _apply_analysis(ax, xdata, ydata, config, color="#e67e22"):
    """分析增强：叠加趋势线 / 均值线 / 参考线（对标 Power BI 分析窗格）。
    config.trendline（线性拟合）、config.mean_line（均值线）、config.reference（数值或数值列表）。
    返回是否添加了任何分析元素（供调用方决定是否显示图例）。"""
    added = False
    xs = [x for x, y in zip(xdata, ydata) if x is not None and y is not None]
    ys = [y for x, y in zip(xdata, ydata) if x is not None and y is not None]
    # 趋势线（线性最小二乘拟合）
    if config.get("trendline") and len(xs) >= 2:
        m, b = np.polyfit(xs, ys, 1)
        ax.plot([min(xs), max(xs)], [m * min(xs) + b, m * max(xs) + b],
                color=color, linestyle="--", linewidth=1.8, label="趋势线")
        added = True
    # 均值线
    if config.get("mean_line") and ys:
        ax.axhline(sum(ys) / len(ys), color=color, linestyle=":", linewidth=1.5, label="均值线")
        added = True
    # 参考线（数值或列表）
    ref = config.get("reference")
    if isinstance(ref, (int, float)) and not isinstance(ref, bool):
        ax.axhline(float(ref), color="#8e44ad", linestyle="-", linewidth=1.2, label=f"参考线 {ref:g}")
        added = True
    elif isinstance(ref, list):
        for rv in ref:
            try:
                rv = float(rv)
            except (TypeError, ValueError):
                continue
            ax.axhline(rv, color="#8e44ad", linestyle="-", linewidth=1.2, label=f"参考线 {rv:g}")
            added = True
    return added


def _parse_axis(v):
    """解析日期字符串/数值 → (数值, 是否日期)；解析失败返回 (None, False)。"""
    if v is None:
        return None, False
    if isinstance(v, (int, float)):
        return float(v), False
    txt = str(v).strip()
    try:
        return float(txt), False
    except ValueError:
        pass
    from datetime import datetime
    from matplotlib.dates import date2num
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y-%m-%d %H:%M", "%m/%d"):
        try:
            return float(date2num(datetime.strptime(txt, fmt))), True
        except ValueError:
            continue
    return None, False


def _gantt(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """甘特图：x 任务名 + start 开始 + end 结束（日期或数值轴），对标 EasyShu Vega 甘特。"""
    x_i = _idx(config, "x")
    s_i = _idx(config, "start")
    e_i = _idx(config, "end")
    if x_i is None or s_i is None or e_i is None:
        raise ValueError("甘特图需要 x/start/end 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    sp = [_parse_axis(r[s_i] if s_i < len(r) else None) for r in rows]
    ep = [_parse_axis(r[e_i] if e_i < len(r) else None) for r in rows]
    is_date = any(d for _, d in sp + ep)
    starts = [v if v is not None else 0 for v, _ in sp]
    ends = [v if v is not None else starts[i] for i, (v, _) in enumerate(ep)]
    palette = get_palette(theme, max(len(labels), 1))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    n = len(labels)
    for i in range(n):
        dur = max(ends[i] - starts[i], 0)
        ax.barh(n - 1 - i, dur, left=starts[i], height=0.5,
                color=palette[i % len(palette)], edgecolor="none", alpha=0.85)
        ax.text(starts[i], n - 1 - i, f" {starts[i]:g}", va="center", fontsize=7, color=bg["text"])
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels[::-1], fontsize=8)
    if is_date:
        from matplotlib.dates import AutoDateLocator, DateFormatter
        ax.xaxis.set_major_locator(AutoDateLocator())
        ax.xaxis.set_major_formatter(DateFormatter("%Y-%m-%d"))
        fig.autofmt_xdate()
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _bullet(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """子弹图：x 类别 + value 当前值 + target 目标（可选），对标 Power BI 子弹图/EasyShu Vega。"""
    x_i = _idx(config, "x")
    v_i = _idx(config, "value")
    t_i = _idx(config, "target")
    if x_i is None or v_i is None:
        raise ValueError("子弹图需要 x/value 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    vals = _num_col(rows, v_i)
    targets = _num_col(rows, t_i) if t_i is not None else [None] * len(rows)
    maxv = max([v for v in vals if v is not None] + [t for t in targets if t is not None] + [100.0])
    palette = get_palette(theme, 2)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    ax.axis("off")
    n = len(labels)
    for i in range(n):
        y = n - 1 - i
        v = vals[i] if vals[i] is not None else 0
        t = targets[i] if i < len(targets) else None
        # 三级背景刻度带
        ax.barh(y, maxv * 0.35, height=0.6, left=0, color="#ecf0f1", edgecolor="none")
        ax.barh(y, maxv * 0.70, height=0.6, left=0, color="#dfe6e9", edgecolor="none")
        ax.barh(y, maxv, height=0.6, left=0, color="#bdc3c7", edgecolor="none")
        # 实际值
        ax.barh(y, min(v, maxv), height=0.32, left=0, color=palette[0], edgecolor="none")
        # 目标线
        if t is not None:
            ax.plot([t, t], [y - 0.22, y + 0.22], color="#e74c3c", linewidth=2.5)
        ax.text(-maxv * 0.01, y, labels[i], ha="right", va="center", fontsize=8, color=bg["text"])
    ax.set_xlim(-maxv * 0.18, maxv * 1.05)
    ax.set_ylim(-0.6, n - 0.4)
    if title:
        ax.text(0, n + 0.3, title, fontsize=12, ha="left", color=bg["text"])
    return _fig_to_payload(fig)


def _bcg(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """波士顿矩阵（BCG）：x 市场增长率 + y 相对市场份额 + names 产品，四象限散点。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    n_i = _idx(config, "names")
    z_i = _idx(config, "z")
    if x_i is None or y_i is None or n_i is None:
        raise ValueError("波士顿矩阵需要 x/y/names 字段映射")
    xs = [v if v is not None else 0 for v in _num_col(rows, x_i)]
    ys = [v if v is not None else 0 for v in _num_col(rows, y_i)]
    names = [str(r[n_i] if n_i < len(r) else "") for r in rows]
    sizes = [v if v is not None else 30 for v in _num_col(rows, z_i)] if z_i is not None else [30] * len(rows)
    palette = get_palette(theme, 4)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=False)
    xm = sum(xs) / len(xs) if xs else 0
    ym = sum(ys) / len(ys) if ys else 0
    ax.axvline(xm, color="#95a5a6", linestyle="--", linewidth=1)
    ax.axhline(ym, color="#95a5a6", linestyle="--", linewidth=1)
    for x, y, name, sz in zip(xs, ys, names, sizes):
        if x >= xm and y >= ym:
            c = palette[0]
        elif x < xm and y >= ym:
            c = palette[1]
        elif x >= xm and y < ym:
            c = palette[2]
        else:
            c = palette[3]
        ax.scatter(x, y, s=max(sz, 20), color=c, alpha=0.75, edgecolor="white", linewidth=1)
        if name:
            ax.annotate(name, (x, y), textcoords="offset points", xytext=(6, 6), fontsize=8, color=bg["text"])
    ax.set_xlabel("市场增长率（x）", fontsize=9)
    ax.set_ylabel("相对市场份额（y）", fontsize=9)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.text(0.02, 0.98, "问题型", transform=ax.transAxes, fontsize=9, color="#95a5a6", va="top")
    ax.text(0.98, 0.98, "明星型", transform=ax.transAxes, fontsize=9, color="#95a5a6", va="top", ha="right")
    ax.text(0.02, 0.02, "瘦狗型", transform=ax.transAxes, fontsize=9, color="#95a5a6", va="bottom")
    ax.text(0.98, 0.02, "现金牛", transform=ax.transAxes, fontsize=9, color="#95a5a6", va="bottom", ha="right")
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _beeswarm(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """蜂群图：y 为数值列（可多列），一维分布 jitter 散点。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if not y_idx:
        raise ValueError("蜂群图需要 y 字段映射")
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    rng = np.random.default_rng(42)
    names = []
    for gi, yi in enumerate(y_idx):
        vals = [v for v in _num_col(rows, yi) if v is not None]
        name = str(cols[yi]) if yi < len(cols) else f"列{yi}"
        names.append(name)
        if not vals:
            continue
        jw = 0.18 if len(vals) < 100 else 0.3
        jit = rng.uniform(-jw, jw, size=len(vals))
        ax.scatter(gi + 1 + jit, vals, s=18, color=palette[gi % len(palette)],
                   alpha=0.7, edgecolor="none")
    ax.set_xticks(range(1, len(names) + 1))
    ax.set_xticklabels(names, rotation=15, ha="right", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _wordcloud(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """词云：names 词语 + value 词频，wordcloud 库生成（离线、中文字体）。"""
    from wordcloud import WordCloud
    names_i = _idx(config, "names")
    val_i = _idx(config, "value")
    if names_i is None or val_i is None:
        raise ValueError("词云需要 names/value 字段映射")
    freq = {}
    for r in rows:
        nm = str(r[names_i] if names_i < len(r) else "").strip()
        v = _num(r[val_i] if val_i < len(r) else None)
        if nm and v is not None and v > 0:
            freq[nm] = freq.get(nm, 0) + v
    if not freq:
        raise ValueError("词云数据为空")
    bg = _setup(theme, bg_style)
    font_path = r"C:\Windows\Fonts\msyh.ttc"
    if not os.path.exists(font_path):
        font_path = None
    wc = WordCloud(width=800, height=480, background_color=bg["facecolor"],
                   font_path=font_path, max_words=200, prefer_horizontal=0.9,
                   colormap="viridis", random_state=42)
    wc.generate_from_frequencies(freq)
    png_buf = io.BytesIO()
    wc.to_image().save(png_buf, format="PNG")
    png = png_buf.getvalue()
    png_buf.close()
    svg = wc.to_svg() if hasattr(wc, "to_svg") else ""
    if not svg:
        svg = "<svg xmlns='http://www.w3.org/2000/svg' width='800' height='480'></svg>"
    return {
        "svg": svg,
        "svg_base64": "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii"),
        "png_base64": base64.b64encode(png).decode("ascii"),
    }


def _apply_forecast(ax, xdata, ydata, horizon, config, color="#e74c3c"):
    """折线预测外推：线性回归延伸到未来 horizon 期（虚线 + 95% 置信带）。"""
    xs = [x for x, y in zip(xdata, ydata) if x is not None and y is not None]
    ys = [y for x, y in zip(xdata, ydata) if x is not None and y is not None]
    if len(xs) < 3 or horizon <= 0:
        return False
    m, b = np.polyfit(xs, ys, 1)
    x_last = float(max(xs))
    x_future = np.arange(x_last + 1, x_last + horizon + 1)
    y_future = m * x_future + b
    resid = np.array(ys) - (m * np.array(xs) + b)
    sd = float(np.std(resid)) if len(resid) > 1 else 0.0
    ax.plot([x_last] + list(x_future), [ys[-1]] + list(y_future),
            color=color, linestyle="--", linewidth=1.8, label=f"预测（+{horizon} 期）")
    if sd > 0:
        ax.fill_between(x_future, y_future - 1.96 * sd, y_future + 1.96 * sd,
                        color=color, alpha=0.15, label="95% 置信带")
    return True


def _bar3d(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """3D 柱状图：x 类别 + y 数值（可多系列偏移），对标 EasyShu 3D 柱形。"""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("3D 柱状图需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(bg["facecolor"])
    n = len(labels)
    for k, yi in enumerate(y_idx):
        vals = [v if v is not None else 0 for v in _num_col(rows, yi)]
        xs = np.arange(n)
        ys = np.full(n, k * 0.8)
        ax.bar3d(xs, ys, np.zeros(n), 0.6, 0.4, vals,
                 color=palette[k % len(palette)], alpha=0.85,
                 label=str(cols[yi]) if yi < len(cols) else f"系列{k}")
    ax.set_xticks(range(n))
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=7)
    ax.set_yticks([k * 0.8 for k in range(len(y_idx))])
    ax.set_yticklabels([str(cols[yi]) if yi < len(cols) else f"S{k}" for k, yi in enumerate(y_idx)], fontsize=7)
    ax.set_zlabel("值", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    if len(y_idx) > 1:
        ax.legend(fontsize=8, frameon=False, loc="upper left")
    fig.tight_layout()
    return _fig_to_payload(fig)


def _scatter3d(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """3D 散点图：x/y/z 三个数值列，对标 EasyShu 3D 散点。"""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    x_i, y_i, z_i = _idx(config, "x"), _idx(config, "y"), _idx(config, "z")
    if None in (x_i, y_i, z_i):
        raise ValueError("3D 散点图需要 x/y/z 字段映射")
    xs, ys, zs = [], [], []
    for r in rows:
        a, b, c = (_num(r[i] if i < len(r) else None) for i in (x_i, y_i, z_i))
        if None not in (a, b, c):
            xs.append(a)
            ys.append(b)
            zs.append(c)
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(bg["facecolor"])
    ax.scatter(xs, ys, zs, s=24, color=palette[0], alpha=0.8)
    ax.set_xlabel(str(cols[x_i]) if x_i < len(cols) else "x", fontsize=8)
    ax.set_ylabel(str(cols[y_i]) if y_i < len(cols) else "y", fontsize=8)
    ax.set_zlabel(str(cols[z_i]) if z_i < len(cols) else "z", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _diverging(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """偏差图：x 类别 + y 正负值，双向水平条 + 0 参考线（对标 EasyShu 偏差图）。"""
    x_i, y_i = _idx(config, "x"), _idx(config, "y")
    if None in (x_i, y_i):
        raise ValueError("偏差图需要 x/y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    vals = [v if v is not None else 0 for v in _num_col(rows, y_i)]
    colors = ["#e74c3c" if v < 0 else "#2ecc71" for v in vals]
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    n = len(vals)
    y_pos = np.arange(n)
    ax.barh(y_pos, vals, color=colors, edgecolor="none")
    ax.axvline(0, color="#95a5a6", linewidth=1)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=8)
    lim = max(abs(v) for v in vals + [0]) * 1.1
    ax.set_xlim(-lim, lim)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.xaxis.grid(True, linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _percent_stack_area(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """百分比堆积面积：x 类别 + y 多系列，面积填充且每点归一化为 100%。
    组合 _percent_stack 的归一化与 _stack_area 的面积堆叠（对标 EasyShu 百分比堆积面积）。"""
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("百分比堆积面积需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    n = len(rows)
    x_pos = np.arange(n)
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)] for yi in y_idx])
    totals = mat.sum(axis=0)
    totals = np.where(totals == 0, 1, totals)
    pct = mat / totals * 100
    base = np.zeros(n)
    for k in range(len(y_idx)):
        name = str(cols[y_idx[k]]) if y_idx[k] < len(cols) else f"系列{k}"
        ax.fill_between(x_pos, base, base + pct[k], color=palette[k % len(palette)],
                        alpha=0.8, label=name, linewidth=0)
        ax.plot(x_pos, base + pct[k], color="white", linewidth=0.6)
        base += pct[k]
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    ax.set_ylim(0, 100)
    ax.set_ylabel("百分比 %", fontsize=9)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.legend(fontsize=8, frameon=False)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _percent_stack(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """百分比堆积柱：x 类别 + y 多系列，每列归一化为 100%（对标 Power BI 100% 堆积柱）。"""
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("百分比堆积图需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    n = len(rows)
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)] for yi in y_idx])
    totals = mat.sum(axis=0)
    totals = np.where(totals == 0, 1, totals)
    pct = mat / totals * 100
    x_pos = np.arange(n)
    bottom = np.zeros(n)
    for k in range(len(y_idx)):
        name = str(cols[y_idx[k]]) if y_idx[k] < len(cols) else f"系列{k}"
        ax.bar(x_pos, pct[k], bottom=bottom, width=0.6,
               color=palette[k % len(palette)], label=name, edgecolor="none")
        bottom += pct[k]
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    ax.set_ylim(0, 100)
    ax.set_ylabel("百分比 %", fontsize=9)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.legend(fontsize=8, frameon=False)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _venn(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """维恩图：y 为 2 或 3 个集合列（每列是元素列表，去重为集合），交集自动计算。"""
    from matplotlib_venn import venn2, venn3
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) not in (2, 3):
        raise ValueError("维恩图需要 2 或 3 个集合列（y 多选）")
    sets = []
    for yi in y_idx:
        s = set()
        for r in rows:
            v = r[yi] if yi < len(r) else None
            if v is not None and str(v).strip() != "":
                s.add(str(v))
        sets.append(s)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    labels = [str(cols[yi]) if yi < len(cols) else f"集合{k + 1}" for k, yi in enumerate(y_idx)]
    if len(sets) == 2:
        subsets = (len(sets[0] - sets[1]), len(sets[1] - sets[0]), len(sets[0] & sets[1]))
        venn2(subsets=subsets, set_labels=labels, ax=ax)
    else:
        subsets = (len(sets[0] - sets[1] - sets[2]), len(sets[1] - sets[0] - sets[2]),
                   len(sets[2] - sets[0] - sets[1]), len((sets[0] & sets[1]) - sets[2]),
                   len((sets[0] & sets[2]) - sets[1]), len((sets[1] & sets[2]) - sets[0]),
                   len(sets[0] & sets[1] & sets[2]))
        venn3(subsets=subsets, set_labels=labels, ax=ax)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    return _fig_to_payload(fig)


def _butterfly(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """蝴蝶图：names 类别 + left 左值 + right 右值，左右双向条形（性别/对比分析）。"""
    names_i, l_i, r_i = _idx(config, "names"), _idx(config, "left"), _idx(config, "right")
    if None in (names_i, l_i, r_i):
        raise ValueError("蝴蝶图需要 names/left/right 字段映射")
    labels = [str(r[names_i] if names_i < len(r) else "") for r in rows]
    lefts = [v if v is not None else 0 for v in _num_col(rows, l_i)]
    rights = [v if v is not None else 0 for v in _num_col(rows, r_i)]
    palette = get_palette(theme, 2)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    n = len(labels)
    y_pos = np.arange(n)
    ax.barh(y_pos, [-v for v in lefts], color=palette[0], edgecolor="none",
            label=str(cols[l_i]) if l_i < len(cols) else "左")
    ax.barh(y_pos, rights, color=palette[1], edgecolor="none",
            label=str(cols[r_i]) if r_i < len(cols) else "右")
    ax.axvline(0, color="#95a5a6", linewidth=1)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=8)
    lim = max(max(lefts + [1]), max(rights + [1])) * 1.1
    ax.set_xlim(-lim, lim)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _apply_anomaly(ax, xdata, ydata, config, color="#e74c3c"):
    """异常检测：z-score |z|>2 的数据点标红（对标 Power BI 异常检测）。
    作用于折线/散点；返回是否标注了异常点。"""
    if not config.get("anomaly"):
        return False
    pts = [(x, y) for x, y in zip(xdata, ydata) if x is not None and y is not None]
    if len(pts) < 4:
        return False
    ys = [y for _, y in pts]
    mu, sd = float(np.mean(ys)), float(np.std(ys))
    if sd == 0:
        return False
    flagged = False
    for x, y in pts:
        if abs((y - mu) / sd) > 2:
            ax.scatter([x], [y], s=44, color=color, zorder=5, edgecolor="white", linewidth=1)
            flagged = True
    return flagged


def _stack_bar(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """堆积柱：x 类别 + y 多系列，绝对值堆积（对标 EasyShu 新型-堆积柱）。"""
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("堆积柱需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    n = len(rows)
    x_pos = np.arange(n)
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)] for yi in y_idx])
    bottom = np.zeros(n)
    for k in range(len(y_idx)):
        name = str(cols[y_idx[k]]) if y_idx[k] < len(cols) else f"系列{k}"
        ax.bar(x_pos, mat[k], bottom=bottom, width=0.6,
               color=palette[k % len(palette)], label=name, edgecolor="none")
        bottom += mat[k]
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.legend(fontsize=8, frameon=False)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _stack_area(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """堆积面积：x 类别 + y 多系列，面积堆叠（对标 EasyShu 新型-堆积面积）。"""
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("堆积面积需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    x_pos = np.arange(len(rows))
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)] for yi in y_idx])
    base = np.zeros(len(rows))
    for k in range(len(y_idx)):
        name = str(cols[y_idx[k]]) if y_idx[k] < len(cols) else f"系列{k}"
        ax.fill_between(x_pos, base, base + mat[k], color=palette[k % len(palette)],
                        alpha=0.8, label=name, linewidth=0)
        ax.plot(x_pos, base + mat[k], color="white", linewidth=0.6)
        base += mat[k]
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.legend(fontsize=8, frameon=False)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _density(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """核密度曲线：y 数值列（可多列），scipy gaussian_kde（对标 EasyShu PY density）。"""
    from scipy.stats import gaussian_kde
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if not y_idx:
        raise ValueError("核密度图需要 y 字段映射")
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    names = []
    for k, yi in enumerate(y_idx):
        vals = [v for v in _num_col(rows, yi) if v is not None]
        name = str(cols[yi]) if yi < len(cols) else f"列{yi}"
        names.append(name)
        if len(vals) < 2:
            continue
        kde = gaussian_kde(vals)
        xs = np.linspace(min(vals), max(vals), 200)
        ax.plot(xs, kde(xs), color=palette[k % len(palette)], linewidth=2, label=name)
        ax.fill_between(xs, kde(xs), color=palette[k % len(palette)], alpha=0.2)
    ax.set_xlabel(str(cols[y_idx[0]]) if y_idx[0] < len(cols) else "值", fontsize=9)
    ax.set_ylabel("密度", fontsize=9)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    if names:
        ax.legend(fontsize=8, frameon=False)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _surface(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """3D 曲面：x/y/z 三个数值列，三角化曲面（对标 EasyShu 3D 曲面）。"""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    x_i, y_i, z_i = _idx(config, "x"), _idx(config, "y"), _idx(config, "z")
    if None in (x_i, y_i, z_i):
        raise ValueError("3D 曲面需要 x/y/z 字段映射")
    xs, ys, zs = [], [], []
    for r in rows:
        a, b, c = (_num(r[i] if i < len(r) else None) for i in (x_i, y_i, z_i))
        if None not in (a, b, c):
            xs.append(a)
            ys.append(b)
            zs.append(c)
    if len(xs) < 3:
        raise ValueError("3D 曲面数据点不足")
    bg = _setup(theme, bg_style)
    fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(bg["facecolor"])
    ax.plot_trisurf(xs, ys, zs, cmap="viridis", alpha=0.9, edgecolor="none")
    ax.set_xlabel(str(cols[x_i]) if x_i < len(cols) else "x", fontsize=8)
    ax.set_ylabel(str(cols[y_i]) if y_i < len(cols) else "y", fontsize=8)
    ax.set_zlabel(str(cols[z_i]) if z_i < len(cols) else "z", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    return _fig_to_payload(fig)


def _kpi_cards(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """KPI 卡片组：一行多张指标卡（每 y 列一张），多指标同屏（对标 EasyShu 商业-关键指标卡片组）。
    config.y 数值列多选；config.agg = sum/avg/max/min/first；prefix/suffix 数字前后缀。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if not y_idx:
        raise ValueError("KPI 卡片组需要 y 字段映射（多选数值列）")
    agg = str(config.get("agg", "sum"))
    prefix = str(config.get("prefix", ""))
    suffix = str(config.get("suffix", ""))
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    n = len(y_idx)
    fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi, facecolor=bg["facecolor"])
    if title:
        fig.suptitle(title, fontsize=13, color=bg["text"], fontweight="bold", y=0.96)
    for k, yi in enumerate(y_idx):
        vals = [v for v in _num_col(rows, yi) if v is not None]
        if not vals:
            continue
        if agg == "avg":
            value = sum(vals) / len(vals)
        elif agg == "max":
            value = max(vals)
        elif agg == "min":
            value = min(vals)
        elif agg == "first":
            value = vals[0]
        else:
            value = sum(vals)
        ax = fig.add_axes([k / n + 0.012, 0.14, 1 / n - 0.024, 0.62])
        ax.set_facecolor(bg["facecolor"])
        ax.axis("off")
        name = str(cols[yi]) if yi < len(cols) else f"指标{k + 1}"
        ax.text(0.5, 0.78, name, ha="center", va="center", fontsize=10, color=bg["text"],
                fontweight="bold")
        fmt = f"{prefix}{value:,.0f}{suffix}" if abs(value) >= 1000 else f"{prefix}{value:g}{suffix}"
        ax.text(0.5, 0.38, fmt, ha="center", va="center", fontsize=20,
                color=palette[k % len(palette)], fontweight="bold")
        ax.plot([0.15, 0.85], [0.14, 0.14], color=palette[k % len(palette)],
                linewidth=2, alpha=0.6, transform=ax.transAxes)
    return _fig_to_payload(fig)

def _pyramid(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """金字塔图：names 类别 + left/right 两侧数值（人口年龄结构男/女，对标 EasyShu 金字塔图）。
    左右双向水平条，中轴对齐，标签居中。"""
    names_i, l_i, r_i = _idx(config, "names"), _idx(config, "left"), _idx(config, "right")
    if None in (names_i, l_i, r_i):
        raise ValueError("金字塔图需要 names/left/right 字段映射")
    labels = [str(r[names_i] if names_i < len(r) else "") for r in rows]
    lefts = [v if v is not None else 0 for v in _num_col(rows, l_i)]
    rights = [v if v is not None else 0 for v in _num_col(rows, r_i)]
    palette = get_palette(theme, 2)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    n = len(labels)
    y_pos = np.arange(n)
    ax.barh(y_pos, [-v for v in lefts], color=palette[0], edgecolor="none", alpha=0.85,
            label=str(cols[l_i]) if l_i < len(cols) else "左")
    ax.barh(y_pos, rights, color=palette[1], edgecolor="none", alpha=0.85,
            label=str(cols[r_i]) if r_i < len(cols) else "右")
    ax.axvline(0, color="#95a5a6", linewidth=1)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=8, ha="center")
    lim = max(max(lefts + [1]), max(rights + [1])) * 1.15
    ax.set_xlim(-lim, lim)
    ax.tick_params(axis="x", labelsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.02),
              ncol=2)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _slope(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """坡度图：names 类别 + start/end 两个时点数值，连线斜率直观展示涨跌排名（对标 EasyShu 坡度图）。"""
    names_i, s_i, e_i = _idx(config, "names"), _idx(config, "start"), _idx(config, "end")
    if None in (names_i, s_i, e_i):
        raise ValueError("坡度图需要 names/start/end 字段映射")
    labels = [str(r[names_i] if names_i < len(r) else "") for r in rows]
    starts = [v if v is not None else 0 for v in _num_col(rows, s_i)]
    ends = [v if v is not None else 0 for v in _num_col(rows, e_i)]
    palette = get_palette(theme, len(labels))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    for k, (label, s, e) in enumerate(zip(labels, starts, ends)):
        color = palette[k % len(palette)]
        ax.plot([0, 1], [s, e], color=color, linewidth=1.6, alpha=0.9)
        ax.text(0, s, f"{label}\n{s:g}", ha="right", va="center", fontsize=7, color=color)
        ax.text(1, e, f"{e:g}", ha="left", va="center", fontsize=7, color=color)
    ax.set_xlim(-0.45, 1.45)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _stream(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """河流图（流图）：x 时序 + y 多系列，沿中轴上下交替堆叠成河流状（对标 EasyShu 河流图）。
    简化 streamgraph：系列交替上下对称堆叠。"""
    x_i = _idx(config, "x")
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if x_i is None or not y_idx:
        raise ValueError("河流图需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=False)
    x_pos = np.arange(len(rows))
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)] for yi in y_idx])
    up = np.zeros(len(rows))
    dn = np.zeros(len(rows))
    for k in range(len(y_idx)):
        name = str(cols[y_idx[k]]) if y_idx[k] < len(cols) else f"系列{k}"
        color = palette[k % len(palette)]
        if k % 2 == 0:
            ax.fill_between(x_pos, up, up + mat[k], color=color, alpha=0.85, label=name, linewidth=0)
            ax.plot(x_pos, up + mat[k], color="white", linewidth=0.4)
            up += mat[k]
        else:
            dn -= mat[k]
            ax.fill_between(x_pos, dn, dn + mat[k], color=color, alpha=0.85, label=name, linewidth=0)
            ax.plot(x_pos, dn + mat[k], color="white", linewidth=0.4)
    ax.axhline(0, color="#95a5a6", linewidth=0.8, linestyle="--", alpha=0.6)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _pca(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """PCA 主成分分析：y 多列 → 中心化 → numpy 特征分解 → PC1/PC2 个体得分散点，
    附带 inset 碎石图（主成分方差占比）。names 标注样本；group 按分组着色。
    对标 EasyShu factoextra 主成分 PCA 个体得分图 + ScreePlot。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("PCA 主成分分析需要至少 2 个数值列（y 多选）")
    names_i, group_i = _idx(config, "names"), _idx(config, "group")
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T  # (n_samples, n_vars)
    if mat.shape[0] < 2:
        raise ValueError("PCA 需要至少 2 行样本")
    Xc = mat - mat.mean(axis=0)
    cov = np.cov(Xc.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    order = np.argsort(eigvals)[::-1]
    eigvals, eigvecs = eigvals[order], eigvecs[:, order]
    scores = Xc @ eigvecs
    pc1, pc2 = scores[:, 0], scores[:, 1]
    var_ratio = eigvals / (eigvals.sum() + 1e-12) * 100
    palette = get_palette(theme, 12)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    if group_i is not None:
        groups = [str(r[group_i]) if group_i < len(r) else "" for r in rows]
        gset = sorted(set(groups))
        for gi, g in enumerate(gset):
            mask = [gg == g for gg in groups]
            ax.scatter(pc1[mask], pc2[mask], s=34, alpha=0.85, edgecolor="white", linewidth=0.4,
                       color=palette[gi % len(palette)], label=g)
        ax.legend(fontsize=8, frameon=False)
    else:
        ax.scatter(pc1, pc2, s=34, alpha=0.85, edgecolor="white", linewidth=0.4,
                   color=palette[0])
    if names_i is not None:
        labels = [str(r[names_i]) if names_i < len(r) else "" for r in rows]
        for xi, yi, lab in zip(pc1, pc2, labels):
            if lab:
                ax.annotate(lab, (xi, yi), fontsize=6, alpha=0.75,
                            xytext=(3, 3), textcoords="offset points")
    ax.axhline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.axvline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.set_xlabel(f"PC1 ({var_ratio[0]:.1f}%)", fontsize=9)
    ax.set_ylabel(f"PC2 ({var_ratio[1]:.1f}%)", fontsize=9)
    if config.get("scree", True) and len(eigvals) > 1:
        axins = ax.inset_axes([0.70, 0.06, 0.28, 0.26])
        axins.bar(range(1, len(eigvals) + 1), var_ratio, color=palette[1 % len(palette)], alpha=0.9)
        axins.set_title("碎石图", fontsize=7)
        axins.set_xticks(range(1, len(eigvals) + 1))
        axins.tick_params(labelsize=6)
        axins.set_ylim(0, max(var_ratio) * 1.15)
        axins.set_facecolor(bg["facecolor"])
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _kmeans(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """KMeans 聚类散点图：y 多列标准化 → scipy kmeans2 聚类 → PCA 前两主成分投影着色，
    簇中心星标。k 聚类数；names 标注。对标 EasyShu 聚类散点图_kmeans 法。"""
    from scipy.cluster.vq import kmeans2
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("KMeans 聚类需要至少 2 个数值列（y 多选）")
    k = max(2, int(config.get("k", 3)))
    names_i = _idx(config, "names")
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < k:
        raise ValueError("样本数需大于等于聚类数 k")
    X = (mat - mat.mean(axis=0)) / (mat.std(axis=0) + 1e-9)
    _, labels = kmeans2(X, k, minit="points")
    cov = np.cov(X.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    scores = X @ eigvecs[:, ::-1][:, :2]
    palette = get_palette(theme, k)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    for c in range(k):
        mask = labels == c
        ax.scatter(scores[mask, 0], scores[mask, 1], s=32, alpha=0.85, edgecolor="white",
                   linewidth=0.4, color=palette[c % len(palette)], label=f"簇{c + 1}")
        if mask.any():
            cen = scores[mask].mean(axis=0)
            ax.scatter(cen[0], cen[1], marker="*", s=130, edgecolor="k", linewidth=0.5,
                       color=palette[c % len(palette)], zorder=5)
    if names_i is not None:
        labels_txt = [str(r[names_i]) if names_i < len(r) else "" for r in rows]
        for (xi, yi), lab in zip(scores, labels_txt):
            if lab:
                ax.annotate(lab, (xi, yi), fontsize=6, alpha=0.75,
                            xytext=(3, 3), textcoords="offset points")
    ax.axhline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.axvline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.set_xlabel("PC1", fontsize=9)
    ax.set_ylabel("PC2", fontsize=9)
    ax.legend(fontsize=8, frameon=False)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _dendrogram(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """层次聚类树状图：y 多列特征 → scipy linkage(ward) → dendrogram 树状图。
    names 叶标签（样本名）。对标 EasyShu 层次聚类树状图。"""
    from scipy.cluster.hierarchy import dendrogram, linkage
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if not y_idx:
        raise ValueError("层次聚类需要 y 字段映射（数值列）")
    names_i = _idx(config, "names")
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < 2:
        raise ValueError("层次聚类需要至少 2 行样本")
    Z = linkage(mat, method="ward")
    leaf_labels = ([str(r[names_i]) if names_i < len(r) else "" for r in rows]
                   if names_i is not None else None)
    palette = get_palette(theme, 8)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    dendrogram(Z, labels=leaf_labels, ax=ax, leaf_rotation=45, leaf_font_size=7,
               color_threshold=0.6 * max(Z[:, 2]),
               above_threshold_color=palette[0])
    ax.set_ylabel("距离", fontsize=9)
    ax.grid(axis="y", alpha=0.3)
    ax.tick_params(axis="x", labelsize=7)
    ax.tick_params(axis="y", labelsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _elbow(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """聚类手肘图：y 多列特征（标准化）→ KMeans k=1..kmax 的簇内 SSE 折线，
    拐点（手肘）指示最佳聚类数。对标 EasyShu 聚类评估-手肘法。"""
    from scipy.cluster.vq import kmeans2
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("手肘图需要至少 2 个数值列（y 多选）")
    kmax = max(2, min(int(config.get("k", 8)), len(rows)))
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < 3:
        raise ValueError("手肘图需要至少 3 行样本")
    X = (mat - mat.mean(axis=0)) / (mat.std(axis=0) + 1e-9)
    ks, sses = [], []
    for k in range(1, kmax + 1):
        centroids, labels = kmeans2(X, k, minit="points")
        sse = sum(float(np.sum((X[labels == c] - centroids[c]) ** 2)) for c in range(k))
        ks.append(k)
        sses.append(sse)
    elbow_k = None
    if len(sses) >= 3:
        d2 = [sses[i - 1] - 2 * sses[i] + sses[i + 1] for i in range(1, len(sses) - 1)]
        elbow_k = ks[d2.index(max(d2)) + 1] if d2 else None
    palette = get_palette(theme, 4)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    ax.plot(ks, sses, marker="o", color=palette[0], linewidth=2, markersize=6)
    ax.set_xlabel("聚类数 K", fontsize=9)
    ax.set_ylabel("簇内平方和 SSE", fontsize=9)
    ax.set_xticks(ks)
    if elbow_k is not None:
        ax.axvline(elbow_k, color=palette[2], linestyle="--", linewidth=1.2, alpha=0.8)
        ax.annotate(f"手肘点 K={elbow_k}", (elbow_k, sses[elbow_k - 1]),
                    textcoords="offset points", xytext=(6, -14), fontsize=8, color=palette[2])
    ax.tick_params(labelsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _silhouette(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """聚类轮廓系数图：y 多列特征 → KMeans(k) → 各样本轮廓系数横条（按簇分组降序），
    参考线 0；整体均值标注。对标 EasyShu 聚类评估-轮廓系数图。"""
    from scipy.cluster.vq import kmeans2
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("轮廓系数图需要至少 2 个数值列（y 多选）")
    k = max(2, int(config.get("k", 3)))
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < k:
        raise ValueError("样本数需大于等于聚类数 k")
    X = (mat - mat.mean(axis=0)) / (mat.std(axis=0) + 1e-9)
    _, labels = kmeans2(X, k, minit="points")
    n = X.shape[0]
    D = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    sil = np.zeros(n)
    for i in range(n):
        same = labels == labels[i]
        a = D[i, same].sum() / max(1, same.sum() - 1)
        bvals = [D[i, labels == c].mean() for c in range(k) if c != labels[i] and (labels == c).any()]
        b = min(bvals) if bvals else 0.0
        sil[i] = (b - a) / max(a, b, 1e-12)
    # 按簇分组、簇内降序排列
    order = []
    for c in range(k):
        idxs = [i for i in range(n) if labels[i] == c]
        idxs.sort(key=lambda i: sil[i], reverse=True)
        order.extend(idxs)
    palette = get_palette(theme, k)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    ypos = list(range(n))
    colors = [palette[labels[i] % len(palette)] for i in order]
    ax.barh(ypos, [sil[i] for i in order], color=colors, edgecolor="white", linewidth=0.3, height=0.9)
    ax.axvline(0, color="#95a5a6", linewidth=0.8)
    avg = float(np.mean(sil))
    ax.axvline(avg, color=palette[2], linestyle="--", linewidth=1.2)
    ax.annotate(f"均值 {avg:.3f}", (avg, n - 1), textcoords="offset points",
                xytext=(4, 0), fontsize=8, color=palette[2])
    ax.set_xlabel("轮廓系数", fontsize=9)
    ax.set_yticks([])
    ax.set_xlim(-1, 1)
    ax.tick_params(labelsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _gmm(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """GMM 高斯混合聚类（EM 自实现，零新依赖）：y 多列标准化 → 期望最大化拟合 k 个高斯分量
    （全协方差）→ 后验最大分簇 → PCA 投影散点着色 + 星标中心。对标 EasyShu 聚类-GMM 法。"""
    from scipy.cluster.vq import kmeans2
    from scipy.stats import multivariate_normal
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("GMM 聚类需要至少 2 个数值列（y 多选）")
    k = max(2, int(config.get("k", 3)))
    names_i = _idx(config, "names")
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < k:
        raise ValueError("样本数需大于等于聚类数 k")
    X = (mat - mat.mean(axis=0)) / (mat.std(axis=0) + 1e-9)
    n, d = X.shape
    centroids, init_labels = kmeans2(X, k, minit="points")
    means = centroids.astype(float)
    covs = np.zeros((k, d, d))
    for c in range(k):
        idxs = init_labels == c
        covs[c] = (np.cov(X[idxs].T, rowvar=True) + 1e-6 * np.eye(d)) if idxs.sum() > 1 else np.eye(d)
    pis = np.array([(init_labels == c).mean() + 1e-6 for c in range(k)])
    pis = pis / pis.sum()
    loglik_prev = -np.inf
    resp = np.zeros((n, k))
    for _ in range(120):
        for c in range(k):
            resp[:, c] = pis[c] * multivariate_normal.pdf(X, mean=means[c], cov=covs[c])
        resp = resp / (resp.sum(axis=1, keepdims=True) + 1e-12)
        Nk = resp.sum(axis=0) + 1e-12
        means = (resp.T @ X) / Nk[:, None]
        for c in range(k):
            diff = X - means[c]
            covs[c] = ((resp[:, c][:, None] * diff).T @ diff) / Nk[c] + 1e-6 * np.eye(d)
        pis = Nk / n
        loglik = float(np.log(resp.sum(axis=1) + 1e-12).sum())
        if abs(loglik - loglik_prev) < 1e-6:
            break
        loglik_prev = loglik
    labels = resp.argmax(axis=1)
    cov = np.cov(X.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    scores = X @ eigvecs[:, ::-1][:, :2]
    palette = get_palette(theme, k)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    for c in range(k):
        mask = labels == c
        ax.scatter(scores[mask, 0], scores[mask, 1], s=32, alpha=0.85, edgecolor="white",
                   linewidth=0.4, color=palette[c % len(palette)], label=f"分量{c + 1}")
        if mask.any():
            cen = scores[mask].mean(axis=0)
            ax.scatter(cen[0], cen[1], marker="*", s=150, edgecolor="k", linewidth=0.5,
                       color=palette[c % len(palette)], zorder=5)
    if names_i is not None:
        labels_txt = [str(r[names_i]) if names_i < len(r) else "" for r in rows]
        for (xi, yi), lab in zip(scores, labels_txt):
            if lab:
                ax.annotate(lab, (xi, yi), fontsize=6, alpha=0.75,
                            xytext=(3, 3), textcoords="offset points")
    ax.axhline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.axvline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.set_xlabel("PC1", fontsize=9)
    ax.set_ylabel("PC2", fontsize=9)
    ax.legend(fontsize=8, frameon=False)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _pam(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """PAM（K-Medoids）中心点聚类：y 多列标准化 → 围绕中心点划分（每簇选最中心样本为
    中心点，迭代收敛）→ PCA 投影散点着色 + 中心点星标。对标 EasyShu 聚类-pam 法。"""
    from scipy.cluster.vq import kmeans2
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("PAM 聚类需要至少 2 个数值列（y 多选）")
    k = max(2, int(config.get("k", 3)))
    names_i = _idx(config, "names")
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < k:
        raise ValueError("样本数需大于等于聚类数 k")
    X = (mat - mat.mean(axis=0)) / (mat.std(axis=0) + 1e-9)
    n = X.shape[0]
    D = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    _, init_labels = kmeans2(X, k, minit="points")
    medoids = []
    for c in range(k):
        idxs = np.where(init_labels == c)[0]
        medoids.append(int(idxs[np.argmin(D[idxs][:, idxs].sum(axis=1))]) if len(idxs) else int(c % n))
    for _ in range(30):
        labels = D[:, medoids].argmin(axis=1)
        changed = False
        for c in range(k):
            idxs = np.where(labels == c)[0]
            if len(idxs) == 0:
                continue
            best = int(idxs[np.argmin(D[idxs][:, idxs].sum(axis=1))])
            if best != medoids[c]:
                medoids[c] = best
                changed = True
        if not changed:
            break
    labels = D[:, medoids].argmin(axis=1)
    cov = np.cov(X.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    scores = X @ eigvecs[:, ::-1][:, :2]
    palette = get_palette(theme, k)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    for c in range(k):
        mask = labels == c
        ax.scatter(scores[mask, 0], scores[mask, 1], s=32, alpha=0.85, edgecolor="white",
                   linewidth=0.4, color=palette[c % len(palette)], label=f"簇{c + 1}")
    for c in range(k):
        ax.scatter(scores[medoids[c], 0], scores[medoids[c], 1], marker="*", s=150,
                   edgecolor="k", linewidth=0.5, color=palette[c % len(palette)], zorder=5)
    if names_i is not None:
        labels_txt = [str(r[names_i]) if names_i < len(r) else "" for r in rows]
        for (xi, yi), lab in zip(scores, labels_txt):
            if lab:
                ax.annotate(lab, (xi, yi), fontsize=6, alpha=0.75,
                            xytext=(3, 3), textcoords="offset points")
    ax.axhline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.axvline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.set_xlabel("PC1", fontsize=9)
    ax.set_ylabel("PC2", fontsize=9)
    ax.legend(fontsize=8, frameon=False)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _fcm(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """FCM 模糊聚类（模糊 C 均值，numpy 自实现，零新依赖）：y 多列标准化 → 隶属度迭代
    收敛 → 硬划分（隶属度最大）→ PCA 投影散点着色 + 星标中心。对标 EasyShu 聚类-FCM 法。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("FCM 聚类需要至少 2 个数值列（y 多选）")
    k = max(2, int(config.get("k", 3)))
    names_i = _idx(config, "names")
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < k:
        raise ValueError("样本数需大于等于聚类数 k")
    X = (mat - mat.mean(axis=0)) / (mat.std(axis=0) + 1e-9)
    n, d = X.shape
    m = float(config.get("fuzziness", 2.0))
    rng = np.random.default_rng(0)
    U = rng.random((n, k))
    U = U / (U.sum(axis=1, keepdims=True) + 1e-12)
    centroids = np.zeros((k, d))
    for _ in range(120):
        Um = U ** m
        centroids = (Um.T @ X) / (Um.sum(axis=0)[:, None] + 1e-12)
        dist = np.linalg.norm(X[:, None, :] - centroids[None, :, :], axis=2)
        dist = np.maximum(dist, 1e-12)
        inv = 1.0 / dist
        U = inv ** (2.0 / (m - 1))
        U = U / (U.sum(axis=1, keepdims=True) + 1e-12)
    labels = U.argmax(axis=1)
    cov = np.cov(X.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    scores = X @ eigvecs[:, ::-1][:, :2]
    palette = get_palette(theme, k)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    for c in range(k):
        mask = labels == c
        ax.scatter(scores[mask, 0], scores[mask, 1], s=32, alpha=0.85, edgecolor="white",
                   linewidth=0.4, color=palette[c % len(palette)], label=f"簇{c + 1}")
        if mask.any():
            cen = scores[mask].mean(axis=0)
            ax.scatter(cen[0], cen[1], marker="*", s=150, edgecolor="k", linewidth=0.5,
                       color=palette[c % len(palette)], zorder=5)
    if names_i is not None:
        labels_txt = [str(r[names_i]) if names_i < len(r) else "" for r in rows]
        for (xi, yi), lab in zip(scores, labels_txt):
            if lab:
                ax.annotate(lab, (xi, yi), fontsize=6, alpha=0.75,
                            xytext=(3, 3), textcoords="offset points")
    ax.axhline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.axvline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.set_xlabel("PC1", fontsize=9)
    ax.set_ylabel("PC2", fontsize=9)
    ax.legend(fontsize=8, frameon=False)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _gap_stat(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """Gap 统计量图（评估最佳聚类数）：y 多列标准化 → 对 k=1..kmax 计算真实数据与均匀随机
    参考数据的簇内离散度对数差 Gap(k)，虚线参考 ±s；选择第一个满足 gap(k)≥gap(k+1)-s(k+1)
    的最小 k 为最优。对标 EasyShu 聚类评估-Gap 法。"""
    from scipy.cluster.vq import kmeans2
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("Gap 统计量需要至少 2 个数值列（y 多选）")
    kmax = max(2, min(int(config.get("k", 8)), len(rows)))
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < 3:
        raise ValueError("Gap 统计量需要至少 3 行样本")
    X = (mat - mat.mean(axis=0)) / (mat.std(axis=0) + 1e-9)
    B = max(3, int(config.get("b", 10)))
    rng = np.random.default_rng(0)
    lo, hi = X.min(axis=0), X.max(axis=0)
    def _wcss(centroids, labels):
        return sum(float(np.sum((X[labels == c] - centroids[c]) ** 2)) for c in range(len(centroids)))
    ks, gaps, sds = [], [], []
    for k in range(1, kmax + 1):
        c, lab = kmeans2(X, k, minit="points")
        Wk = _wcss(c, lab)
        Wb = []
        for _ in range(B):
            Xb = rng.uniform(lo, hi, size=X.shape)
            cb, labb = kmeans2(Xb, k, minit="points")
            Wb.append(_wcss(cb, labb))
        Wb = np.array(Wb)
        gap = float(np.log(Wb.mean() + 1e-12) - np.log(Wk + 1e-12))
        sd = float(np.sqrt((1 + 1.0 / B) * ((Wb - Wb.mean()) ** 2).sum() / max(1, B)))
        ks.append(k)
        gaps.append(gap)
        sds.append(sd)
    best_k = ks[0]
    for i in range(len(ks) - 1):
        if gaps[i] >= gaps[i + 1] - sds[i + 1]:
            best_k = ks[i]
            break
    palette = get_palette(theme, 4)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    ax.errorbar(ks, gaps, yerr=sds, marker="o", capsize=3, color=palette[0],
                linewidth=1.8, markersize=6, label="Gap(k)")
    ax.axvline(best_k, color=palette[2], linestyle="--", linewidth=1.2, alpha=0.8)
    ax.annotate(f"最优 K={best_k}", (best_k, gaps[best_k - 1]),
                textcoords="offset points", xytext=(6, -14), fontsize=8, color=palette[2])
    ax.set_xlabel("聚类数 K", fontsize=9)
    ax.set_ylabel("Gap 统计量", fontsize=9)
    ax.set_xticks(ks)
    ax.legend(fontsize=8, frameon=False)
    ax.tick_params(labelsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _splom(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """矩阵散点图（SPLOM）：y 多列数值 → 两两变量散点矩阵，对角线为直方图。
    对标 EasyShu/Python 矩阵散点图；适合多变量相关性观察。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("矩阵散点图需要至少 2 个数值列（y 多选）")
    labels = [str(cols[i]) if i < len(cols) else f"列{i}" for i in y_idx]
    cols_data = [np.array([v if v is not None else np.nan for v in _num_col(rows, i)], dtype=float)
                 for i in y_idx]
    p = len(y_idx)
    palette = get_palette(theme, p)
    bg = _setup(theme, bg_style)
    fig, axes = plt.subplots(p, p, figsize=(width / dpi, height / dpi), dpi=dpi)
    for i in range(p):
        for j in range(p):
            ax = axes[i, j]
            ax.set_facecolor(bg["facecolor"])
            if i == j:
                d = cols_data[i][~np.isnan(cols_data[i])]
                if len(d):
                    ax.hist(d, bins=12, color=palette[i % len(palette)], alpha=0.7,
                            edgecolor="white", linewidth=0.4)
            else:
                xi, yi = cols_data[j], cols_data[i]
                mask = ~(np.isnan(xi) | np.isnan(yi))
                if mask.sum():
                    ax.scatter(xi[mask], yi[mask], s=9, alpha=0.6,
                               color=palette[i % len(palette)], edgecolor="white", linewidth=0.2)
            if i == p - 1:
                ax.set_xlabel(labels[j], fontsize=7)
            if j == 0:
                ax.set_ylabel(labels[i], fontsize=7)
            ax.tick_params(labelsize=5)
    if title:
        fig.suptitle(title, fontsize=12)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _mosaic(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """马赛克图：names 类别 + value 数值，按值比例分配高度的马赛克分层（对标 EasyShu 马赛克图）。
    每类一行，行高 ∝ 值比例，行内按整行均分的小矩形拼成马赛克。"""
    names_i, val_i = _idx(config, "names"), _idx(config, "value")
    if None in (names_i, val_i):
        raise ValueError("马赛克图需要 names/value 字段映射")
    labels = [str(r[names_i] if names_i < len(r) else "") for r in rows]
    values = [v if v is not None else 0 for v in _num_col(rows, val_i)]
    total = sum(values) or 1
    palette = get_palette(theme, len(labels))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    y0 = 0.0
    for k, (label, val) in enumerate(zip(labels, values)):
        h = val / total
        if h <= 0:
            continue
        color = palette[k % len(palette)]
        ax.add_patch(plt.Rectangle((0, y0), 1, h, facecolor=color, edgecolor="white",
                                   linewidth=0.8, alpha=0.9))
        ax.text(0.5, y0 + h / 2, f"{label}\n{val:,}", ha="center", va="center",
                fontsize=8, color="#ffffff")
        y0 += h
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_aspect("auto")
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _gauge_mpl(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """进度环：value 进度值 + names 标签（可选）+ max 满值，半圆仪表盘（对标 EasyShu 商业-目标记分）。
    config.max 满值（默认 100）；config.compare 对比基准（显示达标百分比）。"""
    v_i = _idx(config, "value")
    n_i = _idx(config, "names")
    if v_i is None:
        raise ValueError("进度环需要 value 字段映射")
    vals = [v for v in _num_col(rows, v_i) if v is not None]
    if not vals:
        raise ValueError("进度环数据为空")
    value = vals[0]
    label = ""
    if n_i is not None and rows:
        label = str(rows[0][n_i] if n_i < len(rows[0]) else "")
    if not label:
        label = title or "进度"
    maxv = config.get("max", 100)
    try:
        maxv = float(maxv)
    except (TypeError, ValueError):
        maxv = 100.0
    if maxv <= 0:
        maxv = 100.0
    pct = min(value / maxv, 1.0) if maxv else 0.0
    palette = get_palette(theme, 2)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax.set_facecolor(bg["facecolor"])
    theta = np.linspace(0, np.pi, 200)
    ax.plot(np.cos(theta), np.sin(theta), color="#ecf0f1", linewidth=20, solid_capstyle="round")
    theta_p = np.linspace(0, np.pi * pct, 100) if pct > 0 else np.array([])
    if len(theta_p) > 1:
        ax.plot(np.cos(theta_p), np.sin(theta_p), color=palette[0], linewidth=20, solid_capstyle="round")
    ax.plot([-1.05, 1.05], [0, 0], color="#dfe6e9", linewidth=3)
    ax.text(0, -0.18, f"{value:g} / {maxv:g}", ha="center", va="center",
            fontsize=18, color=palette[0], fontweight="bold")
    ax.text(0, -0.5, f"{pct * 100:.1f}%", ha="center", va="center",
            fontsize=12, color=bg["text"])
    ax.text(0, -0.82, label, ha="center", va="center", fontsize=10, color=bg["text"])
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.05, 1.35)
    ax.axis("off")
    if title:
        ax.text(0, 1.28, title, ha="center", va="center", fontsize=12, color=bg["text"])
    return _fig_to_payload(fig)


def _pca_biplot(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """PCA 双标图（Biplot）：y 多列特征 → PCA 得分散点 + 原始变量载荷向量（箭头）叠加，
    同时展示样本投影与变量贡献方向。对标 EasyShu factoextra PCA 双标图（Biplot）。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("PCA 双标图需要至少 2 个数值列（y 多选）")
    names_i = _idx(config, "names")
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T  # (n_samples, n_vars)
    if mat.shape[0] < 2:
        raise ValueError("PCA 双标图需要至少 2 行样本")
    Xc = mat - mat.mean(axis=0)
    cov = np.cov(Xc.T)
    # 数值稳定：协方差矩阵加 jitter，避免列间完全共线（低秩）时特征分解退化
    _j = max(np.abs(cov).max(), 1e-12) * 1e-9
    cov = cov + np.eye(cov.shape[0]) * _j
    eigvals, eigvecs = np.linalg.eigh(cov)
    order = np.argsort(eigvals)[::-1]
    eigvals, eigvecs = eigvals[order], eigvecs[:, order]
    scores = Xc @ eigvecs
    pc1, pc2 = scores[:, 0], scores[:, 1]
    var_ratio = eigvals / (eigvals.sum() + 1e-12) * 100
    palette = get_palette(theme, 12)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    ax.scatter(pc1, pc2, s=30, alpha=0.8, edgecolor="white", linewidth=0.4, color=palette[0],
               label="样本得分")
    # 载荷向量：每个原始变量在 PC1/PC2 上的投影（箭头）
    loadings = eigvecs[:, :2]  # (n_vars, 2)
    scale = max(abs(pc1).max(), abs(pc2).max(), 1e-9) * 0.9
    # 显式对称轴范围：共线数据下 pc2 方差≈0 时，matplotlib 自动缩放会让
    # 数据→像素映射因子过大、文本坐标溢出 FT2Font（_set_transform 崩溃）。
    _lim = max(abs(pc1).max(), abs(pc2).max(), 1e-9) * 1.18
    ax.set_xlim(-_lim, _lim)
    ax.set_ylim(-_lim, _lim)
    for vi, (lx, ly) in enumerate(loadings):
        nm = str(cols[y_idx[vi]]) if vi < len(y_idx) and y_idx[vi] < len(cols) else f"V{vi + 1}"
        ax.annotate("", xy=(lx * scale, ly * scale), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="->", color=palette[2 % len(palette)],
                                    lw=1.6, alpha=0.85))
        ax.text(lx * scale * 1.06, ly * scale * 1.06, nm, fontsize=8,
                color=palette[2 % len(palette)], fontweight="bold")
    if names_i is not None:
        labels = [str(r[names_i]) if names_i < len(r) else "" for r in rows]
        for xi, yi, lab in zip(pc1, pc2, labels):
            if lab:
                ax.annotate(lab, (xi, yi), fontsize=6, alpha=0.75,
                            xytext=(3, 3), textcoords="offset points")
    ax.axhline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.axvline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.set_xlabel(f"PC1 ({var_ratio[0]:.1f}%)", fontsize=9)
    ax.set_ylabel(f"PC2 ({var_ratio[1]:.1f}%)", fontsize=9)
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _tsne(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """t-SNE 降维：y 多列标准化 → t-SNE（numpy 自实现，零新依赖）2D 投影 →
    names 标注；group 分组着色。对标 EasyShu PCA/t-SNE 高维数据降维可视化。"""
    from scipy.spatial.distance import cdist
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("t-SNE 需要至少 2 个数值列（y 多选）")
    names_i, group_i = _idx(config, "names"), _idx(config, "group")
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < 3:
        raise ValueError("t-SNE 需要至少 3 行样本")
    X = (mat - mat.mean(axis=0)) / (mat.std(axis=0) + 1e-9)
    n = X.shape[0]
    perplexity = max(2, min(int(config.get("perplexity", 15)), n - 1))
    # 高维相似度 P：对每个点高斯核（二分找 sigma 满足困惑度）→ 对称化 + 归一
    D = cdist(X, X, metric="euclidean")
    P = np.zeros((n, n))
    target = math.log(perplexity)
    for i in range(n):
        d = D[i]
        lo, hi = 1e-6, 1e6
        for _ in range(60):
            sig = math.sqrt((lo + hi) / 2)
            g = np.exp(-(d ** 2) / (2 * sig ** 2 + 1e-12))
            g[i] = 0.0
            s = g.sum()
            if s < 1e-12:
                break
            p = g / s
            ent = -np.sum(p * np.log(p + 1e-12))
            if ent > target:
                hi = (lo + hi) / 2
            else:
                lo = (lo + hi) / 2
        g = np.exp(-(d ** 2) / (2 * sig ** 2 + 1e-12))
        g[i] = 0.0
        s = g.sum()
        P[i] = g / s if s > 1e-12 else 0.0
    P = (P + P.T) / (2 * n)
    P = np.maximum(P, 1e-12)
    # 低维初始化：正态随机
    rng = np.random.default_rng(int(config.get("seed", 0)))
    Y = rng.normal(0, 1e-3, size=(n, 2))
    lr = float(config.get("lr", 100))
    momentum = 0.8
    vel = np.zeros((n, 2))
    n_iter = int(config.get("iter", 500))
    for it in range(n_iter):
        DY = Y[:, None, :] - Y[None, :, :]  # (n,n,2)
        q_un = 1.0 / (1.0 + np.sum(DY ** 2, axis=2))
        np.fill_diagonal(q_un, 0.0)
        Q = q_un / (q_un.sum() + 1e-12)
        PQ = P - Q
        grad = 4 * np.sum((PQ * q_un)[:, :, None] * DY, axis=1)  # 标准 t-SNE 梯度
        # 梯度裁剪防溢出
        gmax = 10.0
        grad = np.clip(grad, -gmax, gmax)
        if it < 250:
            momentum = 0.5
        else:
            momentum = 0.8
        vel = momentum * vel - lr * grad
        Y = Y + vel
        Y = Y - Y.mean(axis=0)
        # 防 NaN / 爆炸
        span = np.ptp(Y, axis=0).max()
        if span > 1e6 or not np.isfinite(Y).all():
            Y = rng.normal(0, 1e-3, size=(n, 2))
            vel = np.zeros((n, 2))
    palette = get_palette(theme, 12)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    if group_i is not None:
        groups = [str(r[group_i]) if group_i < len(r) else "" for r in rows]
        gset = sorted(set(groups))
        for gi, g in enumerate(gset):
            mask = [gg == g for gg in groups]
            ax.scatter(Y[mask, 0], Y[mask, 1], s=34, alpha=0.85, edgecolor="white",
                       linewidth=0.4, color=palette[gi % len(palette)], label=g)
        ax.legend(fontsize=8, frameon=False)
    else:
        ax.scatter(Y[:, 0], Y[:, 1], s=34, alpha=0.85, edgecolor="white", linewidth=0.4,
                   color=palette[0])
    if names_i is not None:
        labels = [str(r[names_i]) if names_i < len(r) else "" for r in rows]
        for (xi, yi), lab in zip(Y, labels):
            if lab:
                ax.annotate(lab, (xi, yi), fontsize=6, alpha=0.75,
                            xytext=(3, 3), textcoords="offset points")
    ax.set_xlabel("t-SNE 维度 1", fontsize=9)
    ax.set_ylabel("t-SNE 维度 2", fontsize=9)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _bic_aic(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """BIC/AIC 信息准则图：y 多列标准化 → 对 k=1..kmax 拟合 GMM（EM 自实现），
    计算 BIC/AIC 折线 + 误差标注，指示最佳聚类数。对标 EasyShu 聚类评估-BIC/AIC。"""
    from scipy.cluster.vq import kmeans2
    from scipy.stats import multivariate_normal
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("BIC/AIC 准则图需要至少 2 个数值列（y 多选）")
    kmax = max(2, min(int(config.get("k", 8)), len(rows) - 1))
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < 3:
        raise ValueError("BIC/AIC 准则图需要至少 3 行样本")
    X = (mat - mat.mean(axis=0)) / (mat.std(axis=0) + 1e-9)
    n, d = X.shape
    ks, bics, aics = [], [], []
    for k in range(1, kmax + 1):
        if k >= n:
            break
        if k == 1:
            means = X.mean(axis=0)[None, :]
            covs = np.array([np.cov(X.T, rowvar=True) + 1e-6 * np.eye(d)])
            pis = np.array([1.0])
            resp = np.ones((n, 1))
        else:
            centroids, init_labels = kmeans2(X, k, minit="points")
            means = centroids.astype(float)
            covs = np.zeros((k, d, d))
            for c in range(k):
                idxs = init_labels == c
                covs[c] = (np.cov(X[idxs].T, rowvar=True) + 1e-6 * np.eye(d)) if idxs.sum() > 1 else np.eye(d)
            pis = np.array([(init_labels == c).mean() + 1e-6 for c in range(k)])
            pis = pis / pis.sum()
            resp = np.zeros((n, k))
            loglik_prev = -np.inf
            for _ in range(120):
                for c in range(k):
                    resp[:, c] = pis[c] * multivariate_normal.pdf(X, mean=means[c], cov=covs[c])
                resp = resp / (resp.sum(axis=1, keepdims=True) + 1e-12)
                Nk = resp.sum(axis=0) + 1e-12
                means = (resp.T @ X) / Nk[:, None]
                for c in range(k):
                    diff = X - means[c]
                    covs[c] = ((resp[:, c][:, None] * diff).T @ diff) / Nk[c] + 1e-6 * np.eye(d)
                pis = Nk / n
                loglik = float(np.log(resp.sum(axis=1) + 1e-12).sum())
                if abs(loglik - loglik_prev) < 1e-6:
                    break
                loglik_prev = loglik
        resp = resp / (resp.sum(axis=1, keepdims=True) + 1e-12)
        loglik = float(np.log(resp.sum(axis=1) + 1e-12).sum())
        n_params = k * d + k * d * (d + 1) // 2 + (k - 1)
        bic = -2 * loglik + n_params * math.log(n)
        aic = -2 * loglik + 2 * n_params
        ks.append(k)
        bics.append(bic)
        aics.append(aic)
    best_bic = ks[bics.index(min(bics))]
    best_aic = ks[aics.index(min(aics))]
    palette = get_palette(theme, 4)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    ax.plot(ks, bics, marker="o", color=palette[0], linewidth=2, markersize=6, label="BIC")
    ax.plot(ks, aics, marker="s", color=palette[1], linewidth=2, markersize=6, label="AIC")
    ax.axvline(best_bic, color=palette[0], linestyle="--", linewidth=1.2, alpha=0.8)
    ax.axvline(best_aic, color=palette[1], linestyle="--", linewidth=1.2, alpha=0.8)
    ax.annotate(f"BIC 最优 K={best_bic}", (best_bic, bics[best_bic - 1]),
                textcoords="offset points", xytext=(6, -14), fontsize=8, color=palette[0])
    ax.annotate(f"AIC 最优 K={best_aic}", (best_aic, aics[best_aic - 1]),
                textcoords="offset points", xytext=(6, -14), fontsize=8, color=palette[1])
    ax.set_xlabel("聚类数 K", fontsize=9)
    ax.set_ylabel("信息准则值", fontsize=9)
    ax.set_xticks(ks)
    ax.legend(fontsize=8, frameon=False)
    ax.tick_params(labelsize=8)
    if title:
        ax.set_title(title, fontsize=12, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _dbscan(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """DBSCAN 密度聚类（numpy 自实现，零新依赖）：y 多列标准化 → 邻域半径 eps
    + min_samples 密度可达聚类 → 噪声点标灰 → PCA 投影散点着色。
    对标 EasyShu 聚类-DBSCAN 法（自动发现任意形状簇）。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("DBSCAN 需要至少 2 个数值列（y 多选）")
    names_i = _idx(config, "names")
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < 3:
        raise ValueError("DBSCAN 需要至少 3 行样本")
    X = (mat - mat.mean(axis=0)) / (mat.std(axis=0) + 1e-9)
    n = X.shape[0]
    eps = float(config.get("eps", 0.5))
    min_pts = max(2, int(config.get("min_samples", 5)))
    from scipy.spatial.distance import cdist
    D = cdist(X, X, metric="euclidean")
    neighbor = [set(np.where(D[i] <= eps)[0]) - {i} for i in range(n)]
    labels = [-1] * n  # -1 = 噪声
    cluster = 0
    for i in range(n):
        if labels[i] != -1:
            continue
        if len(neighbor[i]) < min_pts:
            continue
        # BFS 扩展
        labels[i] = cluster
        stack = list(neighbor[i])
        while stack:
            j = stack.pop()
            if labels[j] == -1:
                labels[j] = cluster
                if len(neighbor[j]) >= min_pts:
                    stack.extend(nn for nn in neighbor[j] if labels[nn] == -1)
        cluster += 1
    labels = np.array(labels)
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    cov = np.cov(X.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    scores = X @ eigvecs[:, ::-1][:, :2]
    palette = get_palette(theme, max(n_clusters, 1))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    for c in sorted(set(labels)):
        mask = labels == c
        if c == -1:
            ax.scatter(scores[mask, 0], scores[mask, 1], s=26, alpha=0.6,
                       color="#b0b0b0", edgecolor="white", linewidth=0.3, label="噪声")
        else:
            ax.scatter(scores[mask, 0], scores[mask, 1], s=32, alpha=0.85, edgecolor="white",
                       linewidth=0.4, color=palette[c % len(palette)], label=f"簇{c + 1}")
    if names_i is not None:
        labels_txt = [str(r[names_i]) if names_i < len(r) else "" for r in rows]
        for (xi, yi), lab in zip(scores, labels_txt):
            if lab:
                ax.annotate(lab, (xi, yi), fontsize=6, alpha=0.75,
                            xytext=(3, 3), textcoords="offset points")
    ax.axhline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.axvline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.set_xlabel("PC1", fontsize=9)
    ax.set_ylabel("PC2", fontsize=9)
    ax.legend(fontsize=8, frameon=False)
    ax.set_title((title or "") + (f"  ·  DBSCAN (eps={eps}, minPts={min_pts}) 簇数={n_clusters}"
                  if n_clusters else "  ·  未发现簇"), fontsize=11, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _mean_shift(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """均值漂移聚类（numpy 自实现，零新依赖）：y 多列标准化 → 高斯核均值漂移
    迭代收敛到模式点 → 合并相近模式分簇 → PCA 投影散点着色。
    对标 EasyShu 聚类-均值漂移法（无需预设 k，自动发现簇数）。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if len(y_idx) < 2:
        raise ValueError("均值漂移需要至少 2 个数值列（y 多选）")
    names_i = _idx(config, "names")
    mat = np.array([[v if v is not None else 0 for v in _num_col(rows, yi)]
                    for yi in y_idx]).T
    if mat.shape[0] < 3:
        raise ValueError("均值漂移需要至少 3 行样本")
    X = (mat - mat.mean(axis=0)) / (mat.std(axis=0) + 1e-9)
    n, d = X.shape
    bandwidth = float(config.get("bandwidth", 0.6))
    # 所有点作为种子，迭代均值漂移
    pts = X.copy()
    for _ in range(int(config.get("iter", 40))):
        D2 = np.sum((pts[:, None, :] - pts[None, :, :]) ** 2, axis=2)
        w = np.exp(-D2 / (2 * bandwidth ** 2 + 1e-12))
        pts = (w @ pts) / (w.sum(axis=1)[:, None] + 1e-12)
    # 合并相近模式点（阈值 = bandwidth）
    merged = []
    labels = [0] * n
    for i in range(n):
        assigned = -1
        for mi, m in enumerate(merged):
            if np.linalg.norm(pts[i] - m) < bandwidth * 0.6:
                assigned = mi
                break
        if assigned == -1:
            merged.append(pts[i].copy())
            assigned = len(merged) - 1
        labels[i] = assigned
    labels = np.array(labels)
    n_clusters = len(merged)
    cov = np.cov(X.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    scores = X @ eigvecs[:, ::-1][:, :2]
    palette = get_palette(theme, max(n_clusters, 1))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    for c in range(n_clusters):
        mask = labels == c
        ax.scatter(scores[mask, 0], scores[mask, 1], s=32, alpha=0.85, edgecolor="white",
                   linewidth=0.4, color=palette[c % len(palette)], label=f"簇{c + 1}")
        if mask.any():
            cen = scores[mask].mean(axis=0)
            ax.scatter(cen[0], cen[1], marker="*", s=150, edgecolor="k", linewidth=0.5,
                       color=palette[c % len(palette)], zorder=5)
    if names_i is not None:
        labels_txt = [str(r[names_i]) if names_i < len(r) else "" for r in rows]
        for (xi, yi), lab in zip(scores, labels_txt):
            if lab:
                ax.annotate(lab, (xi, yi), fontsize=6, alpha=0.75,
                            xytext=(3, 3), textcoords="offset points")
    ax.axhline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.axvline(0, color="#95a5a6", linewidth=0.7, alpha=0.6)
    ax.set_xlabel("PC1", fontsize=9)
    ax.set_ylabel("PC2", fontsize=9)
    ax.legend(fontsize=8, frameon=False)
    ax.set_title((title or "") + f"  ·  均值漂移 (bw={bandwidth}) 簇数={n_clusters}",
                 fontsize=11, pad=10)
    fig.tight_layout()
    return _fig_to_payload(fig)


# ---------------------------------------------------------------
# P15 新增：统计检验与质量分析（对标 EasyShu R 目录）
#   概率分布图形：QQ图 / PP图 / 经验累积分布 / 概率分布
#   质量分析SPC：运行图 / XmR控制图 / 均值-极差控制图 / 过程能力
#   分布与关系：山脊线图 / 棒棒图
# ---------------------------------------------------------------

def _norm_quantiles(n: int, p: float = 0.5) -> np.ndarray:
    """标准正态理论分位数（Blom 校正，对标 R qqnorm）。"""
    from scipy.stats import norm
    return norm.ppf([(i + 1 - p) / (n + 1 - 2 * p) for i in range(n)])


def _qq_plot(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """QQ 图（正态分位数-分位数图）：样本分位数 vs 标准正态理论分位数 + 参考线。
    对标 EasyShu R 概率分布图形·QQ 图。"""
    y_i = _idx(config, "y")
    if y_i is None:
        raise ValueError("QQ 图需要 y 字段映射")
    vals = np.array([v for v in _num_col(rows, y_i) if v is not None])
    if len(vals) < 4:
        raise ValueError("QQ 图需要至少 4 个数值")
    from scipy import stats as _st
    (osm, osr), (slope, intercept, _r) = _st.probplot(vals, dist="norm", fit=True)
    theoretical = _norm_quantiles(len(vals))
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    ax.scatter(theoretical, osr, s=28, alpha=0.85, edgecolor="white", linewidth=0.4,
               color=palette[0], label="样本")
    xs = np.linspace(theoretical.min(), theoretical.max(), 50)
    ax.plot(xs, intercept + slope * xs, color="#e74c3c", linewidth=1.6, label="正态参考线")
    ax.set_xlabel("理论分位数（标准正态）", fontsize=9)
    ax.set_ylabel("样本分位数", fontsize=9)
    ax.legend(fontsize=8, frameon=False)
    r, _ = _st.pearsonr(theoretical, np.sort(vals))
    ax.set_title((title or "") + f"  ·  QQ 图 (r={r:.3f})", fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _pp_plot(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """PP 图（概率-概率图）：样本经验累积概率 vs 理论正态累积概率 + 对角线。
    对标 EasyShu R 概率分布图形·PP 图。"""
    y_i = _idx(config, "y")
    if y_i is None:
        raise ValueError("PP 图需要 y 字段映射")
    vals = np.array([v for v in _num_col(rows, y_i) if v is not None])
    if len(vals) < 4:
        raise ValueError("PP 图需要至少 4 个数值")
    from scipy.stats import norm
    mu, sigma = vals.mean(), vals.std(ddof=1)
    sort_v = np.sort(vals)
    n = len(sort_v)
    emp = np.array([(i + 1) / (n + 1) for i in range(n)])  # 经验累积概率
    theo = norm.cdf(sort_v, loc=mu, scale=sigma)
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    ax.scatter(theo, emp, s=28, alpha=0.85, edgecolor="white", linewidth=0.4,
               color=palette[0], label="样本")
    ax.plot([0, 1], [0, 1], color="#e74c3c", linewidth=1.6, label="对角线")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("理论累积概率（正态）", fontsize=9)
    ax.set_ylabel("经验累积概率", fontsize=9)
    ax.legend(fontsize=8, frameon=False)
    ax.set_title((title or "") + "  ·  PP 图", fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _ecdf(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """经验累积分布图（ECDF）：样本阶梯 ECDF vs 理论正态 CDF 叠加。
    对标 EasyShu R 概率分布图形·经验累积分布图。"""
    y_i = _idx(config, "y")
    if y_i is None:
        raise ValueError("经验累积分布图需要 y 字段映射")
    vals = np.array([v for v in _num_col(rows, y_i) if v is not None])
    if len(vals) < 2:
        raise ValueError("经验累积分布图需要至少 2 个数值")
    from scipy.stats import norm
    mu, sigma = vals.mean(), vals.std(ddof=1)
    sort_v = np.sort(vals)
    n = len(sort_v)
    y = np.arange(1, n + 1) / n
    x = np.linspace(sort_v.min(), sort_v.max(), 200)
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    ax.step(sort_v, y, where="post", color=palette[0], linewidth=1.8, label="经验 ECDF")
    ax.plot(x, norm.cdf(x, mu, sigma), color="#e74c3c", linewidth=1.6,
            linestyle="--", label=f"正态 CDF (σ={sigma:.2f})")
    ax.set_xlabel("值", fontsize=9)
    ax.set_ylabel("累积概率", fontsize=9)
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=8, frameon=False)
    ax.set_title((title or "") + "  ·  经验累积分布", fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _prob_dist(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """概率分布图：多组数值列的核密度 + 正态拟合曲线对比（可重叠）。
    对标 EasyShu R 概率分布图形·概率分布图（多图重叠）。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if not y_idx:
        raise ValueError("概率分布图需要 y 字段映射")
    from scipy.stats import norm
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    names = []
    for k, yi in enumerate(y_idx):
        vals = [v for v in _num_col(rows, yi) if v is not None]
        name = str(cols[yi]) if yi < len(cols) else f"列{yi}"
        names.append(name)
        if len(vals) < 2:
            continue
        mu, sigma = np.mean(vals), np.std(vals, ddof=1)
        xs = np.linspace(min(vals), max(vals), 200)
        from scipy.stats import gaussian_kde
        kde = gaussian_kde(vals)
        ax.plot(xs, kde(xs), color=palette[k % len(palette)], linewidth=1.8, label=f"{name}·KDE")
        if sigma > 1e-9:
            ax.plot(xs, norm.pdf(xs, mu, sigma), color=palette[k % len(palette)],
                    linewidth=1.1, linestyle="--", alpha=0.85, label=f"{name}·正态")
    ax.set_xlabel("值", fontsize=9)
    ax.set_ylabel("密度", fontsize=9)
    if names:
        ax.legend(fontsize=8, frameon=False)
    ax.set_title((title or "") + "  ·  概率分布", fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _control_limits(vals: np.ndarray) -> tuple:
    """运行图控制限：中心线=均值，UCL/LCL=均值±3σ。"""
    mu = np.mean(vals)
    sigma = np.std(vals, ddof=1)
    return mu, mu + 3 * sigma, mu - 3 * sigma


def _run_chart(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """运行图（单值）：时序数值 + 中心线（均值）+ 上下控制限（±3σ），越限点标红。
    对标 EasyShu R 质量分析SPC·运行图（单值）。"""
    y_i = _idx(config, "y")
    if y_i is None:
        raise ValueError("运行图需要 y 字段映射")
    vals = np.array([v for v in _num_col(rows, y_i) if v is not None])
    if len(vals) < 4:
        raise ValueError("运行图需要至少 4 个数值")
    mu, ucl, lcl = _control_limits(vals)
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    x = np.arange(len(vals))
    ax.plot(x, vals, color=palette[0], linewidth=1.6, marker="o", markersize=4, label="单值")
    out = np.where((vals > ucl) | (vals < lcl))[0]
    if len(out):
        ax.scatter(out, vals[out], color="#e74c3c", s=60, zorder=5,
                   edgecolor="white", linewidth=0.6, label="越限")
    ax.axhline(mu, color="#2c3e50", linewidth=1.2, linestyle="--", label=f"CL={mu:.2f}")
    ax.axhline(ucl, color="#e74c3c", linewidth=0.9, linestyle=":", label=f"UCL={ucl:.2f}")
    ax.axhline(lcl, color="#e74c3c", linewidth=0.9, linestyle=":", label=f"LCL={lcl:.2f}")
    ax.set_xlabel("样本序号", fontsize=9)
    ax.set_ylabel(str(cols[y_i]) if y_i < len(cols) else "值", fontsize=9)
    ax.legend(fontsize=7, frameon=False)
    ax.set_title((title or "") + "  ·  运行图", fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _xmr_chart(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """XmR 控制图：上=单值图（I 图），下=移动极差图（MR 图），双面板。
    对标 EasyShu R 质量分析SPC·XmR-mR 单值-移动极差图。"""
    y_i = _idx(config, "y")
    if y_i is None:
        raise ValueError("XmR 控制图需要 y 字段映射")
    vals = np.array([v for v in _num_col(rows, y_i) if v is not None])
    if len(vals) < 4:
        raise ValueError("XmR 控制图需要至少 4 个数值")
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(width / dpi, height / dpi),
                                   dpi=dpi, sharex=True, gridspec_kw={"height_ratios": [2, 1], "hspace": 0.35})
    for ax in (ax1, ax2):
        _style_ax(ax, bg, grid=True)
    x = np.arange(len(vals))
    mu = np.mean(vals)
    mrs = np.abs(np.diff(vals))
    mr_bar = np.mean(mrs)
    d2 = 1.128  # 常数（n=2 移动极差）
    sigma_est = mr_bar / d2
    ucl_x, lcl_x = mu + 3 * sigma_est, mu - 3 * sigma_est
    ucl_mr = mr_bar * 3.267  # D4 (n=2)
    ax1.plot(x, vals, color=palette[0], linewidth=1.5, marker="o", markersize=3.5)
    ax1.axhline(mu, color="#2c3e50", linewidth=1.1, linestyle="--")
    ax1.axhline(ucl_x, color="#e74c3c", linewidth=0.9, linestyle=":")
    ax1.axhline(lcl_x, color="#e74c3c", linewidth=0.9, linestyle=":")
    ax1.set_ylabel("单值 (I)", fontsize=9)
    ax1.set_title((title or "") + "  ·  XmR 控制图", fontsize=11, pad=8)
    ax2.plot(x[1:], mrs, color=palette[0], linewidth=1.4, marker="s", markersize=3.5)
    ax2.axhline(mr_bar, color="#2c3e50", linewidth=1.1, linestyle="--")
    ax2.axhline(ucl_mr, color="#e74c3c", linewidth=0.9, linestyle=":")
    ax2.set_ylabel("移动极差 (MR)", fontsize=9)
    ax2.set_xlabel("样本序号", fontsize=9)
    for ax, u in ((ax1, ucl_x), (ax2, ucl_mr)):
        ax.text(len(x) * 0.995, u, f"UCL={u:.2f}", fontsize=6, ha="right", va="bottom", color="#c0392b")
    ax1.tick_params(axis="y", labelsize=8)
    ax2.tick_params(axis="y", labelsize=8)
    ax2.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _xbar_r_chart(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """均值-极差控制图（xBar-R，子组数据）：每组一行，y=数值列，group=子组列。
    对标 EasyShu R 质量分析SPC·均值-极差控制图。"""
    y_i = _idx(config, "y")
    g_i = _idx(config, "group")
    if y_i is None:
        raise ValueError("均值-极差控制图需要 y 字段映射")
    if g_i is None:
        raise ValueError("均值-极差控制图需要 group 子组字段映射")
    groups: dict = {}
    for r in rows:
        gk = str(r[g_i] if g_i < len(r) else "")
        v = _num(r[y_i] if y_i < len(r) else None)
        if v is not None:
            groups.setdefault(gk, []).append(v)
    if len(groups) < 4:
        raise ValueError("均值-极差控制图需要至少 4 个子组")
    gkeys = sorted(groups, key=lambda k: (len(groups[k]), k), reverse=True)
    means = np.array([np.mean(groups[k]) for k in gkeys])
    ranges = np.array([np.max(groups[k]) - np.min(groups[k]) for k in gkeys])
    m = np.mean(means)
    rbar = np.mean(ranges)
    # n 取平均子组大小；A2/D3/D4 表
    avg_n = max(2, int(round(np.mean([len(groups[k]) for k in gkeys]))))
    A2 = {2: 1.880, 3: 1.023, 4: 0.729, 5: 0.577, 6: 0.483, 7: 0.419, 8: 0.373, 9: 0.337, 10: 0.308}.get(avg_n, 0.308)
    D4 = {2: 3.267, 3: 2.574, 4: 2.282, 5: 2.114, 6: 2.004, 7: 1.924, 8: 1.864, 9: 1.816, 10: 1.777}.get(avg_n, 1.777)
    D3 = 0.0 if avg_n <= 6 else {7: 0.076, 8: 0.136, 9: 0.184, 10: 0.223}.get(avg_n, 0.184)
    ucl_x, lcl_x = m + A2 * rbar, m - A2 * rbar
    ucl_r, lcl_r = D4 * rbar, D3 * rbar
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(width / dpi, height / dpi),
                                   dpi=dpi, sharex=True, gridspec_kw={"height_ratios": [2, 1], "hspace": 0.35})
    for ax in (ax1, ax2):
        _style_ax(ax, bg, grid=True)
    x = np.arange(len(gkeys))
    ax1.plot(x, means, color=palette[0], linewidth=1.5, marker="o", markersize=4)
    ax1.axhline(m, color="#2c3e50", linewidth=1.1, linestyle="--")
    ax1.axhline(ucl_x, color="#e74c3c", linewidth=0.9, linestyle=":")
    ax1.axhline(lcl_x, color="#e74c3c", linewidth=0.9, linestyle=":")
    ax1.set_ylabel("子组均值", fontsize=9)
    ax1.set_title((title or "") + f"  ·  均值-极差控制图 (n≈{avg_n})", fontsize=11, pad=8)
    ax2.plot(x, ranges, color=palette[0], linewidth=1.4, marker="s", markersize=4)
    ax2.axhline(rbar, color="#2c3e50", linewidth=1.1, linestyle="--")
    ax2.axhline(ucl_r, color="#e74c3c", linewidth=0.9, linestyle=":")
    ax2.set_ylabel("子组极差", fontsize=9)
    ax2.set_xlabel("子组", fontsize=9)
    if len(gkeys) <= 12:
        ax2.set_xticks(x)
        ax2.set_xticklabels(gkeys, fontsize=7, rotation=30, ha="right")
    ax1.tick_params(axis="y", labelsize=8)
    ax2.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _capability(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """过程能力分析：直方图 + 正态拟合曲线 + 规格限（value=USL、names=LSL 可选）+ Cp/Cpk。
    对标 EasyShu R 质量分析SPC·能力分析（直方图）。"""
    y_i = _idx(config, "y")
    if y_i is None:
        raise ValueError("过程能力分析需要 y 字段映射")
    vals = np.array([v for v in _num_col(rows, y_i) if v is not None])
    if len(vals) < 5:
        raise ValueError("过程能力分析需要至少 5 个数值")
    usl_i = _idx(config, "value")
    lsl_i = _idx(config, "names")
    usl = np.mean([v for v in _num_col(rows, usl_i) if v is not None]) if usl_i is not None else None
    lsl = np.mean([v for v in _num_col(rows, lsl_i) if v is not None]) if lsl_i is not None else None
    from scipy.stats import norm
    mu, sigma = np.mean(vals), np.std(vals, ddof=1)
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    ax.hist(vals, bins=int(config.get("bins", 20)), density=True, color=palette[0], alpha=0.75,
            edgecolor="white")
    xs = np.linspace(vals.min(), vals.max(), 200)
    ax.plot(xs, norm.pdf(xs, mu, sigma), color="#e74c3c", linewidth=2, label=f"正态 (μ={mu:.2f}, σ={sigma:.2f})")
    notes = []
    if usl is not None:
        ax.axvline(usl, color="#c0392b", linewidth=1.4, linestyle="--", label=f"USL={usl:.2f}")
    if lsl is not None:
        ax.axvline(lsl, color="#c0392b", linewidth=1.4, linestyle="--", label=f"LSL={lsl:.2f}")
    if usl is not None and lsl is not None and sigma > 1e-9:
        cp = (usl - lsl) / (6 * sigma)
        cpk = min((usl - mu), (mu - lsl)) / (3 * sigma)
        notes.append(f"Cp={cp:.2f}  Cpk={cpk:.2f}")
    ax.set_xlabel(str(cols[y_i]) if y_i < len(cols) else "值", fontsize=9)
    ax.set_ylabel("概率密度", fontsize=9)
    ax.legend(fontsize=8, frameon=False)
    ax.set_title((title or "") + "  ·  过程能力" + (f"  ({'  '.join(notes)})" if notes else ""),
                 fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _ridgeline(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """山脊线图（Ridge Plot / joyplot）：多组数值列核密度沿 Y 轴堆叠错开。
    对标 EasyShu R 第三方包应用·ggridges 山脊线图。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if not y_idx:
        raise ValueError("山脊线图需要 y 字段映射")
    from scipy.stats import gaussian_kde
    palette = get_palette(theme, len(y_idx))
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=False)
    names = []
    xmin = xmax = None
    for k, yi in enumerate(y_idx):
        vals = [v for v in _num_col(rows, yi) if v is not None]
        name = str(cols[yi]) if yi < len(cols) else f"列{yi}"
        names.append(name)
        if len(vals) < 2:
            continue
        kde = gaussian_kde(vals)
        xs = np.linspace(min(vals), max(vals), 200)
        xmin = min(xmin, xs.min()) if xmin is not None else xs.min()
        xmax = max(xmax, xs.max()) if xmax is not None else xs.max()
        base = k
        ax.plot(xs, kde(xs) * 0.5 + base, color=palette[k % len(palette)], linewidth=1.5)
        ax.fill_between(xs, base, kde(xs) * 0.5 + base, color=palette[k % len(palette)], alpha=0.28)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names, fontsize=9)
    ax.set_xlabel("值", fontsize=9)
    if xmin is not None:
        ax.set_xlim(xmin, xmax)
    ax.set_title((title or "") + "  ·  山脊线图", fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)


def _lollipop(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """棒棒图（Lollipop）：类别 x + 数值 y，点+竖线，数值标签。
    对标 EasyShu R r-graph-gallery 作品集·棒棒图。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("棒棒图需要 x 与 y 字段映射")
    labels = [str(r[x_i] if x_i < len(r) else "") for r in rows]
    vals = [v for v in _num_col(rows, y_i)]
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    x = np.arange(len(vals))
    ax.vlines(x, 0, vals, color="#95a5a6", linewidth=1.4)
    ax.scatter(x, vals, s=70, color=palette[0], edgecolor="white", linewidth=0.5, zorder=3)
    show_values = bool(config.get("show_values", True))
    if show_values:
        for xi, vi in zip(x, vals):
            if vi is not None:
                ax.annotate(f"{vi:g}", (xi, vi), fontsize=6.5, ha="center",
                            xytext=(0, 4), textcoords="offset points", alpha=0.85)
    ax.axhline(0, color="#bdc3c7", linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8, rotation=30, ha="right")
    ax.set_ylabel(str(cols[y_i]) if y_i < len(cols) else "值", fontsize=9)
    ax.set_title((title or "") + "  ·  棒棒图", fontsize=11, pad=10)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)

# ---------------------------------------------------------------
# P17 新增：EasyShu R 作品集 + 第三方包应用（平行坐标/哑铃/洛伦兹/边际分布/六边形/等高线/ROC/森林图）
# ---------------------------------------------------------------

def _parallel_coords(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """平行坐标图：多列数值归一化后沿各轴连线，展示高维样本轨迹。
    对标 EasyShu R r-graph-gallery·Parallel coordinates chart。"""
    y_idx = config.get("y", [])
    if isinstance(y_idx, int):
        y_idx = [y_idx]
    y_idx = [int(i) for i in y_idx]
    if not y_idx:
        raise ValueError("平行坐标图需要 y 字段映射（多列）")
    # 提取每列数值（允许缺失 → 断线）
    mats = []
    for yi in y_idx:
        mats.append([_num(r[yi] if yi < len(r) else None) for r in rows])
    valid = [i for i in range(len(rows)) if all(m[i] is not None for m in mats)]
    if len(valid) < 2:
        raise ValueError("平行坐标图需要至少 2 行完整样本")
    norm = []
    for m in mats:
        vs = np.array([m[i] for i in valid], dtype=float)
        mn, mx = vs.min(), vs.max()
        norm.append((vs - mn) / (mx - mn) if mx - mn > 1e-12 else np.zeros_like(vs))
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=False)
    k = len(y_idx)
    x_pos = np.arange(k)
    cmap = plt.get_cmap("viridis" if theme not in ("minimal",) else "plasma")
    for j in range(len(valid)):
        color = cmap(0.15 + 0.7 * j / max(1, len(valid) - 1))
        ax.plot(x_pos, [norm[col][j] for col in range(k)], color=color,
                linewidth=0.7, alpha=0.55)
    ax.set_xticks(x_pos)
    ax.set_xticklabels([str(cols[yi]) if yi < len(cols) else f"列{yi}" for yi in y_idx],
                       fontsize=8, rotation=30, ha="right")
    ax.set_ylim(-0.05, 1.05)
    ax.set_yticks([])
    ax.set_title((title or "") + "  ·  平行坐标图", fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _dumbbell(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """哑铃图：每个类别两个端点（left/right）连点成线，直观对比两点变化。
    对标 EasyShu R r-graph-gallery·dumbbell 哑铃图。"""
    n_i = _idx(config, "names")
    l_i = _idx(config, "left")
    r_i = _idx(config, "right")
    if l_i is None or r_i is None:
        raise ValueError("哑铃图需要 left 与 right 字段映射")
    labels = [str(r[n_i] if (n_i is not None and n_i < len(r)) else f"项{i}") for i, r in enumerate(rows)]
    lv = np.array([v for v in _num_col(rows, l_i) if v is not None])
    rv = np.array([v for v in _num_col(rows, r_i) if v is not None])
    n = min(len(labels), len(lv), len(rv))
    if n < 1:
        raise ValueError("哑铃图需要至少 1 组数值")
    lv, rv, labels = lv[:n], rv[:n], labels[:n]
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    ypos = np.arange(n)[::-1]
    ax.hlines(ypos, lv, rv, color="#95a5a6", linewidth=1.4)
    ax.scatter(lv, ypos, s=46, color=palette[0], edgecolor="white", linewidth=0.5, label="左端点")
    ax.scatter(rv, ypos, s=46, color="#e74c3c", edgecolor="white", linewidth=0.5, label="右端点")
    ax.set_yticks(ypos)
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel(str(cols[l_i]) + " → " + str(cols[r_i]), fontsize=9)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    ax.set_title((title or "") + "  ·  哑铃图", fontsize=11, pad=10)
    ax.tick_params(axis="y", labelsize=8)
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _lorenz(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """洛伦兹曲线：累计占比曲线 vs 完全平等对角线，标注基尼系数 Gini。
    对标 EasyShu R 第三方包应用·洛伦兹曲线图。"""
    y_i = _idx(config, "y")
    if y_i is None:
        raise ValueError("洛伦兹曲线需要 y 字段映射")
    vals = np.array([v for v in _num_col(rows, y_i) if v is not None])
    if len(vals) < 2 or vals.sum() <= 0:
        raise ValueError("洛伦兹曲线需要至少 2 个正数值")
    s = np.sort(vals)
    cum = np.cumsum(s) / s.sum()
    x = np.concatenate([[0.0], np.arange(1, len(cum) + 1) / len(cum)])
    y = np.concatenate([[0.0], cum])
    # Gini = 1 - 2 * (曲线下面积)
    gini = 1.0 - 2.0 * np.trapezoid(y, x)
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    ax.plot([0, 1], [0, 1], color="#95a5a6", linestyle="--", linewidth=1.0, label="完全平等线")
    ax.plot(x, y, color=palette[0], linewidth=1.8, label="洛伦兹曲线")
    ax.fill_between(x, y, x, color=palette[0], alpha=0.15)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("人口/样本累计占比", fontsize=9)
    ax.set_ylabel("累计占比", fontsize=9)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    ax.set_title((title or "") + f"  ·  洛伦兹曲线 (Gini={gini:.3f})", fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _marginal_scatter(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """边际分布散点图：主图散点 + 上/右边缘直方图（marginal histogram）。
    对标 EasyShu R r-graph-gallery·带边际分布散点图。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("边际分布散点图需要 x 与 y 字段映射")
    pairs = []
    for r in rows:
        xv = _num(r[x_i] if x_i < len(r) else None)
        yv = _num(r[y_i] if y_i < len(r) else None)
        if xv is not None and yv is not None:
            pairs.append((xv, yv))
    if len(pairs) < 3:
        raise ValueError("边际分布散点图需要至少 3 个数据点")
    xs = np.array([p[0] for p in pairs])
    ys = np.array([p[1] for p in pairs])
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi)
    gs = fig.add_gridspec(2, 2, width_ratios=[3, 1], height_ratios=[1, 3], wspace=0.06, hspace=0.06)
    ax = fig.add_subplot(gs[1, 0])
    axt = fig.add_subplot(gs[0, 0], sharex=ax)
    axr = fig.add_subplot(gs[1, 1], sharey=ax)
    for a in (ax, axt, axr):
        _style_ax(a, bg, grid=False)
    ax.scatter(xs, ys, s=22, alpha=0.75, color=palette[0], edgecolor="white", linewidth=0.3)
    axt.hist(xs, bins=18, color=palette[0], alpha=0.7, edgecolor="white")
    axt.tick_params(axis="x", labelbottom=False)
    axr.hist(ys, bins=18, orientation="horizontal", color=palette[0], alpha=0.7, edgecolor="white")
    axr.tick_params(axis="y", labelleft=False)
    ax.set_xlabel(str(cols[x_i]) if x_i < len(cols) else "x", fontsize=9)
    ax.set_ylabel(str(cols[y_i]) if y_i < len(cols) else "y", fontsize=9)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.suptitle((title or "") + "  ·  边际分布散点图", fontsize=11, y=0.98)
    return _fig_to_payload(fig)

def _hexbin(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """六边形密度图（hexbin）：x/y 散点密度 → 六边形分箱着色 + colorbar。
    对标 EasyShu R r-graph-gallery·六边形二维核密度图。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("六边形密度图需要 x 与 y 字段映射")
    pairs = []
    for r in rows:
        xv = _num(r[x_i] if x_i < len(r) else None)
        yv = _num(r[y_i] if y_i < len(r) else None)
        if xv is not None and yv is not None:
            pairs.append((xv, yv))
    if len(pairs) < 5:
        raise ValueError("六边形密度图需要至少 5 个数据点")
    xs = np.array([p[0] for p in pairs])
    ys = np.array([p[1] for p in pairs])
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=False)
    hb = ax.hexbin(xs, ys, gridsize=24, cmap="viridis", mincnt=1,
                   edgecolors="white", linewidth=0.2)
    cb = fig.colorbar(hb, ax=ax, fraction=0.046, pad=0.03)
    cb.set_label("频数", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    ax.set_xlabel(str(cols[x_i]) if x_i < len(cols) else "x", fontsize=9)
    ax.set_ylabel(str(cols[y_i]) if y_i < len(cols) else "y", fontsize=9)
    ax.set_title((title or "") + "  ·  六边形密度图", fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _contour_density(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """等高线二维密度图：gaussian_kde 二维核密度 → 等高线 + 填充 + 散点。
    对标 EasyShu R r-graph-gallery·等高线二维核密度估计图。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    if x_i is None or y_i is None:
        raise ValueError("等高线二维密度图需要 x 与 y 字段映射")
    pairs = []
    for r in rows:
        xv = _num(r[x_i] if x_i < len(r) else None)
        yv = _num(r[y_i] if y_i < len(r) else None)
        if xv is not None and yv is not None:
            pairs.append((xv, yv))
    if len(pairs) < 5:
        raise ValueError("等高线二维密度图需要至少 5 个数据点")
    xs = np.array([p[0] for p in pairs])
    ys = np.array([p[1] for p in pairs])
    from scipy.stats import gaussian_kde
    try:
        kde = gaussian_kde(np.vstack([xs, ys]))
    except Exception:
        raise ValueError("等高线二维密度图无法估计密度（数据可能退化）")
    xmin, xmax = xs.min(), xs.max()
    ymin, ymax = ys.min(), ys.max()
    padx, pady = (xmax - xmin) * 0.1 + 1e-9, (ymax - ymin) * 0.1 + 1e-9
    gx, gy = np.mgrid[xmin - padx:xmax + padx:80j, ymin - pady:ymax + pady:80j]
    dens = kde(np.vstack([gx.ravel(), gy.ravel()])).reshape(gx.shape)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=False)
    cf = ax.contourf(gx, gy, dens, levels=12, cmap="viridis", alpha=0.7)
    ax.contour(gx, gy, dens, levels=8, colors="k", linewidths=0.4, alpha=0.5)
    ax.scatter(xs, ys, s=14, color="white", edgecolor="#34495e", linewidth=0.3, zorder=3, alpha=0.8)
    cb = fig.colorbar(cf, ax=ax, fraction=0.046, pad=0.03)
    cb.set_label("密度", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    ax.set_xlabel(str(cols[x_i]) if x_i < len(cols) else "x", fontsize=9)
    ax.set_ylabel(str(cols[y_i]) if y_i < len(cols) else "y", fontsize=9)
    ax.set_title((title or "") + "  ·  等高线二维密度图", fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _roc_curve(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """ROC 曲线：y=真实标签（0/1 或 True/False）+ value=预测概率/得分，画 TPR-FPR 曲线 + AUC。
    对标 EasyShu R 第三方包应用·plotROC_ROC曲线图。"""
    y_i = _idx(config, "y")
    v_i = _idx(config, "value")
    if y_i is None or v_i is None:
        raise ValueError("ROC 曲线需要 y（真实标签）与 value（预测概率）字段映射")
    pairs = []
    for r in rows:
        yv = _num(r[y_i] if y_i < len(r) else None)
        vv = _num(r[v_i] if v_i < len(r) else None)
        if yv is not None and vv is not None:
            pairs.append((yv, vv))
    if len(pairs) < 5:
        raise ValueError("ROC 曲线需要至少 5 个样本")
    labels = np.array([1.0 if p[0] > 0.5 else 0.0 for p in pairs])
    scores = np.array([p[1] for p in pairs])
    if labels.sum() == 0 or labels.sum() == len(labels):
        raise ValueError("ROC 曲线需要真实标签同时包含正例与负例")
    # 按阈值扫描 TPR/FPR
    ths = np.unique(np.concatenate([[scores.min() - 1], scores, [scores.max() + 1]]))
    tpr, fpr = [], []
    for t in ths:
        pred = (scores >= t).astype(float)
        tp = float(((pred == 1) & (labels == 1)).sum())
        fn = float(((pred == 0) & (labels == 1)).sum())
        fp = float(((pred == 1) & (labels == 0)).sum())
        tn = float(((pred == 0) & (labels == 0)).sum())
        tpr.append(tp / (tp + fn) if (tp + fn) > 0 else 0.0)
        fpr.append(fp / (fp + tn) if (fp + tn) > 0 else 0.0)
    order = np.argsort(ths)
    fpr = np.array(fpr)[order]
    tpr = np.array(tpr)[order]
    auc = np.trapezoid(tpr, fpr)
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=True)
    ax.plot([0, 1], [0, 1], color="#95a5a6", linestyle="--", linewidth=1.0, label="随机基线")
    ax.plot(fpr, tpr, color=palette[0], linewidth=1.8, label=f"ROC (AUC={auc:.3f})")
    ax.fill_between(fpr, tpr, alpha=0.10, color=palette[0])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("假正率 FPR", fontsize=9)
    ax.set_ylabel("真正率 TPR", fontsize=9)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    ax.set_title((title or "") + "  ·  ROC 曲线", fontsize=11, pad=10)
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)

def _forest_plot(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """森林图：names=亚组标签 + y=点估计 + value=下限 + err=上限，误差棒 + 零线参考。
    对标 EasyShu R FigureYa系列·forestploter 森林图_亚组分析。"""
    n_i = _idx(config, "names")
    y_i = _idx(config, "y")
    lo_i = _idx(config, "value")
    hi_i = _idx(config, "err")
    if y_i is None or lo_i is None or hi_i is None:
        raise ValueError("森林图需要 y（点估计）、value（下限）、err（上限）字段映射")
    labels = [str(r[n_i] if (n_i is not None and n_i < len(r)) else f"项{i}") for i, r in enumerate(rows)]
    est = np.array([v for v in _num_col(rows, y_i) if v is not None])
    lo = np.array([v for v in _num_col(rows, lo_i) if v is not None])
    hi = np.array([v for v in _num_col(rows, hi_i) if v is not None])
    n = min(len(labels), len(est), len(lo), len(hi))
    if n < 1:
        raise ValueError("森林图需要至少 1 组数据")
    est, lo, hi, labels = est[:n], lo[:n], hi[:n], labels[:n]
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, ax = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi)
    _style_ax(ax, bg, grid=False)
    ypos = np.arange(n)[::-1]
    for yi, l, h in zip(ypos, lo, hi):
        ax.plot([l, h], [yi, yi], color="#95a5a6", linewidth=1.3, zorder=1)
    ax.scatter(est, ypos, s=38, color=palette[0], edgecolor="white", linewidth=0.5, zorder=3)
    # 零线（效应量为 0 / 比值比 1 附近自动适配）
    span = float(np.max(hi) - np.min(lo))
    if span > 0:
        ref = 0.0
        if ref > np.min(lo) - span * 0.1 and ref < np.max(hi) + span * 0.1:
            ax.axvline(ref, color="#2c3e50", linestyle="--", linewidth=1.0, alpha=0.6)
    ax.set_yticks(ypos)
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel(str(cols[y_i]) if y_i < len(cols) else "点估计 (95% CI)", fontsize=9)
    ax.set_title((title or "") + "  ·  森林图", fontsize=11, pad=10)
    ax.tick_params(axis="y", labelsize=8)
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    return _fig_to_payload(fig)
