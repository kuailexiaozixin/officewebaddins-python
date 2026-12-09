# -*- coding: utf-8 -*-
"""激活 VizExcel 选项卡 → 找到可见 XLMAIN → PrintWindow 截图。"""
import ctypes, sys, time
from ctypes import wintypes
import uiautomation as auto
from PIL import Image

# 1) 找 Excel 主窗口
excel = None
for w in auto.GetRootControl().GetChildren():
    try:
        if w.ClassName == "XLMAIN" and "Excel" in (w.Name or ""):
            excel = w
            break
    except Exception:
        continue
if not excel:
    print("NO_EXCEL")
    sys.exit(1)

# 2) 点击 VizExcel 选项卡
def find_tab(ctrl, depth=0):
    if depth > 10:
        return None
    try:
        if ctrl.ControlTypeName == "TabItemControl" and ctrl.Name == "VizExcel":
            return ctrl
        for c in ctrl.GetChildren():
            r = find_tab(c, depth + 1)
            if r:
                return r
    except Exception:
        pass
    return None

tab = find_tab(excel)
if not tab:
    print("NO_TAB")
    sys.exit(1)
tab.Click()
time.sleep(1.5)
print("VizExcel 已激活")

# 3) 枚举可见 XLMAIN
user32 = ctypes.windll.user32
WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.IsWindowVisible.restype = wintypes.BOOL
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
hwnds = []
def cb(h, p):
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
    if pid.value == excel.ProcessId:
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(h, cls, 64)
        if cls.value == "XLMAIN":
            r = wintypes.RECT()
            user32.GetWindowRect(h, ctypes.byref(r))
            vis = user32.IsWindowVisible(h)
            hwnds.append((h, vis, r.right - r.left, r.bottom - r.top))
    return True
user32.EnumWindows(WNDENUMPROC(cb), 0)
print("XLMAIN:", hwnds)

# 4) 选可见的窗口截图
target = None
for h, vis, w, hh in hwnds:
    if vis and w > 100 and hh > 100:
        target = h
        break
if not target and hwnds:
    target = hwnds[0][0]
print("截图目标 hwnd:", target)
if not target:
    sys.exit(1)

# PrintWindow 截图
gdi32 = ctypes.windll.gdi32
user32.GetWindowRect.restype = wintypes.BOOL
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.PrintWindow.restype = wintypes.BOOL
user32.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, ctypes.c_uint]
user32.GetDC.restype = wintypes.HDC
user32.GetDC.argtypes = [wintypes.HWND]
user32.ReleaseDC.restype = ctypes.c_int
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateCompatibleBitmap.restype = ctypes.c_void_p
gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
gdi32.SelectObject.restype = ctypes.c_void_p
gdi32.SelectObject.argtypes = [wintypes.HDC, ctypes.c_void_p]
gdi32.DeleteObject.restype = ctypes.c_int
gdi32.DeleteObject.argtypes = [ctypes.c_void_p]
gdi32.DeleteDC.restype = ctypes.c_int
gdi32.DeleteDC.argtypes = [wintypes.HDC]
gdi32.GetDIBits.restype = ctypes.c_int
gdi32.GetDIBits.argtypes = [wintypes.HDC, ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]

rect = wintypes.RECT()
user32.GetWindowRect(target, ctypes.byref(rect))
w, hh = rect.right - rect.left, rect.bottom - rect.top
if w <= 0 or hh <= 0:
    print("无效尺寸", w, hh)
    sys.exit(1)
hdc_screen = user32.GetDC(0)
hdc_mem = gdi32.CreateCompatibleDC(hdc_screen)
bmp = gdi32.CreateCompatibleBitmap(hdc_screen, w, hh)
old = gdi32.SelectObject(hdc_mem, bmp)
res = user32.PrintWindow(target, hdc_mem, 2)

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
out = "docs/p31_vizexcel_icons.png"
img.save(out)
gdi32.SelectObject(hdc_mem, old)
gdi32.DeleteObject(bmp)
gdi32.DeleteDC(hdc_mem)
user32.ReleaseDC(0, hdc_screen)
print("截图:", out, "res=", res, f"{w}x{hh}")
