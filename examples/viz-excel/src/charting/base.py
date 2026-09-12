"""VizExcel 图表契约与类型注册表。

前端把 Excel 数据 + 图表类型 + 字段映射（config）POST 到 /api/chart，
后端根据 engine 生成 SVG（matplotlib）或 ECharts option（交互 HTML），返回给前端渲染。
字段映射用「列索引」而非列名，数据行不依赖标题行（对齐 EasyShu PY 模板规范）。
"""
from __future__ import annotations

from typing import Any

# ---------------------------------------------------------------
# 图表类型注册表：engine / 分类 / 字段映射说明
# ---------------------------------------------------------------
# 字段映射参数（params）含义：
#   x      -> 类别/维度列索引
#   y      -> 数值列索引（可多个）
#   z      -> 第三数值/大小（气泡）
#   series -> 系列列（分组）
#   value  -> 数值列（饼/树状/漏斗）
#   names  -> 名称列
CHART_TYPES: dict[str, dict[str, Any]] = {
    # ---------- 比较与趋势（matplotlib 静态，可回写 Excel） ----------
    "bar": {"engine": "mpl", "cat": "比较与趋势", "name": "柱形图", "params": ["x", "y"]},
    "barh": {"engine": "mpl", "cat": "比较与趋势", "name": "条形图", "params": ["x", "y"]},
    "line": {"engine": "mpl", "cat": "比较与趋势", "name": "折线图", "params": ["x", "y"]},
    "area": {"engine": "mpl", "cat": "比较与趋势", "name": "面积图", "params": ["x", "y"]},
    "waterfall": {"engine": "mpl", "cat": "比较与趋势", "name": "瀑布图", "params": ["x", "y"]},
    "combo": {"engine": "mpl", "cat": "比较与趋势", "name": "组合图", "params": ["x", "y"]},
    "radar": {"engine": "mpl", "cat": "比较与趋势", "name": "雷达图", "params": ["x", "y"]},
    # ---------- 部分与整体 ----------
    "pie": {"engine": "mpl", "cat": "部分与整体", "name": "饼图", "params": ["names", "value"]},
    "donut": {"engine": "mpl", "cat": "部分与整体", "name": "圆环图", "params": ["names", "value"]},
    "treemap": {"engine": "mpl", "cat": "部分与整体", "name": "树状图", "params": ["names", "value"]},
    "funnel": {"engine": "mpl", "cat": "部分与整体", "name": "漏斗图", "params": ["x", "y"]},
    "waffle": {"engine": "mpl", "cat": "部分与整体", "name": "华夫饼图", "params": ["names", "value"]},
    # ---------- 分布与关系 ----------
    "scatter": {"engine": "mpl", "cat": "分布与关系", "name": "散点图", "params": ["x", "y"]},
    "bubble": {"engine": "mpl", "cat": "分布与关系", "name": "气泡图", "params": ["x", "y", "z"]},
    "violin": {"engine": "mpl", "cat": "分布与关系", "name": "小提琴图", "params": ["y"]},
    "density2d": {"engine": "mpl", "cat": "分布与关系", "name": "二维密度图", "params": ["x", "y"]},
    # ---------- 统计与新型图表（EasyShu 新型图表模块） ----------
    "box": {"engine": "mpl", "cat": "统计图表", "name": "箱线图", "params": ["y"]},
    "hist": {"engine": "mpl", "cat": "统计图表", "name": "直方图", "params": ["y"]},
    "heatmap": {"engine": "mpl", "cat": "统计图表", "name": "热力图", "params": ["x", "y"]},
    "corr": {"engine": "mpl", "cat": "统计图表", "name": "相关系数矩阵", "params": ["y"]},
    "corr_signif": {"engine": "mpl", "cat": "统计图表", "name": "相关系数显著性热力图", "params": ["y"]},
    "corr_ci": {"engine": "mpl", "cat": "统计图表", "name": "相关系数置信区间热力图", "params": ["y"]},
    "mantel_test": {"engine": "mpl", "cat": "统计图表", "name": "Mantel检验", "params": ["y", "y2"]},
    "pareto": {"engine": "mpl", "cat": "统计图表", "name": "帕累托图", "params": ["x", "y"]},
    "errorbar": {"engine": "mpl", "cat": "统计图表", "name": "误差线柱图", "params": ["x", "y", "err"]},
    # ---------- 多图神器 / 小型序列图（分面，对标 Power BI Small multiples + EasyShu 多图神器） ----------
    "small_multiples": {"engine": "mpl", "cat": "辅助功能", "name": "多图神器", "params": ["x", "y", "group"]},
    # ---------- 卡片与仪表（对标 Power BI 卡片/KPI 分类） ----------
    "kpi_card": {"engine": "mpl", "cat": "卡片与仪表", "name": "KPI 卡片", "params": ["value"]},
    # ---------- 本轮新增（EasyShu 对标：Vega/PY/ECharts） ----------
    "gantt": {"engine": "mpl", "cat": "比较与趋势", "name": "甘特图", "params": ["x", "start", "end"]},
    "bullet": {"engine": "mpl", "cat": "比较与趋势", "name": "子弹图", "params": ["x", "value", "target"]},
    "bcg": {"engine": "mpl", "cat": "分布与关系", "name": "波士顿矩阵", "params": ["x", "y", "names", "z"]},
    "beeswarm": {"engine": "mpl", "cat": "分布与关系", "name": "蜂群图", "params": ["y"]},
    "wordcloud": {"engine": "mpl", "cat": "部分与整体", "name": "词云", "params": ["names", "value"]},
    "echarts_rose": {"engine": "echarts", "cat": "交互图表", "name": "玫瑰图", "params": ["names", "value"]},
    "pca": {"engine": "mpl", "cat": "统计图表", "name": "PCA 主成分分析", "params": ["y", "names"]},
    "kmeans": {"engine": "mpl", "cat": "统计图表", "name": "KMeans 聚类", "params": ["y", "names"]},
    "dendrogram": {"engine": "mpl", "cat": "统计图表", "name": "层次聚类树状图", "params": ["y", "names"]},
    "elbow": {"engine": "mpl", "cat": "统计图表", "name": "聚类手肘图", "params": ["y"]},
    "silhouette": {"engine": "mpl", "cat": "统计图表", "name": "聚类轮廓图", "params": ["y"]},
    "gmm": {"engine": "mpl", "cat": "统计图表", "name": "GMM高斯混合聚类", "params": ["y", "names"]},
    "pam": {"engine": "mpl", "cat": "统计图表", "name": "PAM中心点聚类", "params": ["y", "names"]},
    "echarts_corr": {"engine": "echarts", "cat": "统计图表", "name": "相关系数热力图", "params": ["y"]},
    "echarts_corr_stats": {"engine": "echarts", "cat": "交互图表", "name": "相关系数统计热力图", "params": ["y"]},
    "fcm": {"engine": "mpl", "cat": "统计图表", "name": "FCM模糊聚类", "params": ["y", "names"]},
    "gap_stat": {"engine": "mpl", "cat": "统计图表", "name": "Gap统计量图", "params": ["y"]},
    "splom": {"engine": "mpl", "cat": "统计图表", "name": "矩阵散点图", "params": ["y"]},
    "pca_biplot": {"engine": "mpl", "cat": "统计图表", "name": "PCA双标图", "params": ["y", "names"]},
    "tsne": {"engine": "mpl", "cat": "统计图表", "name": "t-SNE降维", "params": ["y", "names"]},
    "bic_aic": {"engine": "mpl", "cat": "统计图表", "name": "BIC/AIC准则图", "params": ["y"]},
    "dbscan": {"engine": "mpl", "cat": "统计图表", "name": "DBSCAN密度聚类", "params": ["y", "names"]},
    "mean_shift": {"engine": "mpl", "cat": "统计图表", "name": "均值漂移聚类", "params": ["y", "names"]},
    # ---------- 本轮新增（EasyShu R 目录：概率分布图形 + 质量分析SPC + R作品集） ----------
    "qq_plot": {"engine": "mpl", "cat": "统计图表", "name": "QQ图", "params": ["y"]},
    "pp_plot": {"engine": "mpl", "cat": "统计图表", "name": "PP图", "params": ["y"]},
    "ecdf": {"engine": "mpl", "cat": "统计图表", "name": "经验累积分布图", "params": ["y"]},
    "prob_dist": {"engine": "mpl", "cat": "统计图表", "name": "概率分布图", "params": ["y"]},
    "run_chart": {"engine": "mpl", "cat": "统计图表", "name": "运行图", "params": ["y"]},
    "xmr_chart": {"engine": "mpl", "cat": "统计图表", "name": "XmR控制图", "params": ["y"]},
    "xbar_r_chart": {"engine": "mpl", "cat": "统计图表", "name": "均值-极差控制图", "params": ["y", "group"]},
    "capability": {"engine": "mpl", "cat": "统计图表", "name": "过程能力分析", "params": ["y", "value", "names"]},
    "ridgeline": {"engine": "mpl", "cat": "分布与关系", "name": "山脊线图", "params": ["y"]},
    "lollipop": {"engine": "mpl", "cat": "比较与趋势", "name": "棒棒图", "params": ["x", "y"]},
    # ---------- P17 新增（对标 EasyShu R 作品集 + 第三方包应用） ----------
    "parallel_coords": {"engine": "mpl", "cat": "分布与关系", "name": "平行坐标图", "params": ["y"]},
    "dumbbell": {"engine": "mpl", "cat": "比较与趋势", "name": "哑铃图", "params": ["names", "left", "right"]},
    "lorenz": {"engine": "mpl", "cat": "统计图表", "name": "洛伦兹曲线", "params": ["y"]},
    "marginal_scatter": {"engine": "mpl", "cat": "分布与关系", "name": "边际分布散点图", "params": ["x", "y"]},
    "hexbin": {"engine": "mpl", "cat": "分布与关系", "name": "六边形密度图", "params": ["x", "y"]},
    "contour_density": {"engine": "mpl", "cat": "分布与关系", "name": "等高线二维密度图", "params": ["x", "y"]},
    "roc_curve": {"engine": "mpl", "cat": "统计图表", "name": "ROC曲线", "params": ["y", "value"]},
    "forest_plot": {"engine": "mpl", "cat": "统计图表", "name": "森林图", "params": ["names", "y", "value", "err"]},
    "echarts_chord": {"engine": "echarts", "cat": "交互图表", "name": "和弦图", "params": ["x", "y"]},
    "echarts_circle_treemap": {"engine": "echarts", "cat": "部分与整体", "name": "圆形树状图", "params": ["names", "value"]},
    "echarts_graph": {"engine": "echarts", "cat": "交互图表", "name": "关系图", "params": ["x", "y"]},
    "themeriver": {"engine": "echarts", "cat": "交互图表", "name": "主题河流图", "params": ["x", "y", "series"]},
    "echarts_truncated": {"engine": "echarts", "cat": "交互图表", "name": "截断柱状图", "params": ["x", "y", "break"]},
    "echarts_truncated_barh": {"engine": "echarts", "cat": "交互图表", "name": "截断条形图", "params": ["x", "y", "break"]},
    "echarts_stack_guide": {"engine": "echarts", "cat": "交互图表", "name": "堆积柱颜色引导", "params": ["x", "y"]},
    # ---------- 本轮新增（EasyShu 3D/特殊图 + Power BI 100%堆积） ----------
    "bar3d": {"engine": "mpl", "cat": "比较与趋势", "name": "3D柱形", "params": ["x", "y"]},
    "diverging": {"engine": "mpl", "cat": "比较与趋势", "name": "偏差图", "params": ["x", "y"]},
    "percent_stack": {"engine": "mpl", "cat": "比较与趋势", "name": "百分比堆积", "params": ["x", "y"]},
    "percent_stack_area": {"engine": "mpl", "cat": "比较与趋势", "name": "百分比堆积面积", "params": ["x", "y"]},
    "butterfly": {"engine": "mpl", "cat": "比较与趋势", "name": "蝴蝶图", "params": ["names", "left", "right"]},
    "venn": {"engine": "mpl", "cat": "部分与整体", "name": "维恩图", "params": ["y"]},
    "scatter3d": {"engine": "mpl", "cat": "分布与关系", "name": "3D散点", "params": ["x", "y", "z"]},
    "echarts_map_bubble": {"engine": "echarts", "cat": "地图", "name": "地图气泡", "params": ["names", "lat", "lon", "value"]},
    # ---------- 本轮新增（EasyShu 堆积/密度/里程碑/3D曲面） ----------
    "stack_bar": {"engine": "mpl", "cat": "比较与趋势", "name": "堆积柱", "params": ["x", "y"]},
    "stack_area": {"engine": "mpl", "cat": "比较与趋势", "name": "堆积面积", "params": ["x", "y"]},
    "density": {"engine": "mpl", "cat": "统计图表", "name": "核密度", "params": ["y"]},
    "surface": {"engine": "mpl", "cat": "分布与关系", "name": "3D曲面", "params": ["x", "y", "z"]},
    "milestone": {"engine": "echarts", "cat": "交互图表", "name": "里程碑图", "params": ["x", "y"]},
    # ---------- 本轮新增（EasyShu 插值热力/进度环） ----------
    "gauge_mpl": {"engine": "mpl", "cat": "卡片与仪表", "name": "进度环", "params": ["value", "names"]},
    "kpi_cards": {"engine": "mpl", "cat": "卡片与仪表", "name": "KPI 卡片组", "params": ["y", "agg"]},
    "pyramid": {"engine": "mpl", "cat": "比较与趋势", "name": "金字塔图", "params": ["names", "left", "right"]},
    "slope": {"engine": "mpl", "cat": "比较与趋势", "name": "坡度图", "params": ["names", "start", "end"]},
    "stream": {"engine": "mpl", "cat": "分布与关系", "name": "河流图", "params": ["x", "y"]},
    "mosaic": {"engine": "mpl", "cat": "部分与整体", "name": "马赛克图", "params": ["names", "value"]},
    "echarts_map_heat": {"engine": "echarts", "cat": "地图", "name": "插值热力", "params": ["names", "lat", "lon", "value"]},
    # ---------- 交互式图表（ECharts，任务窗格展示） ----------
    "echarts_bar": {"engine": "echarts", "cat": "交互图表", "name": "交互柱形图", "params": ["x", "y"]},
    "echarts_line": {"engine": "echarts", "cat": "交互图表", "name": "交互折线图", "params": ["x", "y"]},
    "echarts_pie": {"engine": "echarts", "cat": "交互图表", "name": "交互饼图", "params": ["names", "value"]},
    "echarts_scatter": {"engine": "echarts", "cat": "交互图表", "name": "交互散点图", "params": ["x", "y"]},
    "echarts_radar": {"engine": "echarts", "cat": "交互图表", "name": "雷达图", "params": ["x", "y"]},
    "echarts_gauge": {"engine": "echarts", "cat": "交互图表", "name": "仪表盘", "params": ["value"]},
    "echarts_sankey": {"engine": "echarts", "cat": "交互图表", "name": "桑基图", "params": ["x", "y"]},
    "echarts_funnel": {"engine": "echarts", "cat": "交互图表", "name": "交互漏斗图", "params": ["x", "y"]},
    "echarts_combo": {"engine": "echarts", "cat": "交互图表", "name": "交互组合图", "params": ["x", "y"]},
    "echarts_heatmap": {"engine": "echarts", "cat": "交互图表", "name": "交互热力图", "params": ["x", "y"]},
    "echarts_boxplot": {"engine": "echarts", "cat": "交互图表", "name": "交互箱线图", "params": ["y"]},
    "echarts_sunburst": {"engine": "echarts", "cat": "交互图表", "name": "旭日图", "params": ["names", "value", "series"]},
    "echarts_treemap": {"engine": "echarts", "cat": "交互图表", "name": "交互树状图", "params": ["names", "value"]},
    "echarts_candlestick": {"engine": "echarts", "cat": "交互图表", "name": "K线图", "params": ["x", "open", "close", "low", "high"]},
    "echarts_calendar": {"engine": "echarts", "cat": "交互图表", "name": "日历图", "params": ["x", "y"]},
    "echarts_map": {"engine": "echarts", "cat": "地图", "name": "中国地图", "params": ["names", "value"]},
}

# 前端展示顺序（按类别分组）
CHART_CATEGORIES: list[str] = [
    "比较与趋势", "部分与整体", "分布与关系", "统计图表", "交互图表", "地图", "辅助功能",
]


def chart_list() -> list[dict]:
    out = []
    for key, meta in CHART_TYPES.items():
        out.append({
            "type": key,
            "engine": meta["engine"],
            "cat": meta["cat"],
            "name": meta["name"],
            "params": meta["params"],
        })
    return out


def get_chart_type(t: str) -> dict | None:
    return CHART_TYPES.get(t)
