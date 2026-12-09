---
name: OfficeWebAddIns-Python
description: >-
  用 Python 从零做 Office Web 加载项（Add-in：运行在 Excel/Word/PowerPoint/Outlook/OneNote/Visio
  内的 Web 应用，前端 HTML/JS + Python 后端）并打包成 Windows 单文件 EXE，双击即用、用户端无需装
  Python/Node。覆盖任务窗格、功能区命令、事件、对话框、SSO 等形态。工作流：S0 规划 → S1-S9 九步
  （宿主→后端→清单→前端→HTTPS→WebView2→侧载→测试→打包），全程本地离线，无需 Node.js/云托管/应用商店。
  触发语："用 Python 做 Office 加载项/插件"、"Python 写 Excel/Word/PPT 插件"、"把加载项打包成
  EXE"。不适用：VBA/.xlam 传统插件、上架微软应用商店的加载项。
agent_created: true
---

# OfficeWebAddIns-Python

## 工作流（一条路径：S0 规划 → S9 打包）

**本技能解决什么**：不用 Node.js / 云托管 / 应用商店，用 Python 在本机起 HTTPS 服务，从零做 Office Web 加载项，并打包成单文件 Windows EXE（双击即用，用户端无需装 Python/Node）。覆盖 Excel、Word、PowerPoint、Outlook、OneNote、Visio 全部宿主；后端框架不限（FastHTML 默认，Flask/FastAPI/Django/Streamlit/http.server 皆可）。

**三条架构铁律（看懂就懂全局）**：

1. **前后端分离**：前端（`webroot/`）只跑在 Office 内置 WebView2 里用 Office.js 读写文档；后端（`src/`，任意 Python 框架）只起 HTTPS、送静态文件、提供薄 `/api`，**绝不**调宿主接口——文档变更只发生在前端（职责边界见 `references/04`）。
2. **单一目录结构（无路线分叉）**：无论「复制构建产物进 `webroot/`」还是「从零手写前端」，产物都是同一套结构，差异只在 `webroot/` 内容来源与后端框架代码。
3. **一条路径九个步骤**：S1→S9 顺序推进、逐步验收，每步对应一个官方阶段（见下表），细节与契约见对应 `references/` 节点。

**工程目录（全技能唯一真相源，所有步骤共用）**：

```
<AddinName>/
├── manifest.xml          # SourceLocation → https://127.0.0.1:3141/taskpane.html
├── webroot/              # 前端（静态）：复制的构建产物 或 手写 taskpane.html + js + css
├── src/                  # 后端（Python，框架无关）
│   ├── app.py            # 托管 webroot/ + /api/health, /api/config, /api/proxy
│   ├── main.py           # EXE 入口：证书信任→环回豁免→注册加载项→生成容器→起服务→开宿主
│   ├── installer.py      # 写注册表 WEF\Developer + 复制 manifest 到 LocalAppData
│   ├── sideload_container.py # 生成 sideload 容器 .xlsx（Ribbon 命令渲染的必要条件）
│   ├── cert_manager.py   # 自签 HTTPS 证书
│   └── uninstall.py      # 反向卸载
├── scripts/              # build_exe / smoke_test / validate_manifest / verify_office_host / verify_ribbon
└── dist/<AddinName>.exe
```

**开工前必读（S0 任务规划，强制，不可跳过）**：任务开始前必须先产出 `task_plan.md`（放项目根目录），逐条列出：工作流程、每一工作步骤、该步要完成的工作任务、所采取的工作手段或方法、产出物、验收标准（须量化、可执行、可验证，如“截图可肉眼确认图标不同”“`verify_ribbon.py` 返回 passed=true”“`validate_manifest.py` passed:true 且官方 validate 为 The manifest is valid.”）。**逐步推进、逐步验收**：只有完成当前步骤全部目标、内容与验收标准并留证（产物/日志/截图/门禁输出）后，才能进入下一步；任何一步未达标不得声称完成、不得推进。**中途变更需求**：先回到 S0 更新 `task_plan.md` 再继续，不得跳过规划直接改。

**官方知识已离线落地（路径基准，全文通用）**：本技能包自带官方文档、API 参考、示例代码三块本地资源，与官方在线文档 1:1 对应，开发时**直接读本地、无需联网**。全文统一简写：

- `<section>/<file>.md` ≡ `office-js-docs-pr-main/docs/<section>/<file>.md`（官方文档文章，427 篇，md 文件名即官方页面名；不确定主题在哪个目录时直接对该目录全文 grep，如 `grep -rn "对话框" docs/`）
- `docs-ref-autogen/...` ≡ `office-js-docs-reference-main/docs/docs-ref-autogen/...`（Office.js API 参考约 3.5 万文件，三级定位：宿主总入口 `<host>/<host>.yml` → API 详情 `<host>/<host>/<api>.yml` → 版本差异 `<host>_<version>/`；配套字典：清单元素 `office-js-docs-reference-main/docs/manifest/`（105 篇）、要求集矩阵 `requirement-sets/`（92 篇）、代码片段库 `code-snippets/`（9 个 yaml））
- 示例名 ≡ `Office-Add-in-samples/Samples/<示例名>/`（官方示例 39 个，按宿主/主题分类：`auth/`（认证）`excel-*` `word-*` `outlook-*` `office-*`（命令/上下文选项卡/快捷键等）`Excel.OfflineStorageAddin` `Office.TypeScriptAddin` `dynamic-dpi` `onenote-add-in-rubric-grader` `blazor-add-in/` `VSTO-shared-code-migration` `tutorials/`；先读 `README.md` 再翻 manifest 与前端，取其结构、后端换 Python）

> 两处官方页面未随包落地（商店认证策略、清单版本升级说明），如涉及按需自行处理；`includes/` `excludes/` 为文档嵌入片段，不单独读、参与检索。每步末尾的「**官方支撑**」给出该步的官方权威依据，**先读再动手**。

## 0 使用前置：上游同步 + 案例补全 + 一键启动（首次安装必做）

本技能经 GitHub 仓库分发时，官方/开源大快照只留 README 占位或无该目录，`examples/` 下 4 个案例（Pi4Word、PiForExcel、Word-Add-in-MarkdownConversion、hermes-for-excel）也**只有 README 占位**，完整可运行版打包在 `assets/bundles/*.tar.gz`。安装后本机这些内容尚不齐全。

**首次使用本技能前（或发现任一上游目录占位/案例不可运行时），先运行：**

```bash
python scripts/sync_upstream.py --ensure
```

`--ensure` 是**唯一入口**，与 `VBA/xlwings`、`fastapi`、`fasthtml-desktop` 的 `--ensure` 同范式，一次自动完成三件事、全程幂等（已同步/已完整/脚本最新均跳过）：

1. **同步上游**：按 `manifest.json` 的 6 路 `sources` 检测 HEAD，漂移则下载固定 SHA 的 tarball、逐文件 blob 校验后原子替换（老快照路径可能超 Windows MAX_PATH，脚本已用长路径读写兼容）；
2. **补全案例**：4 个 `examples/` 占位目录从 `assets/bundles/*.tar.gz` 解包补全（校验 sha256 + 文件数，已完整则跳过）；
3. **一键脚本**：生成 6 个案例的 `启动.bat`/`卸载.bat`（python 型首次自动建 venv 装依赖；pnpm 型起 Vite 侧载；hermes-office 型先检测外部 Hermes 网关再起 Caddy + 加载项）。全部 7 个案例的 git 源 / bundle 目录均以 `preserve` 保护一键脚本，git 同步不会删除。卸载=安装逆操作：卸载脚本默认清理安装时创建的依赖（python 型删 `.venv`、pnpm/node/hermes-office 型删 `node_modules`，`--what-if` 演练仅报告不删；npm 开发证书在用户目录跨插件共享不删）。

