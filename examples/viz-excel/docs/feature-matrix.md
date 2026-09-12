# VizExcel 功能矩阵（Feature Matrix）

> 对齐基准：EasyShu 能力（语雀文档 + 本地实证）；历史版本曾参照 Power BI 可视化官方分类（微软 Learn）。
> 状态：v21（2026-08-30，P20）——**①完成技能工作流 S1–S7 全部流程（S7 五道门禁产物补齐：test-result.json / verify_ribbon.py / 契约 138/138 / 全量渲染回归 111/111 / 前端 mock 22/22）②内置权威示例数据（对标鸢尾花权威性：UCI + 国家统计局 + Zachary，8 张小型表 + samples_meta.json 111 图表全覆盖映射 + 任务窗格「⑨ 示例数据」面板 + /api/samples 接口）**；P19 五维度已落地（交互/可编辑性 12/12+10/10/每命令独立图标 414 PNG/模块化 4+3 文件/技能建议）；FunctionName 双向一致 138/138；P18 图表辅助 4 项；P17 R 作品集与第三方包应用 8 种；P16 数据大屏增强；P15 统计检验/质量分析 10 种；P14 相关系数统计增强+Mantel；P13 截断图/堆积引导/ECharts6.0；P12 主题河流图/降维与聚类深化。
> 本文是 `docs/design.md` 的配套清单，标注每一项 VizExcel 已实现 / 未实现，方便后续迭代对照。

---

## 1. 图表类型矩阵（111 种，8 分类）

> v16（P15）：新增 10 种——概率分布图形 4 种：QQ 图 `qq_plot`（scipy probplot + Blom 理论分位数 + 正态参考线 + r 标注）+ PP 图 `pp_plot`（经验累积概率 vs 理论正态累积概率 + 对角线）+ 经验累积分布图 `ecdf`（样本阶梯 ECDF + 正态 CDF 叠加）+ 概率分布图 `prob_dist`（多列 KDE 核密度 + 正态拟合对比重叠）；质量分析SPC 4 种：运行图 `run_chart`（均值中心线 ±3σ 控制限，越限标红）+ XmR 控制图 `xmr_chart`（双面板单值 I 图 + 移动极差 MR 图，d2=1.128、D4=3.267）+ 均值-极差控制图 `xbar_r_chart`（子组数据，group 子组列，A2/D3/D4 常数表）+ 过程能力分析 `capability`（直方图 + 正态拟合 + 规格限 value=USL、names=LSL 可选 + Cp/Cpk）；R 作品集 2 种：山脊线图 `ridgeline`（ggridges 风格多列 KDE 沿 Y 堆叠错开）+ 棒棒图 `lollipop`（类别 x + 数值 y，点+竖线+数值标签）。全 mpl 静态（可回写 Excel），numpy/scipy 自实现零新依赖。Ribbon 8 组，103 种类型 100% 触达。

