# 变更记录

## 2.0.0 (2026-09-14)

### 工作流
- **SKILL.md 升级为九步工作流（S1→S9）**：新增 **S6 宿主 WebView2**（WebView2 运行时版本差异、清缓存、调试），原 S6-S8 顺延为 S7-S9；`references/02/11/15` 与 `fasthtml-support` 的编号/文件名已同步，全库旧编号零残留。
- **新增 `references/09-webview2-operations-guide.md`**：WebView2 操作指引（6 步工作流 + 官方文档引用清单 + 本地实测坑 + 排障对照表），替换原 `09-debug-webview2-office-versions.md`。

### PyInstaller 打包深度增强
- **`references/13-packaging.md` 大幅扩充**（8.5KB → 15KB）：合并原 `packaging/` 系列文档的 PyInstaller 纯干货（经清洗 pywebview 后并入），新增：
  - 交付原则（PyInstaller 是强制通道，禁 `.bat`/源码冒充）；
  - 最小 venv 体积控制（150MB+ → ~20MB）；
  - **环境变量劫持坑**（`UV_PYTHON`/`PYTHONHOME`/`CONDA_*`，办公智能体宿主必查）+ 标准库 DLL 命名（`libffi-8.dll` vs `ffi-8.dll`）；
  - 路径适配（`sys._MEIPASS` 只读 / `sys.executable.parent` 可写口诀、空格/特殊字符）；
  - 元数据与外观（`version_info.txt`/`build_info.json`/多尺寸 ICO/excludes 策略）；
  - EXE 级冒烟验证、排障对照表、高级加固（裁剪 vs 全量收集、stdhook 覆盖、`.spec` 传参规则）。
- 删除误入的 pywebview 相关内容（不影响本技能 WebView2 正确语境）。

### 清理
- **移除全部 pywebview 残留**：`fasthtml-support` 下 `references/06-pywebview-shell.md`、`07-integration-patterns.md`、`08-packaging.md`、`11-cross-platform.md`、`launch-standard-deliverable.md`、`references/packaging/`、`references/pywebview-examples/`（约 65 个示例）、`scripts/` 中 pywebview 时代脚本、`templates/project-blueprints/web-desktop-exe/` 与 `templates/shared/` 中相关模板——本技能宿主窗口是 Office 内置 WebView2，不使用 pywebview 壳。
- `fasthtml-support` 的打包边界明确为"不打包桌面 EXE"，打包方法论归属根技能 S9 / `references/13`。

## 1.0.0 (2026-09-12)

### 新增
- **本仓库改为扁平结构开源**：将已安装技能完整自研内容（`SKILL.md` + `docs/` + `references/` + `scripts/` + `assets/` + `examples/viz-excel/` + `fasthtml-support/`）以根目录结构发布。
- **原创示例**：`examples/viz-excel`（类 Power BI 的 Excel 可视化加载项，功能区分组 + 每个命令独立图标 + 门禁体系）。
- **开源引用改为 README 占位**：`examples/PiForExcel/`、`examples/Pi4Word/`、`Office-Add-in-samples/`、`office-js-docs-pr-main/`、`office-js-docs-reference-main/` 均来自各自的 GitHub 开源仓库，版权归原作者/微软所有，不再随仓库分发完整文件，仅以 README 占位指向来源仓库链接。

### 安全
- 剔除示例中所有敏感文件：证书私钥（`*.pem`/`*.key`）、会话密钥（`*.sesskey`）、OAuth 登录 bundle（`provider-login-*.js`，曾被 GitHub Secret Scanning 标记），确保公开仓库无凭据泄漏。

### 清理
- 移除运行时产物（`__pycache__`、`*.pyc`、`*.bak`），保持开源仓库干净。
