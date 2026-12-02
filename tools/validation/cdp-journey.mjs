// 실제 브라우저 입력(마우스 좌표 클릭·글자 입력·Enter·터치)으로 요청 경로를 끝까지 밟고 캡처를 남긴다.
// 사용: NF_GPU=1 node tools/validation/cdp-journey.mjs <기준 주소 http://localhost:8771/> <out_dir> [390,1280]
// 페이지 안의 함수를 부르지 않는다: 누를 곳은 화면 좌표로, 답은 Input 이벤트로 넣는다. 정답은 콘텐츠 파일에서 읽는다. 상태 확인만 읽기로 한다.
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';

const [base, outDir, sizes = '390,1280'] = process.argv.slice(2);
mkdirSync(outDir, { recursive: true });
const port = 9700 + Math.floor(Math.random() * 200); const profile = join(tmpdir(), `nf-jr-${port}`);
const edge = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', [`--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--headless=new', '--hide-scrollbars', '--no-first-run', '--disable-extensions', '--window-size=1440,900', ...(process.env.NF_GPU === '1' ? ['--enable-gpu', '--ignore-gpu-blocklist'] : ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'])], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let url = null; for (let i = 0; i < 80 && !url; i += 1) { try { const l = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); url = (l.find((t) => t.type === 'page') || {}).webSocketDebuggerUrl; } catch (e) { /* 시작 중 */ } await sleep(200); }
const ws = new WebSocket(url); await new Promise((r) => ws.addEventListener('open', r, { once: true }));
let seq = 0; const pend = new Map(); let errors = [];
ws.addEventListener('message', (ev) => { const m = JSON.parse(ev.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } if (m.method === 'Runtime.exceptionThrown') errors.push((m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text || '').slice(0, 200)); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 200)); });
const send = (method, params = {}) => new Promise((r) => { seq += 1; pend.set(seq, r); ws.send(JSON.stringify({ id: seq, method, params })); });
const ev = async (x) => { const r = await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true }); return r.result && r.result.result ? r.result.result.value : undefined; };
for (const d of ['Page', 'Runtime', 'Log']) await send(`${d}.enable`);
const until = async (x, ms = 40000) => { const t = Date.now(); while (Date.now() - t < ms) { if (await ev(`(()=>{try{return !!(${x})}catch(e){return false}})()`)) return true; await sleep(120); } return false; };
let W = 1280; let H = 800; let mobile = false; let log = []; let shotNo = 0;
const ok = (name, v, info = '') => { log.push({ name, ok: !!v, info: String(info ?? '').slice(0, 200) }); console.log(`${v ? 'PASS' : 'FAIL'} ${W} ${name} ${v ? '' : info}`); };
const shot = async (n) => { const s = await send('Page.captureScreenshot', { format: 'png' }); shotNo += 1; if (s.result) writeFileSync(join(outDir, `${W}-${String(shotNo).padStart(2, '0')}-${n}.png`), Buffer.from(s.result.data, 'base64')); };
const go = async (p) => { await send('Page.navigate', { url: base + p }); await sleep(400); };
// 화면에 실제로 보이고 다른 것에 가리지 않은 곳을 누른다
async function tap(sel, text = '') {
  const find = `(()=>{const l=[...document.querySelectorAll(${JSON.stringify(sel)})].filter(e=>e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&(!${JSON.stringify(text)}||e.textContent.trim().startsWith(${JSON.stringify(text)})||e.textContent.includes(${JSON.stringify(text)})));const e=l.find(e=>e.textContent.trim().startsWith(${JSON.stringify(text)}))||l[0];if(!e)return null;e.scrollIntoView({block:'nearest'});const r=e.getBoundingClientRect();for(const [fx,fy] of [[.5,.5],[.2,.5],[.8,.5],[.5,.25]]){const x=r.left+r.width*fx,y=r.top+r.height*fy;const t=document.elementFromPoint(x,y);if(t&&(t===e||e.contains(t)||t.contains(e)))return{x,y}}return{hidden:(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)||{}).id||'가림',r:[r.left,r.top,r.width,r.height]}})()`;
  const p = await ev(find);
  if (!p || p.hidden !== undefined) return { ok: false, why: p ? `가려짐 ${p.hidden} ${p.r}` : `없음 ${sel} ${text}` };
  if (mobile) { await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: p.x, y: p.y }] }); await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); } else { for (const type of ['mouseMoved', 'mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x: p.x, y: p.y, button: type === 'mouseMoved' ? 'none' : 'left', clickCount: type === 'mouseMoved' ? 0 : 1 }); }
  await sleep(250); return { ok: true };
}
const type = async (t) => { for (const ch of t) { await send('Input.insertText', { text: ch }); await sleep(35); } };
const key = async (k) => { const c = { Enter: 13, Escape: 27, Backspace: 8 }[k]; for (const ty of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type: ty, key: k, code: k, windowsVirtualKeyCode: c, ...(k === 'Enter' && ty === 'keyDown' ? { text: '\r' } : {}) }); await sleep(80); };
const G = 'window.__play.game';
const waiting = `window.__play&&['waiting_input','waiting_choice'].includes(${G}.state)`;
const info = () => ev(`({state:${G}.state,phase:${G}.phase,node:${G}.view.candidates[0]&&${G}.view.candidates[0].node,done:${G}.view.completed.length,wrong:${G}.view.wrong,cue:document.getElementById('q-cue').textContent,q:(document.querySelector('#q-lines li')||{textContent:''}).textContent.slice(0,60),crumb:document.getElementById('cine-crumb').textContent.slice(0,60),scene:window.__play.engine.scale.current,input:document.getElementById('answer').value,arrows:window.__play.engine.director.cueCount})`);
// 입력창을 눌러 글자를 넣고 Enter
async function submit(text) {
  const t = await tap('#answer'); if (!t.ok) return t;
  await ev("document.getElementById('answer').select()");
  await type(text); await key('Enter'); return { ok: true };
}
let doc = null;
const answerOf = (id) => { const n = doc.nodes.find((x) => x.node_id === id); return (n.accepted_answers || [n.name_ko]).find((a) => /[가-힣]/.test(a)) || (n.accepted_answers || [n.name_ko])[0]; };
async function solve() { const a = await info(); const r = await submit(answerOf(a.node)); if (!r.ok) return { ...a, fail: r.why }; await until(`${G}.state==='completed'||(${G}.view.completed.length>${a.done}&&${waiting})`, 45000); await until(`${G}.phase==='arrival'||${G}.state==='completed'`, 15000); return a; }
// 정답 설명은 사용자가 넘길 때까지 남는다(기본). solve()가 정답 설명(arrival)까지 기다리고, question()이 [다음 문제]와 같은 동작으로 넘긴다
const question = async (ms = 9000) => { await until(`${G}.state==='completed'||${waiting}`, ms); await ev(`${G}.phase==='arrival'?${G}.showQuestion(false).then(()=>1):1`); return until(`${G}.state==='completed'||(${G}.phase==='question'&&${waiting}&&!window.__play.engine.camera.animating)`, ms); };

async function run(width) {
  W = width; mobile = width < 700; H = mobile ? 844 : 800; shotNo = 0; log = [];
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile }); await send('Emulation.setTouchEmulationEnabled', { enabled: mobile });
  errors = [];
  // 1. 홈 → 상세 → 시작
  await go('index.html?eval=1&reset=1#/home'); ok('홈', await until("!!document.querySelector('.v3-home .h-pri')")); await shot('home');
  let r = await tap('.v3-home .h-pri', '시작하기'); ok('시작 카드 → 상세', r.ok && await until("location.hash.includes('lesson/cv.blood_circulation')&&document.querySelector('#go')"), r.why); await shot('detail');
  await go('index.html?eval=1#/library'); await until("document.querySelector('#ls .item')"); r = await tap('#ls .item', 'RAAS'); ok('목록 → RAAS 상세', r.ok && await until("document.querySelector('#go h1, .uh h1')&&location.hash.includes('cv.raas')"), r.why);
  await until("document.querySelector('#go')"); r = await tap('#go button[type=submit]', '시작하기'); ok('학습 시작', r.ok && await until("location.pathname.includes('play.html')"), r.why);
  ok('불러오는 상태 표시', await until("document.getElementById('pl-status')&&!document.getElementById('pl-status').hidden", 4000)); await shot('loading');
  ok('첫 문항', await until(waiting, 60000)); await question(); await shot('raas-q1');
  // 2. RAAS 첫 네 문항 + 오답 재입력
  doc = await (await fetch(`${base}content/lessons/raas/raas.json`)).json();
  const want = { 'n.ra.renin': /콩팥/, 'n.ra.ang1': /간/, 'n.ra.ace': /허파/, 'n.ra.vaso': /동맥/ };
  for (let k = 0; k < 4; k += 1) {
    await question(); const a = await info();
    ok(`RAAS ${k + 1}문항 장면 = 묻는 작용 위치`, want[a.node] && want[a.node].test(a.crumb), `${a.q} | ${a.crumb}`); ok(`RAAS ${k + 1}문항 단서 줄`, /작용 위치/.test(a.cue), a.cue);
    if (k === 2) { await submit('허파'); await until(`${G}.view.wrong===1`, 8000); const b = await info(); ok('오답 글자 유지', b.input === '허파' && b.wrong === 1, b.input); ok('오답 뒤 같은 장면', want[b.node].test(b.crumb), b.crumb); await shot('raas-wrong'); }
    await solve(); const c = await info(); ok(`RAAS ${k + 1} 도착 표시`, /도착/.test(c.cue) || c.phase === 'question', c.cue); if (k < 3) await shot(`raas-arrive${k + 1}`);
    if (k < 3) { await question(); await shot(`raas-q${k + 2}`); }
  }
  // 3. 혈액순환 완주
  doc = await (await fetch(`${base}content/lessons/cardiovascular/blood-circulation.json`)).json();
  await go('play.html?eval=1&lesson=cv.blood_circulation&mode=guide&pace=simple&autostart=1'); ok('혈액순환 시작', await until(waiting, 60000)); await question();
  const scenes = new Set(); let arrows = 0; let aligned = 0; let n = 0; let stuck = '';
  for (let k = 0; k < 34; k += 1) {
    await question(6000); const st = await ev(`${G}.state`); if (st === 'completed') break;
    const a = await info(); scenes.add(a.scene); n += 1; if (a.arrows) arrows += 1; if (/현재 위치|작용 위치|앞 단계/.test(a.cue)) aligned += 1;
    if (['n.la', 'n.pulm_cap', 'n.systemic'].includes(a.node)) await shot(`circ-${a.node.slice(2)}`);
    const b = await solve(); if (b.fail) { stuck = b.fail; break; }
  }
  ok('혈액순환 완료', await until(`${G}.state==='completed'`, 20000), `${stuck} ${n}`); ok('폐 모세혈관·조직 모세혈관을 거침', scenes.has('micro.pulmonary') && scenes.has('micro.systemic'), [...scenes].join()); ok('모든 문항에 단서 줄', aligned === n, `${aligned}/${n}`); ok('다음 방향 화살표', arrows >= 10, arrows);
  ok('결과 화면', await until("!document.getElementById('ov-done').hidden", 20000)); await shot('result');
  // 4. Atlas 콩팥 → 왼콩팥 → 이전 위치 → 네프론
  await go('explorer.html?eval=1'); ok('Atlas 준비', await until("document.body.dataset.ready==='1'", 90000)); await sleep(800); await shot('atlas');
  r = await tap('#search'); await type('콩팥'); ok('콩팥 검색', r.ok && await until("document.querySelectorAll('#search-results button').length>2", 10000), r.why);
  r = await tap('#search-results button', '콩팥(신장)'); ok('콩팥 선택', r.ok && await until("window.__nfx.manager.selected==='ana.kidney'", 8000), r.why); await sleep(2500); await shot('atlas-kidney');
  const pos = () => ev('window.__nfx.viewport.camera.position.toArray().concat(window.__nfx.viewport.controls.target.toArray())'); const p1 = await pos();
  r = await tap('#info .chips button', '왼콩팥'); ok('왼콩팥', r.ok && await until("/left_kidney/.test(window.__nfx.manager.selected)", 8000), r.why); await sleep(2200); await shot('atlas-left');
  r = await tap('#at-back'); await sleep(2200); const p3 = await pos(); ok('이전 위치', r.ok && Math.hypot(...p1.map((v, i) => v - p3[i])) < 0.35, `${r.why || ''} ${Math.hypot(...p1.map((v, i) => v - p3[i])).toFixed(2)}`); await shot('atlas-back');
  const sel = await ev('window.__nfx.manager.selected'); ok('이전 선택으로 돌아옴', sel === 'ana.kidney' || /kidney/.test(sel), sel);
  if (mobile) await tap('#ex-right .sheet-handle');
  r = await tap('#info a[href*="scene=micro"]', '콩팥단위'); if (!r.ok) { await ev("document.querySelector('#info a[href*=\"nephron\"]')?.scrollIntoView({block:'center'})"); r = await tap('#info a[href*="nephron"]'); }
  ok('네프론으로', r.ok && await until("/id=fu\\.nephron/.test(location.search)&&document.body.dataset.ready==='1'", 60000), r.why || await ev('location.search')); await sleep(1500); await shot('atlas-nephron');
  ok('장면 기록(네프론 준비)', await ev("window.__scenes&&window.__scenes.list().some(x=>/nephron/.test(x.scene)&&x.state==='ready')"));
  // 5. 강제 실패 · 느린 응답
  await go('play.html?eval=1&fail=models&lesson=cv.raas&autostart=1'); ok('모형 실패 안내(다운로드)', await until("!document.getElementById('ov-error').hidden&&/내려받지 못했습니다/.test(document.getElementById('err-text').textContent)", 40000)); await shot('fail-models');
  r = await tap('#ov-error a', '목록으로'); ok('실패 화면에서 목록으로', r.ok && await until("location.href.includes('#/library')", 8000), r.why);
  await go('play.html?eval=1&slow=15000&lesson=cv.raas&autostart=1'); await sleep(9500); ok('느림 안내(실패 아님)', await ev("/느립니다/.test((document.querySelector('.load-notice:not([hidden])')||{}).textContent||'')&&document.getElementById('ov-error').hidden")); await shot('slow');
  r = await tap('#pl-back'); ok('느린 중 뒤로', r.ok && await until("location.href.includes('#/lesson/cv.raas')", 6000), r.why);
  await go('explorer.html?eval=1&fail=models'); ok('Atlas 다운로드 실패 안내', await until("/내려받지 못했습니다/.test((document.querySelector('.load-notice:not([hidden])')||{}).textContent||'')", 40000)); await shot('atlas-fail');
  await go('play.html?eval=1&fail=context&restore=3000&lesson=mx.lymph&autostart=1&pace=simple'); await until(waiting, 40000); ok('그래픽 끊김 안내', await until("/그래픽 연결/.test((document.querySelector('.load-notice:not([hidden])')||{}).textContent||'')", 15000)); await shot('context-lost'); ok('그래픽 복구', await until("!document.querySelector('.load-notice:not([hidden])')", 9000)); await sleep(800); await shot('context-restored');
  doc = await (await fetch(`${base}content/lessons/flow/lymph/lesson.json`)).json(); const d0 = (await info()).done; await solve(); ok('복구 뒤 입력', (await info()).done > d0);
  await go('index.html?eval=0'); ok('콘솔 오류 없음', errors.filter((e) => !/Failed to load resource|WebGL|THREE|평가 모드|모형|모델|context/i.test(e)).length === 0, errors.slice(0, 2).join(' | '));
  return log;
}
const out = {};
for (const w of sizes.split(',').map(Number)) out[w] = await run(w);
writeFileSync(join(outDir, 'journey.json'), JSON.stringify(out, null, 1));
for (const [w, l] of Object.entries(out)) console.log(`== ${w}px ${l.filter((x) => x.ok).length}/${l.length}`);
ws.close(); edge.kill(); await sleep(400); try { rmSync(profile, { recursive: true, force: true }); } catch (e) { /* 잠금 */ }
process.exit(0);
