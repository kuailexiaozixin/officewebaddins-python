# -*- coding: utf-8 -*-
"""P20 s1：将已下载的 UCI 权威数据集清洗为 data/samples/ 下标准 CSV。

来源（全部 UCI Machine Learning Repository，与鸢尾花同源权威）：
  1. iris      — UCI iris.data（Fisher, 1936）经典分类+4数值特征
  2. auto_mpg  — UCI auto-mpg.data（Quinlan, 1993）数值+分类+年份
  3. wine      — UCI wine.data（Forina, 1991）13 化学特征+类别
  4. beijing_pm25 — UCI 00381 北京 PM2.5（2010-2014）时序，截取 2010 年 1-3 月每日
输出：UTF-8 无 BOM CSV，含权威英文列名。
"""
import csv, os, re
from collections import defaultdict

SAMPLES = os.path.join(os.path.dirname(__file__), "..", "data", "samples")
os.makedirs(SAMPLES, exist_ok=True)

def write_csv(path, columns, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(columns)
        for r in rows:
            w.writerow(r)
    print(f"  -> {os.path.basename(path)}: {len(rows)} 行 x {len(columns)} 列")

# ---------- 1. iris ----------
iris = []
with open(os.path.join(SAMPLES, "_iris_raw.data"), encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("@"):
            continue
        parts = line.split(",")
        if len(parts) < 5:
            continue
        iris.append(parts)
write_csv(os.path.join(SAMPLES, "iris.csv"),
          ["sepal_length", "sepal_width", "petal_length", "petal_width", "species"],
          iris)

# ---------- 2. auto_mpg（空格/制表符分隔，车型名带引号） ----------
mpg = []
with open(os.path.join(SAMPLES, "_auto_mpg.data"), encoding="utf-8") as f:
    for line in f:
        line = line.rstrip("\n")
        if not line.strip():
            continue
        m = re.search(r'\s+"([^"]+)"\s*$', line)
        if m:
            carname = m.group(1)
            head = line[:m.start()].strip()
        else:
            carname = ""
            head = line.strip()
        parts = head.split()
        if len(parts) < 8:
            continue
        mpg.append(parts[:8] + [carname])
write_csv(os.path.join(SAMPLES, "auto_mpg.csv"),
          ["mpg", "cylinders", "displacement", "horsepower", "weight",
           "acceleration", "model_year", "origin", "car_name"],
          mpg)

# ---------- 3. wine ----------
wine = []
with open(os.path.join(SAMPLES, "_wine.data"), encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        parts = line.split(",")
        if len(parts) < 14:
            continue
        wine.append(parts)
write_csv(os.path.join(SAMPLES, "wine.csv"),
          ["class", "alcohol", "malic_acid", "ash", "alcalinity_of_ash",
           "magnesium", "total_phenols", "flavanoids", "nonflavanoid_phenols",
           "proanthocyanins", "color_intensity", "hue", "od280_od315", "proline"],
          wine)

# ---------- 4. beijing_pm25（截取 2010-01 ~ 2010-03，按日聚合为时序） ----------
pm = []
with open(os.path.join(SAMPLES, "_pm25.csv"), encoding="utf-8") as f:
    rdr = csv.DictReader(f)
    for row in rdr:
        y, mo = row["year"], row["month"]
        if y == "2010" and mo in ("1", "2", "3"):
            pm.append(row)
daily = defaultdict(list)
for row in pm:
    key = f"{row['year']}-{int(row['month']):02d}-{int(row['day']):02d}"
    try:
        val = float(row["pm2.5"]) if row["pm2.5"] not in ("NA", "") else None
    except ValueError:
        val = None
    daily[key].append(val)
out_rows = []
for k in sorted(daily):
    vals = [v for v in daily[k] if v is not None]
    if not vals:
        continue
    out_rows.append([k, round(sum(vals) / len(vals), 1), min(vals), max(vals),
                     vals[0], vals[-1], len(vals)])
write_csv(os.path.join(SAMPLES, "beijing_pm25_2010q1.csv"),
          ["date", "pm25_avg", "pm25_min", "pm25_max", "pm25_open", "pm25_close", "hours"],
          out_rows)

# 清理临时原始文件
for tmp in ("_iris_raw.data", "_auto_mpg.data", "_wine.data", "_pm25.csv",
            "_sh.csv", "_ist_bist.data", "_ist.zip", "_yf.csv"):
    p = os.path.join(SAMPLES, tmp)
    if os.path.exists(p):
        os.remove(p)
# 清理 ist 解压目录
ist_dir = os.path.join(SAMPLES, "_ist_dir")
if os.path.isdir(ist_dir):
    import shutil
    shutil.rmtree(ist_dir)
print("临时文件已清理")
