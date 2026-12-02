// 학습 여정 화면 (STEP 07): 미니맵 · 구간 표시 · 상태 HUD · 이어서 학습 · 장면으로 돌아가기 · 오답 복습
// 콘텐츠 이름을 모른다. lesson.sections / lesson.scenes / lesson.hud 데이터가 있으면 그린다. 판정은 Python이 한다.
import { setupTyping } from '../shared/typing-input.js';

const $ = (id) => document.getElementById(id);
const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };
const STATE_KO = { OPEN: '열림', OPENING: '열리는 중', CLOSED: '닫힘', CLOSING: '닫히는 중' };

export function createJourneyUi({ game, engine, mode, session }) {
  const nid = (n) => n.node_id || n.id;
  const guide = () => mode.id === 'guide' || game.state === 'completed';

  // ---------- 구간 표시 ----------
  function renderSections() {
    const box = $('journey');
    const L = game.lesson;
    const v = game.view;
    box.hidden = !L || !L.sections || !v;
    if (box.hidden) return;
    box.innerHTML = '';
    const cur = v.current ? game.nodeOf(v.current) : null;
    const done = new Set(v.completed.map((id) => (game.nodeOf(id) || {}).circuit));
    for (const s of L.sections) {
      const p = el('span', 'jp', s.title);
      if (cur && cur.circuit === s.id) p.classList.add('on');
      else if (done.has(s.id)) p.classList.add('done');
      box.appendChild(p);
    }
  }

  // ---------- 미니맵 ----------
  const map = $('minimap');
  const base = document.createElement('canvas');
  let frame = null;
  function drawBase() {
    frame = engine.stage.outline(base, 92, 190);
    return frame;
  }
  function renderMap() {
    const v = game.view;
    const on = engine.director.active && !engine.director.off && v && game.lesson && engine.director.config && engine.director.config.kind !== undefined;
    map.hidden = !on;
    if (!on) return;
    if (!frame && !drawBase()) { map.hidden = true; return; }
    map.width = base.width; map.height = base.height;
    const g = map.getContext('2d');
    g.drawImage(base, 0, 0);
    const dot = (p, r, color, ring) => { if (!p) return; const [x, y] = frame(p); g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = color; g.fill(); if (ring) { g.strokeStyle = ring; g.lineWidth = 1.5; g.stroke(); } };
    for (const id of v.completed) dot(engine.director.positionOf(game.nodeOf(id)), 1.8, 'rgba(255,214,140,.65)');
    if (mode.highlightNext() && game.state !== 'completed') for (const c of v.candidates) dot(engine.director.positionOf(game.nodeOf(c.node)), 3, 'rgba(90,170,255,.9)');
    let here = v.current ? engine.director.positionOf(game.nodeOf(v.current)) : null;
    for (let i = v.completed.length - 1; !here && i >= 0; i -= 1) here = engine.director.positionOf(game.nodeOf(v.completed[i]));
    dot(here, 4, '#ffb03a', '#fff');
  }

  // ---------- 상태 HUD (가이드·완료에서만: 정답이 드러나지 않게) ----------
  function renderHud() {
    const box = $('hud');
    const h = game.lesson && game.lesson.hud;
    const inOrgan = engine.scale.current === engine.organSceneId();
    box.hidden = !h || !guide() || !inOrgan || !game.view || game.state === 'completed' || game.state === 'ready';
    if (box.hidden) return;
    const st = engine.anim.visual.snapshot();
    const now = (h.phases || []).find((p) => Object.entries(p.when).every(([k, s]) => st[k] === s));
    box.innerHTML = '';
    box.append(el('b', '', now ? `${h.title}: ${now.name}` : `${h.title}: 바뀌는 중`));
    if (now) box.append(el('span', 'hud-t', now.text));
    const row = el('div', 'hud-row');
    for (const it of h.items) { const s = st[it.id]; row.append(el('span', `hud-i ${s === 'OPEN' || s === 'OPENING' ? 'open' : ''}`, `${it.name} ${STATE_KO[s] || s}`)); }
    box.append(row);
    if (h.note) box.append(el('small', '', h.note));
  }
  engine.anim.visual.onChange(() => renderHud());

  // ---------- 이어서 학습 ----------
  function renderResume() {
    const box = $('resume-box');
    const L = game.lesson;
    box.innerHTML = '';
    const list = L ? session.loadProgress(L.id).filter((p) => (p.version || '') === (L.content_version || '')) : [];
    box.hidden = !list.length;
    for (const p of list) {
      const b = el('button', '', `이어서 학습 · ${(mode.all && mode.all[p.mode]) || p.mode} · ${Math.round((p.progress || 0) * 100)}%`);
      b.type = 'button';
      b.addEventListener('click', async () => { $('ov-start').hidden = true; const r = document.querySelector(`#sel-mode input[value="${p.mode}"]`); if (r) r.checked = true; await game.resumeLesson(p); });
      const x = el('button', 'x', '지우기');
      x.type = 'button';
      x.addEventListener('click', () => { session.clearProgress(p.lesson, p.mode); renderResume(); });
      const row = el('div', 'row btns');
      row.append(b, x);
      box.append(row);
    }
  }

  // ---------- 결과 화면 ----------
  function backBar(text) {
    const bar = $('look-bar');
    bar.hidden = false;
    $('look-text').textContent = text;
    $('ov-done').hidden = true;
  }
  $('look-back').addEventListener('click', () => { $('look-bar').hidden = true; $('ov-done').hidden = false; });
  function renderDone() {
    const L = game.lesson;
    const v = game.view;
    const box = $('done-scenes');
    box.innerHTML = '';
    const scenes = L.scenes || L.sections || [];
    $('done-scenes-h').hidden = !scenes.length;
    for (const s of scenes) {
      const b = el('button', '', s.title);
      b.type = 'button';
      b.addEventListener('click', async () => { $('ov-done').hidden = true; await game.jumpTo(s.node); });
      box.append(b);
    }
    // 구조 다시 보기
    // V3: 단계 카드가 다시 그려질 때마다(단계 정보는 늦게 온다) 줄마다 [3D]
    const looks = () => document.querySelectorAll('#done-review li[data-node]').forEach((li) => {
      if (li.querySelector('.look')) return;
      const n = game.nodeOf(li.dataset.node);
      if (!n || !n.anatomical_id) return;
      const b = el('button', 'look', '3D');
      b.setAttribute('aria-label', `${n.name_ko || n.ko} 3D로 보기`);
      b.type = 'button';
      b.addEventListener('click', async () => { backBar(`${n.name_ko || n.ko}`); await engine.director.lookAt(n.anatomical_id); });
      li.append(b);
    });
    looks(); game.onDoneRows = looks;
    const wrong = Object.keys(v.wrong_nodes || {});
    const rb = $('btn-review');
    rb.hidden = !wrong.length;
    rb.textContent = `오답만 다시 풀기 (${wrong.length})`;
    rb.onclick = () => startReview(wrong);
  }

  // ---------- 오답 복습 ----------
  let rv = null;
  let answered = false;
  const rin = $('rv-input');
  const typing = setupTyping(rin, $('rv-submit'), { onSubmit: (t) => submitReview(t) });
  let backTo = null;
  async function startReview(ids, { back = null } = {}) {
    const r = await game.review.start(ids);
    if (!r || !r.item) return false;
    backTo = back;
    rv = r;
    $('ov-done').hidden = true;
    $('ov-review').hidden = false;
    document.body.classList.add('reviewing');
    showItem();
    return true;
  }
  function showItem() {
    answered = false;
    const it = rv.item;
    $('rv-title').textContent = `오답 복습 ${rv.done + 1} / ${rv.total}`;
    $('rv-prompt').textContent = it ? it.prompt : '';
    $('rv-feed').textContent = '';
    $('rv-feed').className = 'feedback';
    $('rv-next').hidden = true;
    rin.value = '';
    rin.disabled = false;
    typing.lock(false);
    const box = $('rv-choices');
    box.innerHTML = '';
    const q = it && it.question;
    if (q && (q.input === 'choice' || q.input === 'multi' || q.input === 'order')) {
      const list = q.input === 'order' ? [...q.items].sort((a, b) => a.length - b.length || a.localeCompare(b)) : q.choices.map((c) => c.text);
      const picked = [];
      for (const t of list) {
        const b = el('button', 'opt', t);
        b.type = 'button';
        b.addEventListener('click', () => {
          if (answered) return;
          if (q.input === 'choice') { submitReview(t); return; }
          const at = picked.indexOf(t);
          if (at >= 0) picked.splice(at, 1); else picked.push(t);
          [...box.querySelectorAll('.opt')].forEach((x) => { const k = picked.indexOf(x.dataset.t); x.setAttribute('aria-pressed', String(k >= 0)); x.textContent = q.input === 'order' && k >= 0 ? `${k + 1}. ${x.dataset.t}` : x.dataset.t; });
        });
        b.dataset.t = t;
        box.append(b);
      }
      if (q.input !== 'choice') {
        const go = el('button', 'primary', '고른 답 제출');
        go.type = 'button';
        go.addEventListener('click', () => submitReview(q.input === 'order' ? picked.join(' > ') : q.choices.filter((c) => picked.includes(c.text)).map((c) => c.text).join(' | ')));
        box.append(go);
      }
    }
    typing.focus();
  }
  async function submitReview(text) {
    if (!rv || answered) return;
    const before = rv.item;
    const r = await game.review.submit(text);
    if (!r || !r.view) return;
    rv = r.view;
    const f = $('rv-feed');
    if (r.result === 'correct') {
      answered = true;
      session.markReviewed(game.lesson.id, before.node);      // 오답 노트: 복습에서 맞힌 때를 적는다
      f.className = 'feedback correct';
      f.textContent = `정답! ${before.ko}. ${r.explanation || ''}`;
      typing.lock(true);
      if (before.anatomical_id) engine.director.lookAt(before.anatomical_id);
      $('rv-next').hidden = false;
      $('rv-next').textContent = rv.item ? '다음 문제' : '결과로 돌아가기';
      $('rv-next').focus();
    } else if (r.result === 'wrong') {
      session.markReviewed(game.lesson.id, before.node, false);
      f.className = 'feedback wrong';
      const c = before.question && before.question.choices && before.question.choices.find((x) => x.text === text);
      f.textContent = `아직 아닙니다. ${c && c.why ? c.why : '다시 풀어 보세요.'}`;
    }
  }
  $('rv-next').addEventListener('click', () => { if (rv && rv.item) showItem(); else closeReview(); });
  $('rv-hint').addEventListener('click', () => { if (rv && rv.item && !answered) { $('rv-feed').className = 'feedback'; $('rv-feed').textContent = `힌트: ${rv.item.hint || '없음'}`; } });
  $('rv-skip').addEventListener('click', async () => { if (answered) return; const r = await game.review.skip(); if (r && r.item) { rv = r; showItem(); } });
  $('rv-close').addEventListener('click', () => closeReview());
  function closeReview() { document.body.classList.remove('reviewing'); $('ov-review').hidden = true; rv = null; if (backTo) { location.href = backTo; return; } $('ov-done').hidden = false; }

  game.onChange((kind) => {
    renderSections(); renderMap(); renderHud();
    if (kind === 'lesson') renderResume();
    if (kind === 'complete') renderDone();
    if (kind === 'lesson' || kind === 'loading') { document.body.classList.remove('reviewing'); frame = null; $('look-bar').hidden = true; }
  });
  engine.scale.onChange(() => renderHud());
  return { renderResume, startReview, get review() { return rv; } };
}
