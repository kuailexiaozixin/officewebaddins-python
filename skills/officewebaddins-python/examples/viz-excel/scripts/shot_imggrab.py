# -*- coding: utf-8 -*-
"""PIL ImageGrab 抓取指定 hwnd 屏幕区域，先激活窗口。"""
import ctypes, sys, time
from ctypes import wintypes
from PIL import ImageGrab

hwnd = int(sys.argv[1], 16)
out = sys.argv[2]
user32 = ctypes.windll.user32
user32.ShowWindow(hwnd, 9)
user32.SetForegroundWindow(hwnd)
time.sleep(0.8)
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
left, top, right, bottom = rect.left, rect.top, rect.right, rect.bottom
print("bbox", left, top, right, bottom)
img = ImageGrab.grab(bbox=(left, top, right, bottom), all_screens=True)
img.save(out)
print("saved", out, img.size)
