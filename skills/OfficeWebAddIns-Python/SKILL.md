---
name: OfficeWebAddIns-Python
version: "0.1.0"
description: >-
  用 Python 在本机起 HTTPS 服务，从零做 Office Web 加载项，并打包成单个 Windows EXE。
  支持 Excel、Word、PowerPoint、Outlook、OneNote、Visio 全部宿主；从最简任务窗格到带功能区命令、
  事件、对话框、单点登录的大型加载项都覆盖。无需 Node.js/Electron/远程服务器/应用商店。
  后端框架不限（FastHTML 默认，Flask/FastAPI/Django/Streamlit/http.server/socket 均可）。
  适用：用 Python 从零做 Office 加载项、给现有加载项加 Python 后端、把加载项打包成用户端无需装
  Python/Node 的本地 EXE。触发语：“用 Python 从零做一个 Office 加载项”、“用 Python 写 Excel/Word/
  PPT 插件”、“把加载项打包成 EXE”、“本地起服务做 Office 加载项”。不适用：传统 VBA/.xlam 插件
  （模型不同）；打算上架微软应用商店的加载项（需统一清单加认证流程，超出本技能范围）。
agent_created: true
---

# OfficeWebAddIns-Python

> 强制门禁：本文档的核心是官方文档索引。官方文档是开发时的权威来源，**必须阅读**本文档的官方文档索引，根据官方文档执行具体操作。严禁在未阅读官方文档的情况下进行具体操作。

## 认知地图（Skill Graph Index）

**本技能解决一个问题**：不用 Node.js / 云托管 / 应用商店，用 Python 在本机起 HTTPS 服务，从零做 Office Web 加载项，并打包成单文件 Windows EXE（双击即用，用户端无需装 Python/Node）。覆盖 Excel、Word、PowerPoint、Outlook、OneNote、Visio 全部宿主；从最简任务窗格到带 Ribbon 命令、事件、对话框、单点登录的大型加载项都覆盖。后端框架不限（FastHTML 默认，Flask/FastAPI/Django/Streamlit/http.server 皆可）。

**结构关系（看懂这三点就懂了全局）**

1. **前后端分离**：前端（`webroot/`）只跑在 Office 内置浏览器 WebView2 里，用 Office.js 读写文档；后端（`src/`，任意 Python 框架）只起 HTTPS、送静态文件、提供薄 `/api`，**绝不**调宿主接口——Office.js 只在 WebView2 内、后端是独立进程，物理上调不到，文档变更只发生在前端（职责边界见 `references/04`）。
2. **单一目录结构（无路线分叉）**：无论「复制仓库构建产物进 `webroot/`」还是「从零手写 `webroot/taskpane.html`」，产物都是同一套结构；差异只在 `webroot/` 内容来源与后端框架代码，功能与架构不变。
3. **一条路径八个步骤（S1→S8）**：规划 → 脚手架 → 清单 → 前端 → 本地 HTTPS → 侧载 → 测试调试 → 打包。每步对应一个官方阶段，细节与契约见对应 `references/` 节点。

**目录结构（全技能唯一真相源，所有步骤共用；更严的契约见** **`docs/01-template-verified-implementation-contract.md`）**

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

**两个已验证示例（各步骤产物的真实落点）**

* `examples/Pi4Word/` — Word 最小任务窗格加载项（FastHTML 后端 + 单页面前端），对照「最简路径」。

* `examples/PiForExcel/` — Excel 加载项，含 Ribbon 命令、事件处理、多页面（landing / ui-gallery / architecture），对照「带命令与事件的大型加载项」。

**门禁 0 — 任务规划（S0，强制，不可跳过）**

> ⚠ 这是全技能第一条强制门禁：**任务开始前必须先做任务规划**，严禁未经规划直接动手、也严禁 LLM 凭“经验”跳步或合并关键流程。

* **必须产出 `task_plan.md`**（放项目根目录），逐条列出：工作流程、每一工作步骤、该步要完成的工作任务、所采取的工作手段或方法、产出物、验收标准（含质检要求）。验收标准必须量化、可执行、可验证（例如“截图可肉眼确认图标不同”“`verify_ribbon.py` 返回 passed=true”“`validate_manifest.py` passed:true 且官方 validate 为 The manifest is valid.”）。
* **逐步推进、逐步验收**：只有完成当前步骤的全部目标、内容与验收标准，并留证（产物/日志/截图/门禁输出）后，才能进入下一步；任何一步未达标，都不得声称该步完成、不得推进到下一步、不得宣称任务整体完成。
* **中途变更需求**：需求变更时先回到 S0 更新 `task_plan.md`，再按新规划继续；不得跳过规划直接改。
* **质检最严标准**：规划中须以最严格标准确立质检要求（如“全量校验、双跑验证、真机截图、COM 断言”），未达标不进入下一步。

**按需查阅的参考（非“跳步”依据，仅作为该步的手段/文档支撑）**

* 第一次做 → 按 S0 规划后顺读 S1→S8；开工前先读 `references/00`（总路由与权威约定）。

* 选框架 / 定结构 → `references/02`（框架对照）、`references/03`（蓝图与依赖锁）、`references/04`（后端 HTTPS 契约）。

* 写前端调宿主 → `references/06`（宿主 API 边界）、`references/07`（Ribbon/任务窗格生命周期）、`references/08`（跨宿主入口）。

* 本地 HTTPS / 排障 → `references/09`（WebView2/证书/环回坑）、`references/11`（门禁语义）、`docs/troubleshooting.md`。

* 打包 / 交付 → `references/13-packaging.md`、`references/14-delivery-template.md`、`references/12-delivery-checklist.md`、`references/10`（冻结态 `sys._MEIPASS` 路径）。

> 维护与背景：改了 `assets/` 模板后跑 `scripts/sync_template.py` 以 `assets/` 为单一事实源重新生成 `examples/`；作者向的技能知识账本 `docs/02-verified-knowledge-index.md`、审计与路线图 `docs/03-skill-audit-and-roadmap.md`（非必读，仅为技能维护留存）。

## 工作流（一条路径，八个步骤）

| 步骤          | 对应官方阶段                    | 做什么                  | 本步产物                                    |
| ----------- | ------------------------- | -------------------- | --------------------------------------- |
| S1 规划       | Plan                      | 选定宿主与范围              | 设计方案（12 块，模板 assets/design-template.md） |
| S2 脚手架      | Develop → 后端              | 搭建后端 HTTPS 服务（框架可换）  | `src/app.py` + `requirements.txt`       |
| S3 清单       | App package and manifest  | 编写清单                 | `manifest.xml`                          |
| S4 UI/UX    | UI and UX                 | 前端界面（任务窗格 + 命令 + 事件） | `webroot/taskpane.html`(+js/css)        |
| S5 本地 HTTPS | Setup and run             | 准备自签证书               | `certs/` + `src/cert_manager.py`        |
| S6 侧载       | Test and debug → Sideload | 注册加载项                | 注册表 `WEF\Developer\{GUID}`              |
| S7 测试与调试    | Test and debug            | 自动化门禁 + 本机排障         | `test-result.json`(passed)              |
| S8 打包发布     | Publish                   | 打包单文件 EXE            | `dist/<AddinName>.exe`                  |

> 下面每步只给「解决什么 / 何时做 / 关联节点」+ 落地与示例，细节见对应 `references/` 节点。

> 每步末尾的「**官方文档（权威来源）**」指向文末「官方文档索引」对应子节，本技能不重复其内容。

### 第一步 — 选定宿主与范围（S1, Plan）

**解决什么**：决定加载项面向哪个 Office 程序、对文档做哪些事，并产出**插件设计方案**。**何时做**：任何新加载项的起点。**关联节点**：`references/01`（澄清范围）、`references/02`（选意图分支：新建/改/调试/发布、单清单 vs 多清单、框架对照）、`references/03`（蓝图设计：任务窗格 UI 与后端 API 边界）。

**本步产物 = 插件设计方案**（不止一句“宿主+范围”）：用 `assets/design-template.md` 的 12 块模板逐块填写——目标定位 / 宿主形态 / 功能范围 / 数据流 / 接口契约 / 核心模块 / UI/UX / 性能 / 部署 / 测试 / 安全 / Roadmap。设计清楚后再进 S2，避免方向做反。方案文档落 `docs/design.md`（或项目根 `DESIGN.md`），并把「关键决策 + 验收标准」回写进 `task_plan.md`。

宿主对象模型入口（Excel `Excel.run`、Word `Word.run`、Outlook `Office.context.mailbox.item`）与要求集模型以官方文档为权威。先翻两个示例定目标形态：`examples/Pi4Word/`（Word 最小任务窗格）、`examples/PiForExcel/`（Excel 带命令与事件）。

**官方文档（权威来源）**：文末「官方文档索引 → 规划」、「官方文档索引 → 总览」、「官方文档索引 → 开发总览」；宿主专属对象模型（Excel/Word/Outlook…）见同索引「Excel（参考）」、「PowerPoint / Word（参考）」、「Outlook（参考）」段。

### 第二步 — 搭建后端服务（S2, 框架无关）

**解决什么**：起一个「能在 `127.0.0.1:3141` 上用 HTTPS 把 `webroot/` 送出来」的 Python 服务，满足统一契约（托管 `webroot/` + 提供 `/api/health`、`/api/config`、`/api/proxy`）。**何时做**：清单之前先把后端立起来。**关联节点**：`references/04`（端口/主机/证书/同源/生命周期 + 职责边界）、`references/03`（蓝图与依赖锁）、`references/02`（框架对照）。

