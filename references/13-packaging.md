# 13 · 把 OfficeWebAddIns-Python 项目打包成单个 EXE（PyInstaller 深度指南）

> **本步骤对应根 SKILL.md S9（打包发布）**。目标：产出一个用户双击就能运行的 `.exe`——它生成证书、注册加载项、启动本地 HTTPS 服务器、打开 Office 宿主。用户不需要装 Python 或 Node.js。
>
> **文档范围**：本文档 = OfficeWebAddIns 打包实操 + **PyInstaller 通用方法论**（合并自原 `packaging/` 系列文档，来源为 fasthtml-desktop / python-dev 两技能的实战经验，已清洗 pywebview 相关内容）。官方发布模型（云托管/商店）仅对照，见 SKILL.md S9 官方支撑。

---

## 0. 何时打包与交付原则（PyInstaller 是交付的强制通道）

**触发场景**：用户要求"发给别人用 / 双击运行 / 做成软件 / 生成 exe"→ 进入交付模式，**必须用 PyInstaller 打包**，而不是给源码 + 启动脚本。

**强制规则**：
- **禁止**用 `.bat` / `.cmd` 调 `python xxx.py` 冒充"已发布的软件"交付给普通用户；
- **禁止**把"Python 源码 + 启动脚本"当作完成交付（Windows 平台）；
- 打包动作由 AI 发起并执行，**不是**只生成命令让用户自己跑；
- 需要隐藏终端时用 `--windowed` 产物，**不是**留一个黑框命令行启动器；
- 打包后必须检查产物存在，并至少做一次启动级冒烟验证（见第 6 节）。

**模式选择经验**：
| 场景 | 模式 | 说明 |
|---|---|---|
| 本技能默认 | `--onefile` | 单文件自包含，用户拿到即可运行；启动稍慢（解压到临时目录） |
| 启动速度优先 / 资源多 | `--onedir` | 目录内含 `_internal/`；**分发时整个目录都要给**，漏掉 `_internal/` 即崩溃 |
| 开发阶段 | `--console` | 终端显示启动日志与访问地址 |
| 最终分发 | `--windowed` | 无黑色终端；日志改走文件（见第 3 节） |

---

## 1. 依赖与最小构建环境（体积控制 + 环境劫持坑）

```text
python-fasthtml>=0.14.0
uvicorn[standard]
requests
cryptography
python-multipart
pyinstaller        # 仅构建时需要
```

创建 venv，`pip install -r requirements.txt`，再 `pip install pyinstaller`。

> 后端框架**不限**：上面是 FastHTML 默认路径的依赖；换 Flask 就装 `flask`，换 FastAPI 装
> `fastapi`，换 Django 装 `django`。通用启动器 `assets/server_runner.py` 还需要 `asgiref`
> （WSGI 框架包装用）。框架无关的门禁/打包命令见下文「构建」。

### 最小 venv 策略（体积从 154 MB 降到 16 MB）

PyInstaller 会扫描**当前环境所有可导入包**——系统环境若装了 torch/scipy 等会被递归打进去。正确做法：

```bash
python -m venv .build-venv
.build-venv\Scripts\pip install -r requirements.txt pyinstaller
.build-venv\Scripts\python scripts/build_exe.py --entry src/main.py --manifest manifest.xml --name MyAddin
rmdir /s /q .build-venv
```

| 方式 | 体积 | 问题 |
|---|---|---|
| 系统环境直接打包 | 可到 150+ MB | 含 torch/PySide6/scipy 等无关包 |
| 最小 venv 打包 | ~20 MB | 仅含实际依赖 |

### ⚠ 环境变量劫持与标准库 DLL（办公智能体宿主必查）

在自带 Python / conda 的受限宿主（如办公智能体）里打包时，宿主会向每条命令注入环境变量，把 `uv` / Python **静默劫持**到宿主自己的 Python，导致打包产物漏收标准库 DLL、双击崩溃：

```
ImportError: DLL load failed while importing _ctypes: 找不到指定的模块。
```

