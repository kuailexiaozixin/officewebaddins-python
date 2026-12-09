# -*- coding: utf-8 -*-
"""激活指定 hwnd 的 Excel 窗口，用 PrintWindow 截图（可靠）。"""
import ctypes, sys, time
from ctypes import wintypes
from PIL import Image

hwnd = int(sys.argv[1], 16)
out = sys.argv[2]
user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
user32.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, wintypes.UINT]
user32.PrintWindow.restype = wintypes.BOOL
user32.SetForegroundWindow(hwnd)
user32.ShowWindow(hwnd, 9)
time.sleep(1.0)

rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
w, h = rect.right - rect.left, rect.bottom - rect.top
print("hwnd", hex(hwnd), "rect", w, h)
if w <= 0 or h <= 0:
    sys.exit(1)
hdc_screen = user32.GetDC(0)
hdc_mem = gdi32.CreateCompatibleDC(hdc_screen)
bmp = gdi32.CreateCompatibleBitmap(hdc_screen, w, h)
old = gdi32.SelectObject(hdc_mem, bmp)
res = user32.PrintWindow(hwnd, hdc_mem, 2)

class BIH(ctypes.Structure):
    _fields_ = [("biSize", wintypes.DWORD), ("biWidth", ctypes.c_long),
                ("biHeight", ctypes.c_long), ("biPlanes", wintypes.WORD),
                ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", ctypes.c_long),
                ("biYPelsPerMeter", ctypes.c_long), ("biClrUsed", wintypes.DWORD),
                ("biClrImportant", wintypes.DWORD)]
bmi = BIH(); bmi.biSize = ctypes.sizeof(BIH); bmi.biWidth = w; bmi.biHeight = -h
bmi.biPlanes = 1; bmi.biBitCount = 32
data = ctypes.create_string_buffer(w * h * 4)
gdi32.GetDIBits(hdc_mem, bmp, 0, h, data, ctypes.byref(bmi), 0)
img = Image.frombuffer("RGBA", (w, h), data.raw, "raw", "BGRA", 0, 1).convert("RGB")
img.save(out)
gdi32.SelectObject(hdc_mem, old); gdi32.DeleteObject(bmp); gdi32.DeleteDC(hdc_mem)
user32.ReleaseDC(0, hdc_screen)
print("saved", out, "res", res)
