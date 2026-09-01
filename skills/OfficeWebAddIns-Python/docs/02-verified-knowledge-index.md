# 02 · 已验证知识索引

本文件登记「哪些宿主 / 场景已被机器回读验证、证据等级、记录位置」。是 `00` 证据等级制度的落地账本。当前状态：**已有 4 个真实仓库转 FastHTML 的 verified-project 实证**（见 `examples/`，均通过 `validate_manifest` + `smoke_test` 真实 HTTPS 门禁 + `build_exe` 单文件 EXE 构建，其中 HermesForExcel.exe 已真机运行验证 `/api/health` 与 `/taskpane` 双 200）。

## 一、索引表（动态维护）

| 宿主 | 场景 | 证据等级 | 验证方式 | 记录位置 |
|---|---|---|---|---|
| Excel | 任务窗格 + 写选区（Hermes for Excel） | verified-project | `validate_manifest`+`smoke_test` 真实 HTTPS 双 200 + `build_exe` 出 EXE + 真机运行 `/api/health`、`/taskpane` 双 200 | `examples/HermesForExcel/` |
| Excel | 任务窗格 + 写选区（Hermes for Office） | verified-project | 同上门禁（含 EXE 构建） | `examples/HermesForOffice/` |
| Excel | 选区读/写/加粗 + AI 接口（Pi for Excel） | verified-project | `validate_manifest`+`smoke_test` 真实 HTTPS 双 200 + `build_exe` 出 EXE | `examples/PiForExcel/` |
| Word | 读/插选区 + AI 接口（Pi4Word） | verified-project | `validate_manifest`+`smoke_test` 真实 HTTPS 双 200 + `build_exe` 出 EXE | `examples/Pi4Word/` |
| Excel | 自定义函数 `=HERMES.SOR` | template-only | 模板结构正确，未真机回读 | `11` §四 |
| PowerPoint | 插文本框 | template-only | 未实证 | 待 `examples/` |
| 跨宿主 | `Office.context.host` 分支 | template-only | 未实证 | 待 `examples/` |
| 全部 | HTTPS 自签 + 信任库 | verified-project | `cert_manager.py` 真机生成证书 + `server_runner.py` uvicorn HTTPS 起服，`smoke_test` 实测 200 | `22` + `examples/*` |
| Excel | Ribbon 命令渲染 + manifest 资源表分区（Label 必须 `bt:ShortStrings`）+ 官方 sideload 机制 | verified-project | `validate_manifest` 资源表校验 + 官方 sideload 容器真机 UIA passed=true（截图 8 组命令渲染）+ 运行时日志定位 | `docs/troubleshooting.md` 第十四章 + 参考应用仓库 `https://github.com/kuailexiaozixin/viz-excel` |
| Excel | Ribbon 命令图标唯一性 + 图标响应 `no-store` 拒用已下载图标根因 | verified-project | `check_icon_sizes.py` 423/423 尺寸核验 + UA 日志（EXCEL 主进程 420 图标全 200）+ 像素比对（内置占位差 53.7 vs 我们图标 100）+ curl 响应头锁定 no-store + 修复后 12 按钮像素指纹唯一零重复（截图 p67） | `docs/troubleshooting.md` 第十六章 + 参考应用仓库 `https://github.com/kuailexiaozixin/viz-excel` |

## 二、如何新增一条已验证记录

1. 在真实项目跑通 `build_exe` + `verify_office_host.py`（可交互桌面下 `--real-desktop` 真机回读，或无头下至少服务端日志命中 SourceLocation）。
2. 在 `examples/` 下写 `verified-<宿主>-<场景>.json`，含：manifest Id、端口、验证日期、通过的断言项、截图路径（若有）。
3. 回写本表：证据等级升 **verified-project**，记录位置指向该 json。

## 三、当前缺口（实践检验要补的）

- `examples/` 机制已建立：4 个真实仓库（hermes-for-excel / hermes-office / pi-for-excel / pi-for-word）转 FastHTML 的实证已完成，各产一条 verified-project 记录（见 `examples/`）。
- PowerPoint、跨宿主 `Office.context.host` 分支仍待 `examples/` 实证（template-only）。
- `verified-*.json` 承载机制可按需补建；当前以 `examples/` 目录 + `test-result.json` 作为机器可验证契约的物理落点（与 `00` 证据等级哲学一致）。

## 四、本文件边界（不写什么）

- 无官方对应内容（纯技能自身实证账本）。
- 不在此列验证脚本细节（见 `04`）；不列官方 API（官方索引权威）。
