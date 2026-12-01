// STEP 05-E 통합 해부학 검색: 이 장면의 구조 + 미세 구조(조직·세포·분자) + 기전 + 전신 해부학 DB(모델 없는 구조 포함)
// - 기존 anatomy-search(장면)·registry-search(DB)·미세 목록을 함께 쓴다. 새 검색 엔진을 만들지 않는다.
// - 한글 조합 중(isComposing)의 Enter·방향키는 무시한다. 늦게 온 DB 결과는 버린다.
import { createRegistrySearch, MODEL_KO, LEVEL_KO } from '../anatomy/registry-search.js';

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const norm = (t) => String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFC').toLowerCase().replace(/[\s_\-·.,()'’:†]/g, '');
const STATUS_KO = { AVAILABLE: '모델 있음', PARTIAL: '일부만 있음', MISSING: '모델 없음', NOT_LOADED: '모델 있음', PARTLY_LOADED: '모델 있음' };
export const SYSTEM_KO = { skeletal: '골격계', muscular: '근육계', nervous: '신경계·감각', cardiovascular: '심혈관계', respiratory: '호흡기계', digestive: '소화기계', urinary: '비뇨기계', endocrine: '내분비계', lymphatic_immune: '림프·면역계', integumentary: '외피계', reproductive: '생식계', unassigned: '미분류' };

