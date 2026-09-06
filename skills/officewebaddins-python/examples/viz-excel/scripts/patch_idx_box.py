# -*- coding: utf-8 -*-
"""修复：1) _idx 兼容 y 数组传参（真实前端对 y 传数组）；2) boxplot labels→tick_labels。"""
import io

def patch(path):
    txt = io.open(path, encoding='utf-8').read()
    orig = txt

    # 1. _idx 兼容 list（取第一个整数元素）
    old = '''def _idx(config: dict, key: str) -> int | None:
    v = config.get(key)
    if v is None:
        return None
    return int(v) if str(v).lstrip("-").isdigit() else None'''
    new = '''def _idx(config: dict, key: str) -> int | None:
    v = config.get(key)
    if v is None:
        return None
    if isinstance(v, list):
        v = v[0] if v else None
    if v is None:
        return None
    return int(v) if str(v).lstrip("-").isdigit() else None'''
    if old in txt:
        txt = txt.replace(old, new)
        print('  _idx patched')
    else:
        print('  _idx pattern NOT FOUND')

    # 2. boxplot labels -> tick_labels（matplotlib 3.11）
    old_box = "bp = ax.boxplot(data, labels=names, patch_artist=True, widths=0.5)"
    new_box = "bp = ax.boxplot(data, tick_labels=names, patch_artist=True, widths=0.5)"
    if old_box in txt:
        txt = txt.replace(old_box, new_box)
        print('  boxplot patched')
    else:
        print('  boxplot pattern NOT FOUND')

    if txt != orig:
        io.open(path, 'w', encoding='utf-8').write(txt)
        print('  written')
    else:
        print('  no change')

patch('src/charting/mpl_engine.py')
patch('src/charting/echarts_engine.py')
