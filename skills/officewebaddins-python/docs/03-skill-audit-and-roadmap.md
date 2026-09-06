# 03 · OfficeWebAddIns-Python 技能 · 问题复盘 / 缺陷审计 / 改进方案

> 生成时间：2026-08-27 晚。基于本轮长会话（技能重构 + 4 仓库 FastHTML 转换实践检验 + `.bat` 闪退/卸载失败排查）的真实经过，并**实际读取技能当前文件**核实，而非仅凭记忆。
>
> **维护更新（2026-08-31）**：新增 #12 问题记录（Ribbon 命令图标 no-store 占位根因，VizExcel 要求2），对应修复已落地：`NoCacheStaticMiddleware` 图标保留可缓存、新增 `scripts/check_icon_sizes.py` 与 S7 图标验证三件套、SKILL 常见坑#11 + troubleshooting 第十六章固化。
>
> 结论先行：绝大多数代码 bug 已修复并通过端到端实测，但技能存在**结构性缺陷**（多副本无单一事实源、门禁覆盖不全、文档仍偏胖），会让同类 bug 反复出现。本报告给出按优先级排序的改进方案。

---

## 一、问题总览（按发现顺序，含根因与解决方法）

| # | 现象 | 根因 | 解决方法 | 状态 |
|---|---|---|---|---|
| 1 | 冒烟门禁跑起来秒崩 | `smoke_test.py` 的 `_stop_uvicorn` 定义无参，却被 `proc.stop()` 当方法调用（传入 self）→ `TypeError` | 改为 `def _stop_uvicorn(self)`，用 `proc.stop()` 调 | 已修（实测通过） |
| 2 | 任务窗格与静态资源 404，前端出不来 | `app_template.py`（后端模板）`fast_app()` 无条件注入 catch-all 静态路由 `/{fname:path}.{ext:static}`，抢在末尾 `StaticFiles` 前，把 webroot 请求指向默认 `./static` | 创建 app 后移除该 catch-all，统一由末尾 `StaticFiles` 挂载托管 webroot/ | 已修 |
| 3 | 非 Excel 宿主启动错程序（Word/PPT 失效） | `installer.py` 解析 manifest 未去 XML 注释，注释里示例 `<Host Name="..."/>` 被误匹配成宿主 | 解析前 `re.sub(r"<!--.*?-->", "", text, flags=DOTALL)` | 已修 |
| 4 | 全新环境 `pip install -r requirements.txt` 直接失败（"装不上"） | `requirements.txt` 写 `fasthtml==0.14.12`，但 PyPI 发行包名是 `python-fasthtml`（导入名才是 `fasthtml`） | 8 个 requirements.txt 改为 `python-fasthtml==0.14.12`；`pip install --dry-run` 验证可解析 | 已修 |
| 5 | 冻结 EXE 启动超时、宿主不打开 | `main.py` 就绪探针探 `GET /`，webroot 无 index.html → 404，`urllib` 抛 `HTTPError` 判未就绪 → 永不超时 → `launch_host()` 不触发 | 探针改 `GET /api/health`；捕获 `HTTPError` 时视为就绪（服务器已监听） | 已修（9 个 main.py 全 patch） |
| 6 | 重建时预构建门禁直接失败：`No module named 'app'` | `smoke_test.py` ASGI 路径 `importlib.import_module("app")` 未把 `src/` 加入 `sys.path` | 加 `--src-dir`（默认 `src`），ASGI 路径前把 `src/` 入 `sys.path`；`build_exe.py` 调用补传 | 已修 |
| 7 | 交付物根目录缺 `启动.bat`/`卸载.bat` | 脚本只存在技能目录，从未复制到实践项目 | 生成 6 个 CRLF `.bat`（4 实践 + assets 启动/卸载），统一 `dir /b dist\*.exe` 自动定位 EXE | 已修 |
| 8 | 双击 `.bat` 窗口一闪即关（闪退） | bat 写死 `python src/main.py`，`python` 不在 PATH 时窗口秒关且无日志 | bat 优先自包含 `dist/*.exe`；`errorlevel 1` 与 `卸载.bat` 末尾 `pause` 保留窗口 | 已修（CRLF 校验通过） |
| 9 | `卸载.bat` 跑完加载项仍残留（**卸载失败首要根因**） | `main.py` 路由 `"--uninstall" in sys.argv` 后**未从 sys.argv 摘除** → 转发给 `uninstall.main()` 的 argparse 报 `unrecognized arguments: --uninstall` → `exit 2`，卸载逻辑根本没执行 | 转发前 `sys.argv = [a for a in sys.argv if a != "--uninstall"]` | 已修（5 个 main.py） |
| 10 | 卸载失败次因：注册表值/复制目录删错 | `uninstall.py` 冻结模式 `get_base_dir()` 返 `dist/`，manifest 被 `build_exe` 打进 `_MEIPASS` → 读不到 → GUID/名称回退错值 | 加 `is_frozen()`/`_manifest_path()`（冻结优先 `_MEIPASS`）/`_cert_candidates()`（取 EXE 同级 `certs/`） | 已修（5 个 uninstall.py） |
| 11 | **改版后 Ribbon 命令全不渲染（P14 回归，会话25 真机根因）** | 新增图表的 `Label` 资源误放 `bt:LongStrings`（应 `bt:ShortStrings`）；本地 schema 校验发现不了，仅运行时日志暴露 → Office 拒绝解析命令集，整个 CustomTab 不渲染 | ① `validate_manifest.py` 新增**资源表分区校验**（Label/Title 必须 ShortStrings、LongStrings 不得含 `_Label`）；② SKILL 常见坑第9条 + troubleshooting 第十四章固化；③ 修复 manifest 后真机 UIA passed=true | 已修（2026-08-30） |
| 12 | **Ribbon 命令图标全占位/高度一致，但任务窗格图标正常（2026-08-31 会话，VizExcel 要求2 真机根因）** | 后端静态中间件对所有静态资源强制 `no-store`（含 `/assets/` 图标）；Office 图标加载器对「不可缓存」的图标即使 200 也拒用下载结果，改渲染内置蓝色六边形占位 | ① `NoCacheStaticMiddleware` 改为仅对 `/css/`、`/js/` 强制 no-store，图标保留 ETag 协商缓存；② 沉淀：SKILL 常见坑第11条 + troubleshooting 第十六章 + 新增 `scripts/check_icon_sizes.py`（尺寸核验）+ UA 日志判定 + 像素指纹验收三件套；③ 修复后 12 命令按钮像素指纹唯一零重复 + 截图 p67 | 已修（2026-08-31） |

