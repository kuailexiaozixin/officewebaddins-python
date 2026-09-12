# -*- coding: utf-8 -*-
"""P2 图标定论截图：COM 取消图表选择 → 激活 VizExcel 选项卡 → 截图。
多手段冗余：UIA 激活 + PrintWindow；失败时打印原因，方便判断。
"""
import ctypes, sys, time
from ctypes import wintypes
from PIL import Image

# ---------- 1) COM 取消图表选择（多轮重试） ----------
def com_deselect():
    import win32com.client
    for i in range(6):
        try:
            app = win32com.client.Dispatch("Excel.Application")
            wb = app.Workbooks(1)
            ws = wb.ActiveSheet
            ws.Range("A1").Select()
            print("COM: 已选中 A1，取消图表选择")
            return True
        except Exception as e:
            print("COM try", i + 1, str(e)[:50])
            time.sleep(1.5)
    return False

com_deselect()
time.sleep(1)

# ---------- 2) 用 UIA 激活 VizExcel 选项卡 ----------
import uiautomation as auto
excel = None
for w in auto.GetRootControl().GetChildren():
    try:
        if w.ClassName == "XLMAIN" and "Excel" in (w.Name or ""):
            excel = w
            break
    except Exception:
        continue

pid = None
if excel:
    pid = excel.ProcessId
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
    if tab:
        tab.Click()
        print("UIA: 已点击 VizExcel 选项卡")
        time.sleep(1.5)
    else:
        print("UIA: 未找到 VizExcel 选项卡")
else:
    print("UIA: 未找到 Excel 窗口，尝试用进程枚举")

# ---------- 3) 定位可见 XLMAIN 并截图 ----------
user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.IsWindowVisible.restype = wintypes.BOOL
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]

hwnds = []
def cb(h, p):
    r = wintypes.RECT()
    user32.GetWindowRect(h, ctypes.byref(r))
    w = r.right - r.left
    hh = r.bottom - r.top
    vis = user32.IsWindowVisible(h)
    if w > 200 and hh > 200 and vis:
        hwnds.append((h, w, hh))
    return True
user32.EnumWindows(WNDENUMPROC(cb), 0)
print("可见大窗口:", hwnds[:6])

# 优先选 PID 匹配的，否则选最大的
target = None
if pid:
    tmp = []
    for h, w, hh in hwnds:
        p2 = wintypes.DWORD()
        user32.GetWindowThreadProcessId(h, ctypes.byref(p2))
        if p2.value == pid:
            tmp.append((h, w, hh))
    if tmp:
        hwnds = tmp
if hwnds:
    hwnds.sort(key=lambda x: x[1] * x[2], reverse=True)
    target = hwnds[0][0]
print("截图目标:", target)

if not target:
    print("NO_TARGET")
    sys.exit(1)

# PrintWindow 截图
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
out = "docs/p32_vizexcel_final.png"
img.save(out)
gdi32.SelectObject(hdc_mem, old)
gdi32.DeleteObject(bmp)
gdi32.DeleteDC(hdc_mem)
user32.ReleaseDC(0, hdc_screen)
print("截图:", out, "res=", res, f"{w}x{hh}")
