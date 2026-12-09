#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OfficeWebAddIns-Python 技能上游快照同步器。

用法：
    python scripts/sync_upstream.py --ensure                 # ★统一入口（首次加载/安装后必做）：
                                                            #   git 上游同步 + 占位补全 + 一键脚本生成，幂等
    python scripts/sync_upstream.py --ensure --check         #   只检测上述三项是否就绪，不写盘
    python scripts/sync_upstream.py --check                  # 检测 git 漂移 + managed 完整性 + 脚本新鲜度，不写盘
    python scripts/sync_upstream.py                          # 只同步有更新的 git 源（不含补全/脚本生成）
    python scripts/sync_upstream.py --force <id> [<id> ...]  # 强制重拉指定源
    python scripts/sync_upstream.py --only <id> [<id> ...]   # 只处理指定源
    python scripts/sync_upstream.py --tarball <id>=<path>    # 用本地 tar.gz 代替下载
    python scripts/sync_upstream.py --launchers              # 从模板生成/重建一键启动·卸载脚本
    python scripts/sync_upstream.py --provision              # 仅从供给包补全 examples 占位目录
    python scripts/sync_upstream.py --bootstrap              # [兼容旧名] 补全 + 生成脚本（不联网、不含 git 同步）

「安装后自动同步」说明：
    本技能与 xlwings/fastapi/fasthtml-desktop 同范式——无平台级安装钩子，靠 SKILL.md 正文第 0 节
    把 `--ensure` 列为「首次加载必做」的强制首步；加载技能的 Agent 读到即执行。--ensure 一次完成：
    ① 6 路 git 上游按 HEAD 检测漂移并下载固定 SHA tarball 校验后原子替换（preserve 保留本地运行链）；
    ② 4 个 examples 占位目录从 assets/bundles 解包补全；③ 生成 4 个案例的一键启动/卸载脚本。
    全程幂等：已同步/已完整/脚本已是最新时均跳过。

机制：
  1. 读 manifest.json：sources 为 git 源（repo/ref/subpath/pinned_sha/local_dir，含 preserve 保留本地文件）；
     managed 为本地改造/自研目录（integrity 基线校验，不联网替换）；launchers 为一键脚本生成规格。
  2. git 源：经 GitHub API 查询 ref 的 HEAD commit（失败降级 git ls-remote），与 pinned_sha 比对
  3. 从 codeload 下载固定 SHA 的 tarball（可选镜像兜底），解到临时 stage
  4. 用 git tree API 的 blob SHA 校验文件集与内容（preserve 文件跳过校验并保留），再原子替换 local_dir
  5. 原子更新 manifest.json（保留 BOM）并追加 SYNCLOG.md
  6. 一键脚本：launcher_templates/ 下的 .tpl 用 {{KEY}} 占位渲染，CRLF 写入各案例目录；
     同步替换后可运行 --launchers 重建被覆盖的启动/卸载脚本。

约束：
  - 只写 local_dir、manifest.json、SYNCLOG.md、.sync_upstream/、launchers 声明的脚本路径；绝不触碰
    SKILL.md、assets/、docs/、references/、scripts/（模板本身除外）、examples/ReadMe.md、fasthtml-support/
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


def _long(p: Path) -> Path:
    """Windows 上给绝对路径加 \\\\?\\ 前缀以绕过 MAX_PATH(260) 限制。

    上游快照里有嵌套极深的文件（如 office-add-in-samples 的 skills/resources 路径），
    拼上本技能目录后超过 260 字符；系统 LongPathsEnabled=0 时普通 open 会失败。
    非 Windows 或未加前缀时原样返回。仅用于逐文件 IO，不影响边界判断（仍用普通 resolve 路径）。
    """
    if os.name != "nt":
        return p
    s = str(p)
    if s.startswith("\\\\?\\"):
        return p
    return Path("\\\\?\\" + s)
