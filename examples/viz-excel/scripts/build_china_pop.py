# -*- coding: utf-8 -*-
"""构建中国省份人口示例表（权威：国家统计局第七次人口普查公报第三号 + geojson 经纬度）。
用于地图类图表（中国地图/地图气泡/插值热力）+ 词云/饼图/漏斗等部分整体图。
"""
import csv, json, os

SAMPLES = os.path.join(os.path.dirname(__file__), "..", "data", "samples")
GEO = os.path.join(os.path.dirname(__file__), "..", "webroot", "assets", "china-geojson.json")

# 国家统计局七普公报第三号（2020-11-01 零时常住人口）
POP = {
    "北京": 21893095, "天津": 13866009, "河北": 74610235, "山西": 34915616,
    "内蒙古": 24049155, "辽宁": 42591407, "吉林": 24073453, "黑龙江": 31850088,
    "上海": 24870895, "江苏": 84748016, "浙江": 64567588, "安徽": 61027171,
    "福建": 41540086, "江西": 45188635, "山东": 101527453, "河南": 99365519,
    "湖北": 57752557, "湖南": 66444864, "广东": 126012510, "广西": 50126804,
    "海南": 10081232, "重庆": 32054159, "四川": 83674866, "贵州": 38562148,
    "云南": 47209277, "西藏": 3648100, "陕西": 39528999, "甘肃": 25019831,
    "青海": 5923957, "宁夏": 7202654, "新疆": 25852345,
}

geo = json.load(open(GEO, encoding="utf-8"))
name2center = {}
for f in geo["features"]:
    p = f.get("properties", {})
    nm = p.get("name")
    if nm and p.get("center"):
        name2center[nm] = p["center"]

def fullname(short):
    for k in name2center:
        if k == short or k.startswith(short):
            return k
    return None

rows = []
for short, pop in POP.items():
    full = fullname(short) or short
    lon, lat = name2center.get(full, (None, None))
    rows.append([full, short, pop, lat, lon])

rows.sort(key=lambda r: -r[2])
out = os.path.join(SAMPLES, "china_population_2020.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["province", "short_name", "population", "lat", "lon"])
    for r in rows:
        w.writerow(r)
print("已写入:", out, len(rows), "行")
for r in rows[:5]:
    print("  ", r)
missing = [r for r in rows if r[3] is None]
print("无经纬度:", missing if missing else "无")
