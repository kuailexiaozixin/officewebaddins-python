# 上游同步日志

> 由 `scripts/sync_upstream.py` 自动追加。每行为一次实际替换：日期、source id、旧/新 pinned_sha、仓库与 ref、文件数、本地目录与备份路径。

- 2026-12-09 `manifest`: 建立上游快照台账（5 路）。`office-add-in-samples` 基线锁定到 `b4dbd9d4`（经 README 与 Samples 文件 blob 校验）；其余 4 路基线锁定到各自 main HEAD 并抽样校验一致。本条为台账初始化，未替换任何上游目录。
- 2026-12-09 `manifest`: 扩展台账——新增 git 源 `word-markdown-conversion`（`b4dbd9d` 校验后锁定 `c40b15c746df`，38 个上游原文与 master HEAD 逐字节匹配，`preserve` 保留本地运行链）；新增 managed 段 3 路（`pi4word`/`piforexcel` 本技能模板产物、`hermes-for-excel` Anthropic 独立构建，均为 SHA256 基线校验，不联网替换）；新增 launchers 段 4 个案例，含 python/node 两套模板。本条为台账扩展与一键脚本机制落地，未替换任何上游目录。
- 2026-12-09 `launchers`: 由 `scripts/sync_upstream.py --launchers` 从模板生成 2 个一键脚本——`examples/hermes-for-excel/启动.bat`、`examples/hermes-for-excel/卸载.bat`（node 型：npm 起 bridge :8799 + sideload / 撤销侧载 + 停进程）。其余 6 个脚本经校验为模板最新产物，未改动。hermes 原土耳其语 `install/` 脚本保留。
- 2026-12-09 `manifest`: 对齐 xlwings/fastapi/fasthtml-desktop 范式，新增统一入口 `--ensure`（git 同步 + 占位补全 + 一键脚本一条龙，幂等），SKILL.md 正文第 0 节列为「首次安装必做」。修正 `pi4word`/`piforexcel` 启动.bat 的 integrity 基线（上一轮 auto_venv 升级后未同步，导致 `--check` 误报）。
- 2026-12-09 `manifest`: 移除 git 源 `word-markdown-conversion`——它与 bundle 供给目标同名，git 同步先把目录补成上游纯前端 38 文件会令 provision 误判为已完整、跳过运行链补全（实测复现：补全后缺 src/main.py/manifest.xml）。Word 案例统一由 `assets/bundles` 供给完整 47 文件运行链；`sources` 由 6 路复为 5 路。
- 2026-12-09 `script`: 修复 Windows MAX_PATH(260) 限制——`extract_tarball`/`apply_keep`/`verify_stage` 的逐文件读写改用 `\\?\` 长路径前缀；`verify_stage` 的 missing 判定改为按 tree 逐条 exists 检查（rglob 会漏超长路径）。全新安装场景下 5 路 git 源（含深层路径的 office-add-in-samples/docs-reference）实测可完整解包替换。
- 2026-12-09 `sources`: 纳入 `viz-excel`（`kuailexiaozixin/viz-excel@main`，HEAD `2da22c0`）。逐文件比对：本地与独立仓库 522 个同名文件全部逐字节一致（核心运行链 src/webroot/manifest 完全相同）；差异仅本地多 64 个 scripts/ 调试脚本、上游多 23 个 data/ 示例数据与元文件。用 `preserve` 保留本地独有文件，同步从上游补入 data/。`tmustier/pi-for-excel` 经比对与 viz-excel 为两个不同项目（1029 vs 545 文件，仅 5 同名且内容全不同），未纳入。同日修复 `run_launchers` 在 `--only <git源>` 时对无 launcher 的源报错的问题（strict 参数）。仓库 examples/ 收敛为仅 ReadMe.md + 各案例占位 README。
- 2026-12-09 `launchers`: 补齐第 6 个一键脚本案例 `hermes-office`（`hermes-office` 型模板：先检测外部 Hermes API Server :8642 并提示 ~/.hermes/.env 配置，再起 Caddy 后端 :8643 + `excel/` npm start :3000 侧载；卸载撤销侧载并停 :8643/:3000）。修正机制隐患：`office-agents`、`hermes-office` 两个 git 源加 `preserve=[启动.bat,卸载.bat]`，避免 git 整体替换时删掉 launchers 生成的一键脚本（实测真实 tarball 同步后脚本保留）。仓库 examples 遵约定仍只放占位 README，脚本由 --ensure 现场生成。
