import csv, json, urllib.request

rows = list(csv.reader(open("data/samples/auto_mpg.csv", encoding="utf-8")))
hdr = rows[0]
data = rows[1:]

# 前端 readMappings 产生的形式：y 为数组 [4]，x 为标量 0
payload = {
    "chart_type": "density2d",
    "data": {"columns": hdr, "rows": data},
    "config": {"x": 0, "y": [4], "theme": "ggplot2", "bg_style": "white",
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
    print("HTTP", resp.status, "| 前300:", body[:300])
except urllib.error.HTTPError as e:
    print("HTTPError", e.code, ":", e.read().decode("utf-8")[:800])
except Exception as e:
    print("异常:", type(e).__name__, str(e)[:400])
