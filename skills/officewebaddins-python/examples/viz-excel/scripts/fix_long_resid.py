# -*- coding: utf-8 -*-
"""P20 真机验证修复：manifest resid id 超长（>32，违反 ImageReferenceId MaxLength）导致
Excel 拒绝解析命令集、CustomTab 不渲染。将 4 个图表类型的 12 个 resid 缩短，纯 CRLF 精确替换。
另：check_icon_files.py 改用 bt:Image DefaultValue URL 校验文件存在性（不受 resid 命名影响）。
"""
import re
from pathlib import Path

MANIFEST = Path("manifest.xml")

# 缩短映射：超长 resid -> 短 resid（保持图命令前缀与三尺寸，均 <=32 字符）
SHORTEN = {
    "Icon_chart_echarts_candlestick_": "Icon_candlestick_",
    "Icon_chart_echarts_stack_guide_": "Icon_stack_guide_",
    "Icon_chart_echarts_circle_treemap_": "Icon_circle_treemap_",
    "Icon_chart_echarts_truncated_barh_": "Icon_truncated_barh_",
}

text = MANIFEST.read_text(encoding="utf-8", newline="")
orig_crlf = "\r\n" in text
print("CRLF 纯净(替换前):", orig_crlf, "| 孤立 LF 数:", text.count("\n") - text.count("\r\n"))

# 记录命中并替换
hits = {k: 0 for k in SHORTEN}
for old, new in SHORTEN.items():
    for suf in ("16", "32", "80"):
        o, n = old + suf, new + suf
        if len(o) <= 32:
            continue  # 只处理超长
        c = text.count(o)
        if c:
            text = text.replace(o, n)
            hits[old] += c
            print(f"  {o} ({len(o)}) -> {n} ({len(n)}) x{c}")

total = sum(hits.values())
print("共替换 resid 引用+定义:", total)
assert total >= 24, "预期每尺寸至少 2 处（引用+定义），未达预期"

# 校验无残留超长 id
ids = sorted(set(re.findall(r'id="([^"]+)"', text)))
long_after = [i for i in ids if len(i) > 32]
print("替换后超长(>32) id 数:", len(long_after), long_after)

# 校验缩短后无冲突（短 id 不应与已有 id 重复）
from collections import Counter
cnt = Counter(ids)
dup = [k for k, v in cnt.items() if v > 1 and "Icon_" in k]
print("重复 Icon_ id:", dup)

# 写回（保留 CRLF）
MANIFEST.write_text(text, encoding="utf-8", newline="")
after = MANIFEST.read_text(encoding="utf-8", newline="")
print("CRLF 纯净(替换后):", "\r\n" in after, "| 孤立 LF 数:", after.count("\n") - after.count("\r\n"))

# ---- 更新 check_icon_files.py：改按 DefaultValue URL 校验 ----
CF = Path("scripts/check_icon_files.py")
cf = CF.read_text(encoding="utf-8")
new_body = '''# -*- coding: utf-8 -*-
# P20 修复：resid id 命名与图标文件名解耦（resid 可能被缩短以符合 ImageReferenceId MaxLength），
# 文件存在性改按 bt:Image DefaultValue URL 校验（URL 指向真实图标文件，不受 resid 命名影响）。
import re, os
from pathlib import Path

manifest = open("manifest.xml", encoding="utf-8").read()
refs = set(re.findall(r'<bt:Image[^>]*DefaultValue="([^"]+)"', manifest))
icons_dir = Path("webroot") / "assets" / "icons"
files = {f.name for f in icons_dir.glob("*.png")} if icons_dir.is_dir() else set()
missing = sorted({os.path.basename(u) for u in refs if u.startswith("/assets/icons/")} - files)
urls_not_icon = sorted({u for u in refs if not u.startswith("/assets/icons/")})
print("manifest bt:Image URL 数:", len(refs))
print("图标文件数:", len(files))
print("URL 指向但文件缺失:", missing)
print("非 icons 目录的 bt:Image URL:", urls_not_icon[:10], "(共%d)" % len(urls_not_icon))
# 旧全局图标引用（Icon16/32/80 分组图标）检查
old_refs = re.findall(r'resid="(Icon16|Icon32|Icon80)"', manifest)
print("旧全局图标引用次数:", len(old_refs))
for old in ("Icon16", "Icon32", "Icon80"):
    url = re.search(r'<bt:Image id="%s" DefaultValue="([^"]+)"' % old, manifest)
    print(" ", old, "->", url.group(1) if url else "MISSING")
'''
CF.write_text(new_body, encoding="utf-8")
print("\ncheck_icon_files.py 已更新为按 DefaultValue URL 校验")