**流程/事故类（非代码 bug，但消耗了大量排错）：**

- **Hermes 重建竞态**：并行跑「verify_frozen + 两仓 build_exe」时旧 EXE 占 3141 端口并锁 EXE 文件 → 两仓打包失败。解决：停任务 + 杀占端口进程 + 重跑。结论：纯并发争用，代码本身正确。
- **examples 陈旧旧架构**：原 `examples/` 是旧架构（src 只有 app.py+server_runner.py、无 webroot、README 写错）。解决：改名 `examples_archive_20260827` 备份，再从 `D:\office-addin-practice` 同步统一架构 + 重写 README。
- **references 未编号/断链**：`16-packaging.md`/`17-delivery-template.md` 未编号排在末尾，且 `11-ribbon-and-cross-host-entry-patterns.md` 文件名实际含 `-patterns`。解决：编号 `10-`/`12-`、重排索引、修断链。
- **SKILL.md 膨胀**：原文档冗长、重复。解决：瘦身为地图索引（加「资源（产物）」列、长块外移 references、删重复「常见坑」）。

---

## 二、根因归类：为什么这些 bug 会反复出现

1. **多副本、无单一事实源（最深层根因）**
   同一套源码在 3 个地方各存一份：`assets/`（技能源）、`examples/*/src/`（4 份）、`D:\office-addin-practice\*`（4 份）。任何修复都要手动同步 9+ 份，漏一处就复发。bug #5/#9/#10 正是这样：在 assets+实践项目修好，examples 却带着旧代码（见第三节 D1）。

