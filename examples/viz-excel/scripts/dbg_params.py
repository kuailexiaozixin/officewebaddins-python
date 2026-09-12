import json, urllib.request
req = urllib.request.Request("http://127.0.0.1:3141/api/chart-types")
d = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
for ct in d:
    if ct["type"] == "density2d":
        print("density2d:", json.dumps(ct, ensure_ascii=False))
# 同时列出 demo 常用的几个
for t in ("scatter", "bar", "box", "echarts_boxplot", "hist"):
    for ct in d:
        if ct["type"] == t:
            print(t, "=>", ct.get("params"))
