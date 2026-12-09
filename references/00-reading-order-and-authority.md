# 00 · 阅读顺序与证据权威（总路由）

本文件是 `references/` 的总路由与证据裁决中枢。任何 agent 或人来用本技能前，先读本文件，再决定读谁、冲突听谁的。

## 一、阅读顺序

1. `SKILL.md` —— 九步工作流脊柱（S0 规划 + S1–S9，唯一主干，步骤自包含）。
2. 本文件 `00` —— 决定下一步读哪个 references 文件、冲突如何裁决。
3. `examples/ReadMe.md` —— 全部案例总览与逐案研读（范式内参照 Pi4Word/PiForExcel/viz-excel + AI Agent 对照 hermes-for-excel/hermes-office/office-agents）。
4. 按需读本目录专用文件（`01` 需求发现、`02` 宿主与项目路由、`03` 蓝图设计与 Python 基线、`04` 后端 HTTPS API 契约、`05` Agent 执行与 venv、`06` Office 对象模型、`07` Ribbon 与任务窗格生命周期、`08` Ribbon 与跨宿主入口模式、`09` WebView2 操作、`10` 路径契约（冻结开发机）、`11` 自动化验证协议、`12` 交付清单、`13` 打包、`14` 交付模板、`15` 调试纪律）。
5. `SKILL.md` 末尾「官方文档索引」—— 主机 API、清单、命令、事件、对话框、SSO、测试、发布 的**权威**去处。

## 二、证据等级（从高到低）

写入本技能任何结论时，必须标注其证据等级：

1. **verified-host**：在真实宿主（Excel/Word/PowerPoint/Outlook/OneNote/Visio）里经 `scripts/verify_office_host.py` 实测回读的断言（服务端访问日志命中 SourceLocation，或在可交互桌面下 CDP 断言 `window.Office` 已加载、按钮可点）。
2. **verified-project**：在真实项目里跑通 `build_exe` 且真实 Office 渲染成功的记录（落于 `examples/verified-*.json`）。
3. **template-only**：来自技能模板 / 本目录契约，结构正确但未经真机回读。
4. **official-doc**：指向 Microsoft Learn 官方文档索引的条目。本技能**不重写**，只做路由指针。
5. **inferred-transfer**：从其他宿主 / 项目类比推断，必须显式标注「未实测」。

## 三、冲突裁决

- 高等级证据覆盖低等级。
- 在「主机 API / 清单 / 命令 / 事件 / 对话框 / SSO / 测试 / 发布」主题上，`official-doc`（官方文档索引）**永远权威**；本 `references/` 只覆盖官方索引**未含**的、技能本地化 / Python / EXE 独有内容。
- 若本目录某文件与 `SKILL.md` 工作流步骤冲突，以 `SKILL.md` 工作流步骤为准（它是主干）；冲突请提 issue 修正本目录。

## 四、能力矩阵（技能能交付什么）

| 宿主 | 任务窗格 | 功能区命令 | 自定义函数 | 对话框 | SSO | 事件 |
|---|---|---|---|---|---|---|
| Excel | ✅ | ✅ | ✅（放 `<AllFormFactors>`） | ✅ | ✅ | ✅ |
| Word | ✅ | ✅ | — | ✅ | ✅ | ✅ |
| PowerPoint | ✅ | ✅ | — | ✅ | ✅ | ✅ |
| Outlook | ✅ | ✅ | — | ✅ | ✅ | ✅ |
| OneNote | ✅ | ✅ | — | ✅ | — | — |
| Visio | ✅ | ✅ | — | ✅ | — | — |

## 五、本文件边界（不写什么）

- 不重写任何官方 API 写法。
- 不重复 `SKILL.md` 的工作流步骤（步骤正文以 `SKILL.md` 为准）。
- 不在此列具体代码；代码见 `assets/` 与 `scripts/`。
