# 07 · Ribbon 与任务窗格生命周期

> **官方已覆盖**：Ribbon XML 写法、任务窗格基础概念、对话框 API——以 SKILL.md 索引「界面与体验」为权威。
> **本文只保留技能架构专属的**：两条入口在本架构里的落点（manifest ↔ webroot/taskpane.html）、任务窗格/命令
> 生命周期、以及「manifest / taskpane.html / app.py / main.py」四者的职责边界。Ribbon 回调签名与跨宿主入口见 `15`；
> 宿主对象模型写法见 `05`。

## 一、两条入口：Ribbon 命令 与 任务窗格

Office Web 加载项的入口只有两种形态，都在 **manifest** 里声明（单一工作流下 manifest 即
`assets/manifest.xml`）：

1. **任务窗格（TaskPane）**：`<Action xsi:type="ShowTaskpane">` 打开的网页 = 本技能的
   `webroot/taskpane.html`。用户「插入 → 我的加载项」时自动开，或点功能区按钮开。
2. **加载项命令（Ribbon 按钮/菜单）**：在 manifest 的 `<VersionOverrides>` 里声明
   `<Control xsi:type="Button">`，`onAction` 指向一个 JS 函数（在 `webroot/taskpane.html` 或
   单独脚本里定义）。按钮可打开任务窗格、弹对话框、或直接跑逻辑。

> 最小清单（`assets/manifest.xml`，无 VersionOverrides）只有任务窗格、无 Ribbon 按钮——
> 适合从零起步。要做功能区按钮再加 `<VersionOverrides>` 块（官方索引「应用包与清单」有完整 XML）。

## 二、任务窗格生命周期

- 任务窗格页面 = `webroot/taskpane.html`，由后端用 HTTPS 送出来；它在 WebView2 里独立运行。
- 页面加载即 `Office.onReady`；业务逻辑（调宿主 API）写在页面 `<script>` 里。
- **任务窗格不能由 JS 直接「隐藏」**——显隐由用户在宿主里操作；想切换面板可用 Ribbon 按钮
  重新触发 `ShowTaskpane`，或在页面内用 `Office.addin.hide()`（需共享运行时，且宿主支持）。
- 不要把「业务逻辑」塞进任务窗格 HTML 的字符串里糊弄——保持 HTML 结构与 JS 逻辑清晰分离。

## 三、Ribbon 命令生命周期（有按钮时）

> **渲染前置（真机验证，硬约束）**：Ribbon 命令（CustomTab/OfficeTab 均如此）只有在宿主
> **通过 sideload 容器文件启动**时才激活注册；普通启动 EXCEL.EXE/WINWORD.EXE 只加载任务窗格、
> 不渲染命令。容器由 `assets/sideload_container.py` 生成（`launch_host()` 已内置），结构照抄
> office-addin-debugging（`xl/webextensions/webextension.xml` 用 `store="developer" storeType="Registry"`
> + manifest Id）。详见 `docs/troubleshooting.md` 第十一章。

**渲染自检（自动化，不靠肉眼）**：`scripts/verify_ribbon.py` 用 UIA 枚举宿主选项卡栏断言
CustomTab 存在（注意窗口过窄时选项卡被挤到可视区外截图看不到，以 UIA 枚举为准）。


- manifest 声明 `<Control ... onAction="onAction" />`；同名函数在前端 JS 全局定义。
- 点击按钮 → Office 调用 `onAction(event)`，`event` 含 `source` 等信息；函数结束前必须
  `event.completed()`（通知 Office 处理完毕，否则按钮会一直转圈）。
- 动态更新按钮状态（标签/可用/可见）用 `Office.ribbon.requestUpdate()`，传
  `RibbonUpdaterData`（按 `id` 指定按钮的新状态）。示例：

```javascript
function onAction(event) {
  // 只做入口分发：打开任务窗格 / 弹对话框 / 调业务函数
  event.completed();
}
async function refreshRibbon() {
  await Office.ribbon.requestUpdate({ tabs: [/* ... */] });
}
```

## 四、职责边界

| 文件 / 模块 | 责任 |
|---|---|
| `manifest.xml` | 声明宿主、SourceLocation、Ribbon 命令（如有） |
| `webroot/taskpane.html` | 任务窗格 UI + `Office.onReady` + 调宿主 API |
| `src/app.py` | 后端：托管 webroot + 薄 /api（不碰 Ribbon/宿主对象模型） |
| `src/main.py` | 安装链：证书→注册→起服务→开宿主（与 UI 无关） |

- Ribbon 回调只做「入口分发」，不堆业务过程；业务 action 不依赖 Ribbon 的 `event` 对象。
- 不要在网络请求/长计算里同步等结果再 `event.completed()`——先 `completed()`，结果走异步刷新。
- 宿主对象模型调用（Excel.run 等）只在 `webroot/taskpane.html` 里，后端 Python 绝不调用。

## 五、本文件边界

- 只讲生命周期与职责，不重复官方 Ribbon XML 写法（官方索引覆盖）。
- 跨宿主入口与回调签名见 `15`；宿主 API 写法见 `05`。