> **触发约定**：本技能无平台级安装钩子——靠本正文第 0 节作为强制首步，加载技能的 Agent 读到即执行 `--ensure`。只检测不写盘用 `--ensure --check`（有待同步/补全时退出码 1）。补全后双击案例根目录的 `启动.bat` 即完成证书信任 + 环回豁免 + 侧载注册 + 起服务 + 开宿主（首次需管理员运行一次以信任自签证书；私钥由 `src/cert_manager.py::ensure_certs()` 现场生成，不随仓库分发）。

**台账与工具（与 S1–S9 开发流程无关，仅维护技能本身）**：`manifest.json` 是唯一台账，分四段：

- `sources`（git 源，6 路）：`repo/ref/subpath/pinned_sha/local_dir/last_synced`。`office-add-in-samples`（基线 `b4dbd9d4`，上游 HEAD 已前进）、`office-js-docs-pr`、`office-js-docs-reference`、`office-agents`（`hewliyang/office-agents`）、`hermes-office`（`tonbistudio/hermes-office`）、`viz-excel`（`kuailexiaozixin/viz-excel@main`，HEAD `2da22c0`，本地 522 个同名文件逐字节一致，`preserve` 保留本地调试脚本）。Word 案例已从 git 源移除——它同时是 bundle 供给目标，若两边都管会冲突；现统一由 bundle 供给完整运行链。`tmustier/pi-for-excel` 与 `kuailexiaozixin/viz-excel` 实测为两个不同项目（1029 vs 545 文件，仅 5 个同名且内容全不同），故 PiForExcel 仍由 bundle 供给、不追踪该上游。
- `managed`（3 路，无干净 git 上游）：`pi4word`、`piforexcel`（本技能 `assets/` 模板自建骨架）、`hermes-for-excel`（Anthropic 独立构建，仅设计参考他仓）。用 `integrity`（关键文件 SHA256 基线）校验是否被改动，不联网替换。
- `bundles`（供给包，4 个案例）：`assets/bundles/<id>.tar.gz` 是案例完整可运行快照（排除私钥/证书/构建产物），由 `scripts/build_bundles.py` 生成/更新。
- `launchers`（一键脚本规格，6 个案例）：声明每目录 `kind`（python/node/pnpm/hermes-office）、`app`、`entry`、`port` 等参数，从 `scripts/launcher_templates/*.tpl` 渲染生成。`hermes-office` 强依赖外部 Hermes agent 网关（:8642），启动脚本先检测后端并提示配置，后端未就绪时可侧载但对话/自定义函数失败。

其它子命令：`--check`（全量检测，不写盘）、`--force <id>`（强制重拉）、`--only <id>`（限单路）、`--tarball <id>=<path>`（本地归档）、`--provision`（仅补全）、`--launchers` / `--launcher-only <id>`（仅脚本）、`--bootstrap`（兼容旧名，= 补全 + 脚本，不含 git 同步）。脚本只写 `local_dir`、`manifest.json`、`SYNCLOG.md`、`.sync_upstream/`、launchers 声明的脚本路径；`SKILL.md`、`assets/`、`docs/`、`references/`、`scripts/`（模板除外）、`examples/ReadMe.md`、`fasthtml-support/` 永不随上游替换。上游结构/数量变化后，上面「官方知识已离线落地」的路径说明与 `examples/ReadMe.md` 的案例描述需人工复核。

另一套 `scripts/sync_template.py` 是**技能内部**单一事实源同步（`assets/` → `examples/Pi4Word|PiForExcel` 的骨架 .py），与 sync_upstream 的 launchers 各管不同文件（前者管 .py，后者管 bat），不要混用。

**九步概览**：

| 步骤          | 对应官方阶段                    | 做什么                  | 本步产物                                    |
| ----------- | ------------------------- | -------------------- | --------------------------------------- |
| S1 规划       | Plan                      | 选定宿主与范围              | 设计方案（12 块，模板 assets/design-template.md） |
| S2 脚手架      | Develop → 后端              | 搭建后端 HTTPS 服务（框架可换）  | `src/app.py` + `requirements.txt`       |
| S3 清单       | App package and manifest  | 编写清单                 | `manifest.xml`                          |
| S4 UI/UX    | UI and UX                 | 前端界面（任务窗格 + 命令 + 事件） | `webroot/taskpane.html`(+js/css)        |
| S5 本地 HTTPS | Setup and run             | 准备自签证书               | `certs/` + `src/cert_manager.py`        |
| S6 宿主 WebView2 | Setup and run → WebView2  | WebView2 运行环境（检查/信任/放行）  | WebView2 就绪 + 环回豁免（见 `references/09`）|
| S7 侧载       | Test and debug → Sideload | 注册加载项                | 注册表 `WEF\Developer\{GUID}`              |
| S8 测试与调试    | Test and debug            | 自动化门禁 + 本机排障         | `test-result.json`(passed)              |
| S9 打包发布     | Publish                   | 打包单文件 EXE            | `dist/<AddinName>.exe`                  |

### 第一步 — 选定宿主与范围（S1, Plan）

**解决什么**：决定加载项面向哪个 Office 程序、对文档做哪些事，并产出**插件设计方案**。**何时做**：任何新加载项的起点。**关联节点**：`references/01`（澄清范围）、`references/02`（选意图分支：新建/改/调试/发布、单清单 vs 多清单、框架对照）、`references/03`（蓝图设计：任务窗格 UI 与后端 API 边界）。

**本步产物 = 插件设计方案**（不止一句“宿主+范围”）：用 `assets/design-template.md` 的 12 块模板逐块填写——目标定位 / 宿主形态 / 功能范围 / 数据流 / 接口契约 / 核心模块 / UI/UX / 性能 / 部署 / 测试 / 安全 / Roadmap。设计清楚后再进 S2，避免方向做反。方案文档落 `docs/design.md`（或项目根 `DESIGN.md`），并把「关键决策 + 验收标准」回写进 `task_plan.md`。

宿主对象模型入口（Excel `Excel.run`、Word `Word.run`、Outlook `Office.context.mailbox.item`）与要求集模型以官方文档为权威。先翻示例定目标形态：`examples/Pi4Word/`（Word 最小任务窗格）、`examples/PiForExcel/`（Excel 带命令与事件）、`examples/viz-excel/`（Excel 数据可视化：图表/形状 + 命令 + 一键演示，最接近"带业务逻辑"的成品）。

**官方支撑**：本步的官方知识已离线落地，按「何时需要 → 查哪里」取用：