| VizExcel 类型 | 名称 | 引擎 | Power BI 对应 | EasyShu 对应 | 状态 |
|---|---|---|---|---|---|
| **比较与趋势** | | | | | |
| `bar` | 柱形图 | mpl | 柱形图 | 经典-柱形 | ✅ |
| `barh` | 条形图 | mpl | 条形图 | 经典-条形 | ✅ |
| `line` | 折线图 | mpl | 折线图 | 经典-时序 | ✅ |
| `area` | 面积图 | mpl | 面积图 | 新型-面积 | ✅ |
| `waterfall` | 瀑布图 | mpl | 瀑布图 | 新型-瀑布构成 | ✅ |
| `combo` | 组合图（柱+线） | mpl | 组合图（双轴） | ECharts 柱线混合 | ✅ v2 |
| `radar` | 雷达图 | mpl | 雷达图（自定义视觉） | PY-雷达 | ✅ v2 |
| `gantt` | 甘特图 | mpl | — | Vega-甘特 | ✅ v3 |
| `bullet` | 子弹图 | mpl | 子弹图（自定义视觉） | Vega-子弹 | ✅ v3 |
| `bar3d` | 3D 柱形图 | mpl | — | 3D-柱形 | ✅ v4 |
| `diverging` | 偏差图 | mpl | — | PY-偏差图 | ✅ v4 |
| `percent_stack` | 百分比堆积柱 | mpl | 100% 堆积柱 | — | ✅ v4 |
| `butterfly` | 蝴蝶图 | mpl | — | 特殊-蝴蝶 | ✅ v4 |
| `stack_bar` | 堆积柱 | mpl | — | 新型-堆积柱 | ✅ v5 |
| `stack_area` | 堆积面积 | mpl | — | 新型-堆积面积 | ✅ v5 |
| `percent_stack_area` | 百分比堆积面积 | mpl | — | 新型-百分比堆积面积 | ✅ v7 |
| `pyramid` | 金字塔图 | mpl | — | Other-金字塔 | ✅ v8 |
| `slope` | 坡度图 | mpl | — | Other-坡度 | ✅ v8 |
| `lollipop` | 棒棒图 | mpl | — | R 作品集·Lollipop | ✅ v16 |
| `dumbbell` | 哑铃图 | mpl | — | R 作品集·哑铃图（两点连线对比） | ✅ v18 |
| **部分与整体** | | | | | |
| `pie` | 饼图 | mpl | 饼图 | 经典-类别 | ✅ |
| `donut` | 圆环图 | mpl | 圆环图 | 新型-环形 | ✅ |
| `treemap` | 树状图 | mpl | 树状图 | PY-矩形树 | ✅ |
| `funnel` | 漏斗图 | mpl | 漏斗图 | 新型-漏斗 | ✅ |
| `waffle` | 华夫饼图 | mpl | — | PY-华夫饼 | ✅ v2 |
| `wordcloud` | 词云 | mpl | 词云（自定义视觉） | PY-词云 | ✅ v3 |
| `venn` | 维恩图 | mpl | — | PY-维恩 | ✅ v4 |
| `mosaic` | 马赛克图 | mpl | — | Other-马赛克 | ✅ v8 |
| **分布与关系** | | | | | |
| `scatter` | 散点图 | mpl | 散点图 | PY-散点 | ✅ |
| `bubble` | 气泡图 | mpl | 气泡图 | PY-气泡 | ✅ |
| `violin` | 小提琴图 | mpl | — | PY-小提琴 | ✅ v2 |
| `density2d` | 二维密度图 | mpl | — | PY-2D密度 | ✅ v2 |
| `bcg` | 波士顿矩阵 | mpl | — | 商业-波士顿矩阵 | ✅ v3 |
| `beeswarm` | 蜂群图 | mpl | — | PY-蜂群 | ✅ v3 |
| `scatter3d` | 3D 散点图 | mpl | — | 3D-散点 | ✅ v4 |
| `surface` | 3D 曲面 | mpl | — | 3D-曲面 | ✅ v5 |
| `stream` | 河流图 | mpl | — | Other-河流 | ✅ v8 |
| `ridgeline` | 山脊线图 | mpl | — | R 作品集·ggridges 山脊线 | ✅ v16 |
| `parallel_coords` | 平行坐标图 | mpl | — | R 作品集·平行坐标图（多列归一化折线） | ✅ v18 |
| `marginal_scatter` | 边际分布散点图 | mpl | — | R 作品集·带边际分布散点图 | ✅ v18 |
| `hexbin` | 六边形密度图 | mpl | — | R 作品集·六边形二维核密度图 | ✅ v18 |
| `contour_density` | 等高线二维密度图 | mpl | — | R 作品集·等高线二维核密度图 | ✅ v18 |
| **统计图表** | | | | | |
| `box` | 箱线图 | mpl | — | PY-箱形 | ✅ |
| `hist` | 直方图 | mpl | 直方图 | PY-直方 | ✅ |
| `heatmap` | 热力图 | mpl | 热力图 | PY-热力 | ✅ |
| `corr` | 相关系数矩阵 | mpl | — | PY-相关性 | ✅ |
| `corr_signif` | 相关系数显著性热力图 | mpl | — | 相关性热力图（显著性星号） | ✅ v15 |
| `corr_ci` | 相关系数置信区间热力图 | mpl | — | 相关性热力图（置信区间） | ✅ v15 |
| `mantel_test` | Mantel检验 | mpl | — | Mantel检验（双重相关性） | ✅ v15 |
| `pareto` | 帕累托图 | mpl | — | Vega-帕累托 | ✅ v2 |
| `density` | 核密度曲线 | mpl | — | PY-density | ✅ v5 |
| `qq_plot` | QQ 图（正态分位数-分位数） | mpl | — | R 概率分布图形·QQ 图 | ✅ v16 |
| `pp_plot` | PP 图（概率-概率图） | mpl | — | R 概率分布图形·PP 图 | ✅ v16 |
| `ecdf` | 经验累积分布图 | mpl | — | R 概率分布图形·经验累积分布 | ✅ v16 |
| `prob_dist` | 概率分布图 | mpl | — | R 概率分布图形·多图重叠 | ✅ v16 |
| `run_chart` | 运行图 | mpl | — | R 质量分析SPC·运行图（单值） | ✅ v16 |
| `xmr_chart` | XmR 控制图 | mpl | — | R 质量分析SPC·单值-移动极差图 | ✅ v16 |
| `xbar_r_chart` | 均值-极差控制图 | mpl | — | R 质量分析SPC·均值-极差控制图 | ✅ v16 |
| `capability` | 过程能力分析 | mpl | — | R 质量分析SPC·能力分析（直方图） | ✅ v16 |
| `pca` | PCA 主成分分析 | mpl | — | R-PCA 个体得分图+碎石 | ✅ v9 |
| `kmeans` | KMeans 聚类 | mpl | — | R-聚类散点图_kmeans | ✅ v9 |
| `dendrogram` | 层次聚类树状图 | mpl | — | R-层次聚类树状图 | ✅ v9 |
| `elbow` | 聚类手肘图 | mpl | — | R-聚类评估·手肘法 | ✅ v11 |
| `silhouette` | 聚类轮廓图 | mpl | — | R-聚类评估·轮廓系数 | ✅ v11 |
| `gmm` | GMM 高斯混合聚类 | mpl | — | R-聚类·GMM（EM 自实现） | ✅ v11 |
| `pam` | PAM 中心点聚类 | mpl | — | R-聚类·PAM/K-Medoids | ✅ v11 |
| `echarts_corr` | 相关系数热力图 | echarts | — | Vega·相关系数热力图 | ✅ v11 |
| `echarts_corr_stats` | 相关系数统计热力图 | echarts | — | 相关性热力图（html 交互版） | ✅ v15 |
| `fcm` | FCM 模糊聚类 | mpl | — | R-聚类·FCM（隶属度 m=2） | ✅ v12 |
| `gap_stat` | Gap 统计量图 | mpl | — | R-聚类评估·Gap 统计量 | ✅ v12 |
| `splom` | 矩阵散点图 | mpl | — | PY-SPLOM 矩阵散点 | ✅ v12 |
| `pca_biplot` | PCA 双标图 | mpl | — | R-PCA 双标图（factoextra Biplot，得分+载荷箭头） | ✅ v13 |
| `tsne` | t-SNE 降维 | mpl | — | R-t-SNE 高维数据降维 | ✅ v13 |
| `bic_aic` | BIC/AIC 准则图 | mpl | — | R-聚类评估·BIC/AIC | ✅ v13 |
| `dbscan` | DBSCAN 密度聚类 | mpl | — | R-聚类·DBSCAN | ✅ v13 |
| `mean_shift` | 均值漂移聚类 | mpl | — | R-聚类·均值漂移 | ✅ v13 |
| `errorbar` | 误差线柱图 | mpl | 误差线（分析窗格） | PY-误差线 | ✅ v2 |
| `lorenz` | 洛伦兹曲线 | mpl | — | R 第三方包·洛伦兹曲线（Gini） | ✅ v18 |
| `roc_curve` | ROC 曲线 | mpl | — | R 第三方包·ROC 曲线（AUC） | ✅ v18 |
| `forest_plot` | 森林图 | mpl | — | R FigureYa 系列·森林图（CI 误差棒） | ✅ v18 |
| **交互图表（ECharts）** | | | | | |
| `echarts_bar` | 交互柱形图 | echarts | 交互柱形 | ECharts 柱形 | ✅ |
| `echarts_line` | 交互折线图 | echarts | 交互折线 | ECharts 折线 | ✅ |
| `echarts_pie` | 交互饼图 | echarts | 交互饼图 | ECharts 圆形饼 | ✅ |
| `echarts_scatter` | 交互散点图 | echarts | 交互散点 | ECharts 散点 | ✅ |
| `echarts_radar` | 交互雷达图 | echarts | 雷达图 | ECharts | ✅ |
| `echarts_gauge` | 仪表盘 | echarts | 径向仪表图 | ECharts 仪表盘 | ✅ |
| `echarts_sankey` | 桑基图 | echarts | — | PY-桑基 | ✅ |
| `echarts_funnel` | 交互漏斗图 | echarts | 漏斗图 | ECharts | ✅ |
| `echarts_combo` | 交互组合图 | echarts | 组合图（双轴） | ECharts | ✅ v2 |
| `echarts_heatmap` | 交互热力图 | echarts | 热力图 | PY-热力 | ✅ v2 |
| `echarts_boxplot` | 交互箱线图 | echarts | — | PY-箱形 | ✅ v2 |
| `echarts_sunburst` | 旭日图 | echarts | 旭日图（自定义视觉） | ECharts 多层级 | ✅ v2 |
| `echarts_treemap` | 交互树状图 | echarts | 树状图 | PY-矩形树 | ✅ v2 |
| `echarts_candlestick` | K 线图 | echarts | — | ECharts 股票K线 | ✅ v2 |
| `echarts_calendar` | 日历图 | echarts | — | ECharts 日历图 | ✅ v2 |
| `echarts_rose` | 玫瑰图 | echarts | 环形图 | ECharts 圆形玫瑰 | ✅ v3 |
| `echarts_graph` | 关系图 | echarts | — | ECharts 和弦/关系 | ✅ v3 |
| `milestone` | 里程碑图 | echarts | — | ECharts 里程碑 | ✅ v5 |
| `echarts_chord` | 和弦图 | echarts | — | ECharts 和弦图 | ✅ v12 |
| `echarts_circle_treemap` | 圆形树状图 | echarts | — | ECharts 圆形树状图（Circle Packing） | ✅ v12 |
| `themeriver` | 主题河流图 | echarts | — | ECharts 主题河流图（ThemeRiver） | ✅ v13 |
| `echarts_truncated` | 截断柱状图 | echarts | — | ECharts 6.0 坐标轴截断柱状图（axisBreak） | ✅ v14 |
| `echarts_truncated_barh` | 截断条形图 | echarts | — | ECharts 6.0 坐标轴截断条形图（axisBreak） | ✅ v14 |
| `echarts_stack_guide` | 堆积柱颜色引导 | echarts | — | ECharts 堆积柱状图柱间颜色引导（引导带） | ✅ v14 |
| **地图** | | | | | |
| `echarts_map` | 中国/省市/七大区/世界地图 | echarts | 着色地图 | 地图制作-分级填色 | ✅（内置 中国/省市县/七大区/世界 geojson） |
| `echarts_map_bubble` | 地图气泡 | echarts | — | 地图-散点气泡 | ✅ v4 |
| `echarts_map_heat` | 插值热力（IDW/KDE/Kriging） | echarts | — | 地图-插值热力 | ✅ v6（KDE v7，Kriging v8） |
| **卡片与仪表** | | | | | |
| `kpi_card` | KPI 卡片 | mpl | 卡片 / KPI | 商业-关键指标 | ✅ v2 |
| `kpi_cards` | KPI 卡片组 | mpl | — | 商业-关键指标卡片组 | ✅ v8 |
| `gauge_mpl` | 进度环 | mpl | — | 商业-目标/记分 | ✅ v6 |
| **辅助功能** | | | | | |
| `small_multiples` | 多图神器（分面） | mpl | 小型序列图 Small multiples | 多图神器 | ✅ |
| **图表辅助** | | | | | |
| `alignChart` | 位置标定（最近图表对齐到选区） | Office.js shapes | — | 位置标定 | ✅ v19 |
| `chartSize` | 图表尺寸（统一全部图表宽高） | Office.js shapes | — | 图表尺寸 | ✅ v19 |
| `refreshChart` | 图表更新（选区重渲最近类型替换） | mpl 重渲 | — | 图表更新 | ✅ v19 |
| `colorPicker` | 取色器（选色应用到图表背景） | mpl 重渲 | — | 颜色拾取 | ✅ v19 |

