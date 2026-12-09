# 排障指南

> Office Web Add-ins（Python 后端 + 本机 HTTPS + 单文件 EXE）**非核心、非主干**的排障事项集中在此。
> 主干流程见 `SKILL.md` 八步工作流；能稳定复现的通用问题才进本文档，临时排查记录不留存。

---

## 一、验证与真实 Office 门禁

### 端口避让：本机多个开发加载项指向同一端口导致侧载碰撞

**现象**：运行 `scripts/verify_office_host.py` 自动侧载后，服务端只收到 `/__pi-auth` 等极少请求、无 `/taskpane` 命中；或打开的任务窗格并不是本次测试的加载项，而是本机另一个开发加载项。

**原因**：`office-addin-dev-settings sideload` 按清单 `SourceLocation` 的端口打开任务窗格。若本机已存在另一个指向同一默认端口（如 3141）的开发加载项，sideload 可能偶发打开**碰撞**的那个，而非本次测试加载项。

**修复**：
1. 脚本默认用**唯一测试端口**（如 3188）生成一次性测试 manifest，写成 `http://localhost:端口`，Office 豁免 localhost 的 HTTPS 证书要求，可绕开非管理员写 ROOT 信任库的限制。
2. 若仍偶发碰撞，换一个更大端口，或先停掉本机其它开发加载项再跑。
3. 该端口只为「验证」阶段隔离用；正式开发/打包仍用你自己的固定端口（默认 3141），并在清单 `SourceLocation` 同步。

> 这是**本机多开发加载项并存**才会出现的问题，并非所有电脑都有。干净环境无此碰撞，故不进 `SKILL.md` 主干。

### 真实桌面 CDP 断言的硬边界

**现象**：`verify_office_host.py` 跑真实桌面 CDP 路径时，`window.Office` / 按钮可点 / 函数命令返回的断言项标 `skipped`，报告里 `real_office_verified=false`。

**根因（本机实测）**：
- 加载项 WebView2 **不暴露独立 CDP 端口**——`WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS` 经 os.environ / `setx` 用户环境变量 / 注册表 `AdditionalBrowserArguments[EXCEL.EXE]` 三种注入**全被忽略**。
- `office-addin-debugging start --dev-tools` 打开的 Edge DevTools 前端（9222）是**独立 msedge 进程**，其 `Target.getTargets` **看不到 Excel 内加载项的 WebView2**；且该前端在本机构建下打开不稳定（90–120s 都不一定出现 `DevToolsActivePort`）。
- 因此完整 CDP DOM 断言在本机无法触发。

**修复 / 现状**：
- 脚本已实现「原始 ws CDP」路径（连得上就 `Target.attachToTarget` → `Runtime.evaluate` 断言 + `Page.captureScreenshot`），会在**可暴露端口的机器 / 构建上真实生效**。
- 本机连不上端口时**优雅标 `skipped`，绝不误报 `failed`**；可验证且环境无关的证据（服务端 `/api/health` 200、只清本加载项缓存、运行时日志无报错、sideload 在唯一端口下能真实渲染任务窗格）仍成立。

### 诚实门禁语义

**现象**：报告 `passed=true`，但加载项其实没在 Office 里被证实渲染。

**说明**：`passed=true` 仅表示「可验证项全绿且未验证项已标 `skipped`/`na`」，**不代表加载项已在 Office 里被证实渲染**；`real_office_verified` 字段仅在该断言真正通过时为 `true`。本机常态 `real_office_verified=false`、相关项 `skipped`——这是**正确、不误导**的结果，不是缺陷。切勿把 `passed` 当成「已真机验证渲染」。

---

## 二、WebView2 与运行时

### “Web 视图在加载时停止”对话框

**现象**：Excel 侧载加载项、任务窗格开始加载时，弹出对话框：

> 若要调试 Web 视图，请使用 Microsoft Debugger for Edge 扩展将 VS 代码附加到 Web 视图实例，然后单击“确定”继续。若要防止以后显示此对话框，请单击“取消”。

**根因**：WebView2 在加载任务窗格页面时被**暂停**，等待调试器附加。这是 Office 加载项在真实桌面上的标准调试入口之一。

**处理**：
- 开发 / 验证阶段一般**无需附加调试器**，点「取消」关闭对话框即可继续；页面会继续加载。
- 若要真正调试页面 JS，用 **VS Code + Microsoft Debugger for Edge** 扩展 attach 到该 WebView2 实例（扩展会列出可附加的 Web 视图目标）。
- 该对话框与 `verify_office_host.py` 的 best-effort CDP 断言是两条不同路径：前者是人工调试入口，后者是脚本自动断言，二者互不依赖。

### WebView2 运行时缺失

**根因**：用户电脑未安装 WebView2 Runtime（Windows 10/11 通常已内置）。

**修复**：提示用户下载安装 [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/)。

### 侧载后宿主已开，加载项不显示

**现象**：已用 `sideload.py` / `office-addin-dev-settings sideload` 注册加载项，但 Excel/Word 里「我的加载项 → 开发人员」列表里看不到它，或任务窗格打不开。

**根因**：`WEF\Developer` 注册表项在宿主**启动时**才读取；若宿主在侧载前就已经开着，本次注册不会被已运行的宿主感知。

**修复**：侧载完成后**完全退出再重启宿主**（关掉所有 Excel/Word 窗口，重开）。这是一次性动作，之后宿主常驻即可。

> 这是「侧载时序」类的排障，不是写代码前必须知道的核心概念，故不进 `SKILL.md` 主干；打包后冻结路径 `sys._MEIPASS` 的同类问题见 `references/07-packaging.md`。

---

## 三、证书与 HTTPS

### 证书信任警告

**现象**：宿主（Excel/Word 等）任务窗格里出现证书不受信任的警告，或页面空白。

**根因**：自签证书尚未装入系统信任库。

**修复**：首次以**管理员身份**运行一次 `scripts/cert_manager.py`（生成自签证书并装入信任库、加 Edge WebView2 环回豁免）；之后普通双击 EXE 即可。

### 环回豁免

**根因**：Office WebView2 对 `127.0.0.1` 的环回访问可能被拦截。

**修复**：`cert_manager.py` 已处理 `CheckNetIsolation LoopbackExempt`；若仍被拦，确认环回豁免已加（用 `assets/启动.bat` 或重跑 `cert_manager.py`）。

---

## 四、启动脚本（.bat）与 Windows 环境

### .bat 中文注释乱码「拆碎」命令

**现象**：双击 `启动.bat` / `卸载.bat`，命令被拆成残缺片段、报错如 `'d' 不是内部或外部命令`、`src` 找不到，或出现 `锟斤拷` 乱码。

**根因**：Windows `cmd.exe` 按 **GBK（ANSI，代码页 936）** 解析 `.bat`。若文件是 UTF-8（含多字节中文注释），中文字节会与相邻 ASCII 命令混读，把一条命令**拆碎**成多段（如 `cd /d "%~dp0"` 中的 `/d` 与中文注释粘连）。

**修复**：`.bat` 三要素——**纯 ASCII（英文注释）+ GBK/ASCII 编码 + CRLF 行尾**：
1. 注释只用英文（本项目模板 `assets/启动.bat`、`assets/卸载.bat` 已如此，**禁止手改**，改模板后跑 `scripts/sync_template.py` 同步）。
2. 编码用 `iconv -f UTF-8 -t GBK` 转 GBK，或直接保持纯 ASCII。
3. 行尾用 CRLF：`sed -i 's/$/\r/' file.bat` 或在 Git 中配 `.gitattributes` 强制 `*.bat text eol=crlf`。
4. 验证：`file 启动.bat` 应显示 `ASCII text, with CRLF line terminators`；`grep -c $'\x00-\x7f'` 无非 ASCII 字节。

### .bat 双击报「系统找不到 src/main.py」（运行目录不对）

**现象**：双击 bat，提示 `...System32\...\src\main.py 找不到`，或 Python 在当前目录找不到项目文件。

**根因**：双击 `.bat` 时，`cmd` 的当前工作目录是**调用方目录**（常为 `C:\Windows\System32`），不是 bat 所在目录；相对路径 `python src/main.py` 会去 System32 找。

