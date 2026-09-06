# -*- coding: utf-8 -*-
import sys, os, traceback
sys.path.insert(0, os.path.dirname(__file__))
from icon_map import CHART_ICON_MAP, TOOL_ICON_MAP
import importlib
m = importlib.import_module("make_icons_all")
SHAPES = m.SHAPES
Canvas = m.Canvas

commands = {}
for cmd, (shape, variant) in CHART_ICON_MAP.items():
    commands["chart_" + cmd] = (shape, variant)
for cmd, (shape, variant) in TOOL_ICON_MAP.items():
    commands[cmd] = (shape, variant)

print("总命令数:", len(commands))
print("SHAPES 数:", len(SHAPES))
missing_shapes = set()
errors = {}
for cmd, (shape, variant) in sorted(commands.items()):
    if shape not in SHAPES:
        missing_shapes.add(shape)
    for s in (16, 32, 80):
        try:
            img = m.draw_cmd(cmd, shape, variant, s)
        except Exception as e:
            errors.setdefault(cmd, []).append((s, repr(e)))
print("缺失形状:", sorted(missing_shapes))
print("错误命令数:", len(errors))
for cmd, lst in list(errors.items())[:40]:
    print("CMD:", cmd, lst)
