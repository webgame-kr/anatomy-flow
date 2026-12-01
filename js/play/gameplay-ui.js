// Play 화면 그리기 (STEP 03-D): 진행 패널, 학습 정보, 문제·피드백, 오버레이
// 표시할 이름은 모두 learning-mode 정책(canShowName)을 거친다 → 암기·추론 모드에서 정답이 새지 않게.

import { createQuestionPanel, choiceReasons } from './question-panel.js';

const $ = (id) => document.getElementById(id);
const STATUS_KO = {
  APPROXIMATE: '근사 경로', PENDING: '모델·경로 없음', CONCEPT: '개념', TEST: '테스트', VERIFIED: '검증됨',
  GEOMETRY_CHECKED: '기하 검사', ANATOMY_REVIEWED: '전공자 검토', CONCEPTUAL: '개념 모델',
};
const STATUS_TIP = {
  APPROXIMATE: '해부학적으로 검증되지 않은 근사 경로',
  PENDING: '3D 모델이나 이동 경로가 없어 개념으로만 진행',
  GEOMETRY_CHECKED: '모델 내강 안쪽인지 기하 검사만 통과한 경로. 해부학 전문가 검토는 받지 않았다',
  ANATOMY_REVIEWED: '전공자가 검토한 경로',
  CONCEPTUAL: '해부 모델이 없어 직접 만든 개념 장면. 실제 모양·비율과 다르다',
};
const VAR_LABEL = {
  oxygenation: ['산소 상태', { oxygenated: '산소가 많음 (교육용 표시)', deoxygenated: '산소가 적음 (교육용 표시)' }],
  current_circulation: ['순환', { pulmonary: '폐순환', systemic: '체순환' }],
  current_structure: ['현재 구조', {}],
  completed_cycles: ['완료한 순환', {}],
  laps: ['순환 횟수(laps)', {}],
};

