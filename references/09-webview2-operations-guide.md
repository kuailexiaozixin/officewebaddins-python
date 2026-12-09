# 09 · WebView2 操作指引（Office 加载项宿主运行环境）

> **定位**：WebView2 是 Office 加载项在 Windows 桌面上的**宿主浏览器**——任务窗格、对话框、功能区命令页都运行在宿主进程内嵌的 WebView2 中。本文件按**加载项开发工作流**编排 WebView2 的完整操作链：认知 → 准备 → 信任 → 放行 → 加载 → 调试 → 清缓存。
>
> **内容边界**：官方仓库已有内容（平台映射、运行时模型、调试理论）**只做介绍与引用、不展开**；官方缺失或不够具体的**本地实操细节**（信任库/证书有效期、环回豁免命令、CDP 边界、按 guid 清缓存）在本文件补全。
>
> **官方仓库三块资源（下文统一简写）**：① 文档库 ≡ `office-js-docs-pr-main/docs/`；② API 参考 ≡ `office-js-docs-reference-main/docs/`；③ 示例库 ≡ `Office-Add-in-samples/Samples/`。

---

## 第 0 步 认知：WebView 平台映射（官方权威，仅介绍引用）

Office 加载项没有"自己的浏览器"——它运行在宿主提供的 WebView 里。平台映射如下（**Windows 桌面 = WebView2，即本技能目标平台**）：

| 平台 | WebView 实现 | 本技能支持 |
|---|---|---|
| Windows 桌面（Excel/Word/PPT/Outlook） | **WebView2**（Edge Chromium 内核） | ✅ 目标平台 |
| macOS / iOS | WKWebView | 仅认知，不展开 |
| Android | Chrome WebView | 仅认知，不展开 |
| 网页版（Office on the web） | 浏览器内 iframe | 仅认知，不展开 |

**官方引用（只介绍、不重写）**：
- ① 文档库 `concepts/browsers-used-by-office-web-add-ins.md` —— **各宿主用哪个浏览器/WebView 的总表**（本表权威出处，含各平台 Office 版本要求）。
- ① 文档库 `testing/runtimes.md` —— 运行时模型（默认运行时 vs 共享运行时，WebView 实例的归属）。
- ① 文档库 `resources/resources-glossary.md` —— WebView2 / WKWebView 等术语词条。
- ① 文档库 `develop/configure-your-add-in-to-use-a-shared-runtime.md` —— **共享运行时**：把任务窗格、自定义函数、命令回调放进同一个 WebView2 实例（`<Runtime>` 清单元素）。
- ① 文档库 `develop/loading-the-dom-and-runtime-environment.md` —— DOM 与运行时环境的加载时序。
- ② API 参考 `docs/manifest/runtime.md`、`docs/manifest/runtimes.md` —— 清单 `<Runtime>` / `<Runtimes>` 元素字典；`requirement-sets/common/open-browser-window-api-requirement-sets.md` —— 浏览器窗口 API 要求集。
- ③ 示例库 `Samples/excel-shared-runtime-scenario/`、`Samples/excel-shared-runtime-global-state/` —— 共享运行时的官方真例（清单与前端结构对照）。

> **共享运行时与本技能**：本技能的 FastHTML 后端把页面与数据**同源**托管在 `https://127.0.0.1:3141`，任务窗格 = 单个 WebView2 页面，默认运行时即可；需要"自定义函数 + 任务窗格同进程共享状态"时才引入共享运行时（按上述官方文档配置）。

---

## 第 1 步 准备：WebView2 运行时检查与安装

**官方引用（介绍）**：① 文档库 `concepts/browsers-used-by-office-web-add-ins.md` 的"系统要求"段（哪些 Windows/Office 版本自带或要求 WebView2）。

**本地补充（官方不够具体，真机验证）**：
- **检查**：`C:/Program Files (x86)/Microsoft/EdgeWebView/Application/` 存在即已装（Evergreen 常驻版）。Office 加载项启动时由宿主拉起 `msedgewebview2.exe`。
- **安装**：缺失时安装 Edge WebView2 **Evergreen Bootstrapper（常驻版）**，装后无需重启 Office。
- **现象对照**：运行时缺失 = 任务窗格打不开 / 报错「WebView2 运行时未安装」。

