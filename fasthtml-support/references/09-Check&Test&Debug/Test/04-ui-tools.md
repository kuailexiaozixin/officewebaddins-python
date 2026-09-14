# UI 审计工具（无头）

> 界面质量检查工具：纯无头（零 GUI 依赖），适用于本地开发与 CI 环境。

---

## 一、工具分工与边界（防误用）

| 工具 | 是否渲染 | 职责 | 何时用 |
|------|---------|------|--------|
| `scripts/ui_audit.py` | 否（纯 headless，`requests.get` 抓 HTML + `<link>` 外部 CSS） | **设计反模式审计**（禁令检查） | 无 GUI / 全量页面扫描 / 快速风格检查；**自动抓取外部 CSS**，可用 `--ignore-ban` 豁免误报 |
| `scripts/ui_headless_verify.py` | 否（headless 结构验证） | HTML 结构完整性验证 | 无 GUI 环境 |

**关键边界**：

- 两者均**不渲染、不启动浏览器**：`ui_audit.py` 抓页面 HTML 与 `<link rel=stylesheet>` 外部 CSS，`ui_headless_verify.py` 做结构断言。二者功能不重合、可并列执行。
- **`ui_audit.py` 的边界（重要）**：它只抓页面 HTML 与外部 CSS，**不执行 JS、不渲染**。因此凡依赖运行时渲染/脚本注入的样式或交互（如 JS 动态写入的 `<style>`、CSS-in-JS 运行时生成）不在其审计范围——此类页面须在宿主（浏览器/Office 任务窗格）内人工目检，或改用能执行 JS 的浏览器 DevTools 手段复核。
- 无 GUI 的纯 CI 环境：以 `ui_audit.py`（设计审计）+ `ui_headless_verify.py`（结构验证）作为 UI 门禁。

## 二、常见误报与修复（实战沉淀）

### 图标名当纯文本渲染

**现象**：菜单/按钮的图标字段存字符串名（如 `"dashboard"`、`"folder"`），直接 `Span(icon_name, cls="nav-icon")` 渲染时浏览器把图标名当纯文本显示，再被 `.nav-icon { width: 20px }` 截断，与相邻标签重叠成 `dash仪表盘d`。**这在 HTML 层完全合法（无报错、状态 200）**。

**修复**：`ui_audit.py` 的「图标当文本」禁令可检出；正确做法见 `references/03-ui-design.md`（SVG 内联或 `Icon()` 组件）。

### 可滚动容器默认值陷阱

**现象**：侧边栏容器 `overflow:visible`（默认值），内部内容超出高度时底部按钮被裁切且无法滚动到达。

**修复**：可滚动容器必须显式设置 `overflow:auto` 或 `overflow-y:auto`，禁止依赖 `visible` 默认值。

### 浅色主题对比度不达标

**现象**：浅色主题的 CSS 变量 `--text-faint`、`--text-dim`、`--accent` 在浅色背景上的对比度低于 WCAG 2.1 AA（4.5:1），人工目检时因颜色"看起来还行"而容易忽略。

**修复**：用工具验证所有文字颜色与背景对比度 ≥ 4.5:1；人眼对低对比度不敏感，必须依赖量化校验。

---
