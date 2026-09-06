# -*- coding: utf-8 -*-
"""check_icon_sizes.py —— 核验 manifest 中每个 bt:Image 声明尺寸与实际 PNG 像素尺寸一致性

Ribbon 图标排障第一道静态关卡：确认「manifest 声明的 size 与磁盘上 PNG 的真实像素」逐一匹配，
排除「尺寸声明错误 / 图标文件缺失」两类根因。S7 图标验证手段之一。

用法（技能根目录下）：
    python scripts/check_icon_sizes.py --manifest manifest.xml --webroot webroot [--port 3141]

参数：
    --manifest  项目 manifest.xml 路径（必填）
    --webroot   webroot 静态资源根目录（必填，DefaultValue URL 里 /assets/ 开头路径以此为基准）
    --port      清单 SourceLocation 端口（默认 3141，用于解析 DefaultValue 中的图标 URL）

输出：
    唯一 (resid, size) 核验数、尺寸匹配正常数、文件缺失数、尺寸不匹配数。
    全部匹配（缺失=0 且不匹配=0）时退出码 0，否则退出码 1。

说明：
    只核对「被引用且 URL 指向本机 webroot」的图标（其余如任务窗格自绘图忽略）；
    同一 (resid,size) 只核验一次，避免多 Command 重复引用造成重复计数。
    用途：Ribbon 图标全占位/高度一致时的第一步排查——确认图标文件本身正确，
    若此处全绿则问题在「Office 加载图标链路」（缓存头、manifest 结构等），见
    docs/troubleshooting.md 第十六章。
"""
import argparse
import os
import re
import sys

from PIL import Image


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--manifest', required=True, help='项目 manifest.xml 路径')
    ap.add_argument('--webroot', required=True, help='webroot 静态资源根目录')
    ap.add_argument('--port', type=int, default=3141, help='清单 SourceLocation 端口（默认 3141）')
    args = ap.parse_args()

    manifest_path = os.path.abspath(args.manifest)
    base_dir = os.path.abspath(args.webroot)
    if not os.path.exists(manifest_path):
        print(f'[FAIL] manifest 不存在: {manifest_path}')
        return 1
    if not os.path.isdir(base_dir):
        print(f'[FAIL] webroot 不存在: {base_dir}')
        return 1

    manifest = open(manifest_path, encoding='utf-8').read()

    # 引用：<bt:Image size="N" resid="..." />
    images = re.findall(r'<bt:Image size="(\d+)" resid="([^"]+)"', manifest)
    # 定义：<bt:Image id="..." DefaultValue="url" />
    url_map = {}
    for m in re.finditer(r'<bt:Image id="([^"]+)" DefaultValue="([^"]+)"', manifest):
        url_map[m.group(1)] = m.group(2)

    mismatch = []
    missing = []
    ok = 0
    checked = set()
    url_prefix = f'https://127.0.0.1:{args.port}/'

    for size, resid in images:
        if resid not in url_map:
            continue
        url = url_map[resid]
        # 仅处理指向本机 webroot 的静态图标 URL
        if not url.startswith(url_prefix):
            continue
        rel = url[len(url_prefix):].lstrip('/')
        fpath = os.path.join(base_dir, rel)
        if not os.path.exists(fpath):
            missing.append((size, resid, rel))
            continue
        if (resid, size) in checked:
            continue
        checked.add((resid, size))
        try:
            img = Image.open(fpath)
            if img.size != (int(size), int(size)):
                mismatch.append((size, resid, img.size, rel))
            else:
                ok += 1
        except Exception as e:  # noqa: BLE001 - 单文件图标读取失败计入不匹配
            mismatch.append((size, resid, f'read-error: {e}', rel))

    print('唯一(resid,size)核验数:', len(checked))
    print('尺寸匹配正常:', ok)
    print('文件缺失:', len(missing))
    for m in missing[:6]:
        print('  MISSING', m)
    print('尺寸不匹配:', len(mismatch))
    for m in mismatch[:40]:
        print('  MISMATCH', m)

    bad = len(missing) + len(mismatch)
    if bad:
        print(f'[FAIL] {bad} 个图标声明/文件不一致')
        return 1
    print('[PASS] 全部图标尺寸声明与实际像素一致')
    return 0


if __name__ == '__main__':
    sys.exit(main())