| 变量 | 被劫持的后果 |
|---|---|
| `UV_PYTHON` | 无视 `.python-version` / `--python` 完整路径，强制用宿主 Python |
| `PYTHONHOME` | 即便写死 `python.exe` 绝对路径，也加载宿主标准库 |
| `CONDA_PREFIX` / `CONDA_DEFAULT_ENV` / `CONDA_PYTHON_EXE` | conda 环境激活残留，同上 |

**关键认知**：写 uv / python 的**绝对路径挡不住这两个元凶**（`UV_PYTHON` 是 uv 读的环境变量；`PYTHONHOME` 是解释器启动时读的）。构建脚本开头必须清除：

```python
for _v in ("UV_PYTHON", "PYTHONHOME", "CONDA_PREFIX", "CONDA_DEFAULT_ENV", "CONDA_PYTHON_EXE"):
    os.environ.pop(_v, None)
```

（`scripts/build_exe.py` 已内置此清理。）unset 是进程级安全操作，只影响当前脚本及子进程，不回写宿主。

**标准库 DLL 命名**：conda 版 Python 的 `_ctypes` 依赖叫 `ffi-8.dll`（`Library/bin`）；官方 / uv 独立 Python 叫 `libffi-8.dll`（`DLLs/`）。PyInstaller 只认标准布局——用 uv 独立 Python（并清除 `UV_PYTHON`）即可自动正确收集，无需手动 `--add-binary`。排查口诀：打包后 EXE 双击报 `DLL load failed` → 先查构建输出是否被宿主劫持（`env | grep -iE "UV_PYTHON|PYTHONHOME"`），再确认 `.venv/pyvenv.cfg` 的 `home` 未指向宿主 Python。

---

## 2. 项目结构（从零路径，无需前端构建）

```text
project/
├── src/
│   ├── app.py            # 后端（按框架选模板：from_scratch_app.py / backend_fastapi.py /
│   │                     #   backend_flask.py / 或 Django 极简片段；满足通用契约即可）
│   ├── server_runner.py  # 通用 HTTPS 启动器（导入 app，uvicorn 起 HTTPS；Flask/Django 自动包装）
│   └── (backend_http_server.py 等自带启动逻辑的模板可放这里直接 python 跑)
├── cert_manager.py   # 复制 scripts/cert_manager.py
├── sideload.py       # 复制 scripts/sideload.py
├── main.py           # 入口：证书 → 注册加载项 → 启动 server_runner → 打开宿主（可选，可省）
├── manifest.xml      # 复制 assets/manifest.xml（SourceLocation 已指向 /taskpane）
└── requirements.txt
```

> 从零路径不需要 `webroot/`：任务窗格 HTML 由 `app.py` 的 `/taskpane` 路由直接返回。
> 只有当你用的是"预构建前端"（`assets/app_template.py` + 现成的 `webroot/` 静态文件）
> 时才需要 `webroot/`。
> `main.py` 是「证书→注册→起服务→开宿主」的总入口，可选；框架无关时可直接用
> `assets/server_runner.py` 起服务（它只负责 HTTPS 起服务，不含注册/开宿主，注册用 sideload.py）。

## main.py（入口）骨架

```python
import os, sys, threading
import uvicorn
from app import app                        # from_scratch_app.py 里的 FastHTML 实例
from cert_manager import ensure_certs, install_cert_to_trust_store, add_loopback_exemption
from sideload import install_addin

PORT = int(os.environ.get("PORT", "3141"))
HOST = os.environ.get("HOST", "127.0.0.1")

def run_server():
    key, cert = ensure_certs()
    uvicorn.run(app, host=HOST, port=PORT, ssl_keyfile=str(key), ssl_certfile=str(cert))

def main():
    ensure_certs()
    install_cert_to_trust_store(cert_path)   # 需管理员；否则警告
    add_loopback_exemption()                  # 需管理员；否则警告
    install_addin()                           # 写 WEF\Developer 注册表
    threading.Thread(target=run_server, daemon=True).start()
    # 等待服务器起来，再启动 EXCEL.EXE；保持主线程存活
```

加 `PI_NO_EXCEL=1` 环境变量，方便冒烟测试时不要自动打开 Office。

---

## 3. 构建命令与参数详解

从零路径（无 webroot，最常见；FastHTML 默认）：

```text
python scripts/build_exe.py --entry src/main.py --manifest manifest.xml --name MyAddin
```

