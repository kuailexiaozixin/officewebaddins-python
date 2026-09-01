"""单一事实源同步器：把技能权威源同步到 2 个 examples（Pi4Word、PiForExcel），防止多副本漂移。

权威源（唯一可手改处）：
  assets/main.py          assets/installer.py      assets/uninstall.py
  assets/cert_manager.py  assets/启动.bat   assets/卸载.bat
  scripts/build_exe.py    scripts/smoke_test.py
  scripts/sideload.py     scripts/validate_manifest.py
  # 注：cert_manager.py 的唯一权威源是 assets/cert_manager.py（src/ 与 scripts/ 共用同一份）；
  #     scripts/cert_manager.py 仅作为技能根的开发期可直接运行副本，不再作为 examples 同步源。

同步目标（自动生成，禁止手改）：
  examples/<Name>/src/{main,installer,uninstall,cert_manager}.py
  examples/<Name>/{启动.bat,卸载.bat}
  examples/<Name>/scripts/{build_exe,smoke_test,cert_manager,sideload,validate_manifest}.py

刻意不同步（项目特有，非通用骨架）：
  examples/<Name>/src/app.py      —— 每个示例的前端后端逻辑不同
  examples/<Name>/webroot/        —— 每个示例的前端资源不同
  examples/<Name>/manifest.xml    —— 每个示例的 GUID/DisplayName/Host 不同

用法：
  python scripts/sync_template.py            # 同步并打印漂移报告
  python scripts/sync_template.py --check    # 只检查漂移，不写文件（CI/门禁用）
  python scripts/sync_template.py --apply    # 同步并写文件（默认即 apply）

退出码：--check 模式下若有漂移返回 1，否则 0；apply 模式始终 0（复制即幂等）。
"""
import argparse
import shutil
import sys
from pathlib import Path

SKILL = Path(__file__).parent.parent
EXAMPLES = ["Pi4Word", "PiForExcel"]

# (权威源相对技能根, 目标相对 examples/<Name>) —— 一对一映射
SRC_TO_EXAMPLE = [
    ("assets/main.py", "src/main.py"),
    ("assets/installer.py", "src/installer.py"),
    ("assets/uninstall.py", "src/uninstall.py"),
    ("assets/cert_manager.py", "src/cert_manager.py"),
    ("assets/启动.bat", "启动.bat"),
    ("assets/卸载.bat", "卸载.bat"),
    ("scripts/build_exe.py", "scripts/build_exe.py"),
    ("scripts/smoke_test.py", "scripts/smoke_test.py"),
    ("assets/cert_manager.py", "scripts/cert_manager.py"),
    ("scripts/sideload.py", "scripts/sideload.py"),
    ("scripts/validate_manifest.py", "scripts/validate_manifest.py"),
]


def _diff(src: Path, dst: Path) -> bool:
    """返回 True 表示两文件一致（或目标不存在视为需同步）。"""
    if not dst.exists():
        return False
    return src.read_bytes() == dst.read_bytes()


def sync(apply: bool) -> tuple[int, list[str]]:
    """执行同步。返回 (漂移文件数, 报告行)。"""
    drift = 0
    report: list[str] = []
    for ex in EXAMPLES:
        ex_dir = SKILL / "examples" / ex
        if not ex_dir.exists():
            report.append(f"[跳过] examples/{ex} 不存在")
            continue
        for src_rel, dst_rel in SRC_TO_EXAMPLE:
            src = SKILL / src_rel
            dst = ex_dir / dst_rel
            same = _diff(src, dst)
            if same:
                report.append(f"[一致] {ex}/{dst_rel}")
                continue
            drift += 1
            if dst.exists():
                report.append(f"[漂移] {ex}/{dst_rel} 与 {src_rel} 不一致 → 同步")
            else:
                report.append(f"[缺失] {ex}/{dst_rel} 不存在 → 新建")
            if apply:
                dst.parent.mkdir(parents=True, exist_ok=True)
                # 二进制复制，保留 CRLF/LF 原样（.bat 必须 CRLF）
                shutil.copyfile(str(src), str(dst))
    return drift, report


def main() -> None:
    ap = argparse.ArgumentParser(description="同步技能权威源 → examples（防漂移）")
    ap.add_argument("--check", action="store_true", help="只检查漂移，不写文件")
    ap.add_argument("--apply", dest="apply", action="store_true", default=True,
                    help="同步并写文件（默认）")
    args = ap.parse_args()
    apply = not args.check

    drift, report = sync(apply)
    for line in report:
        print(line)
    print(f"\n漂移/缺失文件数: {drift}   模式: {'CHECK(只读)' if args.check else 'APPLY(已写)'}")
    if args.check and drift:
        print("[结论] 存在漂移，请运行 `python scripts/sync_template.py` 同步。")
        sys.exit(1)
    print("[结论] examples 与权威源一致。" if not args.check or drift == 0
          else "[结论] 已同步完毕。")


if __name__ == "__main__":
    main()
