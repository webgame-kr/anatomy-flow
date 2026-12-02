// STEP 05-E 교재 기반 정보 패널(Anatomy Information Panel)
// - 명칭 · 해부학 · 생리학 · 임상·간호 · 학습 연계 · 검증 정보로 나눈다(접을 수 있음).
// - 설명 문장은 content/anatomy/atlas/learning.json(교재·강의 쪽을 근거로 자체 작성한 요약)에서만 가져온다. 없으면 "교재 요약 없음"으로 둔다.
// - 교재 근거(별칭·쪽)와 외부 DB(Uberon·FMA)·모델 출처를 구분해 적는다. 전문가 검토 여부를 항상 적는다.
// - 퀴즈 중에는 정답이 되는 이름·설명을 숨긴다(hideAnswer).
import { createRegistrySearch } from '../anatomy/registry-search.js';
import { STATUS_KO as TERM_KO } from '../anatomy/terminology.js';

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const STATUS_KO = { AVAILABLE: '모델 있음', PARTIAL: '일부만 있음', MISSING: '모델 없음(미확보)', NOT_LOADED: '아직 불러오지 않음', PARTLY_LOADED: '모델 있음(일부 불러옴)' };
const REGION_KO = { head_neck: '머리·목', thorax: '가슴', abdomen: '배', pelvis: '골반·샅', upper_limb: '팔', lower_limb: '다리', whole: '전신' };
const SIDE_KO = { LEFT: '왼쪽', RIGHT: '오른쪽', MIDLINE: '가운데', BILATERAL: '양쪽', UNKNOWN: '-' };
const READY_KO = { READY: ['재생 가능', 'ok'], LESSON_READY: ['학습 가능', 'ok'], PARTIALLY_READY: ['일부 준비', 'wait'], MISSING_RULE: ['규칙 없음', 'no'], MISSING_ASSET: ['모델 없음', 'no'],
  MISSING_CONNECTION: ['연결 없음', 'no'], MISSING_PATH: ['경로 없음', 'no'], MISSING_ANIMATION: ['애니메이션 없음', 'wait'], INSUFFICIENT_EVIDENCE: ['근거 부족', 'no'], BLOCKED: ['실행 조건 불일치', 'no'], NOT_REGISTERED: ['미등록', 'no'] };

