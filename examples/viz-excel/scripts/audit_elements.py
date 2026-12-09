# -*- coding: utf-8 -*-
import re
manifest = open("manifest.xml", "r", encoding="utf-8").read()

items = re.findall(r"<Item[^>]*>.*?</Item>", manifest, re.S)
print("Item 块数:", len(items))
no_icon_items = [it for it in items if "<Icon>" not in it]
has_icon_items = [it for it in items if "<Icon>" in it]
print("无 Icon 的 Item:", len(no_icon_items), "有 Icon 的 Item:", len(has_icon_items))

fn_in_items = []
for it in items:
    m = re.search(r"<FunctionName[^>]*>([^<]+)</FunctionName>", it)
    fn_in_items.append(m.group(1) if m else None)
print("Item 内 FunctionName 数:", sum(1 for x in fn_in_items if x), "缺 FunctionName:", sum(1 for x in fn_in_items if not x))

controls = re.findall(r"<Control[^>]*>.*?</Control>", manifest, re.S)
print("\nControl 块数:", len(controls))
control_info = []
for c in controls:
    cid = re.search(r'id="([^"]+)"', c)
    ctype = re.search(r'xsi:type="([^"]+)"', c)
    fn = re.findall(r"<FunctionName[^>]*>([^<]+)</FunctionName>", c)
    has_icon = "<Icon>" in c
    control_info.append((cid.group(1), ctype.group(1), fn, has_icon))
for ci in control_info:
    print("  %-24s %-8s fn=%s icon=%s" % ci)

all_fn = re.findall(r"<FunctionName[^>]*>([^<]+)</FunctionName>", manifest)
print("\nFunctionName 总数:", len(all_fn), "唯一:", len(set(all_fn)))