STATE = SKILL_ROOT / ".sync_upstream"
LOCK = STATE / "lock"
LAUNCHER_TPL = SKILL_ROOT / "scripts" / "launcher_templates"
UA = "officewebaddins-python-sync/1.1"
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
            io_target = _long(target)  # 让超长路径也能 mkdir/open（Windows MAX_PATH）
            if member.isdir():
                io_target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                io_target.parent.mkdir(parents=True, exist_ok=True)
                src = tf.extractfile(member)
                if src is None:
                    raise SyncError(f"无法读取归档成员：{member.name}")
                with src, io_target.open("wb") as fh:
                    shutil.copyfileobj(src, fh)
            elif member.issym():
                io_target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists() or target.is_symlink():
                    target.unlink()
                os.symlink(member.linkname, target)


def apply_keep(stage: Path, local_dir: Path, patterns: list[str]) -> set[str]:
    """把本地文件覆盖进 stage。patterns 可匹配相对路径或文件名。

    返回实际搬运的相对路径集合；这些文件在 verify_stage 中跳过 blob 校验。
    """
    kept: set[str] = set()
    if not patterns or not local_dir.exists():
        return kept
    for path in local_dir.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(local_dir).as_posix()
        if any(fnmatch.fnmatch(rel, p) or fnmatch.fnmatch(path.name, p) for p in patterns):
            dst = _long(stage / rel)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(_long(path), dst)
            kept.add(rel)
    return kept


