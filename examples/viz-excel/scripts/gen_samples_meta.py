# -*- coding: utf-8 -*-
"""生成 data/samples/samples_meta.json：111 图表类型 → 推荐示例表 + 字段列索引映射。

设计原则：
- 示例表全部为权威真实数据（UCI / 国家统计局 / Zachary 社交网络），与鸢尾花同源权威；
- 键名统一为「文件名去扩展名」（与 app.py /api/samples/{key} 一致，如 iris / auto_mpg）；
- 字段用「列索引」而非列名（对齐引擎契约，不依赖标题行）；
- iris 为旗舰表，承担经典统计/分布/聚类图；wine 承担多列相关/平行坐标；
  auto_mpg 承担比较/趋势/堆积；beijing_pm25 承担时序/K线/日历；china_pop 承担地图/部分整体；
  karate 承担网络/维恩；themeriver_demo / roc_demo 承担主题河流与 ROC。

各表列索引（列0 起）：
  iris           : 0=sepal_length 1=sepal_width 2=petal_length 3=petal_width 4=species
  auto_mpg       : 0=mpg 1=cylinders 2=displacement 3=horsepower 4=weight 5=acceleration
                   6=model_year 7=origin 8=car_name
  wine           : 0=class 1=alcohol 2=malic_acid 3=ash 4=alcalinity 5=magnesium
                   6=total_phenols 7=flavanoids 8=nf_phenols 9=proanthocyanins
                   10=color_intensity 11=hue 12=od280_od315 13=proline
  beijing_pm25_2010q1 : 0=date 1=pm25_avg 2=pm25_min 3=pm25_max 4=pm25_open 5=pm25_close 6=hours
  china_population_2020 : 0=province 1=short_name 2=population 3=lat 4=lon
  karate_club     : 0=member_id 1=friend_id 2=weight
  themeriver_demo : 0=date 1=metric 2=value
  roc_demo        : 0=label 1=probability 2=class 3=alcohol
"""
import json, os

META = {}

# ---------- 各表列名（键=文件名去扩展名） ----------
META["tables"] = {
    "iris": ["sepal_length", "sepal_width", "petal_length", "petal_width", "species"],
    "auto_mpg": ["mpg", "cylinders", "displacement", "horsepower", "weight",
                 "acceleration", "model_year", "origin", "car_name"],
    "wine": ["class", "alcohol", "malic_acid", "ash", "alcalinity_of_ash", "magnesium",
             "total_phenols", "flavanoids", "nonflavanoid_phenols", "proanthocyanins",
             "color_intensity", "hue", "od280_od315", "proline"],
    "beijing_pm25_2010q1": ["date", "pm25_avg", "pm25_min", "pm25_max",
                            "pm25_open", "pm25_close", "hours"],
    "china_population_2020": ["province", "short_name", "population", "lat", "lon"],
    "karate_club": ["member_id", "friend_id", "weight"],
    "themeriver_demo": ["date", "metric", "value"],
    "roc_demo": ["label", "probability", "class", "alcohol"],
}

META["sources"] = {
    "iris": {"file": "iris.csv", "source": "UCI · Iris (Fisher, 1936)", "rows": 150},
    "auto_mpg": {"file": "auto_mpg.csv", "source": "UCI · Auto MPG (Quinlan, 1993)", "rows": 398},
    "wine": {"file": "wine.csv", "source": "UCI · Wine (Forina, 1991)", "rows": 178},
    "beijing_pm25_2010q1": {"file": "beijing_pm25_2010q1.csv",
                            "source": "UCI · Beijing PM2.5 00381 (2010Q1)", "rows": 87},
    "china_population_2020": {"file": "china_population_2020.csv",
                              "source": "国家统计局·七普公报第三号", "rows": 31},
    "karate_club": {"file": "karate_club.csv", "source": "Zachary Karate Club (1977)", "rows": 77},
    "themeriver_demo": {"file": "themeriver_demo.csv",
                        "source": "派生自 UCI Beijing PM2.5 长表", "rows": 435},
    "roc_demo": {"file": "roc_demo.csv", "source": "派生自 UCI Wine（label+概率）", "rows": 178},
}

