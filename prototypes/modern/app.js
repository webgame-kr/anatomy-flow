import { load, lessonDoc, recOf, route, go, esc, SUBJECTS, ORGANS, DIFF, thumb, embed, closeFrame, startLesson, lastResult, palette, filter } from '../shared/proto.js';

const data = await load();
const app = document.getElementById('app');
const pal = palette(data, { onPick: (x) => go(x.kind === '기전' ? `lesson/${x.id}` : `organ/${x.id}`) });
const st = { q: '', subject: '', system: '', type: '', diff: '', done: '' };
const name = (id) => { const t = data.termOf(id); return `${t.ko}${t.alt && t.alt !== t.ko ? `(${t.alt})` : ''}`; };
const I = { home: '<path d="M4 11l8-7 8 7v9H4z"/>', library: '<path d="M4 5h6v14H4zM14 5h6v14h-6z"/>', atlas: '<circle cx="12" cy="6" r="2.5"/><path d="M12 8.5V15m-5-4.5h10M12 15l-3 6m3-6l3 6"/>', records: '<path d="M5 20V10m7 10V4m7 16v-7"/>', find: '<circle cx="11" cy="11" r="6"/><path d="M16 16l4 4"/>' };
const NAV = [['home', '홈'], ['library', '학습'], ['atlas', 'Atlas'], ['records', '기록']];
const isCur = (k) => { const s = route().screen; return s === k || (k === 'library' && ['lesson', 'flow', 'result'].includes(s)) || (k === 'atlas' && s === 'organ'); };
function shell(body) {
  app.innerHTML = `<div class="app"><nav class="rail" aria-label="주 메뉴"><b>NF 3D</b>${NAV.map(([k, n]) => `<a href="#/${k}" ${isCur(k) ? 'aria-current="page"' : ''}><svg viewBox="0 0 24 24" aria-hidden="true">${I[k]}</svg>${n}</a>`).join('')}<span class="sp"></span><button id="find"><svg viewBox="0 0 24 24" aria-hidden="true">${I.find}</svg>검색</button></nav><main class="main">${body}</main></div><nav class="bottom" aria-label="아래 메뉴">${NAV.map(([k, n]) => `<a href="#/${k}" ${isCur(k) ? 'aria-current="page"' : ''}>${n}</a>`).join('')}</nav>`;
  document.getElementById('find').onclick = () => pal.open();
  document.body.classList.toggle('flowing', route().screen === 'flow');
}
const item = (l) => `<a class="item" href="#/lesson/${l.id}"><img src="${thumb(l.id)}" alt="" loading="lazy"><div><b>${esc(l.short)}</b><small>${esc(l.type.slice(0, 2).join(' · '))} · 문제 ${l.questions}개 · ${DIFF[l.difficulty] || ''}</small></div><span class="mu">${recOf(data, l.id).length ? '해 봄' : ''}</span></a>`;
const S = {
  home() {
    const last = data.recs[data.recs.length - 1]; const cur = (last && data.byId.get(last.lesson_id || last.id)) || data.byId.get('cv.blood_circulation');
    shell(`<div class="in"><h1>${last ? '이어서 공부해요' : '혈액순환부터 시작해 보세요'}</h1><section class="cont"><img src="${thumb(cur.id)}" alt=""><div><b>${esc(cur.short)}</b><span class="mu">${esc(cur.system)} · 문제 ${cur.questions}개</span><a class="btn pri" href="#/lesson/${cur.id}" style="margin-top:8px">${last ? '이어서 하기' : '시작하기'}</a></div></section>
      <h2>과목</h2><div class="subs">${SUBJECTS.map((s) => { const n = data.lessons.filter((l) => (l.subjects || []).includes(s)).length; return `<a href="#/library/${encodeURIComponent(s)}" class="${n ? '' : 'off'}"><b>${s}</b><span class="mu">${n ? `${n}개` : '준비 중'}</span></a>`; }).join('')}</div>
      <div class="two"><div><h2>최근 학습</h2>${data.recs.length ? data.recs.slice(-4).reverse().map((r) => `<a class="line" href="#/lesson/${r.lesson_id || r.id}"><span>${esc((data.byId.get(r.lesson_id || r.id) || {}).short || '')}</span></a>`).join('') : '<p class="empty">아직 기록이 없어요. 한 번 풀면 여기에 남습니다.</p>'}</div><div><h2>오답 복습</h2><p class="empty">틀린 문제가 생기면 여기서 다시 풀 수 있어요.</p></div></div></div>`);
  },
  library(sub) {
    st.subject = sub ? decodeURIComponent(sub) : ''; st.q = '';
    const has = SUBJECTS.filter((s) => data.lessons.some((l) => (l.subjects || []).includes(s)));
    shell(`<div class="in"><h1>${st.subject || '학습'}</h1><input class="search" id="q" type="search" placeholder="기전 이름으로 찾기" aria-label="이름으로 찾기"><div class="tabs" role="tablist"><button role="tab" data-s="" aria-selected="${!st.subject}">전체</button>${has.map((s) => `<button role="tab" data-s="${s}" aria-selected="${st.subject === s}">${s}</button>`).join('')}</div><div id="ls"></div></div>`);
    const draw = () => { const l = filter(data.lessons, st, data); const by = new Map(); for (const x of l) { const k = x.chapter || x.system; by.set(k, [...(by.get(k) || []), x]); } document.getElementById('ls').innerHTML = [...by].map(([k, v]) => `<section class="unit"><h2>${esc(k)}</h2>${v.map(item).join('')}</section>`).join('') || '<p class="empty">조건에 맞는 기전이 없어요.</p>'; };
    document.getElementById('q').oninput = (e) => { st.q = e.target.value; draw(); };
    for (const b of app.querySelectorAll('[role=tab]')) b.onclick = () => { st.subject = b.dataset.s; for (const x of app.querySelectorAll('[role=tab]')) x.setAttribute('aria-selected', String(x === b)); draw(); };
    draw();
  },
  async lesson(id) {
    const l = data.byId.get(id); if (!l) return go('library');
    const d = await lessonDoc(l); const org = [...new Set(d.nodes.map((n) => n.anatomical_id).filter((x) => x && data.terms[x]))].slice(0, 6);
    shell(`<div class="in"><p class="mu" style="margin:0 0 6px"><a href="#/library">학습</a> · ${esc(l.chapter || l.system)}</p><h1>${esc(l.short)}</h1><div class="det"><div><img class="pic" src="${thumb(id)}" alt="">
      ${d.objectives && d.objectives.length ? `<h2 style="margin-top:0">배우는 것</h2><ul class="goal">${d.objectives.map((o) => `<li>${esc(o)}</li>`).join('')}</ul>` : ''}${org.length ? `<h2>나오는 구조</h2><p style="margin:0">${org.map((o) => `<a href="#/organ/${o}" style="color:var(--ac);margin-right:14px">${esc(name(o))}</a>`).join('')}</p>` : ''}
      <h2>정보</h2><dl class="kv"><dt>과목</dt><dd>${esc((l.subjects || []).join(', '))}</dd><dt>방식</dt><dd>${esc(l.type.join(', '))}</dd><dt>단계 · 문제</dt><dd>${d.nodes.length}단계 · ${l.questions}문제</dd><dt>난이도</dt><dd>${DIFF[l.difficulty] || ''}</dd><dt>근거</dt><dd>${l.evidence ? `문제 ${l.evidence.sourced}개에 자료 쪽이 있음` : ''} · 전문가 검토 전</dd></dl></div>
      <form class="start" id="go"><fieldset><legend>어떻게 공부할까요?</legend>${[['guide', '가이드', '정답과 설명을 보면서'], ['memory', '암기', '정답을 숨기고'], ['reasoning', '기전 추론', '왜 그런지 묻는 문제']].map(([k, n, s], i) => `<label class="pick"><input type="radio" name="m" value="${k}" ${i ? '' : 'checked'}><span>${n}<small>${s}</small></span></label>`).join('')}</fieldset><fieldset><legend>화면</legend>${[['full', '몰입', '전신에서 따라가기'], ['simple', '빠른 학습', '짧은 카메라']].map(([k, n, s], i) => `<label class="pick"><input type="radio" name="p" value="${k}" ${i ? '' : 'checked'}><span>${n}<small>${s}</small></span></label>`).join('')}</fieldset><button class="btn pri" style="width:100%">학습 시작</button></form></div></div>`);
    document.getElementById('go').onsubmit = (e) => { e.preventDefault(); const f = new FormData(e.target); go(`flow/${id}/${f.get('m')}/${f.get('p')}`); };
  },
  atlas() { shell('<div style="height:100%" id="h"></div>'); embed(document.getElementById('h'), 'explorer.html?scene=atlas&demo=1', 'atlas.css'); },
  async organ(id) {
    const t = data.termOf(id); const tt = data.terms[id] || {}; const ls = []; for (const l of data.lessons) { try { const d = await lessonDoc(l); if (d.nodes.some((n) => n.anatomical_id === id)) ls.push(l); } catch (e) { /* 뺀다 */ } }
    shell(`<div class="org"><div id="h"></div><aside><h1 style="margin:0">${esc(name(id))}</h1><p class="mu" style="margin:2px 0 18px">${esc((tt.la || [])[0] || '')}${t.pending ? ' · 이름 검토 대기' : ''}</p><h2 style="margin-top:0">이 구조로 공부하기</h2>${ls.map((l) => `<a class="line" href="#/lesson/${l.id}"><span>${esc(l.short)}</span><span class="mu">${l.questions}문제</span></a>`).join('') || '<p class="empty">아직 없어요.</p>'}<h2>다른 구조</h2>${ORGANS.filter((o) => o !== id).map((o) => `<a href="#/organ/${o}" style="color:var(--ac);margin:0 14px 6px 0;display:inline-block">${esc(data.termOf(o).ko)}</a>`).join('')}</aside></div>`);
    embed(document.getElementById('h'), `explorer.html?scene=atlas&demo=1&focus=${id}&mode=ghost`, 'organ.css');
  },
  flow(arg) {
    const [id, mode = 'guide', pace = 'full'] = arg.split('/'); const l = data.byId.get(id);
    app.innerHTML = `<div class="stage"><header><a class="btn" href="#/lesson/${id}" aria-label="나가기">✕</a><span class="p" role="progressbar" aria-label="진행"><i id="pg"></i></span><span class="mu" id="pt"></span><span style="flex:1"></span><span class="mu">${esc(l.short)}</span></header><div id="h"></div></div>`;
    document.body.classList.add('flowing');
    startLesson(document.getElementById('h'), id, { mode, pace, css: 'flow.css', onState: (s, P) => { if (!P || !P.game.view) return; const n = (P.game.lesson.nodes || []).length; const k = P.game.view.completed.length; const a = document.getElementById('pg'); if (a) { a.style.width = `${Math.min(100, (k / n) * 100)}%`; document.getElementById('pt').textContent = `${k} / ${n}`; } }, onDone: () => go('result') });
  },
  result() {
    const r = lastResult(); const l = r && data.byId.get(r.id);
    shell(`<div class="in">${r ? `<h1>${esc(l.short)}</h1><div class="res"><dl class="kv">${r.kv.filter(([a]) => !/^기전$/.test(a)).map(([a, b]) => `<dt>${esc(a)}</dt><dd>${esc(b)}</dd>`).join('')}</dl><div><h2 style="margin-top:0">${r.wrongCount ? '틀린 것부터 다시' : '모두 맞았어요'}</h2><p class="mu">${esc(r.wrong || '')}</p><a class="btn pri" href="#/flow/${r.id}/${r.mode}/simple">다시 학습</a> <a class="btn" href="#/lesson/${r.id}">구조 살펴보기</a></div></div>` : '<h1>끝낸 학습이 없어요</h1><p class="mu">이 탭에서 끝까지 풀면 실제 결과가 나옵니다.</p><a class="btn pri" href="#/flow/cv.cardiac_cycle/guide/simple">짧은 기전으로 해 보기 (6단계)</a>'}</div>`);
  },
  records() { shell(`<div class="in"><h1>학습 기록</h1>${data.recs.length ? data.recs.slice().reverse().map((r) => `<div class="line"><span>${esc((data.byId.get(r.lesson_id || r.id) || {}).short || r.lesson_id || r.id)}</span><span class="mu">${esc(r.mode || '')} ${esc(r.accuracy ?? '')}</span></div>`).join('') : '<p class="empty">아직 기록이 없어요.</p>'}</div>`); },
};
function render() { closeFrame(); const r = route(); (S[r.screen] || S.home)(r.arg); document.title = `시안 C · ${r.screen}`; }
addEventListener('hashchange', render);
render();
