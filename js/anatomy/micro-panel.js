// Micro Anatomy 패널 (STEP 05-C): 조직·기능 단위·세포·세포소기관·막·분자 모델 목록과 규모 전환 링크
// - 데이터: content/anatomy/micro/index.json (tools/anatomy/make_micro_scenes.py), scale-transitions.json
// - 미세 장면은 모두 "독립 확대 장면"이다. 실제 장기 안 위치에 맞춰 놓은 것이 아니다.
// - 이동은 페이지 주소(?scene=micro&id=)로 한다. 돌아갈 곳(from)을 주소에 넣어 상위 장면 상태(초점 구조)를 되살린다.

const LEVEL_KO = { ORGAN_PART: '장기 부분', TISSUE: '조직', FUNCTIONAL_UNIT: '기능 단위', CELL: '세포', ORGANELLE: '세포소기관', MEMBRANE: '세포막·수송', MOLECULAR_COMPLEX: '분자 복합체', MOLECULE: '분자' };
const ORIGIN_KO = { PROCEDURAL_CONCEPTUAL: '절차 생성 개념 모델', MANUAL_CONCEPTUAL: '직접 만든 개념 모델', EXPERIMENTAL_STRUCTURE: '실험 구조(PDB)',
  PREDICTED_STRUCTURE: '예측 구조', IMAGING_DERIVED: '영상 기반', REFERENCE_COORDINATES: '표준 좌표(PDB CCD, 실험 구조 아님)' };
const VERIF_KO = { SOURCE_CONFIRMED: '출처 확인', GEOMETRY_CHECKED: '기하 검사', COURSE_MATERIAL_CHECKED: '강의자료 대조', EXPERT_REVIEW_PENDING: '전문가 검토 전', EXPERT_REVIEWED: '전문가 검토 완료' };

// 05-C+ 교재·강의 대조 상태(content/anatomy/micro/evidence.json → index.checks). AI 대조이며 전문가 검토가 아니다.
const CHECK_KO = { TEXTBOOK_CHECKED: '교재 대조', LECTURE_CHECKED: '강의자료 대조', LECTURE_TRANSCRIPT_CHECKED: '녹음 정리본 대조', FIGURE_CHECKED: '그림 대조',
  MORPHOLOGY_CHECKED: '형태 대조', QUANTITATIVE_REFERENCE_CHECKED: '수치 근거', PHYSIOLOGY_CHECKED: '기전 대조', GEOMETRY_CHECKED: '기하 검사',
  CONFLICT_FOUND: '자료 간 불일치 있음', SOURCE_INSUFFICIENT: '일부 근거 부족', EXPERT_REVIEW_PENDING: '전문가 검토 전', EXPERT_REVIEWED: '전문가 검토 완료' };

export { LEVEL_KO, ORIGIN_KO, VERIF_KO, CHECK_KO };

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export async function loadMicroIndex() {
  const r = await fetch('content/anatomy/micro/index.json', { cache: 'no-cache' });
  if (!r.ok) throw new Error('미세 구조 목록을 읽지 못했습니다');
  return r.json();
}

export function microUrl(id, from = null) {
  return `explorer.html?scene=micro&id=${encodeURIComponent(id)}${from ? `&from=${encodeURIComponent(from)}` : ''}`;
}

