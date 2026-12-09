#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 examples 案例供给包（bundle）。

用途：仓库为保持轻量，examples/ 下只放 README 占位；完整可运行案例打包为
assets/bundles/<id>.tar.gz 随仓库分发。用户首次加载技能时 sync_upstream.py
--provision 解包补全占位目录，再 --launchers 生成一键脚本，双击即装。

用法：
    python scripts/build_bundles.py                  # 重建全部 bundle 并更新 manifest
    python scripts/build_bundles.py --only <id>      # 只重建指定 id

安全：
    - 绝不打包私钥（*.pem / *.key / *.pfx / *.p12）、证书、node_modules、构建产物
    - 证书由 src/cert_manager.py 的 ensure_certs() 在首次运行时现场生成
    - 打包前打印文件清单与 sha256，写入 manifest.json 的 bundles 段
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import io
import tarfile
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent

# 与 manifest.json bundles.items 对应；target 是解包目标目录（相对技能根）
BUNDLES = [
    {"id": "pi4word", "source": "examples/Pi4Word", "target": "examples/Pi4Word"},
    {"id": "piforexcel", "source": "examples/PiForExcel", "target": "examples/PiForExcel"},
    {"id": "word-markdown-conversion", "source": "examples/Word-Add-in-MarkdownConversion",
     "target": "examples/Word-Add-in-MarkdownConversion"},
    {"id": "hermes-for-excel", "source": "examples/hermes-for-excel", "target": "examples/hermes-for-excel"},
]

# 排除规则（相对路径片段匹配）
EXCLUDE_DIRS = {
    "__pycache__", "node_modules", ".venv", "venv", "dist", "build", ".git",
    "data", ".pytest_cache",
}
EXCLUDE_PATTERNS = [
    "*.pem", "*.key", "*.pfx", "*.p12", "*.crt", "*.cer",   # 证书与私钥，绝不入库
    "*.log", "*.pyc", "*.pyo", "*.db", "*.sesskey",          # 运行时产物
    ".env",                                                   # 真实凭证（.env.example 保留）
    "server.log",
]


def excluded(rel: str) -> bool:
    parts = Path(rel).parts
    if any(p in EXCLUDE_DIRS for p in parts):
        return True
    name = Path(rel).name
    return any(fnmatch.fnmatch(name, pat) for pat in EXCLUDE_PATTERNS)


def build_one(spec: dict) -> dict:
    src = SKILL_DIR / spec["source"]
    if not src.is_dir():
        raise SystemExit(f"[错误] 源目录不存在：{src}")
    files = sorted(
        p for p in src.rglob("*")
        if p.is_file() and not excluded(p.relative_to(src).as_posix())
    )
    if not files:
        raise SystemExit(f"[错误] 无文件可打包：{src}")

    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for p in files:
            rel = p.relative_to(src).as_posix()
            tf.add(p, arcname=rel, recursive=False)
    data = buf.getvalue()
    sha = hashlib.sha256(data).hexdigest()

    bundle_dir = SKILL_DIR / "assets" / "bundles"
    bundle_dir.mkdir(parents=True, exist_ok=True)
    out = bundle_dir / f"{spec['id']}.tar.gz"
    out.write_bytes(data)

    print(f"[OK] {spec['id']:26} files={len(files):4}  size={len(data)/1024:8.1f} KB  sha256={sha[:16]}")
    return {
        "id": spec["id"],
        "target": spec["target"],
        "archive": f"assets/bundles/{spec['id']}.tar.gz",
        "sha256": sha,
        "files": len(files),
        "bytes": len(data),
        "built": date.today().isoformat(),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="构建 examples 案例供给包")
    ap.add_argument("--only", nargs="+", metavar="ID", help="只构建指定 id")
    args = ap.parse_args()
    wanted = set(args.only or [])
    specs = [s for s in BUNDLES if not wanted or s["id"] in wanted]
    unknown = wanted - {s["id"] for s in specs}
    if unknown:
        raise SystemExit(f"[错误] --only 含未知 id：{sorted(unknown)}")

    results = [build_one(s) for s in specs]

    mf_path = SKILL_DIR / "manifest.json"
    cfg = json.loads(mf_path.read_text(encoding="utf-8-sig"))
    bundles = cfg.setdefault("bundles", {
        "_comment": "examples 案例供给包。仓库内 examples/ 仅 README 占位；首次加载技能由 sync_upstream.py --provision 按本表解包补全占位目录，--launchers 生成一键脚本。私钥与证书不入库，首次运行由 cert_manager.ensure_certs() 现场生成。",
        "items": [],
    })
    existing = {it["id"]: it for it in bundles["items"]}
    for r in results:
        existing[r["id"]] = r
    bundles["items"] = sorted(existing.values(), key=lambda x: x["id"])
    mf_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8-sig")
    print(f"[OK] manifest.json bundles 段已更新（{len(bundles['items'])} 项）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
