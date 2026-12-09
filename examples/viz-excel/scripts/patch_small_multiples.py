# -*- coding: utf-8 -*-
"""在 mpl_engine 增加 small_multiples 分支与实现。"""
p = 'src/charting/mpl_engine.py'
txt = open(p, encoding='utf-8').read()

# 1. render 分支
old = '    elif chart_type == "corr":\n        p = _corr(rows, cols, config, theme, bg_style, title, width, height, dpi)\n    else:\n        raise ValueError(f"不支持的 mpl 图表类型: {chart_type}")'
new = ('    elif chart_type == "corr":\n'
       '        p = _corr(rows, cols, config, theme, bg_style, title, width, height, dpi)\n'
       '    elif chart_type == "small_multiples":\n'
       '        p = _small_multiples(rows, cols, config, theme, bg_style, title, width, height, dpi)\n'
       '    else:\n'
       '        raise ValueError(f"不支持的 mpl 图表类型: {chart_type}")')
assert old in txt, "branch not found"
txt = txt.replace(old, new)

# 2. 追加 _small_multiples 实现（文件末尾）
func = '''

def _small_multiples(rows, cols, config, theme, bg_style, title, width, height, dpi):
    """多图神器（小型序列图/分面）：按 group 列分组，每个子图绘制迷你图表。"""
    x_i = _idx(config, "x")
    y_i = _idx(config, "y")
    g_i = _idx(config, "group")
    if x_i is None or y_i is None or g_i is None:
        raise ValueError("多图神器需要 x、y、group 字段映射")
    sub_type = config.get("subplot_type", "bar")  # bar / line / area
    groups = {}
    for r in rows:
        g = str(r[g_i] if g_i < len(r) else "")
        groups.setdefault(g, []).append(r)
    n = len(groups)
    cols_grid = max(1, int(config.get("cols_grid", 3)))
    nrows = max(1, math.ceil(n / cols_grid))
    palette = get_palette(theme, 1)
    bg = _setup(theme, bg_style)
    fig, axes = plt.subplots(nrows, cols_grid, figsize=(width / dpi, height / dpi), dpi=dpi,
                             squeeze=False)
    flat = axes.flatten()
    for i, (gname, sub) in enumerate(groups.items()):
        ax = flat[i]
        _style_ax(ax, bg)
        labels = [str(r[x_i] if x_i < len(r) else "") for r in sub]
        vals = [v if v is not None else 0 for v in _num_col(sub, y_i)]
        xx = np.arange(len(sub))
        if sub_type == "line":
            ax.plot(xx, vals, color=palette[0], marker="o", markersize=3, linewidth=1.5)
        elif sub_type == "area":
            ax.fill_between(xx, vals, color=palette[0], alpha=0.4)
            ax.plot(xx, vals, color=palette[0], linewidth=1.2)
        else:
            ax.bar(xx, vals, color=palette[0], width=0.6)
        if len(sub) <= 12:
            ax.set_xticks(xx)
            ax.set_xticklabels(labels, fontsize=6, rotation=45, ha="right")
        ax.set_title(gname, fontsize=9, color=bg["text"])
        ax.tick_params(labelsize=6)
    for j in range(n, len(flat)):
        flat[j].set_visible(False)
    if title:
        fig.suptitle(title, fontsize=12, color=bg["text"])
    fig.tight_layout()
    return _fig_to_payload(fig)
'''
txt = txt.rstrip() + '\n' + func
open(p, 'w', encoding='utf-8').write(txt)
print("patched OK")