**修复**：bat 首行用 `cd /d "%~dp0"`（`%~dp0` = bat 所在目录，`/d` 同时切盘符），使后续相对路径始终基于项目根。模板 `assets/启动.bat` 已内置，禁止手改。

### PYTHONHOME 环境变量劫持所有 Python

**现象**：`python` 启动后加载到错误的环境（如灵犀/WPS 的 python-env），报 `_ctypes` 等 DLL 加载失败、版本不对、装依赖装错位置。

**根因**：本机环境变量 `PYTHONHOME` 指向某个非系统 Python 安装（如 `...\WPS 灵犀\python-env`），会**劫持所有** `python` 进程（包括 D:\Python），导致标准库 DLL 加载错乱。

**修复**：
- 运行前 `unset PYTHONHOME`（bash）或 `set "PYTHONHOME="`（bat 内）。
- 项目模板 `assets/启动.bat` 已内置 `set "PYTHONHOME="`。
- 排查：`echo %PYTHONHOME%` / `python -c "import sys;print(sys.prefix)"` 确认指向预期环境。

### 项目依赖装错环境（venv 优先）

**现象**：`uv pip install -r requirements.txt` 把包装进了**系统/全局**环境，而不是项目 `.venv`；项目运行仍报 `No module named 'fasthtml'`。

**根因**：`uv pip install` 默认装到「当前激活环境或默认环境」，未显式指定项目 venv。

**修复**：统一用 `uv venv .venv`（`D:\Python` 下）建项目环境，之后一切依赖安装**显式指定解释器**：
```
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
```
运行/测试一律用 `.venv/Scripts/python.exe`（Windows）而非裸 `python`，避免撞上系统默认环境或 `PYTHONHOME` 劫持。

---

## 五、后端引擎与图表契约

### matplotlib 3.11 移除 `matplotlib.cycler`

**现象**：`from matplotlib.cycler import cycler` 报 `ModuleNotFoundError`。

**根因**：matplotlib 3.11 起不再导出一个被废弃的 `matplotlib.cycler` 兼容模块，`cycler` 已成为独立包。

**修复**：改用 `from cycler import cycler`（`cycler` 是 matplotlib 的依赖包，随 matplotlib 安装）。

### matplotlib 3.11 `boxplot` 参数 `labels` → `tick_labels`

**现象**：`ax.boxplot(..., labels=[...])` 报 `TypeError: boxplot() got an unexpected keyword argument 'labels'`。

**根因**：matplotlib 3.11 起 boxplot 的类别标签参数改名：`labels` → `tick_labels`（与 `bxp`/`violinplot` 对齐）。

**修复**：传 `tick_labels=[...]`。升级 matplotlib 后注意这类「参数改名」类兼容变更，用批量渲染回归覆盖。

### Windows 下 curl 传中文 JSON 导致接口 500

**现象**：`curl -X POST -d '{...中文...}'` 打 `/api/*` 返回 500 或解析失败，但浏览器/前端调用正常。

**根因**：Windows `cmd` 命令行参数默认按 **GBK** 传给 curl，中文 JSON 字节与 JSON/UTF-8 期望不符，服务端解析失败。

**修复**：用 Python 脚本（`requests` / `httpx`）测试接口，显式 `data=json.dumps(..., ensure_ascii=False).encode('utf-8')`；避免用 curl 命令行直接传中文。纯 ASCII JSON 不受影响。

### 图表契约：`y` 字段可能是数组；注册表 `params` 缺字段导致前端不生成下拉

**现象**：① 某些图表类型（瀑布/漏斗/散点/气泡/直方/热力图/分面）传 `y` 为数组时后端报错或索引错位；② 前端某图表类型缺某个字段下拉（如热力图没有 `x` 下拉）。

**根因**：① 后端取 `y` 时假设它是单个值，未兼容 `y` 为数组（前端统一把字段映射成数组，这是**必现**的契约不一致）；② 图表类型注册表（`base.py` 的 `params`）声明了哪些字段，前端据此生成下拉，注册表漏声明某字段 → 前端不生成。

**修复**：
- 契约约定：`data` 的字段值统一可为「单值或数组」，后端按字段语义取值（若该图表支持多系列/分组，取数组首元素或按数组展开），务必用**批量契约回归**覆盖所有图表类型。
- 注册表 `params` 与前端下拉**一一对应**：新增字段必须同时更新注册表与前端，靠 `chart_smoke.py` 之类契约回归断言每个类型的字段下拉都存在。

### 契约回归：新增/修改图表类型后前端与后端契约漂移

**现象**：后端新增了一个图表类型，前端下拉能看到但渲染报错；或前端渲染正常但后端 API 拒绝该 `chart_type`。

**根因**：图表类型 = 注册表（后端可渲染清单）+ 前端下拉 + 契约断言，三处各自维护，改动只改一处。

**修复**：用契约回归脚本（如 `viz-excel/scripts/chart_smoke.py`）**批量遍历注册表中每个 `chart_type`**，构造最小合法数据 + 配置，逐一断言 HTTP 200 且 `format`/`content` 存在；断言前端下拉选项与注册表 keys 一致。每次改引擎/注册表后必跑。

## 六、清单（manifest）与功能区：改版后加载项消失

### 修改 manifest 后 Excel 加载项消失（"修改前能装，改后不能装"）

**现象**：Ribbon 功能区升级后重新侧载，Excel「我的加载项」里加载项消失；cmd 侧载日志（证书/注册表/服务/health 200/启动宿主）全部正常。

**根因**（三个独立问题叠加）：
1. **清单 `id` 属性含中文**（如 `Theme_商业周刊1`）：Office 清单 id 只允许字母/数字/下划线，含中文导致 Excel 解析失败、直接丢弃该加载项。
2. **`OfficeTab` 内放 `<Label>`**：V1_0 的 `OfficeTab` 只接受 `<Group>`，放 `<Label>` 触发 XML Schema 错误。
3. **`Menu` 的 `<Item>` 缺 `<Supertip>`**：元素顺序必须是 `Label → Supertip → Action`，缺 Supertip 报 Schema 错误。
4. **`office-addin-manifest validate` 的远程 acceptance 对 V1_1 清单有兼容误报**：V1_1+CustomTab 报「ID 无法解析 / 类型无法识别 / 包不匹配」3 个错误；但用**最小 V1_1+CustomTab 清单**（合法 GUID、标准结构）实测同样报这 3 个错误——证明是该工具/远程服务不识别 V1_1 的兼容问题，**与清单内容无关**。**V1_1+CustomTab 是官方标准方案**（Yo Office 生成的 Excel 加载项默认即此结构，`CustomTab` 官方文档明确支持），本地 XML Schema 校验通过即结构合法，**以 Excel 真机加载为最终标准**。

**修复**：
- 所有清单 id 改为纯英文（字母/数字/下划线）。
- 用 **V1_1 + `CustomTab` 独立选项卡**（对标 EasyShu 独立功能区）：`<CustomTab id="...">` 内 `<Label>` + 多个 `<Group>`；加载项**限定一个自定义选项卡**（官方限制）。
- 每个 `Menu` 的 `Item` 补全 `Supertip`（Label → Supertip → Action 顺序）。
- 判断依据：`office-addin-manifest validate` 的**本地 XML Schema 校验**（无 `XML Schema Error` 即结构合法）；远程 acceptance 3 错是 V1_1 兼容误报，不阻塞；**最终以 Excel 真机能否加载为准**。

### 后端进程半死占端口，任务窗格加载失败（端口清理）

**现象**：manifest 已有效、注册表已写入，Excel 也能识别加载项，但任务窗格空白/连接失败；`netstat` 显示端口在 `LISTENING`，但 `curl https://127.0.0.1:<port>/api/health` 连接超时（TCP 通、TLS 握手无响应）。

**根因**：上一轮启动的后端进程（常以管理员权限运行）已处于半死状态却仍占用端口；新后端绑定失败（Errno 10048）；且该进程为管理员权限，普通会话 `taskkill` 被「拒绝访问」无法终止。

**修复**：启动脚本（`.bat`）在启动前增加**端口清理**逻辑——`netstat -ano | findstr "LISTENING" | findstr ":<port> "`（`tokens=5` 取 PID）逐条 `taskkill /PID <pid> /F`，以管理员运行时即可清理旧的半死进程，再启动新后端。注意 `findstr ":3141 "` 带尾空格避免误匹配 `31410` 等端口。

