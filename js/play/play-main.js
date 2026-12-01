// Play 화면 시작점 (STEP 03-D): 엔진·학습 모드·세션·컨트롤러·UI 연결
// 학습 규칙은 Python(lesson.py)에 있고, 여기서는 화면과 입력만 연결한다.

import { checkWebGL, createPlayEngine, DEFAULT_WALL_OPACITY } from './play-engine.js';
import { createGameplayController } from './gameplay-controller.js';
import { createGameplayUi } from './gameplay-ui.js';
import { createCyclePanel } from './cycle-panel.js';
import { createPhysiologyMonitor } from '../physiology/physiology-monitor.js';
import { expandNumbers } from './question-panel.js';
import { createLearningMode, MODES } from './learning-mode.js';
import { createSessionManager } from './session-manager.js';
import { setupTyping } from '../shared/typing-input.js';
import { createJourneyUi } from './journey-ui.js';

window.__nf3dBooted = true;
const $ = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);
const LESSONS_URL = 'content/lessons/index.json';

const logs = [];
function log(text, level = '') {
  logs.push({ t: Math.round(performance.now()), text, level });
  if (logs.length > 300) logs.shift();
  if (level === 'error') console.warn(text);
}
window.addEventListener('unhandledrejection', (e) => { log(`처리되지 않은 오류: ${e.reason && e.reason.message ? e.reason.message : e.reason}`, 'error'); e.preventDefault(); });

const gl = checkWebGL();
if (!gl.ok) {
  $('fatal').hidden = false;
  $('fatal').innerHTML = `<h2>이 환경에서는 3D 화면을 표시할 수 없습니다</h2><p>${gl.reason}</p>`;
} else {
  boot().catch((err) => {
    $('fatal').hidden = false;
    $('fatal').innerHTML = `<h2>Play 화면을 시작하지 못했습니다</h2><p>${String(err.message || err)}</p>`;
  });
}

