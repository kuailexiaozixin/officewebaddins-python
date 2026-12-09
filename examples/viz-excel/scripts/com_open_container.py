# -*- coding: utf-8 -*-
"""COM 打开 sideload 容器 xlsx，强制加载 VizExcel 加载项。"""
import win32com.client
import os, time

container = r"C:\Users\贺新\AppData\Local\VizExcel\Office add-in BE04E3DA-FA0E-4C7D-8B17-E04CF76B99EC.xlsx"
excel = win32com.client.Dispatch('Excel.Application')
excel.Visible = True
print("Excel 已连接, PID?", excel.Hwnd)
print("容器存在:", os.path.exists(container))
try:
    wb = excel.Workbooks.Open(container)
    print("已打开容器:", wb.Name)
except Exception as e:
    print("打开失败:", e)
