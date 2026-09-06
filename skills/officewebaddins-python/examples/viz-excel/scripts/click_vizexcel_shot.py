# -*- coding: utf-8 -*-
"""UIA 点击指定 hwnd 窗口的 VizExcel 选项卡并立即截图（要求3 分组验证留证）。"""
import ctypes, sys, time
from ctypes import wintypes
import uiautomation as auto
from PIL import ImageGrab

hwnd = int(sys.argv[1], 16)
out = sys.argv[2]
pid = int(sys.argv[3])
user32 = ctypes.windll.user32

# 定位指定句柄窗口：优先精确句柄匹配，再按标题回退
win = None
for w in auto.GetRootControl().GetChildren():
    try:
        if w.ProcessId == pid and w.ClassName in ("XLMAIN", "WindowControl", "PaneControl"):
            h = 0
            try:
                h = w.NativeWindowHandle
            except Exception:
                pass
            if h == hwnd:
                win = w
                break
    except Exception:
        continue
if win is None:
    for w in auto.GetRootControl().GetChildren():
        try:
            if w.ProcessId == pid and w.ClassName in ("XLMAIN", "WindowControl", "PaneControl"):
                if "Office add-in" in w.Name:
                    win = w
                    break
        except Exception:
            continue
if not win:
    print("NO_WIN")
    sys.exit(1)
print("窗口:", win.Name, "hwnd", hwnd)

# 收集 TabItem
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
print("TabItem:", [t.Name for t in tabs])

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
    time.sleep(2.5)
else:
    print("未找到 VizExcel 选项卡")

real_hwnd = 0
try:
    real_hwnd = win.NativeWindowHandle
except Exception:
    real_hwnd = hwnd
user32.ShowWindow(real_hwnd, 3)  # SW_MAXIMIZE
user32.SetForegroundWindow(real_hwnd)
time.sleep(1.0)
# 用窗口自身 BoundingRectangle 截图（避免句柄解析问题）
br = None
try:
    br = win.BoundingRectangle
except Exception:
    pass
if br is None or (br.right - br.left) <= 0:
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    box = (rect.left, rect.top, rect.right, rect.bottom)
else:
    box = (br.left, br.top, br.right, br.bottom)
print("box:", box)
img = ImageGrab.grab(bbox=box, all_screens=True)
img.save(out)
print("saved", out, img.size)