export function createAtlasSearch({ E, state, learning, input, list, onMechanism, onConcept }) {
  const reg = createRegistrySearch();
  let token = 0;
  let timer = null;
  let rows = [];
  let active = -1;

  function local(q) {
    const out = [];
    for (const r of E.search.search(q, 10)) {
      const s = E.anatomy.get(r.id);
      const p = s && s.parent_id ? E.anatomy.get(s.parent_id) : null;
      out.push({ kind: 'structure', id: r.id, ko: r.name_ko, en: r.name_en, pending: s.name_pending, meta: `${r.matched === 'latin' ? `라틴어 ${r.matchedText} · ` : r.matched === 'alias' || r.matched === 'clinical' || r.matched === 'textbook' ? `${r.matchedText} · ` : ''}${SYSTEM_KO[s.anatomical_system] || ''}${p ? ` · 상위 ${p.name_ko}` : ''} · ${STATUS_KO[r.status] || r.status}` });
    }
    return out;
  }
  function microRows(q) {
    if (!E.microIndex) return [];
    const n = norm(q);
    return E.microIndex.models.filter((m) => norm(m.ko).includes(n) || norm(m.en).includes(n) || norm(m.id).includes(n)).slice(0, 8)
      .map((m) => ({ kind: 'micro', id: m.id, ko: m.ko, en: m.en, meta: `${LEVEL_KO[m.level] || m.level}${m.condition === 'PATHOLOGY' ? ' · 병태' : ''} · ${m.model_origin === 'EXPERIMENTAL_STRUCTURE' ? '실험 구조' : '교육용 개념 모델'}` }));
  }
  function mechRows(q) {
    if (!learning) return [];
    const n = norm(q);
    return Object.values(learning.mechanisms).filter((m) => norm(m.name_ko).includes(n)).slice(0, 5)
      .map((m) => ({ kind: 'mechanism', id: m.id, ko: m.name_ko, en: '', meta: m.lesson ? '기전 · 학습 가능' : '기전 · 구현 대기' }));
  }

  function draw(groups, note = '') {
    list.innerHTML = '';
    rows = [];
    active = -1;
    for (const [title, items] of groups) {
      if (!items.length) continue;
      const g = document.createElement('li');
      g.className = 'sr-group';
      g.setAttribute('role', 'presentation');
      g.textContent = title;
      list.appendChild(g);
      for (const it of items) {
        const li = document.createElement('li');
        li.setAttribute('role', 'presentation');
        const b = document.createElement('button');
        b.type = 'button';
        b.id = `sr-${rows.length}`;
        b.setAttribute('role', 'option');
        b.setAttribute('aria-selected', 'false');
        b.innerHTML = `<span class="sr-name">${esc(it.ko || it.en)} <span class="en">${esc(it.ko ? it.en : '')}</span></span><span class="sr-meta">${esc(it.meta)}</span>`;
        b.addEventListener('click', () => choose(it));
        li.appendChild(b);
        list.appendChild(li);
        rows.push({ it, b });
      }
    }
    if (!rows.length || note) {
      const li = document.createElement('li');
      li.className = 'sr-group';
      li.textContent = note || '검색 결과 없음';
      list.appendChild(li);
    }
  }

  async function run() {
    const q = input.value.trim();
    const my = ++token;
    if (!q) { list.innerHTML = ''; return; }
    const groups = [['이 장면의 구조', local(q)], ['기전', mechRows(q)], ['미세 구조(조직·세포·분자)', microRows(q)]];
    draw(groups, '전신 해부학 DB 찾는 중…');
    let res;
    try { res = await reg.search(q, {}, { limit: 14 }); } catch (_) { res = null; }
    if (my !== token) return;
    const here = new Set(groups[0][1].map((x) => x.id));
    const db = res ? res.results.filter((r) => !here.has(r.id)).slice(0, 8).map((r) => ({ kind: E.anatomy.has(r.id) ? 'structure' : 'concept', id: r.id, ko: r.name_ko, en: r.name_en, rec: r,
      meta: [r.systems.map((s) => SYSTEM_KO[s] || s).slice(0, 2).join('·'), LEVEL_KO[r.level] || r.level, r.parent_en ? `상위 ${r.parent_en}` : '', E.anatomy.has(r.id) ? '모델 있음' : MODEL_KO[r.model_status] || r.model_status].filter(Boolean).join(' · ') })) : [];
    groups.push(['전신 해부학 DB', db]);
    draw(groups, res ? '' : 'DB 검색을 쓸 수 없습니다(네트워크).');
  }

  async function choose(it) {
    state.addSearch(input.value);
    token += 1; clearTimeout(timer);      // 늦게 온 DB 결과가 고른 뒤에 목록을 다시 열지 않게
    list.innerHTML = '';
    input.blur();
    if (it.kind === 'structure') { await E.atlas.visit(it.id); return; }
    if (it.kind === 'micro') { location.href = `explorer.html?scene=micro&id=${encodeURIComponent(it.id)}`; return; }
    if (it.kind === 'mechanism') { onMechanism(it.id); return; }
    onConcept(it.rec);
  }

  function mark(i) {
    if (!rows.length) return;
    active = (i + rows.length) % rows.length;
    rows.forEach((r, k) => r.b.setAttribute('aria-selected', String(k === active)));
    rows[active].b.scrollIntoView({ block: 'nearest' });
    input.setAttribute('aria-activedescendant', `sr-${active}`);
  }

  input.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(run, 160); });
  input.addEventListener('focus', () => { if (input.value.trim() && !list.children.length) run(); });
  input.addEventListener('keydown', (ev) => {
    if (ev.isComposing || ev.keyCode === 229) return;       // 한글 조합 중
    if (ev.key === 'ArrowDown') { ev.preventDefault(); mark(active + 1); }
    else if (ev.key === 'ArrowUp') { ev.preventDefault(); mark(active - 1); }
    else if (ev.key === 'Enter') { ev.preventDefault(); const r = rows[active >= 0 ? active : 0]; if (r) choose(r.it); }
    else if (ev.key === 'Escape') { list.innerHTML = ''; input.blur(); }
  });
  document.addEventListener('pointerdown', (ev) => { if (!list.contains(ev.target) && ev.target !== input) { token += 1; clearTimeout(timer); list.innerHTML = ''; } });

  const first = new URLSearchParams(location.search).get('find');
  if (first) { input.value = first.slice(0, 80); setTimeout(() => { run(); input.focus(); }, 0); }

  return { run, reg, get rows() { return rows.map((r) => r.it); } };
}