### 后端服务完全退出（无监听），任务窗格报「加载失败，请确保网络连接」（2026-10-16，Word-Add-in-MarkdownConversion）

**现象**：与上一条互补的另一面——manifest 已生效（功能区按钮出现、任务窗格标题正常），但任务窗格黄条报「无法加载该加载项。请确保你具有网络和/或 Internet 连接。一旦恢复联机，请单击‘重试’」。

**诊断（与半死条目的区分）**：`netstat -ano | findstr ":<port>"` **无 LISTENING 行**，`curl -sk https://127.0.0.1:<port>/Home.html` 返回 `000`（连接被拒）——即端口上根本没有进程，而非进程半死。先做这一步再去查证书/环回，避免误诊方向。

**根因（agent 调试场景特有）**：AI agent 用“后台任务”方式启动后端服务，进程绑定在 agent 会话上；会话结束/回收时子进程被一并终止，服务悄悄死掉。表象（网络错误）极易被误判为证书、环回豁免或 manifest 问题。

**修复（两级）**：
1. **重启服务**即恢复；
2. **根治 agent 场景**：改用分离进程启动，使服务不绑定会话——`subprocess.Popen([python, "src/main.py"], cwd=项目根, creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW, stdout=log, stderr=subprocess.STDOUT)`，父进程退出后服务继续存活；日志重定向到项目根 `server.log` 便于事后排查。

**防复发**：① 任务窗格报网络错误，第一反应查端口监听（死/半死/被占三分法），证书与环回豁免放最后；② 长期调试用分离启动而非会话绑定后台任务；③ 用户侧启停一律走 `启动.bat`/`卸载.bat`（启动脚本已含端口清理，重复双击不会因端口被占而失败）。

## 七、Ribbon 命令（CustomTab/独立选项卡）不显示的排查清单

**现象**：加载项能注册、任务窗格能打开，但独立选项卡 / 功能区按钮完全不显示。

**逐项排查（按可能性排序）：**

1. **Excel 进程复用（最高频）**：manifest 更新后，若 Excel 已在运行，新启动的 `EXCEL.EXE`（`subprocess.Popen` / 双击）会**附加到现有进程**，内存里仍是旧清单，Ribbon 命令不刷新。判断：先完全退出所有 Excel 窗口（含任务栏图标右键退出）再重跑启动脚本；或启动脚本内用 `tasklist /FI "IMAGENAME eq EXCEL.EXE"` 检测并提示关闭后 `pause` 等待。

2. **office.js 依赖**：Ribbon **按钮的显示**是宿主解析 manifest 直接渲染，**不依赖 office.js**；但 **ExecuteFunction 按钮点击**依赖 FunctionFile 里的 office.js。若 `appsforoffice.microsoft.com` CDN 不可访问（中国网络常见），任务窗格仍能显示静态 UI（ShowTaskpane 是声明式、不需要 JS），但 ExecuteFunction 命令静默失效、命令可能不渲染。**修复：把 office.js 下载到 `webroot/lib/office.js`，HTML 用相对路径 `lib/office.js` 引用**（后端 `StaticFiles` 挂载整个 webroot 即自动服务）。

3. **清单 id 与元素**：id 含中文 → Excel 直接丢弃清单；`Menu` 的 `Item` 缺 `Supertip`（顺序 Label→Supertip→Action）→ schema 错误。均须修复后再验证。

4. **V1_1 vs V1_0**：V1_1+CustomTab 是官方标准（Yo Office 默认）；`office-addin-manifest validate` 远程 acceptance 对 V1_1 有兼容误报（最小清单同报），**以本地 XML Schema 校验（无 XML Schema Error）+ Excel 真机为准**。

5. **V1_0+OfficeTab TabHome 只显示第一组**：把多组塞进内置「开始」选项卡会被 Excel 按空间/溢出裁剪，不成体系；需要「丰富成体系功能区」应改用 V1_1+CustomTab 独立选项卡。

## 八、V1_1 + CustomTab 独立选项卡在本机不渲染（最终结论）

**现象**：任务窗格正常（加载项激活、taskpane.html 被导航），但 VersionOverrides 命令部分完全不生效——
无独立「VizExcel」选项卡，FunctionFile（commands.html）**从未被请求**，AppCommands/RibbonCache 无命令缓存。

**排错过程（详见 `docs/ribbon-debugging.md` 调研报告）**：
1. **UIA 枚举选项卡**（`scripts/probe_ribbon.py`）：确认真实 Tab 列表，无独立 VizExcel。
2. **WEF\Manifests 缓存**：Excel 优先读 `%LOCALAPPDATA%\Microsoft\Office\16.0\WEF\{...}\Manifests\{guid}_*`
   缓存清单而非注册表指向的清单——改清单必须**同步覆盖该缓存**（或依赖重跑启动.bat 的重新注册）。
3. **最小 V1_1 清单（1 组 2 按钮）也不显示** → 排除清单内容/数量/Id 问题（新旧 Id 均不显示）。
4. **已排除**：清单中文 id、Item 缺 Supertip、office.js CDN、WebView2 缺失、清单编码/BOM、清单结构（与 Yo Office 模板一致、XSD 通过）、Office 版本（O365ProPlusRetail 完全支持命令）。

**结论与决策**：V1_1+CustomTab 在本机 Excel 不渲染（宿主内部原因，疑似 VersionOverrides 解析问题，
OfficeAddins.log 在本机未生成无法进一步确认）。**V1_0 + OfficeTab TabHome 命令可解析**（用户曾见第一组按钮），
但 7 组 28 按钮会被「开始」选项卡空间/数量限制折叠。**采用方案：V1_0 + TabHome + 菜单化**
（`scripts/menuify_manifest.py` 把 4 个图表组收进下拉 Menu，顶层命令压到 10 个 < 20 建议值），
在「开始」选项卡下完整成体系显示。若未来坚持独立选项卡，可尝试统一清单（JSON）或 Yo Office 脚手架对照。

## 九、官方 add-in-commands 文档核对结论（2026-08 研读）

**依据**：《加载项命令》（learn.microsoft.com/zh-cn/office/dev/add-ins/design/add-in-commands）、
《使用仅外接程序清单创建外接程序命令》（learn.microsoft.com/zh-cn/office/dev/add-ins/develop/create-addin-commands）。

**官方要点与我们的落地**：
1. **命令类型**：任务窗格命令（ShowTaskpane）+ 函数命令（ExecuteFunction）。两者我们都用了 ✓。
2. **命令位置**：内置选项卡（OfficeTab）或自定义选项卡（CustomTab）；「加载项只能有一个自定义核心选项卡」；「功能区拥挤时命令显示在溢出菜单」。
3. **功能区建议限制**：每选项卡 ≤6 组、每组 ≤7 命令、总 ≤70 命令；>6 个顶级命令建议放自定义选项卡，<6 个放「开始」选项卡。
   → 我们按 **6 组**（V1_0 TabHome 菜单化）落地，顶层命令 10、总命令 46（10 顶层 + 36 Item）。
4. **Control/Menu 结构**：Button id ≤125 字符；Menu 仅支持一层子项；Item 需 Label+Supertip+Icon+Action；Action 只能 ExecuteFunction/ShowTaskpane。全部符合 ✓。
5. **函数命令代码**：`Office.actions.associate` 的 actionId 必须匹配 manifest 的 FunctionName（我们 40/40）；
   **必须实现 `event.completed`**，否则函数不会运行（见下方待办）。
6. **FunctionFile**：只能链接 HTML（不能直接 JS/TS）；命令逻辑运行前必须初始化 Office.js ✓。
7. **调试命令的官方方法：在 Office 网页版中运行**（桌面版受限）——后续如需深度调试命令，用网页版。

**本机硬性结论**：
- **CustomTab（V1_0 或 V1_1）在本机 Excel 均不渲染**（UIA 无 Tab、无命令缓存；V1_0/V1_1/最小清单/新旧 Id 反复验证）。
  官方 create-addin-commands 示例为 V1_0+CustomTab+Label，但本机 Excel 实际不渲染——属宿主环境限制。
