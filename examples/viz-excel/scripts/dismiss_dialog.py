# -*- coding: utf-8 -*-
"""查找并点击 '抱歉/无法找到' 等模态错误对话框的确定按钮。"""
import uiautomation as auto
import time

def find_btn(ctrl, depth=0, maxd=10):
    if depth > maxd:
        return None
    try:
        if ctrl.ControlTypeName == "ButtonControl":
            return ctrl
    except Exception:
        return None
    try:
        for c in ctrl.GetChildren():
            r = find_btn(c, depth + 1, maxd)
            if r:
                return r
    except Exception:
        pass
    return None

root = auto.GetRootControl()
found = False
def walk(ctrl, depth=0, maxd=12):
    global found
    if depth > maxd or found:
        return
    try:
        ctype = ctrl.ControlTypeName
        name = ctrl.Name or ''
    except Exception:
        return
    if ctype in ("WindowControl", "DialogControl", "PaneControl") and \
       ("抱歉" in name or "无法" in name or "错误" in name or "不能" in name):
        print("对话框:", repr(name), "PID", ctrl.ProcessId, "type", ctype)
        btn = find_btn(ctrl)
        if btn:
            print("  点击按钮:", repr(btn.Name))
            btn.Click()
            time.sleep(0.5)
            found = True
            return
    try:
        for c in ctrl.GetChildren():
            walk(c, depth + 1, maxd)
    except Exception:
        pass

walk(root)
print("完成", "点击了确定" if found else "未找到对话框")
