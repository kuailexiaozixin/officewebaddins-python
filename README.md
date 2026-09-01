# OfficeWebAddIns-Python

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![skills.sh](https://skills.sh/b/kuailexiaozixin/officewebaddins-python)](https://skills.sh/kuailexiaozixin/officewebaddins-python)

**用 Python 从零开发 Office Web 加载项（Excel / Word / PowerPoint / Outlook / OneNote / Visio），并打包成单个 Windows EXE** 的全生命周期 Agent Skill。无需 Node.js / Electron / 云服务器 / 应用商店。

> **Agent Skill 是什么？** Skill 是「指令 + 脚本 + 资源」的文件夹，AI Agent 会动态发现并加载它，以在特定任务上表现得更好。本仓库遵循 [Agent Skills 开放标准](https://agentskills.io)——**一次编写，处处使用**，可被 Claude、灵犀、Codex 等支持该标准的助手直接读取。

---

## 这是什么

本技能为 AI Agent 提供一套**标准化、可复现**的 Office 加载项开发流程：

- **Python 起本地 HTTPS 服务**：后端用任意 Python 框架（FastHTML 默认，Flask/FastAPI/Django/Streamlit/http.server 均可），`webroot/` 前端只跑在 Office 内置浏览器 WebView2 里，用 Office.js 读写文档
- **全宿主覆盖**：Excel、Word、PowerPoint、Outlook、OneNote、Visio
- **从简到全**：最简任务窗格 → 带 Ribbon 命令、事件、对话框、单点登录的大型加载项
- **强制门禁体系**：S0 任务规划（不可跳过）+ S1→S8 八步流程 + S7 七道质量门禁（冒烟 / 契约校验 / 宿主验证 / Ribbon 验证 / COM 断言 / 截图留证 / 本机排障）
- **单 EXE 交付**：打包后用户端双击即用，无需安装 Python / Node
- **两个已验证示例**：`examples/Pi4Word`（Word 最简任务窗格）、`examples/PiForExcel`（Excel 大型加载项：Ribbon + 事件 + 多页面）

配套的完整参考应用：[VizExcel](https://github.com/kuailexiaozixin/viz-excel)——用本技能产出的 Excel 可视化加载项（类 Power BI，Python 后端 + 140 个 Ribbon 命令 + 自定义图标）。

## 快速开始

```bash
# 安装技能（支持锁定版本）
gh skill install kuailexiaozixin/officewebaddins-python
# 或锁定版本
gh skill install kuailexiaozixin/officewebaddins-python OfficeWebAddIns-Python --pin v0.1.0
```

安装后，对任意 AI Agent 说「**用 Python 从零做一个 Office 加载项**」即可触发。

## 目录结构

```
officewebaddins-python/
└── skills/
    └── OfficeWebAddIns-Python/   # 技能本体（Agent 读取入口）
        ├── SKILL.md              # 主指令：认知地图 + 门禁 + 官方文档索引
        ├── docs/                 # 已验证实现契约 / 知识索引 / 审计 / 排障
        ├── references/           # 16 个权威流程节点（S1→S8 逐阶段）
        ├── scripts/              # 冒烟 / 清单校验 / 宿主与 Ribbon 验证 / 图标尺寸核验
        ├── assets/               # 脚手架模板（后端、清单、安装器、卸载器）
        └── examples/             # Pi4Word / PiForExcel 两个已验证示例
```

## 文档导航

| 文档 | 说明 |
|---|---|
| `skills/OfficeWebAddIns-Python/SKILL.md` | 总入口：认知地图、强制门禁、官方文档索引、常见坑 |
| `skills/OfficeWebAddIns-Python/docs/01-template-verified-implementation-contract.md` | 已验证实现契约（目录结构唯一真相源） |
| `skills/OfficeWebAddIns-Python/docs/troubleshooting.md` | 16 章排障手册（含 sideload 容器、Ribbon 图标 no-store 占位根因等真机实证） |
| `skills/OfficeWebAddIns-Python/references/00-reading-order-and-authority.md` | 阅读顺序与权威性 |
| `skills/OfficeWebAddIns-Python/references/15-debug-discipline.md` | 复现→定位→修复→回归→沉淀闭环 |

## 参考实现

- [**VizExcel**](https://github.com/kuailexiaozixin/viz-excel)：Excel 可视化加载项参考应用——任务窗格 + 140 个 Ribbon 命令、Python 后端、自定义图标、一键演示与插入

## 路线图与审计

- `docs/03-skill-audit-and-roadmap.md`：问题记录、审计与后续路线

## 安全

- 本技能会调用系统命令（证书信任、环回豁免、加载项注册、PyInstaller 打包）与启动 Office 宿主，属于技能功能的正常行为
- 详见 [SECURITY.md](SECURITY.md)

## 许可证

[MIT](LICENSE) © 2026 kuailexiaozixin
