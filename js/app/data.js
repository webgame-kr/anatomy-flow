// 앱 화면 데이터: 콘텐츠 목록, 용어, 실제 학습 기록(읽기), 오답·이어하기. 없는 점수·시간을 만들지 않는다.
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const SUBJECTS = ['해부학', '생리학', '조직학', '기초간호과학', '기본간호학', '성인간호학', '약리학', '병태생리학', '건강사정'];
export const FLOW_KO = { ROUTE_FLOW: '이동 경로', CAUSAL_FLOW: '원인과 결과', STATE_FLOW: '상태 변화', FEEDBACK_FLOW: '되먹임', MOLECULAR_FLOW: '분자 작용', PARALLEL_FLOW: '함께 일어남', CLINICAL_FLOW: '간호술기', SEQUENCE_FLOW: '순서', SIGNAL_FLOW: '신호' };
export const SCENE_KO = { body: '실제 전신 모형', models: '전신 + 확대 개념 모형' };
export const DIFF = { 1: '기초', 2: '보통', 3: '심화' };
export const MODE_KO = { guide: '가이드', memory: '암기', reasoning: '기전 추론' };
export const thumb = (id) => `assets/thumbs/${id.replaceAll('.', '_')}.jpg`;
const jread = (k, d) => { try { const v = JSON.parse(localStorage.getItem(k) || 'null'); return v ?? d; } catch (e) { return d; } };

