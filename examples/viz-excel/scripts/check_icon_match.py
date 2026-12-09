# -*- coding: utf-8 -*-
import re, os, glob

manifest = open("manifest.xml", "r", encoding="utf-8").read()

# 提取所有 FunctionName
fns = re.findall(r"<FunctionName[^>]*>([^<]+)</FunctionName>", manifest)
print("FunctionName 总数:", len(fns), "唯一:", len(set(fns)))

# 提取图标文件名前缀
files16 = sorted(glob.glob(os.path.join("webroot","assets","icons","*_16.png")))
prefixes = sorted(set(os.path.basename(f).replace("_16.png","") for f in files16))
print("图标前缀总数:", len(prefixes))

set_fns = set(fns)
set_icons = set(prefixes)
print("FunctionName 有但图标没有:", sorted(set_fns - set_icons))
print("图标有但 FunctionName 没有:", sorted(set_icons - set_fns))

# 统计 manifest 中 bt:Image 引用情况
imgs = re.findall(r"<bt:Image[^>]*size=\"(\d+)\"[^>]*resid=\"([^\"]+)\"", manifest)
from collections import Counter
print("bt:Image 引用数:", len(imgs), "唯一 resid:", len(set(r for _, r in imgs)))
