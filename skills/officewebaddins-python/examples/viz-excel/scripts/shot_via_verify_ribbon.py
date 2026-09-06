# -*- coding: utf-8 -*-
"""复用 verify_ribbon 的 find_host_window 可靠定位 → 点击 VizExcel 选项卡 → PrintWindow 截图。"""
import ctypes, sys, time
from ctypes import wintypes
from PIL import Image
import uiautomation as auto

def find_host_window(class_name="XLMAIN"):
    root = auto.GetRootControl()
    for w in root.GetChildren():
        try:
            if w.ProcessId and w.ControlTypeName in ("WindowControl", "PaneControl"):
                if w.ClassName == class_name:
                    return w
        except Exception:
            continue
    return None

win = find_host_window("XLMAIN")
if not win:
    print("NO_HOST_WINDOW")
    sys.exit(1)
print("宿主窗口:", win.Name, "PID", win.ProcessId)

# 枚举选项卡，点击 VizExcel
def walk_tabs(ctrl, depth=0, maxd=40):
    if depth > maxd:
        return
    try:
        if ctrl.ControlTypeName == "TabItemControl":
            return ctrl
    except Exception:
        return None
    try:
        for c in ctrl.GetChildren():
            r = walk_tabs(c, depth + 1, maxd)
            if r:
                return r
    except Exception:
        return None
    return None

viz = None
def find_named(ctrl, name, depth=0, maxd=40):
    if depth > maxd:
        return None
    try:
        if ctrl.ControlTypeName == "TabItemControl" and ctrl.Name == name:
            return ctrl
    except Exception:
        return None
    try:
        for c in ctrl.GetChildren():
            r = find_named(c, name, depth + 1, maxd)
            if r:
                return r
    except Exception:
        return None
    return None

tab = find_named(win, "VizExcel")
if tab:
    tab.Click()
    print("已点击 VizExcel")
    time.sleep(2)
else:
    print("未找到 VizExcel 选项卡，继续截图当前状态")

# PrintWindow 截图
user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
hwnd = win.NativeWindowHandle
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
w, hh = rect.right - rect.left, rect.bottom - rect.top
print("hwnd", hwnd, f"{w}x{hh}")
if w <= 0 or hh <= 0:
    print("无效尺寸"); sys.exit(1)
hdc_screen = user32.GetDC(0)
hdc_mem = gdi32.CreateCompatibleDC(hdc_screen)
bmp = gdi32.CreateCompatibleBitmap(hdc_screen, w, hh)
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
bmi.biHeight = -hh
bmi.biPlanes = 1
bmi.biBitCount = 32
data = ctypes.create_string_buffer(w * hh * 4)
gdi32.GetDIBits(hdc_mem, bmp, 0, hh, data, ctypes.byref(bmi), 0)
img = Image.frombuffer("RGBA", (w, hh), data.raw, "raw", "BGRA", 0, 1).convert("RGB")
out = "docs/p33_vizexcel_ribbon.png"
img.save(out)
gdi32.SelectObject(hdc_mem, old)
gdi32.DeleteObject(bmp)
gdi32.DeleteDC(hdc_mem)
user32.ReleaseDC(0, hdc_screen)
print("截图:", out, "res=", res)
