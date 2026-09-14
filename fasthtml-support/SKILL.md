---
name: fasthtml-support
description: >
  FastHTML 后端支撑与参考库：OfficeWebAddIns-Python 技能的 S2 FastHTML 开发支撑
  （官方 LLMs 上下文、FastAPI 差异、无头 HTML 质检脚本、测试文化）。
  当写 FastHTML 代码、做 Office 加载项 Python 后端时使用。
  触发："fasthtml"、"HTMX 界面"、"本地 HTTP 服务"。
version: "3.0.0"
author: agent
agent_created: true
platform: multi

metadata:
  openclaw:
    requires:
      bins:
        - python
    emoji: "🖥️"
---


# fasthtml-support

***

## 定位（本包在 OfficeWebAddIns-Python 中的角色）

本包是 **FastHTML 后端开发支撑库**，服务于 `OfficeWebAddIns-Python` 技能的 S2 后端：
`OfficeWebAddIns-Python` 的 S2 后端默认用 FastHTML（`assets/app_template.py`），写 FastHTML 代码时
优先取用本包资源——`references/fasthtml-refs/fasthtml-llms-ctx.txt`（官方 LLMs 上下文，写代码前必读）、
`references/12-fasthtml-fastapi.md`（FastHTML 与 FastAPI 差异）、`references/fasthtml-refs/genui-hypermedia-reference.md`
（GenUI 超媒体）、`scripts/`（无头 HTML 质检脚本）、`references/09-Check&Test&Debug/`（测试与质量门禁）。

> **边界**：本包只做 FastHTML **后端与界面层**支撑，不涉及桌面应用壳、不涉及打包桌面 EXE。
> Office 加载项的任务窗格前端运行在宿主 WebView2 内（见根 SKILL.md 架构铁律 1），加载项侧载/缓存清理见根 SKILL.md S6/S7。

***

## HARD-GATE：必须先读 fasthtml-llms-ctx.txt（不可跳过）

**写任何 FastHTML 代码前，必须先读** **`references/fasthtml-refs/fasthtml-llms-ctx.txt`。**

该文件是 FastHTML 官方 LLMs 上下文文件（约 10,100 行），覆盖所有 API 签名、路由模式、FastTags、HTMX 集成等。**写任何代码前必须阅读**，阅读后聚焦本任务相关的关键结论、API 签名/组件、以及与 FastAPI 的语法差异；否则 API 使用错误、组件属性遗漏、路径映射失败。

**必须按工作流制定任务计划，不得跳过任何步骤，不得漏步骤未执行。** 尤其重视 ⑦ 质量门禁的三个阶段（持续验证→全面验证→预发布门禁），每个阶段中的所有检查项均须执行通过，不可省略。

***

## 排障

> **排障指南（问题沉淀首选）**：`./docs/troubleshooting.md` —— 执行过程中发现的问题（现象、本质）及解决办法，**优先沉淀到此文件**，除非是特别重要的主干内容。SKILL.md 只保留铁律/规则本身，踩坑叙事与排障步骤迁入 troubleshooting.md。

***

## 架构约束（选型前必读）

FastHTML 是**服务端渲染**框架：HTML 由 uvicorn 按请求实时生成，**磁盘上无静态 HTML 入口文件**。

1. **禁用依赖静态 HTML 入口的工具**（注入式质检、`/live` 热重载、SSR 预渲染等）。
2. **界面验证用无头 HTML 审计**：`scripts/ui_audit.py`（设计质量审计，13 条禁令）与 `scripts/ui_headless_verify.py`（功能结构审计，HTTP + HTML 解析），均**非**解析静态 HTML，而是请求真实渲染的路由。两者互补：`ui_headless_verify.py` 关注功能结构，`ui_audit.py` 关注设计质量。

***

## 完整工作流与分步执行详解（= 后续 AI 的唯一执行清单）

> 本流程即后续 AI 的唯一执行清单，按 ①→⑨ 顺序执行，**不可跳过、不可乱序**。以下已将「完整工作流」与「分步执行详解」合并为单一连续章节：**每个步骤内联必读参考、复用要点、产出物与验收标准**，须读完并执行完本步骤全部内容后再进入下一步，**不得跳过任一字段**。各步骤涉及的铁律与门禁细节见下方「必须遵守的铁律」各小节及对应 references。