export async function load() {
  const idx = await (await fetch('content/lessons/index.json', { cache: 'no-cache' })).json();
  const lessons = idx.lessons.filter((l) => !l.id.startsWith('test.') && l.playable !== false).map((l) => ({ ...l, short: l.title.replace(/ \(생리 상태.*?\)$/, ''), type: (l.flow_types || []).map((f) => FLOW_KO[f]).filter(Boolean) }));
  // 장면 종류: 실제 전신 모형에서 진행(anatomy·body) / 전신에서 시작해 확대 개념 모형(models)
  let cine = {}; try { cine = (await (await fetch('content/cinema/lessons.json', { cache: 'no-cache' })).json()).lessons; } catch (e) { /* 표시 없이 보인다 */ }
  for (const l of lessons) { const k = (cine[l.id] || {}).kind; l.scene = k === 'anatomy' || k === 'body' ? 'body' : k ? 'models' : ''; }
  // FLOW가 있는 약리 단원(content/mechanisms/index.json replaces_quizzes)은 퀴즈 대신 FLOW를 같은 자리에 둔다
  try { swapFlows(lessons, idx.lessons, await (await fetch('content/mechanisms/index.json', { cache: 'no-cache' })).json()); } catch (e) { /* 퀴즈 그대로 */ }
  const pending = idx.lessons.filter((l) => !l.id.startsWith('test.') && l.playable === false && l.status !== 'PRIVATE');   // 비공개(PRIVATE)는 준비 중에도 보이지 않는다
  const byId = new Map(lessons.map((l) => [l.id, l]));
  return { lessons, pending, byId, terms: null };
}
// FLOW는 약리 기전이다: 약리학 칸에만 두고, 단원은 약리 계층(hierarchy.json) 단원 이름을 쓴다
function swapFlows(lessons, all, mi) {
  const gone = new Set(mi.replaces_quizzes || []); if (!gone.size) return;
  const base = (m) => all.find((l) => l.id === (m.quiz_lessons || []).find((q) => gone.has(q)));
  const at = new Map();
  for (const m of mi.mechanisms || []) { const b = base(m); if (!b) continue;
    const f = { id: `flow.${m.mechanism_id}`, flow: true, href: `#/flow/${m.mechanism_id}`, title: `${m.title} — ${m.card || m.subtitle}`, system: b.system, subjects: ['약리학'], chapter: m.chapter || b.chapter, difficulty: b.difficulty, questions: m.steps, version: '', type: ['기전 탐험(FLOW)'], scene: '', mechanism_id: m.mechanism_id, thumb: b.id };
    f.short = f.title; at.set(b.id, [...(at.get(b.id) || []), f]); }
  // 퀴즈가 비공개(PRIVATE)라 목록에 없어도 FLOW는 index.json의 그 단원 자리에 둔다
  const keep = new Map(lessons.map((l) => [l.id, l])); const out = [];
  for (const l of all) { if (gone.has(l.id)) out.push(...(at.get(l.id) || [])); else if (keep.has(l.id)) out.push(keep.get(l.id)); }
  lessons.splice(0, lessons.length, ...out);
  for (const l of lessons) if (l.prerequisites) l.prerequisites = l.prerequisites.filter((x) => !gone.has(x));
}
export async function loadTerms(data) {
  if (data.terms) return data.terms;
  try {
    const [a, b] = await Promise.all(['atlas-terms', 'registry-terms'].map(async (n) => (await (await fetch(`content/anatomy/terminology/${n}.json`)).json())));
    data.terms = a.terms; data.more = b.terms;
  } catch (e) { data.terms = {}; data.more = {}; }
  return data.terms;
}
export function nameOf(data, id) {
  const t = data.terms && data.terms[id]; const m = data.more && data.more[id];
  if (!t) return { ko: m ? m.cf[0] : id, alt: '', pending: !m };
  const alt = t.c && t.c !== t.s ? t.c.replace(/^(좌측|우측) /, '') : '';
  return { ko: t.s, alt: alt && !alt.includes(t.s) ? alt : '', pending: !(t.cf || []).includes(t.s) && !m };
}
export const records = () => { const v = jread('nurseflow.records.v2', []); return (Array.isArray(v) ? v : []).filter((r) => r && r.content_id); };
export const recOf = (id) => records().filter((r) => r.content_id === id);
export const progress = () => { const v = jread('nurseflow.progress.v1', {}); return Object.values(v && typeof v === 'object' ? v : {}).filter((p) => p && p.lesson && Array.isArray(p.route) && p.route.length); };
export const progressOf = (id, version) => progress().filter((p) => p.lesson === id && (!version || (p.version || '') === version));
export const atlasStore = () => { const v = jread('nurseflow.atlas.v1', {}); return v && typeof v === 'object' ? v : {}; };
export function setAtlasSetting(k, v) { try { const o = atlasStore(); o.settings = { ...(o.settings || {}), [k]: v }; localStorage.setItem('nurseflow.atlas.v1', JSON.stringify(o)); return true; } catch (e) { return false; } }
// 오답: 기록의 제출 내용에서 틀린 문제를 모은다. 복습에서 맞힌 뒤(nurseflow.review.v1)에는 그 뒤에 다시 틀린 것만 남긴다
export function reviewOf(key) { const v = (jread('nurseflow.review.v1', {}) || {})[key]; return typeof v === 'number' ? { t: v, log: [{ t: v, ok: true }] } : v && typeof v === 'object' ? { t: Number(v.t) || 0, log: Array.isArray(v.log) ? v.log : [] } : { t: 0, log: [] }; }
export const wrongItems = () => wrongAll().filter((x) => !x.fixed);
// 기전 즐겨찾기(구조 즐겨찾기는 Atlas 저장소를 그대로 쓴다)
export const favLessons = () => { const v = window.nfApp.get('favLessons', []); return Array.isArray(v) ? v : []; };
export function toggleFav(id) { const l = favLessons(); window.nfApp.set('favLessons', l.includes(id) ? l.filter((x) => x !== id) : [...l, id]); return !l.includes(id); }
export function wrongAll() {
  const map = new Map();
  for (const r of records()) {
    const at = Date.parse(r.start_time || '') || 0;
    for (const a of r.attempted_answers || []) {
      if (a.result !== 'wrong') continue;
      for (const n of (a.nodes || []).slice(0, 1)) {
        const k = `${r.content_id}|${n}`;
        const x = map.get(k) || { lesson: r.content_id, node: n, count: 0, last: 0, texts: [] };
        x.count += 1; x.last = Math.max(x.last, at); if (a.text && !x.texts.includes(a.text)) x.texts.push(a.text);
        map.set(k, x);
      }
    }
  }
  return [...map.values()].map((x) => { const r = reviewOf(`${x.lesson}|${x.node}`); return { ...x, review: r, fixed: r.t > 0 && r.t >= x.last }; }).sort((a, b) => b.last - a.last);
}
const docs = new Map();
export async function lessonDoc(l) { if (!docs.has(l.id)) docs.set(l.id, fetch(l.url, { cache: 'no-cache' }).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })); return docs.get(l.id); }
export function filter(list, { q = '', subject = '', system = '', chapter = '', type = '', scene = '', diff = '', done = '', fav = '' }) {
  const n = (s) => String(s).toLowerCase().replace(/\s/g, '');
  const did = new Set(records().filter((r) => r.completion_status === 'completed').map((r) => r.content_id));
  return list.filter((l) => (!q || n(l.title + l.system + (l.chapter || '')).includes(n(q))) && (!subject || (l.subjects || []).includes(subject)) && (!system || l.system === system) && (!chapter || l.chapter === chapter) && (!scene || l.scene === scene) && (!type || l.type.includes(type)) && (!diff || String(l.difficulty) === String(diff)) && (!done || (done === 'y') === did.has(l.id)) && (!fav || favLessons().includes(l.id)));
}
export function playUrl(id, { mode = 'guide', pace = 'full', resume = false, review = null } = {}) {
  const p = new URLSearchParams({ lesson: id });
  if (review) p.set('review', review.join(',')); else { p.set('mode', mode); p.set('pace', pace); p.set(resume ? 'resume' : 'autostart', '1'); }
  return `play.html?${p}`;
}
export const date = (s) => { const d = new Date(s); return Number.isNaN(d.getTime()) ? '' : `${d.getMonth() + 1}월 ${d.getDate()}일`; };
export const dur = (s) => { const n = Math.round(Number(s) || 0); return n >= 3600 ? `${Math.floor(n / 3600)}시간 ${Math.floor((n % 3600) / 60)}분` : n >= 60 ? `${Math.floor(n / 60)}분 ${n % 60}초` : `${n}초`; };

