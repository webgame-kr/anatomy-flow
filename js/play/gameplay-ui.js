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
      const b = el('button', 'cue-next', '다음 문제'); b.type = 'button'; b.title = '바로 입력해도 다음 문제로 넘어갑니다'; b.addEventListener('click', () => game.showQuestion());
      b.insertAdjacentHTML('beforeend', '<svg class="ui-ic s16" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>');
      if (game.phase === 'intro') { chip('at', '시작', '전신에서 학습할 곳으로 이동합니다'); box.append(b); return; }
      // V3 정답 상태: 방금 맞힌 구조(이미 배운 이름만)와 설명
      const n = game.lastExplain; const en = n.name_en || n.en || '';
      const card = el('div', 'q-right');
      card.innerHTML = '<span class="qr-ok" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>';
      const t = el('div', 'qr-t'); t.append(el('span', 'qr-k', '정답 · 도착')); const nm = el('span', 'qr-n'); nm.append(el('b', '', said(n))); if (en && en !== said(n)) nm.append(el('i', '', en)); t.append(nm); card.append(t);
      box.append(card);
      if (n.explanation) box.append(el('p', 'qr-x', n.explanation));
      const row = el('div', 'qr-b'); b.classList.add('primary'); row.append(b); box.append(row);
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
    // V3: 아이콘 + 글자(일시정지 ↔ 계속하기)
    $('btn-pause').innerHTML = s === 'paused' ? '<svg class="ui-ic s16" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10-6.5z"/></svg>계속하기' : '<svg class="ui-ic s16" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5v14M15 5v14"/></svg>일시정지';
    $('btn-pause').setAttribute('aria-pressed', String(s === 'paused'));
    $('btn-end').disabled = !['waiting_input', 'waiting_choice', 'transitioning', 'paused', 'error'].includes(s);
    const status = { checking: '판정 중…', transitioning: '이동 중…', loading: '불러오는 중…', paused: '일시정지' }[s];
    $('pl-status').hidden = !status;
    if (!(document.body.classList.contains('booting') && s === 'loading')) $('pl-status').textContent = status || '';   // 처음 불러오는 동안은 안내 창(V3) 글자를 둔다
    $('ov-pause').hidden = s !== 'paused';
    if (s === 'paused' && $('pause-step')) $('pause-step').textContent = $('pl-loc').textContent ? `지금 위치: ${$('pl-loc').textContent.replace(/^·\s*/, '')}` : '';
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
    // V3 결과: 머리(완료·제목·모드·시간) · 다음 행동(오답) · 요약 띠(정답률 원 + 숫자) · 단계별 복습 카드 · 아래 고정 단추
    const v = game.view;
    const lesson = game.lesson;
    const title = lesson.title.replace(/ \(생리 상태.*?\)$/, '');
    $('ov-done').hidden = false;
    $('done-title').textContent = status === 'quit' ? `학습 종료 (미완료): ${title}` : title;
    $('done-badge').classList.toggle('quit', status === 'quit');
    $('done-badge').querySelector('span').textContent = status === 'quit' ? '중간 종료' : '학습 완료';
    const r = rec || {};
    $('done-meta').innerHTML = '';
    $('done-meta').append(`${mode.info.name_ko} 모드 · 학습 시간 `, el('b', 'ui-mono', fmtTime(r.active_learning_time || session.activeSeconds())), ' (일시정지 제외)');
    const acc = Math.max(0, Math.min(100, Number(r.accuracy ?? 0)));
    $('done-ring').innerHTML = `<svg viewBox="0 0 120 120" role="img" aria-label="정답률 ${acc}%"><circle cx="60" cy="60" r="50" class="tr"/><circle cx="60" cy="60" r="50" class="fg" stroke-dasharray="${(acc / 100) * 314.16} 314.16" transform="rotate(-90 60 60)"/></svg><span><b class="ui-mono">${acc}</b><small>정답률 %</small></span>`;
    const kv = $('done-kv');
    kv.innerHTML = '';
    const rows = [
      ['제출', `${v.correct} / ${v.correct + v.wrong}`, '', '정답 / 전체'],
      ['첫 시도 정답률', String(r.first_attempt_accuracy ?? v.first_accuracy), '%', `${v.first_correct} / ${v.questions}문제`],
      ['오답', String(v.wrong), '회', ''],
      ['힌트 사용', String(v.hints), '회', ''],
      ['학습한 구조', String(v.completed.length), '개', ''],
    ];
    for (const [k, val, u, sub] of rows) { const d = el('div', 'dn-st'); const dd = el('dd'); dd.append(el('b', 'ui-mono', val)); if (u) dd.append(el('small', '', u)); d.append(el('dt', '', k), dd); if (sub) d.append(el('p', '', sub)); kv.append(d); }
    const wrong = Object.keys(v.wrong_nodes || {}).map((id) => game.nodeOf(id)).filter(Boolean).map(nameOf);
    $('done-wrong').textContent = wrong.length ? `${wrong.length}개: ${wrong.join(', ')}` : '없음';
    $('done-next').classList.toggle('warn', !!wrong.length);
    const box = $('done-review');
    const row = (id) => {
      const n = game.nodeOf(id); if (!n) return null;
      const li = el('li'); li.dataset.node = id;
      li.innerHTML = '<span class="ck" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>';
      const t = el('div', 'tx'); const h = el('div', 'nm'); h.append(el('b', '', nameOf(n)));
      const en = n.name_en || n.en || ''; if (en && en !== nameOf(n)) h.append(el('i', '', en));
      h.append(badge(n.verification_status)); t.append(h);
      if (n.explanation) t.append(el('p', '', n.explanation));
      li.append(t); return li;
    };
    const draw = (groups) => {
      box.innerHTML = '';
      const done = v.completed.filter((id) => game.nodeOf(id));
      const used = new Set();
      const cards = (groups || []).map((g, gi) => ({ name: g.name, no: gi + 1, ids: done.filter((id) => g.nodes.includes(id)), total: g.nodes.length })).filter((c) => c.ids.length);
      for (const c of cards) for (const id of c.ids) used.add(id);
      const rest = done.filter((id) => !used.has(id));
      if (rest.length) cards.push({ name: cards.length ? '그 밖의 구조' : '학습한 구조', no: cards.length + 1, ids: rest, total: rest.length });
      box.classList.toggle('one', cards.length === 1);
      for (const c of cards) {
        const sec = el('section', 'dn-card'); const hd = el('header');
        hd.append(el('span', 'no ui-mono', String(c.no).padStart(2, '0')), el('b', '', c.name), el('span', 'ui-tag ok', `${c.ids.length} / ${c.total}`));
        const ol = el('ol'); for (const id of c.ids) { const li = row(id); if (li) ol.append(li); }
        sec.append(hd, ol); box.append(sec);
      }
      if (game.onDoneRows) game.onDoneRows();
    };
    draw(null);
    fetch('content/hud/lessons.json').then((x) => x.json()).then((d) => { const h = d.lessons[lesson.id]; if (h && h.groups.length && !$('ov-done').hidden) draw(h.groups); }).catch(() => {});
    $('done-save').textContent = rec ? (rec.saved ? '학습 기록을 이 브라우저(LocalStorage)에 저장했습니다.' : `기록을 저장하지 못했습니다: ${rec.saveError || ''}`) : '기록을 계산하지 못했습니다.';
  }

  return { renderAll, renderStats, showDone, badge, renderCueNow };
}