> 标注 ✅ v2 = 本版本新增/补齐；其余为 v1 已有。

---

## 2. 能力矩阵（VizExcel vs Power BI vs EasyShu）

| 能力 | VizExcel | Power BI | EasyShu | 说明 |
|---|---|---|---|---|
| 功能区 Ribbon 全功能覆盖 | ✅ **VizExcel 独立选项卡 8 组 / 111 图表类型 100% 触达**（110 个菜单 Item + 多图神器顶层按钮）+ 数据整理/数据大屏/导出HTML/清空/位置标定/图表尺寸/图表更新/取色器等辅助命令，任务窗格全部功能均有 Ribbon 入口 | — | ✅ EasyShu 独立选项卡 | 选中数据 → 点按钮 → 出图；**P19 每命令独立图标（138 命令 × 3 尺寸）**；FunctionName 双向一致 138/138 |
| 数据读取 | ✅ 选区/整表 | ✅ | ✅ | Office.js 读 Excel |
| 静态图表 | ✅ mpl（可回写 Excel） | ✅ | ✅ | SVG+PNG 双输出 |
| 交互图表 | ✅ ECharts 28 种 | ✅ | ✅ ECharts/Vega/D3 | tooltip/legend/dataZoom |
| 主题系统 | ✅ 14 色 × 5 背景 | ✅ 报表主题 | ✅ 14 色 XML | 双引擎共享 |
| 切片器/筛选 | ✅ 前端联动 | ✅ | — | 勾选过滤重渲 |
| 分析增强 | ✅ 趋势线/均值线/参考线 | ✅ 分析窗格 | 部分 | 折线/散点 |
| 预测外推 | ✅ 折线线性回归外推（95% 置信带） | ✅ 预测 | — | 对标 Power BI 分析窗格·预测 |
| 异常检测 | ✅ 折线/散点 z-score 标注离群点 | ✅ 异常检测 | — | 对标 Power BI 分析窗格·异常 |
| 3D 图表 | ✅ 3D 柱形 / 3D 散点 / 3D 曲面 | — | ✅ 3D 图 | mplot3d |
| 数据大屏 | ✅ 多图拼版 + 导出 HTML + **预设模板 12 种**（经济/利润/电商/薪酬/库存/财务/销售/联动 + **P16 新增 世界各国经济/广东省经济/电商销售分析（含HTML文本）/联动柱形演示**）+ **看板联动筛选** + **HTML 文本卡片**（任意富文本块）+ **大屏导出样式升级**（响应式多列 + 指标卡风格） | — | ✅ DashBoard（EasyShu 6.7.5 数据大屏菜单 12 项） | 离线自包含；点击图表数据点全看板过滤；HTML 卡片渲染与导出均支持 |
| 地图（多范围） | ✅ 中国 / 省市县（13 个）/ 七大区 / 世界（geojson 内置） | — | ✅ 世界/国家/省市县 | 地图范围下拉 |
| 地图插值热力 | ✅ IDW / KDE / Kriging 三算法（RBF 近似克里金） | — | ✅ IDW/KDE/Kriging | numpy + scipy；algorithm 可选 |
| 堆积图 | ✅ 堆积柱 / 堆积面积 / 百分比堆积 / 百分比堆积面积 | — | ✅ 新型-堆积 | 多系列 |
| 密度图 | ✅ 核密度曲线（scipy） | — | ✅ PY-density | 多列对比 |
| PCA/聚类 | ✅ PCA 主成分 + PCA 双标图 + t-SNE 降维 + KMeans/FCM/GMM/PAM/DBSCAN/均值漂移 6 聚类法 + 手肘/轮廓/Gap/BIC-AIC 4 评估法 + 层次聚类树状图 + SPLOM | — | ✅ R-PCA/聚类分析 | numpy+scipy 全自实现（零新依赖）；评估法自动选 K |
| 统计检验 / 质量分析 | ✅ QQ 图 / PP 图 / 经验累积分布图 / 概率分布图 + 运行图 / XmR 控制图 / 均值-极差控制图（子组）/ 过程能力分析（Cp/Cpk） | — | ✅ R 概率分布图形 / R 质量分析SPC / R 作品集 | 对标 EasyShu R 目录；numpy+scipy 自实现零新依赖；xbar_r_chart 需 group 子组列 |
| R 作品集 + 第三方包应用 | ✅ 平行坐标图 / 哑铃图 / 洛伦兹曲线（Gini）/ 边际分布散点图 / 六边形密度图 / 等高线二维密度图 / ROC 曲线（AUC）/ 森林图（CI 误差棒） | — | ✅ R r-graph-gallery 作品集 / R 第三方包应用 | 对标 EasyShu R 目录；全 mpl 静态（可回写 Excel），numpy/scipy 自实现零新依赖 |
| 属性模板 | ✅ 保存/加载/删除（localStorage） | — | ✅ 属性模板 | 配置复用 |
| 数据整理 | ✅ 逆透视/透视 | ✅ Power Query | ✅ 数据整理 | `/api/transform` |
| 地图 | ✅ 中国省级 geojson | ✅ 多种地图 | ✅ 世界/全国/省市县 | 离线内置 |
| KPI 卡片 | ✅ kpi_card / **kpi_cards 卡片组** | ✅ 卡片/KPI | — | 大数字+同比 / 一行多指标 |
| 图表导出 | ✅ PNG/SVG | — | ✅ 图表导出 | 回写 Excel |
| 回写 Excel | ✅ shapes.addImage | — | ✅ | PNG 浮动物件 |
| 图表辅助功能 | ✅ 位置标定（最近图对齐到选区）/ 图表尺寸（统一宽高）/ 图表更新（选区重渲替换）/ 取色器（选色应用到背景，深色自动配浅色文字） | — | ✅ EasyShu「Excel图表辅助功能」菜单（位置标定/图表尺寸/图表更新/颜色拾取） | P18 新增；Web 加载项无法屏幕取色，取色器改为前端 color input 选色 |
| 多图神器（分面） | ✅ small_multiples | ✅ Small multiples | ✅ 多图神器 | 分组分面 |
| AI 生成图表 | ⏳ 规划中 | ✅ AI 视觉 | — | 阶段 6 后置 |