- 想搞清「加载项能做什么、组件构成与生命周期」→ [[节点 ① 官方文档库]] 的 `overview/core-concepts-office-add-ins.md`（核心概念页，回答平台总览）；快速建立心智可先读 `overview/learning-path-beginner.md` 新手路径。
- 要遵循官方最佳实践、确认运行前提 → `concepts/add-in-development-best-practices.md`（开发最佳实践）、`concepts/requirements-for-running-office-add-ins.md`（运行前提：Office 版本/平台要求）。
- 要按宿主核对「版本与要求集」→ `develop/office-versions-and-requirement-sets.md`（版本↔要求集映射）；需装最新 Office 时看 `develop/install-latest-office-version.md`。
- 关心宿主运行环境（WebView/共享运行时）→ `concepts/browsers-used-by-office-web-add-ins.md`（各宿主用哪个浏览器/WebView）、`testing/runtimes.md`（运行时模型）。
- 选定宿主后确认对象模型入口 → [[节点 ② API 参考库]] 对应宿主总入口（如 `docs-ref-autogen/excel/excel.yml` 找 `Excel.run`；Word 找 `Word.run`；Outlook 找 `Office.context.mailbox.item`），并对照 `develop/application-specific-api-model.md` 理解应用专属 API 模型。
- 想直接对标一个真实工程 → [[节点 ③ 示例代码库]] 按宿主分类找同类示例（做 Excel 表格操作看 `Samples/excel-add-in-mail-merge`，带命令与事件看 `Samples/office-add-in-commands`），先读其 `README.md` 再翻 manifest 与前端。
- 宿主专文与资源 → OneNote 见 `onenote/onenote-add-ins-programming-overview.md`、`onenote/onenote-add-ins-page-content.md`（页面内容操作）；Visio 见 `visio/visio-overview.md`；Project 见 `project/project-add-ins.md`；扩展与并存管理见 `concepts/extend-to-microsoft-365.md`（扩展到 M365）、`concepts/duplicate-legacy-metaos-add-ins.md`（两种清单并存）；资源与迁移见 `resources/`（术语表 `resources-glossary.md`、已知问题 `resources-office-add-in-known-issues.md`、Copilot 提示库 `resources-github-copilot-prompt-library.md`、外部资源 `resources-links-help.md`）、`overview/learning-path-transition.md`（VSTO/COM 迁移）、`overview/npm-warnings-advice.md`（官方工具链 npm 警告说明）、`overview/office-add-in-code-samples.md`（官方示例库说明页，示例本体在 [[节点 ③ 示例代码库]]）。

### 第二步 — 搭建后端服务（S2, 框架无关）

**解决什么**：起一个「能在 `127.0.0.1:3141` 上用 HTTPS 把 `webroot/` 送出来」的 Python 服务，满足统一契约（托管 `webroot/` + 提供 `/api/health`、`/api/config`、`/api/proxy`）。**何时做**：清单之前先把后端立起来。**关联节点**：`references/04`（端口/主机/证书/同源/生命周期 + 职责边界）、`references/03`（蓝图与依赖锁）、`references/02`（框架对照）。

**后端模板（直接复制，别手写）**：`assets/app_template.py`（默认 FastHTML，复制到 `src/app.py`）；换框架用 `assets/backend_flask.py` / `assets/backend_fastapi.py` / `assets/backend_django_snippet.py` / `assets/backend_http_server.py`（分别对应 Flask / FastAPI / Django / 原生 http.server），目录结构与 `/api` 契约完全一致，只换具体框架代码。想看真实后端实现，读 `examples/Pi4Word/src/app.py`（FastHTML 最小）或 `examples/PiForExcel/src/app.py`（带更多路由）。

> **后端绝不调宿主接口**（职责边界见 `references/04`）——这是全技能硬约束（见开头架构铁律 1），文档变更只发生在前端。

> **TDD 铁律（后端 ASGI 接口，必须）**：写任何接口 handler 之前，先用 `pytest` + `TestClient`（FastAPI）或 `httpx.ASGITransport`（FastHTML/其它 ASGI）写**失败用例**（Red）——先断言 `/api/health`、`/api/config`、`/api/proxy` 及各业务接口的状态码与响应结构；再实现最小 handler 跑绿（Green）；最后在测试全绿前提下重构（Refactor）。前端同理：Ribbon 回调 / Office.js 调用的逻辑先写**失败断言**再实现。测试即接口契约文档，回归保障见 `references/15-debug-discipline.md`。

**官方支撑**：

- 先看官方开发流程总览 → `develop/develop-overview.md`（开发总览，理解官方 S1→S9 对应阶段）；官方环境搭建看 `overview/set-up-your-dev-environment.md`（官方用 Node/Yeoman，本技能用 FastHTML 替代，只取其流程认知）。
- 想照官方快速开始样例 → [[节点 ① 官方文档库]] 的 `quickstarts/`（`excel-quickstart-jquery.md` / `excel-quickstart-react.md` / `excel-custom-functions-quickstart.md` / `excel-quickstart-vs.md`、`word-quickstart-yo.md`、`powerpoint-quickstart-yo.md` / `powerpoint-quickstart-vs.md`、`outlook-quickstart-yo.md` / `outlook-quickstart-vs.md`、`onenote-quickstart.md`、`project-quickstart.md`、`fluent-react-quickstart.md`），看官方工程怎么起。
- 了解官方工具链（对照参考）→ `develop/yeoman-generator-overview.md`（官方脚手架）、`develop/agents-toolkit-overview.md`（Copilot 智能体接入）、`develop/import-teams-toolkit.md`（Teams 工具包导入）、`develop/develop-add-ins-vscode.md` / `develop/develop-add-ins-visual-studio.md`（IDE 开发）、`develop/get-javascript-intellisense-in-visual-studio.md`（智能提示）、`develop/convert-javascript-to-typescript.md`（JS→TS）、`develop/develop-office-add-ins-for-the-ipad.md`（iPad 特殊要求）——本技能后端用 Python，工具链仅作对照。
- 想参考官方 VS 工程骨架 → `Office-Add-in-samples/Templates/`（`Excel.MVCAddInTemplate` / `Word.MVCAddInTemplate` / `PowerPoint.MVCAddInTemplate` / `Outlook.MVCAddInTemplate` 四个 MVC 模板 + `readme-template.md`，仅作结构对照，本技能用 FastHTML 替代）。
- FastHTML 后端开发（本技能默认框架）→ `fasthtml-support/references/fasthtml-refs/fasthtml-llms-ctx.txt`（FastHTML 官方 LLMs 上下文，**写任何 FastHTML 代码前必读**）、`fasthtml-support/references/12-fasthtml-fastapi.md`（与 FastAPI 语法差异）、`fasthtml-support/scripts/`（无头 HTML 质检等脚本，对照参考）。
- 工程结构拿不准时直接照抄 → [[节点 ③ 示例代码库]] 的 `Samples/hello-world/`（最简）或 `Samples/auth/`（带认证登录），取其目录组织与清单写法，后端换成 Python。
- 进阶与试 API → `tutorials/`（`excel-tutorial.md`、`excel-tutorial-create-custom-functions.md`、`share-data-and-events-between-custom-functions-and-the-task-pane-tutorial.md`（自定义函数与任务窗格共享运行时）、`word-tutorial.md`、`outlook-tutorial.md`、`powerpoint-tutorial-yo.md` / `powerpoint-tutorial-vs.md`、`first-run-experience-tutorial.md`（首启体验）、`migrate-vsto-to-office-add-in-shared-code-library-tutorial.md`（VSTO 共享代码库迁移））；用 Script Lab 在线试 API → `overview/explore-with-script-lab.md`、`overview/create-an-office-add-in-from-script-lab.md`（从 Script Lab 生成工程）。

### 第三步 — 编写清单（S3）

**解决什么**：写 `manifest.xml`，`SourceLocation` 指向 `https://127.0.0.1:3141/taskpane.html`。**何时做**：后端立起后。**关联节点**：`assets/manifest.xml`（最小任务窗格模板，复制到项目根）、`scripts/validate_manifest.py`（S7 门禁复检）、`references/10`（冻结态路径，若清单引用本地资源）。

