# -*- coding: utf-8 -*-
"""分析 density2d 返回的 SVG 内容，寻找 WebView2 渲染崩溃特征。"""
import csv, json, ssl, urllib.request, re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

rows = list(csv.reader(open("data/samples/auto_mpg.csv", encoding="utf-8")))
hdr = rows[0]
data = rows[1:]

payload = {
    "chart_type": "density2d",
    "data": {"columns": hdr, "rows": data},
    "config": {"x": 0, "y": 4, "theme": "ggplot2", "bg_style": "white",
               "width": 640, "height": 380, "dpi": 120, "show_values": True},
}
req = urllib.request.Request(
    "https://127.0.0.1:3141/api/chart",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
resp = urllib.request.urlopen(req, timeout=30, context=ctx)
body = json.loads(resp.read().decode("utf-8"))
print("format:", body.get("format"), "chart_type:", body.get("chart_type"))
svg = body.get("content", "")
print("SVG 长度:", len(svg))
print("=== SVG 头部 300 字符 ===")
print(svg[:300])
print("=== SVG 尾部 300 字符 ===")
print(svg[-300:])
print("=== 可疑元素检查 ===")
for pat in ["<style", "filter", "foreignObject", "<script", "href=", "url(", "clipPath", "<defs", "marker", "<a ", "xlink"]:
    hits = svg.count(pat)
    print(f"  {pat!r}: {hits}")
print("=== 尺寸/宽高属性 ===")
for m in re.findall(r'width="([^"]+)"|height="([^"]+)"|viewBox="([^"]+)"', svg)[:6]:
    print("  ", m)
print("=== 节点数量 ===")
for tag in ["<path", "<circle", "<rect", "<line", "<text", "<g ", "<polygon", "<polyline"]:
    print(f"  {tag}: {svg.count(tag)}")