def blob_sha(content: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest()


def verify_stage(stage: Path, tree: dict[str, tuple[str, str]], kept: set[str]) -> None:
    # 逐条按 tree 期望路径检查存在性：Windows 上 rglob 会漏掉 >260 字符的超长路径，
    # 因此 missing 判定改用 _long + exists/is_file（长路径安全），不依赖 rglob 遍历。
    missing = [rel for rel in tree if not _long(stage / rel).exists()]
    # extra 检测用 rglob 作辅助：kept 是本地保留项（可能 upstream 里没有），不算多余。
    # 注意 rglob 在 Windows 可能漏超长路径，故 extra 仅作提示，不因漏报而误判通过。
    try:
        actual = {p.relative_to(stage).as_posix() for p in stage.rglob("*") if p.is_file() or p.is_symlink()}
        extra = sorted((actual - set(tree)) - kept)
    except OSError:
        extra = []
    if missing or extra:
        raise SyncError(
            f"stage 文件集不符（缺 {len(missing)}，多 {len(extra)}）："
            f"缺 {missing[:5]} / 多 {extra[:5]}"
        )
    for rel, (sha, _mode) in tree.items():
        if rel in kept:
            continue
        path = _long(stage / rel)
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


# ---------------------------------------------------------------------------
# 一键启动 / 卸载脚本生成（launchers）
# ---------------------------------------------------------------------------

def render_template(name: str, params: dict) -> str:
    """用 {{KEY}} 占位渲染 .tpl；未知占位留空，渲染结果统一 CRLF。"""
    tpl_path = LAUNCHER_TPL / name
    if not tpl_path.is_file():
        raise SyncError(f"一键脚本模板缺失：{tpl_path}")
    text = tpl_path.read_text(encoding="utf-8")
    for key, value in params.items():
        text = text.replace("{{" + key + "}}", str(value))
    text = re.sub(r"\{\{[A-Z_]+\}\}", "", text)
    text = text.replace("\r\n", "\n").replace("\n", "\r\n")
    return text


def launcher_targets(item: dict) -> list[tuple[str, str]]:
    """返回 [(模板文件名, 目标脚本名)]。"""
    kind = item.get("kind", "python")
    if kind == "python":
        return [("python-start.bat.tpl", "启动.bat"),
                ("python-uninstall.bat.tpl", "卸载.bat")]
    if kind == "node":
        return [("node-start.bat.tpl", "启动.bat"),
                ("node-uninstall.bat.tpl", "卸载.bat")]
    if kind == "pnpm":
        return [("pnpm-start.bat.tpl", "启动.bat"),
                ("pnpm-uninstall.bat.tpl", "卸载.bat")]
    if kind == "hermes-office":
        return [("hermes-office-start.bat.tpl", "启动.bat"),
                ("hermes-office-uninstall.bat.tpl", "卸载.bat")]
    raise SyncError(f"未知 launcher kind：{kind}（{item.get('id')}）")


def launcher_params(item: dict) -> dict:
    """把 manifest 里的项转成模板参数（含 python 的 kill_stale 注释行）。"""
    params = {
        "APP": item.get("app", "Addin"),
        "ENTRY": item.get("entry", "src/main.py"),
        "CERT_NOTE": item.get("cert_note", ""),
        "ADMIN_NOTE": item.get("admin_note", ""),
        "EXTRA_ENV": item.get("extra_env", ""),
        "KILL_STALE": item.get("kill_stale", ""),
        "PORT": item.get("port", ""),
        # pnpm monorepo 型参数
        "START_SCRIPT": item.get("start_script", "start"),
        "STOP_SCRIPT": item.get("stop_script", "stop"),
        "ROOT_MARKER": item.get("root_marker", "node_modules"),
        # hermes-office 型参数：Caddy 后端 + npm 前端 + 外部 Hermes 网关
        "APP_DIR": item.get("app_dir", "excel"),
        "BACKEND_PORT": item.get("backend_port", 8643),
        "HERMES_PORT": item.get("hermes_port", 8642),
        # 默认 fallback：不开 auto_venv 时用系统 python（保持旧行为）
        "AUTO_VENV": "    set \"PY=python\"\n",
    }
    if item.get("auto_venv") and item.get("kind", "python") == "python":
        params["AUTO_VENV"] = (
            "    echo [INFO] First run: creating venv and installing dependencies ...\n"
            "    python -m venv .venv\n"
            "    if errorlevel 1 (\n"
            "        echo [ERROR] Failed to create venv. Is Python installed? & pause >nul & exit /b 1\n"
            "    )\n"
            "    \".venv\\Scripts\\python.exe\" -m pip install --quiet -r requirements.txt\n"
            "    if errorlevel 1 (\n"
            "        echo [ERROR] Dependency install failed. Check your network. & pause >nul & exit /b 1\n"
            "    )\n"
            "    set \"PY=.venv\\Scripts\\python.exe\"\n"
        )  # auto_venv 开启时不再 fallback 到裸 python
    if item.get("kind", "python") == "python" and item.get("port") and not params["KILL_STALE"]:
        port = item["port"]
        params["KILL_STALE"] = (
            f"REM ---- kill stale backend on port {port} ----\n"
            'for /f "tokens=5" %%p in (\'netstat -ano ^| findstr "LISTENING" ^| findstr ":'
            + str(port) + ' "\') do (\n'
            f"    echo [INFO] Killing stale backend on port {port}: PID %%p\n"
            "    taskkill /PID %%p /F >nul 2>nul\n"
            ")\n"
        )
    return params


def run_launchers(cfg: dict, check_only: bool, ids: set[str] | None = None, strict: bool = True) -> int:
    """生成/校验一键脚本。返回漂移项数。

    strict=True：ids 里有未知 id 时报错（显式 --launcher-only 场景）。
    strict=False：未知 id 静默忽略（从 --only <git源> 传入、该源无 launcher 时）。
    """
    items = cfg.get("launchers", {}).get("items", [])
    if ids:
        items = [i for i in items if i["id"] in ids]
        unknown = ids - {i["id"] for i in items}
        if unknown and strict:
            raise SyncError(f"--launchers 含未知 id：{sorted(unknown)}")
    if not items:
        return 0  # 过滤后无对应 launcher（如 --only 指向纯 git 源），非错误
    drift = 0
    for item in items:
        d = (SKILL_ROOT / item["dir"]).resolve()
        root = SKILL_ROOT.resolve()
        if not str(d).startswith(str(root) + os.sep):
            raise SyncError(f"launcher 目标目录越界：{item['dir']}")
        params = launcher_params(item)
        for tpl_name, target_name in launcher_targets(item):
            rendered = render_template(tpl_name, params)
            target = d / target_name
            current = target.read_bytes() if target.exists() else b""
            current_norm = current.replace(b"\r\n", b"\n")
            want_norm = rendered.encode("utf-8").replace(b"\r\n", b"\n")
            tag = "OK" if current_norm == want_norm else ("MISSING" if not target.exists() else "DRIFT")
            print(f"[LAUNCHER {tag:7}] {item['id']:24} {target_name}")
            if tag != "OK":
                drift += 1
                if not check_only:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(rendered.encode("utf-8"))
                    print(f"  -> 已生成 {item['dir']}/{target_name}")
    return drift


def check_managed(cfg: dict) -> list[str]:
    """校验 managed 目录的 integrity 基线，返回漂移 id 列表。"""
    drift: list[str] = []
    for item in cfg.get("managed", []):
        sid = item["id"]
        d = SKILL_ROOT / item["local_dir"]
        integrity = item.get("integrity", {})
        changed = []
        for rel, want in integrity.items():
            p = d / rel
            if not p.exists():
                changed.append(rel + "(缺失)")
            elif hashlib.sha256(p.read_bytes()).hexdigest() != want:
                changed.append(rel + "(改动)")
        state = "OK" if not changed else "DRIFT"
        print(f"[MANAGED {state:5}] {sid:24} files={len(integrity)} "
              f"changed={len(changed)}")
        if changed:
            drift.append(sid)
            print(f"    改动项：{', '.join(changed[:6])}")
    return drift


def main() -> int:
    parser = argparse.ArgumentParser(description="OfficeWebAddIns-Python 上游快照同步 + 一键脚本生成")
    parser.add_argument("--check", action="store_true", help="只检测漂移，不写盘")
    parser.add_argument("--force", nargs="+", metavar="ID", help="强制重拉指定源")
    parser.add_argument("--only", nargs="+", metavar="ID", help="只处理指定源（git 源）")
    parser.add_argument("--tarball", action="append", default=[], metavar="ID=PATH")
    parser.add_argument("--launchers", action="store_true", help="从模板生成/校验一键启动·卸载脚本")
    parser.add_argument("--launcher-only", nargs="+", metavar="ID", help="只生成/校验指定 launcher")
    parser.add_argument("--provision", action="store_true", help="从供给包补全 examples 占位目录")
    parser.add_argument("--bootstrap", action="store_true", help="[兼容旧名] 补全占位目录 + 生成一键脚本；等同 --ensure 但不含 git 同步")
    parser.add_argument("--ensure", action="store_true", help="统一入口：git 上游同步 + 占位补全 + 一键脚本生成（幂等，首次加载必做）")
    args = parser.parse_args()

    cfg = load_manifest()

    # ---- 统一入口 --ensure：git 上游同步 + 占位补全 + 一键脚本（与 xlwings/fastapi/fasthtml-desktop 同范式）----
    # 一条命令完成『安装后自动同步』的全部动作；幂等，重复执行无副作用。
    # --check 时只检测不写盘（供自动化校验用）。
    if args.ensure:
        if args.force or args.tarball or args.only or args.launcher_only or args.provision or args.launchers:
            raise SyncError("--ensure 是统一入口，不能与 --force / --tarball / --only / --launcher-only / --provision / --launchers 同用")
        # 落到下方统一同步流程：git 源同步 + 占位补全 + 一键脚本生成（末尾按 args.ensure 实际执行）

    # ---- 兼容旧名 --bootstrap：补全占位目录 + 生成一键脚本（不联网、不替换已完整目录）----
    if args.bootstrap:
        if args.force or args.tarball or args.only or args.launchers or args.launcher_only or args.provision:
            raise SyncError("--bootstrap 不能与 --force / --tarball / --only / --launchers / --provision 同用")
        print("=== bootstrap：补全 examples 占位目录 ===")
        n_prov = run_provision(cfg, check_only=args.check)
        print("=== bootstrap：生成一键启动·卸载脚本 ===")
        n_launch = run_launchers(cfg, check_only=args.check)
        if args.check:
            total = n_prov + n_launch
            if total:
                print(f"[结论] 待补全 {n_prov} 个目录、待生成/刷新 {n_launch} 个脚本；运行 `python scripts/sync_upstream.py --bootstrap`。")
                return 1
            print("[结论] 案例已完整、一键脚本为最新，无需 bootstrap。")
        else:
            print(f"[结论] bootstrap 完成：补全 {n_prov} 个目录，处理 {n_launch} 个脚本。")
        return 0

    # ---- 供给包补全模式：与 git 同步互斥的独立动作 ----
    if args.provision:
        if args.force or args.tarball or args.only:
            raise SyncError("--provision 不能与 --force / --tarball / --only 同用")
        touched = run_provision(cfg, check_only=args.check)
        if args.check:
            if touched:
                print(f"[结论] {touched} 个占位目录待补全；运行 `python scripts/sync_upstream.py --provision`。")
                return 1
            print("[结论] 全部案例已完整。")
        else:
            print(f"[结论] provision 完成，补全 {touched} 个目录。")
        return 0

    # ---- 一键脚本模式：与 git 同步互斥的独立动作 ----
    if args.launchers or args.launcher_only:
        if args.force or args.tarball or args.only:
            raise SyncError("一键脚本模式不能与 --force / --tarball / --only 同用（用 --launcher-only 限定）")
        ids = set(args.launcher_only) if args.launcher_only else None
        drift = run_launchers(cfg, check_only=args.check, ids=ids)
        if args.check:
            if drift:
                print(f"[结论] 一键脚本漂移/缺失 {drift} 个；运行 `python scripts/sync_upstream.py --launchers` 重建。")
                return 1
            print("[结论] 一键脚本全部为模板最新产物。")
        else:
            print(f"[结论] 一键脚本处理完成，重建 {drift} 个。")
        return 0

    sources = cfg["sources"]
    if args.only:
        wanted = set(args.only)
        sources = [s for s in sources if s["id"] in wanted]
        # --only 也接受 managed / launcher id（它们不参与 git 同步，只在 --check 里校验）
        known = ({s["id"] for s in sources}
                 | {m["id"] for m in cfg.get("managed", [])}
                 | {i["id"] for i in cfg.get("launchers", {}).get("items", [])})
        unknown = wanted - known
        if unknown:
            raise SyncError(f"--only 含未知 id：{sorted(unknown)}")
    forced = set(args.force or [])
    tarballs = parse_tarball_args(args.tarball)
    if args.check and (forced or tarballs):
        raise SyncError("--check 不能与 --force / --tarball 同用")
    if not sources and not cfg.get("managed"):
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
                # keep：上游有、本地要覆盖；preserve：本地独有运行链，替换时保留
                keep_patterns = (cfg.get("keep", []) + source.get("keep", [])
                                 + source.get("preserve", []))
                kept = apply_keep(stage, local_dir, keep_patterns)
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
                f"（{repo}@{ref}，{len(tree)} 文件，本地 {source['local_dir']}，备份 {backup}"
                + (f"，保留 {len(kept)} 个本地文件" if kept else "") + "）"
            )
            print(f"  -> 已同步 {sid}，备份 {backup}")

        # ---- managed 目录完整性（不联网）----
        if not args.only or managed_selected(cfg, args.only):
            drift.extend(check_managed(cfg))
        # ---- examples 占位目录供给 ----
        # --ensure：实际补全；其它模式：只检测并计入漂移。
        if args.ensure:
            n_prov = run_provision(cfg, check_only=args.check)
            print(f"[ensure] 占位补全 {n_prov} 个目录" + ("（检测）" if args.check else "（已补全）"))
        else:
            prov_drift = run_provision(cfg, check_only=True)
            if prov_drift:
                drift.append(f"供给包({prov_drift})")
        # ---- 一键脚本 ----
        if args.ensure:
            n_launch = run_launchers(cfg, check_only=args.check, ids=set(args.only) if args.only else None, strict=False)
            print(f"[ensure] 一键脚本 {n_launch} 个" + ("（检测）" if args.check else "（已生成）"))
        else:
            laundry_drift = run_launchers(cfg, check_only=True, ids=set(args.only) if args.only else None, strict=False)
            if laundry_drift:
                drift.append(f"一键脚本({laundry_drift})")

    if log_lines:
        append_log(log_lines)
    if args.check:
        if drift:
            hint = "运行 `python scripts/sync_upstream.py --ensure` 完成全部同步。" if args.ensure else "git 源运行 `python scripts/sync_upstream.py`，一键脚本运行 `--launchers`。"
            print(f"[结论] 漂移 {len(drift)} 项：{', '.join(drift)}；{hint}")
            return 1
        print("[结论] 全部已同步，managed、供给包与一键脚本均正常。")
    return 0


