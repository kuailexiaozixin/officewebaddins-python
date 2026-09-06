# -*- coding: utf-8 -*-
"""把 G_Multi（小多图）组并入 G_Tools（辅助）组，使组数 7 → 6，
符合官方 add-in-commands 最佳实践「每个选项卡 ≤6 组」。
"""
import io
import re
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "manifest.xml"
s = io.open(str(P), encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"

# 1) 提取 G_Multi 组块（含前导注释）
multi_match = re.search(
    r"(?:[ \t]*<!--[^\n]*-->)?\n[ \t]*<Group id=\"G_Multi\">.*?</Group>", s, re.S
)
if not multi_match:
    raise SystemExit("[FAIL] 未找到 G_Multi 组")
multi_block = multi_match.group(0)

# 2) 提取 Ctl_small_multiples Control 块
ctl_match = re.search(
    r'<Control xsi:type="Button" id="Ctl_small_multiples">.*?</Control>',
    multi_block, re.S,
)
if not ctl_match:
    raise SystemExit("[FAIL] 未找到 Ctl_small_multiples")
ctl = ctl_match.group(0)

# 3) 在 G_Tools 组的第一个 <Control 前插入
tools_match = re.search(r'<Group id="G_Tools">.*?</Group>', s, re.S)
if not tools_match:
    raise SystemExit("[FAIL] 未找到 G_Tools 组")
tools_block = tools_match.group(0)
insert_at = tools_block.find("<Control xsi:type=\"Button\"")
if insert_at == -1:
    raise SystemExit("[FAIL] G_Tools 无 Control")
new_tools = tools_block[:insert_at] + ctl + nl + "                " + tools_block[insert_at:]

# 4) 删除 G_Multi 组，替换 G_Tools
s = s.replace(multi_block, "")
s = s.replace(tools_block, new_tools)

io.open(str(P), "w", encoding="utf-8", newline="").write(s)
print("[OK] G_Multi 已并入 G_Tools（小多图按钮移入辅助组）")
print("Group 数:", s.count("<Group id="))
print("Control 顶层:", s.count("<Control "))
