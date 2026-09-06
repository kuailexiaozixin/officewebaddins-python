# 05 · agent 执行与环境

本文件说明运行本技能所需的 Python 环境与如何驱动各脚本。无官方对应内容，纯技能本地化。

## 一、环境搭建

```bash
# 1. 建虚拟环境（Python 3.11+）
python -m venv .venv
.venv/Scripts/python.exe -m pip install --upgrade pip
.venv/Scripts/python.exe -m pip install python-fasthtml uvicorn cryptography httpx

# 注意：PyPI 发行包名是 python-fasthtml（导入名仍为 fasthtml）。
# 写 `pip install fasthtml` 会报 404（PyPI 上没有名为 fasthtml 的发行包）。

# 2. 开发启动后端（HTTPS，端口 3141）
cd src
PORT=3141 python server_runner.py
```

## 二、脚本驱动速查

| 目的 | 命令（在 add-in 项目根） |
|---|---|
| 起 HTTPS 开发服务 | `cd src && PORT=3141 python server_runner.py` |
| 健康检查 / HTTP 冒烟 | `python scripts/smoke_test.py`（按脚本参数） |
| 校验清单良构 | `python scripts/validate_manifest.py --manifest src/manifest.xml --expect-port 3141` |
| 真实 Office 断言门禁 | `python scripts/verify_office_host.py --app-module app --src-dir src --manifest src/manifest.xml` |
| 注册 / 卸载侧载 | `python scripts/sideload.py` / `python scripts/sideload.py --uninstall` |
| 打包 EXE | `python scripts/build_exe.py --entry src/server_runner.py --manifest src/manifest.xml --name X` |
| 证书装信任库（管理员一次） | `python -c "from cert_manager import ensure_certs, install_cert_to_trust_store; k,c=ensure_certs(); install_cert_to_trust_store(c)"` |

## 二·五、侧载机制与 sideload 容器（Ribbon 命令渲染的关键）

**为什么需要容器**：`WEF\Developer` 注册表只负责让「我的加载项」能看到本加载项；但**带 Ribbon 命令的加载项，命令只会在宿主通过 sideload 容器文件打开时激活注册**。
普通启动 EXCEL.EXE 等只加载任务窗格、不渲染命令（CustomTab/OfficeTab 均如此；真机对照验证，见 `docs/troubleshooting.md` 第十一章）。

**容器是什么**：一个 .xlsx（内含 `xl/webextensions/webextension.xml`），其中 `store="developer" storeType="Registry"` + manifest `<Id>` 指向注册表；宿主打开容器时按 Id 激活加载项（含命令）。

**生成与使用**：

```python
# assets/sideload_container.py（复制到 src/，与 installer.py 同级）
from sideload_container import create_sideload_container
container = create_sideload_container("manifest.xml", out_dir)  # -> Office add-in <GUID>.xlsx
# 用容器启动宿主（installer.launch_host 已内置此逻辑）：
# subprocess.Popen([r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE", str(container)])
```

**验证**：容器结构与 office-addin-debugging 生成物逐文件一致（唯一注意点：`we:reference id` 不带花括号、`webextension id` 带花括号）。

## 三、Python 版本注意

- `cryptography` 的较新版本要求 **Python 3.11+**；用 3.13 也没问题（本机即 3.13.14）。
- `build_exe`（PyInstaller）冻结时，建议在**与目标用户相同架构**的 Windows 上打包。

## 四、本文件边界（不写什么）

- 不重写官方 Python 安装教程。
- 证书信任 / 回环豁免的「为什么」见 `03`；验证协议语义见 `04`。
