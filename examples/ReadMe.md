# examples · 案例总览与逐案研读

> 本目录是技能的**案例库入口**。七个案例分三类：
>
> - **范式内案例（可直接运行样板）**——`Pi4Word/`、`PiForExcel/`、`viz-excel/`：本技能"Python 后端 + webroot 前端 + 单文件 EXE"范式的直接落地，工作流各步骤直接引用它们作参照实现（见 SKILL.md S1–S9 行内引用）。
> - **AI Agent 案例（架构对照与借鉴）**——`hermes-for-excel/`、`hermes-office/`、`office-agents/`：技术栈非本技能 Python 范式（Node bridge / Caddy + 外部 Hermes / 纯前端 TS），示范"把 LLM/Agent 接进 Office"的三种典型形态。定位是**架构对照与借鉴**，可移植其界面模式与代理设计到本技能 Python 后端，不作为可直接运行的样板。
> - **官方 API 案例（Word.js 文档处理对照）**——`Word-Add-in-MarkdownConversion/`：微软官方示例（已归档，纯前端 JS 无后端），示范用 Word.js 富文档 API 做 Markdown↔Word 双向转换，作为 S4 文档操作的 API 对照参照。
>
> 证据等级：案例自带 README/ARCHITECTURE 文档（`official-doc`）+ 与本技能步骤的对照推断（`inferred-transfer`，未实测）；可执行结论以案例仓库文档为准。

## 案例总览

| 案例 | 类别 | 技术栈 | 关键形态 | 在本技能中的角色 |
|---|---|---|---|---|
| `Pi4Word/` | 范式内 | Python(FastHTML) + Office.js | Word 最小任务窗格 | S2/S4 最小参照：后端 `src/app.py`、`webroot/taskpane.html`、最小 `manifest.xml` |
| `PiForExcel/` | 范式内 | Python(FastHTML) + Office.js | Excel 命令 + 事件 + 多页面 | 最常用参照：`manifest.xml`（功能区）、`webroot/`（landing/ui-gallery/architecture）、`src/cert_manager.py`、`src/main.py`、`scripts/`、`build_exe.py` |
| `viz-excel/` | 范式内 | Python(FastHTML) + Office.js | Excel 数据可视化（ECharts + 命令 + 一键演示） | 最接近"带业务逻辑"的成品：S4 完整业务前端参照 |
| `hermes-for-excel/` | AI Agent | Office.js + Node bridge | 单元格函数 `=HERMES.*` + 聊天面板 + 选中检测 + Watch→Automate | S2 `/api/proxy` 同构、S4 单元格函数/action 契约借鉴 |
| `hermes-office/` | AI Agent | Office.js + Caddy | 共享后端：Caddy(:8643) → Hermes API Server(:8642, OpenAI 兼容) | S5 密钥注入替代方案、S2 后端端点契约借鉴 |
| `office-agents/` | AI Agent | 纯前端 TypeScript monorepo | 浏览器内 Agent 运行时（Pi 框架）+ BYOK + 三端加载项 | S4 前端 Agent 运行时/AppAdapter 解耦、S8 bridge 活体调试借鉴 |
| `Word-Add-in-MarkdownConversion/` | 官方 API | 纯前端 JavaScript（Word.js） | Markdown↔Word 双向转换（标题/表格/列表/代码块/超链接/粗斜体） | S4 Word.js 富文档 API 对照：search 通配符、styleBuiltIn、insertTable、getHyperlinkRanges |

## 一、范式内案例（Python 后端 + 单文件 EXE）

这三个案例是 SKILL.md 九步工作流的直接落地，按步骤引用（各步骤引用点见 SKILL.md 行内说明）。

### Pi4Word —— Word 最小任务窗格

- **用途**：理解最小闭环——一个任务窗格 + 一个 Python 后端即可跑通全部流程。
- **参照点**：S2 后端 `src/app.py`（FastHTML 最小）；S4 `webroot/taskpane.html`（最小任务窗格）；S3 `manifest.xml`（最小清单）。
- **结构**：`src/app.py`、`webroot/`、`manifest.xml`、`scripts/`。