---

## 3. 接口清单

| 方法+路径 | 用途 | 状态 |
|---|---|---|
| `GET /api/health` | 健康检查 | ✅ |
| `GET /api/chart-types` | 图表类型注册表 | ✅ |
| `GET /api/theme` | 主题列表 | ✅ |
| `GET /api/last-chart` | 最近图表（Ribbon 导出用） | ✅ |
| `GET /api/icons` | P19 图标元数据（138 命令 → shape/kind/icon16） | ✅ v20 |
| `GET /api/samples` | P20 示例数据集列表（key/source/rows/columns/recommended） | ✅ v21 |
| `GET /api/samples/{key}` | P20 指定示例表内容（columns + rows + 来源 + 推荐图表映射） | ✅ v21 |
| `POST /api/chart` | 渲染图表 | ✅ |
| `POST /api/transform` | 数据整理（逆透视/透视） | ✅ v2 |
| 属性模板 | 前端 localStorage（非 API） | ✅ v3 |
| 异常检测 | 前端分析增强开关 → config.anomaly | ✅ v4 |
| 数据大屏看板 | 前端面板（添加/拼版/导出 HTML） | ✅ v5 |
| 看板联动筛选 | 点击 ECharts 数据点 → 按类别字段过滤全看板重渲染 + 清除联动 | ✅ v7 |
| 大屏预设模板 | 前端一键应用（经济/利润/电商/薪酬/库存/财务/销售/联动/世界各国经济/广东省经济/电商销售分析（含HTML文本）/联动柱形演示共 12 种） | ✅ v6（薪酬/库存 v7，财务/销售/联动 v8，P16 新增 4 种） |
| 大屏 HTML 文本卡片 | 添加自定义富文本块（KPI 说明/分析结论/使用说明），渲染与导出均支持 | ✅ v17 |
| 世界地图 | 前端地图下拉 → config.map（world geojson 内置） | ✅ v6 |
| 七大区地图 | 前端地图下拉 → config.map=regions（七大区 geojson 内置） | ✅ v8 |
| 省市县地图 | 前端地图下拉 → config.map（maps/ 目录 13 个省市 geojson 内置） | ✅ v9 |
| 插值算法 | 前端 algorithm 下拉 → config.algorithm（idw/kde/kriging） | ✅ v7（Kriging v8） |
| 聚类数 k | config.k（KMeans 聚类数，默认 3） | ✅ v9 |
| `GET/POST /api/config` | 配置持久化 | ✅ |
| `GET/POST /api/proxy` | 本机代理（默认受限） | ✅ |

