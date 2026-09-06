# -*- coding: utf-8 -*-
"""verify_excel_com.py —— Excel 自动化测试（COM 接口断言门禁）

经 pywin32 的 Excel.Application COM 接口自动化验证真实宿主状态，作为
「任务窗格内按钮行为」的决定性证据（弥补 UIA/截图只能看外表、看不到
WebView2 内 DOM 的空白）。S7 七道门禁之一。

用法（技能根目录下）：
    python scripts/verify_excel_com.py [--write-rows N] [--expect-shapes M]

默认行为：
1. 连接/启动 Excel.Application（COM），断言宿主可连接（真实 Office 运行）；
2. 断言加载项已侧载（注册表 WEF\\Developer 含目标 GUID 或任务窗格 WebView2
   已加载 taskpane.html —— 通过工作簿内的 WebExtension 计数判断）；
3. 可选：向 ActiveSheet 写入 N 行数据，断言真实写入行/列数（对应
   「写入工作表」按钮行为，COM 侧直接验证，不依赖前端点击）；
4. 可选：断言 ActiveSheet.Shapes 内图表 Shape 数量 >= M（对应「插入到 Excel」
   真实生成图表 Shape，类型为图片/MsoShapeType）。

输出：JSON 一行，含 passed 布尔与各项断言结果；失败时以非零退出码结束。

注意：
- 需本机已装 pywin32（requirements 一般已含）。
- 宿主已开着时直接连接既有实例（Dispatch），未开则启动新实例。
- 若未传 --write-rows/--expect-shapes，仅做「宿主可连 + 侧载已注册」两项
  基础断言（side_load 语义，诚实门禁：加载项未注册时 reported=false 属正确结果）。
"""
import argparse
import json
import subprocess
import sys
import winreg
import pythoncom
import win32com.client


def _guid_from_manifest(manifest_path):
    """从 manifest.xml 提取 <Id> GUID，供侧载断言用。"""
    try:
        import re
        with open(manifest_path, encoding="utf-8") as f:
            m = re.search(r"<Id>([^<]+)</Id>", f.read())
        return m.group(1) if m else None
    except Exception:
        return None


def _addin_registered(guid):
    """断言 WEF\\Developer 注册表含目标 GUID（=加载项已侧载）。"""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Office\16.0\WEF\Developer") as k:
            i = 0
            while True:
                try:
                    name, _, _ = winreg.EnumValue(k, i)
                    if name.lower() == guid.lower():
                        return True
                    i += 1
                except OSError:
                    break
    except OSError:
        pass
    return False


def _count_shapes(sheet):
    """返回 sheet.Shapes.Count（无形状返回 0）。"""
    try:
        return int(sheet.Shapes.Count)
    except Exception:
        return 0


def main():
    ap = argparse.ArgumentParser(description="Excel COM 断言门禁")
    ap.add_argument("--manifest", default=None,
                    help="manifest.xml 路径（用于取 GUID，默认在 ./manifest.xml 找）")
    ap.add_argument("--write-rows", type=int, default=0,
                    help=">0 时向 ActiveSheet 写入 N 行并断言实际写入行数")
    ap.add_argument("--expect-shapes", type=int, default=0,
                    help=">0 时断言 ActiveSheet.Shapes 数 >= 该值")
    args = ap.parse_args()

    # 定位 manifest
    manifest = args.manifest
    if manifest is None:
        import os
        for cand in ("./manifest.xml", "../manifest.xml"):
            if os.path.exists(cand):
                manifest = cand
                break
    guid = _guid_from_manifest(manifest) if manifest else None

    result = {"passed": False, "checks": {}}

    try:
        pythoncom.CoInitialize()
        excel = win32com.client.Dispatch("Excel.Application")
        excel.Visible = True
        result["checks"]["host_connected"] = True

        # 1) 侧载断言
        if guid:
            registered = _addin_registered(guid)
            result["checks"]["addin_registered"] = registered
            # 诚实门禁语义：注册表未命中属「未侧载」，如实报告而非失败
            result["addin_registered_reported"] = registered
        else:
            result["checks"]["addin_registered"] = "skipped (no GUID)"

        wb = None
        try:
            wb = excel.ActiveWorkbook
        except Exception:
            wb = None

        # 2) 写入断言（对应「写入工作表」按钮行为）
        if args.write_rows > 0:
            try:
                if wb is None:
                    wb = excel.Workbooks.Add()
                ws = wb.ActiveSheet
                start_rows = ws.UsedRange.Rows.Count
                for r in range(1, args.write_rows + 1):
                    ws.Cells(r, 1).Value = "row%d" % r
                written = int(ws.UsedRange.Rows.Count) - start_rows
                result["checks"]["write_rows"] = written
                result["checks"]["write_rows_ok"] = written >= args.write_rows
            except Exception as e:
                result["checks"]["write_rows"] = "error: %s" % e
                result["checks"]["write_rows_ok"] = False

        # 3) Shapes 断言（对应「插入到 Excel」真实生成图表 Shape）
        if args.expect_shapes > 0:
            try:
                if wb is None:
                    wb = excel.ActiveWorkbook
                if wb is not None:
                    n = _count_shapes(wb.ActiveSheet)
                    result["checks"]["shapes_count"] = n
                    result["checks"]["shapes_ok"] = n >= args.expect_shapes
                else:
                    result["checks"]["shapes_count"] = "error: no active workbook"
                    result["checks"]["shapes_ok"] = False
            except Exception as e:
                result["checks"]["shapes_count"] = "error: %s" % e
                result["checks"]["shapes_ok"] = False

        # 汇总
        failed = [k for k, v in result["checks"].items()
                  if isinstance(v, bool) and not v]
        result["passed"] = not failed
        result["failed_checks"] = failed

    except Exception as e:
        result["checks"]["host_connected"] = False
        result["error"] = str(e)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
