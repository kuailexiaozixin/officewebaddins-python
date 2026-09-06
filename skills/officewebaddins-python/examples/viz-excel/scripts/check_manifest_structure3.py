# -*- coding: utf-8 -*-
import re
manifest = open("manifest.xml", "r", encoding="utf-8").read()

# 用元素级解析：找到每个 Control 或 Item 元素，提取其 id、FunctionName、bt:Image
# 简单做法：找所有 <FunctionName> 及其之前最近的 bt:Image 引用组
# 用流式解析：逐行，遇到 <bt:Image ... resid> 记下当前 pending 图片；遇到 FunctionName 配对

lines = manifest.split("\n")
cur_img = []
pairs = []  # (funcname, [img16, img32, img80])
seen_func = set()
for ln in lines:
    m = re.search(r'<bt:Image[^>]*size="(\d+)"[^>]*resid="([^"]+)"[^>]*/?>', ln)
    if m:
        cur_img.append((m.group(1), m.group(2)))
        continue
    m2 = re.search(r'<FunctionName[^>]*>([^<]+)</FunctionName>', ln)
    if m2:
        fn = m2.group(1)
        # 收集当前累计的图片，直到遇到下一个 FunctionName 或 Control 结束
        imgs = [r for s, r in cur_img[-6:]]  # 最近6个（3尺寸×2?）
        # 更精确：取最近三个尺寸
        recent = cur_img[-3:]
        pairs.append((fn, recent))
        seen_func.add(fn)
        cur_img = []  # reset per control

print("配对数:", len(pairs))
# 统计哪些 FunctionName 没有配到 3 个尺寸图片
noimg = [(fn, im) for fn, im in pairs if len(im) < 3]
print("未配全3尺寸的命令数:", len(noimg))
for fn, im in noimg[:20]:
    print("  ", fn, im)

# 全部配对摘要
from collections import Counter
print("\n配对的 FunctionName 总数:", len(pairs))
