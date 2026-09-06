# -*- coding: utf-8 -*-
"""P19 阶段2：manifest 每命令独立图标改造（CRLF 保留）。
1) 124 个 Item 插入独立 Icon 块（resid=Icon_{cmd}_16/32/80）
2) 14 个有 FunctionName 的 Button 的 Icon resid 改为各自命令图标
3) Images 资源节新增 138 命令 × 3 尺寸 bt:Image 定义
"""
import re, io

PATH = "manifest.xml"
with open(PATH, "r", encoding="utf-8", newline="") as f:
    content = f.read()

CRLF = content.count("\r\n")
LF = content.count("\n") - CRLF
print("原始换行: CRLF=%d LF=%d" % (CRLF, LF))

# ---------- 收集所有 FunctionName 顺序 ----------
fns = re.findall(r"<FunctionName[^>]*>([^<]+)</FunctionName>", content)
print("FunctionName 总数:", len(fns))

# ---------- 1) Item 插入 Icon ----------
def insert_item_icon(content):
    out = []
    pos = 0
    item_pat = re.compile(r"(<Item[^>]*>)(.*?)(</Item>)", re.S)
    count = 0
    for m in item_pat.finditer(content):
        start, head, body, tail = m.start(), m.group(1), m.group(2), m.group(3)
        fn_m = re.search(r"<FunctionName[^>]*>([^<]+)</FunctionName>", body)
        if not fn_m or "<Icon>" in body:
            out.append(content[pos:m.end()])
            pos = m.end()
            continue
        cmd = fn_m.group(1)
        icon_block = (
            "\r\n                  <Icon>\r\n"
            '                    <bt:Image size="16" resid="Icon_%s_16" />\r\n'
            '                    <bt:Image size="32" resid="Icon_%s_32" />\r\n'
            '                    <bt:Image size="80" resid="Icon_%s_80" />\r\n'
            "                  </Icon>" % (cmd, cmd, cmd)
        )
        # 在 </Supertip> 之后插入
        st = body.rfind("</Supertip>")
        if st < 0:
            st = body.find("<Action")
        new_body = body[: st + len("</Supertip>")] + icon_block + body[st + len("</Supertip>") :]
        out.append(content[pos:start])
        out.append(head + new_body + tail)
        pos = m.end()
        count += 1
    out.append(content[pos:])
    return "".join(out), count

content, item_cnt = insert_item_icon(content)
print("Item 插入 Icon 数:", item_cnt)

# ---------- 2) Button 的 Icon resid 替换（有 FunctionName 的 Button） ----------
def patch_button_icons(content):
    out = []
    pos = 0
    ctrl_pat = re.compile(r"(<Control[^>]*>)(.*?)(</Control>)", re.S)
    count = 0
    for m in ctrl_pat.finditer(content):
        start, head, body, tail = m.start(), m.group(1), m.group(2), m.group(3)
        is_button = 'xsi:type="Button"' in head
        fn_m = re.search(r"<FunctionName[^>]*>([^<]+)</FunctionName>", body)
        if not is_button or not fn_m:
            out.append(content[pos:m.end()])
            pos = m.end()
            continue
        cmd = fn_m.group(1)
        # 替换该块内 Icon resid
        nb = re.sub(
            r'<bt:Image size="(\d+)" resid="[^"]*" />',
            lambda mm: '<bt:Image size="%s" resid="Icon_%s_%s" />' % (mm.group(1), cmd, mm.group(1)),
            body,
        )
        out.append(content[pos:start])
        out.append(head + nb + tail)
        pos = m.end()
        count += 1
    out.append(content[pos:])
    return "".join(out), count

content, btn_cnt = patch_button_icons(content)
print("Button 图标替换数:", btn_cnt)

# ---------- 3) Images 资源节新增定义 ----------
icons_start = content.find("<bt:Images>")
icons_end = content.find("</bt:Images>")
assert icons_start > 0 and icons_end > icons_start, "未找到 bt:Images 节"

def icon_url(cmd, size):
    return "https://127.0.0.1:3141/assets/icons/%s_%d.png" % (cmd, size)

def build_icon_defs(fns):
    seen = []
    for cmd in fns:
        if cmd in seen:
            continue
        seen.append(cmd)
    lines = []
    for cmd in sorted(seen):
        for size in (16, 32, 80):
            lines.append(
                '<bt:Image id="Icon_%s_%d" DefaultValue="%s" />\r\n'
                % (cmd, size, icon_url(cmd, size))
            )
    return "".join(lines), len(seen)

defs, ncmds = build_icon_defs(fns)
new_images = content[icons_start : icons_end + len("</bt:Images>")]
new_images = (
    content[icons_start : icons_end]
    + "\r\n" + defs + "      </bt:Images>"
)
# 用 4 空格缩进对齐现有 6 空格缩进
new_images = new_images.replace("<bt:Image id=\"Icon_", "        <bt:Image id=\"Icon_")
content = content[:icons_start] + new_images + content[icons_end + len("</bt:Images>") :]
print("Images 新增命令图标数:", ncmds, "× 3 =", ncmds * 3)

with open(PATH, "w", encoding="utf-8", newline="") as f:
    f.write(content)

# ---------- 校验 ----------
after = open(PATH, "r", encoding="utf-8", newline="").read()
crlf2 = after.count("\r\n")
print("写回后 CRLF:", crlf2, "(应等于原 %d)" % CRLF)
resid_refs = re.findall(r'<bt:Image size="\d+" resid="([^"]+)"', after)
resid_defs = set(re.findall(r'<bt:Image id="([^"]+)"', after))
missing = [r for r in resid_refs if r not in resid_defs]
print("resid 引用总数:", len(resid_refs), "唯一:", len(set(resid_refs)))
print("resid 定义总数:", len(resid_defs))
print("引用但未定义:", sorted(set(missing)))
print("Item 数(写回后):", after.count("<Item "))
print("Icon 块总数:", len(re.findall(r"<Icon>", after)))
