# 01 · 模板实测落地契约（真相源）

本文件是「以模板为准」的**真相源**：记录技能模板实测落地的项目结构、固定基线、各宿主验证面。任何「技能到底生成什么」的疑问，以本文件 + `assets/` + `scripts/` 为准（证据等级：template-only，待 `examples/` 实证后升 verified-project）。

## 一、实测落地项目结构

```
<addin>/
  src/
    app.py              # FastHTML ASGI，必须 export `app`
    server_runner.py    # HTTPS 启动器：ensure_certs() + uvicorn 127.0.0.1:PORT
    taskpane.html       # （可由 app.py 的 /taskpane 路由返回，或独立静态文件）
    manifest.xml        # SourceLocation https://127.0.0.1:3141/taskpane；resid 全定义
    custom-functions.*  # （Excel 自定义函数，可选）
  requirements.txt      # python-fasthtml uvicorn cryptography httpx  # 注意：PyPI 包名是 python-fasthtml（导入名仍为 fasthtml）
  scripts/              # 复制自技能：build_exe / validate_manifest / smoke_test / cert_manager / verify_office_host / sideload
```

## 二、固定技术基线

| 项 | 值 | 备注 |
|---|---|---|
| Python | 3.11+（cryptography 在本机 3.13.14 实测可装，fasthtml 运行待用户环境验证） | cryptography 需 3.11+ |
| 默认后端 | FastHTML | `assets/from_scratch_app.py` |
| 端口 | **3141** | 须与 manifest 一致 |
| 主机 | 127.0.0.1 | 回环 |
| 传输 | HTTPS 自签 | SAN localhost+127.0.0.1，365d |
| 任务窗格路由 | `/taskpane` | 或 `/` |
| 健康检查 | `/api/health` → `{"ok":true}` | verify 门禁依赖 |

## 三、app.py 最小契约（FastHTML）

```python
from fasthtml.common import *
import os
app, rt = fast_app()

@rt("/taskpane")
def taskpane():
    # 返回任务窗格 HTML（加载 Office.js CDN + 你的 UI）
    ...

@rt("/api/health")
def health():
    return JSONResponse({"ok": True})

# 你的 /api/* 业务路由
serve()
```

`server_runner.py` 负责：import `app` → `ensure_certs()` → `uvicorn.run(app, host="127.0.0.1", port=PORT, ssl_keyfile=..., ssl_certfile=...)`。

## 四、各宿主验证面（待 examples 实证）

| 宿主 | 代表验证动作 | Office.js 入口 |
|---|---|---|
| Excel | 读选区 `getSelectedRange().values`；写回；自定义函数 `=HERMES.SOR` | `Excel.run` |
| Word | 读选区 `getSelection().getText()`；插入 `insertText` | `Word.run` |
| PowerPoint | 取幻灯片插入文本框 | `PowerPoint.run` |
| 跨宿主 | 前端 `Office.context.host` 分支（Excel/Word/PowerPoint） | `Office.onReady` |

## 五、已知限制 / 待实证（实践中确认后修正）

1. **真实 Office 渲染依赖可交互桌面**：无头环境下 `verify_office_host.py` 的 DOM 断言标 `skipped`，只靠服务端访问日志命中 SourceLocation 作为证据。真机回读须在可交互 Windows 桌面运行 `--real-desktop`。
2. **sideload.py 的 GUID 与目录名硬编码（已修正）**：原 `scripts/sideload.py` 用固定 GUID `a1b2c3d4-e5f6-7890-abcd-ef1234567890` 且把 manifest 复制到 `AppData\Local\PiExcel\manifest.xml`（"PiExcel" 是 pi-for-excel 项目名泄漏，非通用）。已修正：`sideload.py`/`verify_office_host.py` 改为**读 manifest 的 `<Id>` 作为本加载项唯一 GUID**（多加载项不复用同一键），目录改为通用名 `OfficeAddinLocal`。
3. **证书信任需用户首次管理员装一次**：非技能缺陷，是 Office 安全模型，但交付说明须写清（见 `15` / `17-delivery-template.md`）。

## 六、本文件边界（不写什么）

- 不重写清单 / 命令 / 事件通用写法——官方文档索引权威。
- 不在此列完整可运行代码（见 `assets/` 模板）。
- 证据等级 / 冲突裁决见 `00`；后端契约细节见 `references/04`；验证协议见 `04`。
