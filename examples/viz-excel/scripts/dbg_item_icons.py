# 详细解析每个分组 Menu 内部每个 Item 的图标 resid，判断图标是否雷同
import re

src = open("manifest.xml", encoding="utf-8").read()

# 解析每个 Menu 及其 Item 的图标
for mid in ["Menu_Classic", "Menu_PartWhole", "Menu_Stat", "Menu_Interact", "Menu_G_Maps", "Menu_G_Kpi"]:
    m = re.search(r'<Control xsi:type="Menu" id="' + mid + r'">(.*?)(?=</Control>|</Group>)', src, re.S)
    if not m:
        print(mid, "未找到")
        continue
    body = m.group(1)
    # 每个 Item 及其图标
    items = re.findall(r'<Item id="([^"]+)".*?<Label resid="([^"]+)".*?<Icon>\s*<bt:Image size="16" resid="([^"]+)"', body, re.S)
    if not items:
        # 尝试更宽松
        items = re.findall(r'<Item id="([^"]+)"', body)
        icons = re.findall(r'<bt:Image size="16" resid="([^"]+)"', body)
        print(f"{mid}: items={len(items)} icons16={len(icons)}")
        print("  图标16列表:", icons[:8], "..." if len(icons) > 8 else "")
        continue
    unique_icons = set(i[2] for i in items)
    print(f"{mid}: {len(items)} items, 图标16唯一数={len(unique_icons)}")
    # 显示前5个
    for it in items[:5]:
        print(f"    {it[0]:28s} {it[1]:30s} -> {it[2]}")
    if len(items) > 5:
        print(f"    ... 其余 {len(items)-5} 个（图标唯一 {len(unique_icons)}）")