---

## 第 2 步 信任：让 WebView2 接受本地 HTTPS（自签证书）

**官方引用（介绍）**：① 文档库 `develop/addressing-same-origin-policy-limitations.md` —— SourceLocation **必须 `https://`** 的同源策略原因；`concepts/privacy-and-security.md` —— 隐私安全总览。

**本地补充（官方不够具体，真机坑）**：
- WebView2 沙箱读 **`LocalMachine\Root`** 信任库，不止用户库——证书只装进 `CurrentUser\Root` 仍不认。
- Chromium 拒绝**有效期 > 398 天**的证书——本技能 `cert_manager.py` 的 `ensure_certs()` 生成 **365 天**（安全）；SAN 含 `127.0.0.1` + `localhost`。
- 首次以**管理员**运行一次 `install_cert_to_trust_store(cert_path)`（内部 `certutil -addstore -f ROOT`），之后普通双击即可。
- **现象对照**：「Add-in could not download a required resource」或任务窗格空白 = 证书未信任 / 有效期超限。

---

## 第 3 步 放行：WebView2 环回豁免（官方无专文，本文件补全）

- **为什么**：WebView2 沙箱宿主（`microsoft.win32webviewhost`）默认**禁止访问 `127.0.0.1`**——不豁免则本机 HTTPS 服务被拦，任务窗格加载失败。
- **命令**（管理员执行一次）：
  ```
  CheckNetIsolation LoopbackExempt -a -n="microsoft.win32webviewhost_cw5n1h2txyewy"
  ```
  本技能 `cert_manager.py` 的 `add_loopback_exemption()` 已封装。
- **撤销**：`uninstall.py --deep` 移除（系统级，影响所有 WebView 应用）。
- **官方相关（介绍引用）**：① 文档库 `develop/itp-and-third-party-cookies.md`（ITP/第三方 Cookie）、`develop/trusted-domains.md`（受信任域）——官方讲跨域/网络信任，**本机环回豁免官方无专文**，以本节为准。

---

## 第 4 步 加载：manifest → WEF 侧载 → WebView2 导航 SourceLocation

**官方引用（介绍）**：
- ① 文档库 `testing/sideload-office-add-ins-for-testing.md`（本机侧载总述）、`testing/sideload-add-in-with-unified-manifest.md`（统一清单侧载，对照）、`testing/create-a-network-shared-folder-catalog-for-task-pane-and-content-add-ins.md`（网络共享目录，对照）、`testing/sideload-office-add-ins-for-testing.md`（Web 端侧载）。
- ① 文档库 `testing/clear-cache.md`（改代码不生效先清缓存，详见第 6 步）。

**本地补充（官方不够具体，真机坑）**：
- `WEF\Developer` 注册表在宿主**启动时**读取——改 manifest / 重新注册后**必须重启宿主**（Excel/Word/PPT），只关任务窗格不生效。
- **sideload 容器**（`xl/webextensions/webextension.xml`，`store="developer" storeType="Registry"` + manifest Id）是 **Ribbon 命令渲染的必要条件**——普通启动 `EXCEL.EXE` 只加载任务窗格、不渲染命令；必须 `Popen([exe, 容器.xlsx])`（见 S7 侧载）。
- SourceLocation 用 **`https://127.0.0.1:3141/...`** 而非 `localhost`（环回豁免与证书 SAN 对 IP 更稳；避免 IPv6 解析顺序导致「面板卡 Loading」）。服务监听 `127.0.0.1` 即可，无需 `::1`。
- 任务窗格与 `/api` 由同一 HTTPS 服务**同源**托管，前端 `fetch` 用同源地址即可，无需跨域配置。

---

## 第 5 步 调试：连上加载项 WebView2

