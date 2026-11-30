// Anatomy Coverage Dashboard (STEP 05-A, 개발자 화면)
// 읽는 것: content/anatomy/registry/coverage/{coverage,validation,requirements-report}.json, search-index/meta.json
// 계산하지 않고 보여 주기만 한다(수치는 tools/anatomy/*.py가 만든다).

import { createRegistryPanel } from './registry-panel.js';
import { MODEL_KO, LEVEL_KO, LAT_KO } from './registry-search.js';

const $ = (id) => document.getElementById(id);
const BASE = 'content/anatomy/registry/';
const fmt = (n) => (n === null || n === undefined ? '-' : Number(n).toLocaleString());
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const bar = (pct) => `<div class="bar" title="${pct ?? 0}%"><i style="width:${Math.min(100, pct || 0)}%"></i></div>`;

async function j(url) { const r = await fetch(url, { cache: 'no-cache' }); if (!r.ok) throw new Error(`${url} ${r.status}`); return r.json(); }

async function main() {
  const t0 = performance.now();
  const [cov, val, req] = await Promise.all([j(BASE + 'coverage/coverage.json'), j(BASE + 'coverage/validation.json'), j(BASE + 'coverage/requirements-report.json')]);
  const t = cov.totals;
  const cards = [
    ['등록 해부학 개념', t.concepts], ['성인·일반 / 발생학', `${fmt(t.adult_or_unspecified)} / ${fmt(t.developmental)}`], ['한글 이름(확인 / 초안)', `${fmt(t.ko_confirmed)} / ${fmt(t.ko_draft)}`],
    ['원본 모델 확인', t.source_confirmed], ['원본 다운로드됨', t.downloaded], ['GLB 변환·엔진 연결', t.integrated], ['교육용 개념 모델', t.conceptual], ['모델 없음(조사 후)', t.missing],
    ['출처 개별 확인 필요', t.source_license_needs_object_check], ['관계 데이터', t.relationships], ['전문가 검토 완료', t.expert_reviewed], ['배포 모델 파일(GLB)', t.model_files_deployed],
  ];
  $('cards').innerHTML = cards.map(([k, v]) => `<div class="card"><b>${typeof v === 'number' ? fmt(v) : esc(v)}</b><span>${esc(k)}</span></div>`).join('');
  // STEP 05-B: 전신 모델 라이브러리 (model-library.json, tools/anatomy/library_coverage.py)
  try {
    const lib = await j(BASE + 'coverage/model-library.json');
    const m = lib.summary;
    const lc = [['Atlas 모델 구조(선택 단위)', m.atlas_model_structures], ['  Registry 개념 연결', m.atlas_model_structures_registry],
      ['  Registry 밖(Z-Anatomy 매핑 필요)', m.atlas_model_structures_unmapped_za], ['상위 구조(Registry 관계)', m.atlas_group_structures],
      ['전신 좌표 통합 구조', m.in_whole_body_coordinates], ['독립 장면 전용', m.standalone_scene_only], ['라이브러리 GLB 파일', m.model_files_library],
      ['라이브러리 노드', m.model_nodes_library], ['삼각형', m.triangles_library], ['파일 크기(MB)', (m.bytes_library / 1e6).toFixed(1)],
      ['기본 숨김(겹침·덮는 막)', m.composite_alternates_hidden + m.default_hidden_membranes], ['전문가 검토 완료', m.expert_reviewed]];
    $('lib-cards').innerHTML = lc.map(([k, v]) => `<div class="card"><b>${typeof v === 'number' ? fmt(v) : esc(v)}</b><span>${esc(k)}</span></div>`).join('');
    $('lib-layers').innerHTML = '<tr><th>레이어</th><th>모델 구조</th><th>노드</th><th>삼각형</th><th>파일</th><th>MB</th><th>기본 표시</th><th>출처</th></tr>'
      + Object.values(lib.layers).map((x) => `<tr><td>${esc(x.name_ko)}</td><td>${fmt(x.model_structures)}</td><td>${fmt(x.nodes)}</td><td>${fmt(x.triangles)}</td><td>${x.files}</td><td>${(x.bytes / 1e6).toFixed(2)}</td><td>${x.default_visible ? '예' : '-'}</td><td>${esc(x.sources.join(', '))}</td></tr>`).join('');
    const ST = { PRESENT: '있음', PARTIAL: '일부', MISSING: '없음' };
    $('lib-check').innerHTML = '<tr><th>계통 기준 목록</th><th>항목</th><th>있음</th><th>일부</th><th>없음</th><th>있음 비율</th><th></th><th>없는 구조</th></tr>'
      + Object.entries(lib.checklist_rate).map(([k, r]) => `<tr><td>${esc(k)}</td><td>${r.items}</td><td>${r.present}</td><td>${r.partial}</td><td>${r.missing}</td><td>${r.present_pct}%</td><td>${bar(r.present_pct)}</td><td class="muted">${esc(lib.checklist[k].filter((x) => x.status !== 'PRESENT').map((x) => `${x.item}(${ST[x.status]})`).join(', '))}</td></tr>`).join('');
  } catch (err) { $('lib-cards').innerHTML = `<p class="muted">모델 라이브러리 현황 없음: ${esc(err.message)}</p>`; }
  // STEP 05-G: 한글화·누락 모델·학습 콘텐츠 (step05g.json, tools/anatomy/make_g_reports.py)
  try {
    const g = await j(BASE + 'coverage/step05g.json');
    const L = g.localization;
    const p = (v) => `${fmt(v)} (${(v / L.structures * 100).toFixed(1)}%)`;
    $('g-terms').innerHTML = '<tr><th>한글화 지표</th><th>값</th></tr>' + [['기준 구조(고정 분모)', fmt(L.structures)], ['조사·분류 완료', p(L.surveyed)], ['한글 표시 가능(후보 포함)', p(L.displayable)], ['이름 근거 확인', p(L.confirmed)], ['교재 짝 확인', fmt(L.by_status.TEXTBOOK_CONFIRMED)], ['강의자료 짝 확인', fmt(L.by_status.LECTURE_CONFIRMED)],
      ['공식 용어집 확인', fmt(L.by_status.STANDARD_TERM_CONFIRMED || 0)], ['공개 DB(같은 ID) 확인', fmt(L.by_status.EXTERNAL_REFERENCE_CONFIRMED)], ['용어만 자료에 나옴', fmt(L.term_seen_only)], ['후보만(검토 대기)', p(L.candidate_only)], ['이름 없음', fmt(L.unresolved)], ['이름 충돌', fmt(L.conflict_pending)], ['라틴어 등록', p(L.latin)], ['전문가 검토', fmt(L.expert_reviewed)]].map(([a, b]) => `<tr><td>${a}</td><td>${b}</td></tr>`).join('');
    $('g-models').innerHTML = '<tr><th>누락 모델 범주</th><th>결과</th><th>모델(출처·구조 수)</th></tr>' + g.models.map((m) => `<tr><td>${esc(m.category)}</td><td>${esc(m.status)}</td><td>${m.models.map((x) => `<a href="explorer.html?scene=micro&id=${encodeURIComponent(x.id)}">${esc(x.id)}</a> (${x.origin === 'IMAGING_DERIVED' ? '영상 기반' : '개념'}, ${x.structures})`).join('<br>')}</td></tr>`).join('') + `<tr><td>영상 기반 / 개념 모델 수</td><td colspan="2">${g.imaging_models} / ${g.concept_models}</td></tr><tr><td>선택 가능한 구조</td><td colspan="2">Atlas ${fmt(g.selectable.atlas_model_structures)} · 확대 장면 구성 요소 ${fmt(g.selectable.micro_components)}</td></tr>`;
    const c = g.mechanism_counts;
    $('g-mechs').innerHTML = `<tr><th colspan="5">기준 기전 ${c.base} · 수업 있음 ${c.with_lesson} · 실행 가능 ${c.PLAYABLE} · 부분 ${c.PARTIALLY_PLAYABLE} · 미구현 ${c.BLOCKED} · 모든 문제에 자료 근거 ${c.textbook_all}</th></tr><tr><th>기전</th><th>수업</th><th>문제</th><th>상태</th><th>부족한 것</th></tr>` + g.mechanisms.map((m) => `<tr><td>${esc(m.name)}</td><td>${m.lesson ? `<a href="play.html?lesson=${encodeURIComponent(m.lesson)}">${esc(m.lesson)}</a>` : '-'}</td><td>${m.ref_nodes}/${m.nodes}</td><td>${esc(m.flags.slice(1).join(' '))}</td><td class="muted">${esc(m.lack.join('; '))}</td></tr>`).join('');
  } catch (err) { $('g-terms').innerHTML = `<tr><td class="muted">05-G 현황 없음: ${esc(err.message)}</td></tr>`; }
  // STEP 05-E: 통합 Atlas 관찰 범위 (atlas.json, tools/anatomy/atlas_coverage.py)
  try {
    const at = await j(BASE + 'coverage/atlas.json');
    $('atlas-table').innerHTML = '<tr><th>지표</th><th>값</th><th>분모·기준</th></tr>' + at.metrics.map((m) => `<tr><td>${esc(m.name_ko)}</td><td>${fmt(m.value)}</td><td class="muted">${m.denominator ? `${fmt(m.denominator)} · ` : ''}${esc(m.scope)}</td></tr>`).join('');
  } catch (err) { $('atlas-table').innerHTML = `<tr><td class="muted">Atlas 현황 없음: ${esc(err.message)}</td></tr>`; }
  // STEP 05-D: 해부 연결망·기전 준비도 (connectivity.json, tools/anatomy/mechanism_resolver.py)
  try {
    const cn = (await j(BASE + 'coverage/connectivity.json')).metrics;
    const KO = { textbook_structures_checked: '교재·강의에서 확인한 구조 항목', textbook_relations: '교재에서 확인한 관계', lecture_relations: '강의자료로 대조한 관계',
      registered_relations: '등록된 관계', relations_with_model: '실제 모델이 연결된 관계', logical_routes: '논리 이동 경로(이동·신호·교환 관계)', paths_3d: '실제 3D 경로',
      paths_geometry_checked: '기하 검사 완료 경로', paths_lumen_validated: '내강 검증 경로', mechanisms_registered: '등록 기전', mechanisms_demo_ready: '시범 구현 가능 기전',
      mechanisms_missing_asset: '모델 부족 기전', mechanisms_missing_path: '3D 경로 부족 기전', mechanisms_missing_rule: '규칙 부족 기전', mechanisms_insufficient_evidence: '근거 부족 기전', expert_reviewed: '전문가 검토 완료' };
    $('conn-table').innerHTML = '<tr><th>지표</th><th>값</th><th>분모·기준</th></tr>' + Object.entries(cn).map(([k, [v, n]]) => `<tr><td>${esc(KO[k] || k)}</td><td>${fmt(v)}</td><td class="muted">${esc(n)}</td></tr>`).join('');
  } catch (err) { $('conn-table').innerHTML = `<tr><td class="muted">연결망 현황 없음: ${esc(err.message)}</td></tr>`; }
  // STEP 05-C+: 교재·강의 기준 검증 (textbook-validation.json, tools/references/make_evidence_registry.py)
  try {
    const tv = await j(BASE + 'coverage/textbook-validation.json');
    const m = tv.metrics;
    const v = (k) => m[k].value;
    const pct = (k) => (m[k].denominator ? `${v(k)} / ${m[k].denominator}` : String(v(k) ?? '-'));
    const rows = [
      ['자료 파일(교재·강의, 비공개 저장소)', `${m.reference_files.files}개 · ${fmt(m.reference_files.pages)}쪽 (텍스트 있는 쪽 ${fmt(m.reference_files.text_pages)})`, '스캔 전용 ' + m.reference_files.scanned_image_only_files + ', 읽기 실패 ' + m.reference_files.unreadable_files],
      ['이번에 쪽·그림까지 열람한 자료', String(m.reference_files.read_in_detail), '나머지는 색인만(쪽 단위 검색 가능)'],
      ['교재에서 모델과 비교한 구조 항목', String(v('textbook_structures_identified')), m.textbook_structures_identified.denominator_note],
      ['강의에서 모델과 비교한 구조 항목', String(v('lecture_structures_identified')), m.lecture_structures_identified.denominator_note],
      ['교재·강의 용어 대응', String(v('textbook_terms_mapped')), m.textbook_terms_mapped.denominator_note],
      ['자료와 대조한 미세 모델', pct('models_compared_with_sources'), '분모 = 미세 모델 전체'],
      ['그림과 대조한 모델', pct('models_figure_checked'), '2D 그림 대조 — 3D 형태 검증 아님'],
      ['정량 근거를 확보한 모델', pct('models_quantitative_checked'), ''],
      ['자료 근거로 세부 구조를 추가·수정한 모델', pct('models_with_detail_structures_from_sources'), 'GLB 재생성 후 화면 확인'],
      ['자료와 대조한 생리 기전', pct('mechanisms_checked'), ''],
      ['자료에 있으나 엔진 콘텐츠가 없는 기전', pct('mechanisms_engine_gap'), ''],
      ['자료가 없어 검증 못한 기전', pct('mechanisms_source_insufficient'), ''],
      ['자료 근거가 부족한 구조 항목', pct('structures_source_insufficient'), ''],
      ['자료 간 충돌', String(v('conflicts_found')), m.conflicts_found.denominator_note],
      ['전문가 검토 완료', pct('expert_reviewed'), 'AI 대조는 전문가 검토가 아님'],
    ];
    $('tv-table').innerHTML = '<tr><th>지표</th><th>값(분모)</th><th>비고</th></tr>' + rows.map(([a, b, c]) => `<tr><td>${esc(a)}</td><td>${esc(b)}</td><td class="muted">${esc(c)}</td></tr>`).join('');
  } catch (err) { $('tv-table').innerHTML = `<tr><td class="muted">교재 검증 현황 없음: ${esc(err.message)}</td></tr>`; }
  // STEP 05-C: 미세 구조 라이브러리 (micro-library.json, tools/anatomy/make_micro_catalog.py)
  try {
    const mi = await j(BASE + 'coverage/micro-library.json');
    const s = mi.summary;
    const mc = [['미세 모델(장면)', s.micro_models], ['관찰 가능한 구성 요소', s.observable_components], ['Registry 연결 모델', s.registry_linked_models],
      ['Registry 연결 구성 요소', s.registry_linked_components], ['실험 구조(PDB)', s.experimental_structures], ['표준 좌표(CCD)', s.reference_coordinates],
      ['절차 생성 개념 모델', s.procedural_conceptual], ['예측 구조', s.predicted_structures], ['전문가 검토 완료', s.expert_reviewed], ['파일 크기(MB)', (s.bytes / 1e6).toFixed(1)]];
    $('micro-cards').innerHTML = mc.map(([k, v]) => `<div class="card"><b>${typeof v === 'number' ? fmt(v) : esc(v)}</b><span>${esc(k)}</span></div>`).join('');
    $('micro-levels').innerHTML = '<tr><th>수준</th><th>모델 수</th></tr>' + Object.entries(s.by_level).map(([k, v]) => `<tr><td>${esc(k)}</td><td>${v}</td></tr>`).join('');
    const sec = {};
    for (const r of mi.checklist) { (sec[r.section] = sec[r.section] || []).push(r); }
    $('micro-check').innerHTML = '<tr><th>구역</th><th>항목</th><th>있음</th><th>있음 비율</th><th></th><th>없는 구조</th></tr>'
      + Object.entries(sec).map(([k, rs]) => { const p = rs.filter((x) => x.status === 'PRESENT').length; const pct = Math.round(100 * p / rs.length);
        return `<tr><td>${esc(k)}</td><td>${rs.length}</td><td>${p}</td><td>${pct}%</td><td>${bar(pct)}</td><td class="muted">${esc(rs.filter((x) => x.status !== 'PRESENT').map((x) => x.item).join(', '))}</td></tr>`; }).join('');
  } catch (err) { $('micro-cards').innerHTML = `<p class="muted">미세 구조 현황 없음: ${esc(err.message)}</p>`; }
  const rows = ['core', 'lecture', 'micro'].map((k) => cov.rates[k]);
  $('rates').innerHTML = '<tr><th>기준(분모)</th><th>분모</th><th>엔진 연결</th><th>확보율</th><th></th><th>원본 확인율</th></tr>'
    + rows.map((x) => `<tr><td>${esc(x.definition)}</td><td>${fmt(x.denominator)}</td><td>${fmt(x.model_integrated)}</td><td>${x.integrated_pct}%</td><td>${bar(x.integrated_pct)}</td><td>${x.source_pct}%</td></tr>`).join('');
  $('systems').innerHTML = '<tr><th>계통</th><th>소속 개념</th><th>한글 이름</th><th>장기·장기 부분(분모)</th><th>엔진 연결</th><th>확보율</th><th></th><th>원본 확인율</th></tr>'
    + Object.values(cov.systems).map((s) => `<tr><td>${esc(s.name_ko)}</td><td>${fmt(s.members)}</td><td>${fmt(s.ko_named)}</td><td>${fmt(s.organ_level_rate.denominator)}</td><td>${fmt(s.organ_level_rate.model_integrated)}</td><td>${s.organ_level_rate.integrated_pct}%</td><td>${bar(s.organ_level_rate.integrated_pct)}</td><td>${s.organ_level_rate.source_pct}%</td></tr>`).join('');
  $('models').innerHTML = '<tr><th>상태</th><th>개념</th></tr>' + Object.entries(cov.model_status).sort((a, b) => b[1] - a[1]).map(([k, v]) => `<tr><td>${esc(MODEL_KO[k] || k)} <span class="muted">${k}</span></td><td>${fmt(v)}</td></tr>`).join('')
    + `<tr><td colspan="2" class="muted">엔진 연결 ${fmt(t.integrated)} 중 ${fmt(t.integrated_by_element_coverage)}개는 구성 element가 다른 자산에 들어 있어 센 것(따로 선택 불가일 수 있음, 검토 목록)</td></tr>`;
  $('levels').innerHTML = '<tr><th>규모</th><th>개념</th></tr>' + Object.entries(cov.levels).map(([k, v]) => `<tr><td>${esc(LEVEL_KO[k] || k)}</td><td>${fmt(v)}</td></tr>`).join('')
    + '<tr><th>관계</th><th>수</th></tr>' + Object.entries(cov.relationships).sort((a, b) => b[1] - a[1]).map(([k, v]) => `<tr><td>${k}</td><td>${fmt(v)}</td></tr>`).join('')
    + '<tr><th>좌우</th><th>수</th></tr>' + Object.entries(cov.laterality).map(([k, v]) => `<tr><td>${esc(LAT_KO[k] || k)}</td><td>${fmt(v)}</td></tr>`).join('');
  const vs = val.summary;
  $('validation').innerHTML = `<p><b class="${vs.errors ? 'bad' : 'ok'}">기술 오류 ${fmt(vs.errors)}건</b> · <b class="warn">검토 목록 ${fmt(vs.reviews)}건</b> (개념 ${fmt(vs.concepts)} · 관계 ${fmt(vs.edges)} · ${esc(vs.checked)})</p>`
    + `<p class="muted">검토 목록: ${Object.entries(vs.review_codes).map(([k, v]) => `${k} ${v}`).join(' · ')}</p>`
    + (vs.errors ? `<p class="bad">${Object.entries(vs.error_codes).map(([k, v]) => `${k} ${v}`).join(' · ')}</p>` : '<p class="muted">오류는 자동으로 고치지 않습니다(tools/anatomy/validate_registry.py).</p>');
  $('mechs').innerHTML = '<tr><th>기전</th><th>구조</th><th>모델 필요</th><th>미연결 용어</th><th>상태 변수</th><th>콘텐츠</th></tr>'
    + req.mechanisms.map((m, i) => `<tr data-i="${i}" style="cursor:pointer"><td>${esc(m.name_ko)}<br><span class="muted">${esc(m.mechanism_id)}</span></td><td>${m.structures.length}</td><td>${m.models_needed.length}</td><td>${m.unresolved_terms.length}</td><td>${m.state_variables.in_physiology_model.length}/${m.state_variables.required.length}</td><td>${m.lesson_content ? `<a href="play.html?lesson=${esc(m.lesson_content)}">${esc(m.lesson_content)}</a>` : '-'}</td></tr>`).join('');
  $('mechs').addEventListener('click', (ev) => {
    const tr = ev.target.closest('tr[data-i]');
    if (!tr) return;
    const m = req.mechanisms[Number(tr.dataset.i)];
    $('mech-detail').innerHTML = `<h3>${esc(m.name_ko)} <span class="muted">${esc(m.mechanism_id)}</span></h3>`
      + `<p class="muted">유형 ${esc(m.types.join(', '))} · 강의 쪽 ${esc(m.references_pages.join(' / '))}</p>`
      + '<table><tr><th>구조</th><th>규모</th><th>모델</th><th>자산</th></tr>'
      + m.structures.map((s) => `<tr><td>${esc(s.name_ko || '')} <span class="muted">${esc(s.name_en || s.anatomical_id)}</span></td><td>${esc(LEVEL_KO[s.level] || s.level || '')}</td><td class="${s.needs_model ? 'warn' : 'ok'}">${esc(MODEL_KO[s.model_status] || s.model_status || '미등록')}${s.subtypes_with_models && s.subtypes_with_models.length ? ' (좌우 모델 있음)' : ''}</td><td>${esc((s.assets || []).join(', '))}</td></tr>`).join('')
      + '</table>'
      + `<p><b>미연결 용어:</b> ${esc(m.unresolved_terms.join(', ') || '없음')}</p>`
      + `<p><b>상태 변수:</b> 모델에 있음 ${esc(m.state_variables.in_physiology_model.join(', ') || '-')} · 없음 ${esc(m.state_variables.missing.join(', ') || '-')}</p>`
      + `<p><b>관계:</b> 구조 사이 등록 관계 ${m.relations_among_structures}개. ${esc(m.relations_needed_note)}</p>`
      + `<p><b>경로·애니메이션:</b> ${esc(m.animations_note)}</p>`
      + `<p class="warn"><b>검토 전:</b> ${esc(m.unreviewed.join(' · '))}</p>`;
  });
  $('cands').innerHTML = '<tr><th>#</th><th>구조</th><th>계통</th><th>원본</th><th>점수</th><th>이유</th></tr>'
    + cov.step05b_candidates.slice(0, 40).map((c, i) => `<tr><td>${i + 1}</td><td>${esc(c.name_ko || '')} <span class="muted">${esc(c.name_en)}</span></td><td>${esc(c.systems.join(', '))}</td><td>${esc(c.source)}${c.bp3d_elements ? ` · element ${c.bp3d_elements}` : ''}</td><td>${c.score}</td><td>${esc(c.why.join(', '))}</td></tr>`).join('');
  const panel = createRegistryPanel({ container: $('search-panel'), explorer: null, sceneKey: 'atlas' });
  try { panel.setWholeBodyIds(new Set((await j('content/anatomy/atlas/structures.json')).structures.map((s) => s.anatomical_id))); } catch (_) { /* 없음 */ }
  $('perf').textContent = `현황 데이터 읽기 ${Math.round(performance.now() - t0)} ms (coverage ${esc(cov.generated)})`;
  window.__coverage = { cov, val, req, panel };
  document.body.dataset.ready = '1';
}

main().catch((e) => { document.body.insertAdjacentHTML('afterbegin', `<p class="bad" style="padding:16px">현황 데이터를 읽지 못했습니다: ${esc(e.message)}</p>`); });
