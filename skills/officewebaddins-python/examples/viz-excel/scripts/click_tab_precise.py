# -*- coding: utf-8 -*-
"""UIA 精确点击 VizExcel 选项卡并截图。"""
import ctypes, sys, time
from ctypes import wintypes
from PIL import ImageGrab
import uiautomation as auto

hwnd = int(sys.argv[1], 16)
out = sys.argv[2]
pid = int(sys.argv[3])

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

# 列出所有 TabItem
tabs = []
def collect(ctrl, depth=0, maxd=50):
    if depth > maxd:
        return
    try:
        if ctrl.ControlTypeName == "TabItemControl":
            tabs.append(ctrl)
    except Exception:
        pass
    try:
        for c in ctrl.GetChildren():
            collect(c, depth + 1, maxd)
    except Exception:
        pass
collect(win)
print("TabItem 数量:", len(tabs))
for t in tabs:
    print("  tab:", repr(t.Name))

# 点击 VizExcel
target = None
for t in tabs:
    if t.Name == "VizExcel":
        target = t
        break
if not target:
    for t in tabs:
        if "VizExcel" in t.Name or "viz" in t.Name.lower():
            target = t
            break
if target:
    target.Click()
    print("已点击:", repr(target.Name))
    time.sleep(2.0)
else:
    print("未找到 VizExcel 选项卡")

user32 = ctypes.windll.user32
user32.SetForegroundWindow(hwnd)
user32.ShowWindow(hwnd, 9)
time.sleep(0.8)
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
img = ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom), all_screens=True)
img.save(out)
print("saved", out, img.size)
