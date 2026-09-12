# -*- coding: utf-8 -*-
"""UIA 枚举指定 PID 的 Excel 窗口中所有 TabItem，确认 VizExcel 是否加载。"""
import sys
import uiautomation as auto

def find_window_by_pid(pid):
    for w in auto.GetRootControl().GetChildren():
        try:
            if w.ProcessId == pid and w.ClassName in ("XLMAIN", "PaneControl"):
                return w
        except Exception:
            continue
    return None

pid = int(sys.argv[1])
win = find_window_by_pid(pid)
if not win:
    # 退路：任意 XLMAIN
    for w in auto.GetRootControl().GetChildren():
        try:
            if w.ClassName == "XLMAIN":
                win = w
                break
        except Exception:
            continue
if not win:
    print("NO_WINDOW")
    sys.exit(1)
print("窗口:", win.Name, "PID", win.ProcessId, "type", win.ControlTypeName)

tabs = []
def walk_tabs(ctrl, depth=0, maxd=40):
    if depth > maxd:
        return
    try:
        ctype = ctrl.ControlTypeName
    except Exception:
        return
    if ctype == "TabItemControl":
        try:
            tabs.append(ctrl.Name)
        except Exception:
            pass
    try:
        for c in ctrl.GetChildren():
            walk_tabs(c, depth + 1, maxd)
    except Exception:
        pass

walk_tabs(win)
print("TabItem 数量:", len(tabs))
for name in tabs:
    print("  tab:", name)
