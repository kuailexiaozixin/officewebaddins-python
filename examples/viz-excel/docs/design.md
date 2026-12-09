# VizExcel 插件设计方案（S1 产出 · v21）

> 依据 `OfficeWebAddIns-Python` 技能 `assets/design-template.md`（12 块）逐块填写。
> 目标：用 Python 在 Excel 中实现类似 Power BI 的可视化功能，补齐「Power Query + Power Pivot + 可视化」数据分析流程闭环的最后一环。
> 状态：v21（2026-08-30，P20）——**①完成技能工作流 S1–S7 全部流程（S7 五道门禁产物齐全：`test-result.json`（HTTP 冒烟 + 清单静态校验 passed）+ `verify_ribbon.py`（UIA 枚举，无宿主时优雅 SKIPPED）+ 契约 138/138 + 全量渲染回归 111/111 + 前端 mock 22/22）②内置权威示例数据（像鸢尾花一样权威：UCI 鸢尾花/汽车油耗/葡萄酒/北京PM2.5 + 国家统计局第七次人口普查 31 省 + Zachary 空手道俱乐部社交网络，`data/samples/` 8 张小型表 + `samples_meta.json` 111 图表全覆盖映射 + 任务窗格「⑨ 示例数据」面板：写入工作表 + 一键演示双入口，`/api/samples` + `/api/samples/{key}` 接口）**；P19 五维度已落地（交互/可编辑性 12/12+10/10/每命令独立图标 414 PNG/模块化 4+3 文件/技能建议）；P18 图表辅助 4 项；111 种图表类型在功能区 100% 触达（Ribbon 8 组，FunctionName 138）；**本轮仅参照 EasyShu**；本文与 `task_plan.md`、`progress.md`、`调研发现.md`、`docs/feature-matrix.md`、`docs/user-guide.md`、`docs/skill-improvement.md` 配套。

---

## 0. 元信息

| 项 | 值 |
|---|---|
| 项目名称 | VizExcel |
| 日期 | 2026-08-30（v18 更新） |
| 作者/负责人 | 灵犀（按用户拍板） |
| 关联技能 | OfficeWebAddIns-Python（S1–S8） |
| 状态 | 已确认（阶段 1–5 已落地，阶段 6 打包交付进行中） |

---

## 1. 目标定位（要解决什么问题）

- **一句话**：给 Excel 用户一个「选中数据 → 一键出图 → 交互查看 → 回写 Excel → 数据整理 → 洞察分析」的可视化加载项，全部由 Python 后端驱动，无需离开 Excel、无需装 Python。
- **背景/动机**：Power BI 三大模块中，Power Query、Power Pivot 已在 Excel 内置，唯独**可视化**缺失（Power View 已被移除）。本项目用 Python 数据可视化能力（matplotlib / ECharts / pandas）把它补进 Excel，形成完整数据分析流程闭环。
- **对标基准**：
  - **Power BI 可视化**（微软 Learn 官方文档）：图表分类基准（比较与趋势 / 部分整体 / 分布关系 / 统计 / 地图 / 卡片 KPI / AI）+ 分析窗格 + 小型序列图 + 数据整理（Power Query 逆透视）。
  - **EasyShu**（语雀文档 + 本地安装目录 `C:\Users\贺新\AppData\Roaming\EasyShu`）：图表能力、PY 契约（matplotlib Agg + 微软雅黑 + SVG 文本）、14 种主题配色（ColorTheme XML）、数据整理（逆透视）。
- **成功标准（可量化）**：
  - 覆盖 **70 种图表类型**（8 分类，对齐 EasyShu）。
  - 契约回归门禁 **70/70 全绿**；`smoke_test` passed=true。
  - 打包单文件 EXE，用户双击即用、可卸载。

## 2. 宿主形态（跑在哪个 Office 里）

- **宿主**：Excel（`<Host Name="Workbook"/>`）。
- **承载形态**：**功能区（Ribbon，对标 EasyShu）+ 任务窗格**双入口——
  - Ribbon：**VizExcel 独立选项卡 8 个组全覆盖**（VizExcel / 经典图表 / 部分与整体 / 分布与统计 / 交互图表 / 地图 / 卡片仪表 / 辅助），111 种图表类型按钮（110 菜单 Item + 多图神器顶层按钮）+ 数据整理/数据大屏/导出HTML/清空/位置标定/图表尺寸/图表更新/取色器等辅助命令（**图表辅助 4 项对标 EasyShu「Excel图表辅助功能」菜单**），选中数据 → 点按钮 → 图表直接插入工作表（交互图打开面板），对标 EasyShu「选中数据 → 点按钮 → 出图」的核心体验。
  - 任务窗格：精细配置 / 交互图表 / 切片器 / 分析增强 / 数据整理 / 主题切换主界面。
- **目标用户**：会用 Excel、需要图表可视化但不装 Python 的终端用户（→ 走 EXE 打包，S8）。
- **运行环境**：Windows 桌面（WebView2 渲染前端，本地 HTTPS 后端）；Mac/Web/移动端本期不支持。

## 3. 功能范围（做什么 / 不做什么）