2. **冻结（PyInstaller onefile）路径语义不对称**
   `installer.py` 的 `get_base_dir()` 冻结时返 `_MEIPASS`（正确），而 `uninstall.py` 的 `get_base_dir()` 冻结时返 `dist/`（错误）。两模块对"冻结模式下文件在哪"的约定不一致 → 卸载读不到 manifest（bug #10）。证书 `cert_manager.get_cert_dir()` 冻结时返 EXE 同级（正确，因为运行时可写）。三处约定各写各的，没有统一契约。

3. **门禁覆盖不全**
   只有 `smoke_test` 的 health+taskpane 双 200 门禁。卸载路径（`--uninstall`）、`pip install` 可装性、冻结 EXE 真实卸载，全未被任何自动化 gate 覆盖。bug #4（装不上）、bug #9/#10（卸载失败）都是靠人工 PowerShell 实测才发现。

4. **交付物脚本缺位 + 换行规则**
   `.bat` 长期没进交付物（bug #7），且 Windows `.bat` 必须 CRLF 这条硬规则此前没固化进生成流程。

5. **文档偏胖**
   SKILL.md 虽经瘦身，实测仍 661 行 / 98KB，每个会话都全量加载，既费上下文又易让 LLM 失焦；且"常见坑"段去重后仍保留。

---

## 三、技能当前真实状态核查（本次实际读取）

**已修复且验证无误（好消息）：**
- `scripts/smoke_test.py`：`_stop_uvicorn(self)` 已修正，ASGI 关闭正常。
- `scripts/build_exe.py`：含 `--src-dir` 转发 + 交付物缺 `.bat` 告警 + `--add-data manifest.xml;.` 把 manifest 打进 `_MEIPASS` + `--paths src --paths scripts`。
- `scripts/cert_manager.py`：冻结模式 `get_cert_dir()` 返 `EXE.parent/certs`（可写，非 `_MEIPASS`），证书运行时生成正确。
- `assets/uninstall.py` 与 `assets/main.py`：`_manifest_path()` + `sys.argv` 摘除均已落地。
- `examples/*/src/`：4 份 uninstall.py 均含 `_manifest_path`（def+call 计 2），4 份 main.py 均含 `sys.argv` 摘除（计 1）——与 assets 同步，无漂移。
- `examples/*/scripts/sideload.py`：与 `scripts/sideload.py` 一致。
- `references/12-delivery-checklist.md`：第 11 项已含「启动/卸载脚本随交付物」。

**仍存在的真实缺陷（新发现，部分为实证）：**

- **D1（实证，严重）：`examples/*/scripts/build_exe.py` 与 `smoke_test.py` 已与 `assets/scripts` 漂移。**
  `diff` 显示 examples 版少了 6–7 行：缺 `--src-dir` 转发（build_exe）、缺 `--src-dir` 参数与 `sys.path.insert(src)`（smoke_test）、缺交付物告警。后果：若用 examples 自带的 `scripts/build_exe.py` 打包，会复现 bug #6——`smoke_test` 因 `src/` 不在 `sys.path` 报 `No module named 'app'` → 门禁失败 → 打包中断。即 examples 作为"已验证模板"其内部脚本是坏的。
- **D2（文档/事实不一致，轻）：** `examples/HermesForExcel` 根目录实际含 `启动.bat`/`卸载.bat`（来自早前 18-.bat 批量生成），但 SKILL.md / 08 未说明 examples 自带 `.bat`，仅说"交付时由 assets 复制"，易混淆。
- **D3（文档体量，中）：** `SKILL.md` 仍 661 行 / 98KB，未达"地图索引"目标；每次会话全量加载费上下文、易失焦。
- **D4（门禁缺口，中）：** 无卸载自动化门禁。`--uninstall` 路径从未被任何 gate 覆盖，本次卸载 bug 全靠人工实测发现。
- **D5（门禁缺口，轻）：** `requirements.txt` 未被任何门禁验证可安装（bug #4 只在全新 venv 才暴露）。
- **D6（维护风险，轻）：** `scripts/verify_office_host.py` 达 53KB，默认关闭、未经本次门禁，体量过大、潜在 bug 难排查。
- **D7（结构根因，严重）：** `assets/` + `examples/*/` + `office-addin-practice/*` 三套副本无自动同步机制——这是 #5/#9/#10 复发的结构性根因，D1 是其最新表现。

