// STEP 05-E 해부학 퀴즈 화면. 문제 만들기·정답 판정은 Python(anatomy_quiz)이 한다. JS는 강조·3D 선택·표시·기록 저장만 한다.
// - 제출 전에는 정답이 되는 라벨·정보 패널 이름·Hover 이름을 숨긴다.
// - 세션 번호로 이전 퀴즈의 늦은 응답을 버린다.
import { SYSTEM_KO } from './atlas-search.js';

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const LEVEL_KO = { 1: '기초', 2: '중급', 3: '고급' };
const TYPE_KO = { identify: '이름 쓰기', locate: '3D에서 찾기', choice: '이름 고르기', term: '영어 → 한글', system: '계통 구분', mechanism: '기전·임상 추론', relation: '연결 관계', sequence: '이동 순서', function: '기능', pathology: '정상·병태' };
const REGION_KO = { head_neck: '머리·목', thorax: '가슴', abdomen: '배', pelvis: '골반', upper_limb: '팔', lower_limb: '다리' };

export function createAnatomyQuiz({ E, state, learning, infoPanel, root, banner, renderInfo, renderLayers, log }) {
  let session = 0;
  let cur = null;
  let busy = false;
  let answered = false;
  let lit = [];
  let preset = null;
  let restore = null;
  let loaded = false;
  const on = () => cur !== null;

  async function ready() {
    const t0 = performance.now();
    while (E.client.state !== 'ready') {
      if (E.client.state === 'error' || performance.now() - t0 > 120000) throw new Error('퀴즈 채점(Python)을 준비하지 못했습니다. 네트워크를 확인하고 다시 시도하세요.');
      await new Promise((r) => setTimeout(r, 200));
    }
    if (!loaded) { const r = await E.client.call('anatomy_quiz.load', learning.quiz); if (!r.ok) throw new Error(r.message); loaded = true; }
  }
  function unlight() { for (const oid of lit) E.materials.setHighlight(oid, 'event', false); lit = []; }
  function hideAnswers(yes) {
    infoPanel.setHideAnswer(yes);
    E.labels.setVisible(!yes);          // 라벨 전체를 숨긴다(주변 라벨로도 답을 짐작할 수 있으므로)
    document.body.classList.toggle('quiz-on', yes);
  }

  function open(opts = null) {
    preset = opts;
    if (on()) return;
    root.hidden = false;
    E.openRight && E.openRight();
    const systems = [...new Set(learning.quiz.structures.map((s) => s.system).filter(Boolean))];
    const favs = state.data.favorites.length;
    const wrong = state.wrongIds().length;
    const last = state.data.quiz.slice(-3).reverse();
    root.innerHTML = `<h3>해부학 퀴즈 <button type="button" class="qz-x" aria-label="퀴즈 닫기">✕</button></h3>
      ${opts && opts.ids ? `<p>범위: 선택 구조와 하위 구조</p>` : `<label>범위 <select class="qz-scope"><option value="all">전체 인체</option>
        <optgroup label="계통">${systems.map((s) => `<option value="system:${s}">${esc(SYSTEM_KO[s] || s)}</option>`).join('')}</optgroup>
        <optgroup label="영역">${Object.entries(REGION_KO).map(([k, v]) => `<option value="region:${k}">${v}</option>`).join('')}</optgroup>
        <optgroup label="내 목록"><option value="fav" ${favs ? '' : 'disabled'}>즐겨찾기 (${favs})</option><option value="wrong" ${wrong ? '' : 'disabled'}>오답 구조 (${wrong})</option></optgroup></select></label>`}
      <label>난이도 <select class="qz-lv"><option value="0">전체</option><option value="1">1 기초 — 대표 장기·계통·용어</option><option value="2">2 중급 — 세부 구조·혈관·신경·흐름·기능</option><option value="3">3 고급 — 긴 경로·기전 예측·병태·임상</option></select></label>
      <fieldset><legend>문제 유형</legend><div class="grid2">${Object.entries(TYPE_KO).map(([k, v]) => `<label class="chk"><input type="checkbox" value="${k}" checked> ${v}</label>`).join('')}</div></fieldset>
      <div class="row"><label>문제 수 <select class="qz-n"><option>5</option><option selected>10</option><option>20</option></select></label><button type="button" class="qz-go primary">시작</button></div>
      <p class="qz-msg note" role="status"></p>
      ${last.length ? `<p class="note">최근 결과: ${last.map((q) => `${q.right}/${q.total}`).join(' · ')}</p>` : ''}
      <p class="note">한글 이름의 근거가 있는 구조 ${learning.quiz.structures.length}개, 교재·강의 관계, 학습 기전으로 만든 문제입니다. 모델이 없는 구조는 3D 찾기 문제에 쓰지 않습니다.</p>`;
    root.querySelector('.qz-x').addEventListener('click', close);
    root.querySelector('.qz-go').addEventListener('click', start);
    const side = root.closest('.ex-side');
    if (side) side.scrollTop = Math.max(0, root.offsetTop - 8);
  }

  function scopeOf() {
    if (preset && preset.ids) return { kind: 'ids', ids: preset.ids };
    const v = root.querySelector('.qz-scope').value;
    if (v === 'all') return { kind: 'all' };
    if (v === 'fav') return { kind: 'ids', ids: state.data.favorites.map((f) => f.id) };
    if (v === 'wrong') return { kind: 'ids', ids: state.wrongIds(), pathology: true };
    const [kind, value] = v.split(':');
    return { kind, value };
  }

  async function start() {
    const my = ++session;
    const msg = root.querySelector('.qz-msg');
    const types = [...root.querySelectorAll('fieldset input:checked')].map((c) => c.value);
    const n = Number(root.querySelector('.qz-n').value);
    if (!types.length) { msg.textContent = '문제 유형을 하나 이상 고르세요.'; return; }
    msg.textContent = '문제를 준비하는 중… (처음에는 Python을 불러옵니다)';
    try {
      const scope = scopeOf();
      await ready();
      const r = await E.client.call('anatomy_quiz.make', { scope, types, count: n, level: Number(root.querySelector('.qz-lv').value) });
      if (my !== session) return;
      if (!r.ok) { msg.textContent = r.message; return; }
      if (E.exploded) E.exploded.restore();
      restore = { snap: E.manager.snapshot(), camera: E.camera.state(), scope: E.labels.scope };
      E.manager.select(null);
      state.view.mode = 'quiz';
      hideAnswers(true);
      await show(r.question, my);
    } catch (err) { if (my === session) msg.textContent = err.message; }
  }

  async function show(q, my) {
    cur = q;
    answered = false;
    unlight();
    E.manager.select(null);
    banner(q.type === 'locate' ? q.text : null);
    const needsType = ['identify', 'sequence', 'term', 'mechanism'].includes(q.type);
    root.innerHTML = `<h3><span>${TYPE_KO[q.type]} · ${LEVEL_KO[q.difficulty] || ''}</span> <button type="button" class="qz-x" aria-label="퀴즈 그만두기">그만두기</button></h3><p class="progress">${q.index} / ${q.total}</p><p class="q">${esc(q.text)}</p>
      ${needsType ? '<form class="qz-f"><input type="text" autocomplete="off" aria-label="정답 입력"><div class="row"><button class="primary" type="submit">제출</button><button type="button" class="qz-skip">모르겠음</button></div></form>' : ''}
      ${q.choices ? `<div class="choices">${q.choices.map((c) => `<button type="button" data-c="${esc(c)}">${esc(c)}</button>`).join('')}</div>` : ''}
      ${q.type === 'locate' ? '<p class="note">클릭(탭)하면 바로 제출됩니다. 카메라를 돌려 찾아보세요. 3D 선택이 어려우면 왼쪽 "계통" 목록에서 고를 수 있습니다.</p><div class="row"><button type="button" class="qz-skip">모르겠음</button></div>' : ''}
      <div class="qz-fb" aria-live="assertive"></div>`;
    root.querySelector('.qz-x').addEventListener('click', close);
    const sd = root.closest('.ex-side');
    if (sd) sd.scrollTop = 0;
    const f = root.querySelector('.qz-f');
    if (f) {
      const inp = f.querySelector('input');
      f.addEventListener('submit', (ev) => { ev.preventDefault(); if (inp.value.trim()) submit(inp.value); });
      // 한글 조합 중 Enter로 조합 글자가 빠진 채 제출되지 않게
      inp.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' && (ev.isComposing || ev.keyCode === 229)) ev.preventDefault(); });
      inp.focus({ preventScroll: true });
    }
    root.querySelectorAll('.choices button').forEach((b) => b.addEventListener('click', () => submit(b.dataset.c)));
    const sk = root.querySelector('.qz-skip');
    if (sk) sk.addEventListener('click', () => submit(q.type === 'locate' ? [] : '(모르겠음)'));
    if (q.target && E.anatomy.has(q.target)) {
      await E.manager.focus(q.target);
      if (my !== session || cur !== q || answered) return;
      for (const oid of E.anatomy.objectIdsOf(q.target)) { E.materials.setHighlight(oid, 'event', true); lit.push(oid); }
      E.materials.clearIsolation();
      E.materials.ghostSet(E.anatomy.meshesOf(q.target), `quiz:${q.index}`);
    } else if (q.type === 'locate') {
      E.materials.clearGhost();
      const l = q.layers && q.layers[0];
      if (l && E.manager.layerState(l) && !E.manager.layerState(l).visible) { await E.manager.setLayerVisible(l, true); renderLayers(); }
      if (my === session && cur === q) await E.manager.view('whole');
    } else E.materials.clearGhost();
  }

  async function submit(value) {
    if (!on() || busy || answered) return;
    busy = true;
    const my = session;
    const q = cur;
    try {
      const r = await E.client.call('anatomy_quiz.answer', value);
      if (my !== session) return;
      answered = true;
      banner(null);
      const ev = (r.evidence || []).map((e) => { const a = Array.isArray(e) ? e[0] : e.alias; const p = Array.isArray(e) ? e[1] : e.page; const ref = learning.refs[a]; return ref ? `${ref.label} ${p}` : ''; }).filter(Boolean);
      root.querySelectorAll('.choices button').forEach((b) => { b.disabled = true; if (b.dataset.c === r.right) b.classList.add('right'); else if (b.dataset.c === value) b.classList.add('wrong'); });
      root.querySelectorAll('.qz-f input, .qz-f button, .qz-skip').forEach((b) => { b.disabled = true; });
      const fb = root.querySelector('.qz-fb');
      fb.innerHTML = `<div class="fb ${r.correct ? 'ok' : 'no'}"><b>${r.correct ? '○ 정답' : '✕ 오답'}</b> — ${esc(r.right)}<br>${esc(r.explain)}${ev.length ? `<br><span class="src">근거: ${esc(ev.join(' · '))}</span>` : '<br><span class="src">근거: 해부학 DB 이름(교재 쪽 대조 없음)</span>'}</div><button type="button" class="primary qz-next">${r.done ? '결과 보기' : '다음 문제'}</button>`;
      if (q.type === 'locate' && E.anatomy.has(r.target)) { E.manager.focus(r.target).then(() => { if (my === session && answered) for (const oid of E.anatomy.objectIdsOf(r.target)) { E.materials.setHighlight(oid, 'event', true); lit.push(oid); } }); }
      const nx = fb.querySelector('.qz-next');
      nx.addEventListener('click', () => (r.done ? finish(my) : show(r.next, my)));
      nx.focus();
    } catch (err) {
      root.querySelector('.qz-fb').innerHTML = `<p class="net-fail">${esc(err.message)} — 다시 제출하세요.</p>`;
    } finally { busy = false; }
  }

  async function finish(my) {
    const s = await E.client.call('anatomy_quiz.summary');
    if (my !== session) return;
    const saved = state.addQuizResult({ at: Date.now(), total: s.total, right: s.right, rate: s.rate, items: s.items });
    cur = null;
    await cleanup();
    root.innerHTML = `<h3>결과 <button type="button" class="qz-x" aria-label="퀴즈 닫기">✕</button></h3><p class="q">${s.right} / ${s.total} (${s.rate}%)</p>
      <ul class="plain-list">${Object.entries(s.by_type).map(([k, v]) => `<li>${TYPE_KO[k]}: ${v.right}/${v.total}</li>`).join('')}</ul>
      <ul class="plain-list">${Object.entries(s.by_level || {}).map(([k, v]) => `<li>난이도 ${LEVEL_KO[k]}: ${v.right}/${v.total}</li>`).join('')}</ul>
      ${s.wrong.length ? `<h4>다시 볼 것</h4><ul class="plain-list">${s.wrong.map((w) => `<li><button class="go" type="button" data-id="${esc(w.target)}">${esc(w.name)}</button></li>`).join('')}</ul>` : '<p>모두 맞혔습니다.</p>'}
      <div class="row"><button type="button" class="qz-again primary">다시 풀기</button></div><p class="note">${saved ? '이 기기에 저장했습니다(서버 저장 없음).' : '저장 공간을 쓸 수 없어 이번 결과는 저장하지 못했습니다.'}</p>`;
    root.querySelector('.qz-x').addEventListener('click', close);
    root.querySelector('.qz-again').addEventListener('click', () => open(preset));
    root.querySelectorAll('[data-id]').forEach((b) => b.addEventListener('click', () => { if (E.anatomy.has(b.dataset.id)) { E.manager.select(b.dataset.id); E.manager.focus(b.dataset.id); } }));
  }
  async function cleanup() {
    unlight();
    E.materials.clearGhost();
    hideAnswers(false);
    banner(null);
    state.view.mode = 'explore';
    if (restore) { const r = restore; restore = null; await E.manager.restoreSnapshot(r.snap); E.camera.restoreState(r.camera); renderLayers(); }
    renderInfo();
  }
  async function close() {
    session += 1;
    const was = on();
    cur = null;
    root.hidden = true;
    root.innerHTML = '';
    preset = null;
    if (was) await cleanup();
  }

  return {
    open, close, submit,
    // 3D 클릭·목록 선택을 퀴즈가 먼저 쓴다(정답 이름이 정보 패널에 나오지 않게). 하위 구조를 골라도 상위가 정답이면 인정(모델이 나뉘어 있어서)
    intercept(sid) {
      if (!on()) return false;
      if (cur.type === 'locate' && sid && !answered) {
        const ids = [];
        let c = E.anatomy.get(sid);
        const seen = new Set();
        while (c && !seen.has(c.anatomical_id)) { seen.add(c.anatomical_id); ids.push(c.anatomical_id); c = c.parent_id ? E.anatomy.get(c.parent_id) : null; }
        submit(ids);
      }
      return true;
    },
    get active() { return on(); },
    get question() { return cur; },
  };
}
