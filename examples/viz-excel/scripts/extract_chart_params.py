# -*- coding: utf-8 -*-
"""提取全部图表类型所需字段（params + smoke SPECIAL 覆盖），汇总输出。"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from charting.base import CHART_TYPES

# 从 chart_smoke.py 提取 SPECIAL/MULTI_Y（这里直接内联关键结论）
print("total:", len(CHART_TYPES))
from collections import Counter
field_counter = Counter()
for ct, meta in CHART_TYPES.items():
    field_counter.update(meta["params"])
print("字段出现频率：")
for k, v in field_counter.most_common():
    print(f"  {k}: {v}")
print()
print("全部类型 params：")
for ct, meta in sorted(CHART_TYPES.items()):
    print(f"  {ct}: {meta['params']}")