- **仅 V1_0 + OfficeTab TabHome 可解析命令**（用户曾见「开始」选项卡下第一组）。
- **`commands.html`（FunctionFile）只在 ExecuteFunction 按钮被点击时加载**——启动时不请求 ≠ 命令未解析，
  不能用「无 commands.html 请求」推断命令未渲染（早期推断有误）。

**最终方案**：V1_0 + OfficeTab TabHome + **6 组菜单化**（`menuify_manifest.py` + `merge_multi_to_tools.py`）：
入口(2) + 经典图表(Menu 6) + 部分与整体(Menu 3) + 分布与统计(Menu 6) + 交互图表(Menu 7) +
辅助(小多图/导出/插入 + 主题 Menu 14)。顶层 10 控件，在「开始」选项卡成体系显示。

**待办**：核查 commands.js 各 ExecuteFunction 处理函数是否实现 `event.completed`（官方硬性要求）。

## 十、Office.js 未就绪：本地化 office.js 缺附属文件（命令不渲染的总根因）

**现象**：任务窗格报「Office.js 未就绪」（app.js 中 `if (!Office.context)` 触发）；Ribbon 命令（含
CustomTab、各分组）全部不渲染；但 taskpane.html 被导航、页面静态资源 200。

**根因**：`appsforoffice.microsoft.com/lib/1/hosted/office.js` **不是自包含单文件**——运行时按需动态加载
附属脚本：`office_strings.js`（按 locale，如 `en-us/office_strings.js`）、`microsoftajax.js`
（//ajax.aspnetcdn.com）、`o15apptofilemappingtable.js`、host 特定文件、telemetry 等。
**只把主 office.js 下载到本地（webroot/lib/office.js）并用相对路径引用，附属文件从相对路径加载 → 404 →
office.js 初始化失败 → `Office.initialize`/`onReady` 不执行 → `Office.context` 不存在 → 「未就绪」；
同时 Excel 因 FunctionFile 的 office.js 未就绪而判定加载项命令不可用，导致整个 VersionOverrides
命令集（含 CustomTab 独立选项卡）不渲染。**

**关键证据**：使用 CDN office.js 时（如 2026-08-28 14:35）命令正常显示（用户见到第一组按钮）；
本地化单文件后（14:42）出现「未就绪」+ 命令全不渲染（含 V1_1 CustomTab）——时间线吻合，本地化是转折点。

**修复**：恢复 `<script src="https://appsforoffice.microsoft.com/lib/1/hosted/office.js">`（CDN 完整版）。
若必须离线，需完整镜像 hosted 目录的**全部**附属文件（office_strings/locale/microsoftajax/host 等），
仅主文件不够。

**教训**：① 判定"命令未渲染"前必须先确认 office.js 已就绪（任务窗格无「未就绪」）；
② 本地化第三方 SDK 前需确认其运行时依赖（是否有动态加载的附属文件）；
③ CustomTab（V1_1）此前被判"本机不渲染"，实为 office.js 未就绪的连带现象——office.js 就绪后应复测。

## 十一、真根因：WEF\Developer 注册的命令必须由 sideload xlsx 容器启动才渲染（2026-08-28 会话9）

**现象**：office.js 已就绪、manifest 完全合法（`office-addin-manifest validate` → "The manifest is valid."）、
清单已同步 LOCALAPPDATA + WEF 缓存、Excel 正常重启后，Ribbon 命令仍不显示；但任务窗格正常加载
（后端日志有 taskpane.html/app.js/api 请求）。COM 加载项（EasyShu/Choice）始终正常。

**对照实验链**（全部经 PrintWindow 截图 + 视觉识别 / UIA 枚举验证）：
| 启动方式 | VizExcel(CustomTab) | MiniTab(CustomTab) | MiniTab(OfficeTab) |
|---------|---------------------|--------------------|--------------------|
| Popen 普通启动 EXCEL.EXE | 不显示 | 不显示 | 不显示 |
| COM 连接启动 | 不显示 | - | - |
| office-addin-debugging sideload 容器启动 | **完整 6 组渲染 + 独立选项卡** | - | - |

**真根因**：`HKCU\Software\Microsoft\Office\16.0\WEF\Developer` 注册的 Web Add-in 命令**不会在普通
启动 EXCEL.EXE 时注册**；**必须通过 sideload xlsx 容器触发**——`office-addin-debugging start manifest.xml desktop`
会生成 `C:\tmp\Excel add-in <Id>.xlsx` 并用它启动 Excel，加载项命令才注册并渲染。
（会话 8/10 曾把"不渲染"归因于 CustomTab 不支持 / office.js 未就绪——均为**必要但非充分**条件，真根因是启动方式。）

**成功证据**（office-addin-debugging sideload 启动，PID 25176）：
- UIA 枚举 14 个 TabItem，含**独立 `VizExcel` 选项卡**（depth=8，与 EasyShu/Choice/xlwings 同级）→ CustomTab 渲染成功。
- 视觉识别完整功能区：VizExcel 组（打开面板/读取选区）+ 4 下拉菜单（经典图表/部分与整体/分布与统计/交互图表）
  + 多图神器 + 辅助组（导出PNG/插入Excel/主题下拉）→ 6 组菜单化全部注册。
- **关键坑**：窗口 1286px 宽、13 个选项卡时，VizExcel 被挤到可视区外，PrintWindow 截图看不到 → 误判"未渲染"。
  必须用 UIA 枚举 TabItem（不依赖视觉位置）或滚动/选中选项卡后再截图。

**自动化验证突破**：`scripts/capture_excel.py`（ctypes PrintWindow + PW_RENDERFULLCONTENT=2）可绕过前台遮挡
（WorkBuddy）截取 Excel 窗口 → S7 的 Ribbon 渲染验证可全自动化，不再依赖人工肉眼确认。

**清单合法性三处修复**（对照官方 schema，均通过本地校验）：
1. TaskPane 顶层 `VersionOverrides` 只能用 `VersionOverridesV1_0`（V1_1 须嵌套在 V1_0 内）——原清单顶层 V1_1 无效。
2. V1_0 需要首个子元素 `<Description resid="..." />`。
3. `CustomTab` 子元素顺序：`Group/OfficeGroup` 在前、`Label` 在后（MS-OWEMXML 2.2.189）；原清单 Label 在 Group 前。

**P0-P2 已落实**：启动流程已改为 sideload 容器方式——`assets/installer.py` 的 `launch_host()` 内置
`create_sideload_container()` 并用容器启动宿主（启动.bat → src/main.py → launch_host() 链路贯通）。
**剩余可选项**：验证 `WEF\Manifests` 正式侧载是否普通启动即可加载命令（正式交付前可选验证）。

**后续变更（2026-08-29 会话14）**：sideload 容器方式在真机验证中暴露根本缺陷——容器 webextension.xml 用 `store="developer"`，Office 判定其为「开发过程中插入的加载项」，**仅在 VS 调试会话中才可用**；直接打开容器（无调试会话）报「此加载项不再可用: 仅在 Visual Studio 中调试才可用」。因此正式部署已转向 **TrustedCatalog 受信任网络共享目录**（见第十三章）：`launch_host()` 改为普通启动宿主 + 用户手动「共享文件夹」添加一次后常驻，sideload 容器仅保留作开发调试备选。`WEF\Manifests` 正式侧载验证已不再需要（TrustedCatalog 已覆盖交付路径）。

## 任务窗格 UI 重叠/重影 —— 旧 CSS 缓存坑（2026-08-29，v10 会话 18）

**现象**：用户反馈任务窗格「选择图表类型」按钮与「配置字段与样式」区重叠、重影，预览区被遮挡、滚动失效；但本地 Edge 实测同一代码布局完全正常（按钮两列规整、分区边界清晰）。

**诊断**：先本地起服务，用 Edge headless `--screenshot` 渲染 `webroot/taskpane.html` 与 `test-layout.html`（后者 mock office.js 让图表按钮真实渲染）截图 + 视觉识别 → 布局无重叠。证明**服务器端代码正确，用户侧是 WebView2 旧缓存**（旧版 `#panel-types{max-height:170px}` 无 overflow 会精确产生"内容溢出覆盖下方配置区"的重叠）。

