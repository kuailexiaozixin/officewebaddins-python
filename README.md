# OfficeWebAddIns-Python

用 **Python** 从零开发 **Office Web 加载项（Add-in）** 并打包成 **Windows 单文件 EXE** 的 Agent Skill。让 LLM 或开发者无需安装 Python/Node 即可在 Excel / Word / PowerPoint / Outlook / OneNote / Visio 中交付即装即用的加载项（任务窗格、功能区命令、事件、对话框、SSO）。

> 这是一份面向 **Agent（LLM 工具调用）** 的技能定义，而非普通库。SKILL.md 定义了完整的九步工作流（S1→S9）与门禁质检标准；`references/` 提供逐环节方法论，`scripts/` 提供可复用的自动化工具。

---

## 能力概览

- **Python 全栈**：前端 HTML/JS + Python 后端（FastAPI / Flask / Django 均可用），全程本地离线。
- **S0→S9 工作流**：规划 → 宿主 → 后端 → 清单 → 前端 → HTTPS → WebView2 → 侧载 → 测试 → 打包，带门禁质检。
- **单文件 EXE**：PyInstaller 将加载项打成自解压单 EXE，用户双击即用，无需 Python/Node。
- **原生功能**：任务窗格、功能区命令、自定义函数、事件、对话框、上下文选项卡、SSO。
- **自动化验证**：`scripts/` 提供清单校验、图标尺寸校验、Office COM 宿主验证、功能区验证、烟雾测试等工具。

## 目录结构

```
OfficeWebAddIns-Python/
├── SKILL.md               # 技能主定义（S0 规划 → S9 打包，含门禁）
├── manifest.json          # 统一台账（sources + managed + bundles 供给包 + launchers）
├── SYNCLOG.md             # 上游同步日志
├── docs/                  # 审计与排障文档（troubleshooting 等）
├── references/            # 逐环节方法论（00-15 篇）
├── scripts/               # 可复用自动化工具（构建/校验/COM验证/打包/上游同步）
│   ├── sync_upstream.py   # 统一同步器（--ensure★/--check/--force/--only/--tarball/--launchers/--provision/--bootstrap）
│   ├── launcher_templates/  # 一键启动·卸载脚本模板（python/node/pnpm/hermes-office 四套 *.tpl）
│   └── build_bundles.py   # 供给包构建器（生成 assets/bundles/*.tar.gz）
├── assets/                # 模板代码片段、示例清单、启动/卸载脚本
│   └── bundles/           # 4 个案例的完整可运行供给包（*.tar.gz，首次加载自动解包）
├── examples/              # 案例库：仅 ReadMe.md + 各案例占位 README（完整内容由 --ensure 补全）
├── fasthtml-support/      # 原创支撑技能：FastHTML 桌面应用开发（fasthtml-desktop）
├── Office-Add-in-samples/           # 开源引用占位（微软官方示例仓库）
├── office-js-docs-pr-main/          # 开源引用占位（微软官方文档源仓库）
└── office-js-docs-reference-main/   # 开源引用占位（微软官方 API 参考仓库）
```

## 开源引用（占位指向仓库链接，不随本仓库分发）

以下目录为**开源引用占位**，完整内容来自各自的 GitHub 开源仓库，版权归原作者所有，**不以文件形式随本仓库分发**，仅以 README 占位指向来源仓库链接：

| 目录 | 来源仓库 | 性质 |
|------|---------|------|
| `examples/PiForExcel/` | <https://github.com/tmustier/pi-for-excel> | 开源示例（本地改造，bundle 供给；与该上游非同一项目内容） |
| `examples/Pi4Word/` | <https://github.com/tmustier/pi-for-word> | 开源示例 |
| `Office-Add-in-samples/` | <https://github.com/OfficeDev/Office-Add-in-samples> | 微软官方示例仓库 |
| `office-js-docs-pr-main/` | <https://github.com/OfficeDev/office-js-docs-pr> | 微软官方文档源 |
| `office-js-docs-reference-main/` | <https://github.com/OfficeDev/office-js-docs-reference> | 微软官方 API 参考 |
| `examples/Word-Add-in-MarkdownConversion/` | <https://github.com/OfficeDev/Word-Add-in-MarkdownConversion> | 微软官方示例（已归档） |
| `examples/hermes-for-excel/` | 设计参考 <https://github.com/lEWFkRAD/hermes-excel-sidecar> | Anthropic 独立构建，非仓库快照 |
| `examples/viz-excel/` | <https://github.com/kuailexiaozixin/viz-excel> | 本技能原创旗舰案例，git 源同步（本地 522 文件逐字节一致） |

