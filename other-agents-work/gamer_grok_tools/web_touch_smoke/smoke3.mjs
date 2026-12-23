// Dec 10: web build smoke on localhost as an emulated touch tablet (headless Chrome + CDP, no deps; Node 24 WebSocket).
// Loads web-export/index.html, collects console errors, taps past the intro, then taps on-screen controls; screenshots.
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
const URL_ = process.argv[2] || 'http://localhost:8061/index.html';
const OUT = process.argv[3] || '/workspace/college-hacker-game/godot_slice/renders/touch_controls/web';
mkdirSync(OUT, { recursive: true });
const port = 9341;
const chrome = spawn('google-chrome', ['--headless=new', `--remote-debugging-port=${port}`, '--user-data-dir=/tmp/gg_touch_chrome',
  '--no-first-run', '--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
  '--window-size=1280,800', '--autoplay-policy=no-user-gesture-required', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
let ws, id = 0; const pending = new Map(); const logs = [];
async function connect() {
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch(`http://127.0.0.1:${port}/json/list`); const j = await r.json(); const p = j.find(t => t.type === 'page'); if (p) return p.webSocketDebuggerUrl; } catch {}
    await sleep(500);
  }
  throw new Error('no chrome');
}
function send(method, params = {}) { return new Promise(res => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); }); }
async function shot(name) { const r = await send('Page.captureScreenshot', { format: 'png' }); if (r.result) { writeFileSync(`${OUT}/${name}`, Buffer.from(r.result.data, 'base64')); console.log('WEB_STILL', `${OUT}/${name}`); } }
async function touch(type, pts) { return send('Input.dispatchTouchEvent', { type, touchPoints: pts }); }
async function tap(x, y, ms = 120) { await touch('touchStart', [{ x, y, id: 1 }]); await sleep(ms); await touch('touchEnd', []); }
async function evalJS(expr) { const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true }); return r.result?.result?.value; }
try {
  ws = new WebSocket(await connect());
  await new Promise(r => ws.onopen = r);
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pending.has(d.id)) { pending.get(d.id)(d); pending.delete(d.id); }
    if (d.method === 'Runtime.consoleAPICalled') logs.push(`[${d.params.type}] ` + d.params.args.map(a => a.value ?? a.description ?? '').join(' '));
    if (d.method === 'Runtime.exceptionThrown') logs.push('[exception] ' + (d.params.exceptionDetails?.exception?.description || d.params.exceptionDetails?.text)); };
  await send('Runtime.enable'); await send('Page.enable');
  // a landscape tablet: 1280x800 CSS px, touch, mobile
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 800, deviceScaleFactor: 1, mobile: true, screenOrientation: { type: 'landscapePrimary', angle: 90 } });
  await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
  const t0 = Date.now();
  await send('Page.navigate', { url: URL_ });
  let started = false;
  for (let i = 0; i < 240; i++) {   // up to 8 min to fetch + start (the pck is big, swiftshader is slow)
    await sleep(2000);
    const st = await evalJS(`(() => { const s = document.getElementById('status'); if (!s) return 'started'; const n = document.getElementById('status-notice'); return (n && getComputedStyle(n).display === 'block') ? 'notice|' + n.innerText : 'loading'; })()`);
    if (st === 'started') { started = true; break; }
    if (st && st.startsWith('notice')) { console.log('WEB_NOTICE', st); break; }
  }
  console.log('WEB_STARTED', started, 'after', ((Date.now() - t0) / 1000).toFixed(0), 's');
  await sleep(5000); await shot('web3_01_intro.png');
  // taps at viewport (640,400) = canvas (640,360) -> 1920x1080 coords (960,540): the panels, not the choices
  for (let k = 0; k < 16; k++) { await tap(640, 400); await sleep(5000); if (k % 4 === 3) await shot(`web3_02_tap${k + 1}.png`); }
  // the 2 cutscene choices sit bottom-right; option 2 "Sit and meet him" ~ canvas (1060, 575) -> viewport (1060, 615)
  await tap(1060, 615); await sleep(6000); await shot('web3_03_choice.png');
  await tap(1060, 615); await sleep(10000); await shot('web3_04_game.png');
  for (let k = 0; k < 3; k++) { await tap(640, 400); await sleep(5000); }
  await sleep(5000); await shot('web3_05_game.png');
  console.log('WEB_TOUCH_AVAILABLE', await evalJS(`('ontouchstart' in window) + ' ' + navigator.maxTouchPoints`));
  // Menu pill top-right: canvas (1198,90) -> viewport (1198,130)
  await tap(1198, 130); await sleep(3000); await shot('web3_06_menu.png');
  await tap(640, 223); await sleep(3000); await shot('web3_07_resumed.png');
  // stick: canvas rest ~(222, 490) -> viewport (222, 530)
  await touch('touchStart', [{ x: 222, y: 530, id: 1 }]);
  for (let k = 0; k < 10; k++) { await touch('touchMove', [{ x: 222, y: 530 - k * 9, id: 1 }]); await sleep(80); }
  await sleep(1500); await shot('web3_08_stick.png');
  await touch('touchEnd', []);
  await sleep(3000);
  // look drag on the right side
  await touch('touchStart', [{ x: 800, y: 400, id: 2 }]);
  for (let k = 0; k < 8; k++) { await touch('touchMove', [{ x: 800 + k * 20, y: 400, id: 2 }]); await sleep(60); }
  await touch('touchEnd', []);
  await sleep(3000); await shot('web3_09_look.png');
  console.log('WEB_LOG_TAIL'); for (const l of logs.slice(-40)) console.log('  ', l);
  const errs = logs.filter(l => /error|exception/i.test(l) && !/WebGL: INVALID|GL_INVALID|deprecated/i.test(l));
  console.log('WEB_ERRORS', errs.length);
} catch (e) { console.log('WEB_SMOKE_FAIL', e.message); }
finally { try { ws?.close(); } catch {} chrome.kill('SIGTERM'); }
