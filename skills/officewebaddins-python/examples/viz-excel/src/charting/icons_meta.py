# -*- coding: utf-8 -*-
"""P19 模块化：图标元数据模块（关注点分离）。

统一维护 138 个命令（111 图表类型 + 27 工具命令）的图标元数据：
- 图标绘制 shape / variant（复用 scripts/icon_map.py 的映射）
- 图标文件名（webroot/assets/icons/{cmd}_{size}.png）
- 图标 URL（/assets/icons/{cmd}_{size}.png）

后端通过 /api/icons 暴露；前端无需硬编码图标路径。
"""
import os
import sys

# 复用构建期映射（scripts/icon_map.py）；用 importlib 按文件加载，
# 绝不污染 sys.path（否则 main.py 的 from cert_manager import ... 会错误解析到 scripts/cert_manager.py）。
import importlib.util

_SCRIPTS_ICON_MAP = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "icon_map.py"))
if os.path.exists(_SCRIPTS_ICON_MAP):
    _spec = importlib.util.spec_from_file_location("viz_icon_map", _SCRIPTS_ICON_MAP)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    CHART_ICON_MAP = _mod.CHART_ICON_MAP
    TOOL_ICON_MAP = _mod.TOOL_ICON_MAP
else:
    # 兜底：脚本缺失时使用空映射（不影响后端启动，图标元数据接口返回空表）
    CHART_ICON_MAP = {}
    TOOL_ICON_MAP = {}

ICON_SIZES = (16, 32, 80)

# 命令名 → 图标文件名前缀（图表命令带 chart_ 前缀，工具命令直接用命令名）
_COMMAND_PREFIX = {}


def build_command_icons():
    """返回 {命令名: {"shape": ..., "variant": ..., "files": {16: url, 32: url, 80: url}}}"""
    result = {}
    for cmd, (shape, variant) in CHART_ICON_MAP.items():
        full = "chart_" + cmd
        result[full] = {"shape": shape, "variant": variant, "kind": "chart",
                        "files": {s: "/assets/icons/%s_%d.png" % (full, s) for s in ICON_SIZES}}
    for cmd, (shape, variant) in TOOL_ICON_MAP.items():
        result[cmd] = {"shape": shape, "variant": variant, "kind": "tool",
                       "files": {s: "/assets/icons/%s_%d.png" % (cmd, s) for s in ICON_SIZES}}
    return result


COMMAND_ICONS = build_command_icons()


def get_icon_meta(command: str):
    """按命令名取图标元数据；未知命令返回 None。"""
    return COMMAND_ICONS.get(command)


def icons_summary():
    """供 /api/icons 返回的精简结构（命令名 + shape + 16px URL），避免体积过大。"""
    return [
        {"command": cmd, "shape": meta["shape"], "kind": meta["kind"],
         "icon16": meta["files"][16]}
        for cmd, meta in sorted(COMMAND_ICONS.items())
    ]


if __name__ == "__main__":
    print("命令图标总数:", len(COMMAND_ICONS))
    print("图表类:", sum(1 for m in COMMAND_ICONS.values() if m["kind"] == "chart"))
    print("工具类:", sum(1 for m in COMMAND_ICONS.values() if m["kind"] == "tool"))
    print("示例:", get_icon_meta("chart_bar"))
    print("示例:", get_icon_meta("exportPng"))
