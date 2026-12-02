// STEP 05-E Anatomy Atlas 화면 조립: 왼쪽 탭(계통·관찰 조합·즐겨찾기·미세), 하단 도구 막대와 도구 패널(보기·단면·가상 해부·분해·비교·경로),
// 방향 표시·확대 표시·관찰 수준 경로(Breadcrumb)·모델 불러오기 상태·장기 집중·설정·단축키.
// 학습 규칙은 여기 없다(퀴즈 정답 판정은 Python). 화면 상태만 다룬다.
import * as THREE from 'three';
import { createDissection } from './dissection-controller.js';
import { createExplodedView } from './exploded-view.js';

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const $ = (id) => document.getElementById(id);
const REGION_KO = { head_neck: '머리·목', thorax: '가슴', abdomen: '배', pelvis: '골반', upper_limb: '팔', lower_limb: '다리', whole: '전신' };
export const LEVEL_KO = { BODY: '전신', REGION: '부위', ORGAN: '장기', ORGAN_PART: '장기 부분', FUNCTIONAL_UNIT: '기능 단위', TISSUE: '조직', CELL: '세포', ORGANELLE: '세포소기관', MOLECULAR: '분자', MOLECULAR_COMPLEX: '분자 복합체' };
const ICON = { more: '<circle cx="6" cy="12" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="18" cy="12" r="1.6"/>',
  rotate: '<path d="M4 12a8 8 0 1 0 2.3-5.6"/><path d="M4 4v4h4"/>',
  pan: '<path d="M12 3v18M3 12h18"/><path d="M12 3l-2.5 2.5M12 3l2.5 2.5M12 21l-2.5-2.5M12 21l2.5-2.5M3 12l2.5-2.5M3 12l2.5 2.5M21 12l-2.5-2.5M21 12l-2.5 2.5"/>',
  zoomin: '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l5 5M8 11h6M11 8v6"/>',
  zoomout: '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l5 5M8 11h6"/>',
  isolate: '<rect x="8" y="8" width="8" height="8" rx="1"/><path d="M3 3h4M3 3v4M21 3h-4M21 3v4M3 21h4M3 21v-4M21 21h-4M21 21v-4"/>',
  hide: '<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><path d="M4 20L20 4"/>',
  opacity: '<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor"/>',
  dissect: '<path d="M4 20l9-9M13 11l4-7 3 3-7 4"/><path d="M6 14l4 4"/>',
  section: '<path d="M4 18l8-4 8 4M4 18V8l8-4 8 4v10"/><path d="M12 4v10"/>',
  explode: '<rect x="9" y="9" width="6" height="6"/><path d="M3 3l4 4M21 3l-4 4M3 21l4-4M21 21l-4-4"/>',
  compare: '<rect x="3" y="5" width="7.5" height="14" rx="1"/><rect x="13.5" y="5" width="7.5" height="14" rx="1"/>',
  route: '<circle cx="5" cy="18" r="2"/><circle cx="19" cy="6" r="2"/><path d="M7 18c6 0 4-12 10-12"/>',
  motion: '<path d="M3 12h3l2.5-6 4 12 3-8 1.5 2H21"/>',
  multi: '<rect x="4" y="4" width="9" height="9" rx="1"/><rect x="11" y="11" width="9" height="9" rx="1"/>',
  view: '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M12 12l8-4.5M12 12v9M12 12L4 7.5"/>',
  reset: '<path d="M4 12a8 8 0 1 0 8-8H8"/><path d="M8 1L5 4l3 3"/>',
};

