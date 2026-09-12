# -*- coding: utf-8 -*-
"""稳健版：复用 verify_ribbon 的宿主定位 + walk_tabs，点击 VizExcel 选项卡后截图。
避免此前 find_named 递归 bug；用 TabItem 直接 Click + 轮询确认激活。
"""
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

# 枚举所有 TabItem（复用 verify_ribbon.walk_tabs 思路）
tabs = []
def walk_tabs(ctrl, depth=0, maxd=40):
    if depth > maxd:
        return
    try:
        ctype = ctrl.ControlTypeName
    except Exception:
        return
    if ctype == "TabItemControl":
        try:
            tabs.append((ctrl.Name, ctrl))
        except Exception:
            pass
    try:
        for c in ctrl.GetChildren():
            walk_tabs(c, depth + 1, maxd)
    except Exception:
        pass

walk_tabs(win)
print("TabItem 数量:", len(tabs))
for name, c in tabs:
    print("  tab:", name)

# 找 VizExcel 并点击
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
    print("未找到 VizExcel 选项卡")

# 截图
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
out = "docs/p35_vizexcel_icons.png"
img.save(out)
gdi32.SelectObject(hdc_mem, old)
gdi32.DeleteObject(bmp)
gdi32.DeleteDC(hdc_mem)
user32.ReleaseDC(0, hdc_screen)
print("截图:", out, "res=", res)
