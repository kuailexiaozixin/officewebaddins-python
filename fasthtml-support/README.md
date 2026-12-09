# fasthtml-support

> `OfficeWebAddIns-Python` 技能的 **FastHTML 后端支撑库**（S2 后端默认框架）。

提供 FastHTML 后端开发所需的官方上下文、FastAPI 差异对照、无头 HTML 质检脚本与测试/质量门禁，供 Agent 在编写 Office 加载项 Python 后端时使用。

---

## 这是什么

- **权威文档 HARD-GATE**：`references/fasthtml-refs/fasthtml-llms-ctx.txt`（约 1 万行官方上下文）为写码前必读
- **FastAPI 差异对照**：`references/12-fasthtml-fastapi.md`
- **GenUI 超媒体参考**：`references/fasthtml-refs/genui-hypermedia-reference.md`
- **无头 UI 质检**：`scripts/ui_audit.py`（设计质量审计）+ `scripts/ui_headless_verify.py`（功能结构验证）
- **测试与质量门禁**：`references/09-Check&Test&Debug/`（Check/Test/Debug 三层）
- **架构设计参考**：`references/architecture/`（18 章）

> **边界**：本包只做 FastHTML 后端与界面层支撑，不含桌面应用壳、不打包桌面 EXE。Office 加载项的任务窗格前端运行在宿主 WebView2 内（见根 `SKILL.md` 架构铁律 1）。

---

## 使用方式（给 Agent）

1. **读入口**：`SKILL.md` 定义完整工作流（①→⑨）与铁律。
2. **写 FastHTML 代码前**：必读 `references/fasthtml-refs/fasthtml-llms-ctx.txt`（HARD-GATE），注意与 FastAPI 的语法差异。
3. **后端骨架**：复制根技能 `assets/app_template.py` 到 `src/app.py`，`uv add` 补依赖。
4. **开发迭代**：FastHTML 路由 + HTMX 交互，参照 `references/architecture/` 分层。
5. **质量门禁**：pytest 全绿 + `ui_audit.py` + `ui_headless_verify.py` + 路由链路校验。

---

## 目录结构

```
fasthtml-support/
├── SKILL.md              # 技能主入口（工作流 + 铁律）
├── CHANGELOG.md          # 版本变更记录
├── README.md             # 本文件
├── references/           # 深度参考（需求、模块设计、架构、UI、环境、测试）
│   ├── fasthtml-refs/    # FastHTML 官方上下文转档（写码前必读）
│   ├── architecture/     # 架构设计参考（18 章）
│   └── 09-Check&Test&Debug/  # 质量门禁（Check/Test/Debug 三层）
├── templates/            # 界面原型模板
├── scripts/              # 质检、路由校验、环境脚本
└── docs/                 # 交付清单、术语表、排障
```

---

## 第三方内容与合规

`references/fasthtml-refs/` 下的官方上下文转档来自 FastHTML 官方文档；其余参考文档为本技能自建。

---

## 许可证

[MIT](LICENSE)