**根因**：Starlette StaticFiles 基于 ETag/Last-Modified 做条件缓存，WebView2 在某些场景会复用旧资源；URL 未变时不强制拉新。

**修复（三层保险）**：
1. **资源引用加版本号**：`taskpane.html` 的 `css/app.css?v=18`、`js/app.js?v=18`；`commands.html` 的 `js/commands.js?v=18`。URL 一变必拉新。
2. **后端禁用静态缓存**：`app.py` 加 `NoCacheStaticMiddleware`（纯 ASGI，非 `@app.middleware`——**FastHTML 无该装饰器，须用 `app.add_middleware`**），对 `/css/`、`/js/`、`/assets/` 返回 `Cache-Control: no-cache, no-store, must-revalidate`。
3. **顺手修复**：Edge 实测发现的「模板名称」行在 form-grid 中错位 → `.template-row{grid-column:1/-1;display:flex;flex-wrap:wrap}` 占满整行。

**验证**：curl 确认 css/js/assets 均返回 no-cache 头；Edge headless 重渲染确认模板行不再错位、整体无重叠；契约回归 70/70 无回归。

**经验**：改 CSS/JS 后"本地看起来没问题但用户仍报错"时，优先怀疑 WebView 缓存——直接加版本号 + 后端 no-cache，比反复改样式更有效；验证布局用 `Edge --headless --screenshot` 最直观，且要让图表按钮真实渲染（mock Office.js 或直接 mock 数据）再判断。

## 交互图按钮点击无反应 + 地图渲染失败（2026-08-29，v10 会话 18 续）

**现象**：用户反馈「交互图表」选项卡下的功能按钮点击后没有显示图表，很多图表类型无法使用；随机测试静态图正常、交互图无反应。

**诊断与三个根因**：

1. **任务窗格已打开时，Ribbon 交互图命令无法通知已打开的任务窗格**（主根因）：
   - commands.js 的 `openInteractive()` 只 `setPending(type)` + `showAsTaskpane()`；而 app.js 只在 `Office.onReady` 时**读取一次** `pendingChartType`。
   - 任务窗格已打开时 `showAsTaskpane` 只是聚焦不重载 → pending 永远不被消费 → 交互图"点了没反应"。静态图（mpl 直接插 Excel）不依赖此链路，所以正常。
   - **修复**：app.js 抽出 `handlePending(pendingType)` + 新增 `watchPending()` **每 500ms 轮询** `document.settings.get("pendingChartType")`，变化即处理（Office Settings 事件跨页面不可靠，用轮询兜底）。

2. **地图 `map=""` 导致 echarts 渲染报 `Cannot read properties of undefined (reading 'regions')`**：
   - 前端 `collectConfig` 从 `#cfg-map` 下拉取 map 值，下拉为空/未初始化时 `config.map=""`；后端 `config.get("map","china")` 因 **key 存在（值为空串）不返回默认值** → series.map="" → echarts 用空地图名渲染报 regions undefined。
   - **修复（双保险）**：后端 `map_name = config.get("map") or "china"`；前端 `config.map = $("cfg-map").value || "china"`。

3. **`mapPromises` TDZ 时序**：`let mapPromises` 声明在文件中部，若在任何函数调用 ensureMapRegistered 时该声明尚未执行（如测试 mock 同步回调 onReady 暴露）→ `Cannot access 'mapPromises' before initialization`。
   - **修复**：声明移到 app.js **文件顶部**（在一切函数定义之前）。

**验证（端到端自动化）**：Edge headless 加载 mock 页（`webroot/test-pending.html`，mock office.js + Excel.run + echarts 5.5.1），1.5s 后写入 pendingChartType 模拟 Ribbon 点击 → 轮询感知 → 自动切换类型 + 读取数据 + 渲染；`_verify_pending_all.py` 遍历 **19 种交互图全部 PASS**（active chip = 目标类型 + status=图表已生成 + echarts 实例存在）。契约回归 70/70 无回归。

**经验**：Ribbon ExecuteFunction 与任务窗格**不共享 DOM**，只能靠 document.settings 通信；任务窗格必须在 onReady 之外**持续感知 settings 变化**（轮询最稳）；后端对「key 存在但为空串」的默认值要用 `get(k) or default` 而非 `get(k, default)`。

> ⚠️ 2026-08-29（v11）修订：上述「settings 轮询方案」在真实环境仍失败，真根因是 **`document.settings.setAsync` 不是官方 API**（见下一节）。最终修复改为**后端 HTTP 命令队列**，彻底放弃 settings 作为 Ribbon→任务窗格的命令通道。

## 交互图命令真根因：Office.Settings 无 setAsync（2026-08-29，v11 会话 18 续 2）

**现象**：mock 环境 `_verify_pending_all.py` 19/19 全 PASS，但用户在真实 Excel 里点击「交互图表」Ribbon 按钮仍然无反应（第 2 次反馈）。静态图正常，交互图/读取数据/主题/数据整理/大屏/导出HTML 全挂。

**真根因（官方 API 核对 + 真实环境日志双重确认）**：

1. **`Office.context.document.settings.setAsync` 不存在**（决定性根因）：
   - 微软官方 `Office.Settings` 接口方法只有 `addHandlerAsync / get / refreshAsync / remove / removeHandlerAsync / saveAsync / set`，**没有 `setAsync`**（已在官方 API 参考文档核验）。
   - commands.js 的 `setPending()` / `setTheme()` 调用 `settings.setAsync(...)` → 真实 FunctionFile 中抛 `TypeError: settings.setAsync is not a function` → 所有依赖 pending 通信的命令全部失败。
   - **mock-office-full.js 错误地给 settings 实现了 `setAsync`**，导致 mock 19/19 全 PASS，掩盖了真实 API 差异——这是 mock 与真实环境分叉的直接原因。
2. **`Office.addin.showAsTaskpane()` 需共享运行时（shared runtime）**：官方文档明确该方法要求加载项配置共享运行时；manifest 未配 `<Runtimes>` 时不可靠。
3. **跨实例 settings 不实时同步**：FunctionFile 与任务窗格是两个独立 Office.js 实例，settings 各自缓存快照，需 `refreshAsync` 才能看到对方写入；`showAsTaskpane()` 也不重载已打开的窗格。

**修复（v11：命令传递改为后端 HTTP 队列，彻底绕开 Office settings 脆弱机制）**：

1. `src/app.py` 新增 `/api/pending`（GET 读 / POST 写 / DELETE 清，进程内内存 + 线程锁）。
2. `commands.js`：`setPending(type)` 改为 `fetch POST /api/pending`；`setTheme` 改官方 `settings.set + saveAsync`；`showAsTaskpane` 包 `try/catch` 尽力而为（`showTaskpaneBestEffort`），不再因不可用而阻断命令。
3. `app.js`：新增 `consumePending()`（GET + DELETE）；onReady 先消费一次，`watchPending` 每 500ms 轮询后端队列。
4. `test-pending.html` 模拟 Ribbon 写入改为 `POST /api/pending`（与 commands.js 同通道）。

**验证（真实环境 + mock 双轨）**：
- 真实 Excel sideload 环境，服务访问日志完整链路：`POST /api/pending`（模拟 Ribbon 点击）→ 任务窗格 `GET` 读到 → `DELETE` 消费 → `POST /api/chart 200` 渲染成功。
- `_verify_pending_v11.py` 遍历 19 种交互图，Edge headless + mock + 真实后端 **19/19 PASS**（status=图表已生成、echarts 实例存在、无 JS 异常）。
- 契约回归 70/70、smoke_test、validate_manifest、verify_office_host 全部通过。

**经验（重要）**：
1. **mock 必须如实反映真实 API**——给 mock 添加官方不存在的 `setAsync` 是本次最大的反面教材，直接掩盖了真根因。写 mock 前先核对官方 API 文档。
2. Ribbon FunctionFile 与任务窗格是**两个独立 Office.js 实例**，跨实例通信优先用**后端共享状态（HTTP 队列）**，不要依赖 `document.settings`（无 setAsync + 跨实例不同步 + 需 refreshAsync）。
3. 需要用到 `Office.addin.showAsTaskpane/hide` 时，manifest 必须配置**共享运行时（`<Runtimes>` + VersionOverridesV1_1）**；否则用 try/catch 尽力而为，不阻断主流程。