### PiForExcel —— Excel 带命令与事件

- **用途**：功能区命令 + 事件 + 多页面任务的完整样板，技能多数步骤的默认参照。
- **参照点**：S2 `src/app.py`（带更多路由，含 `/api/health`、`/api/config`、`/api/proxy`）；S3 `manifest.xml`（含功能区 `VersionOverrides`）；S4 `webroot/`（Ribbon 命令 + 事件 + 多页面 landing/ui-gallery/architecture）；S5 `src/cert_manager.py`（本地 HTTPS 证书）；S7 `src/main.py`（侧载后初始化）；S8 `scripts/`（门禁脚本）；S9 `scripts/build_exe.py`（单文件 EXE 打包）。
- **结构**：`src/`、`webroot/`、`manifest.xml`、`scripts/`、`assets/`。

### viz-excel —— Excel 数据可视化

- **用途**：带真实业务逻辑的完整前端示范（图表 + 命令 + 一键演示），是"从模板到成品"的进阶参照。
- **参照点**：S4 `webroot/`（ECharts 图表 + 命令 + 一键演示的完整业务前端）。
- **结构**：`src/`、`webroot/`、`manifest.xml`、`scripts/`。

## 二、AI Agent 案例（架构对照与借鉴）

> 三个案例的共同主题是"AI Agent（LLM）接进 Office"。与本技能范式的**分工对照**：
> 后端 = Python HTTPS（本技能）≡ Node bridge（hermes-for-excel）≡ Caddy + Hermes API Server（hermes-office）≡ 无后端/浏览器直连（office-agents）——"前端不直连模型、代理转发或 BYOK 直连"是三种形态的设计分水岭；交付上，单文件 EXE 仍是本技能独特优势（用户免装环境），AI Agent 案例默认用户自备环境。

### hermes-for-excel —— 单元格函数 + 聊天面板的完整工程

- **来源**：Anthropic（Claude 构建，MIT）。
- **是什么**：把 AI agent（或任意 LLM）带进 Excel——单元格内写 `=HERMES.SOR("…")` 触发 agent 干活，侧边栏可对话并让 agent **写单元格、建工作表、格式化区域**。
- **架构**：
  ```
  Excel (localhost proxy)  ──HTTPS──▶  Bridge (Node)  ──▶  Your LLM / Agent
    =HERMES.* functions                 /api/fn,/chat        (Hermes gateway,
    chat pane · selection · watch       + workbook actions    OpenAI, Ollama,
    settings · i18n                                           Anthropic…)
  ```
- **可借鉴设计**：
  1. **单元格函数 = 自定义函数 + 流式/缓存/下拉填充**：`addin/functions.js` + `functions.json` 实现 `=HERMES.*`（领域函数 SOR/EMSAL/TAPU/HESAP… 与通用 SINIFLA/CIKAR/OZETLE/FORMUL）。与任务窗格共存需 `<AllFormFactors>` + 共享运行时（对照 SKILL.md S4「自定义函数」）。通用四件套（分类/抽取/摘要/公式帮助）可作 Agent 型加载项的最小函数集。
  2. **结构化 action 契约**：agent 不直接拿工具写 Excel，而是返回结构化动作（写单元格/建表/格式化），**由面板代码应用**——安全边界设计（对照本技能铁律：文档变更只发生在前端）。
  3. **Live selection 检测**：`Office.context.document.addHandlerAsync(Office.EventType.DocumentSelectionChanged)` 实时显示选区并注入对话（对照 SKILL.md S4 事件处理）。
  4. **Watch → Automate**：⏺ 录用户操作 → ⏹ 由 agent 建议公式/VBA/可应用脚本——"操作日志"变"自动化建议"。
  5. **Node bridge 与本技能 `/api/proxy` 同构**：bridge 承担 TLS + 模型转发 + 与 Excel 的 push 通道（SSE）；本技能 S2 的 `/api/proxy` 是同一职责的 Python 实现（路由设计参照其 /api/fn、/chat 分离）。