---

## 3.5 任务窗格 UI（v10 修复）

- 图表类型区改为**两列网格 + 随 body 整体滚动**（`#panel-types max-height:none`，原 `max-height:170px` 无 overflow 导致图表按钮溢出覆盖下方「配置字段与样式」区，出现重叠/重影）。
- 「图表预览」区 min-height 300px 完整可见；图表超宽横向滚动。

## 3.6 P19 新增能力矩阵（v20）

| 能力 | 状态 | 说明 |
|---|---|---|
| 图表可编辑性（数据通道） | ✅ 12/12 | 插入写数据区 + 图片 name 记录 `VizExcel|type|地址` + updateChartFromDataArea 用数据区当前值重渲替换，数据区地址不变 |
| 图表可编辑性（样式通道） | ✅ 12/12 | ⑦ 图表编辑面板（标题/主题/背景/尺寸/显示数值）+ applyStyleToLastChart + btn-edit-apply 重渲替换 |
| 每命令独立图标 | ✅ 414 PNG | icon_map.py + make_icons_all.py 程序化 PIL 生成 138 命令 × 3 尺寸；manifest 每 Control/Item 独立 resid |
| 数据写回新工作表 | ✅ 10/10 | btn-writeback 把当前筛选数据集写入新工作表（含标题行） |
| 读取最近图信息 | ✅ 10/10 | btn-chart-info 遍历 shapes 读 VizExcel 图片 name，展示类型与数据区地址 |
| 前端模块化 | ✅ | app.js→app-core/render/dashboard/edit；commands.js→commands-core/charts/register，按序加载 |
| 后端图标元数据 | ✅ | src/charting/icons_meta.py + /api/icons（138 命令） |

