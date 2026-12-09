# -*- coding: utf-8 -*-
"""P19 阶段6：docs/design.md 更新到 v20（P19 五维度：可编辑性/每命令图标/交互增强/模块化/技能建议）。"""


def rep(path, old, new):
    s = open(path, encoding="utf-8").read()
    assert old in s, "未找到锚点: %r" % old[:60]
    s = s.replace(old, new, 1)
    open(path, "w", encoding="utf-8").write(s)
    print("OK:", path)


P = "docs/design.md"

# 1. 标题与状态行
rep(P,
    "# VizExcel 插件设计方案（S1 产出 · v19）",
    "# VizExcel 插件设计方案（S1 产出 · v20）")

rep(P,
    "> 状态：v19（2026-08-30，P18）——**图表辅助功能 4 项（对标 EasyShu「Excel图表辅助功能」菜单）：位置标定（alignChart，最近图表对齐到选区）/ 图表尺寸（chartSize，统一全部图表宽高）/ 图表更新（refreshChart，选区数据重渲最近图表类型并替换）/ 取色器（colorPicker，选色应用到最近图表背景色，深色底自动配浅色文字）**；P17 R 作品集与第三方包应用图表 8 种已落地：111 种图表类型在功能区 100% 触达（Ribbon 8 组）；**本轮仅参照 EasyShu**；本文与 `task_plan.md`、`progress.md`、`调研发现.md`、`docs/feature-matrix.md`、`docs/user-guide.md` 配套。",
    "> 状态：v20（2026-08-30，P19）——**五维度完善：①插件与 Excel 交互（数据写回新工作表 + 读取最近图信息面板「⑧」）②每一种图像的可编辑性（数据+样式双通道：插入时写可编辑数据区 + 图片 name 记录 `VizExcel|<type>|<数据区地址>` + ⑦ 图表编辑面板，改数据/改样式后重渲替换，12/12 测试通过）③每命令独立图标（程序化 PIL 生成 138 命令 × 16/32/80 = 414 PNG，manifest 每 Control/Item 独立 resid + Images 资源节 414 定义，`/api/icons` 元数据）④模块化（app.js 拆 app-core/render/dashboard/edit 4 文件按序加载；commands.js 拆 core/charts/register 3 文件；后端新增 `src/charting/icons_meta.py`）⑤技能完善建议（`docs/skill-improvement.md`）**；示例数据按用户拍板留待后续 P20；P18 图表辅助 4 项 + P17 R 作品集 8 种已落地：111 种图表类型在功能区 100% 触达（Ribbon 8 组，FunctionName 138）；**本轮仅参照 EasyShu**；本文与 `task_plan.md`、`progress.md`、`调研发现.md`、`docs/feature-matrix.md`、`docs/user-guide.md`、`docs/skill-improvement.md` 配套。")

# 2. Ribbon 承载形态
rep(P,
    "111 种图表类型按钮（110 菜单 Item + 多图神器顶层按钮）+ 数据整理/数据大屏/导出HTML/清空/位置标定/图表尺寸/图表更新/取色器等辅助命令（**图表辅助 4 项对标 EasyShu「Excel图表辅助功能」菜单**），选中数据 → 点按钮 → 图表直接插入工作表（交互图打开面板），对标 EasyShu「选中数据 → 点按钮 → 出图」的核心体验。",
    "111 种图表类型按钮（110 菜单 Item + 多图神器顶层按钮）+ 数据整理/数据大屏/导出HTML/清空/位置标定/图表尺寸/图表更新/取色器/**图表编辑（数据区更新/样式应用）**等辅助命令（**图表辅助 4 项对标 EasyShu「Excel图表辅助功能」菜单**），**P19 每命令独立图标**（138 命令 × 16/32/80 程序化生成，菜单 Item 亦带独立 Icon），选中数据 → 点按钮 → 图表直接插入工作表（交互图打开面板），对标 EasyShu「选中数据 → 点按钮 → 出图」的核心体验。")

# 3. 功能范围 Ribbon 行
rep(P,
    "  - [x] **Ribbon 功能区（对标 EasyShu）**：VizExcel 独立选项卡 **8 组全覆盖**——VizExcel（打开面板/读取选区）+ 经典图表 + 部分与整体 + 分布与统计 + 交互图表 + 地图 + 卡片仪表 + 辅助（多图神器/导出PNG/插入Excel/主题/数据整理/数据大屏/导出HTML/清空图表/**位置标定/图表尺寸/图表更新/取色器**）；选中数据 → 点按钮 → mpl 静态图插入 PNG / ECharts 交互图打开面板；**任务窗格全部功能均有 Ribbon 入口**。",
    "  - [x] **Ribbon 功能区（对标 EasyShu）**：VizExcel 独立选项卡 **8 组全覆盖**——VizExcel（打开面板/读取选区）+ 经典图表 + 部分与整体 + 分布与统计 + 交互图表 + 地图 + 卡片仪表 + 辅助（多图神器/导出PNG/插入Excel/主题/数据整理/数据大屏/导出HTML/清空图表/**位置标定/图表尺寸/图表更新/取色器/图表编辑-数据区/图表编辑-样式**）；选中数据 → 点按钮 → mpl 静态图插入 PNG / ECharts 交互图打开面板；**任务窗格全部功能均有 Ribbon 入口**；**P19 每命令独立图标**（138 命令 × 16/32/80 PNG，manifest 独立 resid，菜单 Item 亦带 Icon）。")

