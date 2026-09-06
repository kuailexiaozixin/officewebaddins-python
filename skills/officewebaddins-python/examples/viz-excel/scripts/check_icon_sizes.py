# -*- coding: utf-8 -*-
"""核验 manifest 中每个 bt:Image size 声明与实际 PNG 像素尺寸的一致性。"""
import re, os
from PIL import Image

BASE = r'C:\Users\贺新\.workbuddy\skills\OfficeWebAddIns-Python\viz-excel\webroot'
MANIFEST = r'C:\Users\贺新\.workbuddy\skills\OfficeWebAddIns-Python\viz-excel\manifest.xml'

manifest = open(MANIFEST, encoding='utf-8').read()

images = re.findall(r'<bt:Image size="(\d+)" resid="([^"]+)"', manifest)
url_map = {}
for m in re.finditer(r'<bt:Image id="([^"]+)" DefaultValue="([^"]+)"', manifest):
    url_map[m.group(1)] = m.group(2)

mismatch = []
missing = []
ok = 0
checked = set()
for size, resid in images:
    if resid not in url_map:
        continue
    url = url_map[resid]
    m = re.search(r'https://127\.0\.0\.1:3141(/assets/[^"]+)', url)
    if not m:
        continue
    rel = m.group(1).lstrip('/')
    fpath = os.path.join(BASE, rel)
    if not os.path.exists(fpath):
        missing.append((size, resid, rel))
        continue
    if (resid, size) in checked:
        continue
    checked.add((resid, size))
    img = Image.open(fpath)
    if img.size != (int(size), int(size)):
        mismatch.append((size, resid, img.size, rel))
    else:
        ok += 1

print('唯一(resid,size)核验数:', len(checked))
print('尺寸匹配正常:', ok)
print('文件缺失:', len(missing))
for m in missing[:6]:
    print('  MISSING', m)
print('尺寸不匹配:', len(mismatch))
for m in mismatch[:40]:
    print('  MISMATCH', m)
