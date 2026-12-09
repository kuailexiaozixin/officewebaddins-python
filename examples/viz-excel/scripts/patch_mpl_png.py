# -*- coding: utf-8 -*-
"""补丁：mpl_engine 同时输出 SVG + PNG base64（回写 Excel 用）。"""
import sys

p = 'src/charting/mpl_engine.py'
txt = open(p, encoding='utf-8').read()

old_fn = '''def _fig_to_svg(fig) -> str:
    buf = io.StringIO()
    fig.savefig(buf, format="svg")
    svg = buf.getvalue()
    buf.close()
    plt.close(fig)
    return svg'''
new_fn = '''def _fig_to_payload(fig, png_dpi: int | None = None) -> dict:
    """同一 figure 输出 SVG + PNG base64（SVG 任务窗格展示 / PNG 回写 Excel）。"""
    svg_buf = io.StringIO()
    fig.savefig(svg_buf, format="svg")
    svg = svg_buf.getvalue()
    svg_buf.close()
    png_buf = io.BytesIO()
    fig.savefig(png_buf, format="png", dpi=png_dpi or 144)
    png = png_buf.getvalue()
    png_buf.close()
    plt.close(fig)
    return {
        "svg": svg,
        "svg_base64": "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii"),
        "png_base64": base64.b64encode(png).decode("ascii"),
    }'''
assert old_fn in txt, "fn not found"
txt = txt.replace(old_fn, new_fn)

txt = txt.replace('return _fig_to_svg(fig)', 'return _fig_to_payload(fig)')

for name in ['_bar', '_line', '_area', '_waterfall', '_pie', '_treemap',
             '_funnel', '_scatter', '_box', '_hist', '_heatmap', '_corr']:
    txt = txt.replace(f'svg = {name}(', f'p = {name}(')

old_ret = '''    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return {
        "format": "svg",
        "content": svg,
        "base64": f"data:image/svg+xml;base64,{b64}",
        "engine": "mpl",
        "chart_type": chart_type,
    }'''
new_ret = '''    return {
        "format": "svg",
        "content": p["svg"],
        "base64": p["svg_base64"],
        "png_base64": p["png_base64"],
        "engine": "mpl",
        "chart_type": chart_type,
    }'''
assert old_ret in txt, "ret not found"
txt = txt.replace(old_ret, new_ret)

open(p, 'w', encoding='utf-8').write(txt)
print("patched OK")
