// Play 화면 시작점 (STEP 03-D): 엔진·학습 모드·세션·컨트롤러·UI 연결
// 학습 규칙은 Python(lesson.py)에 있고, 여기서는 화면과 입력만 연결한다.

import { icon } from '../ui/icons.js';
import { checkWebGL, createPlayEngine, DEFAULT_WALL_OPACITY } from './play-engine.js';
import { createGameplayController } from './gameplay-controller.js';
import { createGameplayUi } from './gameplay-ui.js';
import { createCyclePanel } from './cycle-panel.js';
import { createPhysiologyMonitor } from '../physiology/physiology-monitor.js';
import { expandNumbers } from './question-panel.js';
import { createLearningMode, MODES } from './learning-mode.js';
import { createAnswerMask } from './answer-mask.js';
import { createPanelDock } from './panel-dock.js';
import { createLoadNotice } from '../app/load-notice.js';
import { createMechanismHud } from './mechanism-hud.js';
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
  $('ov-start').hidden = true; document.body.appendChild($('fatal'));
  $('fatal').innerHTML = `<h2>이 환경에서는 3D 화면을 표시할 수 없습니다</h2><p>${gl.reason}</p><p>크롬·엣지·사파리 최신 버전에서 열거나, 브라우저 설정에서 그래픽(하드웨어) 가속을 켜 주세요.</p><p class="row btns"><button type="button" onclick="location.reload()">다시 시도</button> <a class="btn" href="index.html#/library">목록으로</a></p>`;
} else {
  boot().catch((err) => {
    $('ov-start').hidden = true; document.body.classList.remove('booting'); document.body.appendChild($('fatal'));
    $('fatal').hidden = false;
    $('fatal').innerHTML = `<h2>학습 화면을 시작하지 못했습니다</h2><p>${String(err.message || err)}</p><p class="row btns"><button type="button" onclick="location.reload()">다시 시도</button> <a class="btn" href="index.html#/library">목록으로</a></p>`;
  });
}

