# -*- coding: utf-8 -*-
"""sideload xlsx 容器生成器（Ribbon 命令渲染的关键前置）。

背景（为什么需要它）：
  WEF\\Developer 注册的 Web Add-in 命令，只有在宿主通过 sideload 容器文件启动时
  才会被激活并注册到 Ribbon；普通启动 EXCEL.EXE / WINWORD.EXE 不会加载这些命令
  （任务窗格可加载、命令不渲染）。这是本技能踩过的最大坑之一，详见
  docs/troubleshooting.md 第十一章。

本文件生成该容器（.xlsx 内含 xl/webextensions/webextension.xml），Excel 打开容器
时按 manifest <Id> 从注册表激活加载项（含 Ribbon 命令）。结构照抄 office-addin-debugging
生成的容器，经真机验证等价。

用法（在 add-in 项目根）：
  from sideload_container import create_sideload_container, LAUNCHER_FILENAME
  create_sideload_container(manifest="manifest.xml", out_dir=Path.home()/"AppData"/"Local"/"OfficeAddin")
  # 然后用容器文件启动宿主：subprocess.Popen([exe, str(container)])

框架无关、宿主无关：只解析 manifest 的 <Id>/<Version>，其余照抄固定骨架。
"""
import re
import sys
import zipfile
from pathlib import Path

# 固定骨架（经 office-addin-debugging 真机验证的结构，仅替换占位符）
_WEBEXTENSION_TPL = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<we:webextension xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:we="http://schemas.microsoft.com/office/webextensions/webextension/2010/11" '
    'id="{GUID}">'
    '<we:reference id="{GUID_RAW}" version="{VERSION}" store="developer" storeType="Registry" />'
    '<we:alternateReferences /><we:properties></we:properties><we:bindings />'
    '<we:snapshot xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" />'
    '</we:webextension>'
)

_TASKPANES_TPL = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<wetp:taskpanes xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:wetp="http://schemas.microsoft.com/office/webextensions/taskpanes/2010/11">'
    '<wetp:taskpane dockstate="" visibility="1" width="350" row="1">'
    '<wetp:webextensionref xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'r:id="Rb105cb1fbb9747f6" />'
    '</wetp:taskpane></wetp:taskpanes>'
)

_TASKPANES_RELS = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Type="http://schemas.microsoft.com/office/2011/relationships/webextension" '
    'Target="/xl/webextensions/webextension.xml" Id="Rb105cb1fbb9747f6" />'
    '</Relationships>'
)

_RELS_TPL = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
    'Target="/xl/workbook.xml" Id="R717b618cfe814096" />'
    '<Relationship Type="http://schemas.microsoft.com/office/2011/relationships/webextensiontaskpanes" '
    'Target="/xl/webextensions/taskpanes.xml" Id="R5841e3d9dba14e5e" />'
    '</Relationships>'
)

_CONTENT_TYPES = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml" />'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml" />'
    '<Override PartName="/xl/worksheets/sheet.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml" />'
    '<Override PartName="/xl/webextensions/taskpanes.xml" ContentType="application/vnd.ms-office.webextensiontaskpanes+xml" />'
    '<Override PartName="/xl/webextensions/webextension.xml" ContentType="application/vnd.ms-office.webextension+xml" />'
    '</Types>'
)

_WORKBOOK = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<x:workbook xmlns:x="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    '<x:sheets><x:sheet name="Sheet1" sheetId="1" r:id="Rce87e4c0887747bb" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" />'
    '</x:sheets></x:workbook>'
)

_WORKBOOK_RELS = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
    'Target="/xl/worksheets/sheet.xml" Id="Rce87e4c0887747bb" />'
    '</Relationships>'
)

_SHEET = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<x:worksheet xmlns:x="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    '<x:sheetData /></x:worksheet>'
)

BOM = "\ufeff"  # 原容器各 XML 均带 UTF-8 BOM，照抄保持兼容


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
    """按 manifest 生成 sideload 容器 xlsx 到 out_dir。

    返回生成的 .xlsx 路径。filename 缺省为 ``Office add-in <GUID>.xlsx``
    （与 office-addin-debugging 命名一致，便于对照）。
    """
    guid, version = _read_manifest(manifest)
    guid = guid.upper()
    if not filename:
        filename = f"Office add-in {guid}.xlsx"
    out = Path(out_dir) / filename
    out.parent.mkdir(parents=True, exist_ok=True)

    entries = {
        "[Content_Types].xml": BOM + _CONTENT_TYPES,
        "_rels/.rels": BOM + _RELS_TPL,
        "xl/workbook.xml": BOM + _WORKBOOK,
        "xl/_rels/workbook.xml.rels": BOM + _WORKBOOK_RELS,
        "xl/worksheets/sheet.xml": BOM + _SHEET,
        "xl/webextensions/webextension.xml": BOM + _WEBEXTENSION_TPL.format(GUID=f"{{{guid}}}", GUID_RAW=guid, VERSION=version),
        "xl/webextensions/taskpanes.xml": BOM + _TASKPANES_TPL,
        "xl/webextensions/_rels/taskpanes.xml.rels": BOM + _TASKPANES_RELS,
    }
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in entries.items():
            zf.writestr(name, data.encode("utf-8"))
    print(f"[OK] sideload 容器已生成: {out}")
    return out


if __name__ == "__main__":
    # CLI: python sideload_container.py [manifest.xml] [out_dir]
    manifest = sys.argv[1] if len(sys.argv) > 1 else "manifest.xml"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else str(Path.home() / "AppData" / "Local" / "OfficeAddin")
    create_sideload_container(manifest, out_dir)