---

## 四、改进方案（按优先级排序，待你确认后实施）

### P0 · 防复发 / 正确性（建议立即做）

- **A. 建立单一事实源 + 同步脚本（根治 D7/D1）**
  `src/`（main/installer/uninstall/cert_manager/app）与 `scripts/`（build_exe/smoke_test/...）只在 `assets/` 维护**一份**。新增 `scripts/sync_template.py`：把 `assets/src/*`、`assets/*.bat`、`scripts/*` 复制到 4 个 `examples/*` 与（可选）实践项目；并加一个"一致性自检"——`diff` 比对 examples 与 assets，不一致则红字告警。**任何改 src/scripts 的修复，跑一次 sync 即全树同步，杜绝漏改。**
- **B. 补卸载自动化门禁（根治 D4，直接防 #9/#10 复发）**
  `smoke_test.py` 增 `--uninstall` 模式：以 `sys.frozen` 模拟或子进程跑 `dist/X.exe --uninstall --what-if`，断言能解析出正确 GUID/名称（非 `OfficeAddin`）、`exit 0`；可选真实 `--uninstall` 断言注册表值消失。`build_exe.py` 在冻结打包完成后追加一次 `dist/X.exe --uninstall --what-if` 门禁。
- **C. 立即修 D1 漂移（实证缺陷）**
  把 `assets/scripts/build_exe.py`、`assets/scripts/smoke_test.py` 同步到 4 个 `examples/*/scripts/`（共 8 文件），消除 examples 自带脚本的 bug #6 复发风险。

### P1 · 健壮性 / 体验

- **D. requirements.txt 门禁（防 #4 复发）**：`build_exe.py` 或独立 `check_env.py` 跑 `python -m pip install --dry-run -r requirements.txt`，失败则红字阻断。
- **E. 冻结 EXE 端到端门禁**：`build_exe` 产出后跑一次 `dist/X.exe` + 探针双 200（已有），并可选复用 `verify_office_host.py` 做真实宿主断言（提供 `--e2e`，默认关，避免无头环境误拦）。
- **F. `.bat` 健壮性**：`卸载.bat` 在 `dist/*.exe` 不存在时明确提示"请先 build"，python 回退分支末尾也 `pause`，避免静默闪退。

### P2 · 文档 / 长期

- **G. SKILL.md 继续瘦身（治 D3）**：把"工作流 8 步"里的代码/XML 示例外移到 `references/`（如 `01-template-verified-implementation-contract.md` 已承载模板契约），SKILL.md 只留决策表 + 指针；目标压到 < 30KB。
- **H. references 维护**：补 `03-skill-audit-and-roadmap.md`（即本文件）入资源索引；在索引顶部统一说明编号边界（为何 00–15 后跳到 22：15/22 为技能原创综合，其余与官方重叠）。
- **I. 固化"三态路径契约"参考（治根因 2）**：新增 `references/三态路径约定.md`，明确冻结/开发两种模式下 `get_base_dir()`、`_manifest_path()`、`get_cert_dir()` 的返回契约与优先级，并要求 installer/uninstall/cert_manager 三处**共用同一组函数**（或从 cert_manager 导出），禁止各写各的，从根上消除 #10 类不对称。

---

## 五、建议落地顺序

1. **先做 C**（实证、5 分钟、消除 examples 当前打包断点）。
2. **再做 A+B**（结构性根治，避免下次再花半天排同名 bug）。
3. 然后 D/E/F（门禁加固）。
4. 最后 G/H/I（文档瘦身与契约沉淀）。

> 注：A/B/C/D/E/F 都会改动技能 `assets/`、`scripts/`、`examples/`、新增 `references/`，属"大范围实施"，按你的硬性规则需先确认范围与方向再动手。本报告仅作方案，等你点头即按上述顺序执行并逐项跑门禁（语法/单测/模块链接/端点/回归/冒烟）后以绿勾交付。