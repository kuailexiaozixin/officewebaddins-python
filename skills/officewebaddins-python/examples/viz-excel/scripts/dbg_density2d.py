import csv, json, urllib.request

rows = list(csv.reader(open("data/samples/auto_mpg.csv", encoding="utf-8")))
hdr = rows[0]
print("列名:", hdr)
empty = 0
for ri, r in enumerate(rows[1:], start=1):
    for ci, v in enumerate(r):
        if v.strip() == "":
            empty += 1
            if empty <= 8:
                print(f"  空值: 列{ci}({hdr[ci]}) 行{ri}")
print("空值总数:", empty)

# 复现后端 density2d 渲染
payload = {
    "chart_type": "density2d",
    "data": {
        "columns": hdr,
        "rows": [r for r in rows[1:6]],
    },
    "config": {"x": 0, "y": 4, "theme": "ggplot2", "bg_style": "white",
               "width": 640, "height": 380, "dpi": 120, "show_values": True},
}
req = urllib.request.Request(
    "http://127.0.0.1:3141/api/chart",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
try:
    resp = urllib.request.urlopen(req, timeout=20)
    body = resp.read().decode("utf-8")
    print("HTTP", resp.status, "| 返回前200:", body[:200])
except urllib.error.HTTPError as e:
    print("HTTPError", e.code, ":", e.read().decode("utf-8")[:400])
except Exception as e:
    print("异常:", type(e).__name__, str(e)[:300])
