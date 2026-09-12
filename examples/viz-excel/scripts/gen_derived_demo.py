# -*- coding: utf-8 -*-
"""P20 s1：派生两张教学演示表（数据均派生自权威 UCI 真实数据，标注来源）。

1. themeriver_demo.csv：主题河流长表，来自北京 PM2.5（UCI 00381）日聚合表，
   将 avg/min/max/open/close 五列逆透视为 (date, metric, value)，series=metric。
   满足 themeriver 引擎需要：x=时间, series=主题类别, y=数值。

2. roc_demo.csv：ROC 曲线演示表，来自 UCI Wine 数据集。
   label = (class == 1)，probability = alcohol 归一化到 (0,1)。
   满足 roc_curve 引擎需要：y=0/1 标签, value=预测概率/得分。
"""
import csv, os

SAMPLES = os.path.join(os.path.dirname(__file__), "..", "data", "samples")

# ---------- themeriver_demo ----------
pm_file = os.path.join(SAMPLES, "beijing_pm25_2010q1.csv")
metrics = ["pm25_avg", "pm25_min", "pm25_max", "pm25_open", "pm25_close"]
with open(pm_file, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
out_rows = []
for r in rows:
    date = r["date"]
    for m in metrics:
        out_rows.append([date, m, r[m]])
out = os.path.join(SAMPLES, "themeriver_demo.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["date", "metric", "value"])
    for r in out_rows:
        w.writerow(r)
print(f"themeriver_demo.csv: {len(out_rows)} 行 x 3 列（派生自 UCI Beijing PM2.5）")

# ---------- roc_demo ----------
wine_file = os.path.join(SAMPLES, "wine.csv")
with open(wine_file, encoding="utf-8") as f:
    wine = list(csv.DictReader(f))
# alcohol 归一化到 (0.01, 0.99)
alcs = [float(r["alcohol"]) for r in wine]
amin, amax = min(alcs), max(alcs)
out_rows = []
for r in wine:
    label = 1 if r["class"] == "1" else 0
    alc = float(r["alcohol"])
    prob = 0.01 + 0.98 * (alc - amin) / (amax - amin)
    out_rows.append([label, round(prob, 4), r["class"], alc])
out = os.path.join(SAMPLES, "roc_demo.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["label", "probability", "class", "alcohol"])
    for r in out_rows:
        w.writerow(r)
pos = sum(1 for r in out_rows if r[0] == 1)
print(f"roc_demo.csv: {len(out_rows)} 行 x 4 列（派生自 UCI Wine；正例 {pos} / 负例 {len(out_rows)-pos}）")
