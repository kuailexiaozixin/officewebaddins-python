# -*- coding: utf-8 -*-
"""COM 激活 Excel 并确保 VizExcel 容器窗口可见置前。"""
import win32com.client, pythoncom, time, ctypes
from ctypes import wintypes
pythoncom.CoInitialize()
excel = win32com.client.Dispatch('Excel.Application')
excel.Visible = True
print("窗口句柄(Application.Hwnd):", excel.Hwnd)
# 激活第一个可见窗口
try:
    user32 = ctypes.windll.user32
    user32.ShowWindow(excel.Hwnd, 9)
    user32.SetForegroundWindow(excel.Hwnd)
    print("已激活窗口 hwnd", excel.Hwnd)
except Exception as e:
    print("激活失败:", e)
time.sleep(1.0)