**后端模板（直接复制，别手写）**：`assets/app_template.py`（默认 FastHTML，复制到 `src/app.py`）；换框架用 `assets/backend_flask.py` / `assets/backend_fastapi.py` / `assets/backend_django_snippet.py` / `assets/backend_http_server.py`（分别对应 Flask / FastAPI / Django / 原生 http.server），目录结构与 `/api` 契约完全一致，只换具体框架代码。想看真实后端实现，读 `examples/Pi4Word/src/app.py`（FastHTML 最小）或 `examples/PiForExcel/src/app.py`（带更多路由）。

> **后端绝不调宿主接口**（为什么、违反了会怎样见 `references/04` 的「职责边界」段）。这是全技能硬约束，文档变更只发生在前端。

> **TDD 铁律（后端 ASGI 接口，必须）**：写任何接口 handler 之前，先用 `pytest` + `TestClient`（FastAPI）或 `httpx.ASGITransport`（FastHTML/其它 ASGI）写**失败用例**（Red）——先断言 `/api/health`、`/api/config`、`/api/proxy` 及各业务接口的状态码与响应结构；再实现最小 handler 跑绿（Green）；最后在测试全绿前提下重构（Refactor）。前端同理：Ribbon 回调 / Office.js 调用的逻辑先写**失败断言**再实现。测试即接口契约文档，回归保障见 `references/15-debug-discipline.md`。

**官方文档（权威来源）**：文末「官方文档索引 → 框架、编辑器与工具」、「官方文档索引 → 开发总览」、「官方文档索引 → 配置与运行」——框架选型、开发环境、服务运行方式以此为准（技能用 FastHTML 替代官方 Node/Yeoman）。

### 第三步 — 编写清单（S3）

**解决什么**：写 `manifest.xml`，`SourceLocation` 指向 `https://127.0.0.1:3141/taskpane.html`。**何时做**：后端立起后。**关联节点**：`assets/manifest.xml`（最小任务窗格模板，复制到项目根）、`scripts/validate_manifest.py`（S7 门禁复检）、`references/10`（冻结态路径，若清单引用本地资源）。

换宿主只改 `<Host Name="..."/>`（Excel=Workbook、Word=Document、PowerPoint=Presentation、OneNote=Notebook、Visio=Diagram）；Outlook 需 `VersionOverrides`（Mailbox 宿主）；功能区按钮/菜单加 `VersionOverrides` 块。两个成品参照：`examples/Pi4Word/manifest.xml`（最小）、`examples/PiForExcel/manifest.xml`（含功能区 VersionOverrides）。完整清单写法（两种清单对比、元素顺序、宿主声明）以官方文档为权威。

> **改完必验（双跑）**：每次改动 manifest 后执行 `python scripts/validate_manifest.py --manifest manifest.xml --expect-port 3141`（技能内置门禁，含**资源表分区校验**与 **id 长度校验 ≤32**）**并同时** `npx office-addin-manifest validate manifest.xml`（官方本地 schema 校验，`The manifest is valid.`）。⚠ 官方校验才查 `ImageReferenceId MaxLength=32` 等 **schema 长度约束**——内置校验的 resid 匹配只查「悬空」不查「长度」，超长 id 匹配依然通过、但 Excel 会拒绝解析命令集，**两者缺一不可**（真机实证 2026-08-30，见常见坑 10）。manifest 结构坑见下方「常见坑」6-10 条——它们是「任务窗格正常但命令不渲染」的头号原因。

**官方文档（权威来源）**：文末「官方文档索引 → 应用包与清单」、「官方文档索引 → 配置与运行」、「官方文档索引 → 界面与体验」——清单元素、两种清单对比、宿主声明、命令声明以此为准。

### 第四步 — 搭建前端界面（S4, UI and UX）

**解决什么**：完整前端界面——(1) 任务窗格入口 `webroot/taskpane.html` 用 Office.js 读写文档；(2) 加载项命令（`VersionOverrides` 声明按钮/菜单 + 前端回调）；(3) 事件处理（`addHandlerAsync`/绑定事件/`Office.addin`）。**何时做**：清单后能加载页面时。**关联节点**：`references/06`（前端调宿主 API 的边界与本地化易错点）、`references/07`（manifest/taskpane.html/app.py/main.py 职责边界）、`references/08`（跨宿主入口与 Ribbon 回调，技能原创综合）。

**前端模板**：FastHTML 也能搭前端——前端资源（vendored JS/CSS、图标）放 `webroot/`，由后端 `fast_app(static_path=...)` 托管，与 Flask/FastAPI 无异，详见 `assets/app_template.py`。看真实前端：`examples/PiForExcel/webroot/`（Ribbon 命令 + 事件 + 多页面：landing/ui-gallery/architecture）、`examples/Pi4Word/webroot/taskpane.html`（最小任务窗格）。

> 关于「复制仓库前端 vs 从零手写」：见上方「结构关系」第 2 点——两条路产物结构相同，命令与事件无论哪种都加在 `webroot/` 前端代码里。

**官方文档（权威来源）**：文末「官方文档索引 → 界面与体验」、「官方文档索引 → 通用接口模型」、「官方文档索引 → 配置与运行」、「官方文档索引 → 认证与授权」——UI/UX、Office.js 模型、事件、对话框、SSO 以此为准。

### 第五步 — 准备本地 HTTPS 证书（S5, 框架无关）

**解决什么**：Office 要求 SourceLocation 必须是 `https://`；生成并信任自签证书。**何时做**：能起服务前。**关联节点**：`assets/cert_manager.py`（`ensure_certs()` 运行时生成，SAN 含 localhost+127.0.0.1；开发期也可直接调 `scripts/cert_manager.py`）、`references/09`（证书信任/环回/WebView2 专属坑）、`references/04`（HTTPS 契约细节）、`references/10`（冻结/开发三态路径，治 bug #10 根因）。

`src/main.py` 首次以**管理员**运行把证书装进信任库并加 WebView2 环回豁免，之后普通双击即可。示例 `examples/PiForExcel/src/cert_manager.py` 是同款实现。

**官方文档（权威来源）**：文末「官方文档索引 → 配置与运行」、「官方文档索引 → 隐私、安全与存储」、「官方文档索引 → 规划」——HTTPS、证书、同源策略、WebView2 运行时以此为准。

### 第六步 — 注册加载项（S6, 固化进 EXE 入口）