**官方引用（介绍）**：
- ① 文档库 `testing/debug-add-ins-overview.md`（调试总览——先选手段再动手）、`testing/debug-add-ins-using-devtools-edge-chromium.md`（Edge DevTools 附加调试）、`testing/debug-desktop-using-edge-chromium.md`（VS Code + WebView2 调试）、`testing/attach-debugger-from-task-pane.md`（任务窗格附加调试器）、`testing/debug-initialize-onready.md`（onReady 调试）、`testing/runtime-logging.md`（运行时日志）、`reference/window-objects-unsupported-in-add-ins.md`（WebView2 中不支持的 window 对象）、`outlook/debug-ui-less.md`（Outlook 无 UI 调试，对照）。

**本地补充（官方不够具体，本机实测）**：
- **本机 Office 加载项 WebView2 不暴露独立 TCP CDP 端口**：`WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS`（env / setx / 注册表 `HKCU\...\Edge\WebView2\AdditionalBrowserArguments[EXCEL.EXE]` 注入）均被 Office 忽略；`Edge DevTools` 的 `Target.getTargets` 看不到 Excel 内加载项的 WebView2。
- **可行路径**：可交互桌面 + 附加 Edge 调试前端 → `Target.getTargets` 找到被附加的加载项 WebView2 → attach → `Runtime.evaluate` 断言（`verify_office_host.py` 的 CDP 分支）。
- **无头 / 非交互会话**：WebView2 不起调试端口、也不导航 SourceLocation → 降级三件套：① **Office 运行时日志**（`HKCU\Software\Microsoft\Office\16.0\WEF\Developer\RuntimeLogging` 键默认值写日志路径，重启宿主即持续写入；"命令不渲染"的第一手证据）② **UIA 枚举 Ribbon**（`verify_ribbon.py`，窗口再窄也能枚举被折叠的选项卡，断言用 CustomTab 的 Label）③ **COM 断言**（`verify_excel_com.py`，看任务窗格 WebView2 内 DOM 行为）。

---

## 第 6 步 清缓存与排障

**官方引用（介绍）**：① 文档库 `testing/clear-cache.md` —— 官方缓存清理总述（Office 缓存位置与清理方法）。

**本地补充（官方不够具体）**：
- **按 guid 精确清本加载项**（`verify_office_host.py` 的 clear-by-guid 逻辑）——**绝不 rmtree 整个 `Wef`**（`%LOCALAPPDATA%\Microsoft\Office\16.0\Wef`），以免误删其他加载项。
- `Wef\webview2` 是**共享浏览器缓存**（本机所有加载项的网页缓存）——默认不碰；仅显式 `--clear-webview-cache` 才清（带醒目警告）。
- **常见问题对照表**：

| 现象 | 根因 | 处置 | 对应步骤 |
|---|---|---|---|
| 任务窗格空白 / "could not download a required resource" | 证书未信任（`LocalMachine\Root`）或有效期 >398 天 | 第 2 步重信证书 | 2 |
| 证书警告 / 面板卡 Loading | 环回未豁免，或 SourceLocation 用 `localhost` | 第 3 步豁免 + 第 4 步改 `127.0.0.1` | 3/4 |
| 报「WebView2 运行时未安装」 | 运行时缺失 | 第 1 步装 Evergreen | 1 |
| 任务窗格正常但命令全消失 | 清单雷区（顶层 V1_1 / Label 放错表 / 资源 id>32） | S3 清单修正 + **重启宿主** | 4 |
| 改了代码旧版还在 | Wef 缓存 | 第 6 步按 guid 清 + 重启宿主 | 6 |
| CDP 连不上 / DevTools 看不到 WebView2 | 本机不暴露独立端口 | 第 5 步降级三件套（运行时日志/UIA/COM） | 5 |

---

## 边界（不写什么）

- 官方平台映射、运行时模型、调试理论**不重写**（第 0 / 5 步只索引官方文档）。
- 不在此列 CDP 断言细节（见 `references/04`）。
- 清单元素与命令注册细节见 `references/03` 与 SKILL.md S3 官方支撑。
