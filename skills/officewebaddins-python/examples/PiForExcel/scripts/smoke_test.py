"""冒烟测试：自动化验证加载项后端可正常服务（门禁 + 测试报告）。

自动化部分（无需打开 Office）：
1. 校验 manifest.xml（resid 全匹配、地址都是 https、主机是本机回环）。
2. 在本地起 HTTPS 服务（两种方式二选一）：
   - 默认：导入用户的 ASGI app（FastHTML / FastAPI），用 uvicorn 直接跑。
   - --entry 模式：把「用户的启动器脚本」当子进程拉起（框架无关，支持 Flask/Django/
     标准库 http.server/socket 等任意能自己起 HTTPS 的写法）。
3. 轮询 /api/health 与 /taskpane.html 都返回 200。
4. /taskpane.html 页面含 office.js 引用。
5. 生成 test-result.json。

人工部分（脚本无法替代，需你在真实 Office 里点一次）：见 test-result.json 的 manual_checklist。

用法（FastHTML / FastAPI，ASGI 快捷方式）：
    python scripts/smoke_test.py --app-module app --manifest manifest.xml --port 3141

用法（任意框架，启动器模式）：
    python scripts/smoke_test.py --entry src/main.py --manifest manifest.xml --port 3141
    python scripts/smoke_test.py --entry assets/backend_http_server.py --manifest manifest.xml

退出码 0 = 自动化检查全部通过。
"""
import argparse
import importlib
import json
import os
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

# 让脚本可直接导入同目录的 validate_manifest / cert_manager
sys.path.insert(0, str(Path(__file__).parent))


def wait_url(opener, url: str, timeout: int = 30) -> bool:
    for _ in range(timeout):
        try:
            opener.open(url, timeout=1)
            return True
        except Exception:
            time.sleep(1)
    return False


def finalize(report: dict, problems: list[str], out: str) -> None:
    report["passed"] = len(problems) == 0
    report["problems"] = problems
    report["manual_checklist"] = [
        "打开宿主 Office（Excel/Word/PPT…）",
        "插入 → 我的加载项 → 开发者加载项里点本加载项",
        "任务窗格应正常显示，且含 office.js 初始化日志（F12 开发者工具控制台）",
        "点各按钮，确认文档按预期变化、无证书/权限报错",
        "若宿主已开，重启后再试（WEF\\Developer 在 Office 启动时读取）",
    ]
    Path(out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


def _make_opener(host: str) -> urllib.request.OpenerDirector:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx))


def _start_subprocess(entry: str, host: str, port: str):
    """框架无关模式：把用户的启动器当子进程拉起，自动带好证书与路径。"""
    scripts_dir = Path(__file__).parent
    project_src = Path.cwd() / "src"
    env = dict(os.environ)
    existing = env.get("PYTHONPATH", "")
    extra = [str(project_src), str(scripts_dir)]
    env["PYTHONPATH"] = ";".join([p for p in [existing, *extra] if p])
    env["PORT"] = port
    proc = subprocess.Popen(
        [sys.executable, entry],
        env=env,
        cwd=str(Path.cwd()),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    return proc


def _stop_subprocess(proc: subprocess.Popen) -> None:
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


def main() -> None:
    ap = argparse.ArgumentParser(description="加载项冒烟测试")
    ap.add_argument("--app-module", default="app",
                    help="导出 ASGI `app` 的模块名（FastHTML/FastAPI 快捷方式）")
    ap.add_argument("--entry", default=None,
                    help="启动器脚本路径（框架无关模式）：用子进程拉起它来起 HTTPS 服务，"
                         "例如 src/server_runner.py 或 assets/backend_http_server.py")
    ap.add_argument("--manifest", default="manifest.xml")
    ap.add_argument("--port", default="3141")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--src-dir", default="src",
                    help="app 模块与 cert_manager 所在目录（统一工作流默认 src）。"
                         "ASGI 快捷方式会把它加入 sys.path 以便 import app / cert_manager。")
    ap.add_argument("--out", default="test-result.json")
    args = ap.parse_args()

    # 统一工作流布局：app 模块与 cert_manager 都在 src/ 下。
    # ASGI 快捷方式（import app）需要它们可 import，故把 src-dir 加入 sys.path。
    _src_dir = Path(args.src_dir)
    if _src_dir.exists():
        _src_resolved = str(_src_dir.resolve())
        if _src_resolved not in [Path(p).resolve() for p in sys.path]:
            sys.path.insert(0, _src_resolved)

    report: dict = {"automated": {}}
    problems: list[str] = []

    # 1. manifest 校验（两种模式都要）
    try:
        from validate_manifest import validate
        mres = validate(Path(args.manifest), args.port)
        report["automated"]["manifest"] = mres
        if not mres["passed"]:
            problems.append("manifest 校验失败: " + "; ".join(mres["errors"]))
    except Exception as e:
        problems.append(f"manifest 校验异常: {e}")
        report["automated"]["manifest"] = {"passed": False, "error": str(e)}

    # 2. 启动后端
    proc = None
    if args.entry:
        # ---- 框架无关模式：子进程拉起启动器 ----
        try:
            proc = _start_subprocess(args.entry, args.host, args.port)
            print(f"[INFO] 已拉起启动器: {args.entry}（端口 {args.port}）")
        except Exception as e:
            problems.append(f"无法拉起启动器 {args.entry}: {e}")
            finalize(report, problems, args.out)
            sys.exit(1)
        opener = _make_opener(args.host)
    else:
        # ---- ASGI 快捷方式：直接导入并 uvicorn 跑（FastHTML/FastAPI）----
        try:
            import uvicorn
            from cert_manager import ensure_certs
            key, cert = ensure_certs()
            mod = importlib.import_module(args.app_module)
            app = getattr(mod, "app", None)
            if app is None:
                raise RuntimeError(f"模块 {args.app_module} 未导出名为 app 的 ASGI 对象")
            config = uvicorn.Config(
                app, host=args.host, port=int(args.port),
                ssl_keyfile=str(key), ssl_certfile=str(cert), log_level="warning",
            )
            server = uvicorn.Server(config)
            threading.Thread(target=server.run, daemon=True).start()
            opener = _make_opener(args.host)

            def _stop_uvicorn(self):
                server.should_exit = True
            proc = type("Stopper", (), {"stop": _stop_uvicorn})()
        except Exception as e:
            problems.append(f"无法导入/启动后端: {e}")
            finalize(report, problems, args.out)
            sys.exit(1)

    # 3. 探针
    health = f"https://{args.host}:{args.port}/api/health"
    pane = f"https://{args.host}:{args.port}/taskpane.html"

    ok_h = wait_url(opener, health)
    report["automated"]["health_200"] = ok_h
    if not ok_h:
        problems.append("/api/health 未返回 200")

    ok_p = wait_url(opener, pane)
    report["automated"]["taskpane_200"] = ok_p
    if not ok_p:
        problems.append("/taskpane 未返回 200")

    has_office_js = False
    if ok_p:
        try:
            html = opener.open(pane, timeout=5).read().decode("utf-8", "ignore")
            has_office_js = "office.js" in html
        except Exception as e:
            problems.append(f"读取 /taskpane 失败: {e}")
    report["automated"]["taskpane_has_office_js"] = has_office_js
    if not has_office_js:
        problems.append("/taskpane 页面缺少 office.js 引用")

    # 4. 关闭后端
    if proc is not None:
        if hasattr(proc, "stop"):
            proc.stop()
        else:
            _stop_subprocess(proc)

    finalize(report, problems, args.out)
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
