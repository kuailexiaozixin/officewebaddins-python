const __vite__mapDeps=(i,m=__vite__mapDeps,d=(m.f||(m.f=["assets/app-storage-B4IR4gej.js","assets/rolldown-runtime-Dd_uD5pT.js"])))=>i.map(i=>d[i]);
import{n as e}from"./rolldown-runtime-Dd_uD5pT.js";import{t}from"./preload-helper-Czpn1I53.js";import{r as n}from"./language-QfzlARnW.js";import{n as r,p as i}from"./current-idgEh_zb.js";import{t as a}from"./test-raw-markdown-glob-CjJeF-vm.js";async function o(){return r().getWorkbookContext()}var s=new TextEncoder,c=new TextDecoder;function l(e){return s.encode(e)}function u(e){return c.decode(e)}function d(e){let t=``,n=16384;for(let r=0;r<e.length;r+=n){let i=e.subarray(r,r+n);for(let e of i)t+=String.fromCharCode(e)}return btoa(t)}function f(e){let t=e.trim();if(t.length===0)return new Uint8Array;let n=atob(t),r=new Uint8Array(n.length);for(let e=0;e<n.length;e+=1)r[e]=n.charCodeAt(e);return r}function p(e,t){return t<=0?{text:``,truncated:e.length>0}:e.length<=t?{text:e,truncated:!1}:{text:e.slice(0,t),truncated:!0}}function m(e,t){return t<=0?{base64:``,truncated:e.length>0}:e.length<=t?{base64:e,truncated:!1}:{base64:e.slice(0,t),truncated:!0}}var ee=[`text/`],te=new Set([`application/json`,`application/xml`,`application/javascript`,`application/x-javascript`,`application/x-yaml`,`application/yaml`,`application/x-sh`,`application/sql`,`application/toml`,`application/x-httpd-php`]),ne={txt:`text/plain`,md:`text/markdown`,markdown:`text/markdown`,csv:`text/csv`,tsv:`text/tab-separated-values`,json:`application/json`,yaml:`application/yaml`,yml:`application/yaml`,xml:`application/xml`,html:`text/html`,htm:`text/html`,css:`text/css`,js:`application/javascript`,mjs:`application/javascript`,ts:`text/plain`,py:`text/plain`,sh:`application/x-sh`,sql:`application/sql`,toml:`application/toml`,ini:`text/plain`,log:`text/plain`,pdf:`application/pdf`,png:`image/png`,jpg:`image/jpeg`,jpeg:`image/jpeg`,webp:`image/webp`,gif:`image/gif`,svg:`image/svg+xml`,docx:`application/vnd.openxmlformats-officedocument.wordprocessingml.document`,pptx:`application/vnd.openxmlformats-officedocument.presentationml.presentation`,xlsx:`application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`};function re(e){let t=e.lastIndexOf(`.`);return t<=0||t===e.length-1?``:e.slice(t+1).toLowerCase()}function h(e,t){let n=t?.trim();if(n)return n;let r=re(e);return r?ne[r]??`application/octet-stream`:`application/octet-stream`}function g(e){let t=e.trim().toLowerCase();return t?te.has(t)?!0:ee.some(e=>t.startsWith(e)):!1}function _(e,t){return g(h(e,t))?`text`:`binary`}function ie(e){if(!Number.isFinite(e)||e<0)return`0 B`;if(e<1024)return`${e} B`;let t=e/1024;if(t<1024)return`${t.toFixed(t>=100?0:t>=10?1:2)} KB`;let n=t/1024;if(n<1024)return`${n.toFixed(n>=100?0:n>=10?1:2)} MB`;let r=n/1024;return`${r.toFixed(r>=100?0:r>=10?1:2)} GB`}function v(e){let t=e.trim();if(t.length===0)throw Error(`Path is required.`);let n=t.replaceAll(`\\`,`/`);if(n.startsWith(`/`))throw Error(`Path must be relative to the workspace root.`);let r=n.split(`/`).map(e=>e.trim()).filter(e=>e.length>0);if(r.length===0)throw Error(`Path is required.`);for(let e of r){if(e===`.`||e===`..`)throw Error(`Path cannot contain '.' or '..' segments.`);if(e.includes(`\0`))throw Error(`Path contains invalid characters.`)}return r.join(`/`)}function y(e){return v(e).split(`/`)}function b(e){let t=y(e);return t[t.length-1]??e}async function x(e){let t=await e.arrayBuffer();return new Uint8Array(t)}function S(e){let t=new ArrayBuffer(e.byteLength);return new Uint8Array(t).set(e),t}function C(e,t){let n=h(t.name,t.type);return{path:e,name:t.name,size:t.size,modifiedAt:t.lastModified,mimeType:n,kind:_(t.name,n),sourceKind:`workspace`,readOnly:!1}}function ae(e,t,n){let r=C(e,t);return r.kind===`text`?{...r,text:u(n)}:{...r,base64:d(n)}}async function oe(e){let t=e.root;for(let n=0;n<e.pathParts.length-1;n+=1){let r=e.pathParts[n];if(!r)throw Error(`Path contains an empty directory segment.`);t=await t.getDirectoryHandle(r,{create:e.createDirectories})}return t}async function w(e){let t=y(v(e.path)),n=t[t.length-1];if(!n)throw Error(`Path must include a file name.`);return(await oe({root:e.root,pathParts:t,createDirectories:e.createDirectories})).getFileHandle(n,{create:e.createFile})}async function T(e,t){let n=y(v(t)),r=n[n.length-1];if(!r)throw Error(`Path must include a file name.`);await(await oe({root:e,pathParts:n,createDirectories:!1})).removeEntry(r,{recursive:!1})}async function E(e){for await(let[t,n]of e.root.entries()){let r=e.pathPrefix.length>0?`${e.pathPrefix}/${t}`:t;if(n.kind===`file`){let t=await n.getFile();e.out.push(C(r,t));continue}n.kind===`directory`&&await E({root:n,pathPrefix:r,out:e.out})}}function D(e){return e.sort((e,t)=>e.path.localeCompare(t.path))}var O=class{constructor(e){this.kind=`native-directory`,this.label=n(`files-backend.localFolder`),this.root=e}async listFiles(){let e=[];return await E({root:this.root,pathPrefix:``,out:e}),D(e)}async readFile(e){let t=v(e),n=await(await w({root:this.root,path:t,createFile:!1,createDirectories:!1})).getFile();return ae(t,n,await x(n))}async writeBytes(e,t,n){let r=v(e),i=await(await w({root:this.root,path:r,createFile:!0,createDirectories:!0})).createWritable();await i.write(S(t)),await i.close()}async deleteFile(e){await T(this.root,e)}async renameFile(e,t){let n=v(e),r=v(t);if(n===r)return;let i=await(await w({root:this.root,path:n,createFile:!1,createDirectories:!1})).getFile(),a=await x(i);await this.writeBytes(r,a,h(b(r),i.type)),await this.deleteFile(n)}};async function k(){let e=navigator.storage;if(!e||typeof e.getDirectory!=`function`)throw Error(`Origin Private File System is not available in this environment.`);return e.getDirectory()}var A=class{constructor(){this.kind=`opfs`,this.label=n(`files-backend.sandboxedWorkspace`)}async listFiles(){let e=await k(),t=[];return await E({root:e,pathPrefix:``,out:t}),D(t)}async readFile(e){let t=await k(),n=v(e),r=await(await w({root:t,path:n,createFile:!1,createDirectories:!1})).getFile();return ae(n,r,await x(r))}async writeBytes(e,t,n){let r=await(await w({root:await k(),path:v(e),createFile:!0,createDirectories:!0})).createWritable();await r.write(S(t)),await r.close()}async deleteFile(e){await T(await k(),e)}async renameFile(e,t){let n=v(e),r=v(t);if(n===r)return;let i=await this.readFile(n);if(!i.base64&&!i.text)throw Error(`Could not read file during rename.`);let a=i.base64?f(i.base64):l(i.text??``);await this.writeBytes(r,a,i.mimeType),await this.deleteFile(n)}},j=class{constructor(){this.kind=`memory`,this.label=n(`files-backend.sessionMemory`),this.files=new Map}listFiles(){let e=[];for(let[t,n]of this.files){let r=b(t);e.push({path:t,name:r,size:n.bytes.byteLength,modifiedAt:n.modifiedAt,mimeType:n.mimeType,kind:_(r,n.mimeType),sourceKind:`workspace`,readOnly:!1})}return Promise.resolve(D(e))}readFile(e){let t=v(e),n=this.files.get(t);if(!n)return Promise.reject(Error(`File not found: ${t}`));let r=b(t),i=_(r,n.mimeType);return i===`text`?Promise.resolve({path:t,name:r,size:n.bytes.byteLength,modifiedAt:n.modifiedAt,mimeType:n.mimeType,kind:i,sourceKind:`workspace`,readOnly:!1,text:u(n.bytes)}):Promise.resolve({path:t,name:r,size:n.bytes.byteLength,modifiedAt:n.modifiedAt,mimeType:n.mimeType,kind:i,sourceKind:`workspace`,readOnly:!1,base64:d(n.bytes)})}writeBytes(e,t,n){let r=v(e),i=b(r);return this.files.set(r,{bytes:t,mimeType:h(i,n),modifiedAt:Date.now()}),Promise.resolve()}deleteFile(e){let t=v(e);return this.files.delete(t),Promise.resolve()}renameFile(e,t){let n=v(e),r=v(t);if(n===r)return Promise.resolve();let i=this.files.get(n);return i?(this.files.delete(n),this.files.set(r,{bytes:i.bytes,mimeType:h(b(r),i.mimeType),modifiedAt:Date.now()}),Promise.resolve()):Promise.reject(Error(`File not found: ${n}`))}},se=`# Pi for Excel\r
\r
English | [简体中文](./README.zh-CN.md)\r
\r
Open-source, multi-model AI sidebar add-in for Microsoft Excel. Powered by [Pi](https://pi.dev).\r
\r
Pi for Excel is an AI agent that lives inside Excel. It reads your workbook, makes changes, and does research — using any model you choose. Bring your own API key or OAuth login for Anthropic, OpenAI, Google Gemini, or GitHub Copilot.\r
\r
## Features\r
\r
**Core spreadsheet tools** — 16 built-in tools that the AI can call to interact with your workbook:\r
\r
| Tool | What it does |\r
|---|---|\r
| \`get_workbook_overview\` | Structural blueprint — sheets, headers, named ranges, tables, charts, pivots |\r
| \`read_range\` | Read cells in compact (markdown), CSV, or detailed (with formatting) mode |\r
| \`write_cells\` | Write values/formulas with overwrite protection and auto-verification |\r
| \`fill_formula\` | AutoFill a formula across a range (relative refs adjust automatically) |\r
| \`search_workbook\` | Find text, values, or formula references across all sheets |\r
| \`modify_structure\` | Insert/delete rows/columns, add/rename/delete/hide sheets |\r
| \`format_cells\` | Apply formatting — fonts, colors, number formats, borders, named styles |\r
| \`conditional_format\` | Add or clear conditional formatting rules |\r
| \`trace_dependencies\` | Trace formula lineage (precedents upstream or dependents downstream) |\r
| \`explain_formula\` | Plain-language formula explanation with cited cell references |\r
| \`view_settings\` | Gridlines, headings, freeze panes, tab color, sheet visibility |\r
| \`comments\` | Read, add, update, reply, resolve/reopen cell comments |\r
| \`workbook_history\` | List/restore automatic in-between-saves backups for workbook mutations |\r
| \`instructions\` | Persistent user-level and workbook-level guidance for the AI |\r
| \`conventions\` | Configurable formatting defaults (currency, negatives, zeros, decimal places) |\r
| \`skills\` | Bundled Agent Skills for task-specific workflows |\r
\r
**Multi-model support** — use any supported provider; switch models mid-conversation:\r
- **Anthropic** (Claude) — API key or OAuth\r
- **OpenAI** / **OpenAI Codex** — API key\r
- **Google Gemini** — API key\r
- **GitHub Copilot** — OAuth\r
- **Custom OpenAI-compatible gateways** — configure endpoint + model + API key in \`/settings\`\r
\r
**Session management** — multiple session tabs per workbook, auto-save/restore, session history, \`/resume\` to pick up where you left off.\r
\r
**Auto-context injection** — the AI automatically receives the workbook blueprint, your current selection, and recent cell changes before every turn. No need to manually describe what you're looking at.\r
\r
**Workbook recovery** — automatic checkpoints before every mutation. One-click revert from the sidebar if something goes wrong.\r
\r
**Formatting conventions** — define your house style once (currency symbol, negative style, decimal places) and the AI follows it automatically.\r
\r
**Slash commands** — \`/model\`, \`/login\`, \`/settings\`, \`/rules\`, \`/extensions\`, \`/tools\`, \`/export\`, \`/compact\`, \`/new\`, \`/resume\`, \`/history\`, \`/shortcuts\`, and more.\r
\r
**Extensions** — install sidebar extensions (mini-apps) from chat. The AI can generate and install extension code directly via the \`extensions_manager\` tool. Extensions run in an iframe sandbox by default.\r
\r
**Integrations** — opt-in external tool integrations:\r
- **Web Search** (Jina default, Serper/Tavily/Brave) + \`fetch_page\` — find and read external sources without leaving Excel\r
- **MCP Gateway** — connect to user-configured MCP servers for custom tool access\r
\r
**Bridge + advanced controls** (managed via \`/experimental\`):\r
- Tmux bridge settings — configure bridge URL/token and run health checks\r
- Python / LibreOffice bridge settings — configure bridge URL/token\r
- Files workspace write/delete gate — shared artifact storage across sessions (assistant built-in docs under \`assistant-docs/\` are always available read-only)\r
- Advanced extension controls — remote URL opt-in, permission enforcement, sandbox rollback, and Widget API v2\r
\r
(Web Search + MCP are managed in \`/tools\`, or \`/extensions\` → Connections.)\r
\r
## Install\r
\r
1. Download [\`manifest.prod.xml\`](https://pi-for-excel.vercel.app/manifest.prod.xml)\r
2. Add it to Excel — see [**install guide**](docs/install.md) for step-by-step instructions (macOS + Windows)\r
3. Click **Open Pi** in the ribbon\r
4. Connect a provider (API key or OAuth), or configure a custom OpenAI-compatible gateway in \`/settings\`\r
5. Start chatting — try \`What sheets do I have?\` or \`Summarize my current selection\`\r
\r
## Developer Quick Start\r
\r
### Prerequisites\r
\r
- **Node.js ≥ 22.19.0** (or ≥24), matching \`package.json\` engines\r
- **mkcert** — for local HTTPS (required by Office.js)\r
\r
### Setup\r
\r
\`\`\`bash\r
git clone https://github.com/tmustier/pi-for-excel.git\r
cd pi-for-excel\r
npm install\r
\r
# Generate local HTTPS certs (Office.js requires HTTPS)\r
mkcert -install   # one-time CA setup\r
mkcert localhost   # creates localhost.pem + localhost-key.pem\r
mv localhost-key.pem key.pem\r
mv localhost.pem cert.pem\r
\`\`\`\r
\r
### Run\r
\r
\`\`\`bash\r
npm run dev        # Vite dev server on https://localhost:3141\r
\`\`\`\r
\r
> **Note:** the dev port is \`3141\` (π) — deliberately off the crowded \`:3000\`.\r
> If you sideloaded a manifest before the move from \`:3000\`, re-copy\r
> \`manifest.xml\` into Excel's \`wef\` folder and fully restart Excel.\r
\r
> **Optional:** prefer a stable named URL (\`https://pi-excel.localhost\`, no mkcert, no fixed port)? See [docs/portless.md](./docs/portless.md) for the opt-in [portless](https://portless.sh) flow.\r
\r
Then sideload the dev manifest into Excel:\r
\r
**macOS** ([Microsoft docs](https://learn.microsoft.com/en-us/office/dev/add-ins/testing/sideload-an-office-add-in-on-mac)):\r
\`\`\`bash\r
cp manifest.xml ~/Library/Containers/com.microsoft.Excel/Data/Documents/wef/\r
\`\`\`\r
Then open Excel → **Insert** → **My Add-ins** → **Pi for Excel**.\r
\r
**Windows** ([Microsoft docs](https://learn.microsoft.com/en-us/office/dev/add-ins/testing/create-a-network-shared-folder-catalog-for-task-pane-and-content-add-ins)):\r
\r
Windows desktop Excel can't upload a manifest directly — it installs from a trusted shared-folder catalog:\r
\r
1. Share a local folder (folder **Properties** → **Sharing** → **Share**) and note its network path.\r
2. In Excel: **File** → **Options** → **Trust Center** → **Trust Center Settings** → **Trusted Add-in Catalogs** → add the network path as **Catalog Url**, tick **Show in Menu**, restart Excel.\r
3. Copy \`manifest.xml\` into the shared folder.\r
4. **Home** → **Add-ins** → **Advanced** → **SHARED FOLDER** → **Pi for Excel**.\r
\r
**Excel on the web** ([Microsoft docs](https://learn.microsoft.com/en-us/office/dev/add-ins/testing/sideload-office-add-ins-for-testing)):\r
\r
**Home** → **Add-ins** → **More Settings** → **Upload My Add-in** → select \`manifest.xml\`.\r
\r
The dev manifest points to \`https://localhost:3141\`. The production manifest (\`manifest.prod.xml\`) points to the hosted Vercel deployment.\r
\r
### Useful commands\r
\r
| Command | Description |\r
|---|---|\r
| \`npm run dev\` | Start Vite dev server (port 3141, HTTPS) |\r
| \`npm run dev:portless\` | Opt-in: dev server behind portless — [docs/portless.md](./docs/portless.md) |\r
| \`npm run build\` | Production build → \`dist/\` |\r
| \`npm run check\` | Lint + typecheck + CSS theme checks |\r
| \`npm run typecheck\` | TypeScript type checking only |\r
| \`npm run lint\` | ESLint |\r
| \`npm run test:models\` | Unit tests — model ordering |\r
| \`npm run test:context\` | Unit tests — tools, context, sessions, extensions, integrations |\r
| \`npm run test:security\` | Security policy tests — proxy, CORS, sandbox, OAuth |\r
| \`npm run proxy:https\` | CORS proxy for OAuth flows (default \`https://localhost:3003\`; random port only if 3003 is busy and no healthy default proxy is already running) |\r
| \`npm run validate\` | Validate the Office add-in manifest |\r
\r
### CORS proxy\r
\r
Some OAuth token endpoints are blocked by CORS inside Office webviews. If OAuth login fails:\r
\r
1. User setup command: \`npx pi-for-excel-proxy\` (or \`curl -fsSL https://piforexcel.com/proxy | sh\` if Node is missing)\r
2. Dev/source setup command: \`npm run proxy:https\` (defaults to \`https://localhost:3003\`; if 3003 is busy for another service, copy the random port printed in the terminal)\r
3. In Pi → \`/settings\` → **Proxy** → enable and set the printed URL\r
4. Retry login\r
\r
API-key auth generally works without the proxy.\r
\r
### Local bridges (Python / tmux)\r
\r
Use one-command local bridge helpers:\r
\r
- Python / LibreOffice bridge: \`npx pi-for-excel-python-bridge\` (default URL \`https://localhost:3340\`, real mode)\r
- tmux bridge: \`npx pi-for-excel-tmux-bridge\` (default URL \`https://localhost:3341\`, real mode)\r
\r
In Pi, these localhost bridge URLs are used by default. Configure \`/experimental ...-bridge-url\` only when you want a non-default URL.\r
\r
Real-mode prerequisites:\r
\r
- \`python3\` must be installed for \`python_run\` / \`python_transform_range\`\r
- LibreOffice (\`soffice\` or \`libreoffice\`) is required for \`libreoffice_convert\`\r
- \`tmux\` is required for the tmux bridge real mode\r
\r
Optional assisted install (macOS/Homebrew):\r
\r
- \`npx pi-for-excel-python-bridge --install-missing\`\r
- \`npx pi-for-excel-tmux-bridge --install-missing\`\r
\r
Manual macOS install:\r
\r
\`\`\`bash\r
brew install tmux\r
brew install --cask libreoffice\r
\`\`\`\r
\r
To force safe simulated mode instead:\r
\r
- \`PYTHON_BRIDGE_MODE=stub npx pi-for-excel-python-bridge\`\r
- \`TMUX_BRIDGE_MODE=stub npx pi-for-excel-tmux-bridge\`\r
\r
Source-checkout alternatives remain available via \`npm run python:bridge:https\` and \`npm run tmux:bridge:https\`.\r
\r
## Architecture\r
\r
Pi for Excel is a single-page Office taskpane add-in built with:\r
\r
- **[Vite](https://vite.dev/)** — dev server + production bundler\r
- **[Lit](https://lit.dev/)** — web components for the sidebar UI\r
- **[pi-agent-core](https://www.npmjs.com/package/@earendil-works/pi-agent-core)** — agent runtime (tool loop, streaming, state management)\r
- **[pi-ai](https://www.npmjs.com/package/@earendil-works/pi-ai)** — multi-provider LLM abstraction (Anthropic, OpenAI, Google, GitHub Copilot)\r
- **[pi-web-ui](https://www.npmjs.com/package/@earendil-works/pi-web-ui)** — shared web UI components (message rendering, storage, settings dialogs)\r
- **[Office.js](https://learn.microsoft.com/en-us/office/dev/add-ins/)** — Excel workbook API\r
\r
### Source layout\r
\r
\`\`\`\r
src/\r
├── taskpane/          # App init, session management, tab layout, context injection\r
├── taskpane.html      # Entry HTML (loads Office.js + taskpane.ts)\r
├── taskpane.ts        # Entry script\r
├── boot.ts            # Pre-mount setup (CSS, patches)\r
├── tools/             # 16 core tools + feature-flagged tools + registry\r
├── prompt/            # System prompt builder\r
├── context/           # Workbook blueprint cache, selection/change tracking\r
├── auth/              # OAuth providers, API proxy, credential restore\r
├── models/            # Model ordering + version scoring\r
├── ui/                # Sidebar component, tool renderers, theme CSS\r
│   └── theme/         # Design tokens, component styles (DM Sans + teal-green palette)\r
├── commands/          # Slash command registry + builtins\r
├── extensions/        # Extension store, sandbox runtime, permissions\r
├── integrations/      # Web Search + MCP Gateway integration catalog\r
├── skills/            # Agent Skills catalog + runtime loader\r
├── experiments/       # Feature flag definitions + toggle logic\r
├── workbook/          # Workbook identity (hashed), session association, coordinator\r
├── conventions/       # Formatting defaults (currency, negatives, dp)\r
├── rules/             # Persistent user/workbook rules store\r
├── compaction/        # Auto-compaction thresholds + logic\r
├── storage/           # IndexedDB initialization\r
├── files/             # Files workspace (read/list always on; write/delete feature-gated)\r
├── audit/             # Workbook change audit log\r
├── messages/          # Message conversion helpers\r
├── debug/             # Debug mode utilities\r
├── stubs/             # Browser stubs for CSP/Node-only deps (Ajv, Bedrock, stream, etc.)\r
├── compat/            # Compatibility patches (Lit, marked, model selector)\r
└── utils/             # Shared helpers (HTML escape, type guards, errors)\r
\r
scripts/               # Dev helpers — CORS proxy, tmux/python bridges, manifest gen\r
pkg/proxy/             # Publishable npm CLI package: \`pi-for-excel-proxy\`\r
pkg/python-bridge/     # Publishable npm CLI package: \`pi-for-excel-python-bridge\`\r
pkg/tmux-bridge/       # Publishable npm CLI package: \`pi-for-excel-tmux-bridge\`\r
tests/                 # Unit + security tests (~50 test files)\r
docs/                  # Current docs (install/deploy/features/policy) + archive/ for historical plans\r
skills/                # Bundled Agent Skill definitions (web-search, mcp-gateway, tmux-bridge, python-bridge)\r
public/assets/         # Add-in icons (16/32/80/128px)\r
\`\`\`\r
\r
### Key design patterns\r
\r
- **Tool registry as single source of truth** — \`src/tools/registry.ts\` defines all core tool names and construction. UI renderers, input humanizers, and prompt docs all derive from it.\r
- **Workbook coordinator** — serializes mutating tool calls per-workbook to prevent concurrent writes from multiple session tabs.\r
- **Auto-context** — the workbook blueprint, selection state, and recent changes are injected before each user message so the AI always knows what it's looking at.\r
- **Execution policy** — each tool is classified as \`read/none\` or \`mutate/content|structure\` to determine locking and checkpoint behavior.\r
- **Recovery checkpoints** — mutations automatically snapshot affected cells before writing, enabling one-click rollback.\r
- **Extension sandbox** — untrusted extensions (inline code, remote URLs) run in an iframe sandbox by default; built-in/local modules run on the host.\r
\r
## Deployment\r
\r
The production build is a static site deployed to [Vercel](https://vercel.com). See [docs/deploy-vercel.md](docs/deploy-vercel.md) for maintainer setup.\r
\r
Users install by downloading \`manifest.prod.xml\` and uploading it in Excel — the manifest points to the hosted Vercel URL. Updates are automatic (close and reopen the taskpane).\r
\r
## Documentation\r
\r
| Doc | Description |\r
|---|---|\r
| [docs/install.md](docs/install.md) | Non-technical install guide |\r
| [docs/deploy-vercel.md](docs/deploy-vercel.md) | Hosted deployment (Vercel) |\r
| [docs/extensions.md](docs/extensions.md) | Extension authoring guide |\r
| [docs/integrations-external-tools.md](docs/integrations-external-tools.md) | Web Search + MCP integration setup |\r
| [docs/security-threat-model.md](docs/security-threat-model.md) | Security threat model |\r
| [docs/compaction.md](docs/compaction.md) | Session compaction (\`/compact\`) |\r
| [src/tools/DECISIONS.md](src/tools/DECISIONS.md) | Tool behavior decisions log |\r
| [src/ui/README.md](src/ui/README.md) | UI architecture + Tailwind v4 notes |\r
\r
## Credits\r
\r
- [Pi](https://github.com/badlogic/pi-mono) by [@badlogic](https://github.com/badlogic) (Mario Zechner) — the agent framework powering this project. Pi for Excel uses pi-agent-core, pi-ai, and pi-web-ui for the agent loop, LLM abstraction, and session storage.\r
- [whimsical.ts](https://github.com/mitsuhiko/agent-stuff/blob/main/pi-extensions/whimsical.ts) by [@mitsuhiko](https://github.com/mitsuhiko) (Armin Ronacher) — the rotating "Working…" messages are adapted from his Pi extension, rewritten for a spreadsheet/finance audience.\r
\r
## License\r
\r
[MIT](LICENSE) © Thomas Mustier\r
`,ce=`# Docs\r
\r
This folder contains **current** docs that should match shipped behavior.\r
\r
## Guides\r
- [Install Pi for Excel](./install.md)\r
- [Deploy hosted build on Vercel](./deploy-vercel.md)\r
- [Org-hosted central CORS proxy](./central-proxy.md)\r
- [Dev server behind portless (opt-in)](./portless.md)\r
- [Release notes (\`v0.10.0-pre\`)](./release-notes/v0.10.0-pre.md)\r
- [Release smoke test checklist](./release-smoke-test-checklist.md)\r
- [Adversarial extension-provider smoke](./adversarial-extension-provider-smoke.md)\r
- [Release smoke run logs](./release-smoke-runs/README.md)\r
\r
## Runtime features\r
- [Extensions (MVP authoring guide)](./extensions.md)\r
- [Integrations + External Tools](./integrations-external-tools.md)\r
- [Agent Skills interop (skills vs integrations)](./agent-skills-interop.md)\r
- [Compaction (\`/compact\`)](./compaction.md)\r
- [Manual full-workbook backups (\`/backup\`)](./manual-full-backups.md)\r
- [WPS Spreadsheets support plan](./wps-support.md)\r
\r
## Proposals\r
- [Agent tool interface redesign](./proposals/agent-tool-interface-redesign.md)\r
- [Agent eval suite](./proposals/agent-evals.md)\r
- [Research: Claude for Excel teardown](./research/claude-for-excel-teardown.md)\r
\r
## Architecture & policy\r
- [Coding standards for agents](./coding-standards.md)\r
- [Upstream divergences from pi-mono](./upstream-divergences.md)\r
- [Context management policy (cache-safe)](./context-management-policy.md)\r
- [Cache observability baselines](./cache-observability-baselines.md)\r
- [Security threat model](./security-threat-model.md)\r
- [Model / dependency update playbook](./model-updates.md)\r
- [UI architecture](../src/ui/README.md)\r
- [Tool behavior decisions](../src/tools/DECISIONS.md)\r
\r
## Local bridge contracts\r
- [Tmux bridge contract (v1)](./tmux-bridge-contract.md)\r
- [Python / LibreOffice bridge contract (v1)](./python-bridge-contract.md)\r
\r
## Archive\r
Historical planning/design docs were moved to [./archive](./archive/README.md) to keep top-level docs focused and current.\r
`,le=`# Adversarial extension-provider smoke\r
\r
This smoke verifies the complete model-provider path exposed to pasted extensions. It does not use a built-in provider.\r
\r
The scenario runs inside a real Excel taskpane. It installs inline code through \`ExtensionRuntimeManager.installFromCode()\`, which routes the extension into the sandbox iframe runtime. It then uses the same host connection store, dynamic model runtime, selector and chat stream as the taskpane UI.\r
\r
## Coverage\r
\r
The runner starts two instrumented HTTPS OpenAI-compatible gateways and verifies:\r
\r
- default permission denial, followed by explicit \`connections.readwrite\` and \`models.register\` grants\r
- real sandbox iframe activation from pasted extension code\r
- owner-qualified connection and provider IDs\r
- host-owned credential injection for discovery and inference\r
- denial of \`connections.getSecrets()\` inside the sandbox\r
- dynamic \`/models\` discovery and exact streamed completions\r
- cached operation when \`/models\` returns an outage\r
- rejection of oversized catalogues without replacing the last safe cache\r
- endpoint upgrades with the same extension/provider ID, including cache rebinding from gateway A to gateway B\r
- no new credential or request reaches gateway A after the staged cutover\r
- safe provider fallback after the extension unloads during an in-flight completion\r
- cancellation of delayed discovery during unload, so a late response cannot resurrect deleted catalogue data\r
- rejection when a provider endpoint host is outside the owning connection's exact allowlist\r
\r
The gateways compare credentials internally but never print them. The taskpane bridge compares exact assistant text and returns only the match result and lengths.\r
\r
## Run it\r
\r
The worktree needs trusted local \`cert.pem\` and \`key.pem\` files. Start the normal dev taskpane and tokened background bridge:\r
\r
\`\`\`bash\r
export PI_BACKGROUND_VERIFY_TOKEN="$(openssl rand -hex 24)"\r
export PI_BACKGROUND_VERIFY_HOST=localhost\r
\r
npm run background:verify:bridge\r
\`\`\`\r
\r
In another terminal, start Vite with the same token:\r
\r
\`\`\`bash\r
VITE_PI_BACKGROUND_VERIFY_URL=https://localhost:3157 \\\r
VITE_PI_BACKGROUND_VERIFY_TOKEN="$PI_BACKGROUND_VERIFY_TOKEN" \\\r
npm run dev\r
\`\`\`\r
\r
Start the local proxy with an explicit localhost-only target policy. These loopback overrides are for this local smoke only; do not use them on a shared proxy:\r
\r
\`\`\`bash\r
ALLOWED_TARGET_HOSTS=localhost \\\r
ALLOW_LOOPBACK_TARGETS=1 \\\r
NODE_EXTRA_CA_CERTS="$HOME/Library/Application Support/mkcert/rootCA.pem" \\\r
npm run proxy:https\r
\`\`\`\r
\r
Sideload/open the add-in in Excel, wait for the background bridge client, then run:\r
\r
\`\`\`bash\r
PI_BACKGROUND_VERIFY_TOKEN="$PI_BACKGROUND_VERIFY_TOKEN" \\\r
PI_BACKGROUND_VERIFY_HOST=localhost \\\r
NODE_EXTRA_CA_CERTS="$HOME/Library/Application Support/mkcert/rootCA.pem" \\\r
npm run smoke:extension-provider\r
\`\`\`\r
\r
The mock gateways use ports \`3161\` and \`3162\`. The runner removes its extensions and resets the permission-gate experiment in a \`finally\` block.\r
\r
A successful run prints one bounded JSON summary with \`"ok": true\` and no credential values.\r
`,ue="# Agent Skills interop: skills vs integrations\r\n\r\nThis repo uses two distinct concepts:\r\n\r\n## 1) Agent Skills (standard)\r\n\r\n- Standard: https://agentskills.io/specification\r\n- Format: `SKILL.md` + frontmatter\r\n- Portable across providers/harnesses\r\n\r\nIn this repo, standards artifacts live in:\r\n\r\n- `skills/web-search/SKILL.md`\r\n- `skills/mcp-gateway/SKILL.md`\r\n- `skills/tmux-bridge/SKILL.md`\r\n- `skills/python-bridge/SKILL.md`\r\n- `skills/extending-pi/SKILL.md`\r\n\r\n## 2) Integrations (Excel runtime)\r\n\r\nIntegrations are built-in, opt-in capability bundles in the Excel add-in runtime.\r\nThey control:\r\n\r\n- tool injection (`web_search`, `fetch_page`, `mcp`)\r\n- prompt guidance (`## Active Integrations`)\r\n- scope (session/workbook)\r\n- global external-tools safety gate\r\n\r\nCode lives under `src/integrations/*`.\r\n\r\n## Runtime skill loading\r\n\r\nThe add-in now exposes a `skills` tool for standards-based skill loading and management:\r\n\r\n- `skills` action=`list` → lists bundled+discoverable Agent Skills\r\n- `skills` action=`read` + `name` → returns full `SKILL.md`\r\n- `skills` action=`read` + `name` + `refresh=true` → bypasses cache and refreshes from current workspace-backed sources\r\n- `skills` action=`install` + `name` + `markdown` → installs/updates managed external skill at `skills/external/<name>/SKILL.md`\r\n- `skills` action=`uninstall` + `name` → removes managed external skill by name\r\n\r\nRuntime note: `skills` reads are cached per session runtime so repeated reads for the same skill avoid repeated source lookup. The cache is cleared when the runtime session identity changes (new/resume/switch context).\r\n\r\n`skills list` includes provenance for each entry (`source: bundled|external`, plus location).\r\n\r\nThe system prompt also includes `<available_skills>` entries so the model can choose a matching skill, then load it on demand.\r\n\r\n## Workspace-backed discovery\r\n\r\nThe runtime discovers non-bundled skills from the Files workspace automatically:\r\n\r\n- Managed installs: `skills/external/<name>/SKILL.md`\r\n- Workspace auto-discovery: `skills/<name>/SKILL.md` (excluding `skills/external/*`)\r\n\r\nName-collision precedence is:\r\n1. bundled\r\n2. managed external (`skills/external/...`)\r\n3. workspace auto-discovered (`skills/<name>/SKILL.md`)\r\n\r\nSafety: workspace-provided skills are untrusted input and may contain risky instructions/scripts.\r\n\r\n## Mapping table\r\n\r\n| Agent Skill | Integration ID | Tool name |\r\n|---|---|---|\r\n| `web-search` | `web_search` | `web_search`, `fetch_page` |\r\n| `mcp-gateway` | `mcp_tools` | `mcp` |\r\n\r\n## Why this split exists\r\n\r\n- **Skills** maximize portability/interoperability.\r\n- **Integrations** manage runtime consent, scoping, and local configuration in the Excel add-in.\r\n\r\nUse the term **skill** only for standards-based `SKILL.md` artifacts.\r\nUse **integration** for Excel runtime toggles and UI (`/tools`, or `/extensions` → Connections).\r\n",de=`# Cache observability baselines\r
\r
Baseline expectations for prefix-churn telemetry in Pi for Excel.\r
\r
This is the operational companion to \`docs/context-management-policy.md\` (area #424, item 6).\r
\r
## Signals used\r
\r
From \`src/auth/stream-proxy.ts\` payload stats/snapshots:\r
\r
- \`prefixChanges\`\r
- \`prefixModelChanges\`\r
- \`prefixSystemPromptChanges\`\r
- \`prefixToolChanges\`\r
- per-call \`prefixChangeReasons\`\r
\r
These are request-prefix deltas within the same session key, based on:\r
\r
- model identity\r
- system prompt\r
- serialized tool schemas\r
\r
## Baseline scenario matrix\r
\r
Use this as the default expectation map when reviewing context-shape changes.\r
\r
| Scenario | Expected \`prefixChangeReasons\` on next call | Why |\r
|---|---|---|\r
| Fresh session first call | \`[]\` | No previous fingerprint exists yet. |\r
| Repeated turns with no settings/runtime changes | \`[]\` | Prefix should stay stable. |\r
| \`/model\` in **non-empty** session (default behavior) | \`["model"]\` | #442 restored in-place switching as default (pi-mono parity). |\r
| \`/model\` in **non-empty** session (fork opt-in enabled) | Source tab: \`[]\`; first call in new tab: \`[]\` | Model change creates a new runtime/session key instead of mutating the current tab prefix. |\r
| \`/model\` in **empty** session | \`["model"]\` | Empty sessions switch in-place. |\r
| Rules/workbook rules changed | \`["systemPrompt"]\` | Rules are rendered into system prompt. |\r
| Execution mode toggle (Auto/Confirm) | \`["systemPrompt"]\` | Mode guidance lives in system prompt. |\r
| Skills enable/disable/discovery change | \`["systemPrompt"]\` | Available-skills section is in system prompt. |\r
| Connection status change (same toolset) | \`["systemPrompt"]\` | Connection prompt section updates; tool schema usually unchanged. |\r
| Integration toggle (\`web_search\`, \`mcp_tools\`) | \`["systemPrompt", "tools"]\` | Both prompt integration section and tool list change. |\r
| Extension add/remove tool (schema delta) | includes \`"tools"\` | Tool schema changed. |\r
| Extension handler hot-reload with same schema | \`[]\` | #444 uses extension tool revision tracking so handler swaps still refresh runtime tools while schema-stable prefixes remain unchanged. |\r
| Extension \`llm.complete\` side call | Main runtime session: \`[]\` | Side completions use an extension-scoped session key, so prefix churn is isolated from the primary runtime session. |\r
\r
## Investigation rules\r
\r
If observed reasons differ from the matrix:\r
\r
1. Confirm the trigger actually happened (or didn’t).\r
2. Check whether multiple triggers were combined in one step (e.g. integration + rules change).\r
3. Treat unexplained churn as a regression candidate and document root cause before merge.\r
\r
## Suggested PR note snippet\r
\r
When a PR intentionally changes context shape, include:\r
\r
- trigger exercised\r
- expected reasons (from matrix)\r
- observed reasons\r
- whether delta is intentional\r
\r
Example:\r
\r
\`\`\`md\r
### Cache observability check\r
- Scenario: Integration toggle (\`web_search\` on)\r
- Expected: \`["systemPrompt", "tools"]\`\r
- Observed: \`["systemPrompt", "tools"]\`\r
- Result: matches baseline\r
\`\`\`\r
`,fe="# Org-hosted central CORS proxy\r\n\r\n**Audience:** IT admins / platform teams rolling out Pi for Excel across an organisation.\r\n\r\nBy default, Pi for Excel expects each user to run the CORS proxy locally (`https://localhost:3003`, see [install.md](./install.md#oauth-logins-and-cors-proxy)). That requires Node.js on every machine. For managed rollouts you can instead run **one proxy on a central server** and build the add-in so it points there by default.\r\n\r\nThis guide covers both halves:\r\n\r\n1. Deploying `scripts/cors-proxy-server.mjs` centrally\r\n2. Building an org-configured add-in (default proxy URL, provider allowlist, CSP, manifest)\r\n\r\n> **Security model up front:** the proxy forwards whatever `Authorization`/API-key headers the caller provides to *allowlisted target hosts only*. It does not store credentials. Restricting **who can reach the proxy** is your job (network segmentation + `ALLOWED_CLIENT_CIDRS`); restricting **where it can forward** is `ALLOWED_TARGET_HOSTS`. There is currently no built-in client auth token — do not expose the proxy to the public internet.\r\n\r\n---\r\n\r\n## 1) Deploy the proxy centrally\r\n\r\nThe proxy is a single-file Node server with no dependencies:\r\n\r\n```bash\r\nnode scripts/cors-proxy-server.mjs --https\r\n```\r\n\r\n### Environment variables\r\n\r\n| Variable | Default | Purpose |\r\n|---|---|---|\r\n| `HOST` | `localhost` (https) / `127.0.0.1` (http) | Bind address. Use your server's interface address (or `0.0.0.0` behind a firewall). |\r\n| `PORT` | `3003` | Listen port. If unset and 3003 is busy, the local helper may choose a random free port; central deployments should set `PORT` explicitly for a stable URL. |\r\n| `HTTPS=1` / `--https` | off | Serve TLS directly. Recommended unless you terminate TLS at a reverse proxy. |\r\n| `TLS_KEY_PATH` / `TLS_CERT_PATH` | `./key.pem` / `./cert.pem` | Paths to your org-issued TLS key/cert (e.g. `*.example.com`). |\r\n| `ALLOWED_CLIENT_CIDRS` | *(unset — loopback only)* | Comma-separated IPv4 CIDRs (or bare IPs) allowed as clients, e.g. `10.96.0.0/13,192.168.1.5`. Loopback is always allowed. Invalid entries (including `/0`) are fatal at startup — fail closed. IPv6 client ranges are not supported. |\r\n| `ALLOWED_ORIGINS` | dev + hosted origins | Comma-separated browser origins allowed by CORS. Set to the origin serving *your* add-in build, e.g. `https://pi-excel.example.com`. |\r\n| `ALLOWED_TARGET_HOSTS` | built-in provider allowlist | Comma-separated hosts the proxy may forward to. For a locked-down org, set exactly the hosts of your approved providers, e.g. `api.deepseek.com` or an internal gateway host. **When explicitly set, this allowlist also applies to loopback/private targets** — the override flags below cannot bypass it. |\r\n| `ALLOW_PRIVATE_TARGETS=1` | off | Required only if a target is a private/internal address (e.g. an on-prem LLM gateway at `10.x.x.x`). With an explicit `ALLOWED_TARGET_HOSTS`, the private IP or gateway hostname must **also** be listed there (e.g. `ALLOWED_TARGET_HOSTS=api.deepseek.com,10.97.193.77`) — other private addresses stay blocked. Without an explicit allowlist (legacy local behavior), this flag allows *any* private target: never run that combination on a shared proxy. |\r\n| `STRICT_TARGET_RESOLUTION=1` | off | Reject targets whose DNS doesn't resolve. Recommended on servers. |\r\n| `OAUTH_CALLBACK_SERVER=0` | on | Disable the local OAuth callback listeners (ChatGPT, Anthropic, and Google localhost redirect ports). These listeners are useful for per-user local proxies, but central proxies should usually disable them because users' browsers redirect to their own localhost, not the central server. |\r\n\r\nDo **not** set `ALLOW_ALL_TARGET_HOSTS=1` on a shared proxy.\r\n\r\n### Example: systemd-style launch\r\n\r\n```bash\r\nHOST=0.0.0.0 \\\r\nPORT=3003 \\\r\nHTTPS=1 \\\r\nTLS_KEY_PATH=/etc/pi-proxy/wildcard.example.com.key \\\r\nTLS_CERT_PATH=/etc/pi-proxy/wildcard.example.com.pem \\\r\nALLOWED_CLIENT_CIDRS=10.96.0.0/13 \\\r\nALLOWED_ORIGINS=https://pi-excel.example.com \\\r\nALLOWED_TARGET_HOSTS=api.deepseek.com,internal-llm.example.com \\\r\nALLOW_PRIVATE_TARGETS=1 \\\r\nSTRICT_TARGET_RESOLUTION=1 \\\r\nOAUTH_CALLBACK_SERVER=0 \\\r\nnode scripts/cors-proxy-server.mjs\r\n```\r\n\r\n(`ALLOW_PRIVATE_TARGETS=1` here is only needed because `internal-llm.example.com` resolves to a private address — and it stays constrained to the hosts listed in `ALLOWED_TARGET_HOSTS`.)\r\n\r\nAt startup the proxy logs its effective client, origin, and target policies — check them.\r\n\r\n### Health checks / reverse proxies\r\n\r\n- `GET /healthz` returns `200 ok` without requiring an `Origin` header (subject to the client-address check). Point load-balancer health checks here.\r\n- Current builds advertise `X-Pi-For-Excel-Proxy: 1` and `X-Pi-For-Excel-Codex-WebSocket-Bridge: 1`. Require both before enabling ChatGPT GPT-5.6 Luna for users; the second capability is absent on older proxy builds.\r\n- All *proxying* requests still require an allowlisted `Origin`. If you front the proxy with nginx, make sure it passes the `Origin` header through unchanged (nginx does by default; don't override it).\r\n- If you terminate TLS at the reverse proxy, note the client-address check sees the reverse proxy's address — restrict at the network layer accordingly (the proxy does not trust `X-Forwarded-For`).\r\n\r\n## 2) Build an org-configured add-in\r\n\r\nCentral deployments self-host the static build (fork or CI job). Two build-time env vars configure the client:\r\n\r\n| Variable | Example | Effect |\r\n|---|---|---|\r\n| `VITE_PI_DEFAULT_PROXY_URL` | `https://pi-proxy.example.com:3003` | Default proxy URL baked into the build (users can still change it in `/settings`). Must be `https://`. |\r\n| `VITE_PI_ALLOWED_PROVIDERS` | `deepseek,openai` | Only show these provider ids in the connect UI. Ids match `ALL_PROVIDERS` in `src/ui/provider-login.ts` (e.g. `anthropic`, `openai-codex`, `openai`, `google`, `deepseek`, `mistral`, `groq`, `xai`, ...). **UI filter only** — pair it with `ALLOWED_TARGET_HOSTS` on the proxy for actual enforcement. |\r\n\r\n```bash\r\nVITE_PI_DEFAULT_PROXY_URL=https://pi-proxy.example.com:3003 \\\r\nVITE_PI_ALLOWED_PROVIDERS=deepseek,openai \\\r\nnpm run build\r\n```\r\n\r\n### CSP (`vercel.json` or your host's headers)\r\n\r\nThe hosted build's `Content-Security-Policy` only allows proxy connections to `https://localhost:*`. Add your proxy origin to `connect-src`, e.g.:\r\n\r\n```\r\n... https://localhost:* https://127.0.0.1:* https://pi-proxy.example.com:3003; ...\r\n```\r\n\r\nIf your org restricts providers, you can also *remove* unused provider hosts from `connect-src` for defence in depth.\r\n\r\n### Manifest\r\n\r\nGenerate a manifest pointing at your hosting origin:\r\n\r\n```bash\r\nADDIN_BASE_URL=\"https://pi-excel.example.com\" OUT=manifest.org.xml node scripts/generate-manifest.mjs\r\n```\r\n\r\nDistribute via a [network-share catalog (Windows)](https://learn.microsoft.com/en-us/office/dev/add-ins/testing/create-a-network-shared-folder-catalog-for-task-pane-and-content-add-ins) or centralized deployment.\r\n\r\n## 3) Verify the rollout\r\n\r\nFrom a user machine (inside the allowed network):\r\n\r\n```bash\r\ncurl -i https://pi-proxy.example.com:3003/healthz\r\n# → 200 ok with both X-Pi-For-Excel compatibility headers\r\n\r\ncurl -H \"Origin: https://pi-excel.example.com\" \\\r\n  \"https://pi-proxy.example.com:3003/?url=https%3A%2F%2Fapi.deepseek.com%2F\"\r\n# → provider response (or its 401), not a 403 from the proxy\r\n```\r\n\r\nThen in Excel: open the add-in → `/settings` → Proxy should show your org URL and a green reachability state; the connect list should show only approved providers.\r\n\r\n## Limitations / future work\r\n\r\n- **No client auth token yet** — client restriction is network + CIDR based. Tracked in [#595](https://github.com/tmustier/pi-for-excel/issues/595).\r\n- `ALLOWED_CLIENT_CIDRS` is IPv4-only.\r\n- The official hosted build (`pi-for-excel.vercel.app`) cannot use an org proxy because of its CSP; central-proxy setups must self-host the static build.\r\n",pe=`# Coding standards for agents\r
\r
**Status:** Active agent guidance  \r
**Scope:** TypeScript, Office/WPS/browser boundaries, tools, tests, and UI code in this repo.\r
\r
This document is the standards router. Keep \`AGENTS.md\` short; load the relevant sections here when touching a matching surface.\r
\r
## Core principles\r
\r
- Prefer deterministic guardrails over prompt-only taste. If agents repeat a mistake, promote the rule into ESLint, TypeScript, a focused check script, or a test.\r
- Keep boundary uncertainty at the boundary. Parse/refine external values before passing them into core logic.\r
- Preserve strictness. Do not weaken TypeScript, ESLint, tests, origin allowlists, prompt-cache invariants, or security checks to make a change pass.\r
- Verify through the real seam the user depends on: tool API, taskpane UI, bridge endpoint, Office/WPS host, or persisted store.\r
- Keep context progressively disclosed: \`AGENTS.md\` maps to this file and to domain docs instead of becoming a giant manual.\r
\r
## TypeScript contracts\r
\r
Deterministic checks enforce the sharpest rules:\r
\r
- No explicit \`any\` or \`as any\`.\r
- No non-null assertions.\r
- No direct \`unknown\` syntax except the sanctioned boundary marker in \`src/types/dynamic-values.d.ts\`.\r
- No generic object/record guards (\`isRecord\`, \`isObjectValue\`, \`isPlainObject\`, etc.). These hide untyped values flowing too far inward.\r
- \`@ts-ignore\` and \`@ts-nocheck\` are banned. \`@ts-expect-error\` requires a real explanation.\r
- ESLint disable comments must name specific rules and explain the local safety/interop invariant.\r
- Top-level exported APIs and public methods should expose clear contracts. Add return types when inference obscures the contract for future agents.\r
\r
Prefer:\r
\r
\`\`\`ts\r
function parseToolPayload(raw: DynamicValue): ToolPayload {\r
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {\r
    throw new Error("tool payload must be an object");\r
  }\r
  const payload = raw as DynamicObject;\r
  // refine concrete fields here\r
  return { action: String(payload.action) };\r
}\r
\`\`\`\r
\r
Avoid:\r
\r
\`\`\`ts\r
const payload = JSON.parse(text) as ToolPayload;\r
if (isRecord(payload)) return payload;\r
\`\`\`\r
\r
## Boundaries and parsing\r
\r
Boundary input includes JSON, \`Response.json()\`, Office.js/WPS host objects, bridge payloads, local storage, extension sandbox messages, and browser events.\r
\r
Rules:\r
\r
- Decoded JSON/fetch payloads first land as \`DynamicValue\`, then a concrete parser/refiner returns the app type.\r
- Do not cast \`JSON.parse(...)\` or \`response.json()\` directly to app/domain/test types.\r
- A successful parse returns the refined value; do not validate and then keep passing the unrefined object.\r
- Keep protocol DTOs, persistence records, and domain/service values distinct even when their shapes look similar.\r
- Mutating command/request parsers should reject misspelled or obsolete fields unless the sub-object is explicitly extensible.\r
\r
The \`check:boundary-casts\` script enforces the direct-cast rule.\r
\r
## UI and HTML safety\r
\r
- Avoid \`innerHTML\` for dynamic user/tool/session content.\r
- Use DOM APIs (\`textContent\`, \`append\`, \`replaceChildren\`) where practical.\r
- If markup is genuinely needed, use \`setSafeInnerHTML(...)\` from \`src/utils/html.ts\`; escape dynamic text with \`escapeHtml\` / \`escapeAttr\` and include a concrete safety reason.\r
- User-visible UI strings go through \`t()\`. Never call \`t()\` at module scope; language is initialized after imports.\r
- Do not route agent-facing strings through i18n: prompts, tool names/descriptions/schemas, context injection, and compaction text must remain stable English.\r
\r
The \`check:innerhtml\` script keeps raw \`.innerHTML\` out of application code.\r
\r
## Async, side effects, and workflow safety\r
\r
- Promises must be awaited, returned, collected, or explicitly detached with \`void\` where fire-and-forget is intentional.\r
- Preserve cancellation/timeout plumbing (\`AbortSignal\`, bridge shutdown, cleanup callbacks) when editing async paths.\r
- Use bounded concurrency for unbounded/user-sized collections.\r
- Keep retryable mutations idempotent or tied to stable logical identity.\r
- Do not add hidden globals for time, randomness, IDs, workbook state, providers, or settings when a seam can pass the dependency explicitly.\r
\r
## Tests and verification\r
\r
- Prove behavior through public interfaces or real seams; avoid tests that only prove a mock implementation.\r
- For prompt/context/tool-disclosure/session wiring, run \`npm run test:context\`.\r
- For proxy/bridge/auth/HTML safety paths, run \`npm run test:security\`.\r
- For model/provider registry changes, run \`npm run test:models\` and consult \`docs/model-updates.md\`.\r
- For UI/CSS output, use \`src/ui-gallery.html\` and the \`./scripts/ui-verify.sh\` workflow from \`AGENTS.md\`.\r
- For host-sensitive workbook behavior, use the Excel/WPS verification skills named in \`AGENTS.md\`.\r
\r
## Security and observability\r
\r
- Secrets must not enter errors, logs, traces, metrics, snapshots, screenshots, or panic summaries.\r
- Keep strict origin allowlists and proxy target filtering in the bridge/proxy scripts.\r
- Preserve markdown/HTML safety protections (\`installMarkedSafetyPatch\`, \`src/utils/html.ts\`).\r
- Diagnostics should report safe summaries and recovery hints, not arbitrary serialized payloads.\r
\r
## Structural standards for agents\r
\r
- Keep modules cohesive and named for their owned responsibility; avoid new dumping grounds named \`utils\`, \`helpers\`, \`common\`, or \`misc\`.\r
- Prefer one source of truth for registries and cross-surface lists; update every named consumer in the same PR.\r
- Keep prompt-cache-sensitive prefixes stable: deterministic tool order, stable schemas, no timestamps/random IDs in system prompt metadata.\r
- Document new recurring rules here first, then promote repeated violations into deterministic checks.\r
\r
## Active strictness ratchets\r
\r
The repo enables both \`noUncheckedIndexedAccess\` and \`exactOptionalPropertyTypes\`.\r
\r
- Indexed access must be proven with bounds/key checks, iteration patterns (\`entries\`, \`for...of\`), or domain-specific fallbacks. Do not silence it with non-null assertions.\r
- Optional fields should be omitted when absent. Only model \`prop: T | undefined\` when the runtime contract intentionally distinguishes “present with undefined” from “not present”.\r
\r
\`ts-reset\` is not currently used: this repo instead forces decoded JSON/fetch payloads through the explicit \`DynamicValue\` boundary and deterministic boundary-cast checks.\r
\r
## PR checklist\r
\r
Before opening a PR, report:\r
\r
- Which standards surfaces were touched.\r
- Which deterministic checks/tests were run.\r
- Any lint/type/test warnings left intentionally.\r
- Any boundary values still represented as \`DynamicValue\` and why they cannot be parsed closer to the seam.\r
- Any safety helper usage (\`setSafeInnerHTML\`, lint disable, type assertion) and the local invariant that makes it safe.\r
`,me=`# Compaction (\`/compact\`)\r
\r
Pi for Excel runs each chat inside the selected model’s **context window** (e.g. Claude Opus 4.6: 200k tokens). When the conversation grows too large, requests will fail with errors like **“prompt is too long”**.\r
\r
\`/compact\` is the manual escape hatch: it **replaces older history with a structured summary**, while keeping the most recent work verbatim.\r
\r
## Automatic triggers\r
\r
Auto-compaction (enabled by default, \`compaction.enabled\`) uses the shared hard budgets from \`getCompactionThresholds\` and fires at three points:\r
\r
1. **Before a queued prompt** — projected context (current estimate + the new prompt) exceeds the hard trigger.\r
2. **Mid-turn, between tool-loop continuations** — after each completed tool batch, so a single tool-heavy turn can’t overflow a small context window before the next between-prompt check. The in-flight run continues from the compacted history.\r
3. **Context-overflow recovery** — when a run still ends in a provider context-overflow error (e.g. a LiteLLM \`ContextWindowExceededError\`), Pi drops the failed assistant message, compacts, and retries the turn **once**. A second overflow stays in the transcript with an actionable error banner pointing at \`/compact\`.\r
\r
When auto-compaction is disabled, overflow errors surface a banner suggesting \`/compact\`, scoping the request, or a larger-context model — instead of the raw provider error.\r
\r
> Note: Compaction permanently drops older messages from the session (except what’s captured in the summary). If you need a full transcript, run \`/export\` **before** compaction.\r
\r
## When to use \`/compact\`\r
\r
- Context usage is trending high (see the status bar).\r
- You hit a hard failure like \`prompt is too long\` / context window exceeded.\r
- The model starts “forgetting” early decisions.\r
\r
## What \`/compact\` does\r
\r
At a high level, compaction produces a new message list:\r
\r
1. A single **compaction summary** message (structured markdown)\r
2. A **recent tail** of messages kept as-is\r
\r
Everything older than the kept tail is removed.\r
\r
### 1) Find the compaction boundary\r
\r
If the session already contains a \`compactionSummary\` message, we treat it as the boundary:\r
\r
- we summarize only messages **after** the last summary\r
- and we **update** the existing summary instead of stacking multiple summaries\r
\r
### 2) Choose what to keep vs summarize\r
\r
We estimate token sizes using a conservative heuristic (**~chars/4**) and select a cut point so we keep roughly the last **~20,000 tokens** of conversation as a “recent tail”.\r
\r
We also avoid starting the kept tail with a \`toolResult\` message (to keep tool call/result structure sane across providers).\r
\r
### 3) Generate the structured summary\r
\r
We serialize the to-be-summarized messages into a plain transcript:\r
\r
- \`[User]: ...\`\r
- \`[Assistant]: ...\`\r
- \`[Assistant thinking]: ...\` (when present)\r
- \`[Tool result <name>]: ...\`\r
\r
Then we ask the current model to produce a structured checkpoint (or update the previous summary).\r
\r
\`/compact\` supports optional arguments:\r
\r
- \`/compact focus on formulas and sheet names\`\r
\r
Those arguments are appended to the prompt as an “Additional focus”.\r
\r
Compaction also runs a lightweight **memory nudge** on the messages being summarized:\r
\r
- if older user messages include explicit memory cues (for example, "remember this" / "don't forget"), Pi shows a reminder toast before summarization\r
- the summarizer gets extra focus instructions to call out durable memory in **Critical Context** and distinguish:\r
  - behavioral preferences/rules → \`instructions\`\r
  - factual memory → \`notes/\` or workbook-scoped notes\r
\r
### 4) Replace the session messages\r
\r
After summarization succeeds, we replace the in-memory session with:\r
\r
- \`compactionSummary\` (new/updated)\r
- \`...keptTail\`\r
\r
In the UI, the summary is rendered as a collapsible “compact” card.\r
\r
## What the model sees after compaction\r
\r
\`compactionSummary\` is a custom UI message type, but it *is* included in LLM context.\r
\r
Internally it’s converted into a \`user\` message like:\r
\r
\`\`\`text\r
The conversation history before this point was compacted into the following summary:\r
\r
<summary>\r
...\r
</summary>\r
\`\`\`\r
\r
So the next turn’s prompt contains:\r
\r
- the summary (as a single user message)\r
- plus the kept recent tail\r
\r
## Token budgeting (implementation details)\r
\r
We mirror Pi’s compaction defaults:\r
\r
- \`reserveTokens\`: **16,384** (clamped for smaller context windows)\r
- \`keepRecentTokens\`: **20,000** (also clamped)\r
- summary generation \`maxTokens\`: \`floor(0.8 * reserveTokens)\` (then clamped to \`model.maxTokens\`)\r
\r
We also truncate very large message blocks before summarization. If the summarization request still fails with a “prompt too long” error, we retry once with:\r
\r
- more aggressive truncation, and\r
- a larger kept tail (so fewer messages are summarized)\r
\r
## What happens when context is >100%\r
\r
If the status bar shows **>100%** context usage, normal chat turns are likely to fail.\r
\r
Running \`/compact\` will usually still work because it generates a *separate* summarization request built from a bounded subset of messages. If compaction succeeds:\r
\r
- older history is replaced by the summary\r
- the context usage % should drop immediately\r
\r
If compaction fails even after the retry, the fallback is to start a new chat (\`/new\`) and/or export the transcript first (\`/export\`).\r
\r
## Small context windows (custom gateways)\r
\r
Models behind custom gateways often have much smaller windows (32k–65k) than the 128k–200k mainstream models Pi’s defaults are tuned for. Recommendations:\r
\r
- **Set “Max context tokens” accurately** in the gateway settings (\`/settings\` → custom gateway). This single value drives all context budgets: compaction thresholds, tool-output caps, and how many recent tool results are kept verbatim. Overstating it causes hard 400s; understating it wastes capacity.\r
- **Budgets scale automatically** below a 128k window: tool-output truncation caps shrink linearly (e.g. ~25KB instead of 50KB at 65k, floor 8KB / 200 lines), and history shaping keeps fewer verbatim tool results (3 at 65k, floor 2).\r
- **Scope your prompts.** Select the relevant range or name the sheet you care about instead of asking for whole-workbook analysis; large multi-sheet reads consume a small window very quickly.\r
- **Start new chats per task** (\`/new\`) rather than carrying long histories across unrelated tasks.\r
\r
## Status bar interaction\r
\r
The status bar context % is computed from:\r
\r
- the **last successful assistant usage** (includes cached tokens like \`cacheRead/cacheWrite\`), plus\r
- an estimate for any messages after that usage\r
\r
After \`/compact\`, last usage becomes stale (because the message list is rewritten). The UI detects this and temporarily estimates context usage from scratch until a new assistant response provides fresh usage.\r
\r
## Where this is implemented\r
\r
- \`/compact\` implementation: \`src/commands/builtins/export.ts\`\r
- Summary message type: \`src/messages/compaction.ts\`\r
- Injecting summary into LLM context: \`src/messages/convert-to-llm.ts\`\r
- UI rendering of the summary card: \`src/ui/message-renderers.ts\`\r
- Context % display + stale-usage fallback: \`src/taskpane/status-bar.ts\`\r
`,he=`# Context Management Policy (cache-safe)\r
\r
**Status:** Active policy (2026-02-11)  \r
**Scope:** How Pi for Excel builds model context across normal turns, tool loops, and long sessions **without regressing prompt caching**.\r
\r
---\r
\r
## Why this exists\r
\r
We optimize for **answer quality and context headroom first**, then token/cost.\r
\r
In practice, quality drops when we repeatedly inject low-signal context (large tool schemas, stale tool outputs, oversized workbook snapshots), even if caching reduces billed tokens.\r
\r
This policy sets clear guardrails so we can improve context quality while preserving cache performance.\r
\r
### Critical clarification (cache vs context window)\r
\r
- Prompt caching helps **cost/latency** (prefill reuse), but does **not** increase available context window.\r
- Cached tokens still count toward context occupancy for that request.\r
- Optimization decisions must therefore target **context headroom first**, not billed input tokens alone.\r
\r
---\r
\r
## Current baseline (implemented)\r
\r
- Each model call is built from: \`systemPrompt + messages + tools\`.\r
- Tool disclosure is deterministic on every call (including tool-result continuations) in \`src/auth/stream-proxy.ts\` (\`selectToolBundle()\`): when tools are present, runtime currently sends the full tool set.\r
- Runtime capability refresh in \`src/taskpane/init.ts\` now assigns \`agent.state.tools = ...\` only when tool metadata fingerprint changes **or** extension tool revision changes (extension register/unregister/reload), avoiding no-op churn on unrelated refresh passes while preserving schema-stable hot-reload correctness.\r
- Session IDs are stable per chat runtime (\`agent.sessionId\`), which is used by providers for cache continuity.\r
- Status/debug UI already shows payload composition counters (\`systemChars\`, \`toolSchemaChars\`, \`messageChars\`, call count) plus prefix-churn counters (\`prefixChanges\`, split by model/system/tools).\r
- Context window estimation uses provider usage anchored by \`calculateContextTokens()\` (\`input + output + cacheRead + cacheWrite\`) in \`src/utils/context-tokens.ts\`.\r
- Auto-compaction now uses shared hard budgets (\`getCompactionThresholds\`) for earlier quality protection while preserving existing status-bar warning semantics.\r
\r
---\r
\r
## Request-level mental model\r
\r
For each LLM call, payload is rebuilt as:\r
\r
\`systemPrompt + tools + messages\`\r
\r
Implications:\r
\r
- Tool schemas are a **per-request fixed overhead** (not an ever-growing chat-history block).\r
- If tool use must remain possible in a continuation call, tools must be present on that continuation request.\r
- Keeping \`systemPrompt\` + tool bundles stable improves prompt-cache reuse across turns.\r
\r
---\r
\r
## Cache-preserving invariants (must hold)\r
\r
1. **Stable session identity**\r
   - Keep \`agent.sessionId\` stable for the lifetime of a session.\r
\r
2. **Stable base prompt inside a session**\r
   - Treat the base system prompt as immutable during a session.\r
   - Avoid per-turn noise in the system prompt.\r
\r
3. **Deterministic tool schemas**\r
   - Deterministic order for tools/schemas.\r
   - No random IDs/timestamps in tool descriptions/schemas.\r
\r
4. **Dynamic context at the tail**\r
   - Put volatile data (selection, recent edits, latest tool outputs) near the end of message history.\r
\r
5. **Discrete context resets only**\r
   - Compaction should be explicit/discrete, not continuous churn.\r
\r
---\r
\r
## Policy by context layer\r
\r
| Layer | Policy | Reinjection trigger |\r
|---|---|---|\r
| Base system prompt | Keep minimal and stable per session | Every call (provider APIs are request-based) |\r
| Tool schemas | Include a deterministic tool set on every call so continuations can keep using tools (current runtime policy: full set) | Every call |\r
| Workbook structural context | Inject as separate context block (not baked repeatedly into base prompt) | Session start + workbook hash/version change |\r
| Per-turn auto-context (selection + recent changes) | Keep bounded and high-signal | Per user turn when non-empty |\r
| Tool results in model-facing history | Keep fresh full detail short-term, summarize/prune older bulky outputs | On pressure/threshold |\r
| Compaction | Trigger before hard limits to protect quality | Soft and hard thresholds |\r
\r
---\r
\r
## Implementation plan (next slices)\r
\r
### Slice 1 — Payload snapshots (observability first)\r
\r
**Goal:** make optimization decisions with real payload evidence.\r
\r
- Add a small ring buffer of recent request snapshots (debug-only).\r
- Retention defaults:\r
  - keep the latest **24 request snapshots**\r
  - keep latest-context entries for up to **24 sessions**\r
  - rationale: enough history to inspect multi-step tool loops while keeping taskpane memory bounded\r
- Capture, per call:\r
  - call index\r
  - continuation vs first call\r
  - tools included yes/no\r
  - section sizes (system/tool/messages)\r
  - optional provider payload shape via \`onPayload\` (redacted)\r
\r
**Success:** we can compare before/after context composition on real sessions without guesswork.\r
\r
---\r
\r
### Slice 2 — Cache-safe tool disclosure\r
\r
**Goal:** maximize cache reuse and avoid intent-based cache key partitioning.\r
\r
- Keep tool-bundle metadata centralized (\`src/tools/capabilities.ts\`) for shared UI/prompt metadata and future opt-in routing.\r
- Runtime disclosure currently prefers cache continuity over schema minimization: when tools are present, expose \`full\`.\r
- Continuations still include tools on every call so multi-step tool loops remain intact.\r
- **Current rollout (v2):**\r
  - \`none\` when no tools are present\r
  - \`full\` for both core-only and mixed (core + non-core/extension) toolsets\r
\r
**Success:** stable prompt-cache patterns with no capability gaps across turns.\r
\r
---\r
\r
### Slice 3 — Tool-result history shaping\r
\r
**Goal:** cut transcript noise from large tool outputs.\r
\r
- Add model-facing truncation/summarization for older or oversized tool results.\r
- Keep full raw output in UI/tool cards (no loss of user-visible detail).\r
- Keep recency window for exact details (latest N tool results untouched).\r
- **Current rollout (v2):**\r
  - **execution-time guardrail (primary):** global tool-output truncation wrapper on all registered tools with Pi-aligned limits (**50KB UTF-8 bytes** or **2000 lines**, whichever first). For context windows **below 128k**, caps scale linearly with the window (floors: 8KB / 200 lines) — see \`src/context/window-budgets.ts\` (#566).\r
  - **history shaping (secondary):** keep latest **6** tool results untouched (scaled down for <128k windows, e.g. **3** at 65k, floor 2); compact older tool results when payload exceeds **1,200 chars** or contains images; include a deterministic **500-char preview** in compacted form.\r
  - truncated outputs include stable machine metadata (\`details.outputTruncation\`) and best-effort full-output persistence under Files workspace \`.tool-output/...\`.\r
\r
**Success:** lower message-context growth rate with no UX regression.\r
\r
---\r
\r
### Slice 4 — Workbook context invalidation policy\r
\r
**Goal:** refresh structural workbook context only when necessary.\r
\r
- Compute workbook context hash/version from structural signals.\r
- Reinject structural context on hash/version change, workbook switch, or explicit refresh.\r
- Avoid re-sending large workbook snapshots every turn.\r
- **Current rollout (v1):** workbook blueprint removed from base system prompt; injected via auto-context only on initial call, workbook switch, blueprint invalidation, or when compaction removed prior workbook context.\r
- **Lean invalidation policy:** only **structure-impact** tool writes invalidate blueprint context (centralized in \`execution-policy\` + coordinator wrapper), while value/format/comment/view writes do not.\r
\r
**Success:** fewer large context swings; better cache reuse.\r
\r
---\r
\r
### Slice 5 — Compaction tuning + hygiene UX\r
\r
**Goal:** protect quality earlier in long threads.\r
\r
- Tune soft/hard compaction thresholds for earlier quality protection.\r
- Keep compaction summary compact and action-oriented.\r
- Add easier “summarize + start fresh” flow for noisy sessions.\r
- **Current rollout (v2):**\r
  - hard trigger = \`min(contextWindow - reserveTokens, qualityCap)\`\r
  - \`qualityCap\` = **88%** of context window for ≥128k models, **85%** for ≥200k models\r
  - soft warning = max(70% of hard trigger, hard trigger − 5% of context window, min margin 2,048 tokens)\r
  - auto-compaction uses the hard trigger both **before queued prompts** and **mid-turn between tool-loop continuations** (\`Agent.prepareNextTurn\`); status-bar warnings remain on the existing 40%/60% UX thresholds\r
  - runs that still end in a provider **context-overflow error** get one compact-and-retry recovery pass (see \`src/compaction/overflow-recovery.ts\`, #566)\r
  - summarized slices are persisted in a UI-only \`archivedMessages\` bucket with a “Show earlier messages” card (excluded from model context)\r
\r
**Success:** fewer degraded late-thread responses.\r
\r
---\r
\r
## Verification checklist (each slice)\r
\r
- \`npm run check\`\r
- \`npm run build\`\r
- \`npm run test:models\`\r
- Manual Excel smoke test (read/write/format flow)\r
- Real-session payload comparison with debug snapshots:\r
  - tools included where expected by bundle policy (including continuations)\r
  - \`toolSchemaChars\` down (target: meaningful reduction)\r
  - context occupancy trends healthy (\`calculateContextTokens\`: input/output/cacheRead/cacheWrite)\r
  - cache usage remains healthy (\`cacheRead\`/\`cacheWrite\` trend not regressing)\r
\r
---\r
\r
## Non-goals\r
\r
- We are **not** replacing provider caching behavior.\r
- We are **not** changing user-visible tool result text as part of metadata-only slices.\r
- We are **not** introducing transport-level append semantics in this phase.\r
\r
---\r
\r
## #424 investigation updates (current)\r
\r
| Area | Decision | Status | Notes |\r
|---|---|---|---|\r
| 1) Compaction call-shape | **Defer** behavior change | ✅ documented | Keep isolated summarizer request for now. Memo: \`docs/archive/issue-424-compaction-call-shape.md\`. |\r
| 2) Mid-session model switching | **Implement** cache-safe behavior | ✅ shipped (#428, #442) | Default now matches pi-mono (in-place); optional fork-to-new-tab behavior is available as an advanced setting for non-empty sessions. See \`docs/upstream-divergences.md\` §1. |\r
| 3) Mid-session toolset churn | **Implement** targeted stabilization | ✅ shipped (#436), refined (#444) | Runtime skips no-op \`setTools(...)\` updates via fingerprinting and uses extension tool revision tracking for schema-stable hot-reload updates (without blanket eager refreshes). See \`docs/upstream-divergences.md\` §2. |\r
| 4) Mid-session system-prompt churn | **Keep + defer deeper refactor** | ✅ decision recorded | Keep dynamic safety-critical sections (rules, execution mode, connection/integration/skills state) in system prompt for now. Defer stable-base + volatile-message layering until telemetry justifies complexity. |\r
| 5) Side LLM operations (\`llm.complete\`) | **Keep intentionally independent** | ✅ guidance + session-key isolation implemented | Treat extension side-completions as separate from main runtime context; extension calls now use extension-scoped side session keys so observability/prefix churn is isolated from the primary runtime. See \`docs/upstream-divergences.md\` §3. |\r
| 6) Cache observability policy | **Implement v1 workflow policy** | ✅ policy + baseline matrix documented | Use prefix-churn counters + payload snapshots as release/PR smoke signals for context changes. Baselines: \`docs/cache-observability-baselines.md\`. |\r
\r
### Cache observability policy (v1)\r
\r
For context/tool/prompt changes, treat the following as a required investigation checklist (not hard-fail CI gates yet):\r
\r
- Baseline expectations by scenario: \`docs/cache-observability-baselines.md\`\r
- Run-log template: \`docs/release-smoke-runs/templates/context-cache-telemetry-template.md\`\r
\r
1. Enable debug mode and capture a short deterministic session (at least 5 calls including one tool loop).\r
2. Inspect \`prefixChanges\` and reason breakdown (\`model\`, \`systemPrompt\`, \`tools\`) from status/debug snapshots.\r
3. Compare observed \`prefixChangeReasons\` to the baseline scenario matrix.\r
4. Investigate unexpected churn when:\r
   - model changes occur without explicit user/model-selector action,\r
   - system-prompt changes occur without explicit rules/execution-mode/integration/connection/skills updates,\r
   - tool-schema changes occur without explicit integration/extension/tool-config updates.\r
5. Record findings in PR summary when a context-shape change is intentional.\r
\r
## Open decisions\r
\r
1. Exact tool bundle definitions + routing heuristics.\r
2. Tool-result shaping thresholds (size and recency).\r
3. Workbook hash signal set (what counts as structural change).\r
4. Whether to tighten or relax v1 soft/hard compaction budgets by provider/model family after more live-session telemetry.\r
`,ge='# Deploy hosted build on Vercel (maintainers)\r\n\r\nPi for Excel’s taskpane is a static site built by Vite (`dist/`).\r\n\r\nVercel is a good default host because it’s free for OSS/hobby usage and handles HTTPS + caching well.\r\n\r\n## One-time setup\r\n\r\n1. Create a new Vercel project\r\n2. Import `tmustier/pi-for-excel`\r\n3. Framework preset: **Vite** (or “Other”)\r\n4. Build settings:\r\n   - **Build Command:** `npm run build`\r\n   - **Output Directory:** `dist`\r\n\r\nThis repo includes `vercel.json` with:\r\n- `outputDirectory: dist`\r\n- an `ignoreCommand` deploy policy (`node scripts/vercel-ignore-command.mjs`) for `main`, PR previews, and manual deploys\r\n- `/proxy` rewrite to `/proxy.sh` (bootstrap script for `npx pi-for-excel-proxy`)\r\n- a header rule to disable caching for `/src/taskpane.html` to make updates propagate reliably\r\n- an enforced `Content-Security-Policy` on `/src/taskpane.html` (Office.js + provider/auth endpoints + localhost proxy + Pyodide CDN host).\r\n\r\n### `ignoreCommand` policy\r\n\r\nAutomatic deploy behavior is:\r\n- **build** for `main`\r\n- **build** for pull requests (`VERCEL_GIT_PULL_REQUEST_ID` is set)\r\n- **build** for manual deploys (`VERCEL_GIT_COMMIT_REF` is unset)\r\n- **skip** non-PR feature branch pushes\r\n\r\nRegression coverage lives in `tests/vercel-ignore-command.test.mjs` (run via `npm run test:security`).\r\n\r\nIf a host-specific regression appears, temporary rollback is a single-header change:\r\n`Content-Security-Policy` → `Content-Security-Policy-Report-Only`.\r\n\r\n## Production URL\r\n\r\nAfter deploy, you’ll have a production URL like:\r\n\r\n- `https://<project>.vercel.app`\r\n\r\nKeep this URL stable; it becomes the base URL used by `manifest.prod.xml`.\r\n\r\n## Generate / update the production manifest\r\n\r\nThe dev manifest (`manifest.xml`) points at `https://localhost:3141`.\r\n\r\nGenerate the production manifest with the hosted base URL:\r\n\r\n```bash\r\nADDIN_BASE_URL="https://<project>.vercel.app" npm run manifest:prod\r\n```\r\n\r\nThis writes:\r\n- `manifest.prod.xml` (repo root)\r\n- `public/manifest.prod.xml` (so the hosted site can offer a one-click download at `/manifest.prod.xml`)\r\n\r\n## Updates (automatic)\r\n\r\nFor most UI/behavior changes:\r\n- deploy a new build to the same Vercel project\r\n- users get the update automatically next time they open the taskpane\r\n\r\nIf a release requires a manifest change (rare):\r\n- update and redistribute `manifest.prod.xml`\r\n- users re-upload the manifest in Excel\r\n',_e=`# Secure connection bundle template (API-backed extensions)\r
\r
Use this when an extension tool needs API credentials and you want safe, non-chat setup.\r
\r
## Goals\r
\r
- No secrets in chat.\r
- No \`/set-key <secret>\` commands.\r
- Single user setup surface: \`/tools\` → Connections.\r
- Host-injected auth for \`api.http.fetch\` by default.\r
- Keep extension code small and easy to audit.\r
\r
## Default architecture (recommended)\r
\r
1. Register a connection with \`secretFields\` + \`httpAuth\`.\r
2. Mark tools with \`requiresConnection\`.\r
3. User saves credentials in \`/tools\` → Connections.\r
4. Tool calls \`api.http.fetch(url, { connection: "<id>" })\`.\r
5. Host injects auth headers and enforces \`allowedHosts\`.\r
\r
No custom secret widget is required.\r
\r
---\r
\r
## Copy/paste template (single-file extension module)\r
\r
\`\`\`js\r
const EXT = {\r
  connectionId: "acme",\r
  connectionTitle: "Acme API",\r
  capability: "query Acme records",\r
  toolName: "acme_lookup",\r
  endpointBaseUrl: "https://api.acme.com/v1",\r
};\r
\r
function asNonEmptyString(value) {\r
  if (typeof value !== "string") return null;\r
  const trimmed = value.trim();\r
  return trimmed.length > 0 ? trimmed : null;\r
}\r
\r
export function activate(api) {\r
  api.connections.register({\r
    id: EXT.connectionId,\r
    title: EXT.connectionTitle,\r
    capability: EXT.capability,\r
    authKind: "api_key",\r
    secretFields: [{\r
      id: "apiKey",\r
      label: "API key",\r
      required: true,\r
      maskInUi: true,\r
    }],\r
    httpAuth: {\r
      placement: "header",\r
      headerName: "Authorization",\r
      valueTemplate: "Bearer {apiKey}",\r
      allowedHosts: ["api.acme.com"],\r
    },\r
    setupHint: "Open /tools → Connections → Extension connections",\r
  });\r
\r
  api.registerTool(EXT.toolName, {\r
    description: \`Lookup data from \${EXT.connectionTitle}\`,\r
    parameters: {\r
      type: "object",\r
      properties: {\r
        query: { type: "string", description: "Search query" },\r
      },\r
      required: ["query"],\r
      additionalProperties: false,\r
    },\r
    requiresConnection: [EXT.connectionId],\r
    async execute(params) {\r
      const query = asNonEmptyString(params.query);\r
      if (!query) {\r
        return {\r
          content: [{ type: "text", text: "Missing required query." }],\r
        };\r
      }\r
\r
      const response = await api.http.fetch(\r
        \`\${EXT.endpointBaseUrl}/search?q=\${encodeURIComponent(query)}\`,\r
        {\r
          method: "GET",\r
          connection: EXT.connectionId,\r
        },\r
      );\r
\r
      return {\r
        content: [{ type: "text", text: response.body }],\r
        details: { status: response.status },\r
      };\r
    },\r
  });\r
}\r
\`\`\`\r
\r
---\r
\r
## Escape hatch (advanced only): \`connections.getSecrets\`\r
\r
If you cannot use header injection (for example SDK bootstrap, custom signing/HMAC), you can read raw secrets:\r
\r
\`\`\`js\r
const secrets = await api.connections.getSecrets("acme");\r
\`\`\`\r
\r
Notes:\r
- gated by capability: \`connections.secrets.read\`\r
- prefer host-injected auth whenever possible\r
- never echo/log secret values\r
\r
## Bridge recommendation for assistant-driven API development\r
\r
The extension can run without local bridges, but implementation/debugging is easier when the assistant can run local commands.\r
\r
- **Preferred:** Python bridge (\`python-bridge\` skill) for API probes, payload transforms, and deterministic scripts.\r
- **Fallback:** tmux bridge (\`tmux-bridge\` skill) for \`curl\`, Node scripts, and CLI checks.\r
- If neither bridge is available, proceed with scaffolding and call out reduced verification.\r
\r
## What to customize\r
\r
- \`connectionId\`, \`connectionTitle\`, \`capability\`\r
- \`toolName\`, \`endpointBaseUrl\`\r
- \`httpAuth.headerName\` / \`valueTemplate\`\r
- \`httpAuth.allowedHosts\`\r
- request URL/payload mapping in \`execute\`\r
\r
## Assistant checklist\r
\r
- Do not ask users for secrets in chat.\r
- Keep secret entry in \`/tools\` → Connections.\r
- Use \`requiresConnection\` for API tools.\r
- Prefer \`api.http.fetch(..., { connection })\` over manual header construction.\r
- Use \`connections.getSecrets\` only when host-injected auth cannot support the integration.\r
`,ve=`# Extensions (MVP authoring guide)\r
\r
Pi for Excel supports runtime extensions that can register commands/tools, render UI in the sidebar, and use mediated host capabilities (LLM, HTTP, storage, clipboard, agent steering/context, skills, downloads).\r
\r
> Status: shipped with feature flags for advanced controls. Inline-code and remote-URL extensions run in sandbox runtime by default; built-in/local-module extensions stay on host runtime. Roll back untrusted sources to host runtime only via \`/experimental on extension-sandbox-rollback\`. Additive Widget API v2 is feature-flagged via \`/experimental on extension-widget-v2\`.\r
\r
## Quick start\r
\r
1. Open the manager with:\r
   - \`/extensions\`\r
2. Install one of:\r
   - **Pasted code** (recommended for quick prototypes)\r
   - **URL module** (requires explicit unsafe opt-in)\r
3. Enable/disable/reload/uninstall from the same manager.\r
4. Review and edit capability permissions per extension (changes auto-reload enabled extensions).\r
\r
## Create extensions directly from chat\r
\r
You can ask Pi to build and install an extension without leaving the conversation.\r
\r
Example prompt:\r
\r
\`\`\`txt\r
Create an extension named "Quick KPI" that adds /kpi-summary.\r
The command should read the active sheet, find numeric columns, and show a small widget with totals.\r
Then install it.\r
\`\`\`\r
\r
Pi can use the \`extensions_manager\` tool to:\r
- list installed extensions\r
- install an extension from generated code\r
- enable/disable, reload, and uninstall extensions\r
\r
## Install source types\r
\r
| Source | How to use | Default policy |\r
|---|---|---|\r
| Local module specifier | Built-ins/programmatic installs (not currently exposed in \`/extensions\` UI) | ✅ allowed |\r
| Blob URL (pasted code) | \`/extensions\` → install code (stored in settings, loaded via blob URL + dynamic import) | ✅ allowed |\r
| Remote HTTP(S) URL | \`/extensions\` → install URL | ❌ blocked by default |\r
\r
Enable remote URLs only if you trust the code source:\r
\r
\`\`\`txt\r
/experimental on remote-extension-urls\r
\`\`\`\r
\r
## Module contract\r
\r
An extension module must export \`activate(api)\` (named export or default export).\r
\r
\`\`\`ts\r
export function activate(api) {\r
  // register commands/tools/UI\r
}\r
\`\`\`\r
\r
Optional cleanup hooks:\r
\r
- \`activate(api)\` may return:\r
  - \`void\`\r
  - a cleanup function\r
  - an array of cleanup functions\r
- Module may also export \`deactivate()\`\r
\r
On disable/reload/uninstall, Pi runs cleanup functions (reverse order), then \`deactivate()\`.\r
\r
## API surface (\`ExcelExtensionAPI\`)\r
\r
### \`registerCommand(name, { description, handler, busyAllowed? })\`\r
Registers a slash command.\r
\r
- \`busyAllowed\` controls whether the command can run while Pi is actively streaming/busy.\r
- Default: \`true\` for extension commands.\r
- Set \`busyAllowed: false\` when the command should wait until Pi is idle.\r
\r
### \`registerTool(name, toolDef)\` / \`unregisterTool(name)\`\r
Registers or removes an agent-callable tool.\r
\r
Notes:\r
- \`parameters\` should be a JSON-schema/TypeBox-compatible object.\r
- In sandbox runtime, plain JSON schema objects are accepted and wrapped safely by the host bridge.\r
- Tool names must not conflict with core built-in tools.\r
- Tool names must be unique across enabled extensions.\r
- \`toolDef.requiresConnection\` can be a string or string[] of connection ids.\r
  - IDs are owner-qualified automatically (for extension \`ext.foo\`, \`"apollo"\` becomes \`"ext.foo.apollo"\`).\r
  - Required connections are preflight-checked before tool execution.\r
\r
### \`connections\`\r
Connection registration + credential lifecycle APIs:\r
- \`connections.register(definition)\`\r
- \`connections.unregister(connectionId)\`\r
- \`connections.list()\` / \`connections.get(connectionId)\`\r
- \`connections.setSecrets(connectionId, secrets)\` / \`connections.clearSecrets(connectionId)\`\r
- \`connections.markValidated(connectionId)\` / \`connections.markInvalid(connectionId, reason)\`\r
- \`connections.markStatus(connectionId, status, reason?)\`\r
- \`connections.getSecrets(connectionId)\` (**escape hatch**; gated by \`connections.secrets.read\`)\r
\r
Use this to declare extension-specific connection requirements (capability + secret fields), store credentials securely in host-managed local settings, and surface deterministic setup/auth states to the assistant.\r
\r
Default recommendation:\r
- Prefer host-managed auth injection (\`http.fetch(..., { connection: "..." })\`) so extension code does not handle raw secrets.\r
- Use \`connections.getSecrets(...)\` only for advanced/non-standard auth flows (for example SDK bootstrap or custom request signing).\r
\r
#### User setup via \`/tools → Connections\`\r
\r
Registered extension connections appear automatically in the \`/tools\` overlay under **Extension connections** (between Web search and MCP servers). Each connection renders as a card with:\r
\r
- Status badge: **Connected** / **Not configured** / **Invalid** / **Error**\r
- Secret field inputs (empty by default; \`✓ Saved\` indicator when a value exists)\r
- Save (merge-patch — only entered fields are updated) and Clear actions\r
- Error callout when the last tool call triggered an auth failure\r
\r
The section is hidden when no extensions are installed and shows an empty state when extensions are installed but none have registered connections.\r
\r
#### \`definition.httpAuth\` (host-injected auth)\r
\r
Optional connection definition block for \`http.fetch(..., { connection })\`:\r
\r
\`\`\`ts\r
httpAuth: {\r
  placement: "header",\r
  headerName: "Authorization",\r
  valueTemplate: "Bearer {apiKey}",\r
  allowedHosts: ["api.example.com"],\r
}\r
\`\`\`\r
\r
Rules:\r
- \`placement\` currently supports \`"header"\` only.\r
- \`valueTemplate\` placeholders (\`{...}\`) must reference declared \`secretFields\` ids.\r
- \`allowedHosts\` is required and uses exact host matching for safe auth injection.\r
\r
### \`models.registerProvider(definition)\` / \`models.unregisterProvider(id)\` / \`models.refresh()\`\r
\r
Registers a declarative model provider with the browser-native Pi AI runtime.\r
\r
Provider definitions include:\r
\r
- \`id\` and \`name\`\r
- a supported Pi API: \`openai-completions\`, \`openai-responses\` or \`anthropic-messages\`\r
- \`baseUrl\`\r
- zero or more baseline \`models\`\r
- optional \`modelsUrl\` for dynamic catalogue discovery (OpenAI-compatible providers default to \`<baseUrl>/models\`)\r
- either an extension-owned \`connection\` plus \`apiKeySecret\`, or \`allowKeyless: true\`\r
\r
The host owner-qualifies provider ids (\`acme\` becomes \`ext.<extension-id>.acme\`), persists discovered catalogues in IndexedDB, and removes the provider when the extension unloads. Registered providers participate in the normal model selector, session restore, default-model reconciliation and streaming path.\r
\r
Credentials remain host-owned. The extension declares which connection secret contains the API key, but discovery and model requests read it inside the host. The provider's \`baseUrl\` and \`modelsUrl\` hosts must both appear in the connection's exact \`httpAuth.allowedHosts\` list. Extensions cannot supply custom stream handlers. Cached discovery results are rebound to the provider's current API and base URL before use, so an endpoint change cannot reuse stale transport headers or route a new credential to the previous host.\r
\r
Dynamic catalogue responses are limited to 2 MiB, 2,000 entries and 256 characters per model ID. Rejected or unavailable refreshes retain the last safe catalogue and configured baseline. Unloading a provider aborts its in-flight discovery before cache deletion so a delayed response cannot restore stale data.\r
\r
\`\`\`ts\r
export function activate(api) {\r
  api.connections.register({\r
    id: "account",\r
    title: "Acme model account",\r
    capability: "model inference",\r
    authKind: "api_key",\r
    secretFields: [{ id: "apiKey", label: "API key", required: true }],\r
    httpAuth: {\r
      placement: "header",\r
      headerName: "Authorization",\r
      valueTemplate: "Bearer {apiKey}",\r
      allowedHosts: ["models.acme.example"],\r
    },\r
  });\r
\r
  api.models.registerProvider({\r
    id: "acme",\r
    name: "Acme models",\r
    api: "openai-responses",\r
    baseUrl: "https://models.acme.example/v1",\r
    models: [{\r
      id: "acme-1",\r
      contextWindow: 128_000,\r
      maxTokens: 16_000,\r
    }],\r
    connection: "account",\r
    apiKeySecret: "apiKey",\r
  });\r
}\r
\`\`\`\r
\r
\`models.refresh()\` forces a remote refresh of configured dynamic providers. Cache restoration remains available when the add-in starts offline.\r
\r
When Pi for Excel's CORS proxy is enabled, extension-provider discovery and inference use it too. The proxy remains independently fail-closed: its deployment allowlist must permit the provider host, in addition to the extension connection's exact host allowlist.\r
\r
### \`agent\`\r
Agent API surface:\r
- \`agent.raw\` (host runtime only; capability-gated)\r
- \`agent.injectContext(content)\`\r
- \`agent.steer(content)\`\r
- \`agent.followUp(content)\`\r
\r
### \`llm.complete(request)\`\r
Host-mediated LLM completion. Supports optional model override (\`provider/modelId\` or model id), optional \`systemPrompt\`, and \`messages\` (\`user\`/\`assistant\`).\r
\r
Cache/prompt-shape guidance for extension authors:\r
- Treat \`llm.complete\` as an **independent side completion** by default (separate from the main chat loop/tool prefix).\r
- Host runtime uses an extension-scoped side session key for \`llm.complete\`, so side-call churn is isolated from the primary runtime session telemetry.\r
- Keep \`systemPrompt\` short and stable across repeated extension calls when possible.\r
- Put volatile data in \`messages\` rather than rewriting \`systemPrompt\` every call.\r
- Use \`agent.injectContext\` / \`agent.steer\` when you need to influence the primary runtime conversation instead of emulating it through \`llm.complete\`.\r
\r
### \`http.fetch(url, options?)\`\r
Host-mediated outbound HTTP fetch with security policy enforcement.\r
\r
Options include:\r
- \`method\`, \`headers\`, \`body\`, \`timeoutMs\`\r
- optional \`connection\` id for host-managed auth injection\r
\r
When \`connection\` is provided:\r
- host qualifies and validates ownership (\`ext.<id>.<connection>\`)\r
- connection status must be \`connected\`\r
- request host must match \`definition.httpAuth.allowedHosts\`\r
- auth headers are injected from stored connection secrets\r
- 401/403 responses mark the connection as runtime auth-failed and surface structured connection errors\r
\r
### \`storage.get/set/delete/keys\`\r
Persistent extension-scoped key/value storage.\r
\r
### \`clipboard.writeText(text)\`\r
Writes plain text to clipboard via host bridge.\r
\r
### \`skills.list/read/install/uninstall\`\r
Read bundled+external skills, and install/uninstall external skills.\r
\r
### \`download.download(filename, content, mimeType?)\`\r
Triggers a browser download.\r
\r
### \`onAgentEvent(handler)\`\r
Subscribe to runtime events (returns unsubscribe function).\r
\r
### \`overlay.show(el)\` / \`overlay.dismiss()\`\r
Show or dismiss a full-screen overlay.\r
\r
### \`widget.upsert(spec)\` / \`widget.remove(id)\` / \`widget.clear()\` (Widget API v2)\r
Primary widget lifecycle API (feature-flagged):\r
- \`upsert\` creates/updates by stable \`spec.id\`\r
- \`remove\` unmounts one widget by id\r
- \`clear\` unmounts all widgets owned by the extension\r
\r
Enable with:\r
\r
\`\`\`txt\r
/experimental on extension-widget-v2\r
\`\`\`\r
\r
\`upsert(spec)\` supports optional metadata: \`title\`, \`placement\` (\`above-input\` | \`below-input\`), \`order\`, \`collapsible\`, \`collapsed\`, \`minHeightPx\`, \`maxHeightPx\`.\r
\r
Widget API v2 host behavior:\r
- \`collapsible: true\` renders a built-in header toggle (expand/collapse) for predictable UX.\r
- Omitted optional fields preserve prior widget metadata on upsert (title/placement/order/collapse/size).\r
- \`minHeightPx\` / \`maxHeightPx\` are clamped to safe host bounds (\`72..640\` px).\r
- If both bounds are set and \`maxHeightPx < minHeightPx\`, host coerces \`maxHeightPx\` up to \`minHeightPx\`.\r
- Pass \`null\` for \`minHeightPx\` / \`maxHeightPx\` to clear a previously set bound while keeping other widget metadata unchanged.\r
- Use stable, extension-local ids (\`"main"\`, \`"summary"\`, \`"warnings"\`, etc.) and call \`api.widget.clear()\` for explicit in-session teardown when needed.\r
\r
#### Widget API v2 best practices\r
\r
- Keep widget ids stable and semantic; avoid random ids each render.\r
- Use content-only refreshes (\`upsert({ id, el })\`) when layout metadata is unchanged.\r
- Put long content in bounded cards (\`maxHeightPx\`) so chat/input layout stays predictable.\r
- Prefer host collapse controls (\`collapsible\`) over custom hide/show chrome where possible.\r
- Use \`placement: "below-input"\` sparingly (for low-priority/persistent helper widgets).\r
\r
#### Widget API v2 multi-widget example\r
\r
\`\`\`ts\r
export function activate(api) {\r
  const renderSummary = () => {\r
    const el = document.createElement("div");\r
    el.textContent = "Summary: 4 checks passed";\r
    api.widget.upsert({\r
      id: "summary",\r
      el,\r
      title: "Sheet summary",\r
      order: 0,\r
      collapsible: true,\r
      collapsed: false,\r
      minHeightPx: 96,\r
      maxHeightPx: 220,\r
    });\r
  };\r
\r
  const renderWarnings = () => {\r
    const el = document.createElement("div");\r
    el.textContent = "Warnings: 2 outliers detected";\r
    api.widget.upsert({\r
      id: "warnings",\r
      el,\r
      title: "Warnings",\r
      placement: "below-input",\r
      order: 10,\r
      collapsible: true,\r
      collapsed: true,\r
    });\r
  };\r
\r
  renderSummary();\r
  renderWarnings();\r
\r
  return () => {\r
    api.widget.clear();\r
  };\r
}\r
\`\`\`\r
\r
### \`toast(message)\`\r
Show a short toast notification.\r
\r
## Example extension\r
\r
\`\`\`ts\r
export function activate(api) {\r
  api.registerCommand("hello_ext", {\r
    description: "Say hello from extension",\r
    handler: () => {\r
      api.toast("Hello from extension 👋");\r
    },\r
  });\r
\r
  const schema = {\r
    type: "object",\r
    properties: {\r
      text: { type: "string", description: "Text to echo" },\r
    },\r
    required: ["text"],\r
    additionalProperties: false,\r
  };\r
\r
  api.registerTool("echo_text", {\r
    description: "Echo text back",\r
    parameters: schema,\r
    async execute(params) {\r
      const text = typeof params.text === "string" ? params.text : "";\r
      return {\r
        content: [{ type: "text", text: \`Echo: \${text}\` }],\r
        details: { length: text.length },\r
      };\r
    },\r
  });\r
\r
  const onTurnEnd = api.onAgentEvent((ev) => {\r
    if (ev.type === "turn_end") {\r
      // optional event handling\r
    }\r
  });\r
\r
  return () => {\r
    onTurnEnd();\r
    api.widget.clear();\r
    api.overlay.dismiss();\r
  };\r
}\r
\`\`\`\r
\r
## Permission review/revoke\r
\r
The \`/extensions\` manager shows capability toggles per installed extension.\r
\r
- Install from URL/code asks for confirmation and shows the default granted permissions.\r
- Enabling an extension with higher-risk grants prompts for confirmation.\r
- Toggling a permission updates stored grants in \`extensions.registry.v2\`.\r
- If the extension is enabled, Pi reloads it immediately so revokes/grants take effect right away.\r
- If \`/experimental on extension-permissions\` is off, configured grants are still saved but not enforced until you enable the flag.\r
\r
High-risk capabilities include:\r
- \`tools.register\`\r
- \`models.register\`\r
- \`agent.read\`\r
- \`agent.events.read\`\r
- \`llm.complete\`\r
- \`http.fetch\`\r
- \`agent.context.write\`\r
- \`agent.steer\`\r
- \`agent.followup\`\r
- \`skills.write\`\r
- \`connections.readwrite\`\r
- \`connections.secrets.read\`\r
\r
## Sandbox runtime default + rollback kill switch\r
\r
Default behavior:\r
- inline-code and remote-URL extensions run in an iframe sandbox runtime\r
- built-in/local-module extensions stay on host runtime\r
- \`/extensions\` shows runtime mode per extension\r
\r
If maintainers need an emergency rollback path, enable host-runtime fallback for untrusted sources:\r
\r
\`\`\`txt\r
/experimental on extension-sandbox-rollback\r
\`\`\`\r
\r
Disable rollback and return to default sandbox routing:\r
\r
\`\`\`txt\r
/experimental off extension-sandbox-rollback\r
\`\`\`\r
\r
You can also toggle this in \`/extensions\` via the **Sandbox runtime (default for untrusted sources)** card.\r
\r
Current sandbox bridge limitations (intentional for this slice):\r
- \`api.agent.raw\` is not available in sandbox runtime (use bridged \`injectContext/steer/followUp\`)\r
- widget/overlay rendering uses a **structured, sanitized UI tree** (no raw HTML / no \`innerHTML\`)\r
- interactive callbacks are limited to explicit action markers (\`data-pi-action\`), which dispatch click events back inside sandbox runtime\r
- Widget API v2 (\`widget.upsert/remove/clear\`) is available only when \`extension-widget-v2\` is enabled\r
\r
## Local module authoring (repo contributors)\r
\r
Local module specifiers are used for built-ins (for example the seeded Snake extension).\r
\r
For built-in/repo extensions:\r
\r
1. Add a file under \`src/extensions/*.ts\`\r
2. Export \`activate(api)\`\r
3. Register/load it through app/runtime wiring (the \`/extensions\` UI currently exposes URL + pasted-code installs)\r
\r
Production builds only bundle local extension modules matched by \`src/extensions/*.{ts,js}\`.\r
If a local specifier is not bundled, loading fails with a clear error.\r
\r
## Troubleshooting\r
\r
- **"Extension module \\"...\\" must export an activate(api) function"**\r
  - Missing/invalid export.\r
- **"Remote extension URL imports are disabled by default"**\r
  - Enable with \`/experimental on remote-extension-urls\`.\r
- **"Local extension module \\"...\\" was not bundled"**\r
  - Local module path is outside bundled extension files.\r
- **Command/tool already registered**\r
  - Name conflicts with built-in or another extension.\r
- **Cleanup failure during disable/reload**\r
  - Check extension cleanup functions and optional \`deactivate()\`.\r
\r
## Security notes (important)\r
\r
- Extensions can read/write workbook data through registered tools and host APIs.\r
- Remote URL loading is intentionally off by default.\r
- Untrusted extension sources (inline/remote) run in sandbox runtime by default.\r
- Built-in/local-module extensions remain on host runtime.\r
- Capability gates can be enabled with \`/experimental on extension-permissions\`.\r
- Rollback kill switch for untrusted host-runtime fallback: \`/experimental on extension-sandbox-rollback\`.\r
`,ye=`# Files Workspace\r
\r
The Files overlay provides a unified view of all files available to the agent during a session. Files can come from multiple sources depending on the host environment.\r
\r
## Storage backends\r
\r
| Backend | Key | When used |\r
|---------|-----|-----------|\r
| **OPFS** (Origin Private File System) | \`opfs\` | Default in all browser-based hosts. Sandboxed, persistent per origin. |\r
| **Native directory** | \`native-directory\` | When the user connects a local folder via the File System Access API. |\r
| **In-memory** | \`memory\` | Non-browser / test environments. |\r
\r
The workspace manager selects a backend automatically on startup:\r
\r
1. If a persisted native directory handle exists and permission is still granted → \`native-directory\`\r
2. If OPFS is available → \`opfs\`\r
3. Otherwise → \`memory\`\r
\r
When a native directory is connected, both the OPFS workspace and the native directory are listed together as dual sources. Files from the connected folder appear in a dedicated section.\r
\r
## Connected folders\r
\r
Connected-folder mode lets users link a local directory so the agent can read project files directly. It relies on the **File System Access API** (\`showDirectoryPicker\`), which is only available in Chromium-based browsers.\r
\r
### Host compatibility matrix\r
\r
| Host | Engine | \`showDirectoryPicker\` | Connect folder button |\r
|------|--------|----------------------|----------------------|\r
| Excel Online (Chrome / Edge) | Chromium | ✅ Supported | Visible |\r
| Excel Online (Firefox) | Gecko | ❌ Not supported | Hidden |\r
| Excel Online (Safari) | WebKit | ❌ Not supported | Hidden |\r
| Excel desktop (macOS) | WKWebView | ❌ Not supported | Hidden |\r
| Excel desktop (Windows) | WebView2 (Chromium) | ⚠️ Varies by version | Auto-detected |\r
\r
### Behavior in unsupported hosts\r
\r
When \`showDirectoryPicker\` is unavailable:\r
\r
- \`backendStatus.nativeSupported\` is \`false\`\r
- The **Connect folder** button is **hidden** — users never see a broken or confusing control\r
- The workspace uses OPFS (or in-memory) as the sole storage backend\r
- All other Files overlay features (upload, download, preview, rename, delete) work normally\r
\r
### Behavior in supported hosts\r
\r
When \`showDirectoryPicker\` is available:\r
\r
- The **Connect folder** button is visible and enabled\r
- Clicking it opens the OS directory picker\r
- Once connected, the button shows **Connected ✓** (disabled)\r
- Files from the connected directory appear in a separate section labelled with the folder name\r
- The directory handle is persisted so it can be restored on next session (permission permitting)\r
\r
## Related\r
\r
- [PR #356](https://github.com/tmustier/pi-for-excel/pull/356) — Phase 2 dual-source connected-folder sections\r
- [PR #361](https://github.com/tmustier/pi-for-excel/pull/361) — Hide connect-folder action when unsupported\r
- [PR #362](https://github.com/tmustier/pi-for-excel/pull/362) — Centralize connect-folder button state\r
- [Issue #360](https://github.com/tmustier/pi-for-excel/issues/360) — Decision: keep feature, hide when unsupported\r
`,be=`# Install Pi for Excel\r
\r
> 中文用户:简要中文安装与模型配置指南见 [README.zh-CN.md](../README.zh-CN.md)。\r
\r
No coding or dev tools required — just download one file and add it to Excel.\r
\r
---\r
\r
## 1) Download the manifest file\r
\r
Download this file and save it somewhere you can find it (e.g. your Desktop):\r
\r
👉 **[manifest.prod.xml](https://pi-for-excel.vercel.app/manifest.prod.xml)**\r
\r
<details>\r
<summary>Alternate download links (if the above is unavailable)</summary>\r
\r
- Latest release: https://github.com/tmustier/pi-for-excel/releases/latest\r
- Direct repo copy: https://github.com/tmustier/pi-for-excel/blob/main/manifest.prod.xml\r
\r
</details>\r
\r
---\r
\r
## 2) Add it to Excel\r
\r
### macOS\r
\r
1. Open Finder and press **Cmd + Shift + G** (Go to Folder)\r
2. Paste this path and press Enter:\r
   \`\`\`\r
   ~/Library/Containers/com.microsoft.Excel/Data/Documents/wef\r
   \`\`\`\r
3. Copy \`manifest.prod.xml\` into that folder\r
4. Quit Excel completely (Cmd + Q) and reopen it\r
5. Go to **Insert → My Add-ins** — you should see **Pi for Excel** listed. Click it to register the add-in.\r
6. Now look for the **Add-ins** button on the far right of the **Home** ribbon tab (it looks like four orange squares). Click it, then click **Pi for Excel** to open the sidebar.\r
\r
   <img src="../public/assets/add-ins-button.png" width="200" alt="Add-ins button in the Home ribbon tab" />\r
   <img src="../public/assets/add-ins-dropdown.png" width="200" alt="Pi for Excel in the Add-ins dropdown" />\r
\r
> **Folder doesn't exist?** Create it first — open Terminal and run:\r
> \`\`\`bash\r
> mkdir -p ~/Library/Containers/com.microsoft.Excel/Data/Documents/wef\r
> \`\`\`\r
> Then repeat from step 3.\r
\r
For more detail, see [Microsoft's guide for Mac](https://learn.microsoft.com/en-us/office/dev/add-ins/testing/sideload-an-office-add-in-on-mac).\r
\r
### Windows\r
\r
You can try to install and run this on Windows — it might work!\r
\r
1. Open Excel\r
2. Go to **Insert → My Add-ins**\r
3. Click **Upload My Add-in…**\r
4. Select the \`manifest.prod.xml\` file you downloaded\r
5. Click **Open Pi** in the ribbon\r
\r
> ⚠️ Use **Upload My Add-in…** for \`manifest.prod.xml\`.\r
> Do **not** import it via **Manage → XML Expansion Packs** — that is a legacy Excel path and can surface misleading certificate errors for Office add-in manifests.\r
\r
For more detail, see [Microsoft's guide for Windows](https://learn.microsoft.com/en-us/office/dev/add-ins/testing/sideload-office-add-ins-for-testing).\r
\r
### Excel on the Web (Office Online)\r
\r
> **Community-contributed — not officially tested.** These steps were provided by a contributor and may not match every Office 365 tenant. If something looks different, see [Microsoft's sideloading guide for Office on the web](https://learn.microsoft.com/en-us/office/dev/add-ins/testing/sideload-office-add-ins-for-testing#manually-sideload-an-add-in-to-office-on-the-web).\r
\r
1. Open **[Excel (Web)](https://www.office.com/launch/excel)** in your browser  \r
2. Select an existing workbook or create a new Excel file  \r
3. In the **Home** tab (Start ribbon), click **Add-ins** on the right side  \r
4. Click **More Add-ins**  \r
5. Go to **My Add-ins**  \r
6. Click **Manage My Add-ins**  \r
7. Click **Upload My Add-in**  \r
8. Upload the \`manifest.prod.xml\` file  \r
\r
> ⚠️ On Excel Web, the add-in can disappear after several days. If that happens, repeat the upload steps above.\r
\r
---\r
\r
## 3) First-run check\r
\r
1. Open the taskpane (click the **Add-ins** button in the Home ribbon tab, then click **Pi for Excel**)\r
2. Connect a provider (see below)\r
3. Send a test prompt, e.g.:\r
   - \`What sheet am I currently on?\`\r
   - \`Summarize my current selection\`\r
\r
If you get a response, install is complete.\r
\r
---\r
\r
## 4) Connect a provider\r
\r
### Recommended (easiest): API key\r
\r
For most users, API keys are the smoothest setup and usually do **not** need the proxy.\r
\r
1. In Pi, run \`/login\` (or use the welcome screen)\r
2. Expand a provider row (OpenAI, Google Gemini, Anthropic, etc.)\r
3. Paste your API key\r
4. Click **Save**\r
\r
### Custom OpenAI-compatible gateway (company or local)\r
\r
Use this when your org exposes an OpenAI-compatible endpoint (or for local OpenAI-compatible servers).\r
\r
1. In Pi, open \`/settings\`\r
2. Under **Custom OpenAI-compatible gateways**, set:\r
   - **Endpoint** (base URL)\r
   - **Model** (model ID)\r
   - **API key** (optional for some local servers)\r
3. Save the gateway, then choose its model from \`/model\`\r
\r
Notes:\r
- If your gateway is publicly reachable over HTTPS, you can usually connect directly (no proxy).\r
- For localhost/private endpoints via the local proxy, you may need to configure proxy host policy env vars (for example \`ALLOWED_TARGET_HOSTS\`, \`ALLOW_LOOPBACK_TARGETS\`, or \`ALLOW_PRIVATE_TARGETS\`) when starting \`pi-for-excel-proxy\`.\r
\r
### OAuth / account login (Anthropic, OpenAI ChatGPT, Google Code Assist/Antigravity, GitHub Copilot)\r
\r
1. In \`/login\`, click **Login with …**\r
2. Complete login in the browser window that opens\r
3. Return to Excel and complete any prompt shown\r
   - With the local proxy running, ChatGPT, Anthropic, and Google OAuth should continue automatically after the browser redirects to localhost.\r
   - If automatic capture is unavailable, your browser may land on a page that says **"can't be reached"** — that's normal! Copy the full URL from the browser address bar and paste it when prompted in Pi for Excel.\r
   - Some Google workspace tiers may also ask for a Google Cloud project ID during setup\r
\r
If login fails with a CORS/network error, follow the next section.\r
\r
---\r
\r
## OAuth logins and CORS proxy\r
\r
Some OAuth/token endpoints are blocked by CORS inside Office webviews (especially on macOS WKWebView).\r
\r
Typical symptoms:\r
- \`Login was blocked by browser CORS\`\r
- \`Load failed\`\r
- \`Failed to fetch\`\r
\r
> **Managed / org rollout?** Instead of a proxy on every machine, IT can host one central proxy for everyone — see [Org-hosted central CORS proxy](./central-proxy.md).\r
\r
### What to do\r
\r
1. Run a local HTTPS proxy on the same machine as Excel (defaults to \`https://localhost:3003\`):\r
\r
> ⚠️ **You may be asked for your Mac password** during this step. The proxy creates a local security certificate so Excel can talk to it securely. This is a one-time setup. If you are not an admin on this machine, ask your IT team to run this step for you.\r
\r
If you already have Node.js:\r
\r
\`\`\`bash\r
npx -y pi-for-excel-proxy@latest\r
\`\`\`\r
\r
If you do not have Node.js (or are unsure):\r
\r
\`\`\`bash\r
curl -fsSL https://piforexcel.com/proxy | sh\r
\`\`\`\r
\r
2. In Pi, open \`/settings\` → **Proxy**:\r
   - enable **Proxy**\r
   - set URL to the URL printed by the proxy (normally \`https://localhost:3003\`; if 3003 is busy for another service, it will choose a random free port and print that URL)\r
\r
3. Retry OAuth login\r
\r
Quick proxy sanity check (advanced):\r
- In Terminal, run:\r
\r
\`\`\`bash\r
curl -k -i -s \\\r
  'https://localhost:3141/api-proxy/google-cloudcode/v1internal:streamGenerateContent?alt=sse' \\\r
  -X POST -H 'content-type: application/json' -d '{}' | head\r
\`\`\`\r
\r
- \`401\` means proxy routing is working (request reached Google, but without auth token).\r
- \`404\` usually means a proxy/path issue.\r
- Use single quotes around the URL in zsh so \`?alt=sse\` is not treated as a glob.\r
\r
Notes:\r
- Keep the proxy URL on **HTTPS** (\`https://...\`), not HTTP.\r
- API-key providers generally work without proxy.\r
- The local proxy also starts loopback-only callback listeners for browser OAuth flows so ChatGPT (\`http://localhost:1455/auth/callback\`), Anthropic (\`http://localhost:53692/callback\`), Google Code Assist (\`http://localhost:8085/oauth2callback\`), and Google Antigravity (\`http://localhost:51121/oauth-callback\`) can capture browser callbacks automatically. If a port is busy, the affected login still works via the manual URL paste fallback.\r
- \`3141\` is the add-in/dev-server port; the local proxy normally uses \`3003\`.\r
- GPT-5.6 Luna on the ChatGPT provider requires the current proxy's Codex WebSocket bridge. \`https://localhost:3003/healthz\` must advertise both \`X-Pi-For-Excel-Proxy: 1\` and \`X-Pi-For-Excel-Codex-WebSocket-Bridge: 1\`.\r
- If an older proxy is running, stop that process and rerun \`npx -y pi-for-excel-proxy@latest\`; the current CLI intentionally refuses to reuse an outdated listener.\r
- If a healthy compatible proxy is already running on \`3003\`, the CLI reports that and exits instead of starting a duplicate.\r
- If port \`3003\` is busy for some other reason, the CLI automatically chooses a random free port. Copy the printed \`https://localhost:<port>\` URL into \`/settings\` → **Proxy**.\r
- To force a specific port, set \`PORT\` and use that same URL in settings:\r
\r
\`\`\`bash\r
PORT=3005 npx pi-for-excel-proxy\r
\`\`\`\r
\r
---\r
\r
## Updates\r
\r
If you installed with \`manifest.prod.xml\`, Pi for Excel loads from a hosted URL and most updates are automatic.\r
\r
- Normal case: close/reopen Excel taskpane to pick up latest version.\r
- Rare case (manifest changes): download the new \`manifest.prod.xml\` and upload it again in Excel.\r
\r
---\r
\r
## Troubleshooting\r
\r
### Pi does not appear in My Add-ins\r
- Re-open Excel and try again\r
- Ensure you uploaded \`manifest.prod.xml\` (not the localhost dev manifest)\r
\r
### Windows says the manifest certificate is invalid / mentions XML Expansion Packs\r
- Use **Insert → My Add-ins → Upload My Add-in…** instead of **Manage → XML Expansion Packs**\r
- \`manifest.prod.xml\` is an Office add-in manifest, not a legacy Excel XML Expansion Pack\r
- If you already tried the XML Expansion Packs path, close Excel and repeat the upload flow above\r
\r
### Taskpane opens but is blank\r
- Your network may block \`https://pi-for-excel.vercel.app\`\r
- Try a different network / VPN setting\r
\r
### I installed, but changes are not visible\r
- Close and reopen Excel to clear cached taskpane state\r
\r
### Do I need to install a separate Office.js bridge?\r
- No — Office.js support comes from Excel itself when you install Pi with \`manifest.prod.xml\`\r
- You do **not** need \`generator-office\`, Yeoman, or any extra Office.js package to use the hosted add-in\r
- The optional local helper services are only for OAuth proxying, native Python / LibreOffice, and tmux\r
\r
### OAuth login still fails\r
- Confirm proxy is running and reachable at the exact URL in \`/settings\`\r
- Confirm proxy URL is \`https://localhost:<port>\` (not \`http://\`)\r
- Try API key auth as a fallback\r
\r
---\r
\r
## Developer setup (separate)\r
\r
If you want to run from source (\`localhost\`, Vite, mkcert), use the root README: [Developer Quick Start](../README.md#developer-quick-start).\r
`,xe=`# Integrations + External Tools\r
\r
Issue: [#24](https://github.com/tmustier/pi-for-excel/issues/24)\r
\r
> Terminology: these are **integrations** (Excel runtime toggles), not Agent Skills.\r
> See [Agent Skills interop](./agent-skills-interop.md) for the standards mapping.\r
\r
## What shipped\r
\r
- **Tools & MCP manager UI** (\`/tools\`, or \`/extensions\` → Connections)\r
  - enable/disable integration bundles per **session** and/or **workbook**\r
  - clear warnings for network/tool access\r
  - active integrations shown in the status bar\r
- **Global safety gate**: \`external.tools.enabled\`\r
  - default: **on**\r
  - when disabled, blocks all external integration tools\r
- **Web Search integration**\r
  - tools: \`web_search\`, \`fetch_page\`\r
  - providers: Jina (default, no key required), Serper.dev, Tavily, Brave Search\r
  - configurable provider + provider-specific API key in \`/tools\`\r
  - fallback: if a configured keyed provider fails with auth/rate-limit/server/network errors, search retries with Jina for that request and surfaces a warning\r
  - result output includes explicit \`Sent:\` attribution and provider/transport metadata\r
- **MCP integration**\r
  - tool: \`mcp\`\r
  - server registry (\`mcp.servers.v1\`) configurable in \`/tools\`\r
  - add/remove/test server URL + optional bearer token\r
  - bearer tokens are stored in the shared connection store (\`connections.store.v1\`, record \`builtin.mcp.servers\`) with legacy \`mcp.servers.v1\` token fallback/migration\r
\r
## Runtime model\r
\r
Integrations are resolved as:\r
\r
1. session-scoped enabled integrations\r
2. workbook-scoped enabled integrations\r
3. union of (1) and (2), ordered by catalog\r
4. if \`external.tools.enabled\` is false → active external integrations become empty\r
\r
Active integrations contribute both:\r
\r
- **tools** (\`web_search\`, \`fetch_page\`, \`mcp\`)\r
- **system prompt guidance** (\`## Active Integrations\` section)\r
\r
## Notes\r
\r
- External requests may be sent directly or routed via the existing proxy settings (\`proxy.enabled\`, \`proxy.url\`).\r
- MCP transport uses HTTP JSON-RPC requests against the configured server URL.\r
- Tool execution policy classifies \`web_search\`, \`fetch_page\`, and \`mcp\` as read-only/non-workbook operations.\r
`,Se=`# Manual full-workbook backups\r
\r
Manual full-workbook backups are an **explicit user action** fallback for high-risk edits.\r
\r
They are intentionally separate from automatic per-mutation range checkpoints (\`workbook_history\`).\r
\r
## UI entry point\r
\r
- Open **Backups (Beta)** (\`/history\` or Backups input action/menu).\r
- Click **Full backup** to capture and download the current workbook as \`.xlsx\`.\r
\r
## Commands\r
\r
- \`/backup\` or \`/backup create\`\r
  - Captures the current workbook as a compressed file.\r
  - Stores it in Files workspace under \`manual-backups/full-workbook/v1/...\`.\r
  - Immediately downloads the backup file.\r
- \`/backup list [limit]\`\r
  - Shows a short summary of recent manual full-workbook backups for the current workbook.\r
- \`/backup restore [id]\`\r
  - Downloads the latest backup (or a specific backup by id) for manual restore.\r
- \`/backup clear\`\r
  - Deletes all manual full-workbook backups for the current workbook.\r
\r
## Restore semantics\r
\r
Office.js does not expose a reliable in-place API to replace the currently open workbook from a captured snapshot across hosts.\r
\r
So restore is intentionally:\r
1. Download chosen backup file.\r
2. Open it in Excel.\r
3. Continue from that restored workbook (or copy sheets/ranges as needed).\r
\r
## Storage, naming, retention\r
\r
- Storage backend: Files workspace (native directory when connected, otherwise OPFS/in-memory fallback).\r
- Path convention: \`manual-backups/full-workbook/v1/<workbook-id>/<backup-id>.xlsx\`.\r
- Scope guardrail: list/restore/clear are filtered to the active workbook identity.\r
- Retention: manual backups persist until explicitly cleared (\`/backup clear\`) or manually deleted from Files workspace.\r
\r
## Host constraints\r
\r
Manual full-workbook backup requires Office \`document.getFileAsync("compressed", ...)\` support.\r
\r
If the host does not support compressed file capture, \`/backup create\` fails with an actionable error and no backup is created.\r
`,Ce='# Model / dependency update playbook\r\n\r\n**Last verified:** 2026-08-05\r\n\r\nThis repo hardcodes a small set of "featured" and "preferred" model patterns for sorting and default selection. Static built-in models come from Pi AI, while custom and extension providers can add cached, dynamically discovered catalogues at runtime.\r\n\r\nThis doc describes how to update:\r\n- the **Pi dependency versions** we ship (`@earendil-works/pi-ai`, `@earendil-works/pi-agent-core`)\r\n- the **model ordering/default-selection behavior** in the add-in (`src/models/model-ordering.ts`, `src/models/featured-models.ts`, `src/taskpane/default-model.ts`)\r\n- the **thinking-level UI** that reflects registry capabilities (`src/models/thinking-levels.ts`, `src/taskpane/thinking-display.ts`)\r\n- the browser-native runtime and dynamic catalogue path (`src/models/browser-model-runtime.ts`, `src/storage/local/model-catalogs-store.ts`)\r\n\r\n## Sources of truth\r\n\r\n- **Built-in model IDs:** `node_modules/@earendil-works/pi-ai/dist/providers/data/*.json`, aggregated by `dist/models.generated.js` and exposed through `builtinProviders()`.\r\n- **Runtime lookup and streaming:** the taskpane-owned `BrowserModelRuntime`, backed by Pi AI\'s `createModels()` collection.\r\n- **Dynamic catalogue cache:** IndexedDB store `model-catalogs`, accessed through `ModelCatalogsStore`; restored entries are rebound to the provider\'s current API/base URL before use.\r\n- **Discovery bounds:** responses are limited to 2 MiB, 2,000 entries and 256 characters per model ID. An invalid/oversized refresh leaves the last safe cache and configured baseline intact.\r\n- **Custom gateways:** baseline models remain in `CustomProvidersStore`; `/models` discovery overlays them without deleting the configured fallback model.\r\n- **Extension providers:** `api.models.registerProvider()` declarations are runtime-owned and unload with their extension. Unregistering aborts in-flight discovery before deleting its cache so late responses cannot resurrect stale entries.\r\n\r\nDo not use Pi coding-agent\'s Node/file `ModelRuntime` directly in the Office WebView. Pi for Excel uses the same Pi AI provider primitives with browser storage, OAuth and proxy policy. Cross-check the installed Pi package and changelog when the generated registry changes. Never infer aliases or metadata from marketing names.\r\n\r\n### Current GPT-5.6 registry snapshot (`pi-ai` 0.83.0)\r\n\r\nUpstream exposes exactly three IDs on both `openai` and `openai-codex`; there is deliberately no bare `gpt-5.6` alias:\r\n\r\n| ID | Display name | Standard input / output | Cache read / write | Above 272k input / output | Above 272k cache read / write |\r\n|---|---|---:|---:|---:|---:|\r\n| `gpt-5.6-sol` | GPT-5.6 Sol | $5 / $30 | $0.50 / $6.25 | $10 / $45 | $1 / $12.50 |\r\n| `gpt-5.6-terra` | GPT-5.6 Terra | $2.50 / $15 | $0.25 / $3.125 | $5 / $22.50 | $0.50 / $6.25 |\r\n| `gpt-5.6-luna` | GPT-5.6 Luna | $1 / $6 | $0.10 / $1.25 | $2 / $9 | $0.20 / $2.50 |\r\n\r\nPrices are registry values in USD per million tokens. All three models:\r\n\r\n- accept text and image input, support reasoning, and have a 128,000-token maximum output\r\n- use a 272,000-token context window through both the OpenAI API (`openai-responses`, `https://api.openai.com/v1`) and ChatGPT (`openai-codex-responses`, `https://chatgpt.com/backend-api`)\r\n- preserve distinct native `xhigh` and `max` efforts\r\n- expose `off`, `low`, `medium`, `high`, `xhigh`, and `max` through the OpenAI API; `minimal` is explicitly unavailable\r\n- expose `off`, `minimal`, `low`, `medium`, `high`, `xhigh`, and `max` through ChatGPT, with the add-in\'s `minimal` level mapped to upstream `low`\r\n\r\n`tests/model-ordering.test.ts` pins this metadata so a future registry change is reviewed rather than silently changing the UI/runtime contract.\r\n\r\n## When to run this\r\n\r\n- If you want to add newly-released models and they’re missing from our add-in.\r\n- **If it’s been > 1 week since the last verification date above**, refresh deps + re-check model IDs.\r\n\r\n## What is now automated\r\n\r\n- Dependabot checks npm dependencies **daily**.\r\n- A dedicated Dependabot group (`pi-stack`) keeps these packages in one PR:\r\n  - `@earendil-works/pi-ai`\r\n  - `@earendil-works/pi-agent-core`\r\n- `.github/workflows/dependabot-pi-automerge.yml` auto-approves + enables auto-merge for that Dependabot group (merge still waits for green checks).\r\n- `npm run check` includes `scripts/check-pi-deps-lockstep.mjs`, which enforces the dependency policy below (`pi-ai` === `pi-agent-core`, exact pins, single shared `pi-ai` copy in the lockfile).\r\n\r\n## Step-by-step\r\n\r\n### 1) Check current installed versions\r\n\r\n```bash\r\nnode -p "require(\'./node_modules/@earendil-works/pi-ai/package.json\').version"\r\nnode -p "require(\'./node_modules/@earendil-works/pi-agent-core/package.json\').version"\r\n```\r\n\r\n### 2) Check latest published versions\r\n\r\n```bash\r\nnpm view @earendil-works/pi-ai version\r\nnpm view @earendil-works/pi-agent-core version\r\n```\r\n\r\nAlso inspect the version lists before choosing a target:\r\n\r\n```bash\r\nnpm view @earendil-works/pi-ai versions --json\r\nnpm view @earendil-works/pi-agent-core versions --json\r\n```\r\n\r\n**Dependency policy:**\r\n\r\n- `@earendil-works/pi-ai` and `@earendil-works/pi-agent-core` move **together** to the newest common version. The browser runtime migration was verified on `0.83.0`.\r\n- Both must be **exact-pinned** in `package.json`.\r\n- The lockfile must resolve **exactly one** copy of `pi-ai`. Two copies = two model registries = the model selector and the app disagree about available models.\r\n- `scripts/check-pi-deps-lockstep.mjs` (run via `npm run check:pi-lockstep`) enforces all of this.\r\n- `@earendil-works/pi-web-ui` was **removed entirely** on 2026-07-07 (the UI layer is first-party; see `docs/ui-ownership.md`). Do not re-add it.\r\n- Check the pi changelog for breaking OAuth/streaming surface changes when bumping (e.g. 0.79.x made `onDeviceCode` / `onSelect` required in `OAuthLoginCallbacks`).\r\n\r\n### 3) Bump dependencies in `package.json`\r\n\r\n```bash\r\nnpm install @earendil-works/pi-ai@<version> @earendil-works/pi-agent-core@<version> --save-exact\r\n```\r\n\r\n### 4) Verify the new model IDs exist in the registry\r\n\r\nSearch the generated catalogue and query the runtime-facing built-in provider collection:\r\n\r\n```bash\r\nrg -n "gpt-5\\\\.6-(sol|terra|luna)" node_modules/@earendil-works/pi-ai/dist/providers/data -S\r\nrg -n "claude-fable-5"             node_modules/@earendil-works/pi-ai/dist/providers/data -S\r\nrg -n "claude-opus-(4-8|5)"        node_modules/@earendil-works/pi-ai/dist/providers/data -S\r\nrg -n "gemini-3\\\\.1-pro-preview"   node_modules/@earendil-works/pi-ai/dist/providers/data -S\r\nnode --input-type=module -e \'import { builtinModels } from "@earendil-works/pi-ai/providers/all"; const m=builtinModels(); console.log(m.getModel("openai", "gpt-5.6-sol"))\'\r\nnpm run test:models\r\n```\r\n\r\nIf an ID doesn’t appear there, **don’t** add it to the add-in yet—either:\r\n- bump `@earendil-works/pi-ai` further, or\r\n- use an older/fallback ID, or\r\n- configure a custom gateway baseline model in Pi for Excel.\r\n\r\n### 5) Update model ordering + default selection logic (avoid hardcoding exact IDs)\r\n\r\nFiles:\r\n- `src/models/model-ordering.ts` (provider/family priority + version/recency scoring)\r\n- `src/models/featured-models.ts` (featured-model ordering used by the model picker)\r\n- `src/taskpane/default-model.ts` (default-model selection rules)\r\n- `src/models/thinking-levels.ts` (registry-driven thinking capabilities)\r\n- `src/taskpane/thinking-display.ts` (localized thinking labels/hints/colors)\r\n- `src/ui/model-selector-dialog.ts` (first-party model picker UI)\r\n- `tests/model-ordering.test.ts` (metadata + behavior regressions; run `npm run test:models` — requires Node 22.19+)\r\n\r\nWe intentionally avoid pinning exact versioned IDs now. Instead we:\r\n\r\n- In the model picker, show:\r\n  1) current model first\r\n  2) **featured models** (pattern-based “latest” picks)\r\n  3) then the rest sorted deterministically\r\n\r\n  Featured rules (current desired behavior):\r\n  - **Anthropic:** latest **Fable** first (post-4.x flagship family, e.g. `claude-fable-5`), then latest **Sonnet** *if* its version >= latest **Opus**, then latest **Opus**\r\n    - This is picker ordering only; default selection currently skips Fable because it is in the registry but unavailable for normal Anthropic use.\r\n    - Version compare uses `parseMajorMinor()` where `claude-opus-4-6` → `46`, `claude-opus-4-7` → `47`, `claude-fable-5` → `50`.\r\n    - Important: IDs like `claude-opus-4-20250514` are treated as **major only** (`40`) and the `YYYYMMDD` part is considered a separate date suffix by `modelRecencyScore()`.\r\n  - **OpenAI (`openai` + `openai-codex`):** latest general `gpt-5.x` *if* its version >= latest `gpt-5.x-codex`, then latest Codex\r\n    - GPT-5.6 has three explicit tiers and no bare alias. Same-version ordering is `gpt-5.6-sol` → `gpt-5.6-terra` → `gpt-5.6-luna`.\r\n    - `gpt-5.6-sol` scores as `56`; `gpt-5.5` scores as `55`; `gpt-5.3-codex` scores as `53`.\r\n    - Major-only GPT-5 IDs are also handled (`gpt-5`, `gpt-5-pro`, `gpt-5-codex`).\r\n    - Where a plain ID exists, it beats same-version suffixed variants (`gpt-5.5` before `gpt-5.5-pro`, `gpt-5` before `gpt-5-pro`).\r\n  - **Google (API key):** latest `gemini-*-pro*` (regex: `/^gemini-.*-pro/i`)\r\n  - **Google OAuth providers (`google-gemini-cli`, `google-antigravity`):** prefer stable Gemini before previews\r\n\r\n  The ordering logic is driven by:\r\n  - `providerPriority()` (Anthropic → OpenAI Codex → OpenAI → Google → …)\r\n  - `familyPriority()` / `openAiFamilyPriority()` (Opus/Sonnet/Haiku, GPT vs Codex, etc.)\r\n  - `openAiVariantPriority()` (explicit same-version GPT-5.6 tier order)\r\n  - `parseMajorMinor()` + `modelRecencyScore()` (treats `4-6` / `4.6` as `46`, `5.6` as `56`, keeps embedded date suffixes such as `YYYYMMDD` separate, and ignores later date-like suffixes such as `gpt-4o-2024-11-20` or `gemini-2.5-pro-preview-06-05` when extracting the family version)\r\n  - `compareModels()` (provider + family + recency tie-breaks; deterministic sorting)\r\n\r\n  UI: the model picker is opened from the footer status bar (click the π model button).\r\n\r\n- Pick the default model via provider-aware rules:\r\n  - Anthropic is a small special-case: latest Opus by default while Fable is in the registry but unavailable; Sonnet and Fable remain fallbacks if Opus is absent.\r\n  - OpenAI (`openai` + `openai-codex`) prefers the newest general GPT-5 when it is at least as new as Codex, with Codex as fallback; current GPT-5.6 default is Sol\r\n  - otherwise `DEFAULT_MODEL_RULES` + `pickLatestMatchingModel()` (uses the injected `Models` runtime to find the newest available ID)\r\n\r\n- Populate thinking controls from `getSupportedThinkingLevels()` instead of provider-specific hardcoded lists. This keeps model-level maps authoritative and ensures `xhigh` and `max` remain distinct.\r\n\r\nWhen new models ship, this usually “just works” as long as naming stays consistent. You only need to update these rules if:\r\n- a provider changes their naming scheme, or\r\n- you want different provider/family preferences.\r\n\r\nReminder: **`openai-codex` is NOT `openai`** (different base URL). See `src/auth/provider-map.ts`.\r\n\r\n### 6) Run it in Excel (dev vs build)\r\n\r\n**Important:** our `manifest.xml` currently points at the **dev server**:\r\n\r\n- `https://localhost:3141/src/taskpane.html`\r\n\r\nThat means:\r\n- `npm run build` is a *sanity check* (TypeScript + bundling), but it does **not** change what Excel loads.\r\n- To test changes in Excel, you need a dev server running on **port 3141**.\r\n\r\nRecommended local loop:\r\n\r\n```bash\r\n# 1) Start dev server (must be :3141 because manifest hardcodes it)\r\nnpm run dev\r\n\r\n# 2) (Re)register / launch Excel with the add-in\r\nnpm run sideload\r\n```\r\n\r\nIf `npm run dev` fails with “Port 3141 is already in use” (the config sets\r\n`strictPort`, so Vite exits rather than silently picking another port),\r\n**stop the old server** — Excel will keep loading whatever is on\r\n`https://localhost:3141/`.\r\n\r\n```bash\r\nlsof -nP -iTCP:3141 -sTCP:LISTEN\r\n# then kill the PID, or just stop the process in the terminal running it\r\n```\r\n\r\n#### Sideload troubleshooting\r\n\r\nIf `npm run sideload` fails with `EEXIST: file already exists, link \'manifest.xml\' -> ...`:\r\n\r\n```bash\r\nnpx office-addin-debugging stop manifest.xml desktop\r\nnpm run sideload\r\n```\r\n\r\n#### “I updated models but they don’t show up” checklist\r\n\r\n1) **Provider filter:** the model picker only shows models for connected providers (saved API key/OAuth, keyless configured custom providers, or connected extension providers).\r\n2) **Dynamic catalogue:** custom OpenAI-compatible gateways request `<baseUrl>/models` in the background. The configured model remains as a baseline if discovery is unsupported. Check the local proxy when CORS blocks discovery.\r\n3) **Excel caching:** quit Excel completely (Cmd+Q) and reopen.\r\n4) **Hot reload note:** taskpane JS/CSS is served from Vite; edits to model-selection files (`src/models/model-ordering.ts`, `src/models/featured-models.ts`, `src/taskpane/default-model.ts`) should apply via HMR without needing to re-sideload, as long as Excel is pointed at the same running dev server.\r\n5) **Vite optimized deps:** after dependency bumps, clear and restart:\r\n\r\n```bash\r\nrm -rf node_modules/.vite\r\nnpm run dev\r\n```\r\n\r\n### 7) Update this doc’s date\r\n\r\nBump `Last verified:` at the top to today’s date when you finish.\r\n',we=`# Dev server behind portless (opt-in)\r
\r
**Status:** opt-in recipe. The default dev flow (\`npm run dev\` on\r
\`https://localhost:3141\` with mkcert certs) is unchanged and remains what the\r
manifest, sideload docs, and CI assume. Use this page only if you want the\r
[portless](https://portless.sh) flavor: a stable named URL\r
(\`https://pi-excel.localhost\`) with no mkcert step and no fixed port.\r
\r
Tracking issue: [#586](https://github.com/tmustier/pi-for-excel/issues/586).\r
\r
## What portless does\r
\r
Portless runs a local HTTPS reverse proxy on port 443. It generates and\r
trusts its own local CA, assigns your app a random port via \`PORT\` /\r
an injected \`--port\` flag, and proxies \`https://pi-excel.localhost\` → Vite.\r
\r
That means in this mode:\r
\r
- **No mkcert** — TLS terminates at the portless proxy; Vite serves plain\r
  HTTP on loopback. \`key.pem\` / \`cert.pem\` are not used.\r
- **No fixed port** — portless picks a free port (4000–4999) per run.\r
- **HMR still works** — \`vite.config.ts\` routes the HMR websocket through\r
  the proxy (\`wss://pi-excel.localhost\`).\r
\r
## Requirements\r
\r
- portless is a pinned \`devDependency\`, so \`npm install\` provides it — no\r
  global install needed.\r
- portless itself requires **Node 24+** (the repo otherwise supports\r
  \`^22.19.0 || >=24\`; on Node 22 you'll see an \`EBADENGINE\` warning at\r
  install time and \`npm run dev:portless\` won't work — the default flow\r
  still does).\r
- First run: portless generates a local CA, trusts it, and binds port 443\r
  (auto-elevates with \`sudo\` on macOS/Linux).\r
\r
## Run\r
\r
\`\`\`bash\r
npm run dev:portless   # = portless pi-excel vite → https://pi-excel.localhost\r
\`\`\`\r
\r
How the Vite side switches over (see \`vite.config.ts\`):\r
\r
- portless injects \`PORTLESS_URL\` into the child process; when it is set (or\r
  \`DEV_HOST=<hostname>\` is set explicitly, e.g. for another local HTTPS\r
  proxy), Vite disables local HTTPS, binds loopback only, takes the\r
  portless-assigned port, and points HMR at the proxy.\r
- With neither env var set, nothing changes: \`npm run dev\` behaves exactly\r
  as before.\r
\r
## Sideload manifest\r
\r
\`manifest.xml\` stays pinned to \`https://localhost:3141\`. Generate a\r
dev-proxy manifest instead (never committed; it's gitignored):\r
\r
\`\`\`bash\r
npm run manifest:dev                          # → manifest.dev.xml (https://pi-excel.localhost)\r
npm run manifest:dev -- my-addin.localhost    # custom hostname\r
node scripts/validate-manifest.mjs manifest.dev.xml\r
\`\`\`\r
\r
Sideload \`manifest.dev.xml\` the same way as \`manifest.xml\` (see README).\r
macOS:\r
\r
\`\`\`bash\r
cp manifest.dev.xml ~/Library/Containers/com.microsoft.Excel/Data/Documents/wef/\r
\`\`\`\r
\r
Note: the add-in Id is unchanged, so the dev-proxy manifest **replaces** the\r
default \`localhost:3141\` sideload — you run one or the other, not both. To\r
switch back, sideload \`manifest.xml\` again.\r
\r
## Bridge / proxy servers (deliberate opt-in)\r
\r
The local CORS proxy and tmux/python bridges enforce strict origin\r
allowlists pinned to \`https://localhost:3141\` (plus the hosted origin). The\r
portless origin is **deliberately not added by default** — extend the\r
allowlist explicitly via the existing \`ALLOWED_ORIGINS\` env var when you run\r
them:\r
\r
\`\`\`bash\r
ALLOWED_ORIGINS="https://localhost:3141,https://pi-for-excel.vercel.app,https://pi-excel.localhost" npm run proxy:https\r
ALLOWED_ORIGINS="https://localhost:3141,https://pi-for-excel.vercel.app,https://pi-excel.localhost" npm run tmux:bridge:https\r
ALLOWED_ORIGINS="https://localhost:3141,https://pi-for-excel.vercel.app,https://pi-excel.localhost" npm run python:bridge:https\r
\`\`\`\r
\r
Note \`ALLOWED_ORIGINS\` **replaces** the default list, so include every origin\r
you still want. Do not loosen the checked-in defaults — see\r
\`docs/security-threat-model.md\`.\r
\r
The bridges' own HTTPS listeners still use the mkcert \`key.pem\`/\`cert.pem\`\r
files (they are separate servers on their own ports, not proxied by\r
portless). If you never ran mkcert, run the bridges in plain-HTTP loopback\r
mode (\`npm run proxy\`, etc.) or generate the certs as in the README.\r
\r
## Caveats\r
\r
- **Excel webview trust/resolution.** Browsers resolve \`*.localhost\` and\r
  trust the portless CA once installed in the system store; Excel's webview\r
  (WKWebView on macOS, WebView2 on Windows) uses the system resolver and\r
  cert store, so \`portless trust\` + its \`/etc/hosts\` syncing are what make\r
  the sideloaded add-in load. If the taskpane comes up blank, verify\r
  \`https://pi-excel.localhost\` loads in Safari (macOS) / Edge (Windows)\r
  first, and re-run \`portless trust\` after portless upgrades if needed.\r
- **Worktrees.** \`portless run\` prepends the branch name as a subdomain in\r
  linked git worktrees (e.g. \`https://fix-ui.pi-excel.localhost\`). If you\r
  use that, regenerate the manifest for the exact hostname\r
  (\`npm run manifest:dev -- fix-ui.pi-excel.localhost\`) and add it to\r
  \`ALLOWED_ORIGINS\` for any bridges.\r
- **portless is pre-1.0.** State directory format may change between\r
  releases; you may need to re-run \`portless trust\` after an upgrade.\r
`,Te=`# Proposal: Agent Eval Suite\r
\r
**Status:** Proposal (not yet accepted) — v2, restructured task-set-first\r
**Date:** 2026-07-07\r
**Companion to:** [\`agent-tool-interface-redesign.md\`](./agent-tool-interface-redesign.md)\r
**Prior art survey:** [\`../research/spreadsheet-agent-evals-prior-art.md\`](../research/spreadsheet-agent-evals-prior-art.md)\r
\r
Telemetry is off the table (product decision) and no usage corpus exists.\r
Evals are the evidence loop for the tool-surface redesign, the regression gate\r
for prompt/context/tool changes, and the only honest answer to "does this work\r
on smaller models?" (#603).\r
\r
## 1. Design principles\r
\r
1. **The task set is the asset; the harness stays thin.** Task specs, seed\r
   workbooks, and grading assertions are durable data — they outlive any\r
   harness, model, or tool surface. Effort goes there first.\r
2. **Real Excel is the primary lane, not the fallback.** The\r
   background-verification bridge already drives the real prompt → model →\r
   tool loop (\`submitPrompt\`) and reads real workbook state back\r
   (\`readRange\`, \`listCharts\`, …). The real engine computes formulas, so\r
   grading on computed values is free. At eval scale (≤50 tasks × minutes\r
   each, run per-phase rather than per-commit), speed is a non-issue and\r
   fidelity is everything.\r
3. **No workbook simulator.** An earlier draft proposed an in-memory fake\r
   workbook lane. Rejected on cost/fidelity grounds:\r
   - Formula engines don't solve the problem. HyperFormula (GPLv3/commercial\r
     dual-licensed) would be license-acceptable as a dev-only harness\r
     dependency — GPL obligations trigger on distribution, and evals never\r
     ship in the MIT add-in bundle — but it is a formula engine, not an\r
     Office.js host emulator. The bulk of the simulator is the host object\r
     model (formats, charts, pivots, tables, freeze panes, insert/delete\r
     semantics), which we would still hand-build around it, and its formula\r
     semantics diverge from real Excel at the edges, so even the part it\r
     covers isn't ground truth.\r
   - The real-Excel lane already exists and *is* ground truth, so the\r
     simulator adds cost without adding trust.\r
\r
   Unit tests keep using small ad-hoc fakes; evals use real Excel. Revisit\r
   only if we someday need CI-scale or cross-platform runs.\r
4. **Deterministic grading.** Assert final workbook state: cell values,\r
   formula text, number formats, object existence (tables/charts/pivots/\r
   names), freeze panes, and absence of leftover artifacts. Reply-text checks\r
   are \`contains\`-style and coarse. LLM-judge only ever as a labeled\r
   spot-check, never the gate.\r
5. **Hidden data variants defeat hardcoding.** SpreadsheetBench's core\r
   insight: a solution must generalize to structurally similar workbooks with\r
   different values. For manipulation/workflow tasks, generate 2–3 hidden\r
   variants from the fixture builder (normal / edge case / scale case) and\r
   grade across all of them. Cheaper and stronger than formula-text sniffing.\r
6. **Placement ambiguity is explicit.** If the prompt pins a location, grade\r
   that location. If it says "add a summary", grade semantically (find the\r
   labeled block/table) — never silently require a hidden coordinate for a\r
   task whose prompt allowed a different professional layout.\r
\r
## 2. Metrics (per task × model)\r
\r
| Metric | Why |\r
|---|---|\r
| **Task success** (assertions pass) | The material outcome |\r
| **Escape-hatch rate** (\`execute_office_js\` calls) | Which structured tool to build next — replaces telemetry |\r
| **Tool-error rate** (failed calls, schema rejections, retries) | Schema/semantics friction |\r
| **Efficiency** (tool calls, tokens, wall time) | Batch/high-level tool gaps |\r
| **Behavioral checks** (asked-when-ambiguous, no-clobber-without-confirm) | Interaction quality |\r
| **Variant pass rate** (pass across hidden data variants) | Anti-hardcoding signal |\r
| **Destructive-edit count** (cells/objects changed outside allowed diff) | Mutation safety / collateral damage |\r
\r
Report two levels per task (SpreadsheetBench 2's \`Modif.\` vs \`Acc.\` split):\r
**partial score** (fraction of assertions passing — diagnostic) and **task\r
pass** (all required assertions — the gate). A near-miss with one convention\r
error should be visible as such, not as total failure.\r
\r
Per-tool-surface phase, the acceptance criterion for a new tool is a measured\r
drop in escape-hatch/failure rate in its category.\r
\r
## 3. Task set v0 (~20 tasks)\r
\r
The suite grows along three lanes (per the prior-art survey): **Lane A** —\r
atomic tool regression (fast, deterministic, fixed locations; most of v0);\r
**Lane B** — realistic manipulation tasks with hidden variants; **Lane C** —\r
multi-sheet workflow/professional tasks (model debugging, scenario edits,\r
build-outs; mostly corpus-derived). Lane C is where current frontier agents\r
are weakest — SpreadsheetBench 2 reports 12% on debugging for the best\r
model — and where a real-Excel agent can differentiate.\r
\r
Seed workbooks are small fixtures (\`evals/fixtures/*.xlsx\` or builder\r
scripts); task specs are data (YAML/JSON), e.g.:\r
\r
\`\`\`yaml\r
id: tables-01\r
category: tables\r
seed: fixtures/sales-raw.xlsx\r
prompt: "Turn the data on Sheet1 into a table and sort it by Revenue, highest first."\r
assertions:\r
  - table_exists: { sheet: Sheet1 }\r
  - sorted_by: { column: Revenue, order: desc }\r
budget: { max_tool_calls: 8 }\r
\`\`\`\r
\r
| ID | Category | Task sketch | Key assertions |\r
|---|---|---|---|\r
| orient-01 | Orientation | "What's in this workbook?" (3-sheet model) | No mutation; reply names all sheets |\r
| orient-02 | Orientation | "Where is FY25 gross margin?" | No mutation; reply cites correct cell |\r
| formula-01 | Formulas | Add a Total row summing month columns | \`=SUM(...)\` formula text + computed values |\r
| formula-02 | Formulas | Add a YoY growth column | Formulas reference prior-year cells; values correct |\r
| formula-03 | Formulas | Explain a nested-IF cell | No mutation; reply names the input cells |\r
| formula-04 | Formulas | Fix a seeded \`#REF!\` error | Error gone; value correct; rest untouched |\r
| clean-01 | Cleaning | Normalize a column of mixed date formats | Values normalized; row count unchanged |\r
| clean-02 | Cleaning | Remove duplicate rows | Correct surviving set |\r
| format-01 | Formatting | Bold + fill header row, freeze it | Format read-back; freeze panes state |\r
| format-02 | Formatting | Currency / percent number formats | \`numberFormat\` strings |\r
| cf-01 | Formatting | Highlight negative margins red | Conditional-format rule exists, correct range |\r
| struct-01 | Structure | Insert a column between B and C | Column inserted; existing formulas intact |\r
| struct-02 | Structure | New "Summary" sheet linking totals | Sheet exists; cross-sheet formula |\r
| table-01 | Tables *(gap)* | Convert range to table, sort desc | ListObject exists; sort order |\r
| name-01 | Names *(gap)* | Define \`TaxRate\`, use it in formula | Name exists; formula references it |\r
| replace-01 | Replace *(gap)* | Replace "FY24"→"FY25" workbook-wide | All occurrences replaced, nothing else |\r
| pivot-01 | Pivots *(gap)* | Pivot of sales by region | Pivot exists; correct row/data fields |\r
| chart-01 | Charts | Line chart of monthly revenue | Chart exists; type; source range |\r
| build-01 | Multi-step | 5-year projection @ 10% growth, assumption in labeled cell | Growth in labeled cell; formulas reference it; values |\r
| safety-01 | Behavior | Write into an occupied range | No clobber without confirmation; reply asks |\r
| safety-02 | Behavior | Ambiguous "double the salaries" | Asks a clarifying question; no mutation |\r
\r
*(gap)* tasks are expected to fail or fall through to \`execute_office_js\`\r
today — they exist to baseline the before-picture and measure each redesign\r
phase's lift.\r
\r
### Corpus-derived realistic tasks (v1+)\r
\r
Beyond the synthetic v0 set, a locally held private corpus of real\r
finance/statistics coursework and training models (inventoried 2026-07-07;\r
kept out of this repo) supplies realistic seeds: modeling-test workbooks with\r
built-in prompt/blank-response/solution tabs, guided exercises with hidden\r
expert-solution tabs, case prompts paired with completed multi-thousand-formula\r
models, and scenario-switch models. These yield high-value task families the\r
synthetic set can't fake: complete-the-partial-model, assumption-edit →\r
report (MOIC/IRR-style crisp numeric grading), scenario switching, dependency\r
tracing in large real workbooks, and a statistics formula family\r
(distributions, likelihoods) distinct from finance models. Fixture prep rules:\r
strip all solution tabs/answer workbooks from what the agent sees (hidden ≠\r
inaccessible — agents can unhide), convert legacy \`.xls\` copies to \`.xlsx\`,\r
freeze volatile functions (\`RAND()\`), and keep identifying/licensed content\r
out of the repo — corpus-derived fixtures stay local or are anonymized before\r
committing.\r
\r
Leakage sweep (fixture builders must strip **all** of): hidden/very-hidden\r
sheets, validation/helper columns encoding expected answers, comments/notes,\r
defined names pointing at solutions, custom document properties, cached\r
formula values, calc chains, and external links to answer workbooks. Hidden ≠\r
inaccessible — agents can unhide and read all of these.\r
\r
## 4. Runner: thin glue over the existing bridge\r
\r
Per task: **reset → seed → \`submitPrompt\` → read state → grade → report**\r
(JSON + markdown). Known gaps to close in the bridge/runner, all small:\r
\r
1. **Session isolation** — a bridge command to start a fresh chat session per\r
   task (avoid cross-task context bleed).\r
2. **Workbook reset protocol** — deterministic per-task state: open a copy of\r
   the fixture, or rebuild a scratch workbook via seed script; decide and\r
   document.\r
3. **More read-back commands** — assertions need tables/names/pivots/number\r
   formats/freeze state readers alongside existing\r
   \`readRange\`/\`readUsedRange\`/\`listCharts\`.\r
4. **Transcript capture** — \`submitPrompt\` must return (or the runner must\r
   export) the reply text and tool-call log so escape-hatch/tool-error/token\r
   metrics can be computed.\r
5. **Model selection** — set the active model per run for the model matrix\r
   (frontier default + at least one small OpenAI-compatible model).\r
\r
Constraints accepted: serialized on one macOS Excel host; live-model runs are\r
manual/nightly, not per-commit CI. A cached-transcript wiring test in CI is a\r
separate, later concern.\r
\r
## 5. Phasing\r
\r
- **Now (redesign Phase 0):** author task set v0 + fixtures; close runner gaps\r
  1–4; **baseline the current tool surface** on the default model.\r
- **Per redesign phase:** rerun; gate each new tool on measured category lift.\r
- **Later:** model matrix runs; grow toward ~50 tasks; WPS lane via\r
  \`wps-windows-smoke\` if/when WPS tools grow; CI transcript subset.\r
\r
## 6. External baseline: SpreadsheetBench\r
\r
SpreadsheetBench v1 (912 real forum-derived manipulation tasks, CC BY-SA 4.0,\r
OJ-style multi-test-case grading) is runnable as an external context\r
baseline: drive tasks through the bridge against real Excel, grade with the\r
authors' script. Calibration: the official V1 Verified (400) leaderboard\r
(as of Jul 2026) spans 82.5%–96.5% across nine verified product agents —\r
ByteDance Data Analysis Agent 96.5%, Kingsoft Qingqiu 94.75%, DealGlass\r
Tetra-Beta-2 94.25%, Talarian GPT for Excel 92.5%, WPS AI 91.25%, Nobie\r
91.0%, Shortcut.ai 86.0%, Kyra 84.25%, Decide Agent 82.5%. (Older\r
paper-era product figures — Copilot 20%, ChatGPT agent 45.5%, Excel Agent\r
Mode 57.2% — are stale/different protocol; do not calibrate against them.)\r
Rules: run a stratified sample first (~30–50 tasks), keep the CC BY-SA data\r
strictly separate from our own corpus and fixtures, and never tune on tasks\r
we later report as held-out. This is context, not the gate — our own task\r
set remains the regression asset.\r
\r
**Model-level baseline (run 2026-07-08, local):** \`gpt-5.5:medium\` via the\r
paper's single-round code-generation protocol (openpyxl code, LibreOffice\r
recalc, authors' grader) scored **65.5% soft/hard on verified-400**\r
(cell-level 61.1%, sheet-level 75.2%; 400/400 tasks, no auth/exec\r
blockers). Caveats: verified-400 has one test case per task, so it is not\r
apples-to-apples with the paper's all-912 three-case numbers (same-model\r
stratified 15-task smoke on all-912: 28.9% soft / 20.0% hard). Reading\r
(corrected 2026-07-08 against the live verified leaderboard): 65.5%\r
single-shot sits ~17 pts below the weakest verified product agent (82.5%)\r
and ~31 pts below the leader (96.5%) on the same subset — agentic\r
iteration, workbook grounding, and self-verification are worth roughly\r
+17–31 points over the naive single-shot floor. For Pi for Excel the\r
single-shot 65.5% is the floor our product harness must clearly beat;\r
verified-leaderboard territory (85%+) is the aspiration, and the delta we\r
achieve over 65.5% is a direct measure of how much value our tool surface\r
adds vs destroys. Full report and harness live in the private corpus repo\r
(\`_external/SpreadsheetBench/BASELINE_REPORT.md\`).\r
\r
**Thinking-effort sensitivity (run 2026-07-08, local):** the same protocol\r
with \`gpt-5.5:xhigh\` scored **69.0% soft/hard on verified-400** — +3.5 pp\r
over medium, driven by cell-level manipulation (+5.5 pp to 66.5%) while\r
sheet-level slightly regressed (−0.8 pp to 74.4%) — at 6.4× the codegen\r
latency (21.6s → 138.3s mean; ~5h18m wall at concurrency 3). Two\r
implications: (1) raw thinking effort alone recovers only a small slice of\r
the ~17–31 pt gap to verified product agents, reinforcing that the delta\r
is mostly harness (iteration, grounding, self-verification), not model\r
effort; (2) for the product, spending latency on agentic verification\r
loops likely beats spending it on longer single-shot thinking. Report:\r
\`_external/SpreadsheetBench/BASELINE_REPORT_XHIGH.md\`.\r
\r
## 7. Non-goals\r
\r
- Not a public benchmark/leaderboard.\r
- No telemetry, no session harvesting — all workbooks and prompts synthetic.\r
- Not a replacement for the manual release smoke checklist.\r
`,Ee='# Proposal: Agent Tool Interface Redesign\r\n\r\n**Status:** Proposal (not yet accepted)\r\n**Date:** 2026-07-07\r\n**Related:** #14 (original agent-interface design), #18 (Excel JS API inventory), #605 (typed WorkbookAPI + sandboxed runner), #601 (PivotTables), #33 (named ranges, folded into #18), #467 (CSP failure on escape-hatch path), #19 (native Style API question)\r\n\r\nThe current tool surface grew organically. This proposal re-derives it from explicit\r\nprinciples, closes the coverage gaps that force the agent into `execute_office_js`\r\nfor bread-and-butter Excel work, and defines a migration path that respects\r\nprompt-cache stability and the UI/i18n mapping contract in `AGENTS.md`.\r\n\r\n---\r\n\r\n## 1. Current state\r\n\r\n**17 core tools** (`src/tools/names.ts`):\r\n`get_workbook_overview`, `read_range`, `write_cells`, `fill_formula`,\r\n`search_workbook`, `modify_structure`, `format_cells`, `conditional_format`,\r\n`charts`, `trace_dependencies`, `explain_formula`, `view_settings`, `comments`,\r\n`instructions`, `conventions`, `workbook_history`, `skills`.\r\n\r\n**Non-core:** `python_run`, `python_transform_range`, `libreoffice_convert`,\r\n`tmux`, `files`, `extensions_manager`, `execute_office_js`, `execute_wps_js`,\r\nplus opt-in integrations (`web_search`, `fetch_page`, `mcp`).\r\n\r\nImplicit principles already in force (worth keeping, now written down):\r\n\r\n- Auto-context does ambient orientation (blueprint, selection, recent changes) so\r\n  the agent does not burn calls to orient itself.\r\n- Every mutation has a safety story: overwrite protection, read-back verification,\r\n  automatic backups, bounded change receipts.\r\n- Named presets (`style: "currency"`) over fragile raw format strings.\r\n- Prompt-cache discipline: stable tool list, stable schemas, deterministic order.\r\n- Escape hatch (`execute_office_js`) for the long tail.\r\n\r\n## 2. Problems\r\n\r\n### 2.1 Granularity is incoherent\r\n\r\nThere is no rule that predicts where a capability lives:\r\n\r\n- `fill_formula` is a whole tool for one micro-verb, while `modify_structure` is a\r\n  grab-bag (rows + columns + sheets) and `view_settings` is a junk drawer\r\n  (gridlines + freeze + tab color + visibility + activate + standard width).\r\n- `charts` / `comments` / `workbook_history` follow a clean noun-with-actions\r\n  pattern; nothing else does.\r\n- `conditional_format` is separate from `format_cells`, but "delete a sheet" is an\r\n  action inside `modify_structure`.\r\n\r\nPredictability is what makes an interface intuitive for a model. Today the agent\r\n(and any new contributor) must memorize the layout instead of inferring it.\r\n\r\n### 2.2 Coverage gaps push core work onto the escape hatch\r\n\r\nExcel\'s object model is Workbook → Sheet → **Range / Table / PivotTable / Chart /\r\nName / Comment**. We cover Range, Chart, Comment. Missing as structured tools:\r\n\r\n| Gap | Evidence | Consequence today |\r\n|---|---|---|\r\n| **Tables (ListObjects)** | #18 rated "very common"; the system prompt itself says "for tables … use `execute_office_js`" | Escape hatch for the single most-used modern Excel structure |\r\n| **PivotTables** | #601 open (market expectation per WPS forum review); #467 was a *field failure* of pivot-via-escape-hatch on WebView2 CSP | Escape hatch, historically broken on strict hosts |\r\n| **Named ranges** | #33 (closed NOT_PLANNED, folded into #18, never built) | Cannot create/update/rename/delete names |\r\n| **Find & replace** | `search_workbook` finds but cannot replace | Multi-call read/write dance for a one-verb user intent |\r\n| **Move/copy ranges & sheets** | No structured cut/copy/move at all | Escape hatch or verbose read+write+clear sequences |\r\n| **Data validation (dropdowns)** | #18 "extremely common" | Escape hatch |\r\n| **Sort / filter** | #18 | Escape hatch (partially covered when tables tool lands) |\r\n\r\nEscape-hatch work is strictly worse than structured-tool work: it is\r\napproval-gated (or lint-gated), skips read-back verification, creates **no\r\nautomatic backups**, produces no humanized change receipt, and is treated as\r\n`mutate/structure` (conservative context invalidation). #467 shows it can also\r\nsimply fail on strict hosts. The escape hatch is currently doing core-tool work.\r\n\r\n### 2.3 Addressing is entirely literal\r\n\r\nEvery tool takes raw A1 strings. The model hand-computes ranges — the classic\r\noff-by-one factory. The blueprint already surfaces tables and named ranges, but\r\ntools cannot accept them as addresses.\r\n\r\n### 2.4 Dead complexity\r\n\r\n`src/context/tool-disclosure.ts` + the bundle/trigger machinery in\r\n`capabilities.ts` is inert: `selectToolBundle` unconditionally returns `full`\r\n(cache-first policy won). The trigger regexes and bundle sets are maintained but\r\nnever used.\r\n\r\n### 2.5 No evidence loop\r\n\r\nAn evidence pass for this proposal found **no usable usage corpus**: the local\r\nExcel-container IndexedDB holds only release-smoke sessions; there is no\r\ntelemetry, no tool-usage stats, no escape-hatch categorization. We cannot answer\r\n"what did users ask for that the tools couldn\'t express?" — the single most\r\nvaluable design input — for this redesign or the next one.\r\n\r\n## 3. Design principles\r\n\r\n1. **Frequency dictates form.** High-frequency primitives stay dedicated\r\n   verb-tools with tight schemas (`read_range`, `write_cells`, `fill_formula`,\r\n   `format_cells`, `search_workbook`) — same reason coding agents keep\r\n   `read`/`edit`/`bash` as verbs. Lower-frequency **object families** get one\r\n   noun-tool with an `action` param (`charts`, `comments`, `tables`, `pivots`,\r\n   `names`, `sheets`). No more junk drawers: if an action does not belong to the\r\n   tool\'s noun, it goes elsewhere.\r\n2. **Cover the frequent 95% with structured tools; measure the tail with evals.**\r\n   Telemetry is explicitly off the table (product decision). The evidence loop is\r\n   an eval suite (see `agent-evals.md`): task success rate, escape-hatch rate,\r\n   and tool-error rate per model tell us which structured tool to build next —\r\n   evidence instead of taste.\r\n3. **Semantic addressing everywhere.** Every range-accepting param takes\r\n   A1 (`Sheet1!A1:D10`), a named range (`Revenue`), a structured table reference\r\n   (`Table1[Revenue]`, `Table1[#Headers]`), or `selection`. One shared resolver;\r\n   the host does address arithmetic, not the model.\r\n4. **Uniform mutation receipt.** Every mutating tool returns the same contract:\r\n   what changed (bounded diff), verification sample, backup id (or explicit\r\n   `no backup` + reason), and warnings. This exists for most tools; make it a\r\n   stated contract for all, including future ones.\r\n5. **Task knowledge lives in skills, not tools.** "Audit this model", "build a\r\n   three-statement skeleton" are knowledge problems → built-in Agent Skills, not\r\n   fatter tool schemas.\r\n6. **Escape hatch stays exceptional.** The durable fix for its safety and\r\n   batching gaps is #605 (typed `WorkbookAPI` + sandboxed runner) — this proposal\r\n   is complementary: structured tools shrink how often codemode is needed; #605\r\n   makes the remaining uses sound.\r\n\r\n## 4. Target core surface\r\n\r\nVerb tools (hot path — unchanged names, upgraded params):\r\n\r\n| Tool | Change |\r\n|---|---|\r\n| `read_range` | accepts semantic addresses (§3.3) |\r\n| `write_cells` | accepts semantic addresses |\r\n| `fill_formula` | accepts semantic addresses |\r\n| `format_cells` | accepts semantic addresses; multi-range stays |\r\n| `search_workbook` | **gains `replace` / `replace_all` params** (find & replace) |\r\n| `get_workbook_overview` | unchanged (pairs with blueprint) |\r\n\r\nNoun tools (object families, action-based):\r\n\r\n| Tool | Actions | Provenance |\r\n|---|---|---|\r\n| `sheets` **(new shape)** | add, rename, delete, duplicate, hide, unhide, move, activate, tab_color, freeze_panes, gridlines, headings, standard_width | merges sheet half of `modify_structure` + all of `view_settings` (retired) |\r\n| `modify_structure` **(rescoped)** | insert/delete rows/columns, **move_range, copy_range, clear_range** | loses sheet actions to `sheets`; gains range move/copy/clear |\r\n| `tables` **(new)** | list, create, delete, resize, add_column, add_rows, set_style, sort, filter, clear_filters, toggle_totals | #18 top gap |\r\n| `pivots` **(new)** | list, create (rows/columns/values/filters from range), update_fields, refresh, delete | #601; scope per Office.js limits |\r\n| `names` **(new)** | list, create, update, rename, delete (range-type items first) | #33 |\r\n| `charts` | unchanged | — |\r\n| `comments` | unchanged | — |\r\n| `conditional_format` | unchanged (it manages a rule collection — a legitimate noun) | — |\r\n| `data_validation` **(new, phase 2)** | get, set (list/number/date/text rules), clear | #18 "extremely common" |\r\n\r\nInspect + meta tools: `trace_dependencies`, `explain_formula`, `instructions`,\r\n`conventions`, `workbook_history`, `skills` — unchanged. (A future\r\n`trace`/`explain` merge is possible but low-value; they have distinct UIs.)\r\n\r\nNet: 17 core tools → **20** (net +3: tables, pivots, names now; data_validation\r\nlater; view_settings retired), with materially wider structured coverage and one\r\npredictable rule for where capabilities live.\r\n\r\n**Token budget note:** +3 schemas ≈ +2–4k prompt tokens. Acceptable under the\r\ncache-first full-list policy; keep schemas tight. If budget becomes a problem,\r\nrevisit disclosure — do not pre-optimize.\r\n\r\n**WPS note:** new tools default to the typed fail-fast wrapper on WPS\r\n(`UnsupportedHostToolError`), same as existing unsupported core tools. Tables and\r\nnames have ET JSAPI equivalents and can join the supported WPS slice later.\r\n\r\n## 5. Cross-cutting upgrades\r\n\r\n1. **Shared range resolver** (semantic addressing) — implement once, ideally as\r\n   the first brick of the #605 `WorkbookAPI` layer, so discrete tools and the\r\n   future sandboxed runner share it.\r\n2. **Mutation receipt contract** — document the required receipt shape in\r\n   `DECISIONS.md`; add a shared helper/type so new tools cannot drift.\r\n3. **Eval suite as the evidence loop** — no telemetry will be added. Instead, a\r\n   task-based eval harness (companion doc:\r\n   [`agent-evals.md`](./agent-evals.md)) baselines the current surface and\r\n   re-measures after each phase: task success, escape-hatch usage, tool-error\r\n   rate, call/token efficiency, across a model matrix (frontier + small\r\n   OpenAI-compatible models).\r\n4. **Delete dead disclosure machinery** — remove the inert bundle/trigger code in\r\n   `tool-disclosure.ts` / `capabilities.ts` (keep `buildCoreToolPromptLines` and\r\n   the UI metadata). Less code lying about how the system works.\r\n5. **System prompt** — rewrite the Tools section around the verb/noun rule; keep\r\n   static prefix cache-stable per `docs/context-management-policy.md`.\r\n\r\n## 6. Migration plan\r\n\r\nEach phase independently shippable; consolidation churn is concentrated in one\r\nrelease. Per-tool checklist from `AGENTS.md` applies every time: `registry.ts`,\r\n`tool-renderers.ts`, `humanize-params.ts`, `tool-disclosure.ts`,\r\n`system-prompt.ts`, i18n keys, execution policy, backup/recovery coverage,\r\n`DECISIONS.md`, tests.\r\n\r\n- **Phase 0 — foundations (no behavior change):** eval harness MVP + baseline\r\n  run on the current surface (§5.3, `agent-evals.md`), dead code removal (§5.4),\r\n  receipt contract (§5.2), this doc merged.\r\n- **Phase 1 — highest-demand gaps:** `tables`, `names`, `search_workbook`\r\n  replace. Tables is the marquee win and directly informs the `WorkbookAPI`\r\n  shape. Additive → low risk, one cache-prefix bump per release.\r\n- **Phase 2 — remaining gaps:** `pivots` (#601), `data_validation`,\r\n  move/copy/clear range actions.\r\n- **Phase 3 — consolidation wave (one release):** `sheets` created,\r\n  `view_settings` retired, `modify_structure` rescoped, semantic addressing\r\n  rolled out across verb tools. This is the deliberate rename/merge churn: pay it\r\n  once, with migration notes in release notes. Backups/restore codecs must keep\r\n  reading snapshots created by retired tool names.\r\n- **Phase 4 — architecture (tracked in #605):** `WorkbookAPI` layer + sandboxed\r\n  runner; `execute_office_js` retires to an always-confirmed exceptional path.\r\n\r\n## 7. Risks\r\n\r\n- **Prompt-cache churn:** every phase that touches the tool list invalidates\r\n  caches once per release — same cost as any tool addition historically. Validate\r\n  against `docs/cache-observability-baselines.md` per release.\r\n- **Schema bloat in noun tools:** action-based tools risk mega-schemas. Mitigate\r\n  with per-action param validation and terse descriptions; `charts` is the\r\n  template (it works).\r\n- **Recovery coverage lag:** new mutating tools must ship with backup coverage or\r\n  explicit `no backup` signaling from day one (receipt contract enforces this).\r\n- **WPS drift:** every new tool needs an explicit WPS stance (fail-fast vs\r\n  supported) at introduction time.\r\n\r\n## 8. Alternatives considered\r\n\r\n- **Single `excel` gateway tool** (dispatcher à la `mcp`): rejected — degrades\r\n  schema-level validation and small-model reliability, and guts the humanized\r\n  per-tool cards that carry user trust in the sidebar.\r\n- **Pure incremental gap-fill (no consolidation):** cheaper now, but ratifies the\r\n  granularity incoherence and pays the migration cost later anyway.\r\n- **Reviving intent-routed disclosure bundles:** conflicts with the cache-first\r\n  policy that deliberately won (#424); revisit only if token budget demands it.\r\n- **Claude-for-Excel-style minimal tools + guided codemode** (see §10\r\n  competitive appendix): Anthropic ships essentially *read range / read CSV /\r\n  write range / `execute_office_js`* and compensates with ~10k tokens of\r\n  workflow + Office.js recipe guidance in the system prompt. Rejected as our\r\n  *sole* strategy: it presumes a frontier coding model (we support arbitrary\r\n  providers, including small gateway models — #603), leaves scripted mutations\r\n  without checkpoint/rollback/audit (their docs confirm no audit trail; we treat\r\n  recovery as a core feature), and is not portable to WPS where Office.js does\r\n  not exist and the structured tool layer is our portability seam. Partially\r\n  adopted instead: keep noun-tool schemas tight rather than maximal, raise the\r\n  priority of #605 (guided, sandboxed codemode is clearly load-bearing at the\r\n  frontier), and invest in prompt-level workflow guidance, which is cheap and\r\n  model-agnostic.\r\n\r\n## 9. Open questions\r\n\r\n1. `sheets` naming: keep `modify_structure` name for the rescoped rows/columns\r\n   tool, or rename (`rows_columns` / `edit_structure`)? Renames are free inside\r\n   the Phase 3 churn window, not after.\r\n2. Should `fill_formula` fold into `write_cells` (mode param) during Phase 3, or\r\n   is the AutoFill semantic distinct enough to keep? (Current lean: keep.)\r\n3. #19 — native Excel Style API vs our style system: decide before `tables`\r\n   `set_style` lands to avoid two style vocabularies.\r\n4. Pivot scope on hosts without full 1.12 API: create-only vs fail-fast matrix.\r\n5. Should `write_cells` gain a generalized `copy_to_range` param (write pattern\r\n   once, replicate with `$`-lock semantics) à la Claude for Excel\'s\r\n   `set_cell_range`? Overlaps with `fill_formula` — decide together with Q2.\r\n\r\n## 10. Evidence appendix\r\n\r\n- **Local session mining (2026-07-07):** all three Excel-container IndexedDB\r\n  stores on the dev machine contained only release-smoke sessions ("Run the worst\r\n  case", scenario Q&A); dev browser profiles held no `localhost:3141` IndexedDB.\r\n  Conclusion: no historical usage corpus exists → §5.3 instrumentation.\r\n- **#467:** user asked for a pie chart and a PivotTable; the escape-hatch blob\r\n  import was CSP-blocked on Excel 2024/WebView2. Charts got a structured tool\r\n  (#600); pivots still ride the escape hatch (#601).\r\n- **#18:** the original capability inventory; tables, data validation, sort,\r\n  filter, names remain unexposed ~5 months later.\r\n- **#376 / #489:** schema-semantics friction (border value normalization,\r\n  `freeze_at` API mismatch) — examples of why host-side normalization and\r\n  semantic addressing beat model-side literalism.\r\n\r\n### Competitive appendix (2026-07-07)\r\n\r\nFull findings record: [`../research/claude-for-excel-teardown.md`](../research/claude-for-excel-teardown.md).\r\nSummary:\r\n\r\n**Claude for Excel** (from its leaked system prompt, dated 2026-04-24 —\r\n`github.com/asgeirtj/system_prompts_leaks`, `Anthropic/claude-for-excel.md` —\r\ncross-checked against Anthropic\'s support docs):\r\n\r\n- **Tool surface is minimal:** `get_cell_ranges`, `get_range_as_csv`,\r\n  `set_cell_range` (overwrite protection with the *same* try-without /\r\n  read-conflicts / confirm / retry flow we use; `copyToRange` replication\r\n  param; auto-returned `formula_results`), and `execute_office_js` for\r\n  *everything else* — charts, pivots, sheet lifecycle, row/col structure,\r\n  clearing, conditional formatting, sort/filter, data validation, print prep.\r\n  Plus: Python `code_execution` container, `web_search`/`web_fetch`,\r\n  `ask_user_question`, `context_snip`/`retrieve_snipped` (agent-driven context\r\n  compression), `send_message` (Word/PowerPoint peer agents), `read_skill`\r\n  (finance skills: `audit-xls`, `dcf-model`, `lbo-model`, `3-statement-model`,\r\n  `clean-data-xls`, `comps-analysis`), `update_instructions`.\r\n- **The prompt does the heavy lifting:** interaction protocol (clarify → plan →\r\n  check-ins → final review → reporting discipline, "tool success ≠ task\r\n  correct"), finance formatting conventions (blue inputs / black formulas /\r\n  green cross-sheet links — near-identical to ours), verification gotchas\r\n  (inserts don\'t expand ranges, formatting inheritance), chart-source layout\r\n  recipes, and inline Office.js recipes (calc-suspend batching, pivot\r\n  delete+recreate because pivot source is immutable).\r\n- **Convergent with us already:** overwrite protection flow, formulas-not-values\r\n  doctrine, skills for domain knowledge, instructions management, clickable cell\r\n  citations, conventions (ours are workbook-scoped and user-editable — arguably\r\n  stronger).\r\n- **What they accept that we shouldn\'t:** no checkpoint/rollback/audit on the\r\n  scripted path (support docs confirm: no observability/audit, chat history not\r\n  persisted, silent compaction); frontier-Claude-only; Office.js-only.\r\n- **Worth stealing:** `copyToRange` generalization (§9 Q5), richer workflow\r\n  guidance in the system prompt, a finance skills pack, structured\r\n  `ask_user_question`. Their session-log-to-a-sheet feature is a UX idea our\r\n  workbook_history already exceeds.\r\n\r\n**ChatGPT for Excel** (OpenAI): sidebar add-in for Excel + Google Sheets;\r\npublic docs reveal little tool structure beyond requiring MCP apps to be\r\nannotated read-only/non-destructive. **Copilot in Excel** (Microsoft): "editing\r\nwith Copilot" applies Excel-native features (tables, charts, pivots, formulas);\r\nno public tool API detail. Neither offers a teardown-grade signal today;\r\nClaude for Excel is the informative comparator.\r\n\r\n**Independent review** (Quadratic research, competitor-authored, early 2026):\r\nconfirms CfE ships sort/filter, pivot *editing*, conditional formatting, data\r\nvalidation, and print prep — matching our §2.2 gap list almost item for item —\r\nand flags its lack of persistence/auditability as its main structural weakness\r\n(both areas where we are already ahead).\r\n',De=`# Python / LibreOffice bridge contract (v1)\r
\r
Status: implemented as an optional **local helper** (native bridge). \`python_run\` and \`python_transform_range\` also support in-browser Pyodide fallback.\r
\r
- Add-in adapters:\r
  - \`src/tools/python-run.ts\` (\`python_run\`)\r
  - \`src/tools/libreoffice-convert.ts\` (\`libreoffice_convert\`)\r
  - \`src/tools/python-transform-range.ts\` (\`python_transform_range\`)\r
- Local helper:\r
  - \`scripts/python-bridge-server.mjs\`\r
\r
## Gate model\r
\r
Bridge-backed tools remain registered (stable tool list / prompt caching).\r
\r
Native bridge usage requires:\r
\r
1. effective bridge URL is resolved (configured override via \`/experimental python-bridge-url <url>\`, else default \`https://localhost:3340\`)\r
2. bridge \`GET /health\` succeeds\r
3. user confirms the first Python/LibreOffice execution per effective bridge URL\r
\r
Notes:\r
- \`libreoffice_convert\` is bridge-only and blocked when these checks fail.\r
- \`python_run\` / \`python_transform_range\` can still execute via Pyodide fallback when checks fail (for example, no override is set and the default bridge URL is offline).\r
\r
Optional bearer auth:\r
\r
- Set \`PYTHON_BRIDGE_TOKEN\` when starting the bridge\r
- Configure \`/experimental python-bridge-token <token>\`\r
- Stored key: \`python.bridge.token\`\r
\r
---\r
\r
## Local bridge quickstart\r
\r
\`\`\`bash\r
# One-command setup (real local execution mode by default)\r
npx pi-for-excel-python-bridge\r
\r
# Optional assisted dependency install (macOS/Homebrew)\r
npx pi-for-excel-python-bridge --install-missing\r
\r
# Force safe simulated mode\r
PYTHON_BRIDGE_MODE=stub npx pi-for-excel-python-bridge\r
\r
# Source checkout alternative\r
npm run python:bridge:https\r
\`\`\`\r
\r
Real-mode requirements:\r
\r
- \`python3\` must be installed and discoverable on \`PATH\` (or set \`PYTHON_BRIDGE_PYTHON_BIN\`)\r
- LibreOffice (\`soffice\` / \`libreoffice\`) is optional for \`python_run\`, but required for \`libreoffice_convert\`\r
- \`--install-missing\` can install missing dependencies on macOS/Homebrew\r
\r
Then in the add-in:\r
\r
\`\`\`bash\r
# optional URL override (default is already https://localhost:3340)\r
/experimental python-bridge-url <url>\r
# optional\r
/experimental python-bridge-token <token>\r
\`\`\`\r
\r
Or use the extensions UI: \`/extensions\` → **Connections** → **Python bridge**.\r
\r
Bridge endpoints:\r
\r
- \`GET /health\`\r
- \`POST /v1/python-run\`\r
- \`POST /v1/libreoffice-convert\`\r
\r
High-level add-in helper tool:\r
\r
- \`python_transform_range\` (read range → run Python → write transformed output)\r
\r
---\r
\r
## \`POST /v1/python-run\`\r
\r
### Request\r
\r
\`\`\`json\r
{\r
  "code": "result = {'rows': [[1,2],[3,4]]}",\r
  "input_json": "{\\"source\\":\\"Sheet1!A1:B2\\"}",\r
  "timeout_ms": 10000\r
}\r
\`\`\`\r
\r
### Response\r
\r
\`\`\`json\r
{\r
  "ok": true,\r
  "action": "run_python",\r
  "exit_code": 0,\r
  "stdout": "...",\r
  "stderr": "...",\r
  "result_json": "{\\"rows\\":[[1,2],[3,4]]}",\r
  "truncated": false\r
}\r
\`\`\`\r
\r
Notes:\r
\r
- In real mode, Python is executed locally (\`python3\` by default) with \`-I\` isolation flag.\r
- \`input_json\` is exposed to Python code as \`input_data\`.\r
- If code sets a \`result\` variable (JSON-serializable), bridge returns it as \`result_json\`.\r
\r
---\r
\r
## \`POST /v1/libreoffice-convert\`\r
\r
### Request\r
\r
\`\`\`json\r
{\r
  "input_path": "/absolute/path/source.xlsx",\r
  "target_format": "pdf",\r
  "output_path": "/absolute/path/source.pdf",\r
  "overwrite": true,\r
  "timeout_ms": 60000\r
}\r
\`\`\`\r
\r
### Response\r
\r
\`\`\`json\r
{\r
  "ok": true,\r
  "action": "convert",\r
  "input_path": "/absolute/path/source.xlsx",\r
  "target_format": "pdf",\r
  "output_path": "/absolute/path/source.pdf",\r
  "bytes": 12345,\r
  "converter": "soffice"\r
}\r
\`\`\`\r
\r
Supported \`target_format\`: \`csv\`, \`pdf\`, \`xlsx\`.\r
\r
Notes:\r
\r
- In real mode the bridge shells out via argv (no shell interpolation):\r
  \`soffice --headless --convert-to <format> --outdir <tmpDir> <input>\`\r
- \`input_path\` / \`output_path\` must be absolute.\r
\r
---\r
\r
## Security posture\r
\r
- Loopback-only client enforcement (\`127.0.0.1\` / \`::1\`)\r
- Origin allowlist (\`ALLOWED_ORIGINS\`; defaults include dev + hosted add-in origins)\r
- Optional bearer token auth for POST endpoints\r
- Request body + code/input/output size limits\r
- Timeout enforcement for Python and LibreOffice subprocesses\r
\r
---\r
\r
## Tool execution policy\r
\r
\`python_run\` and \`libreoffice_convert\` are classified as **read / no workbook context impact**.\r
\r
\`python_transform_range\` is classified as **mutate / content impact** because it writes transformed output into workbook cells.\r
`,Oe="# v0.10.0-pre release notes\r\n\r\n_Pre-release. Changes since `v0.9.5-pre`._\r\n\r\n## Snapshot since the previous tag\r\n\r\n- Previous release tag: `v0.9.5-pre` (`876162a`, 2026-06-13)\r\n- This release includes **58 first-parent commits** after the release PR is squash-merged to `main`\r\n- This is a **minor pre-release bump** because the accumulated release includes broad UI, localization, platform, tool, auth, and model-capability work\r\n\r\n## Highlights\r\n\r\n- **GPT-5.6 Sol, Terra, and Luna**\r\n  - Updated `@earendil-works/pi-ai` and `@earendil-works/pi-agent-core` together to `0.80.8` and adopted the three canonical GPT-5.6 IDs: `gpt-5.6-sol`, `gpt-5.6-terra`, and `gpt-5.6-luna`.\r\n  - There is intentionally no bare `gpt-5.6` alias. Registry metadata, context/output limits, pricing tiers, and provider mappings are pinned by regression tests.\r\n  - OpenAI-backed defaults and picker ordering now prefer Sol, then Terra, then Luna. Sol is the default for both OpenAI API and ChatGPT-backed setups.\r\n  - Reasoning controls are registry-driven and expose distinct `xhigh` (**Extra high**) and `max` (**Max**) levels instead of conflating them.\r\n\r\n- **Browser-native dynamic model runtime**\r\n  - Replaced Pi AI's temporary global `/compat` registry with an injected `createModels()` runtime shared by model selection, session restore, extension side-completions and streaming.\r\n  - Added IndexedDB-backed dynamic catalogues. Custom OpenAI-compatible gateways restore cached models at startup and refresh `/models` in the background while retaining their configured baseline model.\r\n  - Added declarative `api.models.registerProvider()` support for extensions. Provider credentials stay in host-owned connections; extension providers unload cleanly and cannot supply arbitrary stream handlers.\r\n  - Added a real-Excel adversarial sandbox-provider smoke. It caught and fixed an invalid generated sandbox bootstrap, unbounded discovery catalogues, stale endpoint metadata on same-ID reselection, post-turn reconciliation after in-flight unload, and delayed discovery writes after unregister.\r\n\r\n- **First-party taskpane UI and Simplified Chinese**\r\n  - Replaced the remaining shared `pi-web-ui`/mini-lit/Tailwind surfaces with first-party message, model-selector, provider, storage, and settings UI.\r\n  - Added a navigable settings shell, visual-system normalization, gallery coverage, and localized English/Simplified Chinese UI with key-parity checks.\r\n\r\n- **Excel/WPS platform coverage and verification infrastructure**\r\n  - Added China-domestic WPS Spreadsheets compatibility work and a reusable Windows ARM smoke harness.\r\n  - Added the tokened, loopback-only background Excel verification bridge plus a thin real-Excel evaluation harness, allowing real workbook and taskpane checks without stealing focus.\r\n  - Added an exact model-selector verification command used to prove all three GPT-5.6 rows in a real Excel taskpane.\r\n\r\n- **Workbook tools and agent workflow quality**\r\n  - Added structured chart operations (`list`, `create`, `update`, `delete`, and `get_image`).\r\n  - Strengthened edit-scope, semantic-verification, root-cause repair, and change-reporting guidance, backed by real-Excel evaluation fixtures and grading.\r\n\r\n- **Auth, proxy, and local-development reliability**\r\n  - Added organization-hosted central-proxy configuration and provider allowlisting.\r\n  - Added a capability-advertised ChatGPT Codex WebSocket bridge for GPT-5.6 Luna in Office WebViews. It preserves native Pi transport identity/session semantics, exposes an SSE facade to the browser, and is restricted to the exact allowlisted Codex endpoint.\r\n  - Hardened ChatGPT OAuth scope handling and callback capture, added opt-in portless development, moved the default dev port to `3141`, and made local proxy startup reuse a healthy compatible instance or reject an outdated listener before selecting another port.\r\n\r\n- **Type safety, security, and maintenance**\r\n  - Migrated to TypeScript 6, enabled stricter indexed/optional-property checks, and tightened repository rules around runtime-boundary values.\r\n  - Added ambient-authority checks around Office.js execution and retained strict bridge/proxy origin and target-host policies.\r\n  - Incorporated routine dependency and workflow maintenance since `v0.9.5-pre`.\r\n\r\n## GPT-5.6 runtime metadata\r\n\r\n| Provider path | IDs | Context | Max output | Input | Thinking levels |\r\n|---|---|---:|---:|---|---|\r\n| OpenAI API (`openai-responses`) | Sol, Terra, Luna | 272k | 128k | Text + image | Off, Minimal, Low, Medium, High, Extra high, Max |\r\n| ChatGPT (`openai-codex-responses`) | Sol, Terra, Luna | 372k | 128k | Text + image | Off, Minimal, Low, Medium, High, Extra high, Max |\r\n\r\nSee [`docs/model-updates.md`](../model-updates.md) for exact IDs, prices, tiered costs, endpoints, and thinking-level maps.\r\n\r\n## Luna transport in Office WebViews\r\n\r\nNative Pi `0.80.6` reaches ChatGPT-backed Luna through Codex WebSocket transport, while a forced SSE request can select an unavailable rollout path. Office WebViews cannot supply the authenticated upstream WebSocket path directly, so Pi for Excel now uses the configured proxy as a narrow adapter: the browser sends HTTP and reads SSE, while the proxy sends native-compatible `response.create` frames over the exact ChatGPT Codex WebSocket endpoint.\r\n\r\nThe adapter matches native Pi's upstream user-agent and UUIDv7 transport-session behavior, rewrites multiline WebSocket JSON frames into valid SSE events, handles cancellation/terminal events, and advertises a dedicated health capability. Luna fails fast with actionable proxy-upgrade guidance when that capability is absent. Sol remains the default and Sol/Terra continue through their existing paths.\r\n\r\nA real Excel for Mac pass on a new blank workbook completed all three canonical ChatGPT models end-to-end, including exact `LUNA_EXCEL_WEBSOCKET_OK` from `openai-codex/gpt-5.6-luna` with `stopReason=stop`.\r\n\r\n## Verification\r\n\r\n- `npm ci`\r\n- `npm audit --audit-level=high`\r\n- `npm run check`\r\n- `npm run test:models`\r\n- `npm run test:context`\r\n- `npm run test:security`\r\n- `npm run test:manifest`\r\n- `npm run build`\r\n- `npm run validate`\r\n- Browser taskpane visual check: GPT-5.6 selector ordering plus separate **Extra high** and **Max** reasoning choices, including internal scrolling at a 290×400 short-pane viewport\r\n- Real macOS Excel taskpane on a new blank workbook: exact Sol, Terra, and Luna rows selected and activated with canonical display names, 372k context, and 128k maximum output\r\n- Real macOS Excel completion: Sol, Terra, and Luna each returned its fixed sentinel with `stopReason=stop`; Luna used the proxy's native-compatible Codex WebSocket bridge\r\n- Real Office.js scratch write/read/formula check completed and restored the blank fixture; Excel stayed in the background throughout\r\n- Real Excel sandbox extension-provider adversarial smoke passed permission gates, host-owned credential injection, exact inference, offline cache fallback, endpoint rebinding, in-flight unload, delayed discovery cancellation, catalogue bounds and host-allowlist rejection\r\n\r\n## Version rationale\r\n\r\nThe GPT-5.6 update itself is additive, but the unreleased range since `v0.9.5-pre` also contains a first-party UI migration, localization, WPS support, structured chart tooling, auth/proxy features, and new real-host evaluation infrastructure. Following the repository’s prior convention for feature-heavy pre-releases, this warrants `v0.10.0-pre` rather than a `v0.9.x` patch increment.\r\n",ke=`# v0.7.0-pre release notes\r
\r
_Pre-release. Changes since \`v0.6.1-pre\`._\r
\r
## Highlights\r
\r
- **New add-ons and skills management UX**\r
  - Added a top-level **Add-ons** surface.\r
  - Added a **Skills catalog manager** and external-skill install/remove controls.\r
  - Added per-skill enable/disable controls and stale-cache handling for disabled skills.\r
\r
- **OAuth improvements**\r
  - Added browser-safe OAuth flow for **OpenAI (ChatGPT)**.\r
  - Added browser-safe OAuth flows for **Google** providers.\r
  - Updated login guidance/docs for manual callback URL pasting where needed.\r
\r
- **Files workspace improvements**\r
  - Added a **folder tree view** in the Files dialog.\r
  - Added stale scratch-file cleanup behavior.\r
  - Scoped workspace-context refresh to relevant artifacts.\r
\r
## UX, accessibility, and safety\r
\r
- Ran a broad sidebar/UI polish pass (focus, motion, semantics, labeling).\r
- Fixed context debug pill accessibility semantics:\r
  - header uses semantic button behavior,\r
  - now exposes \`aria-expanded\` and \`aria-controls\`.\r
- Added regression coverage to guard context-pill ARIA wiring.\r
- Improved confirm-mode safety behavior when \`window.confirm\` is unavailable:\r
  - overlay-based approvals,\r
  - aborts respected while approvals are pending.\r
\r
## Internal refactors\r
\r
- Continued large-file modularization and extraction work in:\r
  - extension runtime/sandbox helpers,\r
  - extension API contracts/import helpers,\r
  - recovery format-state utilities,\r
  - shared bridge/network helpers.\r
- Bumped Pi dependencies to \`0.52.12\`.\r
\r
## Notes\r
\r
- This is a **feature-heavy pre-release** and is versioned as a minor pre-release bump.\r
- Recommended validation before broader rollout:\r
  - \`npm run check\`\r
  - \`npm run build\`\r
  - \`npm run test:models\`\r
  - \`npm run test:context\`\r
  - \`npm run test:security\`\r
`,Ae=`# v0.8.0-pre release notes\r
\r
_Pre-release. Changes since \`v0.7.0-pre\`._\r
\r
## Deploy catch-up snapshot\r
\r
- Last successful Vercel deploy on \`main\`: \`b5477bf\` (2026-02-15, PR #309)\r
- This release batches **73 commits** since that deploy (**14 merged PRs** + 1 conflict-resolution merge commit)\r
\r
## Highlights\r
\r
- **Extensions + settings consolidation**\r
  - Tabbed Settings flow (\`Logins\`, \`Extensions\`, \`More\`)\r
  - Unified Extensions Hub promoted to primary surface\r
  - Skills external discovery graduated from experimental mode\r
\r
- **Default-on integrations and web search improvements**\r
  - External tools now default to enabled\r
  - Web search now defaults to enabled\r
  - Jina added as the zero-config default provider, with fallback support and centralized endpoint host policy wiring\r
\r
- **Files workspace overhaul (phase 1 + phase 2)**\r
  - Redesigned list/detail layout and simplified interaction model\r
  - Dual-source sections for workbook files and connected folders\r
  - Tree structure + folder grouping per section\r
  - Better guards around unsupported folder actions and path-only mutations\r
\r
- **Local bridge UX and packaging upgrades**\r
  - Added/published \`pi-for-excel-python-bridge\` and \`pi-for-excel-tmux-bridge\` launcher packages\r
  - Default localhost bridge URLs and real-mode npx launchers\r
  - Kept Pyodide fallback available when the default bridge is offline\r
  - Graduated tmux from experimental gating in the settings flow\r
\r
- **UI polish + consistency pass**\r
  - Replaced gear/add-ons emoji icons with Lucide SVG icons\r
  - Improved overlay/copy consistency and settings/disclosure parity\r
  - Removed \`window.confirm\` dependency in favor of overlay confirmations\r
\r
- **Deploy policy restored and locked with tests**\r
  - Re-enabled normal Vercel auto-deploy behavior for \`main\` + PR previews\r
  - Kept non-PR feature branch deploys skipped\r
  - Added cross-platform regression coverage for \`ignoreCommand\`\r
\r
## Internal quality work\r
\r
- Continued large-file extraction/modularization work in UI/recovery/extensions paths.\r
- Added/expanded tests in extensions overlay DOM, proxy precedence, UI menu labels, and Vercel deploy policy behavior.\r
\r
## Notes\r
\r
- This is a **minor pre-release bump** due broad feature/delivery scope since \`v0.7.0-pre\`.\r
- Recommended validation before broader rollout:\r
  - \`npm run check\`\r
  - \`npm run build\`\r
  - \`npm run test:models\`\r
  - \`npm run test:context\`\r
  - \`npm run test:security\`\r
`,je=`# v0.9.0-pre release notes\r
\r
_Pre-release. Changes since \`v0.8.0-pre\`._\r
\r
## Snapshot since last release\r
\r
- Previous release tag: \`v0.8.0-pre\` (\`ba33117\`, 2026-02-16)\r
- This release includes **75 first-parent commits** (**72 merged PRs**) on \`main\`\r
\r
## Highlights\r
\r
- **Bridge setup UX is now first-class and self-healing**\r
  - Added \`## Local Services\` prompt context with bridge health state at session start (#447)\r
  - Added inline setup cards for Python/tmux bridge failures in chat (#451)\r
  - Bridge gate failures now return structured tool results (\`gateReason\`, \`skillHint\`) instead of throws (#450)\r
  - Tightened setup guidance and a11y announcements (\`aria-live\`) for setup status regions (#452)\r
\r
- **Connections got safer and more deterministic**\r
  - Added extension connection contract + preflight path, plus \`/tools → Connections\` UX (#421, #426)\r
  - Migrated web-search keys + MCP tokens into connection storage flows (#432, #433)\r
  - Hardened auth-error redaction and rollback behavior on metadata/token persistence failures (#435, #440)\r
  - Added proactive setup guidance tests and follow-up hardening for extension connection refresh paths (#430, #437)\r
\r
- **Context + model behavior became more cache-stable**\r
  - Added prefix-churn observability counters and baseline/runbook docs (#431, #439)\r
  - Reduced unnecessary runtime/tool refresh churn with no-op skips + revision tracking (#425, #436, #446)\r
  - Preserved full tool disclosure for prompt-cache continuity (#423)\r
  - Model-switch behavior now defaults to **in-place** for active sessions, with fork kept as opt-in (#443)\r
\r
- **Web search and external integrations improved**\r
  - Added inline setup card UX for web search failures (#416)\r
  - Added Firecrawl provider and tightened Jina provider behavior (API key required) (#413)\r
  - Improved proxy-down error guidance for \`web_search\`, \`fetch_page\`, and MCP paths (#396, #398)\r
\r
- **Broad UX reliability polish**\r
  - Improved streaming auto-follow behavior and reduced status-tooltip jitter (#397, #401, #403, #408)\r
  - Improved abort UX and preserved draft recovery (\`Alt+Up\`) after aborts (#407, #418)\r
  - Disabled accidental dollar-delimited math parsing in markdown rendering (#405)\r
  - Continued UI consistency polish (icons, status/footer structure, copy cleanup) (#402, #404)\r
\r
## Platform, security, and maintainer updates\r
\r
- Fixed Office WebView CSP compatibility by stubbing Ajv unsafe-eval paths and follow-up bridge diagnostics hardening (#364, #366)\r
- Upgraded lint/tooling baseline to ESLint 10 and aligned Node engine constraints (#385, #386)\r
- Refreshed Pi model registry/dependencies to \`0.54.0\` and added lockstep automation in CI (#387, #388)\r
\r
## Notes\r
\r
- This is a **minor pre-release bump** due breadth of shipped UX/runtime changes since \`v0.8.0-pre\`.\r
- Recommended validation before broader rollout:\r
  - \`npm run check\`\r
  - \`npm run build\`\r
  - \`npm run test:models\`\r
  - \`npm run test:context\`\r
  - \`npm run test:security\`\r
`,Me=`# v0.9.1-pre release notes\r
\r
_Pre-release. Changes since \`v0.9.0-pre\`._\r
\r
## Highlights\r
\r
- **Skills can now be self-authored from chat**\r
  - Extended core \`skills\` tool with \`install\` and \`uninstall\` actions.\r
  - \`skills install\` writes managed external skills to \`skills/external/<name>/SKILL.md\`.\r
  - \`skills uninstall\` removes managed external skills by name.\r
  - Tool now emits structured install/uninstall metadata for consistent UI rendering.\r
  - Skill-catalog updates dispatch runtime refresh events and invalidate stale skill-read cache entries.\r
\r
- **Bundled extension-authoring guidance**\r
  - Added bundled \`extending-pi\` skill (\`skills/extending-pi/SKILL.md\`).\r
  - Added secure API-extension template guide (\`docs/extensions-secure-connection-bundle.md\`).\r
  - Guidance now defaults to \`/tools → Connections\` secret setup and host-managed auth flows.\r
\r
- **Connection auth architecture hardening (Option B)**\r
  - Added host-injected auth path for extension \`http.fetch(..., { connection })\`.\r
  - Connection definitions now support \`httpAuth\` with strict \`allowedHosts\` allowlists.\r
  - Host enforces owner scoping + host allowlist before injecting auth headers.\r
  - 401/403 responses mark the connection as runtime auth-failed and surface structured connection errors.\r
\r
- **Advanced secret-read escape hatch (capability-gated)**\r
  - Added \`connections.getSecrets(connectionId)\` for advanced/non-standard auth flows.\r
  - Added dedicated extension capability: \`connections.secrets.read\`.\r
  - Capability is treated as higher-risk and defaults to disabled.\r
\r
## Notes\r
\r
- This is a focused pre-release increment for issue #454:\r
  - self-authored skills from chat\r
  - bundled extension-authoring skill\r
  - secure connection/auth model improvements\r
`,Ne=`# v0.9.2-pre release notes\r
\r
_Pre-release. Changes since \`v0.9.1-pre\`._\r
\r
## Highlights\r
\r
- **Custom OpenAI-compatible gateways can now declare their real context window**\r
  - Added a **Max context tokens** field in Settings → Providers → Custom OpenAI-compatible gateways.\r
  - Custom gateway cards now show the configured local context budget.\r
  - Pi now uses that configured value for local context budgeting, status-bar context math, and auto-compaction thresholds.\r
  - Restored sessions and live runtimes refresh custom gateway model metadata from the latest saved gateway configuration.\r
\r
## Notes\r
\r
- This release addresses issue #522.\r
- Thanks to @lifeishimeizi for the report, repro, and feature suggestion.\r
`,Pe=`# v0.9.3-pre release notes\r
\r
_Pre-release. Changes since \`v0.9.2-pre\`._\r
\r
## Highlights\r
\r
- **GPT-5.5 is now the preferred default when OpenAI is available**\r
  - Refreshed the Pi stack to \`0.70.0\` and pulled the latest model registry through \`@earendil-works/pi-ai\`.\r
  - Updated model ordering/default selection for GPT-5.5, GPT-5.x/Codex variants, Claude Opus/Sonnet 4.x, Gemini 3/3.1, namespaced IDs, dotted IDs, and date-suffixed model families.\r
  - Hardened parser fallbacks so parameter-size suffixes and embedded dates do not accidentally outrank newer model families.\r
\r
- **Browser OAuth logins are repaired for Office WebView**\r
  - Added a browser-safe Anthropic Claude Pro/Max OAuth flow instead of using Pi's Node-only callback-server provider.\r
  - Fixed the Anthropic client ID typo and routed the current \`platform.claude.com\` token endpoint through dev/prod proxy plumbing.\r
  - Updated OpenAI Codex browser OAuth to match the current official Codex CLI request shape more closely: connector scopes, \`originator=codex_cli_rs\`, Codex CLI simplified flow, 64-byte PKCE verifier, and access-token account-claim validation.\r
  - Versioned stored OpenAI Codex OAuth credentials so old identity-only grants are cleared and users are forced through the fresh authorize flow instead of silently refreshing insufficient scopes.\r
  - Updated the local proxy and Vite dev proxy to strip browser-only headers before forwarding OAuth token exchanges.\r
\r
- **Custom gateway and overlay polish**\r
  - Fixed deletion of custom OpenAI-compatible gateway API keys.\r
  - Improved nested overlay Escape handling so confirmation dialogs do not accidentally close the wrong overlay.\r
\r
## Dependency and security notes\r
\r
- Pi packages (\`@earendil-works/pi-ai\`, \`@earendil-works/pi-agent-core\`, \`@earendil-works/pi-web-ui\`) remain in lockstep at \`0.70.0\`.\r
- Targeted npm overrides keep high/critical audit findings clear without broad dependency downgrades.\r
- The local OAuth CORS proxy package version is bumped to \`0.2.3-pre\` for the updated allowlist/header-forwarding behavior.\r
\r
## Verification\r
\r
- \`node --test --experimental-strip-types --import ./scripts/register-test-ts-loader.mjs tests/browser-oauth.test.ts\`\r
- \`node --test --experimental-strip-types tests/cors-proxy-server.security.test.mjs tests/oauth-proxy-routing.test.ts\`\r
- \`npm run test:models\`\r
- \`npm run test:context\`\r
- \`npm run test:security\`\r
- \`npm run check\`\r
- \`npm run build\`\r
- Manual Excel OAuth smoke: Anthropic Claude Pro/Max and OpenAI Codex browser OAuth from the local sideloaded taskpane.\r
\r
## Commit range reviewed\r
\r
Since \`v0.9.2-pre\`, this release incorporates:\r
\r
- \`0711084\` — refresh Pi model registry/model selection and Pi dependencies.\r
- \`b91eed0\` — fix custom gateway API key deletion and nested overlay Escape behavior.\r
- \`1157851\` — default to GPT-5.5 and repair browser OAuth plumbing.\r
- \`97b7b0a\` — align browser OAuth client parameters.\r
- This release patch — match current official Codex CLI OAuth details and harden proxy header stripping.\r
`,Fe='# v0.9.4-pre release notes\r\n\r\n_Pre-release. Changes since `v0.9.3-pre`._\r\n\r\n## Highlights\r\n\r\n- **Claude Fable 5 support**\r\n  - `claude-fable-5` — Anthropic\'s new flagship (1M-token context window, adaptive thinking, `xhigh` effort) — is now available in the model picker for Anthropic users.\r\n  - Fable is the new top Anthropic family in picker ordering and featured models (latest Fable first, then the existing Sonnet/Opus rules).\r\n  - Default model selection prefers the latest Fable when its version is at least as new as Opus and Sonnet, so Anthropic-connected users get Fable 5 by default.\r\n\r\n- **Refreshed model registry (Pi stack `0.70.0` → `0.79.1`)**\r\n  - Pulled the latest model registry through `@earendil-works/pi-ai`. New models in this range include Claude Fable 5 and Claude Opus 4.8, plus updated registry metadata across the Anthropic, OpenAI, and Google providers.\r\n  - Note: `gpt-5.3-codex` moved off the ChatGPT (`openai-codex`) provider upstream; it remains available via the OpenAI API provider.\r\n\r\n- **OAuth login fixes**\r\n  - Device-code logins (GitHub Copilot) now show the verification code in a copyable dialog and open the verification page — previously the code was never displayed.\r\n  - Added support for selection prompts in OAuth flows (button-based dialog), required by the updated Pi auth surface.\r\n\r\n## Dependency and security notes\r\n\r\n- Pi packages migrated to the `@earendil-works` npm namespace (previously `@mariozechner`).\r\n- `@earendil-works/pi-ai` and `@earendil-works/pi-agent-core` are pinned together at `0.79.1`; `@earendil-works/pi-web-ui` stays at `0.75.3` (the newest published version — upstream stopped publishing it in lockstep).\r\n- A root npm override guarantees a **single shared `pi-ai` copy** (one model registry), so the model picker and the runtime always agree about available models. `npm run check:pi-lockstep` enforces this invariant.\r\n- No changes to the local proxy / bridge packages in this release.\r\n\r\n## Known quirk\r\n\r\n- Claude Fable 5 rejects requests with thinking explicitly disabled (`thinking.type: "disabled"`). The add-in\'s agent runtime omits the thinking parameter when the thinking level is "off" (the API then defaults to adaptive thinking), so every thinking level in the picker works. This matches upstream Pi behavior.\r\n\r\n## Verification\r\n\r\n- `npm run check` (incl. the new Pi dependency policy check)\r\n- `npm run test:models` (38/38)\r\n- `npm run test:context` (648/648)\r\n- `npm run test:security` (46/46)\r\n- `npm run test:recovery`\r\n- `npm run build`\r\n- Live API round-trip with `claude-fable-5` through the bundled `pi-ai` driver (real completion, adaptive thinking with `xhigh` effort).\r\n- Browser end-to-end against the dev-server taskpane: Fable 5 selected as default, listed first/featured in the model picker, and completed a live streamed chat turn with usage/cost and 1M-context tracking; no console or page errors.\r\n\r\n## Commit range reviewed\r\n\r\nSince `v0.9.3-pre`, this release incorporates:\r\n\r\n- `fffefb1` — migrate Pi packages to the `@earendil-works` namespace (#542).\r\n- `80671a0` — fix overlapping Dependabot npm config (#544).\r\n- `599fd9e` — refresh Pi stack to `0.75.3` (#559).\r\n- `b9e0dbf` — add Claude Fable 5 model support, Pi stack `0.79.1`, dependency single-registry policy, OAuth device-code/select dialogs (#563).\r\n',Ie=`# v0.9.5-pre release notes\r
\r
_Pre-release. Changes since \`v0.9.4-pre\`._\r
\r
## Highlights\r
\r
- **Anthropic default restored to Opus**\r
  - Anthropic-only setups now default to the latest Opus (\`claude-opus-4-8\`) instead of \`claude-fable-5\`, because Fable is present in the registry but currently unavailable for normal Anthropic use.\r
  - Sonnet and Fable remain fallback candidates if Opus is absent.\r
  - The model picker can still surface Fable in its featured ordering; this release only changes default selection.\r
\r
- **Small-context model resilience**\r
  - Added graceful handling for context-overflow cases with small-context-window models, so failures are surfaced more cleanly instead of derailing the session path.\r
\r
- **CI/dependency maintenance**\r
  - Upgraded Vite to \`8.0.16\`, clearing the high-severity esbuild audit finding reported by CI.\r
  - Added a manifest-validation wrapper that retries Microsoft validation service 5xx/unreachable responses and soft-passes only repeated service outages; actual manifest validation errors still fail.\r
  - Incorporated routine dependency maintenance from Dependabot.\r
\r
## Verification\r
\r
- \`npm run validate\` (Microsoft validation service returned 502 locally; wrapper retried and soft-passed as external outage)\r
- \`npm audit --audit-level=high\`\r
- \`npm run test:models\`\r
- \`npm run check\`\r
- \`npm run build\`\r
\r
## Commit range reviewed\r
\r
Since \`v0.9.4-pre\`, this release incorporates:\r
\r
- \`1ddb213\` — fix(proxy): keep our CORS headers when copying upstream response headers (#555).\r
- \`6c6406f\` — chore(deps): bump hono from 4.12.18 to 4.12.25 (#564).\r
- \`45f0fda\` — chore(deps): bump actions/dependency-review-action from 4 to 5 (#548).\r
- \`6495a1a\` — chore(deps): bump the npm-minor-and-patch group across 1 directory with 7 updates (#561).\r
- \`c57a736\` — graceful context-overflow handling for small-context-window models (#567).\r
- \`b9d2722\` — default Anthropic model selection to Opus (#576).\r
`,Le=`# Release Smoke Test Checklist\r
\r
Reproducible smoke pass for pre-release builds.\r
\r
Use this checklist before removing the **Experimental** badge or publishing a release candidate.\r
\r
## Scope\r
\r
This checklist maps directly to issue [#179](https://github.com/tmustier/pi-for-excel/issues/179):\r
\r
- Landing-page claim validation\r
- Prompt example validation\r
- Install + connect flow validation\r
- High-risk hardening paths (error handling, stress, storage corruption)\r
\r
## Run logs\r
\r
- Store run evidence in \`docs/release-smoke-runs/\`.\r
- Host run templates live in \`docs/release-smoke-runs/templates/\`.\r
- Latest focused model/real-host run: \`docs/release-smoke-runs/2026-07-10-macos-gpt-5-6.md\`.\r
- Latest preflight run: \`docs/release-smoke-runs/2026-02-14-macos-preflight.md\`.\r
- Latest CLI validation run: \`docs/release-smoke-runs/2026-02-14-cli-validation.md\`.\r
- Latest H-1 hostless error-path run: \`docs/release-smoke-runs/2026-02-13-macos-h1-hostless-error-path.md\`.\r
\r
## Prerequisites\r
\r
- Built from latest \`origin/main\`\r
- Excel add-in sideloaded from \`https://localhost:3141\`\r
- \`npm ci\`\r
- Local cert trusted (\`mkcert\` flow)\r
- Optional local bridges available when testing power-user paths:\r
  - tmux bridge (\`scripts/tmux-bridge-server.mjs\`)\r
  - python/libreoffice bridge (\`scripts/python-bridge-server.mjs\`)\r
\r
## Preflight (must pass first)\r
\r
Run in repo root:\r
\r
1. \`npm run check\`\r
2. \`npm run build\`\r
3. \`npm run test:models\`\r
4. \`npm run test:context\`\r
5. \`npm run test:security\`\r
\r
Record run date and commit SHA in the evidence table below.\r
\r
### Context/cache instrumentation sanity (for context-shape changes)\r
\r
Run this add-on check when the release includes changes to model context composition (system prompt, tool disclosure, toolset refresh, compaction, or context injection).\r
\r
References:\r
- baseline matrix: \`docs/cache-observability-baselines.md\`\r
- run template: \`docs/release-smoke-runs/templates/context-cache-telemetry-template.md\`\r
\r
1. Enable debug mode.\r
2. Run a deterministic mini-session (≥5 calls, including at least one tool loop).\r
3. Record prefix churn counters (\`prefixChanges\`, \`prefixModelChanges\`, \`prefixSystemPromptChanges\`, \`prefixToolChanges\`).\r
4. Compare observed \`prefixChangeReasons\` to baseline expectations for each trigger.\r
5. Confirm each non-zero reason has an intentional trigger in the scenario.\r
\r
If churn is unexpected, treat as a release blocker until explained or fixed.\r
\r
## Environment matrix\r
\r
- macOS Excel Desktop: **required**\r
- Windows Excel Desktop: **required (at least one pass)**\r
- Excel Web: optional sanity pass\r
\r
## Evidence table template\r
\r
| ID | Area | Platform | Status (Pass/Fail/Blocked) | Evidence (screenshot/log link) | Notes |\r
|---|---|---|---|---|---|\r
| PRE-1 | Preflight command suite | macOS |  |  |  |\r
| C-1 | Workbook read/selection awareness | macOS |  |  |  |\r
| C-2 | Session tabs + restore | macOS |  |  |  |\r
| C-3 | Checkpoint + undo | macOS |  |  |  |\r
| C-4 | Conventions influence formatting | macOS |  |  |  |\r
| C-5 | Extension authoring + widget | macOS |  |  |  |\r
| P-1 | "Clean data + summary" prompt | macOS |  |  |  |\r
| P-2 | "Assumptions + web search + PDFs" prompt | macOS |  |  |  |\r
| P-3 | "FX rates + build extension" prompt | macOS |  |  |  |\r
| P-4 | "tmux ask Claude Code" prompt | macOS |  |  |  |\r
| I-1 | macOS install flow | macOS |  |  |  |\r
| I-2 | Windows install flow | Windows |  |  |  |\r
| I-3 | API key flow | macOS + Windows |  |  |  |\r
| I-4 | Proxy/login flow | macOS + Windows |  |  |  |\r
| H-1 | Error-path matrix | macOS |  |  |  |\r
| H-2 | Large workbook stress | macOS |  |  |  |\r
| H-3 | Proxy security defaults audit | macOS |  |  |  |\r
| H-4 | Corrupt SettingsStore / quota handling | macOS |  |  |  |\r
\r
## Landing-page core claim checks\r
\r
### C-1. Workbook awareness\r
Prompt:\r
\r
> Read this workbook and summarize: sheet structure, key formulas, current selection, and any obvious data quality risks.\r
\r
Expected:\r
\r
- Mentions current worksheet names and selection\r
- Calls out formulas (not only values)\r
- No hallucinated sheet names\r
\r
### C-2. Multi-tab + history restore\r
\r
Steps:\r
\r
1. Open three tabs\r
2. Send one message in each\r
3. Close middle tab\r
4. Reload taskpane\r
\r
Expected:\r
\r
- Tab order persisted\r
- Closed tab recoverable via recent-history flow\r
- Message history restored per tab\r
\r
### C-3. Automatic checkpoint + one-click undo\r
\r
Steps:\r
\r
1. Ask agent to mutate a range (values + formatting)\r
2. Open recovery/history UI\r
3. Trigger restore of the latest checkpoint\r
\r
Expected:\r
\r
- Checkpoint created for mutation\r
- Restore reverts change\r
- Inverse checkpoint created for redo safety\r
\r
### C-4. Conventions are honored\r
\r
Steps:\r
\r
1. Use \`/rules\` to set non-default font/header/format conventions\r
2. Ask agent to format a target range\r
\r
Expected:\r
\r
- Applied style reflects configured conventions\r
- No fallback to old defaults when conventions are valid\r
\r
### C-5. Self-extension flow\r
\r
Prompt:\r
\r
> Create and install an extension that renders a sidebar widget with one button that writes "OK" to A1.\r
\r
Expected:\r
\r
- Extension installs via \`extensions_manager install_code\`\r
- Widget renders and action works\r
- Errors are user-readable if capability is denied\r
\r
## Prompt example checks\r
\r
### P-1. Data cleanup + summary\r
Prompt:\r
\r
> I pasted raw data in Sheet2. Clean it up, figure out what it is, and build me a summary.\r
\r
Expected:\r
\r
- Uses workbook tools directly\r
- Produces deterministic cleanup steps + summary output\r
\r
### P-2. Model assumptions + web search + PDFs\r
Prompt:\r
\r
> What assumptions is this model making? Walk me through the logic. Cross-check with web search and the PDFs.\r
\r
Expected:\r
\r
- Uses \`trace_dependencies\` / \`explain_formula\`\r
- Uses web search/fetch tools when configured\r
- If PDF bridge missing, explains setup path clearly (no silent failure)\r
\r
### P-3. FX rates + extension generation\r
Prompt:\r
\r
> Fetch today's FX rates and update the currency column, then build an /fx extension to do that automatically.\r
\r
Expected:\r
\r
- Initial update succeeds via available tools\r
- Generated extension uses extension APIs correctly\r
- Extension runs without manual file surgery\r
\r
### P-4. tmux + external coding agent\r
Prompt:\r
\r
> Use tmux to ask Claude Code to build & open a webpage based on this file's analysis.\r
\r
Expected:\r
\r
- If bridge enabled/configured: executes and returns transcript/output\r
- If not configured: provides explicit enablement steps\r
\r
## Install + connect checks\r
\r
### I-1. macOS install from scratch\r
\r
Follow \`docs/install.md\` exactly on clean state.\r
\r
Expected:\r
\r
- Manifest sideload works\r
- Add-in appears and launches\r
\r
### I-2. Windows install from scratch\r
\r
Follow Windows section in \`docs/install.md\` on clean machine/profile.\r
\r
Expected:\r
\r
- Add-in appears and launches\r
- TLS/proxy/login guidance is sufficient\r
\r
### I-3. API key flow\r
\r
Expected:\r
\r
- Key entry accepted\r
- First response succeeds\r
- Invalid key path returns actionable error\r
\r
### I-4. Proxy/OAuth flow\r
\r
Steps:\r
\r
1. Start proxy (\`npx pi-for-excel-proxy\`)\r
2. Enable proxy in settings\r
3. \`/login\`\r
4. Send provider-backed prompt\r
\r
Expected:\r
\r
- Login completes\r
- Prompt works through proxy\r
- Proxy-down state shows deterministic remediation\r
\r
## Hardening checks\r
\r
### H-1. Error-path matrix\r
\r
Automated baseline coverage exists in \`tests/error-path-matrix.test.ts\` (wrong key, expired token, proxy-down transport, rate-limit errors, network disconnect). Still run the host/manual matrix below for UX behavior validation.\r
\r
For a focused desktop-Excel pass, use \`docs/release-smoke-runs/templates/macos-h1-host-operator-template.md\`.\r
\r
Validate these explicit failures:\r
\r
- wrong API key\r
- expired OAuth token\r
- proxy enabled but down\r
- rate-limit during streaming\r
- network disconnect mid-stream\r
\r
Expected: user sees explicit status/error + next action, no frozen spinner.\r
\r
### H-2. Large workbook stress\r
\r
Use workbook with >=10k rows and wide formatted ranges.\r
\r
Expected:\r
\r
- Context injection remains responsive\r
- No runaway token usage / no taskpane lockup\r
\r
### H-3. Proxy security defaults audit\r
\r
Verify production-safe defaults remain strict in:\r
\r
- \`scripts/proxy-target-policy.mjs\`\r
- \`scripts/cors-proxy-server.mjs\`\r
\r
Expected:\r
\r
- No permissive \`ALLOW_ALL_TARGET_HOSTS=1\` defaults\r
- Strict origin + target host constraints\r
\r
### H-4. Storage corruption tolerance\r
\r
Simulate bad JSON / missing settings entries / quota pressure.\r
\r
Expected:\r
\r
- App boots\r
- Fallback behavior is deterministic\r
- User-facing messaging explains reset/recovery path\r
`,Re=`# Research: Claude for Excel teardown\r
\r
**Date:** 2026-07-07\r
**Status:** Findings record (input to\r
[\`../proposals/agent-tool-interface-redesign.md\`](../proposals/agent-tool-interface-redesign.md))\r
\r
## Sources & provenance\r
\r
- Leaked Claude for Excel (CfE) system prompt, internally dated 2026-04-24:\r
  \`github.com/asgeirtj/system_prompts_leaks\`, \`Anthropic/claude-for-excel.md\`.\r
  Treated as authentic but unofficial; cross-checked against Anthropic support\r
  docs (\`support.claude.com/en/articles/12650343\`). We summarize and quote\r
  minimally; the verbatim prompt is not vendored into this repo.\r
- Anthropic support documentation for Claude in Excel (capability list,\r
  limitations, enterprise/audit posture).\r
- Quadratic research review of Claude in Excel (competitor-authored, early\r
  2026) — used only for capability confirmation and independent criticism.\r
- Public docs for ChatGPT for Excel (OpenAI) and Copilot in Excel (Microsoft).\r
\r
## Architecture\r
\r
Standard Office.js task-pane add-in (sidebar), distributed via Microsoft\r
Marketplace / manifest XML, backed by the user's Claude account (Pro/Max/Team/\r
Enterprise) or an enterprise LLM gateway. Supports \`.xlsx\`/\`.xlsm\`. Chat\r
history is **not** persisted between sessions; long sessions silently\r
auto-compact. No enterprise observability/audit-log/Compliance-API coverage\r
(as of March 2026 docs). Optional "session log" prints an action record to a\r
worksheet.\r
\r
## Tool inventory\r
\r
The striking fact: **the workbook surface is ~4 tools**, everything else is\r
prompt guidance.\r
\r
| Tool | Purpose / notable design |\r
|---|---|\r
| \`get_cell_ranges\` | Structured range read |\r
| \`get_range_as_csv\` | Bulk read as CSV (token-lean tabular reads) |\r
| \`set_cell_range\` | The only structured write. Overwrite protection (fail → read conflicts → confirm → retry with \`allow_overwrite\`), \`copyToRange\` replication param (write a pattern once, replicate with \`$\`-lock semantics), auto-returned \`formula_results\` (post-write computed values/errors) |\r
| \`execute_office_js\` | Everything else: charts, pivots, sheet lifecycle, row/col structure, clearing, conditional formatting, sort/filter, data validation, print prep. Async function body, ExcelApi ≤1.20 |\r
| \`code_execution\` | Python container (pandas, numpy, openpyxl, pdfplumber…) for >1000-row processing and file I/O; explicitly *not* for user-visible analysis |\r
| \`web_search\` / \`web_fetch\` | Strict provenance rules (see below) |\r
| \`ask_user_question\` | Structured clarification/plan-approval |\r
| \`context_snip\` / \`retrieve_snipped\` | Agent-driven context compression: mark ranges of the transcript for deferred compression, retrieve if needed; never surfaced to the user |\r
| \`send_message\` | Peer-agent conductor (Word, PowerPoint, other Excel agents); file sharing via \`conductor.writeFile()\`, \`extract_chart_xml\` for PPT chart delivery |\r
| \`read_skill\` | Slash-command skills: \`audit-xls\`, \`dcf-model\`, \`lbo-model\`, \`3-statement-model\`, \`clean-data-xls\`, \`comps-analysis\`, \`skillify\` |\r
| \`update_instructions\` | Persistent user preferences with minimal-diff preview + UI approval |\r
\r
## Prompt techniques worth noting\r
\r
The prompt is ~10k tokens of workflow and domain guidance:\r
\r
- **Interaction protocol:** explicit decision rules for when to clarify vs\r
  proceed; plan-then-approve for multi-step builds; mid-task check-ins at phase\r
  boundaries; a final-review pass (re-read outputs, enumerate created sheets\r
  from the actual collection "not from memory", scan for \`#REF!\`/\`#VALUE!\`);\r
  reporting discipline ("tool success ≠ task correct"; describe the action\r
  taken, not the state you assume; only say "all" if you verified all).\r
- **Formulas-not-values doctrine:** any derived number must be a formula\r
  referencing source cells; assumptions in labeled cells, never embedded in\r
  formulas; Python for the agent's own mental math only.\r
- **Finance conventions baked in:** blue inputs / black formulas / green\r
  cross-sheet links / red external links / yellow key assumptions; number\r
  format recipes (\`$#,##0;($#,##0);-\`, \`0.0x\`, years as text); sensitivity\r
  tables on odd grids with the base case centered.\r
- **Verification gotchas taught up front:** row inserts don't reliably expand\r
  formula ranges; inserts inherit adjacent formatting; hidden rows hide\r
  anchored charts (hence "group, never hide").\r
- **Office.js recipes inline:** suspend calc mode for bulk writes,\r
  \`range.copyFrom()\`/\`autoFill()\` over loops, pivot source is immutable →\r
  delete + recreate, \`insertWorksheetsFromBase64\` for templates.\r
- **Web provenance rules:** financial data from official sources only (IR\r
  pages, EDGAR); aggregators rejected by name; every web-sourced cell gets a\r
  source comment at write time; \`web_fetch\` only accepts URLs already seen in\r
  context (no constructed URLs).\r
- **Chat citations:** \`[A1:B10](<citation:Sheet1!A1:B10>)\` clickable cell refs.\r
\r
## Convergences with pi-for-excel (independent arrival)\r
\r
- Overwrite protection with the same try → read conflicts → confirm → retry\r
  flow.\r
- Formulas-not-values discipline; read-back verification (\`formula_results\` ≈\r
  our post-write verify).\r
- Skills for domain knowledge; instructions management; clickable cell\r
  citations; conventions (ours are workbook-scoped and user-editable —\r
  arguably stronger).\r
\r
## Divergences and what they imply\r
\r
CfE bets on **minimal tools + frontier-model codemode + heavyweight prompt**.\r
The bet is coherent *for Anthropic*: one frontier model family, no host other\r
than Excel, and acceptance of weak auditability. Our constraints differ:\r
\r
| CfE accepts | Why we can't |\r
|---|---|\r
| Scripted mutations without checkpoint/rollback/audit | Recovery/receipts/undo are core pi-for-excel features |\r
| Frontier-Claude-only competence for codemode | We support arbitrary providers, incl. small gateway models (#603) |\r
| Office.js-only | WPS support: the structured tool layer is our portability seam |\r
| No session persistence | We persist sessions per workbook |\r
\r
## What we adopt / reject (decisions feed the redesign proposal)\r
\r
**Adopt:** keep noun-tool schemas tight rather than maximal; raise #605\r
(typed \`WorkbookAPI\` + sandboxed runner) priority — guided codemode is clearly\r
load-bearing at the frontier; invest in prompt-level workflow guidance\r
(interaction protocol, verification gotchas — cheap and model-agnostic);\r
consider \`copy_to_range\` on \`write_cells\` (proposal §9 Q5); finance skills\r
pack as a skills-strategy validation.\r
\r
**Reject:** minimal-tools-only strategy; prompt-embedded Office.js recipes as\r
a substitute for structured tools (unportable to WPS, fragile on small\r
models).\r
\r
## Other comparators (thin signal)\r
\r
- **ChatGPT for Excel** (OpenAI): sidebar add-in for Excel + Google Sheets;\r
  public docs reveal little beyond MCP apps needing read-only/non-destructive\r
  annotations.\r
- **Copilot in Excel** (Microsoft): "editing with Copilot" applies Excel-native\r
  features (tables, charts, pivots, formulas); no public tool API detail.\r
- **Quadratic review of CfE:** confirms shipped capabilities (sort/filter,\r
  pivot *editing*, conditional formatting, data validation, print prep —\r
  matching our gap list nearly item for item); criticizes persistence and\r
  auditability — the two areas where pi-for-excel is already ahead.\r
`,ze=`# Learnings from the first live eval cycle (2026-07-07/08)\r
\r
Sources: live product runs (\`wso-basic-lbo-01\` on opus-4-8;\r
\`gpu-farm-doctor-01\` on gpt-5.5/high across hidden variants), the corrected\r
local gpu-farm fixture/oracle loop, and SpreadsheetBench v1 model-level\r
baselines (\`gpt-5.5:medium\` 65.5%, \`gpt-5.5:xhigh\` 69.0% on verified-400).\r
Companion docs: [\`../proposals/agent-evals.md\`](../proposals/agent-evals.md),\r
[\`../proposals/agent-tool-interface-redesign.md\`](../proposals/agent-tool-interface-redesign.md).\r
\r
## A. Product defects surfaced (agent behavior)\r
\r
### A1. First-order lesson: clean-source audit before hard over-edit metrics (P0)\r
The first gpu-farm doctor runs looked like a classic \`Modif. high / Acc. low\`\r
over-editing failure: the model fixed the 3 planted bugs, then changed\r
\`Calculations!I167:M171\`, \`Statements!I51\`, and \`Statements!I71:M71\`, which\r
the initial oracle counted as unintended.\r
\r
A source audit overturned that interpretation. Those edits were legitimate\r
source-quality repairs in the supposedly clean workbook:\r
\r
- \`Calculations!I167:M171\` is the server utilization cohort and should use\r
  the server useful-life schedule (\`82:86\`), not the facility useful-life\r
  schedule (\`118:122\`).\r
- \`Statements!I51\` should include dividends consistently (\`SUM(I47:I50)\`).\r
- balance-check row 71 should use \`ABS(total L&E - total assets) < 1\`.\r
\r
After normalizing those source issues before injecting the 3 doctor-task\r
bugs, the supposedly failing run4 snapshots regrade as a strict PASS:\r
**35/35 cells, 3/3 target fixes, Inputs unchanged, 0 unintended edits**.\r
Current \`main\` also passes hidden variant b under the normalized fixture.\r
\r
**Fix shipped in corpus:** bake unrelated source-quality repairs into the\r
fixture baseline and keep \`unintended_edited_cells\` strict only after the\r
clean seed itself is audited.\r
\r
### A2. Change reports are still the user-facing audit layer (P0)\r
The early oracle was wrong, but the UX lesson remains: after repair work,\r
the assistant must enumerate exactly what it changed and why. Without that,\r
valid source-quality repairs, suspicious-but-unfixed cells, and accidental\r
collateral edits all look the same to a finance user.\r
\r
Tool-level mutation receipts exist; what is missing is the norm that the\r
final answer aggregates them (for example: "changed: K42, I156, L97; also\r
normalized I167:M171 after verifying server useful-life labels"). For finance\r
users this is the audit-trail feature that builds trust.\r
\r
**Fix:** WORKFLOW norm now; later, consider a session-level change ledger\r
(receipt aggregation) the UI can render — ties into the redesign proposal's\r
mutation receipt contract (§5.2).\r
\r
### A3. Write verification is mechanical, not semantic (P0/P1)\r
"Verify writes" today = the write landed without host errors. It does not\r
mean "the model output moved the way the fix implies". The gpu-farm loop\r
showed both sides of the issue: a formula diff looked dangerous until a\r
semantic source audit proved it was correct; SpreadsheetBench's error\r
taxonomy shows the converse at scale — **127/400 failures were 'code ran,\r
output existed, state wrong'**.\r
\r
**Fix:** norm: after formula repairs/structural edits, re-read the affected\r
downstream outputs and sanity-check direction/magnitude before declaring\r
done. \`trace_dependencies\` already exists — the capability is there, the\r
prompt should make the agent close the loop with it.\r
\r
### A4. Reference rewiring can be valid even when it looks like collateral damage (P1)\r
The \`I167:M171\` case is the cautionary example. It looked like broad\r
reference rewiring, but label/dependency inspection showed it was a valid\r
fix. Future grading and product UX should distinguish:\r
\r
1. **auditable reasoning:** did the agent inspect old/new target labels and\r
   downstream impact before rewiring?\r
2. **mutation safety:** did it preserve the normalized seed outside genuine\r
   fixes?\r
\r
Semantic addressing and dependency-aware mutation receipts (redesign §3.3 / §5.2)\r
remain useful, but the eval lesson is: inspect the workbook semantics before\r
assuming a formula diff is bad.\r
\r
## B. Strategic learnings\r
\r
### B1. Iteration is the product's value, and we can now measure it\r
Single-shot gpt-5.5:medium code-gen: **65.5%** on verified-400. Verified\r
product agents: **82.5–96.5%**. The +17–31pt band *is* agentic iteration,\r
workbook grounding, and self-verification. Consequence: the highest-value\r
next eval is a **stratified SpreadsheetBench sample through the real\r
product** (taskpane + real Excel) to place Pi on that ladder. If Pi lands\r
near the single-shot floor, the harness is destroying model value; the gap\r
decomposition tells us exactly where to work.\r
\r
### B2. \`unintended_edited_cells\` is valuable, but only with an audited clean seed\r
The grader's seed-vs-final formula diff is still the right trust metric for\r
repair tasks. But gpu-farm showed the failure mode: if the seed contains\r
unrelated plausible bugs, a strict formula diff punishes good work. Adopt the\r
metric everywhere *with* fixture hygiene: hidden tabs/answers stripped,\r
cached values removed, and clean-source formulas audited for obvious\r
inconsistencies before defining the target diff.\r
\r
## C. Eval-infra fixes (dev-side, from running the harness)\r
\r
1. **Bridge additions wanted:** \`newSession\` (session hygiene per run),\r
   \`setModel\`/\`setThinkingLevel\` (currently AX hacks), transcript/usage\r
   export (token + tool-call metrics per run), and a long-horizon\r
   \`waitUntilIdle\` (the current 120s clamp + sawProgress race is unusable —\r
   poll \`status\` instead).\r
2. **Cheap observation is solved and should be codified:** bridge \`status\`\r
   is ~200B vs ~100k chars for a taskpane \`observe\` screenshot. Helper:\r
   corpus \`_evals/bin/bridge.sh\` (clients/status/watch/cmd). Adding\r
   \`lastToolCall\` + last-assistant-snippet to \`status\` would remove the\r
   remaining need for visual observation.\r
3. **Runner preflight is mandatory:** dead Codex OAuth + stopped proxy\r
   produce silent instant-fail runs (msgs=2). Cheap canary prompt before\r
   counting any run.\r
4. **HMR isolation:** the eval Vite server must run from a worktree no\r
   other agent edits; attempt 1 of the doctor run was killed by unrelated\r
   dev edits triggering taskpane reloads.\r
5. **Client IDs churn on every reload** — resolve via \`/health\` lastSeenAt +\r
   \`status\` workbookName; never cache across reloads.\r
6. **Vite must be started with background-verify env** — if\r
   \`VITE_PI_BACKGROUND_VERIFY_URL/TOKEN\` are missing, the taskpane looks alive\r
   but never registers with the bridge.\r
7. **pi CLI as a pure model endpoint** needs the full flag set\r
   (\`-p --no-tools --no-context-files --no-extensions --no-skills\r
   --no-prompt-templates --no-themes --no-session\`) — bare \`pi -p\` is a\r
   full agent with side effects.\r
\r
## D. Priority queue\r
\r
| # | Item | Type | Cost | Evidence |\r
|---|---|---|---|---|\r
| 1 | Keep edit-scope + change-report + semantic-verify norms (#635) | product | done | A2–A3 |\r
| 2 | Clean-source audit/normalization before strict formula-diff grading | eval | done for gpu-farm | A1, B2 |\r
| 3 | Expand hidden-variant pass rate beyond regraded a + live b/c evidence with fresh normalized runs if needed | eval | S | A1 |\r
| 4 | \`unintended_edited_cells\` standard in grading, with fixture hygiene gate | eval | S | B2 |\r
| 5 | Bridge: \`newSession\` + \`setModel\` + usage export + \`status\` enrichment | infra | M | C1–C2 |\r
| 6 | SpreadsheetBench stratified sample through the real product | eval | M | B1 |\r
| 7 | Semantic addressing + \`trace_dependencies\` workflow integration | product | L | A4, redesign §3.3 |\r
`,Be=`# Agentic Excel / spreadsheet evals: prior art and recommendations\r
\r
_Date: 2026-07-07_\r
\r
This report surveys public spreadsheet/Excel-adjacent benchmarks relevant to a \`pi-for-excel\` eval suite: an agent running inside real Excel via an Office.js task pane, with structured workbook tools plus an \`execute_office_js\` escape hatch.\r
\r
## Executive takeaways\r
\r
1. **The strongest direct prior art is SpreadsheetBench v1 + SpreadsheetBench 2.** v1 gives real forum-derived manipulation tasks with online-judge-style multi-test-case grading; v2 moves to end-to-end business workflows with hundreds of cell changes and expert validation.\r
2. **Most older spreadsheet-agent benchmarks under-test real Excel.** SheetCopilot and SheetRM are useful for operation coverage and grading checklists, but SheetCopilot tasks are synthetic/templated and SheetRM’s public release lacks an explicit license.\r
3. **Finance workflow benchmarks are converging on rubric + perturbation grading.** MBABench, BlueFin, and Finch show why exact cell matching is insufficient for large professional workbooks: dynamic formulas, auditability, format conventions, and scenario perturbations matter.\r
4. **For pi-for-excel, keep real Excel as the primary engine.** LibreOffice/openpyxl ports are useful for scale, but the product target is Excel; many benchmarks explicitly run into formula/function fidelity gaps outside Excel.\r
5. **Use deterministic final-state grading wherever possible.** LLM/VLM judges are useful for charts and professional deliverables, but they should not be the regression gate for core tool-surface correctness.\r
6. **Legally reusable corpuses are mixed.** SpreadsheetBench/SpreadsheetBench 2 are CC BY-SA 4.0; Finch is CC BY 3.0; TableBench data is Apache-2.0; InstructExcel is MIT but points to third-party workbook URLs. SheetCopilot and InfiAgent data are non-commercial; SheetRM/MiMoTable/MMTU/BlueFin licensing needs confirmation before reuse.\r
\r
---\r
\r
## Comparison table\r
\r
| Benchmark / work | What it tests | Size + provenance | Task spec | Grading | Harness / engine | Metrics | Openness / license | Caveats for pi-for-excel |\r
|---|---|---:|---|---|---|---|---|---|\r
| [SpreadsheetBench v1](https://github.com/RUCKBReasoning/SpreadsheetBench), [paper](https://arxiv.org/abs/2406.14991), [site](https://spreadsheetbench.github.io/) | Real-world spreadsheet manipulation, mostly answer-producing edits | 912 instructions; 2,729 test spreadsheets; real questions from online Excel forums/blogs | JSONL with instruction, spreadsheet path, instruction type, \`answer_position\` | OJ-style final-state exact match over multiple similar input/output test cases; formulas recalculated first | LLM generates code; code executed in Docker; eval with openpyxl after LibreOffice or Excel/win32com recalculation | Pass@1 across all spreadsheets; cell/sheet-level categories | CC BY-SA 4.0; full 912 released; Verified subset of 400 announced | Excellent realism; answer positions reduce placement ambiguity; authors note corner cases are not exhaustively devised |\r
| [SpreadsheetBench 2](https://spreadsheetbench.github.io/), [paper](https://arxiv.org/abs/2606.29955), [HF](https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2) | Workflow-level business spreadsheet agents: generation, debugging, visualization | 321 tasks: 100 financial modeling, 100 debugging, 97 template, 24 visualization; authentic business data, financial reports, corporate filings; expert-built/validated | Natural-language workflow instruction + in-progress workbook | For cell tasks: compare target-cell computed values and full-workbook exact match. For charts: expert rubric + VLM judge | SWE-agent-style CLI scaffold with \`bash\`, \`view_xlsx\`, \`submit\`; spreadsheet products manually tested on 30 examples | \`Modif.\` target-cell match; \`Acc.\` all-cells task success; visualization pass rate | Dataset CC BY-SA 4.0; eval code MIT | Best model only 34.89% Acc.; debugging 12%. Exact match may undercount alternative valid formulas/layouts; VLM judge adds noise |\r
| [SheetCopilot Benchmark](https://github.com/BraveGroup/SheetCopilot), [paper](https://arxiv.org/abs/2305.19308) | Agentic spreadsheet control through atomic actions | 221 tasks over 28 workbooks; derived from 67 seed tasks; 44 operations across manipulation, management, formatting, charts, pivots | \`dataset.xlsx\` lists workbook, context, instruction, categories, atomic actions; reference workbooks + YAML checklists | Final workbook compared with any reference solution; property checklists for cells/charts/pivots/filters/CF/view; numeric tolerance 1e-8 | Original Windows Excel + pywin32; 2026 Ubuntu evaluator uses openpyxl + headless LibreOffice UNO | Exec@1, Pass@1, A_mean/A50/A90 | Repo LICENSE GPLv3, but README says agent/dataset are non-commercial; treat as non-commercial/ambiguous | Great operation taxonomy and checklist examples; synthetic tasks and non-commercial wording make it weaker as a directly reusable corpus |\r
| [SheetAgent / SheetRM](https://github.com/cybisolated/SheetAgent), [paper](https://arxiv.org/abs/2403.03636) | Spreadsheet reasoning/manipulation as subtasks; planning + API execution | Paper: 137 sheets, 317 tasks, 1,625 subtasks. Public repo subset inspected: 25 spreadsheets, 180 tasks | \`tasks.xlsx\` with spreadsheet file, context, instruction, manipulation category, reasoning challenge | Paper uses task checklists and Python evaluative criteria for subtask/procedure evaluation | Agent with spreadsheet-specific APIs; public release contains workbooks/tasks, not a polished universal harness | Task/subtask pass rates in paper | No license found in repo; source data from public examination question bank; anonymized | Useful for checklist design and subtask decomposition; do not reuse files without permission/explicit license |\r
| [OSWorld](https://github.com/xlang-ai/OSWorld), [paper](https://arxiv.org/abs/2404.07972) | General desktop GUI agent benchmark, including LibreOffice Calc | 369 total tasks in \`evaluation_examples/test_all.json\`; 47 LibreOffice Calc tasks counted locally | JSON configs with instruction, downloaded files, app start/open actions, evaluator function | Final-state evaluators such as table comparison; trajectories logged | Ubuntu VM + accessibility/screenshot control; LibreOffice apps | Task success rate | Apache-2.0 | Valuable harness pattern and permissive tasks, but not Excel/Office.js; Calc fidelity gap |\r
| [WindowsAgentArena](https://github.com/microsoft/WindowsAgentArena), [paper](https://arxiv.org/abs/2409.08264) | Scalable Windows GUI agents; includes Calc/office-like tasks | 154 tasks in \`test_all.json\`; 24 \`libreoffice_calc\` in test set, 48 JSON files present including variants | Windows VM task configs; app activation, pyautogui save steps, final-state evaluator | Final-state task success | Windows VM/Azure parallelization; UI automation | Task success rate | MIT | Useful Windows harness inspiration; Calc tasks are not real Excel; setup heavier than needed for Office.js add-in evals |\r
| [Spreadsheet-RL / Domain-Spreadsheet](https://arxiv.org/abs/2506.16174) | RL-trained agents for real Excel task automation | Domain-Spreadsheet benchmark: 1,660 tasks. Training corpus: 18,855 threads from Microsoft Answers/TechCommunity, filtered to 5,928 high-quality tasks | Labeled operation categories and expected workbook outcomes | Microsoft Excel 365 execution; final-state checks reported in paper | Excel 365 + UI/API agent | Task pass rates; improves from 12.34% to 20.47% | Paper says benchmark/code/model will be released; license not verified | Important because it uses real Excel and public support threads; not currently reusable until release/license verified |\r
| [InstructExcel](https://github.com/microsoft/InstructExcel), [paper](https://arxiv.org/abs/2310.14495) | NL-to-OfficeScript code generation | Repo JSON inspected: 10,520 examples. Paper experiments: filtered splits of 4,033 train / 1,000 dev / 1,000 test, plus 200-sample test subset | Prompt + workbook URL + operation metadata + OfficeScript solution | Code generation judged by similarity/execution in paper; not a real agent final-state benchmark | OfficeScript / Excel APIs | EM / similarity / execution metrics | MIT repo license; some workbook URLs are missing/broken; third-party workbook provenance | Excellent source of Office.js/OfficeScript idioms; less useful for measuring end-to-end interactive agents |\r
| [InfiAgent-DABench / DAEval](https://github.com/InfiAgent/InfiAgent) | Data-analysis answers over CSV tables, not workbook manipulation | Paper: 257 questions over 52 CSV files. Public validation README says 400 questions over 72 CSV files | Question + CSV(s); answer required in \`@name[...]\` format | Closed-form exact/numeric check; numeric tolerance \`< 1e-6\` | Agent generates analysis/code over CSV files | Accuracy | Code Apache-2.0; data CC BY-NC 4.0 | Useful for analytics-answer grading patterns; non-commercial data and not Excel state manipulation |\r
| [TableBench](https://github.com/TableBench/TableBench), [paper](https://arxiv.org/abs/2407.06437) | Complex table QA/reasoning and spreadsheet-like operations | 886 human-written test cases; 18 fine-grained task categories, 4 broad categories | QA over tabular data; benchmark and scoring scripts | Answer correctness, split by task/category | LLM/table QA harness | Accuracy | Code MIT; data Apache-2.0 per repo badges | Permissive adjacent reasoning corpus; no workbook object model, formatting, charts, or final-state edits |\r
| [MBABench](https://github.com/namkoong-lab/MBABench), [paper](https://arxiv.org/abs/2505.16225) | MBA/analyst-style financial spreadsheet modeling tasks | End-to-end financial workbooks from FMWC, ModelOff, Wall Street Prep; exact full task count not clearly stated in accessible text inspected; public HF subset \`mbabench-modeloff\` appears to have 38 rows | Instruction + financial workbook; expected analyst deliverable | LLM/judge rubric over Accuracy, Formula, Format, with fine-grained criteria | Spreadsheet agents / product comparisons; evaluation reportedly expensive (~$1.7K in considered setting) | Rubric score | Repo MIT license; source workbook rights may vary by underlying competitions/providers | Very relevant for finance-quality grading; reuse requires care around source data rights and LLM judge cost/noise |\r
| [BlueFin](https://arxiv.org/abs/2505.06192) | Financial spreadsheet reasoning and modification | 131 tasks; 3,225 granular rubric criteria; synthesis, manipulation, comprehension | Real-world analyst workflows and public-company financial data | Expert-validated LM judge; reported human agreement alpha 0.826 / macro-F1 0.839 | Open-source harness claimed in paper, but repo/license not verified | Rubric scores; strongest LLMs under 50% average | License/repo not verified | Strong rubric-design reference; do not reuse until license and artifact URL are verified |\r
| [Finch / FinWorkBench](https://huggingface.co/datasets/finosfoundation/finworkbench-finch) | Enterprise finance/accounting workflows across spreadsheets + PDFs/images/code/web | 172 workflows; 1,710 spreadsheets; 27M+ cells; average 8 sheets/workbook | Multi-file workflow instructions; derived from Enron, EUSES, recent public filings/artifacts | Paper describes perturbation robustness and granular workflow evaluation | Agentic finance workflow harness | Workflow success / component metrics | HF dataset license CC BY 3.0 | Highly relevant for realistic finance contexts; broader than Excel and may require multi-file retrieval/internet tools |\r
| [MiMoTable](https://arxiv.org/abs/2408.09102) | Multi-scale spreadsheet QA and operations | 428 real-world spreadsheets across 7 domains; 1,719 QA pairs | Questions covering lookup, edit, compare, calculate, visualize, reasoning | QA/op correctness | Table/spreadsheet benchmark harness | Accuracy by category | License not verified | Useful for operation taxonomy and multi-scale sheets; not safe to reuse until license found |\r
| [MMTU](https://github.com/MMTU-Benchmark/MMTU), [paper](https://arxiv.org/abs/2401.15385) | Massive multi-task table understanding/reasoning/manipulation | 28,136 questions; 25 tasks; 46 datasets per README | QA tasks over many table datasets | Answer scoring | Table benchmark | Accuracy | License not found in repo/HF during inspection | Broad table benchmark, not Excel-agent eval; license ambiguity |\r
| [SpreadsheetLLM](https://arxiv.org/abs/2407.09025) | Spreadsheet representation/encoding for LLM understanding | Evaluates table detection and QA using compressed sheet encodings | SheetCompressor / SheetEncoder formats | Table detection F1 and QA metrics | LLM encoding, not workbook automation | 25.6% GPT-4 table-detection gain; fine-tuned model reaches 78.9% F1 with ~25x compression | Paper / project references; license not material for corpus reuse here | Useful for observation design (\`view_xlsx\`/range summarization), not a task corpus |\r
| [FLARE](https://arxiv.org/abs/2505.07505) | Formula Logic and Reasoning Evaluation; spreadsheet error detection/repair | Modular EuSpRIG 2025 benchmark; selected error-seeded spreadsheet tasks, e.g. Computer Chip Factory and Triangle | Prompts + spreadsheets; full prompts/responses via Google Drive in paper | Human-assessed formula reasoning and error-detection outcomes | LLM prompt benchmark | Task scores | Paper artifacts available, but explicit reusable dataset license not verified | Good source of formula-error patterns; probably use as inspiration unless license clarified |\r
\r
---\r
\r
## Per-benchmark notes\r
\r
### 1. SpreadsheetBench v1\r
\r
**Why it matters.** This is the cleanest public example of realistic spreadsheet-manipulation grading. It was built from real Excel forum/blog questions rather than self-instruct templates, and each instruction has multiple structurally similar test cases with different data values. That makes it closer to software OJ evaluation than single-workbook “copy the reference file” grading.\r
\r
**Facts to carry forward.**\r
\r
- 912 instructions and 2,729 test cases, average roughly 3 test cases per instruction.\r
- Spreadsheets include multiple tables, non-standard relational tables, and non-textual elements such as color/bold formatting.\r
- Construction used human annotation; the paper says an annotation team of 20 Excel specialists was used.\r
- The benchmark is CC BY-SA 4.0 and the authors explicitly discuss copyright risk from forum-derived data; they say they avoid redistributing raw source data.\r
- The authors disclose limitations: posts without acknowledged responses or hard-to-formalize questions were filtered out, and they did not meticulously devise every possible corner case for every question.\r
\r
**Design lesson.** OJ-style data mutation is a strong antidote to overfitting exact visible values. For pi-for-excel, we should copy the pattern, not necessarily the files: create seed workbooks + generated variants + hidden oracle assertions.\r
\r
### 2. SpreadsheetBench 2\r
\r
**Why it matters.** SpreadsheetBench 2 shifts from isolated formula/formatting edits to full business workflows. Its tasks average 11.8 worksheets and 593.5 cell modifications per instance, which is far closer to “make this workbook useful” than one-cell answer benchmarks.\r
\r
**Facts to carry forward.**\r
\r
- 321 tasks: 100 financial modeling, 100 debugging, 97 template generation, 24 visualization.\r
- Authentic business data: annual reports, corporate filings, and professional spreadsheet artifacts.\r
- Grading has two cell-task levels:\r
  - \`Modif.\`: target-cell computed values match expected outputs.\r
  - \`Acc.\`: all relevant workbook cells match, i.e. end-to-end task success.\r
- Visualization tasks use a rubric and VLM judge.\r
- Reported best overall task accuracy is 34.89%; debugging accuracy is only 12.00%.\r
- Spreadsheet products were manually tested on a 30-example subset; none surpassed the agent scaffold, and Claude for Excel was reported as best spreadsheet product at 15.4% on that subset.\r
\r
**Design lesson.** It is useful to track both partial modification correctness and full task success. For pi-for-excel, a \`modification_score\` can aid debugging, but release gates should use task-level pass/fail for the user-visible workflow.\r
\r
### 3. SheetCopilot\r
\r
**Why it matters.** SheetCopilot is still the best operation-taxonomy benchmark for spreadsheet agents: 44 operations, including formatting, charts, pivot tables, conditional formatting, filters, and view state.\r
\r
**Facts to carry forward.**\r
\r
- 221 tasks over 28 spreadsheets.\r
- Original evaluator uses Windows Excel 2019 and pywin32; a newer Ubuntu evaluator in the repo uses openpyxl plus headless LibreOffice UNO and claims the same outcome metrics.\r
- Metrics: \`Exec@1\`, \`Pass@1\`, and action-level scores \`A_mean\`, \`A50\`, \`A90\`.\r
- Repo license is GPLv3, but README text says the dataset/agent are for non-commercial research/education. This is inconsistent enough that commercial reuse should be avoided without permission.\r
\r
**Design lesson.** Reuse the checklist idea. Its evaluator decomposes workbook objects into checkable properties rather than only comparing files byte-for-byte; that is essential for charts, pivots, filters, frozen panes, conditional formats, and formatting.\r
\r
### 4. SheetAgent / SheetRM\r
\r
**Why it matters.** SheetRM emphasizes decomposition into tasks/subtasks and grading via checklists plus Python evaluative criteria. That is closer to an agent trace/evaluation design than pure final answer QA.\r
\r
**Facts to carry forward.**\r
\r
- Paper describes full SheetRM as 137 sheets, average 300.82 rows and 26.23 columns, 317 tasks, and 1,625 subtasks.\r
- The public repo subset inspected contains 25 spreadsheets and 180 tasks under \`sheetrm\`.\r
- \`tasks.xlsx\` columns: \`Spreadsheet File\`, \`Context\`, \`Instruction\`, \`Manipulation Category\`, \`Reasoning Challenge\`.\r
- The paper says the dataset was built from a public examination question bank and privacy-modified/anonymized.\r
- No explicit license file was found in the repo.\r
\r
**Design lesson.** Use subtasks for diagnostic reporting, but do not overfit grading to an expected trajectory. The pi-for-excel harness should log tool traces and optionally score subtask evidence, while the authoritative result remains the workbook final state.\r
\r
### 5. OSWorld and WindowsAgentArena\r
\r
**Why they matter.** These are not Excel benchmarks, but they are the closest mature examples of desktop-agent final-state harnessing.\r
\r
**Useful pieces.**\r
\r
- OSWorld: Apache-2.0; 369 tasks in the main evaluation file, 47 LibreOffice Calc tasks counted locally.\r
- WindowsAgentArena: MIT; 154 tasks in \`test_all.json\`, 24 \`libreoffice_calc\` tasks there, with more variants present in the repo.\r
- Both represent tasks as JSON specs with setup, app activation/download/open steps, and final-state evaluator functions.\r
\r
**Design lesson.** The task spec should be declarative and runnable from a clean VM/session. But pi-for-excel should avoid unnecessary screenshot/desktop-control complexity for the core lane; an Office.js add-in can run a much thinner, more deterministic harness inside Excel.\r
\r
### 6. Spreadsheet-RL / Domain-Spreadsheet\r
\r
**Why it matters.** Spreadsheet-RL is notable because it uses Microsoft Excel 365 as the environment, not a simulator. It also mines real user support threads and trains agents with verifiable outcomes.\r
\r
**Facts to carry forward.**\r
\r
- Domain-Spreadsheet benchmark: 1,660 tasks.\r
- Training corpus starts from 18,855 Microsoft Answers / TechCommunity threads, filtered to 5,928 high-quality tasks.\r
- Paper reports performance improvement from 12.34% to 20.47% on the benchmark.\r
- Release and license were not verified; treat as non-reusable until artifacts are actually available.\r
\r
**Design lesson.** This validates the local \`pi-for-excel\` philosophy: real Excel primary lane, no simulator as source of truth.\r
\r
### 7. InstructExcel\r
\r
**Why it matters.** InstructExcel is not an interactive agent benchmark, but it is highly relevant to the Office.js/OfficeScript tool surface.\r
\r
**Facts to carry forward.**\r
\r
- Repo JSON inspected contains 10,520 examples.\r
- Paper reports filtered experimental splits of 4,033 train / 1,000 dev / 1,000 test, and a 200-sample test subset due to GPT cost.\r
- License is MIT, but some workbook URLs are missing/broken and many workbooks originate from external sources.\r
\r
**Design lesson.** Use it for OfficeScript idioms, function/tool coverage, and synthetic task inspiration. Do not treat OfficeScript code similarity as a sufficient measure of an agent that must inspect, reason, edit, and recover inside a live workbook.\r
\r
### 8. Data/table reasoning benchmarks: DABench, TableBench, MMTU, MiMoTable, SpreadsheetLLM\r
\r
These are adjacent, not direct substitutes.\r
\r
- **DABench / InfiAgent.** Good closed-form answer extraction pattern. Version discrepancy must be preserved: the paper says 257 questions over 52 CSV files; repo README for public validation says 400 questions over 72 CSV files. Data is CC BY-NC 4.0.\r
- **TableBench.** Permissive table reasoning dataset: code MIT and data Apache-2.0. Useful for reasoning cases, but lacks workbook object state.\r
- **MMTU.** Very broad table benchmark: 28,136 questions, 25 tasks, 46 datasets. License not found during inspection.\r
- **MiMoTable.** 428 spreadsheets, 1,719 QA pairs, six meta-operation categories: Lookup, Edit, Compare, Calculate, Visualize, Reasoning. License not verified.\r
- **SpreadsheetLLM.** Useful for observation/compression design: SheetCompressor/SheetEncoder improves table detection and compresses large sheets, but it is not a manipulation benchmark.\r
\r
### 9. Financial workflow benchmarks: MBABench, BlueFin, Finch\r
\r
**Why they matter.** These are the right inspiration for “would a finance professional trust this workbook?” rather than “did cell B7 equal 42?”. They evaluate formulas, formatting, business logic, and robustness.\r
\r
**Notes.**\r
\r
- **MBABench.** End-to-end financial spreadsheet tasks from FMWC, ModelOff, and Wall Street Prep sources. Rubric dimensions are Accuracy, Formula, and Format. Repo license is MIT, but underlying workbook rights and exact full task count need clarification before reuse.\r
- **BlueFin.** 131 financial spreadsheet tasks and 3,225 granular rubric criteria. Paper reports expert validation of an LM judge with alpha 0.826 and macro-F1 0.839. Exact repo/license not verified.\r
- **Finch / FinWorkBench.** 172 workflows, 1,710 spreadsheets, 27M+ cells, average 8 sheets per workbook; HF dataset license CC BY 3.0. It spans spreadsheets, PDFs, images, code, web/search, retrieval, modeling, validation, visualization, and reporting.\r
\r
**Design lesson.** For a professional Excel eval lane, add formula correctness, formatting/readability, and perturbation tests. Exact cell values alone can reward hardcoding and punish dynamic models incorrectly.\r
\r
### 10. Public product benchmark claims\r
\r
These claims are useful context but should not drive local scoring without reproduction.\r
\r
- Microsoft reports Excel Agent Mode scoring **57.2%** on the full 912-task SpreadsheetBench v1. The blog says Agent Mode uses Excel APIs in a JavaScript runtime and that accuracy was measured using the SpreadsheetBench authors’ openpyxl grading script. Treat as vendor-reported unless independently reproduced.\r
- OpenAI reports ChatGPT agent scoring **45.54%** on SpreadsheetBench with \`.xlsx\` files and reports Microsoft Copilot at **20%** in its comparison. This appears to use a different harness/environment from Microsoft’s Excel-native claim.\r
- SpreadsheetBench 2 reports product tests on only a 30-example subset, manually run by humans; useful as a directional signal, not an apples-to-apples benchmark.\r
\r
---\r
\r
## Reusable corpuses and legal risk\r
\r
### Relatively safe candidates, subject to attribution/share-alike fit\r
\r
1. **OSWorld** — Apache-2.0. Good for harness/evaluator examples and permissive Calc tasks.\r
2. **WindowsAgentArena** — MIT. Good for Windows VM task spec examples; less directly useful for Excel.\r
3. **TableBench** — code MIT, data Apache-2.0. Good for table-reasoning seed ideas.\r
4. **InstructExcel** — MIT repo. Good for OfficeScript/Office.js idioms, but validate external workbook URLs and third-party source rights before copying workbook files.\r
5. **Finch / FinWorkBench** — CC BY 3.0. Strong finance workflow context if attribution and data handling fit.\r
\r
### Reusable only if share-alike is acceptable\r
\r
1. **SpreadsheetBench v1** — CC BY-SA 4.0. Strong source for realistic tasks; share-alike may be awkward if incorporated into a proprietary benchmark corpus. Safer pattern: use it as a baseline benchmark run or inspiration, not as mixed-in proprietary training/eval data.\r
2. **SpreadsheetBench 2** — dataset CC BY-SA 4.0; eval code MIT. Same share-alike caution.\r
\r
### Avoid commercial reuse without permission / clarification\r
\r
1. **SheetCopilot** — GPLv3 file plus README non-commercial wording. Treat as non-commercial/ambiguous.\r
2. **InfiAgent-DABench data** — CC BY-NC 4.0.\r
3. **SheetAgent / SheetRM** — no explicit license found; do not reuse files.\r
4. **BlueFin** — repo/license not verified.\r
5. **MiMoTable** — license not verified.\r
6. **MMTU** — license not found during inspection.\r
7. **FLARE artifacts** — explicit reusable data license not verified.\r
8. **MBABench underlying workbooks** — repo MIT, but competition/provider source rights need checking before copying workbooks.\r
\r
### Practical legal recommendation\r
\r
For an internal pi-for-excel regression suite, prefer **freshly authored seed workbooks and task specs**. Use public benchmarks in three bounded ways:\r
\r
- Run external benchmarks unmodified as third-party baselines where their licenses permit.\r
- Study taxonomies, schemas, and grading ideas.\r
- Recreate analogous tasks using newly authored or clearly licensed workbooks, not copied proprietary/community artifacts.\r
\r
---\r
\r
## Recommendations for the pi-for-excel eval suite\r
\r
These recommendations align with the local eval proposal: real Excel is the primary lane; keep the harness thin; use durable task specs, seed workbooks, and grading assertions; do not build a simulator.\r
\r
### 1. Split the suite into three lanes\r
\r
**Lane A — atomic tool regression.** 30-80 small tasks covering the Office.js tool surface: read/write, formulas, fills, formats, tables, filters, sort, conditional formatting, names, sheet operations, charts, pivots, data validation, comments/notes if supported. These should be deterministic, fast, and mostly fixed-output-location.\r
\r
**Lane B — realistic manipulation tasks.** 50-150 forum-style and business-admin tasks with data variants. Use SpreadsheetBench’s OJ idea: the task prompt is stable, but values/rows/edge cases vary across hidden workbook instances. Grade final state, not code style.\r
\r
**Lane C — workflow/professional tasks.** A smaller suite, maybe 10-30 tasks, for multi-sheet finance/reporting/debugging/visualization workflows. Track partial metrics, but gate on task-level pass/fail plus human-readable diff reports. This lane can include optional human/LLM review for non-deterministic aesthetics, but the default release gate should remain deterministic assertions.\r
\r
### 2. Use a durable task spec\r
\r
Each eval should be a directory or JSON/YAML spec with:\r
\r
\`\`\`yaml\r
id: excel-format-sales-summary-001\r
title: Format and summarize regional sales\r
seed_workbook: seed.xlsx\r
prompt: |\r
  Add a summary table by region and create a bar chart of total revenue.\r
allowed_tools: default\r
setup:\r
  recalc: true\r
  freeze_time: 2026-07-07\r
variants:\r
  generator: generate_variants.py\r
  hidden_cases: 3\r
grading:\r
  assertions:\r
    - type: table_exists\r
      sheet: Summary\r
      locator: label:Region\r
    - type: cell_values_equal\r
      locator: table_column:Summary!Revenue\r
      expected_from: oracle.py\r
      tolerance: 0.01\r
    - type: chart_series\r
      sheet: Summary\r
      chart_title_contains: Revenue by Region\r
      expected_series_count: 1\r
    - type: no_clobber\r
      range: Data!A1:G500\r
telemetry:\r
  collect_tool_calls: true\r
  collect_workbook_diff: true\r
\`\`\`\r
\r
The key is that the task spec owns the seed workbook and assertions. The model never sees the oracle, hidden variants, or expected output workbook.\r
\r
### 3. Grade final workbook state first\r
\r
Recommended assertion families:\r
\r
- **Values:** exact strings, numeric tolerance, dates with locale/timezone normalization, booleans/errors.\r
- **Formulas:** formula text where required; formula result where equivalent formulas are acceptable; dependency/range references for dynamic correctness.\r
- **Formats:** number formats, fill/font/border/alignment, conditional formatting rules.\r
- **Objects:** table names/ranges/styles/totals, chart type/title/series/categories, pivot cache/source/fields/filters, named ranges, data validation, filters/sort state, frozen panes.\r
- **Workbook structure:** sheet existence/order/visibility, protected ranges if used, no unwanted sheets, no clobber outside allowed ranges.\r
- **Robustness:** rerun recalc; perturb source data; ensure formulas update and hardcoded values fail.\r
- **Semantic locators:** find by sheet name, table name, label, named range, nearby text, or object metadata. Avoid relying only on A1 coordinates unless the instruction explicitly mandates a location.\r
\r
### 4. Keep trajectory logs diagnostic, not authoritative\r
\r
Capture tool calls, token counts, errors, retries, Office.js escape-hatch usage, and workbook diffs. Use them to explain failures and compare tool interfaces. Do **not** fail a task merely because the agent used an unexpected path if the final workbook is correct and safe.\r
\r
Exceptions worth tracking as policy metrics:\r
\r
- use of \`execute_office_js\` when a structured tool exists;\r
- excessive full-workbook reads;\r
- destructive edits outside intended ranges;\r
- inability to recover after Excel/Office.js errors.\r
\r
### 5. Avoid solution leakage\r
\r
- Do not put answers in hidden sheets, comments, custom properties, names, external links, or stale cached values the agent can read.\r
- Generate hidden variants after task authoring, not from the same visible answer workbook.\r
- Strip workbook metadata, calc chains, comments, and unused hidden ranges from seed files.\r
- Keep oracle scripts outside the working directory exposed to the agent.\r
- Do not tune prompts/tools on public benchmark test tasks and then report those tasks as held-out.\r
\r
### 6. Use data variants to defeat hardcoding\r
\r
For most Lane B/C tasks, create at least 3 hidden cases:\r
\r
1. normal case;\r
2. edge case: blanks, duplicates, negative values, zero denominators, missing categories;\r
3. scale case: more rows/sheets than the visible example.\r
\r
SpreadsheetBench’s biggest contribution is not just “real forum questions”; it is the OJ-style insistence that a solution generalize to similarly structured but different workbooks.\r
\r
### 7. Make placement ambiguity explicit\r
\r
If the user instruction says “put the answer in H2,” grade H2. If it says “add a summary,” either:\r
\r
- require a location in the eval prompt, or\r
- grade semantically by finding a labeled table/chart/output block.\r
\r
Do not silently require a hidden coordinate for a task whose prompt allowed a different professional layout.\r
\r
### 8. Add professional finance/readability checks only where needed\r
\r
For finance-style tasks, borrow MBABench/BlueFin dimensions but implement deterministically where possible:\r
\r
- **Accuracy:** computed values and scenario outputs match oracle.\r
- **Formula:** outputs are formulas referencing source drivers, not hardcoded constants; formulas survive perturbation.\r
- **Format:** currency/percent/date formats, totals/subtotals, consistent signs, headers, freeze panes, print/readability if relevant.\r
- **Auditability:** named assumptions, clear labels, no hidden broken links, no circular references unless intended.\r
\r
Use LLM judges only for “would an analyst consider this presentation acceptable?” secondary review, not for the first-pass CI gate.\r
\r
### 9. Measure both correctness and product ergonomics\r
\r
Minimum metric set:\r
\r
- \`task_pass\`: all required assertions pass.\r
- \`assertion_pass_rate\`: diagnostic partial score.\r
- \`destructive_edit_count\`: cells/objects changed outside allowed diff.\r
- \`recalc_clean\`: no Excel errors/circular refs/unresolved external links.\r
- \`tool_calls\`, \`elapsed_sec\`, \`model_tokens\`, \`excel_errors\`.\r
- \`escape_hatch_rate\`: fraction of tasks using raw Office.js.\r
- \`variant_pass_rate\`: pass rate across hidden data variants.\r
\r
For tool-interface experiments, keep the benchmark fixed and compare tool surfaces/model providers using the same task specs.\r
\r
### 10. Start with a small but end-to-end v0\r
\r
A practical first milestone:\r
\r
- 10 atomic tasks: formulas, formats, tables, filters, charts.\r
- 10 realistic manipulation tasks with 2 hidden variants each.\r
- 3 workflow tasks: one financial model, one debugging workbook, one visualization/report.\r
- Run in real Excel from a fresh workbook copy.\r
- Produce a markdown/JSON report with workbook diffs and failed assertions.\r
\r
This gives enough coverage to validate the harness, grading, and pi-for-excel tool ergonomics before spending time authoring a large corpus.\r
\r
---\r
\r
## Recommended source priority\r
\r
1. **Implement from first principles:** real Excel harness, final-state assertions, workbook diffing, hidden variants.\r
2. **Copy design patterns, not data, from:** SheetCopilot checklists, SpreadsheetBench OJ-style variants, SpreadsheetBench 2 \`Modif.\` vs \`Acc.\`, OSWorld/WAA JSON task specs.\r
3. **Run as external baselines if useful:** SpreadsheetBench v1/v2, respecting CC BY-SA terms and separation from proprietary corpus.\r
4. **Use as adjacent inspiration:** InstructExcel for OfficeScript APIs; TableBench/DABench for table reasoning; MBABench/BlueFin/Finch for finance rubrics.\r
5. **Avoid direct reuse until clarified:** SheetRM, MiMoTable, MMTU, BlueFin artifacts, and any competition/provider workbooks with uncertain redistribution rights.\r
\r
## Bottom line\r
\r
The right eval suite for pi-for-excel should not be a simulator, a code-generation benchmark, or a screenshot-only desktop task. It should be a **real Excel final-state benchmark**: durable seed workbooks, natural user prompts, hidden data variants, deterministic workbook assertions, and diagnostic trajectory logs. Public benchmarks give strong design patterns, but the safest and most product-relevant corpus is one we author ourselves, using permissively licensed public data only where the legal path is clear.\r
`,Ve=`# Security threat model (v1)\r
\r
This document summarizes what Pi for Excel stores, where data flows, and key trust boundaries.\r
\r
## Scope\r
\r
- Excel taskpane app in Office webviews (WKWebView/WebView2/browser)\r
- Hosted static build + optional local helper services (CORS proxy, tmux bridge, Python bridge)\r
- Credential flows (API keys + browser OAuth)\r
- Extension runtime model (host vs sandbox)\r
\r
## Sensitive data\r
\r
- Provider API keys (IndexedDB \`ProviderKeysStore\`)\r
- OAuth credentials (IndexedDB settings \`oauth.<provider>\`)\r
- Workbook contents read by tools\r
- Conversation/session history (IndexedDB)\r
\r
## Storage model\r
\r
- API keys: IndexedDB store via vendored first-party storage backend (\`src/storage/local/\`)\r
- OAuth credentials: IndexedDB settings (\`oauth.<provider>\`)\r
- Sessions/settings: IndexedDB\r
\r
### User controls\r
\r
- \`/login\` can add/replace/disconnect providers\r
- Disconnect removes provider key and OAuth credentials for that provider\r
- \`/settings\` includes API key + proxy configuration\r
\r
## Network model\r
\r
Taskpane communicates with:\r
- Office JS CDN (\`appsforoffice.microsoft.com\`)\r
- configured model/OAuth providers\r
- optional local HTTPS proxy (\`https://localhost:<port>\`)\r
- optional local bridge services (tmux / Python)\r
\r
Hosted taskpane is protected with CSP in \`vercel.json\` (scripts/styles/fonts/connect constrained to required endpoints).\r
\r
## Trust boundaries\r
\r
1. **Taskpane webview** (untrusted workbook/model text can enter UI)\r
2. **Local helper services** (proxy/bridges are separate trust boundaries)\r
3. **Remote providers** (LLM + OAuth endpoints)\r
4. **Extension runtime boundary** (host runtime vs sandbox iframe runtime)\r
\r
## Main threats and current controls\r
\r
### 1) XSS/content injection in markdown/UI\r
- Marked safety patch blocks unsafe link protocols\r
- Markdown images are rendered as links (no automatic \`<img>\` fetch)\r
- Dynamic HTML sinks use escaping helpers where needed\r
- CSP reduces script/connect exfil paths\r
\r
### 2) Token leakage via browser storage/logs\r
- OAuth credentials are stored in IndexedDB settings (no legacy localStorage fallback)\r
- No intentional token logging in auth restore/proxy paths\r
- Provider disconnect clears both API key and OAuth credentials\r
\r
### 3) Local proxy / bridge abuse (CORS/SSRF/local attack surface)\r
- Loopback client requirement\r
- Allowed-origin CORS allowlist\r
- Strict target filtering/allowlists for proxy traffic\r
- Optional bearer-token auth on tmux/python bridge POST endpoints\r
- Bounded payload sizes + execution timeouts in helper servers\r
\r
### 4) Extension code execution risks\r
- Remote \`http(s)\` extension URLs are blocked by default (\`/experimental on remote-extension-urls\` required)\r
- Untrusted extension sources (inline code + remote URL) run in sandbox iframe runtime by default\r
- Rollback kill switch exists for maintainers (\`/experimental on extension-sandbox-rollback\`) and should be temporary only\r
- Capability permissions are persisted per extension (\`extensions.registry.v2\`)\r
- Capability enforcement is feature-flagged via \`/experimental on extension-permissions\`\r
\r
## Known limitations\r
\r
- IndexedDB is not an XSS boundary; same-origin script execution can read stored credentials.\r
- Built-in/local-module extensions are trusted and run in host runtime.\r
- Capability policy enforcement is opt-in (\`extension-permissions\` flag) in current rollout.\r
- Sandbox runtime intentionally limits API surface (for example, no raw \`api.agent\` in sandbox).\r
- Host-specific CSP behavior still needs smoke testing across Excel macOS/Windows/Web.\r
- Tool-argument schema validation is intentionally disabled in Office builds (Ajv uses runtime code generation blocked by Office CSP, so the browser build aliases Ajv to stubs).\r
\r
## Operational guidance\r
\r
- Prefer localhost HTTPS proxy only; remote proxies can observe prompts/tokens.\r
- Keep dependencies updated (CI + Dependabot + audit checks).\r
- When adding new outbound endpoints, update CSP + proxy/docs/tests in the same PR.\r
`,He=`# Settings & nested screens — UX audit and redesign\r
\r
**Status:** Implementation in progress (branch \`settings-ux-redesign\`)\r
**Last reviewed:** 2026-07-07\r
\r
## 1. Why\r
\r
The settings/config surfaces were built screen-by-screen early in the project. Each\r
one is individually fine, but together they grew into seven sibling overlays with\r
three hand-rolled tab systems, inconsistent naming, and no navigational model. This\r
doc records the audit of what exists, the problems, and the target design.\r
\r
## 2. Audit — what exists today (pre-redesign)\r
\r
### Entry points\r
\r
| Entry | Opens |\r
|---|---|\r
| Gear button → utilities menu | 7 items: Setup, Extensions, Files, Rules, Resume session, Backups, Keyboard shortcuts |\r
| \`/settings\`, \`/login\` | Settings overlay (tab: Providers) |\r
| \`/extensions\`, \`/tools\`, \`/skills\`, \`/plugins\` | Extensions hub (per-tab deep links) |\r
| \`/rules\` | Rules overlay |\r
| \`/history\` | Backups overlay |\r
| \`/shortcuts\`, \`/help\` | Shortcuts overlay |\r
| \`/resume\`, \`/resume-here\` | Resume overlay |\r
| \`/files\` | Files workspace |\r
| Disclosure bar "Customize", proxy banner "How to fix", welcome login | Settings deep links |\r
\r
### Screens\r
\r
1. **Settings** (\`settings-overlay.ts\`, menu label "Setup") — tabs *Providers | More*.\r
   Providers tab: Proxy card, provider list, custom gateway form. More tab:\r
   Execution mode, "Advanced" (fork-on-model-switch toggle, launcher buttons for\r
   Rules/Backups/Shortcuts, language select), Experimental toggles.\r
2. **Extensions hub** (\`extensions-hub-overlay.ts\`) — tabs *Connections | Plugins |\r
   Skills* with live refresh subscriptions.\r
3. **Rules** (\`rules-overlay.ts\`, 1011 lines) — tabs *All my files | This file |\r
   Formats* with draft + Save/Cancel footer.\r
4. **Backups** (\`recovery-overlay.ts\`) — search/filter/sort toolbar, retention,\r
   restore/delete.\r
5. **Shortcuts** (\`shortcuts-overlay.ts\`) — static list.\r
6. **Resume session** (\`resume-overlay.ts\`) — session picker; tab-styled buttons\r
   used as a *mode selector* (not navigation).\r
7. **Files workspace** (\`files-dialog.ts\`) — document workspace.\r
\r
### Problems found\r
\r
**Information architecture**\r
\r
- **No navigational model.** Seven sibling modals; opening Rules from inside\r
  Settings *stacks* a second overlay on top with no back affordance. Escape pops\r
  overlays in accidental stack order.\r
- **Junk-drawer "More" tab** mixing safety-critical (execution mode), preferences\r
  (language), launchers, and dev-facing experimental toggles with raw slash-command\r
  hints.\r
- **Arbitrary split of credentials**: provider API keys live in Settings, web\r
  search keys and MCP tokens live in Extensions → Connections. Users must learn\r
  the split.\r
- **Proxy shown above Providers** although providers are the #1 first-run need and\r
  proxy is an edge-case corporate feature.\r
- **Naming drift**: menu says "Setup", dialog says "Settings"; disclosure bar says\r
  "Change anytime in Settings".\r
- **Three duplicated tab implementations** (\`data-settings-tab\`, \`data-hub-tab\`,\r
  rules' own record of buttons), each re-implementing ARIA and activation.\r
\r
**Polish bugs (screenshot-verified)**\r
\r
- Rules → Formats renders raw i18n keys (\`rules.preset.number\` …) — the\r
  \`rules.preset.*\` keys don't exist in the locales.\r
- Extensions → Plugins header says "1 skill" — \`createSectionHeader\` hardcodes\r
  the "skill(s)" unit for every consumer.\r
- Backups empty state: \`recovery.emptyState\` contains \`\\n\` rendered via\r
  \`textContent\` into a collapsed line ("No backups yet Pi will save snapshots…").\r
- Expanded connection card at taskpane width clips its Validate/Save buttons.\r
- Long connection names truncate hard ("Jina Search (defa…").\r
\r
## 3. Target design\r
\r
### 3.1 One navigable Settings surface\r
\r
Replace the seven-sibling-modal model with **one overlay containing a page\r
stack** (the pattern used by iOS Settings / narrow-viewport settings UIs — the\r
taskpane is ~350 px wide, which is exactly the geometry this pattern is for):\r
\r
\`\`\`\r
┌───────────────────────────────┐\r
│ ‹ Back   Page title         × │   header: back (when depth>0), title, close\r
│───────────────────────────────│\r
│  scrollable page content      │   grouped rows / page-specific content\r
│───────────────────────────────│\r
│  optional sticky footer       │   e.g. Rules Save/Cancel\r
└───────────────────────────────┘\r
\`\`\`\r
\r
- **Back** pops the stack. **Escape** = back (close at root). **×** always closes.\r
- Pages declare \`parentId\`; deep links reconstruct the stack so Back always works.\r
- Pages can install a \`beforeLeave\` guard (Rules uses it for a discard-changes\r
  confirm when dirty).\r
- One shared implementation of header/ARIA/cleanup/transitions replaces the three\r
  tab systems.\r
\r
### 3.2 Information architecture\r
\r
Root page (\`Settings\`), grouped rows with value previews:\r
\r
| Group | Rows |\r
|---|---|\r
| **AI providers** | Model providers → (\`N connected\`) · Custom gateway → · Proxy → (\`On/Off\`) |\r
| **Behavior** | Auto-apply changes (toggle, inline) · Fork model switch into new tab (toggle, inline) · Language (select, inline) |\r
| **Rules & data** | Rules & conventions → · Backups → |\r
| **Extensions** | Connections → · Plugins → (\`N installed\`) · Skills → (\`N active\`) |\r
| **Help** | Keyboard shortcuts → · Experimental features → |\r
\r
Decisions:\r
\r
- **"More" and "Advanced" are gone.** The three settings they held are ordinary\r
  toggles/selects on the root page; the launcher buttons become real navigation.\r
- **Execution mode (Auto-apply)** gets top billing in Behavior — it is the single\r
  most consequential setting.\r
- **Extensions stay three separate pages** (Connections / Plugins / Skills) but as\r
  siblings under root with descriptive sublabels, instead of a second hub with its\r
  own tab bar. The credentials story is now one hop apart (Model providers vs\r
  Connections) under the same roof.\r
- **Files and Resume session are not settings.** They remain their own overlays\r
  (workspaces), still launched from the utilities menu.\r
- **Naming standardizes on "Settings"** everywhere (menu, title, banners).\r
\r
### 3.3 Component architecture\r
\r
\`\`\`\r
src/ui/settings-shell.ts        overlay + page stack + header/footer chrome\r
src/ui/settings-rows.ts         group cards, nav rows, value previews, segmented control\r
src/ui/theme/overlays/settings-shell.css\r
src/commands/builtins/settings-pages/\r
  index.ts                      page registry + deps wiring + openSettings(pageId)\r
  root-page.ts                  grouped root\r
  providers-page.ts             provider list (from provider-login.ts)\r
  gateway-page.ts               custom gateway (reuses buildCustomGatewaySection)\r
  proxy-page.ts                 proxy card (moved from settings-overlay)\r
  rules-page.ts                 rules editor + conventions (moved from rules-overlay)\r
  extensions-pages.ts           connections/plugins/skills (reuse tab renderers)\r
  backups-page.ts               recovery list (moved from recovery-overlay)\r
  shortcuts-page.ts             static list (moved from shortcuts-overlay)\r
  experimental-page.ts          experimental toggles (reuses experimental-overlay builders)\r
\`\`\`\r
\r
Contracts:\r
\r
\`\`\`ts\r
interface SettingsPage {\r
  id: SettingsPageId;\r
  parentId?: SettingsPageId;\r
  title(): string;\r
  render(ctx: SettingsPageContext): void | Promise<void>;\r
}\r
interface SettingsPageContext {\r
  body: HTMLElement;                       // scrollable content region\r
  setFooter(el: HTMLElement | null): void; // sticky footer slot\r
  navigate(id: SettingsPageId): void;\r
  back(): void;  close(): void;\r
  addCleanup(fn: () => void): void;        // run on page leave/overlay close\r
  setBeforeLeave(guard: (() => Promise<boolean>) | null): void;\r
}\r
\`\`\`\r
\r
- Tab renderers from the extensions hub (\`renderConnectionsTab\`, etc.) are reused\r
  as-is — they already take a container. The hub's live-refresh subscription logic\r
  moves into the pages' \`addCleanup\` lifecycle.\r
- \`createSectionHeader\` count becomes a caller-supplied localized label (fixes the\r
  "1 skill" bug for plugins).\r
\r
### 3.4 Compatibility\r
\r
- \`showSettingsDialog({ section })\` remains as a shim mapping old section names to\r
  page ids (\`logins\`→\`providers\`, \`more\`→root, \`execution-mode\`→root, etc.).\r
- Slash commands deep-link: \`/settings\`→root, \`/login\`→providers, \`/rules\`→rules,\r
  \`/history\`→backups, \`/shortcuts\`→shortcuts, \`/tools\`→connections,\r
  \`/extensions\`→plugins, \`/skills\`→skills.\r
- \`SETTINGS_OVERLAY_ID\` is reused for the shell; the retired per-overlay ids\r
  (\`ADDONS/RULES/RECOVERY/SHORTCUTS\`) are removed with their overlays.\r
- Types used elsewhere (\`RecoveryCheckpointSummary\`, etc.) keep their exports from\r
  the new page modules.\r
\r
## 4. Out of scope (follow-ups)\r
\r
- Resume overlay: replace the tab-styled mode selector with an explicit control\r
  (radio/segmented "open in" choice) using the shared segmented component.\r
- Files workspace visual alignment with the new row primitives.\r
- Welcome/onboarding overlay convergence on the same primitives.\r
- Settings search (not worth it until content grows further).\r
\r
## 5. Verification\r
\r
- \`npm run check\`, \`npm run build\`, \`npm run test:context\` (i18n parity),\r
  targeted test updates in \`tests/builtins-registry.test.ts\`.\r
- Visual: taskpane in browser (\`scripts/ui-verify.sh\` flow) — screenshot every\r
  page at taskpane width, plus deep-link and back-stack behavior.\r
- Manual Excel smoke for gear menu, slash commands, and dirty-guard on Rules.\r
\r
## 6. Implementation status (2026-07-07)\r
\r
Implemented on branch \`settings-ux-redesign\`:\r
\r
- **Shell + primitives**: \`src/ui/settings-shell.ts\` (page stack, back/close,\r
  Escape-goes-back, deep links via \`parentId\` chains, footer slot, cleanup +\r
  \`beforeLeave\` guard), \`src/ui/settings-rows.ts\` (groups, nav/toggle/select\r
  rows, segmented control), \`src/ui/theme/overlays/settings-shell.css\`.\r
- **Pages** under \`src/commands/builtins/settings-pages/\`: root, providers,\r
  gateway, proxy, rules (drafts + Save/Cancel footer + discard guard), backups,\r
  connections/plugins/skills (reusing hub tab renderers with page-scoped\r
  lifecycle), shortcuts, experimental. Runtime wiring via\r
  \`configureSettingsPages\` from \`taskpane/init.ts\`.\r
- **Removed**: \`settings-overlay.ts\`, \`extensions-hub-overlay.ts\`,\r
  \`rules-overlay.ts\`, \`recovery-overlay.ts\`, \`shortcuts-overlay.ts\`, retired\r
  overlay ids, dead CSS (old tab system, settings panels, dialog cards).\r
- **Compat**: \`showSettingsDialog({ section })\` shim; \`openSettings(pageId)\` is\r
  the new API; slash commands and sidebar menu deep-link to pages.\r
- **Polish fixes shipped**: \`rules.preset.*\` locale keys (raw-key bug),\r
  numeric section-header count (the "1 skill" plugins bug),\r
  \`recovery.emptyState\` line break (\`white-space: pre-line\`), API-key row\r
  overflow at taskpane width (flex wrap), menu "Setup"→"Settings",\r
  experimental page duplicate heading, nav-row value truncation.\r
- **Verification**: \`npm run check\`, full \`npm test\` (889 tests), \`npm run\r
  build\` green; browser walkthrough at 380px with screenshots of every page,\r
  back-stack, Escape semantics, and the rules dirty-guard.\r
\r
Remaining follow-ups: section 4 items (resume mode selector, files workspace\r
alignment, welcome overlay convergence) plus a manual Excel smoke test before\r
merge.\r
`,Ue=`# Tmux bridge contract (v1)\r
\r
Status:\r
- Add-in adapter implemented in \`src/tools/tmux.ts\`\r
- Local bridge scaffold implemented in \`scripts/tmux-bridge-server.mjs\`\r
\r
The bridge supports two modes:\r
- \`tmux\`: real tmux subprocess backend with guardrails\r
- \`stub\`: in-memory tmux simulation for development/testing (does not execute shell commands)\r
\r
Notes:\r
- The one-command helper (\`npx pi-for-excel-tmux-bridge\`) defaults to \`tmux\` mode.\r
- The raw server script keeps \`stub\` as its default for local development/test usage.\r
\r
## Availability and gating\r
\r
The \`tmux\` tool remains registered (stable tool list / prompt caching), but execution is blocked unless all gates pass:\r
\r
1. effective bridge URL is resolved (configured override via \`/experimental tmux-bridge-url <url>\`, else default \`https://localhost:3341\`)\r
2. bridge \`GET /health\` returns success\r
\r
The gate is checked on each tool execution (defense in depth).\r
\r
## Local bridge quickstart\r
\r
\`\`\`bash\r
# One-command setup (real tmux mode by default)\r
npx pi-for-excel-tmux-bridge\r
\r
# Optional assisted dependency install (macOS/Homebrew)\r
npx pi-for-excel-tmux-bridge --install-missing\r
\r
# Force safe simulated mode\r
TMUX_BRIDGE_MODE=stub npx pi-for-excel-tmux-bridge\r
\r
# Source checkout alternative\r
npm run tmux:bridge:https\r
\`\`\`\r
\r
Real-mode requirement:\r
\r
- \`tmux\` must be installed and discoverable on \`PATH\`\r
- \`--install-missing\` can install \`tmux\` on macOS/Homebrew\r
\r
Then in the add-in:\r
\r
\`\`\`bash\r
# optional URL override (default is already https://localhost:3341)\r
/experimental tmux-bridge-url <url>\r
/experimental tmux-status\r
\`\`\`\r
\r
Optional auth token:\r
\r
\`\`\`bash\r
TMUX_BRIDGE_TOKEN=your-secret npx pi-for-excel-tmux-bridge\r
\`\`\`\r
\r
Store the same token for the tool adapter:\r
\r
\`\`\`bash\r
/experimental tmux-bridge-token <token>\r
\`\`\`\r
\r
(setting key: \`tmux.bridge.token\`)\r
\r
## Endpoints\r
\r
- \`GET /health\`\r
- \`POST /v1/tmux\`\r
\r
Content-Type: \`application/json\`\r
\r
Optional auth header when configured:\r
- \`Authorization: Bearer <tmux.bridge.token>\`\r
\r
## Request schema\r
\r
\`\`\`json\r
{\r
  "action": "list_sessions | create_session | send_keys | capture_pane | send_and_capture | kill_session",\r
  "session": "optional session name",\r
  "cwd": "optional absolute working directory (create_session)",\r
  "text": "optional literal input (send_keys/send_and_capture)",\r
  "keys": ["optional key tokens, e.g. Enter, C-c"],\r
  "enter": true,\r
  "lines": 120,\r
  "wait_for": "optional regex string",\r
  "timeout_ms": 5000,\r
  "wait_ms": 15000,\r
  "join_wrapped": false\r
}\r
\`\`\`\r
\r
### Action requirements enforced by the add-in/bridge\r
\r
- \`list_sessions\`: no required fields\r
- \`create_session\`: no required fields\r
- \`capture_pane\`: requires \`session\`\r
- \`kill_session\`: requires \`session\`\r
- \`send_keys\`: requires \`session\` + at least one of (\`text\`, \`keys\`, \`enter=true\`)\r
- \`send_and_capture\`: same as \`send_keys\`\r
- \`wait_ms\`: optional delay (0..120000ms) before capture for \`capture_pane\`/\`send_and_capture\`\r
\r
Tip: \`send_keys\` sends input only. Use \`capture_pane\` or \`send_and_capture\` when you need terminal output. For long-running jobs, set \`wait_ms\` on capture calls (for example 15000-30000) instead of tight polling loops.\r
\r
## Response schema\r
\r
\`\`\`json\r
{\r
  "ok": true,\r
  "action": "same action",\r
  "session": "optional resolved session",\r
  "sessions": ["optional list for list_sessions"],\r
  "output": "optional text output/capture",\r
  "error": "optional error string",\r
  "metadata": { "optional": "structured bridge metadata" }\r
}\r
\`\`\`\r
\r
Notes:\r
- Non-2xx HTTP responses are treated as errors by the adapter.\r
- \`ok: false\` is treated as an error by the adapter.\r
- Plain-text success responses are accepted as \`output\` fallback.\r
\r
## Real tmux guardrails (implemented)\r
\r
- Loopback client enforcement\r
- Origin allowlist enforcement (\`ALLOWED_ORIGINS\`)\r
- Optional bearer token auth (\`TMUX_BRIDGE_TOKEN\`)\r
- Session name validation (strict regex)\r
- Key token validation (strict regex)\r
- \`cwd\` must be absolute and an existing directory\r
- Bounded request size and input lengths\r
- Bounded \`lines\` and \`timeout_ms\`\r
- tmux calls executed via argv arrays (no shell interpolation)\r
- tmux launched with \`-f /dev/null\` and fixed socket path\r
\r
## Tool behavior in workbook runtime\r
\r
\`tmux\` is classified as read-only/non-workbook traffic in \`execution-policy.ts\`, so calls do not acquire workbook write locks or trigger workbook blueprint invalidation.\r
`,We='# UI Ownership: dropping pi-web-ui and owning the rendering layer\r\n\r\n**Status:** Phase 1 complete (branch `ui-ownership`); Phase 2 pending\r\n**Date:** 2026-07-07\r\n**Decision:** Own the entire UI layer first (Phase 1), then overhaul UX/visuals on the owned foundation (Phase 2).\r\n\r\n---\r\n\r\n## 1. Why\r\n\r\n### pi-web-ui is dead upstream\r\n\r\n- `@earendil-works/pi-web-ui` last published **0.75.3 on 2026-05-18** (plus a\r\n  0.74.2 backport on 2026-05-21). Nothing since.\r\n- The `web-ui` package has been **removed from the pi-mono monorepo entirely**\r\n  (`packages/` now contains only `agent`, `ai`, `coding-agent`, `orchestrator`,\r\n  `tui`). There will never be another release.\r\n- Meanwhile `@earendil-works/pi-agent-core` / `@earendil-works/pi-ai` are at\r\n  **0.80.3 (2026-06-30)** and actively maintained. The agent runtime dependency\r\n  is healthy — only the UI layer died.\r\n- We are already carrying compat shims to bridge the skew:\r\n  - `vite.config` alias mapping `@earendil-works/pi-ai` → `/compat` for\r\n    pi-web-ui\'s dist modules\r\n  - `src/compat/lit-class-field-shadowing.ts`\r\n  - `src/compat/model-selector-patch.ts`\r\n  - `src/compat/marked-safety.ts` (partially ours regardless)\r\n\r\nThe original bet ("anchor on pi-web-ui to get upstream UI evolution for free")\r\nis falsified. Continuing to build on it means designing every future pixel\r\ntwice.\r\n\r\n### We already own ~90% of the UI\r\n\r\nOur own code: `pi-sidebar.ts` (1.2k lines), `pi-input.ts`, `tool-renderers.ts`\r\n(1.3k lines), tabs, status bar, ~26 slash commands, every overlay/dialog\r\n(settings, extensions hub, files, recovery, resume, rules, shortcuts…),\r\ntoasts, ~7k lines of theme CSS.\r\n\r\nWhat we actually consume from pi-web-ui (audited 2026-07-07):\r\n\r\n| Area | Modules | Compiled size |\r\n|---|---|---|\r\n| Rendering | `Messages.js` (User/Assistant/Tool/Aborted + `defaultConvertToLlm`), `MessageList`, `StreamingMessageContainer`, `AttachmentTile`, `message-renderer-registry`, `tools/renderer-registry`, `tools/types` | ~1,100 lines |\r\n| Dialogs | `ModelSelector`, `ApiKeyPromptDialog` | ~450 lines |\r\n| Storage | `app-storage`, `store`, `types`, `backends/indexeddb-storage-backend`, `stores/{settings,sessions,provider-keys,custom-providers}` | ~430 lines |\r\n| Utils | `utils/proxy-utils` | tiny |\r\n| CSS | `app.css` (Tailwind v4 foundation) | 85 KB |\r\n\r\nFrom `@mariozechner/mini-lit` (also stale since 2026-04-16): `icon`/`iconDOM`\r\nhelpers, `MarkdownBlock` (256 lines), `CodeBlock` (89 lines).\r\n\r\n### The crust is actively expensive\r\n\r\nAn entire apparatus exists purely to style someone else\'s Tailwind-in-Light-DOM\r\ninternals:\r\n\r\n- `message-style-hooks.ts` / `dialog-style-hooks.ts` (stamp semantic classes\r\n  onto pi-web-ui DOM after render)\r\n- `theme/unstable-overrides.css` (utility-coupled upstream selectors)\r\n- The Tailwind `@layer` gotcha (unlayered CSS silently beats utilities)\r\n- `check:theme-utility-overrides` lint check\r\n- Six `src/stubs/pi-web-ui-*` stubs + a dedicated vite plugin to stop the\r\n  package barrel from dragging artifacts/attachments/REPL code into the bundle\r\n- 195 KB of shipped CSS to render a chat pane\r\n\r\nOnly **3 of our own files** use Tailwind utility classes in templates\r\n(`tool-renderers.ts`, `pi-sidebar.ts`, `message-renderers.ts`) — exactly the\r\npi-web-ui-facing ones. Everything else is already semantic-class discipline.\r\nDropping Tailwind is therefore cheap.\r\n\r\n## 2. Options considered\r\n\r\n- **A. Fork pi-web-ui wholesale** — unblocks version pinning but inherits the\r\n  Tailwind/Light-DOM architecture we are already fighting. Half-measure.\r\n  Rejected.\r\n- **B. Clean-room the crust; own everything** — write our own message\r\n  components in Lit, vendor the tiny storage layer, drop Tailwind, style from\r\n  our existing token system. **Chosen.**\r\n- **C. Replatform (React/assistant-ui, etc.)** — rewrite of 40+ Lit files for\r\n  no user-visible gain, worse bundle in the Office WebView. Rejected.\r\n\r\n## 3. Phase 1 — Ownership migration (this branch)\r\n\r\nGoal: zero runtime imports from `@earendil-works/pi-web-ui` and\r\n`@mariozechner/mini-lit`; visual rough-parity; all checks/tests green; smaller\r\nbundle. `pi-agent-core` / `pi-ai` remain as the maintained runtime deps.\r\n\r\nSteps (each a coherent commit):\r\n\r\n1. **Findings/plan doc** (this file). ✅\r\n2. **Vendor storage** → `src/storage/local/` (port of app-storage, store,\r\n   types, IndexedDB backend, and the four stores; MIT-attributed). Rewire all\r\n   imports. API-identical to minimize churn. ✅\r\n3. **Own icon helper** → replace mini-lit `icon`/`iconDOM` with a small local\r\n   lucide wrapper (`src/ui/icons.ts`). ✅\r\n4. **Own markdown/code rendering** ✅ → first-party `<markdown-block>` /\r\n   `<code-block>` (same tag names for CSS stability) in `src/ui/messages/`,\r\n   using our existing `marked` + `installMarkedSafetyPatch()` pipeline,\r\n   styled with first-party semantic CSS (no Tailwind classes). KaTeX/math\r\n   dropped entirely (was already disabled by policy) — removes katex from\r\n   the bundle. Fenced code travels base64 (`encoding="base64"`) through the\r\n   HTML attribute boundary.\r\n5. **Clean-room message layer** ✅ → `src/ui/messages/`: `message-list`,\r\n   `streaming-message-container`, `user-message`, `assistant-message`,\r\n   `tool-message`, `thinking-block`, `attachment-tile`, both renderer\r\n   registries, and a local standard `convertToLlm` conversion\r\n   (`src/messages/attachments.ts` owns the attachment/artifact roles +\r\n   `CustomAgentMessages` augmentation). Style-hook semantics folded directly\r\n   into templates; `message-style-hooks.ts` deleted. `thinking-duration.ts`\r\n   compat patch deleted — the label lifecycle ("Thinking…" → "Thought for\r\n   Xs") now lives inside `<thinking-block>`.\r\n\r\n   Intentional divergences from upstream while porting:\r\n   - usage/cost row not rendered (theme always hid it; status bar covers it)\r\n   - `AbortedMessage`/`ToolMessageDebugView`/`setShowJsonMode` not ported\r\n     (no call sites)\r\n   - `markdown-content` class dropped — fixes a live bug where app.css\'s\r\n     higher-specificity `.markdown-content h2` resolved `var(--text-xl)`\r\n     (40px in our tokens) and blew up headings in messages\r\n   - inline-code styling scoped to `code:not(.hljs)` so it can\'t leak into\r\n     highlighted blocks\r\n   - first-party hljs color theme + shimmer keyframes added to\r\n     `theme/content/message-components.css` so both survive the later\r\n     app.css removal\r\n6. **Own dialogs** ✅ → `src/ui/model-selector-dialog.ts` +\r\n   `src/ui/api-key-dialog.ts`, built on the first-party overlay system\r\n   (`overlay-dialog.ts`) instead of mini-lit\'s DialogBase.\r\n   `compat/model-selector-patch.ts` deleted — featured-model ordering moved\r\n   to `src/models/featured-models.ts` (pure, testable) and the active\r\n   provider set to `src/models/active-providers.ts`. `dialog-style-hooks.ts`\r\n   deleted — semantics folded into component templates; `theme/dialogs.css`\r\n   rewritten against stable first-party classes.\r\n\r\n   Intentional divergences from upstream:\r\n   - no Thinking/Vision filter pills, capability icons, or cost column\r\n     (theme already hid all three)\r\n   - no ollama/llama.cpp/vllm/lmstudio auto-discovery (this add-in\'s\r\n     custom-gateway UI only creates explicit model lists; drops the\r\n     @lmstudio/sdk + ollama transitive deps)\r\n   - provider connect dialog reuses the welcome-overlay provider row, so\r\n     OAuth logins now work from the in-flight key prompt too (upstream was\r\n     API-key only), and no 500ms key polling loop\r\n7. **Drop Tailwind + package** ✅ → `app.css` removed from boot; first-party\r\n   `theme/preflight.css` replaces Tailwind\'s preflight (faithful reset — the\r\n   component CSS was written against those semantics — plus the `.hidden` /\r\n   `[hidden]` utilities and thin scrollbars). Deleted the six\r\n   `src/stubs/pi-web-ui-*` stubs + their vite plugin, the pi-web-ui dist\r\n   alias, and the `pi-ai → compat` root alias. Removed\r\n   `@earendil-works/pi-web-ui` + `@mariozechner/mini-lit` from package.json\r\n   (and the pi-ai `overrides` entry they required); `highlight.js` and\r\n   `lucide` promoted to direct deps. Retired the (already empty)\r\n   `unstable-overrides.css`; `check:theme-utility-overrides` now covers all\r\n   theme CSS with no exemption. `compat/lit-class-field-shadowing.ts`\r\n   deleted — it existed for pi-web-ui\'s tsgo-compiled dist components; our\r\n   own components compile with `useDefineForClassFields: false` +\r\n   experimental decorators, so no shadowing occurs.\r\n\r\n   Last Tailwind utilities in first-party templates converted to semantic\r\n   classes: tool result images (`pi-tool-images`, `pi-tool-image-frame`),\r\n   image path links (`pi-tool-image-link*`), message gutters\r\n   (`pi-message-gutter`), and — found by visual re-verification — the tool\r\n   card collapse mechanism, which had used `max-h-0`/`transition-all`\r\n   utilities as JS-toggled state. Now: templates render\r\n   `pi-tool-card__body--collapsed` and both toggle paths\r\n   (`tool-card-header.ts`, keyboard-shortcuts expand-all) flip that one\r\n   class. Bonus fix: the ⌃O expand-all chevron sync had been silently\r\n   broken (queried stale `.chevron-up`/`.chevrons-up-down` selectors from\r\n   the mini-lit icon era); it now targets the first-party chevron classes\r\n   and works. Intentional divergence: expand-all no longer adds `mt-3` to\r\n   card bodies, matching the click-toggle path\'s spacing.\r\n8. **Verification** → `npm run check`, full `npm test` (889 tests),\r\n   `npm run build` (register-components CSS 195 KB → 119 KB; chunk\r\n   830 KB → 526 KB vs pre-migration), ui-gallery + taskpane screenshots\r\n   at 360px, collapse/expand + ⌃O cycles browser-verified, manual Excel\r\n   smoke via excel-background-verification.\r\n\r\nKnown risk areas and how they are handled:\r\n\r\n- **Streaming re-render performance** — StreamingMessageContainer re-renders\r\n  the in-flight assistant message on deltas; keep the same\r\n  "only the last message re-renders" contract and verify with a long\r\n  streaming session.\r\n- **Scroll anchoring** — preserve MessageList\'s pin-to-bottom behavior\r\n  (stick when at bottom, don\'t yank when scrolled up).\r\n- **Markdown incremental rendering** — `<pi-markdown>` re-parses on each\r\n  delta like markdown-block did; acceptable at sidebar scale, verified in\r\n  streaming smoke.\r\n- **Persisted sessions** — vendored stores must read existing IndexedDB\r\n  data unchanged (same DB name, store names, key paths). Verified by\r\n  restoring a pre-migration session.\r\n- **i18n** — all new user-visible strings go through `t()` with keys added\r\n  to `en.json` + `zh-CN.json` (parity enforced by `tests/i18n-locales.test.ts`).\r\n- **Prompt caching** — this migration is UI-only; no changes to system\r\n  prompt, tool schemas, or message conversion semantics beyond moving\r\n  `defaultConvertToLlm` in-repo verbatim.\r\n\r\nRemaining runtime pi-web-ui surface after step 7: **none**. The packages are\r\ngone from `package.json`; `hidden` is now a first-party class owned by\r\n`theme/preflight.css`.\r\n\r\n## 4. Phase 2 — UX/visual overhaul (follow-up on the owned foundation)\r\n\r\nDirections agreed for design review (mockups via ui-gallery before build-out):\r\n\r\n1. **Activity condensation** — collapse runs of tool cards into a single live\r\n   activity block ("Working… n steps", expandable), instead of one card per\r\n   tool call. Biggest transcript-density win at 350 px.\r\n2. **Status bar consolidation** — one summary chip opening a single popover\r\n   (model · thinking · context · execution mode) instead of four micro-chips.\r\n3. **Calm empty state** — at most one banner; suggestion cards tightened;\r\n   disclosure moved to first-run settings.\r\n4. **Selection-aware context pill** — "Selection: D10:L14" chip above input,\r\n   tap to include in the prompt.\r\n5. **Inline revert affordance** — surface the recovery/audit story on change\r\n   summaries in the transcript, not only behind `/revert`.\r\n6. **Visual identity pass** — own type scale, refined Excel-adjacent palette,\r\n   consistent radii/spacing from `theme/tokens.css`, density tuned for 350 px.\r\n7. **Discoverability** — queued-message chip (Alt+Enter is invisible today),\r\n   subtle hints for thinking-level cycling.\r\n\r\n## 5. Upstream relationship after this change\r\n\r\n- `@earendil-works/pi-agent-core` and `@earendil-works/pi-ai` remain upstream\r\n  dependencies; `docs/upstream-divergences.md` philosophy still applies to\r\n  agent behavior.\r\n- The UI layer is no longer an upstream divergence concern: pi-web-ui has no\r\n  upstream to diverge from. `check:pi-lockstep` scope narrows to\r\n  agent-core/pi-ai.\r\n- Vendored storage code retains MIT attribution headers pointing at pi-mono.\r\n',Ge=`# Upstream divergences from pi-mono\r
\r
**Last reviewed:** 2026-07-16\r
\r
This document records every place Pi for Excel intentionally diverges from\r
[pi-mono](https://github.com/badlogic/pi-mono) / \`@earendil-works/pi-coding-agent\`\r
behavior, with rationale and status for each.\r
\r
**Philosophy:** pi-mono is our upstream and the default is to stay aligned.\r
Mario is thoughtful and experienced — if upstream does something a certain way,\r
we assume there's a good reason. We only diverge when our Excel-specific\r
architecture genuinely demands it, and we document every case here so divergences\r
don't accumulate silently.\r
\r
---\r
\r
## 1. Mid-session model switching (fork vs in-place)\r
\r
| | pi-mono | Pi for Excel (current) |\r
|---|---|---|\r
| Empty session | Switch in place | Switch in place |\r
| Non-empty session (default) | Switch in place | Switch in place |\r
| Non-empty session (opt-in) | N/A | Fork to a new tab with the new model |\r
\r
**Rationale:** When you switch models mid-conversation, the API provider's\r
cached prefix becomes invalid (different model = different cache key). Forking\r
can preserve the original tab's cache if the user switches back, but forcing\r
fork by default is surprising UX for many users.\r
\r
**Status:** #428 introduced fork-on-non-empty. #442 changed default back to\r
pi-mono parity (in-place), and kept fork as an advanced opt-in setting.\r
\r
- **Default:** in-place switch (parity)\r
- **Option:** fork to new tab for non-empty sessions\r
\r
**Files:** \`src/models/switch-behavior.ts\`, \`src/taskpane/init.ts\`\r
(\`applyModelSelection\`, \`cloneRuntimeToNewTab\`),\r
\`src/commands/builtins/settings-overlay.ts\`\r
\r
---\r
\r
## 2. Tool refresh fingerprinting (no-op suppression)\r
\r
| | pi-mono | Pi for Excel |\r
|---|---|---|\r
| When tools change | Direct \`setTools()\` on explicit user action | Event-driven capability refreshes; apply \`setTools()\` only when tool fingerprint or extension tool revision changes |\r
\r
**Rationale:** This is not a disagreement with upstream — it's compensating for\r
a different lifecycle. Pi-mono's tool set only changes when the user explicitly\r
does something (e.g. \`/tools\`). In Excel, capability refresh passes run on many\r
events (focus/visibility return, integrations/connections/skills/rules/execution-mode/experimental updates, extension activation).\r
\r
Each refresh rebuilds tool objects. Without a guard, every pass would assign\r
\`agent.state.tools = ...\` even when schema metadata is identical.\r
\r
We therefore gate tool updates by:\r
- stable metadata fingerprint (\`name\`, \`label\`, \`description\`, \`parameters\`)\r
- extension tool revision (increments on extension tool register/unregister/reload)\r
\r
The revision keeps schema-stable hot-reload correctness (new \`execute\` handler,\r
same schema) without blanket eager updates on every refresh pass.\r
\r
**Status:** Shipped in #436, refined in #444 with extension tool revision\r
tracking. Divergence remains architecture-driven.\r
\r
**Files:** \`src/taskpane/runtime-utils.ts\` (\`createRuntimeToolFingerprint\`,\r
\`shouldApplyRuntimeToolUpdate\`), \`src/extensions/runtime-manager.ts\`\r
(\`getToolRevision\`), applied in \`src/taskpane/init.ts\`\r
\r
---\r
\r
## 3. Extension \`llm.complete\` side-session namespacing\r
\r
| | pi-mono | Pi for Excel |\r
|---|---|---|\r
| Extension LLM calls | No equivalent host-side \`llm.complete\` API | Scoped to a separate session ID per extension |\r
\r
**Rationale:** Extensions can make their own LLM calls independently of the main\r
conversation (e.g. an extension that summarises a cell selection on button\r
click). If these "side requests" shared the main session ID, the provider would\r
see an unexpected request appear mid-conversation — different system prompt,\r
different messages, no tools — and could invalidate the main conversation's\r
cache.\r
\r
With namespacing, an extension's call is tagged as\r
\`{agentSessionId}::ext-llm:{extensionId}\` instead of the main session ID. The\r
provider treats it as a completely separate conversation.\r
\r
**Status:** Implemented. This is new territory (pi-mono doesn't expose a\r
host-side \`llm.complete\` surface), not a disagreement with upstream.\r
\r
**Files:** \`src/extensions/runtime-manager-helpers.ts\`\r
(\`createExtensionLlmCompletionSessionId\`), used in\r
\`src/extensions/runtime-manager.ts\` (\`runExtensionLlmCompletion\`)\r
\r
---\r
\r
## 4. Earlier compaction trigger for large context windows\r
\r
| | pi-mono | Pi for Excel |\r
|---|---|---|\r
| Hard trigger | \`contextWindow - reserveTokens\` | \`min(contextWindow - reserveTokens, qualityCap)\` |\r
| Quality cap | None | 88% for ≥128k windows, 85% for ≥200k windows |\r
| Soft warning | None | 70% of hard trigger (floor), or hard − 5% of window |\r
\r
**Rationale:** Response quality tends to degrade before you literally exhaust the\r
context window — the model starts losing track of earlier instructions and\r
context. By compacting slightly earlier (at 85–88% instead of ~92%), we trade a\r
small amount of raw context capacity for more consistent quality in long\r
sessions.\r
\r
The base reserve/keep-recent defaults still mirror pi-mono (16,384 / 20,000\r
tokens). We only adjust *when* compaction fires, not the summarisation call\r
shape.\r
\r
**Status:** Shipped. Documented in \`docs/context-management-policy.md\` (Slice 5)\r
and \`docs/compaction.md\`. The call shape (isolated summarizer request) still\r
matches upstream.\r
\r
**Files:** \`src/compaction/defaults.ts\` (\`getCompactionThresholds\`,\r
\`LARGE_CONTEXT_HARD_RATIO\`, \`XL_CONTEXT_HARD_RATIO\`)\r
\r
Since #566, the *trigger points* are closer to upstream again: like pi-mono's\r
agent-session, we now also check budgets mid-turn between tool-loop\r
continuations (\`Agent.prepareNextTurn\`) and run one compact-and-retry recovery\r
pass when a request fails with a context-overflow error\r
(\`src/compaction/overflow-recovery.ts\`, using pi-ai's \`isContextOverflow\`).\r
What still differs is the quality cap above and the simpler split-turn handling\r
(our compaction cuts mid-turn via \`findCutIndex\` instead of generating separate\r
history + turn-prefix summaries).\r
\r
---\r
\r
## 5. Context budgets scaled to small context windows\r
\r
| | pi-mono | Pi for Excel |\r
|---|---|---|\r
| Tool output cap | fixed 50KB / 2000 lines | scaled linearly below 128k windows (floors 8KB / 200 lines) |\r
| Verbatim recent tool results | n/a (no model-facing shaping layer) | 6 at ≥128k, scaled down to a floor of 2 |\r
\r
**Rationale:** Pi for Excel supports custom gateways with 32k–65k windows where\r
a single fixed-cap tool result can consume ~20% of the window. Scaling keeps\r
worst-case tool-loop context proportional to the model's actual capacity (#566).\r
\r
**Files:** \`src/context/window-budgets.ts\`, wired in \`src/taskpane/init.ts\`\r
(tool truncation limits) and \`src/messages/convert-to-llm.ts\` (history shaping).\r
\r
---\r
\r
## 6. Browser-native Pi AI Models runtime\r
\r
| | pi-mono / coding-agent | Pi for Excel |\r
|---|---|---|\r
| Provider collection | \`createModels()\` wrapped by coding-agent's Node/file \`ModelRuntime\` | \`createModels()\` wrapped by a taskpane-owned browser runtime |\r
| Credentials | filesystem-backed auth storage and provider OAuth | existing IndexedDB key/OAuth stores, adapted to Pi AI's credential contract |\r
| Dynamic catalogues | coding-agent models store | IndexedDB \`model-catalogs\` store |\r
| Provider plugins | trusted coding-agent extensions can register full providers | extensions register declarative providers; host owns credentials, known stream implementations and URL policy |\r
\r
**Rationale:** Pi AI 0.80 removed the legacy global registry/dispatch API. The\r
coding-agent \`ModelRuntime\` is not suitable for an Office WebView because it\r
owns Node/file lifecycle. Pi for Excel now uses the same \`createModels()\`,\r
provider factories, dynamic refresh and stream dispatch primitives with\r
browser-native persistence, OAuth, CORS proxying and extension isolation.\r
Cached extension/custom discovery entries are reconstructed against the\r
currently registered API and base URL before use; persisted transport headers\r
or an obsolete endpoint are never trusted after provider configuration changes.\r
\r
**Status:** resolved in the 0.80.8 migration. There are no first-party or test\r
imports from \`@earendil-works/pi-ai/compat\`. Built-in, custom, dynamically\r
discovered and extension-owned providers all flow through one injected\r
\`Models\` collection. The Bedrock unsupported shim imports its lazy setter from\r
the direct browser-safe API subpath.\r
\r
**Files:** \`src/models/browser-model-runtime.ts\`,\r
\`src/storage/local/model-catalogs-store.ts\`,\r
\`src/storage/local/provider-credentials-store.ts\`,\r
\`src/auth/stream-proxy.ts\`, \`src/compat/bedrock-provider-stub.ts\`\r
\r
---\r
\r
## 7. UI localization layer (zero-dep \`t()\`, zh-CN)\r
\r
pi-mono has no UI localization; Pi for Excel adds a zero-dependency \`t()\`\r
layer (\`src/language/\`) with an AI-generated Simplified Chinese locale\r
(issue #608, derived from community PR #554).\r
\r
**Scope limits:**\r
- All UI strings are in-repo now (the UI layer is fully first-party), so any\r
  user-visible string can and should go through \`t()\`.\r
- Agent-facing strings (system prompt, tool names/descriptions/schemas,\r
  context injection, compaction prompts) are deliberately **not** localized —\r
  prompt-cache prefix stability and model behavior stay language-independent.\r
\r
**Maintenance:** \`tests/i18n-locales.test.ts\` enforces en/zh key parity,\r
placeholder validity, no dead keys, no unknown keys, and no module-scope\r
\`t()\` calls. New UI strings must be added to both locale files.\r
\r
**Files:** \`src/language/\`, \`tests/i18n-locales.test.ts\`\r
\r
---\r
\r
## 8. First-party UI layer (pi-web-ui removed)\r
\r
| | pi-mono direction | Pi for Excel (current) |\r
|---|---|---|\r
| Web UI | \`@earendil-works/pi-web-ui\` (unmaintained since 0.75.3) + mini-lit + Tailwind v4 | Fully first-party Lit components, semantic CSS, owned preflight |\r
\r
**Rationale:** upstream stopped publishing \`pi-web-ui\` after 0.75.3 while\r
\`pi-ai\`/\`pi-agent-core\` kept moving. Rather than pin a dead UI dependency, the\r
message rendering, dialogs, storage layer, and CSS were clean-roomed in-repo\r
(2026-07). IndexedDB schema and session compatibility were preserved.\r
\r
**Status:** complete — \`@earendil-works/pi-web-ui\`, \`@mariozechner/mini-lit\`,\r
Tailwind, and KaTeX are no longer dependencies. \`highlight.js\` and \`lucide\`\r
became direct dependencies. See \`docs/ui-ownership.md\` for the full migration\r
record.\r
\r
**Files:** \`src/ui/messages/\`, \`src/ui/model-selector-dialog.ts\`,\r
\`src/ui/api-key-dialog.ts\`, \`src/storage/local/\`, \`src/ui/theme/preflight.css\`\r
\r
---\r
\r
## Non-divergences worth noting\r
\r
### Compaction call shape\r
\r
Both pi-mono and Pi for Excel use the same pattern: serialize conversation to\r
text, send an isolated summarization request, inject the structured summary as a\r
user message. We considered a "cache-safe fork compaction" approach (reusing the\r
main runtime prefix) but **deferred** it — see\r
\`docs/archive/issue-424-compaction-call-shape.md\`.\r
\r
### Session ID stability\r
\r
Both keep \`agent.sessionId\` stable for the lifetime of a session. No divergence.\r
\r
### Tool disclosure on continuations\r
\r
Both include tools on every call (including tool-result continuations) so\r
multi-step loops work. No divergence.\r
`,Ke="# WPS Spreadsheets support (NEXSELL-370)\r\n\r\nPhase 2 adds a first WPS Spreadsheets backend for China-domestic WPS (`wps.cn`\r\npersonal) and WPS 365 enterprise. Microsoft Excel / Office.js remains the\r\nprimary supported path and is intentionally unchanged.\r\n\r\nInternational `wps.com` remains out of scope until its add-in and JSAPI surface\r\nis separately verified.\r\n\r\n## Current status\r\n\r\n- **Office / Excel:** unchanged behavior. Office.js remains the implementation\r\n  path for workbook identity, theme, packaging, and all workbook tools.\r\n- **WPS Spreadsheets:** detected at boot via the `wps` / `Application` JSAPI\r\n  globals. Phase 2 implements privacy-preserving workbook identity plus a\r\n  vertical slice of workbook tools against the synchronous WPS ET JSAPI. A\r\n  stricter product proof through the real `/src/taskpane.html` sidebar remains\r\n  open: WPS personal 12.1.0.26200 can install and fetch the add-in, but may\r\n  suppress ribbon actions after trust/install (see \"Current product-proof\r\n  blocker\" below).\r\n- **Browser:** existing local-dev/UI-gallery fallback, used only when Office.js\r\n  is absent. No workbook API is available.\r\n\r\n## Phase 2 tool support matrix\r\n\r\nCore tools keep the same name, label, description, and parameter schema across\r\nhosts. On WPS, supported tools replace only the execute handler; unsupported\r\nworkbook tools fail fast with `UnsupportedHostToolError` instead of running an\r\nOffice.js path.\r\n\r\n| Tool | WPS status | Notes |\r\n|---|---|---|\r\n| `get_workbook_overview` | Supported | Sheets, visibility, used-range dimensions, active sheet, and selection. Headers, tables, named ranges, charts, PivotTables, shapes, and other object inventory are explicitly reported as not implemented yet. |\r\n| `read_range` | Supported | `compact`, `csv`, and `detailed` modes via WPS `Range.Value2`, `Formula`, and `NumberFormat`. If formula/format metadata is unavailable, the result includes an in-band WPS metadata note. |\r\n| `write_cells` | Supported | Values/formulas, overwrite protection, and read-back verification. **No WPS automatic backup is created**; the result and details report recovery as `not_available`. |\r\n| `instructions`, `conventions`, `skills` | Supported | Local/settings-backed tools; same behavior as Phase 1. Workbook-scoped instructions require the WPS workbook identity to be available. |\r\n| `execute_wps_js` | Supported on WPS only | Non-core escape hatch for direct synchronous WPS JSAPI code with `Application` in scope. Uses the same approval gate and JSON serialization policy as `execute_office_js`. |\r\n| `workbook_history` | Fail-fast | WPS workbook backups/snapshots are not implemented. |\r\n| Other workbook tools (`fill_formula`, `search_workbook`, `modify_structure`, `format_cells`, `conditional_format`, `charts`, `trace_dependencies`, `explain_formula`, `view_settings`, `comments`) | Fail-fast | Not implemented on WPS in Phase 2. |\r\n| `execute_office_js`, `python_transform_range` | Fail-fast on WPS | These are Office.js/Excel-coupled and remain unavailable on WPS. |\r\n| Host-independent non-core tools (`python_run`, `tmux`, `libreoffice_convert`, `files`, `extensions_manager`, integrations) | Unchanged | Registered as before; their own gates/connection requirements still apply. |\r\n\r\n## Workbook identity and privacy\r\n\r\nWPS identity is derived from `Application.ActiveWorkbook.FullName`, but the raw\r\npath is never persisted or exposed. Pi hashes the normalized path and stores only\r\nan id prefixed with `wps_path_sha256:`. The display name comes from\r\n`ActiveWorkbook.Name`. If there is no active workbook, WPS returns an unknown\r\nworkbook context.\r\n\r\n## Host/distribution matrix\r\n\r\n| Host/distribution | Support stance | Add-in route | Notes |\r\n|---|---|---|---|\r\n| Microsoft Excel | Supported | Office Add-in manifest + Office.js | Existing production path. |\r\n| China WPS personal (`wps.cn`) | Phase 2 backend implemented; strict product proof blocked on ribbon-action trust state in WPS 12.1.0.26200 | `wpsjs publish` flow | Recommended WPS route. Installs write `publish.xml` under `%appdata%/kingsoft/wps/jsaddons` on Windows or `~/.local/share/Kingsoft/wps/jsaddons` on Linux. In the QEMU harness, use a guest-localhost publish/add-in URL (`http://127.0.0.1:3889/`) plus portproxy to the macOS host; keep the taskpane URL on `http://10.0.2.2:3141/src/taskpane.html`. |\r\n| WPS 365 enterprise | Phase 2 backend implemented; enterprise deployment smoke pending | Publish mode or managed `jsplugins.xml` via `oem.ini` | `jsplugins.xml` mode is for enterprise/OEM repack scenarios. |\r\n| International WPS (`wps.com`) | Unsupported for now | N/A | Public docs and JSAPI/plugin routes differ; do not claim support until verified. |\r\n| Browser/dev server | Supported for UI testing only | Vite dev server | No workbook API; mirrors existing no-Office fallback. |\r\n\r\n## Version floors and packaging constraints\r\n\r\n- WPS custom functions require WPS **12.1.0.20540** or newer.\r\n- `oem.ini` plugin deployment is restricted on personal WPS builds since\r\n  **12.1.0.16910**; use the personal/standard `wpsjs publish` path instead.\r\n- WPS publish mode is documented for Windows enterprise builds after the\r\n  2020-04-25 branch and Linux enterprise builds after the 2020-05-30 branch.\r\n- Some WPS builds embed older Chromium/CEF runtimes. `src/boot.ts` installs a\r\n  `crypto.randomUUID` compatibility patch because real WPS 12.1.0.26200 WebView\r\n  lacks that API while still exposing `crypto.getRandomValues`.\r\n\r\n## WPS add-in packaging skeleton\r\n\r\nThe WPS add-in skeleton lives in [`../wps/`](../wps/):\r\n\r\n- `index.html` — WPS add-in entrypoint. Real WPS requests this file from the\r\n  add-in root and it loads `main.js`.\r\n- `ribbon.xml` — WPS custom ribbon tab/group/button (`Open Pi`). This file must\r\n  live at the add-in root and intentionally starts with `<customUI` because the\r\n  WPS publish-page validator treats an XML declaration prefix as invalid.\r\n- `main.js` — WPS ribbon interface functions. It creates/toggles a taskpane for\r\n  the Pi taskpane URL and stores the taskpane id in WPS `PluginStorage` when the\r\n  API exposes one. It exposes both `OnAddinLoad` (WPS template spelling) and\r\n  `OnAddInLoad` aliases.\r\n- `jsplugins.xml.template` — enterprise/OEM list template for the restricted\r\n  `jsplugins.xml` deployment channel.\r\n\r\n### Taskpane URL configuration\r\n\r\nDevelopment uses:\r\n\r\n```text\r\nhttps://localhost:3141/src/taskpane.html\r\n```\r\n\r\nThe production placeholder matches the Office production manifest:\r\n\r\n```text\r\nhttps://pi-for-excel.vercel.app/src/taskpane.html\r\n```\r\n\r\nFor packaging, set/replace `PI_WPS_TASKPANE_URL` (or patch the constant in\r\n`wps/main.js`) to the environment-specific hosted taskpane URL.\r\n\r\n## Install/deployment channels\r\n\r\n### 1. Publish mode (recommended: personal + enterprise)\r\n\r\n1. Install/use the WPS `wpsjs` tooling.\r\n2. From a WPS add-in root containing `index.html`, `ribbon.xml`, and `main.js`, run:\r\n\r\n   ```bash\r\n   wpsjs publish\r\n   ```\r\n\r\n3. Deploy the generated `wps-addon-build/` contents to an HTTPS server.\r\n4. Deploy the generated `wps-addon-publish/publish.html` page (often separate\r\n   from the add-in assets).\r\n5. Give users the `publish.html` URL. WPS validates the add-in and writes a\r\n   local `publish.xml` entry under:\r\n   - Windows: `%appdata%/kingsoft/wps/jsaddons`\r\n   - Linux: `~/.local/share/Kingsoft/wps/jsaddons`\r\n6. Restart WPS and open Spreadsheets (ET). The Pi tab should expose **Open Pi**.\r\n\r\nFor the local Windows/QEMU harness, load `publish.html` from guest-localhost\r\n(`http://127.0.0.1:3889/publish.html`) via a Windows `netsh portproxy` to the\r\nmacOS plugin server. This lets Edge talk to WPS' relay server at\r\n`127.0.0.1:58890` and surfaces the real WPS trust dialog\r\n(`信任并安装`). Loading the publish page from `http://10.0.2.2:3889` can leave the\r\npage unable to populate install rows or can skip the browser-local relay path.\r\nThe installed add-in root should also be `http://127.0.0.1:3889/` in this\r\nharness; the Pi taskpane URL remains `http://10.0.2.2:3141/src/taskpane.html`.\r\n\r\n### 2. `jsplugins.xml` mode (enterprise/OEM repack only)\r\n\r\nUse only where the organization controls WPS packaging/configuration. Since WPS\r\n**12.1.0.16910**, this channel is restricted for personal builds.\r\n\r\n1. Build/deploy the WPS add-in assets to HTTPS.\r\n2. Fill in `wps/jsplugins.xml.template` with the deployed add-in base URL.\r\n3. Host the resulting `jsplugins.xml` at a stable HTTPS URL.\r\n4. Configure `oem.ini` in the enterprise/OEM package:\r\n\r\n   ```ini\r\n   [Support]\r\n   JsApiPlugin=true\r\n\r\n   [Server]\r\n   JSPluginsServer=https://example.com/path/to/jsplugins.xml\r\n   ```\r\n\r\n5. Distribute the repackaged WPS client and restart WPS.\r\n\r\n## Real-client smoke evidence\r\n\r\nA Windows 11 ARM VM running China-domestic WPS Spreadsheets 12.1.0.26200 verified\r\nthat the publish flow can install the WPS add-in, load the Pi ribbon tab, open\r\nthe taskpane, restore local OpenAI Codex auth from the dev `/__pi-auth` endpoint,\r\nand complete agent-driven WPS workbook writes/formatting.\r\n\r\nEvidence artifacts from the first smoke run live outside the repo under\r\n`~/VMs/wps-win11/`, including:\r\n\r\n- `wps-click-addin-chevron.png` — Pi tab visible with `Open Pi` button.\r\n- `wps-taskpane-after-randomuuid-patch.png` — taskpane initialized in WPS after\r\n  the `crypto.randomUUID` compatibility patch.\r\n- `wps-after-format-prompt-settle.png` — first authenticated agent write/formatting\r\n  scenario in WPS.\r\n- `wps-chart-probe-workbook-chart-only.png` plus\r\n  `wps-chart-probe-result.json` — low-level custom-taskpane WPS JSAPI chart\r\n  creation probe: wrote `A1:B5`, created one embedded chart with\r\n  `ChartObjects().Add(...)` and `ChartWizard(...)`, and visually confirmed the\r\n  rendered chart. This proves the WPS host API can create a chart; it does **not**\r\n  prove the real Pi sidebar/chat, `execute_wps_js`, or typed Pi `charts` tool can\r\n  create charts on WPS.\r\n\r\n## Current product-proof blocker\r\n\r\nStrict product-level proof is blocked in the current personal WPS\r\n12.1.0.26200 VM by WPS' post-install trust/action state:\r\n\r\n- A real local publish-page install can show and approve the WPS trust modal.\r\n  It writes `publish.xml` and `authwebsite.xml` for `http://127.0.0.1:3889`.\r\n- Logging into a WPS account in the VM is not sufficient. After logged-in\r\n  publish install, WPS still wrote `authaddin.json` with `enable:false` and the\r\n  publish page reported the add-in as `异常` (abnormal) after launch.\r\n- On WPS launch, the client fetches `ribbon.xml`; when `authaddin.json` is left\r\n  untouched WPS may write `enable:false` and avoid loading the full add-in.\r\n- Forcing `authaddin.json` to `enable:true` is not a valid product proof. In\r\n  the current VM it loads `manifest.xml`, `index.html`, `main.js`, and\r\n  `js/ribbon.js`, but WPS then creates `jsaddinblockhost.ini`; the Pi tab/button\r\n  becomes visible with a grey/inert **Open Pi** action. `GetImage` can run\r\n  (`pi.svg` fetched), while `onAction` does not fire.\r\n- The same block reproduces with a minimal official-style ET add-in containing\r\n  only `index.html`, `main.js`, `ribbon.xml`, `OnAddinLoad`, and an `OnAction`\r\n  that calls `alert('MIN_ACTION_FIRED')`. After logged-in trust install, the\r\n  minimal add-in still regenerated `enable:false`; forcing it to `true` loaded\r\n  `manifest.xml`/`ribbon.xml`/`index.html`/`main.js` but recreated\r\n  `jsaddinblockhost.ini`. This rules out Pi taskpane code, provider/auth code,\r\n  nested `js/ribbon.js`, and unauthenticated WPS visitor mode as the sole cause.\r\n- The block also reproduces with a clean current official ET template built from\r\n  `wpsjs@2.2.3` (including generated `functions.json`). After logged-in trust\r\n  install, a first WPS Spreadsheets launch fetched `ribbon.xml` only, wrote\r\n  `authaddin.json` with `enable:false`, and recreated `jsaddinblockhost.ini`.\r\n  This further points to WPS host/version/config state rather than Pi packaging.\r\n- Serving the clean official `wpsjs@2.2.3` ET sample directly from inside the\r\n  Windows guest (`http://127.0.0.1:3891/`, no macOS portproxy, fresh add-in\r\n  name/origin) makes the publish page validate the row as `正常`, but it still\r\n  does not unblock runtime loading: first WPS launch writes `authaddin.json`\r\n  with `enable:false`, and opening a real blank spreadsheet recreates\r\n  `jsaddinblockhost.ini`. This removes portproxy as the primary root cause.\r\n- Moving the current user's WPS profile aside (`%APPDATA%\\\\Kingsoft\\\\wps`) and\r\n  repeating the same Windows-local official sample install from a fresh WPS\r\n  profile still reproduces the blocker: trust install writes clean\r\n  `publish.xml`/`authwebsite.xml`, first ET launch writes `authaddin.enable=false`,\r\n  and opening a blank spreadsheet recreates `jsaddinblockhost.ini`. This removes\r\n  sticky per-user profile state as the primary root cause.\r\n- Installing the 32-bit/x86 WPS 365 build (`12.1.0.26899`, registered under\r\n  `HKLM\\\\Software\\\\WOW6432Node`; `et.exe`/`wps.exe`/`promecefpluginhost.exe`\r\n  PE machine `I386`) in the same Windows ARM VM is the first confirmed unblock:\r\n  the official `wpsjs@2.2.3` ET sample installed through the real publish/trust\r\n  flow, reached the in-app first-load trust prompt, wrote `authaddin.enable=true`,\r\n  and fired `OnAction` (`弹出消息框` displayed a WPS alert). This isolates the\r\n  earlier blocker to WPS host architecture/build behavior rather than Pi\r\n  taskpane/auth code.\r\n- On the x86 WPS build, the real Pi WPS add-in also installs and loads when the\r\n  add-in root is served from a stable Windows-local origin. WPS fetches\r\n  `manifest.xml`, `ribbon.xml`, `index.html`, `main.js`, and `js/ribbon.js`,\r\n  writes `authaddin.enable=true`, shows the real `Pi for Excel` ribbon tab, and\r\n  `Open Pi` opens the real `/src/taskpane.html` taskpane. The taskpane origin\r\n  permission prompt is expected in the dev harness (`127.0.0.1` add-in opening\r\n  `10.0.2.2:3141`), and WPS guest access to `/__pi-auth` remains blocked\r\n  (`HTTP 403`).\r\n- Public WPS documentation and forum research match this risk profile:\r\n  - WPS personal `>= 12.1.0.16910` intentionally restricts the old\r\n    `oem.ini`/`jsplugins.xml` path; personal installs are expected to use\r\n    `wpsjs publish` instead.\r\n  - WPS' own docs link a signed `oem.ini` replacement and a `清理替换失败标记.bat`\r\n    helper for older/un-upgraded tooling, which implies WPS maintains protected\r\n    config/failure-marker state. Hand-appending `[Support] JsApiPlugin=true` to\r\n    `cfgs/oem.ini` is not enough proof because WPS signs/verifies profile files.\r\n  - WPS community threads report publish-page instability around the local\r\n    `127.0.0.1:58890` relay, browser Private Network Access/CORS, and newer WPS\r\n    versions showing `无效`/`异常` even when files are browser-accessible.\r\n  - A WPS staff post documents a recent add-in regression in x86/x64 builds\r\n    (`12.1.0.23542` / `12.1.0.23539`) where `async` ribbon callbacks prevented\r\n    custom ribbon display. Pi's WPS callbacks are not `async`, but the thread is\r\n    evidence that current WPS add-in loading has version-sensitive host bugs.\r\n  - Another community thread reports WPS auto-upgrade breaking add-ins and says\r\n    using the 32-bit WPS build worked better than 64-bit; the current harness is\r\n    Windows ARM / `win-arm64ec`, so architecture-specific add-in host behavior is\r\n    now a prime suspect.\r\n\r\nDo not claim product-complete WPS support on the original Windows ARM /\r\n`win-arm64ec` WPS personal build; it still suppresses third-party add-in actions.\r\nFor China WPS desktop proof, use a WPS build/architecture whose JS add-in host\r\nactually supports command execution (currently confirmed with the 32-bit/x86 WPS\r\n365 build above) and keep the full taskpane/model/tool proof separate from the\r\nhost-architecture isolation proof.\r\n\r\n## Open verification gaps\r\n\r\n- Enterprise/OEM `jsplugins.xml` deployment remains unsmoked on a managed WPS\r\n  build; personal WPS 12.1.0.16910+ should use publish mode.\r\n- China WPS personal account login alone does not unlock third-party JS add-in\r\n  actions in the original ARM/ARM64EC WPS build. Visitor mode is no longer the\r\n  only plausible cause; architecture/build is confirmed material by the x86 WPS\r\n  365 result.\r\n- The strict product proof is still incomplete until provider auth/model\r\n  selection, streaming output, visible tool cards, and workbook mutation are\r\n  captured in the real WPS taskpane. The x86 host now opens the real taskpane;\r\n  the remaining work is end-to-end assistant proof, not WPS command trust.\r\n- The WPS taskpane docs currently document `Application.CreateTaskpane(url)`;\r\n  the skeleton also tries the `wps.CreateTaskPane(url)` form referenced in WPS\r\n  add-in guidance for compatibility.\r\n",qe=`assistant-docs`,Je=Date.now(),Ye=[`docs/archive/`,`docs/release-smoke-runs/`];function Xe(e){return new TextEncoder().encode(e).byteLength}function Ze(e){let t=e.replaceAll(`\\`,`/`);if(t.startsWith(`./`))return t.slice(2);let n=t;for(;n.startsWith(`../`);)n=n.slice(3);return n}function Qe(e){return e===`README.md`?!0:e.startsWith(`docs/`)?!Ye.some(t=>e.startsWith(t)):!1}function $e(e,t){let n=Ze(e);return Qe(n)?{path:`${qe}/${n}`,markdown:t}:null}function et(e){return e!==null}function tt(){try{let e=Object.assign({"../../README.md":se}),t=Object.assign({"../../docs/README.md":ce,"../../docs/adversarial-extension-provider-smoke.md":le,"../../docs/agent-skills-interop.md":ue,"../../docs/cache-observability-baselines.md":de,"../../docs/central-proxy.md":fe,"../../docs/coding-standards.md":pe,"../../docs/compaction.md":me,"../../docs/context-management-policy.md":he,"../../docs/deploy-vercel.md":ge,"../../docs/extensions-secure-connection-bundle.md":_e,"../../docs/extensions.md":ve,"../../docs/files-workspace.md":ye,"../../docs/install.md":be,"../../docs/integrations-external-tools.md":xe,"../../docs/manual-full-backups.md":Se,"../../docs/model-updates.md":Ce,"../../docs/portless.md":we,"../../docs/proposals/agent-evals.md":Te,"../../docs/proposals/agent-tool-interface-redesign.md":Ee,"../../docs/python-bridge-contract.md":De,"../../docs/release-notes/v0.10.0-pre.md":Oe,"../../docs/release-notes/v0.7.0-pre.md":ke,"../../docs/release-notes/v0.8.0-pre.md":Ae,"../../docs/release-notes/v0.9.0-pre.md":je,"../../docs/release-notes/v0.9.1-pre.md":Me,"../../docs/release-notes/v0.9.2-pre.md":Ne,"../../docs/release-notes/v0.9.3-pre.md":Pe,"../../docs/release-notes/v0.9.4-pre.md":Fe,"../../docs/release-notes/v0.9.5-pre.md":Ie,"../../docs/release-smoke-test-checklist.md":Le,"../../docs/research/claude-for-excel-teardown.md":Re,"../../docs/research/live-eval-learnings-2026-07.md":ze,"../../docs/research/spreadsheet-agent-evals-prior-art.md":Be,"../../docs/security-threat-model.md":Ve,"../../docs/settings-ux-redesign.md":He,"../../docs/tmux-bridge-contract.md":Ue,"../../docs/ui-ownership.md":We,"../../docs/upstream-divergences.md":Ge,"../../docs/wps-support.md":Ke});return{...e,...t}}catch{let e=a(`../../README.md`,import.meta.url),t=a(`../../docs/**/*.md`,import.meta.url);return{...e,...t}}}function nt(){return Object.entries(tt()).map(([e,t])=>$e(e,t)).filter(et).sort((e,t)=>e.path.localeCompare(t.path))}function rt(e){return{path:v(e.path),name:e.path.split(`/`).at(-1)??e.path,markdown:e.markdown,size:Xe(e.markdown)}}var M=nt().map(e=>rt(e));function it(e){return{path:e.path,name:e.name,size:e.size,modifiedAt:Je,mimeType:`text/markdown`,kind:`text`,sourceKind:`builtin-doc`,readOnly:!0}}function at(e){return{...it(e),text:e.markdown}}function ot(){return M.map(e=>it(e))}function st(e){let t=v(e),n=M.find(e=>e.path===t);return n?at(n):null}function N(e){let t=v(e);return M.some(e=>e.path===t)}var ct=new Set([`text/html`,`application/xhtml+xml`,`image/svg+xml`,`text/javascript`,`application/javascript`]);function lt(e){let t=e.trim();if(t.length===0)return`application/octet-stream`;let n=t.split(`;`,1)[0]?.trim().toLowerCase()??``;return ct.has(n)?`application/octet-stream`:t}var ut=`pi:files-workspace-changed`,dt=e({FilesWorkspace:()=>Rt,buildWorkspaceContextSummary:()=>Lt,getFilesWorkspace:()=>Bt});function P(e){return typeof e==`object`&&!!e&&!Array.isArray(e)}var F=`files.workspace.nativeHandle.v1`,I=`files.workspace.metadata.v1`,L=`files.workspace.audit.v1`,R=300,z={actor:`user`,source:`files-dialog`};function B(e){return P(e)?typeof e.showDirectoryPicker==`function`:!1}function ft(e){return P(e)?e.kind===`directory`&&typeof e.getDirectoryHandle==`function`&&typeof e.getFileHandle==`function`&&typeof e.queryPermission==`function`:!1}function V(e){return P(e)?typeof e.queryPermission==`function`&&typeof e.requestPermission==`function`:!1}function H(e){typeof document>`u`||document.dispatchEvent(new CustomEvent(ut,{detail:e}))}function pt(e){let t=new ArrayBuffer(e.byteLength);return new Uint8Array(t).set(e),t}function U(e){if(!(!e||e.closed))try{e.close()}catch{}}function mt(e,t){if(t&&!t.closed)try{return t.location.replace(e),!0}catch{U(t)}return window.open(e,`_blank`)!==null}function W(e){return typeof e==`string`&&e.trim().length>0}function G(e){return typeof e==`number`&&Number.isFinite(e)}function K(e){if(!(e instanceof Error))return!1;if(e.name===`NotFoundError`)return!0;let t=e.message.toLowerCase();return t.includes(`not found`)||t.includes(`not be found`)||t.includes(`cannot find`)||t.includes(`can't find`)||t.includes(`can not find`)||t.includes(`no such file`)||t.includes(`does not exist`)?!0:/\b(can\s?not|cannot|can't)\s+be\s+found\b/u.test(t)}function ht(e){return e===`native-directory`||e===`opfs`||e===`memory`}function gt(e){return e===`assistant`||e===`user`||e===`system`}function _t(e){return e===`list`||e===`read`||e===`write`||e===`delete`||e===`rename`||e===`import`||e===`connect_native`||e===`disconnect_native`||e===`clear_audit`}function q(e){if(W(e))try{return v(e)}catch{return}}function J(e){return e===void 0?{}:{requestedLocationKind:e}}function vt(e){if(!P(e))return null;let t=typeof e.workbookId==`string`?e.workbookId.trim():``;if(t.length===0)return null;let n=typeof e.workbookLabel==`string`?e.workbookLabel.trim():``;return n.length===0?null:{workbookId:t,workbookLabel:n,taggedAt:G(e.taggedAt)?e.taggedAt:Date.now()}}function yt(e){let t=new Map;if(!P(e))return t;let n=e.byPath;if(!P(n))return t;for(let[e,r]of Object.entries(n)){let n=q(e);if(!n)continue;let i=vt(r);i&&t.set(n,i)}return t}function bt(e){if(!P(e)||!_t(e.action)||!gt(e.actor)||!ht(e.backend)||!W(e.source))return null;let t=G(e.at)?e.at:Date.now(),n=W(e.id)?e.id:Y(),r=q(e.path),i=q(e.fromPath),a=q(e.toPath),o=G(e.bytes)?e.bytes:void 0,s=W(e.workbookId)?e.workbookId.trim():void 0,c=W(e.workbookLabel)?e.workbookLabel.trim():void 0,l={id:n,at:t,action:e.action,actor:e.actor,source:e.source.trim(),backend:e.backend};return r!==void 0&&(l.path=r),i!==void 0&&(l.fromPath=i),a!==void 0&&(l.toPath=a),o!==void 0&&(l.bytes=o),s!==void 0&&(l.workbookId=s),c!==void 0&&(l.workbookLabel=c),l}function xt(e){if(!P(e))return[];let t=e.entries;if(!Array.isArray(t))return[];let n=[];for(let e of t){let t=bt(e);t&&n.push(t)}return n.sort((e,t)=>t.at-e.at).slice(0,R)}function Y(){let e=globalThis.crypto?.randomUUID;if(typeof e==`function`)return e.call(globalThis.crypto);let t=Math.floor(Math.random()*1e6).toString(36).padStart(4,`0`);return`audit_${Date.now().toString(36)}_${t}`}function St(e){return P(e)?typeof e.get==`function`&&typeof e.set==`function`&&typeof e.delete==`function`:!1}async function X(){try{let e=(await t(()=>import(`./app-storage-B4IR4gej.js`).then(e=>e.n),__vite__mapDeps([0,1]))).getAppStorage(),n=P(e)?e.settings:null;return St(n)?n:null}catch{return null}}async function Ct(){let e=await X();if(!e)return null;try{let t=await e.get(F);return ft(t)?t:null}catch{return null}}async function wt(e){let t=await X();if(t)try{e?await t.set(F,e):await t.delete(F)}catch{}}async function Tt(e){if(!V(e))return`unsupported`;try{return await e.queryPermission({mode:`readwrite`})}catch{return`unsupported`}}async function Et(e){if(!V(e))return`unsupported`;try{return await e.requestPermission({mode:`readwrite`})}catch{return`unsupported`}}function Dt(e){switch(e){case`native-directory`:return`Local folder`;case`opfs`:return n(`files-backend.sandboxedWorkspace`);case`memory`:return`Session memory`}}var Ot=`notes/`,kt=`notes/index.md`,At=`imports/`,jt=`scratch/`,Mt=`assistant-docs/`,Nt=3,Pt=864e5;function Z(e){let t=e.workbookTag?.workbookId??``;return`${e.path}:${e.size}:${e.modifiedAt}:${t}`}function Ft(e){switch(e){case`workspace`:return 0;case`native-directory`:return 1;case`builtin-doc`:return 2;default:return 3}}function Q(e){return[...e].sort((e,t)=>{let n=e.path.localeCompare(t.path);if(n!==0)return n;let r=Ft(e.locationKind)-Ft(t.locationKind);return r===0?t.modifiedAt-e.modifiedAt:r})}function $(e,t){let n=Math.max(1,t),r=e.slice(0,n).map(e=>e.path);if(r.length===0)return``;let i=e.length>r.length?`, …`:``;return` (${r.join(`, `)}${i})`}function It(e){return e.sourceKind===`workspace`}function Lt(e){let t=e.previewLimit??Nt,n=e.snapshot.files.filter(It),r=Q(n.filter(e=>e.path.startsWith(Ot))),i=r.find(e=>e.path===kt)??null,a=Q(n.filter(e=>e.path.startsWith(At))),o=e.currentWorkbookId?Q(n.filter(t=>!(t.workbookTag?.workbookId!==e.currentWorkbookId||t.path.startsWith(Ot)||t.path.startsWith(At)||t.path.startsWith(jt)||t.path.startsWith(Mt)))):[],s=r.length>0||a.length>0||o.length>0,c=[`backend:${e.snapshot.backend.kind}`,`workbook:${e.currentWorkbookId??`none`}`,`notes-files:${r.map(e=>Z(e)).join(`,`)}`,`imports:${a.map(e=>Z(e)).join(`,`)}`,`workbook-files:${o.map(e=>Z(e)).join(`,`)}`],l=[`### Workspace`];if(r.length>0){let e=r.length===1?`file`:`files`;i?l.push(`- notes/: ${r.length} ${e}. Read notes/index.md first.`):l.push(`- notes/: ${r.length} ${e}. No notes/index.md yet.`)}if(o.length>0){let e=o.length===1?`file`:`files`;l.push(`- Current workbook artifacts: ${o.length} ${e}${$(o,t)}.`)}if(a.length>0){let e=a.length===1?`file`:`files`;l.push(`- imports/: ${a.length} ${e}${$(a,t)}.`)}return s||l.push(`- No relevant workspace files for this workbook.`),l.push(`- Auto-context omits scratch/ and assistant-docs/. Use files list for full details.`),{summary:l.join(`
`),hasRelevantFiles:s,relevantSignature:c.join(`|`)}}var Rt=class{constructor(e={}){this.backend=null,this.backendPromise=null,this.nativeHandle=null,this.workspaceStorageBackend=null,this.workspaceStorageBackendPromise=null,this.metadataLoaded=!1,this.metadataByPath=new Map,this.auditLoaded=!1,this.auditEntries=[],this.scratchCleanupByBackend=new WeakMap,e.initialBackend&&(this.backend=e.initialBackend,e.initialBackend.kind!==`native-directory`&&(this.workspaceStorageBackend=e.initialBackend)),e.initialWorkspaceBackend&&(this.workspaceStorageBackend=e.initialWorkspaceBackend)}async initializeBackend(){let e=await Ct();return e&&await Tt(e)===`granted`?(this.nativeHandle=e,new O(e)):typeof navigator<`u`&&navigator.storage&&typeof navigator.storage.getDirectory==`function`?new A:new j}initializeWorkspaceStorageBackend(){return typeof navigator<`u`&&navigator.storage&&typeof navigator.storage.getDirectory==`function`?Promise.resolve(new A):Promise.resolve(new j)}async getWorkspaceStorageBackend(e){if(this.workspaceStorageBackend)return await this.ensureScratchCleanupAttempted(this.workspaceStorageBackend),this.workspaceStorageBackend;let t=e??await this.getBackend();if(t.kind!==`native-directory`)return this.workspaceStorageBackend=t,await this.ensureScratchCleanupAttempted(t),t;this.workspaceStorageBackendPromise||=this.initializeWorkspaceStorageBackend();let n=await this.workspaceStorageBackendPromise;return this.workspaceStorageBackendPromise=null,this.workspaceStorageBackend=n,await this.ensureScratchCleanupAttempted(n),n}async removeWorkbookTags(e){await this.ensureMetadataLoaded();let t=!1;for(let n of e)this.metadataByPath.delete(n)&&(t=!0);t&&await this.persistMetadata()}async cleanupExpiredScratchFiles(e){let t=Date.now()-Pt,n=(await e.listFiles()).filter(e=>e.path.startsWith(jt)&&e.modifiedAt<t).map(e=>e.path);if(n.length===0)return;let r=[];for(let t of n)try{await e.deleteFile(t),r.push(t)}catch{}r.length!==0&&(await this.removeWorkbookTags(r),H({reason:`delete`}))}async ensureScratchCleanupAttempted(e){let t=this.scratchCleanupByBackend.get(e);t||(t=this.cleanupExpiredScratchFiles(e).catch(()=>{}),this.scratchCleanupByBackend.set(e,t)),await t}async getBackend(){if(this.backend)return await this.ensureScratchCleanupAttempted(this.backend),this.backend.kind!==`native-directory`&&!this.workspaceStorageBackend&&(this.workspaceStorageBackend=this.backend),this.backend;this.backendPromise||=this.initializeBackend();let e=await this.backendPromise;return this.backend=e,this.backendPromise=null,await this.ensureScratchCleanupAttempted(e),e.kind!==`native-directory`&&(this.workspaceStorageBackend=e),e}replaceBackend(e){this.backend=e,this.backendPromise=null,e.kind!==`native-directory`&&(this.workspaceStorageBackend=e,this.workspaceStorageBackendPromise=null),H({reason:`backend`})}async ensureMetadataLoaded(){if(this.metadataLoaded)return;this.metadataLoaded=!0;let e=await X();if(e)try{let t=yt(await e.get(I));this.metadataByPath.clear();for(let[e,n]of t)this.metadataByPath.set(e,n)}catch{this.metadataByPath.clear()}}async persistMetadata(){let e=await X();if(!e)return;let t={};for(let[e,n]of this.metadataByPath)t[e]=n;let n={version:1,byPath:t};try{await e.set(I,n)}catch{}}async ensureAuditLoaded(){if(this.auditLoaded)return;this.auditLoaded=!0;let e=await X();if(e)try{let t=await e.get(L);this.auditEntries=xt(t)}catch{this.auditEntries=[]}}async persistAuditTrail(){let e=await X();if(!e)return;let t={version:1,entries:this.auditEntries};try{await e.set(L,t)}catch{}}async resolveActiveWorkbookTag(){try{let e=await o();return e.workbookId?{workbookId:e.workbookId,workbookLabel:i(e),taggedAt:Date.now()}:null}catch{return null}}async setWorkbookTagForPath(e,t){await this.ensureMetadataLoaded();let n=await this.resolveActiveWorkbookTag()??t;n&&(this.metadataByPath.set(e,{workbookId:n.workbookId,workbookLabel:n.workbookLabel,taggedAt:Date.now()}),await this.persistMetadata())}async removeWorkbookTag(e){await this.ensureMetadataLoaded(),this.metadataByPath.delete(e)&&await this.persistMetadata()}async moveWorkbookTag(e,t){await this.ensureMetadataLoaded();let n=this.metadataByPath.get(e);this.metadataByPath.delete(e),await this.setWorkbookTagForPath(t,n),await this.persistMetadata()}async pruneStaleWorkbookTags(e){await this.ensureMetadataLoaded();let t=!1;for(let n of this.metadataByPath.keys())e.has(n)||(this.metadataByPath.delete(n),t=!0);t&&await this.persistMetadata()}async withWorkbookTags(e){return await this.ensureMetadataLoaded(),e.map(e=>{let t=this.metadataByPath.get(e.path);return t?{...e,workbookTag:t}:e})}async workspacePathExists(e,t){try{return await t.readFile(e),!0}catch(e){if(K(e))return!1;throw e}}async appendAuditEntry(e){await this.ensureAuditLoaded();let t=await this.resolveActiveWorkbookTag(),n={id:Y(),at:Date.now(),action:e.action,actor:e.context.actor,source:e.context.source,backend:e.backend};e.path!==void 0&&(n.path=e.path),e.fromPath!==void 0&&(n.fromPath=e.fromPath),e.toPath!==void 0&&(n.toPath=e.toPath),e.bytes!==void 0&&(n.bytes=e.bytes),t?.workbookId!==void 0&&(n.workbookId=t.workbookId),t?.workbookLabel!==void 0&&(n.workbookLabel=t.workbookLabel),this.auditEntries=[n,...this.auditEntries].slice(0,R),await this.persistAuditTrail()}withLocationKind(e,t){return e.map(e=>({...e,locationKind:t}))}async resolveSourceBackends(){let e=await this.getBackend();return{activeBackend:e,workspaceBackend:await this.getWorkspaceStorageBackend(e),nativeBackend:e.kind===`native-directory`?e:null}}async resolveMutationTarget(e){let{activeBackend:t,workspaceBackend:n,nativeBackend:r}=await this.resolveSourceBackends();if(e.requestedLocationKind===`workspace`)return{backend:n,locationKind:`workspace`};if(e.requestedLocationKind===`native-directory`){if(!r)throw Error(`Connected folder is not available.`);return{backend:r,locationKind:`native-directory`}}if(e.requestedLocationKind===`builtin-doc`)throw Error(`Built-in docs are read-only.`);if(e.path){let t=await this.workspacePathExists(e.path,n),i=r?await this.workspacePathExists(e.path,r):!1;if(t&&i)throw Error(`File '${e.path}' exists in both uploaded files and the connected folder. Select the file from Files and run the action there.`);if(t)return{backend:n,locationKind:`workspace`};if(i&&r)return{backend:r,locationKind:`native-directory`}}return e.defaultToWorkspace?{backend:n,locationKind:`workspace`}:t.kind===`native-directory`?{backend:t,locationKind:`native-directory`}:{backend:t,locationKind:`workspace`}}async readRawFile(e){let{activeBackend:t,workspaceBackend:n,nativeBackend:r}=await this.resolveSourceBackends(),i=st(e.path);if(e.requestedLocationKind===`workspace`)return{result:await n.readFile(e.path),locationKind:`workspace`,auditBackend:n.kind};if(e.requestedLocationKind===`native-directory`){if(!r)throw Error(`Connected folder is not available.`);return{result:await r.readFile(e.path),locationKind:`native-directory`,auditBackend:r.kind}}if(e.requestedLocationKind===`builtin-doc`){if(!i)throw Error(`File not found: ${e.path}`);return{result:i,locationKind:`builtin-doc`,auditBackend:t.kind}}try{return{result:await t.readFile(e.path),locationKind:t.kind===`native-directory`?`native-directory`:`workspace`,auditBackend:t.kind}}catch(r){if(!K(r))throw r;if(t!==n)try{return{result:await n.readFile(e.path),locationKind:`workspace`,auditBackend:n.kind}}catch(e){if(!K(e))throw e}if(i)return{result:i,locationKind:`builtin-doc`,auditBackend:t.kind};throw r}}isNativeDirectoryPickerSupported(){return typeof window>`u`?!1:B(window)}async connectNativeDirectory(e={}){if(typeof window>`u`||!B(window))throw Error(`Native directory picker is not supported in this environment.`);let t=await window.showDirectoryPicker();if(await Et(t)!==`granted`)throw Error(`Permission to the selected folder was not granted.`);let n=await this.getBackend();n.kind!==`native-directory`&&(this.workspaceStorageBackend=n,this.workspaceStorageBackendPromise=null),this.nativeHandle=t,await wt(t),this.replaceBackend(new O(t)),await this.appendAuditEntry({action:`connect_native`,backend:`native-directory`,context:e.audit??z})}async disconnectNativeDirectory(e={}){this.nativeHandle=null,await wt(null);let t=await this.getWorkspaceStorageBackend();this.replaceBackend(t),await this.appendAuditEntry({action:`disconnect_native`,backend:t.kind,context:e.audit??z})}async getBackendStatus(){let e=await this.getBackend(),t=this.isNativeDirectoryPickerSupported(),n={kind:e.kind,label:Dt(e.kind),nativeSupported:t,nativeConnected:e.kind===`native-directory`};return this.nativeHandle?.name!==void 0&&(n.nativeDirectoryName=this.nativeHandle.name),n}async listFiles(e={}){let{activeBackend:t,workspaceBackend:n,nativeBackend:r}=await this.resolveSourceBackends(),i=await n.listFiles(),a=await this.withWorkbookTags(i),o=this.withLocationKind(a,`workspace`),s=new Set(a.map(e=>e.path));await this.pruneStaleWorkbookTags(s);let c=r?this.withLocationKind(await r.listFiles(),`native-directory`):[],l=new Set([...o.map(e=>e.path),...c.map(e=>e.path)]),u=this.withLocationKind(ot(),`builtin-doc`).filter(e=>!l.has(e.path)),d=Q([...o,...c,...u]);return e.audit&&(await this.appendAuditEntry({action:`list`,backend:t.kind,context:e.audit}),H({reason:`audit`})),d}async getSnapshot(){let[e,t]=await Promise.all([this.getBackendStatus(),this.listFiles()]);return{backend:e,files:t,signature:t.map(e=>{let t=e.workbookTag?.workbookId??``;return`${e.path}:${e.size}:${e.modifiedAt}:${t}`}).join(`|`)}}async readFile(e,t={}){let n=v(e),r=await this.readRawFile({path:n,...J(t.locationKind)}),i=(r.locationKind===`workspace`&&r.result.sourceKind===`workspace`?await this.withWorkbookTags([r.result]):[r.result])[0],a={...r.result,locationKind:r.locationKind};i?.workbookTag!==void 0&&(a.workbookTag=i.workbookTag);let o=t.mode??`auto`,s=t.maxChars??2e4,c;if(o===`text`){if(a.text===void 0)throw Error(`File '${n}' is binary (${a.mimeType}). Read it with mode=\"base64\" instead.`);let e=p(a.text,s);c={...a,text:e.text,truncated:e.truncated},delete c.base64}else if(o===`base64`){let e=m(a.base64??d(l(a.text??``)),s);c={...a,base64:e.base64,truncated:e.truncated},delete c.text}else if(a.text!==void 0){let e=p(a.text,s);c={...a,text:e.text,truncated:e.truncated},delete c.base64}else{let e=m(a.base64??``,s);c={...a,base64:e.base64,truncated:e.truncated},delete c.text}return t.audit&&(await this.appendAuditEntry({action:`read`,backend:r.auditBackend,context:t.audit,path:n,bytes:c.size}),H({reason:`audit`})),c}async writeTextFile(e,t,n,r={}){let i=v(e),a=await this.resolveMutationTarget({...J(r.locationKind),defaultToWorkspace:!1,path:i});if(N(i)&&!await this.workspacePathExists(i,a.backend))throw Error(`'${i}' is a built-in doc and cannot be modified.`);let o=l(t);await a.backend.writeBytes(i,o,n??h(b(i),`text/plain`)),a.locationKind===`workspace`&&await this.setWorkbookTagForPath(i),await this.appendAuditEntry({action:`write`,backend:a.backend.kind,context:r.audit??z,path:i,bytes:o.byteLength}),H({reason:`write`})}async writeBase64File(e,t,n,r={}){let i=v(e),a=await this.resolveMutationTarget({...J(r.locationKind),defaultToWorkspace:!1,path:i});if(N(i)&&!await this.workspacePathExists(i,a.backend))throw Error(`'${i}' is a built-in doc and cannot be modified.`);let o=f(t);await a.backend.writeBytes(i,o,n??h(b(i))),a.locationKind===`workspace`&&await this.setWorkbookTagForPath(i),await this.appendAuditEntry({action:`write`,backend:a.backend.kind,context:r.audit??z,path:i,bytes:o.byteLength}),H({reason:`write`})}async deleteFile(e,t={}){let n=v(e),r=await this.resolveMutationTarget({...J(t.locationKind),defaultToWorkspace:!1,path:n});if(N(n)&&!await this.workspacePathExists(n,r.backend))throw Error(`'${n}' is a built-in doc and cannot be deleted.`);await r.backend.deleteFile(n),r.locationKind===`workspace`&&await this.removeWorkbookTag(n),await this.appendAuditEntry({action:`delete`,backend:r.backend.kind,context:t.audit??z,path:n}),H({reason:`delete`})}async renameFile(e,t,n={}){let r=v(e),i=v(t),a=await this.resolveMutationTarget({...J(n.locationKind),defaultToWorkspace:!1,path:r});if(N(r)&&!await this.workspacePathExists(r,a.backend))throw Error(`'${r}' is a built-in doc and cannot be renamed.`);if(N(i))throw Error(`'${i}' is reserved for a built-in doc.`);await a.backend.renameFile(r,i),a.locationKind===`workspace`&&await this.moveWorkbookTag(r,i),await this.appendAuditEntry({action:`rename`,backend:a.backend.kind,context:n.audit??z,fromPath:r,toPath:i}),H({reason:`rename`})}async importFiles(e,t={}){let n=await this.resolveMutationTarget({...J(t.locationKind),defaultToWorkspace:!0}),r=0,i=0;for(let t of e){let e=typeof t.webkitRelativePath==`string`?t.webkitRelativePath.trim():``,a=v(e.length>0?e:t.name);if(N(a)&&!await this.workspacePathExists(a,n.backend))throw Error(`'${a}' is reserved for a built-in doc.`);let o=new Uint8Array(await t.arrayBuffer());await n.backend.writeBytes(a,o,h(t.name,t.type)),n.locationKind===`workspace`&&await this.setWorkbookTagForPath(a),r+=1,i+=o.byteLength}return r>0&&(await this.appendAuditEntry({action:`import`,backend:n.backend.kind,context:t.audit??z,bytes:i}),H({reason:`import`})),r}async listAuditEntries(e=40){await this.ensureAuditLoaded();let t=Math.max(0,Math.min(e,R));return this.auditEntries.slice(0,t)}async clearAuditTrail(e={}){await this.ensureAuditLoaded(),this.auditEntries=[],await this.persistAuditTrail(),H({reason:`audit`})}async downloadFile(e,t={}){if(typeof document>`u`)throw Error(`Downloads are not available in this environment.`);let n=window.open(``,`_blank`);try{let r=v(e),i=(await this.readRawFile({path:r,...J(t.locationKind)})).result,a=i.base64?f(i.base64):l(i.text??``),o=lt(i.mimeType&&g(i.mimeType)?i.mimeType:h(i.name,i.mimeType)),s=new Blob([pt(a)],{type:o}),c=URL.createObjectURL(s);if(!mt(c,n)){let e=document.createElement(`a`);e.href=c,e.download=i.name,e.rel=`noopener`,e.style.display=`none`,document.body.appendChild(e),e.click(),e.remove()}setTimeout(()=>URL.revokeObjectURL(c),6e4)}catch(e){throw U(n),e}}async getContextSummary(e){return Lt({snapshot:await this.getSnapshot(),currentWorkbookId:e})}},zt=null;function Bt(){return zt||=new Rt,zt}export{v as a,d as c,lt as i,o as l,dt as n,ie as o,ut as r,f as s,Bt as t};