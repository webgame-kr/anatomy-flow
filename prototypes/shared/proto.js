// 시안 공통: 실제 콘텐츠 목록·실제 3D 화면(play.html, explorer.html)을 그대로 쓴다. 3D 엔진을 따로 만들지 않는다.
// - 학습 기록은 읽기만 한다(nurseflow.records.v2). 시안 안에서 한 학습은 ?demo=1로 따로 저장된다.
// - 없는 점수·학습률·시간을 만들지 않는다. 기록이 없으면 없다고 보인다.
export const ROOT = new URL('../../', import.meta.url).href;
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const SUBJECTS = ['해부학', '생리학', '기초간호과학', '기본간호학', '성인간호학', '약리학', '병태생리학', '건강사정'];
export const FLOW_KO = { ROUTE_FLOW: '이동 경로', CAUSAL_FLOW: '원인과 결과', STATE_FLOW: '상태 변화', FEEDBACK_FLOW: '되먹임', MOLECULAR_FLOW: '분자 작용', PARALLEL_FLOW: '함께 일어남', CLINICAL_FLOW: '간호술기', SEQUENCE_FLOW: '순서', SIGNAL_FLOW: '신호' };
export const SYSTEMS = [['skeletal', '골격계'], ['muscular', '근육계'], ['nervous', '신경계·감각기관'], ['cardiovascular', '심혈관계'], ['respiratory', '호흡기계'], ['digestive', '소화기계'], ['urinary', '비뇨기계'], ['endocrine', '내분비계'], ['lymphatic_immune', '림프·면역계'], ['integumentary', '외피계'], ['reproductive', '생식계']];
// 장기 상세 화면에서 쓰는 실제 구조(Atlas ID). 이름은 공통 용어 데이터에서 읽는다
export const ORGANS = ['cv.heart', 'ana.kidney', 'ana.liver', 'ana.adrenal_gland', 'reg.medulla_oblongata', 'ana.pituitary_gland', 'ana.stomach', 'ana.urinary_bladder'];
export const DIFF = { 1: '기초', 2: '보통', 3: '심화' };
export const thumb = (id) => `${ROOT}prototypes/shared/thumbs/${id.replaceAll('.', '_')}.jpg`;