export function createInfoPanel({ E, state, learning, onRoute, onQuiz, onOrganFocus, devOn }) {
  const reg = createRegistrySearch();
  let hideAnswer = false;
  const organOf = (id) => {
    if (!learning) return null;
    const k = learning.by_id[id];
    if (k) return learning.organs.find((o) => o.key === k);
    // 상위 구조 중 카드가 있으면 그 카드(예: 오른허파 → 허파)
    let cur = E.anatomy.get(id);
    const seen = new Set();
    while (cur && cur.parent_id && !seen.has(cur.parent_id)) {
      seen.add(cur.parent_id);
      const kk = learning.by_id[cur.parent_id];
      if (kk) return { ...learning.organs.find((o) => o.key === kk), inherited: cur.parent_id };
      cur = E.anatomy.get(cur.parent_id);
    }
    return null;
  };
  const groupCard = (s) => learning && learning.groups.find((g) => g.groups.includes(s.anatomical_group));
  const ev = (list) => (list || []).map((e) => `${esc(e.label || e.alias)} ${esc(e.page)}`).join(' · ');

  function section(title, html, open = false, key = '') {
    return `<details class="ip" ${open ? 'open' : ''} data-k="${key}"><summary>${esc(title)}</summary><div class="ip-body">${html}</div></details>`;
  }
  function micLinks(ids, from) {
    if (!E.microIndex) return '';
    const by = new Map(E.microIndex.models.map((m) => [m.id, m]));
    // V3: 아이콘 + 제목 + 설명(괄호 안) 두 줄
    const ZI = '<svg class="ui-ic s16" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6"/><path d="M16 16l4 4M8.5 11h5M11 8.5v5"/></svg>';
    const CH = '<svg class="ui-ic s16 ch" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>';
    return ids.filter((i) => by.has(i)).map((i) => { const k = by.get(i).ko; const m = /^(.*?)\s*\((.*)\)\s*$/.exec(k); return `<a class="mic" href="explorer.html?scene=micro&id=${encodeURIComponent(i)}&from=${encodeURIComponent(from)}"><span class="mi">${ZI}</span><span class="mt"><b>${esc(m ? m[1] : k)}</b>${m ? `<small>${esc(m[2])}</small>` : ''}</span>${CH}</a>`; }).join('');
  }

  async function render(box, id) {
    // 앞 구조에서 켜 둔 관계 강조를 끈다
    box.querySelectorAll('.net-hl[aria-pressed="true"]').forEach((b) => { for (const x of b.dataset.ids.split(' ')) for (const oid of E.anatomy.objectIdsOf(x)) E.materials.setHighlight(oid, 'event', false); });
    const s = E.anatomy.get(id);
    const status = E.anatomy.status(id);
    const org = organOf(id);
    const gcard = !org ? groupCard(s) : null;
    const isMicro = !!(E.manager.scene && E.manager.scene.micro);
    const fav = state.isFavorite(id);
    const pinned = E.labels.custom.includes(id);
    const name = hideAnswer ? '(퀴즈 중 — 이름 숨김)' : esc(s.name_ko);
    const tags = [];
    tags.push(`<span class="tagb ${status === 'MISSING' ? 'warn' : ''}">${esc(STATUS_KO[status] || status)}</span>`);
    const imaging = isMicro && E.manager.scene.micro.model_origin === 'IMAGING_DERIVED';
    if (isMicro) tags.push(imaging ? '<span class="tagb">실제 영상 기반 모델(HRA)</span>' : '<span class="tagb warn">교육용 개념 모델</span>');
    if (s.compare_side === 'right') tags.push('<span class="tagb warn">병태 모델</span>');
    if (s.term ? s.name_pending : s.name_ko_status === 'TRANSLATION_NEEDED') tags.push('<span class="tagb warn">한글 이름 검토 대기 †</span>');
    if (org || gcard) tags.push('<span class="tagb ok">교재 요약 있음</span>');
    // V3: 오른쪽 위 즐겨찾기·이름표 버튼, 이름 + 영문(고정폭) 한 줄, 태그
    let html = `<div class="ip-tools"><button class="fav ui-btn-icon xs" type="button" aria-pressed="${fav}" aria-label="즐겨찾기" title="즐겨찾기"><svg class="ui-ic s16" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4l2.4 5 5.4.6-4 3.7 1.1 5.3L12 16l-4.9 2.6 1.1-5.3-4-3.7 5.4-.6z"/></svg></button>`
      + `<button class="pin ui-btn-icon xs" type="button" aria-pressed="${pinned}" aria-label="이 구조의 라벨 고정" title="라벨 고정(라벨 표시: 사용자 지정)"><svg class="ui-ic s16" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h8l8 8-8 8-8-8z"/><circle cx="9" cy="9" r="1.4"/></svg></button></div>`
      + `<h2>${name}${hideAnswer || s.name_ko === s.name_en ? '' : ` <span class="en-name">${esc(s.name_en)}</span>`}</h2><div class="badge-line">${tags.join('')}</div>`;
    if (status === 'MISSING') html += '<p class="note">이 구조는 등록되어 있지만 3D 모델이 없습니다(임의 형상을 만들지 않음). 아래 설명·상위 구조로 확인하세요.</p>';

    // 명칭
    if (!hideAnswer) {
      const t = s.term;
      html += section('명칭', (t ? `<p>표준: ${esc(t.s)}${(t.cf || []).includes(t.s) ? '' : ' <span class="muted">(후보)</span>'}${t.t ? `<br>교재: ${esc(t.t)}` : ''}${t.c ? `<br>임상·옛 용어: ${esc([t.c, ...(t.l || []).filter((x) => x !== t.c)].join(', '))}` : ''}<br>영문: ${esc(s.name_en0)}${t.la ? `<br>라틴어: <i>${esc(t.la.join(', '))}</i> <span class="muted">(${t.las === 'WIKIDATA_TA98' ? 'TA98, Wikidata' : 'Uberon'})</span>` : ''}</p>${(t.cf || []).length ? `<p>확인된 이름: ${esc(t.cf.join(', '))}</p>` : ''}<p class="muted">${esc((t.st || []).map((x) => TERM_KO[x] || x).join(' · '))}</p>` : `<p>한글: ${esc(s.name_ko)}<br>영문: ${esc(s.name_en)}</p>`)
        + `${s.aliases && s.aliases.length ? `<p>다른 이름: ${esc(s.aliases.join(', '))}</p>` : ''}<p id="ip-terms" class="muted">교재 용어·동의어: 펼치면 불러옵니다</p>`
        + `<p class="src">FMA ${esc(s.fma_id || '-')} · Uberon ${esc(s.uberon_id || '-')} (외부 DB 식별자)</p>`, false, 'names');
    }
    // 해부학
    const parent = s.parent_id ? E.anatomy.get(s.parent_id) : null;
    const kids = (s.children || []).map((c) => E.anatomy.get(c)).filter(Boolean);
    let ana = '';
    const card = org || gcard;
    if (org && org.location) ana += `<h4>위치</h4><p>${esc(org.location)}</p>`;
    else ana += `<h4>위치</h4><p>${esc(REGION_KO[s.region] || '-')}${s.laterality && s.laterality !== 'UNKNOWN' ? ` · ${esc(SIDE_KO[s.laterality] || s.laterality)}` : ''} <span class="muted">(모델 경계 상자로 정한 영역)</span></p>`;
    if (card && card.structure) ana += `<h4>형태·구성</h4><p>${esc(card.structure)}</p>`;
    ana += `<h4>상위·하위 구조</h4><div class="chips">${parent ? `<button type="button" data-go="${esc(parent.anatomical_id)}">↑ ${esc(parent.name_ko)}</button>` : ''}${kids.slice(0, 30).map((k) => `<button type="button" data-go="${esc(k.anatomical_id)}">${esc(hideAnswer ? '?' : k.name_ko)}</button>`).join('')}${kids.length > 30 ? `<span class="muted"> 외 ${kids.length - 30}개</span>` : ''}</div>`;
    // 장기 집중·주변 보기는 아래 고정 단추 한 곳(info-actions)에만 둔다
    // 이 구조, 그리고 교재 카드가 같은 짝 구조(허파 ↔ 오른·왼허파)에 이어진 미세 장면
    const from = new Set([`atlas:${id}`, id, ...((org && !org.inherited && org.ids) || []).map((x) => `atlas:${x}`)]);
    const micro = E.microIndex ? E.microIndex.models.filter((m) => (m.parents || []).some((x) => from.has(x))).map((m) => m.id) : [];
    if (micro.length) ana += `<h4>미세 구조로 확대</h4><p>${micLinks(micro, isMicro ? E.manager.scene.micro.id : `atlas:${id}`)}</p><p class="note">독립 확대 장면(공간 정합 아님)입니다.</p>`;
    html += section('해부학', ana, true, 'anatomy');

    // 생리학
    let phy = card && card.function ? `<h4>주요 기능</h4><p>${esc(card.function)}</p>` : '<p class="muted">이 구조의 교재 요약이 아직 없습니다.</p>';
    if (org && org.inherited) phy += `<p class="note">상위 구조(${esc(E.anatomy.get(org.inherited)?.name_ko || org.inherited)})의 설명입니다.</p>`;
    if (gcard) phy += `<p class="note">${esc(gcard.title)} 공통 설명입니다(이 구조 고유의 설명 아님).</p>`;
    phy += '<div id="ip-net"></div>';
    html += section('생리학 · 연결', phy, !!card, 'physiology');

    // 임상·간호
    const pp = (learning ? learning.pathology_pairs : []).filter((p) => (org && ((p.id === 'pp.atherosclerosis' && ['aorta', 'heart'].includes(org.key)) || (p.normal === 'fu.skin' && org.key === 'skin')))
      || (isMicro && (p.normal === E.manager.scene.micro.id || p.pathology === E.manager.scene.micro.id)));
    let cli = card && card.clinical ? `<p>${esc(card.clinical)}</p>` : '';
    if (pp.length) cli += `<h4>정상·병태 비교</h4><ul class="mech-list">${pp.map((p) => `<li><span>${esc(p.title)}</span><a class="btn" href="explorer.html?scene=micro&id=${encodeURIComponent(p.normal)}&compare=${encodeURIComponent(p.pathology)}">비교 열기</a></li>`).join('')}</ul>`;
    if (!cli) cli = '<p class="muted">연결된 임상·간호 요약이 없습니다.</p>';
    html += section('임상 · 간호', cli, false, 'clinical');

    // 학습 연계
    let learn = '';
    const mids = (card && card.mechanisms) || [];
    if (mids.length && learning) {
      learn += `<h4>관련 기전</h4><ul class="mech-list">${mids.map((m) => mechRow(learning.mechanisms[m], id)).join('')}</ul>`;
    }
    learn += `<div class="row btns"><button type="button" data-act="quiz">이 구조로 퀴즈</button></div>`;
    learn += '<p class="note">"학습 시작"은 기존 타이핑 학습(Play)을 엽니다. 끝나면 "Atlas로 돌아가기"로 이 위치에 돌아옵니다. 준비되지 않은 기전은 부족한 요소를 표시만 합니다.</p>';
    html += section('학습 연계', learn, false, 'learn');

    // 검증 정보
    let ver = `<p>모델 출처·라이선스: ${esc(s.source ? `${s.source} (${s.license || '-'})` : (isMicro ? 'NURSE FLOW 절차 모델(직접 제작, CC BY 4.0)' : '-'))}</p>`;
    ver += `<p>모델 유형: ${esc(imaging ? '실제 영상 기반 참조 장기(HRA, IMAGING_DERIVED)' : isMicro ? '교육용 개념 모델(PROCEDURAL_CONCEPTUAL)' : s.kind === 'group' ? '하위 모델을 묶은 상위 구조' : 'BodyParts3D·Z-Anatomy 해부 모델(원본 형상, 변환만)')}</p>`;
    ver += `<p>기술적 검증: ${esc(s.verification_status || '-')}</p>`;
    ver += `<p>교재·강의 대조: ${card ? ev(card.evidence) : '없음(이 구조의 교재 요약이 없음)'}</p>`;
    ver += '<p>전문가 검토: 없음(EXPERT_REVIEW_PENDING)</p>';
    const unk = [];
    if (s.term ? s.name_pending : s.name_ko_status === 'TRANSLATION_NEEDED') unk.push('한글 이름');
    if (!s.internal_structure_available && !isMicro && s.kind !== 'group') unk.push('내부 구조(표면 메시만)');
    if (s.region && !isMicro) unk.push('영역 구분은 경계 상자 기준(GEOMETRY_DERIVED)');
    if (unk.length) ver += `<p>확인되지 않은 부분: ${esc(unk.join(' · '))}</p>`;
    if (devOn()) ver += `<p class="src">ID ${esc(id)} · 객체 ${E.anatomy.objectIdsOf(id).length} · 삼각형 ${(s.triangle_count || 0).toLocaleString()}</p>`;
    html += section('검증 정보', ver, false, 'verify');
    box.innerHTML = html;

    // 동작 연결
    box.querySelector('.fav').addEventListener('click', (ev2) => { const on = state.toggleFavorite(id, s.name_ko); ev2.currentTarget.setAttribute('aria-pressed', String(on)); });
    box.querySelector('.pin').addEventListener('click', (ev2) => { const on = E.labels.toggleCustom(id); ev2.currentTarget.setAttribute('aria-pressed', String(on)); if (on && E.labels.scope !== 'custom') { E.labels.setScope('custom'); document.getElementById('set-label-scope').value = 'custom'; } });
    box.querySelectorAll('[data-go]').forEach((b) => b.addEventListener('click', () => { if (E.manager.scene && !E.manager.scene.micro && E.atlas && E.atlas.visit) { E.atlas.visit(b.dataset.go); return; } E.manager.select(b.dataset.go); E.manager.focus(b.dataset.go); }));
    box.querySelectorAll('[data-act="near"]').forEach((b) => b.addEventListener('click', () => E.manager.neighbors(id)));
    box.querySelectorAll('[data-act="organ"]').forEach((b) => b.addEventListener('click', () => onOrganFocus(id)));
    box.querySelectorAll('[data-act="quiz"]').forEach((b) => b.addEventListener('click', () => onQuiz({ scope: 'structure', ids: [id, ...(s.children || [])] })));
    box.querySelectorAll('[data-route]').forEach((b) => b.addEventListener('click', () => { const [a, t, e] = JSON.parse(b.dataset.route); onRoute(a, t, e); }));
    const names = box.querySelector('[data-k="names"]');
    if (names) names.addEventListener('toggle', async () => {
      if (!names.open || names.dataset.filled) return;
      names.dataset.filled = '1';
      const r = await reg.get(s.concept_id || id).catch(() => null);
      const p = box.querySelector('#ip-terms');
      if (p) p.textContent = r && (r.ko_alt.length || r.en_alt.length) ? `교재 용어·동의어: ${[...r.ko_alt, ...r.en_alt.slice(0, 6)].join(', ')}` : '교재 용어·동의어: Registry에 등록된 것 없음';
    });
    const phyBox = box.querySelector('#ip-net');
    if (phyBox && E.network && !isMicro) E.network.render(phyBox, id);
  }

  function mechRow(m, id) {
    if (!m) return '';
    const [ko, cls] = READY_KO[m.lesson ? 'LESSON_READY' : m.readiness] || [m.readiness, 'no'];
    // 학습 후 돌아올 Atlas 위치(같은 장면 + 이 구조 초점). 외부 주소는 쓰지 않는다
    const sp = new URLSearchParams(location.search);
    const back = encodeURIComponent(`explorer.html?scene=${encodeURIComponent(sp.get('scene') || 'atlas')}${sp.get('layers') ? `&layers=${encodeURIComponent(sp.get('layers'))}` : ''}&focus=${encodeURIComponent(id)}`);
    let act = '';
    if (m.lesson) act = `<a class="btn" href="play.html?lesson=${encodeURIComponent(m.lesson)}&from=atlas&anatomical_id=${encodeURIComponent(id)}&mechanism_id=${encodeURIComponent(m.id)}&return=${back}">학습 시작</a>`;
    else if (m.routes && m.routes.length) act = `<button type="button" class="btn" data-route='${esc(JSON.stringify(m.routes[0]))}'>경로 미리보기</button>`;
    const detail = devOn() && m.issues.length ? `<span class="src">부족: ${esc(m.issues.join(', '))}</span>` : '';
    return `<li><span>${esc(m.name_ko)} <span class="chip-${cls}">${esc(ko)}</span> ${detail}</span>${act}</li>`;
  }

  return {
    render,
    setHideAnswer(v) { hideAnswer = !!v; },
    get hideAnswer() { return hideAnswer; },
  };
}
