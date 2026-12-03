// 홈·탐색·상세·오답·기록·설정 (index.html). 3D를 불러오지 않는다 — 학습은 play.html, 구조는 explorer.html에서 연다.
import { load, loadTerms, nameOf, records, recOf, progress, progressOf, wrongItems, wrongAll, favLessons, toggleFav, lessonDoc, filter, playUrl, palette, SCENE_KO, atlasStore, setAtlasSetting, esc, date, dur, SUBJECTS, DIFF, MODE_KO, thumb } from './data.js';
import { mountShell } from './shell.js';
import { toast } from './toast.js';
import { icon } from '../ui/icons.js';
import { TERM_MODES } from '../anatomy/terminology.js';

const main = document.getElementById('app');
let data;
try { data = await load(); } catch (e) { main.innerHTML = '<div class="in"><h1>학습 목록을 불러오지 못했습니다</h1><p class="mu">인터넷 연결을 확인하고 다시 열어 주세요.</p><button class="btn pri" onclick="location.reload()">다시 시도</button></div>'; throw e; }
const atlasUrl = (id) => `explorer.html?scene=atlas&focus=${encodeURIComponent(id)}&mode=ghost`;
const go = (p) => { location.hash = `#/${p}`; };
const pal = palette(data, { onPick: (x) => { if (x.kind.endsWith('기전')) go(`lesson/${x.id}`); else location.href = atlasUrl(x.id); } });
let hud = null; let hudLoading = false; let libAbort = null;   // 기전별 단계(content/hud/lessons.json): 홈의 단계형 진행 막대
const loadHud = () => fetch('content/hud/lessons.json').then((r) => r.json()).then((d) => { hud = d; }).catch(() => { hud = { lessons: {} }; });
const route0 = () => route().screen || 'home';
const route = () => { const [s, ...a] = location.hash.replace(/^#\/?/, '').split('/'); return { screen: s || 'home', arg: a.length ? decodeURIComponent(a.join('/')) : null }; };
// 탐색 조건과 스크롤은 이 탭에서 기억한다(학습을 끝내고 돌아왔을 때 같은 자리)
const st = { q: '', subject: '', system: '', chapter: '', type: '', scene: '', diff: '', done: '', fav: '', view: 'list' };
try { Object.assign(st, JSON.parse(sessionStorage.getItem('nurseflow.library') || '{}')); } catch (e) { /* 기본값 */ }
const keepSt = () => { try { sessionStorage.setItem('nurseflow.library', JSON.stringify({ ...st, y: window.scrollY })); } catch (e) { /* 저장 못 해도 됨 */ } };
addEventListener('pagehide', () => { if (route().screen === 'library') keepSt(); });
const img = (l, eager) => `<img src="${thumb(l.thumb || l.id)}" alt="" ${eager ? '' : 'loading="lazy"'} onerror="this.style.visibility='hidden'">`;
const star = (id) => `<button type="button" class="star" data-fav="${id}" aria-pressed="${favLessons().includes(id)}" aria-label="즐겨찾기">${favLessons().includes(id) ? '★' : '☆'}</button>`;
main.addEventListener('click', (e) => { const b = e.target.closest('[data-fav]'); if (!b) return; e.preventDefault(); e.stopPropagation(); const on = toggleFav(b.dataset.fav); if (!b.querySelector('svg')) b.textContent = on ? '★' : '☆'; b.setAttribute('aria-pressed', String(on)); toast(on ? '즐겨찾기에 넣었습니다' : '즐겨찾기에서 뺐습니다'); });
const item = (l) => { const r = recOf(l.id); const p = progressOf(l.id, l.version)[0]; return `<div class="iw">${star(l.id)}<a class="item" href="#/lesson/${l.id}">${img(l)}<div><b>${esc(l.short)}</b><small>${esc(l.type.slice(0, 2).join(' · '))} · 문제 ${l.questions}개 · ${DIFF[l.difficulty] || ''}${l.status === 'PARTIALLY_PLAYABLE' ? ' · 자료 근거 일부' : ''}</small>${l.scene ? `<small class="sc-${l.scene}">${SCENE_KO[l.scene]}</small>` : ''}</div><span class="mu">${p ? `진행 ${Math.round((p.progress || 0) * 100)}%` : r.some((x) => x.completion_status === 'completed') ? '완료' : ''}</span></a></div>`; };
// STEP 08-R: 기전 탐험 목록(한 번만 받는다. 실패하면 링크 없이 그대로)
let mechIndex = null;
async function mechanismFlows(lessonId) {
  if (!mechIndex) { try { mechIndex = (await (await fetch('content/mechanisms/index.json', { cache: 'no-cache' })).json()).mechanisms || []; } catch (e) { mechIndex = []; } }
  return mechIndex.filter((m) => (m.quiz_lessons || []).includes(lessonId));
}
const line = (l, right, href) => `<a class="line" href="${href || `#/lesson/${l.id}`}"><span>${esc(l.short)}</span><span class="mu">${esc(right)}</span></a>`;

const exportAll = () => { const o = {}; for (const k of ['nurseflow.records.v2', 'nurseflow.progress.v1', 'nurseflow.review.v1', 'nurseflow.atlas.v1', 'nurseflow.app.v1']) { try { o[k] = JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { o[k] = null; } } const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(o, null, 1)], { type: 'application/json' })); a.download = 'nurseflow-records.json'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); toast('파일로 저장했습니다'); };
const exportCsv = () => { const q = (x) => `"${String(x ?? '').replace(/"/g, '""')}"`; const rows = [['날짜', '기전', '모드', '상태', '정답률', '맞힘', '틀림', '힌트', '시간(초)'], ...records().map((r) => [r.start_time, r.title || r.content_id, MODE_KO[r.learning_mode] || r.learning_mode, r.completion_status, r.accuracy, r.correct_count, r.wrong_count, r.hint_count, Math.round(Number(r.active_learning_time) || 0)])]; const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['\ufeff' + rows.map((r) => r.map(q).join(',')).join('\r\n')], { type: 'text/csv' })); a.download = 'nurseflow-records.csv'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); toast('파일로 저장했습니다'); };
const S = {
  home() {
    // V3 홈 (docs/ui-redesign.md '홈'): 시작 카드(이어서 하기) · 과목 탐색 · 오른쪽 칸(오답 복습 · 최근 학습 · 학습 기록 · Atlas). 값이 없으면 빈 상태 한 줄만 보인다.
    const p = progress().filter((x) => data.byId.has(x.lesson)).sort((a, b) => String(b.at || '').localeCompare(String(a.at || '')))[0];
    const rec = records(); const last = [...rec].reverse().find((r) => data.byId.has(r.content_id));
    const cur = p ? data.byId.get(p.lesson) : last ? data.byId.get(last.content_id) : data.byId.get('cv.blood_circulation') || data.lessons[0];
    const wrong = wrongItems();
    const recent = []; for (const r of [...rec].reverse()) if (data.byId.has(r.content_id) && !recent.some((x) => x.content_id === r.content_id)) recent.push(r);
    const sec = rec.reduce((s, r) => s + (Number(r.active_learning_time) || 0), 0);
    const mono = (t) => esc(t).replace(/(\d+)/g, '<b class="ui-mono">$1</b>');
    const now = new Date();
    const head = !p && !last ? '처음이라면 여기서' : p ? '이어서 하기' : '마지막으로 배운 기전';
    const pct = p ? Math.round((p.progress || 0) * 100) : null;
    const groups = (hud && hud.lessons[cur.id] && hud.lessons[cur.id].groups) || [];
    const route = new Set((p && p.route) || []);
    const bar = groups.length ? `<div class="h-steps">${groups.map((g) => { const n = g.nodes.filter((x) => route.has(x)).length; return `<div style="flex:${g.nodes.length}"><span class="tr"><i style="width:${(n / g.nodes.length) * 100}%"></i></span><span class="lb">${esc(g.name)} <span class="ui-mono">${g.nodes.length}</span></span></div>`; }).join('')}</div>`
      : `<div class="h-steps"><div style="flex:1"><span class="tr"><i style="width:${pct || 0}%"></i></span></div></div>`;
    // 좁은 화면은 단계 이름을 다 보일 수 없다 → 막대만 두고 지금 단계 하나를 한 줄로 적는다
    const gi = groups.findIndex((g) => g.nodes.some((x) => !route.has(x)));
    const now1 = groups.length && gi >= 0 ? `<p class="h-now"><span>지금</span><b>${esc(groups[gi].name)}</b><span class="ui-mono">${gi + 1} / ${groups.length} 단계</span></p>` : '';
    const btns = p ? `<a class="h-pri" href="${playUrl(cur.id, { mode: p.mode, resume: true })}">이어서 하기${icon('arrowRight', 's16')}</a><a class="h-sec" href="#/lesson/${cur.id}">자세히</a>`
      : last ? `<a class="h-pri" href="#/lesson/${cur.id}">다시 학습하기${icon('arrowRight', 's16')}</a><a class="h-sec" href="#/library">기전 목록</a>`
        : `<a class="h-pri" href="#/lesson/${cur.id}">시작하기${icon('arrowRight', 's16')}</a><a class="h-sec" href="#/library">기전 목록</a>`;
    const meta = [cur.system, p ? `${MODE_KO[p.mode] || ''} 모드` : last ? `${MODE_KO[last.learning_mode] || ''} 모드 · ${date(last.start_time)}` : '심장·폐·온몸을 따라가며 답을 입력합니다'].filter(Boolean).join(' · ');
    const card = (t, link, href, body, cls = '') => `<section class="h-card ${cls}"><div class="h-ch"><h2>${t}</h2>${link ? `<a class="h-lk" href="${href}">${link}</a>` : ''}</div>${body}</section>`;
    const wl = wrong[0] ? data.byId.get(wrong[0].lesson) : null;
    main.innerHTML = `<div class="v3-home ui-scope ui">
      <header class="h-top"><div><span class="h-date">${now.getMonth() + 1}월 ${now.getDate()}일 ${'일월화수목금토'[now.getDay()]}요일</span><h1>홈</h1></div>
        <button type="button" class="h-find" id="h-find">${icon('search', 's16')}<span>구조, 기전, 문제 검색</span><kbd class="ui-kbd">Ctrl K</kbd></button><button type="button" class="ui-btn-icon sm h-find-m" id="h-find-m" aria-label="검색">${icon('search', 's16')}</button></header>
      <div class="h-grid"><div class="h-main">
        <section class="h-hero ui-dark" aria-labelledby="h-title">${img(cur, true)}
          <div class="h-txt"><div class="h-lab"><b>${head}</b><i></i><span>${esc(meta)}</span></div>
            <h1 id="h-title">${esc(cur.short)}</h1><div class="h-fill"></div>
            <div class="h-pr"><span>${groups.length ? `${groups.length}단계 · ` : ''}문제 ${cur.questions}개</span>${pct !== null ? `<span class="h-pct"><b class="ui-mono">${pct}</b><small class="ui-mono">%</small></span>` : ''}</div>
            ${p ? bar + now1 : ''}<div class="h-btns">${btns}</div></div></section>
        <section aria-labelledby="h-subj"><div class="h-sh"><h2 id="h-subj">과목</h2><span>기전 수</span></div>
          <div class="h-subs">${SUBJECTS.map((s) => { const n = data.lessons.filter((l) => (l.subjects || []).includes(s)).length; return n ? `<a href="#/library/${encodeURIComponent(s)}"><span class="t">${s}</span><span class="ui-mono">${n}</span><small>개</small>${icon('chevronRight', 's16')}</a>` : `<div class="off" aria-disabled="true"><span class="t">${s}</span><small>준비 중</small></div>`; }).join('')}</div></section>
        <p class="h-foot">교육용 모델입니다. 실제 환자의 진단·치료에 쓰지 않습니다. 전문가 검토 전 내용이 있습니다. 기록은 이 브라우저에만 저장됩니다. 3D 모형: BodyParts3D © DBCLS CC BY 4.0, Z-Anatomy CC BY-SA 4.0, HuBMAP HRA CC BY 4.0.</p>
      </div><aside class="h-side" aria-label="복습과 기록">
        ${card('오답 복습', '오답 노트', '#/wrong', wrong.length ? `<div class="h-wr"><span class="n ui-mono">${wrong.length}</span><div><b>다시 풀 문제</b><small>${wl ? `${esc(wl.short)}${wrong[0].last ? ` · ${date(wrong[0].last)}` : ''}` : ''}</small></div></div><a class="ui-btn h-full" href="#/wrong">${icon('rotate', 's16')}틀린 문제 다시 풀기</a>` : '<p class="h-empty">틀린 문제가 생기면 여기서 다시 풀 수 있어요.</p>', 'h-cw')}
        ${card('최근 학습', recent.length ? '전체' : '', '#/records', recent.length ? recent.slice(0, 3).map((r) => { const l = data.byId.get(r.content_id); return `<a class="h-row" href="#/lesson/${l.id}">${img(l)}<span class="t"><b>${esc(l.short)}</b><small>${date(r.start_time)}</small></span>${MODE_KO[r.learning_mode] ? `<span class="ui-tag accent">${MODE_KO[r.learning_mode]}</span>` : ''}</a>`; }).join('') : '<p class="h-empty">아직 기록이 없어요. 한 번 풀면 여기에 남습니다.</p>')}
        ${card('학습 기록', rec.length ? '기록 보기' : '', '#/records', rec.length ? `<div class="h-st"><div><span>학습 횟수</span><span class="v"><b class="ui-mono">${rec.length}</b><small>번</small></span></div><div><span>학습 시간</span><span class="v">${mono(dur(sec)).replace(/<\/b>([^<\s]+)/g, '</b><small>$1</small>')}</span></div></div>` : '<p class="h-empty">아직 없어요.</p>')}
        <a class="h-atlas" href="explorer.html"><img src="assets/thumbs/atlas-home.jpg" alt=""><span class="t"><b>해부학 Atlas</b><small>전신 3D에서 구조 찾기</small></span>${icon('chevronRight', 's16')}</a>
      </aside></div></div>`;
    document.getElementById('h-find').onclick = () => pal.open(); document.getElementById('h-find-m').onclick = () => pal.open();
    if (!hud && !hudLoading) { hudLoading = true; loadHud().then(() => { if (route0() === 'home') S.home(); }); }
  },
  library(sub) {
    // V3 목록 (V3-Library): 검색 + 계통·방식·난이도 3개 + '필터 더 보기'(단원·장면·완료 여부·즐겨찾기) · 과목 칩 · 묶음별 행
    if (sub !== null) st.subject = sub;
    const y0 = st.y || 0;
    const has = SUBJECTS.filter((s) => data.lessons.some((l) => (l.subjects || []).includes(s)));
    const sel = (k, all, o, f = (x) => x) => `<span class="l-sel${st[k] ? ' on' : ''}"><select data-k="${k}" aria-label="${all}"><option value="">${all}</option>${o.map((x) => `<option value="${esc(x)}" ${st[k] === x ? 'selected' : ''}>${esc(f(x))}</option>`).join('')}</select>${icon('chevronDown', 's15')}</span>`;
    const MORE = ['chapter', 'scene', 'done', 'fav'];
    main.innerHTML = `<div class="v3-lib ui-scope ui"><header class="l-top"><div><span class="l-sub">생리 기전을 3D로 따라가며 학습</span><h1>기전 학습 <span class="ui-mono" id="l-n"></span></h1></div>
      <div class="ui-seg" role="tablist" aria-label="보기 방식"><button type="button" role="tab" data-v="list">${icon('list', 's15')}목록</button><button type="button" role="tab" data-v="grid">${icon('library', 's15')}그림</button></div></header>
      <a class="l-flow" href="mechanisms.html"><span class="ic">${icon('view', 's16')}</span><span class="t"><small>약리·미생물 · 정상과 약물을 같은 장면에서 비교</small><b>기전 탐험(FLOW) 목록</b></span>${icon('chevronRight', 's16')}</a>
      <div class="l-filters"><label class="l-q">${icon('search', 's16')}<input id="q" type="search" placeholder="기전 이름으로 찾기" aria-label="기전 이름으로 찾기" value="${esc(st.q)}"></label>
        ${sel('system', '계통', [...new Set(data.lessons.map((l) => l.system))])}${sel('type', '방식', [...new Set(data.lessons.flatMap((l) => l.type))])}${sel('diff', '난이도', ['1', '2', '3'].filter((d) => data.lessons.some((l) => String(l.difficulty) === d)), (x) => DIFF[x])}
        <div class="l-more"><button type="button" class="ui-btn xs" id="l-more" aria-expanded="false" aria-controls="l-pop">${icon('filter', 's15')}필터 더 보기<span class="l-badge ui-mono" id="l-mc"></span></button>
          <div class="l-pop" id="l-pop" role="group" aria-label="필터 더 보기" hidden>
            <label>단원${sel('chapter', '모든 단원', [...new Set(data.lessons.map((l) => l.chapter).filter(Boolean))])}</label>
            <label>장면${sel('scene', '모든 장면', ['body', 'models'], (x) => SCENE_KO[x])}</label>
            <label>완료 여부${sel('done', '전체', ['y', 'n'], (x) => (x === 'y' ? '완료함' : '안 함'))}</label>
            <label>즐겨찾기${sel('fav', '전체', ['y'], () => '즐겨찾기만')}</label></div></div></div>
      <div class="l-chips" role="tablist" aria-label="과목"><button type="button" class="ui-chip" role="tab" data-s="" aria-selected="${!st.subject}">전체</button>${has.map((s) => `<button type="button" class="ui-chip" role="tab" data-s="${s}" aria-selected="${st.subject === s}">${s}</button>`).join('')}</div>
      <div id="ls" aria-live="polite"></div></div>`;
    const pop = document.getElementById('l-pop'); const more = document.getElementById('l-more');
    const showPop = (on) => { pop.hidden = !on; more.setAttribute('aria-expanded', String(on)); };
    more.onclick = (e) => { e.stopPropagation(); showPop(pop.hidden); if (!pop.hidden) pop.querySelector('select').focus(); };
    pop.addEventListener('click', (e) => e.stopPropagation());
    pop.addEventListener('keydown', (e) => { if (e.key === 'Escape') { showPop(false); more.focus(); } });
    if (libAbort) libAbort.abort(); libAbort = new AbortController();
    document.addEventListener('click', () => showPop(false), { signal: libAbort.signal });
    const dots = (d) => `<span class="l-dots" aria-label="난이도 ${DIFF[d] || ''}">${[1, 2, 3].map((i) => `<i class="${i <= d ? 'on' : ''}"></i>`).join('')}<small>${DIFF[d] || ''}</small></span>`;
    const row = (l) => { const r = recOf(l.id); const p = progressOf(l.id, l.version)[0]; const done = r.some((x) => x.completion_status === 'completed'); const fav = favLessons().includes(l.id);
      return `<div class="l-row"><a class="item" href="${l.href || `#/lesson/${l.id}`}">${img(l)}<span class="t"><b>${esc(l.short)}</b><span class="tags">${l.type.slice(0, 2).map((t) => `<span class="ui-tag">${esc(t)}</span>`).join('')}${p ? `<span class="ui-tag accent">진행 ${Math.round((p.progress || 0) * 100)}%</span>` : done ? `<span class="ui-tag ok">완료</span>` : ''}${l.status === 'PARTIALLY_PLAYABLE' ? '<span class="ui-tag warn">자료 근거 일부</span>' : ''}</span></span><span class="sc ${l.scene ? `sc-${l.scene}` : ''}">${l.scene ? SCENE_KO[l.scene] : ''}</span><span class="q"><span><b class="ui-mono">${l.questions}</b><small>${l.flow ? '단계' : '문제'}</small></span>${dots(Number(l.difficulty) || 0)}</span></a>
        <button type="button" class="ui-btn-icon bare l-star" data-fav="${l.id}" aria-pressed="${fav}" aria-label="즐겨찾기">${icon('star')}</button></div>`; };
    const draw = () => { const l = filter(data.lessons, st); const by = new Map(); for (const x of l) { const k = x.chapter || x.system; by.set(k, [...(by.get(k) || []), x]); }
      const on = Object.entries(st).some(([k, v]) => v && !['view', 'y', 'q', 'wby', 'wsort'].includes(k)) || st.q;
      document.getElementById('l-n').textContent = l.length;
      const mc = MORE.filter((k) => st[k]).length; document.getElementById('l-mc').textContent = mc ? mc : '';
      for (const s of main.querySelectorAll('.l-sel')) s.classList.toggle('on', !!s.querySelector('select').value);
      const box = document.getElementById('ls'); box.className = st.view;
      box.innerHTML = `${on ? `<p class="l-cnt"><span class="ui-mono">${l.length}</span>개 · <button type="button" class="lnk" id="clr">조건 지우기</button></p>` : ''}${[...by].map(([k, v]) => `<section class="unit"><div class="l-gh"><h2>${esc(k)}</h2><span class="ui-mono">${v.length}</span></div><div class="us">${v.map(row).join('')}</div></section>`).join('') || '<p class="empty">조건에 맞는 기전이 없어요.</p>'}${data.pending.length ? `<section class="unit"><div class="l-gh"><h2>준비 중</h2><span class="ui-mono">${data.pending.length}</span></div>${data.pending.map((x) => `<p class="l-off"><span>${esc(x.title)}</span><span>아직 학습할 수 없음</span></p>`).join('')}</section>` : ''}`;
      const c = document.getElementById('clr'); if (c) c.onclick = () => { for (const k of Object.keys(st)) if (k !== 'view') st[k] = ''; keepSt(); if (route().arg) go('library'); else S.library(null); };
      for (const b of main.querySelectorAll('[data-v]')) b.setAttribute('aria-selected', String(b.dataset.v === st.view));
      keepSt();
    };
    for (const b of main.querySelectorAll('[data-v]')) b.onclick = () => { st.view = b.dataset.v; draw(); };
    document.getElementById('q').oninput = (e) => { st.q = e.target.value; draw(); };
    for (const s of main.querySelectorAll('select[data-k]')) s.onchange = () => { st[s.dataset.k] = s.value; draw(); };
    for (const b of main.querySelectorAll('.l-chips [role=tab]')) b.onclick = () => { st.subject = b.dataset.s; for (const x of main.querySelectorAll('.l-chips [role=tab]')) x.setAttribute('aria-selected', String(x === b)); draw(); };
    draw();
    if (y0) requestAnimationFrame(() => window.scrollTo(0, y0));
  },
  async lesson(id) {
    // V3 상세 (V3-Detail): 왼쪽(경로·제목·3D 이미지·나오는 구조) / 오른쪽(먼저 보면 좋은 것·공부 방식·화면·정보) / 아래 고정 바
    const l = data.byId.get(id);
    if (!l) { main.innerHTML = '<div class="in"><h1>찾을 수 없는 기전입니다</h1><a class="btn" href="#/library">목록으로</a></div>'; return; }
    main.innerHTML = '<div class="in"><p class="mu">불러오는 중…</p></div>';
    let d;
    try { [d] = await Promise.all([lessonDoc(l), loadTerms(data)]); } catch (e) { main.innerHTML = '<div class="in"><h1>콘텐츠를 불러오지 못했습니다</h1><p class="mu">네트워크를 확인하고 다시 열어 주세요.</p><a class="btn" href="#/library">목록으로</a></div>'; return; }
    if (route().arg !== id) return;
    const flows = await mechanismFlows(id);      // STEP 08-R: 이 단원의 기전 탐험(FLOW)
    if (route().arg !== id) return;
    const org = [...new Set(d.nodes.map((n) => n.anatomical_id).filter((x) => x && data.terms[x]))].slice(0, 8);
    const rec = recOf(id); const ps = progressOf(id, d.content_version); const best = rec.filter((r) => r.completion_status === 'completed');
    const bt = (l.prerequisites || []).map((x) => data.byId.get(x)).filter(Boolean);
    const dm = window.nfApp.get('mode', 'guide'); let pace = 'full'; try { pace = localStorage.getItem('nurseflow.play.pace') || 'full'; } catch (e) { /* 기본 */ }
    const fav = favLessons().includes(id);
    const pick = (name, k, n, s, ic, on) => `<label class="d-pick"><input type="radio" name="${name}" value="${k}" ${on ? 'checked' : ''}>${icon(ic, 's16')}<b>${n}</b><small>${s}</small></label>`;
    const kv = (k, v) => `<div class="d-kv"><span>${k}</span><span>${v}</span></div>`;
    main.innerHTML = `<div class="v3-det ui-scope ui"><form class="d-grid" id="go"><div class="d-left">
      <nav class="d-crumb" aria-label="경로"><a href="#/library">기전 학습</a><span>/</span><span>${esc(l.chapter || l.system)}</span></nav>
      <div class="d-title"><h1>${esc(l.short)}</h1><button type="button" class="ui-btn-icon sm l-star" data-fav="${id}" aria-pressed="${fav}" aria-label="즐겨찾기">${icon('star')}</button></div>
      <div class="d-pic">${img(l, true)}</div>
      ${org.length ? `<section class="d-sec"><h2>나오는 구조 <span class="ui-mono">${org.length}</span></h2><div class="d-chips">${org.map((o) => { const n = nameOf(data, o); return `<a href="${atlasUrl(o)}">${icon('view', 's15')}${esc(n.ko)}${n.alt ? `(${esc(n.alt)})` : ''}${n.pending ? '†' : ''}</a>`; }).join('')}</div>${org.some((o) => nameOf(data, o).pending) ? '<p class="d-note">† 이름 검토 대기</p>' : ''}</section>` : ''}
      ${d.objectives && d.objectives.length ? `<section class="d-sec"><h2>배우는 것</h2><ul class="d-goal">${d.objectives.map((o) => `<li>${esc(o)}</li>`).join('')}</ul></section>` : ''}
      ${d.verification_note ? `<section class="d-sec"><h2>알아 둘 점</h2><p class="d-note">${esc(d.verification_note)}</p></section>` : ''}
    </div><aside class="d-right">
      ${flows.map((m) => `<a class="d-pre" href="#/flow/${m.mechanism_id}"><span class="ic">${icon('view', 's16')}</span><span class="t"><small>기전 탐험(FLOW) · 정상과 약물 비교</small><b>${esc(m.title)} — ${esc(m.subtitle.split(' · ')[0])}</b></span>${icon('chevronRight', 's16')}</a>`).join('')}
      ${bt.map((x) => `<a class="d-pre" href="#/lesson/${x.id}"><span class="ic">${icon('bulb', 's16')}</span><span class="t"><small>먼저 보면 좋은 것</small><b>${esc(x.short)}</b></span>${icon('chevronRight', 's16')}</a>`).join('')}
      <fieldset class="d-set"><legend>어떻게 공부할까요?</legend><div class="d-picks">${[['guide', '가이드', '정답과 설명을 보면서', 'eye'], ['memory', '암기', '정답을 숨기고', 'hide'], ['reasoning', '기전 추론', '왜 그런지 묻는 문제', 'bulb']].map(([k, n, s, ic]) => pick('m', k, n, s, ic, k === dm)).join('')}</div></fieldset>
      <fieldset class="d-set"><legend>화면</legend><div class="d-picks">${[['full', '몰입', '전신에서 따라가기', 'atlas'], ['simple', '빠른 학습', '짧은 카메라', 'arrowRight'], ['free', '자유 보기', '카메라를 직접', 'rotate']].map(([k, n, s, ic]) => pick('p', k, n, s, ic, k === pace)).join('')}</div></fieldset>
      <section class="d-info" aria-label="정보">${kv('계통', esc(l.system))}${kv('과목', esc((l.subjects || []).join(', ')))}${kv('방식', esc(l.type.join(', ')))}${l.scene ? kv('장면', `${SCENE_KO[l.scene]}${l.scene === 'models' ? '<small>확대 모형은 장기 안의 실제 위치가 아닙니다</small>' : ''}`) : ''}${kv('문제', `<b class="ui-mono">${l.questions}</b>문제 · ${DIFF[l.difficulty] || ''}`)}${kv('근거', `${l.evidence ? `${l.evidence.total}문제 가운데 ${l.evidence.sourced}문제에 자료 쪽이 있음` : '—'}<small>전문가 검토 전</small>`)}${kv('내 기록', rec.length ? `${rec.length}회 학습${best.length ? ` · 최고 정답률 <b class="ui-mono">${Math.max(...best.map((r) => r.accuracy))}</b>%` : ''}` : '아직 없음')}</section>
    </aside>
    <footer class="d-bar"><div class="d-prog" id="d-prog"></div><span class="d-fill"></span><span id="d-btns"></span></footer></form></div>`;
    const bar = () => {
      const f = new FormData(document.getElementById('go')); const m = f.get('m') || 'guide'; const p = ps.find((x) => x.mode === m);
      document.getElementById('d-prog').innerHTML = p ? `<div class="h"><span>${MODE_KO[m]} 모드 진행</span><span class="ui-mono">${Math.round((p.progress || 0) * 100)}%</span></div><div class="ui-progress thick" role="progressbar" aria-label="${MODE_KO[m]} 모드 진행률" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round((p.progress || 0) * 100)}"><span><i style="width:${Math.round((p.progress || 0) * 100)}%"></i></span></div>` : '';
      document.getElementById('d-btns').innerHTML = p ? `<button type="submit" class="ui-btn">${icon('reset', 's16')}처음부터 시작</button><a class="ui-btn-primary" href="${playUrl(id, { mode: m, resume: true })}">이어서 하기${icon('arrowRight', 's16')}</a>`
        : `<button type="submit" class="ui-btn-primary">시작하기${icon('arrowRight', 's16')}</button>`;
    };
    for (const i of main.querySelectorAll('input[name=m]')) i.onchange = bar;
    bar();
    document.getElementById('go').onsubmit = (e) => { e.preventDefault(); const f = new FormData(e.target); location.href = playUrl(id, { mode: f.get('m') || 'guide', pace: f.get('p') || 'full' }); };
  },
  async flow(id) {
    // 기전 탐험(FLOW) 상세: QUIZ 상세(V3-Detail)와 같은 틀. 3D를 불러오기 전에 여기서 방식(관찰·가이드·추론·실험)과 약물을 고른다.
    id = String(id || '').replace(/[^a-z0-9_]/g, '');
    main.innerHTML = '<div class="in"><p class="mu">불러오는 중…</p></div>';
    let m;
    try { m = await (await fetch(`content/mechanisms/${id}.json`, { cache: 'no-cache' })).json(); } catch (e) { main.innerHTML = '<div class="in"><h1>기전 탐험을 불러오지 못했습니다</h1><p class="mu">네트워크를 확인하고 다시 열어 주세요.</p><a class="btn" href="#/library">목록으로</a></div>'; return; }
    if (route().arg !== id) return;
    const base = (m.quiz_lessons || []).map((q) => data.byId.get(q)).find(Boolean);
    const card = data.lessons.find((l) => l.flow && l.mechanism_id === id);
    const pic = card || base;
    const steps = m.steps || []; const nCheck = steps.filter((x) => x.checkpoint).length; const nReason = steps.filter((x) => x.reason).length;
    const SC = { BODY: '전신', ORGAN: '장기', TISSUE: '조직', CELL: '세포', MEMBRANE: '세포막', RECEPTOR: '수용체·운반체', MOLECULE: '분자' };
    let dm = 'observe'; try { dm = localStorage.getItem('nurseflow.flow.mode') || 'observe'; } catch (e) { /* 기본 */ }
    const pick = (name, k, n, s, ic, on) => `<label class="d-pick"><input type="radio" name="${name}" value="${k}" ${on ? 'checked' : ''}>${icon(ic, 's16')}<b>${n}</b><small>${s}</small></label>`;
    const kv = (k, v) => `<div class="d-kv"><span>${k}</span><span>${v}</span></div>`;
    const modes = [['observe', '관찰', '자동으로 재생하며 본다', 'view'], ['guided', '가이드', `핵심 단계에서 직접 입력${nCheck ? ` · ${nCheck}문제` : ''}`, 'eye'], ['reason', '추론', `결과를 먼저 예측${nReason ? ` · ${nReason}문제` : ''}`, 'bulb'], ['lab', '실험', '정상과 약물을 나란히 비교', 'rotate']];
    main.innerHTML = `<div class="v3-det ui-scope ui"><form class="d-grid" id="go"><div class="d-left">
      <nav class="d-crumb" aria-label="경로"><a href="#/library">기전 학습</a><span>/</span><span>기전 탐험(FLOW)</span></nav>
      <div class="d-title"><h1>${esc(card ? card.title : `${m.title} — ${m.card || (m.subtitle || '').split(' · ').slice(-1)[0] || ''}`)}</h1></div>
      ${pic ? `<div class="d-pic">${img(pic, true)}</div>` : ''}
      <details class="d-sec d-fold" ${matchMedia('(max-width: 760px)').matches ? '' : 'open'}><summary><h2>따라가는 순서 <span class="ui-mono">${steps.length}</span></h2></summary><ol class="d-steps">${steps.map((x) => `<li><span class="sc">${esc(SC[x.scale] || x.scale || '')}</span><b>${esc(x.title)}</b>${x.checkpoint ? '<span class="ui-tag">입력</span>' : ''}${x.reason ? '<span class="ui-tag">예측</span>' : ''}</li>`).join('')}</ol></details>
      ${(m.limitations || []).length ? `<section class="d-sec"><h2>알아 둘 점</h2><ul class="d-goal">${m.limitations.map((x) => `<li>${esc(x)}</li>`).join('')}</ul></section>` : ''}
    </div><aside class="d-right">
      ${base ? `<a class="d-pre" href="#/lesson/${base.id}"><span class="ic">${icon('bulb', 's16')}</span><span class="t"><small>같은 단원의 문제 풀이(QUIZ)</small><b>${esc(base.short)}</b></span>${icon('chevronRight', 's16')}</a>` : ''}
      <fieldset class="d-set"><legend>어떻게 공부할까요?</legend><div class="d-picks d-picks4">${modes.map(([k, n, s, ic]) => pick('m', k, n, s, ic, k === dm)).join('')}</div></fieldset>
      ${(m.drugs || []).length > 1 ? `<fieldset class="d-set"><legend>약물</legend><div class="d-picks">${m.drugs.map((x, i) => pick('d', x.id, esc(x.name), esc(x.class || ''), 'label', i === 0)).join('')}</div></fieldset>` : ''}
      <section class="d-info" aria-label="정보">${kv('약물', esc((m.drugs || []).map((x) => x.name).join(', ')))}${kv('단계', `<b class="ui-mono">${steps.length}</b>단계 · 입력 ${nCheck} · 예측 ${nReason}`)}${kv('장면', '전신 3D 모형 + 개념 모형<small>세포막·수용체·분자 그림은 절차 생성 개념 모형입니다</small>')}${kv('모델', '교육용 단순화 모델<small>생리 값은 방향(증가·감소)만 보입니다</small>')}</section>
    </aside>
    <footer class="d-bar"><span class="d-fill"></span><button type="submit" class="ui-btn-primary">시작하기${icon('arrowRight', 's16')}</button></footer></form></div>`;
    document.getElementById('go').onsubmit = (e) => {
      e.preventDefault(); const f = new FormData(e.target); const mode = f.get('m') || 'observe'; const drug = f.get('d');
      try { localStorage.setItem('nurseflow.flow.mode', mode); } catch (x) { /* 저장 못 해도 됨 */ }
      location.href = `flow.html?m=${id}&mode=${mode}${drug ? `&drug=${encodeURIComponent(drug)}` : ''}`;
    };
  },
  async wrong() {
    // V3 오답 노트 (V3-WrongNote): 기전/과목 묶음 · 많이 틀림/최근 정렬 · 문제 행(체크 · 질문 · 쓴 답 · 틀린 횟수 · 날짜 · 구조 보기) · 오른쪽 '고른 문제 풀기'
    const all = wrongAll().filter((x) => data.byId.has(x.lesson)); const todo = all.filter((x) => !x.fixed); const old = all.filter((x) => x.fixed);
    const aw = Object.values(atlasStore().wrong || {});
    const by = st.wby === 'subject' ? 'subject' : 'lesson'; const sort = st.wsort === 'recent' ? 'recent' : 'count';
    const seg = (label, key, cur, opts) => `<div class="ui-seg" role="tablist" aria-label="${label}">${opts.map(([k, n]) => `<button type="button" role="tab" data-${key}="${k}" aria-selected="${k === cur}">${n}</button>`).join('')}</div>`;
    main.innerHTML = `<div class="v3-wrong ui-scope ui"><div class="w-main"><header class="w-top"><div><span class="w-sub">틀린 문제를 모아 다시 풀기</span><h1>오답 노트 <span class="ui-mono">${todo.length}</span></h1></div>
      <div class="w-segs">${seg('묶는 기준', 'by', by, [['lesson', '기전'], ['subject', '과목']])}${seg('정렬', 'sort', sort, [['count', '많이 틀림'], ['recent', '최근']])}</div></header>
      ${todo.length ? '<div id="ls"><p class="w-empty">불러오는 중…</p></div>' : '<p class="w-empty">다시 풀 문제가 없어요. 학습 중에 틀린 문제가 여기에 모입니다.</p>'}
      ${old.length ? `<h2 class="w-h2">복습에서 맞힌 문제 <span class="ui-mono">${old.length}</span></h2><div id="ok" class="w-ok"></div>` : ''}
      ${aw.length ? `<h2 class="w-h2">해부학 퀴즈 오답</h2><a class="w-quiz" href="explorer.html?quiz=1"><span>다시 볼 구조 <b class="ui-mono">${aw.length}</b>개</span><span>퀴즈 열기</span></a>` : ''}</div>
      <aside class="w-side"><section class="w-pick" aria-label="고른 문제 풀기"><h2>고른 문제 풀기</h2><p class="w-n"><b class="ui-mono" id="w-cnt">0</b><span>문제 선택됨</span></p><p class="w-d">고른 문제를 정답을 가린 채 다시 풉니다. 한 번에 한 기전씩 풀며, 여러 기전을 골랐으면 위의 기전부터 엽니다.</p><button type="button" class="ui-btn-primary lg" id="w-go" disabled>${icon('rotate', 's16')}다시 풀기</button></section></aside></div>`;
    for (const x of main.querySelectorAll('[data-by]')) x.onclick = () => { st.wby = x.dataset.by; keepSt(); S.wrong(); };
    for (const x of main.querySelectorAll('[data-sort]')) x.onclick = () => { st.wsort = x.dataset.sort; keepSt(); S.wrong(); };
    const go = document.getElementById('w-go');
    const count = () => { const on = main.querySelectorAll('.w-row input:checked'); document.getElementById('w-cnt').textContent = on.length; go.disabled = !on.length;
      for (const s of main.querySelectorAll('.w-card')) { const n = s.querySelectorAll('input:checked').length; const t = s.querySelector('.w-sel'); if (t) t.textContent = `${n}개 선택됨`; } };
    go.onclick = () => { const on = [...main.querySelectorAll('.w-row input:checked')]; if (!on.length) return; const id = on[0].dataset.l; const same = on.filter((i) => i.dataset.l === id); location.href = playUrl(id, { review: same.map((i) => i.value) }); };
    if (!all.length) { count(); return; }
    const ds = new Map();
    await Promise.all([...new Set(all.map((x) => x.lesson))].map(async (id) => { try { ds.set(id, await lessonDoc(data.byId.get(id))); } catch (e) { /* 이름 없이 건너뛴다 */ } }));
    if (route().screen !== 'wrong') return;
    const nodeOf = (x) => { const d = ds.get(x.lesson); return d && d.nodes.find((y) => y.node_id === x.node); };
    const hist = (x) => (x.review.log.length ? ` · 복습 ${x.review.log.length}번(맞힘 ${x.review.log.filter((r) => r.ok).length})` : '');
    const row = (x, withName) => { const n = nodeOf(x); if (!n) return '';
      return `<li class="w-row"><label class="w-ck"><input type="checkbox" data-l="${x.lesson}" value="${x.node}" checked aria-label="다시 풀 문제로 고르기"><span aria-hidden="true">${icon('check', 's14')}</span></label>
        <div class="w-tx"><span class="w-q">${esc(n.prompt)}</span><div class="w-meta">${x.texts.length ? `<span class="w-ans">${icon('close', 's14')}쓴 답 <b>${esc(x.texts.slice(0, 2).join(', '))}</b></span>` : ''}<span class="w-c"><b class="ui-mono">${x.count}</b>번 틀림 · ${date(x.last)}${withName ? ` · ${esc(data.byId.get(x.lesson).short)}` : ''}${hist(x)}</span></div></div>
        ${n.anatomical_id ? `<a class="ui-btn sm w-see" href="${atlasUrl(n.anatomical_id)}">${icon('view', 's15')}구조 보기</a>` : ''}</li>`; };
    const g = new Map(); const put = (k, x) => g.set(k, [...(g.get(k) || []), x]);
    const list = [...todo].sort((p, q) => (sort === 'count' ? q.count - p.count || q.last - p.last : q.last - p.last));
    for (const x of list) { if (by === 'lesson') put(x.lesson, x); else put(((data.byId.get(x.lesson).subjects || [])[0]) || '기타', x); }
    const box = document.getElementById('ls');
    if (box) {
      box.innerHTML = [...g].map(([k, v]) => { const r = v.map((x) => row(x, by !== 'lesson')).join(''); if (!r) return ''; const l = by === 'lesson' ? data.byId.get(k) : null;
        return `<section class="w-card unit" data-g><header>${l ? img(l) : ''}<div><b>${esc(l ? l.short : k)}</b><span>틀린 문제 <span class="ui-mono">${v.length}</span>개 · <span class="w-sel"></span></span></div></header><ul>${r}</ul></section>`; }).join('') || '<p class="w-empty">콘텐츠가 바뀌어 다시 풀 문제가 없어요.</p>';
      box.addEventListener('change', count);
    }
    count();
    const ok = document.getElementById('ok');
    if (ok) ok.innerHTML = old.slice(0, 40).map((x) => { const n = nodeOf(x); return n ? `<p class="w-okrow"><span>${esc(n.prompt)}</span><span>${date(x.review.t)}에 맞힘${hist(x)}</span></p>` : ''; }).join('');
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
const TITLE = { home: '홈', library: '기전 학습', lesson: '기전 학습', flow: '기전 탐험', wrong: '오답 노트', records: '학습 기록', settings: '설정' };
function render() {
  const r = route(); const k = S[r.screen] && r.screen ? r.screen : 'home';
  mountShell({ current: k === 'lesson' || k === 'flow' ? 'library' : k, onSearch: () => pal.open() });
  document.title = `${TITLE[k]} · NURSE FLOW 3D`;
  if (k !== 'library') window.scrollTo(0, 0);
  S[k](r.arg);
}
addEventListener('hashchange', () => { render(); main.focus({ preventScroll: true }); });   // 화면이 바뀌면 본문으로 초점
render();
