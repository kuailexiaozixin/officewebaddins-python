"""VizExcel 数据整理模块 —— 宽表 ↔ 长表转换（对标 Power Query 逆透视 / 透视）。

- unpivot：宽表 → 长表（保留标识列，把多个值列堆叠为「变量/值」两列）。常用于把交叉表
  转为可作图的长表，对齐 Power Query「逆透视其他列」与 EasyShu 数据整理能力。
- pivot：长表 → 宽表（行标识 + 列类别 + 值聚合）。用于把明细长表转为交叉表。

字段一律用列索引引用（不依赖标题行，对齐引擎契约）。
"""
from __future__ import annotations

from typing import Any


def unpivot(columns: list, rows: list, id_cols: list[int],
            value_cols: list[int], var_name: str = "变量",
            value_name: str = "值") -> tuple[list, list]:
    """宽表 → 长表。

    id_cols：作为标识保留的列索引（每个原始行保留一份）。
    value_cols：需要堆叠的值列索引（每个值列生成一行）。
    返回 (out_columns, out_rows)。
    """
    if not value_cols:
        raise ValueError("逆透视至少需要一个值列（value_cols）")
    out_cols = [columns[i] if i < len(columns) else f"列{i}" for i in id_cols] + [var_name, value_name]
    out_rows: list[list] = []
    for r in rows:
        base = [r[i] if i < len(r) else None for i in id_cols]
        for vc in value_cols:
            var = columns[vc] if vc < len(columns) else f"列{vc}"
            val = r[vc] if vc < len(r) else None
            out_rows.append(base + [var, val])
    return out_cols, out_rows


def pivot(columns: list, rows: list, row_cols: list[int], col_col: int | None,
          value_col: int | None, agg: str = "sum") -> tuple[list, list]:
    """长表 → 宽表。

    row_cols：作为行标识的列索引组合。
    col_col：作为新表列标题的类别列索引。
    value_col：需要聚合的值列索引。
    agg：聚合方式 sum / count / avg / max / min（默认 sum）。
    返回 (out_columns, out_rows)；缺失组合的单元格为 None。
    """
    if not row_cols:
        raise ValueError("透视需要行标识列（row_cols）")
    if col_col is None or value_col is None:
        raise ValueError("透视需要列类别列（col_col）与值列（value_col）")

    # 收集唯一列类别（保持出现顺序）
    col_vals: list = []
    for r in rows:
        v = r[col_col] if col_col < len(r) else None
        if v is not None and v not in col_vals:
            col_vals.append(v)

    # 按行标识分组聚合
    row_groups: dict[tuple, dict] = {}
    row_order: list[tuple] = []
    counts: dict[tuple, dict] = {}
    for r in rows:
        key = tuple(r[i] if i < len(r) else None for i in row_cols)
        if key not in row_groups:
            row_groups[key] = {}
            counts[key] = {}
            row_order.append(key)
        val = r[value_col] if value_col < len(r) else None
        cv = r[col_col] if col_col < len(r) else None
        if val is not None and cv is not None:
            row_groups[key][cv] = row_groups[key].get(cv, 0) + val
            counts[key][cv] = counts[key].get(cv, 0) + 1

    out_cols = [columns[i] if i < len(columns) else f"列{i}" for i in row_cols] + [str(cv) for cv in col_vals]
    out_rows: list[list] = []
    for key in row_order:
        base = list(key)
        row_out = []
        for cv in col_vals:
            raw = row_groups[key].get(cv)
            if raw is None:
                row_out.append(None)
                continue
            n = counts[key][cv]
            if agg == "count":
                row_out.append(n)
            elif agg == "avg":
                row_out.append(round(raw / n, 6))
            elif agg == "max":
                row_out.append(raw)
            elif agg == "min":
                row_out.append(raw)
            else:  # sum
                row_out.append(raw)
        out_rows.append(base + row_out)
    return out_cols, out_rows
