## 冒烟测试门禁（不可跳过）

> 本技能对 FastHTML 后端服务的冒烟测试门禁规范如下。

服务启动后，AI **必须自行执行冒烟测试**，确认以下所有测试项通过：

### 测试项一：HTTP 服务可用

启动服务，等待就绪后发送 HTTP 请求，确认返回 200。

### 测试项二：关键业务路径验证

仅验证主页 200 不够，必须验证至少一条关键业务路径：

```python
# 示例：对搜索型应用验证搜索功能
resp = requests.post(f"http://127.0.0.1:{PORT}/search", data={
    "market": "SZSE", "keyword": "000001",
    "start_date": "2026-01-01", "end_date": "2026-07-17", "page": 1,
}, timeout=10)
assert resp.status_code == 200
# 验证返回了结果而非错误提示
assert "error" not in resp.text.lower() or "未找到" not in resp.text
```

### 测试项三：HTML 结构验证（无 GUI 环境首选，禁止跳过门禁）

无 GUI 环境（无显示器 / CI / 远程服务器）时，使用纯 HTTP + HTML 解析验证 UI 完整性。这是结构级门禁，**必须执行**；但它只解析 HTML 结构，对「HTML 合法但视觉坏」天然不可见（见下方盲区说明），此类缺陷须靠 `ui_audit.py` 的反模式禁令 + 宿主内人工目检兜底。

```python
"""无头 UI 验证：通过 HTTP 获取 HTML 页面，解析验证 UI 元素"""
import requests
from bs4 import BeautifulSoup

def verify_ui(url: str, checks: list[dict]) -> list[dict]:
    """无头 UI 验证函数

    checks 格式示例：
    [
        {"type": "element", "selector": "form", "desc": "存在搜索表单"},
        {"type": "text", "pattern": "公告下载", "desc": "页面标题包含'公告下载'"},
        {"type": "count", "selector": "table tr", "min": 1, "desc": "表格至少有一行数据"},
        {"type": "no_text", "pattern": "错误|500|Internal Server Error", "desc": "页面无错误信息"},
    ]
    """
    results = []
    try:
        resp = requests.get(url, timeout=10)
        resp.encoding = 'utf-8'
        soup = BeautifulSoup(resp.text, 'html.parser')

        for check in checks:
            ctype = check.get("type")
            desc = check.get("desc", "")
            passed = False
            detail = ""

            if ctype == "element":
                sel = check.get("selector", "")
                elem = soup.select_one(sel)
                passed = elem is not None
                detail = f"找到 {len(soup.select(sel))} 个匹配" if passed else "未找到"

            elif ctype == "text":
                pattern = check.get("pattern", "")
                import re
                passed = bool(re.search(pattern, resp.text))
                detail = f"匹配到模式: {pattern}" if passed else "未匹配"

            elif ctype == "count":
                sel = check.get("selector", "")
                matches = soup.select(sel)
                count = len(matches)
                min_count = check.get("min", 1)
                passed = count >= min_count
                detail = f"找到 {count} 个，要求 ≥ {min_count}"

            elif ctype == "no_text":
                pattern = check.get("pattern", "")
                import re
                found = re.search(pattern, resp.text)
                passed = not found
                detail = f"错误模式未出现" if passed else f"发现错误: {found.group(0) if found else ''}"

            results.append({
                "desc": desc,
                "passed": passed,
                "detail": detail,
            })
            status = "✅" if passed else "❌"
            print(f"  {status} {desc}: {detail}")

    except Exception as e:
        results.append({"desc": "HTTP 请求", "passed": False, "detail": str(e)})
        print(f"  ❌ HTTP 请求失败: {e}")

    return results


# ── 使用示例 ──
if __name__ == "__main__":
    PORT = 5001  # 替换为实际端口
    checks = [
        {"type": "element", "selector": "form", "desc": "存在搜索表单"},
        {"type": "element", "selector": "input[type=text], input[type=search]", "desc": "存在输入框"},
        {"type": "element", "selector": "button[type=submit]", "desc": "存在提交按钮"},
        {"type": "text", "pattern": "公告|搜索|下载|工具", "desc": "页面包含核心功能关键词"},
        {"type": "no_text", "pattern": "错误|500|Internal Server Error|Traceback", "desc": "页面无服务端错误信息"},
    ]

    results = verify_ui(f"http://127.0.0.1:{PORT}", checks)
    passed = sum(1 for r in results if r["passed"])
    total = len(results)
    print(f"\n结果: {passed}/{total} 通过")
    assert passed == total, f"❌ {total - passed} 项未通过"
    print("✅ UI 验证全部通过")
```

