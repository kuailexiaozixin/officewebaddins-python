# -*- coding: utf-8 -*-
# P20 修复：resid id 命名与图标文件名解耦（resid 可能被缩短以符合 ImageReferenceId MaxLength），
# 文件存在性改按 bt:Image DefaultValue URL 校验（URL 指向真实图标文件，不受 resid 命名影响）。
import re, os
from pathlib import Path

manifest = open("manifest.xml", encoding="utf-8").read()
refs = set(re.findall(r'<bt:Image[^>]*DefaultValue="([^"]+)"', manifest))
# URL 形如 https://127.0.0.1:3141/assets/icons/xxx.png，取 basename 与全 webroot 图片文件比对
webroot = Path("webroot")
all_png = {p.name for p in webroot.rglob("*.png")} if webroot.is_dir() else set()
ref_basenames = {u.rsplit("/", 1)[-1] for u in refs}
missing = sorted(ref_basenames - all_png)
extra = sorted(all_png - ref_basenames)
print("manifest bt:Image URL 数:", len(refs))
print("webroot 下 PNG 文件数:", len(all_png))
print("URL 指向但文件缺失:", missing)
print("文件存在但 manifest 未引用:", extra[:10], "(共%d)" % len(extra))
# 旧全局图标引用（Icon16/32/80 分组图标）检查
old_refs = re.findall(r'resid="(Icon16|Icon32|Icon80)"', manifest)
print("旧全局图标引用次数:", len(old_refs))
for old in ("Icon16", "Icon32", "Icon80"):
    url = re.search(r'<bt:Image id="%s" DefaultValue="([^"]+)"' % old, manifest)
    print(" ", old, "->", url.group(1) if url else "MISSING")