换宿主只改 `<Host Name="..."/>`（Excel=Workbook、Word=Document、PowerPoint=Presentation、OneNote=Notebook、Visio=Diagram）；Outlook 需 `VersionOverrides`（Mailbox 宿主）；功能区按钮/菜单加 `VersionOverrides` 块。两个成品参照：`examples/Pi4Word/manifest.xml`（最小）、`examples/PiForExcel/manifest.xml`（含功能区 VersionOverrides）。完整清单写法（两种清单对比、元素顺序、宿主声明）以官方文档为权威。

> **改完必验（双跑）**：每次改动 manifest 后执行 `python scripts/validate_manifest.py --manifest manifest.xml --expect-port 3141`（技能内置门禁，含**资源表分区校验**与 **id 长度校验 ≤32**）**并同时** `npx office-addin-manifest validate manifest.xml`（官方本地 schema 校验，`The manifest is valid.`）。⚠ 官方校验才查 `ImageReferenceId MaxLength=32` 等 **schema 长度约束**——内置校验的 resid 匹配只查「悬空」不查「长度」，超长 id 匹配依然通过、但 Excel 会拒绝解析命令集，**两者缺一不可**。远程 acceptance 对 V1_1 有兼容误报，勿以远程结果否定本地（以 `npx` 本地校验为可靠依据）。

> **⚠ 清单雷区（写错 = 「任务窗格正常但命令全消失」的头号原因）**：
> - 顶层 `VersionOverrides` 只能用 `V1_0`，`V1_1` 必须嵌套在 `V1_0` 内——顶层直接用 V1_1 时整个命令集不注册；
> - `VersionOverridesV1_0` 首个子元素必须是 `<Description resid="..."/>`，子元素顺序 **Description → Hosts → Resources**；
> - `CustomTab` 内 `Group`/`OfficeGroup` 在前、`Label` 在后；`Group` 内顺序 **Label → Icon → Control**（MS-OWEMXML 2.2.189）；
> - `Label`/`Supertip Title` 资源必须放 `bt:ShortStrings`，误放 `bt:LongStrings` 会被 Office 拒绝解析命令集（运行时日志报 `Resource Id specified for Label not found in ShortString resource table`）——新增文案时 Label 用 `_Label` 结尾、Desc 用 `_Desc` 结尾，Label 放 ShortStrings、Desc 放 LongStrings；
> - 所有资源 id / resid 引用值长度必须 **≤32**（[MS-OWEMXML] `ReferenceId maxLength=32`，`ImageReferenceId` 等子类全部继承）——超长时官方 schema 校验报 `ImageReferenceId MaxLength` 错误、Excel 拒绝解析命令集；
> - 图标请求（`bt:Image` 的 DefaultValue URL）响应**绝不能带 `no-store`**——图标必须可缓存，否则 Office 拒用已下载图标、功能区显示内置占位。图标属 `/assets/` 静态资源，勿对其强制禁用缓存。
> `validate_manifest.py` 已内置分区与 id 长度校验，但 schema 长度约束只有官方 `npx office-addin-manifest validate` 才查——**双跑缺一不可**。

**官方支撑**：

- 先建立清单整体认知 → `develop/add-in-manifests.md`（两种清单总览）、`develop/xml-manifest-overview.md`（add-in only XML 清单——本技能所用）、`develop/unified-manifest-overview.md` 与 `develop/json-manifest-overview.md`（统一清单，对照用）、`develop/convert-xml-to-json-manifest.md`（如需转换）、`develop/requirements-property-unified-manifest.md`（统一清单要求集属性）、`develop/specify-office-hosts-and-api-requirements-unified.md`（统一清单声明宿主）、`develop/create-addin-commands-unified-manifest.md`（统一清单建命令）；应用包结构看 `overview/app-package-for-microsoft-365.md`。
- 写元素前必看元素顺序 → `develop/manifest-element-ordering.md`（**顺序错了命令不渲染**，见上方清单雷区）；声明宿主/要求集 → `develop/specify-office-hosts-and-api-requirements.md`（add-in only）与 `develop/platform-specific-requirement-sets.md`、`develop/understand-requirement-configuration.md`。
- 具体元素逐个拿不准 → [[节点 ② API 参考库]] 的 `manifest/` 元素字典（105 篇，每元素一页：`versionoverrides-1-0-taskpane.md`、`sourcelocation.md`、`control-button.md`…，`manifest.md` 为总入口）。
- 声明功能区命令 → `design/add-in-commands.md`（命令基本概念）、`develop/create-addin-commands.md`（XML 清单建命令）、`develop/built-in-ui-ids.md`（内置选项卡 ID）、`design/contextual-tabs.md`（上下文选项卡）、`design/disable-add-in-commands.md`（命令可用性）、`design/custom-tab-placement.md`（选项卡位置）。
- 声明权限 → `develop/requesting-permissions-for-api-use-in-content-and-task-pane-add-ins.md`（权限请求）、`outlook/understanding-outlook-add-in-permissions.md`（Outlook 权限模型）。
- 写完对照实物复核 → [[节点 ③ 示例代码库]] 的 `Samples/office-add-in-commands/manifest.xml`（含命令）与 `Samples/hello-world/manifest.xml`（最简）。

### 第四步 — 搭建前端界面（S4, UI and UX）

**解决什么**：完整前端界面——(1) 任务窗格入口 `webroot/taskpane.html` 用 Office.js 读写文档；(2) 加载项命令（`VersionOverrides` 声明按钮/菜单 + 前端回调）；(3) 事件处理（`addHandlerAsync`/绑定事件/`Office.addin`）。**何时做**：清单后能加载页面时。**关联节点**：`references/06`（前端调宿主 API 的边界与本地化易错点）、`references/07`（manifest/taskpane.html/app.py/main.py 职责边界）、`references/08`（跨宿主入口与 Ribbon 回调，技能原创综合）。

**前端模板**：FastHTML 也能搭前端——前端资源（vendored JS/CSS、图标）放 `webroot/`，由后端 `fast_app(static_path=...)` 托管，与 Flask/FastAPI 无异，详见 `assets/app_template.py`。看真实前端：`examples/PiForExcel/webroot/`（Ribbon 命令 + 事件 + 多页面：landing/ui-gallery/architecture）、`examples/Pi4Word/webroot/taskpane.html`（最小任务窗格）、`examples/viz-excel/webroot/`（ECharts 图表 + 命令 + 一键演示的完整业务前端）。

> **⚠ 前端雷区**：`run` 内 `load()`/写入后必须 `await ctx.sync()` 才取到新值，否则拿到旧值（Outlook 无 `run`，用 `Office.context.mailbox.item`）；避免循环 sync（见 `concepts/correlated-objects-pattern.md`）。

> 关于「复制仓库前端 vs 从零手写」：见工作流开头「三条架构铁律」第 2 条——两条路产物结构相同，命令与事件无论哪种都加在 `webroot/` 前端代码里。

**官方支撑**：

