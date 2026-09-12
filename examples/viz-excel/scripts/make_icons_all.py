# -*- coding: utf-8 -*-
"""VizExcel 每命令独立图标生成器（程序化 PIL 绘制）。
为 138 个命令（111 图表类型 + 27 工具命令）生成 16/32/80 三尺寸 PNG 到
webroot/assets/icons/{cmd}_16.png 等；工具命令通用符号由 icon-design 检索补充时可替换。
"""
import os
import math
import random
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "webroot", "assets", "icons")
os.makedirs(OUT, exist_ok=True)

try:
    from .icon_map import CHART_ICON_MAP, TOOL_ICON_MAP
except Exception:
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from icon_map import CHART_ICON_MAP, TOOL_ICON_MAP

# ---------- 配色 ----------
BLUE = (43, 111, 185)
GREEN = (46, 177, 122)
LIGHT = (127, 200, 239)
ORANGE = (240, 147, 43)
RED = (231, 76, 60)
PURPLE = (136, 110, 198)
DARK = (45, 62, 80)
CARD_BG = (245, 247, 250)
GRID = (200, 210, 224)
TEXT = (55, 65, 80)
WHITE = (255, 255, 255)

PALETTE = [BLUE, GREEN, ORANGE, RED, PURPLE, LIGHT, (0, 168, 107), (255, 193, 7), (38, 198, 218), (233, 30, 99), (103, 58, 183), (255, 152, 0), (0, 188, 212), (121, 85, 72)]


