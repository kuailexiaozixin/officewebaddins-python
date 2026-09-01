# 08 · Ribbon 回调与跨宿主入口

> 本文讲 Office Web 加载项的「跨宿主入口」约定：Excel/Word/PowerPoint/... 走同一条工作流，
> 文件架构完全一致，只有「宿主对象模型那一段」不同。Ribbon 回调与生命周期细节见 `07`；
> 宿主对象模型写法见 `05`。

## 一、核心原则：一套架构，多宿主

> 官方文档按「每个宿主一套教程」组织，**没有「一套架构多宿主」的整合指引**；本文件是该整合的综合（技能原创）。

单一工作流下，无论面向哪个宿主，产物都是同一套目录：

```
webroot/taskpane.html   ← 前端（任务窗格页面）
src/app.py              ← 后端（托管 webroot + /api，框架无关）
src/main.py             ← 安装链（从 manifest 解析 GUID 与宿主，自动开对应 Office 程序）
manifest.xml            ← <Host Name="..."/> 决定宿主
```

唯一随宿主变化的是两处：
1. `manifest.xml` 的 `<Host Name="Workbook|Document|Presentation|Notebook|Diagram"/>`；
2. `webroot/taskpane.html` 里调用宿主 API 的那段（`Excel.run` / `Word.run` / `PowerPoint.run`）。

其余（HTTPS、安装链、打包、门禁）**完全不变**。换宿主 = 改 Host 名 + 改 run 那段，不动后端。

## 二、Ribbon 回调（有功能区按钮时）

- 回调在 manifest `<Control onAction="函数名">` 声明，函数必须是 `webroot/taskpane.html`
  （或它加载的脚本）里的**全局函数**，签名 `(event) => void`。
- 函数结束前调用 `event.completed()`；需要异步结果时先 `completed()`，结果经 UI 刷新。
- 动态状态（标签/可用/可见）用 `Office.ribbon.requestUpdate()`，按控件 `id` 更新，不靠重渲染。

```javascript
function onAction(event) {
  showTaskpaneOrRun();   // 只分发，不堆业务
  event.completed();
}
```

## 三、跨宿主规则

- **架构、安装链、打包、门禁跨宿主复用**：`src/main.py` 按 `<Host>` 自动启动对应 Office 程序
  （Excel→EXCEL.EXE，Word→WINWORD.EXE，PPT→POWERPNT.EXE，…）。
- **宿主对象模型 action 不可跨宿主复制**：Excel 的 `ctx.workbook` 代码不能塞进 Word 加载项；
  需要多宿主时，把「宿主专属逻辑」隔离在一个函数/分支里，按 `Office.context.host` 选择：

```javascript
function runOnHost() {
  switch (Office.context.host) {
    case "excel":    return Excel.run(/* ... */);
    case "word":     return Word.run(/* ... */);
    case "powerpoint": return PowerPoint.run(/* ... */);
    default: throw new Error("不支持的宿主: " + Office.context.host);
  }
}
```

- 文案、图标、显示效果仍需在目标宿主实测；控件 `id`、回调名、前端函数名必须三处一致。
- 新能力先在 `00` 的能力矩阵确认，复用共同入口（安装链/后端/门禁），只补宿主专属 action。

## 四、验证清单

1. manifest 是合法 XML，SourceLocation 指向 `https://127.0.0.1:3141/taskpane.html`。
2. `<Host>` 与 `webroot/taskpane.html` 里调用的 run 形态一致（Excel↔Excel.run 等）。
3. 有 Ribbon 按钮时：manifest 控件 `onAction` 名 == 前端全局函数名；函数内 `event.completed()`。
4. 跑 `scripts/smoke_test.py`：`/taskpane.html` 与 `/api/health` 双 200，且页含 office.js。
5. 目标宿主实测：按钮可点、action 生效、无证书/权限报错（见 `04` 门禁语义）。
6. 跨宿主未测时显式标注 `inferred-transfer`，不谎称已验证。

## 五、本文件边界

- 跨宿主入口与回调约定；不重复官方 Ribbon XML / 宿主 API 写法。
- 生命周期见 `07`；宿主 API 见 `05`；官方完整参考见 SKILL.md 索引。
