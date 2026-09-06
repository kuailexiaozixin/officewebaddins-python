"""Side-load an Office Web Add-in by writing its manifest path to the WEF\\Developer registry key.

Excel reads HKCU\\Software\\Microsoft\\Office\\16.0\\WEF\\Developer and shows each entry
under "我的加载项" (My Add-ins) as a Developer add-in. This script also copies the
manifest to a user-writable location so the EXE (which may live in a read-only dir)
can still be read by Excel.

Reusable as-is: install_addin(manifest_path) returns True/False.
"""
import re
import subprocess
import sys
import winreg
from pathlib import Path

# 默认回退 GUID：仅当 manifest 未声明 <Id> 时使用。正常应从 manifest 读取唯一 <Id>，
# 避免多个加载项共用同一 GUID 在 WEF\Developer 下互相覆盖（碰撞会导致只显示一个加载项）。
ADDIN_GUID_FALLBACK = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"


def read_guid(manifest: Path) -> str:
    """从 manifest 读取 <Id> 作为本加载项唯一 GUID；缺失则回退常量。"""
    try:
        m = re.search(r"<Id>([^<]+)</Id>", manifest.read_text(encoding="utf-8", errors="ignore"))
        if m:
            return m.group(1).strip()
    except Exception:
        pass
    return ADDIN_GUID_FALLBACK

REG_ROOTS = [
    (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Office\16.0\WEF\Developer"),
    (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Office\15.0\WEF\Developer"),
]


def get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).parent.parent


def install_addin(manifest_path: Path | None = None) -> bool:
    """Register the add-in. manifest_path defaults to <base>/manifest.xml."""
    base = get_base_dir()
    manifest = Path(manifest_path) if manifest_path else base / "manifest.xml"
    if not manifest.exists():
        print(f"[ERROR] manifest.xml 未找到: {manifest}")
        return False

    guid = read_guid(manifest)
    wef_dir = Path.home() / "AppData" / "Local" / "OfficeAddinLocal"
    wef_dir.mkdir(parents=True, exist_ok=True)
    target = wef_dir / "manifest.xml"
    target.write_bytes(manifest.read_bytes())
    print(f"[INFO] manifest 已复制到: {target}")

    installed_any = False
    for root, sub in REG_ROOTS:
        try:
            key = winreg.CreateKey(root, sub)
            winreg.SetValueEx(key, guid, 0, winreg.REG_SZ, str(target))
            winreg.CloseKey(key)
            installed_any = True
            print(f"[OK] 注册表已写入: {root}\\{sub}")
        except OSError as e:
            print(f"[WARN] 注册表写入失败 {root}\\{sub}: {e}")

    if not installed_any:
        for ver in ("16.0", "15.0"):
            alt = Path.home() / "AppData" / "Local" / "Microsoft" / "Office" / ver / "WEF"
            try:
                alt.mkdir(parents=True, exist_ok=True)
                (alt / f"{ADDIN_GUID}.xml").write_bytes(manifest.read_bytes())
                print(f"[OK] 已复制到 WEF 目录: {alt}")
                installed_any = True
            except Exception as ex:
                print(f"[WARN] WEF 目录复制失败: {ex}")
    return installed_any


def uninstall_addin() -> bool:
    """删除本技能注册的加载项（清理注册表与复制的 manifest）。"""
    removed = False
    guid = read_guid(get_base_dir() / "manifest.xml")
    for root, sub in REG_ROOTS:
        try:
            key = winreg.OpenKey(root, sub, 0, winreg.KEY_SET_VALUE)
            winreg.DeleteValue(key, guid)
            winreg.CloseKey(key)
            removed = True
            print(f"[OK] 已删除注册表项: {root}\\{sub}")
        except FileNotFoundError:
            pass
        except OSError as e:
            print(f"[WARN] 删除注册表项失败 {root}\\{sub}: {e}")
    # 也删掉复制到用户目录的 manifest
    target = Path.home() / "AppData" / "Local" / "OfficeAddinLocal" / "manifest.xml"
    try:
        if target.exists():
            target.unlink()
            print(f"[OK] 已删除: {target}")
            removed = True
    except OSError as e:
        print(f"[WARN] 删除 manifest 失败: {e}")
    return removed


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="注册/卸载 Office 加载项")
    ap.add_argument("--uninstall", action="store_true", help="删除已注册的加载项（清理注册表）")
    args = ap.parse_args()

    if args.uninstall:
        sys.exit(0 if uninstall_addin() else 1)

    ok = install_addin()
    print("\n[OK] 加载项已注册。" if ok else "\n[FAIL] 加载项注册失败。")
    sys.exit(0 if ok else 1)
