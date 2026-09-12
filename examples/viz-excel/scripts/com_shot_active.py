# -*- coding: utf-8 -*-
"""COM 激活 Excel + 点击 VizExcel 选项卡 + 全屏截图（避免窗口坐标偏移）。"""
import win32com.client, pythoncom, time, ctypes
from ctypes import wintypes
from PIL import ImageGrab
import uiautomation as auto

pythoncom.CoInitialize()
excel = win32com.client.Dispatch('Excel.Application')
excel.Visible = True
hwnd = excel.Hwnd
print("hwnd:", hwnd, hex(hwnd))
user32 = ctypes.windll.user32
user32.ShowWindow(hwnd, 9)
user32.SetForegroundWindow(hwnd)
time.sleep(1.2)

def find_tab(ctrl, name, depth=0, maxd=60):
    if depth > maxd:
        return None
    try:
        if ctrl.ControlTypeName == 'TabItemControl' and ctrl.Name == name:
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

# UIA 点击 VizExcel
for w in auto.GetRootControl().GetChildren():
    try:
        if w.ProcessId and w.ClassName in ('XLMAIN',):
            t = find_tab(w, 'VizExcel')
            if t:
                t.Click()
                print("已点击 VizExcel")
                break
    except Exception:
        continue
time.sleep(2.0)

img = ImageGrab.grab(all_screens=True)
img.save('docs/p56_vizexcel_current.png')
print("saved p56", img.size)
