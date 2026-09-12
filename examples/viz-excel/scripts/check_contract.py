# -*- coding: utf-8 -*-
import re, glob, os
manifest = open("manifest.xml", encoding="utf-8").read()
# P19 模块化：commands 拆分为 core/charts/register 三个文件，扫描全部
cmd_text = ""
for f in ["commands-core.js", "commands-charts.js", "commands-register.js"]:
    p = os.path.join("webroot", "js", f)
    if os.path.exists(p):
        cmd_text += open(p, encoding="utf-8").read() + "\n"
fns_manifest = set(re.findall(r"<FunctionName[^>]*>([^<]+)</FunctionName>", manifest))
fns_commands = set(re.findall(r"Office\.actions\.associate\(['\"]?([^'\"]+)['\"]?\s*,", cmd_text))
print("manifest FunctionName:", len(fns_manifest))
print("commands associate:", len(fns_commands))
print("双向一致:", fns_manifest == fns_commands)
only_m = fns_manifest - fns_commands
only_c = fns_commands - fns_manifest
if only_m: print("仅manifest有:", sorted(only_m))
if only_c: print("仅commands有:", sorted(only_c))