## echarts 交互图无法插入 Excel + Ribbon 命令应自动插入（2026-08-29，v11 会话 18 续 3）

**现象**：任务窗格中交互图正常渲染，但不像静态图那样插入 Excel；用户需求：任务窗格内手动执行不自动插入（保留「插入到 Excel」按钮），但**功能区（Ribbon）执行的命令应自动插入 Excel**。

**根因**：后端 echarts 引擎返回 `{format:'html', content:<echarts option>}`，**没有 png_base64**（mpl 引擎有 png_base64）→ 前端「插入到 Excel」按钮因缺 `res.png_base64` 对交互图失效；Ribbon 交互图命令（openInteractive）只是把类型传给任务窗格渲染，从无自动插入逻辑。

**修复（v11 前端为主）**：
1. **区分命令来源**：`app.js` 新增 `autoInsertPending` 标志——`handlePending`（Ribbon 命令队列触发）置 true；任务窗格手动点「渲染图表」不置。
2. **补齐 echarts 的 PNG**：`renderResult` 渲染完成后调 `finalizePng(res)`——echarts 用 `echartsInstance.getDataURL({type:'png', pixelRatio:2, backgroundColor:'#fff'})` 转 PNG base64 存入 `res.png_base64`（补全后「插入到 Excel」按钮对交互图也可用）。
3. **自动插入**：`finalizePng` 发现 `autoInsertPending` 则调 `insertImageToSheet()`（抽出共用，含 `ws.shapes.addImage`）；任务窗格「插入到 Excel」按钮复用同一函数。
4. **getDataURL 时序重试**：真实 WebView2 中 echarts canvas 绘制（尤其地图 geojson 异步加载）可能慢于固定延时，`finalizePng` 对取 PNG 做**最多 5 次、间隔 300ms 重试**（空/过短 base64 视为未绘制完成）。

**验证**：
- mock+真实后端 `_verify_pending_v11.py` **19/19 PASS**：status=「已按功能区命令自动插入图表到 Excel」+ `shapes.addImage` 被调用（mock 计数器 inserted=1）。
- **真实 Excel 环境探针日志**：`finalize-b64 len=15292` → `insert-start` → `excel-run-enter` → `excel-run-done addImage-ok` → `insert-ok`——shapes.addImage 在真实 Excel 中执行成功（探针为临时诊断，已验证后移除）。

**经验**：
1. echarts（format=html）后端不产 PNG，前端必须用 `getDataURL()` 补 base64 才能回写 Excel。
2. Ribbon 命令与任务窗格手动执行要**用标志区分行为**（自动插入 vs 手动插入）。
3. echarts `getDataURL` 不能假设固定延时后就绪，必须**带重试**（真实 WebView2 渲染时序不可控）。
4. `PrintWindow`/`capture_excel.py` **不渲染 shape 图层与 WebView2 任务窗格**，截图看不到插入的图片不代表插入失败；确认真实插入要以 Office 客户端 API 的成功回调或探针日志为准。

## PCA 双标图在共线（低秩）数据下渲染崩溃（2026-08-29，P12 会话 21）

**现象**：`pca_biplot`（PCA 双标图）对列间完全线性相关的数据（如 mock 的 `[组1,1,2,3,4,5]…[组4,7,8,9,10,11]`，5 个数值列等差递增、协方差矩阵秩=1）渲染时抛 `TypeError: _set_transform(): incompatible function arguments`，且 delta 参数是 ~2e20 的异常巨大整数；非共线数据正常。

**根因（两层）**：
1. 共线（低秩）数据下协方差矩阵**只有一个主成分方差有效**（其余特征值≈0），`np.linalg.eigh` 对退化矩阵的特征向量数值不稳定；
2. PC2 方差≈0 → matplotlib 自动缩放让数据→像素映射因子**极大**（轴范围极小），载荷文本/箭头坐标转像素后**溢出 FT2Font**，`_set_transform` 崩溃。`tight_layout` 同时报 "bottom and top margins cannot be made large enough"。

**修复（mpl_engine._pca_biplot，v13）**：
1. **协方差矩阵加 jitter 正则**：`cov = cov + np.eye(k) * max(|cov|.max(), 1e-12) * 1e-9`，保证低秩时特征分解数值稳定（不改变主成分方向）。
2. **显式对称轴范围**：`lim = max(|pc1|.max(), |pc2|.max(), 1e-9) * 1.18; ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)`——阻止 matplotlib 在 PC2≈0 时把轴压到极小范围，保证像素坐标有界。

**验证**：非共线 4 行 / 共线 4 行 / 共线 8 行三例全通过（svg 正常生成，无崩溃）；契约回归 86/86 + mock 渲染 6/6 全绿。

**经验**：
1. matplotlib 报 `_set_transform`/`FT2Font` 类错误，先查**是否有坐标被压到极小数据范围**导致像素映射溢出，而非只查数据本身是否 NaN。
2. 特征分解（PCA/PCA 类）对**列间共线（秩 1）**数据必须加 jitter，否则特征向量数值不稳；真实用户选中重复/高度相关列同样会触发。
3. 绘图前**显式设定坐标轴范围**是防止自动缩放病理情形的通用手段（数值量级差 >1e15 时尤其必要）。

## 十二、sideload 容器（store=developer）仅 VS 调试会话可用，普通打开报「此加载项不再可用」（2026-08-29 会话14）

> **⚠ 纠偏（2026-08-30 会话25 真机推翻）**：本章与第十三章的「仅 VS 调试可用 / 必须复用 Wef 目录」结论**已被推翻**。真机铁证：WEF\Developer + sideload 容器**就是官方正确部署机制**，普通打开即可渲染（见第十四章）。当时「命令不渲染」的真根因是 **manifest 的 Label 资源误放 `bt:LongStrings`**（Office 拒绝解析命令集），与 sideload 机制无关；本章对 `store="developer"` 机制的理解被表面现象误导。仅保留「新建 TrustedCatalog 条目会清空整键殃及其他加载项」这一教训仍有效（见下）。

**现象**：用 sideload 容器（`xl/webextensions/webextension.xml` 内 `<we:reference store="developer" storeType="Registry" />`，office-addin-debugging 同款结构）启动 Excel，任务窗格报红底错误：
「此加载项不再可用: 在开发过程中插入的加载项仅在 Visual Studio 中调试才可用」，功能区无 VizExcel 选项卡。

**根因**：Office 对 `store="developer"` 的 Web Add-in **仅在带调试会话的场景**（Visual Studio / office-addin-debugging）才允许运行。直接双击容器、或 `Popen([excel, 容器.xlsx])` 属于普通打开（无调试会话）→ Office 判定该加载项「仅在 VS 中调试才可用」而拒绝。**这正是技能 S6 原方案（sideload 容器启动宿主）的根本缺陷**：容器方案只在开发调试下成立，不能作为日常使用/交付方式。

**对照实验（本机真机）**：

| 启动方式 | 结果 |
|---------|------|
| 普通启动 EXCEL.EXE（仅 WEF\Developer，无容器） | 任务窗格可加载但 **Ribbon 命令不渲染**（probe_ribbon → `RESULT: NO_VIZEXCEL`） |
| sideload 容器启动（store=developer） | Ribbon 命令渲染，但普通打开报「仅在 VS 中调试才可用」 |
| **TrustedCatalog 受信任共享目录（新建条目）** | **❌ 废弃：会触发 Office 清空整个 TrustedCatalogs 键，殃及用户其他加载项**（见第十三章） |
| **复用本机已有 Wef 目录（VizExcel.xml 平级放入）** | 当时误判为正式部署机制（**已被会话25推翻，见第十四章**） |

**当时结论（已过时）**：曾误判 WEF\Developer + sideload 容器只适合开发调试、普通打开不渲染，并把 Wef 目录方案当正式部署——**均被会话25真机推翻**（见第十四章：官方 sideload 容器普通打开即可渲染；当时的真根因是 manifest 的 Label 误放 LongStrings）。**唯一仍有效**：新建 TrustedCatalog 条目会清空整键殃及其他加载项。

