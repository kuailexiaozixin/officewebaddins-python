"""VizExcel 图表契约回归测试（门禁脚本）。

遍历 src/charting/base.py 注册表中的每一个 chart_type，用最小合法数据 + 字段映射
POST /api/chart，断言：
  1. HTTP 200；
  2. 返回的 format 与注册表 engine 匹配（mpl→svg，echarts→html）；
  3. content 非空（SVG 或 ECharts option JSON）；
  4. /api/chart-types 与 /api/theme 可用，且与注册表一致。

用途：新增/修改图表类型或改引擎后必跑，防「前后端契约漂移」——后端能渲染但前端
下拉不生成、或前端能生成但后端拒绝 chart_type。对应 docs/troubleshooting.md「契约回归」一节。

用法（ASGI 快捷方式，FastHTML/FastAPI）：
    python scripts/chart_smoke.py --port 3188 --out chart-test.json

退出码 0 = 全部图表类型契约通过；否则 1。
"""
import argparse
import importlib
import json
import ssl
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

# 让脚本可直接导入同目录的 cert_manager
sys.path.insert(0, str(Path(__file__).parent))

# 注册表与引擎目录
PROJECT = Path(__file__).parent.parent
SRC_DIR = PROJECT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

# ---------------------------------------------------------------
# 测试数据：最小合法数据集（不依赖标题行的列索引契约）
#   col0 类别   col1 数值A  col2 数值B  col3 数值C  col4 分组  col5 数值D
# ---------------------------------------------------------------
TEST_COLUMNS = ["类别", "数值A", "数值B", "数值C", "分组", "数值D", "日期", "open", "close", "low", "high"]
TEST_ROWS = [
    ["甲", 10, 5, 1, "G1", 100, "2024-01-01", 10, 12, 9, 15],
    ["乙", 20, 8, 2, "G1", 200, "2024-01-02", 11, 13, 10, 16],
    ["丙", 15, 12, 3, "G2", 150, "2024-01-03", 12, 11, 9, 14],
    ["丁", 30, 7, 4, "G2", 300, "2024-01-04", 13, 15, 12, 17],
    ["戊", 25, 10, 5, "G2", 250, "2024-01-05", 14, 13, 11, 16],
]

# 各字段列索引
IDX = {"x": 0, "names": 0, "y": [1], "value": 1, "z": 3, "group": 4,
       "date": 6, "open": 7, "close": 8, "low": 9, "high": 10}

# 需要「至少 2 个数值列」的特殊类型（corr 强制多列，box 用多列展示）
MULTI_Y = {"corr": [1, 2, 3], "corr_signif": [1, 2, 3], "corr_ci": [1, 2, 3], "echarts_corr_stats": [1, 2, 3], "box": [1, 2], "stack_bar": [1, 3], "stack_area": [1, 3], "density": [1, 3], "percent_stack_area": [1, 3], "kpi_cards": [1, 3], "stream": [1, 3], "pca": [1, 2, 3], "kmeans": [1, 2, 3], "dendrogram": [1, 2, 3], "echarts_corr": [1, 2, 3], "elbow": [1, 2, 3], "silhouette": [1, 2, 3], "gmm": [1, 2, 3], "pam": [1, 2, 3], "fcm": [1, 2, 3], "gap_stat": [1, 2, 3], "splom": [1, 2, 3], "pca_biplot": [1, 2, 3], "tsne": [1, 2, 3], "bic_aic": [1, 2, 3], "dbscan": [1, 2, 3], "mean_shift": [1, 2, 3]}

