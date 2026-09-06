import{n as e}from"./rolldown-runtime-Dd_uD5pT.js";import{t}from"./test-raw-markdown-glob-CjJeF-vm.js";import{t as n}from"./frontmatter-BejzHE7a.js";var r=`---\r
name: extending-pi\r
description: Plan and build Pi for Excel extensions safely: choose skill vs extension plugin vs connection, create flat SKILL.md skills, and handle API keys without asking users to paste secrets in chat.\r
compatibility: Pi for Excel runtime. Plugin = runtime extension module. Assumes access to extensions_manager and skills tools.\r
metadata:\r
  docs: docs/extensions.md\r
  related: docs/agent-skills-interop.md\r
---\r
\r
# Extending Pi (Pi for Excel)\r
\r
Use this skill when the user asks to extend Pi, add capabilities, or integrate an external API/tool.\r
\r
## Default behavior (non-negotiable)\r
\r
- Prefer solutions the assistant can set up and run itself.\r
- Never ask users to paste API keys/tokens/passwords in chat.\r
- Never create \`/set-key ...\` style commands that take secrets from the prompt input.\r
- Prefer first-class connection setup UX (\`/tools\` → Connections) for secret entry.\r
- For API-backed plugin implementation/testing, proactively recommend local bridge setup:\r
  - **Preferred:** Python bridge (best for API prototyping, payload transforms, quick debugging scripts).\r
  - **Fallback:** tmux bridge (assistant can still run \`curl\`, Node scripts, and CLI checks).\r
  - If neither is available, still scaffold the extension, but explicitly note reduced verification and offer setup help.\r
\r
When recommending bridge setup, read the relevant setup skill before giving commands:\r
- \`python-bridge\`\r
- \`tmux-bridge\`\r
\r
## 1) Choose the right extension surface\r
\r
| Goal | Build | Why |\r
|---|---|---|\r
| Teach Pi a workflow, process, or decision rubric | **Skill** | Lowest maintenance; mostly instruction logic |\r
| Add runtime behavior (slash command, tool, widget, event handling, storage/http) | **Extension plugin** | Requires executable code |\r
| Add secure credential/config setup for extension tools | **Extension connection** | First-class setup/status/preflight/error guidance |\r
| Save one-off user/workbook preferences | **instructions** tool | Not an extension |\r
\r
Heuristic: if instructions + existing tools are enough, build a **skill** first.\r
\r
---\r
\r
## 2) Skill authoring (adapted from \`skill-creator\`, flat profile)\r
\r
For this repo, default to **flat skills**: one \`skills/<name>/SKILL.md\` file.\r
Only add extra folders if clearly needed.\r
\r
### Core principles\r
\r
- **Conciseness:** only include domain-specific guidance the model cannot infer reliably.\r
- **Activation quality:** trigger matching comes from frontmatter \`description\`; make it precise.\r
- **Context over directives:** explain why an approach works, not just rigid commands.\r
- **Progressive disclosure (lightweight):** keep SKILL.md focused; avoid dumping long reference text.\r
\r
### Required format and naming\r
\r
- Required frontmatter: \`name\`, \`description\`\r
- Directory name must equal \`name\`\r
- Name rules:\r
  - 1-64 chars\r
  - lowercase letters, digits, hyphens\r
  - no leading/trailing/consecutive hyphens\r
\r
### Workflow\r
\r
1. Capture 2-4 concrete user prompts the skill should handle.\r
2. Create \`skills/<name>/SKILL.md\`.\r
3. Write frontmatter:\r
\r
\`\`\`yaml\r
---\r
name: my-skill\r
description: What it does + when to use it.\r
compatibility: Optional constraints.\r
---\r
\`\`\`\r
\r
4. Write body with:\r
   - purpose and boundaries\r
   - mapping to relevant tools/integrations\r
   - step-by-step workflow\r
   - guardrails/pitfalls\r
5. Install/update via \`skills\` tool (\`install\`/\`uninstall\`) when available; otherwise use \`/extensions\` → Skills.\r
6. Validate with \`skills\` tool:\r
   - \`action="list"\`\r
   - \`action="read"\` for the new skill.\r
\r
---\r
\r
## 3) Extension plugin workflow\r
\r
Use when the user needs new executable behavior.\r
\r
1. Build a single-file ES module with \`activate(api)\`.\r
2. Register only required surfaces (\`registerCommand\`, \`registerTool\`, widget, etc.).\r
3. Keep capabilities least-privilege.\r
4. Install from chat using \`extensions_manager\` (\`install_code\`, \`set_enabled\`, \`reload\`, \`uninstall\`).\r
5. Validate by invoking the new command/tool end-to-end.\r
\r
Minimal skeleton:\r
\r
\`\`\`ts\r
export function activate(api) {\r
  api.registerCommand("hello_ext", {\r
    description: "Example command",\r
    handler: () => api.toast("Hello from extension"),\r
  });\r
\r
  return () => {\r
    api.widget.dismiss();\r
    api.overlay.dismiss();\r
  };\r
}\r
\`\`\`\r
\r
---\r
\r
## 4) API keys/secrets: secure-by-default pattern\r
\r
### Tier 1 (default): host-injected auth via \`http.fetch(..., { connection })\`\r
\r
For API-backed extension tools:\r
\r
1. Register a connection in \`activate(api)\`.\r
2. Add \`httpAuth\` on the connection definition with a strict \`allowedHosts\` list.\r
3. Mark tools with \`requiresConnection\`.\r
4. Direct user to \`/tools\` → Connections for secret entry.\r
5. Call \`api.http.fetch(url, { connection: "<id>" })\`.\r
\r
Connection registration template:\r
\r
\`\`\`ts\r
api.connections.register({\r
  id: "acme",\r
  title: "Acme API",\r
  capability: "query Acme records",\r
  authKind: "api_key",\r
  secretFields: [{ id: "apiKey", label: "API key", required: true, maskInUi: true }],\r
  httpAuth: {\r
    placement: "header",\r
    headerName: "Authorization",\r
    valueTemplate: "Bearer {apiKey}",\r
    allowedHosts: ["api.acme.com"],\r
  },\r
  setupHint: "Open /tools → Connections → Extension connections",\r
});\r
\`\`\`\r
\r
Tool call template:\r
\r
\`\`\`ts\r
const response = await api.http.fetch("https://api.acme.com/v1/search?q=...", {\r
  method: "GET",\r
  connection: "acme",\r
});\r
\`\`\`\r
\r
### Tier 2 (escape hatch): \`connections.getSecrets\`\r
\r
Only when Tier 1 cannot support the integration (SDK bootstrap, custom request signing, etc.):\r
\r
\`\`\`ts\r
const secrets = await api.connections.getSecrets("acme");\r
\`\`\`\r
\r
Guardrails:\r
- Requires \`connections.secrets.read\` capability.\r
- Never echo/log secrets.\r
- Still keep user secret entry in \`/tools\` → Connections.\r
\r
### Forbidden patterns\r
\r
- \`/set-key ...\` slash commands\r
- "Paste your API key in chat"\r
- Logging/echoing secrets in tool output/errors\r
\r
---\r
\r
## 5) Standard reusable “secure connection bundle”\r
\r
When generating API-backed extension code, use \`docs/extensions-secure-connection-bundle.md\` as the default scaffold.\r
\r
Default scaffold requirements:\r
- connection definition + \`httpAuth\`\r
- strict \`allowedHosts\`\r
- tool \`requiresConnection\`\r
- host-injected auth path first\r
- no-chat-secret policy in comments/docs\r
\r
## References\r
\r
- \`docs/extensions.md\`\r
- \`docs/extensions-secure-connection-bundle.md\`\r
- \`docs/agent-skills-interop.md\`\r
- skill: \`skill-creator\`\r
`,i=`---\r
name: mcp-gateway\r
description: Discover and call tools from configured MCP servers. Use when external capabilities are needed beyond built-in workbook tools.\r
compatibility: Requires Pi for Excel integration "mcp_tools" to be enabled and at least one MCP server configured.\r
metadata:\r
  integration-id: mcp_tools\r
  tool-name: mcp\r
  docs: docs/agent-skills-interop.md\r
---\r
\r
# MCP Gateway\r
\r
This repository exposes MCP access as a built-in **integration** in the Excel add-in.\r
\r
## Mapping\r
\r
- Agent Skill name: \`mcp-gateway\`\r
- Excel integration ID: \`mcp_tools\`\r
- Tool name: \`mcp\`\r
\r
## Usage notes\r
\r
- Prefer listing/describing tools before invocation.\r
- Clearly report which server and tool were used.\r
- Treat MCP servers as external, potentially high-impact systems.\r
\r
## Excel-specific setup\r
\r
1. Open \`/tools\` (or \`/extensions\` → Connections tab).\r
2. Enable external tools.\r
3. Add one or more MCP servers.\r
4. Enable **MCP Gateway** for session and/or workbook scope.\r
`,a=`---\r
name: python-bridge\r
description: Native Python execution via the local Python bridge. Use when the user asks about running Python locally, setting up the Python bridge, LibreOffice conversion, or troubleshooting Python connectivity.\r
compatibility: Python tools always work via in-browser Pyodide. The native bridge is optional and requires a local bridge process running on the user's machine.\r
metadata:\r
  tool-name: python_run\r
  docs: docs/python-bridge-contract.md\r
---\r
\r
# Python Bridge\r
\r
The Python bridge gives Pi access to native Python on the user's machine. It is an opt-in capability that upgrades the default in-browser Pyodide runtime.\r
\r
## Pyodide (default) vs Native bridge\r
\r
| | Pyodide (default) | Native bridge |\r
|---|---|---|\r
| Setup | None — works out of the box | Requires local bridge process |\r
| Packages | Pure-Python only (numpy, pandas, scipy via micropip) | Full ecosystem (C extensions, ML libs, etc.) |\r
| Filesystem | No local filesystem access | Full local filesystem |\r
| LibreOffice | Not available | Available (\`libreoffice_convert\` tool) |\r
| Long scripts | WebAssembly limits | No limits |\r
\r
**Prefer Pyodide unless the task requires native-only capabilities.**\r
\r
## How to set it up\r
\r
### 1. Start the bridge\r
\r
\`\`\`bash\r
npx pi-for-excel-python-bridge\r
\`\`\`\r
\r
This defaults to **real execution mode** on \`https://localhost:3340\`.\r
\r
Options:\r
- \`--install-missing\` — auto-install Python/LibreOffice via Homebrew (macOS)\r
- \`PYTHON_BRIDGE_MODE=stub\` — safe simulated mode\r
- \`PYTHON_BRIDGE_TOKEN=your-secret\` — require auth token\r
- \`PYTHON_BRIDGE_PYTHON_BIN=python3.12\` — specify Python binary\r
\r
Requirements:\r
- \`python3\` must be on \`PATH\` (or set \`PYTHON_BRIDGE_PYTHON_BIN\`)\r
- LibreOffice (\`soffice\`) is optional — only needed for \`libreoffice_convert\`\r
\r
### 2. Configure in Pi (optional)\r
\r
The default URL (\`https://localhost:3340\`) works automatically. Override if needed:\r
\r
\`\`\`\r
/experimental python-bridge-url <url>\r
/experimental python-bridge-token <token>\r
\`\`\`\r
\r
Or use: \`/extensions\` → **Connections** → **Python bridge**\r
\r
### 3. First execution\r
\r
The first time Python runs through the native bridge, Pi will ask for explicit user confirmation (one-time per bridge URL).\r
\r
## Tools\r
\r
- **python_run** — execute a Python snippet, inspect stdout/stderr/result\r
- **python_transform_range** — read Excel range → run Python → write result back (single tool call)\r
- **libreoffice_convert** — convert files between formats (xlsx ↔ csv ↔ pdf) — bridge-only\r
\r
## When the bridge is not running\r
\r
\`python_run\` and \`python_transform_range\` fall back to Pyodide automatically. Only \`libreoffice_convert\` strictly requires the bridge.\r
\r
## Security\r
\r
- Loopback-only (localhost)\r
- Origin allowlist\r
- Optional bearer token auth\r
- Python runs with \`-I\` isolation flag\r
- Code/input/output size limits\r
- Timeout enforcement\r
\r
## Troubleshooting\r
\r
- **Falls back to Pyodide unexpectedly** — the bridge process isn't running. Start it with \`npx pi-for-excel-python-bridge\`.\r
- **Import errors on Pyodide** — the package likely has C extensions. Set up the native bridge.\r
- **LibreOffice convert fails** — ensure \`soffice\` is on PATH. Install with \`brew install --cask libreoffice\` (macOS).\r
- **CORS/cert errors** — visit \`https://localhost:3340\` in your browser and accept the certificate.\r
`,o=`---\r
name: tmux-bridge\r
description: Local terminal access via the tmux bridge. Use when the user asks about running shell commands, setting up the tmux bridge, or troubleshooting terminal connectivity.\r
compatibility: Requires a local tmux bridge process running on the user's machine.\r
metadata:\r
  tool-name: tmux\r
  docs: docs/tmux-bridge-contract.md\r
---\r
\r
# Tmux Bridge\r
\r
The tmux bridge gives Pi access to a real local terminal on the user's machine. The \`tmux\` tool is always registered — it just needs the bridge process running locally to work.\r
\r
## What it does\r
\r
When the bridge is running, the \`tmux\` tool can:\r
- **list_sessions** — see active tmux sessions\r
- **create_session** — start a new shell session (optionally in a specific directory)\r
- **send_keys** — type commands into a session\r
- **capture_pane** — read terminal output\r
- **send_and_capture** — send a command and wait for output in one call\r
- **kill_session** — close a session\r
\r
## Running \`pi\` (or other local CLIs) via tmux\r
\r
The tmux pane is a normal local shell. If \`pi\` is installed, you can invoke it directly with \`send_keys\`/\`send_and_capture\` text like any other command.\r
\r
Recommended flow:\r
1. \`list_sessions\` then \`create_session\` (or reuse an existing session)\r
2. Optional one-time check: \`command -v pi\`\r
3. Send the \`pi ...\` command\r
4. Monitor output with \`capture_pane\`\r
\r
For long-running jobs, avoid rapid repeated captures. Prefer:\r
- \`capture_pane\` with \`wait_ms\` (for example 15000-30000), or\r
- \`send_and_capture\` with \`wait_for\` + \`timeout_ms\` when you know a completion pattern.\r
\r
## How to set it up\r
\r
### 1. Start the bridge\r
\r
The bridge is a local HTTPS server. Run it from a terminal:\r
\r
\`\`\`bash\r
npx pi-for-excel-tmux-bridge\r
\`\`\`\r
\r
This defaults to **real tmux mode** on \`https://localhost:3341\`.\r
\r
Options:\r
- \`--install-missing\` — auto-install tmux via Homebrew (macOS)\r
- \`TMUX_BRIDGE_MODE=stub\` — safe simulated mode (no real shell execution)\r
- \`TMUX_BRIDGE_TOKEN=your-secret\` — require auth token\r
\r
### 2. Configure in Pi (usually not needed)\r
\r
The default bridge URL (\`https://localhost:3341\`) works automatically — no configuration required. If you need a custom URL or auth token:\r
\r
\`\`\`\r
/experimental tmux-bridge-url <url>\r
/experimental tmux-bridge-token <token>\r
/experimental tmux-status\r
\`\`\`\r
\r
### 3. Accept the local HTTPS certificate\r
\r
The bridge uses a self-signed cert. You may need to visit \`https://localhost:3341\` in your browser once and accept it.\r
\r
## When the bridge is not running\r
\r
The \`tmux\` tool stays registered but returns an error if the bridge is unreachable. Python tools (\`python_run\`, \`python_transform_range\`) still work via the in-browser Pyodide fallback — tmux is the only tool that strictly requires its bridge.\r
\r
## Security\r
\r
- Loopback-only (localhost)\r
- Origin allowlist\r
- Optional bearer token auth\r
- Session names and key tokens are validated\r
- No shell interpolation (argv-based tmux calls)\r
\r
## Troubleshooting\r
\r
- **"bridge URL is unavailable"** — the bridge process isn't running. Start it with \`npx pi-for-excel-tmux-bridge\`.\r
- **"timed out"** — the bridge is running but the command took too long. Default timeout is 15s; use \`timeout_ms\` for longer operations.\r
- **CORS/cert errors** — visit the bridge URL directly in your browser and accept the certificate.\r
`,s=`---\r
name: web-search\r
description: Search the public web for up-to-date facts. Works out of the box with Jina (default, no API key needed); optionally Serper, Tavily, or Brave Search. Use when workbook context is insufficient and fresh external references are needed.\r
compatibility: Requires Pi for Excel integration "web_search" to be enabled. Works immediately with Jina (default); Serper/Tavily/Brave require an API key.\r
metadata:\r
  integration-id: web_search\r
  tool-name: web_search\r
  docs: docs/agent-skills-interop.md\r
---\r
\r
# Web Search\r
\r
This repository exposes web search as a built-in **integration** in the Excel add-in.\r
\r
## Mapping\r
\r
- Agent Skill name: \`web-search\`\r
- Excel integration ID: \`web_search\`\r
- Tools: \`web_search\`, \`fetch_page\`\r
\r
## Providers\r
\r
| Provider | API key | Notes |\r
|---|---|---|\r
| **Jina** (default) | Optional (for higher limits) | Works out of the box — no signup needed |\r
| Serper.dev | Required | Google SERP API, free tier available |\r
| Tavily | Required | AI-native search, free monthly credits |\r
| Brave Search | Required | Direct Brave Search API |\r
\r
If a keyed provider fails (auth/rate-limit/server error), search automatically retries with Jina and surfaces a warning.\r
\r
## Usage notes\r
\r
- Prefer workbook data first.\r
- Use web search only when external facts are required.\r
- Cite sources from tool results (\`[1]\`, \`[2]\`, ...).\r
\r
## Excel-specific setup\r
\r
1. Open \`/tools\` (or \`/extensions\` → Connections tab).\r
2. Enable external tools.\r
3. Enable **Web Search** for session and/or workbook scope.\r
4. (Optional) Choose a different provider and set its API key — Jina works by default with no configuration.\r
`,c=e({buildAgentSkillPromptEntries:()=>b,getAgentSkillByName:()=>y,getAgentSkillPromptEntries:()=>x,listAgentSkills:()=>v,mergeAgentSkillDefinitions:()=>_});function l(e){let t=e.replaceAll(`\\`,`/`);if(t.startsWith(`./`))return t.slice(2);let n=t;for(;n.startsWith(`../`);)n=n.slice(3);return n}function u(e){if(!e.startsWith(`skills/`))return!1;let t=e.split(`/`);return t.length===3&&t[2]===`SKILL.md`}function d(){try{return Object.assign({"../../skills/extending-pi/SKILL.md":r,"../../skills/mcp-gateway/SKILL.md":i,"../../skills/python-bridge/SKILL.md":a,"../../skills/tmux-bridge/SKILL.md":o,"../../skills/web-search/SKILL.md":s})}catch{return t(`../../skills/*/SKILL.md`,import.meta.url)}}function f(){return Object.entries(d()).map(([e,t])=>({location:l(e),markdown:t})).filter(e=>u(e.location)).sort((e,t)=>e.location.localeCompare(t.location))}var p=f();function m(e){return{name:e.frontmatter.name,description:e.frontmatter.description,...e.frontmatter.compatibility===void 0?{}:{compatibility:e.frontmatter.compatibility},location:e.location,sourceKind:e.sourceKind,markdown:e.markdown,body:e.body}}function h(){let e=[];for(let t of p){let r=n(t.markdown);if(!r){console.warn(`[skills] Invalid SKILL.md frontmatter: ${t.location}`);continue}e.push(m({location:t.location,markdown:t.markdown,frontmatter:r.frontmatter,sourceKind:`bundled`,body:r.body}))}return e.sort((e,t)=>e.name.localeCompare(t.name)),e}var g=h();function _(e,t){let n=new Map;for(let t of e)n.set(t.name.toLowerCase(),t);for(let e of t){let t=e.name.toLowerCase();n.has(t)||n.set(t,e)}return Array.from(n.values()).sort((e,t)=>e.name.localeCompare(t.name))}function v(){return[...g]}function y(e){let t=e.trim().toLowerCase();return t.length===0?null:g.find(e=>e.name.toLowerCase()===t)??null}function b(e){return e.map(e=>({name:e.name,description:e.description,location:e.location}))}function x(){return b(g)}export{_ as i,c as n,v as r,b as t};