async function boot() {
  const mode = createLearningMode(params.get('mode') || 'guide');
  // 바로 시작하는 주소에서는 시작 창을 잠깐 보였다 숨기지 않는다
  if (['autostart', 'resume'].some((k) => params.get(k) === '1') || params.get('review')) { $('ov-start').hidden = true; document.body.classList.add('booting'); $('pl-status').hidden = false; $('pl-status').innerHTML = '<b>3D 장면을 준비하고 있습니다</b><span>3D 모형과 학습 내용을 불러오는 중</span>'; }
  const booted = () => document.body.classList.remove('booting');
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
  const usingPanel = () => { const a = document.activeElement; return !!(a && a.closest && a.closest('#settings, .pl-side, .cc-panel, .overlay, .nf-menu, #nf-eval')); };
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
  // 도착 장면을 보는 중에 입력을 시작하면 바로 다음 문항과 그 장면으로 넘어간다(빈 Enter도 같다)
  input.addEventListener('input', () => { if (game.phase !== 'question') game.showQuestion(); });
  input.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' && !ev.isComposing && game.phase !== 'question' && !input.value.trim()) { ev.preventDefault(); ev.stopImmediatePropagation(); game.showQuestion(); } }, true);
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
  $('btn-end').addEventListener('click', () => { $('ov-end').hidden = false; $('btn-end-no').focus(); });
  $('btn-end-no').addEventListener('click', () => { $('ov-end').hidden = true; typing.focus(); });
  $('btn-end-yes').addEventListener('click', () => { $('ov-end').hidden = true; game.end(); });
  $('btn-settings').addEventListener('click', () => { const s = $('settings'); s.hidden = !s.hidden; $('btn-settings').setAttribute('aria-expanded', String(!s.hidden)); });
  // 옆 서랍은 한 번에 하나만 연다. Esc로 닫고 입력창으로 돌아간다
  const drawer = (id) => { for (const [b, d] of [['tg-flow', 'pl-flow'], ['tg-stats', 'pl-stats']]) { const on = d === id && !$(d).classList.contains('open'); $(d).classList.toggle('open', on); $(b).setAttribute('aria-expanded', String(on)); } };
  $('tg-flow').addEventListener('click', () => drawer('pl-flow'));
  $('tg-stats').addEventListener('click', () => drawer('pl-stats'));
  window.addEventListener('keydown', (ev) => {
    if (ev.key !== 'Escape' || ev.isComposing || ev.keyCode === 229) return;
    if (!$('ov-end').hidden) { $('ov-end').hidden = true; typing.focus(); return; }
    if (!$('settings').hidden) { $('btn-settings').click(); typing.focus(); return; }
    if (document.querySelector('.pl-side.open')) { drawer(null); typing.focus(); }
  });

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
  // 정답 뒤 자동 넘김(기본 꺼짐: 설명을 읽고 직접 넘긴다)
  const NEXT_KEY = 'nurseflow.play.autonext';
  $('opt-autonext').addEventListener('change', (ev) => { game.setOption('autoNext', ev.target.checked); try { localStorage.setItem(NEXT_KEY, ev.target.checked ? '1' : '0'); } catch (err) { /* 저장 못 해도 됨 */ } });
  try { if (localStorage.getItem(NEXT_KEY) === '1') { $('opt-autonext').checked = true; game.setOption('autoNext', true); } } catch (err) { /* 없음 */ }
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
    if (kind === 'loading') { $('start-note').textContent = data.text; if (document.body.classList.contains('booting')) { $('pl-status').innerHTML = ''; const b = document.createElement('b'); b.textContent = '3D 장면을 준비하고 있습니다'; const sm = document.createElement('span'); sm.textContent = data.text; $('pl-status').append(b, sm); } }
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
    if (['waiting_input', 'waiting_choice'].includes(game.state) && (kind === 'view' || kind === 'state') && !usingPanel()) typing.focus();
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
    // V3: 처음부터 다시 · 다른 모드 · 3D 자유 탐색 | (글자 단추) 학습 기록 CSV · 콘텐츠 목록 · 홈으로
    b('처음부터 다시', async () => { $('ov-done').hidden = true; await game.start(mode.id); });
    for (const m of Object.values(MODES)) if (m.id !== mode.id) b(`${m.name_ko} 모드로 시작`, async () => { $('ov-done').hidden = true; await game.start(m.id); });
    const sid = [...((game.view && game.view.completed) || [])].reverse().map((id) => game.nodeOf(id)).find((n) => n && n.anatomical_id && /^(ana|cv|reg)\./.test(n.anatomical_id));
    if (sid) b('관련 구조 탐색', () => { location.href = `explorer.html?scene=atlas&focus=${encodeURIComponent(sid.anatomical_id)}&mode=ghost`; });
    b('3D 자유 탐색', () => { $('ov-done').hidden = true; });
    const sp = document.createElement('span'); sp.className = 'dn-fill'; box.appendChild(sp);
    b('학습 기록 CSV', () => $('btn-csv').click(), 'ghost');
    b('콘텐츠 목록', () => { location.href = 'index.html#/library'; }, 'ghost');
    b('홈으로', () => { location.href = 'index.html#/home'; }, 'ghost');
    // 다음 행동 상자: 오답이 있으면 [오답만 다시 풀기], 없으면 다음 모드 하나
    const nb = document.querySelector('#done-next .dn-nb'); for (const x of nb.querySelectorAll('.dn-go')) x.remove();
    const wr = Object.keys((game.view && game.view.wrong_nodes) || {}).length;
    const nextMode = { guide: 'memory', memory: 'reasoning' }[mode.id];
    if (!wr && nextMode && MODES[nextMode]) { const x = document.createElement('button'); x.type = 'button'; x.className = 'primary dn-go'; x.textContent = `${MODES[nextMode].name_ko} 모드로 시작`; x.addEventListener('click', async () => { $('ov-done').hidden = true; await game.start(nextMode); }); nb.appendChild(x); }
  }

  // 콘텐츠 목록
  const index = await (await fetch(LESSONS_URL, { cache: 'no-cache' })).json();
  const sel = $('sel-lesson');
  // STEP 06: 목록·거르기는 index.json(자동 등록)만 본다. 검사·완주를 통과하지 못한 콘텐츠는 보이지 않는다(주소로 직접 열 때는 예외)
  const FLOW_KO = { ROUTE_FLOW: '이동 경로', CAUSAL_FLOW: '원인과 결과', STATE_FLOW: '상태 변화', MOLECULAR_FLOW: '분자·수용체', PARALLEL_FLOW: '동시에 일어나는 반응', FEEDBACK_FLOW: '되먹임', PATHOLOGY_FLOW: '병태', CLINICAL_FLOW: '간호술기', INTERACTIVE_SIMULATION: '상태 실험' };
  const DIFF_KO = { 1: '기초', 2: '기전', 3: '통합·임상' };
  const shown = (l) => l.status !== 'PRIVATE' && (l.playable !== false || l.id === params.get('lesson'));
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
  if (want && !index.lessons.some((l) => l.id === want && l.status !== 'PRIVATE')) {   // 비공개 콘텐츠는 주소로도 열지 않는다
    $('ov-start').hidden = true; booted(); document.body.appendChild($('fatal')); $('fatal').hidden = false;
    $('fatal').innerHTML = '<h2>없는 콘텐츠입니다</h2><p>주소의 콘텐츠 이름이 바뀌었거나 지워졌습니다.</p><p><a class="btn" href="index.html#/library">목록에서 고르기</a></p>';
    return;
  }
  const pick = index.lessons.find((l) => l.id === want) || index.lessons[0];
  sel.value = pick.url;
  lessonInfo();
  sel.addEventListener('change', async () => { $('btn-start').disabled = true; $('resume-box').hidden = true; lessonInfo(); if (sel.value) await game.loadLesson(sel.value); });

  // 모바일 키보드: 보이는 영역 높이에 맞춰 입력창이 가려지지 않게
  if (window.visualViewport) {
    // 화면 전체를 쓰는 3D는 그대로 두고, 입력판만 키보드 위로 올린다
    const fit = () => { const vv = window.visualViewport; document.body.style.height = `${vv.height}px`; const kb = Math.max(0, Math.round(window.innerHeight - vv.height - vv.offsetTop)); document.body.style.setProperty('--kb', `${kb > 60 && vv.scale < 1.05 ? kb : 0}px`); };
    window.visualViewport.addEventListener('scroll', fit);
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

  // 카메라·표시 설정 기억: 사용자가 바꾼 값만 nurseflow.app.v1.play에 둔다
  const KEEP = ['opt-camera', 'opt-cine', 'opt-camspeed', 'opt-actorspeed', 'opt-path', 'opt-labels', 'opt-opacity'];
  const kept = (window.nfApp && window.nfApp.get('play', {})) || {};
  for (const id of KEEP) {
    const n = $(id); if (!n) continue;
    const box = n.type === 'checkbox';
    if (kept[id] !== undefined && (box || n.tagName !== 'SELECT' || [...n.options].some((o) => o.value === kept[id]))) { if (box) n.checked = !!kept[id]; else n.value = kept[id]; n.dispatchEvent(new Event(n.type === 'range' ? 'input' : 'change', { bubbles: true })); }
    n.addEventListener('change', (ev) => { if (!ev.isTrusted && !window.__nfKeepAll) return; kept[id] = box ? n.checked : n.value; if (window.nfApp) window.nfApp.set('play', kept); });
  }
  // 지금 위치(카메라가 보는 곳)는 아래 글자를 그대로 옮긴다. 모드별 정답 가리기는 그 글자를 만드는 곳에서 한다
  new MutationObserver(() => { if (game.view && game.phase === 'question' && ui.renderCueNow) ui.renderCueNow(); const c = $('cine-crumb').cloneNode(true); for (const s of c.querySelectorAll('small')) s.remove(); $('pl-loc').textContent = c.textContent; }).observe($('cine-crumb'), { childList: true, characterData: true, subtree: true });
  // 정답 가리기: 해설·제목·이름표처럼 정답이 섞여 나올 수 있는 글자
  const mask = createAnswerMask({ game, mode, roots: ['viewport', 'q-cue', 'pl-lesson', 'pl-loc', 'flow-note', 'flow-list', 'vars-kv', 'stats-kv'].map($).filter(Boolean) });
  // 위 HUD: 나가기(상세로)와 진행
  const hudTop = () => {
    const L = game.lesson; if (!L) return;
    $('pl-lesson').textContent = L.title.replace(/ \(생리 상태.*?\)$/, '');
    $('pl-back').href = `index.html#/lesson/${encodeURIComponent(L.id)}`;
    const v = game.view; const pct = v ? Math.round((v.progress || 0) * 100) : 0;
    $('pl-prog').style.width = `${pct}%`; $('pl-prog').parentElement.setAttribute('aria-valuenow', String(pct));
    $('pl-count').textContent = v && game.state !== 'ready' ? `${pct}%` : '';
  };
  game.onChange(() => { hudTop(); mask.refresh(); if (['waiting_input', 'waiting_choice', 'transitioning', 'error'].includes(game.state)) booted(); });
  // 움직임 줄이기: 설정 화면(Atlas 설정과 같은 값)
  if ((readAtlas().settings || {}).reducedMotion) { $('opt-reduced').checked = true; game.setOption('reducedMotion', true); }
  mode.all = Object.fromEntries(Object.values(MODES).map((m) => [m.id, m.name_ko]));
  engine.hideMicroLabels = () => mode.id !== 'guide' && game.state !== 'completed';
  // V3: 위 막대 단추 아이콘, 출처 줄은 한 줄(누르면 전문)
  for (const [id, ic] of [['btn-pause', 'pause'], ['btn-settings', 'settings'], ['tg-stats', 'info'], ['tg-flow', 'list']]) { const b = $(id); if (b && !b.querySelector('svg')) b.insertAdjacentHTML('afterbegin', icon(ic, 's16')); }
  if ($('pl-back') && $('pl-back').textContent.trim() === '←') $('pl-back').innerHTML = icon('back');
  { const c = $('credits'); c.title = '눌러서 출처 전문 보기'; c.setAttribute('role', 'button'); c.tabIndex = 0; const t = () => c.classList.toggle('full'); c.addEventListener('click', t); c.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); t(); } }); }
  // V3: 일시정지 창의 학습 종료, 개발자 링크는 로컬 개발에서만
  if ($('btn-pause-end')) $('btn-pause-end').addEventListener('click', () => $('btn-end').click());
  if (!/^(localhost|127\.0\.0\.1)$/.test(location.hostname)) for (const a of document.querySelectorAll('.dev-only')) a.hidden = true;
  const mechHud = createMechanismHud({ game, engine, mode });
  const journey = createJourneyUi({ game, engine, mode, session });
  const dock = createPanelDock({ mechHud });
  const notice = createLoadNotice({ status: engine.status, loader: engine.loader, home: 'index.html#/library', host: document.body });
  engine.onGraphics = (k) => { if (k === 'lost') { notice.error('WEBGL_LOST'); } else notice.clear(); };
  window.__play = { dock, notice, mask, mechHud, journey, engine, game, mode, session, logs, typing, cycle, physio };
  ui.renderAll(typing);
  await game.loadLesson(pick.url);
  // STEP 07-A 통합: 상세 화면에서 고른 모드·화면으로 바로 시작, 이어서 하기, 오답만 풀기
  const setModeRadio = (m) => { const r = modeBox.querySelector(`input[value="${m}"]`); if (r) r.checked = true; };
  if (game.state === 'ready') {
    if (params.get('review')) {
      $('ov-start').hidden = true;
      const ids = params.get('review').split(',').filter(Boolean);
      if (!await journey.startReview(ids, { back: 'index.html#/wrong' })) $('ov-start').hidden = false;
      booted();
    } else if (params.get('resume') === '1') {
      const p = session.loadProgress(game.lesson.id).find((x) => x.mode === mode.id && (x.version || '') === (game.lesson.content_version || ''));
      if (p) { setModeRadio(mode.id); setPace($('sel-pace').value); $('ov-start').hidden = true; await game.resumeLesson(p); } else $('ov-start').hidden = false;      // 저장된 자리가 없으면 시작 창
      booted();
    } else if (params.get('autostart') === '1') { setPace($('sel-pace').value); $('ov-start').hidden = true; await game.start(mode.id); }
  }
}
