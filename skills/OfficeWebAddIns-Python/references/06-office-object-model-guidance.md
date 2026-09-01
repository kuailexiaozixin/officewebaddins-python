# 06 · Office 宿主对象模型写法（前端）

> **官方已覆盖**：`Excel.run`/`Word.run`/`PowerPoint.run`、`ctx.sync()`、集合 0 基、事件 API、对话框 API 的
> 标准写法——请以 SKILL.md 末尾「官方文档索引」（Excel/Word/PPT/Outlook 参考）为权威，**不要**在此重学标准 API。
> **本文只补官方没讲的**：与 Python 后端协作的边界（后端绝不调宿主接口）、本地化易错点、推荐封装。后端（Python）
> 只把 `webroot/` 送出来，宿主接口全部跑在 WebView2 里的任务窗格页面（webroot/taskpane.html）。

## 一、初始化（所有宿主通用）

```javascript
Office.onReady(() => {
  // Office.js 已就绪，可安全调用 Excel.run / Word.run / PowerPoint.run
  console.log("Office.js ready; host =", Office.context.host);
});
```

不要在一进页面就直接 `Excel.run(...)`——必须先等 `Office.onReady`，否则宿主对象尚未挂载。

## 二、三种 run 形态（按宿主）

| 宿主 | 入口 | 文档对象 |
|---|---|---|
| Excel | `Excel.run(async ctx => {...})` | `ctx.workbook` |
| Word | `Word.run(async ctx => {...})` | `ctx.document` |
| PowerPoint | `PowerPoint.run(async ctx => {...})` | `ctx.presentation` |
| Outlook | 无 run；直接用 `Office.context.mailbox.item` | — |

```javascript
async function readSelection() {
  await Excel.run(async (ctx) => {
    const range = ctx.workbook.getSelectedRange();
    range.load("values");
    await ctx.sync();                 // 关键：load 之后必须 sync 才拿到值
    console.log(range.values);
  });
}
```

## 三、ctx.sync() 是铁律

- 任何 `load(...)` / 写入属性之后，要拿到结果或让写入生效，必须 `await ctx.sync()` 一次。
- 不在 `for` 循环里反复 `sync`（性能差）；批量 load 后一次性 sync。
- 不读 `sync` 之前的对象属性（会拿到旧值或抛「对象未加载」）。

## 四、集合访问（0 基）

Office.js 集合用 `.items[]` 且 **0 基索引**（与 VBA/COM 的 1 基不同）：

```javascript
const sheet = ctx.workbook.worksheets.items[0];     // 第 1 个工作表
const last = ctx.workbook.worksheets.items[ctx.workbook.worksheets.items.length - 1];
sheet.getRange("A1").values = [["你好"]];            // 写用 .values（不是 Value2）
```

写单元格用 `.values`（Office.js 没有 VBA 的 `Value2` 概念）；区域格式化走 `.format.font`。

## 五、推荐封装（避免每个回调都写一遍 run/sync）

```javascript
async function withExcel(fn) {
  return Excel.run(async (ctx) => {
    const result = await fn(ctx);
    await ctx.sync();
    return result;
  });
}
// 用法：await withExcel(async ctx => { ctx.workbook.getSelectedRange().values = [["x"]]; });
```

## 六、错误处理

- 所有 run 用 `try/catch`；错误对象含 `code`（如 `InvalidSelection`）与 `message`。
- 常见坑：`getSelectedRange()` 在无选区时抛 `InvalidSelection`——先判空或 catch 提示用户先选区域。
- 不在 `Excel.run` 外直接访问 `ctx.workbook`（ctx 只在该回调生命周期有效）。

## 七、本文件边界

- 只覆盖前端调宿主 API 的本地化写法要点。
- 完整接口、事件、对话框、SSO 以官方文档索引为权威。
- 跨宿主入口与 Ribbon 回调见 `15`；Ribbon/任务窗格生命周期见 `07`。
