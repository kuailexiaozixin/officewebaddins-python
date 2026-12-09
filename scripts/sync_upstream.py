#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OfficeWebAddIns-Python 技能上游快照同步器。

用法：
    python scripts/sync_upstream.py --check                  # 只检测漂移，不写盘
    python scripts/sync_upstream.py                          # 同步有更新的上游
    python scripts/sync_upstream.py --force <id> [<id> ...]  # 强制重拉指定源
    python scripts/sync_upstream.py --only <id> [<id> ...]   # 只处理指定源
    python scripts/sync_upstream.py --tarball <id>=<path>    # 用本地 tar.gz 代替下载

机制：
  1. 读 manifest.json 的 sources（repo/ref/subpath/pinned_sha/local_dir）
  2. 经 GitHub API 查询 ref 的 HEAD commit（失败降级 git ls-remote），与 pinned_sha 比对
  3. 从 codeload 下载固定 SHA 的 tarball（可选镜像兜底），解到临时 stage
  4. 用 git tree API 的 blob SHA 校验文件集与内容，再原子替换 local_dir
  5. 原子更新 manifest.json（保留 BOM）并追加 SYNCLOG.md

约束：
  - 只写 local_dir、manifest.json、SYNCLOG.md、.sync_upstream/；绝不触碰
    SKILL.md、assets/、docs/、references/、scripts/、examples/ReadMe.md、fasthtml-support/
  - local_dir 必须是固定目录名，不随上游版本变化；要切换跟踪点只改 ref
  - 上游文件变化后，SKILL.md/examples/ReadMe.md 里引用的路径与数量需人工复核
  - 凭证只从环境变量 GITHUB_TOKEN / GH_TOKEN 读取（可选），不打印、不落盘；
    匿名亦可，但受 GitHub API 限额约束
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.parse
import urllib.request
from contextlib import contextmanager
from datetime import date
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = SKILL_ROOT / "manifest.json"
LOG = SKILL_ROOT / "SYNCLOG.md"
STATE = SKILL_ROOT / ".sync_upstream"
LOCK = STATE / "lock"
UA = "officewebaddins-python-sync/1.0"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


class SyncError(Exception):
    pass


def load_manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8-sig"))


def save_manifest(cfg: dict) -> None:
    payload = json.dumps(cfg, ensure_ascii=False, indent=2) + "\n"
    tmp = MANIFEST.with_name("manifest.json.tmp")
    with tmp.open("w", encoding="utf-8-sig", newline="\n") as fh:
        fh.write(payload)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, MANIFEST)


def _request(url: str, timeout: int):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "application/vnd.github+json",
            "Accept-Encoding": "identity",
        },
    )
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    return urllib.request.urlopen(req, timeout=timeout)


def _with_mirror(url: str) -> list[str]:
    mirror = os.environ.get("OFFICEADDINS_SKILL_MIRROR", "").strip().rstrip("/")
    return [url] + ([mirror + "/" + url] if mirror else [])


def api_get(url: str, retries: int = 3) -> dict:
    last: Exception | None = None
    for attempt in range(retries):
        for candidate in _with_mirror(url):
            try:
                with _request(candidate, timeout=30) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except Exception as exc:  # noqa: BLE001 - 逐通道重试
                last = exc
        time.sleep(1 + attempt)
    raise SyncError(f"GitHub API 请求失败：{url}（{last}）")


def resolve_ref(repo: str, ref: str) -> str:
    if SHA_RE.match(ref):
        return ref
    try:
        data = api_get(
            "https://api.github.com/repos/" + repo + "/commits/" + urllib.parse.quote(ref, safe="")
        )
        return data["sha"]
    except SyncError as api_err:
        try:
            proc = subprocess.run(
                ["git", "ls-remote", f"https://github.com/{repo}.git", ref],
                capture_output=True,
                text=True,
                timeout=25,
            )
            for line in proc.stdout.splitlines():
                sha, name = line.split("\t", 1)
                if name in (f"refs/heads/{ref}", f"refs/tags/{ref}", f"refs/tags/{ref}^{{}}"):
                    return sha.strip()
        except Exception:  # noqa: BLE001
            pass
        raise api_err


def expected_tree(repo: str, sha: str, subpath: str) -> dict[str, tuple[str, str]]:
    data = api_get(f"https://api.github.com/repos/{repo}/git/trees/{sha}?recursive=1")
    if data.get("truncated"):
        raise SyncError(f"{repo}@{sha[:12]} 的 tree 被截断，拒绝半量替换")
    prefix = subpath.strip("/")
    out: dict[str, tuple[str, str]] = {}
    for entry in data.get("tree", []):
        if entry.get("type") != "blob":
            continue
        path = entry["path"]
        if path == ".git" or path.startswith(".git/"):
            continue
        if prefix:
            if not path.startswith(prefix + "/"):
                continue
            path = path[len(prefix) + 1 :]
        if not path:
            continue
        out[path] = (entry["sha"], entry.get("mode", "100644"))
    return out