export function createAtlasUI({ E, state, learning, log, renderInfo, renderLayers }) {
  const { manager, anatomy, camera, viewport, materials, labels, clipping, registry } = E;
  const controls = viewport.controls;
  const dissection = createDissection({ manager, anatomy, state });
  const exploded = createExplodedView({ anatomy, registry });
  let tool = null;            // 열린 도구 패널
  let dissectClick = false;   // 클릭해서 벗기기
  let organFocusOn = null;
  let homeDist = null;
  let routeUI = null;
  const pairs = learning ? learning.pathology_pairs : [];
  for (const x of (learning && learning.explode_sets) || []) exploded.addSet(x.id, x.ids);
  let explodeSet = null;       // 선택 구조 대신 묶음(머리뼈)을 분해할 때
  E.dissection = dissection;
  E.exploded = exploded;
  controls.maxPolarAngle = Math.PI;      // Atlas: 아래쪽에서도 볼 수 있게(바닥 없음)
  // 05-F: 외곽선이 선택을 나타내므로 조직 색이 바뀌지 않게 약하게(외곽선이 없는 화면은 이전 세기)
  materials.setHighlightStyle('select', '#8fb0de', E.visual && E.visual.ready ? 0.06 : 0.16);   // 과한 발광을 줄인 선택 강조(원본 재질은 material-controller가 보존)
  materials.setHighlightStyle('hover', '#9ab8e0', 0.1);
  materials.setHighlightStyle('event', '#e0a24a', 0.28);
  materials.setGhostOpacity(0.045);      // 여러 겹의 고스트가 어두운 배경에서 뿌옇게 겹치지 않게

  // ---------- 왼쪽 탭 ----------
  const tabs = ['systems', 'presets', 'saved', 'micro'];
  function showTab(k) {
    for (const t of tabs) {
      $(`lt-${t}`).setAttribute('aria-selected', String(t === k));
      $(`lp-${t}`).hidden = t !== k;
    }
    if (k === 'saved') renderSaved();
  }
  for (const t of tabs) $(`lt-${t}`).addEventListener('click', () => showTab(t));
  $('ex-left').querySelector('.lt-tabs').addEventListener('keydown', (ev) => {
    if (ev.key !== 'ArrowRight' && ev.key !== 'ArrowLeft') return;
    const i = tabs.findIndex((t) => $(`lt-${t}`).getAttribute('aria-selected') === 'true');
    const n = tabs[(i + (ev.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
    showTab(n);
    $(`lt-${n}`).focus();
  });

  // ---------- 관찰 조합(Preset) ----------
  function renderPresets() {
    const box = $('preset-list');
    box.innerHTML = '';
    const isAtlas = manager.scene && manager.scene.scene_id && !manager.scene.micro && manager.layersList().some((l) => l.id === 'skeletal');
    if (!isAtlas || !learning) { box.innerHTML = '<p class="muted">관찰 조합은 전신 Atlas 장면에서 쓸 수 있습니다.</p>'; return; }
    for (const p of learning.presets) {
      const b = document.createElement('button');
      b.type = 'button';
      b.innerHTML = `<span>${esc(p.name_ko)}</span><small>${esc(p.layers.length)}개 레이어</small>`;
      b.addEventListener('click', () => applyPreset(p));
      box.appendChild(b);
    }
    const mine = $('preset-mine');
    mine.innerHTML = state.data.presets.length ? '' : '<li class="empty">저장한 관찰 조합이 없습니다.</li>';
    for (const p of state.data.presets) {
      const li = document.createElement('li');
      li.innerHTML = `<button class="go" type="button">${esc(p.name)}</button><button class="x" type="button" aria-label="${esc(p.name)} 삭제">✕</button>`;
      li.querySelector('.go').addEventListener('click', async () => { busy(true); await manager.restoreSnapshot(p.snap); if (p.camera) camera.restoreState(p.camera); busy(false); renderLayers(); });
      li.querySelector('.x').addEventListener('click', () => { state.deletePreset(p.name); renderPresets(); });
      mine.appendChild(li);
    }
  }
  async function applyPreset(p) {
    busy(true);
    exploded.restore();
    await manager.soloLayers(p.layers);
    for (const l of manager.layersList()) if (!l.kind) manager.setLayerOpacity(l.id, (p.opacity && p.opacity[l.id]) ?? 1);
    manager.apply();
    if (p.view) await manager.view(p.view);
    if (p.direction) manager.direction(p.direction);
    busy(false);
    renderLayers();
    log(`관찰 조합: ${p.name_ko}`);
  }
  $('preset-save').addEventListener('click', () => {
    const name = $('preset-name').value.trim() || `관찰 ${state.data.presets.length + 1}`;
    state.savePreset(name, manager.snapshot(), camera.state());
    $('preset-name').value = '';
    renderPresets();
  });

  // ---------- 즐겨찾기·최근·진행 ----------
  function listInto(ul, items, onGo, onX) {
    ul.innerHTML = items.length ? '' : '<li class="empty">없음</li>';
    for (const it of items) {
      const li = document.createElement('li');
      li.innerHTML = `<button class="go" type="button">${esc(it.name || it.id)}</button>${onX ? `<button class="x" type="button" aria-label="${esc(it.name)} 빼기">✕</button>` : ''}`;
      li.querySelector('.go').addEventListener('click', () => onGo(it));
      if (onX) li.querySelector('.x').addEventListener('click', () => onX(it));
      ul.appendChild(li);
    }
  }
  function goStructure(id) {
    if (!anatomy.has(id)) { log(`이 장면에 없는 구조: ${id}`, 'warn'); return; }
    manager.select(id);
    manager.focus(id);
  }
  function renderSaved() {
    listInto($('fav-list'), state.data.favorites, (it) => goStructure(it.id), (it) => { state.toggleFavorite(it.id, it.name); renderSaved(); renderInfo(); });
    listInto($('recent-list'), state.data.recent.slice(0, 15), (it) => goStructure(it.id));
    const totals = {};
    for (const s of anatomy.list()) if (s.objects && s.objects.length && s.kind !== 'group' && s.anatomical_system) totals[s.anatomical_system] = (totals[s.anatomical_system] || 0) + 1;
    const rows = state.progress(totals).sort((a, b) => b.total - a.total);
    $('progress-list').innerHTML = rows.map((r) => `<div><div>${esc(SYS_KO[r.system] || r.system)} <span class="muted">${r.viewed} / ${r.total}</span></div><div class="bar"><span style="width:${(r.viewed / Math.max(1, r.total) * 100).toFixed(1)}%"></span></div></div>`).join('')
      + '<p class="note">관찰 진행률은 이 기기에서 선택해 본 구조 수입니다(모델 확보율과 다름). 퀴즈 기록은 상단 "퀴즈"에서 봅니다.</p>';
  }
  const SYS_KO = { skeletal: '골격계', muscular: '근육계', nervous: '신경계·감각', cardiovascular: '심혈관계', respiratory: '호흡계', digestive: '소화계', urinary: '비뇨계', endocrine: '내분비계', lymphatic_immune: '림프·면역계', integumentary: '외피계', reproductive: '생식계' };

  // 최근 팝업(상단)
  $('btn-recent').addEventListener('click', () => {
    const pop = $('recent-pop');
    pop.hidden = !pop.hidden;
    $('btn-recent').setAttribute('aria-expanded', String(!pop.hidden));
    if (pop.hidden) return;
    const r = state.data.recent.slice(0, 10);
    const s = state.data.searches.slice(0, 6);
    pop.innerHTML = `<b>최근 관찰 구조</b><ul>${r.map((x) => `<li><button type="button" data-id="${esc(x.id)}">${esc(x.name)}</button></li>`).join('') || '<li class="muted">없음</li>'}</ul>`
      + `<b>최근 검색</b><ul>${s.map((x) => `<li><button type="button" data-q="${esc(x.q)}">${esc(x.q)}</button></li>`).join('') || '<li class="muted">없음</li>'}</ul>`;
    pop.querySelectorAll('[data-id]').forEach((b) => b.addEventListener('click', () => { pop.hidden = true; goStructure(b.dataset.id); }));
    pop.querySelectorAll('[data-q]').forEach((b) => b.addEventListener('click', () => { pop.hidden = true; $('search').value = b.dataset.q; $('search').dispatchEvent(new Event('input')); $('search').focus(); }));
  });

  // ---------- 하단 도구 막대 ----------
  const TOOLS = [['rotate', '회전', 'desk'], ['pan', '이동', 'desk'], ['zoomin', '확대', 'desk'], ['zoomout', '축소', 'desk'], '|',
    ['view', '보기', ''], ['isolate', '이것만', 'desk'], ['hide', '숨기기', ''], ['reset', '초기화', ''], '|', ['more', '고급', ''],
    ['multi', '다중', 'adv'], ['opacity', '투명', 'adv'], ['dissect', '해부', 'adv'], ['section', '단면', 'adv'], ['explode', '분해', 'adv'], ['compare', '비교', 'adv'], ['route', '경로', 'adv'], ['motion', '움직임', 'adv']];
  // 고급 도구는 접어 두고 '고급'을 누르거나 도구를 쓰는 동안 보인다
  const ADV = ['multi', 'opacity', 'dissect', 'section', 'explode', 'compare', 'route', 'motion'];
  const setAdv = (on) => { bar.classList.toggle('adv-open', on); const b = bar.querySelector('[data-tool="more"]'); if (b) { b.setAttribute('aria-expanded', String(on)); b.setAttribute('aria-pressed', String(on)); } };
  const TIP = { more: '다중 선택·투명·해부·단면·분해·비교·경로·움직임', multi: '다중 선택 모드(Ctrl/Cmd 클릭으로도 추가)', rotate: '드래그로 회전(기본)', pan: '드래그로 화면 이동', zoomin: '확대', zoomout: '축소', isolate: '선택 구조만 보기', hide: '선택 구조 숨기기/보이기', opacity: '선택 구조 투명도',
    dissect: '가상 해부(보이기 상태만 바꿈)', section: '단면(시상·관상·수평·사용자)', explode: '분해 관찰(원래 위치로 복원 가능)', compare: '정상·병태 비교', route: '경로 탐색·재생', motion: '심장·호흡·신호·물질 이동 시연', view: '부위·방향 보기', reset: '처음 상태로' };
  const bar = $('toolbar');
  for (const t of TOOLS) {
    if (t === '|') { const s = document.createElement('span'); s.className = 'sep'; bar.appendChild(s); continue; }
    const [id, ko, cls] = t;
    const b = document.createElement('button');
    b.type = 'button';
    b.dataset.tool = id;
    if (cls) b.className = cls;
    b.title = TIP[id];
    b.setAttribute('aria-label', `${ko}: ${TIP[id]}`);
    b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[id]}</svg><span>${ko}</span>`;
    b.addEventListener('click', () => onTool(id));
    bar.appendChild(b);
  }
  const press = (id, on) => { const b = bar.querySelector(`[data-tool="${id}"]`); if (b) b.setAttribute('aria-pressed', String(!!on)); };
  press('rotate', true);

  function setNavMode(m) {
    controls.mouseButtons.LEFT = m === 'pan' ? THREE.MOUSE.PAN : THREE.MOUSE.ROTATE;
    controls.mouseButtons.RIGHT = m === 'pan' ? THREE.MOUSE.ROTATE : THREE.MOUSE.PAN;
    controls.touches.ONE = m === 'pan' ? THREE.TOUCH.PAN : THREE.TOUCH.ROTATE;
    press('rotate', m !== 'pan');
    press('pan', m === 'pan');
  }
  function zoom(f) {
    const t = controls.target.clone();
    const off = viewport.camera.position.clone().sub(t);
    const d = THREE.MathUtils.clamp(off.length() * f, controls.minDistance, controls.maxDistance);
    camera.animateTo(t.clone().add(off.setLength(d)), t, 250);
  }

  async function onTool(id) {
    const sel = manager.selected;
    if (id === 'more') { setAdv(!bar.classList.contains('adv-open')); return; }
    if (id === 'rotate' || id === 'pan') { setNavMode(id); return; }
    if (id === 'zoomin') { zoom(0.75); return; }
    if (id === 'zoomout') { zoom(1.33); return; }
    if (id === 'multi') { manager.setMultiMode(!manager.multiMode); if (manager.multiMode && sel && !manager.multiList().length) manager.toggleMulti(sel); press('multi', manager.multiMode); renderLayers(); renderMulti(); return; }
    if (id === 'isolate') { if (!sel) return needSel(); materials.isolatedId ? manager.restoreAll() : manager.isolate(sel); press('isolate', !!materials.isolatedId); return; }
    if (id === 'hide') { if (!sel) return needSel(); manager.setStructureVisible(sel, manager.isHidden(sel)); return; }
    if (id === 'reset') { await resetAll(); return; }
    openPanel(tool === id ? null : id);
  }
  // ---------- STEP 05-G 다중 선택 목록 ----------
  const mbox = document.createElement('div');
  mbox.id = 'multi-box';
  mbox.hidden = true;
  mbox.setAttribute('role', 'region');
  mbox.setAttribute('aria-label', '다중 선택');
  $('viewport').appendChild(mbox);
  let cmpOpen = false;
  function renderMulti() {
    const ids = manager.multiList();
    mbox.hidden = !(manager.multiMode || ids.length) || !!(E.quiz && E.quiz.active);
    if (mbox.hidden) { cmpOpen = false; return; }
    const st = { NOT_LOADED: '불러오기 전', MISSING: '모델 없음', PARTIAL: '일부' };
    mbox.innerHTML = `<div class="mh"><b>다중 선택 ${ids.length}</b><button type="button" data-m="clear">선택 해제</button><button type="button" data-m="end" aria-label="다중 선택 끝내기">✕</button></div>`
      + (ids.length ? `<ul>${ids.map((i) => { const s = anatomy.get(i); const t = anatomy.status(i); return `<li><button type="button" data-g="${esc(i)}">${esc(s.name_ko)}</button>${st[t] ? `<small>${st[t]}</small>` : manager.isHidden(i) ? '<small>숨김</small>' : ''}<button type="button" data-d="${esc(i)}" aria-label="${esc(s.name_ko)} 빼기">✕</button></li>`; }).join('')}</ul>
      <div class="mb"><button type="button" data-m="only">선택만 보기</button><button type="button" data-m="ghost">나머지 흐리게</button><button type="button" data-m="hide">숨기기</button><button type="button" data-m="show">보이기</button><button type="button" data-m="fade">투명하게</button><button type="button" data-m="solid">불투명</button><button type="button" data-m="zoom">전체 확대</button><button type="button" data-m="cmp" aria-expanded="${cmpOpen}">비교</button><button type="button" data-m="restore">전체 복원</button></div>` : '<p class="muted">구조를 눌러 추가하세요. 왼쪽 목록의 체크박스도 쓸 수 있습니다.</p>');
    if (cmpOpen && ids.length) {
      const rows = [['영어', (s) => s.name_en0 || s.name_en], ['계통', (s) => s.anatomical_system || '-'], ['쪽', (s) => ({ LEFT: '왼쪽', RIGHT: '오른쪽', MIDLINE: '가운데', BILATERAL: '양쪽' }[s.laterality] || '-')], ['상위', (s) => (s.parent_id && anatomy.get(s.parent_id) ? anatomy.get(s.parent_id).name_ko : '-')],
        ['모델 크기(mm)', (s) => { const b = anatomy.worldBox(s.anatomical_id); if (b.isEmpty()) return '-'; const z = b.getSize(new THREE.Vector3()); return manager.scene.micro ? '-' : `${[z.x, z.y, z.z].map((v) => Math.round(v * 1000)).join('×')}`; }], ['하위 구조', (s) => String((s.children || []).length)], ['한글 이름', (s) => (s.name_pending ? '검토 대기' : '확인')]];
      mbox.insertAdjacentHTML('beforeend', `<div class="mc"><table><thead><tr><th></th>${ids.slice(0, 5).map((i) => `<th>${esc(anatomy.get(i).name_ko)}</th>`).join('')}</tr></thead><tbody>${rows.map(([k, f]) => `<tr><th>${k}</th>${ids.slice(0, 5).map((i) => `<td>${esc(f(anatomy.get(i)))}</td>`).join('')}</tr>`).join('')}</tbody></table>${ids.length > 5 ? '<p class="muted">앞의 5개만 비교합니다.</p>' : ''}<p class="note">모델 크기는 이 3D 모델의 경계 상자이며 정상 범위가 아닙니다.</p></div>`);
    }
    mbox.querySelectorAll('[data-g]').forEach((b) => b.addEventListener('click', () => { manager.select(b.dataset.g); manager.focus(b.dataset.g); }));
    mbox.querySelectorAll('[data-d]').forEach((b) => b.addEventListener('click', () => manager.toggleMulti(b.dataset.d)));
    mbox.querySelectorAll('[data-m]').forEach((b) => b.addEventListener('click', async () => {
      const k = b.dataset.m;
      const now = manager.multiList();
      if (k === 'clear') manager.clearMulti();
      if (k === 'end') { manager.setMultiMode(false); manager.clearMulti(); press('multi', false); renderLayers(); }
      if (k === 'only') { await manager.focusMany(now); manager.isolateMany(now); }
      if (k === 'ghost') { await manager.focusMany(now); manager.ghostExcept(now); }
      if (k === 'hide') manager.setStructuresVisible(now, false);
      if (k === 'show') manager.setStructuresVisible(now, true);
      if (k === 'fade') now.forEach((i) => manager.setStructureOpacity(i, 0.25));
      if (k === 'solid') now.forEach((i) => manager.setStructureOpacity(i, 1));
      if (k === 'zoom') await manager.focusMany(now);
      if (k === 'cmp') cmpOpen = !cmpOpen;
      if (k === 'restore') manager.restoreAll();
      renderMulti();
    }));
  }
  function needSel() { banner('먼저 구조를 선택하세요(3D 클릭·검색·목록).', 2500); }

  // ---------- 도구 패널 ----------
  function openPanel(id) {
    tool = id;
    if (ADV.includes(id)) setAdv(true);
    for (const b of bar.querySelectorAll('[data-tool]')) if (['opacity', 'dissect', 'section', 'explode', 'compare', 'route', 'motion', 'view'].includes(b.dataset.tool)) b.setAttribute('aria-pressed', String(b.dataset.tool === id));
    const p = $('tool-panel');
    p.hidden = !id;
    if (id !== 'explode' && explodeSet) { explodeSet = null; exploded.restore(); materials.clearIsolation(); banner(null); }
    if (!id) { if (dissectClick) setDissectClick(false); return; }
    const close = '<button type="button" class="tp-close" aria-label="도구 패널 닫기">✕</button>';
    if (id === 'view') {
      p.innerHTML = `<h3>보기 ${close}</h3><div class="row"><b>부위</b></div><div id="tp-views" class="cam-group"></div><div class="row"><b>방향</b></div><div id="tp-dirs" class="cam-group"></div>
        <div class="row"><button type="button" id="tp-back">← 이전 관찰 위치</button><button type="button" id="tp-whole">전신 보기</button></div>`;
      $('tp-views').append(...$('views').cloneNode(true).children);
      $('tp-dirs').append(...$('dirs').cloneNode(true).children);
      // 복제한 버튼에 동작 다시 연결
      $('tp-views').querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => { pushNav(); manager.view(manager.scene.views[i].id); }));
      $('tp-dirs').querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => { pushNav(); manager.direction(manager.scene.directions[i].id); }));
      const bottom = document.createElement('button');
      bottom.type = 'button'; bottom.textContent = '아래쪽';
      bottom.addEventListener('click', () => { pushNav(); manager.direction('bottom'); });
      $('tp-dirs').appendChild(bottom);
      $('tp-back').addEventListener('click', backNav);
      $('tp-whole').addEventListener('click', () => { pushNav(); manager.view('whole'); });
    }
    if (id === 'opacity') {
      const sel = manager.selected;
      const v = sel ? manager.opacityOf(sel) : 1;
      p.innerHTML = `<h3>선택 구조 투명도 ${close}</h3>${sel ? `<div class="row"><span>${esc(anatomy.get(sel).name_ko)}</span><input id="tp-op" type="range" min="0.05" max="1" step="0.05" value="${v}" aria-label="투명도"><span id="tp-opv">${v.toFixed(2)}</span></div>` : '<p class="muted">구조를 먼저 선택하세요.</p>'}
        <p class="note">레이어 전체 투명도는 왼쪽 "계통" 목록의 슬라이더로 바꿉니다.</p>`;
      const r = $('tp-op');
      if (r) r.addEventListener('input', () => { manager.setStructureOpacity(sel, Number(r.value)); $('tp-opv').textContent = Number(r.value).toFixed(2); });
    }
    if (id === 'section') renderSection(p, close);
    if (id === 'dissect') renderDissect(p, close);
    if (id === 'explode') renderExplode(p, close);
    if (id === 'compare') renderCompare(p, close);
    if (id === 'motion') { E.demos.render(p, close); return; }
    if (id === 'route') { p.innerHTML = `<h3>경로 탐색 ${close}</h3><div id="tp-route"></div>`; if (routeUI) routeUI.render($('tp-route')); else $('tp-route').innerHTML = '<p class="muted">경로 탐색기를 준비하는 중…</p>'; }
    if (id !== 'explode') bindClose(p);
  }

  // 단면: 시상(좌우를 나눔, X) · 관상(앞뒤, Z) · 수평(위아래, Y) · 사용자(현재 시점 방향)
  const PLANES = [['x', '시상면'], ['z', '관상면'], ['y', '수평면']];
  const sec = { on: { x: true, z: false, y: false }, t: { x: 0.5, z: 0.5, y: 0.5 }, flip: { x: false, z: false, y: false }, scope: 'all', custom: null };
  function applySection() {
    const list = PLANES.filter(([a]) => sec.on[a]).map(([a]) => ({ axis: a, t: sec.t[a], flip: sec.flip[a] }));
    const enabled = !!(list.length || sec.custom);
    if (!enabled) { clipping.reset(); state.view.section = null; return '꺼짐'; }
    const ids = manager.selected ? anatomy.objectIdsOf(manager.selected) : [];
    if (sec.scope === 'selected' && !ids.length) return '선택한 구조가 없어 단면을 적용하지 않았습니다.';
    const r = clipping.set({ enabled: true, scope: sec.scope, targetIds: ids, targetId: null, multi: sec.custom ? null : list, custom: sec.custom });
    state.view.section = { ...sec, planes: list };
    return r.active ? `${r.multi || 1}개 평면 · Mesh ${r.meshes}` : (r.reason || '적용 안 됨');
  }
  function renderSection(p, close) {
    p.innerHTML = `<h3>단면 ${close}</h3>
      <div class="row"><label><input type="radio" name="tp-sc" value="all" ${sec.scope === 'all' ? 'checked' : ''}> 전체</label><label><input type="radio" name="tp-sc" value="selected" ${sec.scope === 'selected' ? 'checked' : ''}> 선택 구조만</label></div>
      ${PLANES.map(([a, ko]) => `<div class="plane-row"><label><input type="checkbox" data-pl="${a}" ${sec.on[a] ? 'checked' : ''}> ${ko}</label><input type="range" min="0" max="100" value="${Math.round(sec.t[a] * 100)}" data-pt="${a}" aria-label="${ko} 위치"><label><input type="checkbox" data-pf="${a}" ${sec.flip[a] ? 'checked' : ''}> 반전</label></div>`).join('')}
      <div class="row"><button type="button" id="tp-sc-custom">현재 시점으로 자르기</button><button type="button" id="tp-sc-reset">단면 초기화</button><span id="tp-sc-val" class="muted"></span></div>
      <div class="row"><label><input type="checkbox" id="tp-sc-cap" ${E.caps.enabled ? 'checked' : ''}> 단면 마개(실제 교차선)</label><span id="tp-sc-cst" class="muted" role="status"></span></div>
      <p class="note">단면은 모델 표면을 잘라 보여 줄 뿐이며 원본에 없는 내부 조직을 만들지 않습니다. 잘린 안쪽을 조직 색으로 칠한 면(마개)은 시각 보조이며 실제 절단면 조직이 아닙니다. 혈관·장관처럼 속이 빈 구조는 어두운 색으로 칠합니다(내강 데이터 없음). 여러 평면을 켜면 각 평면이 자른 부분을 모두 숨깁니다.</p>`;
    const upd = () => { $('tp-sc-val').textContent = applySection(); };
    p.querySelectorAll('[name=tp-sc]').forEach((r) => r.addEventListener('change', () => { sec.scope = r.value; upd(); }));
    p.querySelectorAll('[data-pl]').forEach((c) => c.addEventListener('change', () => { sec.on[c.dataset.pl] = c.checked; sec.custom = null; upd(); }));
    p.querySelectorAll('[data-pt]').forEach((r) => r.addEventListener('input', () => { sec.t[r.dataset.pt] = Number(r.value) / 100; sec.on[r.dataset.pt] = true; p.querySelector(`[data-pl="${r.dataset.pt}"]`).checked = true; sec.custom = null; upd(); }));
    p.querySelectorAll('[data-pf]').forEach((c) => c.addEventListener('change', () => { sec.flip[c.dataset.pf] = c.checked; upd(); }));
    $('tp-sc-cap').addEventListener('change', (ev) => E.caps.setEnabled(ev.target.checked));
    const capInfo = setInterval(() => { const el = $('tp-sc-cst'); if (!el) { clearInterval(capInfo); return; } const c = E.caps.stats; el.textContent = !E.caps.enabled ? '' : !c.done ? '마개 만드는 중…' : `마개 ${c.caps}개${c.hollow ? ` (속 빈 구조 ${c.hollow})` : ''}${c.open ? ` · 열린 메시 ${c.open}개는 채우지 않음` : ''}${c.skipped ? ` · 생략 ${c.skipped}` : ''}`; }, 300);
    $('tp-sc-custom').addEventListener('click', () => {
      const n = new THREE.Vector3();
      viewport.camera.getWorldDirection(n);
      sec.custom = { normal: n.negate().toArray(), point: controls.target.toArray() };
      upd();
    });
    $('tp-sc-reset').addEventListener('click', () => { sec.on = { x: false, z: false, y: false }; sec.custom = null; clipping.reset(); state.view.section = null; renderSection(p, close); bindClose(p); });
    upd();
  }
  const bindClose = (p) => { const c = p.querySelector('.tp-close'); if (c) c.addEventListener('click', () => openPanel(null)); };

  // 가상 해부
  let dissectRegionId = null;
  function setDissectClick(on) {
    dissectClick = on;
    state.view.mode = on ? 'dissect' : 'explore';
    banner(on ? '가상 해부: 구조를 클릭하면 숨깁니다(되돌리기 가능). 수술 절차가 아닙니다.' : null);
    const c = $('tp-dc');
    if (c) c.checked = on;
  }
  function renderDissect(p, close) {
    const isAtlas = manager.layersList().some((l) => l.id === 'skeletal');
    const vis = manager.layersList().filter((l) => !l.kind && l.visible);
    const regions = (manager.scene.views || []).filter((v) => v.box);
    p.innerHTML = `<h3>가상 해부 ${close}</h3>
      <div class="row"><label><input type="checkbox" id="tp-dc" ${dissectClick ? 'checked' : ''}> 클릭해서 벗기기</label>
        <button type="button" id="tp-du" ${dissection.canUndo ? '' : 'disabled'}>↶ 되돌리기</button><button type="button" id="tp-dr" ${dissection.canRedo ? '' : 'disabled'}>↷ 다시</button><button type="button" id="tp-dz">처음 상태</button></div>
      <div class="row"><b>레이어 벗기기</b> <span class="muted">(사용자가 고른 순서대로)</span></div>
      <div class="row">${vis.map((l) => `<button type="button" data-peel="${esc(l.id)}">${esc(l.name_ko)} 숨기기</button>`).join('') || '<span class="muted">켜진 레이어 없음</span>'}</div>
      ${isAtlas && regions.length ? `<div class="row"><b>영역 해부</b></div><div class="row"><select id="tp-dreg" aria-label="해부할 영역">${regions.map((v) => `<option value="${esc(v.id)}">${esc(v.name_ko)}</option>`).join('')}</select>
        ${['skin', 'muscular', 'skeletal', 'joints', 'vessels', 'nervous_pns'].filter((l) => manager.layerState(l)).map((l) => `<label><input type="checkbox" data-dl="${l}" ${['skin', 'muscular'].includes(l) ? 'checked' : ''}> ${esc(manager.layerState(l).def.name_ko)}</label>`).join('')}
        <button type="button" id="tp-dgo">이 영역만 벗기기</button></div>` : ''}
      <div class="row"><button type="button" id="tp-dkeep" ${manager.selected ? '' : 'disabled'}>선택 구조만 남기기</button><span id="tp-dmsg" class="muted"></span></div>
      <p class="note">원본 모델은 지우지 않고 보이기 상태만 바꿉니다. 구조별 실제 층 관계(근막·지방층)를 확인하지 못해 자동 해부 순서는 제공하지 않습니다. 이 화면은 수술 절차나 수술 훈련이 아닙니다. 숨긴 장기는 생리 계산에서 빠지지 않습니다.</p>`;
    if ($('tp-dreg') && dissectRegionId) $('tp-dreg').value = dissectRegionId;
    if ($('tp-dreg')) $('tp-dreg').addEventListener('change', (ev) => { dissectRegionId = ev.target.value; });
    const refresh = () => { renderDissect(p, close); bindClose(p); renderLayers(); };
    $('tp-dc').addEventListener('change', (ev) => setDissectClick(ev.target.checked));
    $('tp-du').addEventListener('click', async () => { await dissection.undo(); refresh(); });
    $('tp-dr').addEventListener('click', async () => { await dissection.redo(); refresh(); });
    $('tp-dz').addEventListener('click', async () => { await dissection.resetAll(); refresh(); });
    p.querySelectorAll('[data-peel]').forEach((b) => b.addEventListener('click', async () => { await dissection.peelLayer(b.dataset.peel); refresh(); }));
    if ($('tp-dgo')) $('tp-dgo').addEventListener('click', () => {
      dissectRegionId = $('tp-dreg').value;
      const v = manager.scene.views.find((x) => x.id === dissectRegionId);
      const ls = [...p.querySelectorAll('[data-dl]')].filter((c) => c.checked).map((c) => c.dataset.dl);
      const n = dissection.dissectRegion(new THREE.Box3(new THREE.Vector3(...v.box[0]), new THREE.Vector3(...v.box[1])), ls);
      refresh();
      $('tp-dmsg').textContent = `${v.name_ko}: 구조 ${n}개 숨김`;
    });
    $('tp-dkeep').addEventListener('click', () => { const n = dissection.keepOnly(manager.selected); refresh(); $('tp-dmsg').textContent = `나머지 구조 ${n}개 숨김`; });
  }

  // 분해 관찰
  // 구조의 모델이 여러 파일에 나뉘어 있으면 모두 불러온 뒤 나눈다
  async function loadAll(ids) {
    const need = new Set();
    for (const id of ids) { const s = anatomy.get(id); if (s) for (const a of s.asset_ids || []) if (!registry.has(a)) need.add(a); }
    if (!need.size) return;
    busy(true);
    for (const a of need) await manager.ensureAsset(a);
    busy(false);
  }
  async function renderExplode(p, close) {
    const isSet = !!explodeSet;
    const setDef = isSet ? learning.explode_sets.find((x) => x.id === explodeSet) : null;
    const sel = isSet ? explodeSet : manager.selected;
    if (sel) await loadAll(isSet ? setDef.ids : [sel]);
    if (tool !== 'explode') return;
    const setBtns = manager.scene.micro ? '' : ((learning && learning.explode_sets) || []).map((x) => `<button type="button" data-set="${esc(x.id)}" aria-pressed="${explodeSet === x.id}">${esc(x.title)} 묶음</button>`).join('');
    const ok = sel && exploded.canExplode(sel);
    p.innerHTML = `<h3>분해 관찰 ${close}</h3>
      ${ok ? `<div class="row"><span>${esc(isSet ? setDef.title : anatomy.get(sel).name_ko)} — 구성 요소 ${exploded.parts(sel).length}개</span></div>
      <div class="row"><input id="tp-ex" type="range" min="0" max="150" value="${exploded.target === sel ? Math.round(exploded.factor * 100) : 0}" aria-label="분해 정도"><button type="button" id="tp-exr">원래 위치</button></div>`
      : `<p class="muted">${sel ? '선택한 구조에 나눌 하위 구성 요소가 2개 이상 없습니다. 상위 구조(예: 심장, 척주)를 고르세요.' : '구조를 먼저 선택하세요(예: 심장).'}</p>`}
      ${setBtns ? `<div class="row"><span class="muted">상위 구조가 없는 묶음:</span>${setBtns}</div>` : ''}
      <p class="note">벌린 위치는 관찰용이며 해부학 좌표로 저장하지 않습니다. 분해 중에는 경로 재생·기전 실행을 막습니다(원래 위치로 복원 후 실행).</p>`;
    bindClose(p);
    p.querySelectorAll('[data-set]').forEach((b) => b.addEventListener('click', async () => {
      exploded.restore();
      explodeSet = explodeSet === b.dataset.set ? null : b.dataset.set;
      if (explodeSet) {
        const d = learning.explode_sets.find((x) => x.id === explodeSet);
        await loadAll(d.ids);
        await manager.setLayerVisible('skeletal', true);
        const bx = new THREE.Box3();
        for (const x of d.ids) bx.union(anatomy.worldBox(x));
        pushNav();
        camera.focusBox(bx, { direction: camera.directionOf('iso') });
        materials.isolateSet(d.ids.flatMap((x) => anatomy.meshesOf(x)), explodeSet);
      } else materials.clearIsolation();
      renderExplode(p, close);
    }));
    if (!ok) return;
    $('tp-ex').addEventListener('input', (ev) => {
      const v = Number(ev.target.value) / 100;
      if (E.demos) E.demos.stop();
      if (v <= 0) exploded.restore(); else exploded.set(sel, v);
      state.view.exploded = exploded.factor;
      banner(exploded.isActive ? '분해 관찰 중 — 원래 위치가 아닙니다' : null);
    });
    $('tp-ex').addEventListener('change', () => { if (exploded.isActive) camera.focusBox(exploded.bounds()); });     // 놓으면 벌린 전체가 보이게
    $('tp-exr').addEventListener('click', () => { exploded.restore(); state.view.exploded = 0; $('tp-ex').value = '0'; banner(null); });
  }

  // 정상·병태 비교(미세 장면 2개를 나란히)
  function renderCompare(p, close) {
    const cur = manager.scene.compare ? pairs.find((x) => x.normal === (manager.scene.micro || {}).id && x.pathology === manager.scene.compare.def.micro.id) : null;
    p.innerHTML = `<h3>정상·병태 비교 ${close}</h3>
      <ul class="mech-list">${pairs.map((x) => `<li><span>${esc(x.title)}</span><a class="btn" href="explorer.html?scene=micro&id=${encodeURIComponent(x.normal)}&compare=${encodeURIComponent(x.pathology)}">좌우 비교 열기</a></li>`).join('')}</ul>
      ${cur ? `<p><b>${esc(cur.title)}</b> — 왼쪽: 정상(${esc(cur.normal_ko)}), 오른쪽: 병태(${esc(cur.pathology_ko)})</p><p>${esc(cur.summary)}</p>` : ''}
      <p class="note">병태 모델은 정상 모델과 다른 파일이며 정상 모델을 바꾸지 않습니다. 교육용 개념 모델이고, 모든 환자가 같은 순서·속도로 진행한다는 뜻이 아닙니다. 해부학적 변이·개인차와 다른 개념입니다. 정상 혈관 ↔ 죽상경화는 05-E에 교재 그림(약리학 강의 p5 그림 40.2)을 근거로 새로 만든 개념 모델입니다.</p>`;
  }

  function compareHtml() {
    const c = manager.scene && manager.scene.compare;
    if (!c) return '';
    const x = pairs.find((k) => k.normal === manager.scene.micro.id && k.pathology === c.def.micro.id);
    const r = c.scale_ratio || 1;
    return `<h2>정상·병태 비교</h2>${x ? `<p><b>왼쪽 — 정상:</b> ${esc(x.normal_ko)}<br><b>오른쪽 — 병태:</b> ${esc(x.pathology_ko)}</p><p>${esc(x.summary)}</p><h4>달라지는 점</h4><ul>${x.changes.map((k) => `<li>${esc(k)}</li>`).join('')}</ul>${x.variables.length ? `<h4>관련 생리 변수</h4><ul>${x.variables.map((k) => `<li>${esc(k)}</li>`).join('')}</ul>` : ''}<p class="src">근거: ${x.evidence.map((e) => `${esc(e.label)} ${esc(e.page)}`).join(' · ')}</p><p class="note">${esc(x.note)}</p>` : '<p class="muted">등록된 비교 설명이 없습니다.</p>'}
      <p class="note">두 모델은 서로 다른 파일의 교육용 개념 모델이며 같은 카메라로 봅니다. ${r === 1 ? '배율이 같습니다.' : `배율이 달라 병태 모델을 ×${r.toFixed(2)}로 맞췄습니다.`} 전문가 검토 전입니다.</p>
      <p><a class="btn" href="explorer.html?scene=micro&id=${encodeURIComponent(manager.scene.micro.id)}">비교 끄기(정상만)</a> <a class="btn" href="explorer.html?scene=micro&id=${encodeURIComponent(c.def.micro.id)}">병태만 보기</a></p>`;
  }

  // ---------- 처음 상태 ----------
  async function resetAll() {
    exploded.restore();
    clipping.reset();
    sec.on = { x: false, z: false, y: false };
    sec.custom = null;
    state.view.section = null;
    setDissectClick(false);
    if (dissection.started) await dissection.resetAll();
    clearOrganFocus();
    if (E.network) E.network.clearOverlay();
    for (const b of document.querySelectorAll('.net-hl[aria-pressed="true"]')) b.click();
    if (routeUI) routeUI.stop();
    if (E.demos) E.demos.stop();
    manager.restoreAll();
    manager.select(null);
    openPanel(null);
    banner(null);
    await manager.view('whole');
    renderLayers();
    log('처음 상태로');
  }

  // ---------- 장기 집중 ----------
  async function organFocus(id, { push = true } = {}) {
    clearOrganFocus();
    const s = anatomy.get(id);
    if (!s) return;
    if (push) pushNav();
    await manager.focus(id, learning && learning.organs.find((o) => o.ids.includes(id))?.focus_dir);
    // 관련 혈관·신경(연결망의 공급·배액·신경 지배 관계 중 이 장면에 모델이 있는 것)
    let related = [];
    try {
      const rel = await E.network.net.relationsOf(id);
      related = rel.filter((r) => ['SUPPLIES', 'DRAINS', 'INNERVATES'].includes(r[0]) && anatomy.has(r[1])).map((r) => r[1]);
    } catch (_) { /* 연결망 없음 */ }
    for (const r of related) { const rs = anatomy.get(r); if (rs && !anatomy.objectIdsOf(r).length) for (const a of rs.asset_ids) await manager.ensureAsset(a); }
    const keep = [...anatomy.meshesOf(id), ...related.flatMap((r) => anatomy.meshesOf(r))];
    materials.clearIsolation();
    materials.setGhostOpacity(0.016);      // 가까이서 보면 여러 겹이 겹치므로 더 옅게
    materials.ghostSet(keep, `organ:${id}`);
    for (const r of related) for (const oid of anatomy.objectIdsOf(r)) materials.setHighlight(oid, 'event', true);
    organFocusOn = { id, related };
    const names = related.map((r) => anatomy.get(r).name_ko).slice(0, 6);
    banner(`장기 집중: ${s.name_ko}${names.length ? ` · 관련 혈관·신경 ${related.length}개 강조(${names.join(', ')}${related.length > 6 ? ' …' : ''})` : ' · 이 장면에 관련 혈관·신경 모델 없음'} — 전체 복원으로 해제`);
  }
  function clearOrganFocus() {
    if (!organFocusOn) return;
    for (const r of organFocusOn.related) for (const oid of anatomy.objectIdsOf(r)) materials.setHighlight(oid, 'event', false);
    materials.clearGhost();
    materials.setGhostOpacity(0.045);
    organFocusOn = null;
    banner(null);
  }

  // ---------- 탐색 이력 ----------
  function pushNav() { state.pushNav({ camera: camera.state(), selected: manager.selected }); }
  function backNav() {
    const n = state.popNav();
    if (!n) { banner('이전 관찰 위치가 없습니다.', 1500); return; }
    camera.restoreState(n.camera);
    if (n.selected && anatomy.has(n.selected)) manager.select(n.selected);
  }

  // ---------- 화면 위 표시 ----------
  let bannerTimer = null;
  function banner(text, ms = 0) {
    const b = $('mode-banner');
    clearTimeout(bannerTimer);
    b.hidden = !text;
    if (text) {
      // V3: '장기 집중' 안내는 점 + 굵은 머리말 + [해제]
      const m = /^장기 집중[:·]?\s*(.*?)(?:\s*—\s*전체 복원으로 해제)?$/.exec(text);
      if (m) {
        b.innerHTML = ''; b.classList.add('focus');
        const rest = m[1].replace(/^[^·]*·\s*/, '').replace(/^관련 혈관·신경 \d+개 강조\((.*)\)$/, (x, n) => `${n.split(', ').join('·')} 함께 강조`);
        const t = document.createElement('span'); t.innerHTML = '<b>장기 집중</b>'; t.append(` · ${rest}`);
        const x = document.createElement('button'); x.type = 'button'; x.textContent = '해제'; x.addEventListener('click', () => document.getElementById('a-restore').click());
        b.append(t, x);
      } else { b.classList.remove('focus'); b.textContent = text; }
    }
    if (text && ms) bannerTimer = setTimeout(() => { b.hidden = true; }, ms);
  }
  function busy(on) { $('ex-loading').hidden = !on; }

  // 방향 표시: 장면 축(위 +Y, 앞 +Z, 환자 왼쪽 +X)을 카메라 기준으로 투영
  const AX = [[new THREE.Vector3(0, 1, 0), '위', '#9fc5f8'], [new THREE.Vector3(0, 0, 1), '앞', '#f6c177'], [new THREE.Vector3(1, 0, 0), '좌', '#b5e0a5']];
  const svg = $('compass');
  svg.innerHTML = '<circle r="46"/>' + AX.map(([, , c], i) => `<line id="cx${i}" x1="0" y1="0" stroke="${c}"/><text id="ct${i}">${AX[i][1]}</text>`).join('');
  const q = new THREE.Quaternion();
  const tv = new THREE.Vector3();
  let lastZoom = '';
  function tick() {
    q.copy(viewport.camera.quaternion).invert();
    AX.forEach(([v], i) => {
      tv.copy(v).applyQuaternion(q);
      const x = tv.x * 30;
      const y = -tv.y * 30;
      const l = svg.querySelector(`#cx${i}`);
      l.setAttribute('x2', x.toFixed(1)); l.setAttribute('y2', y.toFixed(1));
      l.style.opacity = tv.z < -0.2 ? 0.45 : 1;
      const t = svg.querySelector(`#ct${i}`);
      t.style.opacity = Math.hypot(x, y) < 8 ? 0 : 1;      // 화면을 향하는 축은 글자를 숨겨 겹치지 않게
      t.setAttribute('x', (x * 1.32).toFixed(1)); t.setAttribute('y', (y * 1.32).toFixed(1));
    });
    const d = viewport.camera.position.distanceTo(controls.target);
    if (homeDist) {
      const z = `확대 ×${(homeDist / Math.max(d, 1e-6)).toFixed(1)}`;
      if (z !== lastZoom) { $('zoom-ind').textContent = z; lastZoom = z; }
    }
  }

  // 관찰 수준 경로(Breadcrumb): Atlas = 전신 › 부위 › 상위 구조 › 선택 / 미세 = 전신 Atlas › … › 현재 미세 장면(독립 확대)
  function renderCrumbs() {
    const nav = $('crumbs');
    const parts = [];
    const micro = manager.scene && manager.scene.micro;
    if (micro && E.microIndex) {
      const idx = new Map(E.microIndex.models.map((m) => [m.id, m]));
      const chain = [];
      let cur = idx.get(micro.id);
      const seen = new Set();
      while (cur && !seen.has(cur.id)) {
        seen.add(cur.id);
        chain.unshift(cur);
        const up = (cur.parents || []).find((p) => idx.has(p));
        cur = up ? idx.get(up) : null;
      }
      const atlasP = (chain[0] && (chain[0].parents || []).find((p) => p.startsWith('atlas:'))) || new URLSearchParams(location.search).get('from');
      parts.push('<a href="explorer.html?scene=atlas"><span class="lvl">전신</span>Atlas</a>');
      if (atlasP && atlasP.startsWith('atlas:')) parts.push(`<a href="explorer.html?scene=atlas&focus=${encodeURIComponent(atlasP.slice(6))}"><span class="lvl">장기</span>${esc(atlasName(atlasP.slice(6)))}</a>`);
      for (const m of chain) parts.push(m.id === micro.id ? `<span aria-current="page"><span class="lvl">${esc(LEVEL_KO[m.level] || m.level)}</span>${esc(m.ko)}</span>`
        : `<a href="explorer.html?scene=micro&id=${encodeURIComponent(m.id)}"><span class="lvl">${esc(LEVEL_KO[m.level] || m.level)}</span>${esc(m.ko)}</a>`);
      parts.push('<span class="tag" title="실제 장기 안 위치에 맞춘 연속 확대가 아니라 따로 만든 확대 장면입니다">논리적 확대(공간 정합 아님)</span>');
      if (manager.scene.compare) parts.push(`<span class="tag">왼쪽 정상 · 오른쪽 병태</span>`);
    } else {
      parts.push('<a href="#" data-c="whole"><span class="lvl">전신</span>인체</a>');
      const sel = manager.selected ? anatomy.get(manager.selected) : null;
      if (sel) {
        if (sel.region && REGION_KO[sel.region] && sel.region !== 'whole') parts.push(`<a href="#" data-v="${esc(sel.region)}"><span class="lvl">부위</span>${esc(REGION_KO[sel.region])}</a>`);
        const chain = [];
        let cur = sel;
        const seen = new Set();
        while (cur && cur.parent_id && !seen.has(cur.parent_id) && chain.length < 6) { seen.add(cur.parent_id); cur = anatomy.get(cur.parent_id); if (cur) chain.unshift(cur); }
        for (const c of chain.slice(-3)) parts.push(`<a href="#" data-s="${esc(c.anatomical_id)}">${esc(c.name_ko)}</a>`);
        parts.push(`<span aria-current="page">${esc(sel.name_ko)}</span>`);
      }
    }
    nav.innerHTML = parts.join('<span class="sep" aria-hidden="true">›</span>');
    nav.querySelectorAll('[data-c]').forEach((a) => a.addEventListener('click', (ev) => { ev.preventDefault(); pushNav(); manager.select(null); manager.view('whole'); }));
    nav.querySelectorAll('[data-v]').forEach((a) => a.addEventListener('click', (ev) => { ev.preventDefault(); pushNav(); manager.view(a.dataset.v); }));
    nav.querySelectorAll('[data-s]').forEach((a) => a.addEventListener('click', (ev) => { ev.preventDefault(); goStructure(a.dataset.s); }));
  }
  function atlasName(id) { const o = learning && learning.organs.find((k) => k.ids.includes(id)); const t = E.terms && E.terms.get(id); if (t && t.s) return t.s; return (E.atlasNames && E.atlasNames[id]) || (o && o.title) || id; }

  // 모델 불러오기 상태(진행·실패·다시 시도)
  const loadingSet = new Set();
  manager.onChange((kind, d) => {
    if (kind !== 'asset-status') return;
    if (d.state === 'loading') loadingSet.add(d.assetId); else loadingSet.delete(d.assetId);
    renderAssetStatus();
  });
  function renderAssetStatus() {
    const box = $('asset-status');
    const fail = manager.failedAssets();
    if (!loadingSet.size && !fail.length) { box.hidden = true; return; }
    box.hidden = false;
    const KO = { NETWORK: '다운로드 실패', CORRUPT: '파일 손상 또는 형식 오류' };
    box.innerHTML = (loadingSet.size ? `<div>모델 다운로드·불러오는 중 ${loadingSet.size}개…</div>` : '')
      + (fail.length ? `<div>불러오지 못한 모델 ${fail.length}개 (${[...new Set(fail.map((f) => KO[f.kind] || f.kind))].join(', ')})<button type="button" id="as-retry">다시 시도</button></div>` : '');
    const r = $('as-retry');
    if (r) r.addEventListener('click', async () => { r.disabled = true; const n0 = manager.failedAssets().length; await manager.retryFailed(); if (E.notice && !manager.failedAssets().length) { E.notice.clear(); if (E.startStatus) E.status.done(E.status.begin(E.startStatus.scene, 'retry'), { detail: `${n0}개 다시 받음` }); } renderAssetStatus(); renderLayers(); });
  }

  // ---------- 설정 ----------
  const st = state.data.settings;
  const prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const reducedOn = st.reducedMotion === null ? prefersReduced : !!st.reducedMotion;
  $('set-reduced').checked = reducedOn;
  camera.setReducedMotion(reducedOn);
  $('set-reduced').addEventListener('change', (ev) => { state.setSetting('reducedMotion', ev.target.checked); camera.setReducedMotion(ev.target.checked); });
  $('set-autorotate').checked = !!st.autoRotate;
  controls.autoRotateSpeed = 0.6;
  controls.autoRotate = !!st.autoRotate && !reducedOn;
  $('set-autorotate').addEventListener('change', (ev) => { state.setSetting('autoRotate', ev.target.checked); controls.autoRotate = ev.target.checked; });
  $('set-searchghost').checked = st.searchGhost !== false;
  $('set-searchghost').addEventListener('change', (ev) => state.setSetting('searchGhost', ev.target.checked));
  E.selection.setSeeThrough(0.5);
  $('set-seethrough').addEventListener('change', (ev) => E.selection.setSeeThrough(ev.target.checked ? 0.5 : 0));

  // 단축키: 입력 중(한글 조합 포함)에는 쓰지 않는다
  window.addEventListener('keydown', (ev) => {
    if (ev.isComposing || ev.keyCode === 229) return;
    if (/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) return;
    if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'z') { ev.preventDefault(); dissection.undo().then(() => renderLayers()); }
    if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'y') { ev.preventDefault(); dissection.redo().then(() => renderLayers()); }
    if (ev.key === 'Backspace' && !ev.ctrlKey) { backNav(); }
    if (ev.key === 'Escape' && manager.multiList().length) manager.clearMulti();
    if (ev.key === '/') { ev.preventDefault(); $('search').focus(); }
  });

  return {
    tick, renderMulti, compareHtml, pairOf: () => { const c = manager.scene && manager.scene.compare; return c ? pairs.find((k) => k.normal === manager.scene.micro.id && k.pathology === c.def.micro.id) : null; }, renderCrumbs, renderPresets, renderSaved, showTab, organFocus, clearOrganFocus, resetAll, banner, applyPreset, openPanel, pushNav,
    // STEP 07-B: 검색·메뉴에서 구조로 가기(확대 + 주변 투명), 이전 위치로(투명도까지 되돌림)
    async visit(id) { if (!anatomy.has(id)) return; const was = { camera: camera.state(), selected: manager.selected }; manager.select(id); if (anatomy.status(id) === 'MISSING') { banner('이 구조의 3D 모형은 아직 없습니다. 정보만 볼 수 있습니다.', 3000); return; } if (state.data.settings.searchGhost === false) { state.pushNav(was); await manager.focus(id); } else { state.pushNav(was); await organFocus(id, { push: false }); } if (E.checkFrame) E.checkFrame(id, 900); },
    back() { clearOrganFocus(); materials.clearIsolation(); backNav(); if (manager.selected && state.data.settings.searchGhost !== false && state.navCount()) { const id = manager.selected; materials.setGhostOpacity(0.016); materials.ghostSet(anatomy.meshesOf(id), `organ:${id}`); organFocusOn = { id, related: [] }; } },
    setRouteUI(r) { routeUI = r; },
    setHomeDistance() { homeDist = viewport.camera.position.distanceTo(controls.target); },
    // 3D 클릭을 가상 해부가 먼저 쓰는지
    interceptPick(sid) {
      if (dissectClick && sid) { dissection.removeStructure(sid); renderLayers(); if (tool === 'dissect') { renderDissect($('tool-panel'), '<button type="button" class="tp-close" aria-label="도구 패널 닫기">✕</button>'); bindClose($('tool-panel')); } return true; }
      return false;
    },
    get dissectClick() { return dissectClick; },
    get tool() { return tool; },
  };
}
