"""Office 加载项一键安装：注册 manifest 到宿主并启动宿主程序。

这是「单一工作流」的安装链组件之一，被 ``src/main.py`` 调用。
无论用哪个后端框架、面向哪个宿主，安装逻辑都完全相同——因此本文件是
技能统一架构的一部分，不随框架变化。

机制（与微软官方「旁加载」一致）：
  https://learn.microsoft.com/office/dev/add-ins/testing/test-debug-office-add-ins
  1. 写注册表 HKCU\\Software\\Microsoft\\Office\\<ver>\\WEF\\Developer\\{GUID}
     = 复制到用户可写位置的 manifest 路径；
  2. Excel/Word/PPT… 启动时读 WEF\\Developer，在「我的加载项 → 开发者加载项」
     列出本加载项；
  3. 复制 manifest 到 %LOCALAPPDATA%\\<AddinName>\\manifest.xml（EXE 在只读目录时
     也能被宿主读到）。

GUID / DisplayName / 宿主 全部从项目根 ``manifest.xml`` 解析，本文件不硬编码任何
加载项专属值，因此框架无关、宿主无关。
"""
import os
import re
import subprocess
import sys
import winreg
from pathlib import Path


# 宿主 Name（manifest <Host Name="..."/>）→ 可执行文件名
HOST_EXE = {
    "Workbook": "EXCEL.EXE",
    "Document": "WINWORD.EXE",
    "Presentation": "POWERPNT.EXE",
    "Notebook": "ONENOTE.EXE",
    "Diagram": "VISIO.EXE",
    "Mailbox": "OUTLOOK.EXE",
}

REG_ROOTS = [
    (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Office\16.0\WEF\Developer"),
    (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Office\15.0\WEF\Developer"),
]


def get_base_dir() -> Path:
    """开发模式返回项目根；冻结 EXE 返回 _MEIPASS（PyInstaller 解包目录）。"""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).parent.parent


def _read_manifest() -> tuple[str, str, str]:
    """返回 (guid, display_name, host_name)。解析失败抛 ValueError。"""
    manifest = get_base_dir() / "manifest.xml"
    if not manifest.exists():
        raise FileNotFoundError(f"manifest.xml 未找到: {manifest}")
    text = manifest.read_text(encoding="utf-8")
    # 去除 XML 注释：避免注释里的示例（如 `换宿主只改 <Host Name="..."/>`）被下方
    # 正则误匹配，导致宿主名解析成 "..." 而回退到默认 EXCEL.EXE（Word/PPT 会启动错程序）。
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    m_id = re.search(r"<Id>\s*([^<]+?)\s*</Id>", text, re.IGNORECASE)
    m_name = re.search(r"<DisplayName\s+[^>]*DefaultValue=\"([^\"]+)\"", text, re.IGNORECASE)
    m_host = re.search(r"<Host\s+Name=\"([^\"]+)\"", text, re.IGNORECASE)
    if not m_id:
        raise ValueError("manifest.xml 缺少 <Id>（GUID）")
    return (
        m_id.group(1).strip(),
        m_name.group(1).strip() if m_name else "OfficeAddin",
        m_host.group(1).strip() if m_host else "Workbook",
    )


def install_addin() -> bool:
    guid, display_name, host_name = _read_manifest()
    base = get_base_dir()
    manifest = base / "manifest.xml"

    # 复制到用户可写位置（避免 EXE 在只读目录时宿主读不到）
    wef_dir = Path.home() / "AppData" / "Local" / display_name.replace(" ", "")
    wef_dir.mkdir(parents=True, exist_ok=True)
    target_manifest = wef_dir / "manifest.xml"
    target_manifest.write_bytes(manifest.read_bytes())
    print(f"[INFO] manifest 已复制到: {target_manifest}")

    installed_any = False
    for root, sub in REG_ROOTS:
        try:
            key = winreg.CreateKey(root, sub)
            winreg.SetValueEx(key, guid, 0, winreg.REG_SZ, str(target_manifest))
            winreg.CloseKey(key)
            installed_any = True
            print(f"[OK] 注册表已写入: {root}\\{sub} (值名 {guid})")
        except OSError as e:
            print(f"[WARN] 注册表写入失败 {root}\\{sub}: {e}")

    if not installed_any:
        for ver in ("16.0", "15.0"):
            alt = Path.home() / "AppData" / "Local" / "Microsoft" / "Office" / ver / "WEF"
            try:
                alt.mkdir(parents=True, exist_ok=True)
                (alt / f"{guid}.xml").write_bytes(manifest.read_bytes())
                print(f"[OK] 已复制到 WEF 目录: {alt}")
                installed_any = True
            except Exception as ex:
                print(f"[WARN] WEF 目录复制失败: {ex}")

    return installed_any


def launch_host() -> bool:
    """按 manifest 的 <Host> 启动对应 Office 程序，优先用 sideload 容器（Ribbon 命令才能渲染）。

    关键：WEF\\Developer 注册的 Web Add-in 命令，只有宿主通过 sideload 容器文件打开时
    才会激活注册；普通启动 EXCEL.EXE 等只加载任务窗格、不渲染 Ribbon 命令
    （真机对照验证，详见 docs/troubleshooting.md 第十一章）。因此这里先
    用 sideload_container.py 生成容器，再把容器文件作为启动参数传给宿主。
    """
    _, display_name, host_name = _read_manifest()
    exe = HOST_EXE.get(host_name, "EXCEL.EXE")
    pf = os.environ.get("PROGRAMFILES", r"C:\Program Files")
    pf86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
    candidates = [
        Path(pf) / "Microsoft Office" / "root" / "Office16" / exe,
        Path(pf) / "Microsoft Office" / "Office16" / exe,
        Path(pf86) / "Microsoft Office" / "Office16" / exe,
    ]
    # 1) 生成 sideload 容器（失败则回退普通启动，命令可能不渲染）
    container = None
    try:
        from sideload_container import create_sideload_container
        container = create_sideload_container(
            get_base_dir() / "manifest.xml",
            Path.home() / "AppData" / "Local" / display_name.replace(" ", ""),
        )
    except Exception as e:
        print(f"[WARN] sideload 容器生成失败，将普通启动（Ribbon 命令可能不渲染）: {e}")
    # 2) 启动宿主，容器文件作为参数（打开容器 → 按 manifest Id 激活加载项含命令）
    for c in candidates:
        if c.exists():
            try:
                args = [str(c)] + ([str(container)] if container else [])
                subprocess.Popen(args, shell=False)
                extra = f" + sideload 容器 {container}" if container else ""
                print(f"[INFO] 已启动宿主: {c}{extra}")
                return True
            except Exception as e:
                print(f"[WARN] 启动宿主失败 {c}: {e}")
    print(f"[WARN] 未找到 {exe}，请手动打开对应 Office 程序并侧载 manifest。")
    return False


if __name__ == "__main__":
    import os

    if install_addin():
        print("\n[OK] 加载项已注册。打开对应 Office → 插入 → 我的加载项 → 开发者加载项，应可见本加载项。")
        launch_host()
    else:
        sys.exit("[FAIL] 加载项注册失败。")