def managed_selected(cfg: dict, only: list[str]) -> bool:
    """--only 里是否含 managed id（决定是否跑 integrity 校验）。"""
    wanted = set(only)
    return any(m["id"] in wanted for m in cfg.get("managed", []))


def run_provision(cfg: dict, check_only: bool, ids: set[str] | None = None) -> int:
    """从 assets/bundles 解包补全 examples 占位目录（首次加载技能时调用）。

    判定：target 为 MISSING / PLACEHOLDER 才补全；已 OK 的目录不覆盖（保护用户改动）。
    校验：bundle 的 sha256 与清单文件数；解包到 stage 后再原子替换。
    返回：本次补全（或 check 模式下待补全）的目录数。
    """
    items = cfg.get("bundles", {}).get("items", [])
    if ids is not None:
        items = [it for it in items if it["id"] in ids]
    if not items:
        return 0
    touched = 0
    log_lines: list[str] = []
    for item in items:
        sid = item["id"]
        target = (SKILL_ROOT / item["target"]).resolve()
        root = SKILL_ROOT.resolve()
        if target == root or not str(target).startswith(str(root) + os.sep):
            raise SyncError(f"bundle target 越界：{item['target']}")
        state = local_state(target)
        archive = SKILL_ROOT / item["archive"]
        label = f"{sid:26}"
        if state == "OK":
            print(f"[PROV OK      ] {label} 已完整（{item['target']}），跳过")
            continue
        if not archive.is_file():
            print(f"[PROV NOARCH  ] {label} 缺供给包 {item['archive']}")
            touched += 1
            continue
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        if digest != item["sha256"]:
            print(f"[PROV BADSHA  ] {label} 供给包 sha256 不符，拒绝解包")
            touched += 1
            continue
        if check_only:
            print(f"[PROV PENDING ] {label} state={state}（{item['target']}，待补全）")
            touched += 1
            continue
        stage_root = STATE / "stage"
        stage_root.mkdir(parents=True, exist_ok=True)
        stage = stage_root / f"prov-{sid}-{int(time.time() * 1000)}"
        try:
            with tarfile.open(archive, "r:gz") as tf:
                for member in tf.getmembers():
                    dst = (stage / member.name).resolve()
                    if not str(dst).startswith(str(stage.resolve()) + os.sep):
                        raise SyncError(f"bundle 成员越界：{member.name}")
                try:
                    tf.extractall(stage, filter="data")  # Python 3.12+
                except TypeError:
                    tf.extractall(stage)  # 旧版 Python 无 filter 参数
            extracted = [p for p in stage.rglob("*") if p.is_file()]
            if len(extracted) < item["files"]:
                raise SyncError(f"{sid} 解包文件数不足：{len(extracted)} < {item['files']}")
            backup = replace_dir(stage, target, sid)
            # 一键脚本随包已含；若个别缺失，随后 --launchers 会补齐
            log_lines.append(
                f"- {date.today().isoformat()} `provision:{sid}`: state={state} → 补全 "
                f"{len(extracted)} 文件到 {item['target']}（备份 {backup}）"
            )
            print(f"[PROV DONE    ] {label} 补全 {len(extracted)} 文件，备份 {backup}")
            touched += 1
        finally:
            if stage.exists():
                shutil.rmtree(stage, ignore_errors=True)
    if log_lines:
        append_log(log_lines)
    return touched


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SyncError as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        raise SystemExit(2)