export function createGameplayUi({ game, mode, session, engine, isLocked = () => false }) {
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };
  const nid = (n) => n.node_id || n.id;
  const panel = createQuestionPanel({ host: $('q-panel'), game, engine, mode });
  const nameOf = (n) => n.name_ko || n.ko;

  function badge(status) {
    const b = el('span', `vs ${status || ''}`, STATUS_KO[status] || status || '');
    b.title = STATUS_TIP[status] || '';
    return b;
  }

  // 고르지 않은 분기: 출발 노드를 지났고, 같은 출발의 다른 노드를 이미 골랐는데 이 노드는 안 간 경우
  function skippedSet(view, lesson) {
    const done = new Set(view.completed);
    const out = new Set();
    const byFrom = new Map();
    for (const e of lesson.edges) { const f = e.source_node || e.from; if (!byFrom.has(f)) byFrom.set(f, []); byFrom.get(f).push(e.target_node || e.to); }
    const open = new Set(view.candidates.map((c) => c.node));
    for (const [f, tos] of byFrom) {
      if (!done.has(f) || tos.length < 2) continue;
      if (!tos.some((t) => done.has(t))) continue;
      for (const t of tos) if (!done.has(t) && !open.has(t)) out.add(t);   // 아직 할 수 있는 병렬 갈래는 건너뛴 것이 아니다
    }
    return out;
  }

  function renderFlow() {
    const view = game.view;
    const lesson = game.lesson;
    const ol = $('flow-list');
    ol.innerHTML = '';
    if (!view || !lesson) return;
    const cand = new Set(view.candidates.map((c) => c.node));
    const skipped = skippedSet(view, lesson);
    for (const n of lesson.nodes) {
      const id = nid(n);
      const li = el('li');
      const done = view.completed.includes(id);
      const showName = mode.canShowName(view, id);
      let dot = '•';
      if (done) { li.classList.add('done'); dot = '✓'; }
      if (view.current === id) { li.classList.add('current'); dot = '▶'; }
      if (cand.has(id) && game.state !== 'completed') { li.classList.add('next'); dot = '?'; }
      if (skipped.has(id)) { li.classList.add('skipped'); dot = '–'; }
      if (!showName) li.classList.add('hidden-name');
      const visits = view.visits[id] || 0;
      li.append(el('span', 'mk', dot), el('span', 'nm', showName ? `${nameOf(n)}${visits > 1 ? ` ×${visits}` : ''}` : '? ? ?'));
      if (n.verification_status) li.appendChild(badge(n.verification_status));
      if (skipped.has(id)) li.title = '고르지 않은 분기 경로 (진행률에 포함하지 않음)';
      ol.appendChild(li);
    }
    $('flow-note').textContent = lesson.verification_note || '';
  }

  function fmtTime(s) {
    const m = Math.floor(s / 60);
    const r = Math.floor(s % 60);
    return `${m}:${String(r).padStart(2, '0')}`;
  }

  function renderStats() {
    const v = game.view;
    const kv = $('stats-kv');
    kv.innerHTML = '';
    if (!v) return;
    const acc = v.correct + v.wrong > 0 ? (v.correct / (v.correct + v.wrong)) * 100 : 0;
    const rows = [
      ['진행률', `${Math.round(v.progress * 100)}%`],
      ['정답률', `${acc.toFixed(1)}% (전체 시도)`],
      ['첫 시도', `${v.first_accuracy}% (${v.first_correct}/${v.questions})`],
      ['정답 · 오답', `${v.correct} · ${v.wrong}`],
      ['학습 시간', fmtTime(session.activeSeconds())],
      ['힌트', `${v.hints}회`],
    ];
    if (v.laps) rows.push(['순환 이동', `${v.laps}회`]);
    for (const [k, val] of rows) kv.append(el('dt', '', k), el('dd', '', val));
    $('st-progress-bar').style.width = `${Math.round(v.progress * 100)}%`;
    const vars = $('vars-kv');
    vars.innerHTML = '';
    const declared = Object.keys((game.lesson && game.lesson.variables) || {});
    for (const key of declared) {
      const custom = game.lesson && game.lesson.variable_labels && game.lesson.variable_labels[key];
      const [label, map] = VAR_LABEL[key] || [custom || key, {}];
      let value = v.vars[key];
      if (key === 'current_structure' && value === '') value = '-';
      vars.append(el('dt', '', label), el('dd', '', map[value] || String(value)));
    }
  }

  function renderQuestion() {
    const v = game.view;
    const box = $('q-lines');
    box.innerHTML = '';
    $('q-title').textContent = '';
    if (!v) { panel.clear(); return; }
    if (game.state === 'completed') { panel.clear(); $('q-title').textContent = '학습을 마쳤습니다.'; return; }
    const q = mode.question(v, v.candidates);
    const arriving = (game.phase === 'arrival' && !!game.lastExplain) || game.phase === 'intro';
    $('q-title').textContent = arriving ? '' : q.title;
    renderCue(arriving);
    document.querySelector('.pl-typing').classList.toggle('arriving', arriving);
    const hints = new Map((game.hints || []).map((h) => [h.node, h.hint]));
    for (const line of q.lines) {
      const li = el('li');
      li.appendChild(document.createTextNode(line.text));
      if (line.answer) li.appendChild(el('span', 'ans', `→ ${line.answer}`));
      if (line.tip && !hints.has(line.node)) li.appendChild(el('span', 'tip', `도움말: ${line.tip}`));
      if (line.seen) li.appendChild(el('span', 'vs', '다시 방문'));
      if (hints.has(line.node)) li.appendChild(el('span', 'hint', `힌트: ${hints.get(line.node)}`));
      box.appendChild(li);
    }
    panel.render(v.candidates);
  }

  const said = (n) => { const t = nameOf(n); return /^[\d.\s]+$/.test(t) ? '계산' : t; };
  const renderCueNow = () => { if (['waiting_input', 'waiting_choice'].includes(game.state)) renderCue(false); };
  // 질문 단서 줄: 지금 위치 · 다음 방향 / 작용 위치 / 지금 보는 곳. 이름은 이미 배운 것과 길 안내 정책을 거친 것만 쓴다
  function renderCue(arriving) {
    const box = $('q-cue'); const v = game.view;
    box.innerHTML = '';
    const chip = (cls, k, t) => { const s = el('span', `cue ${cls}`); s.append(el('b', '', k)); if (t) s.append(document.createTextNode(` ${t}`)); box.append(s); };
    if (arriving) {
      if (game.phase === 'intro') chip('at', '시작', '전신에서 학습할 곳으로 이동합니다'); else chip('at', '도착', said(game.lastExplain));
      const b = el('button', 'cue-next', '다음 문제 ▸'); b.type = 'button'; b.title = '바로 입력해도 다음 문제로 넘어갑니다'; b.addEventListener('click', () => game.showQuestion()); box.append(b);
      return;
    }
    if (!v || !v.candidates.length || !engine.director || !engine.director.active) return;
    engine.director.setAskMode(mode.id);
    const type = engine.director.askOf(game.nodeOf(v.candidates[0].node)).type;
    const cur = v.current ? game.nodeOf(v.current) : null;
    const place = [...$('cine-crumb').childNodes].filter((x) => x.nodeType === 3).map((x) => x.textContent).join('').split(' ▸ ').slice(1).join(' · ');
    if (type === 'next') { if (cur) chip('at', engine.director.askOf(cur).type === 'mechanism' ? '앞 단계' : '현재 위치', said(cur)); chip('to', v.candidates.length > 1 ? `→ 갈래 ${v.candidates.length}곳 중 하나` : '→ 다음 이동 대상을 묻습니다'); }
    else if (type === 'mechanism') { if (cur) chip('at', '앞 단계', said(cur)); if (place && place !== '학습 부위') chip('site', '작용 위치', place); chip('ask', '반응·기전을 묻습니다'); }
    else { if (place && place !== '학습 부위') chip('site', '지금 보는 곳', place); chip('ask', '이 구조의 이름을 묻습니다'); }
  }

  function renderExplain() {
    const n = game.lastExplain;
    const box = $('explain');
    box.hidden = !n;
    if (!n) return;
    // 좁은 화면에서는 3D를 가리지 않게 접어 두고 시작한다(누르면 펼친다)
    if (!box.dataset.init) { box.dataset.init = '1'; box.classList.toggle('fold', window.matchMedia('(max-width: 820px)').matches); }
    box.innerHTML = '';
    const en = n.name_en || n.en || '';
    const hd = el('button', 'ex-h', en && en !== nameOf(n) ? `${nameOf(n)} · ${en}` : nameOf(n));
    hd.type = 'button';
    hd.title = '누르면 접기·펼치기';
    hd.addEventListener('click', () => box.classList.toggle('fold'));
    box.append(hd);
    if (n.explanation) box.append(el('p', '', n.explanation));
    const why = choiceReasons(n.question);
    if (why.length) { const ul = el('ul', 'q-why'); for (const w of why) ul.append(el('li', w.correct ? 'ok' : '', `${w.correct ? '○' : '×'} ${w.text} — ${w.why}`)); box.append(ul); }
    const st = el('p', 'note');
    st.append('3D 상태: ', badge(n.verification_status));
    const lc = n.lecture_check;
    if (lc && lc.refs && lc.refs.length) st.append(` · 자료 근거 ${lc.refs.length}곳`);
    box.append(st);
  }

  function renderFeedback() {
    const f = game.feedback;
    const box = $('feedback');
    box.className = `feedback ${f ? f.kind : ''}`;
    box.textContent = f ? f.text : '';
  }

  // 입력 가능 상태와 버튼
  function renderControls(typing) {
    const s = game.state;
    // STEP 04-C: 자유 실험·자동 관찰(다른 생리 문맥) 중에는 입력하지 않는다
    const canType = (s === 'waiting_input' || s === 'waiting_choice') && !isLocked();
    typing.lock(!canType);
    $('answer').disabled = !canType && s !== 'checking' && s !== 'transitioning';
    $('btn-hint').disabled = !canType;
    $('btn-clear').disabled = !canType;
    $('btn-reveal').hidden = mode.id === 'guide';
    $('btn-reveal').disabled = !canType;
    $('btn-pause').disabled = !['waiting_input', 'waiting_choice', 'transitioning', 'paused'].includes(s);
    $('btn-pause').textContent = s === 'paused' ? '계속하기' : '일시정지';
    $('btn-end').disabled = !['waiting_input', 'waiting_choice', 'transitioning', 'paused', 'error'].includes(s);
    const status = { checking: '판정 중…', transitioning: '이동 중…', loading: '불러오는 중…', paused: '일시정지' }[s];
    $('pl-status').hidden = !status;
    $('pl-status').textContent = status || '';
    $('ov-pause').hidden = s !== 'paused';
    const err = s === 'error';
    $('ov-error').hidden = !err;
    if (err) {
      $('err-text').textContent = game.feedback ? game.feedback.text : '오류';
      const fatal = game.failure && game.failure.fatal;
      $('btn-retry').hidden = fatal;
      $('btn-recover').hidden = fatal;
      document.body.classList.toggle('fatal-error', !!fatal);
      $('btn-err-restart').textContent = fatal ? '다시 시도' : '처음부터';
    }
    $('pl-mode').textContent = `${mode.info.name_ko} 모드`;
  }

  function renderAll(typing) {
    renderFlow();
    renderStats();
    renderQuestion();
    renderExplain();
    renderFeedback();
    renderControls(typing);
  }

  function showDone(rec, status) {
    const v = game.view;
    const lesson = game.lesson;
    $('ov-done').hidden = false;
    $('done-title').textContent = status === 'quit' ? '학습 종료 (미완료)' : `학습 완료: ${lesson.title.replace(/ \(생리 상태.*?\)$/, '')}`;
    const kv = $('done-kv');
    kv.innerHTML = '';
    const r = rec || {};
    const rows = [
      ['기전', lesson.title.replace(/ \(생리 상태.*?\)$/, '')],
      ['완료 여부', status === 'quit' ? '중간 종료' : (v.end_reason === 'goal' ? '완료' : v.end_reason)],
      ['학습 모드', mode.info.name_ko],
      ['총 학습 시간', `${fmtTime(r.active_learning_time || session.activeSeconds())} (일시정지 제외)`],
      ['정답률', `${r.accuracy ?? 0}% (정답 ${v.correct} / 전체 제출 ${v.correct + v.wrong})`],
      ['첫 시도 정답률', `${r.first_attempt_accuracy ?? v.first_accuracy}% (${v.first_correct} / ${v.questions}문제)`],
      ['오답 횟수', String(v.wrong)],
      ['힌트 사용', `${v.hints}회`],
      ['학습한 구조', `${v.completed.length}개`],
    ];
    for (const [k, val] of rows) kv.append(el('dt', '', k), el('dd', '', val));
    const wrong = Object.keys(v.wrong_nodes || {}).map((id) => game.nodeOf(id)).filter(Boolean).map(nameOf);
    $('done-wrong').textContent = wrong.length ? wrong.join(', ') : '없음';
    const ol = $('done-review');
    ol.innerHTML = '';
    for (const id of v.completed) {
      const n = game.nodeOf(id);
      if (!n) continue;
      const li = el('li');
      li.append(el('b', '', `${nameOf(n)} `), el('span', 'muted', `${n.name_en || n.en || ''} `), badge(n.verification_status));
      if (n.explanation) li.append(el('div', '', n.explanation));
      ol.appendChild(li);
    }
    $('done-save').textContent = rec ? (rec.saved ? '학습 기록을 이 브라우저(LocalStorage)에 저장했습니다.' : `기록을 저장하지 못했습니다: ${rec.saveError || ''}`) : '기록을 계산하지 못했습니다.';
  }

  return { renderAll, renderStats, showDone, badge, renderCueNow };
}
