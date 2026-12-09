# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from icon_map import CHART_ICON_MAP, TOOL_ICON_MAP
targets = ["butterfly","dendrogram","dumbbell","echarts_calendar","echarts_candlestick","echarts_chord","echarts_gauge","echarts_graph","echarts_radar","gauge_mpl","lorenz","mantel_test","milestone","pp_plot","qq_plot","radar","roc_curve","run_chart","scatter3d","waterfall","xbar_r_chart","xmr_chart"]
for t in targets:
    if "chart_"+t in CHART_ICON_MAP:
        print("chart_"+t, "->", CHART_ICON_MAP["chart_"+t])
print("transformData ->", TOOL_ICON_MAP.get("transformData"))
