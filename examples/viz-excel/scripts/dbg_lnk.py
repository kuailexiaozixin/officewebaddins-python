# 解析 Recent 快捷方式目标，判断 zz_probe 是否有两个同名副本
import os, re

base = r"C:\Users\贺新\AppData\Roaming\Microsoft\Office\Recent"
for name in ["zz_probe_start.xlsx.LNK", "zz_probe_start.xlsx (2).LNK"]:
    p = os.path.join(base, name)
    if not os.path.exists(p):
        print(name, "不存在")
        continue
    data = open(p, "rb").read()
    strs = re.findall(rb"[ -~]{15,}", data)
    targets = []
    for s in strs:
        t = s.decode("ascii", "ignore")
        if ".xlsx" in t or "\\" in t or ":" in t:
            targets.append(t)
    print("==", name, "==")
    for t in targets[:6]:
        print("   ", t)
    print()
