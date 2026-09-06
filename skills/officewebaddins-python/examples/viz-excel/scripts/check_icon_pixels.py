# -*- coding: utf-8 -*-
"""分析所有图标 PNG：像素多样性 + 是否有非透明像素。判断 Office 是否会因"全透明/单色"判无效。"""
import glob, os
from PIL import Image

def analyze(f):
    im = Image.open(f); im.load()
    px = im.convert("RGBA").resize((16, 16))
    colors = set()
    alphas = set()
    for p in px.getdata():
        colors.add((p[0] // 32, p[1] // 32, p[2] // 32))
        alphas.add(p[3])
    return len(colors), alphas

files = sorted(glob.glob("webroot/assets/icons/*_16.png"))
bad = []
ok = []
for f in files:
    try:
        c, a = analyze(f)
        all_transparent = (len(a) == 1 and 0 in a)
        # 色相不足2 或 全部透明 → 可疑
        if c < 2 or all_transparent:
            bad.append((os.path.basename(f), c, sorted(a)))
        else:
            ok.append(os.path.basename(f))
    except Exception as e:
        bad.append((os.path.basename(f), "ERR", str(e)[:40]))

print("总图标:", len(files))
print("正常(色相>=2且含非透明):", len(ok))
print("可疑:", len(bad))
for b in bad[:12]:
    print("  BAD", b)
