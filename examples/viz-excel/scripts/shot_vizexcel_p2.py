# -*- coding: utf-8 -*-
"""P2 定论截图（终版）：定位容器实例窗口（Name 含 'Office add-in'）→ 激活 VizExcel 选项卡 → 正确 argtypes 截图。
verify_ribbon 已验证：容器窗口 Name 形如 'Office add-in BE04E3DA-...xlsx - Excel'，且其内可枚举到 VizExcel TabItem。
"""
import ctypes, sys, time
from ctypes import wintypes
from PIL import Image
import uiautomation as auto

# ---------- 1) 找容器实例（Name 含 'Office add-in'） ----------
def find_container_window():
    root = auto.GetRootControl()
    for w in root.GetChildren():
        try:
            if w.ClassName == "XLMAIN" and w.ControlTypeName in ("WindowControl", "PaneControl"):
                if "Office add-in" in (w.Name or ""):
                    return w
        except Exception:
            continue
    return None

win = find_container_window()
if not win:
    # 退路：任意 XLMAIN
    for w in auto.GetRootControl().GetChildren():
        try:
            if w.ClassName == "XLMAIN":
                win = w
                break
        except Exception:
            continue
if not win:
    print("NO_HOST_WINDOW")
    sys.exit(1)
print("宿主窗口:", win.Name, "PID", win.ProcessId)

# ---------- 2) 枚举 TabItem，点击 VizExcel ----------
tabs = []
def walk_tabs(ctrl, depth=0, maxd=40):
    if depth > maxd:
        return
    try:
        if ctrl.ControlTypeName == "TabItemControl":
            tabs.append((ctrl.Name, ctrl))
    except Exception:
        pass
    try:
        for c in ctrl.GetChildren():
            walk_tabs(c, depth + 1, maxd)
    except Exception:
        pass

walk_tabs(win)
print("TabItem:", [t[0] for t in tabs])
viz = None
for name, c in tabs:
    if name == "VizExcel":
        viz = c
        break
if viz:
    viz.Click()
    print("已点击 VizExcel")
    time.sleep(2)
else:
    print("未找到 VizExcel 选项卡（容器未加载命令）")

# ---------- 3) 截图（正确 argtypes） ----------
user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
hwnd = wintypes.HWND(win.NativeWindowHandle)
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, ctypes.c_uint]
user32.GetDC.argtypes = [wintypes.HWND]
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
gdi32.SelectObject.argtypes = [wintypes.HDC, ctypes.c_void_p]
gdi32.GetDIBits.argtypes = [wintypes.HDC, ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint,
                            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
w, h = rect.right - rect.left, rect.bottom - rect.top
if w <= 0 or h <= 0:
    print("无效尺寸", w, h)
    sys.exit(1)
hdc_screen = user32.GetDC(0)
hdc_mem = gdi32.CreateCompatibleDC(hdc_screen)
bmp = gdi32.CreateCompatibleBitmap(hdc_screen, w, h)
old = gdi32.SelectObject(hdc_mem, bmp)
res = user32.PrintWindow(hwnd, hdc_mem, 2)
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
data = ctypes.create_string_buffer(w * h * 4)
gdi32.GetDIBits(hdc_mem, bmp, 0, h, data, ctypes.byref(bmi), 0)
img = Image.frombuffer("RGBA", (w, h), data.raw, "raw", "BGRA", 0, 1).convert("RGB")
out = "docs/p36_vizexcel_icons.png"
img.save(out)
gdi32.SelectObject(hdc_mem, old)
gdi32.DeleteObject(bmp)
gdi32.DeleteDC(hdc_mem)
user32.ReleaseDC(0, hdc_screen)
print("截图:", out, "res=", res, f"{w}x{h}")
