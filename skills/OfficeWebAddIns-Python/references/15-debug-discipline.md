# 15 · 调试纪律（Debug）

> 定位：**失败之后的处理闭环**。`12-delivery-checklist.md` 与 S7 七道门禁回答「行为对不对」，Debug 回答「失败为什么发生、怎么修好」。
> 与静态关卡（`validate_manifest` / `verify_ribbon` / `py_compile`）、动态验证（`smoke_test` / `verify_office_host` / `verify_excel_com` / capture 截图）互补：任何 Check/Test 失败后进入本节闭环。
> 排障知识沉淀库：`docs/troubleshooting.md`（执行中问题 → 现象/本质/解决，优先沉淀于此；项目无此文件时在项目根创建）。

---

## 调试总纲：复现 → 定位 → 修复 → 回归 → 沉淀

任何失败按固定闭环处理，**绝不无测试修 bug、绝不「改了没验证」**：

1. **复现**：先写出能稳定失败的门禁复跑（manifest 双跑 / smoke_test / verify_office_host / verify_excel_com 中对应命令），确认失败原因正确（不是环境/端口/证书错）。
2. **定位**：用运行时日志（`HKCU\Software\Microsoft\Office\16.0\WEF\Developer\RuntimeLogging`）、CDP 附加、COM 断言细节、`docs/troubleshooting.md` 09/14 章缩小范围，找出根因。
3. **修复**：最小改动修复，不过度设计。
4. **回归**：重跑对应门禁 + 全量验收清单（`12-delivery-checklist.md`）确认无回归。
5. **沉淀**：将现象/本质/解法写入 `docs/troubleshooting.md`，避免重复踩坑。

---

## Prove-It 模式（Bug 修复必做）

收到 bug → **先写复现（必失败）→ 实现修复 → 复现通过 → 跑全量防回归**。**绝不无测试修 bug。**

```
bug 报告
  ↓
写复现（manifest 双跑 / smoke_test / COM 断言，应当 FAIL）
  ↓
复现 FAIL（确认 bug 存在）
  ↓
实现修复（最小改动）
  ↓
复现 PASS（证明修好）
  ↓
跑全量门禁 + 验收清单（无回归）
```

---

## 本技能特化的失败闭环路径

| 失败场景 | Prove-It 复现 | 定位线索 | 修复后复测 |
|---|---|---|---|
| manifest 改动后任务窗格正常但命令不渲染 | 官方 `npx office-addin-manifest validate` + 内置 `validate_manifest.py` 双跑 | 资源表分区（Label 误放 LongStrings）、`ImageReferenceId` 长度 ≤32 | 重跑双跑 + `verify_ribbon.py` |
| CDP 附加不可用（WebView2 不暴露独立调试端口） | `verify_office_host.py` 走运行时日志分支 | 注册表 `RuntimeLogging` 日志文件（`Add-in manifest parsing` 异常） | 清缓存重启宿主后复跑 |
| COM 断言失败（任务窗格按钮行为） | `verify_excel_com.py` 定向复现 | COM 接口返回、WebView2 内 DOM 状态、后端日志 `POST /api/...` | 修复前端/后端后重跑 COM + capture 截图 |

---

## Flaky 重复跑纪律

为让「全绿」结论可信，关键门禁可加重复跑兜底：

- 真机门禁（`verify_office_host` / `verify_excel_com` / capture）涉及宿主启动、渲染时序，偶发抖动属正常；**首次失败先重跑 1 次**确认非环境抖动。
- 重复跑**只能兜底偶发环境抖动**，不能掩盖真实失败；若某门禁频繁 flaky，必须修根因（端口占用 / 证书过期 / 宿主版本 / 缓存未清）。

---

## 改后干净复测回路（防「改了但没生效」假象）

> 典型踩坑：改了 `webroot/` 前端或 `src/` 后端，但命中**仍占着端口的旧进程**、或 Office 缓存未清，反复误判「修改无效」。

任何「改代码后复测」的流程，必须先确保**真的加载了新代码**：

1. `netstat -ano | findstr :3141` 找出占用 dev 端口的 PID，`taskkill /F /PID <pid>` 杀掉旧进程；
2. 清 Office 缓存（见 `09-debug-webview2-office-versions.md` / `docs/troubleshooting.md`），必要时卸载重装加载项；
3. 确认新代码已生效（`curl -k https://127.0.0.1:3141/api/health` 可复现新行为）后，再复跑门禁。

---

## 沉淀义务

修复完成后，把「现象 / 本质 / 解法」追加到 `docs/troubleshooting.md`（或新建章节），并回填到 `12-delivery-checklist.md` 的失败处理记录表，避免二次踩坑。