### 分支：新建项目 / 已有项目

用户要求写 FastHTML 后端时，先判断是新建项目还是已有项目：

* **新建项目** → 按下方 ①→⑨ 完整流程执行。
* **已有项目** → 跳过 ①-④，执行结构合规检查：
  1. 检查 src/ 下存在 app.py 或 <pkg>/app.py
  2. 检查 requirements.txt（或 pyproject.toml）是否存在且依赖完整
  3. 检查后端是否可启动（`uvicorn app:app` 或 `python -m src.app`）
  4. 检查界面渲染与交互（图标/重叠/对比度/空白页等）
  合规检查通过后 → 进入 ⑤ 界面设计（如有新 UI）或直接 ⑥ 编码。

### ① 需求澄清

* **任务**：问清楚做什么、输入输出、给谁用；产出需求优先级表。
* **必读**：`references/01-need-discovery.md`（首轮话术、必问问题、可测试验收标准捕获）。
* **要点**：同时捕获**可测试验收标准**（输入/输出/边界/异常路径），作为 ⑥ 测试与 ⑨ 验收的依据。
* **产出物**：需求优先级表（MoSCoW 分级）。
* **验收标准**：Must/Should/Could/Won't 已分级，MVP 清单已确认。

### ② 架构设计

* **任务**：定 MVP 边界、选架构模式、画业务流图。
* **必读**：`references/architecture/INDEX.md`（18 章导航总入口）。按项目复杂度选读章节：
  * 简单项目：`references/architecture/01-system-context.md`（系统上下文与边界）、`references/architecture/10-checklist.md`（设计检查清单）、`references/architecture/17-mvp-boundary.md`（MVP 边界表）
  * 中等复杂度：另加 `references/architecture/03-module-decomposition.md`（模块分解）、`references/architecture/05-interface-design.md`（接口设计）、`references/architecture/07-scenario-driven.md`（场景驱动的架构类型选择）
  * 复杂应用：01-18 全部章节（02 核心业务流 `references/architecture/02-business-flow.md` / 04 数据架构 `references/architecture/04-data-architecture.md` / 06 统一架构框架 `references/architecture/06-unified-framework.md` / 08 ADR `references/architecture/08-adr.md` / 09 常见架构错误 `references/architecture/09-common-mistakes.md` / 11 架构模式选型 `references/architecture/11-pattern-selection.md` / 12 状态机 `references/architecture/12-state-machine.md` / 13 存储选择 `references/architecture/13-storage-selection.md` / 14 技术债 `references/architecture/14-tech-debt.md` / 15 错误处理 `references/architecture/15-error-handling.md` / 16 非功能设计 `references/architecture/16-non-functional.md` / 18 图生成指南 `references/architecture/18-diagram-guide.md`）
* **产出物**：`docs/architecture.md`（MVP 边界表 + 模块分解 + 业务流图 + 接口设计）。
* **验收标准**：含 MVP 边界表 + 模块分解 + 业务流图 + 接口设计。

### ②-α 功能模块设计

* **任务**：功能-模块分配矩阵 → 模块接口契约 → 模块依赖图 → 数据流图。
* **必读**：`references/02-module-design.md`。
* **要点**：模块接口契约即**测试契约**，每个契约点对应一个 ⑥ 的测试用例。
* **产出物**：`docs/modules.md`（功能-模块矩阵 + 接口契约 + 依赖图 + 数据流图）。
* **验收标准**：含功能-模块分配矩阵 + 模块接口契约 + 模块依赖图 + 数据流图。

### ③ 环境准备

* **任务**：安装 uv、配置镜像、安装 Python。
* **必读**：`references/04-agent-execution-and-env.md`（依赖管理 / 编码铁律 / 命令超时）。
* **执行**：先跑 `scripts/ensure_uv_env.sh`（或 `.ps1`），任何新建项目第一步，禁止跳过。
* **产出物**：uv + Python + 镜像已配置。
* **验收标准**：`uv --version` 正常输出。

### ④ 项目初始化

