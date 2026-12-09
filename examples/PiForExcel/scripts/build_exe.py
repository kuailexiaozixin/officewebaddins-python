"""One-file PyInstaller build helper for an OfficeWebAddIns-Python project.

单一工作流：无论「复制仓库前端」还是「从零手写」，项目结构都是
  webroot/  (前端静态文件，入口 webroot/taskpane.html)
  src/     (后端：app.py + main.py + installer.py + uninstall.py + cert_manager.py)

打包命令（统一）：
    python scripts/build_exe.py --entry src/main.py --manifest manifest.xml --name MyAddin

webroot/ 永远随包（--add-data "webroot;webroot"），它是前端，不可在打包前删除。
入口固定为 src/main.py（内含安装链：证书信任→环回豁免→注册加载项→起服务→开宿主）。
"""
import argparse
import subprocess
import sys
from pathlib import Path


def _gate_uninstall(exe_path: Path) -> bool:
    """卸载门禁（回归 #9/#10）：构建后用 --what-if 验证冻结态卸载路径端到端可用。

    旧 #9：main.py 路由 --uninstall 时未先从 sys.argv 摘除，转发给 uninstall.main() 的
          argparse 报 “unrecognized arguments: --uninstall” 直接退出(2) → 卸载失败。
    旧 #10：冻结态(onefile)下 manifest 被打进 _MEIPASS 根目录，旧 uninstall 读不到 →
          回退 OfficeAddin 占位名 → 用错 GUID 卸载 → 真实插件残留。

    仅演练(--what-if)：所有清理函数在 DRY 模式只 log 不执行，无副作用。
    断言：(1) 退出码 == 0（无 argparse 路由错误）；(2) 输出不含回退名 OfficeAddin
    （证明冻结态正确读到了 _MEIPASS 内的真实 manifest 并解析出真实插件名）。
    """
    if not exe_path.exists():
        print(f"[GATE][卸载] 跳过：未找到 {exe_path}（可能打包未生成）")
        return True
    try:
        r = subprocess.run(
            [str(exe_path), "--uninstall", "--what-if"],
            capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=120,
        )
    except Exception as e:  # 运行异常（如无头 Linux 跑 Windows EXE）
        print(f"[GATE][卸载] 运行异常，按未通过处理: {e}")
        return False
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 0:
        print(f"[GATE][卸载] 未通过：退出码 {r.returncode}（疑似 --uninstall 路由/解析失败）")
        print("  stdout:", (r.stdout or "").strip()[:600])
        print("  stderr:", (r.stderr or "").strip()[:600])
        return False
    if "OfficeAddin" in out:
        print("[GATE][卸载] 未通过：输出含回退名 OfficeAddin —— 冻结态未读到真实 manifest")
        return False
    print("[GATE][卸载] 通过：--uninstall --what-if 退出码 0 且解析到真实插件（无 OfficeAddin 回退）。")
    return True


def _gate_requirements(req_path: Path = Path("requirements.txt")) -> bool:
    """依赖可安装性门禁（非致命 WARN，回归 D5）：用 `pip install --dry-run` 验证
    requirements.txt 可被解析、依赖在 PyPI 可达。仅告警不阻断——离线/无 PyPI 环境会误报，
    故设计为非致命，用于提前暴露包名拼写错误 / 版本不存在等问题。"""
    if not req_path.exists():
        print(f"[GATE][依赖] 警告：未找到 {req_path}（建议提供，便于复现与冻结环境安装）。")
        return True
    print(f">> 依赖门禁：pip install --dry-run -r {req_path}")
    try:
        r = subprocess.run(
            [sys.executable, "-m", "pip", "install", "--dry-run", "-r", str(req_path)],
            capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=180,
        )
    except Exception as e:
        print(f"[GATE][依赖] 警告：运行 pip 异常（跳过）: {e}")
        return True
    if r.returncode != 0:
        print("[GATE][依赖] 警告：requirements.txt 解析/安装校验失败（非致命，可继续打包）：")
        print("  stdout:", (r.stdout or "").strip()[:600])
        print("  stderr:", (r.stderr or "").strip()[:600])
        return True
    print("[GATE][依赖] 通过：requirements.txt 可被解析且依赖可达。")
    return True


