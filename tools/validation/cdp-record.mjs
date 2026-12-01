// STEP 06-B: 헤드리스 Edge 화면을 실제 속도로 녹화한다 (개발 도구)
// 사용: node tools/validation/cdp-record.mjs <url> <out.mp4> "<JS 식: 끝나면 Promise가 풀린다>" [너비] [높이]
// - Page.startScreencast 프레임을 시각과 함께 저장하고 ffmpeg로 묶는다. 프레임 수는 이 PC의 헤드리스 값이며 모바일 성능이 아니다.
import { spawn, spawnSync } from 'node:child_process';
import { mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';

const [url, out, expr, W = '1280', H = '720'] = process.argv.slice(2);
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const port = 9700 + Math.floor(Math.random() * 200);
const profile = join(tmpdir(), `nf-rec-${port}`);
const frames = join(tmpdir(), `nf-frames-${port}`);
mkdirSync(frames, { recursive: true });
mkdirSync(dirname(out), { recursive: true });
const edge = spawn(EDGE, [`--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--headless=new', '--hide-scrollbars', '--no-first-run', '--disable-extensions',
  `--window-size=${Number(W) + 40},${Number(H) + 160}`, '--enable-gpu', '--ignore-gpu-blocklist'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let wsUrl = null;
for (let i = 0; i < 60 && !wsUrl; i += 1) {
  try { wsUrl = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find((t) => t.type === 'page')?.webSocketDebuggerUrl; } catch (_) { /* 시작 중 */ }
  if (!wsUrl) await sleep(250);
}
const ws = new WebSocket(wsUrl);
await new Promise((r) => ws.addEventListener('open', r, { once: true }));
let seq = 0;
const pending = new Map();
const list = [];
const errors = [];
const send = (method, params = {}) => new Promise((resolve) => { seq += 1; pending.set(seq, resolve); ws.send(JSON.stringify({ id: seq, method, params })); });
ws.addEventListener('message', (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') errors.push((m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text || '').slice(0, 900));
  if (m.method === 'Page.screencastFrame') {
    const f = join(frames, `f${String(list.length).padStart(6, '0')}.jpg`);
    writeFileSync(f, Buffer.from(m.params.data, 'base64'));
    list.push([f, m.params.metadata.timestamp]);
    send('Page.screencastFrameAck', { sessionId: m.params.sessionId });
  }
});
await send('Page.enable');
await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: Number(W), height: Number(H), deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url });
for (let i = 0; i < 240; i += 1) {
  await sleep(250);
  const r = await send('Runtime.evaluate', { expression: '!!window.__play && window.__play.game.state === "ready"', returnByValue: true });
  if (r.result?.result?.value) break;
}
await sleep(600);
await send('Page.startScreencast', { format: 'jpeg', quality: 82, maxWidth: Number(W), maxHeight: Number(H), everyNthFrame: 1 });
const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
await send('Page.stopScreencast');
await sleep(300);
ws.close();
edge.kill();
const lines = [];
for (let i = 0; i < list.length; i += 1) {
  const d = i + 1 < list.length ? Math.max(0.005, list[i + 1][1] - list[i][1]) : 0.5;
  lines.push(`file '${list[i][0].replace(/\\/g, '/')}'`, `duration ${d.toFixed(4)}`);
}
const concat = join(frames, 'list.txt');
writeFileSync(concat, lines.join('\n'));
const ff = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', concat, '-vf', 'fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2', '-c:v', 'libx264', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { encoding: 'utf8' });
const sec = list.length ? list[list.length - 1][1] - list[0][1] : 0;
console.log(JSON.stringify({ frames: list.length, seconds: +sec.toFixed(1), fps_capture: +(list.length / Math.max(sec, 0.1)).toFixed(1), result: r.result?.result?.value ?? r.result, errors, ffmpeg: ff.stderr || 'ok' }));
await sleep(400);
for (const d of [profile, frames]) { try { rmSync(d, { recursive: true, force: true }); } catch (_) { /* 잠금 */ } }
process.exit(0);