**解决什么**：把加载项注册到宿主「我的加载项 → 开发者加载项」，并**用 sideload 容器启动宿主**（Ribbon 命令渲染的必要条件）。**何时做**：证书就绪、能侧载时。**关联节点**：`assets/installer.py`（`install_addin()` 解析 GUID/宿主，写注册表 `HKCU\Software\Microsoft\Office\WEF\Developer\{GUID}` 并复制 manifest 到 `%LOCALAPPDATA%\<Name>\`）、`assets/sideload_container.py`（**生成 sideload 容器 .xlsx**，`launch_host()` 用它启动宿主）、`assets/main.py`（统一 EXE 入口，安装链固化：`证书信任→环回豁免→install_addin()→生成容器→起服务→开宿主`）、`scripts/sideload.py`（手动侧载等价脚本）、`references/05`（注册表/目录机制、环境搭建）、`references/12-delivery-checklist.md`（分发验收）。

> **⚠ 关键机制（真机验证）**：`WEF\Developer` 注册的 Web Add-in 命令，**只有宿主通过 sideload 容器文件打开时才激活渲染**；普通启动 EXCEL.EXE/WINWORD.EXE 只加载任务窗格、**不渲染 Ribbon 命令**（CustomTab/OfficeTab 均如此）。因此 `launch_host()` 必须先生成容器（`create_sideload_container`）再用 `Popen([exe, 容器.xlsx])` 启动。复制 `installer.py` 到 `src/` 时需同时复制 `sideload_container.py`。容器结构照抄 office-addin-debugging（`xl/webextensions/webextension.xml` 用 `store="developer" storeType="Registry"` + manifest Id），详见 `docs/troubleshooting.md` 第十一章。

> **⚠ 修复纠偏（2026-08-30 真机铁证）**：WEF\Developer + sideload 容器**就是官方正确部署机制**（注册表值名=manifest `<Id>`、值=manifest 完整路径 + 官方模板容器 + 容器启动宿主），**不需要**复制 manifest 进 Wef 目录、也不新建 TrustedCatalog 条目（后者会殃及其他加载项）。若「容器已启动、任务窗格能开、但 Ribbon 命令不渲染」——**先查 manifest 资源表分区**（Label/Title 必须 `bt:ShortStrings`，误放 `LongStrings` 会被 Office 拒绝解析命令集，见常见坑 9），**不要**怀疑 sideload 机制本身。

示例 `examples/PiForExcel/src/main.py` 是这条安装链的真实落点（含 Ribbon 加载项注册）。

**官方文档（权威来源）**：文末「官方文档索引 → 测试与调试」、「官方文档索引 → 配置与运行」——侧载方式、注册表机制、清缓存/卸载以此为准。

### 第七步 — 测试与调试（S7, Test and Debug）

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

**解决什么**：零人工跑通官方「测试与调试」七项（Sideload / Clear cache / Debug / Uninstall / Runtime logging / onReady / Function command）。**何时做**：每轮改动后、打包前。**关联节点**：`references/11`（七项完整流程、诚实门禁语义、CDP 边界）、`references/09`（证书/环回/WebView2 高频坑）、`docs/troubleshooting.md`（端口碰撞、CDP 边界、运行时、调试器对话框）。

**七道门禁（脚本在** **`scripts/`，示例同款在** **`examples/PiForExcel/scripts/`** **可直接跑；S7 每道门禁都须跑绿才能进下一步）**

* **HTTP 冒烟** `smoke_test.py`：校验 manifest、起 HTTPS、确认 `/api/health` 与 `/taskpane.html` 双 200、页含 office.js，产出 `test-result.json`。`--app-module app`（ASGI 快捷）或 `--entry src/main.py`（框架无关）。

* **清单静态校验** `validate_manifest.py`：结构/必填项断言 + 资源表分区校验 + **id 长度校验（resid 引用与资源 id ≤32，[MS-OWEMXML] ReferenceId maxLength=32）**（S3 产物复检）。

* **真实 Office 断言** `verify_office_host.py`：真实宿主自动侧载并打开任务窗格，合并七项。诚实门禁语义：`real_office_verified=false` 属正确结果，非缺陷。 任何 failed（非 skipped）→ 进入 `references/15-debug-discipline.md` 闭环（Prove-It 复现 → 定位 → 修复 → 干净复测 → 沉淀到 `docs/troubleshooting.md` 09/14 章）。带 Ribbon 命令时加 `--sideload-container`（普通启动命令不渲染）。

* **Ribbon 渲染断言** `verify_ribbon.py`：UIA 枚举宿主选项卡栏断言 CustomTab 的 Label 存在 + PrintWindow 截图留证（注意窗口过窄时选项卡被挤到可视区外截图看不到，以 UIA 枚举为准）。

* **图标验证（Ribbon 图标唯一性 / 占位排查）** `check_icon_sizes.py`：核验 manifest 每个 `bt:Image` 声明尺寸与实际 PNG 像素一致性（`python scripts/check_icon_sizes.py --manifest manifest.xml --webroot webroot`，输出唯一 (resid,size) 核验数，缺文件/尺寸不匹配则非零退出）。配合 **UA 日志判定**（后端中间件打印 `[ICON-UA] path | UA | REF`，ms-office UA=EXCEL 主进程按 16/32/80 三尺寸请求全部图标）与**像素指纹**（功能区渲染区与候选图标 resize 8x12 + md5 比对，确认每个命令按钮图标唯一、非内置占位）三件套，是「任务窗格图标正常但功能区图标占位/高度一致」的排查与验收手段（完整流程见 `docs/troubleshooting.md` 第十六章）。

* **Excel 自动化测试（COM 接口断言）** `verify_excel_com.py`：经 `pywin32` 的 `Excel.Application` COM 接口自动化验证真实宿主状态——断言加载项已侧载（任务窗格 WebView2 已加载 `taskpane.html`）、断言「写入工作表」真实写入行/列数、断言「插入到 Excel」真实生成图表 Shape（遍历 `ActiveSheet.Shapes` 计数 +1、类型为图片/MsoShapeType）、断言一键演示在任务窗格生成预览（后端日志 `POST /api/chart 200` + 前端状态）。COM 断言是「任务窗格内按钮行为」的决定性证据，弥补 UIA/截图只能看外表、看不到 WebView2 内 DOM 的空白。

* **截图验证（留证）** `capture_excel.py` / `shot_hwnd.py`：对真实 Excel 窗口 PrintWindow 截图（修复 64 位句柄 restype + WNDENUMPROC 实例化），把功能区、任务窗格、图表插入结果截图落盘到 `docs/`，作为每一步验收的**视觉证据**。截图与 COM/UIA 断言互相印证，缺一不可：COM 证明“行为发生”，截图证明“用户可见”。

* **本机排障与清理**：端口碰撞 / WebView2 CDP 边界见 `docs/troubleshooting.md`；调试后清理用 `assets/uninstall.py`（复制到 `src/uninstall.py`，支持 `--what-if/--deep/--purge-data/--remove-program`）。

> **⚠ 运行时日志是「命令不渲染」的决定性诊断（真机验证 2026-08-30）**：当 CDP 附加不可用（本机 WebView2 不暴露独立调试端口）时，用 **Office 运行时日志**直接拿到宿主拒绝/解析 manifest 的具体原因——这是比 CDP/截图更快、更可靠的第一手证据。启用方法：注册表 `HKCU\Software\Microsoft\Office\16.0\WEF\Developer\RuntimeLogging` 键**默认值**写日志文件路径（如 `C:\tmp\vizexcel_runtime.log`），重启 Excel 后日志即持续写入。典型命中文案：`Add-in manifest parsing starting`、`Resource Id specified for Label not found in ShortString resource table`（= Label 误放 LongStrings）、`Add-in manifest parsing` 异常。用完可删该键。详见 `docs/troubleshooting.md` 第十四章。

**官方文档（权威来源）**：文末「官方文档索引 → 测试与调试」、「官方文档索引 → 认证与授权」——七项测试、调试、排错、SSO 排错以此为准。

### 第八步 — 打包成单文件 EXE（S8, 框架无关）

**解决什么**：把后端（任意框架）、证书逻辑、清单、`webroot/` 打成一个 `.exe`，用户双击即用。**何时做**：门禁通过后。**关联节点**：`scripts/build_exe.py`（`--entry src/main.py --name MyAddin`，打包前自动跑冒烟门禁，不过则中止）、`references/13-packaging.md`（构建细节/各框架命令/`--windowed`/冻结路径）、`references/14-delivery-template.md`（用户交付说明模板）、`references/12-delivery-checklist.md`（交付验收清单）、`references/10`（冻结态 `sys._MEIPASS` 路径）。

卸载链路 `dist/<Name>.exe --uninstall`（见 `assets/uninstall.py`）；开发一键 `assets/启动.bat` / `assets/卸载.bat`（复制到项目根，禁止手改）。示例 `examples/PiForExcel/scripts/build_exe.py` 生成该示例的 `dist/*.exe`。

**官方文档（权威来源）**：文末「官方文档索引 → 发布（Publish）」——发布/更新/部署（技能用单文件 EXE 替代官方云托管/AppSource）以此为准。

## 常见坑（已验证）

> **坑沉淀规则**：排障性、环境相关、项目特有、需长上下文展开的坑，一律优先沉淀到 `docs/troubleshooting.md`；只有属于**特别重要的核心、主干**内容——任何加载项开发前都必须知道、写代码前不先懂就会把方向做反的——才写进本节。新增坑时先自问「这是核心主干吗？」，不是就放 `docs/troubleshooting.md`，保持本节精简（本技能用「SKILL.md 主干 + docs/troubleshooting.md 排障」双层沉淀，避免文档膨胀）。

1. **Office.js 是浏览器端 JavaScript，不是 Python**——文档逻辑跑在 WebView 里；后端只负责把 `webroot/` 送出来，绝不调宿主接口（职责边界见 `references/04`）。
2. **各宿主** **`run`** **在** **`load()`/写入后必须** **`await ctx.sync()`**，否则取到旧值（Outlook 无 `run`，用 `Office.context.mailbox.item`）；宿主写法见 `references/06`。
3. **必须用 HTTPS**——自签证书起服务；首次以管理员身份运行一次信任它。
4. **`127.0.0.1`** **即本机回环**：区分不同加载项的是**端口**（默认 3141），改端口须同步改 manifest 的 SourceLocation；用 `127.0.0.1` 而非 `localhost` 因 WebView 环回豁免与证书 SAN 对 IP 更稳。
5. **首次运行需管理员权限**——证书/环回无管理员会失败 → 宿主里出现证书警告。
6. **TaskPane 顶层 `VersionOverrides` 只能用 `VersionOverridesV1_0`**——V1_1 必须嵌套在 V1_0 内；顶层直接用 V1_1 时整个命令集不注册（任务窗格仍能开，Ribbon 无命令）。这是「任务窗格正常但命令全消失」的头号嫌疑。
7. **V1_0 必需首个子元素 `<Description resid="..." />`**——`VersionOverridesV1_0` 的子元素顺序是 Description → Hosts → Resources，缺 Description 会被本地 schema 拒绝。
8. **`CustomTab` 子元素顺序：`Group`/`OfficeGroup` 在前、`Label` 在后**（MS-OWEMXML 2.2.189）；`Group` 内顺序为 Label → Icon → Control。Label 放错位置会 schema 校验失败、命令不渲染。
9. **`Label`/`Supertip Title` 资源必须放 `bt:ShortStrings`，误放 `bt:LongStrings` 会让 Office 拒绝解析命令集、整个 CustomTab 不渲染**（真机实证：P14 新增图表的 3 个 Label 误入 LongStrings，本地 schema 校验仍通过，但 Office 运行时日志报 `Resource Id specified for Label not found in ShortString resource table`，Ribbon 命令全消失而任务窗格正常）。`validate_manifest.py` 已内置资源表分区校验，改完必跑；新增图表时 Label 用 `_Label` 结尾、Desc 用 `_Desc` 结尾，Label 放 ShortStrings、Desc 放 LongStrings。

10. **所有资源 id / resid 引用值长度必须 ≤32**——`[MS-OWEMXML] 5.6` 定义 `ReferenceId = maxLength 32`，其子类 `ImageReferenceId / ShortReferenceId / LongReferenceId / URLReferenceId` 全部继承。超过 32 时 Excel 拒绝解析命令集、整个 CustomTab 不渲染（任务窗格正常）。**真机实证（2026-08-30）**：`Icon_chart_echarts_candlestick_16` 等 12 个 resid id 超长（33/36 字符）→ 内置 validate 的 resid 匹配仍通过（只查悬空不查长度）、官方 `office-addin-manifest validate` 报 25 个 `ImageReferenceId ... MaxLength` schema 错误、真机 Ribbon 无 VizExcel 选项卡。修复：resid id 缩短到 ≤32（如 `Icon_chart_echarts_candlestick_16` → `Icon_candlestick_16`）。**规矩：改 manifest 后必须「双跑」——内置 validate（校验引用↔定义、分区、长度）**加**官方 validate（校验 schema 长度等）**，再真机 verify_ribbon 确认。`validate_manifest.py` 已内置 id 长度校验，改完必跑。

11. **Ribbon 命令图标必须可缓存，图标响应** **`no-store`** **会让 Office 拒用已下载图标、功能区显示内置占位（蓝色立体六边形）**——`taskpane.html` 等文档资源禁用缓存是合理的，但**图标请求（bt:Image 的 DefaultValue URL）绝不能带 `no-cache, no-store, must-revalidate`**：Office 图标加载器虽会按 16/32/80 三尺寸全部下载并 200，却因「不可缓存」拒绝使用下载结果，于是每个命令按钮都显示同一高度、内容各异的任务窗格图标正常、但功能区图标全部占位或高度一致。**真机实证（2026-08-31）**：EXCEL 主进程已请求 420 个图标（140 命令 × 3 尺寸）全 200 仍占位；像素比对证明 Office 渲染的是内置占位非我们的图标；curl 实测图标响应头含 `cache-control: no-cache, no-store, must-revalidate`；修复后端静态中间件——仅对 `/css/`、`/js/` 强制 no-store，图标（`/assets/`）保留 StaticFiles 默认 ETag 协商缓存——清 WEF 缓存冷启动后 12 个命令按钮像素指纹全部唯一、非占位。排查手段：`check_icon_sizes.py`（先排除文件/尺寸问题）→ UA 日志（确认 Office 已下载）→ 像素指纹（证明是否占位）→ curl 看响应头（锁定 no-store）。完整流程见 `docs/troubleshooting.md` 第十六章。

> 每次改动 manifest 后，用 `npx office-addin-manifest validate manifest.xml` 做**本地 schema 校验**（可靠依据）；远程 acceptance 对 V1_1 有兼容误报，勿以远程结果否定本地。官方校验才查 `ImageReferenceId MaxLength=32` 等 schema 长度约束（内置 validate 查不到），详见常见坑 10。

> 其余非主干排障（侧载后宿主已开需重启、冻结路径 `sys._MEIPASS`）见 `docs/troubleshooting.md` 与 `references/13-packaging.md`；证书/环回/WebView2 专属坑见 `references/09`；环境搭建见 `references/05`。

***

## 官方文档索引

本技能**不重复**官方文档内容。官方文档是**唯一权威来源**，开发时**必须阅读**对应官方页面。
本索引把 Microsoft Learn 左侧菜单栏的**每一个子项**列出，并标注：主题、链接、涵盖内容点、
在技能 8 步工作流中的位置，方便你按图索骥。

索引基于：<https://learn.microsoft.com/en-us/office/dev/add-ins/overview/office-add-ins>
（左侧菜单 = 整个 Office Add-ins 文档集的目录）

工作流位置缩写：

* S1 规划 / S2 脚手架 / S3 清单 / S4 UI/UX / S5 本地 HTTPS / S6 侧载 / S7 测试与调试 / S8 打包发布 / 参考（本技能不覆盖，按需查阅）

> 说明：本技能用 **FastHTML + 本地 HTTPS + 单文件 EXE** 替代官方的 Node.js/Yeoman/云托管/
> AppSource 发布。凡官方步骤涉及这些，索引里会标注"技能用 FastHTML/EXE 替代"，具体看
> 技能自带文件（`assets/`、`scripts/`、`references/13-packaging.md`），不在此重复官方内容。

***

### 总览（`About Office Add-ins`）

| 主题                                      | 链接                                                                                                      | 涵盖内容点               | 工作流位置               |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------- | ------------------- | ------------------- |
| Office Add-ins Documentation（文档根）       | <https://learn.microsoft.com/en-us/office/dev/add-ins/>                                                 | 整套文档入口              | 参考                  |
| About Office Add-ins                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/overview/office-add-ins>                          | 平台总览、组件、能做什么        | 参考                  |
| Beginner's guide                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/overview/learning-path-beginner>                  | 新手学习路径              | S1                  |
| Set up your development environment     | <https://learn.microsoft.com/en-us/office/dev/add-ins/overview/set-up-your-dev-environment>             | 搭建开发环境（官方用 Node 等）  | S2（技能用 FastHTML 替代） |
| Excel 快速开始（jQuery）                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/excel-quickstart-jquery>              | Excel Hello world   | S2（参考）              |
| Excel 自定义函数快速开始                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/excel-custom-functions-quickstart>    | 自定义函数入门             | S2（参考）              |
| OneNote 快速开始                            | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/onenote-quickstart>                   | OneNote Hello world | S2（参考）              |
| Outlook 快速开始（Yo Office）                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/outlook-quickstart-yo>                | Outlook Hello world | S2（参考）              |
| PPT 快速开始（Yo Office）                     | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/powerpoint-quickstart-yo>             | PPT Hello world     | S2（参考）              |
| Project 快速开始                            | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/project-quickstart>                   | Project Hello world | S2（参考）              |
| Word 快速开始（Yo Office）                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/word-quickstart-yo>                   | Word Hello world    | S2（参考）              |
| Explore Office JS APIs using Script Lab | <https://learn.microsoft.com/en-us/office/dev/add-ins/overview/explore-with-script-lab>                 | 用 Script Lab 试 API  | S4（参考）              |
| Copy Script Lab snippet to Yo Office    | <https://learn.microsoft.com/en-us/office/dev/add-ins/overview/create-an-office-add-in-from-script-lab> | 从 Script Lab 生成项目   | S2（参考）              |
| Samples                                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/overview/office-add-in-code-samples>              | 官方示例代码库             | 参考                  |

### 规划（`Plan`）

| 主题                                         | 链接                                                                                                      | 涵盖内容点                | 工作流位置   |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------- | -------------------- | ------- |
| Lifecycle overview / Core concepts         | <https://learn.microsoft.com/en-us/office/dev/add-ins/overview/core-concepts-office-add-ins>            | 核心概念、生命周期            | S1      |
| Add-in development best practices          | <https://learn.microsoft.com/en-us/office/dev/add-ins/concepts/add-in-development-best-practices>       | 开发最佳实践               | S1      |
| Office versions and requirement sets       | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/office-versions-and-requirement-sets>     | 版本与要求集               | S1 / S3 |
| Requirements for running add-ins           | <https://learn.microsoft.com/en-us/office/dev/add-ins/concepts/requirements-for-running-office-add-ins> | 运行前提条件               | S1      |
| Install the latest Office version          | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/install-latest-office-version>            | 安装最新 Office          | S1      |
| Browsers and webview controls              | <https://learn.microsoft.com/en-us/office/dev/add-ins/concepts/browsers-used-by-office-web-add-ins>     | Office 用的浏览器/WebView | S5      |
| Runtimes in Office Add-ins                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/runtimes>                                 | 运行时（共享/非共享）          | S4 / S5 |
| Manage both unified & add-in only manifest | <https://learn.microsoft.com/en-us/office/dev/add-ins/concepts/duplicate-legacy-metaos-add-ins>         | 两种清单并存管理             | S3      |
| Extend to other parts of Microsoft 365     | <https://learn.microsoft.com/en-us/office/dev/add-ins/concepts/extend-to-microsoft-365>                 | 扩展到 M365 其他面         | S1      |

### 开发总览（`Develop / Overview`）

| 主题                                       | 链接                                                                                                      | 涵盖内容点               | 工作流位置  |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------- | ------------------- | ------ |
| Develop Office Add-ins（开发总览）             | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/develop-overview>                         | 开发流程总览              | S1–S8  |
| API reference                            | <https://learn.microsoft.com/en-us/office/dev/add-ins/reference/javascript-api-for-office>              | Office.js API 参考总入口 | S4（参考） |
| Understand the Office JavaScript API     | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/understand-the-javascript-api-for-office> | Office.js 总体模型      | S4     |
| Using the application-specific API model | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/application-specific-api-model>           | 应用专属 API 模型         | S4     |

### 通用接口模型（`Common API model`）

| 主题                                        | 链接                                                                                                          | 涵盖内容点                 | 工作流位置 |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------- | --------------------- | ----- |
| Common JavaScript API object model        | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/office-javascript-api-object-model>           | 通用 API 对象模型           | S4    |
| Asynchronous programming                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/asynchronous-programming-in-office-add-ins>   | 异步编程（队列/context.sync） | S4    |
| Support for content and task pane add-ins | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/support-for-task-pane-and-content-add-ins>    | 内容/任务窗格支持             | S4    |
| Bind to regions                           | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/bind-to-regions-in-a-document-or-spreadsheet> | 绑定文档区域                | S4    |

### 配置与运行（`Setup and run your add-in`）

| 主题                                           | 链接                                                                                                                            | 涵盖内容点               | 工作流位置 |
| -------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ------------------- | ----- |
| Reference Office.js                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/referencing-the-javascript-api-for-office-library-from-its-cdn> | 引用 office.js CDN    | S4    |
| Specify hosts/API with unified manifest      | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/specify-office-hosts-and-api-requirements-unified>              | 统一清单声明宿主/要求集        | S3    |
| Specify hosts/API with add-in only manifest  | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/specify-office-hosts-and-api-requirements>                      | 仅插件清单声明宿主/要求集       | S3    |
| Platform-specific requirement sets           | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/platform-specific-requirement-sets>                             | 各平台要求集              | S3    |
| Logic of API requirement configuration       | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/understand-requirement-configuration>                           | 要求集配置逻辑             | S3    |
| Check API availability at runtime            | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/specify-api-requirements-runtime>                               | 运行时检测 API 可用性       | S4    |
| Load sequence of an add-in                   | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/loading-the-dom-and-runtime-environment>                        | 加载时序                | S4    |
| Initialize your add-in                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/initialize-add-in>                                              | 初始化（Office.onReady） | S4    |
| Connect Office.js to any JS framework        | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/connect-to-javascript-frameworks>                               | 对接前端框架              | S4    |
| Automatically open task pane with a document | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/automatically-open-a-task-pane-with-a-document>                 | 随文档自动开面板            | S4    |
| Automatically open on installation           | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/automatically-open-on-installation>                             | 安装即开面板              | S4    |
| Configure shared runtime                     | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/configure-your-add-in-to-use-a-shared-runtime>                  | 共享运行时               | S4    |
| Outlook 事件激活                                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/event-based-activation>                                         | 事件激活                | S4    |
| Run code on document open                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/run-code-on-document-open>                                      | 文档打开即跑代码            | S4    |

### 应用包与清单（`App package and manifest`）

| 主题                                 | 链接                                                                                                                               | 涵盖内容点             | 工作流位置               |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- | ----------------- | ------------------- |
| App package for Microsoft 365      | <https://learn.microsoft.com/en-us/office/dev/add-ins/overview/app-package-for-microsoft-365>                                    | 应用包结构             | S3                  |
| Manifest overview                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/add-in-manifests>                                                  | 两种清单总览            | S3                  |
| Unified manifest for Microsoft 365 | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/unified-manifest-overview>                                         | 统一清单（JSON）        | S3（技能用 add-in only） |
| "requirements" in unified manifest | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/requirements-property-unified-manifest>                            | 统一清单 requirements | S3                  |
| Compare unified vs add-in only     | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/json-manifest-overview>                                            | 两种清单对比            | S3                  |
| Convert to unified manifest        | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/convert-xml-to-json-manifest>                                      | 转换清单              | S3                  |
| Add-in only manifest overview      | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/xml-manifest-overview>                                             | 仅插件清单（XML，本技能所用）  | S3                  |
| Add-in only manifest reference     | <https://learn.microsoft.com/en-us/office/dev/add-ins/reference/manifest-reference>                                              | 清单元素完整参考          | S3（参考）              |
| Manifest element ordering          | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/manifest-element-ordering>                                         | 元素顺序              | S3                  |
| Update API and manifest version    | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/update-your-javascript-api-for-office-and-manifest-schema-version> | 升级版本              | S3                  |

### 隐私、安全与存储（`Privacy, security, and storage`）

| 主题                            | 链接                                                                                                                                 | 涵盖内容点          | 工作流位置   |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | -------------- | ------- |
| Privacy and security overview | <https://learn.microsoft.com/en-us/office/dev/add-ins/concepts/privacy-and-security>                                               | 隐私安全总览         | S4 / S5 |
| Request permissions           | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/requesting-permissions-for-api-use-in-content-and-task-pane-add-ins> | 权限请求           | S3      |
| ITP and third-party cookies   | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/itp-and-third-party-cookies>                                         | ITP/第三方 Cookie | S5      |
| Address same origin policy    | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/addressing-same-origin-policy-limitations>                           | 同源策略限制         | S5      |
| Wildcard trusted domains      | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/trusted-domains>                                                     | 通配符受信任域        | S5      |
| Persist state and settings    | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/persisting-add-in-state-and-settings>                                | 状态/设置持久化       | S4      |

### 认证与授权（`Authentication and authorization`）

| 主题                                 | 链接                                                                                                             | 涵盖内容点          | 工作流位置 |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------- | -------------- | ----- |
| Auth overview                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/overview-authn-authz>                            | 认证授权总览         | S4    |
| Enable single sign-on (nested)     | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/enable-nested-app-authentication-in-your-add-in> | 嵌套应用认证 SSO     | S4    |
| Office dialog API                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/auth-with-office-dialog-api>                     | 对话框做登录         | S4    |
| Identity providers                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/auth-external-add-ins>                           | 外部身份提供方        | S4    |
| Access Microsoft Graph             | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/authorize-to-microsoft-graph-without-sso>        | 调 Graph（无 SSO） | S4    |
| Save passwords in WebView2         | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/auth-save-passwords>                             | WebView2 存密码   | S4    |
| Nested app auth FAQ                | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/faq-nested-app-auth-outlook-legacy-tokens>       | 嵌套认证问答         | S4    |
| Enable SSO (on-behalf-of)          | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/sso-in-office-add-ins>                           | 传统 SSO         | S4    |
| Register with Microsoft identity   | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/register-sso-add-in-aad-v2>                      | 注册身份平台         | S4    |
| Get identity token                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/use-sso-to-get-office-signed-in-user-token>      | 取身份令牌          | S4    |
| Authorize to Microsoft Graph (SSO) | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/authorize-to-microsoft-graph>                    | SSO 授权 Graph   | S4    |
| Troubleshoot SSO                   | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/troubleshoot-sso-in-office-add-ins>              | SSO 排错         | S7    |

### 界面与体验（`UI and UX`）

| 主题                                   | 链接                                                                                                    | 涵盖内容点           | 工作流位置  |
| ------------------------------------ | ----------------------------------------------------------------------------------------------------- | --------------- | ------ |
| UI/UX overview                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/add-in-design>                           | 设计总览            | S4     |
| Fluent UI React                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/fluent-react-quickstart>            | Fluent UI React | S4（参考） |
| Fabric Core                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/fabric-core>                             | Fabric Core     | S4（参考） |
| Accessibility                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/accessibility-guidelines>                | 无障碍             | S4     |
| Data visualization                   | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/data-visualization-guidelines>           | 数据可视化           | S4     |
| Writing and style                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/voice-guidelines>                        | 文案风格            | S4     |
| Design language overview             | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/add-in-design-language>                  | 设计语言            | S4     |
| Color                                | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/add-in-color>                            | 各设计要素           | S4     |
| Icons                                | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/add-in-icons>                            | 各设计要素           | S4     |
| Layout                               | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/add-in-layout>                           | 各设计要素           | S4     |
| Motion                               | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/using-motion-office-addins>              | 各设计要素           | S4     |
| Typography                           | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/add-in-typography>                       | 各设计要素           | S4     |
| UX patterns overview                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/ux-design-pattern-templates>             | 常见场景 UX 模式      | S4     |
| Authentication patterns              | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/authentication-patterns>                 | 登录 UX 模式        | S4     |
| Branding patterns                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/branding-patterns>                       | 品牌 UX 模式        | S4     |
| First-run experience                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/first-run-experience-patterns>           | 首次运行引导          | S4     |
| Navigation patterns                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/navigation-patterns>                     | 导航模式            | S4     |
| Add-in commands (basic)              | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/add-in-commands>                         | 命令基本概念          | S3     |
| Create add-in commands (add-in only) | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/create-addin-commands>                  | 用 XML 清单建命令     | S3     |
| Create add-in commands (unified)     | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/create-addin-commands-unified-manifest> | 用统一清单建命令        | S3     |
| Built-in Office ribbon tab IDs       | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/built-in-ui-ids>                        | 内置选项卡 ID        | S3     |
| Custom contextual tabs               | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/contextual-tabs>                         | 上下文选项卡          | S3     |
| Change availability of commands      | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/disable-add-in-commands>                 | 命令可用性           | S3     |
| Show/hide controls on custom tab     | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/show-hide-controls-custom-tab>           | 显隐控件            | S3     |
| Integrate built-in buttons           | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/built-in-button-integration>             | 集成内置按钮          | S3     |
| Position custom tab                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/custom-tab-placement>                    | 自定义选项卡位置        | S3     |
| Content add-ins                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/content-add-ins>                         | 内容加载项           | S4     |
| Dialog boxes overview                | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/dialog-api-in-office-add-ins>           | 对话框 API         | S4     |
| Dialog best practices                | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/dialog-best-practices>                  | 对话框规则           | S4     |
| Parent to dialog                     | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/parent-to-dialog>                       | 父子页传数据          | S4     |
| Dialog errors/events                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/dialog-handle-errors-events>            | 对话框错误处理         | S4     |
| Dialog play video                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/dialog-video>                           | 对话框播视频          | S4     |
| Task panes overview                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/task-pane-add-ins>                       | 任务窗格设计          | S4     |
| Show/hide task pane                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/show-hide-add-in>                       | 显隐任务窗格          | S4     |
| Keyboard shortcuts                   | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/keyboard-shortcuts>                      | 快捷键             | S4     |
| KeyTips                              | <https://learn.microsoft.com/en-us/office/dev/add-ins/design/add-custom-key-tips>                     | 键提示             | S4     |
| Localization                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/localization>                           | 本地化             | S4     |

### 框架、编辑器与工具（`Frameworks, IDEs, and tools`）

| 主题                            | 链接                                                                                                          | 涵盖内容点            | 工作流位置               |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------- | ---------------- | ------------------- |
| Yeoman Generator              | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/yeoman-generator-overview>                    | 官方 Yeoman 脚手架    | S2（技能用 FastHTML 替代） |
| Microsoft 365 Agents Toolkit  | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/agents-toolkit-overview>                      | Agents Toolkit   | S2（技能用 FastHTML 替代） |
| Import to Agents Toolkit      | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/import-teams-toolkit>                         | 导入项目             | S2                  |
| Develop with VS Code          | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/develop-add-ins-vscode>                       | VS Code 开发       | S2（参考）              |
| Visual Studio overview        | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/develop-add-ins-visual-studio>                | Visual Studio 开发 | S2（参考）              |
| VS 快速开始（Excel）                | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/excel-quickstart-vs>                      | VS 快速开始          | S2（参考）              |
| Outlook 快速开始（Visual Studio）   | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/outlook-quickstart-vs>                    | VS 快速开始          | S2（参考）              |
| PPT 快速开始（Visual Studio）       | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/powerpoint-quickstart-vs>                 | VS 快速开始          | S2（参考）              |
| Word 快速开始（Visual Studio）      | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/word-quickstart-vs>                       | VS 快速开始          | S2（参考）              |
| PPT 教程（Visual Studio）         | <https://learn.microsoft.com/en-us/office/dev/add-ins/tutorials/powerpoint-tutorial-vs>                     | PPT 教程           | S2（参考）              |
| JS IntelliSense in VS         | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/get-javascript-intellisense-in-visual-studio> | VS 智能提示          | S2                  |
| Convert JS to TypeScript      | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/convert-javascript-to-typescript>             | JS→TS            | S2                  |
| Special requirements for iPad | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/develop-office-add-ins-for-the-ipad>          | iPad 特殊要求        | S2                  |

### 测试与调试（`Test and debug`）

| 主题                                | 链接                                                                                                                                      | 涵盖内容点           | 工作流位置            |
| --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- | --------------- | ---------------- |
| Test Office Add-ins               | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/test-debug-office-add-ins>                                                | 测试总览            | S6 侧载 / S7 测试与调试 |
| Debug Office Add-ins              | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/debug-add-ins-overview>                                                   | 调试总览            | S7               |
| Sideload (unified manifest)       | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/sideload-add-in-with-unified-manifest>                                    | 统一清单侧载          | S6               |
| Sideload from network share (Win) | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/create-a-network-shared-folder-catalog-for-task-pane-and-content-add-ins> | 网络共享目录侧载        | S6               |
| Attach debugger from task pane    | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/attach-debugger-from-task-pane>                                           | 从面板附加调试器        | S7               |
| Debug with Edge devtools          | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/debug-add-ins-using-devtools-edge-chromium>                               | Edge 开发者工具      | S7               |
| Debug with VS Code + WebView2     | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/debug-desktop-using-edge-chromium>                                        | VS Code 调试      | S7               |
| Debug in Visual Studio            | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/debug-office-add-ins-in-visual-studio>                                    | VS 调试           | S7               |
| Unsupported window objects        | <https://learn.microsoft.com/en-us/office/dev/add-ins/reference/window-objects-unsupported-in-add-ins>                                  | 不支持的 window 对象  | S7               |
| Sideload on the web               | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/sideload-office-add-ins-for-testing>                                      | Web 端侧载         | S6               |
| Debug on the web                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/debug-add-ins-in-office-online>                                           | Web 端调试         | S7               |
| Sideload on Mac                   | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/sideload-an-office-add-in-on-mac>                                         | Mac 侧载          | S6               |
| Sideload on iPad                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/sideload-an-office-add-in-on-ipad>                                        | iPad 侧载         | S6               |
| Debug on Mac/iPad                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/debug-office-add-ins-on-ipad-and-mac>                                     | Mac/iPad 调试     | S7               |
| Test/debug non-local server       | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/test-debug-non-local-server>                                              | 非本机服务器          | S5 / S7          |
| Clear the Office cache            | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/clear-cache>                                                              | 清缓存             | S7               |
| Uninstall add-in                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/uninstall-add-in>                                                         | 卸载              | S6               |
| Runtime logging                   | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/runtime-logging>                                                          | 运行时日志           | S7               |
| Debug function command            | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/debug-function-command>                                                   | 调试函数命令          | S7               |
| Debug initialize/onReady          | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/debug-initialize-onready>                                                 | 调试初始化           | S7               |
| App-specific API error handling   | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/application-specific-api-error-handling>                                  | 应用 API 报错       | S7               |
| Common API error codes            | <https://learn.microsoft.com/en-us/office/dev/add-ins/reference/javascript-api-for-office-error-codes>                                  | 通用错误码           | S7（参考）           |
| Troubleshoot user errors          | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/testing-and-troubleshooting>                                              | 用户侧排错           | S7               |
| Troubleshoot dev errors           | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/troubleshoot-development-errors>                                          | 开发侧排错           | S7               |
| Debug event-based add-ins         | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/debug-autolaunch>                                                         | 事件加载项调试         | S7               |
| Outlook 事件激活 SSO/CORS             | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/use-sso-in-event-based-activation>                                        | 事件激活里的 SSO/CORS | S7               |
| Troubleshoot event-based          | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/troubleshoot-event-based-and-spam-reporting-add-ins>                      | 事件加载项排错         | S7               |
| Avoid context.sync in loops       | <https://learn.microsoft.com/en-us/office/dev/add-ins/concepts/correlated-objects-pattern>                                              | 性能：避免循环 sync    | S4               |
| Resource limits & performance     | <https://learn.microsoft.com/en-us/office/dev/add-ins/concepts/resource-limits-and-performance-optimization>                            | 资源限制/性能         | S4               |
| Unit testing                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/unit-testing>                                                             | 单元测试            | S7               |
| Usability testing                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/usability-testing>                                                        | 可用性测试           | S7               |
| Validate manifest                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/testing/troubleshoot-manifest>                                                    | 校验清单            | S7               |

### 发布（`Publish`）

| 主题                                     | 链接                                                                                                                        | 涵盖内容点            | 工作流位置          |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | ---------------- | -------------- |
| Publish Office Add-ins                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/publish>                                                    | 发布总览             | S8（技能用 EXE 替代） |
| Publish from VS Code to Azure          | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/publish-add-in-vs-code>                                     | VS Code 发 Azure  | S8             |
| Deploy SSO add-in                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/deploy-office-add-in-sso-to-azure>                          | 部署 SSO           | S8             |
| Publish (Visual Studio)                | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/package-your-add-in-using-visual-studio>                    | VS 发布            | S8             |
| Stage on Azure (VS)                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/host-an-office-add-in-on-microsoft-azure>                   | Azure 托管         | S8             |
| Stage Outlook on Azure (VS)            | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/stage-outlook-add-in-azure>                                 | Outlook Azure 托管 | S8             |
| Publish to Microsoft Marketplace       | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/publish-office-add-ins-to-appsource>                        | 上架商店             | S8（技能范围外）      |
| Marketplace validation policies        | <https://learn.microsoft.com/en-us/legal/marketplace/certification-policies>                                              | 上架认证策略           | S8（参考）         |
| Publish add-in requiring admin consent | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/publish-nested-app-auth-add-in>                             | 需管理员同意的发布        | S8             |
| Marketplace options for event-based    | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/autolaunch-store-options>                                   | 事件激活上架选项         | S8             |
| Publish to SharePoint catalog          | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/publish-task-pane-and-content-add-ins-to-an-add-in-catalog> | SharePoint 目录发布  | S8             |
| Government clouds                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/government-cloud-guidance>                                  | 政府云部署            | S8             |
| Update and maintain                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/maintain-breaking-changes>                                  | 更新维护             | S8             |
| Trust custom protocol handlers         | <https://learn.microsoft.com/en-us/office/dev/add-ins/publish/manage-trust-options>                                       | 信任自定义协议          | S8             |

***

### Excel（参考）

| 主题                              | 链接                                                                                                                                         | 涵盖内容点          | 工作流位置  |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | -------------- | ------ |
| Excel add-ins documentation     | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/>                                                                              | Excel 文档入口     | 参考     |
| Excel overview                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-overview>                                                        | Excel 加载项总览    | S4     |
| Create Copilot skills (preview) | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-skills>                                                                  | Copilot 技能（预览） | S4     |
| 首个 Excel 加载项（React）             | <https://learn.microsoft.com/en-us/office/dev/add-ins/quickstarts/excel-quickstart-react>                                                  | 首个 Excel 加载项   | S2（参考） |
| Excel add-in tutorial           | <https://learn.microsoft.com/en-us/office/dev/add-ins/tutorials/excel-tutorial>                                                            | Excel 教程       | S2（参考） |
| Excel JavaScript API overview   | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-core-concepts>                                                   | Excel API 核心概念 | S4     |
| Excel API reference             | <https://learn.microsoft.com/en-us/office/dev/add-ins/reference/excel-api-reference>                                                       | Excel API 参考   | S4（参考） |
| Blank/null values               | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-blank-null-values>                                               | 空值处理           | S4     |
| Built-in functions              | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-worksheet-functions>                                             | 调用内置函数         | S4     |
| Cells                           | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-cells>                                                           | 各对象操作          | S4     |
| Charts                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-charts>                                                          | 各对象操作          | S4     |
| Comments                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-comments>                                                        | 各对象操作          | S4     |
| Notes                           | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-notes>                                                           | 各对象操作          | S4     |
| Data types                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-data-types-overview>                                                     | 单元格数据类型        | S4     |
| 数据验证                            | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-data-validation>                                                 | 各类 API         | S4     |
| 事件                              | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-events>                                                          | 各类 API         | S4     |
| 数据透视表                           | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-pivottables>                                                     | 各类 API         | S4     |
| 表格                              | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-tables>                                                          | 各类 API         | S4     |
| 工作簿                             | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-workbooks>                                                       | 各类 API         | S4     |
| 工作表                             | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-worksheets>                                                      | 各类 API         | S4     |
| 区域（字符串匹配）                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-string-match>                                             | 区域读写/格式        | S4     |
| 区域（获取）                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-get>                                                      | 区域读写/格式        | S4     |
| 区域（插入）                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-insert>                                                   | 区域读写/格式        | S4     |
| 区域（清除/删除）                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-clear-delete>                                             | 区域读写/格式        | S4     |
| 区域（设/取）                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-set-get>                                                  | 区域读写/格式        | S4     |
| 区域（设/取值）                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-set-get-values>                                           | 区域读写/格式        | S4     |
| 区域（设格式）                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-set-format>                                               | 区域读写/格式        | S4     |
| 区域（复选框）                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-checkboxes>                                               | 区域读写/格式        | S4     |
| 条件格式                            | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-conditional-formatting>                                          | 区域读写/格式        | S4     |
| 区域（无界）                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-unbounded>                                                | 区域读写/格式        | S4     |
| 区域（大区域）                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-large>                                                    | 区域读写/格式        | S4     |
| 区域（日期）                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-dates>                                                    | 区域读写/格式        | S4     |
| 区域（特殊单元格）                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-special-cells>                                            | 区域读写/格式        | S4     |
| 区域（剪切/复制/粘贴）                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-cut-copy-paste>                                           | 区域读写/格式        | S4     |
| 区域（去重）                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-remove-duplicates>                                        | 区域读写/格式        | S4     |
| 区域（分组）                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-group>                                                    | 区域读写/格式        | S4     |
| 区域（动态数组）                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-dynamic-arrays>                                           | 区域读写/格式        | S4     |
| 区域（引用/从属）                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-ranges-precedents-dependents>                                    | 区域读写/格式        | S4     |
| 多区域                             | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-multiple-ranges>                                                 | 区域读写/格式        | S4     |
| 单元格编辑延迟                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-delay-in-cell-edit>                                              | 区域读写/格式        | S4     |
| Shapes                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-shapes>                                                          | 形状/撤销/协作/性能    | S4     |
| Undo                            | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-undo-capabilities>                                               | 形状/撤销/协作/性能    | S4     |
| Coauthoring                     | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/co-authoring-in-excel-add-ins>                                                 | 形状/撤销/协作/性能    | S4     |
| Performance                     | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/performance>                                                                   | 形状/撤销/协作/性能    | S4     |
| 自定义函数总览                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-overview>                                                     | 自定义函数          | S4     |
| 自定义函数入门                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-get-started>                                                  | 自定义函数          | S4     |
| 自定义函数命名                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-naming>                                                       | 自定义函数          | S4     |
| 自定义函数参数选项                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-parameter-options>                                            | 自定义函数          | S4     |
| 自定义函数错误                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-errors>                                                       | 自定义函数          | S4     |
| 自定义函数 JSON 自动生成                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-json-autogeneration>                                          | 自定义函数          | S4     |
| 自定义函数 JSON 清单                   | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-json>                                                         | 自定义函数          | S4     |
| 自定义函数可见性                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-visibility>                                                   | 自定义函数          | S4     |
| 自定义函数自定义枚举                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-custom-enums>                                                 | 自定义函数          | S4     |
| 从自定义函数调 Excel API               | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/call-excel-apis-from-custom-function>                                          | 自定义函数          | S4     |
| 自定义函数数据类型概念                     | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-data-types-concepts>                                          | 自定义函数          | S4     |
| 自定义函数公式值预览                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-formula-value-preview>                                        | 自定义函数          | S4     |
| 自定义函数同步                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-synchronous>                                                  | 自定义函数          | S4     |
| 自定义函数 Lambdas                   | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-lambdas>                                                      | 自定义函数          | S4     |
| 自定义函数批处理                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-batching>                                                     | 自定义函数          | S4     |
| 兼容 XLL UDF                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/make-custom-functions-compatible-with-xll-udf>                                 | 自定义函数          | S4     |
| 自定义函数动态数组                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-dynamic-arrays>                                               | 自定义函数          | S4     |
| 自定义函数易失                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-volatile>                                                     | 自定义函数          | S4     |
| 自定义函数网络请求                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-web-reqs>                                                     | 自定义函数          | S4     |
| 自定义函数认证                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-authentication>                                               | 自定义函数          | S4     |
| 自定义函数运行时                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-runtime>                                                      | 自定义函数          | S4     |
| 自定义函数调试                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-debugging>                                                    | 自定义函数          | S4     |
| 自定义函数排错                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/custom-functions-troubleshooting>                                              | 自定义函数          | S4     |
| 自定义函数教程                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/tutorials/excel-tutorial-create-custom-functions>                                    | 自定义函数          | S4     |
| 与任务窗格共享数据/事件                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/tutorials/share-data-and-events-between-custom-functions-and-the-task-pane-tutorial> | 自定义函数          | S4     |
| Troubleshoot Excel              | <https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-troubleshooting>                                                 | Excel 排错       | S7     |

### OneNote / Visio / Project（参考）

| 主题                    | 链接                                                                                                  | 涵盖内容点          | 工作流位置  |
| --------------------- | --------------------------------------------------------------------------------------------------- | -------------- | ------ |
| OneNote documentation | <https://learn.microsoft.com/en-us/office/dev/add-ins/onenote/>                                     | OneNote 入口     | 参考     |
| OneNote overview      | <https://learn.microsoft.com/en-us/office/dev/add-ins/onenote/onenote-add-ins-programming-overview> | OneNote 总览     | S4     |
| OneNote page content  | <https://learn.microsoft.com/en-us/office/dev/add-ins/onenote/onenote-add-ins-page-content>         | 页面内容操作         | S4     |
| OneNote API reference | <https://learn.microsoft.com/en-us/office/dev/add-ins/reference/onenote-api-reference>              | OneNote API 参考 | S4（参考） |
| Visio overview        | <https://learn.microsoft.com/en-us/office/dev/add-ins/visio/visio-overview>                         | Visio 总览       | S4     |
| Visio API reference   | <https://learn.microsoft.com/en-us/office/dev/add-ins/reference/visio-api-reference>                | Visio API 参考   | S4（参考） |
| Project documentation | <https://learn.microsoft.com/en-us/office/dev/add-ins/project/>                                     | Project 入口     | 参考     |
| Project overview      | <https://learn.microsoft.com/en-us/office/dev/add-ins/project/project-add-ins>                      | Project 总览     | S4     |

### Outlook（参考，最庞大）

| 主题                            | 链接                                                                                                                          | 涵盖内容点              | 工作流位置  |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------- | ------------------ | ------ |
| Outlook documentation         | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/>                                                             | Outlook 入口         | 参考     |
| Outlook overview              | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/outlook-add-ins-overview>                                     | Outlook 总览         | S4     |
| Outlook 教程                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/tutorials/outlook-tutorial>                                           | 首个 Outlook 加载项     | S2（参考） |
| 新 Outlook（Windows）            | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/one-outlook>                                                  | 新 Outlook 适配       | S4     |
| Outlook JS API 总览             | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/apis>                                                         | Outlook API 总览     | S4     |
| Outlook 要求集版本                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/javascript/api/requirement-sets/outlook/outlook-api-requirement-sets> | 要求集版本              | S3     |
| Outlook API 参考（最新）            | <https://learn.microsoft.com/en-us/office/dev/add-ins/reference/outlook-api-reference-latest>                               | Outlook API 参考     | S4（参考） |
| Add-in permissions            | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/understanding-outlook-add-in-permissions>                     | 权限模型               | S3     |
| Outlook 移动端适配                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/outlook-mobile-addins>                                        | 移动端适配              | S4     |
| Outlook 发送时智能提醒（Smart Alerts） | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/onmessagesend-onappointmentsend-events>                       | 发送时智能提醒            | S4     |
| 加密/解密                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/encryption-decryption>                                        | Outlook 各对象/事件 API | S4     |
| 垃圾邮件报告                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/spam-reporting>                                               | Outlook 各对象/事件 API | S4     |
| 无上下文加载项                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/contextless>                                                  | Outlook 各对象/事件 API | S4     |
| 拖拽项目                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/drag-drop-items>                                              | Outlook 各对象/事件 API | S4     |
| 多项选择                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/item-multi-select>                                            | Outlook 各对象/事件 API | S4     |
| 可固定任务窗格                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/pinnable-taskpane>                                            | Outlook 各对象/事件 API | S4     |
| 发送时追加内容                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/append-on-send>                                               | Outlook 各对象/事件 API | S4     |
| 委托访问                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/delegate-access>                                              | Outlook 各对象/事件 API | S4     |
| 在线会议                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/online-meeting>                                               | Outlook 各对象/事件 API | S4     |
| 敏感度标签                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/sensitivity-label>                                            | Outlook 各对象/事件 API | S4     |
| 通知                            | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/notifications>                                                | Outlook 各对象/事件 API | S4     |
| 正文插入数据                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/insert-data-in-the-body>                                      | Outlook 各对象/事件 API | S4     |
| 撰写窗体增删附件                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/add-and-remove-attachments-to-an-item-in-a-compose-form>      | Outlook 各对象/事件 API | S4     |
| 获取附件                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/get-attachments-of-an-outlook-item>                           | Outlook 各对象/事件 API | S4     |
| 收件人                           | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/get-set-or-add-recipients>                                    | Outlook 各对象/事件 API | S4     |
| 主题                            | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/get-or-set-the-subject>                                       | Outlook 各对象/事件 API | S4     |
| 延迟发送                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/delay-delivery>                                               | Outlook 各对象/事件 API | S4     |
| 加载项元数据                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/metadata-for-an-outlook-add-in>                               | Outlook 各对象/事件 API | S4     |
| 邮件头                           | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/internet-headers>                                             | Outlook 各对象/事件 API | S4     |
| 类别                            | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/categories>                                                   | Outlook 各对象/事件 API | S4     |
| 约会地点                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/get-or-set-the-location-of-an-appointment>                    | Outlook 各对象/事件 API | S4     |
| 重复周期                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/get-and-set-recurrence>                                       | Outlook 各对象/事件 API | S4     |
| 约会时间                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/get-or-set-the-time-of-an-appointment>                        | Outlook 各对象/事件 API | S4     |
| 上下文加载项                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/contextual-outlook-add-ins>                                   | Outlook 各对象/事件 API | S4     |
| 扩展模块                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/extension-module-outlook-add-ins>                             | Outlook 各对象/事件 API | S4     |
| 发送时加载项                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/outlook-on-send-addins>                                       | Outlook 各对象/事件 API | S4     |
| 添加移动支持                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/add-mobile-support>                                           | Outlook 各对象/事件 API | S4     |
| 设计                            | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/outlook-addin-design>                                         | Outlook 各对象/事件 API | S4     |
| 移动 API                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/outlook-mobile-apis>                                          | Outlook 各对象/事件 API | S4     |
| 移动端测试                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/test-mobile-add-ins>                                          | Outlook 各对象/事件 API | S4     |
| 移动端记录约会                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/mobile-log-appointments>                                      | Outlook 各对象/事件 API | S4     |
| 移动端事件激活                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/mobile-event-based>                                           | Outlook 各对象/事件 API | S4     |
| 新撰写事件演练                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/on-new-compose-events-walkthrough>                            | Outlook 各对象/事件 API | S4     |
| 发送时智能提醒（演练）                   | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/smart-alerts-onmessagesend-walkthrough>                       | Outlook 各对象/事件 API | S4     |
| 发件人变更事件                       | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/onmessagefromchanged-onappointmentfromchanged-events>         | Outlook 各对象/事件 API | S4     |
| 激活与 API 限制                    | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/limits-for-activation-and-javascript-api-for-outlook-add-ins> | Outlook 各对象/事件 API | S4     |
| Mac 支持对比                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/compare-outlook-add-in-support-in-outlook-for-mac>            | Outlook 各对象/事件 API | S4     |
| 日期处理技巧                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/tips-for-handling-date-values-in-outlook-add-ins>             | Outlook 各对象/事件 API | S4     |
| 无界面调试                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/debug-ui-less>                                                | Outlook 各对象/事件 API | S4     |
| 认证                            | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/authentication>                                               | Outlook 各对象/事件 API | S4     |
| 身份令牌认证                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/authenticate-a-user-with-an-identity-token>                   | Outlook 各对象/事件 API | S4     |
| 验证身份令牌                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/validate-an-identity-token>                                   | Outlook 各对象/事件 API | S4     |
| 身份令牌内部                        | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/inside-the-identity-token>                                    | Outlook 各对象/事件 API | S4     |
| 测试与技巧                         | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/testing-and-tips>                                             | Outlook 各对象/事件 API | S4     |
| Outlook 侧载测试                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/sideload-outlook-add-ins-for-testing>                         | Outlook 各对象/事件 API | S4     |
| 激活排错                          | <https://learn.microsoft.com/en-us/office/dev/add-ins/outlook/troubleshoot-outlook-add-in-activation>                       | Outlook 各对象/事件 API | S4     |

### PowerPoint / Word（参考）

| 主题                       | 链接                                                                                                                                      | 涵盖内容点       | 工作流位置  |
| ------------------------ | --------------------------------------------------------------------------------------------------------------------------------------- | ----------- | ------ |
| PowerPoint documentation | <https://learn.microsoft.com/en-us/office/dev/add-ins/powerpoint/>                                                                      | PPT 入口      | 参考     |
| PowerPoint overview      | <https://learn.microsoft.com/en-us/office/dev/add-ins/powerpoint/powerpoint-add-ins>                                                    | PPT 总览      | S4     |
| PPT 教程（Yo Office）        | <https://learn.microsoft.com/en-us/office/dev/add-ins/tutorials/powerpoint-tutorial-yo>                                                 | 首个 PPT 加载项  | S2（参考） |
| PPT 核心概念                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/powerpoint/core-concepts>                                                         | PPT API     | S4（参考） |
| PPT API 参考               | <https://learn.microsoft.com/en-us/office/dev/add-ins/reference/powerpoint-api-reference>                                               | PPT API     | S4（参考） |
| PPT 添加幻灯片                | <https://learn.microsoft.com/en-us/office/dev/add-ins/powerpoint/add-slides>                                                            | PPT API     | S4（参考） |
| PPT 插入幻灯片到演示文稿           | <https://learn.microsoft.com/en-us/office/dev/add-ins/powerpoint/insert-slides-into-presentation>                                       | PPT API     | S4（参考） |
| PPT/Word 获取整个文档          | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/get-the-whole-document-from-an-add-in-for-powerpoint-or-word>             | PPT API     | S4（参考） |
| PPT 标记演示文稿/幻灯片/形状        | <https://learn.microsoft.com/en-us/office/dev/add-ins/powerpoint/tagging-presentations-slides-shapes>                                   | PPT API     | S4（参考） |
| PPT 使用文档主题               | <https://learn.microsoft.com/en-us/office/dev/add-ins/powerpoint/use-document-themes-in-your-powerpoint-add-ins>                        | PPT API     | S4（参考） |
| PPT 形状                   | <https://learn.microsoft.com/en-us/office/dev/add-ins/powerpoint/shapes>                                                                | PPT API     | S4（参考） |
| PPT 绑定演示文稿中的形状           | <https://learn.microsoft.com/en-us/office/dev/add-ins/powerpoint/bind-shapes-in-presentation>                                           | PPT API     | S4（参考） |
| PPT 处理表格                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/powerpoint/work-with-tables>                                                      | PPT API     | S4（参考） |
| Word documentation       | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/>                                                                            | Word 入口     | 参考     |
| Word 编程总览                | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/word-add-ins-programming-overview>                                           | Word 总览     | S4     |
| Word 教程                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/tutorials/word-tutorial>                                                          | 首个 Word 加载项 | S2（参考） |
| Word 核心概念                | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/word-add-ins-core-concepts>                                                  | Word API    | S4（参考） |
| Word API 参考              | <https://learn.microsoft.com/en-us/office/dev/add-ins/reference/word-api-reference>                                                     | Word API    | S4（参考） |
| Word 读写活动选区数据            | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/read-and-write-data-to-the-active-selection-in-a-document-or-spreadsheet> | Word API    | S4（参考） |
| Word 批注                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/annotations>                                                                 | Word API    | S4（参考） |
| Word 域指南                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/fields-guidance>                                                             | Word API    | S4（参考） |
| Word 搜索选项指南              | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/search-option-guidance>                                                      | Word API    | S4（参考） |
| Word 事件                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/word-add-ins-events>                                                         | Word API    | S4（参考） |
| Word 用 OpenXML 改进加载项     | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/create-better-add-ins-for-word-with-office-open-xml>                         | Word API    | S4（参考） |
| Word 词典任务窗格加载项           | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/dictionary-task-pane-add-ins>                                                | Word API    | S4（参考） |
| Word 导入模板                | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/import-template>                                                             | Word API    | S4（参考） |
| Word 引文管理                | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/citation-management>                                                         | Word API    | S4（参考） |
| Word 文档打开时添加页眉           | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/add-headers-on-document-open>                                                | Word API    | S4（参考） |
| Word 排错                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/word/word-add-ins-troubleshooting>                                                | Word API    | S4（参考） |

### 迁移与资源（`Transition / Resources`）

| 主题                            | 链接                                                                                                                          | 涵盖内容点       | 工作流位置 |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------- | ----------- | ----- |
| VSTO/COM 迁移指南                 | <https://learn.microsoft.com/en-us/office/dev/add-ins/overview/learning-path-transition>                                    | 从 VSTO 迁移   | 参考    |
| npm warnings advice           | <https://learn.microsoft.com/en-us/office/dev/add-ins/overview/npm-warnings-advice>                                         | npm 警告说明    | 参考    |
| Share code VSTO→Add-in        | <https://learn.microsoft.com/en-us/office/dev/add-ins/tutorials/migrate-vsto-to-office-add-in-shared-code-library-tutorial> | 代码复用        | 参考    |
| Compatible with COM/VSTO      | <https://learn.microsoft.com/en-us/office/dev/add-ins/develop/make-office-add-in-compatible-with-existing-com-add-in>       | 兼容旧插件       | 参考    |
| GitHub Copilot prompt library | <https://learn.microsoft.com/en-us/office/dev/add-ins/resources/resources-github-copilot-prompt-library>                    | Copilot 提示库 | 参考    |
| Glossary                      | <https://learn.microsoft.com/en-us/office/dev/add-ins/resources/resources-glossary>                                         | 术语表         | 参考    |
| External resources            | <https://learn.microsoft.com/en-us/office/dev/add-ins/resources/resources-links-help>                                       | 外部资源        | 参考    |
| Known issues                  | <https://learn.microsoft.com/en-us/office/dev/add-ins/resources/resources-office-add-in-known-issues>                       | 已知问题        | 参考    |
| Community call                | <https://learn.microsoft.com/en-us/office/dev/add-ins/overview/office-add-ins-community-call>                               | 社区电话会       | 参考    |