换框架时声明 `--framework`（决定 PyInstaller 收集哪些子模块），`--entry` 指向你的启动器：

```text
# Flask
python scripts/build_exe.py --framework flask --entry src/server_runner.py --manifest manifest.xml --name MyAddin
# FastAPI
python scripts/build_exe.py --framework fastapi --entry src/server_runner.py --manifest manifest.xml --name MyAddin
# Django
python scripts/build_exe.py --framework django --entry src/server_runner.py --manifest manifest.xml --name MyAddin
# 标准库 http.server（自带启动逻辑，不走 server_runner）
python scripts/build_exe.py --entry assets/backend_http_server.py --manifest manifest.xml --name MyAddin

# socket（更底层，模板自带启动逻辑，不走 server_runner）
python scripts/build_exe.py --entry src/app.py --manifest manifest.xml --name MyAddin

# Streamlit（不在默认 --framework 集合）
# 先以 `streamlit run` 起 HTTPS，再把启动器指向其地址再打包；门禁用 --no-check 或自定义探针
python scripts/build_exe.py --entry <你的 streamlit 启动器> --manifest manifest.xml --name MyAddin
```

预构建前端路径（有 webroot）：

```text
python scripts/build_exe.py --entry src/main.py --webroot webroot --manifest manifest.xml --name MyAddin
```

等价原始命令（FastHTML 从零路径）：

```text
PyInstaller --onefile --console --noupx --name MyAddin \
  --collect-submodules fasthtml --hidden-import cryptography --hidden-import requests \
  --add-data "manifest.xml;." src/main.py
```

> 框架无关时，`--collect-submodules` 由 `--framework` 自动决定（fasthtml / flask / fastapi /
> django）；如需补充其他子模块，继续追加 `--hidden-import`。

### 参数说明表

| 参数 | 作用 |
|---|---|
| `--onefile` | 单文件 EXE（本技能默认；`--onedir` 仅启动速度优先时用） |
| `--console` / `--windowed` | 显示/隐藏终端（开发用 console，分发用 windowed） |
| `--collect-submodules <pkg>` | 收集包的全部子模块（fasthtml 等小纯 Python 包用；**大包勿用**，见第 8 节） |
| `--hidden-import <mod>` | 补 PyInstaller 静态分析漏扫的模块（本技能需 `cryptography`、`requests`） |
| `--add-data "src;dst"` | 打包数据/代码文件（注意：**值内分号是 Windows 分隔符**；路径含空格见第 4 节） |
| `--exclude-module <mod>` | 排除模块减小体积（**绝不排除 pip / wheel / setuptools**） |
| `--noupx` | 禁用 UPX 压缩（**必加**：杀毒误报高、对 Python 收益有限） |
| `--icon <ico>` | 设置 EXE 图标（见第 5 节） |
| `--version-file <txt>` | 注入 Windows 版本信息（见第 5 节） |
| `--clean --noconfirm` | 清理缓存 + 免确认（CI 必加） |

### 隐藏终端窗口（最终分发建议）

- 开发阶段用默认 `--console`，方便看启动日志和访问地址。
- 交付给用户时加 `--windowed`，EXE 运行不再弹出黑色终端窗口。等价命令：
  `PyInstaller --onefile --windowed --noupx ...`
- 隐藏终端后 `print` 输出看不到，因此请在 `main.py` 里把日志写入文件，例如：

  ```python
  import logging
  from pathlib import Path
  log_dir = Path.home() / "AppData" / "Local" / "MyAddin"
  log_dir.mkdir(parents=True, exist_ok=True)
  logging.basicConfig(filename=log_dir / "app.log", level=logging.INFO,
                      format="%(asctime)s %(levelname)s %(message)s")
  # 之后用 logging.info(...) 代替 print(...)
  ```

> 注意：本技能**不提供**"登录自启"计划任务——那会在用户不知情时后台常驻进程，属于流氓行为。
> 加载项使用前由用户手动双击 EXE 启动即可；开发阶段保持 `--console` 看日志，分发时再加
> `--windowed` 隐藏终端。

---

## 4. 路径适配（sys.frozen / _MEIPASS，打包后第一坑）