## 十三、正式部署：复用本机已有 Wef 目录（2026-08-29 会话16 修订，推翻此前 UNC 方案）

> **⚠ 纠偏（2026-08-30 会话25 真机推翻）**：本章「复用 Wef 目录 = 正式部署机制」的结论**已被推翻**——它不是通用可行方案（需要与用户既有共享目录/信任设置强绑定，无法作为日常/交付路径）。**正确机制是官方 sideload**：WEF\Developer 注册表值 + 官方模板容器 + 容器启动宿主，普通打开即可渲染（见第十四章）。本章**唯一仍有效的教训**：**绝不新建 TrustedCatalog 注册表条目**——新条目会触发 Office 清空整个共享目录键，殃及用户其他加载项（excel-agent.xml 消失）。

**决定性实证（本机真机）**：**不要新建任何 TrustedCatalog 注册表条目**！当新建的 VizExcel 条目与用户既有 OpenExcel 条目 {42876FE3-B7D8-4AFB-8A1C-C9200F0E56A1} 并存时，Excel 启动后整个 `TrustedCatalogs` 键被 Office **清空为 0 条目**，「我的加载项」里 OpenExcel 消失——**这就是「把用户其他加载项也卸载了」的真相**（excel-agent.xml 从「我的加载项」消失；manifest 文件本身未被物理删除，注册表条目被整键清空）。此前第十四章会话推荐的「新建 TrustedCatalog UNC/file:// 条目」方案**必须废弃**。

**为什么会整键清空**：Office 启动时若发现 TrustedCatalogs 中存在它判定为无效/无法校验的条目（新增的 file:// 或 UNC 指向非预期目录、Url 格式不符其校验规则等），会清理整个共享目录注册表键，用户既有条目一并被删。**仅保留用户既有条目 {42876FE3}**（`Url=file://DESKTOP-06SMI5G/Users/.../Wef`，`Flags=0x1`）时，Excel 重启后**幸存**（对照实验确认）。

**正确部署机制（与用户已有加载项完全相同）**：
1. **不新建任何 TrustedCatalog 注册表条目**（绝不写 `HKCU\...\WEF\TrustedCatalogs`，避免殃及其他加载项）；
2. 把 `manifest.xml` 直接复制到本机已有 Wef 目录：`%LOCALAPPDATA%\Microsoft\Office\16.0\Wef\VizExcel.xml`，与用户既有 `excel-agent.xml` **平级**；
3. 用户既有共享目录条目 {42876FE3} 的 `Url` 指向该 Wef 目录，Office 扫描时**同时发现 OpenExcel 与 VizExcel**，**无需手动「共享文件夹」添加**。

**实现（viz-excel/src/installer.py）**：`configure_trusted_catalog()` 重写为「Wef 复用方案」：只复制 manifest 到 Wef 目录（VizExcel.xml），**绝不写注册表**；`launch_host()` 普通启动宿主。`main.py` 启动链注释同步。卸载时只删自己的 `VizExcel.xml`，绝不触碰 `excel-agent.xml`。

**用户验证方式**：重启 Excel（或新建工作簿）→「插入」→「加载项」→「我的加载项」→「高级…」→「共享文件夹」应**直接看到 VizExcel**（与 excel-agent.xml 平级，自动发现）。若仍不显示，检查 `TrustedCatalogs` 键是否只剩 {42876FE3}（若被其他进程重建出多个条目，会再次触发整键清空）。

## 十四、真根因：Label 资源误放 LongStrings 导致命令不渲染 + 官方 sideload 机制全解（2026-08-30 会话25）

> 本会话彻底修复「加载项之前能装、改版后不渲染」的回归，并厘清 sideload 机制。**本文档权威结论以此章为准**，第十二/十三章旧结论已被推翻。

### 14.1 真根因（决定性铁证）

**现象**：manifest 本地 schema 校验通过（`The manifest is valid.`）、WEF\Developer 注册正确、sideload 容器正确生成并用容器启动 Excel，但功能区**无 VizExcel 选项卡**（任务窗格正常加载）。

**根因**：P13/P14 新增图表（截断柱状图/截断条形图/堆积柱颜色引导）时，把它们的 `<bt:String id="..._Label">` 资源**误放进了 `bt:LongStrings` 段**。Office 的 manifest 解析器要求 **`Label` / `Supertip Title` 的 resid 必须在 `bt:ShortStrings`**，在 LongStrings 中找不到时**拒绝解析整个命令集** → 所有 Ribbon 命令（含 CustomTab 独立选项卡）不渲染。

**为什么本地 schema 校验发现不了**：`bt:ShortStrings` / `bt:LongStrings` 都允许任意 `bt:String` 元素，结构上合法；但 Office **运行时**按资源用途分区查找（Label→ShortStrings、长描述→LongStrings），分区错误只有运行时日志能暴露。这正是「改完必验只跑 schema 仍踩坑」的盲区。

### 14.2 决定性诊断：Office 运行时日志

**启用方法**（注册表）：
```
HKCU\Software\Microsoft\Office\16.0\WEF\Developer\RuntimeLogging  (默认值) = C:\tmp\vizexcel_runtime.log
```
重启 Excel 后日志持续写入。**命中文案**：
- `Add-in manifest parsing starting.` → 宿主开始解析 manifest；
- `Unexpected Resource Id specified for Label not found in ShortString resource table ... control id:Item_echarts_truncated resid:echarts_truncated_Label` → **Label 误放 LongStrings 的直接证据**；
- 无此错误但仍不渲染 → 再查 sideload 容器/启动方式（14.3）。

用完可删该键。本技能 `SKILL.md` S7 已固化此诊断指引。

### 14.3 官方 sideload 机制（正确部署路径）

| 环节 | 官方做法（office-addin-debugging / dev-settings 源码确认） |
|------|----------------------------------------------------------|
| 注册 | `HKCU\Software\Microsoft\Office\16.0\WEF\Developer` 下写**值**（值名=manifest `<Id>`，值=manifest **完整路径**）；16.0 与 15.0 都写 |
| 容器 | 官方模板 `ExcelWorkbookWithTaskPane.xlsx`，`xl/webextensions/webextension.xml` 内 `store="developer" storeType="Registry"` + manifest Id；文件名 `Excel add-in <Id>.xlsx` 放 `%TEMP%` |
| 启动 | 用容器文件打开宿主（等价 `open()`/ShellExecute），**普通启动 EXCEL.EXE 只加载任务窗格、不渲染命令** |
| 调试标志 | 可选：`WEF\Developer\{addinId}` 子键 `UseDirectDebugger=1`（Direct）/ `UseWebDebugger=1`（Proxy），属开发调试；**修复 Label 后普通打开即可渲染，无需该标志** |

**对照实验（本机真机，2026-08-30）**：

| 状态 | 结果 |
|------|------|
| Label 误放 LongStrings + sideload 容器 | 命令不渲染，运行时日志报 Label not found in ShortString |
| **Label 移回 ShortStrings + sideload 容器** | **UIA 枚举 14 个 TabItem 含独立 VizExcel 选项卡（passed=true），截图 8 组命令全部渲染，任务窗格正常** |

### 14.4 修复动作清单（防复发）

1. **manifest 资源表分区**：`Label`/`Title` 用 `_Label` 结尾放 `bt:ShortStrings`；`Description` 用 `_Desc` 结尾放 `bt:LongStrings`；新增图表后**先跑 `python scripts/validate_manifest.py`**（已内置资源表分区校验，能精确报出 Label 在 LongStrings）。
2. **运行时不渲染排查顺序**：① `validate_manifest.py` 资源表校验 → ② 官方 `office-addin-manifest validate` schema → ③ 运行时日志（14.2）→ ④ 确认 sideload 容器 + 容器启动宿主（14.3）→ ⑤ 清理 Excel 后全新启动（避免旧实例缓存）。
3. **绝不**新建 TrustedCatalog 注册表条目（殃及其他加载项，见第十三章遗留教训）。
4. **清理**：重启 Excel 前用 `uninstall.py --deep` 或手动关进程，避免旧 Excel 实例路由 sideload 容器。

### 14.5 兜底：CDP 附加调试器的边界（诚实说明）