- 设计界面与交互 → [[节点 ① 官方文档库]] 的 `design/add-in-design.md`（设计总览）、`design/task-pane-add-ins.md`（任务窗格设计）、`design/ux-design-pattern-templates.md`（UX 模式库）、`design/add-in-commands.md`（命令 UX）、`design/content-add-ins.md`（内容加载项）、`design/accessibility-guidelines.md`（无障碍）、`design/keyboard-shortcuts.md` 与 `design/add-custom-key-tips.md`（键盘交互）、`develop/localization.md`（本地化）。
- 对话框 → `develop/dialog-api-in-office-add-ins.md`（对话框 API）、`develop/dialog-best-practices.md`（规则）、`develop/parent-to-dialog.md`（父子页传数据）、`develop/dialog-handle-errors-events.md`（错误处理）、`develop/dialog-video.md`（视频演示）。
- 对象模型入门 → `develop/understand-the-javascript-api-for-office.md`（JS API 入门）、`develop/connect-to-javascript-frameworks.md`（接入 JS 框架）、`develop/show-hide-add-in.md`（显示/隐藏加载项）、`develop/read-and-write-data-to-the-active-selection-in-a-document-or-spreadsheet.md`（读写活动选区）、`develop/get-the-whole-document-from-an-add-in-for-powerpoint-or-word.md`（PPT/Word 取整个文档）。
- 写 Office.js 调用前必读 → `develop/office-javascript-api-object-model.md`（通用对象模型）、`develop/asynchronous-programming-in-office-add-ins.md`（**context.sync 队列机制——漏 sync 取旧值**）、`develop/application-specific-api-model.md`（应用专属模型）、`develop/support-for-task-pane-and-content-add-ins.md`（任务窗格/内容支持）、`develop/bind-to-regions-in-a-document-or-spreadsheet.md`（区域绑定）。
- 加载与初始化时序 → `develop/referencing-the-javascript-api-for-office-library-from-its-cdn.md`（CDN 引用）、`develop/loading-the-dom-and-runtime-environment.md`（加载时序）、`develop/initialize-add-in.md`（Office.onReady 初始化）、`develop/specify-api-requirements-runtime.md`（运行时检测）、`develop/automatically-open-a-task-pane-with-a-document.md` 与 `develop/automatically-open-on-installation.md`（自动开面板）、`develop/configure-your-add-in-to-use-a-shared-runtime.md`（共享运行时）、`develop/event-based-activation.md`（事件激活）、`develop/run-code-on-document-open.md`（打开即跑）。
- 认证与授权（登录/SSO）→ `develop/overview-authn-authz.md`（总览）、`develop/auth-with-office-dialog-api.md`（对话框登录）、`develop/sso-in-office-add-ins.md`（SSO）、`develop/register-sso-add-in-aad-v2.md`（注册身份平台）、`develop/use-sso-to-get-office-signed-in-user-token.md`（取身份令牌）、`develop/authorize-to-microsoft-graph.md`（SSO 授权 Graph）、`develop/authorize-to-microsoft-graph-without-sso.md`（免 SSO 调 Graph）、`develop/enable-nested-app-authentication-in-your-add-in.md`（嵌套认证）、`develop/auth-external-add-ins.md`（外部身份方）、`develop/auth-save-passwords.md`（WebView2 存密码）。
- 状态持久化与性能 → `develop/persisting-add-in-state-and-settings.md`（设置持久化）、`concepts/correlated-objects-pattern.md`（**避免循环 sync**）、`concepts/resource-limits-and-performance-optimization.md`（资源限制/性能）。
- 具体 API 签名与边界 → [[节点 ② API 参考库]] 查对应宿主：总入口 `<host>/<host>.yml` → 详情 `docs-ref-autogen/<host>/<host>/<api>.yml`。
- **宿主专文（[[节点 ① 官方文档库]]，按主题群取用）**：
  - **Excel**（`excel/` 73 篇）：自定义函数 `custom-functions-*.md`（23 篇：overview / get-started / naming / parameter-options / errors / json / json-autogeneration / batching / lambdas / dynamic-arrays / synchronous / volatile / web-reqs / authentication / runtime / debugging / troubleshooting / visibility / custom-enums / formula-value-preview / data-types-concepts / call-excel-apis-from-custom-function / make-custom-functions-compatible-with-xll-udf）；区域操作 `excel-add-ins-ranges-*.md`（20 篇：get / set-get / set-get-values / set-format / insert / clear-delete / cut-copy-paste / dates / special-cells / large / unbounded / group / remove-duplicates / dynamic-arrays / precedents-dependents / string-match / checkboxes / multiple-ranges）；核心对象 `excel-add-ins-*.md`（tables / charts / charts-data-labels / comments / notes / worksheets / worksheet-display / worksheet-functions / workbooks / shapes / events / pivottables / conditional-formatting / data-validation / cells / dot-functions / undo / delay-in-cell-edit / blank-null-values）；数据类型 `excel-data-types-*.md`（6 篇：overview / concepts / linked-entity-cell-values / add-properties-to-basic-cell-values / entity-card）；其余专文 `excel-add-ins-overview` / `core-concepts` / `co-authoring-in-excel-add-ins` / `performance` / `excel-skills` / `excel-copilot-skill` / `pnp-open-in-excel` / `excel-add-ins-troubleshooting`。
  - **Word**（`word/` 12 篇）：编程总览 `word-add-ins-programming-overview`、核心概念 `word-add-ins-core-concepts`、事件 `word-add-ins-events`、批注 `annotations`、引文管理 `citation-management`、域指南 `fields-guidance`、搜索选项 `search-option-guidance`、导入模板 `import-template`、词典任务窗格 `dictionary-task-pane-add-ins`、OpenXML 增强 `create-better-add-ins-for-word-with-office-open-xml`、打开即加页眉 `add-headers-on-document-open`、排错 `word-add-ins-troubleshooting`。
  - **PowerPoint**（`powerpoint/` 9 篇）：总览 `powerpoint-add-ins`、核心概念 `core-concepts`、添加幻灯片 `add-slides`、插入幻灯片到演示文稿 `insert-slides-into-presentation`、形状 `shapes`、绑定形状 `bind-shapes-in-presentation`、标记演示文稿/幻灯片/形状 `tagging-presentations-slides-shapes`、文档主题 `use-document-themes-in-your-powerpoint-add-ins`、处理表格 `work-with-tables`。
  - **Outlook**（`outlook/` 56 篇，按主题群）：对象操作——附件 `add-and-remove-attachments-to-an-item-in-a-compose-form.md` / `get-attachments-of-an-outlook-item.md`、收件人 `get-set-or-add-recipients.md`、主题 `get-or-set-the-subject.md`、正文 `insert-data-in-the-body.md`、元数据 `metadata-for-an-outlook-add-in.md`、Internet 头 `internet-headers.md`、类别 `categories.md`、会议 `get-or-set-the-location-of-an-appointment.md` / `get-and-set-recurrence.md` / `get-or-set-the-time-of-an-appointment.md`、延迟发送 `delay-delivery.md`、发送时追加 `append-on-send.md`、委托 `delegate-access.md`、通知 `notifications.md`、多选 `item-multi-select.md`、可固定窗格 `pinnable-taskpane.md`、无上下文 `contextless.md`、敏感度标签 `sensitivity-label.md`、在线会议 `online-meeting.md`、加解密 `encryption-decryption.md`、拖放 `drag-drop-items.md`、扩展模块 `extension-module-outlook-add-ins.md`、REST/Web 服务 `use-rest-api.md` / `web-services.md`；事件——`onmessagesend-onappointmentsend-events.md`、`onmessagefromchanged-onappointmentfromchanged-events.md`、`smart-alerts-onmessagesend-walkthrough.md`、`on-new-compose-events-walkthrough.md`、`mobile-event-based.md`；移动端——`add-mobile-support.md`、`test-mobile-add-ins.md`、`mobile-log-appointments.md`、`one-outlook.md`；认证/调试——`faq-nested-app-auth-outlook-legacy-tokens.md`（旧令牌）、`sideload-outlook-add-ins-for-testing.md`、`testing-and-tips.md`、`debug-ui-less.md`；支持矩阵——`compare-outlook-add-in-support-in-outlook-for-mac.md`、`limits-for-activation-and-javascript-api-for-outlook-add-ins.md`、`tips-for-handling-date-values-in-outlook-add-ins.md`、`contextual-outlook-add-ins.md`（上下文加载项）。