* **任务**：FastHTML 后端骨架 → `uv add` 补业务依赖 → `uv sync`。
* **执行**：复制 `assets/app_template.py`（根技能资产）到 `src/app.py` 作为最小可运行后端，禁止从零手写入口结构。项目目录创建后立即 `python -m venv .venv`（依赖装进项目 venv，不污染用户全局环境）。
* **产出物**：可启动的 FastHTML 后端骨架（`src/app.py` + `pyproject.toml` + `.env.example` + `.gitignore`）。
* **验收标准**：`uv sync` 成功；`python -c "from src.app import app"` 导入成功。

### ⑤ 界面设计

* **任务**：用 FastHTML 写出纯界面原型，预览后迭代。
* **必读**：`references/03-ui-design.md`（原型驱动三步法、布局模板、CSS 框架选型、交互位置标注）；`references/fasthtml-refs/picocss-reference.md`（PicoCSS 参考）。
* **要点**：UI 行为变更须同步更新/新增测试；界面交付以**无头 HTML 审计**为机器手段：`scripts/ui_audit.py`（设计质量）+ `scripts/ui_headless_verify.py`（功能结构）。设计质量评审详见「代码与结构原则 > 架构分层」。
* **产出物**：`prototype_app.py`（可运行纯界面原型）。
* **验收标准**：可运行预览，含模拟数据，确认布局后进入编码。

### ⑥ 编码

* **任务**：在 `src/app.py` 写业务逻辑；最小可运行版本先行（先跑通空壳确认技术栈兼容，再加业务）。
* **必读（前置）**：`references/fasthtml-refs/fasthtml-llms-ctx.txt`（FastHTML 官方 LLMs 上下文，写任何代码前必读）；`references/10-ft-handlers-typing.md`（参数绑定规则）。
* **必读（按需）**：
  * `references/fasthtml-refs/fastlite-llms.txt`（数据库操作时）
  * `references/fasthtml-refs/genui-hypermedia-reference.md`（GenUI 超媒体）
  * `references/12-fasthtml-fastapi.md`（FastAPI 集成与语法差异）
* **测试驱动**：`references/09-Check&Test&Debug/Test/01-test-driven-development.md`（Red-Green-Refactor / 测试金字塔 / TestClient / 数据驱动 / Mock / 回归纪律）。**⑥-β**：每新增业务模块先写失败测试（Red-Green-Refactor）；修 bug 走 Prove-It（先写复现测试）；禁止「先实现后补测」。
* **产出物**：`src/app.py` + 各模块文件 + `tests/` 对应测试。
* **验收标准**：语法检查 + 导入测试 + 对应单元/集成测试存在且通过（Red-Green-Refactor，禁止先实现后补测）。

### ⑦ 质量门禁（交付前必过，三阶段按序执行）

* **总入口**：`references/09-Check&Test&Debug/INDEX.md`（Check/Test/Debug 三层心智图）。
* **Check 层（静态关卡，不运行完整应用）**，入口 `references/09-Check&Test&Debug/Check/INDEX.md`：
  * `references/09-Check&Test&Debug/Check/01-static-code-checks.md`（语法/导入/Ruff/运行验证/UI 反模式检查）
  * `references/09-Check&Test&Debug/Check/02-ui-audit.md`（`ui_audit.py` 13 条禁令 / 产品 UI 检查 / AI Slop / a11y）
  * `references/09-Check&Test&Debug/Check/03-route-hygiene.md`（路由显式化 `check_routes.py` / 前端→后端链路 `check_routes_linkage.py`）
* **Test 层（动态验证，运行真实代码路径）**，入口 `references/09-Check&Test&Debug/Test/INDEX.md`：
  * `references/09-Check&Test&Debug/Test/01-test-driven-development.md`（TDD 核心）
  * `references/09-Check&Test&Debug/Test/02-e2e.md`（业务路径 E2E：对真实服务发 HTTP 走完整业务流）
  * `references/09-Check&Test&Debug/Test/03-smoke-and-delivery.md`（冒烟门禁 / 交付前清单）
  * `references/09-Check&Test&Debug/Test/04-ui-tools.md`（`ui_audit` / `ui_headless_verify` 分工）
* **Debug 层（失败处理闭环，任何 Check/Test 失败后进入）**，入口 `references/09-Check&Test&Debug/Debug/INDEX.md`：`references/09-Check&Test&Debug/Debug/01-debug-discipline.md`（调试总纲 / Prove-It / Flaky / 干净复测）。

