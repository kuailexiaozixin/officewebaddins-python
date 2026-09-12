# -*- coding: utf-8 -*-
"""P19 阶段4：前端模块化拆分（关注点分离，高内聚低耦合）。
app.js   -> app-core.js(1-328 初始化/数据/字段/切片) + app-render.js(329-731 渲染/导出/数据整理/地图/模板)
            + app-dashboard.js(732-1159 数据大屏) + app-edit.js(1160-end 辅助/编辑/交互)
commands.js -> commands-core.js(1-297 常量/工具/P19数据区) + commands-charts.js(298-580 命令函数)
               + commands-register.js(581-end 注册)
文件保持 LF 行尾，行内容逐字不变。
"""
def read_lf(p):
    return open(p, "r", encoding="utf-8", newline="").read()
def write_lf(p, s):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s)

# ---------- app.js ----------
app = read_lf("webroot/js/app.js").split("\n")
assert app[-1] == "", "app.js 应换行结尾"
assert app[328].startswith("// ---------------- 渲染"), "行329应是渲染注释: %r" % app[328]
assert app[731].startswith("// ---------------- 数据大屏看板"), "行732应是大屏注释: %r" % app[731]
assert app[1159].startswith("// ---------------- ⑥"), "行1160应是辅助注释: %r" % app[1159]

core = app[:328]
render = app[328:731]
dash = app[731:1159]
edit = app[1159:]
def trim_tail(lines):
    while lines and lines[-1] == "":
        lines.pop()
    return lines + [""]
core = trim_tail(core); render = trim_tail(render); dash = trim_tail(dash); edit = trim_tail(edit)

def header(text):
    return ["/* VizExcel 前端模块 - %s（P19 模块化拆分，按序加载）*/" % text, ""]
core = header("核心：初始化/数据读取/字段映射/切片器") + core
render = header("渲染：图表渲染/回写导出/数据整理/地图/属性模板") + render
dash = header("数据大屏：看板联动筛选/预设模板") + dash
edit = header("辅助+编辑：图表辅助/可编辑性/交互增强") + edit

write_lf("webroot/js/app-core.js", "\n".join(core))
write_lf("webroot/js/app-render.js", "\n".join(render))
write_lf("webroot/js/app-dashboard.js", "\n".join(dash))
write_lf("webroot/js/app-edit.js", "\n".join(edit))
print("app.js 拆分完成: core=%d行 render=%d行 dash=%d行 edit=%d行" % (len(core), len(render), len(dash), len(edit)))

# ---------- commands.js ----------
cmd = read_lf("webroot/js/commands.js").split("\n")
assert cmd[-1] == "", "commands.js 应换行结尾"
assert cmd[297].startswith("// ---------------- 命令：静态图"), "行298应是静态图注释: %r" % cmd[297]
assert cmd[580].startswith("// ---------------- 注册命令"), "行581应是注册注释: %r" % cmd[580]

ccore = cmd[:297]
ccharts = cmd[297:580]
creg = cmd[580:]
ccore = trim_tail(ccore); ccharts = trim_tail(ccharts); creg = trim_tail(creg)
ccore = header("核心：常量/工具函数/P19数据区") + ccore
ccharts = header("命令函数：图表/交互/辅助/可编辑性") + ccharts
creg = header("命令注册：Office.actions.associate") + creg

write_lf("webroot/js/commands-core.js", "\n".join(ccore))
write_lf("webroot/js/commands-charts.js", "\n".join(ccharts))
write_lf("webroot/js/commands-register.js", "\n".join(creg))
print("commands.js 拆分完成: core=%d行 charts=%d行 register=%d行" % (len(ccore), len(ccharts), len(creg)))