def download_tarball(repo: str, sha: str, dest: Path) -> None:
    urls = [
        f"https://codeload.github.com/{repo}/tar.gz/{sha}",
        f"https://api.github.com/repos/{repo}/tarball/{sha}",
    ]
    expanded: list[str] = []
    for url in urls:
        expanded.extend(_with_mirror(url))
    last: Exception | None = None
    for url in expanded:
        try:
            with _request(url, timeout=300) as resp, dest.open("wb") as fh:
                shutil.copyfileobj(resp, fh)
            if dest.stat().st_size > 1024:
                return
        except Exception as exc:  # noqa: BLE001
            last = exc
    raise SyncError(f"tarball 下载失败：{repo}@{sha[:12]}（{last}）")


def extract_tarball(tar_path: Path, stage: Path, subpath: str) -> None:
    stage.mkdir(parents=True, exist_ok=True)
    prefix = subpath.strip("/")
    with tarfile.open(tar_path, "r:gz") as tf:
        members = tf.getmembers()
        root = members[0].name.split("/", 1)[0] if members else ""
        for member in members:
            name = member.name
            if "/" not in name:
                continue
            rel = name.split("/", 1)[1]
            if not rel or rel.startswith(".git/") or rel == ".git":
                continue
            if prefix:
                if not rel.startswith(prefix + "/"):
                    continue
                rel = rel[len(prefix) + 1 :]
                if not rel:
                    continue
            if root and rel.startswith(root + "/"):  # 兼容个别打包格式
                rel = rel[len(root) + 1 :]
            target = (stage / rel).resolve()
            if target != stage.resolve() and not str(target).startswith(str(stage.resolve()) + os.sep):
                raise SyncError(f"拒绝越界路径：{rel}")
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                src = tf.extractfile(member)
                if src is None:
                    raise SyncError(f"无法读取归档成员：{member.name}")
                with src, target.open("wb") as fh:
                    shutil.copyfileobj(src, fh)
            elif member.issym():
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists() or target.is_symlink():
                    target.unlink()
                os.symlink(member.linkname, target)


def apply_keep(stage: Path, local_dir: Path, patterns: list[str]) -> set[str]:
    kept: set[str] = set()
    if not patterns or not local_dir.exists():
        return kept
    for path in local_dir.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(local_dir).as_posix()
        if any(fnmatch.fnmatch(rel, p) or fnmatch.fnmatch(path.name, p) for p in patterns):
            dst = stage / rel
            if dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, dst)
                kept.add(rel)
    return kept


