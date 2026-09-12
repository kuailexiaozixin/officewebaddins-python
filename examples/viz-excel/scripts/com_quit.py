# -*- coding: utf-8 -*-
"""COM 正常关闭所有 Excel 实例（保存提示静默处理）。"""
import win32com.client
import pythoncom
pythoncom.CoInitialize()
try:
    excel = win32com.client.GetActiveObject('Excel.Application')
except Exception:
    excel = win32com.client.Dispatch('Excel.Application')
excel.DisplayAlerts = False
try:
    excel.Quit()
    print("已请求 Quit")
except Exception as e:
    print("Quit 失败:", e)
