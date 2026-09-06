# -*- coding: utf-8 -*-
"""UIA 探测 Excel Ribbon 选项卡栏：枚举所有 TabItem 控件，检查是否有 VizExcel。

用法：python scripts/probe_ribbon.py [excel_pid]
（不传 PID 时自动找第一个 EXCEL.EXE 主窗口）

原理：Windows UI Automation 可以枚举 Excel 功能区（Ribbon）的选项卡
（ControlType=TabItem），从而"看到"选项卡栏里到底有哪些 Tab——
这是无法通过 CDP（WebView2 只连加载项页面）获取的宿主 UI 信息。
"""
import sys
import uiautomation as auto


def find_excel_window():
    root = auto.GetRootControl()
    for w in root.GetChildren():
        try:
            if w.ProcessId and w.ControlTypeName in ("WindowControl", "PaneControl"):
                if w.ClassName == "XLMAIN":
                    return w
        except Exception:
            continue
    return None


def walk_tabs(ctrl, found, depth=0, max_depth=40):
    if depth > max_depth:
        return
    try:
        ctype = ctrl.ControlTypeName
    except Exception:
        return
    if ctype == "TabItemControl":
        try:
            name = ctrl.Name
            aid = ctrl.AutomationId
        except Exception:
            name, aid = "", ""
        found.append((depth, name, aid))
    try:
        children = ctrl.GetChildren()
    except Exception:
        return
    for c in children:
        walk_tabs(c, found, depth + 1, max_depth)


def main():
    pid = sys.argv[1] if len(sys.argv) > 1 else None
    excel = find_excel_window()
    if excel is None:
        print("FAIL: 未找到 Excel 主窗口（XLMAIN）。请确认 Excel 正在运行。")
        return 1
    print(f"找到 Excel 主窗口: name={excel.Name!r} class={excel.ClassName} pid={excel.ProcessId}")
    found = []
    walk_tabs(excel, found)
    print(f"\n共发现 {len(found)} 个 TabItem 控件:")
    names = []
    for depth, name, aid in found:
        names.append(name)
        print(f"  depth={depth} name={name!r} automationId={aid!r}")
    viz = [n for n in names if "Viz" in n or "Excel" == n or "Excel" in n]
    print("\n包含 'Viz' 的选项卡:", viz if viz else "无")
    print("RESULT:", "HAS_VIZEXCEL" if any("Viz" in n for n in names) else "NO_VIZEXCEL")
    return 0


if __name__ == "__main__":
    sys.exit(main())
