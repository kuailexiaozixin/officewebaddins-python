# 10 · 冻结 / 开发 三态路径契约

> 治根因 #2：`installer` / `uninstall` / `cert_manager` 三处对「冻结（PyInstaller onefile）模式下文件在哪」的约定必须一致，否则卸载读不到 manifest（bug #10 类）。本文件是**唯一契约**，任何改路径的修改都必须对齐此处，并跑 `build_exe.py` 的卸载门禁回归。
>
> 关联：实现见 `assets/cert_manager.py`（`get_cert_dir`）、`assets/uninstall.py`（`_manifest_path` / `_cert_candidates`）、`assets/installer.py`（`get_base_dir` / `_read_manifest`）；门禁见 `scripts/build_exe.py::_gate_uninstall`。

## 一、两种运行模式

| 模式 | 判定 | 典型场景 |
|---|---|---|
| 开发模式 (dev) | `getattr(sys, "frozen", False)` 为 `False` | `python src/main.py` / `python scripts/smoke_test.py` |
| 冻结模式 (frozen) | `sys.frozen` 为真；数据解包到 `sys._MEIPASS` | 双击 `dist/X.exe` |

`build_exe.py` 用 `--add-data manifest.xml;.` 把 manifest 打进 `_MEIPASS` 根目录，用 `--add-data webroot;webroot` 把前端打进 `_MEIPASS/webroot`；运行时**可写**数据（证书、用户数据）落在 `EXE` 同级。

## 二、三个权威函数的返回契约

### 1. `_manifest_path()` —— manifest.xml 位置（**只读**资源）
- 开发：`{项目根}/manifest.xml`
- 冻结：优先 `{_MEIPASS}/manifest.xml`；回退 `{EXE 同级}/manifest.xml`（允许手工把 manifest 放 `dist/` 旁）
- 当前实现：`uninstall._manifest_path()` 已正确优先 `_MEIPASS`；`installer._read_manifest()` 经 `get_base_dir()` 读——冻结态 `installer.get_base_dir()` 也返回 `_MEIPASS`，故两者都落到 `_MEIPASS/manifest.xml`，结果一致。
- **硬规则**：找 manifest 一律走 `_manifest_path()`，禁止用 `get_base_dir() / "manifest.xml"` 直接拼（见第三节隐患）。

### 2. `get_cert_dir()` —— 证书目录（**可写**，运行时生成）
- 开发：`{项目根}/certs`
- 冻结：`{EXE 同级}/certs`（运行时可写；**绝不**写进 `_MEIPASS`，那是只读解包区）
- 当前实现：`cert_manager.get_cert_dir()`；`uninstall._cert_candidates()` 与之对称（冻结取 `EXE.parent/certs/cert.pem`，开发取 `项目根/certs/cert.pem`）。

### 3. `get_base_dir()` —— 基目录（语义必须统一）
- 当前两处**语义不一致（命名隐患）**：
  - `installer.get_base_dir()` 冻结 → `_MEIPASS`（含义：「只读打包资源在哪」）
  - `uninstall.get_base_dir()` 冻结 → `EXE 同级`（含义：「可写运行时目录在哪」）
- 两者同名但含义不同，是 bug #10 的命名根源。约定：
  - 找**只读打包资源**（manifest / webroot）→ 用 `_manifest_path()`（冻结优先 `_MEIPASS`）。
  - 找**可写运行时目录**（certs / data）→ 用 `get_cert_dir()`（冻结 = `EXE 同级`）。
  - `get_base_dir()` 仅表示「项目根 / EXE 同级」这一可写基目录；**读 manifest 不要依赖它**。

## 三、不变量（任何改动必须保持）

1. 冻结态 `_manifest_path()` 必须优先 `_MEIPASS/manifest.xml`，否则安装/卸载读不到清单 → GUID 回退 `OfficeAddin` → 插件残留（bug #10）。
2. 证书必须落在 `EXE 同级/certs`（冻结）或 `项目根/certs`（开发），**决不可**落在 `_MEIPASS`。
3. installer / uninstall / cert_manager 三处对以上位置的理解必须一致；**未来应把 `_manifest_path()` 与 `get_cert_dir()` 抽到同一模块（如 `cert_manager` 或 `paths.py`）由三方 `import`，禁止各写各的**。

## 四、回归自检

- 自动化：`build_exe.py` 打包后跑 `dist/X.exe --uninstall --what-if`，断言退出码 `0` 且输出不含 `OfficeAddin`（见 `scripts/build_exe.py::_gate_uninstall`）。
- 手动：开发态 `python src/main.py --uninstall --what-if` 与冻结态 `dist/X.exe --uninstall --what-if` 都应解析出**真实** GUID / DisplayName，而非 `OfficeAddin` 占位名。
- 同步：`assets/` 与 `examples/*/` 的 `uninstall.py` / `cert_manager.py` 由 `scripts/sync_template.py` 保证字节一致，避免三态契约在副本间漂移。
