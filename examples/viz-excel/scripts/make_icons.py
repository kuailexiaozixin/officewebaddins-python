"""生成 VizExcel 图标：柱状图风格，透明背景，16/32/80 三种尺寸。"""
import os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), "..", "webroot", "assets")
os.makedirs(OUT, exist_ok=True)

# 配色：Excel/Power BI 风格蓝绿
BLUE = (0x2B, 0x6F, 0xB9)      # 主蓝
GREEN = (0x2E, 0xB1, 0x7A)     # 绿
LIGHT = (0x7F, 0xC8, 0xEF)     # 浅蓝
BG = (0xF5, 0xF7, 0xFA)        # 卡片底

def draw_icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 圆角背景（浅色卡片）
    m = max(1, size // 10)
    d.rounded_rectangle([m, m, size - m, size - m], radius=size // 4, fill=BG + (255,))
    # 柱状图三根柱子
    u = size / 32.0  # 单位
    bars = [
        (6 * u, 10 * u, 12 * u, 24 * u, BLUE),    # 低柱
        (14 * u, 4 * u, 20 * u, 24 * u, GREEN),   # 高柱
        (22 * u, 13 * u, 28 * u, 24 * u, LIGHT),  # 中柱
    ]
    for x0, y0, x1, y1, color in bars:
        d.rounded_rectangle([x0, y0, x1, y1], radius=2 * u, fill=color + (255,))
    return img

for s in (16, 32, 80):
    icon = draw_icon(s)
    p = os.path.join(OUT, f"icon-{s}.png")
    icon.save(p, "PNG")
    print("saved", p, icon.size)
