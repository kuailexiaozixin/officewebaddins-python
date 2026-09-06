# 09 · 调试与 WebView2 / Office 版本专属坑

本文件只收**技能独有、官方文档索引未覆盖**的调试坑（证书信任、回环、注册表侧载、WebView2 运行时）。官方「测试与调试」理论以官方文档索引为准，本文件不重写。

## 一、WebView2 运行时缺失

现象：任务窗格打不开 / 报错「WebView2 运行时未安装」。
解决：安装 Microsoft Edge WebView2 运行时（常驻版，Evergreen Bootstrapper）。本机已验证路径 `C:/Program Files (x86)/Microsoft/EdgeWebView/Application/` 存在即已装。

## 二、自签证书不被信任（最常见）

现象：「Add-in could not download a required resource」或任务窗格空白。
根因：Office 的 WebView2 沙箱读 **`LocalMachine\Root`** 信任库，不止用户库；且证书有效期 > 398 天会被 Chromium 拒绝。
解决：
- 证书由 `scripts/cert_manager.py` 的 `ensure_certs()` 生成，SAN 含 `localhost` + `127.0.0.1`，有效期 **365 天**（安全）。
- 首次须以**管理员**运行一次 `install_cert_to_trust_store(cert_path)`（内部 `certutil -addstore -f ROOT`）。
- 若证书只装进 `CurrentUser\Root`，WebView2 仍不认——必须 `LocalMachine\Root`。

## 三、回环豁免

WebView2 宿主（`microsoft.win32webviewhost`）默认禁止访问 `127.0.0.1`，需管理员跑一次 `add_loopback_exemption()`（内部 `CheckNetIsolation LoopbackExempt -a -n="microsoft.win32webviewhost_..."`）。

## 四、注册表侧载需重启宿主

`WEF\Developer` 在宿主**启动时**读取。改了 manifest / 重新注册后，**必须重启 Excel/Word/PPT** 才生效（不是关任务窗格就行）。

## 五、127.0.0.1 vs localhost

## 四·五、宿主 Ribbon 的 UIA 探测（选项卡栏「看见」方法）

**问题**：CDP 只连加载项页面，看不到宿主功能区；PrintWindow 截图又可能因窗口过窄、
自定义选项卡被挤到可视区外而「没看见」。

**方法**：Windows UI Automation 枚举宿主主窗口下的 `TabItem` 控件（`pip install uiautomation`）：
```
python scripts/verify_ribbon.py --manifest manifest.xml --screenshot docs/ribbon.png
```
UIA 不依赖视觉位置——窗口再窄也能枚举到被折叠的选项卡，是判断「自定义选项卡是否存在」
的唯一可靠手段。断言用 CustomTab 的 **Label**（如 VizExcel），不是 manifest 里的 id（如 TabVizExcel）。


- manifest 的 SourceLocation 用 **`https://127.0.0.1:3141/...`**（证书 SAN 含 127.0.0.1）。
- 前端 `fetch` 用**同源**地址即可（任务窗格与 API 同服务同源）。
- 服务监听 `127.0.0.1` 即可；无需监听 `::1`（避免 IPv6 解析顺序导致的「面板卡 Loading」）。

## 六、缓存没更新（改了代码旧版还在）

Office 缓存自定义函数 / 任务窗格资源于 `%LOCALAPPDATA%\Microsoft\Office\16.0\Wef`。验证前用 `verify_office_host.py` 的「按 guid 精确清本加载项」逻辑（**绝不 rmtree 整个 Wef**，以免误删其他加载项）。

## 七、本文件边界（不写什么）

- 不重写官方「测试与调试」章节（手工 sideload、F12 调试等理论）——官方文档索引权威。
- 不在此列 CDP 断言细节（见 `04`）。
