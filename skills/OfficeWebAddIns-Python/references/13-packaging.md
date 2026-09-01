# 13 · 把 OfficeWebAddIns-Python 项目打包成单个 EXE

目标：产出一个用户双击就能运行的 `.exe`。它生成证书、注册加载项、启动本地 HTTPS
服务器、打开 Office 宿主。用户不需要装 Python 或 Node.js。

## 依赖

```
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

## 项目结构（从零路径，无需前端构建）

```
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

## 构建

从零路径（无 webroot，最常见；FastHTML 默认）：

```
python scripts/build_exe.py --entry src/main.py --manifest manifest.xml --name MyAddin
```

换框架时声明 `--framework`（决定 PyInstaller 收集哪些子模块），`--entry` 指向你的启动器：

```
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

```
python scripts/build_exe.py --entry src/main.py --webroot webroot --manifest manifest.xml --name MyAddin
```

等价原始命令（FastHTML 从零路径）：

```
PyInstaller --onefile --console --noupx --name MyAddin \
  --collect-submodules fasthtml --hidden-import cryptography --hidden-import requests \
  --add-data "manifest.xml;." src/main.py
```

> 框架无关时，`--collect-submodules` 由 `--framework` 自动决定（fasthtml / flask / fastapi /
> django）；如需补充其他子模块，继续追加 `--hidden-import`。

## 隐藏终端窗口（最终分发建议）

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

## 随包附交付说明（最终分发）

把 `references/14-delivery-template.md` 复制填好，和 EXE 一起发给用户，告诉用户产物在哪、怎么用、
怎么退出、怎么排错（用户无需懂技术）。交付说明模板的字段填法见该文件自身。

## 坑（已在真实构建中验证）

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
   证书）放在 `sys.executable` 旁边。

## 验证清单

自动化跑法：
- ASGI 快捷（FastHTML/FastAPI）：`python scripts/smoke_test.py --app-module app --manifest manifest.xml`
- 框架无关（推荐，任何框架）：`python scripts/smoke_test.py --entry src/server_runner.py --manifest manifest.xml`

会一次性完成下列检查并生成 `test-result.json`（测试报告）；`build_exe.py` 打包前默认也会跑它。

- `/api/health` → 200
- `/taskpane` → 200（任务窗格 HTML，需含 office.js 的 script 引用）
- manifest 校验通过（resid 全匹配、地址都是 https、主机是本机回环）
- 注册表 `HKCU\Software\Microsoft\Office\16.0\WEF\Developer\{GUID}` 指向被复制的 manifest
- （仅预构建前端）`/assets/...` 等静态资源可访问
