// Explorer "전신 해부학 DB" 패널 (STEP 05-A)
// - 전신 Registry 검색(계통·영역·좌우·규모·모델 상태 필터). 모델이 없는 구조도 결과에 보인다.
// - 결과를 누르면 상세(ID, 계통, 영역, 규모, 좌우, 성별, 모델 상태, 상위 구조, 자산)를 보여 준다.
// - 지금 장면에 있는 구조면 바로 초점, 전신 시범 장면에 있는 구조면 그 장면으로 이동하는 링크를 준다.
// - 해부학 개념과 3D 객체는 다르다: 검색 결과를 3D 객체로 만들지 않는다.

import { createRegistrySearch, MODEL_KO, LEVEL_KO, LAT_KO, REGION_KO } from './registry-search.js';

const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };

export function createRegistryPanel({ container, explorer, wholeBodyIds = null, sceneKey = 'whole-body', log = () => {} }) {
  const rs = createRegistrySearch();
  let wb = wholeBodyIds;      // 전신 시범 장면에서 선택할 수 있는 구조 ID
  container.innerHTML = '';
  const head = el('div', 'rp-head');
  head.append(el('h2', '', '전신 해부학 DB'), el('p', 'muted', '모든 계통의 구조를 찾습니다. 3D 모델이 없는 구조도 나옵니다.'));
  const q = el('input');
  q.type = 'search';
  q.placeholder = '예: 콩팥, 신장, kidney, FMA7203, UBERON:0002113';
  q.setAttribute('aria-label', '전신 해부학 DB 검색');
  const f = el('div', 'rp-filters');
  const sel = (label, opts) => { const s = el('select'); s.setAttribute('aria-label', label); s.append(new Option(label, '')); for (const [v, t] of opts) s.append(new Option(t, v)); f.append(s); return s; };
  const fSys = sel('계통 전체', []);
  const fReg = sel('영역 전체', Object.entries(REGION_KO));
  const fLat = sel('좌우 전체', Object.entries(LAT_KO));
  const fLvl = sel('규모 전체', Object.entries(LEVEL_KO));
  const fMod = sel('모델 상태 전체', Object.entries(MODEL_KO));
  const status = el('div', 'muted rp-status');
  const list = el('ul', 'results rp-results');
  const detail = el('div', 'rp-detail');
  detail.hidden = true;
  container.append(head, q, f, status, list, detail);

  rs.loadMeta().then((m) => {
    for (const s of m.shards) fSys.append(new Option(`${s.name_ko} (${s.count.toLocaleString()})`, s.system));
    status.textContent = `등록 ${m.total_rows.toLocaleString()}개 · 계통별 색인 ${m.shards.length}개(필요할 때 불러옴)`;
  }).catch((e) => { status.textContent = `DB 색인을 읽지 못했습니다: ${e.message}`; });

  let seq = 0;
  async function run() {
    const my = ++seq;
    const text = q.value.trim();
    const filters = { region: fReg.value || null, laterality: fLat.value || null, level: fLvl.value || null, model: fMod.value || null };
    if (fSys.value) filters.systemAll = fSys.value;
    if (!text && !Object.values(filters).some(Boolean)) { list.innerHTML = ''; return; }
    status.textContent = '찾는 중…';
    // 계통을 고르면 그 계통 소속 전체(여러 계통 소속 포함)를 찾으려고 모든 조각을 훑는다. 텍스트가 없으면 고른 계통 조각만.
    const shardFilter = !text && fSys.value ? [fSys.value] : [];
    const r = await rs.search(text, { ...filters, systems: shardFilter }, { limit: 80 });
    if (my !== seq) return;
    status.textContent = `${r.total.toLocaleString()}개 (상위 ${r.results.length}) · ${r.scanned.toLocaleString()}개 확인 · ${Math.round(r.ms)} ms`;
    list.innerHTML = '';
    for (const x of r.results) {
      const li = el('li');
      const b = el('button');
      b.type = 'button';
      b.innerHTML = '';
      const name = el('span', '', x.name_ko || x.name_en);
      name.append(' ', el('span', 'en', x.name_ko ? x.name_en : ''));
      const badge = el('span', `badge rp-${x.model_status}`, MODEL_KO[x.model_status] || x.model_status);
      b.append(name, badge);
      b.addEventListener('click', () => show(x));
      li.append(b);
      list.append(li);
    }
  }
  let timer = null;
  const later = () => { clearTimeout(timer); timer = setTimeout(run, 180); };
  q.addEventListener('input', later);
  for (const s of [fSys, fReg, fLat, fLvl, fMod]) s.addEventListener('change', run);

  function row(k, v) { const d = el('div', 'rp-row'); d.append(el('b', '', k), el('span', '', v || '-')); return d; }

  async function show(x) {
    detail.hidden = false;
    detail.innerHTML = '';
    detail.append(el('h3', '', `${x.name_ko || '(한글 이름 미확인)'} · ${x.name_en}`));
    detail.append(row('ID', x.id), row('FMA / UBERON / CL', [x.fma_id, x.uberon_id, x.cl_id].filter(Boolean).join(' · ')),
      row('계통', x.systems.join(', ')), row('영역', x.regions.map((r) => REGION_KO[r] || r).join(', ')),
      row('규모 · 좌우 · 성별', `${LEVEL_KO[x.level] || x.level} · ${LAT_KO[x.laterality] || x.laterality} · ${x.sex === 'UNSPECIFIED' ? '구분 없음/미확인' : x.sex}`),
      row('모델 상태', MODEL_KO[x.model_status] || x.model_status), row('자산', x.assets.join(', ')),
      row('상위 구조', x.parent_id ? `${x.parent_en} (${x.parent_id})` : ''),
      row('동의어', [...x.ko_alt, ...x.en_alt].slice(0, 8).join(', ')));
    const acts = el('div', 'row');
    if (explorer && explorer.anatomy.has(x.id)) {
      const b = el('button', 'primary', '이 장면에서 보기');
      b.type = 'button';
      b.addEventListener('click', async () => { await explorer.manager.focus(x.id); explorer.manager.select(x.id); });
      acts.append(b);
    } else if (wb && wb.has(x.id)) {
      const a = el('a', 'btn', sceneKey === 'atlas' ? '전신 Atlas에서 보기' : '전신 시범 장면에서 보기');
      a.href = `explorer.html?scene=${sceneKey}&focus=${encodeURIComponent(x.id)}`;
      acts.append(a);
    } else {
      acts.append(el('span', 'muted', x.model_status === 'INTEGRATED' ? '모델은 있으나 이 장면에서 따로 선택할 수 없습니다(상위 구조 메시에 포함될 수 있음).' : '사용할 수 있는 3D 모델이 없습니다. 임의 형상을 만들지 않습니다.'));
    }
    detail.append(acts);
    if (x.parent_id) {
      const up = el('button', '', '상위 구조 보기');
      up.type = 'button';
      up.addEventListener('click', async () => { const p = await rs.get(x.parent_id); if (p) show(p); });
      acts.append(up);
    }
  }

  return { search: rs, setWholeBodyIds(s) { wb = s; }, run, show };
}
