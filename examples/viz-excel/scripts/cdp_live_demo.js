/* 用 CDP 驱动本地 Edge 打开 live 测试页，读取一键演示真实结果 */
const http = require("http");

const CDP_PORT = 9222;
const TEST_URL = "http://127.0.0.1:3141/_test_p20_live.html";

function httpGet(path) {
  return new Promise((resolve, reject) => {
    http.get({ host: "127.0.0.1", port: CDP_PORT, path }, res => {
      let b = "";
      res.on("data", c => b += c);
      res.on("end", () => resolve(b));
    }).on("error", reject);
  });
}

async function main() {
  // 1. 新建 target 打开测试页
  const created = JSON.parse(await httpGet("/json/new?" + encodeURIComponent(TEST_URL)));
  console.log("已创建 target:", created.id, created.url);
  const wsUrl = created.webSocketDebuggerUrl;

  const ws = new WebSocket(wsUrl);
  let msgId = 0;
  const pending = new Map();
  const send = (method, params) => new Promise((res, rej) => {
    const id = ++msgId;
    pending.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method, params }));
  });

  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) {
      const { res, rej } = pending.get(m.id);
      pending.delete(m.id);
      m.error ? rej(new Error(m.error.message)) : res(m.result);
    }
  };
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

  // 2. 启用 Runtime，等待页面加载 + 自动脚本执行
  await send("Runtime.enable", {});
  await send("Page.enable", {});
  // 等待 __LIVE_RESULT 出现（最多 15s）
  let result = null;
  for (let i = 0; i < 30; i++) {
    await new Promise(r => setTimeout(r, 500));
    const r = await send("Runtime.evaluate", {
      expression: "window.__LIVE_RESULT || null",
      returnByValue: true,
    });
    if (r.result && r.result.value) { result = r.result.value; break; }
  }
  // 再取 status 栏与 console 日志
  const st = await send("Runtime.evaluate", {
    expression: `(function(){ var s=document.getElementById('status'); return s ? s.textContent+'|'+s.className : 'no-status'; })()`,
    returnByValue: true,
  });
  console.log("=== 一键演示真实结果 ===");
  console.log(JSON.stringify(result, null, 2));
  console.log("=== 最终 status ===", st.result && st.result.value);

  ws.close();
  process.exit(0);
}
main().catch(e => { console.error("CDP 驱动失败:", e.message); process.exit(1); });
