import { load, lessonDoc, recOf, route, go, esc, SUBJECTS, SYSTEMS, ORGANS, DIFF, thumb, embed, closeFrame, startLesson, lastResult, palette, filter } from '../shared/proto.js';

const data = await load();
const app = document.getElementById('app');
const NAV = [['home', '홈'], ['atlas', '해부학 Atlas'], ['library', '기전 학습'], ['wrong', '오답 노트'], ['records', '학습 기록']];
const pal = palette(data, { onPick: (x) => go(x.kind === '기전' ? `lesson/${x.id}` : `organ/${x.id}`) });
const st = { q: '', subject: '', system: '', type: '', diff: '', done: '' };
const sysCount = (ko) => data.lessons.filter((l) => l.system.includes(ko.split('·')[0])).length;
const name = (id) => { const t = data.termOf(id); return `${t.ko}${t.alt && t.alt !== t.ko ? `(${t.alt})` : ''}`; };

function shell(title, body, { crumb = '', actions = '' } = {}) {
  const r = route();
  app.innerHTML = `<div class="app">
    <aside class="side"><div class="brand">NURSE FLOW 3D</div>
      <button class="find" id="find">검색 <kbd>Ctrl K</kbd></button>
      <nav class="nav" aria-label="주 메뉴">${NAV.map(([k, n]) => `<a href="#/${k}" ${r.screen === k || (k === 'library' && ['lesson', 'flow', 'result'].includes(r.screen)) || (k === 'atlas' && r.screen === 'organ') ? 'aria-current="page"' : ''}>${n}</a>`).join('')}</nav>
      <div class="tree" aria-label="인체 계통"><h3>인체 계통</h3>${SYSTEMS.map(([k, ko]) => { const ls = data.lessons.filter((l) => l.system.includes(ko.split('·')[0].replace('계', ''))); return `<details><summary><span>${ko}</span><small>${ls.length || ''}</small></summary><a href="#/atlas/${k}">3D로 보기</a>${ls.map((l) => `<a href="#/lesson/${l.id}">${esc(l.short)}</a>`).join('')}</details>`; }).join('')}</div>
    </aside>
    <div class="main"><div class="bar">${crumb ? `<span class="crumb">${crumb}</span>` : `<h1>${title}</h1>`}<span class="sp"></span>${actions}</div>${body}</div>
  </div><nav class="bottom" aria-label="아래 메뉴">${[['home', '홈'], ['atlas', 'Atlas'], ['library', '학습'], ['records', '기록']].map(([k, n]) => `<a href="#/${k}" ${r.screen === k ? 'aria-current="page"' : ''}>${n}</a>`).join('')}</nav>`;
  document.getElementById('find').onclick = () => pal.open();
  document.body.classList.toggle('flowing', r.screen === 'flow');
}
const rows = (list) => `<table><thead><tr><th>기전</th><th class="hide-m">계통</th><th class="hide-m">과목</th><th class="hide-m">방식</th><th>문제</th><th class="hide-m">난이도</th><th class="hide-m">기록</th></tr></thead><tbody>${list.map((l) => `<tr data-id="${l.id}" tabindex="0"><td><b>${esc(l.short)}</b><span class="s">${esc(l.chapter || '')}</span></td><td class="hide-m">${esc(l.system)}</td><td class="hide-m">${esc((l.subjects || []).slice(0, 2).join(', '))}</td><td class="hide-m">${esc(l.type.slice(0, 2).join(', '))}</td><td>${l.questions}</td><td class="hide-m">${DIFF[l.difficulty] || ''}</td><td class="hide-m mu">${recOf(data, l.id).length ? `${recOf(data, l.id).length}회` : '—'}</td></tr>`).join('') || '<tr><td colspan="7" class="mu">조건에 맞는 기전이 없습니다.</td></tr>'}</tbody></table>`;
const bindRows = () => { for (const tr of app.querySelectorAll('tr[data-id]')) { tr.onclick = () => go(`lesson/${tr.dataset.id}`); tr.onkeydown = (e) => { if (e.key === 'Enter') tr.onclick(); }; } };