// 왼쪽 패널: 수준별 목록 + 검색
export function createMicroPanel({ container, index, currentId = null }) {
  container.innerHTML = `<details class="micro-lib"${currentId ? ' open' : ''}><summary><b>미세 구조 라이브러리</b> <span class="muted">${index.models.length}</span></summary>
    <p class="note">조직·세포·세포소기관·분자 모델. 모두 독립 확대 장면이며 개념 모델과 실제 구조(PDB)를 구분해 표시합니다.</p>
    <input class="micro-q" type="search" placeholder="예: 적혈구, 폐포, 시냅스, hemoglobin" autocomplete="off"><div class="micro-list"></div></details>`;
  const list = container.querySelector('.micro-list');
  const q = container.querySelector('.micro-q');
  function render() {
    const t = q.value.trim().toLowerCase();
    const by = new Map();
    for (const m of index.models) {
      if (t && !(`${m.ko} ${m.en} ${m.id}`.toLowerCase().includes(t))) continue;
      if (!by.has(m.level)) by.set(m.level, []);
      by.get(m.level).push(m);
    }
    list.innerHTML = '';
    for (const lv of index.levels) {
      const ms = by.get(lv);
      if (!ms) continue;
      const d = document.createElement('details');
      d.className = 'folder';
      if (t || ms.some((m) => m.id === currentId)) d.open = true;
      d.innerHTML = `<summary>${esc(LEVEL_KO[lv] || lv)} (${ms.length})</summary>`;
      const ul = document.createElement('ul');
      for (const m of ms) {
        const li = document.createElement('li');
        li.innerHTML = `<a class="micro-item${m.id === currentId ? ' active' : ''}" href="${microUrl(m.id)}" title="${esc(m.en)} · ${esc(ORIGIN_KO[m.model_origin] || m.model_origin)}">${esc(m.ko)}`
          + `${m.model_origin === 'EXPERIMENTAL_STRUCTURE' ? ' <span class="badge src">PDB</span>' : ''}</a>`;
        ul.appendChild(li);
      }
      d.appendChild(ul);
      list.appendChild(d);
    }
    if (!list.children.length) list.innerHTML = '<p class="muted">결과 없음</p>';
  }
  q.addEventListener('input', render);
  render();
  return { render };
}

// 미세 장면 배지: 수준·배율·출처·검증 + 상위/하위 규모 링크
export function renderMicroBadge({ container, def, index, from }) {
  const m = def.micro;
  const me = index.models.find((x) => x.id === m.id) || {};
  const ups = (me.parents || []).map((p) => {
    if (p.startsWith('atlas:')) {
      const id = p.slice(6);
      return `<a href="explorer.html?scene=atlas&focus=${encodeURIComponent(id)}&mode=ghost">전신 Atlas: ${esc((window.__nfx && window.__nfx.terms && (window.__nfx.terms.get(id) || {}).s) || id)}</a>`;
    }
    const pm = index.models.find((x) => x.id === p);
    return pm ? `<a href="${microUrl(p, m.id)}">${esc(LEVEL_KO[pm.level] || '')}: ${esc(pm.ko)}</a>` : '';
  }).filter(Boolean);
  if (from && !ups.length) ups.push(`<a href="${from.startsWith('atlas:') ? `explorer.html?scene=atlas&focus=${encodeURIComponent(from.slice(6))}` : microUrl(from)}">돌아가기</a>`);
  const downs = (me.children || []).map((c) => {
    const cm = index.models.find((x) => x.id === c);
    return cm ? `<a href="${microUrl(c, m.id)}">${esc(LEVEL_KO[cm.level] || '')}: ${esc(cm.ko)}</a>` : '';
  }).filter(Boolean);
  container.innerHTML = `<details><summary class="mb-row"><b>${esc(LEVEL_KO[m.level] || m.level)}</b> · ${esc(m.scale_note)} · ${esc(ORIGIN_KO[m.model_origin] || m.model_origin)}</summary>`
    + `<div class="mb-row muted">${esc(ORIGIN_KO[m.model_origin] || m.model_origin)} · ${esc(VERIF_KO[m.verification] || m.verification)} · ${esc(m.magnification_note || '')}</div>`
    + (me.condition && me.condition !== 'NORMAL' ? '<div class="mb-row"><b>병태(손상) 상태 모델</b> — 정상 구조 모델과 따로 만든 장면</div>' : '')
    + ((me.checks || []).length ? `<div class="mb-row muted">자료 대조(AI, 전문가 검토 아님): ${(me.checks || []).map((c) => esc(CHECK_KO[c] || c)).join(' · ')}</div>` : '')
    + (ups.length ? `<div class="mb-row">▲ 상위 규모: ${ups.join(' · ')}</div>` : '')
    + (downs.length ? `<div class="mb-row">▼ 하위 규모: ${downs.join(' · ')}</div>` : '') + '</details>';
  container.hidden = false;
}