- 交互写法直接对照 → [[节点 ③ 示例代码库]] 对应宿主示例的前端代码（Excel 看 `excel-*` 系列，Word 看 `word-*`，Outlook 看 `outlook-*`），取其 taskpane 结构与 Office.js 调用。
- 自定义函数高级实现 → `Office-Add-in-samples/Excel-custom-functions/`（官方仓库根示例集：`AsyncStorage`（异步存储）/ `AzureFunction`（云端 Azure Functions + 本地项目）/ `Batching`（批处理）/ `Storage`（存储）/ `web-worker`（Web Worker），对照官方云端与批处理模式，本地运行时取其前端写法）。
- 视觉与细节设计 → `design/` 全目录 28 篇按需取用：配色 `add-in-color.md`、图标 `add-in-icons.md`、布局 `add-in-layout.md`、动效 `using-motion-office-addins.md`、字体 `add-in-typography.md`、数据可视化 `data-visualization-guidelines.md`、语音 `voice-guidelines.md`、品牌/首启/导航模式（`branding-patterns.md` `first-run-experience-patterns.md` `navigation-patterns.md` `authentication-patterns.md`）。
- Outlook 身份令牌（legacy 认证）→ `outlook/authenticate-a-user-with-an-identity-token.md`、`outlook/validate-an-identity-token.md`、`outlook/inside-the-identity-token.md`（需 exchange 令牌场景才用）。

### 第五步 — 准备本地 HTTPS 证书（S5, 框架无关）

**解决什么**：Office 要求 SourceLocation 必须是 `https://`；生成并信任自签证书。**何时做**：能起服务前。**关联节点**：`assets/cert_manager.py`（`ensure_certs()` 运行时生成，SAN 含 localhost+127.0.0.1；开发期也可直接调 `scripts/cert_manager.py`）、`references/09`（WebView2 操作指引：证书信任/环回/运行时检查）、`references/04`（HTTPS 契约细节）、`references/10`（冻结/开发三态路径，治 bug #10 根因）。

`src/main.py` 首次以**管理员**运行把证书装进信任库并加 WebView2 环回豁免，之后普通双击即可。示例 `examples/PiForExcel/src/cert_manager.py` 是同款实现。

> **⚠ HTTPS 雷区**：SourceLocation 必须是 `https://`（Office 硬性要求）；首次运行无管理员权限时证书/环回会失败 → 宿主出现证书警告。用 `127.0.0.1` 而非 `localhost`（WebView 环回豁免与证书 SAN 对 IP 更稳）；区分不同加载项的是**端口**（默认 3141），改端口须同步改 manifest 的 SourceLocation。

**官方支撑**：

- 理解为什么必须 HTTPS → [[节点 ① 官方文档库]] 的 `develop/addressing-same-origin-policy-limitations.md`（同源策略限制——SourceLocation 必须 https 的原因）、`concepts/privacy-and-security.md`（隐私安全总览）。
- WebView/浏览器环境 → `concepts/browsers-used-by-office-web-add-ins.md`（各宿主用哪个 WebView/浏览器版本，决定支持哪些 API）。
- 第三方 Cookie 与信任域 → `develop/itp-and-third-party-cookies.md`（ITP/第三方 Cookie 限制）、`develop/trusted-domains.md`（通配符受信任域——跨域场景需要）。
- 本机证书信任/环回豁免的实操细节 → 本技能 `references/09`（WebView2 操作指引：信任/环回/运行环境，WebView2 主步骤见 S6），与上述官方同源文档互为印证。

### 第六步 — 宿主 WebView2 运行环境（S6, Setup and run → WebView2）

**解决什么**：让宿主（Excel/Word/PPT）的 **WebView2** 能加载并显示任务窗格——加载项前端不是跑在普通浏览器里，而是跑在宿主进程内嵌的 WebView2 中（Windows 桌面 = WebView2 / Edge Chromium；macOS/iOS = WKWebView、Android = Chrome WebView、网页版 = iframe，仅认知，本技能只做 Windows）。**何时做**：证书就绪（S5）、首次侧载（S7）之前。**关联节点**：`references/09`（**WebView2 操作指引——本步唯一主文档**：平台映射 → 运行时检查 → 证书信任 → 环回豁免 → 加载 → 调试 → 清缓存，全链路 6 步工作流，官方仓库内容只介绍引用、本地实操坑全量补全）、`assets/cert_manager.py`（证书信任 + 环回豁免封装）、S7 侧载（WebView2 按 SourceLocation 实际导航）。

**本步操作链（0→6，细节全部以 `references/09` 为准）**：

0. **认知**：WebView2 = 加载项宿主浏览器。平台映射见官方 `concepts/browsers-used-by-office-web-add-ins.md`（各宿主用哪个 WebView/浏览器）。
1. **运行时检查**：`C:/Program Files (x86)/Microsoft/EdgeWebView/Application/` 存在即已装；缺失装 Evergreen 常驻版。
2. **证书信任**：自签证书装 `LocalMachine\Root`（WebView2 沙箱只认机器库），有效期 ≤398 天（本技能 365 天），管理员首跑 `install_cert_to_trust_store()`。
3. **环回豁免**：管理员跑一次 `add_loopback_exemption()`（`CheckNetIsolation LoopbackExempt -a -n="microsoft.win32webviewhost_..."`）——WebView2 沙箱默认禁访 127.0.0.1。
4. **加载**：S7 侧载后 WebView2 按 manifest SourceLocation 导航 `https://127.0.0.1:3141/...`（用 127.0.0.1 不用 localhost）。
5. **调试**：本机加载项 WebView2 不暴露独立 CDP 端口 → 降级用 Office 运行时日志（`RuntimeLogging` 键）/ UIA（`verify_ribbon.py`）/ COM（`verify_excel_com.py`）。
6. **清缓存**：按 guid 精确清 `%LOCALAPPDATA%\Microsoft\Office\16.0\Wef`，绝不 rmtree 整个 Wef；`Wef\webview2` 共享缓存默认不碰。

**官方支撑**（只介绍引用，细节在 `references/09`）：平台与运行时 → `concepts/browsers-used-by-office-web-add-ins.md`、`testing/runtimes.md`、`develop/configure-your-add-in-to-use-a-shared-runtime.md`、`develop/loading-the-dom-and-runtime-environment.md`；调试 → `testing/debug-add-ins-using-devtools-edge-chromium.md`、`testing/debug-desktop-using-edge-chromium.md`、`testing/runtime-logging.md`、`reference/window-objects-unsupported-in-add-ins.md`；侧载/清缓存 → `testing/sideload-office-add-ins-for-testing.md`、`testing/clear-cache.md`；清单运行时元素 → 节点 ② `docs/manifest/runtime.md`、`docs/manifest/runtimes.md`。

> **⚠ WebView2 ≠ pywebview**：Office 加载项的 WebView2 是**宿主进程内嵌浏览器**（`msedgewebview2.exe`），由 Office 拉起、不经 Python 代码；Python 侧没有任何 `import webview`。pywebview（`import webview` 的第三方库）与本技能无关、已全库移除。二者同名易混，认准：本技能上下文里的 WebView 一律指 Office 宿主 WebView2。

