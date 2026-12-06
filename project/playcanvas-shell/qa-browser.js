const fs = require('fs');
const path = require('path');

const port = Number(process.argv[2] || 9333);
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'output', 'teahouse-art-v1', 'qa');
const pageUrl = 'http://127.0.0.1:8124/playcanvas-shell/index.html';
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function main() {
  const tabs = await fetch(`http://127.0.0.1:${port}/json/list`).then((r) => r.json());
  const tab = tabs.find((item) => item.type === 'page');
  if (!tab) throw new Error('No debuggable page found');
  const ws = new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    ws.onopen = resolve;
    ws.onerror = reject;
  });

  let id = 0;
  const pending = new Map();
  const consoleMessages = [];
  const exceptions = [];
  ws.onmessage = (event) => {
    const message = JSON.parse(event.data);
    if (message.id && pending.has(message.id)) {
      const { resolve, reject } = pending.get(message.id);
      pending.delete(message.id);
      if (message.error) reject(new Error(message.error.message));
      else resolve(message.result);
      return;
    }
    if (message.method === 'Runtime.consoleAPICalled') {
      const text = message.params.args.map((arg) => arg.value ?? arg.description ?? '').join(' ');
      consoleMessages.push({ type: message.params.type, text });
    }
    if (message.method === 'Runtime.exceptionThrown') {
      exceptions.push(message.params.exceptionDetails.text + ' ' + (message.params.exceptionDetails.exception?.description || ''));
    }
  };
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const callId = ++id;
    pending.set(callId, { resolve, reject });
    ws.send(JSON.stringify({ id: callId, method, params }));
  });
  const evaluate = async (expression) => {
    const result = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (result.exceptionDetails) throw new Error(result.exceptionDetails.text);
    return result.result.value;
  };

  await send('Runtime.enable');
  await send('Page.enable');
  await send('Page.navigate', { url: pageUrl });

  let ready = false;
  for (let i = 0; i < 90; i++) {
    await sleep(1000);
    ready = await evaluate("Boolean(window.teahouse && document.getElementById('status').classList.contains('ok'))").catch(() => false);
    if (ready) break;
  }
  if (!ready) {
    const status = await evaluate("document.getElementById('status')?.textContent || ''").catch(() => '');
    throw new Error(`Scene did not become ready: ${status}`);
  }
  await sleep(1200);

  async function screenshot(name) {
    const shot = await send('Page.captureScreenshot', { format: 'png', fromSurface: true });
    fs.writeFileSync(path.join(out, name), Buffer.from(shot.data, 'base64'));
  }
  await screenshot('browser-entrance.png');

  const beforeMove = await evaluate('window.teahouse.camera.getPosition().toArray()');
  await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', code: 'KeyW', key: 'w', windowsVirtualKeyCode: 87 });
  await sleep(700);
  await send('Input.dispatchKeyEvent', { type: 'keyUp', code: 'KeyW', key: 'w', windowsVirtualKeyCode: 87 });
  const afterMove = await evaluate('window.teahouse.camera.getPosition().toArray()');
  await evaluate('window.teahouse.teleport(0.06, 1.15, -10, -15)');
  await sleep(500);
  const hotspotVisible = await evaluate("document.getElementById('hotspot').style.display === 'block'");
  await screenshot('browser-table.png');
  if (hotspotVisible) {
    await evaluate("document.getElementById('hotspot').click()");
    await sleep(400);
  }
  const panelShown = await evaluate("document.getElementById('menu-panel').classList.contains('show')");
  await screenshot('browser-menu.png');
  if (panelShown) {
    await evaluate("document.getElementById('menu-return').click()");
    await sleep(250);
  }
  const panelClosed = await evaluate("!document.getElementById('menu-panel').classList.contains('show')");
  const report = {
    ready,
    status: await evaluate("document.getElementById('status').textContent"),
    stats: await evaluate("document.getElementById('stats').textContent"),
    cameraBefore: beforeMove,
    cameraAfter: afterMove,
    moved: Math.hypot(afterMove[0] - beforeMove[0], afterMove[2] - beforeMove[2]) > 0.2,
    hotspotVisible,
    panelShown,
    panelClosed,
    consoleErrors: consoleMessages.filter((m) => m.type === 'error'),
    consoleWarnings: consoleMessages.filter((m) => m.type === 'warning').slice(0, 8),
    exceptions,
  };
  fs.writeFileSync(path.join(out, 'browser-report.json'), JSON.stringify(report, null, 2), 'utf8');
  console.log(JSON.stringify(report, null, 2));
  ws.close();
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