- **结构**：`addin/`（functions/taskpane/commands/i18n 前端）、`bridge/`（Node bridge）、`config/`、`install/`、`docs/`、`README.md`、`README.tr.md`、`ARCHITECTURE.md`（后两者土耳其语）。

### hermes-office —— 共享后端的多 App 架构

- **来源**：tonbistudio（Hermes 官方配套）。
- **是什么**：把自托管 [Hermes agent](https://github.com/NousResearch/hermes-agent) 放进 Office——不是 Copilot，模型/技能/审批门全归自己。`excel/` 是首个完成的 App（任务窗格对话 + `=HERMES.*` 自定义函数），Word/PPT 规划中。
- **架构**：
  ```
  Office add-in ──HTTPS──▶ Caddy (:8643, TLS + 注入 key) ──▶ Hermes API Server (:8642) ──▶ your agent
  ```
- **可借鉴设计**：
  1. **共享后端一次配置、多 App 复用**：每个 App 是自包含 Office.js 加载项，共用同一后端。本技能做多宿主产品时，后端 `src/` 只起一份，manifest 分别指向同一 SourceLocation 的不同页面（对照 SKILL.md 工程目录单一结构）。
  2. **Caddy 代理 = 本技能 S5 的对照实现**：`Caddyfile.example` 完成 TLS 终止 + bearer token 注入 + CORS。本技能用 `cert_manager.py` + `/api/proxy` 达到同一目的（本地 HTTPS + 密钥不落前端）——读它确认"前端零密钥"的代理设计。
  3. **Hermes API Server = OpenAI 兼容端点 + 幂等键**：`/v1/chat/completions`（OpenAI 兼容）、`/v1/health`、`idempotency-key` 服务端去重。启示：后端对接自托管 agent 时以 OpenAI 兼容端点为目标（Ollama/vLLM/LM Studio 全线兼容），`/api/proxy` 做成透明转发即可覆盖所有模型源。
- **结构**：`excel/`（完整加载项工程：src/assets/manifest）、`Caddyfile.example`、`README.md`（共享后端配置：`API_SERVER_ENABLED`/`API_SERVER_KEY`/`API_SERVER_CORS_ORIGINS`、Caddy 步骤）。

### office-agents —— 前端承载 Agent 运行时（无后端范式）

- **来源**：hewliyang（monorepo，本地镜像）。
- **是什么**：pnpm monorepo，Excel/Word/PPT 三端加载项 + 通用聊天界面 + **浏览器内无头 Agent 运行时**。BYOK（密钥只存浏览器 localStorage，直连各模型厂商），无任何中转服务，部署在 Cloudflare Pages 静态托管（openexcel.pages.dev）。
- **包结构**（`packages/`）：`sdk`（AgentRuntime/AgentContext、工具系统、VFS+bash、IndexedDB 存储、OAuth PKCE、skills、web search、SES 沙箱）、`core`（Svelte 5 聊天 UI，暴露 AppAdapter 契约）、`bridge`（本地 HTTPS/WebSocket RPC 桥 + CLI）、`excel`/`powerpoint`/`word`（三端 AppAdapter 实现：专属工具集 + 系统提示词）。
- **Agent 框架**：基于 **Pi**（earendil-works/pi，MIT）——`pi-ai`（统一 LLM API、自动模型发现、`streamSimple` 流式）+ `pi-agent-core`（`runAgentLoop` 主循环、AgentMessage 统一消息格式、before/afterToolCall 钩子）。执行循环：用户消息 → 流式调 LLM → 工具调用/直接回复 → 执行工具（bash/read/Office.js 专属/逃逸舱口）→ toolSuccess 回传 → 循环 → agent_end。
- **可借鉴设计**：
  1. **AppAdapter 契约解耦"通用 UI"与"Office 专属能力"**：`tools`/`buildSystemPrompt`/`getDocumentId`/`getDocumentMetadata`/`onToolResult` 五钩子——三端复用同一聊天外壳。本技能 S4 前端做 Agent 型面板时照此解耦。
  2. **无后端可行的前提**：Office 加载项是纯前端 Web 应用，模型调用可从浏览器直连（BYOK）——前提是模型厂商允许浏览器 CORS。本技能默认 Python 后端 + EXE，是"免 CORS 顾虑 + 可离线 + 可加密密钥"的替代路径；两种选型的边界见总览表与选型建议。
  3. **office-bridge 调试体系（与本技能 S8 对照）**：运行中的 taskpane 通过 WebSocket 连回本地 HTTPS 服务器（localhost:4017），CLI 直接调真实 Office 进程内的工具（`office-bridge tool word get_document_text`）、`exec --code` 在 taskpane 内执行任意 JS、截图落盘、VFS 互传。与门禁的"自动化断言"互补：门禁断言"对不对"，bridge 探索"能干什么"。
  4. **浏览器内 VFS + 沙箱 shell**：SES 沙箱执行动态 JS——浏览器端跑 Agent 代码的安全兜底（对照本技能：Python 后端跑代码用子进程 + 路径白名单，见 references/05）。
- **结构**：`packages/sdk/`（无头运行时源码与 README）、`packages/bridge/`（office-bridge CLI）、`packages/excel|powerpoint|word/`（三端 AppAdapter）、`office-bridge`（二进制入口）、`AGENTS.md`、`README.md`。

## 三、官方 API 案例（Word.js 文档处理对照）

### Word-Add-in-MarkdownConversion —— Markdown↔Word 双向转换（官方）

- **来源**：微软 [OfficeDev/Word-Add-in-MarkdownConversion](https://github.com/OfficeDev/Word-Add-in-MarkdownConversion)（MIT，已归档）。已按本技能范式补齐运行链：双击 `启动.bat`（HTTPS :3142 托管 `Word-Add-in-JavaScript-MDConversionWeb/` + 注册侧载 + 自动打开 Word）；`卸载.bat` 清理 WEF 注册表/manifest/证书。
- **是什么**：Word 任务窗格加载项，实现 Markdown 文本与 Word 文档的双向转换——MD→Word 覆盖标题（`styleBuiltIn="Heading1..6"`）、表格（`insertTable` + 删原 MD 表段落）、代码块（NoSpacing + Consolas + 高亮背景）、列表（`body.lists` + 数字/项目符号样式）、超链接（`body.search` 通配符定位 → `insertHyperlink`）、粗/斜体（search `*`/`**` → `font.bold/italic`）；Word→MD 遍历段落（`styleBuiltIn`/`tableNestingLevel`）、`getHyperlinkRanges()`、`body.tables` 还原 MD 标记。
- **可借鉴设计**：
  1. **队列式转换管线**：`queueConversionOf...` 系列函数把每种 Markdown 元素的转换拆成独立小步，共享 `sharedDataObjects` 跨 `then` 回调传状态，最后统一 `context.sync`——批量文档变换的可读模式（对照 SKILL.md S4 批处理与 sync 时机）。
  2. **`body.search` 通配符定位行内格式**：`\*\*\*\*` 等通配表达式 + `matchWildcards` 拿到 Range 后逐个改字体、删标记——比逐段落手写解析更稳（S4 文本搜索/替换的官方范本）。
  3. **`styleBuiltIn` 本地化无关样式**：用内置样式名而非字面样式串，跨语言宿主可用（标题/表格/列表样式对照）。
  4. **样本数据与测试文档内置**：`SampleContent.js`（MD 样本）+ `TestWordDocument.docx`（`insertFileFromBase64` 一键插入）——加载项自带测试夹具的做法可直接搬到本技能 S7 自动化测试。
- **已知问题（官方声明，借鉴时注意）**：程序化创建的列表往返转换只保留首个（或前两个）列表；同文档反复互转后表格行会继承表头加粗；部分 API Word Online 不支持，需桌面 Word 验证。官方已归档，仅作 API 对照学习，不以它为生产起点。
- **结构**：`manifest.xml`（上游 manifest 适配：`~remoteAppUrl` → `https://127.0.0.1:3142`）、`src/`（app.py 静态托管 + main/cert_manager/installer/uninstall 安装链，与 Pi4Word/PiForExcel 同构）、`certs/`（复用 PiForExcel 已受信证书，免管理员）、`启动.bat`/`卸载.bat`、`Word-Add-in-JavaScript-MDConversion/`（上游原始 manifest）、`Word-Add-in-JavaScript-MDConversionWeb/`（`Home.js` 全部转换逻辑、`Home.html/css`、FabricUI 消息横幅、测试样本）、`TestMDDocument.md`/`TestWordDocument.docx`（转换样本）。

## 四、选型与落地建议

1. **默认路径不变**：普通业务加载项仍走本技能 Python 后端 + EXE 范式（免 CORS、可打包、密钥可控）。
2. **要做"AI 对话 + 写文档"类加载项时**：前端界面照 `hermes-for-excel`（单元格函数 + action 契约 + 选中检测），后端用本技能 `/api/proxy` 承接（Python 实现 Node bridge/Caddy 的职责）；追求"浏览器端零后端"时参考 `office-agents` 的 AppAdapter + BYOK，但要先确认目标模型厂商的浏览器 CORS 策略。
3. **多宿主复用后端**：照 `hermes-office` 的共享后端模式，一次部署多 App。

## 五、案例资源索引

| 案例 | 入口文档 | 关键目录 |
|---|---|---|
| `Pi4Word/` | `README.md` | `src/`、`webroot/`、`manifest.xml` |
| `PiForExcel/` | `README.md` | `src/`、`webroot/`、`manifest.xml`、`scripts/` |
| `viz-excel/` | `README.md` | `src/`、`webroot/`、`manifest.xml` |
| `hermes-for-excel/` | `README.md`、`ARCHITECTURE.md`（土语）、`README.tr.md` | `addin/`、`bridge/`、`config/`、`install/`、`docs/` |
| `hermes-office/` | `README.md`、`excel/README.md` | `excel/`、`Caddyfile.example` |
| `office-agents/` | `README.md`、各 `packages/*/README.md` | `packages/sdk|core|bridge|excel|powerpoint|word`、`office-bridge` |
| `Word-Add-in-MarkdownConversion/` | `README.md` | `Word-Add-in-JavaScript-MDConversion/`（manifest）、`Word-Add-in-JavaScript-MDConversionWeb/`（`Home.js` 转换逻辑）、`TestMDDocument.md`/`TestWordDocument.docx` |

> 七个案例均为开源（范式内案例为本技能自研样板；AI Agent 与官方 API 案例 MIT 为主，版权归各自权利人）。具体 API 签名与配置以案例仓库文档为准；本文件只做总览、对照与借鉴索引，不重写其细节。

---

> **仓库分发说明**：本仓库 `examples/` 下仅保留本文件与各案例目录的占位 `README.md`，**不随仓库分发完整案例源文件**。安装技能后运行 `python scripts/sync_upstream.py --ensure` 自动补全：
> - `Pi4Word`、`PiForExcel`、`Word-Add-in-MarkdownConversion`、`hermes-for-excel`：从 `assets/bundles/*.tar.gz` 解包；
> - `viz-excel`：从 git 源 `kuailexiaozixin/viz-excel` 同步（2026-12-09 纳入，与本地 522 个同名文件逐字节一致）。
> 补全后双击各案例 `启动.bat` 即完成安装（首次需管理员信任自签证书）。
