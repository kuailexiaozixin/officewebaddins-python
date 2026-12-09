# -*- coding: utf-8 -*-
"""枚举所有 XLMAIN 窗口，定位 sideload 容器实例。"""
import ctypes
from ctypes import wintypes
user32 = ctypes.windll.user32
EnumWindows = user32.EnumWindows
GetWindowTextW = user32.GetWindowTextW
GetClassNameW = user32.GetClassNameW
GetWindowThreadProcessId = user32.GetWindowThreadProcessId

info = []
@ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
def cb(hwnd, lparam):
    cls = ctypes.create_unicode_buffer(256)
    GetClassNameW(hwnd, cls, 256)
    if cls.value == 'XLMAIN':
        buf = ctypes.create_unicode_buffer(512)
        GetWindowTextW(hwnd, buf, 512)
        pid = wintypes.DWORD()
        GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        rect = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        info.append((hwnd, pid.value, buf.value, rect.left, rect.top, rect.right, rect.bottom))
    return True
EnumWindows(cb, 0)
for h, p, t, l, tp, r, b in info:
    print("hwnd=%s pid=%s title=%r rect=(%d,%d,%d,%d)" % (h, p, t, l, tp, r, b))
if not info:
    print("NO_XLMAIN")
