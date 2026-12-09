# -*- coding: utf-8 -*-
"""连接本地 Edge CDP (9222)，打开 live 测试页，读取 __LIVE_RESULT / __FE_LOG。"""
import json, time, websocket

PORT = 9222
BROWSER_WS = f"ws://127.0.0.1:{PORT}/devtools/browser/656c2df2-ad4b-4d2d-bc93-9c1b04045aee"
URL = "https://127.0.0.1:3141/_test_p24_insert.html"

class CDP:
    def __init__(self, url):
        self.ws = websocket.create_connection(url, timeout=30)
        self.id = 0
    def send(self, method, params=None):
        self.id += 1
        self.ws.send(json.dumps({"id": self.id, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == self.id:
                return msg.get("result", {}), msg.get("error")
    def close(self):
        try: self.ws.close()
        except: pass

b = CDP(BROWSER_WS)
print("[1] connect browser ws ok")

res, err = b.send("Target.createTarget", {"url": "about:blank"})
target_id = res.get("targetId")
print("[2] createTarget:", target_id, "err:", err)

res, err = b.send("Target.attachToTarget", {"targetId": target_id, "flatten": True})
sess = res.get("sessionId")
print("[3] attach session:", sess, "err:", err)

def sess_send(method, params):
    b.id += 1
    mid = b.id
    b.ws.send(json.dumps({"id": mid, "method": method, "params": params, "sessionId": sess}))
    while True:
        msg = json.loads(b.ws.recv())
        if msg.get("id") == mid:
            return msg.get("result", {}), msg.get("error")

sess_send("Page.enable", {})
sess_send("Runtime.enable", {})
res, err = sess_send("Page.navigate", {"url": URL})
print("[4] navigate err:", err)

result = None
for i in range(60):
    time.sleep(2)
    res, err = sess_send("Runtime.evaluate", {
        "expression": "JSON.stringify(window.__LIVE_RESULT || null)",
        "returnByValue": True,
    })
    try:
        val = res.get("result", {}).get("value")
        if val and val != "null":
            result = json.loads(val)
            break
    except Exception:
        pass
    if i % 5 == 0:
        print(f"  ...wait {i*2}s")

if result:
    print("[RESULT] ok=", result.get("ok"), "err=", result.get("err"))
    print("[STEPS]")
    for s in (result.get("steps") or []):
        print("   ", s)
else:
    print("[RESULT] 未获取到 __LIVE_RESULT")
    res, err = sess_send("Runtime.evaluate", {"expression": "document.body ? document.body.innerText.slice(0,600) : '(no body)'", "returnByValue": True})
    print("[BODY]", (res.get("result", {}) or {}).get("value", "")[:500])

b.close()
