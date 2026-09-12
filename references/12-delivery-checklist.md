# 12 · 交付与验收清单

本文件是交付前的验收闸门。每一项必须给出**通过 / 失败 / 跳过**，全部通过（或无失败项）才可交付。对应 `SKILL.md` 第八步之后的分发动作。

## 一、验收清单

| # | 项 | 验证方式 | 通过标准 |
|---|---|---|---|
| 1 | 依赖安装 | `python -m venv` + `pip install -r requirements.txt` | 无报错 |
| 2 | 后端起服务 | `PORT=3141 python src/main.py` | HTTPS 监听 127.0.0.1:3141 |
| 3 | 健康检查 | `curl -k https://127.0.0.1:3141/api/health` | 返回 ok JSON |
| 4 | 清单良构 | `python scripts/validate_manifest.py --manifest src/manifest.xml --expect-port 3141` | 无 errors |
| 5 | 打包 EXE | `python scripts/build_exe.py --entry src/main.py --manifest src/manifest.xml --name X` | 产出 `dist/X.exe` |
| 6 | EXE 自启服务 | 双击 `dist/X.exe`，再 `curl -k .../api/health` | EXE 内 uvicorn 起、health ok |
| 7 | 侧载注册 | `python scripts/sideload.py`（或网络共享目录） | 注册表 / 目录出现，重启宿主可见 |
| 8 | 宿主可见 ribbon/任务窗格 | 在 Excel/Word/PPT 打开加载项 | ribbon 出现或任务窗格可开 |
| 9 | 至少一次自动化验证 | `python scripts/verify_office_host.py ...` 或 `smoke_test.py` | 无 failed（skipped 可接受） |
| 10 | 随包附交付说明 | 复制 `references/14-delivery-template.md` 与 EXE 一起发 | 终端用户有图文上手指引 |
| 11 | 启动/卸载脚本随交付物 | 项目根目录存在 `启动.bat` 与 `卸载.bat`（examples 已自带，由 `sync_template.py` 从 `assets/` 同步）；双击 `卸载.bat` 验证卸载流程跑通 | 两脚本均在根目录、卸载无报错 |
| 12 | 单一事实源自检 | 改 `assets/`/`scripts/` 后跑 `python scripts/sync_template.py --check`，退出码 0（无漂移） | 4 个 examples 与权威源字节一致 |
| 13 | 打包门禁通过 | `python scripts/build_exe.py ...` 完成：依赖 `pip install --dry-run` 无致命报错、末尾卸载门禁 `dist/X.exe --uninstall --what-if` 退出码 0 且输出不含 `OfficeAddin` | 两门禁均通过（依赖门禁为 WARN 级，不阻断） |

## 二、交付包内容

```
X-addin/
  X.exe                # 单文件，双击即用
  启动.bat             # 开发一键启动（复制 assets/启动.bat）
  卸载.bat             # 卸载启动器（复制 assets/卸载.bat）
  manifest.xml         # 若走网络共享目录分发需附带
  17-delivery-template.md # 终端用户图文上手（复制 references/14-delivery-template.md）
```

> 走 EXE 分发时，终端用户**无需装 Python / Node**；但首次需管理员装一次证书到 `LocalMachine\Root`（见 `03`）。

## 三、失败处理记录（Debug 闭环，必填）

任何一项出现**失败**时，不得跳过或标记为通过，必须按 `references/15-debug-discipline.md` 闭环处理后再重新验证：

| 失败项 | 复现（Prove-It） | 根因定位 | 修复 | 回归复测 | 沉淀 |
|---|---|---|---|---|---|
| 如：宿主可见 ribbon 失败 | 记录宿主版本/复现步骤，`verify_ribbon.py` 复跑 | 查 `docs/troubleshooting.md` 09/14 章、运行时日志 | 最小改动 | 重跑该项 + 全量验收清单 | 写入 `docs/troubleshooting.md` |

> 规则：**不允许「失败但照常交付」**；`skipped` 可在注明原因后接受，`failed` 必须闭环。每次交付前填写本表（可另存为 `docs/delivery-failures.md`）。

## 三、本文件边界（不写什么）

- 不写 AppSource / 微软应用商店发布流程——官方文档索引已覆盖，且本技能以 EXE 替代上架。
- 不在此列真机 DOM 断言细节（见 `04`）。