# 不适用 IDX 默认映射的特殊类型（数值 x / 日期 / OHLC）
SPECIAL = {
    "density2d": {"x": 1, "y": 3},          # x 需数值列
    "echarts_candlestick": {"x": 6, "open": 7, "close": 8, "low": 9, "high": 10},
    "echarts_calendar": {"x": 6, "y": 1},   # x 需日期列
    "gantt": {"x": 0, "start": 1, "end": 3},   # 数值甘特
    "bullet": {"x": 0, "value": 1, "target": 3},
    "bcg": {"x": 1, "y": 3, "names": 0, "z": 2},
    "scatter3d": {"x": 1, "y": 3, "z": 2},
    "venn": {"y": [1, 2]},                        # 两个集合列
    "butterfly": {"names": 0, "left": 1, "right": 3},
    "percent_stack": {"y": [1, 3]},
    "echarts_map_bubble": {"names": 0, "lat": 1, "lon": 3, "value": 2},
    "surface": {"x": 1, "y": 3, "z": 2},
    "echarts_map_heat": {"names": 0, "lat": 1, "lon": 3, "value": 2},
    "pyramid": {"names": 0, "left": 1, "right": 2},
    "slope": {"names": 0, "start": 1, "end": 3},
    "themeriver": {"x": 0, "y": 1, "series": 2},
    "pca_biplot": {"y": [1, 2, 3], "names": 0},
    "tsne": {"y": [1, 2, 3], "names": 0},
    "dbscan": {"y": [1, 2, 3], "names": 0},
    "mean_shift": {"y": [1, 2, 3], "names": 0},
    "echarts_truncated": {"x": 0, "y": [1], "breaks": "15|25"},
    "echarts_truncated_barh": {"x": 0, "y": [1], "breaks": "15|25"},
    "echarts_stack_guide": {"x": 0, "y": [1, 2, 3]},
    # P17 新增（对标 EasyShu R 作品集 + R 第三方包应用）
    "parallel_coords": {"y": [1, 2, 3]},
    "dumbbell": {"names": 0, "left": 1, "right": 2},
    "lorenz": {"y": 1},
    "marginal_scatter": {"x": 1, "y": 2},
    "hexbin": {"x": 1, "y": 2},
    "contour_density": {"x": 1, "y": 2},
    "forest_plot": {"names": 0, "y": 1, "value": 2, "err": 3},
    # roc_curve 用 ROC_DATA（第0列=标签，第1列=概率）
    "roc_curve": {"y": 0, "value": 1},
    # Mantel 检验需两组数值列（y 组1 + y2 组2，各 ≥2 列）
    "mantel_test": {"y": [1, 2, 3], "y2": [3, 5]},
}

# P17 roc_curve 需 0/1 真实标签且正负例并存（TEST_ROWS 无现成标签列，单独构造）
ROC_DATA = {
    "columns": ["标签", "概率"],
    "rows": [
        [1, 0.91], [0, 0.23], [1, 0.75], [0, 0.41], [1, 0.62],
        [0, 0.18], [1, 0.88], [0, 0.35], [1, 0.55], [0, 0.12],
    ],
}

# xbar_r_chart 需 ≥4 个子组（TEST_ROWS 仅 2 个子组，单独构造 4 组×3 样本）
XBAR_DATA = {
    "columns": ["类别", "数值A", "数值B", "数值C", "分组"],
    "rows": [
        ["a", 10, 1, 1, "G1"], ["b", 12, 2, 1, "G1"], ["c", 11, 3, 1, "G1"],
        ["d", 20, 4, 1, "G2"], ["e", 22, 5, 1, "G2"], ["f", 21, 6, 1, "G2"],
        ["g", 30, 7, 1, "G3"], ["h", 32, 8, 1, "G3"], ["i", 31, 9, 1, "G3"],
        ["j", 40, 10, 1, "G4"], ["k", 42, 11, 1, "G4"], ["l", 41, 12, 1, "G4"],
    ],
}

# 每类型专属数据覆盖（键=chart_type；未列出的类型用默认 TEST_ROWS）
DATA_OVERRIDES = {
    "roc_curve": ROC_DATA,
    "xbar_r_chart": XBAR_DATA,
}


def build_config(chart_type: str, params: list[str]) -> dict:
    """按注册表 params 生成最小字段映射 config。"""
    cfg: dict = {"title": "契约回归"}
    for p in params:
        if p == "y":
            cfg["y"] = MULTI_Y.get(chart_type, IDX["y"])
        elif p in IDX:
            cfg[p] = IDX[p]
    if chart_type in SPECIAL:
        cfg.update(SPECIAL[chart_type])
    return cfg


def make_opener(host: str) -> urllib.request.OpenerDirector:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx))


def http_json(opener, url: str, method: str = "GET", body: dict | None = None,
              timeout: int = 30) -> tuple[int, object]:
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


def wait_url(opener, url: str, timeout: int = 30) -> bool:
    for _ in range(timeout):
        try:
            opener.open(url, timeout=1)
            return True
        except Exception:
            time.sleep(1)
    return False