def main() -> None:
    ap = argparse.ArgumentParser(description="Build an OfficeWebAddIns-Python EXE")
    ap.add_argument("--entry", default="src/main.py", help="统一入口（固定 src/main.py，含安装链）")
    ap.add_argument("--webroot", default="webroot", help="前端静态目录（单一工作流下必存在，默认 webroot）")
    ap.add_argument("--manifest", default="manifest.xml", help="add-in manifest")
    ap.add_argument("--name", default="OfficeAddin", help="output exe name")
    ap.add_argument("--windowed", action="store_true",
                    help="隐藏终端窗口（最终分发用）；默认 --console 便于开发时看日志。"
                         "隐藏后请在代码里把日志写入文件，否则出错看不见。")
    ap.add_argument("--framework", default="fasthtml",
                    choices=["fasthtml", "flask", "fastapi", "django"],
                    help="后端框架：决定 PyInstaller 要收集哪些子模块（默认 fasthtml）。"
                         "也可另用 --collect-submodules 显式追加。")
    ap.add_argument("--app-module", default="app",
                    help="导出 ASGI `app` 的模块名（打包门禁用，默认 app）")
    ap.add_argument("--src-dir", default="src",
                    help="app 模块所在目录（verify_office_host 用，默认 src）")
    ap.add_argument("--gate-entry", default=None,
                    help="框架无关门禁：用启动器脚本跑冒烟测试（默认用 --app-module 的 ASGI 快捷方式）。")
    ap.add_argument("--port", default="3141", help="后端端口（打包门禁用，需与 manifest 一致）")
    ap.add_argument("--no-check", action="store_true",
                    help="跳过打包前的 /taskpane.html 与 /api/health 双 200 门禁")
    ap.add_argument("--verify-office", action="store_true",
                    help="打包前追加真实 Office 自动断言门禁（verify_office_host.py）。"
                         "需可交互 Windows 桌面 + Node.js + office-addin-dev-settings；无头环境勿开")
    ap.add_argument("--hidden", action="append",
                    default=["cryptography", "requests", "cert_manager", "installer", "uninstall", "app"],
                    help="extra --hidden-import (repeatable)。默认已含 cert_manager/installer/uninstall/app："
                         "main.py 静态 `from cert_manager/installer/uninstall import ...` 与 "
                         "`from app import app`，冻结 EXE 必须显式打包，否则运行时 ModuleNotFoundError。")
    args = ap.parse_args()

    # 依赖可安装性门禁（非致命）：提前发现 requirements.txt 包名/版本错误，不阻断打包。
    _gate_requirements()

    # 各框架对应的 PyInstaller 子模块收集清单
    framework_collect = {
        "fasthtml": ["fasthtml", "starlette"],
        "flask": ["flask", "markupsafe", "jinja2"],
        "fastapi": ["fastapi", "starlette", "pydantic"],
        "django": ["django"],
    }

    # 打包前门禁（默认开启）：自动化跑冒烟测试，确认 /taskpane 与 /api/health 双 200。
    if not args.no_check:
        gate = [sys.executable, str(Path(__file__).parent / "smoke_test.py"),
                "--manifest", args.manifest, "--port", args.port]
        if args.gate_entry:
            gate += ["--entry", args.gate_entry]
        else:
            gate += ["--app-module", args.app_module]
        if args.src_dir:
            gate += ["--src-dir", args.src_dir]
        print(">> 预构建门禁：运行冒烟测试（/taskpane.html 与 /api/health 双 200）")
        rc = subprocess.run(gate).returncode
        if rc != 0:
            sys.exit("[ERROR] 预构建门禁未通过，请先修复后再打包（或显式加 --no-check 跳过）。")
        print("[OK] 门禁通过，开始打包。\n")

    # 交付物自检（非致命）：根目录必须含 启动.bat 与 卸载.bat，缺则告警（避免再漏）
    for must in ("启动.bat", "卸载.bat"):
        if not (Path.cwd() / must).exists():
            print(f"[WARN] 交付物缺 {must}：请从技能 assets/ 复制（启动=assets/启动.bat，"
                  f"卸载=assets/卸载.bat），否则终端用户无一键启动/卸载入口。")

    # 真实 Office 自动断言门禁（默认关：需可交互桌面；按需 --verify-office 开启）
    if args.verify_office:
        voh = [sys.executable, str(Path(__file__).parent / "verify_office_host.py"),
               "--manifest", args.manifest, "--port", args.port]
        if args.gate_entry:
            voh += ["--entry", args.gate_entry]
        else:
            voh += ["--app-module", args.app_module]
            if args.src_dir:
                voh += ["--src-dir", args.src_dir]
        print(">> 预构建门禁：真实 Office 自动断言（verify_office_host.py）")
        rc = subprocess.run(voh).returncode
        if rc != 0:
            sys.exit("[ERROR] 真实 Office 断言门禁未通过，请先修复后再打包。")

    # 终端模式：开发用 --console（看日志）；分发用 --windowed（不弹黑窗口）。
    window_mode = "--windowed" if args.windowed else "--console"

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile", window_mode, "--noupx",
        "--name", args.name,
    ]
    for c in framework_collect.get(args.framework, []):
        cmd += ["--collect-submodules", c]
    # 让 PyInstaller 在构建期能找到 app（src/）与 cert_manager（scripts/），
    # 否则动态/相对导入在冻结 EXE 里会找不到模块。
    cmd += ["--paths", "src", "--paths", "scripts"]
    for h in args.hidden:
        cmd += ["--hidden-import", h]
    if args.webroot:
        webroot = Path(args.webroot)
        if not webroot.exists():
            sys.exit(f"[ERROR] webroot 不存在: {webroot}（预构建前端必须已放入该目录）")
        cmd += ["--add-data", f"{args.webroot};{args.webroot}"]
    cmd += ["--add-data", f"{args.manifest};."]
    cmd += [args.entry]

    print(">> " + " ".join(cmd))
    subprocess.run(cmd, check=True)
    print(f"\n[OK] 已生成 dist/{args.name}.exe")

    # 卸载门禁（回归 #9/#10）：仅演练，无副作用；失败则构建视为未通过，阻断发布。
    if not _gate_uninstall(Path(f"dist/{args.name}.exe")):
        sys.exit("[ERROR] 卸载门禁未通过：冻结态 --uninstall 路径异常（#9 路由 / #10 路径回退），"
                 "请先修复再发布。")


if __name__ == "__main__":
    main()
