# -*- coding: utf-8 -*-
"""读取 EasyShu 示例工作簿结构：sheet 名 + 各 sheet 前 N 行数据预览（纯标准库解析 xlsx zip）。"""
import sys, zipfile, re
from xml.etree import ElementTree as ET

NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}

def col_to_idx(ref):
    m = re.match(r"([A-Z]+)(\d+)", ref)
    letters, num = m.group(1), int(m.group(2))
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1, num - 1  # 0-based col, 0-based row

def preview(path, max_rows=8, max_cols=14):
    print(f"\n===== {path} =====")
    try:
        z = zipfile.ZipFile(path)
    except Exception as e:
        print("  无法打开:", e); return
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    sheets = []
    for sh in wb.find("m:sheets", NS):
        sheets.append((sh.get("name"), sh.get(f"{{{NS['r']}}}id")))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    rid2target = {r.get("Id"): r.get("Target") for r in rels}
    shared = []
    try:
        ss = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in ss.find("m:si", NS):
            texts = [t.text or "" for t in si.iter(f"{{{NS['m']}}}t")]
            shared.append("".join(texts))
    except KeyError:
        pass
    for name, rid in sheets:
        target = rid2target.get(rid, "")
        if not target.startswith("xl/"):
            target = "xl/" + target.lstrip("/")
        try:
            data = ET.fromstring(z.read(target))
        except Exception as e:
            print(f"  [sheet] {name}: 读取失败 {e}"); continue
        rows_out = []
        total_rows = 0
        for row in data.iter(f"{{{NS['m']}}}row"):
            total_rows += 1
            cells = {}
            for c in row.findall(f"{{{NS['m']}}}c"):
                ref = c.get("r"); t = c.get("t")
                v = c.find(f"{{{NS['m']}}}v")
                if v is None:
                    continue
                ci, _ = col_to_idx(ref)
                val = v.text
                if t == "s":
                    try: val = shared[int(val)]
                    except Exception: pass
                elif t == "inlineStr":
                    isel = c.find(f"{{{NS['m']}}}is")
                    val = "".join(x.text or "" for x in isel.iter(f"{{{NS['m']}}}t")) if isel is not None else val
                cells[ci] = val
            if cells:
                maxc = max(cells) + 1
                rows_out.append([cells.get(i, "") for i in range(min(maxc, max_cols))])
            if len(rows_out) >= max_rows:
                break
        print(f"  [sheet] {name}  (xml 行数 {total_rows})")
        for r in rows_out:
            print("     ", r)

if __name__ == "__main__":
    for p in sys.argv[1:]:
        preview(p)