* **阶段一（持续验证，每次改代码后立即执行）**：
  * `py_compile` 语法检查 + `python -c "from src.app import app"` 导入测试（细则见 Check/01）
  * `uv run pytest` 单元/集成测试全绿（逻辑门禁，非零即阻断）
* **阶段二（全面验证，功能开发完成后执行）**：
  * 启动后端（`uvicorn src.app:app`），自测正常+异常路径
  * UI 反模式检查（`scripts/ui_audit.py`，纯 headless，禁止跳过；自动抓取 `<link rel=stylesheet>` 外部 CSS 纳入审计，CSS 外部化项目不再误报；可用 `--ignore-ban "禁令名/序号/子串"` 豁免已知误报；反模式规则详见 Check/02）
  * 无头 UI 结构验证（`scripts/ui_headless_verify.py http://127.0.0.1:PORT`：HTTP + HTML 解析验证 UI 完整性）
  * 质检脚本详细用法见 `references/09-Check&Test&Debug/Test/04-ui-tools.md`
  * 测试夹具 schema 对齐：新增测试须用 `scripts/fixture_schema_helper.py` 校验 insert 键全部存在于真实 db 列（见 `docs/troubleshooting.md` 第五章）
* **阶段三（预发布门禁，交付前执行一次）**：
  * 前端→后端路由链路校验（`scripts/check_routes_linkage.py`：捕获前端引用但后端未注册的路由，防运行时 404。exit 1 = 阻断；规则详见 Check/03）
  * 冒烟测试（HTTP 200 + 后台业务健康端点可达；详见 `references/09-Check&Test&Debug/Test/03-smoke-and-delivery.md`）
* **警告（核心节流点）**：禁止「绕过启动验证、未充分验证就直接交付」。验证不是事后手段，而是交付前置条件。
* **放行判据**：pytest 全绿 + HTML 审计通过 + 路由链路校验通过 + 主流程走通 + 启动无报错。
* **产出物**：pytest 报告 + 审计报告 + 路由链路报告。
* **验收标准**：三个阶段全通过（持续验证 pytest 全绿 → 全面验证 HTML 审计通过 + 主流程走通 → 预发布门禁路由链路校验 + 冒烟通过）。

### ⑧ 加载项集成（非打包 EXE）

* **任务**：把 FastHTML 后端接入 Office 加载项 —— 后端即任务窗格/命令页的 HTTPS 数据与渲染服务。
* **要点**：本包**不打包桌面 EXE**。Office 加载项的清单编写（S3）、侧载（S7）、HTTPS 证书/回环豁免（S5/S6）见根 SKILL.md S3/S5/S6/S7；任务窗格页面由后端 HTTPS 服务送出，Office.js 与宿主 API 只运行在 WebView2 前端（架构铁律 1）。
* **验收标准**：任务窗格在宿主内可打开、前端可调用后端 API、文档读写经由 Office.js 完成。

### ⑨ 交付

* **任务**：填写交付清单 → 说明产物位置、用法 → 交付确认。
* **必读**：`docs/delivery-checklist.md`（交付清单）；`docs/glossary.md`（术语）。
* **要点**：交付清单须含测试证据（pytest 全绿 + HTML 审计通过），供用户验收参考。
* **产出物**：已填写的交付清单。
* **验收标准**：后端可独立启动、接口可调用、界面渲染正常；交付清单含全部测试证据。
***

## 必须遵守的铁律（最高优先级）

### 环境与初始化

* **环境先行**：任何新建项目前，**必须率先运行** `./scripts/ensure_uv_env.sh`（优先）或 `./scripts/ensure_uv_env.ps1`。**禁止跳过**。> `.sh` 版本是对 `.ps1` 的包装（通过 `dash -c powershell.exe` 间接调用），AI 默认执行 `.sh` 版本。无 `dash` 环境时可用 tclsh 替代

* **必须创建项目 venv**：项目目录创建后，立即 `python -m venv .venv`，依赖装进项目 venv，不污染用户全局环境。

* **依赖管理分级**：
  * **运行时业务依赖**用 `uv add <包名>` 写入 `pyproject.toml`（如 python-fasthtml、uvicorn、业务库）。
  * **禁止在业务 venv 裸用** **`pip install`** 安装未声明的运行时依赖。

### 编码

