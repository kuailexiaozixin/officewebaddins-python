# -*- coding: utf-8 -*-
"""R1 分组重构：将 G_Tools（辅助，16 控件）拆分为 4 个高内聚分组。
方案：
  G_Data    数据处理   (数据整理/用数据区更新/图表更新/示例数据)     icon=Icon_transformData_16
  G_Export  导出分享   (导出PNG/导出HTML大屏/数据大屏/插入Excel)     icon=Icon_exportHtmlCmd_16
  G_Style   样式布局   (主题/取色器/位置标定/图表尺寸)               icon=Icon_setTheme_ggplot2_16
  G_Manage  图表管理   (清空图表/应用到最近图/多图神器/交互增强)     icon=Icon_clearCharts_16
"""
import re

SRC = r'C:\Users\贺新\.workbuddy\skills\OfficeWebAddIns-Python\viz-excel\manifest.xml'

s = open(SRC, encoding='utf-8').read()

# 1) 提取 G_Tools 内控件原始文本
i = s.find('<Group id="G_Tools">')
j = s.find('</Group>', i) + len('</Group>')
body = s[i:j]
controls = re.findall(r'<Control .*?</Control>', body, re.S)
ctlmap = {}
for c in controls:
    cid = re.search(r'id="([^"]+)"', c).group(1)
    ctlmap[cid] = c

groups = {
  'G_Data':   {'label': '数据处理', 'icon': 'Icon_transformData_16', 'members': ['Ctl_transform', 'Ctl_edit_data_area', 'Ctl_refresh_chart', 'Ctl_samples']},
  'G_Export': {'label': '导出分享', 'icon': 'Icon_exportHtmlCmd_16', 'members': ['Ctl_export_png', 'Ctl_export_html', 'Ctl_dashboard', 'Ctl_insert_excel']},
  'G_Style':  {'label': '样式布局', 'icon': 'Icon_setTheme_ggplot2_16', 'members': ['ThemeMenu', 'Ctl_color_picker', 'Ctl_align_chart', 'Ctl_chart_size']},
  'G_Manage': {'label': '图表管理', 'icon': 'Icon_clearCharts_16', 'members': ['Ctl_clear', 'Ctl_edit_style', 'Ctl_small_multiples', 'Ctl_interact']},
}

def build_group(gid, info):
    lines = ['<Group id="%s">' % gid]
    lines.append('                <Label resid="%s_Label" />' % gid)
    lines.append('                <Icon>')
    lines.append('                  <bt:Image size="16" resid="%s" />' % info['icon'])
    lines.append('                  <bt:Image size="32" resid="%s" />' % info['icon'].replace('_16', '_32'))
    lines.append('                  <bt:Image size="80" resid="%s" />' % info['icon'].replace('_16', '_80'))
    lines.append('                </Icon>')
    for m in info['members']:
        lines.append('                ' + ctlmap[m])
    lines.append('              </Group>')
    return '\n'.join(lines)

new_groups_xml = '\n\n'.join(build_group(gid, info) for gid, info in groups.items())

# 2) 替换 G_Tools 分组
s2 = s[:i] + new_groups_xml + s[j:]

# 3) 在 ShortStrings 补充 4 个分组标签
str_marker = '</bt:ShortStrings>'
add_strings = ''.join(
    '        <bt:String id="%s_Label" DefaultValue="%s" />\n' % (gid, info['label'])
    for gid, info in groups.items()
)
s2 = s2.replace(str_marker, add_strings + '  ' + str_marker)

open(SRC, 'w', encoding='utf-8').write(s2)
print('重构完成。新分组：', list(groups.keys()))
print('文件大小:', len(s2))
