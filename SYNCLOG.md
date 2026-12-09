# 上游同步日志

> 由 `scripts/sync_upstream.py` 自动追加。每行为一次实际替换：日期、source id、旧/新 pinned_sha、仓库与 ref、文件数、本地目录与备份路径。

- 2026-12-09 `manifest`: 建立上游快照台账（5 路）。`office-add-in-samples` 基线锁定到 `b4dbd9d4`（经 README 与 Samples 文件 blob 校验）；其余 4 路基线锁定到各自 main HEAD 并抽样校验一致。本条为台账初始化，未替换任何上游目录。
- 2026-12-09 `manifest`: 扩展台账——新增 git 源 `word-markdown-conversion`（`b4dbd9d` 校验后锁定 `c40b15c746df`，38 个上游原文与 master HEAD 逐字节匹配，`preserve` 保留本地运行链）；新增 managed 段 3 路（`pi4word`/`piforexcel` 本技能模板产物、`hermes-for-excel` Anthropic 独立构建，均为 SHA256 基线校验，不联网替换）；新增 launchers 段 4 个案例，含 python/node 两套模板。本条为台账扩展与一键脚本机制落地，未替换任何上游目录。
- 2026-12-09 `launchers`: 由 `scripts/sync_upstream.py --launchers` 从模板生成 2 个一键脚本——`examples/hermes-for-excel/启动.bat`、`examples/hermes-for-excel/卸载.bat`（node 型：npm 起 bridge :8799 + sideload / 撤销侧载 + 停进程）。其余 6 个脚本经校验为模板最新产物，未改动。hermes 原土耳其语 `install/` 脚本保留。