- **核心功能**（已落地）：
  - [x] **Ribbon 功能区（对标 EasyShu）**：VizExcel 独立选项卡 **8 组全覆盖**——VizExcel（打开面板/读取选区）+ 经典图表 + 部分与整体 + 分布与统计 + 交互图表 + 地图 + 卡片仪表 + 辅助（多图神器/导出PNG/插入Excel/主题/数据整理/数据大屏/导出HTML/清空图表/**位置标定/图表尺寸/图表更新/取色器**）；选中数据 → 点按钮 → mpl 静态图插入 PNG / ECharts 交互图打开面板；**任务窗格全部功能均有 Ribbon 入口**。
  - [x] 数据接入：Office.js 读取 Excel 选区 / 整表 → JSON。
  - 图表类型（**111 种，8 分类**，按 EasyShu）：
    - 比较与趋势（mpl 20）：柱 bar / 条 barh / 折线 line / 面积 area / 瀑布 waterfall / 组合 combo / 雷达 radar / 甘特 gantt / 子弹 bullet / 3D柱 bar3d / 偏差图 diverging / 百分比堆积 percent_stack / 百分比堆积面积 percent_stack_area / 蝴蝶图 butterfly / 堆积柱 stack_bar / 堆积面积 stack_area / **金字塔图 pyramid**（人口结构男女双向）/ **坡度图 slope**（两时点涨跌连线）/ **棒棒图 lollipop**（类别 x + 数值 y，点+竖线+数值标签）/ **哑铃图 dumbbell**（每项 left/right 两点连线，直观对比两时点/两方案）。
    - 部分与整体（mpl 8 + echarts 1）：饼 pie / 圆环 donut / 树状 treemap / 漏斗 funnel / 华夫饼 waffle / 词云 wordcloud / 维恩图 venn / **马赛克图 mosaic**（值比例分层马赛克）/ **圆形树状图 echarts_circle_treemap**（Circle Packing 圆堆，visualMap 映射圆大小）。
    - 分布与关系（mpl 14）：散点 scatter / 气泡 bubble / 小提琴 violin / 二维密度 density2d / 波士顿矩阵 bcg / 蜂群图 beeswarm / 3D散点 scatter3d / 3D曲面 surface / **河流图 stream**（中轴上下交替流图）/ **山脊线图 ridgeline**（ggridges 风格，多列核密度沿 Y 轴堆叠错开）/ **平行坐标图 parallel_coords**（多列归一化折线，展示多维模式）/ **边际分布散点图 marginal_scatter**（主散点 + 上/右边缘直方图）/ **六边形密度图 hexbin**（六边形分箱着色展示点密度）/ **等高线二维密度图 contour_density**（高斯核 KDE 等高线 + 填充）。
    - 统计图表（mpl 33 + echarts 1）：箱线 box / 直方 hist / 热力 heatmap / 相关系数 corr / 帕累托 pareto / 误差线 errorbar / 核密度 density / **PCA 主成分分析 pca**（numpy 特征分解，PC1/PC2 得分图 + inset 碎石图，可分组着色）/ **KMeans 聚类 kmeans**（scipy kmeans2，PCA 投影按簇着色 + 簇中心）/ **层次聚类树状图 dendrogram**（scipy hierarchy，ward 法）/ **聚类手肘图 elbow / 聚类轮廓图 silhouette / GMM 高斯混合 gmm / PAM 中心点 pam / FCM 模糊聚类 fcm / Gap 统计量 gap_stat / 矩阵散点 SPLOM splom / BIC-AIC 准则图 bic_aic / DBSCAN 密度聚类 dbscan / 均值漂移 mean_shift / t-SNE 降维 tsne / PCA 双标图 pca_biplot**（全部 numpy+scipy 自实现，零新依赖）/ **交互相关系数热力图 echarts_corr** / **QQ 图 qq_plot**（scipy probplot，理论分位数 vs 样本分位数 + 正态参考线）/ **PP 图 pp_plot**（经验累积概率 vs 理论正态累积概率 + 对角线）/ **经验累积分布图 ecdf**（样本阶梯 ECDF + 正态 CDF 叠加）/ **概率分布图 prob_dist**（多列核密度 KDE + 正态拟合对比重叠）/ **运行图 run_chart**（时序单值 + 中心线 + ±3σ 控制限，越限标红）/ **XmR 控制图 xmr_chart**（双面板：单值 I 图 + 移动极差 MR 图，d2=1.128、D4=3.267）/ **均值-极差控制图 xbar_r_chart**（子组数据，A2/D3/D4 常数表，双面板均值/极差）/ **过程能力分析 capability**（直方图 + 正态拟合 + 规格限 USL/LSL 可选 + Cp/Cpk）/ **洛伦兹曲线 lorenz**（累计占比曲线 + 对角线 + Gini 系数，衡量不平等度）/ **ROC 曲线 roc_curve**（真实标签 + 预测概率，TPR/FPR 扫描 + AUC）/ **森林图 forest_plot**（点估计 + 置信区间误差棒 + 零线参考）。
    - 交互图表（ECharts 23）：bar / line / pie / scatter / radar / gauge / sankey / funnel / combo / heatmap / boxplot / sunburst / treemap / candlestick / calendar / rose（玫瑰）/ graph（关系）/ milestone（里程碑）/ **和弦图 chord** / **圆形树状图 circle_treemap** / **主题河流图 themeriver** / **截断柱状图 echarts_truncated**（ECharts 6.0 axisBreak 坐标轴截断，可展开/折叠断点）/ **截断条形图 echarts_truncated_barh** / **堆积柱颜色引导 echarts_stack_guide**（前端 convertToPixel 计算柱间分段 + graphic 半透明引导带）。
    - 地图（ECharts 3）：中国/省市/七大区/世界地图 echarts_map（**地图范围下拉含中国/中国七大区/世界 + 13 个省、直辖市与城市**，如广东/江苏/浙江/北京/上海/昆明等）+ 地图气泡 echarts_map_bubble + 插值热力 echarts_map_heat（**内置中国省级 + 省市县 + 七大区 + 世界 geojson，离线可用；插值热力支持 IDW / KDE / Kriging 三算法，前端可选**）。
    - 卡片与仪表（mpl 3）：**KPI 卡片 kpi_card**（大数字 + 同比）+ **KPI 卡片组 kpi_cards**（一行多指标卡，对标 EasyShu 关键指标卡片组）+ **进度环 gauge_mpl**（半圆仪表，目标/记分）。
    - 辅助功能（mpl 1 + 图表辅助 4）：small_multiples（分面小多图，对标 EasyShu 多图神器）+ **位置标定 alignChart（最近图表对齐到选区）/ 图表尺寸 chartSize（统一宽高）/ 图表更新 refreshChart（选区重渲最近类型）/ 取色器 colorPicker（选色应用到背景色）**，对标 EasyShu「Excel图表辅助功能」菜单。
  - [x] 主题系统：14 种配色（EasyShu ColorTheme 实证）+ 5 种背景风格，双引擎共享。
  - [x] 交互式图表：ECharts 5.5.1 离线本地化（tooltip / legend / dataZoom）。
  - [x] 切片器 / 筛选联动：前端控件过滤数据源后重新渲染。
  - [x] 图表导出：PNG / SVG（base64）+ 回写 Excel（shapes.addImage 插 PNG）。
  - [x] **分析增强（对标 Power BI 分析窗格）**：折线/散点图叠加**趋势线（线性拟合）/ 均值线 / 参考线** + 折线**预测外推（线性回归延伸到未来 N 期，带 95% 置信带）** + **异常检测（z-score 标注离群点）**，前端一键开关。
  - [x] **属性模板（对标 EasyShu 属性模板）**：保存当前图表配置（字段映射 + 主题 + 分析）为命名模板，一键加载/删除，localStorage 持久化。
  - [x] **数据大屏看板（对标 EasyShu DashBoard）**：把多个图表（类型+配置）添加到看板 → 任务窗格内拼版渲染（grid）→ **导出独立 HTML 大屏**（内嵌 echarts.min.js 离线自包含，深色大屏样式）；**预设模板 12 种**（经济/利润/电商/薪酬/库存/财务能力/销售经营/联动柱形 + P16 新增 世界各国经济 / 广东省经济 / 电商销售分析（含HTML文本）/ 联动柱形演示）一键生成图表组合；**看板联动筛选**——点击任一 ECharts 图的数据点，自动按该图类别字段过滤全看板数据并重渲染，可一键清除联动；**HTML 文本卡片**——添加自定义富文本块（KPI 说明/分析结论/使用说明等），渲染与导出均支持（对标 EasyShu 6.7 电商销售分析_演示添加html文本）；**大屏导出样式升级**——响应式多列自适应 + header/指标卡/footer 深色大屏风格（对标 EasyShu 大屏 metrics + charts 布局）。
  - [x] **世界地图**：`echarts_map` 支持 map=china/world（前端地图范围下拉切换），内置世界 geojson（180 国家，离线）。
  - [x] **数据整理（对标 Power Query / EasyShu）**：**逆透视（宽→长）/ 透视（长→宽）**，`/api/transform`，结果写回 Excel。
  - [x] **地图数据包**：中国省级 geojson 内置 `webroot/assets/china-geojson.json`，前端 `echarts.registerMap` 离线渲染。
- **辅助功能**（阶段 5 剩余 / 阶段 6）：分析增强扩展到更多图表（异常检测）、自然语言生成图表（AI，可后置）。
- **明确不做（Non-goals，MVP）**：自定义函数（`=函数()` 落单元格）、SSO 登录、多宿主（仅 Excel）、Mac / Web / 移动端。
- **版本路线**：阶段 1–4（MVP）→ 阶段 5（进阶，已部分完成）→ 阶段 6（打包交付）。

## 4. 数据流（数据从哪来、到哪去）

- **数据来源**：Excel 当前工作簿的活动工作表（选区优先，其次整表）。
- **数据流向图**：
  ```
  Excel 选区/整表
      │  Office.js 读取（ctx.sync 铁律）
      ▼
  前端 taskpane（webroot/）── POST /api/chart {chart_type, data, config} ──► 后端 Python
      │                         POST /api/transform {operation, data, config}  │
      │  ←─ {format: svg/html, content, base64, png_base64} / {columns, rows}─  │
      ▼                                                                        ▼
  任务窗格渲染（SVG 静态 / ECharts 交互）                                src/charting/ 引擎 + transform
      │                                                                  matplotlib / ECharts / pandas
      ▼
  回写 Excel（PNG 浮动物件 / 转换结果写回 A1） / 导出 PNG/SVG
  ```
- **数据形态**：`data = {columns: [标题...], rows: [[...]]}`；字段映射用**列索引**（不依赖标题行，对齐 EasyShu PY 模板规范）；字段值可为「单值或数组」（如 `y`）。
- **数据量级与边界**：当前支持常规选区（数千行内）；超大数据量走分面/抽样降级（后续优化，见第 8 块）。

## 5. 接口契约（前后端如何通信）

- **后端框架**：FastHTML（`src/app.py`），uvicorn 起 HTTPS。
- **统一约定**：端口 **3141**；HTTPS 自签证书；`/api/health`、`/api/config`、`/api/proxy` 为技能标准路由。
- **业务 API**：
  | 方法+路径 | 入参 | 出参 |
  |---|---|---|
  | `GET /api/chart-types` | — | 图表类型注册表 `[{type, engine, cat, name, params}]` |
  | `GET /api/theme` | — | 主题列表 `[{key, name, colors}]` |
  | `GET /api/last-chart` | — | 最近一次图表（供 Ribbon 导出/插入命令取用） |
  | `POST /api/chart` | `{chart_type, data:{columns, rows}, config:{x,y,z,names,value,group,start,end,target,left,right,lat,lon,open,close,low,high,err,line,compare,agg,theme,bg_style,title,width,height,dpi,show_values,trendline,mean_line,reference,predict,anomaly,...}}` | `{format:'svg'\|'html', content, base64, png_base64, engine, chart_type}`；未知类型 400、引擎异常 500 |
  | `POST /api/transform` | `{operation:'unpivot'\|'pivot', data:{columns, rows}, config:{id_cols, value_cols, row_cols, col_col, value_col, agg, var_name, value_name}}` | `{columns, rows}`；逆透视宽→长 / 透视长→宽；错误操作 400 |
- **字段映射约定**：`config` 里各字段均为**列索引**；`y` 可为单值或数组；引擎按类型语义解析（详见 `src/charting/base.py`）。分析增强字段 `trendline` / `mean_line` / `reference` 为配置开关，不映射列。
- **幂等与状态**：后端无状态（图表渲染/数据转换纯函数）；跨会话配置（主题偏好等）走 `/api/config` 持久化到 `data/config.json`。

## 6. 核心模块（代码如何组织）

- **目录结构**（`viz-excel/`）：
  ```
  viz-excel/
  ├── manifest.xml          # Host=Workbook，SourceLocation→127.0.0.1:3141/taskpane.html，Ribbon 按钮
  ├── src/
  │   ├── app.py            # FastHTML 后端 + /api/chart + /api/chart-types + /api/theme + /api/transform
  │   ├── main.py           # EXE 入口：证书信任→环回豁免→注册→起服务→开宿主
  │   ├── installer.py / uninstall.py / cert_manager.py
  │   └── charting/         # 图表引擎包
  │       ├── base.py       # 111 种图表类型注册表（engine/cat/params）
  │       ├── theme.py      # 14 主题 + 5 背景风格
  │       ├── mpl_engine.py # matplotlib 静态引擎（SVG+PNG 双输出，含 KPI 卡片与 23 种 mpl 图）
  │       ├── echarts_engine.py  # ECharts 交互引擎（16 种 option）
  │       └── transform.py  # 数据整理：逆透视（宽→长）/ 透视（长→宽）
  ├── webroot/              # 前端：taskpane.html + css + js/app.js + js/commands.js + commands.html + lib/echarts.min.js
  │                         #       + assets/china-geojson.json（中国省级地图数据包，离线内置）
  ├── scripts/              # build_exe / smoke_test / chart_smoke / sideload / validate_manifest ...
  ├── data/                 # config.json（运行时）、demo 验证截图
  └── requirements.txt      # fasthtml / uvicorn / matplotlib / pandas / numpy / pillow / requests / cryptography / pyinstaller
  ```
- **引擎/技术选型**：matplotlib（静态，可回写 Excel）+ ECharts 5.5.1（交互，任务窗格展示）双轨；pandas/numpy 数据处理。
- **关键算法/流程**：`render_chart(chart_type, data, config)` 依注册表路由到 mpl/echarts 引擎 → 生成 SVG/option → 统一 payload；`transform.unpivot/pivot` 纯函数转换宽表↔长表；分析增强经 `_apply_analysis()` 叠加趋势线/均值线/参考线。
- **职责边界**：前端只读数据 + 渲染 + 回写；后端只生成图 / 转换数据；**后端绝不调宿主接口**（Office.js 只在 WebView2 内）。

## 7. UI/UX（用户怎么用）

- **入口与布局**：
  - **Ribbon（对标 EasyShu）**：V1_0 + OfficeTab TabHome（挂 Excel「开始」选项卡）+ 菜单化分组，多分组图表按钮 + 辅助。
  - **任务窗格**：数据读取 → 图表类型（分组 chips）→ 字段映射 → 主题/背景/标题 → 分析增强（趋势线/均值线/参考线/预测周期/异常检测）→ 属性模板（保存/加载/删除）→ 图表预览 → 导出/回写 + 切片器 + **数据整理面板（逆透视/透视 → 写回 Excel）** + **数据大屏面板（添加多图/拼版渲染/导出 HTML）**。
- **交互流程（Ribbon 一键出图）**：选中数据区域 → 点 Ribbon 图表按钮 →（静态图）后端生成 PNG 直接插入工作表 /（交互图）打开任务窗格并自动用该类型渲染 → 辅助按钮导出 PNG / 插入 Excel。
- **交互流程（任务窗格精细配置）**：点「打开面板」→ 读数据 → 选类型 → 映射字段 →（可选）分析增强 → 生成 → 切片器 / 主题 → 插入 Excel。
- **交互流程（数据整理）**：读数据 → 选逆透视/透视 → 填列索引 → 执行转换 → 结果写回 Excel A1。
- **关键交互**：图表类型分组选择、字段映射下拉（自动按注册表 params 生成）、主题切换即时刷新、切片器多值筛选联动、分析增强开关、KPI 卡片聚合方式选择、导出 PNG/SVG、插入 Excel、数据整理转换。
- **视觉规范**：14 主题色 + 5 背景（对齐 EasyShu ColorTheme）；中文字体微软雅黑（matplotlib `font.sans-serif` 优先）；SVG 文本可复制（`svg.fonttype='none'`）。
- **无障碍/边界**：任务窗格整体可滚动；**图表类型区两列网格 + 随 body 整体滚动（v10 修复重叠，不再截断溢出覆盖配置区）**；底部「图表预览」区 min-height 300px 完整可见；图表超宽滚动；空数据/缺字段给出明确错误提示。地图类型需用完整省级名（如「广东省」）匹配 geojson。启动脚本检测 Excel 进程，提示先关闭旧实例避免 Ribbon 命令缓存不刷新。

## 8. 性能（快不快）

- **首屏/生成耗时目标**：数千行内数据，选中→出图秒级（mpl/ECharts 单图 < 1s）。
- **优化手段**：ECharts 本地化单文件 + office.js 本地化；SVG 文本 `fonttype=none` 减小体积；后端无状态（便于未来加缓存）；PNG DPI 可控；地图 geojson 本地内置避免运行时下载。
- **资源占用**：单图表内存占用低；端口 3141 独占（多实例需换端口并同步 manifest）。
- **瓶颈预案**：超大行数 → 分面 / 抽样 / 提示降级（阶段 5 完善）。

## 9. 部署（怎么交付给用户）

- **交付形态**：开发期源码运行（`启动.bat`）；交付期单文件 EXE（`dist/VizExcel.exe`，双击即用，用户端无需装 Python）。
- **打包方案**：`scripts/build_exe.py`（含 webroot + 依赖 + 证书逻辑 + manifest 进 `_MEIPASS`）。
- **首次运行**：管理员运行一次完成证书信任 + 环回豁免 + 注册 → 之后普通双击即起服务并打开 Excel（sideload 容器启动，Ribbon 命令渲染必要条件）。
- **卸载**：`卸载.bat` / EXE `--uninstall`（清注册表 `WEF\Developer\{GUID}` + 缓存）。

## 10. 测试（怎么证明它能跑）

- **自动化门禁**：
  - `scripts/smoke_test.py`：manifest 校验 + health/taskpane 双 200 + office.js → `test-result.json`。
  - `scripts/chart_smoke.py`（契约回归）：遍历 **111 种**图表类型批量 POST `/api/chart`，断言 200 + format/content 匹配 → `chart-test.json`（当前 111/111 全绿）。
  - `scripts/validate_manifest.py`：清单静态校验。
  - `scripts/verify_office_host.py`：真实 Excel 宿主自动侧载断言（`real_office_verified` 诚实语义）。
- **契约回归重点**：改引擎/注册表后必跑 `chart_smoke.py`，防前后端契约漂移（v1 曾出现注册表 39 种、引擎实现 25 种、14 种有注册无实现的漂移，v2 已全部补齐并纳入回归）。
- **人工验证清单**：真实 Excel 侧载渲染、中文无乱码、切片器联动、图表回写 Excel、数据整理写回、地图渲染、卸载干净。
- **验收标准**：smoke + 契约回归（111/111）全绿；关键用户流程（读数据→出图→回写→模板复用→预测→异常检测→看板导出→世界地图/省市县/插值热力三算法→看板联动→PCA/聚类→统计检验/质量分析→多维对比/统计分布图）手工通过。

## 11. 安全（数据与密钥）

- **数据敏感度**：单元格数据**全程本机处理**，不经外网；前端只发本地数据给本机后端。
- **本地优先**：完全离线可用（ECharts、证书、引擎、地图 geojson 均本地）；无远程调用（无 AI 时）。
- **权限最小化**：manifest 仅请求任务窗格 + Ribbon 所需权限；后端只监听 `127.0.0.1`；`/api/proxy` 默认仅允许本机（`ALLOW_PRIVATE_TARGETS`）。
- **HTTPS/证书**：自签证书（SAN 含 localhost+127.0.0.1）装入信任库 + WebView2 环回豁免；防中间人；不暴露局域网。

## 12. Roadmap（分期路线）

| 阶段 | 内容 | 里程碑/门禁 |
|---|---|---|
| P0 阶段 1–2（MVP 闭环） | 数据接入 + 静态图 + 回写 Excel | ✅ smoke passed=true |
| P1 阶段 3–4（交互 + 主题 + 辅助） | ECharts 交互图 + 14 主题 + 分面 + 切片器 + 导出 | ✅ 契约回归全绿 |
| P1.5 Ribbon 功能区 | 多分组图表按钮 + FunctionFile 命令 | ✅ manifest 校验 + 命令脚本回归 |
| P2 阶段 5（进阶，v3 已完成大半） | **补齐 14 种契约缺口 + KPI 卡片 + 分析增强 + 数据整理 + 地图数据包** | ✅ 契约回归 40/40；smoke passed=true；transform e2e 通过 |
| P2.5 阶段 5（v3 新增） | **再增 7 种图表（甘特/子弹/波士顿/蜂群/词云/玫瑰/关系）+ 属性模板 + 折线预测** | ✅ 契约回归 47/47；smoke passed=true |
| P3 阶段 5（v4 新增） | **再增 7 种（3D柱/3D散点/偏差图/百分比堆积/维恩/蝴蝶/地图气泡）+ 异常检测** | ✅ 契约回归 54/54；smoke passed=true |
| P4 阶段 5（v5 新增） | **再增 5 种（堆积柱/堆积面积/核密度/3D曲面/里程碑）+ 数据大屏看板（导出 HTML）** | ✅ 契约回归 59/59；smoke passed=true |
| P5 阶段 5（v6 新增） | **再增 2 种（插值热力/进度环）+ 世界地图 + 大屏预设模板** | ✅ 契约回归 61/61；smoke passed=true |
| P6 阶段 5（v7 新增） | **再增 1 种（百分比堆积面积）+ 插值热力 KDE 算法 + 看板联动筛选 + 薪酬/库存大屏模板** | ✅ 契约回归 62/62；smoke passed=true |
| P7 阶段 5（v8 新增） | **再增 5 种（KPI 卡片组/金字塔/坡度/河流/马赛克）+ 插值热力 Kriging 算法 + 中国七大区地图 + 财务/销售/联动 3 大屏模板** | ✅ 契约回归 67/67；smoke passed=true |
| P8 阶段 5（v9 新增） | **再增 3 种（PCA 主成分分析/KMeans 聚类/层次聚类树状图）+ 省市县细分地图（13 个省/直辖市/市）** | ✅ 契约回归 70/70；smoke passed=true |
| P9 阶段 5（v10 修复/增强） | **修复任务窗格 UI 重叠 + 功能区全功能覆盖（8 组/83 按钮，70 种图表类型 100% 触达）+ 交互图补齐（漏斗/箱线/热力/里程碑 4 种）** | ✅ 契约回归 70/70 + manifest XML + 命令双向一致 91/91 + smoke passed=true |
| P9.5 阶段 5（v10 续） | **修复交互图命令真根因（Settings 无 setAsync → 后端 /api/pending 命令队列）+ Ribbon 交互图自动插入 Excel（echarts getDataURL 补 PNG + 重试）** | ✅ 真实环境探针 addImage-ok + mock 19/19 + 契约 70/70 |
| P10 阶段 5（v11 新增） | **聚类分析深化（手肘图/轮廓图/GMM 高斯混合/PAM 中心点，对标公众号「左手 PCA 右手聚类」）+ 交互相关系数热力图（对标 Vega 热力图）+ 大屏嵌入本地图片（对标 EasyShu 6.6 大屏时代，FileReader base64 内嵌离线可用）** | ✅ 契约回归 75/75 + mock 5/5 渲染 + 导出 5/5 断言 + manifest 校验 passed |
| P11 阶段 5（v12 新增） | **聚类分析再深化（FCM 模糊 C 均值隶属度 m=2 / Gap 统计量图均匀随机参考数据评估最佳聚类数 / SPLOM 矩阵散点图对角线直方图，对标公众号「左手 PCA 右手聚类」）+ 交互和弦图（节点流量矩阵）+ 交互圆形树状图（Circle Packing，visualMap 映射 symbolSize 避 lambda 序列化坑）+ 大屏嵌入本地 geojson 地图（FileReader readAsText + echarts.registerMap，对标 EasyShu 6.6 大屏可嵌本地地图）** | ✅ 契约回归 80/80 + mock 5/5 渲染 + 后端渲染 5/5 + manifest 校验 passed + 命令双向一致 80/80 |
| P12 阶段 5（v13 新增） | **主题河流图（ThemeRiver，x 时间 + series 主题 + y 数值彩带堆叠，对标公众号①6.6 大屏时代）+ 降维与聚类再深化（PCA 双标图得分+载荷向量箭头 / t-SNE 自实现困惑度二分+标准梯度 / BIC-AIC 准则图 GMM-EM 自动选 K / DBSCAN 密度聚类 eps+min_samples / 均值漂移高斯核收敛，全部 numpy+scipy 自实现零新依赖，对标公众号②左手 PCA 右手聚类）** | ✅ 契约回归 86/86 + mock 渲染 6/6 + 后端渲染 6/6 + manifest 校验 passed + 命令双向一致 86/86 + 共线边界修复 |
| P13 阶段 5（v14 新增） | **截断柱状图/条形图（ECharts 6.0 新特性 axisBreak 坐标轴截断，y/xAxis.breaks 断点 + 前端 graphic 重置按钮 dispatchAction collapseAxisBreak 展开/折叠）+ 堆积柱颜色引导（convertToPixel 计算柱间分段 + graphic 半透明引导带连接相邻柱段，对标公众号③「同步 ECharts6.0 新版本，EasyShu 再新增几个自定义图表」）；ECharts 5.6→6.0 升级（从 EasyShu echarts600.min.js 复制，兼容全部现有 API）** | ✅ 契约回归 89/89 + mock 渲染 3/3 + 后端渲染 3/3 + manifest 校验 passed + 命令双向一致 110/110 + breaks 去重 |
| P14 阶段 5（v15 新增） | **相关系数统计增强（对标公众号「科研图表深水区，EasyShu制作相关性热力图」）：显著性热力图 corr_signif（上三角色块+显著性三等级星号 * ** ***、下三角数值+不显著打叉 ×，统计核心保证 r/P 对称规避「P 值不对称」）+ 置信区间热力图 corr_ci（上三角 95%CI Fisher z、下三角数值+打叉）+ 交互统计热力图 echarts_corr_stats（tooltip 含 R/P/修正P(BH-FDR)/显著性/95%CI，html 交互版）+ Mantel 检验 mantel_test（两组变量矩阵整体关联，欧氏距离 + 排列检验 P，双距离矩阵热力 + 散点拟合）** | ✅ 契约回归 93/93 + 后端渲染 4/4（3 svg + 1 html）+ 对称性检查 PASS + manifest 校验 passed + 命令双向一致 114/114 |
| P15 阶段 5（v16 新增） | **统计检验与质量分析图表 10 种（对标 EasyShu R 目录：概率分布图形 + 质量分析SPC + R 作品集）——概率分布图形 4 种：QQ 图 qq_plot（scipy probplot + Blom 理论分位数 + 参考线 + r 标注）/ PP 图 pp_plot（经验 vs 理论正态累积概率 + 对角线）/ 经验累积分布图 ecdf（阶梯 ECDF + 正态 CDF）/ 概率分布图 prob_dist（多列 KDE + 正态拟合对比）；质量分析SPC 4 种：运行图 run_chart（均值中心线 ±3σ 控制限）/ XmR 控制图 xmr_chart（双面板 I+MR，d2=1.128、D4=3.267）/ 均值-极差控制图 xbar_r_chart（子组数据，group 列，A2/D3/D4 常数表）/ 过程能力分析 capability（直方图 + 规格限 USL/LSL + Cp/Cpk）；R 作品集 2 种：山脊线图 ridgeline（ggridges 多列 KDE 堆叠）/ 棒棒图 lollipop（点+竖线+数值标签）** | ✅ 契约回归 103/103 + 后端渲染 10/10（全 svg）+ manifest 校验 passed + 命令双向一致 124/124 |
| P16 阶段 5（v17 新增） | **数据大屏看板增强（对标 EasyShu 6.7.5「数据大屏」菜单：世界各国经济看板_演示图片读取 / 广东省经济看板_演示地图文件读取 / 电商销售分析_演示添加html文本 / 联动柱形图_演示图表联动效果）：HTML 文本卡片（__html__ 看板项，任意富文本块，渲染 + 导出均支持）+ 4 个新预设模板（世界各国经济看板=世界地图+kpi+柱+饼+使用说明；广东省经济看板=内置广东地图+kpi+柱+趋势+数据说明；电商销售分析（含HTML文本）=kpi+里程碑+饼+柱+趋势+经营分析结论；联动柱形演示=点击柱条全看板联动+联动效果说明）+ 大屏导出样式升级（响应式 auto-fit 多列 + header/指标卡/footer 深色风格，对标 EasyShu 大屏 metrics+charts 布局）** | ✅ node --check 语法 + 模板应用 smoke 12/12（4 个含 HTML 卡片 html 字段保留）+ 广东地图 config 正确 |
| P17 阶段 5（v18 新增） | **R 作品集与 R 第三方包应用图表 8 种（对标 EasyShu R 目录 r-graph-gallery 作品集：平行坐标图 / 哑铃图 / 边际分布散点图 / 六边形密度图 / 等高线二维密度图；R 第三方包应用：洛伦兹曲线（Gini）/ ROC 曲线（AUC）/ 森林图（CI 误差棒））**，全 mpl 静态（可回写 Excel），numpy/scipy 自实现零新依赖 | ✅ 契约回归 111/111 + 后端渲染 8/8（全 svg）+ manifest 校验 passed + 命令双向一致 132/132 |
| P18 阶段 5（v19 新增） | **图表辅助功能 4 项（对标 EasyShu「Excel图表辅助功能」菜单）：位置标定 alignChart（shapes API 把最近一张图表图片对齐到当前选区，尺寸自适应）/ 图表尺寸 chartSize（Ribbon → 面板统一宽高应用到全部图片）/ 图表更新 refreshChart（读选区 → 取最近 chart_type → 重渲 → 插入替换）/ 取色器 colorPicker（前端 color input 选色 → 重渲最近图表背景色，后端 `_resolve_bg` 支持自定义 hex，深色底自动配浅色文字）**；后端 `mpl_engine._setup` 改用 `_resolve_bg`；commands.js `insertPngToSheet` 增加 name 参数（refreshChart 用「VizExcel 图表」便于定位） | ✅ 契约回归 111/111 无回归 + manifest 校验 passed（136 FunctionName）+ 命令双向一致 136/136 + node --check 语法通过 |
| P19 阶段 5（v20 完善） | **五维度：①插件与 Excel 交互增强（任务窗格「⑧ 交互增强」：数据写回新工作表 + 读取最近图信息，类型/数据区展示）②每一种图像可编辑性（数据+样式双通道：插入写数据区 + 图片 name 记录 `VizExcel|type|地址` + ⑦ 图表编辑面板 + 数据通道 updateChartFromDataArea / 样式通道 applyStyleToLastChart）③每命令独立图标（icon_map.py 138 命令→shape+variant + make_icons_all.py 70+ shape 绘制函数生成 414 PNG；manifest 每 Control/Item 独立 resid + Images 资源节 414 定义）④模块化（app.js→app-core/render/dashboard/edit、commands.js→commands-core/charts/register 按序加载；后端 icons_meta.py + /api/icons）⑤技能完善建议（docs/skill-improvement.md）**；示例数据留待 P20 | ✅ 可编辑性 12/12 + 交互 10/10 + 契约 111/111 无回归 + manifest passed（138 FunctionName）+ 双向一致 138/138 + node --check 7 模块 + 图标 414 引用↔文件全匹配 + 拆分拼接完整性 True + /api/icons 200（138 条） |
| P20 阶段 5（v21 收尾） | **①完成技能工作流 S1–S7 全部流程（S7 五道门禁产物补齐）：HTTP 冒烟 `test-result.json`（health/taskpane/office.js 全 200 + 清单校验 passed）+ 清单静态校验 `validate_manifest.py` passed + 契约 `check_contract.py` 138/138 双向一致 + 全量渲染回归 `samples_smoke.py` 111/111（用内置示例数据对全部 111 图表类型真实渲染）+ Ribbon 渲染门禁 `verify_ribbon.py`（UIA 枚举，无宿主时优雅 SKIPPED）②内置权威示例数据（对标鸢尾花权威性：UCI 鸢尾花 150×5/汽车油耗 398×9/葡萄酒 178×14/北京PM2.5 87×7 + 国家统计局七普 31 省 + Zachary 空手道 77×3 + 派生 themeriver 435×3 / roc 178×4，`data/samples/` 8 表 + `samples_meta.json` 111 全覆盖 + README）③任务窗格「⑨ 示例数据」面板（写入工作表 + 一键演示，`/api/samples` + `/api/samples/{key}` 接口）** | ✅ 渲染回归 111/111（samples-test.json）+ 前端示例链路 mock 22/22（test_p20_samples.js）+ /api/samples 8 数据集 + node --check 全部 9 模块 + manifest passed + 契约 138/138 + test-result.json passed + verify_ribbon 可执行（SKIPPED 无宿主） |
| P3 阶段 6（交付） | EXE 打包 + 交付验收 + 用户文档 | ⏳ build_exe 门禁 + 真实 Excel 侧载 + 卸载验证 |

---

## 关键决策记录（已回写 task_plan.md）

| 决策点 | 选择 | 理由 |
|---|---|---|
| 引擎选型 | 双轨 matplotlib + ECharts | 静态可回写 Excel + 交互对标 Power BI |
| 图表分类 | 对齐 Power BI + EasyShu | 官方权威 + 本地实证，覆盖面完整 |
| MVP 范围 | 一次性做到阶段 4（主题 + 辅助 + 切片器） | 用户拍板 |
| 输出形式 | 任务窗格展示 + 回写 Excel | 用户拍板 |
| 项目位置 | 独立顶层目录 viz-excel/（与 examples/ 平级） | 用户拍板 |
| 名称 | VizExcel | 用户拍板 |
| 离线优先 | ECharts 本地化；地图按需内置 | 断网可用 |
| 补齐契约缺口 | 注册表 39→40 种全部实现，纳入契约回归 | v1 发现 14 种有注册无实现（契约漂移），v2 修复 |
| 新增能力 | KPI 卡片 + 分析增强 + 数据整理 + 地图数据包 | 用户拍板「全部新增」，对齐 Power BI 分类 |
| v3 新增能力 | 甘特/子弹/波士顿/蜂群/词云/玫瑰/关系 7 种 + 属性模板 + 折线预测 | 用户拍板「全量」，对齐 EasyShu Vega/PY/ECharts 与 Power BI 分析窗格 |
| 属性模板 | 前端 localStorage 保存/加载/删除（纯前端零后端） | 配置复用不依赖后端状态 |
| 词云 | wordcloud 库（venv 新增依赖） | EasyShu PY 作品集标准实现，中文字体微软雅黑 |
| v4 新增能力 | 3D柱/3D散点/偏差图/百分比堆积/维恩/蝴蝶/地图气泡 + 异常检测 | 用户拍板「全量」，对齐 EasyShu 3D/特殊图 + Power BI 100%堆积与异常检测 |
| 3D 图 | mpl mplot3d（零新依赖） | EasyShu 3D 柱形/散点特色 |
| 维恩图 | matplotlib-venn 库（venv 新增依赖，连带 scipy） | 集合关系分析，2/3 集合 |
| v5 新增能力 | 堆积柱/堆积面积/核密度/3D曲面/里程碑 + 数据大屏看板 | 用户拍板「全量」，本轮仅参照 EasyShu |
| 数据大屏看板 | 前端多图表拼版 + 导出自包含 HTML（内嵌 echarts.min.js） | 对标 EasyShu DashBoard，离线大屏 |
| 里程碑图 | ECharts effectScatter 特效点 + 连接线 | EasyShu ECharts 特色 |
| 修复 | map_bubble/calendar 字符串函数 formatter 改模板字符串；symbolSize 改 visualMap | JSON 传输后字符串函数不执行（真 bug） |
| v6 新增能力 | 插值热力 + 进度环 + 世界地图 + 大屏预设模板 | 用户拍板「全量」，本轮仅参照 EasyShu |
| v7 新增能力 | 百分比堆积面积 + 插值热力 KDE 算法 + 看板联动筛选 + 薪酬/库存大屏模板 | 用户拍板「全量」，本轮仅参照 EasyShu |
| v8 新增能力 | KPI 卡片组 + 金字塔/坡度/河流/马赛克 4 图 + 插值热力 Kriging + 中国七大区 + 财务/销售/联动 3 模板 | 用户拍板「全量」，本轮仅参照 EasyShu |
| v9 新增能力 | PCA 主成分分析 + KMeans 聚类 + 层次聚类树状图 + 省市县细分地图（13 个） | 用户拍板「全量」，本轮仅参照 EasyShu |
| v10 UI 修复 | 任务窗格重叠：`#panel-types max-height:170px` 无 overflow 导致图表按钮溢出覆盖配置区 → 改为两列网格 + max-height:none 随 body 整体滚动；**二次反馈确认旧 CSS 缓存为叠加因素 → 资源加版本号（?v=18）+ 后端静态 no-cache 中间件 + 修模板行 grid 错位**，Edge headless 实测布局无重叠 | 用户反馈「任务窗格内容重叠、重影」 |
| v10 Ribbon 完整化 | 功能区 VizExcel 选项卡从 3 组扩到 8 组：补齐 13+4+13+8 图表 + 新增地图/卡片仪表组 + 辅助加数据整理/数据大屏/导出HTML/清空图表；**复核发现交互组缺漏斗/箱线/热力/里程碑 4 种 → 补齐后 70 种图表类型功能区 100% 触达**；FunctionName 双向一致 91/91 | 用户反馈「功能也应体现在功能区」 |
| v11 聚类深化（P10） | 手肘图/轮廓图/GMM/PAM 4 种聚类评估与聚类法 + 交互相关系数热力图（echarts_corr）+ 大屏嵌入本地图片（base64 内嵌离线可用） | 用户拍板「全量」，对标公众号①大屏时代②左手PCA右手聚类 |
| v12 聚类再深化（P11） | FCM 模糊聚类/Gap 统计量图/SPLOM 矩阵散点图 3 种 + 交互和弦图/圆形树状图 2 种 + 大屏嵌入本地 geojson 地图（registerMap 离线可用） | 用户拍板「全量」，继续对标公众号①② |
| v13 主题河流+降维聚类深化（P12） | 主题河流图（themeRiver 彩带堆叠）+ PCA 双标图（得分+载荷箭头）/ t-SNE（自实现困惑度二分+标准梯度）/ BIC-AIC 准则图（GMM-EM 选 K）/ DBSCAN（eps+min_samples）/ 均值漂移（高斯核收敛模式点）5 种统计，全部 numpy+scipy 自实现零新依赖；**修复 PCA 双标图共线数据崩溃（协方差 jitter + 显式对称轴范围）** | 用户拍板「全量」，对标公众号①主题河流②PCA+聚类深化 |
| v13 共线边界修复（P12） | PCA 双标图在列间完全线性相关（mock 4/8 行共线）时 PC2 方差≈0 → matplotlib 自动缩放数据→像素映射因子过大、文本坐标溢出 FT2Font _set_transform 崩溃 → 协方差矩阵加 jitter（1e-9×max）+ 显式 set_xlim/set_ylim 对称范围，共线数据正常出图 | 验证 P12 时发现（mock 数据列间完全共线） |
| v14 截断图+堆积引导+ECharts6.0（P13） | ECharts 5.6→6.0 升级（axisBreak 新特性，仅此版本支持坐标轴截断）+ 截断柱状/条形图（break 列每行 `start|end` + config.breaks 字符串双通道，前端 graphic 重置按钮 + dispatchAction collapseAxisBreak）+ 堆积柱颜色引导（前端 convertToPixel + graphic polygon 半透明引导带，option 保持纯 JSON 可序列化） | 用户拍板「全量」，对标公众号③「同步 ECharts6.0 新版本，EasyShu 再新增几个自定义图表」 |
| v15 相关统计增强+Mantel（P14） | 相关性统计核心 `_corr_stats_calc`（scipy pearsonr 只算上三角后镜像 → r/P 全对称；BH-FDR 修正多重比较；Fisher z 95%CI；恒值列置安全值）驱动三图：corr_signif/corr_ci（mpl 上下三角分栏）+ echarts_corr_stats（交互 tooltip 全信息）+ Mantel 检验（pdist 欧氏距离 + 999 次排列检验，config.permutations 可调） | 用户拍板「全量」，对标公众号「科研图表深水区，EasyShu制作相关性热力图」（显著性符号/置信区间/修正P/交互/Mantel） |
| v16 统计检验+质量分析（P15） | 调研 EasyShu 本地 CustomWebCharts 目录后明确 VizExcel 空白领域集中在 R/概率分布图形（QQ/PP/经验累积/概率分布）与 R/质量分析SPC（运行图/XmR/xBar-rBar/能力分析）+ R 作品集（山脊线/棒棒图），本轮新增 10 种，全 mpl 静态（可回写 Excel），numpy/scipy 自实现零新依赖；xbar_r_chart 需新增 `group` 子组列参数（base.py params + app.js PARAM_LABELS + commands.js TYPE_CONFIG 三处同步）；capability 用 value=USL、names=LSL 规格限（params 补 names） | 用户拍板「全量」，对标 EasyShu R 目录（概率分布图形/质量分析SPC/R 作品集） |
| v17 数据大屏增强（P16） | 用户附 EasyShu 6.7.5 界面截图（「自定义图表 → 数据大屏」二级菜单 12 项）→ 对照本地 CustomWebCharts/DashBoard 目录确认差距：HTML 文本卡片（电商销售分析_演示添加html文本）、世界经济看板（演示图片读取）、广东省经济看板（演示地图文件读取，广东 geojson 已内置）、联动演示模板（演示图表联动效果）；实现：看板项新增 `__html__` 类型（addDashHtml + renderDashboard/导出均支持，HTML 内容任意富文本）、DASH_TEMPLATES 新增 4 模板、导出大屏样式升级为响应式 auto-fit 多列 + header/footer 深色风格；任务窗格新增「添加 HTML 文本」按钮与输入区 | 用户拍板「全量」，对标 EasyShu 6.7.5 数据大屏菜单 |
| v18 R 作品集+第三方包应用（P17） | 调研 EasyShu 本地 CustomWebCharts/R 目录后明确 VizExcel 空白集中在 r-graph-gallery 作品集（平行坐标图/哑铃图/边际分布散点图/六边形密度图/等高线二维密度图）与 R 第三方包应用（洛伦兹曲线/ROC 曲线/森林图），本轮新增 8 种，全 mpl 静态（可回写 Excel），numpy/scipy 自实现零新依赖；parallel_coords 用 y 多列归一化折线、dumbbell 用 names+left+right、lorenz 用 y 单列累计占比+Gini、marginal_scatter/hexbin/contour_density 用 x+y（KDE）、roc_curve 用 y（0/1 标签）+value（概率）需正负例并存、forest_plot 用 names+y+value(下限)+err(上限)；修复 matplotlib 新版 plt.cm.get_cmap 移除（改 plt.get_cmap）与 marginal_scatter 3×3 gridspec 比例不匹配（改 2×2）；np.trapz→np.trapezoid（numpy 新版移除） | 用户拍板「全量」，对标 EasyShu R 目录（r-graph-gallery 作品集 / 第三方包应用） |
| v19 图表辅助功能（P18） | **用户附 EasyShu 6.7.5 功能区截图（「Excel图表辅助功能」菜单 10 项）→ 盘点 VizExcel 已有（多图神器 small_multiples / 表格转换 transform / 图表导出 exportPng+exportHtmlCmd / 数据标签 show_values 开关）后确定空白 4 项：位置标定 alignChart（Office.js shapes API，getBoundingRect 读选区 left/top/width/height → 设置最近 Picture 图片对齐+尺寸自适应）、图表尺寸 chartSize（Ribbon → setPending __aux_size__ 打开面板填宽高 → 应用到全部图片）、图表更新 refreshChart（读选区 → /api/last-chart 取最近 chart_type → 重渲 → insertPngToSheet 命名替换）、取色器 colorPicker（Ribbon → __aux_color__ 打开面板，前端 <input type=color> 选色 → 重渲最近图表背景色，EasyShu 是屏幕取色但 Web 加载项无法屏幕取色 → 改为前端选色方案）**；后端 `mpl_engine._setup` 改用新增 `_resolve_bg(bg_style)` 支持预设名或自定义 hex（#RRGGBB），按亮度自动配深/浅文字网格色（lum<128 用 #EEEEEE 文字，否则 #333333）；commands.js `insertPngToSheet(pngBase64, name)` 增加 name 参数便于辅助命令定位 + 4 命令 + associate；**不改图表类型数 111（本轮是辅助功能增强，非新增图表）** | 用户拍板「全量」，对标 EasyShu「Excel图表辅助功能」菜单（位置标定/图表尺寸/图表更新/取色器） |
| v10 交互图命令链路修复 | 任务窗格已打开时 Ribbon 交互图按钮无反应（app.js 仅在 onReady 读一次 pendingChartType）→ 抽出 handlePending + 新增 watchPending 轮询；地图 map="/空 回退 china（后端 or + 前端 ||）；mapPromises 声明置顶消 TDZ | 用户反馈「交互图表点击后没显示图表」 |
| v20 五维度完善（P19） | **用户附 EasyShu 帮助文档 4 张截图（按分类组织示例图：序号/ico 图标/图名列 + 独立工作表跳转编辑 + 视频教程 + 底部数据格式备注）→ 确认五维度：①插件与 Excel 交互（数据写回 + 最近图信息）②每一种图像可编辑性（Office.js 无 shape 选中事件 → 「图片 name 记录元数据 + 数据区双通道」路线，用户确认数据+样式双通道）③内置示例数据（**用户纠正「本轮暂不补示例数据，后续再做」→ 本轮移除**）④每命令独立图标（用户确认每命令独立 + 程序化为主 + icon-design 补充，111 图表类型程序化 PIL 迷你示意图 + 27 工具命令符号，映射 70+ shape 类别）⑤模块化（用户确认前端拆分多文件按序加载 + 后端新增 icons_meta.py，mpl_engine 保持单文件）；技能建议落 docs/skill-improvement.md** | 用户拍板，对标 EasyShu 帮助文档五要素（交互/可编辑性/示例数据/图标/模块化） |
| 插值热力 | **IDW / KDE / Kriging 三算法**：IDW 纯 numpy 反距离加权；KDE scipy gaussian_kde 带权重密度归一化 0-100；Kriging 用 scipy RBFInterpolator（高斯径向基）近似普通克里金（BLUE 最优无偏插值），输出 clip 防外推极端；前端 algorithm 下拉切换 → ECharts scatter on geo + visualMap | 对标 EasyShu 插值热力地图（IDW/KDE/Kriging） |
| KPI 卡片组 | mpl 一行多卡（每 y 列一张），suptitle + 每卡标题/大数字/分隔线 | 对标 EasyShu 商业-关键指标卡片组 |
| 七大区地图 | 内置 EasyShu「中国地理七大区」geojson（8 feature：全国轮廓线+7 大区），前端 registerMap('regions') + 地图范围下拉 | 对标 EasyShu 地图-中国七大区 |
| 省市县细分地图 | 内置 EasyShu 13 个省/直辖市/市 geojson（省级 feature=市名，市级 feature=区县名），前端 maps/ 目录按名加载 | 对标 EasyShu 地图数据包（世界/国家/省市县） |
| PCA 主成分分析 | numpy 特征分解（中心化→协方差→eigh），PC1/PC2 得分图 + inset 碎石图，group 分组着色 | 对标 EasyShu factoextra 主成分 PCA 个体得分图 + ScreePlot |
| KMeans 聚类 | scipy kmeans2 聚类（标准化作特征）+ PCA 前两主成分投影着色 + 簇中心星标，k 可调 | 对标 EasyShu 聚类散点图_kmeans 法 |
| 层次聚类树状图 | scipy linkage(ward) + dendrogram，names 叶标签 | 对标 EasyShu 层次聚类树状图 |
| 特色小图 | 金字塔图（男女双向）/坡度图（两时点连线）/河流图（中轴上下交替流图）/马赛克图（值比例分层） | 对标 EasyShu Vega/Other 特色图 |
| 看板联动 | 点击 ECharts 数据点 → 提取类别字段（x/names/series）→ 前端过滤全部看板数据重渲染 + 联动状态条 + 一键清除 | 对标 EasyShu DashBoard 与 BI 下钻联动 |
| 世界地图 | johan/world.geo.json（180 国家）内置，前端 registerMap("world") | EasyShu 地图世界范围 |
| 大屏模板 | 经济/利润/电商 3 种预设，一键填充看板 | 对标 EasyShu DashBoard 模板 |
| 进度环 | mpl 半圆仪表（value/max/pct 显示） | EasyShu 商业-目标记分 |
| 数据整理 | 独立 `/api/transform` + transform.py | 宽表↔长表纯函数，前端独立面板 |

## 验收标准（已回写 task_plan.md）

- [x] 门禁：`smoke_test` passed=true；`chart_smoke` 契约回归 **70/70**（v10 无新增图表类型，仅 UI/功能区）
- [x] 契约缺口修复：14 种类型补齐，注册表与引擎一一对应
- [x] 新增能力后端验证：KPI 卡片渲染、分析增强叠加、transform e2e（unpivot/pivot/错误操作）
- [x] v3 新图验证：甘特/子弹/波士顿/蜂群/词云/玫瑰/关系 + 折线预测 渲染 ALL PASS
- [x] v4 新图验证：3D柱/3D散点/偏差图/百分比堆积/维恩/蝴蝶/地图气泡 + 异常检测 渲染 ALL PASS；契约回归 54/54
- [x] v5 新图验证：堆积柱/堆积面积/核密度/3D曲面/里程碑 渲染 ALL PASS；契约回归 59/59；看板前端逻辑 node 语法 + 全量静态核实通过
- [x] v6 新图验证：插值热力（IDW 1600 点）/进度环 渲染 ALL PASS；契约回归 61/61；world geojson 服务可访问
- [x] v7 新图验证：百分比堆积面积渲染 ALL PASS；插值热力 IDW/KDE 双算法（KDE 密度归一化 0-100）渲染 ALL PASS；契约回归 62/62；smoke passed=true；app.js 看板联动 node 语法通过
- [x] v8 新图验证：KPI 卡片组/金字塔/坡度/河流/马赛克 渲染 ALL PASS；插值热力 IDW/KDE/Kriging 三算法（RBF 近似克里金）渲染 ALL PASS；契约回归 67/67；smoke passed=true；七大区 geojson + Kriging API + chart-types 67 + taskpane 新控件端到端 ALL PASS
- [x] v9 新图验证：PCA（得分图+碎石）/KMeans（k 可调）/层次聚类树状图 渲染 ALL PASS；契约回归 70/70；smoke passed=true；13 省市 geojson 静态资源 + PCA/KMeans/树状图 API + chart-types 70 + taskpane 省市下拉端到端 ALL PASS
- [x] v10 验证：manifest XML 合法 + 8 组/83 Item/91 FunctionName 双向一致（无遗漏无多余）+ **70 种图表类型功能区 100% 覆盖** + CSS 重叠修复（两列网格 + max-height:none）+ commands.js/app.js node 语法 + smoke passed=true + **契约回归 70/70** + 新增 4 类型 API 渲染 + commands 静态资源端到端 ALL PASS
- [x] v11 验证：契约回归 75/75；P10 新图 mock 渲染 5/5 + 大屏嵌图片导出 5/5；manifest 校验 passed + 命令双向一致（chart_elbow/silhouette/gmm/pam/echarts_corr）
- [x] v12 验证：契约回归 80/80；P11 新图 mock 渲染 5/5（chord/circle echarts、fcm/gap_stat/splom 静态自动插入）+ 后端渲染 5/5；manifest 校验 passed + 命令双向一致 80/80
- [x] v13 验证：契约回归 86/86；P12 新图 mock 渲染 6/6（themeriver echarts 自动插入、pca_biplot/tsne/bic_aic/dbscan/mean_shift 静态自动插入）+ 后端渲染 6/6；manifest 校验 passed + 命令双向一致 86/86 + **共线边界修复验证（非共线4/共线4/共线8 全通过）**
- [x] v14 验证：契约回归 89/89；P13 新图 mock 渲染 3/3（截断柱状/截断条形/堆积引导，全部 echarts 自动插入）+ 后端渲染 3/3（breaks 去重后单区间）；manifest 校验 passed + 命令双向一致 110/110
- [x] v15 验证：契约回归 93/93；P14 新图后端渲染 4/4（corr_signif/corr_ci/mantel_test 3 个 svg + echarts_corr_stats 1 个 html）+ **对称性检查 PASS（r/P A-B 与 B-A 完全一致）** + Mantel 排列检验 999 次 0.39s；manifest 校验 passed + 命令双向一致 114/114
- [x] v16 验证：契约回归 103/103；P15 新图后端渲染 10/10（qq_plot/pp_plot/ecdf/prob_dist/run_chart/xmr_chart/xbar_r_chart/capability/ridgeline/lollipop 全 svg，各 1.3 万~4.8 万字节）；manifest 校验 passed（10 Item + 10 Label 放 ShortStrings + 10 Desc 放 LongStrings，CRLF 统一）+ 命令双向一致 124/124
- [x] v17 验证：node --check 语法（app.js/commands.js）+ 模板应用 smoke（DASH_TEMPLATES 12 个解析成功，4 个含 HTML 卡片模板 html 字段在应用时完整保留）+ 广东地图 config 正确（names=0/value=1/map=广东省）；前端 `__html__` 看板项渲染/导出链路（addDashHtml → renderDashboard/导出 HTML）静态核对一致
- [x] v18 验证：契约回归 111/111；P17 新图后端渲染 8/8（parallel_coords/dumbbell/lorenz/marginal_scatter/hexbin/contour_density/roc_curve/forest_plot 全 svg）；manifest 校验 passed（8 Item + 8 Label 放 ShortStrings + 8 Desc 放 LongStrings，CRLF 统一）+ 命令双向一致 132/132（manifest 111 chart_* + 主题 14 + 工具 7）；chart_smoke 补 corr_signif/corr_ci/echarts_corr_stats/mantel_test/xbar_r_chart 多列与专属数据 + roc_curve 0/1 标签数据（历史遗留回归缺口一并修复）
- [x] v19 验证：manifest 校验 passed（G_Tools 组 +4 Item Ctl_align_chart/Ctl_chart_size/Ctl_refresh_chart/Ctl_color_picker，ShortStrings +4 Label、LongStrings +4 Desc，CRLF 统一）+ 命令双向一致 136/136（manifest 136 FunctionName = commands.js 136 associate）+ node --check 语法（commands.js/app.js）+ **契约回归 111/111 无回归**（辅助功能不改图表类型数）+ 后端 `_resolve_bg` 自定义 hex 背景色 bar 测试 3 色渲染 OK
- [x] v20 验证：可编辑性链路 12/12（插入写数据区 → 改数据区值 → updateChartFromDataArea 读当前值重渲替换 → 数据区地址不变）+ 交互增强 10/10（btn-chart-info / btn-writeback / replaceLastVizChart 替换保留数据区）；manifest 校验 passed（每 Control/Item 独立 resid + Images 资源节 138×3=414 bt:Image + CRLF 纯净 0 孤立 LF，FunctionName 138）+ 双向一致 138/138 + node --check 全部 7 模块 + 契约回归 111/111 无回归 + 图标 414 PNG 引用↔文件全匹配 + 拆分拼接完整性 True + /api/icons 200（138 命令元数据）
- [x] v21 验证（P20）：内置权威示例数据 8 表（UCI 鸢尾花/汽车油耗/葡萄酒/北京PM2.5 + 国家统计局七普 31 省 + Zachary 空手道 + 派生 themeriver/roc）+ `samples_meta.json` 111 图表全覆盖映射 + `samples_smoke.py` 全量渲染回归 **111/111 passed**（samples-test.json）+ 任务窗格「⑨ 示例数据」面板（写入工作表 + 一键演示）+ 前端示例链路 mock **22/22 PASS**（test_p20_samples.js：loadSamples/onSampleSelect/writeSampleToSheet/demoSample/字段映射应用）+ `/api/samples` 8 数据集 + `/api/samples/{key}` 内容+推荐 + node --check 全部 9 模块（app-core/render/dashboard/edit/samples + commands-core/charts/register）
- [x] v21 S7 门禁（P20）：`test-result.json` passed（HTTP 冒烟 health/taskpane/office.js 全 200 + 清单静态校验）+ `validate_manifest.py` passed（138 FunctionName + 资源表分区 + CRLF 纯净）+ `check_contract.py` 138/138 双向一致 + `verify_ribbon.py` 可执行（UIA 枚举 CustomTab，无宿主时优雅 SKIPPED 而非崩溃）
- [ ] 关键用户流程：真实 Excel 中「选中数据 → 出图 → 回写 Excel」全程可跑（待真实宿主验证）
- [ ] 交付：`dist/VizExcel.exe` 可双击、可卸载（阶段 6）
