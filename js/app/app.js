// 홈·탐색·상세·오답·기록·설정 (index.html). 3D를 불러오지 않는다 — 학습은 play.html, 구조는 explorer.html에서 연다.
import { load, loadTerms, nameOf, records, recOf, progress, progressOf, wrongItems, wrongAll, favLessons, toggleFav, lessonDoc, filter, playUrl, palette, SCENE_KO, atlasStore, setAtlasSetting, esc, date, dur, SUBJECTS, DIFF, MODE_KO, thumb } from './data.js';
import { mountShell } from './shell.js';
import { toast } from './toast.js';
import { TERM_MODES } from '../anatomy/terminology.js';

const main = document.getElementById('app');
let data;
try { data = await load(); } catch (e) { main.innerHTML = '<div class="in"><h1>학습 목록을 불러오지 못했습니다</h1><p class="mu">인터넷 연결을 확인하고 다시 열어 주세요.</p><button class="btn pri" onclick="location.reload()">다시 시도</button></div>'; throw e; }
const atlasUrl = (id) => `explorer.html?scene=atlas&focus=${encodeURIComponent(id)}&mode=ghost`;
const go = (p) => { location.hash = `#/${p}`; };
const pal = palette(data, { onPick: (x) => { if (x.kind.endsWith('기전')) go(`lesson/${x.id}`); else location.href = atlasUrl(x.id); } });
const route = () => { const [s, ...a] = location.hash.replace(/^#\/?/, '').split('/'); return { screen: s || 'home', arg: a.length ? decodeURIComponent(a.join('/')) : null }; };
// 탐색 조건과 스크롤은 이 탭에서 기억한다(학습을 끝내고 돌아왔을 때 같은 자리)
const st = { q: '', subject: '', system: '', chapter: '', type: '', scene: '', diff: '', done: '', fav: '', view: 'list' };
try { Object.assign(st, JSON.parse(sessionStorage.getItem('nurseflow.library') || '{}')); } catch (e) { /* 기본값 */ }
const keepSt = () => { try { sessionStorage.setItem('nurseflow.library', JSON.stringify({ ...st, y: window.scrollY })); } catch (e) { /* 저장 못 해도 됨 */ } };
addEventListener('pagehide', () => { if (route().screen === 'library') keepSt(); });
const img = (l, eager) => `<img src="${thumb(l.id)}" alt="" ${eager ? '' : 'loading="lazy"'} onerror="this.style.visibility='hidden'">`;
const star = (id) => `<button type="button" class="star" data-fav="${id}" aria-pressed="${favLessons().includes(id)}" aria-label="즐겨찾기">${favLessons().includes(id) ? '★' : '☆'}</button>`;
main.addEventListener('click', (e) => { const b = e.target.closest('[data-fav]'); if (!b) return; e.preventDefault(); e.stopPropagation(); const on = toggleFav(b.dataset.fav); b.textContent = on ? '★' : '☆'; b.setAttribute('aria-pressed', String(on)); toast(on ? '즐겨찾기에 넣었습니다' : '즐겨찾기에서 뺐습니다'); });
const item = (l) => { const r = recOf(l.id); const p = progressOf(l.id, l.version)[0]; return `<div class="iw">${star(l.id)}<a class="item" href="#/lesson/${l.id}">${img(l)}<div><b>${esc(l.short)}</b><small>${esc(l.type.slice(0, 2).join(' · '))} · 문제 ${l.questions}개 · ${DIFF[l.difficulty] || ''}${l.status === 'PARTIALLY_PLAYABLE' ? ' · 자료 근거 일부' : ''}</small>${l.scene ? `<small class="sc-${l.scene}">${SCENE_KO[l.scene]}</small>` : ''}</div><span class="mu">${p ? `진행 ${Math.round((p.progress || 0) * 100)}%` : r.some((x) => x.completion_status === 'completed') ? '완료' : ''}</span></a></div>`; };
const line = (l, right, href) => `<a class="line" href="${href || `#/lesson/${l.id}`}"><span>${esc(l.short)}</span><span class="mu">${esc(right)}</span></a>`;

const exportAll = () => { const o = {}; for (const k of ['nurseflow.records.v2', 'nurseflow.progress.v1', 'nurseflow.review.v1', 'nurseflow.atlas.v1', 'nurseflow.app.v1']) { try { o[k] = JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { o[k] = null; } } const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(o, null, 1)], { type: 'application/json' })); a.download = 'nurseflow-records.json'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); toast('파일로 저장했습니다'); };
const exportCsv = () => { const q = (x) => `"${String(x ?? '').replace(/"/g, '""')}"`; const rows = [['날짜', '기전', '모드', '상태', '정답률', '맞힘', '틀림', '힌트', '시간(초)'], ...records().map((r) => [r.start_time, r.title || r.content_id, MODE_KO[r.learning_mode] || r.learning_mode, r.completion_status, r.accuracy, r.correct_count, r.wrong_count, r.hint_count, Math.round(Number(r.active_learning_time) || 0)])]; const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['\ufeff' + rows.map((r) => r.map(q).join(',')).join('\r\n')], { type: 'text/csv' })); a.download = 'nurseflow-records.csv'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); toast('파일로 저장했습니다'); };
const S = {
  home() {
    const p = progress().filter((x) => data.byId.has(x.lesson)).sort((a, b) => String(b.at || '').localeCompare(String(a.at || '')))[0];
    const rec = records(); const last = [...rec].reverse().find((r) => data.byId.has(r.content_id));
    const cur = p ? data.byId.get(p.lesson) : last ? data.byId.get(last.content_id) : data.byId.get('cv.blood_circulation') || data.lessons[0];
    const wrong = wrongItems(); const seen = atlasStore().recent || [];
    const recent = []; for (const r of [...rec].reverse()) if (data.byId.has(r.content_id) && !recent.some((x) => x.content_id === r.content_id)) recent.push(r);
    const first = !p && !last;
    const sec = rec.reduce((s, r) => s + (Number(r.active_learning_time) || 0), 0);
    main.innerHTML = `<div class="in"><h1>${p ? '이어서 하기' : last ? '마지막으로 배운 기전' : '무엇부터 볼까요?'}</h1>
      ${first ? `<div class="begin"><a href="#/lesson/cv.blood_circulation">${img(data.byId.get('cv.blood_circulation') || cur, true)}<b>혈액을 따라 온몸 돌기</b><span class="mu">처음이라면 여기서. 심장·폐·온몸을 따라가며 답을 입력합니다.</span></a><a href="#/library">${img(data.byId.get('cv.raas') || cur, true)}<b>시험 범위에서 고르기</b><span class="mu">과목·단원별 기전 ${data.lessons.length}개</span></a><a href="explorer.html">${img(data.byId.get('cv.hemodynamics') || cur, true)}<b>구조부터 살펴보기</b><span class="mu">전신 해부학 Atlas</span></a></div>` : `<section class="cont">${img(cur, true)}<div><b>${esc(cur.short)}</b><span class="mu">${esc(cur.system)} · 문제 ${cur.questions}개${p ? ` · ${MODE_KO[p.mode] || ''} ${Math.round((p.progress || 0) * 100)}%` : ''}</span><span class="row">${p ? `<a class="btn pri" href="${playUrl(cur.id, { mode: p.mode, resume: true })}">이어서 하기</a>` : ''}<a class="btn ${p ? '' : 'pri'}" href="#/lesson/${cur.id}">${p ? '자세히' : '다시 보기'}</a></span></div></section>`}
      <h2>과목</h2><div class="subs">${SUBJECTS.map((s) => { const n = data.lessons.filter((l) => (l.subjects || []).includes(s)).length; return n ? `<a href="#/library/${encodeURIComponent(s)}"><b>${s}</b><span class="mu">${n}개</span></a>` : `<span class="off"><b>${s}</b><span>준비 중</span></span>`; }).join('')}</div>
      <div class="two"><div><h2>최근 학습</h2>${recent.slice(0, 4).map((r) => line(data.byId.get(r.content_id), `${MODE_KO[r.learning_mode] || ''} ${date(r.start_time)}`)).join('') || '<p class="empty">아직 기록이 없어요. 한 번 풀면 여기에 남습니다.</p>'}</div>
      <div><h2>학습 기록</h2>${rec.length ? `<a class="line" href="#/records"><span>${rec.length}번 · ${dur(sec)}</span><span class="mu">기록 보기</span></a>` : '<p class="empty">아직 없어요.</p>'}${favLessons().filter((x) => data.byId.has(x)).length ? `<h2>즐겨찾기</h2>${favLessons().filter((x) => data.byId.has(x)).slice(0, 4).map((x) => line(data.byId.get(x), data.byId.get(x).system)).join('')}` : ''}<h2>오답 복습</h2>${wrong.length ? `<a class="line" href="#/wrong"><span>다시 풀 문제 ${wrong.length}개</span><span class="mu">오답 노트</span></a>` : '<p class="empty">틀린 문제가 생기면 여기서 다시 풀 수 있어요.</p>'}
      <h2>해부학 Atlas</h2>${seen.slice(0, 3).map((x) => `<a class="line" href="${atlasUrl(x.id)}"><span>${esc(x.name || x.id)}</span><span class="mu">최근 관찰</span></a>`).join('')}<a class="line" href="explorer.html"><span>전신 3D 열기</span><span class="mu">11개 계통</span></a></div></div>
      <p class="foot mu">교육용 모델입니다. 실제 환자의 진단·치료에 쓰지 않습니다. 전문가 검토 전 내용이 있습니다. 기록은 이 브라우저에만 저장됩니다. 3D 모형: BodyParts3D © DBCLS CC BY 4.0, Z-Anatomy CC BY-SA 4.0, HuBMAP HRA CC BY 4.0.</p></div>`;
  },
  library(sub) {
    if (sub !== null) st.subject = sub;
    const y0 = st.y || 0;
    const has = SUBJECTS.filter((s) => data.lessons.some((l) => (l.subjects || []).includes(s)));
    const opts = (k, all, o, f = (x) => x) => `<select data-k="${k}" aria-label="${all}"><option value="">${all}</option>${o.map((x) => `<option value="${esc(x)}" ${st[k] === x ? 'selected' : ''}>${esc(f(x))}</option>`).join('')}</select>`;
    main.innerHTML = `<div class="in"><div class="uh"><h1>기전 학습</h1><span class="seg" role="group" aria-label="보기"><button type="button" data-v="list">목록</button><button type="button" data-v="grid">그림</button></span></div><div class="filters"><input class="search" id="q" type="search" placeholder="기전 이름으로 찾기" aria-label="이름으로 찾기" value="${esc(st.q)}">${opts('chapter', '모든 단원', [...new Set(data.lessons.map((l) => l.chapter).filter(Boolean))])}${opts('system', '모든 계통', [...new Set(data.lessons.map((l) => l.system))])}${opts('type', '모든 방식', [...new Set(data.lessons.flatMap((l) => l.type))])}${opts('scene', '모든 장면', ['body', 'models'], (x) => SCENE_KO[x])}${opts('diff', '모든 난이도', ['1', '2', '3'].filter((d) => data.lessons.some((l) => String(l.difficulty) === d)), (x) => DIFF[x])}${opts('done', '완료 여부', ['y', 'n'], (x) => (x === 'y' ? '완료함' : '안 함'))}${opts('fav', '즐겨찾기', ['y'], () => '★ 만')}</div>
      <div class="tabs" role="tablist" aria-label="과목"><button role="tab" data-s="" aria-selected="${!st.subject}">전체</button>${has.map((s) => `<button role="tab" data-s="${s}" aria-selected="${st.subject === s}">${s}</button>`).join('')}</div><div id="ls" aria-live="polite"></div></div>`;
    const draw = () => { const l = filter(data.lessons, st); const by = new Map(); for (const x of l) { const k = x.chapter || x.system; by.set(k, [...(by.get(k) || []), x]); } 
      const on = Object.entries(st).some(([k, v]) => v && !['view', 'y', 'q'].includes(k)) || st.q;
      const box = document.getElementById('ls'); box.className = st.view;
      box.innerHTML = `<p class="mu cnt">${l.length}개${on ? ' · <button type="button" class="lnk" id="clr">조건 지우기</button>' : ''}</p>${[...by].map(([k, v]) => `<section class="unit"><h2>${esc(k)}</h2><div class="us">${v.map(item).join('')}</div></section>`).join('') || '<p class="empty">조건에 맞는 기전이 없어요.</p>'}${data.pending.length ? `<section class="unit"><h2>준비 중</h2>${data.pending.map((x) => `<p class="line off"><span>${esc(x.title)}</span><span class="mu">아직 학습할 수 없음</span></p>`).join('')}</section>` : ''}`;
      const c = document.getElementById('clr'); if (c) c.onclick = () => { for (const k of Object.keys(st)) if (k !== 'view') st[k] = ''; keepSt(); if (route().arg) go('library'); else S.library(null); };
      for (const b of main.querySelectorAll('[data-v]')) b.setAttribute('aria-pressed', String(b.dataset.v === st.view));
      keepSt();
    };
    for (const b of main.querySelectorAll('[data-v]')) b.onclick = () => { st.view = b.dataset.v; draw(); };
    document.getElementById('q').oninput = (e) => { st.q = e.target.value; draw(); };
    for (const s of main.querySelectorAll('select[data-k]')) s.onchange = () => { st[s.dataset.k] = s.value; draw(); };
    for (const b of main.querySelectorAll('[role=tab]')) b.onclick = () => { st.subject = b.dataset.s; for (const x of main.querySelectorAll('[role=tab]')) x.setAttribute('aria-selected', String(x === b)); draw(); };
    draw();
    if (y0) requestAnimationFrame(() => window.scrollTo(0, y0));
  },
  async lesson(id) {
    const l = data.byId.get(id); if (!l) { toast('없는 콘텐츠라 목록으로 옮겼습니다', { ms: 4000 }); go('library'); return; }
    let d;
    try { [d] = await Promise.all([lessonDoc(l), loadTerms(data)]); } catch (e) { main.innerHTML = '<div class="in"><h1>콘텐츠를 불러오지 못했습니다</h1><p class="mu">네트워크를 확인하고 다시 열어 주세요.</p><a class="btn" href="#/library">목록으로</a></div>'; return; }
    if (route().arg !== id) return;
    const org = [...new Set(d.nodes.map((n) => n.anatomical_id).filter((x) => x && data.terms[x]))].slice(0, 8);
    const rec = recOf(id); const ps = progressOf(id, d.content_version); const best = rec.filter((r) => r.completion_status === 'completed');
    const bt = (l.prerequisites || []).map((x) => data.byId.get(x)).filter(Boolean);
    const dm = window.nfApp.get('mode', 'guide'); let pace = 'full'; try { pace = localStorage.getItem('nurseflow.play.pace') || 'full'; } catch (e) { /* 기본 */ }
    main.innerHTML = `<div class="in"><p class="mu crumb"><a href="#/library">기전 학습</a> · ${esc(l.chapter || l.system)}</p><div class="uh"><h1>${esc(l.short)}</h1>${star(id)}</div><div class="det"><div><div class="pic">${img(l, true)}</div>
      ${d.objectives && d.objectives.length ? `<h2>배우는 것</h2><ul class="goal">${d.objectives.map((o) => `<li>${esc(o)}</li>`).join('')}</ul>` : ''}
      ${bt.length ? `<h2>먼저 보면 좋은 것</h2>${bt.map((x) => line(x, x.system)).join('')}` : ''}
      ${org.length ? `<h2>나오는 구조</h2><p class="links">${org.map((o) => { const n = nameOf(data, o); return `<a href="${atlasUrl(o)}">${esc(n.ko)}${n.alt ? `(${esc(n.alt)})` : ''}${n.pending ? '†' : ''}</a>`; }).join('')}</p>${org.some((o) => nameOf(data, o).pending) ? '<p class="mu small">† 이름 검토 대기</p>' : ''}` : ''}
      <h2>정보</h2><dl class="kv"><dt>계통</dt><dd>${esc(l.system)}</dd><dt>과목</dt><dd>${esc((l.subjects || []).join(', '))}</dd><dt>방식</dt><dd>${esc(l.type.join(', '))}</dd>${l.scene ? `<dt>장면</dt><dd>${SCENE_KO[l.scene]}${l.scene === 'models' ? ' · 확대 모형은 장기 안의 실제 위치가 아닙니다' : ''}</dd>` : ''}<dt>단계 · 문제</dt><dd>${d.nodes.length}단계 · ${l.questions}문제</dd><dt>난이도</dt><dd>${DIFF[l.difficulty] || ''}</dd><dt>근거</dt><dd>${l.evidence ? `${l.evidence.total}문제 가운데 ${l.evidence.sourced}문제에 자료 쪽이 있음` : '—'} · 전문가 검토 전</dd><dt>내 기록</dt><dd>${rec.length ? `${rec.length}회 학습${best.length ? ` · 최고 정답률 ${Math.max(...best.map((r) => r.accuracy))}%` : ''}` : '아직 없음'}</dd></dl>
      ${d.verification_note ? `<h2>알아 둘 점</h2><p class="mu note">${esc(d.verification_note)}</p>` : ''}</div>
      <form class="start" id="go">${ps.map((p) => `<a class="btn pri wide" href="${playUrl(id, { mode: p.mode, resume: true })}">이어서 하기 · ${MODE_KO[p.mode] || ''} ${Math.round((p.progress || 0) * 100)}%</a>`).join('')}
      <fieldset><legend>어떻게 공부할까요?</legend>${[['guide', '가이드', '정답과 설명을 보면서'], ['memory', '암기', '정답을 숨기고'], ['reasoning', '기전 추론', '왜 그런지 묻는 문제']].map(([k, n, s]) => `<label class="pick"><input type="radio" name="m" value="${k}" ${k === dm ? 'checked' : ''}><span>${n}<small>${s}</small></span></label>`).join('')}</fieldset>
      <fieldset><legend>화면</legend>${[['full', '몰입', '전신에서 따라가기'], ['simple', '빠른 학습', '짧은 카메라'], ['free', '자유 보기', '카메라를 직접']].map(([k, n, s]) => `<label class="pick"><input type="radio" name="p" value="${k}" ${k === pace ? 'checked' : ''}><span>${n}<small>${s}</small></span></label>`).join('')}</fieldset><button class="btn ${ps.length ? '' : 'pri'} wide">${ps.length ? '처음부터 시작' : '학습 시작'}</button></form></div></div>`;
    document.getElementById('go').onsubmit = (e) => { e.preventDefault(); const f = new FormData(e.target); location.href = playUrl(id, { mode: f.get('m') || 'guide', pace: f.get('p') || 'full' }); };
  },
  async wrong() {
    const all = wrongAll().filter((x) => data.byId.has(x.lesson)); const todo = all.filter((x) => !x.fixed); const old = all.filter((x) => x.fixed);
    const aw = Object.values(atlasStore().wrong || {}); const by = ['lesson', 'subject', 'count', 'recent'].includes(st.wby) ? st.wby : 'lesson';
    main.innerHTML = `<div class="in"><div class="uh"><h1>오답 노트</h1><span class="seg" role="group" aria-label="묶는 방식">${[['lesson', '기전'], ['subject', '과목'], ['count', '많이 틀림'], ['recent', '최근']].map(([k, n]) => `<button type="button" data-by="${k}" aria-pressed="${k === by}">${n}</button>`).join('')}</span></div>${todo.length ? '<div id="ls"><p class="mu">불러오는 중…</p></div>' : '<p class="empty">다시 풀 문제가 없어요.</p>'}${old.length ? `<h2>복습에서 맞힌 문제</h2><div id="ok">${old.length}개</div>` : ''}${aw.length ? `<h2>해부학 퀴즈 오답</h2><a class="line" href="explorer.html?quiz=1"><span>다시 볼 구조 ${aw.length}개</span><span class="mu">퀴즈 열기</span></a>` : ''}</div>`;
    for (const x of main.querySelectorAll('[data-by]')) x.onclick = () => { st.wby = x.dataset.by; keepSt(); S.wrong(); };
    if (!all.length) return;
    const ds = new Map();
    await Promise.all([...new Set(all.map((x) => x.lesson))].map(async (id) => { try { ds.set(id, await lessonDoc(data.byId.get(id))); } catch (e) { /* 이름 없이 건너뛴다 */ } }));
    if (route().screen !== 'wrong') return;
    const nodeOf = (x) => { const d = ds.get(x.lesson); return d && d.nodes.find((y) => y.node_id === x.node); };
    const hist = (x) => (x.review.log.length ? ` · 복습 ${x.review.log.length}번(맞힘 ${x.review.log.filter((r) => r.ok).length})` : '');
    const row = (x, withName) => { const n = nodeOf(x); return n ? `<label class="wr"><input type="checkbox" data-l="${x.lesson}" value="${x.node}" checked><span><b>${esc(n.prompt)}</b><small class="mu">${withName ? `${esc(data.byId.get(x.lesson).short)} · ` : ''}${x.count}번 틀림 · ${date(x.last)}${x.texts.length ? ` · 쓴 답: ${esc(x.texts.slice(0, 2).join(', '))}` : ''}${hist(x)}</small></span>${n.anatomical_id ? `<a class="mu" href="${atlasUrl(n.anatomical_id)}">구조 보기</a>` : ''}</label>` : ''; };
    const g = new Map(); const put = (k, x) => g.set(k, [...(g.get(k) || []), x]);
    for (const x of todo) { if (by === 'lesson') put(data.byId.get(x.lesson).short, x); else if (by === 'subject') for (const s of (data.byId.get(x.lesson).subjects || []).slice(0, 1)) put(s, x); else put(by === 'count' ? '많이 틀린 순서' : '최근에 틀린 순서', x); }
    if (by === 'count') for (const [k, v] of g) g.set(k, v.sort((p, q) => q.count - p.count));
    const box = document.getElementById('ls');
    if (box) {
      box.innerHTML = [...g].map(([k, v]) => { const r = v.map((x) => row(x, by !== 'lesson')).join(''); return r ? `<section class="unit" data-g><div class="uh"><h2>${esc(k)}</h2><button class="btn" type="button">고른 문제 풀기</button></div>${r}</section>` : ''; }).join('') || '<p class="empty">콘텐츠가 바뀌어 다시 풀 문제가 없어요.</p>';
      // 한 번에 한 기전씩 푼다(모형을 바꿔야 하므로). 여러 기전을 골랐으면 첫 기전부터
      for (const s of box.querySelectorAll('[data-g]')) s.querySelector('button').onclick = () => { const on = [...s.querySelectorAll('input:checked')]; if (!on.length) { toast('풀 문제를 고르세요'); return; } const id = on[0].dataset.l; const same = on.filter((i) => i.dataset.l === id); location.href = playUrl(id, { review: same.map((i) => i.value) }); };
    }
    const ok = document.getElementById('ok');
    if (ok) ok.innerHTML = old.slice(0, 40).map((x) => { const n = nodeOf(x); return n ? `<p class="line"><span>${esc(n.prompt)}</span><span class="mu">${date(x.review.t)}에 맞힘${hist(x)}</span></p>` : ''; }).join('');
  },
  records() {
    const rec = [...records()].reverse(); const done = rec.filter((r) => r.completion_status === 'completed');
    const time = rec.reduce((s, r) => s + (Number(r.active_learning_time) || 0), 0); const c = rec.reduce((s, r) => s + (r.correct_count || 0), 0); const w = rec.reduce((s, r) => s + (r.wrong_count || 0), 0);
    const lessonsDone = new Set(done.map((r) => r.content_id));
    main.innerHTML = `<div class="in"><h1>학습 기록</h1>${rec.length ? `<dl class="sum"><div><dt>학습 시간</dt><dd>${dur(time)}</dd></div><div><dt>완료한 기전</dt><dd>${lessonsDone.size} / ${data.lessons.length}</dd></div><div><dt>정답률</dt><dd>${c + w ? `${Math.round((c / (c + w)) * 1000) / 10}%` : '—'}</dd></div><div><dt>학습 횟수</dt><dd>${rec.length}</dd></div><div><dt>맞힌 문제 · 틀린 답</dt><dd>${c} · ${w}</dd></div></dl><p class="row"><button class="btn" type="button" id="csv">표로 내려받기(CSV)</button><button class="btn" type="button" id="js">전체 자료 내려받기(JSON)</button></p>
      <h2>과목별</h2><table><tbody>${SUBJECTS.map((s) => { const all = data.lessons.filter((l) => (l.subjects || []).includes(s)); const n = all.filter((l) => lessonsDone.has(l.id)).length; return all.length ? `<tr><td>${s}</td><td class="mu r">${n} / ${all.length}개 완료</td></tr>` : ''; }).join('')}</tbody></table>
      <h2>최근 활동</h2><div class="sc"><table><thead><tr><th>기전</th><th>모드</th><th>정답률</th><th>시간</th><th>날짜</th></tr></thead><tbody>${rec.slice(0, 60).map((r) => `<tr><td>${data.byId.has(r.content_id) ? `<a href="#/lesson/${r.content_id}">${esc(data.byId.get(r.content_id).short)}</a>` : esc(r.title || r.content_id)}</td><td>${MODE_KO[r.learning_mode] || ''}</td><td>${r.accuracy ?? '—'}%</td><td>${dur(r.active_learning_time)}</td><td>${date(r.start_time)}${r.completion_status === 'completed' ? '' : ' · 중단'}</td></tr>`).join('')}</tbody></table></div>` : '<p class="empty">아직 기록이 없어요. 기전 하나를 풀면 시간과 정답률이 여기에 남습니다.</p><a class="btn pri" href="#/library">기전 고르기</a>'}</div>`;
    for (const [k, f] of [['csv', exportCsv], ['js', exportAll]]) { const n = document.getElementById(k); if (n) n.onclick = f; }
  },
  settings() {
    const K = window.nfApp.get('play', {}) || {};
    const A = atlasStore().settings || {}; let q = 'auto'; let pace = 'full'; try { q = localStorage.getItem('nf3d.quality') || 'auto'; pace = localStorage.getItem('nurseflow.play.pace') || 'full'; } catch (e) { /* 기본값 */ }
    const sel = (id, label, opts, v, note = '') => `<label class="set"><span>${label}${note ? `<small class="mu">${note}</small>` : ''}</span><select id="${id}">${opts.map(([k, n]) => `<option value="${k}" ${k === v ? 'selected' : ''}>${n}</option>`).join('')}</select></label>`;
    main.innerHTML = `<div class="in narrow"><h1>설정</h1><h2>모양</h2>${sel('s-theme', '밝기', [['light', '밝게'], ['dark', '어둡게'], ['system', '기기 설정 따름']], window.nfApp.get('theme', 'light'), '기전 학습 화면은 3D를 위해 늘 어둡습니다.')}
      <h2>그래픽</h2>${sel('s-q', '3D 품질', [['auto', '자동'], ['low', '낮음'], ['medium', '보통'], ['high', '높음'], ['ultra', '매우 높음']], q)}
      <h2>카메라</h2>${sel('s-pace', '화면 방식', [['full', '몰입'], ['simple', '빠른 학습'], ['free', '자유 보기']], pace)}${sel('s-auto', '자동 카메라', [['auto', '따라가기'], ['free', '직접 움직이기']], K['opt-camera'] || 'auto', '자동 확대와 추적을 함께 켜고 끕니다.')}${sel('s-cs', '카메라 속도', [['0.75', '느리게'], ['1', '보통'], ['1.5', '빠르게'], ['2', '아주 빠르게']], String(K['opt-camspeed'] || '1'))}${sel('s-as', '이동 속도', [['0.75', '느리게'], ['1', '보통'], ['1.5', '빠르게'], ['2', '아주 빠르게']], String(K['opt-actorspeed'] || '1'))}<label class="set"><span>움직임 줄이기<small class="mu">긴 카메라 이동을 하지 않습니다.</small></span><input id="s-red" type="checkbox" ${A.reducedMotion ? 'checked' : ''}></label>
      <h2>학습</h2>${sel('s-mode', '기본 모드', [['guide', '가이드'], ['memory', '암기'], ['reasoning', '기전 추론']], window.nfApp.get('mode', 'guide'))}
      <h2>용어</h2>${sel('s-term', '이름 표시', TERM_MODES, A.termMode || 'both', '정답으로 인정하는 말은 바뀌지 않습니다.')}
      <h2>데이터</h2><label class="set"><span>학습 기록 내려받기<small class="mu">기록·진행·오답·설정을 JSON 파일 하나로 저장합니다.</small></span><button class="btn" type="button" id="s-exp">내보내기</button></label><p class="mu">학습 기록·즐겨찾기·설정은 이 브라우저에만 저장됩니다.</p><h2>정보</h2><p class="mu">교육용 모델이며 전문가 검토 전입니다. <a class="lnk" href="evaluate.html">평가·시험 안내</a></p></div>`;
    document.getElementById('s-exp').onclick = exportAll;
    const on = (id, f) => { document.getElementById(id).onchange = f; };
    const onS = (id, f) => on(id, (e) => { f(e); toast('저장했습니다'); });
    onS('s-theme', (e) => window.nfApp.set('theme', e.target.value)); onS('s-mode', (e) => window.nfApp.set('mode', e.target.value));
    onS('s-q', (e) => { try { localStorage.setItem('nf3d.quality', e.target.value); } catch (x) { /* 무시 */ } }); onS('s-pace', (e) => { try { localStorage.setItem('nurseflow.play.pace', e.target.value); } catch (x) { /* 무시 */ } });
    for (const [i, k] of [['s-auto', 'opt-camera'], ['s-cs', 'opt-camspeed'], ['s-as', 'opt-actorspeed']]) onS(i, (e) => window.nfApp.set('play', { ...(window.nfApp.get('play', {}) || {}), [k]: e.target.value }));
    onS('s-red', (e) => { setAtlasSetting('reducedMotion', e.target.checked); document.documentElement.dataset.motion = e.target.checked ? 'reduce' : ''; }); onS('s-term', (e) => setAtlasSetting('termMode', e.target.value));
  },
};
const TITLE = { home: '홈', library: '기전 학습', lesson: '기전 학습', wrong: '오답 노트', records: '학습 기록', settings: '설정' };
function render() {
  const r = route(); const k = S[r.screen] && r.screen ? r.screen : 'home';
  mountShell({ current: k === 'lesson' ? 'library' : k, onSearch: () => pal.open() });
  document.title = `${TITLE[k]} · NURSE FLOW 3D`;
  if (k !== 'library') window.scrollTo(0, 0);
  S[k](r.arg);
}
addEventListener('hashchange', () => { render(); main.focus({ preventScroll: true }); });   // 화면이 바뀌면 본문으로 초점
render();
