"""统一卸载：清理本程序安装到系统的所有痕迹。

与安装（assets/installer.py、assets/main.py）严格对称——安装写了什么，这里反向清什么。
默认只清理「程序自己写入系统」的部分（注册表、复制的 manifest、系统信任库证书）。
用户数据（data/ 里的配置）和程序目录默认保留，需显式加参数才处理，避免误删。

安全设计：
  --what-if      只报告将清理的项，不实际删除（先确认）
  --deep         同时移除 WebView 环回豁免（系统级，影响所有 WebView 应用）
  --purge-data   同时删除用户数据 data/
  --remove-program 同时把程序目录移入回收站
证书清理需管理员权限；没有管理员时证书可能删不掉，会给出提示。

注意（冻结 EXE 路径解析）：
  打包为 PyInstaller onefile 后，manifest.xml 被打进 _MEIPASS 根目录，证书由
  cert_manager 写到 EXE 同级 certs/。故读 manifest 必须优先取 _MEIPASS、读证书
  必须取 EXE 同级 certs/——与 installer/cert_manager 的写入位置严格对称，否则
  冻结 EXE 下读不到 manifest → guid 为空 → 注册表值删不掉、加载项残留。
"""
import argparse
import os
import re
import subprocess
import sys
import winreg
from pathlib import Path

import shutil

try:
    from cryptography.hazmat.primitives import hashes
    from cryptography import x509

    _HAS_CRYPTO = True
except Exception:
    _HAS_CRYPTO = False

