"""校验 Office 加载项清单 manifest.xml 的良构性（自动化门禁之一）。

检查项：
1. 所有 URL（SourceLocation 等）都以 https:// 开头（Office 强制要求 https）。
2. 所有 resid 引用都能在 <Resources> 里找到对应 Id（图标/控件/资源不悬空）。
3. 所有 SourceLocation 的主机必须是本机回环（127.0.0.1 或 localhost），端口与后端一致。
4. 必须有 <Id>（GUID）与 <Version>。
5. 资源表分区校验（真机坑，P14 回归根因）：Label / Supertip Title 的 resid
   **必须**位于 <bt:ShortStrings>——Office 运行时若在 ShortString 找不到 Label
   会拒绝解析命令集，整个 CustomTab 不渲染（任务窗格正常但 Ribbon 命令全消失）。
   Supertip Description 等长文本放 <bt:LongStrings>。反向检查 LongStrings 中
   不得出现 *_Label 资源。
6. **id 长度校验（真机坑，2026-08-30 实证）**：所有资源 id 与 resid 引用值
   长度必须 ≤32（[MS-OWEMXML] 5.6：ReferenceId = maxLength 32，其子类
   ImageReferenceId / ShortReferenceId / LongReferenceId / URLReferenceId 全部继承）。
   超长时 Excel 拒绝解析命令集，整个 CustomTab 不渲染（任务窗格正常但 Ribbon 命令全消失）。
   ⚠ 注意：本脚本的 resid 引用↔定义匹配只查「悬空」不查「长度」，超长 id 匹配依然
   ——所以**改 manifest 后必须同时跑官方** `office-addin-manifest validate manifest.xml`
   （本地 schema 才会报 ImageReferenceId MaxLength）。

输出 JSON 到 stdout，并以退出码 0/1 表示通过/失败。
用法：
    python scripts/validate_manifest.py --manifest manifest.xml [--expect-port 3141]
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse


def _local(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def _parent_of(root: ET.Element, target: ET.Element) -> ET.Element | None:
    """在 root 树中找 target 的父节点（ElementTree 无 parent 指针，逐个遍历）。"""
    for parent in root.iter():
        for child in parent:
            if child is target:
                return parent
    return None


def _id_length_check(root: ET.Element, errors: list[str], warnings: list[str]) -> None:
    """资源 id / resid 引用长度校验（真机坑 2026-08-30：resid id 超长致命令集不渲染）。

    [MS-OWEMXML] 5.6 权威定义：ReferenceId = minLength 1 / maxLength 32，
    ImageReferenceId / ShortReferenceId / LongReferenceId / URLReferenceId 均继承该约束。
    因此 Resources 内所有 <Image> <String> <Url> 的 id 与所有 resid 引用值必须 ≤32 字符。
    超长时 Excel 拒绝解析命令集，CustomTab 不渲染（任务窗格正常）——
    且本脚本的 resid 匹配（只查悬空不查长度）查不出，必须再跑官方
    `office-addin-manifest validate`（本地 schema 才会报 ImageReferenceId MaxLength）。
    """
    MAX_ID_LEN = 32
    res_ids: list[tuple[str, str]] = []
    resid_vals: list[str] = []
    for el in root.iter():
        tag = _local(el.tag)
        rid = el.get("id") or el.get("Id")
        if rid and tag in ("Image", "String", "Url"):
            res_ids.append((tag, rid))
        rv = el.get("resid")
        if rv:
            resid_vals.append(rv)

    for tag, rid in res_ids:
        if len(rid) > MAX_ID_LEN:
            errors.append(
                f"资源 id 超长（>32，[MS-OWEMXML] ReferenceId maxLength=32）: "
                f"<{tag} id=\"{rid}\"> 长度={len(rid)}。Office 会拒绝解析命令集，"
                f"CustomTab 不渲染（任务窗格正常）。请缩短 id 后，同时跑官方 "
                f"`office-addin-manifest validate` 复验。"
            )
    for rv in resid_vals:
        if len(rv) > MAX_ID_LEN:
            errors.append(
                f"resid 引用超长（>32）: {rv} 长度={len(rv)}。Office 会拒绝解析命令集，"
                f"CustomTab 不渲染。请缩短后同时跑官方 `office-addin-manifest validate` 复验。"
            )


def _resource_section_check(root: ET.Element, errors: list[str], warnings: list[str]) -> None:
    """资源表分区校验（真机验证：Label 误放 LongStrings 会让 Office 拒绝解析命令集）。

    规则（MS-OWEMXML / Office 运行时实证）：
      - <Label resid> / <Supertip><Title resid> 必须在 bt:ShortStrings；
      - Supertip <Description resid> 等长文本应在 bt:LongStrings；
      - 反向：bt:LongStrings 中不应存在 *_Label 资源。
    """
    ns_bt = "http://schemas.microsoft.com/office/officeappbasictypes/1.0"
    short_sec = root.find(f".//{{{ns_bt}}}ShortStrings")
    long_sec = root.find(f".//{{{ns_bt}}}LongStrings")
    if short_sec is None and long_sec is None:
        return  # 无资源表（如极简清单）跳过

    short_ids: set[str] = set()
    long_ids: set[str] = set()
    for el in root.iter():
        tag = _local(el.tag)
        if tag == "String" and el.get("id"):
            anc = _parent_of(root, el)
            in_short = in_long = False
            while anc is not None:
                at = _local(anc.tag)
                if at == "ShortStrings":
                    in_short = True
                    break
                if at == "LongStrings":
                    in_long = True
                    break
                anc = _parent_of(root, anc)
            if in_short:
                short_ids.add(el.get("id"))
            elif in_long:
                long_ids.add(el.get("id"))

    label_refs: list[str] = []
    title_refs: list[str] = []
    desc_refs: list[str] = []
    for el in root.iter():
        tag = _local(el.tag)
        r = el.get("resid")
        if not r:
            continue
        if tag == "Label":
            label_refs.append(r)
        elif tag == "Title":
            title_refs.append(r)
        elif tag == "Description":
            desc_refs.append(r)

    for r in label_refs:
        if r not in short_ids:
            where = "LongStrings" if r in long_ids else "未定义"
            errors.append(
                f"Label resid 不在 ShortStrings（应在 bt:ShortStrings）: {r}（当前在 {where}）"
            )
    for r in title_refs:
        if r not in short_ids:
            where = "LongStrings" if r in long_ids else "未定义"
            errors.append(
                f"Supertip Title resid 不在 ShortStrings（应在 bt:ShortStrings）: {r}（当前在 {where}）"
            )
    for r in desc_refs:
        if r not in long_ids and r in short_ids:
            warnings.append(f"Description resid 在 ShortStrings（建议放 bt:LongStrings）: {r}")

    for i in sorted(long_ids):
        if i.endswith("_Label"):
            errors.append(f"bt:LongStrings 中发现 *_Label 资源（Label 必须在 ShortStrings）: {i}")


def validate(manifest_path: Path, expect_port: str | None) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    tree = ET.parse(manifest_path)
    root = tree.getroot()

    defined_ids: set[str] = set()
    resid_refs: list[str] = []
    has_version = False
    app_id = None
    source_locations: list[str] = []

    for el in root.iter():
        tag = _local(el.tag)
        if tag == "Id" and el.text and re.fullmatch(r"[0-9a-fA-F-]{36}", (el.text or "").strip()):
            if app_id is None:
                app_id = el.text.strip()
        if el.get("Id"):
            defined_ids.add(el.get("Id"))
        if el.get("id"):  # 标准 Office 清单资源用小写 id（<bt:Image id="..."/>）
            defined_ids.add(el.get("id"))
        if el.get("resid") is not None:
            resid_refs.append(el.get("resid"))
        if tag == "Version" and el.text:
            has_version = True
        if tag == "SourceLocation" and el.get("DefaultValue"):
            source_locations.append(el.get("DefaultValue"))

    # 1. https 检查 + 主机回环检查
    for url in source_locations:
        if not url.startswith("https://"):
            errors.append(f"SourceLocation 不是 https:// : {url}")
            continue
        p = urlparse(url)
        host = p.hostname or ""
        if host not in ("127.0.0.1", "localhost"):
            errors.append(f"SourceLocation 主机不是本机回环（应为 127.0.0.1 或 localhost）: {url}")
        if expect_port and p.port and str(p.port) != expect_port:
            warnings.append(f"SourceLocation 端口 {p.port} 与期望 {expect_port} 不一致")

    # 任何属性里的裸 http://（非 https）都报错
    for el in root.iter():
        for k, v in el.attrib.items():
            if isinstance(v, str) and "http://" in v:
                errors.append(f"发现非 https 地址（属性 {k}）: {v}")

    # 2. resid 全匹配
    for r in resid_refs:
        if r not in defined_ids:
            errors.append(f"resid 引用未定义: {r}（请在 <Resources> 里补充对应 Id）")

    # 2b. 资源表分区校验（真机坑：Label 误放 LongStrings 导致命令全不渲染）
    _resource_section_check(root, errors, warnings)

    # 2c. id 长度校验（真机坑：resid id 超长 >32 导致命令集不渲染；官方 schema 才查 MaxLength）
    _id_length_check(root, errors, warnings)

    # 3. 基本元素
    if not app_id:
        warnings.append("未找到 <Id> GUID（建议保留唯一 Id 以区分加载项）")
    if not has_version:
        warnings.append("未找到 <Version>")

    return {
        "manifest": str(manifest_path),
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "source_locations": source_locations,
        "app_id": app_id,
        "resid_refs": resid_refs,
        "defined_ids": sorted(defined_ids),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="校验 manifest.xml")
    ap.add_argument("--manifest", default="manifest.xml")
    ap.add_argument("--expect-port", default=None, help="后端实际端口；不一致仅警告")
    args = ap.parse_args()
    p = Path(args.manifest)
    if not p.exists():
        print(json.dumps({"passed": False, "errors": [f"manifest 不存在: {p}"]},
                         ensure_ascii=False, indent=2))
        sys.exit(1)
    res = validate(p, args.expect_port)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res["passed"] else 1)


if __name__ == "__main__":
    main()
