# -*- coding: utf-8 -*-
"""判定 Ribbon 按钮实际渲染的图标与候选图标文件的相似度。"""
import os
import numpy as np
from PIL import Image

SHOT = r'C:\Users\贺新\.workbuddy\skills\OfficeWebAddIns-Python\viz-excel\docs\p66_r2_ua_coldstart.png'
BASE = r'C:\Users\贺新\.workbuddy\skills\OfficeWebAddIns-Python\viz-excel\webroot\assets'

# 1. 裁剪 读取选区 按钮图标区（物理坐标）
shot = Image.open(SHOT).convert('RGB')
l, t, r, b = 128, 164, 212, 316
iw = int((r - l) * 0.5)
ih = 60
il = l + (r - l - iw) // 2
it = 175
crop = shot.crop((il, it, il + iw, it + ih)).resize((42, 60), Image.LANCZOS)
crop.save(r'C:\Users\贺新\.workbuddy\skills\OfficeWebAddIns-Python\viz-excel\docs\p66_readsel_crop.png')
sa = np.asarray(crop, dtype=int)

def avg_pixdiff(ref_path):
    if not os.path.exists(ref_path):
        return None
    ref = Image.open(ref_path).convert('RGB').resize((42, 60), Image.LANCZOS)
    rb = np.asarray(ref, dtype=int)
    return float(np.abs(sa - rb).mean())

cands = {
    'readSelection_16.png': os.path.join(BASE, 'icons', 'readSelection_16.png'),
    'readSelection_32.png': os.path.join(BASE, 'icons', 'readSelection_32.png'),
    'icon-16.png': os.path.join(BASE, 'icon-16.png'),
    'icon-32.png': os.path.join(BASE, 'icon-32.png'),
}
for nm, p in cands.items():
    d = avg_pixdiff(p)
    if d is not None:
        print(f'{nm}: 平均像素差={d:.1f}')

# 合成蓝色六边形占位特征：浅蓝背景 + 深蓝六边形
h, w = 60, 42
cx, cy = w / 2, h / 2
rr = 16
synthetic = np.full((h, w, 3), 245, dtype=int)
for y0 in range(h):
    for x0 in range(w):
        dx = abs(x0 - cx)
        dy = abs(y0 - cy)
        if dx <= rr and dy <= rr * 0.9:
            synthetic[y0, x0] = (91, 155, 213)
print(f'合成蓝色六边形: 平均像素差={np.abs(sa - synthetic).mean():.1f}')

# 合成的蓝色纯方块
blk = np.full((h, w, 3), (91, 155, 213), dtype=int)
print(f'纯蓝方块: 平均像素差={np.abs(sa - blk).mean():.1f}')