REG_ROOTS = [
    (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Office\16.0\WEF\Developer"),
    (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Office\15.0\WEF\Developer"),
]
LOOPBACK_SID = 'microsoft.win32webviewhost_cw5n1h2txyewy'
DRY = False


def log(msg):
    print(msg)


def get_base_dir() -> Path:
    """程序基目录：开发=项目根；冻结=EXE 所在目录（dist/）。用于数据/程序目录类操作。"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).parent.parent


def is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def _manifest_path() -> Path:
    """manifest.xml 实际位置（与 installer._read_manifest 对称）。

    开发模式：项目根 manifest.xml。
    冻结模式：manifest 经 build_exe 的 ``--add-data manifest.xml;.`` 打进 _MEIPASS 根目录，
    故优先取 _MEIPASS；并回退 EXE 同级目录（允许手工把 manifest 放 dist/ 旁）。
    """
    cands: list[Path] = []
    if is_frozen():
        meipass = Path(getattr(sys, "_MEIPASS", "."))
        cands.append(meipass / "manifest.xml")
    cands.append(get_base_dir() / "manifest.xml")
    cands.append(Path(__file__).parent.parent / "manifest.xml")  # 开发回退
    for c in cands:
        if c.exists():
            return c
    return (Path(getattr(sys, "_MEIPASS", ".")) if is_frozen() else get_base_dir()) / "manifest.xml"


def _cert_candidates() -> list[Path]:
    """证书实际写入位置（与 cert_manager.get_cert_dir 对称）。

    冻结模式 cert_manager 写到 EXE 同级 certs/；开发模式写到项目根 certs/。
    """
    if is_frozen():
        base = Path(sys.executable).parent
        return [base / "certs" / "cert.pem"]
    return [Path(__file__).parent.parent / "certs" / "cert.pem"]


def _read_manifest() -> tuple[str, str]:
    manifest = _manifest_path()
    if not manifest.exists():
        return ("", "OfficeAddin")
    text = manifest.read_text(encoding="utf-8")
    m_id = re.search(r"<Id>\s*([^<]+?)\s*</Id>", text, re.IGNORECASE)
    m_name = re.search(r"<DisplayName\s+[^>]*DefaultValue=\"([^\"]+)\"", text, re.IGNORECASE)
    return (m_id.group(1).strip() if m_id else "", m_name.group(1).strip() if m_name else "OfficeAddin")


def remove_registry(guid: str):
    for root, sub in REG_ROOTS:
        target = f"HKCU\\{sub}  (值名 {guid})"
        if DRY:
            log(f"[WHAT-IF] 将删除注册表项: {target}")
            continue
        try:
            key = winreg.OpenKey(root, sub, 0, winreg.KEY_SET_VALUE)
            winreg.DeleteValue(key, guid)
            winreg.CloseKey(key)
            log(f"[OK] 注册表已删除: {target}")
        except FileNotFoundError:
            pass
        except OSError as e:
            log(f"[WARN] 注册表删除失败 {target}: {e}")


def remove_wef_manifest():
    """删除正式部署写入本机 Wef 目录的 VizExcel.xml（只删自己的，绝不碰其他加载项）。

    正式部署（configure_trusted_catalog）把 manifest 复制为
    %LOCALAPPDATA% 下的 Microsoft/Office/16.0/Wef/VizExcel.xml，与用户其他加载项
    （如 excel-agent.xml）平级。卸载时只删除本加载项文件，其他文件与
    TrustedCatalogs 注册表条目一律不碰。
    """
    wef = Path.home() / "AppData" / "Local" / "Microsoft" / "Office" / "16.0" / "Wef" / "VizExcel.xml"
    if not wef.exists():
        return
    if DRY:
        log(f"[WHAT-IF] 将删除本机 Wef 目录里的本加载项 manifest: {wef}")
        return
    try:
        wef.unlink()
        log(f"[OK] 已删除本机 Wef 目录里的本加载项 manifest: {wef}")
    except OSError as e:
        log(f"[WARN] 删除失败 {wef}: {e}")


def remove_copied_manifest(name: str):
    wef_dir = Path.home() / "AppData" / "Local" / name.replace(" ", "")
    manifest = wef_dir / "manifest.xml"
    if manifest.exists():
        if DRY:
            log(f"[WHAT-IF] 将删除: {manifest}")
        else:
            try:
                manifest.unlink()
                log(f"[OK] 已删除: {manifest}")
            except OSError as e:
                log(f"[WARN] 删除失败 {manifest}: {e}")
    if wef_dir.exists() and not DRY:
        try:
            if not any(wef_dir.iterdir()):
                wef_dir.rmdir()
                log(f"[OK] 已删除空目录: {wef_dir}")
        except OSError:
            pass


def _cert_thumbprint_from_file() -> str | None:
    if not _HAS_CRYPTO:
        return None
    for cert_path in _cert_candidates():
        if not cert_path.exists():
            continue
        try:
            return x509.load_pem_x509_certificate(cert_path.read_bytes()).fingerprint(hashes.SHA1()).hex()
        except Exception:
            pass
    return None


def _run_certutil(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="gbk", errors="ignore")


def remove_cert_from_trust_store():
    thumb = _cert_thumbprint_from_file()
    if thumb:
        if DRY:
            log(f"[WHAT-IF] 将按指纹从 ROOT 信任库删除证书: {thumb}")
            return
        r = _run_certutil(["certutil", "-delstore", "-f", "ROOT", thumb])
        if r.returncode == 0:
            log(f"[OK] 已从信任库删除证书 (thumbprint={thumb})")
            return
        log("[WARN] 按指纹删除证书失败，尝试按主题查找。")
    if DRY:
        log("[WHAT-IF] 将按主题在 ROOT 信任库查找并删除本程序证书")
        return
    try:
        out = _run_certutil(["certutil", "-store", "-silent", "ROOT"])
        if not out.stdout:
            log("[INFO] 未读取到 ROOT 信任库内容（可能无管理员权限）。")
            return
        for b in out.stdout.split("================"):
            if "localhost" in b and ("OfficeAddin" in b or "Local" in b):
                for line in b.splitlines():
                    if "Cert Hash" in line:
                        h = line.split(":", 1)[-1].strip().replace(" ", "")
                        if h:
                            rr = _run_certutil(["certutil", "-delstore", "-f", "ROOT", h])
                            if rr.returncode == 0:
                                log(f"[OK] 已按主题删除证书 (thumbprint={h})")
                            return
        log("[INFO] 未在 ROOT 信任库找到本程序证书（可能从未以管理员运行，或已删除）。")
    except Exception as e:
        log(f"[WARN] 查找/删除证书失败: {e}")


def remove_loopback_exemption():
    if DRY:
        log(f"[WHAT-IF] 将移除 WebView 环回豁免 (SID={LOOPBACK_SID})")
        return
    try:
        subprocess.run(["CheckNetIsolation.exe", "LoopbackExempt", "-d", f'-n="{LOOPBACK_SID}"'],
                       capture_output=True, text=True)
        log(f"[OK] 已移除 WebView 环回豁免 (SID={LOOPBACK_SID})")
    except Exception as e:
        log(f"[WARN] 移除环回豁免失败: {e}")


def send_to_recycle_bin(path: Path):
    ps = ('Add-Type -AssemblyName Microsoft.VisualBasic; '
          '[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile('
          f'"{path}", "OnlyErrorDialogs", "SendToRecycleBin")')
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)


def main():
    global DRY
    ap = argparse.ArgumentParser(description="卸载 Office Web Add-in（清理侧载注册与系统痕迹）")
    ap.add_argument("--what-if", action="store_true", help="只报告将清理的项，不实际删除")
    ap.add_argument("--deep", action="store_true", help="同时移除 WebView 环回豁免（系统级）")
    ap.add_argument("--purge-data", action="store_true", help="同时删除用户数据 data/")
    ap.add_argument("--remove-program", action="store_true", help="同时把程序目录移入回收站")
    args = ap.parse_args()
    DRY = args.what_if

    guid, name = _read_manifest()
    if DRY:
        log("[WHAT-IF] 演练模式：仅列出将要清理的项，不实际执行任何删除。\n")

    if guid:
        remove_registry(guid)
    remove_copied_manifest(name)
    remove_wef_manifest()
    remove_cert_from_trust_store()

    if args.deep:
        remove_loopback_exemption()
    else:
        log("[跳过] WebView 环回豁免未移除（如需移除请加 --deep；该项是系统级，影响所有 WebView 应用）。")

    if args.purge_data:
        data_dir = get_base_dir() / "data"
        if data_dir.exists():
            if DRY:
                log(f"[WHAT-IF] 将删除用户数据: {data_dir}")
            else:
                shutil.rmtree(data_dir, ignore_errors=True)
                log(f"[OK] 已删除用户数据: {data_dir}")
    else:
        log("[跳过] 用户数据 data/ 保留（如需删除请加 --purge-data）。")

    if args.remove_program:
        prog = get_base_dir()
        if DRY:
            log(f"[WHAT-IF] 将把程序目录移入回收站: {prog}")
        else:
            send_to_recycle_bin(prog)
            log(f"[OK] 已将程序目录移入回收站: {prog}")
    else:
        log("[跳过] 程序目录保留（如需删除请加 --remove-program）。")

    log("\n[完成] 卸载清理结束。")


if __name__ == "__main__":
    main()