## 3.7 P20 新增能力矩阵（v21）

| 能力 | 状态 | 说明 |
|---|---|---|
| 权威示例数据集 | ✅ 8 表 | `data/samples/`：UCI 鸢尾花 150×5 / 汽车油耗 398×9 / 葡萄酒 178×14 / 北京PM2.5 87×7 + 国家统计局第七次人口普查 31 省 + Zachary 空手道俱乐部 77×3 边表 + 派生 themeriver 435×3 / roc 178×4；全部有权威来源标注（samples_meta.json / README.md） |
| 111 图表全覆盖映射 | ✅ | `samples_meta.json`：每图表类型 → 推荐表 + 字段列索引映射（各表使用：iris 38 / auto_mpg 36 / china_population 17 / beijing_pm25 11 / karate 4 / wine 3 / themeriver 1 / roc 1） |
| 全量渲染回归门禁 | ✅ 111/111 | `scripts/samples_smoke.py`：读 samples_meta 映射 + 示例表 CSV → POST /api/chart 真实渲染全部 111 类型，输出 samples-test.json（mpl→svg / echarts→html + content 非空断言） |
| 示例数据 API | ✅ | `GET /api/samples`（列表：key/source/rows/columns/recommended）+ `GET /api/samples/{key}`（内容 + 推荐图表映射），读取 `data/samples` 实时 CSV |
| 任务窗格「⑨ 示例数据」面板 | ✅ 22/22 | `panel-samples`（sample-select / sample-chart / 写入工作表 / 一键演示 / sample-info）；app-samples.js 模块化加载；写入把示例表（含标题行）写入新工作表「Viz示例_xxx」，一键演示自动选推荐图表 + 应用字段映射 + 渲染 |
| 前端示例链路 mock 测试 | ✅ 22/22 | `scripts/test_p20_samples.js`：loadSamples → onSampleSelect → writeSampleToSheet → demoSample → applyRecommendedMapping → renderChart 全链路（vm + Office/Excel/DOM mock） |
| S7 门禁产物补齐 | ✅ | `test-result.json`（HTTP 冒烟 + 清单校验 passed）+ `verify_ribbon.py`（UIA 枚举 CustomTab，无宿主时优雅 SKIPPED） |