# 常用列索引快捷
A = {"mpg": 0, "cyl": 1, "disp": 2, "hp": 3, "wt": 4, "acc": 5, "yr": 6, "org": 7, "car": 8}
W = {"class": 0, "alcohol": 1, "malic": 2, "ash": 3, "alk": 4, "mg": 5,
     "phenols": 6, "flav": 7, "nf": 8, "proa": 9, "color": 10, "hue": 11, "od": 12, "prol": 13}
B = {"date": 0, "avg": 1, "min": 2, "max": 3, "open": 4, "close": 5, "hours": 6}
C = {"prov": 0, "short": 1, "pop": 2, "lat": 3, "lon": 4}
K = {"src": 0, "dst": 1, "w": 2}
I = {"sl": 0, "sw": 1, "pl": 2, "pw": 3, "sp": 4}
R = {"label": 0, "prob": 1}
T = {"date": 0, "metric": 1, "value": 2}

M = {}

# ---------- iris 旗舰：统计/分布/聚类（最权威经典，对标鸢尾花教学） ----------
M["box"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
            "desc": "鸢尾花 4 指标箱线图"}
M["echarts_boxplot"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
                        "desc": "鸢尾花交互箱线图"}
M["hist"] = {"table": "iris", "params": {"y": [I["pl"]]}, "desc": "花瓣长度直方图"}
M["density"] = {"table": "iris", "params": {"y": [I["pl"]]}, "desc": "花瓣长度核密度"}
M["density2d"] = {"table": "iris", "params": {"x": I["sl"], "y": I["sw"]}, "desc": "花萼长宽二维密度"}
M["scatter"] = {"table": "iris", "params": {"x": I["sl"], "y": I["sw"]},
                "desc": "花萼长 vs 花萼宽 散点"}
M["echarts_scatter"] = {"table": "iris", "params": {"x": I["sl"], "y": I["sw"]},
                        "desc": "交互散点（花萼长宽）"}
M["bubble"] = {"table": "iris", "params": {"x": I["sl"], "y": I["sw"], "z": I["pl"]},
               "desc": "气泡图（气泡=花瓣长）"}
M["scatter3d"] = {"table": "iris", "params": {"x": I["sl"], "y": I["sw"], "z": I["pl"]},
                  "desc": "3D 散点（花萼/花瓣）"}
M["surface"] = {"table": "iris", "params": {"x": I["sl"], "y": I["sw"], "z": I["pl"]},
                "desc": "3D 曲面"}
M["violin"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
               "desc": "4 指标小提琴图"}
M["beeswarm"] = {"table": "iris", "params": {"y": [I["pl"]]}, "desc": "花瓣长度蜂群图"}
M["ridgeline"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
                  "desc": "4 指标山脊线"}
M["qq_plot"] = {"table": "iris", "params": {"y": [I["pl"]]}, "desc": "花瓣长度 QQ 图"}
M["pp_plot"] = {"table": "iris", "params": {"y": [I["pl"]]}, "desc": "花瓣长度 PP 图"}
M["ecdf"] = {"table": "iris", "params": {"y": [I["pl"]]}, "desc": "花瓣长度经验累积分布"}
M["prob_dist"] = {"table": "iris", "params": {"y": [I["pl"]]}, "desc": "花瓣长度概率分布"}
M["lorenz"] = {"table": "iris", "params": {"y": I["pl"]}, "desc": "花瓣长度洛伦兹曲线"}
M["heatmap"] = {"table": "iris", "params": {"x": I["sp"], "y": I["pl"]},
                "desc": "物种×花瓣长 计数热力"}
M["echarts_heatmap"] = {"table": "iris", "params": {"x": I["sp"], "y": I["pl"]},
                        "desc": "物种×花瓣长 交互热力"}
M["corr"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
             "desc": "鸢尾花 4 指标相关矩阵"}
M["corr_signif"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
                    "desc": "相关显著性热力"}
M["corr_ci"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
                "desc": "相关置信区间热力"}
M["echarts_corr"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
                     "desc": "交互相关热力"}
M["echarts_corr_stats"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
                           "desc": "交互相关统计热力"}
M["splom"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
              "desc": "4 指标矩阵散点"}
M["pca"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]], "names": I["sp"]},
            "desc": "鸢尾花 PCA（按物种着色）"}
M["pca_biplot"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]], "names": I["sp"]},
                   "desc": "PCA 双标图"}
