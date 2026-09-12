# -*- coding: utf-8 -*-
"""点击 VizExcel 选项卡并 ImageGrab 截图。"""
import ctypes, sys, time
from ctypes import wintypes
from PIL import ImageGrab
import uiautomation as auto

hwnd = int(sys.argv[1], 16)
out = sys.argv[2]
pid = int(sys.argv[3])

# 找窗口
win = None
for w in auto.GetRootControl().GetChildren():
    try:
        if w.ProcessId == pid and w.ClassName in ("XLMAIN", "WindowControl", "PaneControl"):
            win = w
            break
    except Exception:
        continue
if not win:
    print("NO_WIN")
    sys.exit(1)

def find_tab(ctrl, name, depth=0, maxd=40):
    if depth > maxd:
        return None
    try:
        if ctrl.ControlTypeName == "TabItemControl" and ctrl.Name == name:
            return ctrl
    except Exception:
        pass
    try:
        for c in ctrl.GetChildren():
            r = find_tab(c, name, depth + 1, maxd)
            if r:
                return r
    except Exception:
        pass
    return None

tab = find_tab(win, "VizExcel")
if tab:
    tab.Click()
    print("已点击 VizExcel 选项卡")
    time.sleep(2.0)
else:
    print("未找到 VizExcel 选项卡")

# 前台截图
user32 = ctypes.windll.user32
user32.SetForegroundWindow(hwnd)
user32.ShowWindow(hwnd, 9)
time.sleep(0.8)
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
img = ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom), all_screens=True)
img.save(out)
print("saved", out, img.size)