# 4. Roadmap 加 P19 行
rep(P,
    "| P3 阶段 6（交付） | EXE 打包 + 交付验收 + 用户文档 | ⏳ build_exe 门禁 + 真实 Excel 侧载 + 卸载验证 |",
    "| P19 阶段 5（v20 完善） | **五维度：①插件与 Excel 交互增强（任务窗格「⑧ 交互增强」：数据写回新工作表 btn-writeback + 读取最近图信息 btn-chart-info，图表名/类型/数据区展示）②每一种图像可编辑性（数据+样式双通道：insertPngWithDataArea 插入写数据区 + 图片 name 记录 `VizExcel|type|地址` + ⑦ 图表编辑面板 edit-title/theme/bg/values/width/height + btn-edit-apply 样式通道 / btn-edit-refresh 数据通道 + Ribbon Ctl_edit_data_area→updateChartFromDataArea / Ctl_edit_style→applyStyleToLastChart）③每命令独立图标（scripts/icon_map.py 138 命令→shape+variant 映射 + scripts/make_icons_all.py 70+ shape 绘制函数程序化生成 414 PNG 到 webroot/assets/icons/；manifest 每 Control/Item 改独立 resid=Icon_{cmd}_size + Images 资源节 138×3 bt:Image；`_norm_color` 修复 4 元组 alpha 叠加 5 元组、arc width int、矩形 min/max 等绘制坑）④模块化（app.js→app-core/render/dashboard/edit 按序加载；commands.js→commands-core/charts/register；后端新增 src/charting/icons_meta.py + /api/icons）⑤技能完善建议（docs/skill-improvement.md：图片即对象可编辑模式 / PIL 程序化图标规范 / 前端多文件拆分约定 / 门禁强化：resid↔定义、图标存在性、CRLF 纯净）**；示例数据留待 P20 | ✅ 可编辑性链路 12/12（test_p19_editability.js）+ 交互增强 10/10（test_p19_interact.js）+ 契约回归 111/111 无回归 + manifest 校验 passed（138 FunctionName）+ 命令双向一致 138/138 + node --check 各模块语法通过 + 图标 414 PNG/引用↔文件全匹配 + 拆分拼接完整性 True + /api/icons 200（138 条） |
| P3 阶段 6（交付） | EXE 打包 + 交付验收 + 用户文档 | ⏳ build_exe 门禁 + 真实 Excel 侧载 + 卸载验证 |")

# 5. 关键决策加 v20 行
rep(P,
    "| v10 交互图命令链路修复 | 任务窗格已打开时 Ribbon 交互图按钮无反应（app.js 仅在 onReady 读一次 pendingChartType）→ 抽出 handlePending + 新增 watchPending 轮询；地图 map=\"/空 回退 china（后端 or + 前端 ||）；mapPromises 声明置顶消 TDZ | 用户反馈「交互图表点击后没显示图表」 |",
    "| v10 交互图命令链路修复 | 任务窗格已打开时 Ribbon 交互图按钮无反应（app.js 仅在 onReady 读一次 pendingChartType）→ 抽出 handlePending + 新增 watchPending 轮询；地图 map=\"/空 回退 china（后端 or + 前端 ||）；mapPromises 声明置顶消 TDZ | 用户反馈「交互图表点击后没显示图表」 |\n| v20 五维度完善（P19） | **用户附 EasyShu 帮助文档 4 张截图（按分类组织的示例图表表：序号/ico 图标/图名列 + 独立工作表可跳转编辑 + 视频教程 + 底部数据格式备注）→ 确认五维度方向：①插件与 Excel 交互（数据写回 + 最近图信息）②每一种图像可编辑性（Office.js 无 shape 选中事件 → 「图片 name 记录元数据 + 数据区双通道」路线，用户确认数据+样式双通道）③内置示例数据（**用户纠正「本轮暂不补示例数据，后续再做」→ 从本轮移除**）④每命令独立图标（用户确认每命令独立 + 程序化为主 + icon-design 补充；111 图表类型程序化 PIL 迷你示意图 + 27 工具命令符号，映射 70+ shape 类别）⑤模块化（用户确认前端拆分 app.js/commands.js 多文件按序加载 + 后端新增 icons_meta.py，mpl_engine 保持单文件）；技能建议落 docs/skill-improvement.md** | 用户拍板，对标 EasyShu 帮助文档五要素（交互/可编辑性/示例数据/图标/模块化） |")

# 6. 验收标准加 v20 行
rep(P,
    "- [ ] 关键用户流程：真实 Excel 中「选中数据 → 出图 → 回写 Excel」全程可跑（待真实宿主验证）",
    "- [x] v20 验证：**可编辑性链路 12/12（scripts/test_p19_editability.js：插入写数据区 → 改数据区值 → updateChartFromDataArea 读当前值重渲替换 → 数据区地址不变 999/888 保留）+ 交互增强 10/10（scripts/test_p19_interact.js：btn-chart-info 读最近图 / btn-writeback 数据写回新工作表 / replaceLastVizChart 替换保留数据区）**；manifest 校验 passed（每 Control/Item 独立 resid + Images 资源节 138×3=414 bt:Image 定义 + CRLF 纯净 0 孤立 LF，FunctionName 138）+ 命令双向一致 138/138 + node --check 全部 7 个模块（app-core/render/dashboard/edit + commands-core/charts/register）+ **契约回归 111/111 无回归** + **图标 414 PNG 生成/引用↔文件全匹配（0 缺失 0 多余）** + **拆分拼接完整性 True（app.js 与 commands.js 逐行序列与原文件一致）** + **/api/icons 200（138 命令元数据）**\n- [ ] 关键用户流程：真实 Excel 中「选中数据 → 出图 → 回写 Excel」全程可跑（待真实宿主验证）")

print("design.md v20 更新完成")