const S = {
  home() {
    const last = data.recs.slice().sort((a, b) => String(b.date || b.ended_at || '').localeCompare(String(a.date || a.ended_at || '')))[0];
    const cur = (last && data.byId.get(last.lesson_id || last.id)) || data.byId.get('cv.blood_circulation') || data.lessons[0];
    shell('홈', `<div class="scroll"><div class="col"><h2>${last ? '이어서 학습' : '처음이라면'}</h2>
      <div class="resume"><img src="${thumb(cur.id)}" alt=""><div><b>${esc(cur.short)}</b><p>${esc(cur.system)} · 문제 ${cur.questions}개 · ${DIFF[cur.difficulty] || ''}</p><a class="btn pri" href="#/lesson/${cur.id}">${last ? '이어서 하기' : '시작하기'}</a></div></div>
      <div class="grid2"><div><h2>교과목</h2><table><tbody>${SUBJECTS.map((s) => { const n = data.lessons.filter((l) => (l.subjects || []).includes(s)).length; return `<tr data-sub="${s}" ${n ? 'style="cursor:pointer"' : ''}><td><b>${s}</b></td><td class="mu" style="text-align:right">${n ? `${n}개 기전` : '준비 중'}</td></tr>`; }).join('')}</tbody></table></div>
      <div><h2>최근 학습</h2>${data.recs.length ? `<table><tbody>${data.recs.slice(-6).reverse().map((r) => `<tr data-id="${r.lesson_id || r.id}"><td><b>${esc((data.byId.get(r.lesson_id || r.id) || {}).short || r.lesson_id || r.id)}</b></td></tr>`).join('')}</tbody></table>` : '<p class="empty">아직 학습 기록이 없습니다.</p>'}
      <h2>오답</h2><p class="empty">틀린 문제가 생기면 여기에 모입니다.</p></div></div></div></div>`);
    bindRows();
    for (const t of app.querySelectorAll('tr[data-sub]')) t.onclick = () => { Object.assign(st, { subject: t.dataset.sub }); go('library'); };
  },
  library() {
    shell('기전 학습', `<div class="scroll"><div class="col" style="max-width:none"><div class="filters"><input id="q" type="search" placeholder="기전 이름" value="${esc(st.q)}" aria-label="이름으로 찾기">
      ${[['subject', '모든 과목', SUBJECTS], ['system', '모든 계통', [...new Set(data.lessons.map((l) => l.system))]], ['type', '모든 방식', [...new Set(data.lessons.flatMap((l) => l.type))]], ['diff', '모든 난이도', ['1', '2', '3']], ['done', '완료 전체', ['y', 'n']]].map(([k, all, o]) => `<select data-k="${k}" aria-label="${all}"><option value="">${all}</option>${o.map((x) => `<option value="${esc(x)}" ${st[k] === x ? 'selected' : ''}>${k === 'diff' ? DIFF[x] : k === 'done' ? (x === 'y' ? '완료함' : '안 함') : esc(x)}</option>`).join('')}</select>`).join('')}</div><div id="tb"></div></div></div>`, { actions: `<span class="mu" id="n"></span>` });
    const draw = () => { const l = filter(data.lessons, st, data); document.getElementById('tb').innerHTML = rows(l); document.getElementById('n').textContent = `${l.length}개`; bindRows(); };
    document.getElementById('q').oninput = (e) => { st.q = e.target.value; draw(); };
    for (const s of app.querySelectorAll('select[data-k]')) s.onchange = () => { st[s.dataset.k] = s.value; draw(); };
    draw();
  },
  async lesson(id) {
    const l = data.byId.get(id); if (!l) return go('library');
    const d = await lessonDoc(l);
    const org = [...new Set(d.nodes.map((n) => n.anatomical_id).filter((x) => x && data.terms[x]))].slice(0, 8);
    shell('', `<div class="scroll"><div class="doc"><div><h1>${esc(l.short)}</h1><figure><img class="fig" src="${thumb(l.id)}" alt=""><figcaption>실제 학습 화면의 3D 장면</figcaption></figure>
      ${d.objectives && d.objectives.length ? `<h2>학습 목표</h2><ul>${d.objectives.map((o) => `<li>${esc(o)}</li>`).join('')}</ul>` : ''}
      ${org.length ? `<h2>주요 구조</h2><p style="margin:0">${org.map((o) => `<a href="#/organ/${o}" style="border-bottom:1px solid var(--line);margin-right:12px">${esc(name(o))}</a>`).join('')}</p>` : ''}
      <h2>알아 둘 점</h2><p class="mu" style="margin:0;max-width:64ch">${esc(d.verification_note || (d.limits || []).join(' ') || '교육용 모델입니다.')}</p></div>
      <aside><div class="box"><form id="go"><fieldset class="opt"><legend>학습 모드</legend>${[['guide', '가이드'], ['memory', '암기'], ['reasoning', '기전 추론']].map(([k, n], i) => `<label><input type="radio" name="m" value="${k}" ${i ? '' : 'checked'}>${n}</label>`).join('')}</fieldset><fieldset class="opt"><legend>화면</legend>${[['full', '몰입 — 전신에서 따라가기'], ['simple', '빠른 학습']].map(([k, n], i) => `<label><input type="radio" name="p" value="${k}" ${i ? '' : 'checked'}>${n}</label>`).join('')}</fieldset><button class="btn pri" style="width:100%">학습 시작</button></form></div>
      <div class="box"><dl class="kv"><dt>계통</dt><dd>${esc(l.system)}</dd><dt>과목</dt><dd>${esc((l.subjects || []).join(', '))}</dd><dt>방식</dt><dd>${esc(l.type.join(', '))}</dd><dt>단계</dt><dd>${d.nodes.length}</dd><dt>문제</dt><dd>${l.questions}</dd><dt>난이도</dt><dd>${DIFF[l.difficulty] || ''}</dd><dt>자료 근거</dt><dd>${l.evidence ? `${l.evidence.sourced} / ${l.evidence.total}문제` : ''}</dd><dt>전문가 검토</dt><dd>검토 전</dd><dt>기록</dt><dd>${recOf(data, id).length ? `${recOf(data, id).length}회 학습` : '없음'}</dd></dl></div></aside></div></div>`, { crumb: `<a href="#/library">기전 학습</a> / ${esc(l.chapter || l.system)}` });
    document.getElementById('go').onsubmit = (e) => { e.preventDefault(); const f = new FormData(e.target); go(`flow/${id}/${f.get('m')}/${f.get('p')}`); };
  },
  atlas(sys) {
    shell('해부학 Atlas', '<div class="full" id="h"></div>');
    embed(document.getElementById('h'), `explorer.html?scene=atlas&demo=1${sys ? `&layers=${sys}` : ''}`, 'atlas.css');
  },
  async organ(id) {
    const ls = []; for (const l of data.lessons) { try { const d = await lessonDoc(l); if (d.nodes.some((n) => n.anatomical_id === id)) ls.push(l); } catch (e) { /* 목록에서 뺀다 */ } }
    const t = data.termOf(id); const tt = data.terms[id] || {};
    shell('', `<div class="three"><div class="full" id="h"></div><aside><h1 style="font-size:19px;margin:0">${esc(name(id))}</h1><p class="mu" style="margin:2px 0 14px">${esc((tt.la || [])[0] || '')}</p><dl class="kv"><dt>이름 상태</dt><dd>${t.pending ? '검토 대기' : '확인됨'}</dd>${tt.se && tt.se.length ? `<dt>영어</dt><dd>${esc(tt.se.slice(0, 2).join(', '))}</dd>` : ''}<dt>자료</dt><dd>${esc((tt.src || []).join(', ') || '—')}</dd></dl><h2>관련 기전</h2>${ls.length ? ls.map((l) => `<p style="margin:0 0 6px"><a href="#/lesson/${l.id}" style="border-bottom:1px solid var(--line)">${esc(l.short)}</a></p>`).join('') : '<p class="mu">이 구조를 다루는 기전이 아직 없습니다.</p>'}<h2>다른 구조</h2>${ORGANS.filter((o) => o !== id).map((o) => `<a href="#/organ/${o}" class="btn" style="margin:0 6px 6px 0">${esc(data.termOf(o).ko)}</a>`).join('')}</aside></div>`, { crumb: `<a href="#/atlas">해부학 Atlas</a> / ${esc(t.ko)}` });
    embed(document.getElementById('h'), `explorer.html?scene=atlas&demo=1&focus=${id}&mode=ghost`, 'organ.css');
  },
  flow(arg) {
    const [id, mode = 'guide', pace = 'full'] = arg.split('/');
    const l = data.byId.get(id);
    shell('', '<div class="full" id="h"></div>', { crumb: `<a href="#/lesson/${id}">${esc(l.short)}</a> / 학습 중`, actions: `<a class="btn" href="#/lesson/${id}">나가기</a>` });
    startLesson(document.getElementById('h'), id, { mode, pace, css: 'flow.css', onDone: () => go('result') });
  },
  result() {
    const r = lastResult(); const l = r && data.byId.get(r.id);
    shell('학습 결과', `<div class="scroll"><div class="col">${r ? `<h1 style="font-size:20px;margin:0 0 14px">${esc(l.short)}</h1><div class="grid2"><dl class="kv">${r.kv.map(([a, b]) => `<dt>${esc(a)}</dt><dd>${esc(b)}</dd>`).join('')}</dl><div><h2>틀린 것</h2><p class="mu">${esc(r.wrong || '없음')}</p><a class="btn pri" href="#/flow/${r.id}/${r.mode}/simple">다시 학습</a> <a class="btn" href="#/lesson/${r.id}">구조 살펴보기</a> <a class="btn" href="#/home">홈</a></div></div>` : '<p class="empty">이 탭에서 끝낸 학습이 없습니다. 실제로 끝까지 풀면 결과가 나옵니다.</p><a class="btn pri" href="#/flow/cv.cardiac_cycle/guide/simple">짧은 기전으로 해 보기 (6단계)</a>'}</div></div>`);
  },
  wrong() { shell('오답 노트', '<div class="scroll"><p class="empty">틀린 문제가 생기면 과목·기전별로 모입니다. (실제 기록과 연결하는 일은 디자인을 정한 뒤)</p></div>'); },
  records() { shell('학습 기록', `<div class="scroll"><div class="col">${data.recs.length ? `<table><thead><tr><th>기전</th><th>모드</th><th>정답률</th></tr></thead><tbody>${data.recs.slice().reverse().map((r) => `<tr><td><b>${esc((data.byId.get(r.lesson_id || r.id) || {}).short || r.lesson_id || r.id)}</b></td><td>${esc(r.mode || '')}</td><td>${esc(r.accuracy ?? '')}</td></tr>`).join('')}</tbody></table>` : '<p class="empty">아직 학습 기록이 없습니다.</p>'}</div></div>`); },
};
function render() { closeFrame(); const r = route(); (S[r.screen] || S.home)(r.arg); document.title = `시안 A · ${r.screen}`; }
addEventListener('hashchange', render);
render();