### 第七步 — 注册加载项（S7, 固化进 EXE 入口）

**解决什么**：把加载项注册到宿主「我的加载项 → 开发者加载项」，并**用 sideload 容器启动宿主**（Ribbon 命令渲染的必要条件）。**何时做**：证书就绪、能侧载时。**关联节点**：`assets/installer.py`（`install_addin()` 解析 GUID/宿主，写注册表 `HKCU\Software\Microsoft\Office\WEF\Developer\{GUID}` 并复制 manifest 到 `%LOCALAPPDATA%\<Name>\`）、`assets/sideload_container.py`（**生成 sideload 容器 .xlsx**，`launch_host()` 用它启动宿主）、`assets/main.py`（统一 EXE 入口，安装链固化：`证书信任→环回豁免→install_addin()→生成容器→起服务→开宿主`）、`scripts/sideload.py`（手动侧载等价脚本）、`references/05`（注册表/目录机制、环境搭建）、`references/12-delivery-checklist.md`（分发验收）。

> **⚠ 侧载机制（必守）**：`WEF\Developer` 注册 + sideload 容器启动**就是官方正确部署机制**——注册表值名=manifest `<Id>`、值=manifest 完整路径，配合官方模板容器（`xl/webextensions/webextension.xml` 用 `store="developer" storeType="Registry"` + manifest Id）启动宿主。**只有宿主通过容器文件打开时 Ribbon 命令才激活渲染**；普通启动 EXCEL.EXE/WINWORD.EXE 只加载任务窗格、不渲染命令。因此 `launch_host()` 必须先生成容器（`create_sideload_container`）再 `Popen([exe, 容器.xlsx])`；复制 `installer.py` 时需同时复制 `sideload_container.py`。**不需要**复制 manifest 进 Wef 目录、也不新建 TrustedCatalog 条目（会殃及其他加载项）。若「容器已启动、任务窗格能开、但 Ribbon 命令不渲染」——**先查清单雷区**（S3：资源表分区/id 长度），**不要**怀疑侧载机制本身。

示例 `examples/PiForExcel/src/main.py` 是这条安装链的真实落点（含 Ribbon 加载项注册）。

**官方支撑**：

- 理解侧载机制 → [[节点 ① 官方文档库]] 的 `testing/sideload-office-add-ins-for-testing.md`（本机侧载总述）、`testing/sideload-add-in-with-unified-manifest.md`（统一清单侧载，对照）、`testing/create-a-network-shared-folder-catalog-for-task-pane-and-content-add-ins.md`（网络共享目录侧载）、`testing/sideload-office-add-ins-for-testing.md`（Web 端）、`testing/sideload-an-office-add-in-on-mac.md` / `testing/sideload-an-office-add-in-on-ipad.md`（其他平台，对照）。
- 清缓存与卸载 → `testing/clear-cache.md`（Office 缓存清理，改代码不生效时先做）、`testing/uninstall-add-in.md`（卸载）。
- sideload 容器（`xl/webextensions/webextension.xml`）的结构出处与官方调试机制对照 → 本技能 `docs/troubleshooting.md` 第十一章（容器启动是 Ribbon 命令渲染的必要条件，见 S7 侧载机制）。

### 第八步 — 测试与调试（S8, Test and Debug）

**质量体系三层心智图（Check / Test / Debug，唯一参照）**：

```
写代码 → Check（静态关卡：validate_manifest / verify_ribbon / py_compile，不启动真实宿主）
       → Test（动态验证：smoke_test / verify_office_host / verify_excel_com / capture，启动真实 Office 运行）
       → 失败 → Debug（复现→定位→修复→回归→沉淀，见 references/15-debug-discipline.md）
       → 全绿 → 七道门禁全绿 → 打包交付
