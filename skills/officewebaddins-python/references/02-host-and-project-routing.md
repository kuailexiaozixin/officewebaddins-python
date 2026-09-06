# 02 · 宿主与项目路由（仅技能工作流决策）

本文件只处理**技能自身工作流**里的路由决策（选哪个模板、新建/改/调试/发布各走哪步）。它**不重写**官方「如何指定宿主 / 要求集」的内容——那部分以官方文档索引为准。

## 一、选模板起步

| 后端形态 | 用哪个资产 | 何时 |
|---|---|---|
| 最简 FastHTML 任务窗格 | `assets/from_scratch_app.py` | 绝大多数情况（默认） |
| Flask | `assets/backend_flask.py` | 你更熟 Flask |
| FastAPI | `assets/backend_fastapi.py` | 需要异步 / OpenAPI |
| Django | `assets/backend_django_snippet.py`（片段，非完整脚手架） | 已有 Django 项目要挂加载项 |
| 纯 `http.server` | `assets/backend_http_server.py` | 极简 / 教学 |
| Streamlit | 不在默认 `--framework` 集合，需 `--entry` 指定启动器 | 数据应用 |

## 二、意图路由

| 意图 | 走工作流哪步 | 要点 |
|---|---|---|
| 从零新建 | S1→S2→S3→S4→S5→S6→S7→S8 | 全走 |
| 给现有加载项加 Python 后端 | 直接 S2（后端）+ S5（HTTPS） | 前端 / 清单可能已存在 |
| 只调试渲染 | S5→S6→S7 | 不动后端逻辑 |
| 发布 / 分发 | S8 | 打包 EXE，随附 `17-delivery-template.md` |
| 转现有网页为加载项 | S2（包一层 FastHTML 服务）+ S3（改 SourceLocation） | 复用原前端，只换承载 |

## 三、单清单 vs 多清单（跨宿主）

- **单清单多宿主**：manifest `<Hosts>` 含多个 `<Host>`，前端用 `Office.context.host` 分支。适合「同一个助手」跨 Excel/Word/PPT。
- **多清单**：每个宿主一个 manifest（如 `excel/manifest.xml`、`word/manifest.xml`）。适合宿主差异大、要分别上架 / 分发。

## 四、本文件边界（不写什么）

- 不重写「`<Requirements>` 要求集 / 如何为某宿主开清单」——官方文档索引权威。
- 不在此列 Office.js 对象模型细节（官方索引覆盖）。