打包后 `__file__` 指向临时解压目录 `_MEIxxxx`，所有基于 `Path(__file__)` 的路径计算都会错。

> **口诀：只读找 `sys._MEIPASS`，要写找 `sys.executable.parent`。**
> 把 DB / 日志 / 下载写进 `_MEIPASS` 会触发 `sqlite3.OperationalError: unable to open database file`，且关闭程序即丢失（`_MEIPASS` 是 onefile 解压的临时目录，**只读**）。

```python
if getattr(sys, 'frozen', False):
    # 只读资源基目录（onefile: _MEIPASS 临时目录）
    RESOURCE_DIR = Path(sys._MEIPASS)
    # 可写数据基目录（EXE 同级目录，onefile 下 _MEIPASS 只读，必须写这里）
    DATA_DIR = Path(sys.executable).parent
else:
    RESOURCE_DIR = Path(__file__).parent
    DATA_DIR = Path(__file__).parent

# 可写数据一律用 DATA_DIR：证书、日志、配置
# 只读资源用 RESOURCE_DIR：manifest.xml、webroot 静态文件
```

本技能 `main.py` 的证书/日志按此分支处理；`references/10`（冻结/开发三态路径）是本规则的专项文档。

### 路径含空格 / 特殊字符

Windows 用户名或安装路径含空格（如 `C:\Users\John Doe\`）时，PyInstaller 的 `--add-data` 在 Git Bash 中可能**静默失效**（打包后 EXE 报 `ModuleNotFoundError: No module named 'app'`）。处理：
- **方案 A（推荐）**：在 CMD / PowerShell 中执行打包（`build_exe.py` 是 Python 驱动，天然规避）；
- **方案 B**：用 Python `subprocess` 调用 PyInstaller（`build_exe.py` 即此做法）；
- **路径含中文 / `&` / `(` `)` / `#` / `%` 等**：可能报 `Fatal error: Cannot get executable path`——项目路径只用英文/数字/下划线/连字符，或用 `--workpath/--distpath/--specpath` 指向纯英文临时目录。

### 元数据依赖包（copy_metadata）

某些包**仅含元数据不含模块代码**（PyInstaller 不会自动收集），运行时 `importlib.metadata.version()` 抛 `PackageNotFoundError`。处理：在 `pyinstaller_hooks/` 下放同名 hook：

```python
# pyinstaller_hooks/hook-<pkg>.py
from PyInstaller.utils.hooks import copy_metadata
datas = copy_metadata("<pkg>")
```

判断哪些包需要：遍历 `importlib.metadata.distributions()`，`dist_dir.rglob('*.py')` 为空的就是纯元数据包。

---

## 5. 元数据与外观（版本信息 / 图标 / 排除策略）

### version_info.txt（Windows 文件属性）

右键 EXE → 属性 → 详细信息可见。格式是 PyInstaller 专用的 `VSVersionInfo`（非 JSON/YAML），必需字段：`CompanyName`、`FileDescription`、`FileVersion`、`InternalName`、`LegalCopyright`、`OriginalFilename`、`ProductName`、`ProductVersion`。生成模板：

```bash
python -m PyInstaller.utils.cli.grab_version > version_info.txt   # 或从已有 EXE 提取
python -m PyInstaller --onefile --version-file version_info.txt src/main.py
```

### build_info.json（程序内部构建元数据）

打包前动态生成并打进静态资源，应用启动时读取显示在"关于"页：字段 `version` / `build_datetime` / `build_platform` / `python_version`。生成后用 `--add-data "src/config/build_info.json;config"` 打包，运行时从 `RESOURCE_DIR/config/` 读取。

### EXE 图标（--icon）

- 格式 `.ico`，推荐含 16/32/48/64/128/256 多尺寸（高 DPI）；
- PNG 转 ICO（需 Pillow）：`img.save(path, format='ICO', sizes=[...])`；
- 图标路径用正斜杠；`assets/icon.ico` 不存在时 PyInstaller 用默认 Python 图标。

### excludes 排除策略

- **绝不排除 `pip` / `wheel` / `setuptools`**（排除后元数据读取失败、`PackageNotFoundError`）；
- 可安全排除：`unittest`（~1.5MB）、`tkinter`（~3MB）、`pydoc`、`test`（~5MB）、`distutils`、`email`、`xmlrpc`、`pdb`、`inspect`（按项目是否用到）。

