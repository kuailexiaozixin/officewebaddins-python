# -*- coding: utf-8 -*-
import re
manifest = open("manifest.xml", "r", encoding="utf-8").read()

# 查看所有 bt:Image 元素（含 res 节定义与引用）
imgs_all = re.findall(r"<bt:Image[^>]*/?>", manifest)
print("全部 <bt:Image> 元素数:", len(imgs_all))
for i in imgs_all[:6]:
    print("  ", i)
print("  ...")
for i in imgs_all[-6:]:
    print("  ", i)

# 统计 resid 引用次数分布
resids = re.findall(r'resid="([^"]+)"', manifest)
from collections import Counter
print("\nresid 出现总数:", len(resids))
print("resid 唯一数:", len(set(resids)))
print("Top resid:", Counter(resids).most_common(8))
