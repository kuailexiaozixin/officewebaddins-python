# VizExcel 内置权威示例数据集（data/samples/）

本目录提供 6 张**小型、权威、真实**的示例数据表，用于演示、教学与严谨测试 VizExcel
的全部图表功能（111 种图表 + 辅助功能 + 数据大屏 + 数据整理）。

> **权威性说明**：这些数据集与机器学习经典案例「鸢尾花（Iris）」同源或同级——
> 鸢尾花即出自 UCI Machine Learning Repository，本目录核心表同样来自 UCI；
> 中国人口表来自国家统计局《第七次全国人口普查公报（第三号）》；社交网络表来自
> 社会网络分析领域经典权威数据集（Zachary, 1977）。全部为真实观测数据，非合成。

## 数据集清单

| 文件 | 来源 | 行×列 | 覆盖场景 | 权威引用 |
|------|------|-------|---------|---------|
| `iris.csv` | UCI · Iris（Fisher, 1936） | 150×5 | 分类+4数值 → 统计/聚类/相关/箱线/小提琴/散点/雷达 | Fisher R.A. (1936) |
| `auto_mpg.csv` | UCI · Auto MPG（Quinlan, 1993） | 398×9 | 数值+分类+年份 → 比较/趋势/堆积/偏差/散点/热力 | Quinlan, UCI 1983-1993 |
| `wine.csv` | UCI · Wine Recognition（Forina, 1991） | 178×14 | 13化学特征+类别 → 相关矩阵/PCA/聚类/平行坐标 | Forina M. (1991) |
| `beijing_pm25_2010q1.csv` | UCI · Beijing PM2.5（00381，2010 Q1 日聚合） | 87×7 | 日期+OHLC风格 → 时序/日历/K线/甘特/里程碑/控制图 | Liang et al. (2015) |
| `china_population_2020.csv` | 国家统计局·第七次人口普查公报（第三号） | 31×5 | 省份+人口+经纬度 → 地图/地图气泡/插值热力/词云 | 国家统计局 (2021-05-11) |
| `karate_club.csv` | Zachary 空手道俱乐部社交网络（networkx 打包） | 77×3 | 边表（源/目标/权重） → 桑基/关系图/和弦图/主题河流 | Zachary W.W. (1977) |

## 每张表覆盖的图表类型（概览）

- **iris**：统计图表（box/violin/hist/density/corr/pca/kmeans/dendrogram/elbow/silhouette/
  gmm/pam/fcm/gap_stat/splom/pca_biplot/tsne/bic_aic/dbscan/mean_shift/qq/pp/ecdf/prob_dist/
  run_chart/xmr/xbar_r/capability/lorenz/ridgeline/beeswarm）、分布与关系（scatter/bubble/
  density2d/marginal_scatter/hexbin/contour_density/scatter3d/surface/parallel_coords）、
  比较与趋势（bar/line/area 按 species 聚合）、部分与整体（pie/donut/treemap/funnel/waffle/
  wordcloud/mosaic 按 species 计数）。
- **auto_mpg**：比较与趋势（bar/barh/line/area/waterfall/combo/radar/gantt/bullet/lollipop/
  dumbbell/bar3d/diverging/percent_stack/percent_stack_area/butterfly/stack_bar/stack_area/
  pyramid/slope）、部分与整体（pie/donut/treemap/funnel/waffle/wordcloud/echarts_circle_treemap/
  mosaic）、分布与关系（scatter/bubble/density2d/bcg/beeswarm/ridgeline/marginal_scatter/
  hexbin/contour_density/scatter3d/surface/stream）、统计图表（errorbar/forest_plot/heatmap/
  pareto）、辅助（small_multiples 按 origin 分组、kpi_cards）。
- **wine**：统计图表（corr/corr_signif/corr_ci/echarts_corr/box/hist/density/qq/pp/ecdf/
  prob_dist/lorenz/mantel_test）、分布与关系（violin/parallel_coords/radar）。
- **beijing_pm25**：时序（line/area/stream/echarts_line）、日历（echarts_calendar）、
  K线（echarts_candlestick，用 open/min/max/close 作 OHLC）、甘特/里程碑/坡度
  （gantt/milestone/slope 用日期序列）、控制图（run_chart/xmr_chart/capability）、
  主题河流（themeriver 用 series 分组）、卡片（kpi_card/gauge_mpl）。
- **china_population**：地图（echarts_map 省份名+人口）、地图气泡/插值热力
  （echarts_map_bubble / echarts_map_heat，用 lat/lon + 人口）、词云（wordcloud 省份+人口）、
  部分与整体（pie/donut/treemap/funnel/waffle 按省份人口）。
- **karate_club**：桑基（echarts_sankey 源→目标→权重）、关系图（echarts_graph）、
  和弦图（echarts_chord）、主题河流（themeriver）。

## 字段列索引（不依赖标题行，对齐引擎契约）

| 表 | 列0 | 列1 | 列2 | 列3 | 列4 | 列5 | 列6 | 列7 | 列8 |
|----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| iris | sepal_length | sepal_width | petal_length | petal_width | species | | | | |
| auto_mpg | mpg | cylinders | displacement | horsepower | weight | acceleration | model_year | origin | car_name |
| wine | class | alcohol | malic_acid | ash | alcalinity | magnesium | phenols | flavanoids | nf_phenols |
| beijing_pm25 | date | pm25_avg | pm25_min | pm25_max | pm25_open | pm25_close | hours | | |
| china_pop | province | short_name | population | lat | lon | | | | |
| karate | member_id | friend_id | weight | | | | | | |

## 如何使用

1. 打开 VizExcel 任务窗格 → 「示例数据」面板；
2. 选择一个示例表 → 一键「写入工作表」（新建工作表写入）或「读取演示」；
3. 选中数据后按 README 建议选择图表类型与字段映射，即可演示对应图表。

详细字段映射见 `samples_meta.json`（每个图表类型 → 推荐表 + 列索引建议）。
