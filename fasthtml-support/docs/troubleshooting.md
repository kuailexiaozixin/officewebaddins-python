# 排障指南

> 聚焦 FastHTML 后端开发常见问题，以及本技能特有的环境与运行问题。

---

## 一、环境与项目初始化

### `uv` 命令找不到

确保已运行 `./scripts/ensure_uv_env.ps1`。安装后需重启终端或手动刷新 PATH。

### `python -m venv .venv` 失败

确保 Python 已正确安装。运行 `python --version` 确认。

### `uv add` 慢或失败

设置中国镜像：
```bash
uv config set index-url https://mirrors.aliyun.com/pypi/simple/
```

---

## 二、编码与运行

### `SyntaxError: positional argument follows keyword argument`

FastHTML 组件中位置参数（子元素）必须在关键字参数（HTML 属性）之前：
```python
# 错误
Div(cls="box", H1("标题"))

# 正确
Div(H1("标题"), cls="box")
```

### 静态文件 404

**原因**：`static_path` 路径映射失效。

**修复**：所有 CSS/JS 内联到 `Style()` / `Script()`：
```python
app, rt = fast_app(
    hdrs=(Style("body { margin:0; }"),)
)
```

### HTMX 请求返回完整页面而非片段

**原因**：请求缺少 `HX-Request` 头。

**修复**：确认 HTMX 属性拼写正确（用下划线）：
```python
Button("加载", hx_get="/data", hx_target="#result")
```

### 路由 404 / 页面导航全部失效

**原因**：多文件 `APIRouter()` 路由用函数名自动生成（下划线转连字符），且类型注解参数被当作**查询参数**而非路径参数。页面里手写的 RESTful href（如 `/projects/1`）与自动路由（`/product-detail?id=1`）对不上，导致全站 404。

**修复**：给每个路由显式声明路径，路径参数用 `{name}`：

```python
@ar("/projects/{pid}")        # 显式路径
def project_detail(pid: int): ...
```

导航/模板中的 href 必须与显式路径完全一致。APIRouter 默认路由陷阱与正确写法见 `references/09-Check&Test&Debug/Check/02-ui-audit.md` §4.5。

### `serve()` 卡死或无响应

**原因**：`serve()` 内部使用 `reload=True` + import-string，入口模块路径不可用。

**修复**：改用 `uvicorn.run(app, reload=False)`。

### 服务启动时序（页面加载失败 / 白屏）

**原因**：前端请求时 FastHTML 服务尚未就绪。

**修复**：启动服务后等待就绪再接受业务请求：
```python
import requests
for _ in range(30):
    try:
        requests.get(f"http://127.0.0.1:{PORT}", timeout=1)
        break
    except:
        import time; time.sleep(1)
```

### 关闭服务后进程不退出

**根因**：uvicorn 线程不是 daemon 线程。

**修复**：`threading.Thread(target=run_server, daemon=True)`

### 端口被占用

**根因**：固定端口冲突。

**修复**：使用 `find_free_port()` 自动探测空闲端口。

### 页面加载失败但服务正常

**根因**：使用 `localhost` 而非 `127.0.0.1`，某些环境 localhost 解析被拦截。

**修复**：URL 中一律用 `http://127.0.0.1:{PORT}`。

### 控制台中文乱码

**根因**：Windows 控制台默认 GBK 编码。

**修复**：
- 代码输出中不要使用 emoji
- 使用 `[OK]` / `[FAIL]` 替代 ✅ / ❌
- 必要时在入口设置 `sys.stdout.reconfigure(encoding='utf-8')`

### WebView2 运行时缺失

**根因**：机器未安装 WebView2 Runtime（Windows 10/11 通常已内置）。

**修复**：提示安装 [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/)。Office 加载项在 Windows 上运行于宿主内嵌 WebView2，缺失时任务窗格打不开，详见根技能 `references/09-webview2-operations-guide.md`。

---

## 三、命令执行与超时

### `run_command` 120s 超时导致构建中断

**现象**：Agent 用单条 shell 命令（heredoc / `echo >`）一次性创建十几个骨架文件，命令执行超过 `run_command` 工具默认的 120 秒超时 → 被强制中断 → 项目半成品、进程「已停止」，构建彻底失败。

**根因**：`run_command` 工具默认超时 **120 秒**。单条 shell 命令批量造文件（`cat <<'EOF' > file`、`echo ... > file` 连写多个文件）耗时易超限，且超时后无法部分恢复。

