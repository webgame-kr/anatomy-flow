// STEP 05-B: 헤드리스 Edge를 DevTools 프로토콜로 움직여 화면을 찍고 성능 값을 읽는다 (개발 도구)
// 사용: node tools/validation/cdp-shot.mjs <jobs.json> <out_dir>
//   jobs.json = [{ "name": "atlas-front", "url": "http://localhost:8771/explorer.html?...", "width": 1440, "height": 900,
//                  "wait_ms": 1500, "eval": "JS 식(선택)", "measure_ms": 0 }]
// - 페이지가 document.body.dataset.ready === '1'이 될 때까지 기다린다(최대 120초). 지연 로딩·Draco 디코딩이 끝난 뒤 찍는다.
// - measure_ms > 0 이면 그 시간 동안 requestAnimationFrame 간격을 재서 FPS·프레임 시간을 돌려준다.
//   주의: 헤드리스 Edge는 SwiftShader(소프트웨어 WebGL)로 그린다 → FPS는 이 PC의 소프트웨어 렌더링 값이며 GPU·모바일 성능이 아니다.
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';

const [jobsPath, outDir] = process.argv.slice(2);
const jobs = JSON.parse(readFileSync(jobsPath, 'utf8'));
mkdirSync(outDir, { recursive: true });
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const port = 9300 + Math.floor(Math.random() * 400);
const profile = join(tmpdir(), `nf-cdp-${port}`);
const gpu = process.env.NF_GPU === '1';
const args = [`--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--headless=new', '--hide-scrollbars', '--no-first-run',
  '--disable-extensions', '--window-size=1440,900', ...(gpu ? ['--enable-gpu', '--ignore-gpu-blocklist'] : ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'])];
const edge = spawn(EDGE, args, { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function target() {
  for (let i = 0; i < 60; i += 1) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      const page = list.find((t) => t.type === 'page');
      if (page) return page.webSocketDebuggerUrl;
    } catch (_) { /* 시작 중 */ }
    await sleep(250);
  }
  throw new Error('Edge DevTools에 연결하지 못했습니다');
}

const ws = new WebSocket(await target());
await new Promise((r) => ws.addEventListener('open', r, { once: true }));
let seq = 0;
const pending = new Map();
ws.addEventListener('message', (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  // STEP 05-C: 콘솔 오류·잡히지 않은 예외를 작업별로 모은다
  if (m.method === 'Runtime.exceptionThrown') errors.push('exception: ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text || '').slice(0, 300));
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push('console.error: ' + m.params.args.map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300));
  if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push('log: ' + (m.params.entry.text || '').slice(0, 200) + ' ' + (m.params.entry.url || ''));
});
let errors = [];
const send = (method, params = {}) => new Promise((resolve) => { seq += 1; pending.set(seq, resolve); ws.send(JSON.stringify({ id: seq, method, params })); });
const evaluate = async (expr) => {
  const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.result && r.result.exceptionDetails) return { error: r.result.exceptionDetails.text + ' ' + JSON.stringify(r.result.exceptionDetails.exception?.description || '') };
  return r.result && r.result.result ? r.result.result.value : null;
};
await send('Page.enable');
await send('Runtime.enable');
await send('Log.enable');
const results = [];
for (const job of jobs) {
  const w = job.width || 1440;
  const h = job.height || 900;
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: job.dpr || 1, mobile: !!job.mobile });
  errors = [];
  const t0 = Date.now();
  await send('Page.navigate', { url: job.url });
  let ready = false;
  for (let i = 0; i < 480; i += 1) {
    await sleep(250);
    const v = await evaluate(job.ready_expr || "document.body && document.body.dataset.ready === '1'");
    if (v === true) { ready = true; break; }
  }
  const loadMs = Date.now() - t0;
  await sleep(job.wait_ms ?? 1500);
  let evalResult = null;
  if (job.eval) evalResult = await evaluate(job.eval);
  if (job.eval) await sleep(job.after_eval_ms ?? 1200);
  let perf = null;
  if (job.measure_ms) {
    perf = await evaluate(`new Promise((res) => { const ts = []; const end = performance.now() + ${job.measure_ms};
      function f(t) { ts.push(t); if (t < end) requestAnimationFrame(f); else { const d = ts.slice(1).map((x, i) => x - ts[i]).sort((a, b) => a - b);
        const avg = d.reduce((a, b) => a + b, 0) / d.length; const e = window.__nfx; const info = e.viewport.renderer.info;
        res({ frames: d.length, fps: +(1000 / avg).toFixed(1), frame_ms_avg: +avg.toFixed(1), frame_ms_p95: +d[Math.floor(d.length * 0.95)].toFixed(1),
          draw_calls: info.render.calls, triangles: info.render.triangles, geometries: info.memory.geometries, textures: info.memory.textures,
          registry: e.registry.size, assets_loaded: e.manager.scene.assets.filter((a) => e.registry.has(a.asset_id)).length,
          bytes_loaded: e.manager.scene.assets.filter((a) => e.registry.has(a.asset_id)).reduce((s, a) => s + (a.bytes || 0), 0) }); } }
      requestAnimationFrame(f); })`);
  }
  const shot = await send('Page.captureScreenshot', { format: 'png' });
  const file = join(outDir, `${job.name}.png`);
  if (shot.result && shot.result.data) writeFileSync(file, Buffer.from(shot.result.data, 'base64'));
  const log = await evaluate("[...document.querySelectorAll('#log li')].slice(0, 6).map((l) => l.textContent)");
  results.push({ name: job.name, url: job.url, ready, load_ms: loadMs, eval: evalResult, perf, log, errors: [...errors], file });
  console.log(`${job.name}: ready=${ready} ${loadMs}ms errors=${errors.length} ${perf ? JSON.stringify(perf) : ''}`);
}
writeFileSync(join(outDir, 'results.json'), JSON.stringify({ renderer: gpu ? 'headless Edge (GPU 요청)' : 'headless Edge SwiftShader (소프트웨어 WebGL)', results }, null, 1));
ws.close();
edge.kill();
await sleep(500);
try { rmSync(profile, { recursive: true, force: true }); } catch (_) { /* 잠금 */ }
process.exit(0);
