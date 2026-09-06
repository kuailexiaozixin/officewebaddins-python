# -*- coding: utf-8 -*-
"""UIA 深度探测 Excel Ribbon：枚举每个选项卡及其下的按钮/菜单，
搜索 VizExcel 相关命令，判断命令是否被解析到某个选项卡下。

用法：python scripts/probe_ribbon_deep.py [excel_pid]
"""
import sys
import uiautomation as auto

KEYWORDS = ("Viz", "图表", "Excel", "面板", "读取")


def find_excel_window():
    root = auto.GetRootControl()
    for w in root.GetChildren():
        try:
            if w.ProcessId and w.ControlTypeName in ("WindowControl", "PaneControl") and w.ClassName == "XLMAIN":
                return w
        except Exception:
            continue
    return None


def describe(ctrl, max_len=40):
    try:
        name = ctrl.Name or ""
        aid = ctrl.AutomationId or ""
        ct = ctrl.ControlTypeName or ""
    except Exception:
        return "", "", ""
    return name, aid, ct


def main():
    excel = find_excel_window()
    if excel is None:
        print("FAIL: 未找到 Excel 主窗口")
        return 1
    print(f"Excel 主窗口 pid={excel.ProcessId}")

    tabs = []
    def find_tabs(c, depth=0):
        if depth > 40:
            return
        try:
            if c.ControlTypeName == "TabItemControl":
                tabs.append(c)
                return
            for ch in c.GetChildren():
                find_tabs(ch, depth + 1)
        except Exception:
            return
    find_tabs(excel)

    print(f"\n共 {len(tabs)} 个选项卡。逐项展开按钮：\n")
    hit = []
    for t in tabs:
        name, aid, _ = describe(t)
        print(f"== Tab: {name!r} (aid={aid!r}) ==")
        # 展开该 tab 下的按钮（Button / MenuItem / SplitButton / Custom）
        def walk(c, d=0):
            if d > 25:
                return
            try:
                ctype = c.ControlTypeName
                cname = c.Name or ""
            except Exception:
                return
            if ctype in ("ButtonControl", "MenuItemControl", "SplitButtonControl",
                         "MenuControl", "TabItemControl"):
                if any(k in cname for k in KEYWORDS):
                    hit.append((name, cname, ctype, c.AutomationId or ""))
            for ch in c.GetChildren():
                walk(ch, d + 1)
        walk(t)
    print("\n=== 含关键字的控件 ===")
    if hit:
        for tab, n, ct, aid in hit:
            print(f"  Tab={tab!r} 控件={n!r} 类型={ct} aid={aid!r}")
    else:
        print("  无（VizExcel 命令未出现在任何选项卡下）")
    print("RESULT:", "FOUND_VISIBLE" if hit else "NOT_FOUND")
    return 0


if __name__ == "__main__":
    sys.exit(main())