async function boot() {
  const mode = createLearningMode(params.get('mode') || 'guide');
  const session = createSessionManager();
  const engine = createPlayEngine({
    container: $('viewport'), labelContainer: $('viewport'), log,
    onPythonStatus: (state, text) => { if (state === 'error') log(`Python: ${text}`, 'error'); },
  });
  const game = createGameplayController({ engine, session, mode, log });
  const locks = { on: () => false };
  const ui = createGameplayUi({ game, mode, session, engine, isLocked: () => locks.on() });
  // STEP 04-B: 단계형 애니메이션 콘텐츠(심장주기)의 상태 표시·자유 관찰. 관찰 중에는 입력을 막는다 (Python 상태를 바꾸지 않게)
  const cycle = createCyclePanel({
    engine, game, container: $('cc-panel'), log,
    onObserveChange: (on) => { $('answer').disabled = on; $('btn-submit').disabled = on; },
    canRevealAll: () => mode.id === 'guide' || game.state === 'completed',
  });
  // STEP 04-C: 생리 상태 모니터 (상태·그래프·자유 실험·자동 관찰). 실험·관찰 중에는 입력을 막는다 (학습 상태와 다른 문맥)
  const physio = createPhysiologyMonitor({
    game, mode, engine, container: $('ph-panel'), log,
    onLockChange: (on) => { $('answer').disabled = on; $('btn-submit').disabled = on; },
  });
  locks.on = () => cycle.observing || physio.locked;

  // ---------- 입력 ----------
  const input = $('answer');
  const typing = setupTyping(input, $('btn-submit'), {
    onSubmit: async (value) => {
      if (cycle.observing || physio.locked) return;
      const r = await game.submit(expandNumbers(game.view && game.view.candidates, value, game.lesson ? game.lesson.id : ''));
      if (r === 'wrong') {
        const box = document.querySelector('.pl-typing');
        box.classList.remove('shake');
        void box.offsetWidth;
        box.classList.add('shake');
        input.select();
      } else if (r === 'correct' || r === 'arrived') {
        typing.clear();
      }
    },
  });
  // 자동 제출(선택): 조합이 끝난 입력만 Python에 정답인지 물어본다
  let autoTimer = null;
  input.addEventListener('input', (ev) => {
    if (!$('opt-auto') || !$('opt-auto').checked) return;
    if (ev.isComposing || typing.isComposing) return;
    clearTimeout(autoTimer);
    const value = input.value;
    autoTimer = setTimeout(async () => {
      if (typing.isComposing || input.value !== value || !['waiting_input', 'waiting_choice'].includes(game.state)) return;
      try {
        if (await engine.client.call('lesson.peek', value.normalize('NFC')) && input.value === value && !typing.isComposing) $('btn-submit').click();
      } catch (err) { /* 자동 제출 실패는 무시 (수동 제출 가능) */ }
    }, 300);
  });
  $('btn-hint').addEventListener('click', () => game.hint());
  $('btn-reveal').addEventListener('click', () => game.reveal());
  $('btn-clear').addEventListener('click', () => { typing.clear(); input.focus(); });

  // ---------- 상단·오버레이 ----------
  $('btn-pause').addEventListener('click', () => (game.state === 'paused' ? game.resume() : game.pause()));
  $('btn-resume').addEventListener('click', () => game.resume());
  $('btn-restart').addEventListener('click', () => game.restart());
  $('btn-err-restart').addEventListener('click', () => (game.failure && game.failure.fatal ? location.reload() : game.restart()));
  $('btn-retry').addEventListener('click', () => game.retry());
  $('btn-recover').addEventListener('click', () => game.recover());
  $('btn-end').addEventListener('click', () => { if (window.confirm('학습을 끝낼까요? 지금까지의 기록을 저장합니다.')) game.end(); });
  $('btn-settings').addEventListener('click', () => { const s = $('settings'); s.hidden = !s.hidden; $('btn-settings').setAttribute('aria-expanded', String(!s.hidden)); });
  $('tg-flow').addEventListener('click', () => { $('pl-flow').classList.toggle('open'); $('pl-stats').classList.remove('open'); });
  $('tg-stats').addEventListener('click', () => { $('pl-stats').classList.toggle('open'); $('pl-flow').classList.remove('open'); });

  // 설정
  const autoLabel = document.createElement('label');
  autoLabel.className = 'chk';
  autoLabel.innerHTML = '<input id="opt-auto" type="checkbox"> 정답이면 자동 제출 (한글 조합 중 제외)';
  $('settings').insertBefore(autoLabel, $('settings').querySelector('.row'));
  // 용어 표시: Atlas 설정(nurseflow.atlas.v1)과 같은 값을 쓴다
  const ATLAS_KEY = 'nurseflow.atlas.v1';
  const readAtlas = () => { try { return JSON.parse(localStorage.getItem(ATLAS_KEY) || '{}') || {}; } catch (err) { return {}; } };
  engine.termMode = (readAtlas().settings || {}).termMode || 'both';
  $('opt-term').value = engine.termMode;
  $('opt-term').addEventListener('change', (ev) => {
    engine.termMode = ev.target.value;
    if (engine.terms) engine.terms.setMode(engine.termMode);
    try { const d = readAtlas(); d.settings = { ...(d.settings || {}), termMode: engine.termMode }; localStorage.setItem(ATLAS_KEY, JSON.stringify(d)); } catch (err) { /* 저장 못 해도 됨 */ }
    if (game.lesson) applyLabels();
  });
  $('opt-camera').addEventListener('change', (ev) => game.setOption('cameraMode', ev.target.value));
  $('opt-reduced').addEventListener('change', (ev) => game.setOption('reducedMotion', ev.target.checked));
  // STEP 06-B 화면 방식(시작 화면): 이 브라우저에 기억한다
  const PACE_KEY = 'nurseflow.play.pace';
  const setPace = (v) => {
    const free = v === 'free';
    const cine = free ? 'full' : v;
    $('opt-camera').value = free ? 'free' : 'auto';
    game.setOption('cameraMode', free ? 'free' : 'auto');
    $('opt-cine').value = cine;
    $('opt-cine').dispatchEvent(new Event('change'));
    try { localStorage.setItem(PACE_KEY, v); } catch (err) { /* 저장 못 해도 됨 */ }
  };
  // STEP 05-F 연출 길이: 간단 = 다음 구조 강조 생략 + 카메라·이동 2배 빠르게
  $('opt-cine').addEventListener('change', (ev) => {
    const simple = ev.target.value === 'simple';
    game.setOption('cinematic', ev.target.value);
    for (const [id, k] of [['opt-camspeed', 'cameraSpeed'], ['opt-actorspeed', 'actorSpeed']]) { $(id).value = simple ? '2' : '1'; game.setOption(k, simple ? 2 : 1); }
  });
  $('opt-camspeed').addEventListener('input', (ev) => game.setOption('cameraSpeed', Number(ev.target.value)));
  $('opt-actorspeed').addEventListener('input', (ev) => game.setOption('actorSpeed', Number(ev.target.value)));
  $('opt-path').addEventListener('change', (ev) => game.setOption('showPath', ev.target.checked));
  $('opt-labels').addEventListener('change', (ev) => {
    engine.userLabels = ev.target.checked;
    const sp = engine.scale.currentSpec;
    if (engine.labels) engine.labels.setVisible(ev.target.checked && (!sp || sp.level === 'ORGAN'));
  });
  $('opt-opacity').value = String(DEFAULT_WALL_OPACITY);
  $('opt-opacity').addEventListener('input', (ev) => engine.setWallOpacity(Number(ev.target.value)));
  $('opt-view').addEventListener('change', (ev) => {
    $('opt-clip-pos').disabled = ev.target.value !== 'section_x';
    engine.setViewMode(ev.target.value);
  });
  $('opt-clip-pos').addEventListener('input', (ev) => engine.setSectionPosition(Number(ev.target.value) / 100));
  $('btn-view-all').addEventListener('click', () => { engine.camera.stopFollow(); engine.overview(); });
  $('btn-view-actor').addEventListener('click', () => { const a = game.lesson && game.lesson.actor_id; if (a) engine.focusActor(a); });
  $('btn-csv').addEventListener('click', async () => {
    const csv = await engine.client.call('lesson.records_csv', session.loadRecords());
    session.downloadCsv(`nurseflow-records-${new Date().toISOString().slice(0, 10)}.csv`, csv);
  });

  // 스케일 표시: 지금 수준, 개념 모델 여부, 실제 크기와 교육용 확대
  const renderScale = () => {
    const sp = engine.scale.currentSpec;
    const box = $('scale-ind');
    box.innerHTML = '';
    if (!sp) { box.hidden = true; return; }
    box.hidden = false;
    const lv = engine.scale.levels[sp.level];
    const head = document.createElement('div');
    head.className = 'si-head';
    head.textContent = `${lv ? lv.name_ko : sp.level} 수준 · ${sp.title_ko || ''}`;
    if (sp.conceptual) { const b = document.createElement('span'); b.className = 'vs CONCEPTUAL'; b.textContent = '개념 모델'; b.title = '해부 모델이 아니라 직접 만든 단순 형태'; head.appendChild(b); }
    const unit = document.createElement('div');
    unit.className = 'si-note';
    unit.textContent = sp.unit_note || '';
    const mag = document.createElement('div');
    mag.className = 'si-note';
    mag.textContent = sp.magnification_note || '';
    // STEP 06-B: 한 줄만 보이고, 누르면 배율·한계 설명을 펼친다
    box.append(head, unit, mag);
    box.title = '누르면 자세히';
    box.onclick = () => box.classList.toggle('open');
    box.classList.toggle('concept', !!sp.conceptual);
  };
  engine.scale.onChange((k) => { if (k === 'changed') renderScale(); });
  renderScale();

  // Hover 툴팁: 아직 배우지 않은 학습 구조 이름은 숨긴다
  engine.selection.onHover((oid) => {
    const tip = $('hover-tip');
    const sid = oid && engine.manager ? engine.anatomy.structureForObject(oid) : null;
    const s = sid ? engine.anatomy.get(sid) : null;
    tip.hidden = !s;
    if (!s) return;
    // 구조 찾기 문제 중에는 다른 구조 이름도 숨긴다(지워 가며 맞히지 않게)
    const picking = mode.id !== 'guide' && game.view && game.view.candidates.some((c) => c.question && c.question.input === 'pick');
    tip.textContent = canShowStructure(sid) && !picking ? `${s.name_ko} · ${s.name_en}` : '? ? ? (아직 배우지 않은 구조)';
  });

  // 학습 노드가 가리키는 구조와 그 하위 구조는 정책에 따라 숨긴다
  function lessonNodeFor(structureId) {
    if (!game.lesson) return null;
    let cur = structureId;
    while (cur) {
      const n = game.lesson.nodes.find((x) => x.anatomical_id === cur);
      if (n) return n;
      const s = engine.anatomy.get(cur);
      cur = s ? s.parent_id : null;
    }
    return null;
  }
  function canShowStructure(sid) {
    const n = lessonNodeFor(sid);
    return !n || !game.view || mode.canShowName(game.view, n.node_id || n.id);
  }
  function applyLabels() {
    if (!engine.labels || !game.lesson) return;
    // 구조 찾기 문제 중에는 이름표를 모두 숨긴다(가이드 제외)
    const picking = mode.id !== 'guide' && game.view && game.state !== 'completed' && game.view.candidates.some((c) => c.question && c.question.input === 'pick');
    const ids = picking ? [] : game.lesson.nodes.map((n) => n.anatomical_id).filter((id) => id && canShowStructure(id));
    // STEP 06-B: 연출 중에는 지금 구조와 다음 구조의 이름만 보인다(화면이 이름표로 덮이지 않게)
    if (engine.director.active && !engine.director.off && game.view) {
      const near = new Set([game.view.current, ...game.view.candidates.map((c) => c.node)]);
      const few = game.lesson.nodes.filter((n) => near.has(n.node_id || n.id) && n.anatomical_id && ids.includes(n.anatomical_id)).map((n) => n.anatomical_id);
      const bl = engine.director.bodyLabels;
      engine.labels.setMajor(engine.director.labelsOff ? [] : bl ? (picking ? [] : bl.filter((id) => canShowStructure(id))) : [...new Set(few)]);
      engine.labels.setScope('major');
      return;
    }
    engine.labels.setMajor([...new Set(ids)]);
    engine.labels.setScope('major');
  }

  // STEP 06-B: 길 안내(전신 ▸ 장기 ▸ 규모)와 자동 카메라 재개
  engine.director.setNamePolicy(() => mode.id === 'guide' || game.state === 'completed' || (game.view && game.view.completed.length > 0));
  engine.director.onChange((kind, d) => {
    const bar = $('cine-bar');
    if (kind === 'mode') { applyLabels(); $('scale-ind').classList.toggle('off', ['BODY_OVERVIEW', 'REGION_APPROACH', 'RETURN_TO_BODY', 'PATH_FOLLOW'].includes(d.mode)); }
    if (kind === 'labels') applyLabels();
    if (kind === 'crumb') { bar.hidden = !engine.director.active; $('cine-crumb').textContent = d.list.join(' ▸ '); $('cine-crumb').title = d.note || ''; if (d.note) { const s = document.createElement('small'); s.textContent = d.note; $('cine-crumb').appendChild(s); } $('cine-crumb').classList.toggle('noted', !!d.note); }
    if (kind === 'drive') { $('cine-resume').hidden = d.auto && !d.userTook; bar.hidden = !engine.director.active; }
  });
  $('cine-resume').addEventListener('click', () => { $('opt-camera').value = 'auto'; game.setOption('cameraMode', 'auto'); game.resumeCamera(); });

  // ---------- 상태 변화 → 화면 ----------
  game.onChange((kind, data) => {
    if (kind === 'loading') { $('start-note').textContent = data.text; }
    if (kind === 'lesson') {
      $('pl-lesson').textContent = game.lesson.title;
      $('pl-system').textContent = game.lesson.system === 'cardiovascular' ? '심혈관계' : (game.lesson.system || '');
      const credits = engine.sceneInfo && engine.sceneInfo.credits;
      $('credits').hidden = !credits;
      $('credits').textContent = credits || '';
      $('start-note').textContent = game.lesson.verification_note || '';
      $('btn-start').disabled = false;
    }
    if (kind === 'complete') {
      ui.showDone(data.record, data.status);
      renderDoneButtons();
    }
    applyLabels();
    ui.renderAll(typing);
    if (['waiting_input', 'waiting_choice'].includes(game.state) && (kind === 'view' || kind === 'state')) typing.focus();
  });
  setInterval(() => { if (game.view && !['completed', 'ready', 'loading'].includes(game.state)) ui.renderStats(); }, 1000);

  // ---------- 시작 화면 ----------
  const modeBox = $('sel-mode');
  modeBox.innerHTML = '<legend class="muted">학습 모드</legend>';
  for (const m of Object.values(MODES)) {
    const lab = document.createElement('label');
    lab.innerHTML = `<input type="radio" name="mode" value="${m.id}"><span><b>${m.name_ko}</b><span>${m.desc}</span></span>`;
    if (m.id === mode.id) lab.querySelector('input').checked = true;
    modeBox.appendChild(lab);
  }
  try { const v = localStorage.getItem(PACE_KEY); if (['full', 'simple', 'free'].includes(v)) $('sel-pace').value = v; } catch (err) { /* 없음 */ }
  if (params.get('pace')) $('sel-pace').value = params.get('pace');
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { $('opt-reduced').checked = true; game.setOption('reducedMotion', true); }
  $('btn-start').addEventListener('click', async () => {
    const m = modeBox.querySelector('input:checked').value;
    setPace($('sel-pace').value);
    $('ov-start').hidden = true;
    await game.start(m);
  });

  function renderDoneButtons() {
    const box = $('done-btns');
    box.innerHTML = '';
    const b = (label, fn, cls = '') => { const x = document.createElement('button'); x.type = 'button'; x.textContent = label; if (cls) x.className = cls; x.addEventListener('click', fn); box.appendChild(x); };
    b('처음부터 다시', async () => { $('ov-done').hidden = true; await game.start(mode.id); }, 'primary');
    for (const m of Object.values(MODES)) if (m.id !== mode.id) b(`${m.name_ko} 모드로 시작`, async () => { $('ov-done').hidden = true; await game.start(m.id); });
    const sid = [...((game.view && game.view.completed) || [])].reverse().map((id) => game.nodeOf(id)).find((n) => n && n.anatomical_id && /^(ana|cv|reg)\./.test(n.anatomical_id));
    if (sid) b('관련 구조 탐색', () => { location.href = `explorer.html?scene=atlas&focus=${encodeURIComponent(sid.anatomical_id)}&mode=ghost`; });
    b('3D 자유 탐색', () => { $('ov-done').hidden = true; });
    b('학습 기록 CSV', () => $('btn-csv').click());
    b('홈으로', () => { location.href = 'index.html#/home'; });
  }

  // 콘텐츠 목록
  const index = await (await fetch(LESSONS_URL, { cache: 'no-cache' })).json();
  const sel = $('sel-lesson');
  // STEP 06: 목록·거르기는 index.json(자동 등록)만 본다. 검사·완주를 통과하지 못한 콘텐츠는 보이지 않는다(주소로 직접 열 때는 예외)
  const FLOW_KO = { ROUTE_FLOW: '이동 경로', CAUSAL_FLOW: '원인과 결과', STATE_FLOW: '상태 변화', MOLECULAR_FLOW: '분자·수용체', PARALLEL_FLOW: '동시에 일어나는 반응', FEEDBACK_FLOW: '되먹임', PATHOLOGY_FLOW: '병태', CLINICAL_FLOW: '간호술기', INTERACTIVE_SIMULATION: '상태 실험' };
  const DIFF_KO = { 1: '기초', 2: '기전', 3: '통합·임상' };
  const shown = (l) => l.playable !== false || l.id === params.get('lesson');
  const flt = { subject: $('flt-subject'), flow: $('flt-flow'), diff: $('flt-diff') };
  const fill = (el, rows) => { for (const [v, t] of [['', '전체'], ...rows]) { const o = document.createElement('option'); o.value = v; o.textContent = t; el.appendChild(o); } };
  fill(flt.subject, [...new Set(index.lessons.filter(shown).flatMap((l) => l.subjects || []))].sort().map((x) => [x, x]));
  fill(flt.flow, Object.entries(FLOW_KO).filter(([k]) => index.lessons.some((l) => shown(l) && (l.flow_types || []).includes(k))));
  fill(flt.diff, Object.entries(DIFF_KO));
  const match = (l) => (!flt.subject.value || (l.subjects || []).includes(flt.subject.value)) && (!flt.flow.value || (l.flow_types || []).includes(flt.flow.value)) && (!flt.diff.value || String(l.difficulty) === flt.diff.value);
  function listLessons() {
    const keep = sel.value;
    const list = index.lessons.filter((l) => shown(l) && match(l));
    sel.innerHTML = '';
    for (const l of list) {
      const o = document.createElement('option');
      o.value = l.url;
      o.textContent = `${l.system} · ${l.title}`;
      sel.appendChild(o);
    }
    if (!list.length) { const o = document.createElement('option'); o.textContent = '조건에 맞는 콘텐츠가 없습니다'; o.value = ''; sel.appendChild(o); }
    sel.value = list.some((l) => l.url === keep) ? keep : sel.options[0].value;
    return keep !== sel.value;
  }
  function lessonInfo() {
    const l = index.lessons.find((x) => x.url === sel.value);
    const before = l ? (l.prerequisites || []).map((id) => (index.lessons.find((x) => x.id === id) || {}).title).filter(Boolean) : [];
    $('lesson-info').textContent = !l || !l.flow_types ? '' : `${l.flow_types.map((f) => FLOW_KO[f]).join(' · ')} · 문제 ${l.questions}개(자료 근거 ${l.evidence.sourced}개)${l.status === 'PARTIALLY_PLAYABLE' ? ' · 자료 근거가 절반보다 적음' : ''}${before.length ? ` · 먼저 보면 좋은 학습: ${before.join(', ')}` : ''}`;
  }
  listLessons();
  for (const el of Object.values(flt)) el.addEventListener('change', async () => { if (listLessons()) sel.dispatchEvent(new Event('change')); });
  const want = params.get('lesson');
  const pick = index.lessons.find((l) => l.id === want) || index.lessons[0];
  sel.value = pick.url;
  lessonInfo();
  sel.addEventListener('change', async () => { $('btn-start').disabled = true; $('resume-box').hidden = true; lessonInfo(); if (sel.value) await game.loadLesson(sel.value); });

  // 모바일 키보드: 보이는 영역 높이에 맞춰 입력창이 가려지지 않게
  if (window.visualViewport) {
    const fit = () => { document.body.style.height = `${window.visualViewport.height}px`; };
    window.visualViewport.addEventListener('resize', fit);
    fit();
  }

  // STEP 05-E: Atlas에서 시작한 학습이면 원래 관찰 위치로 돌아가는 링크(explorer.html 상대 주소만 허용)
  if (params.get('from') === 'atlas') {
    const back = params.get('return') || '';
    const href = /^explorer\.html(\?[\w=&.%~-]*)?$/.test(back) ? back : 'explorer.html';
    $('btn-atlas').href = href;
    $('btn-atlas').hidden = false;
    const again = $('btn-atlas').cloneNode(true);
    again.id = 'btn-atlas-done';
    $('ov-done').querySelector('.card').appendChild(again);
  }

  // 위 HUD: 나가기(상세로)와 진행
  const hudTop = () => {
    const L = game.lesson; if (!L) return;
    $('pl-back').href = `index.html#/lesson/${encodeURIComponent(L.id)}`;
    const v = game.view; const pct = v ? Math.round((v.progress || 0) * 100) : 0;
    $('pl-prog').style.width = `${pct}%`; $('pl-prog').parentElement.setAttribute('aria-valuenow', String(pct));
    $('pl-count').textContent = v && game.state !== 'ready' ? `${pct}%` : '';
  };
  game.onChange(hudTop);
  // 움직임 줄이기: 설정 화면(Atlas 설정과 같은 값)
  if ((readAtlas().settings || {}).reducedMotion) { $('opt-reduced').checked = true; game.setOption('reducedMotion', true); }
  mode.all = Object.fromEntries(Object.values(MODES).map((m) => [m.id, m.name_ko]));
  engine.hideMicroLabels = () => mode.id !== 'guide' && game.state !== 'completed';
  const journey = createJourneyUi({ game, engine, mode, session });
  window.__play = { journey, engine, game, mode, session, logs, typing, cycle, physio };
  ui.renderAll(typing);
  await game.loadLesson(pick.url);
  // STEP 07-A 통합: 상세 화면에서 고른 모드·화면으로 바로 시작, 이어서 하기, 오답만 풀기
  const setModeRadio = (m) => { const r = modeBox.querySelector(`input[value="${m}"]`); if (r) r.checked = true; };
  if (game.state === 'ready') {
    if (params.get('review')) {
      $('ov-start').hidden = true;
      const ids = params.get('review').split(',').filter(Boolean);
      if (!await journey.startReview(ids, { back: 'index.html#/wrong' })) $('ov-start').hidden = false;
    } else if (params.get('resume') === '1') {
      const p = session.loadProgress(game.lesson.id).find((x) => x.mode === mode.id && (x.version || '') === (game.lesson.content_version || ''));
      if (p) { setModeRadio(mode.id); setPace($('sel-pace').value); $('ov-start').hidden = true; await game.resumeLesson(p); }
    } else if (params.get('autostart') === '1') { setPace($('sel-pace').value); $('ov-start').hidden = true; await game.start(mode.id); }
  }
}