// 전역 검색(Ctrl+K): 기전·구조(확인된 한글, 옛 이름, 영어, 라틴어)
export function palette(data, { onPick, hotkey = true }) {
  const box = document.createElement('div');
  box.className = 'nf-pal'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', '검색');
  box.innerHTML = '<div class="in"><input type="search" placeholder="구조·기전·화면 찾기 (한글, 영어, 라틴어)" aria-label="검색어" autocomplete="off"><ul role="listbox"></ul><p>↑↓ 이동 · Enter 열기 · Esc 닫기</p></div>';
  document.body.append(box);
  const inp = box.querySelector('input'); const ul = box.querySelector('ul');
  let items = []; let at = 0; let last = null; let idx = null;
  const norm = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').normalize('NFC').replace(/[\s·()\-]/g, '');
  async function build() {
    await loadTerms(data);
    const fav = new Set(((atlasStore().favorites) || []).map((f) => f.id));
    const PAGES = [['홈', 'index.html#/home', 'home'], ['해부학 Atlas 열기', 'explorer.html', 'atlas 3d'], ['기전 학습 목록', 'index.html#/library', 'library'], ['문제 풀이', 'explorer.html?quiz=1', 'quiz'], ['오답 노트', 'index.html#/wrong', 'wrong'], ['학습 기록', 'index.html#/records', 'record'], ['설정', 'index.html#/settings', 'setting 테마 품질']];
    const fl = new Set(favLessons());
    const more = [...progress().filter((p) => data.byId.has(p.lesson)).map((p) => ({ kind: '이어하기', url: playUrl(p.lesson, { mode: p.mode, resume: true }), text: data.byId.get(p.lesson).short, sub: `${MODE_KO[p.mode] || ''} ${Math.round((p.progress || 0) * 100)}%`, keys: [norm(data.byId.get(p.lesson).short), norm('이어하기')] })),
      ...SUBJECTS.filter((x) => data.lessons.some((l) => (l.subjects || []).includes(x))).map((x) => ({ kind: '과목', url: `index.html#/library/${encodeURIComponent(x)}`, text: x, sub: `${data.lessons.filter((l) => (l.subjects || []).includes(x)).length}개`, keys: [norm(x)] })),
      ...[...new Set(wrongItems().map((w) => w.lesson))].filter((x) => data.byId.has(x)).map((x) => ({ kind: '오답', url: 'index.html#/wrong', text: data.byId.get(x).short, sub: `${wrongItems().filter((w) => w.lesson === x).length}문제`, keys: [norm('오답'), norm(data.byId.get(x).short)] }))];
    idx = [...more, ...PAGES.map(([text, url, k]) => ({ kind: '이동', url, text, sub: '', keys: [norm(text), norm(k)] })), ...data.lessons.map((l) => ({ kind: l.flow ? '기전 탐험' : fl.has(l.id) ? '★ 기전' : '기전', id: l.id, url: l.href, text: l.short, sub: l.system, keys: [norm(l.short + l.system + (l.subjects || []).join(''))] })),
      ...Object.entries(data.terms).map(([id, t]) => ({ kind: fav.has(id) ? '★ 구조' : '구조', id, model: true, text: t.s || id, sub: (t.la && t.la[0]) || (t.se && t.se[0]) || '', keys: [t.s, t.t, t.c, ...(t.l || []), ...(t.la || []), ...(t.se || []), id.replace(/^[a-z]+\./, '').replaceAll('_', '')].filter(Boolean).map(norm) }))];
  }
  function render() {
    const q = norm(inp.value);
    const score = (x) => Math.min(...x.keys.map((k) => (k === q ? 0 : k.startsWith(q) ? 1 : k.includes(q) ? 2 : 9)));
    items = !idx ? [] : q ? idx.map((x) => [score(x), x]).filter(([s]) => s < 9).sort((a, b) => a[0] - b[0] || (a[1].kind.endsWith('기전') ? -1 : 0) - (b[1].kind.endsWith('기전') ? -1 : 0) || a[1].text.length - b[1].text.length).slice(0, 12).map(([, x]) => x) : [...idx.filter((x) => x.kind === '이어하기').slice(0, 2), ...idx.filter((x) => x.kind.startsWith('★')).slice(0, 4), ...idx.filter((x) => x.kind === '이동')].slice(0, 11);
    at = 0;
    paint();
    searchDb();
  }
  // 모형이 없는 구조도 전신 해부학 DB에서 찾아 구분해 보인다(늦게 온 결과는 버린다)
  let reg = null; let tk = 0;
  async function searchDb() {
    const my = ++tk; const q = inp.value.trim(); if (q.length < 2) return;
    await new Promise((r) => setTimeout(r, 250)); if (my !== tk) return;
    try {
      if (!reg) reg = (await import('../anatomy/registry-search.js')).createRegistrySearch();
      const r = await reg.search(q, {}, { limit: 8 }); if (my !== tk) return;
      const have = new Set(items.map((x) => x.id));
      const add = r.results.filter((x) => !have.has(x.id) && !data.terms[x.id]).slice(0, 4).map((x) => ({ kind: x.model_status === 'CONCEPTUAL' ? '개념 모형' : /^(INTEGRATED|PARTIAL)/.test(x.model_status || '') ? '모형 있음' : '모형 없음', id: x.id, text: x.name_ko || x.name_en, sub: x.name_en, url: `explorer.html?find=${encodeURIComponent(x.name_en || x.name_ko)}` }));
      if (add.length) { items = [...items, ...add]; paint(); }
    } catch (e) { /* DB 없이 쓴다 */ }
  }
  function paint() {
    ul.innerHTML = items.map((x, i) => `<li role="option" aria-selected="${i === at}" data-i="${i}"><span class="k">${x.kind}</span><b>${esc(x.text)}</b><small>${esc(x.sub)}</small></li>`).join('') || `<li class="none">${idx ? '찾는 이름이 없어요. 영어 이름이나 옛 이름으로도 찾을 수 있어요.' : '불러오는 중…'}</li>`;
  }
  const mark = () => [...ul.children].forEach((li, i) => { li.setAttribute('aria-selected', String(i === at)); if (i === at) li.scrollIntoView({ block: 'nearest' }); });
  const close = () => { box.hidden = true; if (last && last.focus) last.focus(); };
  const open = async () => { last = document.activeElement; box.hidden = false; inp.value = ''; render(); inp.focus(); if (!idx) { await build(); render(); } };
  const pick = (i) => { const x = items[i]; if (!x) return; close(); if (x.url) { location.href = x.url; return; } onPick(x); };
  inp.addEventListener('input', render);
  box.addEventListener('click', (e) => { if (e.target === box) close(); const li = e.target.closest('li[data-i]'); if (li) pick(Number(li.dataset.i)); });
  box.addEventListener('keydown', (e) => { if (e.isComposing) return; if (e.key === 'Escape') close(); else if (e.key === 'ArrowDown') { at = Math.min(items.length - 1, at + 1); mark(); e.preventDefault(); } else if (e.key === 'ArrowUp') { at = Math.max(0, at - 1); mark(); e.preventDefault(); } else if (e.key === 'Enter') pick(at); else if (e.key === 'Tab') { inp.focus(); e.preventDefault(); } e.stopPropagation(); });
  if (hotkey) document.addEventListener('keydown', (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); if (box.hidden) open(); else close(); } });
  return { open, close, isOpen: () => !box.hidden };
}
