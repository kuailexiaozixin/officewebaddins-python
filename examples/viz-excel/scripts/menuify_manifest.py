# -*- coding: utf-8 -*-
"""把 manifest.xml 的 4 个图表组（G_Classic/G_PartWhole/G_Stat/G_Interact）
从「每图表一个 Button」重构为「每组一个下拉 Menu（Items）」。

目的：顶层命令从 28 压到约 10 个（低于官方建议的 20/选项卡），
让 V1_0 + OfficeTab TabHome 在「开始」选项卡下完整成体系显示（不再被折叠/裁剪）。
FunctionName 全部复用，commands.js 的 associate 无需改动。

用法：python scripts/menuify_manifest.py
"""
import io
import re
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "manifest.xml"
s = io.open(str(P), encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"

# (组 id, Menu id, Label resid, Desc resid, 中文描述)
GROUPS = [
    ("G_Classic", "Menu_Classic", "G_Classic_Label", "G_Classic_Desc", "经典图表：柱形/条形/折线/面积/瀑布/漏斗"),
    ("G_PartWhole", "Menu_PartWhole", "G_PartWhole_Label", "G_PartWhole_Desc", "部分与整体：饼图/圆环图/树状图"),
    ("G_Stat", "Menu_Stat", "G_Stat_Label", "G_Stat_Desc", "分布与统计：散点/气泡/箱线/直方/热力/相关"),
    ("G_Interact", "Menu_Interact", "G_Interact_Label", "G_Interact_Desc", "交互图表：ECharts 柱形/折线/饼/雷达/仪表盘/桑基/地图"),
]

BTN_RE = re.compile(
    r'<Control xsi:type="Button" id="Ctl_(\w+)">.*?'
    r'<Action xsi:type="ExecuteFunction"><FunctionName>(\w+)</FunctionName></Action>'
    r'.*?</Control>',
    re.S,
)

ICON = (
    f"                  <Icon>{nl}"
    f"                    <bt:Image size=\"16\" resid=\"Icon16\" />{nl}"
    f"                    <bt:Image size=\"32\" resid=\"Icon32\" />{nl}"
    f"                    <bt:Image size=\"80\" resid=\"Icon80\" />{nl}"
    f"                  </Icon>"
)


def group_block(m):
    return re.search(r'<Group id="' + m[0] + r'">.*?</Group>', s, re.S).group(0)


for gid, menu_id, label_resid, desc_resid, _desc in GROUPS:
    g = group_block((gid,))
    btns = BTN_RE.findall(g)
    if not btns:
        raise SystemExit(f"[FAIL] 组 {gid} 未提取到 Button: {btns}")
    # 保留组的 Label + Icon（组名不变），只替换 Controls
    items = []
    for chart, func in btns:
        items.append(
            f"                <Item id=\"Item_{chart}\">{nl}"
            f"                  <Label resid=\"{chart}_Label\" />{nl}"
            f"                  <Supertip><Title resid=\"{chart}_Label\" /><Description resid=\"{chart}_Desc\" /></Supertip>{nl}"
            f"                  <Action xsi:type=\"ExecuteFunction\"><FunctionName>{func}</FunctionName></Action>{nl}"
            f"                </Item>"
        )
    menu = (
        f"                <Control xsi:type=\"Menu\" id=\"{menu_id}\">{nl}"
        f"                  <Label resid=\"{label_resid}\" />{nl}"
        f"                  <Supertip>{nl}"
        f"                    <Title resid=\"{label_resid}\" />{nl}"
        f"                    <Description resid=\"{desc_resid}\" />{nl}"
        f"                  </Supertip>{nl}"
        + ICON + nl +
        f"                  <Items>{nl}"
        + nl.join(items) + nl +
        f"                  </Items>{nl}"
        f"                </Control>"
    )
    # 替换组内从第一个 Control 到 </Group> 前的部分为 menu
    new_group = g.split("<Control xsi:type=\"Button\"")[0] + menu + nl + "              </Group>"
    assert new_group.count("</Group>") == 1
    s = s.replace(g, new_group)
    print(f"[OK] {gid}: {len(btns)} 个 Button -> 1 个 Menu（{', '.join(b[0] for b in btns)}）")

# 在 LongStrings 开头补 4 个 Desc
desc_block = ""
for _gid, _mid, _lbl, desc_resid, desc in GROUPS:
    desc_block += f'        <bt:String id="{desc_resid}" DefaultValue="{desc}" />{nl}'
anchor = f"      <bt:LongStrings>{nl}"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + desc_block)
print("[OK] 已补充 4 个 Menu Desc 资源")

io.open(str(P), "w", encoding="utf-8", newline="").write(s)
raw = P.read_bytes()
print("written:", P)
print("CR:", raw.count(b"\r"), "LF:", raw.count(b"\n"), "non-ascii:", sum(1 for b in raw if b > 127))