const read = (k) => { try { const v = JSON.parse(localStorage.getItem(k) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; } };
export async function load() {
  const idx = await (await fetch(`${ROOT}content/lessons/index.json`, { cache: 'no-cache' })).json();
  const lessons = idx.lessons.filter((l) => l.playable && !l.id.startsWith('test.')).map((l) => ({ ...l, short: l.title.replace(/ \(생리 상태.*?\)$/, ''), type: (l.flow_types || []).map((f) => FLOW_KO[f] || '').filter(Boolean) }));
  let terms = {}; try { terms = (await (await fetch(`${ROOT}content/anatomy/terminology/atlas-terms.json`)).json()).terms; } catch (e) { /* 이름 대신 ID */ }
  const recs = read('nurseflow.records.v2').filter((r) => r && (r.lesson_id || r.id));
  const progress = (() => { try { return JSON.parse(localStorage.getItem('nurseflow.progress.v1') || '{}') || {}; } catch (e) { return {}; } })();
  return { lessons, byId: new Map(lessons.map((l) => [l.id, l])), terms, recs, progress, termOf: (id) => { const t = terms[id]; return t ? { ko: t.s, alt: t.c || t.t || '', pending: !(t.cf || []).includes(t.s) } : { ko: id, alt: '', pending: true }; } };
}
export const lessonDoc = async (l) => (await fetch(ROOT + l.url, { cache: 'no-cache' })).json();
export function recOf(data, id) { return data.recs.filter((r) => (r.lesson_id || r.id) === id); }
export function route() { const [s, ...a] = location.hash.replace(/^#\/?/, '').split('/'); return { screen: s || 'home', arg: a.join('/') || null }; }
export const go = (p) => { location.hash = `#/${p}`; };

// 실제 화면을 끼워 넣고 시안의 모양(CSS)만 입힌다
let frame = null;
export function closeFrame() { if (frame) { frame.remove(); frame = null; } }
export async function embed(host, page, cssUrl, { ready = null } = {}) {
  closeFrame();
  const css = await (await fetch(cssUrl, { cache: 'no-cache' })).text();
  const f = document.createElement('iframe');
  f.className = 'embed'; f.title = '3D 학습 화면'; f.allow = 'fullscreen';
  f.style.visibility = 'hidden';
  frame = f;
  f.src = `${ROOT}${page}`;
  f.addEventListener('load', () => {
    const d = f.contentDocument; if (!d) return;
    const st = d.createElement('style'); st.textContent = css; d.head.append(st);
    d.documentElement.classList.add('proto');
    f.style.visibility = '';
    if (ready) ready(f.contentWindow, d, f);
  });
  host.append(f);
  return f;
}
const until = (fn, ms = 60000) => new Promise((res) => { const t = performance.now(); const k = () => { let v = false; try { v = fn(); } catch (e) { v = false; } if (v) res(true); else if (performance.now() - t > ms) res(false); else setTimeout(k, 120); }; k(); });
// 학습 시작: 시작 화면을 건너뛰고 고른 모드·화면으로 바로 시작한다. 끝나면 실제 결과를 돌려준다
export async function startLesson(host, id, { mode = 'guide', pace = 'full', css, onState = null, onDone = null } = {}) {
  return embed(host, `play.html?lesson=${encodeURIComponent(id)}&demo=1`, css, {
    ready: async (w, d, f) => {
      if (!await until(() => w.__play && ['ready', 'error'].includes(w.__play.game.state))) return;
      const P = w.__play;
      if (P.game.state === 'error') { if (onState) onState('error'); return; }
      const sel = d.getElementById('sel-pace'); sel.value = pace; sel.dispatchEvent(new w.Event('change', { bubbles: true }));
      const r = d.querySelector(`#sel-mode input[value="${mode}"]`); if (r) { r.checked = true; r.dispatchEvent(new w.Event('change', { bubbles: true })); }
      await P.engine.director.ready();
      d.getElementById('btn-start').click();
      P.game.onChange((k) => { if (onState) onState(P.game.state, P); });
      if (onState) onState(P.game.state, P);
      await until(() => f.isConnected && P.game.state === 'completed', 3600000);
      if (!f.isConnected) return;
      await new Promise((x) => setTimeout(x, 3200));
      const kv = [...d.querySelectorAll('#done-kv dt')].map((dt) => [dt.textContent, dt.nextElementSibling ? dt.nextElementSibling.textContent : '']);
      const out = { id, mode, kv, wrong: (d.getElementById('done-wrong') || {}).textContent || '', at: Date.now(), wrongCount: Object.keys(P.game.view.wrong_nodes || {}).length };
      try { sessionStorage.setItem('proto.result', JSON.stringify(out)); } catch (e) { /* 이 탭에서만 */ }
      if (onDone) onDone(out);
    },
  });
}
export const lastResult = () => { try { return JSON.parse(sessionStorage.getItem('proto.result') || 'null'); } catch (e) { return null; } };

// 전역 검색(Ctrl+K): 콘텐츠·구조. 입력 중(타이핑 화면)에는 열리지 않는다
export function palette(data, { onPick }) {
  const box = document.createElement('div');
  box.className = 'pal'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', '검색');
  box.innerHTML = '<div class="pal-in"><input type="search" placeholder="구조·기전 검색 (한글, 영어, 라틴어)" aria-label="검색어"><ul role="listbox"></ul><p class="pal-h">↑↓ 이동 · Enter 열기 · Esc 닫기</p></div>';
  document.body.append(box);
  const inp = box.querySelector('input'); const ul = box.querySelector('ul');
  let items = []; let at = 0; let last = null;
  const norm = (s) => String(s || '').toLowerCase().replace(/[\s·()\-]/g, '');
  const idx = [...data.lessons.map((l) => ({ kind: '기전', id: l.id, text: l.short, sub: l.system, key: norm(l.short + l.system + (l.subjects || []).join('')) })),
    ...Object.entries(data.terms).map(([id, t]) => ({ kind: '구조', id, text: t.s || id, sub: (t.la && t.la[0]) || '', key: norm([t.s, t.t, t.c, ...(t.l || []), ...(t.la || []), ...(t.se || []), id.replace(/^[a-z]+\./, '')].join('')) }))];
  function render() {
    const q = norm(inp.value);
    items = (q ? idx.filter((x) => x.key.includes(q)) : idx.slice(0, 8)).sort((a, b) => a.text.length - b.text.length).slice(0, 12);
    at = 0;
    ul.innerHTML = items.map((x, i) => `<li role="option" aria-selected="${i === at}" data-i="${i}"><span class="k">${x.kind}</span><b>${esc(x.text)}</b><small>${esc(x.sub)}</small></li>`).join('') || '<li class="none">찾지 못했습니다</li>';
  }
  const mark = () => [...ul.children].forEach((li, i) => li.setAttribute('aria-selected', String(i === at)));
  const close = () => { box.hidden = true; if (last) last.focus(); };
  const open = () => { last = document.activeElement; box.hidden = false; inp.value = ''; render(); inp.focus(); };
  const pick = (i) => { const x = items[i]; if (!x) return; close(); onPick(x); };
  inp.addEventListener('input', render);
  box.addEventListener('click', (e) => { if (e.target === box) close(); const li = e.target.closest('li[data-i]'); if (li) pick(Number(li.dataset.i)); });
  box.addEventListener('keydown', (e) => { if (e.isComposing) return; if (e.key === 'Escape') close(); if (e.key === 'ArrowDown') { at = Math.min(items.length - 1, at + 1); mark(); e.preventDefault(); } if (e.key === 'ArrowUp') { at = Math.max(0, at - 1); mark(); e.preventDefault(); } if (e.key === 'Enter') pick(at); });
  document.addEventListener('keydown', (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k' && route().screen !== 'flow') { e.preventDefault(); open(); } });
  return { open, close };
}
// 목록 거르기
export function filter(list, { q = '', subject = '', system = '', type = '', diff = '', done = '' }, data) {
  const n = (s) => String(s).toLowerCase();
  return list.filter((l) => (!q || n(l.title + l.system + (l.chapter || '')).includes(n(q))) && (!subject || (l.subjects || []).includes(subject)) && (!system || (l.system || '').includes(system)) && (!type || l.type.includes(type)) && (!diff || String(l.difficulty) === String(diff)) && (!done || (done === 'y') === recOf(data, l.id).length > 0));
}
