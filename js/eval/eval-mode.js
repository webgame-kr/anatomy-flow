// 평가 모드(?eval=1): 사람·GPT 같은 외부 평가자가 화면을 시험할 수 있게 상태를 글로 보이고, 작은 조작 API(window.nfEval)를 연다.
// - 학습 기록은 eval. 저장소에만 남는다(js/demo-storage.js). 판정·이동·정답은 실제 코드 그대로 쓴다(따로 만들지 않는다).
// - 정답은 answers()를 부르거나 ?answers=1일 때만 보인다(암기·추론 모드의 정답 노출 검사를 방해하지 않게).
const q = new URLSearchParams(location.search);
const page = /play\.html/.test(location.pathname) ? 'play' : /explorer\.html/.test(location.pathname) ? 'atlas' : 'app';
const errors = [];
addEventListener('error', (e) => errors.push(String(e.message || e).slice(0, 200)));
addEventListener('unhandledrejection', (e) => errors.push(String(e.reason && e.reason.message || e.reason).slice(0, 200)));
let frames = 0; let ms = 0; let last = 0;
(function tick(t) { if (last && t - last < 500) { frames += 1; ms += t - last; if (frames > 240) { frames /= 2; ms /= 2; } } last = t; requestAnimationFrame(tick); })(0);
const gl = (() => { try { const c = document.createElement('canvas').getContext('webgl2') || document.createElement('canvas').getContext('webgl'); if (!c) return 'NONE'; const i = c.getExtension('WEBGL_debug_renderer_info'); return i ? String(c.getParameter(i.UNMASKED_RENDERER_WEBGL)) : 'OK'; } catch (e) { return 'NONE'; } })();
const hits = (w, t) => (/^[\x20-\x7e]+$/.test(w) ? new RegExp(`(?<![A-Za-z0-9.])${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![A-Za-z0-9])`, 'i').test(t) : t.includes(w));
const $ = (id) => document.getElementById(id);
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const until = async (f, n = 30000) => { const t = performance.now(); while (performance.now() - t < n) { try { if (f()) return true; } catch (e) { /* 준비 중 */ } await sleep(60); } return false; };
const P = () => window.__play; const X = () => window.__nfx;
const waiting = () => P() && ['waiting_input', 'waiting_choice'].includes(P().game.state);
const cands = () => (P() && P().game.view ? P().game.view.candidates || [] : []);
const seen = (el) => !!el && !el.hidden && el.getClientRects().length > 0;

