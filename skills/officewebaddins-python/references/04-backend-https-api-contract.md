# 04 · Python 本机 HTTPS 服务契约

本文件定义 Office Web 加载项**后端（Python 本机服务）**的契约。这是技能独有内容，官方文档索引不覆盖（官方只讲前端 / 清单）。Office 加载项的「主服务」就是它——前端任务窗格由它提供，Office.js 的 `/api/*` 调用也经它。

## 一、端口与主机

- **端口**：默认 **3141**，必须与 `manifest.xml` 的 SourceLocation 端口一致（改端口须同步改 manifest）。
- **主机**：**127.0.0.1**（回环）。WebView2 宿主只认回环或公网 HTTPS，不允许 LAN IP。
- manifest SourceLocation 形如 `https://127.0.0.1:3141/taskpane`。

## 二、HTTPS 强制

- Office 要求任务窗格 SourceLocation 必须是 **https://**（否则拒绝加载）。
- 证书由 `scripts/cert_manager.py` 的 `ensure_certs()` **运行时生成**自签证书：
  - SAN 含 `localhost` + `127.0.0.1`（使 manifest 可用 127.0.0.1）。
  - 有效期 **365 天**（< 398 天，规避 Chromium 拒绝）。
  - 生成位置：冻结 EXE 时-next-to-EXE 的 `certs/`；开发时-next-to-项目根的 `certs/`。**不打包证书**。
- **信任**：WebView2 读 `LocalMachine\Root`。首次须管理员跑一次 `install_cert_to_trust_store(cert_path)`（`certutil -addstore -f ROOT`）。
- **回环豁免**：管理员跑一次 `add_loopback_exemption()`（`CheckNetIsolation LoopbackExempt -a -n="microsoft.win32webviewhost_..."`）。

## 三、路由约定

| 路由 | 用途 | 必须 |
|---|---|---|
| `/taskpane.html`（或 `/`） | 返回任务窗格 HTML（webroot/taskpane.html，内含 office.js 引用） | ✅ |
| `/api/health` | 健康检查，返回 `{"ok": true}` | ✅（verify 门禁依赖） |
| `/api/*` | 你的业务接口（聊天、函数计算等） | 按需 |

> 单一工作流下，前端入口恒为 `webroot/taskpane.html`，manifest 的 SourceLocation 对应
> `https://127.0.0.1:3141/taskpane.html`。后端只做「托管静态目录 + 薄 API」，不渲染页面。
> `verify_office_host.py` 在无头模式下以「服务端访问日志是否命中 SourceLocation（即 `/taskpane.html`）」
> 作为窗格已加载的最强环境无关证据——所以 SourceLocation 路由必须真实可服务。

## 四、同源与 CORS

- 任务窗格 HTML 与 `/api/*` 由**同一服务**提供 → **同源**，前端 `fetch('/api/...')` 无需 CORS。
- 仅当 API 在**另一来源**时才需显式设 CORS 头（一般不必要）。

## 五、生命周期

- 服务须**常驻**运行，只要任务窗格开着。
- 打包 EXE 后，`src/main.py` 在 EXE 内自启 uvicorn（HTTPS），并固化安装链
  （证书信任→环回豁免→注册加载项→起服务→开宿主），终端用户双击即用。

## 六、build_exe 如何嵌入

- `build_exe.py` 冻结 `src/main.py` 入口（内含安装链）；证书**运行时生成**（不进包）。
- `webroot/` 始终随包（`--add-data "webroot;webroot"`）。
- EXE 首次运行会在自身目录建 `certs/`。

## 职责边界：为什么后端绝不调宿主接口

这是技能架构的第一铁律，也是「前后端分离」的真实含义：

- **物理隔离**：Office.js（读写文档、响应宿主事件的唯一 API）只运行在 Office 宿主内嵌的 WebView2（浏览器上下文）里；后端是独立 Python 进程，没有 `Office` 全局、没有 `Excel.run`/`Word.run`、没有文档对象模型，**物理上无法直接调宿主接口**。
- **正确流向**：前端（WebView2）按需调后端薄 API（HTTPS）做计算/取数/代理外部服务 → 后端返回数据 → 前端用 Office.js 写回文档。**文档变更永远发生在前端**。
- **违反的后果**：若让后端去「碰文档」，就得引入 CDP 驱动 WebView2 / Microsoft Graph / COM 自动化等非标准桥——后端被特定宿主绑死、绕过加载项安全模型、难测试难移植。这正是「破坏前后端分离」。
- **规则价值**：文档交互只在前端（Office.js 所在处），业务逻辑/数据只在后端；边界清晰、后端可单测、跨宿主可移植。

## 七、本文件边界（不写什么）

- 纯技能独有，无官方对应。
- 不在此列 Office.js 前端写法（官方索引 + 前端 webroot/taskpane.html 自身）。
- 证书信任「为什么」见 `03`；验证协议见 `04`；安装链见 `assets/installer.py` + `assets/main.py`。