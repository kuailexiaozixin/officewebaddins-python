import ctypes, sys, time
from ctypes import wintypes
user32 = ctypes.windll.user32
hwnd = int(sys.argv[1], 16)
user32.ShowWindow(hwnd, 9)  # SW_RESTORE
user32.SetForegroundWindow(hwnd)
time.sleep(1.0)
# 检查 rect
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
print("rect", rect.left, rect.top, rect.right, rect.bottom)
