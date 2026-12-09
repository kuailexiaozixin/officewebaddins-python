"""Office 加载项一键安装：注册 manifest 到宿主并启动宿主程序（官方 sideload 机制）。

这是「单一工作流」的安装链组件之一，被 ``src/main.py`` 调用。
无论用哪个后端框架、面向哪个宿主，安装逻辑都完全相同——因此本文件是
技能统一架构的一部分，不随框架变化。

机制（与微软官方 office-addin-debugging / office-addin-dev-settings 一致）：
  https://learn.microsoft.com/office/dev/add-ins/testing/test-debug-office-add-ins
  1. 写注册表 HKCU\\Software\\Microsoft\\Office\\16.0\\WEF\\Developer
     键下的「值」：值名 = manifest 的 <Id>（GUID），值数据 = manifest 完整路径；
     （官方 registerAddIn 实现：addStringValue(DeveloperKey, manifest.id, manifestPath)）
  2. 用官方 sideload 模板生成容器 .xlsx（xl/webextensions/webextension.xml 内
     store="developer" storeType="Registry" + manifest Id）；
  3. 用容器文件启动宿主——Office 打开容器时按 store="developer" 从注册表
     WEF\\Developer 读到 manifest 路径并激活加载项（含 Ribbon 命令）。

为什么不用 TrustedCatalog/网络共享目录：
  Wef 目录复制 + 网络共享 + 信任中心「受信任加载项目录」需要多步人工配置
  （见智谱 GLM in Excel 文档），不是通用一键方案；且新建 TrustedCatalog 条目
  曾触发 Office 清空整键殃及用户其他加载项（真机实测）。sideload 容器 +
  WEF\\Developer 注册表是微软官方开发/测试的标准侧载路径（office-addin-debugging
  即此机制，配合 Edge devtools / VS Code 调试，无需 Visual Studio）。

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
    """注册加载项到宿主（官方 sideload：写 WEF\\Developer 注册表值）。

    官方 registerAddIn(manifestPath) 的行为：
      1) manifest 复制到用户可写位置（EXE 冻结在只读目录时宿主仍能读到）；
      2) 在 HKCU\\...\\WEF\\Developer 键下写「值」：
         值名 = manifest <Id>（GUID，不带花括号），值数据 = manifest 完整路径。
    Excel 打开 sideload 容器时按此值找到 manifest 并激活加载项（含 Ribbon 命令）。

    绝不动 TrustedCatalogs（避免殃及用户其他加载项）；只写本加载项自己的值，
    不影响 Pi4Word / excel-agent 等其他加载项。
    """
    guid, display_name, _ = _read_manifest()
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
            # 官方：值名 = manifest.id，值数据 = manifest 完整路径
            winreg.SetValueEx(key, guid, 0, winreg.REG_SZ, str(target_manifest))
            winreg.CloseKey(key)
            installed_any = True
            print(f"[OK] 注册表已写入: {sub} (值名 {guid}) = {target_manifest}")
        except OSError as e:
            print(f"[WARN] 注册表写入失败 {root}\\{sub}: {e}")

    return installed_any


def create_container(out_dir: Path | None = None) -> Path:
    """生成 sideload 容器（官方模板方案），返回容器 .xlsx 路径。"""
    from sideload_container import create_sideload_container

    base = get_base_dir()
    if out_dir is None:
        _, display_name, _ = _read_manifest()
        out_dir = Path.home() / "AppData" / "Local" / display_name.replace(" ", "")
    return create_sideload_container(base / "manifest.xml", out_dir)


def launch_host() -> bool:
    """生成 sideload 容器并用容器启动宿主（官方 sideload 机制）。

    官方 launchDesktopApp(app, manifest, document) 正是用容器文件启动宿主；
    office-addin-debugging start manifest.xml desktop 即此流程。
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
    # 1) 生成 sideload 容器（官方模板，store="developer"）
    out_dir = Path.home() / "AppData" / "Local" / display_name.replace(" ", "")
    container = create_container(out_dir)
    # 2) 用容器启动宿主（Ribbon 命令渲染的必要条件）
    for c in candidates:
        if c.exists():
            try:
                subprocess.Popen([str(c), str(container)], shell=False)
                print(f"[INFO] 已用 sideload 容器启动宿主: {c}")
                print(f"[INFO] 容器: {container}")
                print("\n[提示] 已按官方 sideload 机制注册并启动。")
                print("       容器打开后应自动加载 VizExcel（我的加载项 → 开发者加载项）。\n")
                return True
            except Exception as e:
                print(f"[WARN] 启动宿主失败 {c}: {e}")
    print(f"[WARN] 未找到 {exe}，请手动打开容器 {container}。")
    return False


if __name__ == "__main__":
    if install_addin():
        print("\n[OK] 加载项已注册（WEF\\Developer）。打开容器应可见本加载项（含 Ribbon 命令）。")
        launch_host()
    else:
        sys.exit("[FAIL] 加载项注册失败。")