* **接口层入口必须** **`reload=False`**：`uvicorn.run(app, reload=False)`，禁止 `serve()` 直接运行

* **URL 一律用 127.0.0.1**：`http://127.0.0.1:{PORT}`，禁止使用 `localhost`（某些环境 localhost 解析被拦截，导致页面加载失败或白屏）

* **uvicorn 线程必须 daemon**：`threading.Thread(target=run_server, daemon=True)`，否则主进程退出后服务线程不退出

* **FastHTML 组件参数顺序**：位置参数（子元素）必须在关键字参数（HTML 属性）之前。`Div(H1("标题"), cls="box")` ✅；`Div(cls="box", H1("标题"))` ❌

* **APIRouter 必须显式声明路径**：每个路由用 `@ar("/projects/{pid}")` 显式声明路径，禁止依赖自动路由生成（函数名下划线转连字符，与手写 href 不匹配，导致全站 404）

### 质量

* **语法检查门禁（交付前必跑）**：写入任何 `.py` 文件后，立即做 `py_compile.compile()` 语法验证，防语法错误逃逸；连同模块导入测试 `python -c "from src.app import app"` 一起执行，**禁止跳过**。详见 `references/04-agent-execution-and-env.md` § 编码铁律。

* **编码门禁（文件编码）**：`.py` 源码一律 UTF-8 无 BOM，禁止 PowerShell `Set-Content` 写源码（详见 `references/04-agent-execution-and-env.md` 编码铁律）。禁止混合 CRLF/LF 行尾。

* **冒烟测试门禁（不可跳过）**：启动后端后必须等待 HTTP 200。**若应用有后台业务子进程（网关等），还须验证其业务健康端点**，任一不可达即阻断交付——防"HTTP 正常但后台崩溃"的假绿。严禁让用户代为测试

* **界面交付门禁（无头 HTML 审计，必须）**：**必须用机器手段验证界面**：`scripts/ui_audit.py`（设计质量：图标/重叠/对比度/空白页等反模式）+ `scripts/ui_headless_verify.py`（功能结构：HTTP + HTML 解析）。HTML 结构验证通过 ≠ 界面没问题，二者互补。审计 exit 1 即禁止发布。

* 注：纯主观审美不在机器范围，按需人工判断，但**不将人工截图作为唯一验收手段**。

* **测试驱动门禁（逻辑层，必须）**：新业务模块必须 test-first（Red-Green-Refactor），**禁止「先实现后补测」**；bug 修复必须 Prove-It（先写复现测试）；**每次改动后跑全量** **`uv run pytest`** **+ HTML 审计，非零即阻断**。pytest 管「逻辑对不对」，DOM/渲染细节由 `ui_audit.py` / `ui_headless_verify.py` 负责。详见 `references/09-Check&Test&Debug/Test/01-test-driven-development.md`。

* **控制台输出禁止 emoji**：Windows 控制台（GBK 编码）下 emoji 会乱码。用 `[OK]` / `[FAIL]` 替代 ✅ / ❌，用 `[INFO]` / `[WARN]` / `[ERROR]` 替代图标。

### 命令执行与超时

> `run_command` 默认超时 120s。详细分析见 `docs/troubleshooting.md`。

* **禁止单条 shell 命令批量造文件**：源码/配置/资源文件**逐文件 Write/Edit**，严禁 `cat <<'EOF' > file` 连写多文件。

* **可能 >120s 的操作必须显式传** **`timeout=600`** **或后台运行**（如首次 `uv sync` 拉取依赖）。

* **失败即拆步**：超时则拆成更小步骤，每步独立可验证。

***

## 命令代执行规则

* 涉及 `uv init`、`uv add`、`uv sync`、`uv run`、`ruff`、`mypy`、`pytest` 时，默认由 AI 发起

* **环境先行**：创建项目目录后的第一件事是 `python -m venv .venv`，否则禁止安装任何依赖

* 中国网络环境下，涉及 uv、Python 与包安装时，默认先设置镜像再执行

* 如果运行命令需要系统授权、联网安装或写文件，AI 负责发起

* 除非用户明确要求学习命令行，否则不要把"请你在终端执行以下命令"当成默认答案

* **每次** **`file(action=edit)`** **修改代码后，必须执行验证**：`py_compile.compile()` 语法检查 + `python -c "from src.app import app"` 导入测试。这是防止精确替换导致断裂引用的最后防线

