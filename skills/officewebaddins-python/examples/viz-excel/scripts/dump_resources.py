# -*- coding: utf-8 -*-
import re
manifest = open("manifest.xml", "r", encoding="utf-8", newline="").read()
i = manifest.find("<bt:Images>")
j = manifest.find("</bt:Images>")
print("Images 节位置:", i, "-", j)
print(repr(manifest[i-200:i+600]))
