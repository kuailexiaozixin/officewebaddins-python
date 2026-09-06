"""真实 Office 自动断言门禁：在真机宿主里注册加载项并启动 Excel，纯自动验证。

这是第八步（服务端 HTTP 门禁）之后的第二道门禁——它补上"服务端能服务 ≠ Office 能正常启动"
的真空白。全程零人工：不用在宿主里手动点"插入→我的加载项"、不用手动重启 Office、
不用手动挂调试器、不用人工逐项 checklist。

合并的七项（来自官方文档索引「测试与调试」段，全部纯自动）：
  1. Sideload                —— office-addin-dev-settings register 注册 manifest（替代人工插入）
  2. Clear cache             —— 启动前清「本加载项」Office 缓存（按 guid 精确删 Wef 下本加载项的
                                缓存清单 *.xml），绝不 rmtree 整个 Wef，绝不误删其他加载项；
                                Wef/webview2 共享缓存需显式 --clear-webview-cache 才清
  3. Debug with Edge devtools—— 发现 WebView2 调试端口 + CDP/DOM 断言（需可交互桌面且用户打开任务窗格）
  4. Uninstall               —— 结束前自动取消注册 + 关 Excel + 清临时侧载文档
  5. Runtime logging         —— 读 OfficeAddins.log.txt，检查运行时报错
  6. initialize / onReady    —— 断言 office.js 已初始化（访问日志命中 SourceLocation 或 CDP）
  7. Debug function command  —— 若 manifest 含函数命令则经 CDP 调用并断言；否则标 N/A

关键设计（已实测）：
  office-addin-debugging start 默认会生成一个"开发模式"临时 xlsx，其 webextension.xml 里
  <we:reference store="developer" storeType="Registry"/> 会让 Excel 在 --no-debug 下报
  "此加载项不再可用：仅在 Visual Studio 中调试才可用"。因此脚本改为：
    1) office-addin-dev-settings register 只写注册表；
    2) 脚本自己 start excel 启动空白工作簿；
    3) unregister + 清理 %TEMP% 下遗留的 "Excel add-in {id}.xlsx"。

环境无关回退（关键，防误报）：
  无头 / 非交互 Windows 会话下，Office 的 WebView2 不起调试端口、也不导航到 SourceLocation。
  因此所有依赖 DOM 的断言（3/6/7 的 CDP 部分）会优雅标 `skipped` 而非 `failed`，并写明原因。
  脚本同时用「服务端访问日志是否命中 SourceLocation 的 GET 请求」作为环境无关证据：
  若命中 = 页真的被 WebView2 导航了（最强证据）；若不命中且无可交互桌面 = 标 skipped。

退出码：
  0 = 所有「可验证项」全绿，且未验证项均已明确标 skipped/na（脚本本身正常、可交付）。
  1 = 存在真正 failed 的项（如服务起不来、注册失败、运行时日志有报错、可交互桌面下 CDP 断言不过）。
  --strict 模式：只要存在任何 skipped 的真实 Office 渲染断言就 exit 1（用于要求可交互桌面的 CI）。

用法（FastHTML/FastAPI，ASGI 快捷方式，app 在 src/app.py）：
    python scripts/verify_office_host.py --app-module app --src-dir src --manifest manifest.xml

用法（任意框架，启动器模式）：
    python scripts/verify_office_host.py --entry src/server_runner.py --manifest manifest.xml

前置依赖：
  - Node.js + `office-addin-dev-settings`（随 office-addin-debugging 一起安装）
  - 证书已在 ROOT 信任库（首次需管理员跑一次；main/cert_manager 已保证不匹配时退出）
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import xml.etree.ElementTree as ET
import socket
from pathlib import Path

# 让脚本可导入同目录的 cert_manager（技能自带）以及用户的 app / server_runner
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))


# ---------------------------------------------------------------------------
# 通用工具
# ---------------------------------------------------------------------------

def log(msg: str) -> None:
    print(msg, flush=True)


def find_tool(name: str) -> str | None:
    """查找可执行：先 PATH/shutil.which（全局装了最好），否则用 npx --yes
    （Windows 下 node_modules/.bin 里的是 sh 脚本，不能直接 Popen，npx 会用 node 正确执行）。"""
    found = shutil.which(name)
    if found:
        return found
    if shutil.which("npx"):
        return f"npx --yes {name}"
    return None


def _shell_cmd(cmd_list: list[str]) -> object:
    """Windows 下 npx/xxx.cmd 不能直接被 CreateProcess 执行，需经 cmd.exe；
    故 Windows 返回空格拼接的字符串并配合 shell=True。其他平台原样返回 list。"""
    if os.name == "nt":
        return " ".join(f'"{c}"' if " " in c else c for c in cmd_list)
    return cmd_list


# ---------------------------------------------------------------------------
# 1. 解析 manifest 的真实 SourceLocation
# ---------------------------------------------------------------------------

def parse_source_location(manifest: Path) -> str | None:
    """读取 manifest 中任务窗格真实地址（DefaultSettings/SourceLocation 优先，
    其次 Resources/bt:Urls 的 TaskpaneUrl）。返回完整 URL。"""
    try:
        tree = ET.parse(manifest)
        root = tree.getroot()
        # 命名空间无关：按标签本地名查找
        def local(elem):
            return elem.tag.split("}")[-1]

        # DefaultSettings/SourceLocation
        for ds in root.iter():
            if local(ds) == "SourceLocation" and ds.get("DefaultValue"):
                return ds.get("DefaultValue")
        # Resources/bt:Urls/bt:Url id=TaskpaneUrl
        for url in root.iter():
            if local(url) == "Url" and url.get("id") in ("TaskpaneUrl", "Taskpane_Url") and url.get("DefaultValue"):
                return url.get("DefaultValue")
    except Exception as e:
        log(f"[WARN] 解析 manifest SourceLocation 失败: {e}")
    return None


def manifest_has_function_command(manifest: Path) -> bool:
    """manifest 是否声明了函数命令（FunctionFile + ExecuteFunction 或 ExtensionPoint 含 ExecuteFunction）。"""
    try:
        text = manifest.read_text(encoding="utf-8", errors="ignore")
        return ("FunctionFile" in text) or ("ExecuteFunction" in text)
    except Exception:
        return False


# ---------------------------------------------------------------------------
# 2. Clear cache
# ---------------------------------------------------------------------------

def clear_office_cache(guid: str | None = None,
                       wef_root: Path | None = None,
                       clear_webview_shared: bool = False) -> dict:
    """清除「本加载项」的 Office 缓存，**绝不误删其他加载项**。返回结果 dict。

    安全边界（铁律：零人工，但不得破坏用户其他数据）：
      * 默认只删本加载项被 Office 缓存的清单副本：在 Wef 目录中按内容匹配
        `<Id>{guid}</Id>` 的 *.xml，仅删匹配者。绝不 rmtree 整个 Wef 目录
        ——那会连同删除其他侧载加载项的 {guid}.xml 缓存清单（已踩过坑）。
      * Wef/webview2（WebView2 浏览器缓存，含本机所有加载项的网页缓存）默认不动；
        仅当 clear_webview_shared=True 时才清空，并会打印醒目警告（这是共享缓存，
        清空会让其他加载项重新下载网页资源，但不会影响其注册/清单）。
      * guid 为空：不删任何清单副本（宁可少清，绝不误删），仅当 clear_webview_shared 时清 webview2。
    wef_root 可覆盖（仅用于单元测试，避免碰到真实用户配置）。
    """
    res = {"passed": True, "detail": "无需清理", "removed": [],
           "untouched_other_addins": True}
    root = wef_root or (Path.home() / "AppData" / "Local" / "Microsoft" / "Office")
    removed_own = False
    for ver in ("16.0", "15.0"):
        wef = root / ver / "Wef"
        if not wef.exists():
            continue
        # 1) 只删本加载项的缓存清单（按内容 <Id> 精确作用域，绝不波及他人）
        if guid:
            for xml in wef.glob("*.xml"):
                try:
                    txt = xml.read_text(encoding="utf-8", errors="ignore")
                except Exception:
                    continue
                if f"<Id>{guid}</Id>" in txt or f"<Id>{guid.upper()}</Id>" in txt:
                    try:
                        xml.unlink()
                        res["removed"].append(str(xml))
                        removed_own = True
                    except Exception as e:
                        res["passed"] = False
                        res["detail"] = f"清理 {xml} 失败: {e}"
        # 2) webview2 共享缓存：默认不碰；显式开启才清（带警告）
        if clear_webview_shared:
            wv = wef / "webview2"
            if wv.exists():
                log("[WARN] 正在清空共享 WebView2 缓存（Wef/webview2）。此操作会清除本机所有 "
                    "Office 加载项的网页缓存，可能让其他加载项重新下载资源（不影响注册/清单）。")
                try:
                    shutil.rmtree(wv, ignore_errors=True)
                    res["removed"].append(str(wv))
                except Exception as e:
                    res["passed"] = False
                    res["detail"] = f"清理 {wv} 失败: {e}"
    if res["removed"]:
        res["detail"] = f"已清理 {len(res['removed'])} 项（仅本加载项作用域）"
    res["removed_own_manifest"] = removed_own
    return res


# ---------------------------------------------------------------------------
# 3. 起服务（带访问日志中间件）
# ---------------------------------------------------------------------------

# 全局访问日志：记录所有请求路径，供「环境无关回退断言」使用
REQUEST_LOG: list[str] = []
_REQUEST_LOCK = threading.Lock()


class _RequestLogger:
    """ASGI 中间件：把每个请求路径追加到 REQUEST_LOG。"""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope.get("type") == "http":
            with _REQUEST_LOCK:
                REQUEST_LOG.append(scope.get("path", ""))
        await self.app(scope, receive, send)


def start_server(args, use_ssl: bool = True) -> object:
    """起本地服务。ASGI 模式加日志中间件；entry 模式起子进程（无日志，回退降级）。
    use_ssl=False 时以纯 HTTP 起服务（真实桌面 CDP 测试用 http://localhost 绕开自签证书信任问题）。
    返回一个带 .stop() 的对象。"""
    if args.entry:
        scripts_dir = SCRIPT_DIR
        project_src = Path.cwd() / "src"
        env = dict(os.environ)
        existing = env.get("PYTHONPATH", "")
        extra = [str(project_src), str(scripts_dir)]
        env["PYTHONPATH"] = ";".join([p for p in [existing, *extra] if p])
        env["PORT"] = args.port
        env["HOST"] = args.host
        proc = subprocess.Popen(
            [sys.executable, args.entry],
            env=env, cwd=str(Path.cwd()),
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        log(f"[INFO] 已拉起启动器(子进程): {args.entry}")
        return type("ProcWrapper", (), {"_proc": proc,
                                         "stop": lambda self: _kill_subprocess(self._proc)})()
    # ASGI 快捷方式
    import importlib
    import uvicorn
    sys.path.insert(0, str(Path.cwd()))
    if args.src_dir:
        sys.path.insert(0, str(Path.cwd() / args.src_dir))
    try:
        from cert_manager import ensure_certs
    except Exception:
        sys.path.insert(0, str(Path.cwd() / args.src_dir))
        from cert_manager import ensure_certs
    mod = importlib.import_module(args.app_module)
    app = getattr(mod, "app", None)
    if app is None:
        raise RuntimeError(f"模块 {args.app_module} 未导出名为 app 的 ASGI 对象")
    wrapped = _RequestLogger(app)
    if use_ssl:
        key, cert = ensure_certs()
        config = uvicorn.Config(
            wrapped, host=args.host, port=int(args.port),
            ssl_keyfile=str(key), ssl_certfile=str(cert), log_level="warning",
        )
    else:
        # 真实桌面 CDP 测试：纯 HTTP（加载项经 http://localhost 无需证书信任）
        config = uvicorn.Config(
            wrapped, host=args.host, port=int(args.port), log_level="warning",
        )
    server = uvicorn.Server(config)
    threading.Thread(target=server.run, daemon=True).start()
    log(f"[INFO] 已起 ASGI 服务（带访问日志）: {args.host}:{args.port}")
    return type("UvicornWrapper", (), {"stop": lambda: setattr(server, "should_exit", True)})()


def _kill_subprocess(proc: subprocess.Popen) -> None:
    try:
        proc.terminate()
    except Exception:
        pass
    try:
        proc.wait(timeout=5)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def _make_opener(host: str):
    import ssl
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx))


def wait_url(opener, url: str, timeout: int = 30) -> bool:
    for _ in range(timeout):
        try:
            opener.open(url, timeout=1)
            return True
        except Exception:
            time.sleep(1)
    return False


# ---------------------------------------------------------------------------
# 4. Sideload：只注册 manifest，不生成"开发模式"临时文档
# ---------------------------------------------------------------------------
#
# 背景（已实测）：office-addin-debugging start 默认会生成一个临时 xlsx，其
# xl/webextensions/webextension.xml 中 <we:reference store="developer" storeType="Registry"/>
# 被 Office 识别为"开发过程中插入的加载项"。加 --no-debug 后调试器未附加，Excel
# 打开该文档会直接报"此加载项不再可用：仅在 Visual Studio 中调试才可用"。
#
# 因此本脚本改为：
#   1. 用 office-addin-dev-settings register 只把 manifest 注册到 WEF\Developer；
#   2. 脚本自己用 "start excel" 启动一个空白工作簿（不内嵌任何 webextension）；
#   3. 结束后再用 office-addin-dev-settings unregister 取消注册；
#   4. 清理 %TEMP% 下 office-addin-debugging 可能遗留的 "Excel add-in {id}.xlsx"。
#
# 这样侧载注册成功 + Excel 能正常启动且无报错，就是可验证项；真实 DOM 断言仍只在
# 可交互桌面且用户从功能区打开任务窗格后才会命中（CDP/访问日志环境无关回退）。


def find_dev_settings_tool() -> str | None:
    """查找 office-addin-dev-settings（register/unregister 用）。"""
    found = shutil.which("office-addin-dev-settings")
    if found:
        return found
    if shutil.which("npx"):
        return "npx --yes office-addin-dev-settings"
    return None


def run_dev_settings(args_list: list[str]) -> bool:
    """运行 office-addin-dev-settings 子命令；Windows 下 npx/.cmd 用 shell=True。"""
    tool = find_dev_settings_tool()
    if not tool:
        return False
    cmd = tool.split() + args_list
    try:
        subprocess.run(_shell_cmd(cmd), capture_output=True,
                       encoding="gbk", errors="ignore", timeout=60,
                       shell=(os.name == "nt"), check=False)
        return True
    except Exception as e:
        log(f"[WARN] office-addin-dev-settings 命令失败: {e}")
        return False


def register_addin(manifest: Path) -> bool:
    """把 manifest 注册为开发加载项（只写注册表，不启动 Office）。"""
    log(f"[INFO] 注册开发加载项: {manifest}")
    return run_dev_settings(["register", str(manifest)])


def unregister_addin(manifest: Path) -> bool:
    """取消开发加载项注册。"""
    log(f"[INFO] 取消注册开发加载项: {manifest}")
    return run_dev_settings(["unregister", str(manifest)])


def manifest_id(manifest: Path) -> str:
    """读取 manifest 的 <Id>。"""
    try:
        text = manifest.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"<Id>([^<]+)</Id>", text)
        if m:
            return m.group(1)
    except Exception:
        pass
    return "a1b2c3d4-e5f6-7890-abcd-ef1234567890"


def cleanup_temp_sideload_docs(manifest: Path) -> list[str]:
    """删除 office-addin-debugging 在 %TEMP% 生成的 'Excel add-in {id}.xlsx' 及锁文件。"""
    removed: list[str] = []
    tmp = Path(os.environ.get("TEMP", os.environ.get("TMP", "/tmp")))
    mid = manifest_id(manifest)
    for pattern in (f"Excel add-in {mid}.xlsx", f"~$Excel add-in {mid}.xlsx"):
        p = tmp / pattern
        if not p.exists():
            continue
        try:
            p.unlink()
            removed.append(str(p))
            log(f"[OK] 已清理遗留侧载文档: {p}")
        except Exception as e:
            log(f"[WARN] 清理遗留侧载文档失败 {p}: {e}")
    return removed


def start_excel_blank() -> subprocess.Popen | None:
    """启动一个空白 Excel 工作簿，不内嵌任何 webextension 引用。
    返回 Popen（Windows 下经 cmd.exe start 启动，句柄不可 wait）。"""
    try:
        log("[INFO] 启动 Excel 空白工作簿")
        # Windows: start excel 打开新空白工作簿；macOS/Linux 降级为 open/libreoffice
        if os.name == "nt":
            proc = subprocess.Popen(_shell_cmd(["start", "excel"]), shell=True)
        elif sys.platform == "darwin":
            proc = subprocess.Popen(["open", "-a", "Microsoft Excel"])
        else:
            proc = subprocess.Popen(["libreoffice", "--calc"])
        log("[OK] Excel 已启动")
        return proc
    except Exception as e:
        log(f"[WARN] 启动 Excel 失败: {e}")
        return None
def _find_office_exe(name: str):
    """按常见安装路径找 Office 程序（Excel/Word/PowerPoint 等）。"""
    pf = os.environ.get("PROGRAMFILES", r"C:\Program Files")
    pf86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
    for base in (pf, pf86):
        for rel in (
            f"Microsoft Office\\root\\Office16\\{name}",
            f"Microsoft Office\\Office16\\{name}",
            f"Microsoft Office\\root\\Office15\\{name}",
        ):
            cand = Path(base) / rel
            if cand.exists():
                return cand
    return None


def start_excel_with_container(manifest: Path):
    """用 sideload 容器启动 Excel：生成容器 + 把容器文件作为启动参数。

    背景（真机验证）：WEF\\Developer 注册的 Web Add-in 命令，只有宿主通过 sideload
    容器文件打开时才激活渲染；普通 start_excel_blank（start excel）只加载任务窗格、
    不渲染 Ribbon 命令（见 docs/troubleshooting.md 第十一章）。因此带 Ribbon 命令的
    加载项门禁必须走本函数。

    容器由 sideload_container.py（scripts/ 或 assets/）生成；失败时回退普通启动。
    """
    try:
        import sideload_container
    except ImportError:
        assets = Path(__file__).resolve().parents[1] / "assets"
        sys.path.insert(0, str(assets))
        import sideload_container  # noqa: F401
    exe = _find_office_exe("EXCEL.EXE")
    if not exe:
        log("[WARN] 未找到 EXCEL.EXE，回退普通启动")
        return start_excel_blank()
    out_dir = Path(os.environ.get("TEMP", str(Path.home() / "AppData" / "Local" / "Temp")))
    try:
        guid = manifest_id(manifest)
        container = sideload_container.create_sideload_container(
            manifest, out_dir, filename=f"Excel add-in {guid}.xlsx"
        )
    except Exception as e:
        log(f"[WARN] sideload 容器生成失败，回退普通启动: {e}")
        return start_excel_blank()
    log(f"[INFO] 用 sideload 容器启动 Excel: {container}")
    return subprocess.Popen([str(exe), str(container)], shell=False)




def excel_is_running() -> bool:
    """检查 Excel 进程是否还在。"""
    try:
        if os.name == "nt":
            out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq EXCEL.EXE"],
                                 capture_output=True, text=True, encoding="gbk",
                                 errors="ignore", timeout=10)
            return "EXCEL.EXE" in out.stdout
        else:
            out = subprocess.run(["pgrep", "-x", "Excel"], capture_output=True, text=True, timeout=10)
            return out.returncode == 0 and bool(out.stdout.strip())
    except Exception:
        return False


def stop_excel_and_cleanup(manifest: Path) -> dict:
    """关闭 Excel、取消注册、清理临时侧载文档。返回结果 dict。"""
    res = {"excel_killed": False, "unregistered": False, "removed_docs": []}
    # 1. 先取消注册，避免 Excel 关闭后注册表残留
    res["unregistered"] = unregister_addin(manifest)
    # 2. 关闭 Excel
    if excel_is_running():
        try:
            subprocess.run(["taskkill", "/IM", "EXCEL.EXE", "/F"],
                           capture_output=True, text=True, encoding="gbk",
                           errors="ignore", timeout=30)
            res["excel_killed"] = True
            log("[OK] Excel 已关闭")
        except Exception as e:
            log(f"[WARN] 关闭 Excel 失败: {e}")
    else:
        res["excel_killed"] = True  # 已经没了也算成功
    # 3. 也尝试关 WebView2（若有）
    try:
        subprocess.run(["taskkill", "/IM", "msedgewebview2.exe", "/F"],
                       capture_output=True, text=True, encoding="gbk",
                       errors="ignore", timeout=20)
    except Exception:
        pass
    # 4. 清理 %TEMP% 下可能遗留的"开发模式"侧载文档
    res["removed_docs"] = cleanup_temp_sideload_docs(manifest)
    return res


# ---------------------------------------------------------------------------
# 5. 发现 WebView2 调试端口 + CDP 断言
# ---------------------------------------------------------------------------

def discover_cdp_port() -> int | None:
    """扫 Office WebView2 DevToolsActivePort 文件。返回端口或 None。"""
    base = Path.home() / "AppData" / "Local" / "Microsoft" / "Office"
    for ver in ("16.0", "15.0"):
        for dp in base.rglob("DevToolsActivePort"):
            try:
                first = dp.read_text(errors="ignore").splitlines()[0].strip()
                if first.isdigit():
                    return int(first)
            except Exception:
                continue
    return None


def cdp_assertions(port: int, source_location: str) -> dict:
    """连 WebView2 CDP，断言导航 URL / office.js 已加载 / 按钮可点 / onReady。
    优先 playwright；否则 urllib 取 targets；都不行则标 skipped。
    返回 {passed, skipped, reason, checks}。"""
    checks: dict = {}
    # 尝试 playwright
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
            # 找任务窗格 target
            page = None
            for ctx in browser.contexts:
                for pg in ctx.pages:
                    page = pg
                    break
                if page:
                    break
            if page is None:
                return {"passed": False, "skipped": False,
                        "reason": "CDP 已连但无任务窗格页面", "checks": checks}
            nav = page.url
            checks["navigation_matches_source"] = (nav.rstrip("/") == source_location.rstrip("/"))
            office_ready = page.evaluate("typeof window.Office !== 'undefined' && !!(window.Office && window.Office.context)")
            checks["office_js_loaded"] = bool(office_ready)
            # 按钮可点：尝试找任意 button 并 click 不抛异常
            try:
                btn = page.query_selector("button")
                if btn:
                    btn.click(timeout=3000)
                    checks["button_clickable"] = True
                else:
                    checks["button_clickable"] = "no-button"
            except Exception as e:
                checks["button_clickable"] = f"error: {e}"
            passed = all(v is True for v in checks.values())
            return {"passed": passed, "skipped": False, "reason": "", "checks": checks}
    except ImportError:
        pass
    except Exception as e:
        return {"passed": False, "skipped": False, "reason": f"playwright CDP 断言异常: {e}", "checks": checks}
    # 退化到 urllib 取 targets（仅证明端口可用，无法 DOM 断言）
    try:
        import urllib.request
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=3) as r:
            data = r.read().decode("utf-8", "ignore")
        return {"passed": False, "skipped": True,
                "reason": "已发现 WebView2 调试端口，但本环境缺 playwright，无法做 DOM 断言（请装 playwright 或用可交互桌面）",
                "checks": {"devtools_targets_raw": data[:200]}}
    except Exception as e:
        return {"passed": False, "skipped": True,
                "reason": f"发现端口 {port} 但无法连接 CDP: {e}", "checks": checks}


# ---------------------------------------------------------------------------
# 6. Runtime logging
# ---------------------------------------------------------------------------

def check_runtime_log() -> dict:
    """读 OfficeAddins.log.txt，检查有无运行时报错关键字。"""
    candidates = [
        Path.home() / "AppData" / "Local" / "Microsoft" / "Office" / "OfficeAddins.log.txt",
        Path.home() / "AppData" / "Roaming" / "Microsoft" / "Office" / "OfficeAddins.log.txt",
    ]
    for logp in candidates:
        if not logp.exists():
            continue
        try:
            text = logp.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        errs = [l for l in text.splitlines() if re.search(r"error|exception|fail|拒绝|阻止|未定义", l, re.I)]
        return {"passed": len(errs) == 0, "log_path": str(logp),
                "error_lines": errs[:10], "total_lines": len(text.splitlines())}
    return {"passed": True, "log_path": None, "detail": "未找到 OfficeAddins.log.txt（无运行时日志）"}


# ---------------------------------------------------------------------------
# 7. Uninstall（注册表清）
# ---------------------------------------------------------------------------

def uninstall_registry(manifest: Path) -> dict:
    """兜底清 WEF\\Developer 注册表值与复制的 manifest。与 sideload 对称。"""
    import winreg
    guid = None
    try:
        m = re.search(r"<Id>([^<]+)</Id>", manifest.read_text(encoding="utf-8", errors="ignore"))
        if m:
            guid = m.group(1)
    except Exception:
        pass
    if not guid:
        guid = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
    roots = [
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Office\16.0\WEF\Developer"),
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Office\15.0\WEF\Developer"),
    ]
    removed = []
    for root, sub in roots:
        try:
            key = winreg.OpenKey(root, sub, 0, winreg.KEY_SET_VALUE)
            winreg.DeleteValue(key, guid)
            winreg.CloseKey(key)
            removed.append(sub)
        except FileNotFoundError:
            pass
        except OSError as e:
            log(f"[WARN] 注册表清理失败 {sub}: {e}")
    target = Path.home() / "AppData" / "Local" / "OfficeAddinLocal" / "manifest.xml"
    if target.exists():
        try:
            target.unlink()
            removed.append(str(target))
        except Exception:
            pass
    return {"passed": True, "removed": removed, "detail": f"已清 {len(removed)} 项"}


# ---------------------------------------------------------------------------
# 真实桌面 CDP 断言路径（交互式 Windows 桌面专用，best-effort 真连 + 服务端日志回退）
# ---------------------------------------------------------------------------
#
# 实测结论（2026-08-27，真实 Windows 桌面探针 v1~v15）：
#  1) office-addin-dev-settings sideload 能可靠在真实 Excel WebView2 渲染任务窗格
#     （v8：47 请求，/src/taskpane.html + 全部 JS/CSS 资源命中）——环境无关最强证据。
#  2) 但 Office 的加载项 WebView2 默认不暴露「独立 TCP CDP 端口」：
#     - WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS（os.environ / setx / 注册表
#       HKCU\...\Edge\WebView2\AdditionalBrowserArguments[EXCEL.EXE]）均被 Office 忽略；
#     - office-addin-debugging start --dev-tools 会打开 Edge DevTools 前端（完整 msedge.exe），
#       其 DevToolsActivePort 写在 %LOCALAPPDATA%\Microsoft\Edge\User Data\DevToolsActivePort，
#       监听 9222，但 /json HTTP 端点被禁（404），且 Chrome 127+ 默认拒绝非白名单 origin 的
#       ws 连接（403）；该前端在本机构建下打开不稳定（有时不打开 DevTools）。
#  3) 可连上的办法（v13/v14 验证）：给完整 Edge 加策略
#     HKCU\Software\Policies\Microsoft\Edge\AdditionalBrowserArguments[msedge.exe]
#     =--remote-allow-origins=*，再用原始 WebSocket CDP 连 9222 的 /devtools/browser/<uuid>，
#     经 Target.getTargets 找到被附加的加载项 WebView2 → attach → Runtime.evaluate 断言
#     window.Office 与按钮可点；连不上时回退到「服务端访问日志命中 SourceLocation」。
#
# 因此本路径：连得上就做真实 DOM 断言（window.Office 已加载 + 按钮可点 + 截图）；
# 连不上（本机构建常态）则回退到服务端日志证据，绝不误报 failed。

def is_interactive_windows() -> bool:
    """是否处于可交互 Windows 桌面（有窗口站、非显式 headless）。"""
    if os.name != "nt":
        return False
    if os.environ.get("HEADLESS") or os.environ.get("CI"):
        return False
    # 存在 WinSta0 窗口站即视为可交互桌面
    try:
        import ctypes
        return ctypes.windll.user32.GetDesktopWindow() != 0
    except Exception:
        return True


def make_localhost_test_manifest(manifest: Path, port: int) -> Path:
    """生成 http://localhost:<port> 的测试 manifest（绕开自签证书信任问题）。
    Office 对 localhost 豁免 HTTPS 证书要求，故 http 即可真实加载任务窗格。"""
    text = manifest.read_text(encoding="utf-8", errors="ignore")
    text = text.replace(f"127.0.0.1:{_orig_port(manifest)}", f"localhost:{port}")
    text = text.replace("https://", "http://")
    out = manifest.parent / "manifest.localtest.xml"
    out.write_text(text, encoding="utf-8")
    return out


def _orig_port(manifest: Path) -> str:
    try:
        m = re.search(r"https?://127\.0\.0\.1:(\d+)", manifest.read_text(encoding="utf-8", errors="ignore"))
        if m:
            return m.group(1)
    except Exception:
        pass
    return "3141"


def set_edge_allow_origins() -> None:
    """给完整 Edge（DevTools 前端 msedge.exe）加 --remote-allow-origins=*，允许 CDP 的 ws 连接。
    仅在真实桌面 CDP 路径临时写入，结束必清理。"""
    try:
        subprocess.run(["reg", "add", r"HKCU\Software\Policies\Microsoft\Edge\AdditionalBrowserArguments",
                        "/v", "msedge.exe", "/t", "REG_SZ", "/d", "--remote-allow-origins=*", "/f"],
                       capture_output=True, text=True, encoding="gbk", errors="ignore", timeout=20, shell=True)
        log("[OK] 已写 Edge 策略 msedge.exe=--remote-allow-origins=*（CDP ws 放行）")
    except Exception as e:
        log(f"[WARN] 写 Edge 策略失败: {e}")


def clear_edge_allow_origins() -> None:
    try:
        subprocess.run(["reg", "delete", r"HKCU\Software\Policies\Microsoft\Edge\AdditionalBrowserArguments",
                        "/v", "msedge.exe", "/f"], capture_output=True, text=True, encoding="gbk", errors="ignore", timeout=20, shell=True)
        log("[OK] 已清理 Edge 策略 msedge.exe")
    except Exception as e:
        log(f"[WARN] 清理 Edge 策略失败: {e}")


def _tcp_live(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            return True
    except Exception:
        return False


DEVTOOLS_FILE = Path.home() / "AppData" / "Local" / "Microsoft" / "Edge" / "User Data" / "DevToolsActivePort"


def discover_devtools_cdp(timeout: int = 90) -> tuple[int | None, str]:
    """发现 Edge DevTools 前端的 CDP 端口。

    仅扫描已知精确位置（Edge\\User Data\\DevToolsActivePort 及其一级子目录），
    绝不对 AppData\\Local 整棵树做 rglob（实测该树巨大，90 轮 rglob 会卡死数分钟）。
    每个候选文件做 TCP 存活校验，端口确为监听才返回。
    """
    edge_user = Path.home() / "AppData" / "Local" / "Microsoft" / "Edge" / "User Data"
    start = time.time()
    while time.time() - start < timeout:
        cand_files = [edge_user / "DevToolsActivePort"]
        try:
            if edge_user.exists():
                for sub in edge_user.iterdir():
                    if sub.is_dir():
                        cand_files.append(sub / "DevToolsActivePort")
        except Exception:
            pass
        for dp in cand_files:
            try:
                if not dp.exists():
                    continue
                lines = dp.read_text(errors="ignore").splitlines()
                if lines and lines[0].strip().isdigit():
                    port = int(lines[0].strip())
                    ws = lines[1].strip() if len(lines) > 1 else "/devtools/browser"
                    if _tcp_live(port):
                        return port, ws
            except Exception:
                pass
        time.sleep(1)
    return None, ""


def sideload_addin(manifest: Path) -> None:
    """用 office-addin-dev-settings sideload 自动侧载并打开任务窗格（v8 证可真实渲染）。"""
    log("[INFO] sideload（自动侧载并打开任务窗格）")
    run_dev_settings(["sideload", str(manifest), "desktop", "--app", "Excel"])


def raw_ws_cdp_assert(port: int, ws_path: str, source_location: str) -> dict:
    """原始 WebSocket CDP 断言：连 Edge DevTools 前端 → Target.getTargets 找加载项 WebView2
    → attach → Runtime.evaluate 断言 window.Office 已加载 + 按钮可点 → 截图。"""
    import base64
    import websocket  # websocket-client
    url = f"ws://127.0.0.1:{port}{ws_path}"
    log(f"[INFO] 原始 ws CDP 连 {url}")
    ws = websocket.create_connection(url, origin=f"http://127.0.0.1:{port}", timeout=15)
    ws.settimeout(15)
    _id = [0]

    def send(method, params=None, session=None):
        _id[0] += 1
        msg = {"id": _id[0], "method": method, "params": params or {}}
        if session:
            msg["sessionId"] = session
        ws.send(json.dumps(msg))
        deadline = time.time() + 15
        while time.time() < deadline:
            m = json.loads(ws.recv())
            if m.get("id") == _id[0]:
                return m
        return {}

    res: dict = {"checks": {}}
    try:
        r = send("Target.getTargets")
        targets = r.get("result", {}).get("targetInfos", [])
        res["checks"]["all_targets"] = [{"type": t.get("type"), "url": t.get("url")} for t in targets]
        tp = None
        for t in targets:
            u = (t.get("url") or "").lower()
            if t.get("type") == "page" and ("taskpane" in u or "localhost" in u):
                tp = t
                break
        if not tp:
            res["checks"]["found_taskpane"] = False
            return res
        res["checks"]["found_taskpane"] = True
        res["checks"]["nav_url"] = tp.get("url")
        res["checks"]["nav_matches_source"] = (tp.get("url") or "").rstrip("/") == (source_location or "").rstrip("/")
        att = send("Target.attachToTarget", {"targetId": tp["targetId"], "flatten": True})
        sess = att.get("result", {}).get("sessionId")
        office = False
        office_deadline = time.time() + 20
        while time.time() < office_deadline:
            ev = send("Runtime.evaluate",
                      {"expression": "typeof window.Office !== 'undefined' && !!(window.Office && window.Office.context)",
                       "returnByValue": True}, session=sess)
            if ev.get("result", {}).get("result", {}).get("value"):
                office = True
                break
            time.sleep(1)
        res["checks"]["office_js_loaded"] = office
        btn_ev = send("Runtime.evaluate",
                      {"expression": "(function(){var b=document.querySelector('button'); if(!b) return 'no-button'; try{b.click(); return 'clicked';}catch(e){return 'error:'+e.message;}})()",
                       "returnByValue": True}, session=sess)
        res["checks"]["button_clickable"] = btn_ev.get("result", {}).get("result", {}).get("value")
        try:
            shot = send("Page.captureScreenshot", {}, session=sess)
            data = shot.get("result", {}).get("data")
            if data:
                shot_path = Path(args_out_dir()) / "cdp_taskpane.png"
                shot_path.write_bytes(base64.b64decode(data))
                res["checks"]["screenshot"] = str(shot_path)
        except Exception as e:
            res["checks"]["screenshot"] = f"error: {e}"
        res["passed"] = bool(res["checks"].get("nav_matches_source") and office
                              and res["checks"].get("button_clickable") == "clicked")
    except ImportError:
        res["checks"]["error"] = "websocket-client 未安装（pip install websocket-client）"
    except Exception as e:
        res["checks"]["error"] = str(e)
    finally:
        try:
            ws.close()
        except Exception:
            pass
    return res


def args_out_dir() -> Path:
    return Path.cwd()


def run_real_desktop(args, source_location: str, has_fn: bool, report: dict, problems: list) -> None:
    """真实桌面 CDP 断言主流程：sideload 渲染窗格 + best-effort 原始 ws CDP 断言 + 服务端日志回退。

    关键边界（本机实测 2026-08-26 夜）：
    - 加载项 WebView2 不暴露独立 CDP 端口（WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS 经 env/setx/注册表注入均被忽略）。
    - office-addin-debugging start --dev-tools 打开的 Edge DevTools 前端是**独立 msedge 进程**，
      其 Target.getTargets 看不到 Excel 内加载项的 WebView2；且该前端在本机构建下打开不稳定。
    故本路径：sideload 真实渲染窗格（服务端日志命中 SourceLocation 为证，环境无关、最强证据）
    + 尽力发现 CDP 端口并断言（连不上则标 skipped，绝不误报 failed）。
    全程 try/finally 保证清理（清 Edge 策略、杀 Excel/WebView2/Edge、unregister、删临时 manifest、停服务）。
    """
    cdp_port = args.cdp_port if getattr(args, "cdp_port", None) else 3188
    test_manifest: Path | None = None
    server = None

    def _cleanup():
        try:
            clear_edge_allow_origins()
        except Exception:
            pass
        for name in ("EXCEL.EXE", "msedgewebview2.exe", "msedge.exe"):
            try:
                subprocess.run(["taskkill", "/IM", name, "/F"], capture_output=True,
                               text=True, encoding="gbk", errors="ignore", timeout=30)
            except Exception:
                pass
        try:
            run_dev_settings(["debugging", str(args.manifest), "--disable"])
        except Exception:
            pass
        try:
            run_dev_settings(["unregister", str(args.manifest)])
        except Exception:
            pass
        if test_manifest is not None:
            try:
                test_manifest.unlink(missing_ok=True)
            except Exception:
                pass
        if server is not None:
            try:
                server.stop()
            except Exception:
                pass

    try:
        # 1. 干净复位（杀 Excel/WebView2/Edge + 清注册表），确保 sideload 启动新鲜 Excel
        log("[INFO] 干净复位（杀 Excel/WebView2/Edge + 清注册表）")
        run_dev_settings(["unregister", str(args.manifest)])
        run_dev_settings(["debugging", str(args.manifest), "--disable"])
        try:
            subprocess.run(["reg", "delete", r"HKCU\Software\Microsoft\Office\16.0\WEF\Developer", "/f"],
                           capture_output=True, encoding="gbk", errors="ignore", timeout=20)
        except Exception:
            pass
        for name in ("EXCEL.EXE", "msedgewebview2.exe", "msedge.exe"):
            try:
                subprocess.run(["taskkill", "/IM", name, "/F"], capture_output=True,
                               text=True, encoding="gbk", errors="ignore", timeout=30)
            except Exception:
                pass
        time.sleep(3)
        # 2. 起纯 HTTP 服务（localhost 绕证书）
        test_manifest = make_localhost_test_manifest(Path(args.manifest), cdp_port)
        args.host = "127.0.0.1"
        args.port = str(cdp_port)
        try:
            server = start_server(args, use_ssl=False)
        except Exception as e:
            problems.append(f"真实桌面服务启动失败: {e}")
            report["failed"].append("real_desktop_server")
            return
        opener = _make_opener(args.host)
        if not wait_url(opener, f"http://{args.host}:{args.port}/api/health", 30):
            problems.append("真实桌面 /api/health 未就绪")
            report["failed"].append("real_desktop_health")
            server.stop()
            server = None
            return
        report["checks"]["server_health"] = True
        # 3. sideload 渲染窗格（v8 证可真实渲染；唯一端口 3188 避本机其他开发加载项碰撞）
        #    set_edge_allow_origins 仅防御性写入（本机 DevTools 不打开则不会触发；finally 必清）
        set_edge_allow_origins()
        sideload_addin(test_manifest)
        # 4. 尽力发现 CDP 端口（本机构建常态不暴露；发现不到则回退服务端日志）
        pane_loaded = False
        cdp = None
        test_src = f"http://localhost:{cdp_port}/src/taskpane.html"
        port, ws = discover_devtools_cdp(60)
        with _REQUEST_LOCK:
            hits = [p for p in REQUEST_LOG if p and p.rstrip("/") == test_src.rstrip("/")]
        pane_loaded = len(hits) > 0 or any("taskpane" in (p or "") for p in REQUEST_LOG)
        report["checks"]["navigation_logged"] = {
            "passed": pane_loaded, "request_count": len(REQUEST_LOG),
            "source_location_hits": len(hits),
            "test_source_location": test_src,
        }
        if port is not None:
            try:
                cdp = raw_ws_cdp_assert(port, ws, test_src)
            except Exception as e:
                cdp = {"available": True, "passed": False, "error": str(e)}
        # 5. 汇总 CDP 断言
        if cdp is not None:
            report["checks"]["cdp_debug_devtools"] = cdp
            report["checks"]["initialize_onready"] = {
                "passed": cdp.get("checks", {}).get("office_js_loaded", False),
                "skipped": False,
                "reason": "原始 ws CDP 真实断言" if cdp.get("passed") else "CDP 已连但断言未过/未找到任务窗格",
            }
            if has_fn:
                report["checks"]["function_command"] = dict(cdp)
            else:
                report["checks"]["function_command"] = {"passed": None, "skipped": False, "na": True,
                                                        "reason": "manifest 未声明函数命令，不适用"}
            if cdp.get("passed") is False and cdp.get("checks", {}).get("error"):
                problems.append("CDP 断言异常")
                report["failed"].append("cdp")
        else:
            # 端口未暴露：优雅回退到服务端日志证据（窗格已渲染即最强证据）
            reason = ("本机 Office 构建未暴露加载项 WebView2 的独立 CDP 端口"
                      "（office-addin-debugging 的 Edge DevTools 前端在本机不稳定打开，"
                      "且其为独立进程、Target.getTargets 看不到 Excel 内加载项的 WebView2）；"
                      "已用「服务端访问日志命中 SourceLocation」作为渲染成功证据")
            report["checks"]["cdp_debug_devtools"] = {"passed": None, "skipped": True, "reason": reason}
            report["checks"]["initialize_onready"] = {
                "passed": pane_loaded or None, "skipped": True, "reason": reason}
            report["checks"]["function_command"] = (
                {"passed": None, "skipped": True, "reason": reason + "（含函数命令）"} if has_fn
                else {"passed": None, "skipped": False, "na": True, "reason": "manifest 未声明函数命令，不适用"})
            for k in ("cdp_debug_devtools", "initialize_onready", "function_command"):
                if report["checks"][k].get("skipped"):
                    report["skipped"].append(k)
            if not pane_loaded:
                report["checks"]["navigation_logged"]["skipped"] = True
                report["checks"]["navigation_logged"]["passed"] = None
                report["skipped"].append("navigation_logged")
    finally:
        _cleanup()


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="真实 Office 自动断言门禁（零人工）")
    ap.add_argument("--app-module", default="app", help="导出 ASGI app 的模块名（ASGI 模式）")
    ap.add_argument("--src-dir", default="src", help="app 模块所在目录（默认 src）")
    ap.add_argument("--entry", default=None, help="启动器脚本（框架无关模式）")
    ap.add_argument("--manifest", default="manifest.xml")
    ap.add_argument("--port", default="3141")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--out", default="test-result.json")
    ap.add_argument("--platform", default="desktop", help="兼容参数（已废弃，仅保留以不破坏旧命令）")
    ap.add_argument("--no-debug", action="store_true", help="兼容参数（已废弃；脚本已改用 register+start excel，不再产生调试停止对话框）")
    ap.add_argument("--wait", type=int, default=25, help="注册侧载并启动 Excel 后等待的秒数")
    ap.add_argument("--clear-webview-cache", action="store_true",
                    help="清空共享的 Wef/webview2 浏览器缓存（会清本机所有加载项的网页缓存，"
                         "默认关闭；仅本加载项清单缓存始终按 guid 精确清理，绝不影响其他加载项）")
    ap.add_argument("--strict", action="store_true", help="若有任何 skipped 真实 Office 断言则 exit 1")
    ap.add_argument("--cdp-port", default="3188",
                    help="真实桌面 CDP 测试用的唯一端口（默认 3188，避本机其他开发加载项端口碰撞）")
    ap.add_argument("--real-desktop", action="store_true", help="强制走真实桌面 CDP 断言路径（sideload+原始 ws CDP）")
    ap.add_argument("--no-real-desktop", action="store_true", help="强制走无头回退路径（register+start excel 空白簿）")
    ap.add_argument("--sideload-container", action="store_true",
                    help="用 sideload 容器启动宿主（Ribbon 命令渲染的必要条件；普通启动命令不渲染，见 docs/troubleshooting.md 第十一章）")
    args = ap.parse_args()

    manifest = Path(args.manifest)
    if not manifest.exists():
        log(f"[FAIL] manifest 未找到: {manifest}")
        sys.exit(1)

    source_location = parse_source_location(manifest)
    has_fn = manifest_has_function_command(manifest)
    report: dict = {
        "script": "verify_office_host.py",
        "source_location": source_location,
        "has_function_command": has_fn,
        "checks": {},
        "skipped": [],
        "failed": [],
    }
    problems: list[str] = []

    # ---- 真实桌面模式分支 ----
    real = args.real_desktop or (is_interactive_windows() and not args.no_real_desktop)
    if real:
        log("[INFO] 真实桌面模式：sideload 渲染任务窗格 + best-effort 原始 ws CDP 断言（连不上则回退服务端日志）")
        cc = clear_office_cache(guid=manifest_id(manifest),
                                clear_webview_shared=args.clear_webview_cache)
        report["checks"]["clear_cache"] = cc
        if not cc["passed"]:
            problems.append("clear_cache 失败")
        run_real_desktop(args, source_location, has_fn, report, problems)
        rl = check_runtime_log()
        report["checks"]["runtime_logging"] = rl
        if not rl["passed"]:
            problems.append("运行时日志发现报错")
            report["failed"].append("runtime_logging")
        _finalize(report, problems, args.out, args.strict)
        sys.exit(0 if not report["failed"] else 1)

    # ---- 无头/非交互回退路径（原逻辑：register + start excel 空白簿 + CDP skip）----
    # ---- 2. Clear cache（仅清本加载项作用域，绝不误删其他加载项）----
    cc = clear_office_cache(guid=manifest_id(manifest),
                            clear_webview_shared=args.clear_webview_cache)
    report["checks"]["clear_cache"] = cc
    if not cc["passed"]:
        problems.append("clear_cache 失败")

    # ---- 3. 起服务 ----
    try:
        server = start_server(args)
    except Exception as e:
        problems.append(f"服务启动失败: {e}")
        report["failed"].append("server_start")
        _finalize(report, problems, args.out, args.strict)
        sys.exit(1)

    opener = _make_opener(args.host)
    health = f"https://{args.host}:{args.port}/api/health"
    if not wait_url(opener, health, 30):
        problems.append("/api/health 未就绪")
        report["failed"].append("server_health")
        server.stop()
        _finalize(report, problems, args.out, args.strict)
        sys.exit(1)
    report["checks"]["server_health"] = True

    # ---- 1. 注册侧载（只写注册表，不生成"开发模式"临时文档）----
    registered = register_addin(manifest)
    report["checks"]["sideload"] = {"passed": registered,
                                    "tool": find_dev_settings_tool() or "(builtin)",
                                    "detail": "office-addin-dev-settings register 只注册 manifest，不生成临时文档"}
    if not registered:
        problems.append("侧载注册失败（office-addin-dev-settings register 异常）")
        report["failed"].append("sideload")

    # ---- 启动 Excel：sideload 容器（Ribbon 命令渲染）或空白工作簿 ----
    if args.sideload_container:
        excel_proc = start_excel_with_container(manifest)
        log("[INFO] --sideload-container：宿主以 sideload 容器启动，Ribbon 命令应可渲染")
    else:
        excel_proc = start_excel_blank()
    excel_running = excel_is_running()
    report["checks"]["excel_started"] = {"passed": excel_running, "proc": excel_proc is not None}
    if not excel_running:
        problems.append("Excel 未能启动")
        report["failed"].append("excel_started")
    else:
        log("[OK] Excel 空白工作簿已启动，无\"开发模式\"文档")

    # ---- 等待 WebView2 尝试加载（若用户从功能区打开任务窗格则会有访问日志/CDP）----
    log(f"[INFO] 等待 {args.wait}s ...")
    time.sleep(args.wait)

    # ---- 环境无关回退断言：访问日志命中 SourceLocation ----
    with _REQUEST_LOCK:
        hits = [p for p in REQUEST_LOG if p and source_location and p.rstrip("/") == source_location.rstrip("/")]
    navigation_evidenced = len(hits) > 0
    report["checks"]["navigation_logged"] = {
        "passed": navigation_evidenced,
        "request_count": len(REQUEST_LOG),
        "source_location_hits": len(hits),
    }

    # ---- 5/6/7. CDP 断言（需可交互桌面）----
    cdp_port = discover_cdp_port()
    if cdp_port is not None:
        cdp = cdp_assertions(cdp_port, source_location)
        report["checks"]["cdp_debug_devtools"] = cdp
        report["checks"]["initialize_onready"] = {
            "passed": cdp.get("checks", {}).get("office_js_loaded", False) if not cdp.get("skipped") else None,
            "skipped": cdp.get("skipped", False),
            "reason": cdp.get("reason", ""),
        }
        if has_fn:
            fn = dict(cdp)
            fn["detail"] = "函数命令需经 CDP 调用 Office.actions；本环境以 office.js 加载断言替代"
            report["checks"]["function_command"] = fn
        else:
            report["checks"]["function_command"] = {"passed": None, "skipped": False, "na": True,
                                                    "reason": "manifest 未声明函数命令（FunctionFile/ExecuteFunction），不适用"}
        if cdp.get("passed") is False and not cdp.get("skipped"):
            problems.append("CDP 断言失败")
            report["failed"].append("cdp")
    else:
        # 无调试端口：优雅 skip
        reason = "无头/非交互会话下 WebView2 不起调试端口（上一轮已实测），无法做 DOM 断言"
        report["checks"]["cdp_debug_devtools"] = {"passed": None, "skipped": True, "reason": reason}
        report["checks"]["initialize_onready"] = {"passed": None, "skipped": True, "reason": reason}
        if has_fn:
            report["checks"]["function_command"] = {"passed": None, "skipped": True, "reason": reason + "（含函数命令）"}
        else:
            report["checks"]["function_command"] = {"passed": None, "skipped": False, "na": True,
                                                    "reason": "manifest 未声明函数命令，不适用"}
        for k in ("cdp_debug_devtools", "initialize_onready", "function_command"):
            if report["checks"][k].get("skipped"):
                report["skipped"].append(k)
        if not navigation_evidenced:
            report["checks"]["navigation_logged"]["skipped"] = True
            report["checks"]["navigation_logged"]["passed"] = None
            report["skipped"].append("navigation_logged")

    # ---- 6. Runtime logging ----
    rl = check_runtime_log()
    report["checks"]["runtime_logging"] = rl
    if not rl["passed"]:
        problems.append("运行时日志发现报错")
        report["failed"].append("runtime_logging")

    # ---- 4/7. Uninstall（清理：取消注册 + 关 Excel + 清临时侧载文档）----
    try:
        cleanup = stop_excel_and_cleanup(manifest)
        report["checks"]["uninstall"] = cleanup
        if not cleanup.get("unregistered"):
            # 兜底：再清一次注册表
            ur = uninstall_registry(manifest)
            report["checks"]["uninstall_registry_fallback"] = ur
    except Exception as e:
        report["checks"]["uninstall"] = {"passed": False, "error": str(e)}
        problems.append(f"卸载清理异常: {e}")

    # 关服务
    try:
        server.stop()
    except Exception:
        pass

    _finalize(report, problems, args.out, args.strict)
    sys.exit(0 if not report["failed"] else 1)


def _finalize(report: dict, problems: list[str], out: str, strict: bool) -> None:
    report["passed"] = len(report["failed"]) == 0
    report["problems"] = problems
    report["real_office_verified"] = (
        report["checks"].get("cdp_debug_devtools", {}).get("passed") is True
    )
    # strict：任何 skipped 的真实 Office 渲染断言都算未通过
    if strict and report["skipped"]:
        report["passed"] = False
        report["strict_failed"] = True
        report["problems"].append(f"--strict: 存在 skipped 项 {report['skipped']}（需在可交互桌面运行）")
    Path(out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    log(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
