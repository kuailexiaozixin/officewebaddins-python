# -*- coding: utf-8 -*-
"""分析 111 图表类型对 6 张权威示例表的字段覆盖情况。"""
import sys, os, csv
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from charting.base import CHART_TYPES

SAMPLES = os.path.join(os.path.dirname(__file__), "..", "data", "samples")

def read_csv(name):
    with open(os.path.join(SAMPLES, name), encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]

tables = {
    "iris": read_csv("iris.csv"),
    "auto_mpg": read_csv("auto_mpg.csv"),
    "wine": read_csv("wine.csv"),
    "beijing_pm25": read_csv("beijing_pm25_2010q1.csv"),
    "china_pop": read_csv("china_population_2020.csv"),
    "karate": read_csv("karate_club.csv"),
}

def col_profile(headers):
    cat = [i for i, h in enumerate(headers) if h in
           ("species", "class", "car_name", "origin", "province", "short_name")]
    date = [i for i, h in enumerate(headers) if "date" in h.lower()]
    num = [i for i, h in enumerate(headers) if i not in cat and i not in date]
    oh = [i for i, h in enumerate(headers) if h in
          ("open", "close", "low", "high", "pm25_open", "pm25_close", "pm25_min", "pm25_max")]
    geo = [i for i, h in enumerate(headers) if h in ("lat", "lon")]
    return cat, date, num, oh, geo

profiles = {}
for name, (hd, rows) in tables.items():
    profiles[name] = col_profile(hd)
    print(f"{name}: cols={hd}")
    print(f"   类别={profiles[name][0]} 日期={profiles[name][1]} 数值={len(profiles[name][2])} "
          f"OHLC={profiles[name][3]} 经纬度={profiles[name][4]}")

print()
print("=== 各图表类型推荐示例表 ===")
for ct, meta in sorted(CHART_TYPES.items()):
    p = meta["params"]
    rec = "?"
    if ct in ("echarts_map",):
        rec = "china_pop"
    elif "lat" in p and "lon" in p:
        rec = "china_pop"
    elif ct in ("echarts_sankey", "echarts_graph", "echarts_chord"):
        rec = "karate"
    elif ct == "themeriver":
        rec = "beijing_pm25"
    elif ct == "echarts_candlestick":
        rec = "beijing_pm25"
    elif ct == "echarts_calendar":
        rec = "beijing_pm25"
    elif any(k in p for k in ("start", "end")):
        rec = "beijing_pm25"
    elif "y" in p and not any(k in p for k in ("x", "names")):
        rec = "wine"
    elif any(k in p for k in ("x", "names")):
        rec = "auto_mpg"
    print(f"  {ct:26s} {str(p):40s} -> {rec}")