---

## 6. 冒烟验证（打包后 EXE 级，严禁让用户代为测试）

`build_exe.py` 打包前自动跑门禁（`scripts/smoke_test.py`，见下方"验证清单"）；**打包后**还要对 **EXE 产物本身**做一次启动级冒烟：

1. 启动 `dist/<Name>.exe`（可设 `PI_NO_EXCEL=1` 不自动开 Office）；
2. 等待服务就绪：轮询 `https://127.0.0.1:3141/api/health` 直到 200（或进程退出）；
3. 若进程提前退出：抓 stderr 前 2000 字符（这是"依赖缺失 / 漏扫"的第一手证据）；
4. 验证注册表 `WEF\Developer\{GUID}` 与容器文件生成；
5. 结束时 `taskkill /F /T /PID <pid>` 清理，防止残留进程占用 3141 端口。

> 构建在 Agent / 编排环境里**必须带大超时或后台运行**：PyInstaller 常 >120s，务必 `timeout=600` 或 `run_in_background`；失败即拆步（先建目录 → 再逐文件 → 再单独打包），每步独立定位。

---

## 7. 排障对照表

### 构建期错误

| 症状 | 根因 | 修复 |
|---|---|---|
| `Fatal error: Cannot get executable path` | 路径含中文/`&`/括号等特殊字符 | 项目与输出路径只用英文数字下划线 |
| `Failed to execute script 'main'` | 入口导入失败/资源缺失 | 带终端运行看 traceback；`--add-data` 检查 |
| `ModuleNotFoundError: No module named 'xxx'` | PyInstaller 漏扫 | 加 `--hidden-import xxx`（或 `--collect-submodules`） |
| `makespec options not valid when a .spec file is given` | 传 `.spec` 时还带 CLI 打包参数 | 见第 8 节：`.spec` 驱动时 CLI 只留 `--clean --noconfirm --workpath --distpath` |
| 打包后 `DLL load failed` | 宿主环境变量劫持 / conda 标准库 DLL | 见第 1 节：清 `UV_PYTHON`/`PYTHONHOME`，用 uv 独立 Python |
| 打包体积巨大（150MB+） | 系统环境含 torch 等无关包 | 最小 venv 重建（第 1 节） |

### 运行期表现

| 症状 | 根因 | 修复 |
|---|---|---|
| 双击后无任何窗口、进程静默退出 | 依赖缺失 / 入口异常 | 开发期用 `--console` 复现，抓 stderr；`--windowed` 时看 `app.log` |
| 证书 / 回环静默失败 | 缺管理员权限 | 让用户以管理员身份运行一次；之后普通双击即可 |
| Excel 重启后才显示加载项 | `WEF\Developer` 启动时读取 | 重启宿主（见 references/09 第 4 步） |
| 服务能起但任务窗格空白 | 证书未信任 / 环回未豁免 | 见 references/09 第 2/3 步 |
| `--windowed` 下看不到任何输出 | 终端被隐藏 | 日志写文件（第 3 节），或临时改回 `--console` |

### 杀毒误报与签名

- **禁用 UPX**（`--noupx` / spec 内 `upx=False`）：杀毒误报高、对 Python 应用优化有限；
- 未签名 EXE 在部分杀软（尤其国内）会被报毒。需要正式分发时用 `signtool` 签名：
  ```bash
  signtool sign /fd SHA256 /a /tr http://timestamp.digicert.com /td SHA256 dist/MyAddin.exe
  signtool verify /pa dist/MyAddin.exe
  ```

---

## 8. 高级加固（PyInstaller 深度陷阱）

### 裁剪优于全量收集

对含大量子模块的大包（`*_cli` / `*_agent`），**不要** `--collect-submodules big_pkg`（会递归强导所有 submodule、膨胀体积甚至触发资源上限被杀）。从入口追踪 + 仅加真正用到的 `hiddenimports` + `excludes` 掉未用部分。小纯 Python 包（fasthtml）则 `collect_submodules` 安全且低成本。

### 不稳定 stdhook 覆盖法