> `SKILL.md` 中引用的 `Office-Add-in-samples/Samples/...`、`office-js-docs-pr-main/docs/...`、`office-js-docs-reference-main/docs-ref-autogen/...` 等路径，均对应上述开源仓库的完整内容；若你的 Agent 需要这些本地资料，请自行 `git clone` 对应仓库，或按链接在线查阅。

## 安装后自动同步（首次安装必做）

本仓库为保持轻量，官方/开源大快照与 `examples/` 下 4 个案例在仓库里只留 README 占位。安装技能后先运行一次统一入口：

```bash
python scripts/sync_upstream.py --ensure
```

`--ensure` 与 xlwings/fastapi/fasthtml-desktop 同范式，一次自动完成三件事、全程幂等（已同步/已完整/脚本最新均跳过）：① 按 `manifest.json` 的 6 路 `sources` 检测上游 HEAD，漂移则下载固定 SHA tarball、逐文件 blob 校验后原子替换（兼容 Windows 超长路径）；② 4 个 `examples/` 占位目录从 `assets/bundles/*.tar.gz` 解包补全，`viz-excel` 由 git 源 `kuailexiaozixin/viz-excel` 同步补全；③ 生成 6 个案例的 `启动.bat`/`卸载.bat`（全部案例目录均以 `preserve` 保护脚本，git 同步不删除；卸载默认清理安装时创建的 .venv/node_modules）。**无平台级安装钩子**——靠 SKILL.md 正文第 0 节作为强制首步，加载技能的 Agent 读到即执行。只检测用 `--ensure --check`（有待处理项退出码 1）。补全后双击案例根目录 `启动.bat` 即完成证书信任 + 环回豁免 + 侧载注册 + 起服务 + 开宿主（首次需管理员信任自签证书，私钥现场生成不入库）。

`manifest.json` 是统一台账，分四段：`sources`（6 路 git 源，含 pinned SHA；新增 `kuailexiaozixin/viz-excel`，Word 案例已移除、统一由 bundle 供给）、`managed`（3 路本地改造/自研目录，SHA256 基线校验、不联网替换）、`bundles`（4 个案例供给包）、`launchers`（6 个案例的一键脚本生成规格：python/node/pnpm/hermes-office 四种类型）。

其它子命令：`--check`（全量检测，不写盘）、`--force <id>` / `--only <id>` / `--tarball <id>=<path>`（细化 git 同步）、`--provision`（仅补全）、`--launchers` / `--launcher-only <id>`（仅脚本）、`--bootstrap`（兼容旧名，= 补全 + 脚本、不含 git 同步）。每次实际替换都会原子更新 manifest 并追加 `SYNCLOG.md`。

## 快速开始

1. 将本技能安装到你的 Agent 技能目录（如 `serverdir/user_skills/OfficeWebAddIns-Python`）。
2. 参考 `SKILL.md` 的 S0 门禁流程做任务规划。
3. 按 S1→S9 逐步开发，每个阶段用 `scripts/` 中对应工具做质检（如 `validate_manifest.py`、`check_icon_sizes.py`、`verify_office_host.py`）。

## 原创示例

- `examples/viz-excel`：类 Power BI 的 Excel 可视化加载项（功能区分组 + 独立图标 + 门禁体系），含 `manifest.xml`、`src/`、`scripts/`、`webroot/`、启动/卸载脚本。

## 许可证

- 本仓库原创内容：**MIT License**（见 `LICENSE`）。
- 开源引用的微软官方与第三方资料版权归各自权利人所有，见 `THIRD_PARTY_NOTICES.md`。
