# -*- coding: utf-8 -*-
import re
manifest = open("manifest.xml", "r", encoding="utf-8").read()

# 用元素解析：找出所有 <Icon> 块，归属到最近的父元素（Group/Control/Item）
# 简单方法：统计 Icon 块数量
icons = re.findall(r"<Icon>.*?</Icon>", manifest, re.S)
print("Icon 块总数:", len(icons))

# 统计每个 Icon 块前最近的 id 归属
import re
# 通过标签配对来归因：扫描所有元素开始标签
elements = re.findall(r"<(Group|Control|Item)[^>]*id=\"([^\"]+)\"[^>]*>", manifest)
print("Group/Control/Item 总数:", len(elements))
from collections import Counter
print(Counter(t for t,_ in elements))
