# -*- coding: utf-8 -*-
"""把 bat 文件从 UTF-8 转成 GBK 编码（Windows cmd 默认 ANSI 代码页，避免乱码拆碎命令）。"""
import os

targets = [
    'assets/启动.bat',
    'assets/卸载.bat',
    'viz-excel/启动.bat',
    'viz-excel/卸载.bat',
]
for p in targets:
    if not os.path.exists(p):
        print('MISS', p)
        continue
    raw = open(p, 'rb').read()
    try:
        text = raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        # 已是 GBK 则跳过
        try:
            text = raw.decode('gbk')
            print('ALREADY GBK', p)
            continue
        except UnicodeDecodeError:
            print('UNKNOWN ENC', p)
            continue
    # 写回 GBK（Windows cmd 默认代码页 936）
    open(p, 'wb').write(text.encode('gbk'))
    print('CONVERTED', p, 'utf8 bytes', len(raw), '-> gbk bytes', len(text.encode('gbk')))