M["tsne"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]], "names": I["sp"]},
             "desc": "t-SNE 降维（按物种着色）"}
M["kmeans"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]], "names": I["sp"]},
               "desc": "鸢尾花 KMeans 聚类"}
M["dendrogram"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]], "names": I["sp"]},
                   "desc": "层次聚类树状图"}
M["elbow"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]}, "desc": "聚类手肘图"}
M["silhouette"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]}, "desc": "聚类轮廓图"}
M["gmm"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]], "names": I["sp"]},
            "desc": "GMM 高斯混合聚类"}
M["pam"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]], "names": I["sp"]},
            "desc": "PAM 中心点聚类"}
M["fcm"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]], "names": I["sp"]},
            "desc": "FCM 模糊聚类"}
M["gap_stat"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]}, "desc": "Gap 统计量图"}
M["bic_aic"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]}, "desc": "BIC/AIC 准则图"}
M["dbscan"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]], "names": I["sp"]},
               "desc": "DBSCAN 密度聚类"}
M["mean_shift"] = {"table": "iris", "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]], "names": I["sp"]},
                   "desc": "均值漂移聚类"}
M["radar"] = {"table": "iris", "params": {"x": I["sp"], "y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
              "desc": "3 物种 × 4 指标雷达"}
M["echarts_radar"] = {"table": "iris", "params": {"x": I["sp"], "y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
                      "desc": "3 物种 × 4 指标交互雷达"}
M["parallel_coords"] = {"table": "iris",
                        "params": {"y": [I["sl"], I["sw"], I["pl"], I["pw"]]},
                        "desc": "4 指标平行坐标"}

# ---------- auto_mpg：比较与趋势 / 堆积 / 部分整体 / 分布关系 ----------
for t in ["bar", "barh", "line", "area", "combo", "diverging", "lollipop", "pareto",
          "echarts_bar", "echarts_line", "echarts_combo", "echarts_funnel"]:
    M[t] = {"table": "auto_mpg", "params": {"x": A["yr"], "y": [A["mpg"]]},
            "desc": "按出厂年份(70-82)看 MPG 油耗趋势/对比"}
for t in ["stack_bar", "stack_area", "percent_stack", "percent_stack_area",
          "echarts_stack_guide", "stream"]:
    M[t] = {"table": "auto_mpg", "params": {"x": A["yr"], "y": [A["mpg"], A["wt"]]},
            "desc": "年份 × 多数值列堆叠"}
M["bar3d"] = {"table": "auto_mpg", "params": {"x": A["yr"], "y": [A["mpg"]]}, "desc": "年份×MPG 3D柱"}
M["waterfall"] = {"table": "auto_mpg", "params": {"x": A["car"], "y": [A["mpg"]]},
                  "desc": "各车型 MPG 瀑布(取前若干行)"}
M["gantt"] = {"table": "beijing_pm25_2010q1", "params": {"x": B["date"], "start": B["open"], "end": B["close"]},
              "desc": "2010年1-3月每日 PM2.5 开/收范围甘特"}
M["bullet"] = {"table": "auto_mpg", "params": {"x": A["org"], "value": A["mpg"], "target": A["wt"]},
               "desc": "按产地看 MPG 与目标(weight)对比"}
M["butterfly"] = {"table": "auto_mpg", "params": {"names": A["car"], "left": A["mpg"], "right": A["wt"]},
                  "desc": "车型 MPG vs 车重 蝴蝶图(取前若干行)"}
M["pyramid"] = {"table": "auto_mpg", "params": {"names": A["car"], "left": A["mpg"], "right": A["wt"]},
                "desc": "车型金字塔图(取前若干行)"}
M["dumbbell"] = {"table": "auto_mpg", "params": {"names": A["car"], "left": A["mpg"], "right": A["wt"]},
                 "desc": "车型维度 MPG vs 车重 哑铃图(取前若干行)"}
M["slope"] = {"table": "beijing_pm25_2010q1", "params": {"names": B["date"], "start": B["open"], "end": B["close"]},
              "desc": "每日 PM2.5 开盘→收盘 坡度图(取前若干行)"}
for t in ["scatter", "density2d", "hexbin", "contour_density", "marginal_scatter"]:
    M[t] = {"table": "auto_mpg", "params": {"x": A["mpg"], "y": A["wt"]},
            "desc": "MPG × 车重 散点/密度"}
M["bubble"] = {"table": "auto_mpg", "params": {"x": A["mpg"], "y": A["wt"], "z": A["hp"]},
               "desc": "MPG×车重，气泡=马力"}
M["scatter3d"] = {"table": "auto_mpg", "params": {"x": A["mpg"], "y": A["wt"], "z": A["hp"]},
                  "desc": "MPG/车重/马力 3D散点"}
M["surface"] = {"table": "auto_mpg", "params": {"x": A["mpg"], "y": A["wt"], "z": A["hp"]},
                "desc": "3D 曲面(网格插值)"}
M["bcg"] = {"table": "auto_mpg", "params": {"x": A["mpg"], "y": A["wt"], "names": A["car"], "z": A["hp"]},
            "desc": "波士顿矩阵：x=MPG y=车重 names=车型"}
M["errorbar"] = {"table": "auto_mpg", "params": {"x": A["yr"], "y": A["mpg"], "err": A["hp"]},
                 "desc": "按年份 MPG 误差线(误差=马力演示)"}
M["capability"] = {"table": "auto_mpg", "params": {"y": A["mpg"], "value": A["mpg"], "names": A["car"]},
                   "desc": "MPG 过程能力分析"}
M["xbar_r_chart"] = {"table": "auto_mpg", "params": {"y": A["mpg"], "group": A["cyl"]},
                     "desc": "按气缸数分组 MPG 均值-极差控制图"}
M["small_multiples"] = {"table": "auto_mpg", "params": {"x": A["yr"], "y": A["mpg"], "group": A["org"]},
                        "desc": "按产地(3组)分面 年份×MPG"}
# 部分整体
M["funnel"] = {"table": "auto_mpg", "params": {"x": A["yr"], "y": [A["mpg"]]},
               "desc": "按出厂年份 MPG 漏斗(演示)"}
for t in ["pie", "donut", "treemap", "waffle", "wordcloud", "mosaic",
          "echarts_pie", "echarts_rose", "echarts_circle_treemap", "echarts_treemap"]:
    M[t] = {"table": "china_population_2020", "params": {"names": C["prov"], "value": C["pop"]},
            "desc": "31 省常住人口(七普) 部分整体/占比"}
M["echarts_sunburst"] = {"table": "china_population_2020",
                         "params": {"names": C["prov"], "value": C["pop"], "series": C["short"]},
                         "desc": "31 省人口旭日图(series=省名别名)"}
M["echarts_truncated"] = {"table": "auto_mpg", "params": {"x": A["yr"], "y": [A["mpg"]], "break": "20|30"},
                          "desc": "MPG 截断柱状图"}
M["echarts_truncated_barh"] = {"table": "auto_mpg", "params": {"x": A["yr"], "y": [A["mpg"]], "break": "20|30"},
                               "desc": "MPG 截断条形图"}

# ---------- wine：多列相关 / 平行坐标 / 特殊统计 ----------
M["mantel_test"] = {"table": "wine",
                    "params": {"y": [W["alcohol"], W["malic"], W["ash"]],
                               "y2": [W["phenols"], W["flav"], W["prol"]]},
                    "desc": "两组化学指标 Mantel 检验"}
M["forest_plot"] = {"table": "wine",
                    "params": {"names": W["class"], "y": W["alcohol"], "value": W["alcohol"], "err": W["malic"]},
                    "desc": "3 类葡萄酒酒精森林图(演示)"}
M["kpi_cards"] = {"table": "wine",
                  "params": {"y": [W["alcohol"], W["malic"], W["ash"]], "agg": "avg"},
                  "desc": "多指标 KPI 卡片组"}

# ---------- beijing_pm25：时序 / K线 / 日历 / 控制图 ----------
M["run_chart"] = {"table": "beijing_pm25_2010q1", "params": {"y": [B["avg"]]}, "desc": "每日 PM2.5 运行图"}
M["xmr_chart"] = {"table": "beijing_pm25_2010q1", "params": {"y": [B["avg"]]}, "desc": "每日 PM2.5 XmR 控制图"}
M["line"] = {"table": "beijing_pm25_2010q1", "params": {"x": B["date"], "y": [B["avg"]]},
             "desc": "2010年Q1 每日 PM2.5 折线"}
M["echarts_line"] = {"table": "beijing_pm25_2010q1", "params": {"x": B["date"], "y": [B["avg"]]},
                     "desc": "2010年Q1 每日 PM2.5 交互折线"}
M["area"] = {"table": "beijing_pm25_2010q1", "params": {"x": B["date"], "y": [B["avg"]]},
             "desc": "2010年Q1 每日 PM2.5 面积"}
M["echarts_candlestick"] = {"table": "beijing_pm25_2010q1",
                            "params": {"x": B["date"], "open": B["open"], "close": B["close"],
                                       "low": B["min"], "high": B["max"]},
                            "desc": "每日 PM2.5 高低开收 K线"}
M["echarts_calendar"] = {"table": "beijing_pm25_2010q1", "params": {"x": B["date"], "y": B["avg"]},
                         "desc": "2010年Q1 每日 PM2.5 日历热力"}
M["milestone"] = {"table": "beijing_pm25_2010q1", "params": {"x": B["date"], "y": B["avg"]},
                  "desc": "每日 PM2.5 里程碑(取前若干行)"}
M["stream"] = {"table": "beijing_pm25_2010q1", "params": {"x": B["date"], "y": [B["avg"], B["min"]]},
               "desc": "每日 PM2.5 河流图"}

# ---------- china_pop：地图 ----------
M["echarts_map"] = {"table": "china_population_2020", "params": {"names": C["prov"], "value": C["pop"]},
                    "desc": "中国地图：各省常住人口"}
M["echarts_map_bubble"] = {"table": "china_population_2020",
                           "params": {"names": C["prov"], "lat": C["lat"], "lon": C["lon"], "value": C["pop"]},
                           "desc": "地图气泡：省会经纬度 + 人口"}
M["echarts_map_heat"] = {"table": "china_population_2020",
                         "params": {"names": C["prov"], "lat": C["lat"], "lon": C["lon"], "value": C["pop"]},
                         "desc": "插值热力：省会经纬度 + 人口"}
M["kpi_card"] = {"table": "china_population_2020", "params": {"value": C["pop"]}, "desc": "人口 KPI 卡片(演示)"}
M["gauge_mpl"] = {"table": "china_population_2020", "params": {"value": C["pop"], "names": C["short"]},
                  "desc": "人口进度环"}
M["echarts_gauge"] = {"table": "china_population_2020", "params": {"value": C["pop"]}, "desc": "人口仪表盘(演示)"}

# ---------- karate：网络 / 维恩 ----------
for t in ["echarts_sankey", "echarts_graph", "echarts_chord"]:
    M[t] = {"table": "karate_club", "params": {"x": K["src"], "y": K["dst"]},
            "desc": "Karate 俱乐部社交网络边表(源→目标)"}
M["venn"] = {"table": "karate_club", "params": {"y": [K["src"], K["dst"]]},
             "desc": "源端成员集合 vs 目标端成员集合 维恩图"}

# ---------- themeriver / roc ----------
M["themeriver"] = {"table": "themeriver_demo", "params": {"x": T["date"], "y": T["value"], "series": T["metric"]},
                   "desc": "日期×指标 主题河流(PM2.5 长表)"}
M["roc_curve"] = {"table": "roc_demo", "params": {"y": R["label"], "value": R["prob"]},
                  "desc": "Wine 是否 class1 标签 + 酒精归一化概率"}

# 校验：覆盖全部 111 类型
from charting.base import CHART_TYPES  # noqa: E402
missing = [k for k in CHART_TYPES if k not in M]
extra = [k for k in M if k not in CHART_TYPES]
assert not missing, f"缺失映射: {missing}"
assert not extra, f"多余映射: {extra}"
assert len(M) == len(CHART_TYPES) == 111

# 校验：每张表推荐类型数 > 0（iris 必须被使用）
from collections import Counter
used = Counter(v["table"] for v in M.values())
print("各表使用次数:", dict(used))
assert used.get("iris", 0) > 0, "iris 旗舰表未被使用"

META["charts"] = M
META["total_chart_types"] = len(M)

out = os.path.join(os.path.dirname(__file__), "..", "data", "samples", "samples_meta.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(META, f, ensure_ascii=False, indent=2)
print(f"已写入 {out}：{len(M)} 个图表类型映射，覆盖 100%")
