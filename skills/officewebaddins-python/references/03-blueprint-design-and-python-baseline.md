# 03 · 蓝图设计与 Python 依赖锁

本文件讲两件 `SKILL.md` 工作流不展开的事：**先画蓝图**（任务窗格 UI 与后端 API 的边界），以及**Python 依赖的固定基线**（避免「在我机器能跑」）。不写前端框架通用教程。

> 蓝图设计是 S1 设计方案（模板 `assets/design-template.md` 的第 6 / 7 / 8 块）的**具体化**：方案定范围与结构，本文件给出 UI 与 API 边界的落地细节。

## 〇、插件成熟架构范式（蓝图设计的依据）

Office Web Add-in **不是原生插件**，而是「嵌在 Office 里的 Web 应用」。蓝图设计必须建立在这个范式之上，否则会画错前后端边界。

### 1. 整体：三层 + 一层可选包装
- **清单层（manifest）**：声明式，告诉宿主「我是谁、集成到哪、页面在哪」。这是唯一的「安装」动作。
- **Web 客户端层**：标准 Web 应用（以 SPA 为主），用 Office.js 当桥；UI 多用 Fluent UI / React，命令与事件用 `VersionOverrides` 声明。
- **宿主桥接层**：Office.js 的 `run` + `context.sync()` 队列模型——所有对文档的操作先进队列，`sync()` 时一次性提交给宿主；忘了 `sync()` 会读到旧值。
- **（可选）服务端层**：Graph、SSO、业务数据。纯前端也能做很多事，只有需要远端能力才上后端。

### 2. 前端内部：纵向四层
UI 层（任务窗格 / 对话框 / 命令）→ 应用逻辑层（状态 / 路由 / 事件 `addHandlerAsync`）→ Office.js 桥接层（`onReady` / Dialog API / 要求集检测）→ 宿主 API 调用层（`Excel.run` / `Word.run` → context → `context.sync()`），越过 WebView 边界才碰真实文档。任务窗格、命令、对话框默认共用**共享运行时**（同一 JS 运行时），可共享内存状态。

### 3. 后端（本技能的本地化替换）：硬约束
本技能把第 4 层替换为**本地 Python 服务 + 单文件 EXE**（取代官方云托管 / AppSource）：
- `main.py` 统一入口串起「装证书 → 环回豁免 → 写注册表 → 起 HTTPS → 开宿主」；
- HTTPS 服务（127.0.0.1:3141）只做两件事：静态托管 `webroot/`、暴露 `/api/health`、`/api/config`、`/api/proxy`；
- **硬约束：后端绝不调用 Office 宿主接口；文档读写只发生在前端 Office.js**。这是前后端分离的本质——前端是唯一跟 Office 对话的一方。

### 4. 一句话范式
manifest 声明集成，Web 应用承载 UI 与逻辑，Office.js 是唯一通往文档的桥，后端只在需要远端能力时才出现——且绝不反向调宿主。蓝图设计的「UI 与 API 边界」必须落在这条线上（见下方「一、蓝图设计」）。

## 一、蓝图设计（动手前先画）

1. 任务窗格 UI：哪些按钮 / 输入框 / 结果显示区。
2. 后端 API 边界：任务窗格要调哪些 `/api/*`；每个接口的入参 / 出参。
3. Office.js 交互点：哪些操作碰文档（读选区 / 写单元格 / 插入文本），列清楚。
4. 状态：是否需要跨会话持久（IndexedDB 在 WebView2 内，后端只做无状态代理）。

> 经验：AI 类加载项把「模型调用」放在后端（密钥不进前端），前端只发 prompt、收回答、用 Office.js 写回文档。

## 二、Python 依赖锁（推荐基线）

| 包 | 建议 | 说明 |
|---|---|---|
| Python | **3.11+** | `cryptography` / `uvicorn` 对 3.11+ 最稳 |
| fasthtml | 最新稳定 | 默认后端框架（S2 默认） |
| uvicorn | 最新稳定 | ASGI 服务器，`server_runner.py` 用它起 HTTPS |
| cryptography | 最新稳定 | `cert_manager.py` 生成自签证书 |
| httpx | 可选 | 后端调外部 LLM 用 |

> 若选 Flask / FastAPI / Django / Streamlit，依赖相应替换；但**单文件 EXE**要求后端能被 `build_exe` 冻结，避免运行时动态 `pip install` 或下载。

## 三、单文件 EXE 约束

- 后端必须是可被 `import` 的 ASGI（FastHTML/FastAPI）或 WSGI（Flask/Django）对象，`server_runner.py` 统一用 uvicorn 起。
- 证书**运行时生成**（不打包），见 `references/04`。
- 避免在 `import` 阶段发网络请求；首次调用时再发。

## 四、本文件边界（不写什么）

- 不写 React / Lit / Vite 等前端框架教程（本技能后端是 Python，前端用原生 Office.js + 少量 JS）。
- 不重写官方「要求集 / API 版本」内容。
