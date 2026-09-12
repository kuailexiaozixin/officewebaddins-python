# 变更记录

## 1.0.0 (2026-09-12)

### 新增
- **本仓库改为扁平结构开源**：将已安装技能完整自研内容（`SKILL.md` + `docs/` + `references/` + `scripts/` + `assets/` + `examples/viz-excel/` + `fasthtml-support/`）以根目录结构发布。
- **原创示例**：`examples/viz-excel`（类 Power BI 的 Excel 可视化加载项，功能区分组 + 每个命令独立图标 + 门禁体系）。
- **开源引用改为 README 占位**：`examples/PiForExcel/`、`examples/Pi4Word/`、`Office-Add-in-samples/`、`office-js-docs-pr-main/`、`office-js-docs-reference-main/` 均来自各自的 GitHub 开源仓库，版权归原作者/微软所有，不再随仓库分发完整文件，仅以 README 占位指向来源仓库链接。

### 安全
- 剔除示例中所有敏感文件：证书私钥（`*.pem`/`*.key`）、会话密钥（`*.sesskey`）、OAuth 登录 bundle（`provider-login-*.js`，曾被 GitHub Secret Scanning 标记），确保公开仓库无凭据泄漏。

### 清理
- 移除运行时产物（`__pycache__`、`*.pyc`、`*.bak`），保持开源仓库干净。