## 代码与结构原则

### 架构分层铁律（表示层-业务层-数据层）

所有 **FastHTML 后端项目**强制按 **表示层（UI/视图）→ 业务层（逻辑）→ 数据层（存储）** 三层分层，依赖方向**单向自上而下**，禁止跨层调用、禁止反向依赖：

```
表示层（FastHTML 视图 / HTMX 组件 / 路由）
        │  只调业务层接口，不直接读写数据库
        ▼
业务层（业务逻辑 / 用例编排 / 校验）
        │  只调数据层 Repository，不依赖 FastHTML UI 细节
        ▼
数据层（SQLite / Repository / 存储）
```

* **模块化**：按业务功能拆分模块（如 `auth`、`billing`、`report`），每个模块高内聚（只做自己的事）、低耦合（模块间只经显式接口通信，禁止互相 import 内部实现）。

* **关注点分离**：UI（渲染/交互）、业务逻辑、数据访问、配置读取、日志各自独立成层，禁止把 SQL 写在视图里、把业务规则写在路由里。

* **高内聚低耦合**：一个模块/类只承担单一职责；依赖通过接口或函数注入，不产生循环依赖；公共逻辑抽到 `common/` 或 `utils/` 复用，消除 copy-paste。

* 详细分层与模块划分见 `references/05-project-structure.md`、`references/architecture/INDEX.md` 与 `references/02-module-design.md`。

- 新项目使用 `src` 结构

- 在 `pyproject.toml` 的 `[project.scripts]` 中定义启动别名，`uv run <别名>` 运行

- 业务逻辑、页面组件、配置读取、文件读写分层

- 默认补齐类型注解、日志、错误提示、`.env.example`、`.gitignore`

- 日志默认按日期分文件、单文件 5MB、保留最近 30 天

- 单文件过大时主动拆分

### TDD 铁律（测试驱动开发，必须）

**TDD（Test-Driven Development，测试驱动开发）** 是强制性的软件开发方法论：**先写测试，再写代码**。测试不是「事后验证」，而是「事前设计」，是驱动开发的核心力量。

#### 红-绿-重构循环（TDD 基本流程）

```
🔴 红（Red）—— 写一个失败的测试
  先为要实现的功能写单元测试；此时功能代码还不存在，测试必然失败。
   ↓
🟢 绿（Green）—— 写最少量的代码让测试通过
  只写刚好够用的实现，不追求完美、不写多余功能。
   ↓
🔵 重构（Refactor）—— 优化代码结构
  测试全部通过的前提下重构：消除重复、改善命名、优化结构；重构后测试仍须全绿。
   ↓（重复循环，小步迭代出完整功能）
```

#### 核心原则

- **测试先行**：写任何功能代码之前，先写测试。
- **小步快跑**：每次只写一个小测试、只写刚好够用的实现。
- **测试即文档**：测试用例本身就是对功能需求的最好描述。
- **回归保障**：每次改动后跑一遍测试，确保没破坏已有功能。

#### 好处

- 代码质量高——每个功能都有对应测试覆盖；
- 设计更优——为可测试性，代码自然更模块化、低耦合；
- 减少调试时间——问题最早阶段被发现；
- 重构有信心——有测试兜底，敢大胆改代码；
- 需求更清晰——写测试的过程就是在理清需求。

#### 落地铁律（与本技能工作流衔接）

- 新业务模块必须 test-first（Red-Green-Refactor），**禁止「先实现后补测」**；详见 `references/09-Check&Test&Debug/Test/01-test-driven-development.md`。
- 修 bug 走 **Prove-It**（先写复现测试 → 实现修复 → 测试通过 → 跑全量防回归）；详见 `references/09-Check&Test&Debug/Debug/01-debug-discipline.md`。
- pytest 管「逻辑对不对」，DOM/渲染细节由 `ui_audit.py` / `ui_headless_verify.py` 负责。
- 每次改动后跑全量 `uv run pytest` + HTML 审计，**非零即阻断**（见「质量」铁律）。
- 测试范围与金字塔、TestClient、数据驱动、Mock、回归纪律详见 `references/09-Check&Test&Debug/Test/01-test-driven-development.md`。
