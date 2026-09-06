"""VizExcel 主题系统 —— 14 种颜色主题（对齐 EasyShu ColorTheme）+ 背景风格。

来源：C:\\Users\\贺新\\AppData\\Roaming\\EasyShu\\ColorTheme\\*.xml（srgbClr accent1-6）
matplotlib 与 ECharts 双引擎共享同一调色板。
"""
from __future__ import annotations

import matplotlib.colors as mcolors
from cycler import cycler

# --- 14 种主题：EasyShu 实证配色（每主题 6 色） ---
THEMES: dict[str, list[str]] = {
    "ggplot2": ["#F8766D", "#B79F00", "#00BA38", "#00BFC4", "#619CFF", "#F564E3"],
    "Set1": ["#E41A1C", "#377EB8", "#4DAF4A", "#984EA3", "#FF7700", "#FFFF33"],
    "Set2": ["#66C2A5", "#FC8D62", "#8DA0CB", "#E78AC3", "#A6D854", "#FFD92F"],
    "Set3": ["#8DD3C7", "#FFFFB3", "#BEBADA", "#FB8072", "#80B1D3", "#FDB462"],
    "Paired": ["#A6CEE3", "#1F78B4", "#B2DF8A", "#33A02C", "#FB9A99", "#E31A1C"],
    "Dark2": ["#1B9E77", "#D95F02", "#7570B3", "#E7298A", "#66A61E", "#E6AB02"],
    "Accent": ["#7FC97F", "#BEAED4", "#FDC086", "#FFFF99", "#386CB0", "#F0027F"],
    "华尔街日报1": ["#0099DC", "#EF3942", "#EEC73D", "#E29420", "#64BC52", "#BC2C78"],
    "华尔街日报2": ["#C6322B", "#016392", "#078053", "#BE9C2E", "#FB781B", "#742A77"],
    "华尔街日报3": ["#C6322B", "#ECB8AA", "#016392", "#AABDC9", "#078053", "#AECBAD"],
    "商业周刊1": ["#02ACF4", "#CDDA29", "#FC8619", "#E41E26", "#00A652", "#E30D84"],
    "商业周刊2": ["#02ACF4", "#61CFFF", "#CDDA29", "#E2E97F", "#FC8619", "#FFB573"],
    "经济学人1": ["#618FA1", "#0B4B62", "#7FD2F3", "#01A3DB", "#81BEC0", "#008780"],
    "经济学人2": ["#00516C", "#04A2D9", "#EAA204", "#E7482D", "#9278AC", "#008982"],
}

# 主题顺序（前端展示顺序）
THEME_ORDER = [
    "ggplot2", "Set1", "Set2", "Set3", "Paired", "Dark2", "Accent",
    "商业周刊1", "商业周刊2", "华尔街日报1", "华尔街日报2", "华尔街日报3",
    "经济学人1", "经济学人2",
]

# 背景风格：与 EasyShu「背景风格」对齐（白 / 灰网格 / 商业周刊浅灰 / 经济学人浅蓝 / 深色）
BG_STYLES: dict[str, dict] = {
    "white": {"facecolor": "#FFFFFF", "grid": "#E8E8E8", "text": "#333333"},
    "lightgray": {"facecolor": "#F5F5F5", "grid": "#E0E0E0", "text": "#333333"},
    "businessweek": {"facecolor": "#F7F9FB", "grid": "#D9E2EC", "text": "#2C3E50"},
    "economist": {"facecolor": "#F0F4F7", "grid": "#C9D7E0", "text": "#0B4B62"},
    "dark": {"facecolor": "#1E1E1E", "grid": "#444444", "text": "#DDDDDD"},
}


def get_palette(theme: str = "ggplot2", n: int | None = None) -> list[str]:
    """按主题取调色板；n 不足时自动循环/扩展（ColorBrewer 插值）。"""
    base = THEMES.get(theme, THEMES["ggplot2"])
    if n is None:
        return base
    if n <= len(base):
        return base[:n]
    # 需要更多颜色时用 matplotlib 的颜色循环插值，保证 n 色可用
    cmap = mcolors.LinearSegmentedColormap.from_list("viz", base, N=n)
    return [mcolors.to_hex(cmap(i / (n - 1))) for i in range(n)]


def mpl_cycler(theme: str = "ggplot2") -> cycler:
    return cycler(color=THEMES.get(theme, THEMES["ggplot2"]))


def echarts_palette(theme: str = "ggplot2") -> list[str]:
    return THEMES.get(theme, THEMES["ggplot2"])


def list_themes() -> list[dict]:
    return [{"key": k, "name": k, "colors": THEMES[k]} for k in THEME_ORDER]
