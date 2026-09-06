# -*- coding: utf-8 -*-
"""切换到 VizExcel 选项卡并截图，验证图标渲染状态。"""
import ctypes, sys, time
from ctypes import wintypes
import uiautomation as auto

# 1) 用 UIA 找 Excel 主窗口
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

# 2) 找 VizExcel TabItem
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
r = tab.BoundingRectangle
print("VizExcel tab rect:", r.left, r.top, r.right, r.bottom)
tab.Click()
time.sleep(2)

# 3) 枚举 XLMAIN 窗口句柄并置前
user32 = ctypes.windll.user32
WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
user32.EnumWindows.restype = wintypes.BOOL
hwnds = []
def cb(h, p):
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
    if pid.value == excel.ProcessId:
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(h, cls, 64)
        if cls.value == "XLMAIN":
            hwnds.append(h)
    return True
user32.EnumWindows(WNDENUMPROC(cb), 0)
print("XLMAIN hwnds:", hwnds)
if hwnds:
    user32.SetForegroundWindow(hwnds[0])
    print("FOREGROUND", hwnds[0])
