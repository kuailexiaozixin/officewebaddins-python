"""VizExcel 图表引擎包 —— 统一渲染入口。

前端 POST /api/chart {chart_type, data, config} → 根据类型注册表选择引擎渲染。
"""
from __future__ import annotations

from . import mpl_engine, echarts_engine, theme
from .base import CHART_TYPES, chart_list, get_chart_type


def render_chart(chart_type: str, data: dict, config: dict) -> dict:
    meta = get_chart_type(chart_type)
    if meta is None:
        raise ValueError(f"未知图表类型: {chart_type}")
    theme_name = config.get("theme", "ggplot2")
    engine = meta["engine"]
    if engine == "mpl":
        return mpl_engine.render(chart_type, data, config, theme_name)
    if engine == "echarts":
        return echarts_engine.render(chart_type, data, config, theme_name)
    raise ValueError(f"未知引擎: {engine}")


__all__ = [
    "render_chart", "chart_list", "get_chart_type", "CHART_TYPES",
    "mpl_engine", "echarts_engine", "theme",
]
