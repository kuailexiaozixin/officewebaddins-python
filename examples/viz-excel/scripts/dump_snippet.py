# -*- coding: utf-8 -*-
import re
manifest = open("manifest.xml", "r", encoding="utf-8").read()
# 找到第一个 G_Classic 组内的第一个 Item 附近
i = manifest.find('<Item id="Ctl_bar"')
if i < 0:
    # 尝试任意 bar 相关
    i = manifest.find('chart_bar')
print("pos:", i)
snippet = manifest[i-1500:i+800] if i>=0 else "NOT FOUND"
print(snippet)
