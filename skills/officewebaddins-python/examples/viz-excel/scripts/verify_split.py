# -*- coding: utf-8 -*-
def rd(p):
    return open(p, encoding="utf-8", newline="").read().split("\n")

def strip_header(lines):
    if lines and lines[0].startswith("/* VizExcel 前端模块 -"):
        lines = lines[2:]
    return lines

app_parts = [strip_header(rd("webroot/js/app-core.js")), strip_header(rd("webroot/js/app-render.js")),
             strip_header(rd("webroot/js/app-dashboard.js")), strip_header(rd("webroot/js/app-edit.js"))]
orig = rd("webroot/js/app.js")
joined = [ln for p in app_parts for ln in p]
while joined and joined[-1] == "":
    joined.pop()
while orig and orig[-1] == "":
    orig.pop()
print("app.js 行序列一致:", joined == orig)
if joined != orig:
    for i in range(min(len(joined), len(orig))):
        if joined[i] != orig[i]:
            print("  差异@", i, repr(joined[i][:70]), "vs", repr(orig[i][:70]))
            break
    print("  len joined/orig:", len(joined), len(orig))

cmd_parts = [strip_header(rd("webroot/js/commands-core.js")), strip_header(rd("webroot/js/commands-charts.js")),
             strip_header(rd("webroot/js/commands-register.js"))]
o2 = rd("webroot/js/commands.js")
j2 = [ln for p in cmd_parts for ln in p]
while j2 and j2[-1] == "":
    j2.pop()
while o2 and o2[-1] == "":
    o2.pop()
print("commands.js 行序列一致:", j2 == o2)
if j2 != o2:
    for i in range(min(len(j2), len(o2))):
        if j2[i] != o2[i]:
            print("  差异@", i, repr(j2[i][:70]), "vs", repr(o2[i][:70]))
            break
    print("  len j2/o2:", len(j2), len(o2))
