# -*- coding: utf-8 -*-
"""UIA 枚举 Excel 窗口树，定位任务窗格中的「一键演示」按钮（WebView2 内容也走 UIA）。"""
import sys
import uiautomation as auto

def walk(ctrl, depth, out, max_depth=12):
    if depth > max_depth:
        return
    try:
        ctype = ctrl.ControlTypeName
        name = ctrl.Name
    except Exception:
        return
    line = "  " * depth + f"[{ctype}] name={name!r} cls={ctrl.ClassName!r} aid={ctrl.AutomationId!r}"
    out.append(line)
    try:
        for c in ctrl.GetChildren():
            walk(c, depth + 1, out, max_depth)
    except Exception as e:
        out.append("  " * depth + f"  <err>{e}</err>")

def main():
    # 找 Excel 主窗口
    excel = None
    for w in auto.GetRootControl().GetChildren():
        try:
            if "Excel" in w.Name or w.ClassName == "XLMAIN":
                excel = w
                break
        except Exception:
            continue
    if not excel:
        print("NO_EXCEL")
        return
    print("EXCEL:", excel.Name, excel.ClassName, hex(excel.NativeWindowHandle or 0))
    out = []
    walk(excel, 0, out, max_depth=14)
    text = "\n".join(out)
    with open("docs/ua_tree_p23.txt", "w", encoding="utf-8") as f:
        f.write(text)
    # 关键词命中
    for kw in ["一键演示", "示例", "演示", "读取选区", "图表"]:
        hits = [l for l in out if kw in l]
        if hits:
            print(f"\n== 命中 {kw} ==")
            for h in hits[:8]:
                print(h)

if __name__ == "__main__":
    main()
