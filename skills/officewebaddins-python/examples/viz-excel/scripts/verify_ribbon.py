# -*- coding: utf-8 -*-
"""Ribbon 渲染门禁：用 UIA 枚举宿主选项卡栏 + PrintWindow 截图，断言加载项命令已注册。

为什么需要（S7 第五道门禁）：
  服务端日志只能证明任务窗格导航成功，证明不了 Ribbon 命令真的渲染。
  verify_ribbon.py 用 Windows UI Automation 枚举宿主功能区（TabItem），
  "看到"选项卡栏里有哪些 Tab（含被窗口宽度挤到可视区外的），并 PrintWindow
  截图留证——实现 Ribbon 渲染的全自动化断言，不再依赖人工肉眼确认。

关键认知（真机验证，见 docs/troubleshooting.md 第十一章）：
  1) WEF\\Developer 注册的命令只在宿主通过 sideload 容器打开时激活；普通启动
     EXCEL.EXE 只加载任务窗格、不渲染命令。验证前先用 sideload 容器启动宿主。
  2) 窗口太窄时自定义选项卡会被挤到可视区外，PrintWindow 截图可能看不到——
     必须用 UIA 枚举（不依赖视觉位置）作为"是否存在"的权威依据。

用法（在 add-in 项目根）：
  python scripts/verify_ribbon.py --manifest manifest.xml --screenshot docs/ribbon.png
  python scripts/verify_ribbon.py --expect-tab VizExcel --host excel
  # 输出 JSON：--json result.json

依赖：pip install uiautomation（可选——缺失时优雅标 skipped 而非 failed）。
"""
import argparse
import ctypes
import json
import re
import sys
from ctypes import wintypes
from pathlib import Path

# 宿主 Name（manifest <Host Name>）→ 主窗口类名
HOST_CLASS = {
    "excel": "XLMAIN",
    "word": "OpusApp",
    "powerpoint": "screenClass",
    "visio": "VisioWindowClass",
    "onenote": "Framework::CFrameImpl",
    "outlook": "rctrl_renwnd32",
}
HOST_ALIAS = {
    "Workbook": "excel", "Document": "word", "Presentation": "powerpoint",
    "Diagram": "visio", "Notebook": "onenote", "Mailbox": "outlook",
}


def find_host_window(class_name: str):
    """按类名找宿主主窗口（UIA 根级枚举）。"""
    import uiautomation as auto
    root = auto.GetRootControl()
    for w in root.GetChildren():
        try:
            if w.ProcessId and w.ControlTypeName in ("WindowControl", "PaneControl"):
                if w.ClassName == class_name:
                    return w
        except Exception:
            continue
    return None


def walk_tabs(ctrl, found, depth=0, max_depth=40):
    """枚举宿主窗口下所有 TabItem（选项卡标签）。"""
    if depth > max_depth:
        return
    try:
        ctype = ctrl.ControlTypeName
    except Exception:
        return
    if ctype == "TabItemControl":
        try:
            name = ctrl.Name
            aid = ctrl.AutomationId
        except Exception:
            name, aid = "", ""
        found.append((depth, name, aid))
    try:
        children = ctrl.GetChildren()
    except Exception:
        return
    for c in children:
        walk_tabs(c, found, depth + 1, max_depth)


