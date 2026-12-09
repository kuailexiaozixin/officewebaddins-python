# -*- coding: utf-8 -*-
"""深度枚举 Excel 窗口树（含任务窗格 WebView2 accessibility 文本），确认前端显示状态。"""
import uiautomation as auto

out = []

def walk(ctrl, depth, out, max_depth=20):
    if depth > max_depth:
        return
    try:
        ctype = ctrl.ControlTypeName
        name = ctrl.Name or ""
    except Exception:
        return
    if name or ctype in ("DocumentControl", "TextControl", "ButtonControl", "EditControl"):
        out.append("  " * depth + f"[{ctype}] {name!r}")
    try:
        for c in ctrl.GetChildren():
            walk(c, depth + 1, out, max_depth)
    except Exception:
        pass

root = auto.GetRootControl()
for w in root.GetChildren():
    try:
        nm = w.Name or ""
        if "Excel" in nm or w.ClassName == "XLMAIN":
            out.append(f"=== 窗口: {nm} | cls={w.ClassName} ===")
            walk(w, 1, out, max_depth=18)
    except Exception:
        continue

text = "\n".join(out)
with open("docs/ua_tree_p24_full.txt", "w", encoding="utf-8") as f:
    f.write(text)
print("总行数:", len(out))
for kw in ["一键演示", "示例", "图表已生成", "演示", "density2d", "读取", "已载入", "失败", "渲染", "就绪", "写入", "推荐", "正在生成", "错误", "加载"]:
    hits = [l for l in out if kw in l]
    if hits:
        print(f"\n== 命中 {kw} ({len(hits)}) ==")
        for h in hits[:8]:
            print(h)
