import csv, json, urllib.request

rows = list(csv.reader(open("data/samples/auto_mpg.csv", encoding="utf-8")))
hdr = rows[0]
data = rows[1:]
print("总行数:", len(data))

def _isnum(s):
    try:
        float(s); return True
    except (ValueError, TypeError):
        return False

# 统计每列非纯数字的取值样本
nonnum = {}
for ci in range(len(hdr)):
    vals = [r[ci] for r in data]
    bad = [v for v in vals if not _isnum(v)]
    if bad:
        nonnum[ci] = list(dict.fromkeys(bad))[:8]

for ci, bads in nonnum.items():
    print(f"  列{ci}({hdr[ci]}): {len(bads)} 类非数字样本 -> {bads}")

# 用完整数据复现 density2d
payload = {
    "chart_type": "density2d",
    "data": {"columns": hdr, "rows": data},
    "config": {"x": 0, "y": 4, "theme": "ggplot2", "bg_style": "white",
               "width": 640, "height": 380, "dpi": 120, "show_values": True},
}
req = urllib.request.Request(
    "http://127.0.0.1:3141/api/chart",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
try:
    resp = urllib.request.urlopen(req, timeout=30)
    body = resp.read().decode("utf-8")
    print("HTTP", resp.status, "| 前200:", body[:200])
except urllib.error.HTTPError as e:
    print("HTTPError", e.code, ":", e.read().decode("utf-8")[:600])
except Exception as e:
    print("异常:", type(e).__name__, str(e)[:400])
