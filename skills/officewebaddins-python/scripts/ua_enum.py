
import uiautomation as auto
# 找 Excel 主窗口
win = None
for w in auto.GetRootControl().GetChildren():
    try:
        if "XLMAIN" in w.ClassName or "Excel" in w.Name:
            win = w
            break
    except Exception:
        continue
if not win:
    print("未找到 Excel 主窗口")
else:
    print("Excel 窗口:", win.Name, win.ClassName, "Handle:", win.NativeWindowHandle)
    # 枚举前 3 层子控件，找任务窗格
    def walk(ctrl, depth=0, maxd=3):
        if depth > maxd: return
        for c in ctrl.GetChildren():
            try:
                ctrltype = c.ControlTypeName
                name = c.Name
                cls = c.ClassName
                if name or ctrltype in ("ButtonControl","PaneControl","DocumentControl"):
                    print("  "*depth + f"[{ctrltype}] name={name!r} cls={cls!r} hwnd={c.NativeWindowHandle}")
            except Exception:
                pass
            walk(c, depth+1, maxd)
    walk(win)