## 4. 已知边界 / 未实现（Non-goals）

- 自定义函数（`=函数()` 落单元格）——非 MVP 范围。
- 数据透视表语义（Power Pivot 层次）——依赖 Power BI 或 Excel 原生。
- 超大数据量（>万行）的分面/抽样优化——阶段 6 完善。
- AI 自然语言生成图表——阶段 6 后置。
- 地图仅覆盖中国省级（geojson 内置 35 个省级 feature），市县级按需扩展。
- 分析增强目前作用于折线/散点（趋势线/均值线/参考线/预测）；异常检测、扩展到更多图表类型属后续迭代。
- 词云依赖 `wordcloud` 库（已加入 requirements.txt，venv 已装）；维恩图依赖 `matplotlib-venn`（连带 scipy）。
- 地图气泡需 `names`（名称）+ `lat/lon`（经纬度）字段，气泡大小随 `value`。
- 3D 图对 `tight_layout` 有 warning（不影响渲染）。
- 数据大屏看板状态在前端内存（刷新任务窗格后清空），导出 HTML 为自包含快照。
- P16 数据大屏增强：HTML 文本卡片（`__html__` 看板项）内容为任意 HTML（加粗/列表/彩色文字等），渲染与导出均原样呈现；新增 4 个预设模板（世界各国经济看板用 world 地图 + 说明卡、广东省经济看板用内置广东 geojson（城市名匹配，如「广州市」）、电商销售分析含经营分析结论卡、联动柱形演示含联动效果说明卡）；导出大屏升级为响应式 auto-fit 多列 + header/指标卡/footer 深色风格。
- P18 图表辅助（v19）：位置标定/图表尺寸作用于工作表全部 Picture 图片（最近一张 / 全部），不区分是否为 VizExcel 生成；图表更新读取 `/api/last-chart` 最近类型 + 当前选区数据重渲（若最近图为交互 ECharts 类型，更新后插入为静态 PNG）；取色器改为前端 `<input type="color">` 选色（EasyShu 为屏幕取色，Web 加载项无法实现），应用到最近图表背景色（后端 `_resolve_bg` 支持自定义 hex，深色底自动配浅色文字网格）。
- 核密度依赖 `scipy`（随 matplotlib-venn 安装，已入 requirements）。
- 插值热力支持 IDW（反距离加权）/ KDE（核密度，带 value 权重，密度归一化 0-100）/ Kriging（scipy RBF 近似克里金，输出 clip 防极端外推）三算法，数据点范围外不做外推；grid 可调（默认 60）。
- 世界地图国家名用英文（如 China/France）；**省级地图数据用市名（如广州市），市级地图用区县名（如五华区）**；预设大屏模板字段用默认列索引（0/1/3），按实际数据调整。
- PCA/聚类至少需要 2 个数值列；KMeans 样本数需 ≥ 聚类数 k；层次聚类树状图叶标签来自 names 列；PCA 双标图/t-SNE/DBSCAN/均值漂移需 names 可选标注；**已修复列间完全共线（低秩）数据下 PCA 双标图渲染崩溃（协方差 jitter + 显式对称轴范围），共线数据正常出图**。
- 截断柱状/条形图（echarts_truncated/echarts_truncated_barh）需 ECharts 6.0（axisBreak 特性，本插件已升级内置 6.0.0）；break 断点列（可选）每行格式 `start|end`，也可用 config.breaks 全局字符串（`s1|e1,s2|e2`）兜底；断点列每行重复同一区间时自动去重合并；渲染后点图上「重置截断」按钮可展开/折叠断点。
- 堆积柱颜色引导（echarts_stack_guide）需 y 多列（≥2）形成堆积柱；前端渲染后自动计算相邻柱间分段并叠加半透明引导带（对标 EasyShu 堆积柱状图_柱间颜色引导），option 保持纯 JSON 可序列化（graphic 由前端渲染后追加）。
- 相关性统计增强（corr_signif / corr_ci / echarts_corr_stats）需 y 多选 ≥2 列；**P 值用 scipy.stats.pearsonr 且只算上三角镜像，保证 A-B 与 B-A 完全对称**；修正 P 值用 Benjamini-Hochberg FDR；95% 置信区间用 Fisher z 变换；恒值列（零方差）置 r=0、p=1；显著性三等级 * p<0.05 ** p<0.01 *** p<0.001；下三角不显著（p≥0.05）打 ×。
- Mantel 检验（mantel_test）需两组数值列（y 组1 + y2 组2，各 ≥2 列）且行数一致（≥4 行）；欧氏距离矩阵 + Pearson 相关（Mantel r）+ 排列检验（默认 999 次，可用 config.permutations 调低提速）估计 P 值；三子图：组1/组2 距离矩阵热力 + Mantel 散点与拟合线。
- 统计检验/质量分析图（P15）：QQ 图（qq_plot）/ PP 图（pp_plot）/ 经验累积分布图（ecdf）/ 运行图（run_chart）/ XmR 控制图（xmr_chart）需单数值列 y（QQ/PP 至少 4 个数值，ECDF 至少 2 个）；概率分布图（prob_dist）/ 山脊线图（ridgeline）需多列 y（≥1 列起，多列 KDE 对比/堆叠）；均值-极差控制图（xbar_r_chart）需 y 数值列 + group 子组列（≥4 个子组，A2/D3/D4 常数表按平均子组大小 n≈取整）；过程能力分析（capability）需 y 数值列（≥5 个数值）+ 可选 value=USL、names=LSL 规格限（无规格限时仅直方图 + 正态拟合，有 USL+LSL 时算 Cp/Cpk）；棒棒图（lollipop）需 x 类别 + y 数值；全部 mpl 静态（可回写 Excel），numpy/scipy 自实现零新依赖。
- P17 多维对比与统计分布图：平行坐标图（parallel_coords）需多列 y（≥2 列更佳，各列归一化后平行连线，单列退化为单线）；哑铃图（dumbbell）需 names + left + right（两端点连线，right 可大于或小于 left）；洛伦兹曲线（lorenz）需单数值列 y（累计占比 + 对角线 + Gini 系数，正值建议，负值会聚在 0 附近）；边际分布散点图（marginal_scatter）/ 六边形密度图（hexbin）/ 等高线二维密度图（contour_density）需 x + y 数值列（各 ≥3 个有效点，等高线用 scipy gaussian_kde，样本太少时 KDE 可能退化）；ROC 曲线（roc_curve）需 y（0/1 或 True/False 真实标签）+ value（预测概率/得分），**正负例必须并存**（≥5 个样本），AUC 用 np.trapezoid 计算；森林图（forest_plot）需 names + y（点估计）+ value（下限）+ err（上限），误差棒 + 零线参考（效应量为 0 / 比值比 1 附近自动适配）。全部 mpl 静态（可回写 Excel），numpy/scipy 自实现零新依赖。
