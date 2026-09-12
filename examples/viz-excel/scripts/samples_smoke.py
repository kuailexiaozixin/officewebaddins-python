# -*- coding: utf-8 -*-
"""P20 s1 门禁：用内置权威示例数据对全部 111 图表类型做真实渲染回归。

流程：
  1. 读取 data/samples/samples_meta.json（每图表类型 → 推荐表 + 字段列索引映射）；
  2. 加载对应示例表 CSV 为 {columns, rows}；
  3. 按映射构建 config，POST /api/chart；
  4. 断言 HTTP 200 + format 与引擎匹配（mpl→svg / echarts→html）+ content 非空；
  5. 汇总通过/失败，输出 samples-test.json。

用法：
    python scripts/samples_smoke.py --port 3189 --out samples-test.json
"""
import argparse
import csv
import importlib
import json
import os
import ssl
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
PROJECT = Path(__file__).parent.parent
if str(PROJECT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT / "src"))

SAMPLES_DIR = PROJECT / "data" / "samples"
META_FILE = SAMPLES_DIR / "samples_meta.json"


def load_csv(path):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if not rows:
        return [], []
    return rows[0], rows[1:]


def make_opener(host):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx))


def http_json(opener, url, method="GET", body=None, timeout=30):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    try:
        with opener.open(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8"))
        except Exception:
            return e.code, {"error": str(e)}
    except Exception as e:
        return -1, {"error": str(e)}


def wait_url(opener, url, timeout=30):
    import time
    for _ in range(timeout):
        try:
            opener.open(url, timeout=1)
            return True
        except Exception:
            time.sleep(1)
    return False


def main():
    ap = argparse.ArgumentParser(description="VizExcel 示例数据全量渲染回归")
    ap.add_argument("--app-module", default="app")
    ap.add_argument("--port", default="3189")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--out", default="samples-test.json")
    args = ap.parse_args()

    meta = json.loads(META_FILE.read_text(encoding="utf-8"))
    tables_meta = meta["tables"]
    charts = meta["charts"]
    report = {"total": 0, "passed": 0, "failed": 0, "per_type": {}, "problems": []}

    try:
        import uvicorn
        from cert_manager import ensure_certs
        key, cert = ensure_certs()
        mod = importlib.import_module(args.app_module)
        app = getattr(mod, "app", None)
        config = uvicorn.Config(app, host=args.host, port=int(args.port),
                                ssl_keyfile=str(key), ssl_certfile=str(cert),
                                log_level="warning")
        server = uvicorn.Server(config)
        threading.Thread(target=server.run, daemon=True).start()

        def _stop(_s):
            server.should_exit = True
        stopper = type("Stopper", (), {"stop": _stop})()
    except Exception as e:
        print(json.dumps({"passed": False, "error": f"无法启动后端: {e}"},
                         ensure_ascii=False, indent=2))
        sys.exit(1)

    base = f"https://{args.host}:{args.port}"
    opener = make_opener(args.host)

    from charting.base import CHART_TYPES

    try:
        if not wait_url(opener, f"{base}/api/health"):
            report["problems"].append("/api/health 未返回")
        fail_count = 0
        for ct_key in sorted(charts.keys()):
            rec = charts[ct_key]
            tbl = rec["table"]
            headers, rows = load_csv(SAMPLES_DIR / meta["sources"][tbl]["file"])
            if not headers:
                report["per_type"][ct_key] = {"table": tbl, "passed": False,
                                              "error": "CSV 为空"}
                fail_count += 1
                continue
            cfg = dict(rec.get("params", {}))
            cfg["title"] = f"示例·{tbl}"
            cfg["theme"] = "default"
            cfg["width"] = 600
            cfg["height"] = 380
            cfg["dpi"] = 120
            if ct_key == "echarts_map":
                cfg["map"] = "china"
            if ct_key == "echarts_map_heat":
                cfg["algorithm"] = "idw"
            payload = {"chart_type": ct_key,
                       "data": {"columns": headers, "rows": rows},
                       "config": cfg}
            status, resp = http_json(opener, f"{base}/api/chart", method="POST",
                                     body=payload)
            engine = CHART_TYPES[ct_key]["engine"]
            expected = "svg" if engine == "mpl" else "html"
            ok = bool(status == 200 and isinstance(resp, dict)
                      and resp.get("format") == expected and resp.get("content"))
            if not ok:
                err = resp.get("error") if isinstance(resp, dict) else str(resp)
                report["per_type"][ct_key] = {"table": tbl, "status": status,
                                              "passed": False, "error": err}
                report["problems"].append(f"{ct_key}({tbl}): {err}")
                fail_count += 1
            else:
                report["per_type"][ct_key] = {"table": tbl, "status": 200,
                                              "passed": True}
        report["total"] = len(charts)
        report["passed"] = len(charts) - fail_count
        report["failed"] = fail_count
    finally:
        stopper.stop()

    report["passed_all"] = report["failed"] == 0
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2),
                              encoding="utf-8")
    print(json.dumps({"total": report["total"], "passed": report["passed"],
                      "failed": report["failed"], "problems": report["problems"]},
                     ensure_ascii=False, indent=2))
    sys.exit(0 if report["failed"] == 0 else 1)


if __name__ == "__main__":
    main()