```

- **Check 管「规约对不对」**：`validate_manifest.py`（结构/资源表分区/id 长度）、`verify_ribbon.py`（Ribbon 渲染断言）、`py_compile` + 导入检查——快、零宿主，写入后立即执行。
- **Test 管「行为对不对」**：`smoke_test.py`（HTTP 双 200 + office.js）、`verify_office_host.py`（真实宿主侧载合并七项）、`verify_excel_com.py`（COM 接口断言）、`capture` 截图留证——启动真实 Office 运行真实代码路径。
- **Debug 管「失败为什么、怎么修」**：任何 Check/Test 失败后进入 `references/15-debug-discipline.md` 闭环（复现→定位→修复→回归→沉淀），绝不无测试修 bug、绝不「改了没验证」；运行时日志是「命令不渲染」的第一手证据（见 `docs/troubleshooting.md` 第十四章）。

> **坑沉淀（遇到坑必做）**：排障性/环境相关/项目特有的坑 → 写入 `docs/troubleshooting.md`；只有「任何加载项开发前都必须知道、不先懂就会把方向做反」的核心主干坑才写进 SKILL.md 对应步骤——写前先自问「这是核心主干吗？」。

**解决什么**：零人工跑通官方「测试与调试」七项（Sideload / Clear cache / Debug / Uninstall / Runtime logging / onReady / Function command）。**何时做**：每轮改动后、打包前。**关联节点**：`references/11`（七项完整流程、诚实门禁语义、CDP 边界）、`references/09`（WebView2 操作指引：证书/环回/调试/清缓存）、`docs/troubleshooting.md`（端口碰撞、CDP 边界、运行时、调试器对话框）。

**七道门禁（脚本在** **`scripts/`，示例同款在** **`examples/PiForExcel/scripts/`** **可直接跑；S8 每道门禁都须跑绿才能进下一步）**

* **HTTP 冒烟** `smoke_test.py`：校验 manifest、起 HTTPS、确认 `/api/health` 与 `/taskpane.html` 双 200、页含 office.js，产出 `test-result.json`。`--app-module app`（ASGI 快捷）或 `--entry src/main.py`（框架无关）。

* **清单静态校验** `validate_manifest.py`：结构/必填项断言 + 资源表分区校验 + **id 长度校验（resid 引用与资源 id ≤32，[MS-OWEMXML] ReferenceId maxLength=32）**（S3 产物复检）。

* **真实 Office 断言** `verify_office_host.py`：真实宿主自动侧载并打开任务窗格，合并七项。诚实门禁语义：`real_office_verified=false` 属正确结果，非缺陷。 任何 failed（非 skipped）→ 进入 `references/15-debug-discipline.md` 闭环（Prove-It 复现 → 定位 → 修复 → 干净复测 → 沉淀到 `docs/troubleshooting.md` 09/14 章）。带 Ribbon 命令时加 `--sideload-container`（普通启动命令不渲染）。

* **Ribbon 渲染断言** `verify_ribbon.py`：UIA 枚举宿主选项卡栏断言 CustomTab 的 Label 存在 + PrintWindow 截图留证（注意窗口过窄时选项卡被挤到可视区外截图看不到，以 UIA 枚举为准）。

* **图标验证（Ribbon 图标唯一性 / 占位排查）** `check_icon_sizes.py`：核验 manifest 每个 `bt:Image` 声明尺寸与实际 PNG 像素一致性（`python scripts/check_icon_sizes.py --manifest manifest.xml --webroot webroot`，输出唯一 (resid,size) 核验数，缺文件/尺寸不匹配则非零退出）。配合 **UA 日志判定**（后端中间件打印 `[ICON-UA] path | UA | REF`，ms-office UA=EXCEL 主进程按 16/32/80 三尺寸请求全部图标）与**像素指纹**（功能区渲染区与候选图标 resize 8x12 + md5 比对，确认每个命令按钮图标唯一、非内置占位）三件套，是「任务窗格图标正常但功能区图标占位/高度一致」的排查与验收手段（完整流程见 `docs/troubleshooting.md` 第十六章）。

* **Excel 自动化测试（COM 接口断言）** `verify_excel_com.py`：经 `pywin32` 的 `Excel.Application` COM 接口自动化验证真实宿主状态——断言加载项已侧载（任务窗格 WebView2 已加载 `taskpane.html`）、断言「写入工作表」真实写入行/列数、断言「插入到 Excel」真实生成图表 Shape（遍历 `ActiveSheet.Shapes` 计数 +1、类型为图片/MsoShapeType）、断言一键演示在任务窗格生成预览（后端日志 `POST /api/chart 200` + 前端状态）。COM 断言是「任务窗格内按钮行为」的决定性证据，弥补 UIA/截图只能看外表、看不到 WebView2 内 DOM 的空白。

* **截图验证（留证）** `capture_excel.py` / `shot_hwnd.py`：对真实 Excel 窗口 PrintWindow 截图（修复 64 位句柄 restype + WNDENUMPROC 实例化），把功能区、任务窗格、图表插入结果截图落盘到 `docs/`，作为每一步验收的**视觉证据**。截图与 COM/UIA 断言互相印证，缺一不可：COM 证明“行为发生”，截图证明“用户可见”。

* **本机排障与清理**：端口碰撞 / WebView2 CDP 边界见 `docs/troubleshooting.md`；调试后清理用 `assets/uninstall.py`（复制到 `src/uninstall.py`，支持 `--what-if/--deep/--purge-data/--remove-program`）。

> **⚠ 运行时日志是「命令不渲染」的决定性诊断**：当 CDP 附加不可用（本机 WebView2 不暴露独立调试端口）时，用 **Office 运行时日志**直接拿到宿主拒绝/解析 manifest 的具体原因——这是比 CDP/截图更快、更可靠的第一手证据。启用方法：注册表 `HKCU\Software\Microsoft\Office\16.0\WEF\Developer\RuntimeLogging` 键**默认值**写日志文件路径（如 `C:\tmp\vizexcel_runtime.log`），重启 Excel 后日志即持续写入。典型命中文案：`Add-in manifest parsing starting`、`Resource Id specified for Label not found in ShortString resource table`（= Label 误放 LongStrings）、`Add-in manifest parsing` 异常。用完可删该键。详见 `docs/troubleshooting.md` 第十四章。

**官方支撑**：

- 测试/调试总览 → [[节点 ① 官方文档库]] 的 `testing/test-debug-office-add-ins.md`（测试总述）、`testing/debug-add-ins-overview.md`（调试总览——先选手段再动手）。
- 各调试手段 → `testing/attach-debugger-from-task-pane.md`（面板附加调试器）、`testing/debug-add-ins-using-devtools-edge-chromium.md`（Edge DevTools）、`testing/debug-desktop-using-edge-chromium.md`（VS Code+WebView2）、`develop/debug-office-add-ins-in-visual-studio.md`（VS，对照）、`testing/debug-add-ins-in-office-online.md`（Web 端）、`testing/debug-office-add-ins-on-ipad-and-mac.md`（Mac/iPad）、`testing/debug-function-command.md`（函数命令）、`testing/debug-initialize-onready.md`（onReady）、`testing/debug-autolaunch.md`（事件加载项）、`testing/test-debug-non-local-server.md`（非本地服务器环境）、`reference/window-objects-unsupported-in-add-ins.md`（不支持的 window 对象）。
- 「命令不渲染」第一手证据 → `testing/runtime-logging.md`（启用方法见上方运行时日志段）；清缓存 `testing/clear-cache.md`。
- API 报错对照 → `testing/application-specific-api-error-handling.md`（应用专属 API 错误处理）、`reference/javascript-api-for-office-error-codes.md`（通用错误码表）。
- 排错手册 → `testing/testing-and-troubleshooting.md`（用户侧）、`testing/troubleshoot-development-errors.md`（开发侧）、`testing/troubleshoot-event-based-and-spam-reporting-add-ins.md`（事件加载项）、`testing/troubleshoot-manifest.md`（清单校验）、`develop/troubleshoot-sso-in-office-add-ins.md`（SSO）、`develop/use-sso-in-event-based-activation.md`（事件激活 SSO/CORS）；宿主排错见 `excel/excel-add-ins-troubleshooting.md`、`outlook/troubleshoot-outlook-add-in-activation.md`、`word/word-add-ins-troubleshooting.md`。
- 测试方法学 → `testing/unit-testing.md`（单元测试）、`develop/usability-testing.md`（可用性测试）、`concepts/resource-limits-and-performance-optimization.md`（性能）。

### 第九步 — 打包成单文件 EXE（S9, 框架无关）

**解决什么**：把后端（任意框架）、证书逻辑、清单、`webroot/` 打成一个 `.exe`，用户双击即用。**何时做**：门禁通过后。**关联节点**：`scripts/build_exe.py`（`--entry src/main.py --name MyAddin`，打包前自动跑冒烟门禁，不过则中止）、`references/13-packaging.md`（构建细节/各框架命令/`--windowed`/冻结路径/PyInstaller 深度指南：参数、路径适配、排障、加固）、`references/14-delivery-template.md`（用户交付说明模板）、`references/12-delivery-checklist.md`（交付验收清单）、`references/10`（冻结态 `sys._MEIPASS` 路径）。

卸载链路 `dist/<Name>.exe --uninstall`（见 `assets/uninstall.py`）；开发一键 `assets/启动.bat` / `assets/卸载.bat`（复制到项目根，禁止手改）。示例 `examples/PiForExcel/scripts/build_exe.py` 生成该示例的 `dist/*.exe`。

**官方支撑**：

- 了解官方发布模型（对照用）→ [[节点 ① 官方文档库]] 的 `publish/publish.md`（发布总览）；升级兼容看 `publish/maintain-breaking-changes.md`（更新维护）、`publish/manage-trust-options.md`（自定义协议信任）；与现有 COM 加载项兼容看 `develop/make-office-add-in-compatible-with-existing-com-add-in.md`。
- 官方云托管/商店路径（本技能用 EXE 替代，仅对照）→ `publish/publish-add-in-vs-code.md`（VS Code 发 Azure）、`publish/deploy-office-add-in-sso-to-azure.md`（SSO 部署）、`publish/package-your-add-in-using-visual-studio.md` 与 `publish/host-an-office-add-in-on-microsoft-azure.md` 与 `publish/stage-outlook-add-in-azure.md`（VS/Azure 托管）、`publish/publish-nested-app-auth-add-in.md`（需管理员同意）、`publish/autolaunch-store-options.md`（事件激活上架）、`publish/publish-task-pane-and-content-add-ins-to-an-add-in-catalog.md`（SharePoint 目录）、`publish/government-cloud-guidance.md`（政府云）、`publish/publish-office-add-ins-to-appsource.md`（商店上架——本技能范围外）。
- 本技能打包实操 → `references/13-packaging.md`（单文件 EXE 构建细节）、`references/14-delivery-template.md`（交付说明模板）、`references/12-delivery-checklist.md`（交付验收清单）。

***