**修复**：
1. **创建源码/配置/资源文件必须逐文件使用 Write/Edit 工具**（每个文件独立、可超时隔离、可并行）。严禁 `cat <<'EOF' > file`、`echo ... > file` 在一个命令里连写多个文件。
2. **`run_command` 只做「真正需要 shell」的事**：启动服务、跑 `uv`/`pip`/`pytest` 等。且任何可能 >120s 的操作必须显式传大 `timeout`（如 `timeout=600`），或后台运行 + 轮询确认完成。
3. **失败即拆步**：一旦某命令超时，把它拆成更小的步骤（如先建目录 → 再逐文件 Write → 再单独 `uv sync`），每步独立可验证。

### HTTP 200 但后台业务子进程崩溃（假绿）

**现象**：FastHTML 主服务返回 HTTP 200（冒烟测试通过），但应用有后台业务子进程（如网关、第三方代理等），该子进程实际已崩溃或未就绪，导致用户操作时功能不可用——冒烟测试显示「绿色」但实际是「假绿」。

**根因**：冒烟测试只验证了 FastHTML 主服务的 HTTP 200，未验证后台子进程的业务健康端点。子进程崩溃不影响主服务响应，但业务功能依赖子进程。

**修复**：
1. **冒烟测试须验证所有业务健康端点**：用 `src/health_endpoints.txt` 或构建脚本的 `-HealthCheckUrls` 参数声明关键端点（如 `http://127.0.0.1:8642/health`），全部返回 200 才放行。
2. **检查子进程端口**：确认子进程监听端口是否可达（`netstat -ano | findstr <port>`）。
3. 查看子进程启动日志确认无报错。

---

## 四、测试夹具与 db schema 对齐（防止 fixture rot）

> 由「测试夹具与 db schema 对齐」实战复盘沉淀。测试夹具的 `insert` 字段若与真实表 schema 不一致，会导致整批测试静默失败，且错误定位成本高。

### fixture 引用不存在的列，整批测试静默失败

**现象**：pytest fixture 凭印象写 `insert` 字典，引用了 db 模型**不存在的列**，例如：

- `Expense.subject_code` / `Expense.cost_element` / `Expense.batch_no` —— 真实模型只有 `subject_id / person_id / description / amount / phase / caliber ...`
- `Organization.code` / `Organization.is_rd_unit` / `Organization.district` —— 真实表只有 `id / level / name / parent_id`，上述字段均为凭记忆臆造

**后果**：整批测试在收集/运行时静默失败，且错误信息是"列不存在"而非"测试逻辑错"，排错成本高（曾因此导致 13 个新测试全挂）。

**根因**：测试用例不是由真实 db 模型**生成**的，而是 AI/人凭记忆构造；技能此前缺少"fixture 字段必须 1:1 对齐真实 schema"的约束，也没有任何自动化护栏。

**修复（强制规则）**：
1. 任何 fixture 的 `insert` 字典键，**必须**来自对应表真实列；禁止想象字段。
2. 新增/修改 db 模型列后，必须同步更新所有引用该表的 fixture（反之同理）。
3. 项目**必须**接入 `fixture_schema_helper.assert_fixture_matches_schema`，在 pytest 收集或测试内做契约校验，漂移即失败。

### 用 fixture_schema_helper 做契约校验

`scripts/fixture_schema_helper.py`（纯标准库，可复制到任意项目）：

```python
from fixture_schema_helper import assert_fixture_matches_schema

def test_expense_fixture_align(fresh_db):
    rows = [{"subject_id": 1, "person_id": 1, "amount": 100.0,
             "phase": "研究", "caliber": "高企认定"}]
    # 若 rows 出现 subject_code 等不存在的列，立即 AssertionError
    assert_fixture_matches_schema(fresh_db.t.expense, rows, "expense")
```

- 兼容 fastlite `Table.__columns__`、`dataclass.__dataclass_fields__`、`pydantic.model_fields`。
- 脚本自带自测：`python fixture_schema_helper.py` 能抓到故意构造的漂移并退出码 1。

**落地位置**：
- 在 `conftest.py` 或各 `test_*.py` 的顶部，用一条参数化测试覆盖所有表的 fixture 对齐，作为**第一道门禁**先于业务逻辑测试运行。
- 与 `09-Check&Test&Debug/Test/01-test-driven-development.md` 的"测试驱动门禁"互为补充：TDD 管逻辑，本规则管**数据契约**。