**使用场景**：
- CI/CD 无 GUI 环境
- 远程服务器部署验证
- 自动化回归测试
- 打包前快速检查（无需浏览器 GUI / 截图依赖）

> **⚠️ HTML 结构验证的盲区**：纯 HTML 结构解析对「HTML 合法但视觉坏」天然看不见，典型如：图标名当文本被截断重叠、元素重叠 / 溢出、对比度不足、flex 塌陷错位。因此 **HTML 结构验证 通过 ≠ 界面没问题**。这类缺陷由 `ui_audit.py` 的设计反模式禁令（见 `../Check/01-static-code-checks.md`）兜底，并在宿主（浏览器 / Office 任务窗格）内人工目检确认。

### 测试项四：进程可正常退出

```python
proc.terminate()
proc.wait(timeout=5)
assert proc.returncode is not None, "进程未能正常退出"
# 确认端口已释放
```

---

### 测试项五：CI 无头验证编排

三层验证在 CI 中分工明确，**无 GUI 也能跑全量门禁**：

| 层 | 工具 | 无 GUI 可跑 | CI 行为 |
|----|------|------------|---------|
| 逻辑 | `pytest`（单元 / 集成 / 数据驱动） | ✅ | 非零退出阻断 |
| HTML 结构 | `ui_audit.py`（headless 设计审计）+ 冒烟 HTML 断言 | ✅ | 非零退出阻断（页面不可达） |
| 路由链路 | `check_routes.py` / `check_routes_linkage.py` | ✅ | 非零退出阻断（APIRouter 陷阱 / 死链 404） |

```bash
# CI 无头编排示例
uv run pytest                                       # 逻辑门禁（必跑）
python scripts/ui_audit.py http://127.0.0.1:$PORT   # HTML 结构门禁（必跑）
python scripts/check_routes.py src/                 # 路由显式化门禁
python scripts/check_routes_linkage.py src/         # 前端→后端链路门禁
```

---

## 发布前检查清单

> 每个检查项标注执行频次：**[每次写入]** = 每次代码变更后执行 / **[编码完成]** = 模块开发结束时执行 / **[发布前]** = 发布前执行

| 频次 | 检查项 | 命令/方法 |
|------|--------|---------|
| [每次写入] | 语法检查 | `py_compile.compile()` |
| [编码完成] | Ruff 代码质量 | `ruff check src/` |
| [每次写入] | `main.py` 中 `reload=False` | 检查 `uvicorn.run()` 参数 |
| [每次写入] | 无 `print()` 输出 emoji（GBK 编码） | 全局搜索 emoji 字符 |
| [编码完成] | UI 反模式检查通过 | `python scripts/ui_audit.py http://127.0.0.1:PORT` |
| [发布前] | **后端路由显式化（APIRouter 陷阱）** | `python scripts/check_routes.py src/` → exit 0 |
| [发布前] | **前端→后端路由链路校验（死链 404）** | `python scripts/check_routes_linkage.py src/` → exit 0 |
| [发布前] | **依赖漂移检查** | `bash scripts/scan_deps.sh <proj>`（依赖漂移） |
| [发布前] | **全量测试门禁** | `uv run pytest` → 全绿，非零退出禁止发布 |

#### 发布前自检（统一门禁，P6）

以下门禁**任一非零退出即禁止发布**。按依赖顺序串行执行（前一关不过不进下一关），避免把问题拖到交付阶段才爆：

```bash
# 0. 导入完整性（精确替换断裂引用，秒级）
bash scripts/verify_imports.sh <proj_dir>          # exit 0

# 1. 逻辑门禁（单元/集成）
uv run pytest <proj_dir>/tests -q                   # 全绿 exit 0

# 2. 服务端路由显式化（APIRouter 默认路径陷阱，§4.5）
python scripts/check_routes.py <proj_dir>/src       # exit 0

# 3. 前端→后端链路校验（死链 404 隐患，§4.6）
python scripts/check_routes_linkage.py <proj_dir>/src   # exit 0

# 4. 界面交付质检（无 GUI 强制 HTML 结构验证）
python scripts/ui_audit.py http://127.0.0.1:PORT    # 或 ui_headless_verify.py（结构验证）

# 5. 依赖漂移检查
bash scripts/scan_deps.sh <proj_dir>
```

> **单一可复现的发布流水线**：发布前自检按固定顺序执行，新增门禁（如 §4.6 链路校验）只往此列表追加一项，不改变既有顺序。

## 交付自检

- [ ] 服务可正常启动，HTTP 200
- [ ] 冒烟测试全部通过（业务路径 + HTML 结构）
- [ ] 日志文件可正常写入
- [ ] 退出方式已说明（Ctrl+C 或关闭宿主）
