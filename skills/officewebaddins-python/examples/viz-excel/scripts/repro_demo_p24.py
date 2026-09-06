# -*- coding: utf-8 -*-
"""精确复现一键演示请求：auto_mpg + density2d 推荐映射，检查响应是否完整可渲染。"""
import json, ssl, urllib.request

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
BASE = "https://127.0.0.1:3141"

def get(u):
    return json.loads(urllib.request.urlopen(u, context=ctx, timeout=20).read().decode())

def post(u, body):
    req = urllib.request.Request(u, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, context=ctx, timeout=60).read().decode())

s = get(BASE + "/api/samples/auto_mpg")
rec = (s.get("recommended") or {}).get("density2d") or {}
print("=== auto_mpg density2d 推荐映射 ===")
print(json.dumps(rec, ensure_ascii=False))

cols = s["columns"]; rows = s["rows"]
# 模拟前端 applyRecommendedMapping + collectConfig
cfg = {"x": 0, "y": 4, "theme": "ggplot2", "bg_style": "white",
       "width": 640, "height": 380, "dpi": 120, "show_values": True}
for k, v in rec.items():
    if k == "agg":
        continue
    if isinstance(v, list) and v:
        cfg[k] = int(v[0])
    elif v is not None:
        cfg[k] = int(v)
print("=== 精确 config ===", cfg)

res = post(BASE + "/api/chart", {"chart_type": "density2d", "data": {"columns": cols, "rows": rows}, "config": cfg})
print("=== 响应字段 ===")
print("keys:", list(res.keys()))
print("format:", res.get("format"))
print("has base64:", bool(res.get("base64")), "| len:", len(res.get("base64") or ""))
print("has png_base64:", bool(res.get("png_base64")), "| len:", len(res.get("png_base64") or ""))
print("has content:", bool(res.get("content")), "| len:", len(res.get("content") or ""))
if res.get("error"):
    print("ERROR:", res.get("error"))
