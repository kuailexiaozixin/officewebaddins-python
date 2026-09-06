# -*- coding: utf-8 -*-
"""COM 查询当前 Excel 加载项信息：名称/来源/路径/版本。"""
import win32com.client
import sys, time

def query():
    try:
        excel = win32com.client.Dispatch('Excel.Application')
        print("Excel PID:", excel.Hwnd if hasattr(excel, 'Hwnd') else '?')
        print("Version:", excel.Version)
        print("AddIns count:", excel.AddIns.Count)
        for i in range(1, excel.AddIns.Count + 1):
            ai = excel.AddIns.Item(i)
            try:
                print("  AddIn[%d] Name=%s Path=%s Installed=%s" % (
                    i, ai.Name, ai.Path, ai.Installed))
            except Exception as e:
                print("  AddIn[%d] err=%s" % (i, e))
        # 列出所有 COMAddIns
        try:
            print("COMAddIns count:", excel.COMAddIns.Count)
            for i in range(1, excel.COMAddIns.Count + 1):
                ca = excel.COMAddIns.Item(i)
                print("  COMAddIn[%d] ProgID=%s Desc=%s Connect=%s" % (i, ca.ProgID, ca.Description, ca.Connect))
        except Exception as e:
            print("COMAddIns err:", e)
    except Exception as e:
        print("COM ERROR:", e)

if __name__ == '__main__':
    query()
