# -*- coding: utf-8 -*-
"""用 PrintWindow (ctypes) 截取 Excel 主窗口渲染内容，绕过前台/遮挡/硬件加速限制。
输出：docs/research/excel_printwindow.png
"""
import ctypes
from ctypes import wintypes
from PIL import Image
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "docs" / "research" / "excel_printwindow.png"

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

# 1) 找 Excel 主窗口 HWND
hwnd = None
EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
buf = ctypes.create_unicode_buffer(512)


def cb(h, _):
    global hwnd
    if not user32.IsWindowVisible(h):
        return True
    cls = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(h, cls, 256)
    if cls.value == "XLMAIN":
        hwnd = h
        return False
    return True


user32.EnumWindows(EnumWindowsProc(cb), 0)
if not hwnd:
    print("FAIL: 未找到 Excel 主窗口 (XLMAIN)")
    raise SystemExit(1)
print("Excel HWND:", hwnd)

# 2) 窗口尺寸
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
w, h = rect.right - rect.left, rect.bottom - rect.top
print("rect:", (rect.left, rect.top, rect.right, rect.bottom), "size:", (w, h))
if w <= 0 or h <= 0:
    print("FAIL: 窗口尺寸无效")
    raise SystemExit(1)

# 3) PrintWindow 到 DIB
hdc_screen = user32.GetDC(0)
hdc_mem = gdi32.CreateCompatibleDC(hdc_screen)
bmp = gdi32.CreateCompatibleBitmap(hdc_screen, w, h)
old = gdi32.SelectObject(hdc_mem, bmp)
# PW_RENDERFULLCONTENT = 2（含 DX 渲染内容）
res = user32.PrintWindow(hwnd, hdc_mem, 2)
print("PrintWindow result:", res)

# 4) 读像素
class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wintypes.DWORD), ("biWidth", ctypes.c_long),
                ("biHeight", ctypes.c_long), ("biPlanes", wintypes.WORD),
                ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", ctypes.c_long),
                ("biYPelsPerMeter", ctypes.c_long), ("biClrUsed", wintypes.DWORD),
                ("biClrImportant", wintypes.DWORD)]

bmi = BITMAPINFOHEADER()
bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
bmi.biWidth = w
bmi.biHeight = -h  # top-down
bmi.biPlanes = 1
bmi.biBitCount = 32
bmi.biCompression = 0
data = ctypes.create_string_buffer(w * h * 4)
gdi32.GetDIBits(hdc_mem, bmp, 0, h, data, ctypes.byref(bmi), 0)

img = Image.frombuffer("RGBA", (w, h), data.raw, "raw", "BGRA", 0, 1)
img = img.convert("RGB")
OUT.parent.mkdir(parents=True, exist_ok=True)
img.save(OUT)
print("saved:", OUT, img.size, "bytes:", OUT.stat().st_size)

gdi32.SelectObject(hdc_mem, old)
gdi32.DeleteObject(bmp)
gdi32.DeleteDC(hdc_mem)
user32.ReleaseDC(0, hdc_screen)