某些标准 hook（`_pyinstaller_hooks_contrib` 中的 `hook-markdown.py` 等）会在**隔离子进程**里跑 `collect_submodules(...)`，Windows 上**间歇性崩溃**（`SubprocessDiedError: Child process died calling _is_package()`）。解法：在 `hookspath=['pyinstaller_hooks']` 指向的目录放同名 `hook-<pkg>.py` 覆盖 stdhook，改在主进程 import 后直接遍历文件系统收集子模块。

### 传 `.spec` 时 CLI flag 非法（PyInstaller 6.21.0 实测）

当构建命令传入 `.spec` 文件路径时，PyInstaller 把所有"会写进 spec 内容"的 CLI 参数当非法并**直接报错**（不是静默忽略）：`--onefile/--onedir/--windowed/--console/--add-data/--hidden-import/--collect-submodules/--noupx/--specpath` 全部被拒。**可与 `.spec` 同用的合法 CLI flag**：`--noconfirm`、`--clean`、`--workpath`、`--distpath`、`--log-level`、`--upx-dir`、`--upx-exclude`。正确做法：`.spec` 驱动构建时，命令行只保留 `--clean --noconfirm --workpath <dir> --distpath <dir> <spec>`，`onefile/console/upx/hidden-import/collect-submodules` 全部写在 spec 内。本技能默认走 CLI 直调（`build_exe.py`）不传 `.spec`，本条仅在切换 spec 驱动时适用。

---

## 9. 坑（已在真实构建中验证）

1. **从零路径不要传 `--webroot`**；只有带 `webroot` 的预构建前端才传。
   `build_exe.py` 在给出 `--webroot` 但该目录不存在时会拒绝构建，避免打出一个
   访问即崩的空壳 EXE。
2. **`StaticFiles` 阴影 `/api/*`**（仅预构建前端 / `app_template.py`）：把
   `app.mount("/", StaticFiles(...))` 放在所有 `/api` 路由**之后**，否则每个 API
   都返回 404。
3. **代理返回 `<coroutine object>`**：`async` 路由调用协程却忘了 `await`。始终
   `return await _proxy_handler(...)`。
4. **证书 / 回环静默失败**：两者都需要管理员权限。让用户把 EXE **以管理员身份运行
   一次**；之后普通双击即可，证书警告消失。
5. **`x509.IPAddress("127.0.0.1")` 报 TypeError**：传
   `ipaddress.IPv4Address("127.0.0.1")`。（`cert_manager.py` 已正确处理。）
6. **Excel 在重启后才显示加载项**：`WEF\Developer` 在 Excel 启动时读取。若 Excel
   已经开着，重启它。
7. **冻结路径混淆**：运行时打包文件在 `sys._MEIPASS` 下；可写数据（配置、生成的
   证书）放在 `sys.executable` 旁边（见第 4 节）。

## 10. 验证清单

自动化跑法：
- ASGI 快捷（FastHTML/FastAPI）：`python scripts/smoke_test.py --app-module app --manifest manifest.xml`
- 框架无关（推荐，任何框架）：`python scripts/smoke_test.py --entry src/server_runner.py --manifest manifest.xml`

会一次性完成下列检查并生成 `test-result.json`（测试报告）；`build_exe.py` 打包前默认也会跑它。

- `/api/health` → 200
- `/taskpane` → 200（任务窗格 HTML，需含 office.js 的 script 引用）
- manifest 校验通过（resid 全匹配、地址都是 https、主机是本机回环）
- 注册表 `HKCU\Software\Microsoft\Office\16.0\WEF\Developer\{GUID}` 指向被复制的 manifest
- （仅预构建前端）`/assets/...` 等静态资源可访问
- **EXE 级冒烟**（第 6 节）：产物能启动、`/api/health` 200、无残留进程

## 11. 随包附交付说明（最终分发）

把 `references/14-delivery-template.md` 复制填好，和 EXE 一起发给用户，告诉用户产物在哪、怎么用、
怎么退出、怎么排错（用户无需懂技术）。交付说明模板的字段填法见该文件自身。

> **关联文档**：`references/12-delivery-checklist.md`（交付验收清单）、`references/10`（冻结/开发三态路径）、`references/14-delivery-template.md`（用户交付说明模板）、根 SKILL.md S9。
