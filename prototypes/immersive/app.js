import { load, lessonDoc, recOf, route, go, esc, ORGANS, DIFF, thumb, embed, closeFrame, startLesson, lastResult, palette, filter } from '../shared/proto.js';

const data = await load();
const app = document.getElementById('app');
const pal = palette(data, { onPick: (x) => go(x.kind === '기전' ? `lesson/${x.id}` : `organ/${x.id}`) });
// 몸의 부위 → 그 부위를 다루는 기전 (콘텐츠의 계통·단원에서 고른다)
const REG = [
  ['머리·목', 'ana.brain', /신경|감각|내분비/], ['가슴', 'cv.heart', /심혈관|호흡/], ['배', 'ana.liver', /소화/], ['콩팥·비뇨', 'ana.kidney', /비뇨/], ['골반·생식', 'ana.urinary_bladder', /생식/], ['팔다리', 'ana.left_femur', /근육|골격/], ['온몸', null, /면역|림프|외피|세포|피부/],
];
const AT = { 'mx.insulin': '배', 'mx.growth_plate': '팔다리', 'mx.atherosclerosis': '가슴' };
const inReg = (l, n, rx) => (AT[l.id] ? AT[l.id] === n : rx.test(l.system));
const st = { q: '', subject: '', system: '', type: '', diff: '', done: '' };
const name = (id) => { const t = data.termOf(id); return `${t.ko}${t.alt && t.alt !== t.ko ? `(${t.alt})` : ''}`; };
let bgKey = null;
// 배경 3D는 부위가 바뀔 때만 다시 부른다
function bg(focus, css = 'bg.css') {
  const key = `${focus}|${css}`;
  if (bgKey === key && document.querySelector('#bg iframe')) return;
  bgKey = key;
  embed(document.getElementById('bg'), `explorer.html?scene=atlas&demo=1${focus ? `&focus=${focus}&mode=ghost` : '&layers=skin,skeletal,heart,vessels,digestive,urinary,nervous_cns'}`, css);
}
function hud(extra = '', withNav = true) {
  const r = route();
  return `<header class="hud">${extra || '<span class="name">NURSE FLOW 3D</span>'}<span class="sp"></span>${withNav ? `<nav aria-label="주 메뉴">${[['home', '몸'], ['library', '기전'], ['atlas', 'Atlas'], ['records', '기록']].map(([k, n]) => `<a href="#/${k}" ${r.screen === k ? 'aria-current="page"' : ''}>${n}</a>`).join('')}</nav><button id="find" aria-label="검색">검색</button>` : ''}</header>`;
}
function draw(body, { keepBg = false, extra = '', nav = true } = {}) {
  let b = document.getElementById('bg');
  if (!b) { b = document.createElement('div'); b.id = 'bg'; document.body.prepend(b); }
  b.style.display = keepBg ? '' : 'none';
  if (!keepBg) { closeFrame(); bgKey = null; }
  app.innerHTML = hud(extra, nav) + body;
  const f = document.getElementById('find'); if (f) f.onclick = () => pal.open();
  document.body.classList.toggle('flowing', route().screen === 'flow');
}
const S = {
  home() {
    const last = data.recs[data.recs.length - 1]; const cur = last && data.byId.get(last.lesson_id || last.id);
    draw(`<div class="left"><h1>어느 곳으로 들어갈까요?</h1>${cur ? `<a class="reg" href="#/lesson/${cur.id}"><b>이어서: ${esc(cur.short)}</b></a>` : ''}${REG.map(([n, f, rx], i) => { const l = data.lessons.filter((x) => inReg(x, n, rx)); return l.length ? `<button class="reg" data-i="${i}" aria-expanded="false"><b>${n}</b><small>${l.length}</small></button><div class="sub" id="s${i}" hidden>${l.map((x) => `<a href="#/lesson/${x.id}">${esc(x.short)}</a>`).join('')}</div>` : ''; }).join('')}</div>`, { keepBg: true });
    bg(null);
    for (const b of app.querySelectorAll('.reg[data-i]')) b.onclick = () => {
      const i = b.dataset.i; const on = b.getAttribute('aria-expanded') !== 'true';
      for (const x of app.querySelectorAll('.reg[data-i]')) { x.setAttribute('aria-expanded', 'false'); document.getElementById(`s${x.dataset.i}`).hidden = true; }
      b.setAttribute('aria-expanded', String(on)); document.getElementById(`s${i}`).hidden = !on;
      bg(on ? REG[i][1] : null);
    };
  },
  library() {
    draw(`<div class="list"><div class="in"><div class="filters"><input id="q" type="search" placeholder="기전 이름" aria-label="이름으로 찾기"><select id="sub" aria-label="과목"><option value="">모든 과목</option>${[...new Set(data.lessons.flatMap((l) => l.subjects || []))].map((s) => `<option>${esc(s)}</option>`).join('')}</select><select id="ty" aria-label="방식"><option value="">모든 방식</option>${[...new Set(data.lessons.flatMap((l) => l.type))].map((s) => `<option>${esc(s)}</option>`).join('')}</select></div><div id="ls"></div></div></div>`);
    const d = () => { const l = filter(data.lessons, st, data); const seen = new Set(); document.getElementById('ls').innerHTML = REG.map(([n, , rx]) => { const g = l.filter((x) => inReg(x, n, rx) && !seen.has(x.id)); g.forEach((x) => seen.add(x.id)); return g.length ? `<section class="depth"><h2>${n}<small>${g.length}개</small></h2><div class="strip">${g.map((x) => `<a href="#/lesson/${x.id}"><img src="${thumb(x.id)}" alt="" loading="lazy"><b>${esc(x.short)}</b><small>${x.questions}문제 · ${DIFF[x.difficulty] || ''}${recOf(data, x.id).length ? ' · 해 봄' : ''}</small></a>`).join('')}</div></section>` : ''; }).join('') || '<p style="color:var(--mu)">조건에 맞는 기전이 없습니다.</p>'; };
    document.getElementById('q').oninput = (e) => { st.q = e.target.value; d(); }; document.getElementById('sub').onchange = (e) => { st.subject = e.target.value; d(); }; document.getElementById('ty').onchange = (e) => { st.type = e.target.value; d(); };
    st.q = ''; st.subject = ''; st.type = ''; d();
  },
  async lesson(id) {
    const l = data.byId.get(id); if (!l) return go('library');
    const d = await lessonDoc(l);
    const first = (d.nodes.find((n) => n.anatomical_id && data.terms[n.anatomical_id]) || {}).anatomical_id || (REG.find(([, f, rx]) => f && rx.test(l.system)) || [])[1];
    draw(`<form class="panel brief" id="go"><h1>${esc(l.short)}</h1><p>${esc((d.objectives || [])[0] || `${l.system} · ${l.type.join(', ')}`)}</p><dl class="stats"><dt>시작</dt><dd>${first ? esc(name(first)) : '전신'}</dd><dt>단계</dt><dd>${d.nodes.length}</dd><dt>문제</dt><dd>${l.questions} · 자료 근거 ${l.evidence ? l.evidence.sourced : 0}</dd><dt>검토</dt><dd>전문가 검토 전</dd>${recOf(data, id).length ? `<dt>기록</dt><dd>${recOf(data, id).length}회</dd>` : ''}</dl>
      <div class="seg" role="group" aria-label="학습 모드">${[['guide', '가이드'], ['memory', '암기'], ['reasoning', '추론']].map(([k, n], i) => `<label><input type="radio" name="m" value="${k}" ${i ? '' : 'checked'}><span>${n}</span></label>`).join('')}</div><div class="seg" role="group" aria-label="화면">${[['full', '몰입'], ['simple', '빠르게']].map(([k, n], i) => `<label><input type="radio" name="p" value="${k}" ${i ? '' : 'checked'}><span>${n}</span></label>`).join('')}</div><button class="btn pri" style="width:100%">들어가기</button></form>`, { keepBg: true, extra: '<a class="btn" href="#/library">← 기전</a>' });
    bg(first);
    document.getElementById('go').onsubmit = (e) => { e.preventDefault(); const f = new FormData(e.target); go(`flow/${id}/${f.get('m')}/${f.get('p')}`); };
  },
  atlas() { draw('', { keepBg: true }); bg(null, 'atlas.css'); },
  async organ(id) {
    const t = data.termOf(id); const tt = data.terms[id] || {};
    const ls = []; for (const l of data.lessons) { try { const d = await lessonDoc(l); if (d.nodes.some((n) => n.anatomical_id === id)) ls.push(l); } catch (e) { /* 뺀다 */ } }
    draw(`<aside class="panel right"><h1 style="font-size:20px;margin:0;font-weight:600">${esc(name(id))}</h1><p style="margin:2px 0 12px;color:var(--mu)">${esc((tt.la || [])[0] || '')} ${t.pending ? '· 이름 검토 대기' : ''}</p>${ls.map((l) => `<a class="reg" href="#/lesson/${l.id}"><b>${esc(l.short)}</b></a>`).join('') || '<p style="color:var(--mu)">이 구조를 다루는 기전이 아직 없습니다.</p>'}<p style="margin:14px 0 0">${ORGANS.filter((o) => o !== id).map((o) => `<a href="#/organ/${o}" style="color:var(--mu);margin-right:12px">${esc(data.termOf(o).ko)}</a>`).join('')}</p></aside>`, { keepBg: true, extra: '<a class="btn" href="#/home">← 몸</a>' });
    bg(id);
  },
  flow(arg) {
    const [id, mode = 'guide', pace = 'full'] = arg.split('/'); const l = data.byId.get(id);
    draw('', { keepBg: true, nav: false, extra: `<a class="btn" href="#/lesson/${id}">←</a><span class="name">${esc(l.short)}</span><span class="prog" role="progressbar" aria-label="진행"><i id="pg"></i></span><span id="pt" style="color:var(--mu)"></span>` });
    bgKey = null;
    startLesson(document.getElementById('bg'), id, { mode, pace, css: 'flow.css', onState: (s, P) => { if (!P || !P.game.view) return; const v = P.game.view; const n = v.total || (P.game.lesson.nodes || []).length; const k = v.completed.length; const a = document.getElementById('pg'); if (a) { a.style.width = `${Math.min(100, (k / n) * 100)}%`; document.getElementById('pt').textContent = `${k} / ${n}`; } }, onDone: () => go('result') });
  },
  result() {
    const r = lastResult(); const l = r && data.byId.get(r.id);
    draw(`<div class="panel brief"><h1>${r ? esc(l.short) : '끝낸 학습이 없습니다'}</h1>${r ? `<dl class="stats">${r.kv.filter(([a]) => !/기전/.test(a)).map(([a, b]) => `<dt>${esc(a)}</dt><dd>${esc(b)}</dd>`).join('')}<dt>틀린 것</dt><dd>${esc(r.wrong || '없음')}</dd></dl><a class="btn pri" href="#/flow/${r.id}/${r.mode}/simple">다시 들어가기</a> <a class="btn" href="#/home">몸으로 돌아가기</a>` : '<p>이 탭에서 끝까지 풀면 실제 결과가 나옵니다.</p><a class="btn pri" href="#/flow/cv.cardiac_cycle/guide/simple">짧은 기전으로 해 보기 (6단계)</a>'}</div>`, { keepBg: true });
    bg(null);
  },
  records() { draw(`<div class="list"><div class="in">${data.recs.length ? data.recs.slice().reverse().map((r) => `<div class="depth"><h2>${esc(r.mode || '')}</h2><div>${esc((data.byId.get(r.lesson_id || r.id) || {}).short || r.lesson_id || r.id)} <span style="color:var(--mu)">${esc(r.accuracy ?? '')}</span></div></div>`).join('') : '<p style="color:var(--mu)">아직 학습 기록이 없습니다.</p>'}</div></div>`); },
};
function render() { const r = route(); (S[r.screen] || S.home)(r.arg); document.title = `시안 B · ${r.screen}`; }
addEventListener('hashchange', render);
render();
