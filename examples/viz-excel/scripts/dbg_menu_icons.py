# 解析 manifest 中各 Menu 下拉按钮及其 Item 的图标引用，诊断图标是否雷同
import re

src = open("manifest.xml", encoding="utf-8").read()

# 每个分组下拉按钮（Menu）的 id
menu_ids = re.findall(r'<Control xsi:type="Menu" id="([^"]+)"', src)
print("共", len(menu_ids), "个 Menu 下拉按钮：")
for mid in menu_ids:
    m = re.search(r'<Control xsi:type="Menu" id="' + mid + r'">(.*?)(?=</Control>|</Group>)', src, re.S)
    body = m.group(1) if m else ""
    # Menu 自身图标（16px）
    mi = re.search(r'<Icon>\s*<bt:Image size="16" resid="([^"]+)"', body)
    # Item 数量
    items = re.findall(r'<Item id="([^"]+)"', body)
    # 各 item 图标（取第一个 Item 的 icon16）
    first_item_icon = None
    im = re.search(r'<Item id="[^"]+">.*?<Icon>\s*<bt:Image size="16" resid="([^"]+)"', body, re.S)
    if im:
        first_item_icon = im.group(1)
    print(f"  {mid:22s} 自身icon16={mi.group(1) if mi else '无'} | items={len(items)} | 首item icon16={first_item_icon}")

# 检查功能区 6 个图表分组各自的 Menu label 资源
print("\n各 Menu 的 Label resid 引用：")
for mid in menu_ids:
    m = re.search(r'<Control xsi:type="Menu" id="' + mid + r'">.*?<Label resid="([^"]+)"', src, re.S)
    print(f"  {mid:22s} label_resid={m.group(1) if m else '无'}")

# 检查这些 label 资源对应的文本
print("\nShortStrings 中与 G_/Menu 相关的 label 文本：")
for lm in re.finditer(r'<bt:String id="([^"]*G_\w*_Label[^"]*)"[^>]*>([^<]*)</bt:String>', src):
    print(f"  {lm.group(1):34s} => {lm.group(2)}")
