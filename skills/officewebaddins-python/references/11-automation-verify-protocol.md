# 11 · 自动化验证协议（verify_office_host.py 契约）

本文件定义第八步之后的**第二道门禁**：真实 Office 自动断言。它补上「服务端能服务 ≠ Office 能正常启动」的真空白。全程零人工——不手动点插入、不手动重启 Office、不手动挂调试器。

## 一、两道门禁的位置

- **第一道（S7 HTTP 冒烟）**：`scripts/smoke_test.py` 验证服务端能起、HTTPS 可达、`/api/health` 返回 ok。环境无关，必过。
- **第二道（真实 Office 断言）**：`scripts/verify_office_host.py` 在真机宿主注册并启动，验证 Office 能加载任务窗格。见本文件。

## 二、verify_office_host.py 流程（七个合并项）

1. **Sideload** —— `office-addin-dev-settings register` 只写注册表（替代人工插入），不生成「开发模式」临时文档。
2. **Clear cache** —— 启动前按 **guid 精确**删本加载项缓存清单（`Wef/*.xml` 中匹配 `<Id>{guid}</Id>`）；绝不 `rmtree` 整个 Wef；共享 `webview2` 缓存默认不动（除非 `--clear-webview-cache`）。
3. **Debug with Edge devtools** —— 发现 WebView2 调试端口 + CDP/DOM 断言（需可交互桌面且用户从功能区打开任务窗格）。
4. **Uninstall** —— 结束自动取消注册 + 关 Excel + 清临时侧载文档。
5. **Runtime logging** —— 读 `OfficeAddins.log.txt`，查运行时报错关键字。
6. **initialize / onReady** —— 断言 `office.js` 已初始化（访问日志命中 SourceLocation 或 CDP）。
7. **Debug function command** —— 若 manifest 含函数命令则经 CDP 调用并断言；否则标 N/A。

## 三、诚实门禁语义（关键）

- `passed=true` **不等于**「真机渲染已肉眼验证」。它等于：可验证项全绿，且未验证项已明确标 `skipped` / `na`，脚本本身正常可交付。
- **环境无关回退**：无头 / 非交互桌面下，WebView2 不起调试端口、也不导航到 SourceLocation（除非用户手动开任务窗格）。此时所有依赖 DOM 的断言**优雅标 `skipped`**，绝不误报 `failed`。
- **最强环境无关证据**：服务端访问日志是否命中 SourceLocation 的 GET 请求。命中 = 窗格真的被 WebView2 导航过。
- `--strict` 模式：只要存在任何 `skipped` 的真实 Office 渲染断言就 exit 1（用于要求可交互桌面的 CI）。

## 四、前置依赖

- Node.js + `office-addin-dev-settings`（随 `office-addin-debugging` 安装）。
- 证书已在 `LocalMachine\Root` 信任库（首次管理员跑一次 `cert_manager`）。

## 五、用法

```
# ASGI 快捷方式（app 在 src/app.py）
python scripts/verify_office_host.py --app-module app --src-dir src --manifest src/manifest.xml
# 框架无关启动器模式
python scripts/verify_office_host.py --entry src/server_runner.py --manifest src/manifest.xml
# 强制真实桌面 CDP 断言
python scripts/verify_office_host.py --real-desktop --manifest src/manifest.xml
```

## 五·五、Ribbon 渲染门禁（第五道门禁，verify_ribbon.py）

**为什么需要**：服务端访问日志只能证明任务窗格导航成功，**证明不了 Ribbon 命令渲染**。
此前「命令是否显示」只能靠人工肉眼——verify_ribbon.py 用 UIA + PrintWindow 把它变成自动化断言。

**能力**：
- **UIA 枚举宿主选项卡栏**（TabItem）：权威判断自定义选项卡是否存在——不依赖视觉位置，
  **窗口过窄时选项卡被挤到可视区外截图看不到，UIA 仍能枚举到**（这是判断「存在」的唯一可靠手段）。
- **PrintWindow 截图**（PW_RENDERFULLCONTENT）留证：绕过前台遮挡截取宿主窗口。
- **断言**：期望选项卡（从 manifest `CustomTab` 的 Label 解析，**不是 id**）命中 UIA 列表。

**用法**：
```
python scripts/verify_ribbon.py --manifest manifest.xml --screenshot docs/ribbon.png
# 或显式指定期望选项卡名：--expect-tab VizExcel
```

**前置**：宿主必须用 sideload 容器启动（普通启动命令不渲染，见 `docs/troubleshooting.md` 第十一章）。
**依赖**：`pip install uiautomation`（缺失时优雅标 skipped 而非 failed）。

## 五·六、manifest 改后必「双跑」+ resid id 长度 ≤32（真机实证 2026-08-30）

**坑**：`ImageReferenceId`（及其基类 `ReferenceId`，见 `[MS-OWEMXML] 5.6`：`maxLength=32`）
超长时，Excel 拒绝解析命令集、整个 CustomTab 不渲染（任务窗格正常，且内置 `validate_manifest.py`
的 resid 匹配**只查悬空不查长度**——超长 id 匹配依然通过）。P20 真机侧载曾因此无 VizExcel 选项卡，
官方 `office-addin-manifest validate` 报 25 个 `ImageReferenceId ... MaxLength` schema 错误。

**规矩**：改 manifest 后**必须同时跑两道**，缺一不可：

1. 内置 `python scripts/validate_manifest.py --manifest manifest.xml`（已加 id 长度校验：
   `resid` 引用与 `Image/String/Url` 资源 id ≤32，超长即报错）；
2. 官方 `npx office-addin-manifest validate manifest.xml`（本地 schema，才查
   `ImageReferenceId MaxLength` 等 schema 长度约束，输出 `The manifest is valid.`）。

两道都绿后再走第五道门禁 `verify_ribbon.py` 真机 UIA 枚举确认 CustomTab 渲染。

## 六、本文件边界（不写什么）

- 不重写手工 sideload 步骤（网络共享目录目录 / 上传清单）——官方文档索引权威。
- 不在此列 CDP 原始 WebSocket 细节（脚本内注释已详述）。