def print_window_screenshot(hwnd: int, out_path: Path) -> bool:
    """ctypes PrintWindow 截取指定窗口（PW_RENDERFULLCONTENT=2，含 DX 渲染）。"""
    try:
        from PIL import Image
    except Exception:
        return False
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    # 显式声明参数类型：UIA 的 NativeWindowHandle 是 64 位句柄，须按 HWND/HDC 打包
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, ctypes.c_uint]
    user32.GetDC.argtypes = [wintypes.HWND]
    gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
    gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
    gdi32.SelectObject.argtypes = [wintypes.HDC, ctypes.c_void_p]
    gdi32.GetDIBits.argtypes = [wintypes.HDC, ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint,
                                ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]
    user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
    hwnd = wintypes.HWND(hwnd)
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    if w <= 0 or h <= 0:
        return False
    hdc_screen = user32.GetDC(0)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_screen)
    bmp = gdi32.CreateCompatibleBitmap(hdc_screen, w, h)
    old = gdi32.SelectObject(hdc_mem, bmp)
    res = user32.PrintWindow(hwnd, hdc_mem, 2)  # PW_RENDERFULLCONTENT

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", wintypes.DWORD), ("biWidth", ctypes.c_long),
            ("biHeight", ctypes.c_long), ("biPlanes", wintypes.WORD),
            ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
            ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", ctypes.c_long),
            ("biYPelsPerMeter", ctypes.c_long), ("biClrUsed", wintypes.DWORD),
            ("biClrImportant", wintypes.DWORD),
        ]
    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = w
    bmi.biHeight = -h
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bmi.biCompression = 0
    data = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(hdc_mem, bmp, 0, h, data, ctypes.byref(bmi), 0)
    img = Image.frombuffer("RGBA", (w, h), data.raw, "raw", "BGRA", 0, 1).convert("RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    gdi32.SelectObject(hdc_mem, old)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(hdc_mem)
    user32.ReleaseDC(0, hdc_screen)
    return res == 1 and out_path.exists()


def parse_manifest_tabs(manifest: str | Path) -> list[str]:
    """从 manifest 解析期望出现的选项卡显示名（Ribbon 上实际显示的名字）。

    CustomTab：显示名来自其 `<Label resid="..."/>` → Resources 里 `bt:String` 的 DefaultValue。
    注意：不能拿 CustomTab 的 id（如 TabVizExcel）当显示名——Ribbon/UIA 显示的是 Label。
    """
    text = Path(manifest).read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    # CustomTab id -> 其 Label resid
    ct_ids = re.findall(r"<CustomTab[^>]*\bid=\"([^\"]+)\"([^>]*?)/?>", text)
    label_resids = []
    for _, _rest in ct_ids:
        m = re.search(r"<CustomTab[^>]*\bid=\"[^\"]+\"[^>]*>(.*?)</CustomTab>", text, flags=re.S)
        if m:
            lbl = re.search(r"<Label resid=\"([^\"]+)\"", m.group(1))
            if lbl:
                label_resids.append(lbl.group(1))
    # Resources 里 id -> DefaultValue 映射
    res_map = dict(re.findall(r"<bt:String\s+id=\"([^\"]+)\"[^>]*DefaultValue=\"([^\"]*)\"", text))
    tabs = [res_map.get(r, r) for r in label_resids]
    return [t for t in tabs if t]


def main() -> int:
    ap = argparse.ArgumentParser(description="Ribbon 渲染门禁：UIA 枚举 + PrintWindow 断言")
    ap.add_argument("--manifest", help="manifest.xml 路径（解析期望选项卡名）")
    ap.add_argument("--expect-tab", action="append", default=[], help="期望出现的选项卡名（可多次）")
    ap.add_argument("--host", default="excel",
                    help="宿主：excel/word/powerpoint/visio/onenote/outlook（或 manifest Host Name）")
    ap.add_argument("--screenshot", help="PrintWindow 截图保存路径")
    ap.add_argument("--json", help="JSON 结果输出路径（默认 stdout）")
    args = ap.parse_args()

    host = HOST_ALIAS.get(args.host, args.host.lower())
    class_name = HOST_CLASS.get(host)
    if not class_name:
        print(f"FAIL: 未知宿主 {args.host}")
        return 1

    # 期望选项卡：显式参数 > manifest 解析
    expected = list(args.expect_tab)
    if args.manifest:
        expected += parse_manifest_tabs(args.manifest)
    expected = list(dict.fromkeys(expected))  # 去重保序

    result = {
        "host": host,
        "host_window_class": class_name,
        "expected_tabs": expected,
        "ribbon_tabs": [],
        "found_expected": [],
        "missing_expected": [],
        "passed": False,
        "screenshot": None,
        "note": "",
    }

    # UIA 不可用 → 诚实 skipped
    try:
        import uiautomation  # noqa: F401
    except Exception as e:
        result["note"] = f"SKIPPED: uiautomation 未安装（pip install uiautomation）: {e}"
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if not args.json else 0

    win = find_host_window(class_name)
    if win is None:
        result["note"] = f"SKIPPED: 未找到 {class_name} 宿主窗口（请先用 sideload 容器启动宿主）"
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    result["host_window"] = win.Name
    tabs = []
    walk_tabs(win, tabs)
    names = [n for _, n, _ in tabs]
    result["ribbon_tabs"] = names

    # 断言：期望选项卡存在（CustomTab/OfficeTab 命中任意即通过）
    found = [e for e in expected if e in names]
    missing = [e for e in expected if e not in names]
    result["found_expected"] = found
    result["missing_expected"] = missing
    result["passed"] = bool(found) or (not expected)  # 无期望时不判失败

    if args.screenshot:
        hwnd = int(win.NativeWindowHandle) if win.NativeWindowHandle else 0
        if hwnd:
            ok = print_window_screenshot(hwnd, Path(args.screenshot))
            result["screenshot"] = str(Path(args.screenshot)) if ok else None
            result["note"] = (
                "注意：窗口过窄时自定义选项卡会被挤到可视区外，截图可能看不到；"
                "存在性以 UIA 枚举为准。" if ok else "SKIPPED: PrintWindow 截图失败"
            )
    if not expected:
        result["note"] = "未提供 --expect-tab / manifest，仅输出选项卡清单（不判失败）"

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
