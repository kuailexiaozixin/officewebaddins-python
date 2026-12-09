# 上游同步日志

> 由 `scripts/sync_upstream.py` 自动追加。每行为一次实际替换：日期、source id、旧/新 pinned_sha、仓库与 ref、文件数、本地目录与备份路径。

- 2026-12-09 `manifest`: 建立上游快照台账（5 路）。`office-add-in-samples` 基线锁定到 `b4dbd9d4`（经 README 与 Samples 文件 blob 校验）；其余 4 路基线锁定到各自 main HEAD 并抽样校验一致。本条为台账初始化，未替换任何上游目录。