function state() {
  const o = { page, url: location.pathname.split('/').pop() + location.search + location.hash, viewport: `${innerWidth}x${innerHeight}`, theme: document.documentElement.dataset.theme, webgl: gl, frame_ms: frames ? Math.round((ms / frames) * 10) / 10 : null, errors: [...errors], scenes: window.__scenes ? window.__scenes.list().slice(-4) : [] };
  if (page === 'play' && P()) {
    const { game, engine, mode } = P(); const v = game.view; const L = game.lesson;
    Object.assign(o, { lesson: L && L.id, title: L && L.title, mode: mode.id, state: game.state, phase: game.phase, cue: ($('q-cue') || { textContent: '' }).textContent, question: v ? cands().map((c) => (mode.id === 'reasoning' && c.reason_prompt) || c.prompt) : [], input_kind: v ? cands().map((c) => (c.question && c.question.input) || 'typing') : [], progress_percent: v ? Math.round((v.progress || 0) * 100) : 0, completed_steps: v ? v.completed.length : 0, correct: v ? v.correct : 0, wrong: v ? v.wrong : 0, hints: v ? v.hints : 0, scene: engine.scale && engine.scale.current, camera: engine.director && engine.director.mode, location: $('cine-crumb') ? $('cine-crumb').textContent : '', feedback: game.feedback ? game.feedback.text : '', result_screen: seen($('ov-done')) });
    if (q.get('answers') === '1') o.answers = answers();
  } else if (page === 'atlas' && X()) {
    const e = X(); const s = e.manager && e.manager.selected ? e.anatomy.get(e.manager.selected) : null;
    Object.assign(o, { ready: document.body.dataset.ready === '1', scene: document.querySelector('#system-select') && document.querySelector('#system-select').value, selected: s ? { id: s.anatomical_id, ko: s.name_ko, en: s.name_en, pending_name: !!s.name_pending, model: e.anatomy.status(s.anatomical_id) } : null, layers_on: e.manager.layersList ? e.manager.layersList().filter((l) => l.visible).map((l) => l.name_ko || l.id) : [], back_steps: e.state ? e.state.navCount() : 0 });
  } else { o.screen = location.hash || '#/home'; o.heading = (document.querySelector('#app h1') || {}).textContent; }
  return o;
}
function answers() { return cands().map((c) => ({ node: c.node, accepted: c.answers })); }
const api = {
  help: () => ({ state: '지금 상태(JSON)', 'start(mode, pace)': '학습 시작 guide|memory|reasoning, full|simple|free', 'answer(text)': '실제 입력창으로 제출하고 다음 문제까지 기다린다', 'answers()': '지금 문제의 허용 정답', 'hint()': '힌트', 'pause() / resume()': '일시정지', 'finish()': '남은 문제를 정답으로 끝까지', 'speed(n)': '카메라·이동 배속 1~6', 'find(text)': 'Atlas 검색 결과', 'open(id)': 'Atlas에서 구조로 이동', 'back()': 'Atlas 이전 위치', 'leaks()': '암기·추론 모드에서 화면 글자에 정답이 있는지', 'reset()': '평가 저장소 비우기' }),
  state, answers,
  async start(mode = 'guide', pace = 'simple') { if (page !== 'play') return { error: 'play.html에서만' }; await until(() => P() && ['ready', 'completed', 'waiting_input', 'waiting_choice'].includes(P().game.state), 60000); const r = document.querySelector(`#sel-mode input[value="${mode}"]`); if (r) r.checked = true; $('sel-pace').value = pace; for (const x of ['ov-start', 'ov-done']) $(x).hidden = true; if (P().game.state === 'ready') $('btn-start').click(); else await P().game.start(mode); await until(waiting, 60000); return state(); },
  async answer(text) { if (!await until(waiting, 30000)) return { error: '입력할 때가 아닙니다', state: P() && P().game.state }; const g = P().game; const n = g.view.completed.length; const w = g.view.wrong; const i = $('answer'); i.value = text; i.dispatchEvent(new Event('input', { bubbles: true })); await sleep(220); $('btn-submit').click(); await until(() => g.state === 'completed' || g.view.wrong > w || (g.view.completed.length > n && waiting()), 60000); return state(); },
  async finish(max = 80) { for (let k = 0; k < max && P().game.state !== 'completed'; k += 1) { if (!await until(() => waiting() || P().game.state === 'completed', 60000)) break; if (P().game.state === 'completed') break; const g = P().game; const n = g.view.completed.length; const s = g.view.steps; g.submit(cands()[0].answers[0]); await until(() => g.state === 'completed' || (waiting() && (g.view.completed.length !== n || g.view.steps !== s)), 60000); } await sleep(800); return state(); },
  hint() { $('btn-hint').click(); return state(); }, pause() { P().game.pause(); return state(); }, resume() { P().game.resume(); return state(); },
  speed(n) { for (const k of ['cameraSpeed', 'actorSpeed']) P().game.setOption(k, Math.max(1, Math.min(6, Number(n) || 1))); return state(); },
  find(text) { return X().search.search(text, 10).map((r) => ({ id: r.id, ko: r.name_ko, en: r.name_en, model: r.status })); },
  async open(id) { await X().atlas.visit(id); return state(); }, back() { X().atlas.back(); return state(); },
  leaks() { const out = []; if (!P() || P().mode.id === 'guide') return out; const words = P().mask.words(); if (!words.length) return out; for (const el of document.body.querySelectorAll('*')) { if (el.closest('#nf-eval, #q-lines, #q-title, #q-panel, #feedback, .q-row, script, style, #ov-start, #settings') || !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue; const own = [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' '); const t = `${own} ${el.getAttribute('aria-label') || ''} ${el.getAttribute('title') || ''}`; for (const n of words) if (hits(n, t)) out.push({ name: n, where: el.id || String(el.className) || el.tagName, text: t.trim().slice(0, 60) }); } return out; },
  reset() { localStorage.clear(); return true; },
};
window.nfEval = api;

const box = document.createElement('details');
box.id = 'nf-eval'; box.setAttribute('aria-label', '평가 모드 상태');
box.innerHTML = '<summary>평가 모드</summary><pre id="nf-eval-state" tabindex="0"></pre><p><a href="evaluate.html">평가 안내</a> · 기록은 실제 학습과 분리됩니다 · <a id="nf-eval-off">끄기</a></p>';
const css = document.createElement('style');
css.textContent = '#nf-eval{position:fixed;right:8px;top:56px;z-index:70;max-width:min(420px,calc(100vw - 16px));background:rgba(16,21,27,.92);color:#e7edef;font:12px/1.45 ui-monospace,Consolas,monospace;border:1px solid #35424b;border-radius:4px;padding:4px 8px}#nf-eval summary{cursor:pointer;font-family:inherit}#nf-eval pre{margin:6px 0;max-height:46vh;overflow:auto;white-space:pre-wrap;word-break:break-all}#nf-eval p{margin:4px 0}#nf-eval a{color:#a4ccbb}';
css.textContent += page === 'play' ? '#nf-eval{top:auto;bottom:2px;padding:1px 6px}@media(max-width:700px){#nf-eval{right:auto;left:8px;bottom:0;font-size:10px;opacity:.75}}' : '#nf-eval{top:auto;bottom:72px}';
document.head.append(css); document.body.append(box);
const off = new URL(location.href); off.searchParams.set('eval', '0'); $('nf-eval-off').href = off.pathname + off.search + off.hash;
if (q.get('panel') === '1') box.open = true;
setInterval(() => { if (box.open || q.get('panel') === '1') { try { $('nf-eval-state').textContent = JSON.stringify(state(), null, 1); } catch (e) { /* 준비 중 */ } } }, 700);
document.documentElement.dataset.evalReady = '1';
if (page === 'play' && q.get('finish') === '1') until(waiting, 60000).then(() => { api.speed(6); api.finish(); });