本机 Office 构建不暴露加载项 WebView2 的独立 CDP 端口（`WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS` 三种注入全被忽略），因此 `verify_office_host.py` 的 CDP DOM 断言在本机标 `skipped`、`real_office_verified=false`——这是**正确、不误导**的结果，不是缺陷。命令渲染的真实验证以 `verify_ribbon.py`（UIA 枚举）为准。若确实需要 JS 级调试，用 VS Code + Microsoft Debugger for Edge 附加任务窗格 WebView2 实例。

## 十五、真机验证发现：manifest resid id 超长（>32）导致命令集不渲染 + 校验盲区（2026-08-30 会话31）

### 15.1 现象

- 用官方 sideload 容器启动 Excel：任务窗格正常加载（后端日志命中 `/taskpane.html` + `/api/pending` 轮询心跳），
  但 `verify_ribbon.py` UIA 枚举功能区 → **VizExcel 选项卡不出现**（列表里只有开始/插入/…/EasyShu/xlwings/Sheet1）。
- 项目内置 `validate_manifest.py` **passed=true**（resid 引用↔定义全匹配、资源表分区正确、CRLF 纯净）——
  说明它覆盖不到这个坑。

### 15.2 真根因（决定性证据）

- 官方 `office-addin-manifest validate manifest.xml` 报 **XML Schema Validation Error #1-#25**：
  `The 'id' attribute is invalid ... datatype '...officeappbasictypes/1.0:ImageReferenceId' -
  The actual length is greater than the MaxLength value.`
- 具体是 4 个图表类型的 12 个图标 resid id 超长：
  `Icon_chart_echarts_candlestick_16/32/80`（33）、`Icon_chart_echarts_stack_guide_16/32/80`（33）、
  `Icon_chart_echarts_circle_treemap_16/32/80`（36）、`Icon_chart_echarts_truncated_barh_16/32/80`（36）。
  `ImageReferenceId` 的 **MaxLength=32**，超长 → Excel 拒绝解析整个命令集 → CustomTab 不渲染（任务窗格不受影响）。

### 15.3 修复（脚本 `scripts/fix_long_resid.py`）

- 缩短 resid id 到 ≤32：`Icon_chart_echarts_candlestick_*`→`Icon_candlestick_*`、`Icon_chart_echarts_stack_guide_*`→`Icon_stack_guide_*`、
  `Icon_chart_echarts_circle_treemap_*`→`Icon_circle_treemap_*`、`Icon_chart_echarts_truncated_barh_*`→`Icon_truncated_barh_*`。
  共替换引用+定义 24 处，CRLF 纯净保持，替换后超长 id 数=0、无 id 冲突。
- 图标**文件名与 bt:Image DefaultValue URL 不变**（文件名是 `chart_echarts_*.png`，不带 `Icon_` 前缀，不受影响）。
- `scripts/check_icon_files.py` 同步改为按 bt:Image DefaultValue URL 的 basename 与 `webroot` 下 PNG 文件比对（417↔417，无缺失无多余），
  与 resid 命名解耦，防此类改动再破坏存在性校验。

### 15.4 修复后真机验证（通过）

- 官方 `office-addin-manifest validate` → **"The manifest is valid."**（Schema 校验通过）。
- `verify_ribbon.py --expect-tab VizExcel` → **passed=true**，UIA 枚举功能区出现独立 **VizExcel** 选项卡
  （found_expected=["VizExcel"]），截图确认 8 组命令 + 辅助组 14 项全部渲染，右侧任务窗格打开并显示"就绪"。
- `validate_manifest.py` passed / `check_contract.py` 138/138 / `check_icon_files.py` 无缺失无多余。

### 15.5 校验盲区教训（防复发）

- **项目内置 `validate_manifest.py` 不查 id 长度约束**（只查引用↔定义匹配、资源表分区、CRLF）——这类 schema 级长度约束
  只能靠官方 `office-addin-manifest validate` 捕获。**改 manifest 后两者都要跑**：
  1. `python scripts/validate_manifest.py --manifest manifest.xml --expect-port 3141`
  2. `npx office-addin-manifest validate manifest.xml`（务必看 "The manifest is valid."）
- 真机验证不可省：仅靠无头门禁（冒烟/契约/渲染回归）会漏掉"Excel 拒绝解析命令集"这类宿主侧问题；
  `verify_ribbon.py`（UIA 枚举）+ sideload 容器启动是 S7 第五道门禁的权威手段（见第十一章/第十四章）。

## 十六、真机根因：Ribbon 命令图标响应 `no-store` 导致 Office 拒用已下载图标、功能区全占位（2026-08-31 会话，VizExcel 要求 2）

### 16.1 现象

- 任务窗格每个功能均有独一无二的图标（WebView2 里正常），但功能区 VizExcel 选项卡下每个命令按钮图标**全部占位**（蓝色立体六边形）或**高度一致**、无独立图标。
- manifest / URL / 文件 / 尺寸 / 内容均无问题：图标 PNG 存在、大小正确、内容各异；Office 主进程确实下载了全部图标且都 200。
- 修复前所有命令按钮都显示**内置蓝色立体六边形占位**，像素比对可证明“渲染的是占位，不是我们的图标”。

### 16.2 真根因（决定性证据）

- **Office 图标加载器按“可缓存”要求下载并使用图标**：图标请求响应头若含
  `cache-control: no-cache, no-store, must-revalidate`，Office 即使成功下载（200）也**拒绝使用**下载结果，转而渲染内置占位。
- 本案例根因是后端静态中间件对**所有**静态资源（含 `/assets/` 图标）强制 `no-store`——任务窗格 WebView2 不受影响（它用普通请求加载 img），但 Ribbon 命令图标加载链路被 Office 拒用。
- 三层证据链：
  1. **UA 日志**：ms-office UA（EXCEL 主进程）按 16/32/80 三尺寸请求了 420 个图标（140 命令 × 3），全部 200——Office“已下载”。
  2. **像素比对**：功能区渲染区与内置蓝色六边形占位差最小（≈53.7），与我们图标差≈100——Office 渲染的是内置占位。
  3. **curl 实测**：图标响应头含 `cache-control: no-cache, no-store, must-revalidate`——锁定 no-store 为唯一干预因素。

### 16.3 修复（改后端中间件，图标保留可缓存）

- 静态中间件**仅对文档资源（如 `/css/`、`/js/`）强制 `no-store`**；图标路径（`/assets/` 等 bt:Image DefaultValue 指向的资源）保留框架默认协商缓存（ETag/Last-Modified），**绝不加 `no-store`**。
- 修改后：清 WEF 缓存 + 冷启动 Excel（或宿主导航缓存清掉后重启）→ 功能区命令图标恢复为各自真实图标。

### 16.4 排查与验收手段（S7 图标验证三件套）

1. **尺寸核验** `python scripts/check_icon_sizes.py --manifest manifest.xml --webroot webroot`：排除“文件缺失 / 尺寸声明与实际像素不一致”。
2. **UA 日志判定请求来源**：后端加中间件打印 `[ICON-UA] path | UA | REF`；ms-office UA 请求 32/80 尺寸图标 = EXCEL 主进程按三尺寸下载（证明“已下载但未使用”）。
3. **像素指纹**：功能区渲染区与候选图标 resize 8x12 + md5 比对（或直接对截图按钮区域做指纹），断言每个命令按钮图标**唯一且非内置占位**。
4. **响应头** `curl -sI <图标URL>` 看 `cache-control`，图标绝不允许 `no-store`。

### 16.5 修复后验证（通过）

- 清 WEF 缓存 + 冷启动后，功能区打开面板/读取选区/经典图表/部分与整体/分布与统计/交互图表等 12 个命令按钮**像素指纹全部唯一（零重复）**，且非内置占位；截图 p67 视觉确认每个按钮图标各异。

### 16.6 防复发清单

- 后端静态中间件对 `no-store` 的适用范围必须限定在文档资源（css/js/html），**图标目录永不 no-store**。
- 改后端中间件 / 图标路径后：跑 `check_icon_sizes.py`（静态）+ 冷启动 + 截图 + 像素指纹（验收）后再宣告完成。
- “任务窗格图标正常但功能区占位”时，按 16.2 三层证据逐层定位，不要先怀疑 manifest/文件。
