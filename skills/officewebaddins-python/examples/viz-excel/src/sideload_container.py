# -*- coding: utf-8 -*-
"""sideload xlsx 容器生成器（基于微软官方模板，字节级一致）。

背景：
  WEF\\Developer 注册的 Web Add-in 命令，只有宿主通过 sideload 容器文件启动时
  才会被激活并注册到 Ribbon。本文件用微软官方 office-addin-dev-settings 的
  ExcelWorkbookWithTaskPane.xlsx 模板（已随本项目带在 src/templates/），只替换
  webextension.xml 中的占位 GUID / Version，其余字节原样保留——与 office-addin-debugging
  生成的结果完全一致（官方 sideload.js 正是「读模板 zip → 替换 webextension → 写新 zip」）。

用法（在 add-in 项目根）：
  from sideload_container import create_sideload_container
  create_sideload_container(manifest="manifest.xml", out_dir=Path.home()/"AppData"/"Local"/"OfficeAddin")
  # 然后用容器文件启动宿主：subprocess.Popen([exe, str(container)])

框架无关、宿主无关：只解析 manifest 的 <Id>/<Version>，其余照抄官方模板。
"""
import re
import sys
import zipfile
from pathlib import Path

# 官方模板（来自 office-addin-dev-settings@3.1.2 package/templates/ExcelWorkbookWithTaskPane.xlsx）
_TEMPLATE = Path(__file__).parent / "templates" / "ExcelWorkbookWithTaskPane.xlsx"
# 模板内 webextension.xml 的包内路径（官方 sideload.js 中 getWebExtensionPath 的 Excel 值）
_WEBEXTENSION_PATH = "xl/webextensions/webextension.xml"
# 模板内的占位 GUID（无花括号）与占位版本（官方 sideload.js 的 replace 目标）
_PLACEHOLDER_GUID = "00000000-0000-0000-0000-000000000000"
_PLACEHOLDER_VERSION = "1.0.0.0"


def _read_manifest(manifest: str | Path) -> tuple[str, str]:
    """返回 (guid, version)。解析失败抛 ValueError。"""
    text = Path(manifest).read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    m_id = re.search(r"<Id>\s*([^<]+?)\s*</Id>", text, re.IGNORECASE)
    m_ver = re.search(r"<Version>\s*([^<]+?)\s*</Version>", text, re.IGNORECASE)
    if not m_id:
        raise ValueError(f"manifest.xml 缺少 <Id>（GUID）: {manifest}")
    return m_id.group(1).strip(), (m_ver.group(1).strip() if m_ver else "1.0.0.0")


def create_sideload_container(
    manifest: str | Path,
    out_dir: str | Path,
    filename: str | None = None,
) -> Path:
    """按 manifest 生成 sideload 容器 xlsx 到 out_dir（官方模板方案）。

    返回生成的 .xlsx 路径。filename 缺省为 ``Office add-in <GUID>.xlsx``
    （与 office-addin-debugging 命名一致，便于对照）。
    """
    if not _TEMPLATE.exists():
        raise FileNotFoundError(f"官方 sideload 模板缺失: {_TEMPLATE}")
    guid, version = _read_manifest(manifest)
    if not filename:
        filename = f"Office add-in {guid.upper()}.xlsx"
    out = Path(out_dir) / filename
    out.parent.mkdir(parents=True, exist_ok=True)

    # 官方做法：复制模板 zip，仅替换 webextension.xml 里的占位 GUID/版本
    with zipfile.ZipFile(_TEMPLATE) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for entry in zin.infolist():
            data = zin.read(entry.filename)
            if entry.filename == _WEBEXTENSION_PATH:
                text = data.decode("utf-8-sig")
                text = text.replace(_PLACEHOLDER_GUID, guid).replace(_PLACEHOLDER_VERSION, version)
                # 还原 BOM（官方模板 webextension.xml 带 UTF-8 BOM，保持一致）
                data = b"\xef\xbb\xbf" + text.encode("utf-8")
            zout.writestr(entry, data)

    print(f"[OK] sideload 容器已生成（官方模板）: {out}")
    return out


if __name__ == "__main__":
    # CLI: python sideload_container.py [manifest.xml] [out_dir]
    manifest = sys.argv[1] if len(sys.argv) > 1 else "manifest.xml"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else str(Path.home() / "AppData" / "Local" / "OfficeAddin")
    create_sideload_container(manifest, out_dir)
