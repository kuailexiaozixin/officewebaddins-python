# 变更记录

## 0.1.0 (2026-09-01)

### 新增
- **首个开源发布**：OfficeWebAddIns-Python 技能完整开源。
  - 用 Python 从零开发 Office Web 加载项（Excel/Word/PowerPoint/Outlook/OneNote/Visio 全宿主），打包成单个 Windows EXE。
  - 强制门禁体系：S0 任务规划 + S1→S8 八步流程 + S7 七道质量门禁（冒烟/契约校验/宿主验证/Ribbon 验证/COM 断言/截图留证/本机排障）。
  - `references/` 16 个权威流程节点；`docs/` 已验证实现契约、知识索引、审计与排障手册；`assets/` 脚手架模板；`examples/` Pi4Word + PiForExcel 两个已验证示例。
  - `scripts/` 含 validate_manifest、verify_office_host、verify_ribbon、verify_excel_com、check_icon_sizes 等验证工具。

### 清理
- 移除仓库内的运行时产物（.venv、__pycache__、日志、备份、会话凭证），保持开源仓库干净。
- 本会话沉淀经验：Ribbon 命令图标响应 `no-store` 导致 Office 拒用已下载图标（功能区全占位）的根因与修复，已固化进常见坑 #11 与 troubleshooting 第十六章。