def main() -> None:
    ap = argparse.ArgumentParser(description="VizExcel 图表契约回归测试")
    ap.add_argument("--app-module", default="app", help="导出 ASGI app 的模块名")
    ap.add_argument("--port", default="3188", help="测试端口（避免与正式 3141 冲突）")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--out", default="chart-test.json", help="报告输出路径")
    args = ap.parse_args()

    report: dict = {"automated": {}, "per_type": {}}
    problems: list[str] = []

    # 1. 启动后端（ASGI 快捷方式）
    try:
        import uvicorn
        from cert_manager import ensure_certs
        key, cert = ensure_certs()
        mod = importlib.import_module(args.app_module)
        app = getattr(mod, "app", None)
        if app is None:
            raise RuntimeError(f"模块 {args.app_module} 未导出 app")
        config = uvicorn.Config(
            app, host=args.host, port=int(args.port),
            ssl_keyfile=str(key), ssl_certfile=str(cert), log_level="warning",
        )
        server = uvicorn.Server(config)
        threading.Thread(target=server.run, daemon=True).start()

        def _stop(self):
            server.should_exit = True
        stopper = type("Stopper", (), {"stop": _stop})()
    except Exception as e:
        print(json.dumps({"passed": False, "error": f"无法启动后端: {e}"},
                         ensure_ascii=False, indent=2))
        sys.exit(1)

    base = f"https://{args.host}:{args.port}"
    opener = make_opener(args.host)

    try:
        # 2. 基础探针
        report["automated"]["health_200"] = wait_url(opener, f"{base}/api/health")
        if not report["automated"]["health_200"]:
            problems.append("/api/health 未返回 200")

        # 3. 注册表契约：/api/chart-types 与本地 CHART_TYPES 一致
        st, types = http_json(opener, f"{base}/api/chart-types")
        report["automated"]["chart_types_200"] = st == 200
        if st != 200:
            problems.append(f"/api/chart-types 未返回 200（{st}）")
        from charting.base import CHART_TYPES
        local_keys = sorted(CHART_TYPES.keys())
        remote_keys = sorted(t["type"] for t in types) if isinstance(types, list) else []
        report["automated"]["registry_consistent"] = local_keys == remote_keys
        if local_keys != remote_keys:
            problems.append("注册表与 /api/chart-types 不一致")

        # 4. 主题契约
        st2, themes = http_json(opener, f"{base}/api/theme")
        report["automated"]["theme_200"] = st2 == 200 and isinstance(themes, list) and len(themes) > 0
        if not report["automated"]["theme_200"]:
            problems.append("/api/theme 未返回 200 或主题列表为空")

        # 5. 批量契约回归：遍历每个 chart_type 渲染
        fail_count = 0
        for ct_key in local_keys:
            meta = CHART_TYPES[ct_key]
            cfg = build_config(ct_key, meta["params"])
            data = DATA_OVERRIDES.get(ct_key) or {"columns": TEST_COLUMNS, "rows": TEST_ROWS}
            payload = {
                "chart_type": ct_key,
                "data": data,
                "config": cfg,
            }
            status, resp = http_json(opener, f"{base}/api/chart", method="POST", body=payload)
            expected_format = "svg" if meta["engine"] == "mpl" else "html"
            ok = bool(
                status == 200
                and isinstance(resp, dict)
                and resp.get("format") == expected_format
                and resp.get("content")
            )
            per = {
                "engine": meta["engine"], "cat": meta["cat"], "name": meta["name"],
                "status": status, "expected_format": expected_format,
                "got_format": resp.get("format") if isinstance(resp, dict) else None,
                "passed": ok,
            }
            if not ok:
                per["error"] = resp.get("error") if isinstance(resp, dict) else str(resp)
                fail_count += 1
            report["per_type"][ct_key] = per

        report["automated"]["chart_rendered"] = {
            "total": len(local_keys), "passed": len(local_keys) - fail_count, "failed": fail_count,
        }
        if fail_count:
            problems.append(f"{fail_count}/{len(local_keys)} 个图表类型契约失败")
    finally:
        stopper.stop()

    report["passed"] = len(problems) == 0
    report["problems"] = problems
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
