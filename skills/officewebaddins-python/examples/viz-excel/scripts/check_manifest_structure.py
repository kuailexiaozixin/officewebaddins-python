# -*- coding: utf-8 -*-
import re
manifest = open("manifest.xml", "r", encoding="utf-8").read()

# 统计 Group / Control / Menu / Item
print("Group 数量:", len(re.findall(r"<Group ", manifest)))
print("Control 数量:", len(re.findall(r"<Control ", manifest)))
print("Menu 数量:", len(re.findall(r"<Menu ", manifest)))
print("Item 数量:", len(re.findall(r"<Item ", manifest)))

# 每个 Control/Item 的 FunctionName + 图片引用
blocks = re.findall(r"<Control[^>]*>.*?</Control>", manifest, re.S)
print("\n--- Control 块数:", len(blocks))
for b in blocks:
    fid = re.search(r'id="([^"]+)"', b)
    fn = re.findall(r"<FunctionName[^>]*>([^<]+)</FunctionName>", b)
    img = re.findall(r"<bt:Image[^>]*size=\"(\d+)\"[^>]*resid=\"([^\"]+)\"", b)
    tag = re.search(r"<(Button|Menu|DropDown)[ >]", b)
    print(f"{fid.group(1) if fid else '?':30s} tag={tag.group(1) if tag else '?':8s} fn={fn} imgs={img}")

# 检查是否有 Item 单独引用 FunctionName
items = re.findall(r"<Item[^>]*>.*?</Item>", manifest, re.S)
print("\n--- Item 块数:", len(items))
for it in items:
    fid = re.search(r'id="([^"]+)"', it)
    fn = re.findall(r"<FunctionName[^>]*>([^<]+)</FunctionName>", it)
    img = re.findall(r"<bt:Image[^>]*size=\"(\d+)\"[^>]*resid=\"([^\"]+)\"", it)
    print(f"{fid.group(1) if fid else '?':30s} fn={fn} imgs={img}")