def blob_sha(content: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest()


def verify_stage(stage: Path, tree: dict[str, tuple[str, str]], kept: set[str]) -> None:
    actual = {
        p.relative_to(stage).as_posix()
        for p in stage.rglob("*")
        if p.is_file() or p.is_symlink()
    }
    expected = set(tree)
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    if missing or extra:
        raise SyncError(
            f"stage 文件集不符（缺 {len(missing)}，多 {len(extra)}）："
            f"缺 {missing[:5]} / 多 {extra[:5]}"
        )
    for rel, (sha, _mode) in tree.items():
        if rel in kept:
            continue
        path = stage / rel
        content = os.readlink(path).encode("utf-8") if path.is_symlink() else path.read_bytes()
        if blob_sha(content) != sha:
            raise SyncError(f"blob 校验失败：{rel}")


def local_state(local_dir: Path) -> str:
    """区分真实上游快照、仓库里的占位目录与缺失目录。"""
    if not local_dir.exists():
        return "MISSING"
    files = [p for p in local_dir.rglob("*") if p.is_file()]
    readme = local_dir / "README.md"
    if len(files) <= 1 and readme.exists():
        try:
            text = readme.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            text = ""
        if any(word in text for word in ("占位", "placeholder", "不随本仓库分发")):
            return "PLACEHOLDER"
    return "OK"


def resolve_local_dir(raw: str, cfg: dict) -> Path:
    path = (SKILL_ROOT / raw).resolve()
    root = SKILL_ROOT.resolve()
    if path == root or not str(path).startswith(str(root) + os.sep):
        raise SyncError(f"local_dir 越界：{raw}")
    for protected in cfg.get("protected", []):
        guarded = (root / protected).resolve()
        if path == guarded or str(path).startswith(str(guarded) + os.sep):
            raise SyncError(f"local_dir 命中受保护路径：{raw}")
    return path


@contextmanager
def exclusive_lock():
    STATE.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        age = time.time() - LOCK.stat().st_mtime
        if age < 3600:
            raise SyncError("已有同步进程持锁；若确认进程已退出，可删除 .sync_upstream/lock")
        LOCK.unlink(missing_ok=True)
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    try:
        yield
    finally:
        os.close(fd)
        LOCK.unlink(missing_ok=True)


def replace_dir(stage: Path, local_dir: Path, source_id: str) -> str:
    backups = STATE / "backups"
    backups.mkdir(parents=True, exist_ok=True)
    backup = backups / f"{source_id}-{int(time.time())}"
    if local_dir.exists():
        os.replace(local_dir, backup)
    try:
        os.replace(stage, local_dir)
    except Exception:
        if backup.exists():
            os.replace(backup, local_dir)
        raise
    return str(backup.relative_to(SKILL_ROOT))


def append_log(lines: list[str]) -> None:
    existing = LOG.read_text(encoding="utf-8") if LOG.exists() else ""
    prefix = "" if not existing or existing.endswith("\n") else "\n"
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(prefix + "\n".join(lines) + "\n")


def parse_tarball_args(values: list[str]) -> dict[str, Path]:
    out: dict[str, Path] = {}
    for value in values:
        if "=" not in value:
            raise SyncError(f"--tarball 需要 <id>=<path> 形式：{value}")
        sid, raw = value.split("=", 1)
        path = Path(raw).expanduser().resolve()
        if not path.is_file():
            raise SyncError(f"本地 tarball 不存在：{path}")
        out[sid] = path
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="OfficeWebAddIns-Python 上游快照同步")
    parser.add_argument("--check", action="store_true", help="只检测漂移，不写盘")
    parser.add_argument("--force", nargs="+", metavar="ID", help="强制重拉指定源")
    parser.add_argument("--only", nargs="+", metavar="ID", help="只处理指定源")
    parser.add_argument("--tarball", action="append", default=[], metavar="ID=PATH")
    args = parser.parse_args()

    cfg = load_manifest()
    sources = cfg["sources"]
    if args.only:
        wanted = set(args.only)
        sources = [s for s in sources if s["id"] in wanted]
        unknown = wanted - {s["id"] for s in sources}
        if unknown:
            raise SyncError(f"--only 含未知 id：{sorted(unknown)}")
    forced = set(args.force or [])
    tarballs = parse_tarball_args(args.tarball)
    if args.check and (forced or tarballs):
        raise SyncError("--check 不能与 --force / --tarball 同用")
    if not sources:
        raise SyncError("没有可处理的 source")

    drift: list[str] = []
    log_lines: list[str] = []
    with exclusive_lock():
        head_cache: dict[tuple[str, str], str] = {}
        for source in sources:
            sid = source["id"]
            repo = source["repo"]
            ref = source.get("ref", "main")
            pinned = source.get("pinned_sha", "")
            key = (repo, ref)
            if key not in head_cache:
                head_cache[key] = resolve_ref(repo, ref)
            head = head_cache[key]
            local_dir = resolve_local_dir(source["local_dir"], cfg)
            state = local_state(local_dir)
            same = bool(pinned) and head == pinned and state == "OK"
            if state != "OK":
                reason = state
            elif sid in forced:
                reason = "FORCE"
            elif sid in tarballs:
                reason = "LOCAL_TARBALL"
            elif same:
                reason = "SYNCED"
            else:
                reason = "DRIFT"
            print(f"[{reason:13}] {sid:24} pinned={pinned[:12] or '-':12} head={head[:12]} state={state}")
            if args.check:
                if not same:
                    drift.append(sid)
                continue
            if same and sid not in forced and sid not in tarballs:
                continue

            target_sha = pinned if sid in tarballs else head
            subpath = source.get("subpath", "")
            tree = expected_tree(repo, target_sha, subpath)

            stage_root = STATE / "stage"
            stage_root.mkdir(parents=True, exist_ok=True)
            stage = stage_root / f"{sid}-{int(time.time() * 1000)}"
            try:
                if sid in tarballs:
                    tar_path = tarballs[sid]
                else:
                    tar_path = stage_root / f"{sid}-{target_sha[:12]}.tar.gz"
                    if not tar_path.exists():
                        download_tarball(repo, target_sha, tar_path)
                extract_tarball(tar_path, stage, subpath)
                kept = apply_keep(stage, local_dir, cfg.get("keep", []) + source.get("keep", []))
                verify_stage(stage, tree, kept)
                backup = replace_dir(stage, local_dir, sid)
            finally:
                if stage.exists():
                    shutil.rmtree(stage, ignore_errors=True)

            old = pinned
            source["pinned_sha"] = target_sha
            source["last_synced"] = date.today().isoformat()
            save_manifest(cfg)
            log_lines.append(
                f"- {date.today().isoformat()} `{sid}`: {old or '(无基线)'} → {target_sha[:12]} "
                f"（{repo}@{ref}，{len(tree)} 文件，本地 {source['local_dir']}，备份 {backup}）"
            )
            print(f"  -> 已同步 {sid}，备份 {backup}")

    if log_lines:
        append_log(log_lines)
    if args.check:
        if drift:
            print(f"[结论] 漂移 {len(drift)} 路：{', '.join(drift)}；运行 `python scripts/sync_upstream.py` 同步。")
            return 1
        print("[结论] 全部已同步。")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SyncError as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        raise SystemExit(2)