def _font(size):
    for cand in (r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"):
        if os.path.exists(cand):
            try:
                return ImageFont.truetype(cand, size)
            except Exception:
                pass
    return ImageFont.load_default()


# ---------- 基础图元（坐标基于 80×80 画布） ----------
class Canvas:
    def __init__(self, size=80):
        self.size = size
        self.img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def card(self):
        m = max(1, self.size // 12)
        self.d.rounded_rectangle([m, m, self.size - m, self.size - m], radius=self.size // 4, fill=CARD_BG + (255,))

    def grid(self):
        d = self.d
        u = self.size / 80.0
        for gx in (20, 40, 60):
            d.line([gx * u, 14 * u, gx * u, 66 * u], fill=GRID + (120,), width=1)
        for gy in (20, 40, 60):
            d.line([14 * u, gy * u, 66 * u, gy * u], fill=GRID + (120,), width=1)

    def bars(self, n, colors, y_base=64, x0=18, x1=62, w=None, gap=None, ytop_min=16):
        """垂直柱状图；colors 为每根柱颜色；支持多组叠放时用 n 组。"""
        d = self.d
        u = self.size / 80.0
        ncol = len(colors)
        if w is None:
            w = (x1 - x0) / ncol * 0.62
        if gap is None:
            gap = (x1 - x0) / ncol * 0.38
        for i, c in enumerate(colors):
            cx = x0 + i * ((x1 - x0) / ncol)
            top = ytop_min + (i % 5) * 7 * u
            h = (y_base * u - top * u)
            d.rounded_rectangle([cx * u + gap * u / 2, top * u, (cx + w) * u + gap * u / 2, y_base * u], radius=2 * u, fill=c + (255,))
        d.line([x0 * u, y_base * u, x1 * u, y_base * u], fill=TEXT + (220,), width=2)


def _norm_color(color):
    return color if len(color) == 4 else color + (255,)

def _dots(d, u, pts, color, r=2):
    for (x, y) in pts:
        d.ellipse([(x - r) * u, (y - r) * u, (x + r) * u, (y + r) * u], fill=_norm_color(color))


def _line(d, u, pts, color, width=3):
    d.line([(x * u, y * u) for x, y in pts], fill=_norm_color(color), width=width)


# ---------- 各类形状绘制 ----------
SHAPES = {}


def reg(name):
    def deco(fn):
        SHAPES[name] = fn
        return fn
    return deco


@reg("bar")
def _bar(cv, v):
    cv.card()
    colors = [PALETTE[i % len(PALETTE)] for i in range(3)]
    cv.bars(3, colors, ytop_min=20 + (v % 2) * 4)
    if v in (1,):  # 更高/更矮变化
        cv.bars(3, colors, ytop_min=30)


@reg("barh")
def _barh(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    ys = [24, 40, 56]
    for i, y in enumerate(ys):
        w = (30 + i * 8) * u
        d.rounded_rectangle([20 * u, (y - 5) * u, 20 * u + w, (y + 5) * u], radius=2 * u, fill=PALETTE[i % len(PALETTE)] + (255,))
    d.line([20 * u, 16 * u, 20 * u, 64 * u], fill=TEXT + (220,), width=2)


@reg("line")
def _line_shape(cv, v):
    cv.card()
    cv.grid()
    d, u = cv.d, cv.size / 80.0
    pts = [(16, 54), (28, 40), (40, 46), (52, 30), (64, 38)]
    _line(d, u, pts, PALETTE[v % len(PALETTE)], 3)
    _dots(d, u, pts, BLUE, 3)


@reg("area")
def _area(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    pts = [(16, 56), (28, 38), (40, 46), (52, 26), (64, 40)]
    d.polygon([(p[0] * u, p[1] * u) for p in pts] + [(64 * u, 64 * u), (16 * u, 64 * u)], fill=GREEN + (90,))
    _line(d, u, pts, GREEN, 3)


@reg("waterfall")
def _waterfall(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    xs = [18, 30, 42, 54]
    tops = [30, 44, 24, 38]
    yb = 62
    for i, (x, t) in enumerate(zip(xs, tops)):
        c = RED if i == len(xs) - 1 else BLUE
        d.rectangle([x * u, t * u, (x + 8) * u, yb * u], fill=c + (255,))
    _line(d, u, [(16, 36), (66, 36)], TEXT + (160,), 1)


@reg("combo")
def _combo(cv, v):
    cv.card()
    cv.bars(3, [BLUE, GREEN, BLUE], ytop_min=28)
    d, u = cv.d, cv.size / 80.0
    _line(d, u, [(18, 48), (30, 34), (42, 40), (54, 26), (64, 34)], ORANGE, 3)


@reg("stack")
def _stack(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    xs = [20, 32, 44]
    for x in xs:
        seg = [(20, BLUE), (16, GREEN), (10, ORANGE)]
        y = 62
        for h, c in seg:
            d.rectangle([x * u, (y - h) * u, (x + 9) * u, y * u], fill=c + (255,))
            y -= h
    if v == 2:
        # 引导图：加一条斜引导带
        d.polygon([(20 * u, 62 * u), (44 * u, 62 * u), (44 * u, 36 * u), (20 * u, 46 * u)], fill=ORANGE + (70,))


@reg("stackarea")
def _stackarea(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    xs = list(range(14, 68, 6))
    base = [40, 30, 36, 26, 34, 24, 30, 26, 32, 28]
    top = [58, 52, 56, 48, 54, 46, 52, 48, 54, 50]
    pts1 = [(x, base[i]) for i, x in enumerate(xs)]
    pts2 = [(x, top[i]) for i, x in enumerate(xs)]
    d.polygon([(x * u, b * u) for x, b in pts1] + [(x * u, t * u) for x, t in pts2[::-1]], fill=BLUE + (110,))
    _line(d, u, pts2, BLUE, 3)


@reg("butterfly")
def _butterfly(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i, y in enumerate([24, 38, 52]):
        d.rectangle([(40 - (10 + i * 6)) * u, y * u, 40 * u, (y + 7) * u], fill=BLUE + (255,))
        d.rectangle([40 * u, y * u, (40 + (12 + i * 5)) * u, (y + 7) * u], fill=ORANGE + (255,))
    d.line([40 * u, 16 * u, 40 * u, 64 * u], fill=TEXT + (200,), width=1)


@reg("pyramid")
def _pyramid(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i in range(4):
        w = (6 + i * 9) * u
        y = (20 + i * 11) * u
        d.rectangle([(40 * u - w), y, (40 * u + w), y + 9 * u], fill=PALETTE[i % len(PALETTE)] + (255,))


@reg("slope")
def _slope(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for c, p in [(BLUE, (14, 54, 66, 24)), (ORANGE, (14, 40, 66, 38)), (GREEN, (14, 62, 66, 46))]:
        _line(d, u, [(p[0], p[1]), (p[2], p[3])], c, 3)
        _dots(d, u, [(p[0], p[1]), (p[2], p[3])], c, 3)


@reg("gantt")
def _gantt(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i, (s, w, c) in enumerate([(18, 20, BLUE), (30, 30, GREEN), (24, 24, ORANGE), (34, 22, PURPLE)]):
        y = (22 + i * 12) * u
        d.rounded_rectangle([s * u, y, (s + w) * u, y + 7 * u], radius=2 * u, fill=c + (255,))


@reg("bullet")
def _bullet(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.rounded_rectangle([20 * u, 24 * u, 44 * u, 32 * u], radius=2 * u, fill=BLUE + (255,))
    d.rounded_rectangle([44 * u, 24 * u, 56 * u, 32 * u], radius=2 * u, fill=LIGHT + (255,))
    d.line([50 * u, 18 * u, 50 * u, 38 * u], fill=TEXT + (255,), width=3)


@reg("lollipop")
def _lollipop(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i, h in enumerate([30, 44, 26, 38, 50]):
        x = (18 + i * 10) * u
        d.line([x, 62 * u, x, (62 - h) * u], fill=BLUE + (255,), width=3)
        d.ellipse([(x - 3 * u), (62 - h) * u - 3 * u, (x + 3 * u), (62 - h) * u + 3 * u], fill=ORANGE + (255,))
    d.line([14 * u, 62 * u, 68 * u, 62 * u], fill=TEXT + (200,), width=2)


@reg("dumbbell")
def _dumbbell(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i, (a, b, c) in enumerate([(26, 44, BLUE), (22, 38, GREEN), (30, 52, ORANGE), (24, 48, PURPLE)]):
        y = (24 + i * 11) * u
        _line(d, u, [(a, int(y / u)), (b, int(y / u))], TEXT + (180,), 2)
        d.ellipse([(a - 3.5) * u, y - 3.5 * u, (a + 3.5) * u, y + 3.5 * u], fill=BLUE + (255,))
        d.ellipse([(b - 3.5) * u, y - 3.5 * u, (b + 3.5) * u, y + 3.5 * u], fill=c + (255,))


@reg("bar3d")
def _bar3d(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    # 简单 3D 斜柱示意
    for i, (h, c) in enumerate([(26, BLUE), (38, GREEN), (30, ORANGE)]):
        x0 = (22 + i * 12) * u
        d.polygon([(x0, 62 * u), (x0 + 8 * u, 62 * u), (x0 + 11 * u, (62 - h) * u), (x0 + 3 * u, (62 - h) * u)], fill=c + (255,))


@reg("radar")
def _radar(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    cx, cy, R = 40, 42, 22
    n = 6
    pts = []
    for i in range(n):
        a = math.pi / 2 + i * 2 * math.pi / n
        pts.append((cx + R * math.cos(a), cy - R * math.sin(a)))
    _line(d, u, pts + [pts[0]], GRID + (200,), 2)
    # 数据多边形
    vals = [1, 0.6, 0.85, 0.5, 0.9, 0.7]
    dp = []
    for i, val in enumerate(vals):
        a = math.pi / 2 + i * 2 * math.pi / n
        dp.append((cx + R * val * math.cos(a), cy - R * val * math.sin(a)))
    d.polygon([(x * u, y * u) for x, y in dp], fill=BLUE + (80,))
    _line(d, u, dp + [dp[0]], BLUE, 2)


@reg("pie")
def _pie(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    if v == 0:
        d.pieslice([18 * u, 14 * u, 62 * u, 58 * u], 30, 180, fill=BLUE + (255,))
        d.pieslice([18 * u, 14 * u, 62 * u, 58 * u], 180, 300, fill=GREEN + (255,))
        d.pieslice([18 * u, 14 * u, 62 * u, 58 * u], 300, 390, fill=ORANGE + (255,))
    else:
        d.pieslice([16 * u, 12 * u, 64 * u, 60 * u], 0, 130, fill=BLUE + (255,))
        d.pieslice([16 * u, 12 * u, 64 * u, 60 * u], 130, 240, fill=GREEN + (255,))
        d.pieslice([16 * u, 12 * u, 64 * u, 60 * u], 240, 360, fill=RED + (255,))


@reg("donut")
def _donut(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.arc([18 * u, 14 * u, 62 * u, 58 * u], 0, 140, fill=BLUE + (255,), width=max(1, int(10 * u)))
    d.arc([18 * u, 14 * u, 62 * u, 58 * u], 140, 260, fill=GREEN + (255,), width=max(1, int(10 * u)))
    d.arc([18 * u, 14 * u, 62 * u, 58 * u], 260, 360, fill=ORANGE + (255,), width=max(1, int(10 * u)))


@reg("treemap")
def _treemap(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    boxes = [(14, 14, 40, 40, BLUE), (44, 14, 66, 34, GREEN), (44, 38, 66, 66, ORANGE), (14, 44, 40, 66, PURPLE)]
    for x0, y0, x1, y1, c in boxes:
        d.rectangle([x0 * u, y0 * u, x1 * u, y1 * u], fill=c + (255,), outline=WHITE + (255,), width=1)


@reg("funnel")
def _funnel(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i in range(4):
        w = (26 - i * 5) * u
        y = (16 + i * 12) * u
        d.polygon([((40 - w) * u, y), ((40 + w) * u, y), ((40 + w * 0.7) * u, y + 9 * u), ((40 - w * 0.7) * u, y + 9 * u)], fill=PALETTE[i % len(PALETTE)] + (255,))


@reg("waffle")
def _waffle(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(v)
    for i in range(5):
        for j in range(5):
            on = random.random() > 0.3
            if on:
                d.rectangle([(20 + j * 8) * u, (20 + i * 8) * u, (20 + j * 8 + 6) * u, (20 + i * 8 + 6) * u], fill=PALETTE[(i + j) % len(PALETTE)] + (255,))


@reg("wordcloud")
def _wordcloud(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(v + 3)
    sizes = [8, 13, 10, 6, 15, 7, 11, 9]
    for i, s in enumerate(sizes):
        x = (12 + (i * 13) % 46) * u
        y = (12 + (i * 17) % 40) * u
        d.rounded_rectangle([x, y, x + s * 1.6 * u, y + s * u], radius=2 * u, fill=PALETTE[i % len(PALETTE)] + (200,))


@reg("circle_treemap")
def _circle_treemap(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for (x, y, r, c) in [(40, 40, 22, BLUE), (30, 28, 8, GREEN), (52, 28, 10, ORANGE), (40, 56, 9, PURPLE)]:
        d.ellipse([(x - r) * u, (y - r) * u, (x + r) * u, (y + r) * u], fill=c + (255,))


@reg("venn")
def _venn(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.ellipse([16 * u, 20 * u, 50 * u, 60 * u], fill=BLUE + (120,), outline=BLUE + (255,), width=2)
    d.ellipse([30 * u, 20 * u, 64 * u, 60 * u], fill=ORANGE + (120,), outline=ORANGE + (255,), width=2)


@reg("mosaic")
def _mosaic(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.rectangle([18 * u, 18 * u, 62 * u, 62 * u], fill=BLUE + (180,))
    d.rectangle([30 * u, 18 * u, 62 * u, 36 * u], fill=GREEN + (200,))
    d.rectangle([30 * u, 36 * u, 46 * u, 62 * u], fill=ORANGE + (200,))
    d.rectangle([46 * u, 46 * u, 62 * u, 62 * u], fill=RED + (200,))


@reg("scatter")
def _scatter(cv, v):
    cv.card()
    cv.grid()
    d, u = cv.d, cv.size / 80.0
    random.seed(7 + v)
    for i in range(12):
        x = 20 + random.random() * 44
        y = 20 + random.random() * 42
        c = PALETTE[int(random.random() * 4) % len(PALETTE)]
        d.ellipse([(x - 2.5) * u, (y - 2.5) * u, (x + 2.5) * u, (y + 2.5) * u], fill=c + (255,))


@reg("bubble")
def _bubble(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for (x, y, r, c) in [(30, 36, 7, BLUE), (48, 30, 11, GREEN), (44, 52, 5, ORANGE), (26, 54, 4, PURPLE)]:
        d.ellipse([(x - r) * u, (y - r) * u, (x + r) * u, (y + r) * u], fill=c + (180,))


@reg("violin")
def _violin(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.polygon([(40 - 8) * u, 16 * u, (40 + 8) * u, 16 * u, (40 + 18) * u, 40 * u, (40 + 8) * u, 64 * u, (40 - 8) * u, 64 * u, (40 - 18) * u, 40 * u], fill=GREEN + (140,))
    _line(d, u, [(40, 16), (40, 64)], BLUE, 2)


@reg("density2d")
def _density2d(cv, v):
    cv.card()
    cv.grid()
    d, u = cv.d, cv.size / 80.0
    for r in (8, 14, 20, 26):
        d.ellipse([(40 - r) * u, (40 - r) * u, (40 + r) * u, (40 + r) * u], outline=ORANGE + (180,), width=2)


@reg("contour")
def _contour(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for r, c in [(6, BLUE), (12, GREEN), (18, ORANGE), (24, RED)]:
        d.ellipse([(40 - r) * u, (42 - r) * u, (40 + r) * u, (42 + r) * u], outline=c + (200,), width=2)


@reg("bcg")
def _bcg(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.line([40 * u, 16 * u, 40 * u, 64 * u], fill=GRID + (220,), width=2)
    d.line([16 * u, 40 * u, 64 * u, 40 * u], fill=GRID + (220,), width=2)
    random.seed(11)
    for i in range(10):
        x = 20 + random.random() * 40
        y = 20 + random.random() * 40
        c = GREEN if x > 40 and y < 40 else (BLUE if x < 40 and y < 40 else (ORANGE if x < 40 else RED))
        d.ellipse([(x - 2.5) * u, (y - 2.5) * u, (x + 2.5) * u, (y + 2.5) * u], fill=c + (255,))


@reg("beeswarm")
def _beeswarm(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.line([14 * u, 40 * u, 66 * u, 40 * u], fill=TEXT + (200,), width=2)
    random.seed(5)
    for i in range(14):
        x = 18 + random.random() * 44
        y = 40 + (random.random() - 0.5) * 22
        d.ellipse([(x - 2) * u, (y - 2) * u, (x + 2) * u, (y + 2) * u], fill=BLUE + (255,))


@reg("ridgeline")
def _ridgeline(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i, (ybase, c) in enumerate([(52, BLUE), (42, GREEN), (32, ORANGE)]):
        d.polygon([(14 * u, (ybase + 6) * u), (14 * u, ybase * u), (24 * u, (ybase - 7) * u), (34 * u, ybase * u), (44 * u, (ybase - 5) * u), (54 * u, ybase * u), (66 * u, (ybase + 4) * u), (66 * u, (ybase + 6) * u)], fill=c + (90,))


@reg("parallel")
def _parallel(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for c, offsets in [(BLUE, [0, 0, 0]), (GREEN, [5, -4, 3]), (ORANGE, [-3, 5, -2])]:
        d.line([(20 + offsets[0]) * u, 20 * u, (40 + offsets[1]) * u, 42 * u, (60 + offsets[2]) * u, 20 * u], fill=c + (220,), width=2)


@reg("marginal")
def _marginal(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    # 上/右边缘直方 + 中部散点
    random.seed(9)
    for i in range(10):
        x = 22 + random.random() * 36
        y = 22 + random.random() * 36
        d.ellipse([(x - 2) * u, (y - 2) * u, (x + 2) * u, (y + 2) * u], fill=BLUE + (200,))
    for i in range(5):
        d.rectangle([(22 + i * 8) * u, 13 * u, (22 + i * 8 + 5) * u, 18 * u], fill=GREEN + (220,))
        d.rectangle([61 * u, (22 + i * 8) * u, 66 * u, (22 + i * 8 + 5) * u], fill=ORANGE + (220,))


@reg("hexbin")
def _hexbin(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    def hexagon(cx, cy, r):
        pts = []
        for i in range(6):
            a = math.pi / 6 + i * math.pi / 3
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return pts
    for j in range(4):
        for i in range(4):
            cx = 18 + i * 12
            cy = 22 + j * 11 + (6 if i % 2 else 0)
            r = 4.5
            d.polygon([(x * u, y * u) for x, y in hexagon(cx, cy, r)], fill=BLUE + (90 + (i + j) * 30,))


@reg("scatter3d")
def _scatter3d(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    _line(d, u, [(18, 60), (18, 20), (64, 12)], GRID + (180,), 2)
    _line(d, u, [(18, 60), (64, 60), (64, 12)], GRID + (180,), 2)
    random.seed(13)
    for i in range(10):
        x = 22 + random.random() * 38
        y = 22 + random.random() * 34
        d.ellipse([(x - 2) * u, (y - 2) * u, (x + 2) * u, (y + 2) * u], fill=ORANGE + (255,))


@reg("surface")
def _surface(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    # 伪 3D 网格面
    for i in range(5):
        d.line([(18 + i * 4) * u, (60 - i * 8) * u, (64 - i * 4) * u, (14 + i * 8) * u], fill=GREEN + (200,), width=1)
        d.line([(18 + i * 10) * u, (60 - i * 8) * u, (64) * u, (60 - i * 8) * u], fill=GREEN + (140,), width=1)


@reg("stream")
def _stream(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    xs = list(range(14, 68, 6))
    for base, c in [((30, 34), BLUE), ((42, 46), ORANGE), ((52, 56), GREEN)]:
        d.polygon([(14 * u, base[0] * u)] + [(x * u, (base[0] + 4 * math.sin(i / 2)) * u) for i, x in enumerate(xs)] + [(68 * u, base[1] * u)], fill=c + (90,))


@reg("box")
def _box(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    if v == 0:
        for i, x in enumerate([24, 40, 56]):
            d.line([x * u, 18 * u, x * u, 62 * u], fill=GRID + (200,), width=1)
            d.line([(x - 4) * u, 22 * u, (x + 4) * u, 22 * u], fill=TEXT + (200,), width=2)
            d.line([(x - 4) * u, 58 * u, (x + 4) * u, 58 * u], fill=TEXT + (200,), width=2)
            d.rectangle([(x - 5) * u, 30 * u, (x + 5) * u, 50 * u], fill=BLUE + (120,), outline=BLUE + (255,), width=2)
            d.line([x * u, 40 * u, x * u, 40 * u], fill=TEXT + (255,), width=2)
    else:
        x = 40
        d.line([x * u, 18 * u, x * u, 62 * u], fill=GRID + (200,), width=1)
        d.line([(x - 5) * u, 22 * u, (x + 5) * u, 22 * u], fill=TEXT + (200,), width=2)
        d.line([(x - 5) * u, 58 * u, (x + 5) * u, 58 * u], fill=TEXT + (200,), width=2)
        d.rectangle([(x - 6) * u, 30 * u, (x + 6) * u, 52 * u], fill=BLUE + (120,), outline=BLUE + (255,), width=2)


@reg("hist")
def _hist(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(17)
    hs = [20 + random.random() * 30 for _ in range(6)]
    for i, h in enumerate(hs):
        x = 18 + i * 8
        d.rectangle([x * u, (64 - h) * u, (x + 6) * u, 64 * u], fill=BLUE + (255,))


@reg("heatmap")
def _heatmap(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(19)
    for i in range(5):
        for j in range(5):
            t = random.random()
            c = (BLUE[0], int(BLUE[1] + t * 100), int(BLUE[2] + t * 90)) if t < 0.6 else (int(240 - t * 100), 147, 43)
            d.rectangle([(18 + j * 9) * u, (18 + i * 9) * u, (18 + j * 9 + 7) * u, (18 + i * 9 + 7) * u], fill=c + (255,))


@reg("corr")
def _corr(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(23 + v)
    for i in range(4):
        for j in range(4):
            t = random.random()
            if i == j:
                t = 1.0
            r = int(255 * t)
            c = (int(231 - r * 0.7), int(76 + r * 0.5), int(60 + r * 0.5))
            if t < 0.4:
                c = (BLUE[0], BLUE[1], BLUE[2] + int(t * 80))
            d.ellipse([(20 + j * 11) * u, (20 + i * 11) * u, (20 + j * 11 + 8) * u, (20 + i * 11 + 8) * u], fill=c + (255,))


@reg("mantel")
def _mantel(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(29)
    for i in range(3):
        for j in range(3):
            d.rectangle([(16 + j * 7) * u, (20 + i * 7) * u, (16 + j * 7 + 5) * u, (20 + i * 7 + 5) * u], fill=BLUE + (100 + i * 30 + j * 30,))
    for i in range(3):
        for j in range(3):
            d.rectangle([(50 + j * 7) * u, (20 + i * 7) * u, (50 + j * 7 + 5) * u, (20 + i * 7 + 5) * u], fill=ORANGE + (100 + i * 30 + j * 30,))
    _line(d, u, [(40, 36), (52, 36)], GRID + (220,), 2)


@reg("pareto")
def _pareto(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    hs = [34, 28, 20, 14, 8]
    for i, h in enumerate(hs):
        x = 18 + i * 9
        d.rectangle([x * u, (64 - h) * u, (x + 6) * u, 64 * u], fill=BLUE + (255,))
    _line(d, u, [(21, 30), (30, 36), (39, 40), (48, 44), (57, 47)], RED, 2)
    _dots(d, u, [(21, 30), (30, 36), (39, 40), (48, 44), (57, 47)], RED, 2.5)


@reg("errorbar")
def _errorbar(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i, (h, e) in enumerate([(30, 6), (42, 8), (24, 5), (36, 7)]):
        x = 20 + i * 11
        d.rectangle([x * u, (64 - h) * u, (x + 6) * u, 64 * u], fill=BLUE + (255,))
        d.line([(x + 3) * u, (64 - h - e) * u, (x + 3) * u, (64 - h + e) * u], fill=TEXT + (255,), width=2)
        d.line([(x + 1) * u, (64 - h - e) * u, (x + 5) * u, (64 - h - e) * u], fill=TEXT + (255,), width=2)
        d.line([(x + 1) * u, (64 - h + e) * u, (x + 5) * u, (64 - h + e) * u], fill=TEXT + (255,), width=2)


@reg("pca")
def _pca(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    _line(d, u, [(20, 56), (58, 22)], GREEN, 3)
    _line(d, u, [(20, 56), (60, 60)], BLUE, 3)
    random.seed(31)
    for i in range(8):
        x = 26 + random.random() * 32
        y = 30 + random.random() * 26
        d.ellipse([(x - 2) * u, (y - 2) * u, (x + 2) * u, (y + 2) * u], fill=ORANGE + (255,))


@reg("kmeans")
def _kmeans(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    clusters = [((28, 30), BLUE), ((50, 26), GREEN), ((40, 50), ORANGE)]
    for (cx, cy), c in clusters:
        for dx, dy in [(-8, -6), (-6, 5), (4, -8), (7, 3), (-2, 8), (8, 8)]:
            d.ellipse([(cx + dx - 2.5) * u, (cy + dy - 2.5) * u, (cx + dx + 2.5) * u, (cy + dy + 2.5) * u], fill=c + (255,))
        d.ellipse([(cx - 4) * u, (cy - 4) * u, (cx + 4) * u, (cy + 4) * u], fill=c + (255,), outline=WHITE + (255,), width=2)


@reg("dendrogram")
def _dendrogram(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    ys = [22, 32, 42, 52]
    _line(d, u, [(16, ys[0]), (16, ys[-1])], GRID + (200,), 2)
    for y in ys:
        _line(d, u, [(16, y), (24, y)], GRID + (200,), 2)
    _line(d, u, [(24, ys[0]), (24, ys[2])], BLUE, 2)
    _line(d, u, [(24, ys[1]), (24, ys[3])], GREEN, 2)
    _line(d, u, [(24, ys[0]), (24, ys[1])], ORANGE, 2)
    _line(d, u, [(24, ys[2]), (24, ys[3])], PURPLE, 2)
    _line(d, u, [(24, (ys[0] + ys[1]) / 2), (36, 37)], TEXT + (200,), 2)


@reg("elbow")
def _elbow(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    pts = [(16, 52), (28, 44), (40, 40), (52, 38), (64, 37)]
    _line(d, u, pts, BLUE, 3)
    _dots(d, u, pts, ORANGE, 3)
    d.ellipse([38 * u, 38 * u, 44 * u, 44 * u], outline=RED + (255,), width=2)


@reg("silhouette")
def _silhouette(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i, (l, r, c) in enumerate([(12, 8, BLUE), (10, 12, GREEN), (14, 6, ORANGE), (8, 14, PURPLE)]):
        y = (24 + i * 10) * u
        d.rectangle([(40 - l) * u, y, 40 * u, y + 5 * u], fill=c + (255,))
        d.rectangle([40 * u, y, (40 + r) * u, y + 5 * u], fill=c + (255,))


@reg("gmm")
def _gmm(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for (x, y, rx, ry, c) in [(30, 34, 12, 8, BLUE), (50, 32, 9, 12, GREEN), (40, 52, 10, 7, ORANGE)]:
        d.ellipse([(x - rx) * u, (y - ry) * u, (x + rx) * u, (y + ry) * u], outline=c + (255,), width=2)


@reg("pam")
def _pam(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for (cx, cy, c) in [(28, 32, BLUE), (50, 30, GREEN), (40, 50, ORANGE)]:
        for dx, dy in [(-7, -5), (5, -6), (-3, 6), (8, 3)]:
            d.ellipse([(cx + dx - 2) * u, (cy + dy - 2) * u, (cx + dx + 2) * u, (cy + dy + 2) * u], fill=c + (180,))
        d.polygon([(cx * u, (cy - 6) * u), ((cx + 4) * u, (cy + 5) * u), ((cx - 4) * u, (cy + 5) * u)], fill=c + (255,))


@reg("fcm")
def _fcm(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(37)
    for i in range(12):
        x = 22 + random.random() * 36
        y = 22 + random.random() * 36
        d.ellipse([(x - 2) * u, (y - 2) * u, (x + 2) * u, (y + 2) * u], fill=PURPLE + (255,))
    d.ellipse([30 * u, 28 * u, 40 * u, 38 * u], outline=ORANGE + (255,), width=2)
    d.ellipse([46 * u, 34 * u, 56 * u, 44 * u], outline=GREEN + (255,), width=2)


@reg("gapstat")
def _gapstat(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    pts = [(16, 52), (28, 44), (40, 40), (52, 38), (64, 37)]
    _line(d, u, pts, BLUE, 3)
    _dots(d, u, pts, ORANGE, 3)
    d.line([(40 - 6) * u, 48 * u, (40 + 6) * u, 32 * u], fill=RED + (255,), width=2)


@reg("splom")
def _splom(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(41)
    for i in range(3):
        for j in range(3):
            ox, oy = 18 + j * 15, 18 + i * 15
            d.rectangle([ox * u, oy * u, (ox + 12) * u, (oy + 12) * u], fill=GRID + (80,))
            for k in range(4):
                x = ox + 2 + random.random() * 8
                y = oy + 2 + random.random() * 8
                d.ellipse([(x - 1.5) * u, (y - 1.5) * u, (x + 1.5) * u, (y + 1.5) * u], fill=BLUE + (200,))


@reg("biplot")
def _biplot(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    _line(d, u, [(18, 58), (56, 26)], GREEN, 3)
    _line(d, u, [(18, 58), (60, 58)], BLUE, 3)
    random.seed(43)
    for i in range(8):
        x = 26 + random.random() * 30
        y = 34 + random.random() * 22
        d.ellipse([(x - 2) * u, (y - 2) * u, (x + 2) * u, (y + 2) * u], fill=ORANGE + (255,))


@reg("tsne")
def _tsne(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    groups = [((28, 30), BLUE), ((52, 28), GREEN), ((40, 52), ORANGE)]
    for (cx, cy), c in groups:
        for dx, dy in [(-7, -5), (-5, 6), (6, -7), (7, 4), (-2, 9)]:
            d.ellipse([(cx + dx - 2.5) * u, (cy + dy - 2.5) * u, (cx + dx + 2.5) * u, (cy + dy + 2.5) * u], fill=c + (255,))


@reg("bic")
def _bic(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    pts = [(16, 36), (28, 42), (40, 50), (52, 55), (64, 58)]
    _line(d, u, pts, BLUE, 3)
    _dots(d, u, pts, ORANGE, 3)
    d.ellipse([(40 - 4) * u, (50 - 4) * u, (40 + 4) * u, (50 + 4) * u], outline=RED + (255,), width=2)


@reg("dbscan")
def _dbscan(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for (cx, cy, c) in [(28, 32, BLUE), (50, 30, GREEN)]:
        for dx, dy in [(-6, -5), (5, -6), (-4, 6), (7, 3)]:
            d.ellipse([(cx + dx - 2.5) * u, (cy + dy - 2.5) * u, (cx + dx + 2.5) * u, (cy + dy + 2.5) * u], fill=c + (255,))
    for (x, y) in [(22, 54), (60, 50), (56, 58)]:
        d.ellipse([(x - 2) * u, (y - 2) * u, (x + 2) * u, (y + 2) * u], fill=RED + (255,))


@reg("meanshift")
def _meanshift(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(47)
    for i in range(12):
        x = 22 + random.random() * 36
        y = 22 + random.random() * 36
        d.ellipse([(x - 2) * u, (y - 2) * u, (x + 2) * u, (y + 2) * u], fill=BLUE + (200,))
    d.ellipse([36 * u, 36 * u, 46 * u, 46 * u], outline=ORANGE + (255,), width=2)
    d.ellipse([52 * u, 26 * u, 60 * u, 34 * u], outline=GREEN + (255,), width=2)


@reg("qq")
def _qq(cv, v):
    cv.card()
    cv.grid()
    d, u = cv.d, cv.size / 80.0
    _line(d, u, [(18, 62), (62, 18)], TEXT + (180,), 2)
    random.seed(53)
    for i in range(10):
        t = i / 9
        x = 20 + t * 40 + (random.random() - 0.5) * 4
        y = 60 - t * 40 + (random.random() - 0.5) * 4
        d.ellipse([(x - 2.5) * u, (y - 2.5) * u, (x + 2.5) * u, (y + 2.5) * u], fill=BLUE + (255,))


@reg("pp")
def _pp(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    _line(d, u, [(18, 62), (62, 18)], TEXT + (180,), 2)
    random.seed(59)
    for i in range(10):
        t = i / 9
        x = 20 + t * 40
        y = 60 - t * 40 + (random.random() - 0.5) * 6
        d.ellipse([(x - 2.5) * u, (y - 2.5) * u, (x + 2.5) * u, (y + 2.5) * u], fill=GREEN + (255,))


@reg("ecdf")
def _ecdf(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.line([14 * u, 62 * u, 66 * u, 62 * u], fill=GRID + (200,), width=1)
    d.line([14 * u, 62 * u, 14 * u, 18 * u], fill=GRID + (200,), width=1)
    y = 60
    for i, x in enumerate([14, 22, 30, 38, 46, 54, 62]):
        d.line([x * u, y * u, (x + 8) * u, y * u], fill=BLUE + (255,), width=2)
        y = int(y - 6 - i)
        d.line([(x + 8) * u, (y + 6) * u, (x + 8) * u, y * u], fill=BLUE + (255,), width=2)


@reg("probdist")
def _probdist(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    pts = [(x, 44 - 28 * math.exp(-((x - 40) ** 2) / 300)) for x in range(14, 68, 4)]
    _line(d, u, pts, BLUE, 3)
    d.polygon([(x * u, y * u) for x, y in pts] + [(66 * u, 62 * u), (14 * u, 62 * u)], fill=BLUE + (60,))


@reg("run")
def _run(cv, v):
    cv.card()
    cv.grid()
    d, u = cv.d, cv.size / 80.0
    pts = [(16, 50), (26, 34), (36, 46), (46, 28), (56, 40), (66, 30)]
    _line(d, u, pts, BLUE, 3)
    _dots(d, u, pts, ORANGE, 3)
    _line(d, u, [(16, 40), (66, 40)], RED + (160,), 1)


@reg("xmr")
def _xmr(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    pts = [(16, 44), (26, 30), (36, 40), (46, 26), (56, 36), (66, 28)]
    _line(d, u, pts, BLUE, 3)
    _dots(d, u, pts, BLUE, 3)
    _line(d, u, [(16, 34), (66, 34)], GREEN, 2)
    _line(d, u, [(16, 24), (66, 24)], RED + (160,), 1)
    _line(d, u, [(16, 44), (66, 44)], RED + (160,), 1)


@reg("xbar")
def _xbar(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    pts = [(16, 46), (28, 32), (40, 40), (52, 30), (64, 38)]
    _line(d, u, pts, BLUE, 3)
    _dots(d, u, pts, BLUE, 3)
    _line(d, u, [(16, 37), (66, 37)], GREEN, 2)
    _line(d, u, [(16, 27), (66, 27)], RED + (160,), 1)
    _line(d, u, [(16, 47), (66, 47)], RED + (160,), 1)


@reg("capability")
def _capability(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(61)
    hs = [8 + random.random() * 34 for _ in range(7)]
    for i, h in enumerate(hs):
        x = 18 + i * 7
        d.rectangle([x * u, (64 - h) * u, (x + 5) * u, 64 * u], fill=BLUE + (255,))
    d.line([26 * u, 18 * u, 26 * u, 64 * u], fill=GREEN + (255,), width=2)
    d.line([54 * u, 18 * u, 54 * u, 64 * u], fill=GREEN + (255,), width=2)


@reg("lorenz")
def _lorenz(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    _line(d, u, [(16, 62), (64, 14)], GRID + (200,), 2)
    pts = [(16, 62), (28, 48), (40, 34), (52, 22), (64, 14)]
    _line(d, u, pts, BLUE, 3)
    d.polygon([(x * u, y * u) for x, y in pts] + [(64 * u, 62 * u)], fill=BLUE + (50,))


@reg("roc")
def _roc(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    _line(d, u, [(16, 62), (64, 14)], GRID + (200,), 2)
    pts = [(16, 62), (26, 50), (36, 40), (46, 28), (56, 18), (64, 14)]
    _line(d, u, pts, GREEN, 3)


@reg("forest")
def _forest(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.line([40 * u, 16 * u, 40 * u, 64 * u], fill=GRID + (160,), width=1)
    for i, (c, lo, hi) in enumerate([(20, 34, 46), (32, 26, 40), (44, 36, 50), (28, 30, 44)]):
        y = (24 + i * 10) * u
        d.line([lo * u, y, hi * u, y], fill=TEXT + (200,), width=2)
        d.ellipse([(c - 3.5) * u, y - 3.5 * u, (c + 3.5) * u, y + 3.5 * u], fill=ORANGE + (255,))


@reg("density")
def _density(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    pts = [(14, 58), (24, 44), (34, 30), (44, 26), (54, 38), (66, 54)]
    _line(d, u, pts, BLUE, 3)
    d.polygon([(x * u, y * u) for x, y in pts] + [(66 * u, 62 * u), (14 * u, 62 * u)], fill=BLUE + (50,))


@reg("smallmultiples")
def _smallmultiples(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i in range(4):
        ox, oy = (16 + (i % 2) * 26), (18 + (i // 2) * 22)
        d.rectangle([ox * u, oy * u, (ox + 22) * u, (oy + 18) * u], fill=GRID + (60,))
        for j, h in enumerate([8, 12, 6, 10]):
            x = ox + 2 + j * 5
            d.rectangle([x * u, (oy + 16 - h) * u, (x + 3) * u, (oy + 16) * u], fill=PALETTE[(i + j) % len(PALETTE)] + (255,))


@reg("kpi")
def _kpi(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.rounded_rectangle([18 * u, 18 * u, 62 * u, 62 * u], radius=4 * u, fill=WHITE + (255,), outline=BLUE + (255,), width=2)
    f = _font(int(16 * u))
    d.text((32 * u, 26 * u), "1,234", fill=BLUE + (255,), font=f)
    d.rectangle([24 * u, 46 * u, 56 * u, 50 * u], fill=GREEN + (255,))
    if v == 1:
        d.rectangle([24 * u, 46 * u, 40 * u, 50 * u], fill=ORANGE + (255,))
        d.rectangle([24 * u, 54 * u, 48 * u, 57 * u], fill=GREEN + (255,))


@reg("gauge")
def _gauge(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    if v == 0:
        d.arc([18 * u, 20 * u, 62 * u, 64 * u], 180, 300, fill=BLUE + (255,), width=max(1, int(8 * u)))
        d.arc([18 * u, 20 * u, 62 * u, 64 * u], 300, 360, fill=GRID + (160,), width=max(1, int(8 * u)))
        _line(d, u, [(40, 42), (52, 30)], TEXT + (220,), 3)
    else:
        d.arc([18 * u, 20 * u, 62 * u, 64 * u], 180, 340, fill=GREEN + (255,), width=max(1, int(8 * u)))


@reg("rose")
def _rose(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i in range(8):
        a0 = i * math.pi / 4
        a1 = (i + 1) * math.pi / 4
        r = 10 + (i % 4) * 4
        d.pieslice([(40 - r) * u, (42 - r) * u, (40 + r) * u, (42 + r) * u], math.degrees(a0) - 90, math.degrees(a1) - 90, fill=PALETTE[i % len(PALETTE)] + (220,))


@reg("chord")
def _chord(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.ellipse([16 * u, 16 * u, 64 * u, 64 * u], outline=GRID + (220,), width=2)
    for (a, c) in [(0, BLUE), (90, GREEN), (180, ORANGE), (270, PURPLE)]:
        x = 40 + 22 * math.cos(math.radians(a))
        y = 40 + 22 * math.sin(math.radians(a))
        d.arc([(x - 5) * u, (y - 5) * u, (x + 5) * u, (y + 5) * u], a, a + 80, fill=c + (255,), width=max(1, int(5 * u)))
    _line(d, u, [(40, 40), (52, 30)], RED + (200,), 2)
    _line(d, u, [(40, 40), (30, 50)], ORANGE + (200,), 2)


@reg("graph")
def _graph(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    nodes = [(20, 22), (58, 18), (52, 54), (24, 52), (40, 38)]
    for i, a in enumerate(nodes):
        for j in range(i + 1, len(nodes)):
            if (i + j) % 3 != 0:
                _line(d, u, [a, nodes[j]], GRID + (160,), 1)
    for (x, y, c) in [(20, 22, BLUE), (58, 18, GREEN), (52, 54, ORANGE), (24, 52, PURPLE), (40, 38, RED)]:
        d.ellipse([(x - 4) * u, (y - 4) * u, (x + 4) * u, (y + 4) * u], fill=c + (255,))


@reg("themeriver")
def _themeriver(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    xs = list(range(14, 68, 6))
    for base, c in [((28, 34), BLUE), ((40, 46), ORANGE), ((52, 56), GREEN)]:
        d.polygon([(14 * u, base[0] * u)] + [(x * u, (base[0] + 5 * math.sin(i / 2)) * u) for i, x in enumerate(xs)] + [(68 * u, base[1] * u)], fill=c + (90,))


@reg("truncated")
def _truncated(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i, h in enumerate([30, 44, 12, 20]):
        x = 20 + i * 10
        d.rectangle([x * u, (64 - h) * u, (x + 6) * u, 64 * u], fill=BLUE + (255,))
    d.rectangle([14 * u, 42 * u, 66 * u, 46 * u], fill=WHITE + (200,))
    d.line([14 * u, 44 * u, 66 * u, 44 * u], fill=GRID + (200,), width=2)


@reg("truncated_barh")
def _truncated_barh(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i, w in enumerate([30, 44, 12, 20]):
        y = 20 + i * 11
        d.rectangle([14 * u, y * u, (14 + w) * u, (y + 6) * u], fill=BLUE + (255,))
    d.rectangle([14 * u, 14 * u, 18 * u, 66 * u], fill=WHITE + (200,))
    d.line([16 * u, 14 * u, 16 * u, 66 * u], fill=GRID + (200,), width=2)


@reg("milestone")
def _milestone(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    _line(d, u, [(14, 50), (66, 50)], GRID + (200,), 2)
    for i, (x, c) in enumerate([(20, BLUE), (32, GREEN), (44, ORANGE), (58, PURPLE)]):
        d.ellipse([(x - 5) * u, (45) * u, (x + 5) * u, (55) * u], fill=c + (255,))
        d.line([x * u, 50 * u, x * u, (34 + (i % 2) * 6) * u], fill=GRID + (220,), width=1)


@reg("sankey")
def _sankey(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for y0, y1, c in [(20, 34, BLUE), (28, 46, GREEN), (36, 58, ORANGE)]:
        d.polygon([(24 * u, y0 * u), (26 * u, y1 * u), (56 * u, y1 * u), (54 * u, y0 * u)], fill=c + (180,))
    d.rectangle([14 * u, 18 * u, 24 * u, 60 * u], fill=GRID + (120,))
    d.rectangle([56 * u, 22 * u, 66 * u, 58 * u], fill=GRID + (120,))


@reg("sunburst")
def _sunburst(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.pieslice([22 * u, 22 * u, 58 * u, 58 * u], 0, 120, fill=BLUE + (255,))
    d.pieslice([22 * u, 22 * u, 58 * u, 58 * u], 120, 240, fill=GREEN + (255,))
    d.pieslice([22 * u, 22 * u, 58 * u, 58 * u], 240, 360, fill=ORANGE + (255,))
    d.pieslice([32 * u, 32 * u, 48 * u, 48 * u], 0, 150, fill=RED + (255,))
    d.pieslice([32 * u, 32 * u, 48 * u, 48 * u], 150, 300, fill=PURPLE + (255,))
    d.ellipse([38 * u, 38 * u, 42 * u, 42 * u], fill=WHITE + (255,))


@reg("candlestick")
def _candlestick(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i, (lo, op, cl, hi) in enumerate([(28, 30, 42, 46), (22, 24, 38, 42), (30, 44, 36, 48)]):
        x = 22 + i * 12
        up = cl > op
        c = GREEN if up else RED
        d.line([(x + 3) * u, lo * u, (x + 3) * u, hi * u], fill=TEXT + (200,), width=2)
        d.rectangle([x * u, min(op, cl) * u, (x + 6) * u, max(op, cl) * u], fill=c + (255,), outline=c + (255,))


@reg("calendar")
def _calendar(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(67)
    for i in range(5):
        for j in range(7):
            t = random.random()
            c = (BLUE[0], BLUE[1], BLUE[2] + int(t * 120)) if t > 0.4 else GRID + (100,)
            d.rectangle([(16 + j * 7) * u, (20 + i * 8) * u, (16 + j * 7 + 5) * u, (20 + i * 8 + 5) * u], fill=_norm_color(c))


@reg("mapbubble")
def _mapbubble(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.line([16 * u, 34 * u, 62 * u, 34 * u], fill=GRID + (200,), width=1)
    d.line([16 * u, 34 * u, 20 * u, 60 * u], fill=GRID + (200,), width=1)
    for (x, y, r, c) in [(32, 26, 8, BLUE), (42, 30, 5, ORANGE), (50, 40, 10, GREEN)]:
        d.ellipse([(x - r) * u, (y - r) * u, (x + r) * u, (y + r) * u], fill=c + (140,))


@reg("mapheat")
def _mapheat(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    random.seed(71)
    for i in range(6):
        for j in range(6):
            t = random.random()
            c = (int(43 + t * 180), int(111 - t * 40), int(185 - t * 60))
            d.rectangle([(18 + j * 8) * u, (18 + i * 8) * u, (18 + j * 8 + 6) * u, (18 + i * 8 + 6) * u], fill=c + (255,))


@reg("map")
def _map(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    # 简化中国轮廓（抽象多边形示意）
    pts = [(30, 22), (38, 16), (52, 18), (60, 26), (56, 36), (62, 46), (54, 56), (44, 60), (34, 52), (24, 44), (18, 34), (22, 26)]
    d.polygon([(x * u, y * u) for x, y in pts], fill=GREEN + (120,), outline=GREEN + (255,))
    _dots(d, u, [(40, 40)], RED, 2.5)


# ---------- 工具命令符号 ----------
@reg("target")
def _target(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for r, c in [(8, GRID + (200,)), (14, GRID + (180,)), (20, BLUE + (220,))]:
        d.ellipse([(40 - r) * u, (40 - r) * u, (40 + r) * u, (40 + r) * u], outline=c, width=2)
    d.line([40 * u, 18 * u, 40 * u, 62 * u], fill=BLUE + (255,), width=2)
    d.line([18 * u, 40 * u, 62 * u, 40 * u], fill=BLUE + (255,), width=2)
    d.ellipse([(40 - 3) * u, (40 - 3) * u, (40 + 3) * u, (40 + 3) * u], fill=RED + (255,))


@reg("export")
def _export(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    _line(d, u, [(40, 18), (40, 48)], BLUE, 3)
    _line(d, u, [(28, 38), (40, 50), (52, 38)], BLUE, 3)
    _line(d, u, [(18, 56), (62, 56)], GREEN, 3)


@reg("insert")
def _insert(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.rectangle([18 * u, 18 * u, 62 * u, 62 * u], fill=GRID + (60,), outline=BLUE + (255,), width=2)
    d.line([40 * u, 26 * u, 40 * u, 54 * u], fill=GREEN + (255,), width=3)
    d.line([26 * u, 40 * u, 54 * u, 40 * u], fill=GREEN + (255,), width=3)


@reg("transform")
def _transform(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.rectangle([16 * u, 18 * u, 36 * u, 62 * u], fill=BLUE + (140,))
    d.rectangle([44 * u, 18 * u, 64 * u, 62 * u], fill=ORANGE + (140,))
    _line(d, u, [(36, 26), (44, 26)], TEXT + (220,), 2)
    _line(d, u, [(44, 54), (36, 54)], TEXT + (220,), 2)


@reg("dashboard")
def _dashboard(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.rectangle([16 * u, 18 * u, 40 * u, 40 * u], fill=BLUE + (160,))
    d.rectangle([44 * u, 18 * u, 64 * u, 30 * u], fill=GREEN + (160,))
    d.rectangle([44 * u, 34 * u, 64 * u, 48 * u], fill=ORANGE + (160,))
    d.rectangle([16 * u, 44 * u, 40 * u, 62 * u], fill=PURPLE + (140,))


@reg("html")
def _html(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.rectangle([18 * u, 20 * u, 62 * u, 60 * u], fill=GRID + (60,), outline=BLUE + (255,), width=2)
    d.line([28 * u, 32 * u, 36 * u, 40 * u, 28 * u, 48 * u], fill=ORANGE + (255,), width=2)
    d.line([52 * u, 32 * u, 44 * u, 40 * u, 52 * u, 48 * u], fill=GREEN + (255,), width=2)


@reg("clear")
def _clear(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.line([26 * u, 22 * u, 54 * u, 50 * u], fill=RED + (255,), width=4)
    d.line([54 * u, 22 * u, 26 * u, 50 * u], fill=RED + (255,), width=4)


@reg("theme")
def _theme(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    cols = [PALETTE[(v + i) % len(PALETTE)] for i in range(5)]
    for i, c in enumerate(cols):
        x = 20 + (i % 3) * 16
        y = 20 + (i // 3) * 26
        d.ellipse([x * u, y * u, (x + 10) * u, (y + 10) * u], fill=c + (255,))


@reg("align")
def _align(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.rectangle([20 * u, 20 * u, 40 * u, 40 * u], fill=BLUE + (140,), outline=BLUE + (255,), width=2)
    d.rectangle([40 * u, 20 * u, 60 * u, 40 * u], fill=GRID + (80,), outline=GRID + (220,), width=1)
    d.rectangle([20 * u, 40 * u, 40 * u, 60 * u], fill=GRID + (80,), outline=GRID + (220,), width=1)
    d.rectangle([40 * u, 40 * u, 60 * u, 60 * u], fill=GREEN + (120,), outline=GREEN + (255,), width=2)


@reg("size")
def _size(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    _line(d, u, [(20, 60), (60, 20)], BLUE, 3)
    _line(d, u, [(20, 34), (60, 20)], BLUE, 3)
    _line(d, u, [(60, 20), (46, 20)], BLUE, 3)
    _line(d, u, [(22, 22), (22, 38)], GREEN, 3)


@reg("refresh")
def _refresh(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.arc([22 * u, 18 * u, 58 * u, 54 * u], 20, 280, fill=BLUE + (255,), width=4)
    d.polygon([(58 * u, 20 * u), (66 * u, 30 * u), (52 * u, 32 * u)], fill=GREEN + (255,))


@reg("color")
def _color(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    d.ellipse([20 * u, 20 * u, 60 * u, 60 * u], fill=GRID + (80,))
    d.pieslice([20 * u, 20 * u, 60 * u, 60 * u], 0, 60, fill=RED + (255,))
    d.pieslice([20 * u, 20 * u, 60 * u, 60 * u], 60, 140, fill=GREEN + (255,))
    d.pieslice([20 * u, 20 * u, 60 * u, 60 * u], 140, 240, fill=BLUE + (255,))
    d.pieslice([20 * u, 20 * u, 60 * u, 60 * u], 240, 360, fill=ORANGE + (255,))


@reg("dataarea")
def _dataarea(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i in range(4):
        for j in range(4):
            d.rectangle([(18 + j * 10) * u, (18 + i * 10) * u, (18 + j * 10 + 8) * u, (18 + i * 10 + 8) * u], fill=GRID + (80,) if (i + j) % 2 else BLUE + (120,))
    _line(d, u, [(30, 56), (54, 32)], GREEN, 3)
    _dots(d, u, [(30, 56), (54, 32)], GREEN, 3)


@reg("style")
def _style(cv, v):
    cv.card()
    d, u = cv.d, cv.size / 80.0
    for i, (x0, x1, c) in enumerate([(20, 44, BLUE), (20, 56, GREEN), (20, 36, ORANGE)]):
        y = (24 + i * 13) * u
        d.line([16 * u, y + 3 * u, 64 * u, y + 3 * u], fill=GRID + (160,), width=2)
        d.rounded_rectangle([x0 * u, y, x1 * u, y + 6 * u], radius=2 * u, fill=c + (255,))
        d.ellipse([(x1 - 2) * u, y + 3 * u - 4 * u, (x1 + 2) * u, y + 3 * u + 4 * u], fill=WHITE + (255,), outline=TEXT + (255,))


# ---------- 主生成逻辑 ----------
def draw_cmd(cmd, shape, variant, size):
    cv = Canvas(size)
    fn = SHAPES.get(shape)
    if not fn:
        # 兜底：无形状 → 画一个色块+问号
        cv.card()
        f = _font(int(size * 0.5))
        cv.d.text((size * 0.3, size * 0.25), "?", fill=BLUE + (255,), font=f)
        return cv.img
    fn(cv, variant)
    return cv.img


def gen():
    commands = {}
    for cmd, (shape, variant) in CHART_ICON_MAP.items():
        commands["chart_" + cmd] = (shape, variant)
    for cmd, (shape, variant) in TOOL_ICON_MAP.items():
        commands[cmd] = (shape, variant)
    count = 0
    for cmd, (shape, variant) in sorted(commands.items()):
        for s in (16, 32, 80):
            img = draw_cmd(cmd, shape, variant, s)
            img.save(os.path.join(OUT, f"{cmd}_{s}.png"), "PNG")
            count += 1
    print(f"生成 {count} 个 PNG（{len(commands)} 命令 × 3 尺寸）到 {OUT}")
    return commands


if __name__ == "__main__":
    gen()
