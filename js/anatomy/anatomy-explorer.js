// Anatomy Explorer (STEP 03-B): 사용자용 해부학 탐색 화면
// STEP 02 엔진 모듈을 그대로 조립하고, 그 위에 해부학 레지스트리·레이어·라벨·검색·Anchor를 얹는다.

import * as THREE from 'three';
import { checkWebGL, createViewport } from '../engine/viewport.js';
import { createResourceTracker } from '../engine/resource-tracker.js';
import { createRegistry } from '../engine/object-registry.js';
import { createObjectManager } from '../engine/object-manager.js';
import { createMaterialController } from '../engine/material-controller.js';
import { createCameraController } from '../engine/camera-controller.js';
import { createSelectionController } from '../engine/selection-controller.js';
import { createClippingController } from '../engine/clipping-controller.js';
import { createModelLoader } from '../engine/model-loader.js';
import { createSceneManager } from '../engine/scene-manager.js';
import { createCommandRunner } from '../engine/command-runner.js';
import { createPythonClient } from '../python/py-client.js';
import { createPythonBridge } from '../python/python-bridge.js';
import { createAnatomyRegistry } from './anatomy-registry.js';
import { createAnatomyManager } from './anatomy-manager.js';
import { createAnatomyLabels } from './anatomy-labels.js';
import { createTerminology, TERM_MODES } from './terminology.js';
import { createSectionCaps } from '../engine/section-caps.js';
import { createAnatomySearch } from './anatomy-search.js';
import { createRegistryPanel } from './registry-panel.js';
import { loadMicroIndex, createMicroPanel, renderMicroBadge, microUrl } from './micro-panel.js';
import { createNetworkPanel } from './network-panel.js';   // STEP 05-D 연결 관계·Route Finder
import { composePaths } from './path-composer.js';
// STEP 05-E Anatomy Atlas
import { createAtlasState } from '../atlas/atlas-state.js';
import { createSceneStatus, createFrameHold, inspectFrame } from '../engine/scene-status.js';
import { createLoadNotice } from '../app/load-notice.js';
import { createAtlasUI } from '../atlas/atlas-ui.js';
import { createAtlasShell } from '../atlas/atlas-shell.js';
import { createInfoPanel } from '../atlas/info-panel.js';
import { createAtlasSearch, SYSTEM_KO } from '../atlas/atlas-search.js';
import { createRouteExplorer } from '../atlas/route-explorer.js';
import { createAnatomyQuiz } from '../atlas/anatomy-quiz.js';
import { MODEL_KO, LEVEL_KO } from './registry-search.js';
// STEP 05-F 의료 시각 시스템
import { createVisualKit, visualOff } from '../visual/visual-kit.js';
import { createMotionDemos } from '../visual/motion-demos.js';
import { createQualityManager } from '../engine/quality-manager.js';
import { createAnchorManager } from './anchor-manager.js';
import { createMotionKit } from '../motion/motion-kit.js';
import { createPathEditor } from '../motion/path-editor.js';

window.__nf3dBooted = true;
const $ = (id) => document.getElementById(id);
// STEP 05-A: ?scene=cardiovascular | whole-body(전신 시범). STEP 05-B: atlas(전신 Atlas, 기본). 허용 목록 밖의 값은 쓰지 않는다
const SCENES = {
  atlas: 'content/anatomy/atlas/scene.json',
  cardiovascular: 'content/anatomy/cardiovascular/scene.json',
  'whole-body': 'content/anatomy/whole-body/scene.json',
};
const PARAMS = new URLSearchParams(location.search);
// STEP 05-C: ?scene=micro&id=<미세 구조 id> — id는 content/anatomy/micro/index.json 목록에 있을 때만 쓴다(start에서 검사)
const SCENE_KEY = SCENES[PARAMS.get('scene')] || PARAMS.get('scene') === 'micro' ? PARAMS.get('scene') : 'atlas';
let SCENE_URL = SCENES[SCENE_KEY];
const STATUS_KO = { AVAILABLE: '모델 있음', PARTIAL: '일부만 있음', MISSING: '모델 없음', NOT_LOADED: '불러오기 전', PARTLY_LOADED: '일부 불러옴' };
const REGION_KO = { head_neck: '머리·목', thorax: '가슴', abdomen: '배', pelvis: '골반·샅', upper_limb: '팔', lower_limb: '다리', whole: '전신' };
const SIDE_KO = { LEFT: '왼쪽', RIGHT: '오른쪽', MIDLINE: '가운데', BILATERAL: '양쪽', UNKNOWN: '-' };
const groupsOf = (s) => (s.layer_groups && s.layer_groups.length ? s.layer_groups : [s.anatomical_group]);
const layerName = (g) => { const l = E && E.manager.layerState(g); return (l && l.def.name_ko) || GROUP_KO[g] || g; };
const GROUP_KO = { heart: '심장', heart_internal: '심장 내부 구조', valves: '심장판막', arteries: '주요 동맥', veins: '주요 정맥', lungs: '폐', body: '인체 외형', skeleton: '흉곽',
  cardiovascular: '심혈관', respiratory: '허파(폐엽)', airways: '기관지·폐 혈관', nervous: '뇌·척수', nerves_endocrine_za: '신경·갑상샘(Z-Anatomy)', digestive: '소화기', urinary_endocrine: '콩팥·부신', lymphatic: '지라', musculoskeletal: '뼈·근육' };

// UI 상태 (boot보다 먼저 선언)
let E = null;
let statsOf = () => ({});
const devOn = () => $('set-dev').checked;

// ---------- 로그 ----------
let logCount = 0;
function log(text, level = '') {
  logCount += 1;
  const li = document.createElement('li');
  li.value = logCount;
  const d = new Date();
  const p = (n) => String(n).padStart(2, '0');
  li.textContent = `${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())} ${text}`;
  if (level) li.className = level;
  $('log').prepend(li);
  while ($('log').children.length > 200) $('log').lastChild.remove();
  if (level === 'error') console.warn(text);
}
window.addEventListener('unhandledrejection', (e) => { log(`처리되지 않은 오류: ${e.reason && e.reason.message ? e.reason.message : e.reason}`, 'error'); e.preventDefault(); });

function fatal(title, body) {
  $('fatal').hidden = false;
  $('fatal').innerHTML = `<h2>${title}</h2><p>${body}</p>`;
  $('ex-loading').hidden = true;
}

// ---------- 엔진 조립 ----------
const gl = checkWebGL();
if (!gl.ok) {
  fatal('이 환경에서는 3D 화면을 표시할 수 없습니다', `${gl.reason}<br>최신 Chrome, Edge, Safari, Firefox에서 하드웨어 가속을 켜고 열어 주세요.<br><br><button type="button" onclick="location.reload()">다시 시도</button> <a href="index.html#/home">홈으로</a>`);
} else {
  try {
    boot();
  } catch (err) {
    fatal('3D 화면을 시작하지 못했습니다', String(err.message || err));
  }
}

function boot() {
  const e = {};
  e.status = createSceneStatus({ log });
  let stats = { fps: 0, calls: 0, triangles: 0 };
  e.viewport = createViewport($('viewport'), {
    onFrame: (dt) => {
      e.objects.tick(dt);
      e.kit.tick(dt);          // STEP 03-C: 경로·Actor 이동 (카메라 추적보다 먼저)
      e.camera.tick(dt);
      e.manager.tick();
      e.anchors.tick();
      e.labels.update();
      e.visual.tick(dt);
      if (e.demos) e.demos.tick(dt);
      if (e.atlas) e.atlas.tick();
      if (e.routeUI) e.routeUI.tick(dt);
    },
    onFrameTime: (raw, ms) => { if (e.quality) e.quality.feed(raw, ms); },
    onStats: (s) => { stats = s; if (devOn()) renderDev(); },
    onContextLost: () => { e.status.warn(SCENE_KEY, 'WEBGL_LOST', '컨텍스트 잃음'); if (e.notice) e.notice.error('WEBGL_LOST'); },
    onContextRestored: () => { e.status.warn(SCENE_KEY, 'WEBGL_LOST', '복구됨'); if (e.notice) e.notice.clear(); },
  });
  const { scene, renderer, camera, controls } = e.viewport;
  e.viewport.grid.visible = false;
  e.viewport.axes.visible = false;
  const world = new THREE.Group();
  world.name = 'world';
  scene.add(world);

  e.tracker = createResourceTracker();
  e.registry = createRegistry(world, e.tracker);
  e.objects = createObjectManager({ registry: e.registry, tracker: e.tracker });
  e.materials = createMaterialController({ registry: e.registry });
  e.visual = createVisualKit({ viewport: e.viewport, materials: e.materials, log });
  e.objects.setMaterialController(e.materials);
  e.camera = createCameraController({ camera, controls, registry: e.registry });
  e.clipping = createClippingController({ renderer, scene, registry: e.registry, materials: e.materials });
  e.selection = createSelectionController({ renderer, camera, registry: e.registry, materials: e.materials, getClipPlanes: () => e.clipping.planes() });
  e.loader = createModelLoader({ prepare: (root, info) => e.visual.upgrade(root, info), onStatus: (state, d) => { if (state === 'error') log(`모델 오류: ${d.message}`, 'error'); } });
  e.modelClips = new Map();
  { const lu = e.loader.loadUrl; e.loader.loadUrl = async (url, label) => { const r = await lu(url, label); e.modelClips.set(label, r.animations || []); return r; }; }
  e.scenes = createSceneManager({
    viewport: e.viewport, registry: e.registry, tracker: e.tracker, objects: e.objects, materials: e.materials,
    selection: e.selection, clipping: e.clipping, camera: e.camera, loader: e.loader, log,
  });
  e.anatomy = createAnatomyRegistry({ registry: e.registry });
  e.manager = createAnatomyManager({
    scene, registry: e.registry, anatomy: e.anatomy, scenes: e.scenes, loader: e.loader, materials: e.materials,
    camera: e.camera, clipping: e.clipping, selection: e.selection, log,
  });
  // STEP 05-G: 단면 마개(실제 교차선) — 단면·표시 상태가 바뀌면 다시 만든다
  e.caps = createSectionCaps({ scene, registry: e.registry, clipping: e.clipping });
  for (const k of ['set', 'reset']) { const f = e.clipping[k]; e.clipping[k] = (...a) => { const r = f(...a); e.caps.schedule(); return r; }; }
  e.terms = createTerminology();
  e.labels = createAnatomyLabels({ container: $('viewport'), camera, anatomy: e.anatomy });
  e.labels.setPin(true);   // V3: 선택 구조 이름표에 지시선
  e.search = createAnatomySearch({ anatomy: e.anatomy, terms: e.terms });
  e.anchors = createAnchorManager({ scene, camera, renderer, controls, registry: e.registry, anatomy: e.anatomy, log });
  // STEP 03-C: 경로·Actor·이동. 경로 점은 Anchor(object-local)를 그대로 참조한다.
  e.kit = createMotionKit({ scene, registry: e.registry, tracker: e.tracker, materials: e.materials, camera: e.camera, anchors: e.anchors, log });
  e.runner = createCommandRunner(e.objects, {
    registry: e.registry, materials: e.materials, camera: e.camera, scenes: e.scenes, onLog: log,
    resolve: (t) => e.manager.resolveTargets(t), focusMany: (ids) => e.manager.focusObjects(ids),
    motion: e.kit.commands,
  });
  e.client = createPythonClient({ onStatus: (state, text) => { $('py-status').textContent = text; $('py-test').disabled = $('py-clear').disabled = $('py-motion').disabled = state !== 'ready'; } });
  e.bridge = createPythonBridge({ client: e.client, runner: e.runner, log, guard: () => e.kit.motion.session });

  // 화면에서 객체를 고르면 → 해부학 구조로 바꿔 선택 (선택 컨트롤러 자체 강조는 쓰지 않음)
  let guard = false;
  e.selection.onSelect((oid) => {
    if (guard) return;
    guard = true;
    e.selection.select(null);
    guard = false;
    pickStructure(oid ? e.anatomy.structureForObject(oid) : null);
  });
  e.selection.onHover((oid) => {
    const sid = oid ? e.anatomy.structureForObject(oid) : null;
    const s = sid ? e.anatomy.get(sid) : null;
    e.labels.setHover(sid);
    $('hover-tip').hidden = !s || !!(e.quiz && e.quiz.active);      // 퀴즈 중에는 이름을 보여 주지 않는다
    if (s) $('hover-tip').textContent = s.name_ko === s.name_en ? s.name_en : `${s.name_ko}${s.name_pending ? '†' : ''} · ${s.name_en}`;
  });

  e.manager.onChange((kind, data) => {
    if (kind === 'select' || kind === 'assets' || kind === 'multi') { const ids = [...new Set([e.manager.selected, ...e.manager.multiList()].filter(Boolean))]; e.visual.setSelected(ids.length && !(e.quiz && e.quiz.active) ? ids.flatMap((x) => e.anatomy.meshesOf(x)) : []); }
    if ((kind === 'state' || kind === 'layer' || kind === 'assets') && e.clipping.state.enabled) e.caps.schedule();
    if (kind === 'multi') { if (e.atlas) e.atlas.renderMulti(); markActive(); }
    if (kind === 'select') {
      e.labels.setSelected(data.id); renderInfo(); markActive();
      if (e.atlas) e.atlas.renderCrumbs();
      if (data.id && !(e.quiz && e.quiz.active)) {
        openRight();
        const s = e.anatomy.get(data.id);
        if (e.state) e.state.visit(data.id, s.name_ko, s.anatomical_system);
      }
    }
    if (kind === 'state' || kind === 'layer' || kind === 'assets') scheduleRender();
  });
  e.anchors.onChange((kind, data) => {
    if (kind !== 'move') renderAnchors(); else renderAnchorEdit();
    if ((kind === 'change' || kind === 'move') && data && data.id) e.kit.paths.refreshAnchor(data.id);   // Anchor를 쓰는 경로 갱신
  });
  e.editor = createPathEditor({
    container: $('motion-panel'), kit: e.kit, camera3d: camera, renderer, controls, cameraCtl: e.camera, scene, anchors: e.anchors, registry: e.registry, log,
    getFps: () => stats.fps,
  });
  // Checkpoint 도착 초점: 해부학 구조가 있으면 그 구조로
  e.editor.setCheckpointFocus((ev) => {
    if (!ev.anatomical_id || !e.anatomy.has(ev.anatomical_id)) return false;
    e.camera.stopFollow();
    e.manager.select(ev.anatomical_id);
    e.manager.focus(ev.anatomical_id);
    return true;
  });

  wireUi(e, () => stats);
  window.__nfx = e;
  e.notice = createLoadNotice({ status: e.status, loader: e.loader, home: 'index.html#/home', host: $('viewport'), onRetry: async () => { if (e.manager && e.manager.failedAssets && e.manager.failedAssets().length) { e.notice.clear(); const r = e.status.begin(SCENE_KEY, 'retry'); await e.manager.retryFailed(); const bad = e.manager.failedAssets(); if (bad.length) { const c = bad.some((f) => f.kind === 'NETWORK') ? 'DOWNLOAD' : 'PARSE'; e.status.fail(r, new Error(bad[0].message), c); e.notice.error(c, `(${bad.length}개)`); } else e.status.done(r, { stage: 'frame' }); } else location.reload(); } });
  // 다른 장면(미세 구조 등)은 새 페이지라 한 번 비게 된다. 직전 그림을 잠깐 이어 보인다
  const hold = createFrameHold({ container: $('viewport'), renderer: e.viewport.renderer, render: () => e.viewport.renderNow() });
  addEventListener('pagehide', () => { try { const img = document.body.dataset.ready === '1' ? hold.snapshot() : ''; if (img) sessionStorage.setItem('nf.lastframe', JSON.stringify({ t: Date.now(), img })); } catch (err) { /* 못 남겨도 됨 */ } });
  try { const f = JSON.parse(sessionStorage.getItem('nf.lastframe') || 'null'); sessionStorage.removeItem('nf.lastframe'); if (f && Date.now() - f.t < 9000 && /^data:image\/jpeg/.test(f.img)) { const d = document.createElement('div'); d.className = 'last-frame'; d.style.backgroundImage = `url(${f.img})`; $('viewport').appendChild(d); e.lastFrame = d; } } catch (err) { /* 없음 */ }
  // 초점을 옮긴 뒤 대상이 보이는지 확인하고, 벗어났으면 한 번 다시 맞춘다
  e.checkFrame = (id, delay = 1500) => setTimeout(() => { if (!e.anatomy.has(id) || e.manager.selected !== id) return; const r = inspectFrame({ camera, objects: e.anatomy.objectIdsOf(id).filter((o) => e.registry.has(o)).map((o) => e.registry.get(o).object3D), box: e.anatomy.worldBox(id) }); if (!r.code) { e.status.done(e.status.begin(id, 'focus'), { stage: 'frame', detail: `mesh ${r.meshes} · 높이 ${r.height}%` }); return; } e.status.warn(id, r.code, `mesh ${r.meshes} · 높이 ${r.height}%`); if (r.code === 'FRAMING') e.manager.focus(id); }, delay);
  start(e);
}

async function start(e) {
  try {
    let microIndex = null;
    await setupVisual(e);
    try { microIndex = await loadMicroIndex(); } catch (_) { /* 없으면 미세 구조 패널 생략 */ }
    if (SCENE_KEY === 'micro') {
      const id = PARAMS.get('id');
      if (!microIndex || !microIndex.models.some((m) => m.id === id)) throw new Error(`미세 구조 목록에 없는 id: ${id}`);
      SCENE_URL = `content/anatomy/micro/scenes/${id}.json`;
    }
    // STEP 05-E: 미세 장면의 정상·병태 나란히 비교(?compare=<병태 미세 id>) — 목록에 있는 id만
    const cmp = SCENE_KEY === 'micro' ? PARAMS.get('compare') : null;
    if (cmp && !microIndex.models.some((m) => m.id === cmp)) throw new Error(`미세 구조 목록에 없는 비교 id: ${cmp}`);
    e.state = createAtlasState();
    const st = e.status.begin(SCENE_KEY === 'micro' ? PARAMS.get('id') : SCENE_KEY, 'load');
    e.startStatus = st;
    try { e.learning = await (await fetch('content/anatomy/atlas/learning.json', { cache: 'no-cache' })).json(); } catch (_) { e.learning = null; }
    await e.terms.load();
    const def = await e.manager.loadScene(SCENE_URL, { compareUrl: cmp ? `content/anatomy/micro/scenes/${cmp}.json` : null });
    e.terms.setMode(PARAMS.get('term') || e.state.data.settings.termMode || 'both');
    e.terms.apply(e.anatomy);
    if ($('set-term')) { $('set-term').innerHTML = TERM_MODES.map(([k, v]) => `<option value="${k}">${v}</option>`).join(''); $('set-term').value = e.terms.mode; }
    e.microIndex = microIndex;
    buildAtlas(e);
    if ($('set-visual')) $('set-visual').value = e.state.data.settings.visualPreset || '';
    $('credits').textContent = def.credits;
    $('credits').hidden = false;
    e.labels.setMajor(def.labels.major);
    const lab = e.state.data.settings;
    e.labels.setMode(lab.labelMode || def.labels.default_mode);
    e.labels.setScope(def.micro ? 'selected' : lab.labelScope || 'major');
    $('set-label-mode').value = e.labels.mode;
    $('set-label-scope').value = e.labels.scope;
    renderCameraBar(def);
    const anchorsJson = await (await fetch(def.anchors, { cache: 'no-cache' })).json();
    e.anchors.load(anchorsJson);
    // STEP 05-B: ?layers= 가 있으면 그 레이어만 처음부터 불러온다
    const preset = (PARAMS.get('layers') || '').split(',').map((x) => x.trim()).filter((x) => def.layers.some((l) => l.id === x && !l.kind));
    if (preset.length) e.manager.presetLayers(preset);
    e.modelClips = e.modelClips || new Map();
    const ms = await e.manager.start();
    $('ex-loading').hidden = true;
    if (e.lastFrame) { const d = e.lastFrame; requestAnimationFrame(() => requestAnimationFrame(() => { d.classList.add('off'); setTimeout(() => d.remove(), 320); })); }
    { const bad = e.manager.failedAssets(); const r = inspectFrame({ camera: e.viewport.camera, objects: e.registry.roots().map((id) => e.registry.get(id).object3D) }); if (bad.length) { const c = bad.some((f) => f.kind === 'NETWORK') ? 'DOWNLOAD' : 'PARSE'; e.status.fail(st, new Error(bad[0].message), c); e.notice.error(c, `(${bad.length}개)`); } else if (!r.meshes) { e.status.fail(st, new Error('보이는 구조가 없음'), 'MESH_HIDDEN'); e.notice.error('MESH_HIDDEN'); } else e.status.done(st, { stage: 'frame', detail: `mesh ${r.meshes}`, loaded: e.loader.stats.done, total: e.loader.stats.want }); }
    applyBackground(e);
    e.atlas.renderPresets();
    e.atlas.renderCrumbs();
    // STEP 05-C: 미세 구조 패널·배지·시작 화면 맞춤
    if (microIndex) createMicroPanel({ container: $('micro-panel'), index: microIndex, currentId: def.micro ? def.micro.id : null });
    if (def.micro && microIndex) renderMicroBadge({ container: $('micro-badge'), def, index: microIndex, from: PARAMS.get('from') });
    if (def.ui && def.ui.fit_on_start) await e.manager.view('whole');
    setTimeout(() => e.atlas.setHomeDistance(), 900);
    if (cmp) {
      const pr = e.atlas.pairOf();
      for (const l of (pr && pr.hide_layers) || []) await e.manager.setLayerVisible(l, false);
      await e.manager.view('whole');
      renderInfo();
      openRight();
    }
    if (PARAMS.get('tool')) e.atlas.openPanel(PARAMS.get('tool'));
    log(`장면 준비: ${def.scene_name} · ${ms}ms · 구조 ${e.anatomy.list().length}개`);
    renderLayers();
    renderInfo();
    renderAnchors();
    // STEP 05-A: 전신 해부학 DB 패널. 전신 시범 장면에서 선택 가능한 구조 목록을 함께 넘긴다
    // STEP 05-B: 전신 Atlas에서 볼 수 있는 구조 ID (지금 장면이 Atlas면 이미 불러온 목록을 쓴다)
    let wbIds = null;
    try {
      wbIds = SCENE_KEY === 'atlas' ? new Set(e.anatomy.list().map((s) => s.anatomical_id))
        : new Set((await (await fetch('content/anatomy/atlas/structures.json', { cache: 'no-cache' })).json()).structures.map((s) => s.anatomical_id));
    } catch (_) { /* 없으면 링크만 생략 */ }
    e.registryPanel = createRegistryPanel({ container: $('registry-panel'), explorer: e, wholeBodyIds: wbIds, sceneKey: 'atlas', log });
    // STEP 05-B: 공유 링크 상태 — ?layers=skeletal,heart(이 레이어만) ?view=thorax ?dir=back ?focus=<id>&mode=isolate|ghost|near
    if (preset.length) { renderLayers(); log(`레이어: ${preset.join(', ')}`); }
    const viewParam = PARAMS.get('view');
    if (viewParam) await e.manager.view(viewParam);
    const focusId = PARAMS.get('focus');
    if (focusId && !e.anatomy.has(focusId) && e.atlas) e.atlas.banner(`이 장면에 없는 구조입니다(${focusId}). 위 검색에서 찾아 보세요.`, 6000);
    if (focusId && e.anatomy.has(focusId)) {
      await e.manager.focus(focusId, PARAMS.get('dir'));
      e.manager.select(focusId);
      const mode = PARAMS.get('mode');
      if (mode === 'isolate') e.manager.isolate(focusId);
      if (mode === 'ghost') e.manager.ghostOthers(focusId);
      if (mode === 'near') e.manager.neighbors(focusId);
      if (mode) await e.manager.focus(focusId, PARAMS.get('dir'));
      log(`초점: ${focusId}`);
    } else if (PARAMS.get('dir')) e.manager.direction(PARAMS.get('dir'));
    // STEP 05-D: ?route=시작~목표~이동대상 — 경로 탐색을 바로 실행(검증·공유용). 결과는 정보 패널 아래에 표시
    if (PARAMS.get('quiz') && e.quiz) e.quiz.open();
    if (PARAMS.get('route')) {
      const [src, tgt, ent] = PARAMS.get('route').split('~');
      if (e.anatomy.get(src)) e.manager.select(src);
      const out = document.createElement('div');
      out.id = 'route-auto';
      out.className = 'net-result';
      $('ex-right').insertBefore(out, $('info-actions'));       // 정보 패널을 다시 그려도 결과가 남게
      e.routeResult = e.network.runRoute(src, tgt, ent || 'blood', out).then(async (r) => {
        document.body.dataset.route = r && r.ok ? 'ok' : 'fail';
        // &play=1: 이동 데이터가 있는 장면(심혈관)에서 조립한 3D 경로를 따라 기존 Actor를 실제로 움직인다(Path Composer → motion 명령)
        if (r && r.ok && PARAMS.get('play') && e.manager.scene.motion) {
          $('set-dev').checked = true;
          await syncMotion();
          const defs = {};
          for (const f of [e.manager.scene.motion.paths, e.manager.scene.motion.branch_paths].filter(Boolean)) {
            for (const p of (await (await fetch(f, { cache: 'no-cache' })).json()).paths || []) defs[p.path_id] = p;
          }
          const comp = composePaths(r, defs);
          e.routeComposition = comp;
          const res = comp.commands.length ? await e.runner.run(comp.commands) : null;
          out.insertAdjacentHTML('beforeend', `<p><b>Path Composer</b>: 조각 ${comp.segments.length}개(${comp.segments.map((x) => x.kind === 'path' ? '3D ' + x.paths.join('→') : x.kind === 'scene' ? '◆ 미세 장면 ' + x.edges.length : '논리 ' + x.edges.length).join(' / ')}) · 가장 약한 조각 ${comp.weakest} · 이어짐 검사 ${comp.continuity.map((c) => c.from + '→' + c.to + (c.linked ? ' 연결' : ' 끊김')).join(', ') || '-'}</p>`);
          document.body.dataset.play = res ? 'done' : 'none';
        }
        return r;
      });
    }
    document.body.dataset.ready = '1';
  } catch (err) {
    if (e.startStatus) e.status.fail(e.startStatus, err);
    fatal('해부학 장면을 불러오지 못했습니다', `${String(err.message || err)}<br><br><button type="button" onclick="location.reload()">다시 시도</button> <a href="index.html#/home">홈으로</a>`);
    log(err.message, 'error');
    return;
  }
  e.client.start().then(() => {
    log('Python 준비 완료');
    sendSnapshot(e);
  }).catch(() => log('Python을 불러오지 못했습니다 (3D 탐색은 계속 쓸 수 있음)', 'warn'));
}

// STEP 03-C: 이동 시험 데이터(경로·적혈구)는 개발자 모드에서만 불러온다 (학습자 화면에 노출하지 않음)
let motionLoaded = false;
async function syncMotion() {
  if (!E || !E.manager.scene || !E.manager.scene.motion) return;
  const m = E.manager.scene.motion;
  if (devOn() && !motionLoaded) {
    motionLoaded = true;
    try {
      await E.kit.loadUrl(m.paths, m.actors);
      // STEP 04-B+: 가지 혈관 경로는 별도 파일(지연 로딩 자산을 가리킴). 자산을 먼저 불러온 뒤 더한다.
      // (Play는 이 파일을 읽지 않는다 — 불러오지 않은 자산을 가리키는 경로가 오류를 낸다)
      if (m.branch_paths) {
        const doc = await (await fetch(m.branch_paths, { cache: 'no-cache' })).json();
        const sceneAssets = new Set(E.manager.scene.assets.map((a) => a.asset_id));
        for (const a of doc.requires_assets || []) if (sceneAssets.has(a)) await E.manager.ensureAsset(a);
        let added = 0;
        for (const p of doc.paths || []) if (E.kit.paths.create(p)) added += 1;
        log(`가지 혈관 경로 ${added}개 추가 (${m.branch_paths})`);
      }
      E.editor.render();
    } catch (err) {
      motionLoaded = false;
      log(`이동 데이터를 읽지 못했습니다: ${err.message}`, 'error');
    }
  } else if (!devOn() && motionLoaded) {
    motionLoaded = false;
    E.kit.unload();
    E.kit.actors.clear();
    E.editor.render();
  }
}

async function sendSnapshot(e) {
  const objs = [...e.anatomy.snapshot(), ...e.anchors.list().map((a) => ({ id: a.anchor_id, type: 'anchor', visible: e.anchors.visible, parent: a.anatomical_id })), ...e.kit.actors.snapshot()];
  try {
    await e.bridge.call('scene_commands.set_paths', e.kit.pathSnapshot());
    const r = await e.bridge.call('scene_commands.set_snapshot', objs, [e.manager.scene.scene_id], e.manager.scene.scene_id);
    log(`Python 스냅샷: ${r.count}개 ${JSON.stringify(r.types)}`);
  } catch (err) {
    log(`스냅샷 실패: ${err.message}`, 'error');
  }
}

// ---------- STEP 05-F 시각 시스템 ----------
async function setupVisual(e) {
  e.quality = createQualityManager();
  const q0 = PARAMS.get('quality');
  if (q0) e.quality.setMode(q0);
  let on = false;
  try { on = await e.visual.install(); } catch (err) { log(`시각 시스템을 쓰지 못합니다(기본 재질로 계속): ${err.message}`, 'warn'); }
  const apply = (q) => { e.viewport.setPixelRatioCap(q.pixelRatio); if (on) e.visual.applyQuality(q.level); };
  if (on) { e.quality.onChange(apply); apply(e.quality.settings()); e.manager.setSelectBox(false); }
  const sel = $('set-quality');
  if (sel) { sel.value = e.quality.mode; sel.addEventListener('change', () => e.quality.setMode(sel.value)); }
  const vp = $('set-visual');
  if (vp && on) {
    vp.innerHTML = '<option value="">장면에 맞게(자동)</option>' + e.visual.presets.map((p) => `<option value="${p.id}">${p.name_ko}</option>`).join('');
    vp.value = (e.state && e.state.data.settings.visualPreset) || '';
    vp.addEventListener('change', () => { e.state.setSetting('visualPreset', vp.value || null); applyBackground(e); $('visual-note').textContent = (e.visual.presets.find((p) => p.id === e.visual.preset) || {}).note || ''; });
  }
  return visualOff();
}

// ---------- STEP 05-E Atlas 조립 ----------
// 여러 이벤트(자산 하나 불러올 때마다 등)가 몰려도 목록은 한 번만 다시 그린다
let renderQueued = false;
function scheduleRender() {
  if (renderQueued) return;
  renderQueued = true;
  setTimeout(() => { renderQueued = false; renderLayers(); refreshInfoButtons(); }, 60);
}
function refreshInfoButtons() {
  const id = E && E.manager.selected;
  if (!id) return;
  $('a-hide').textContent = E.manager.isHidden(id) ? '보이기' : '숨기기';
  const op = E.manager.opacityOf(id);
  $('a-opacity').value = String(op);
  $('a-opacity-val').textContent = op.toFixed(2);
}
// 3D 클릭·목록 선택: 퀴즈 → 가상 해부 → 일반 선택 순서로 쓴다
function pickStructure(sid) {
  if (E.quiz && E.quiz.intercept(sid)) return;
  if (E.atlas && E.atlas.interceptPick(sid)) return;
  // STEP 05-G: Ctrl/Cmd 클릭 또는 다중 선택 모드 → 추가·해제 (빈 곳을 누르면 그대로 둔다)
  if (E.selection.modifiers.multi || E.manager.multiMode) { if (sid) { if (!E.manager.multiList().length && E.manager.selected && E.manager.selected !== sid && E.selection.modifiers.multi) E.manager.toggleMulti(E.manager.selected); E.manager.toggleMulti(sid); } return; }
  if (E.manager.multiList().length) E.manager.clearMulti();
  E.manager.select(sid);
}
function applyBackground(e) {
  // STEP 05-F: 장면 종류에 맞는 시각 Preset(배경 포함). 사용자가 고른 것이 있으면 그것을 쓴다
  if (e.visual.ready) {
    const mic = e.manager.scene.micro;
    const auto = e.manager.scene.compare ? 'pathology' : mic ? (/MOLEC|MEMBRANE/.test(mic.level) ? 'molecular' : 'microscopic') : 'realistic';
    const want = PARAMS.get('preset') || (!mic && e.state.data.settings.visualPreset) || auto;
    if (!e.visual.setPreset(want)) e.visual.setPreset(auto);
    if (mic && !e.manager.scene.compare && /^CELL|ORGANELLE/.test(mic.level)) e.visual.setLighting('cellular_detail');
    document.body.classList.toggle('vp-light', e.viewport.scene.background.getHSL({}).l > 0.5);
    return;
  }
  const c = getComputedStyle(document.body).getPropertyValue('--viewport-bg').trim();
  if (c) e.viewport.scene.background = new THREE.Color(c);
}
function buildAtlas(e) {
  e.openRight = openRight;
  e.atlas = createAtlasUI({ E: e, state: e.state, learning: e.learning, log, renderInfo, renderLayers });
  e.infoPanel = createInfoPanel({ E: e, state: e.state, learning: e.learning, devOn,
    onRoute: (a, t, ent) => { e.atlas.openPanel('route'); e.routeUI.find(a, t, ent); },
    onQuiz: (o) => e.quiz.open(o), onOrganFocus: (id) => e.atlas.organFocus(id) });
  e.routeUI = createRouteExplorer({ E: e, state: e.state, log, banner: e.atlas.banner });
  e.atlas.setRouteUI(e.routeUI);
  e.shell = createAtlasShell({ E: e });
  e.demos = createMotionDemos({ E: e, banner: e.atlas.banner, log });
  e.demos.load().catch(() => {});
  if (e.learning) {
    e.quiz = createAnatomyQuiz({ E: e, state: e.state, learning: e.learning, infoPanel: e.infoPanel, root: $('quiz'), banner: e.atlas.banner, renderInfo, renderLayers, log });
    $('btn-quiz').addEventListener('click', () => {
      if (SCENE_KEY !== 'atlas') { location.href = 'explorer.html?scene=atlas&quiz=1'; return; }
      e.quiz.open();
    });
  } else $('btn-quiz').disabled = true;
  createAtlasSearch({ E: e, state: e.state, learning: e.learning, input: $('search'), list: $('search-results'), onMechanism: showMechanism, onConcept: showConcept });
  // 라벨: 현재 켜진 계통의 큰 구조 24개(한글 이름이 있는 것)
  e.labels.setSystemList(() => {
    if (!e.sysLabels || performance.now() - e.sysLabelsAt > 1500) {
      e.sysLabelsAt = performance.now();
      const on = new Set(e.manager.layersList().filter((l) => !l.kind && l.visible).flatMap((l) => l.groups));
      e.sysLabels = e.anatomy.list().filter((s) => s.objects && s.objects.length && groupsOf(s).some((g) => on.has(g)) && !s.name_pending)
        .sort((a, b) => (b.triangle_count || 0) - (a.triangle_count || 0)).slice(0, 24).map((s) => s.anatomical_id);
    }
    return e.sysLabels;
  });
  // 가려진 라벨: 카메라에서 라벨 지점으로 쏜 광선이 다른 불투명 구조에 먼저 닿으면 흐리게 표시
  const ray = new THREE.Raycaster();
  const dir = new THREE.Vector3();
  e.labels.setOcclusion((id, p) => {
    const cam = e.viewport.camera.position;
    dir.copy(p).sub(cam);
    const far = dir.length();
    ray.set(cam, dir.normalize());
    ray.far = far;
    const own = new Set(e.anatomy.meshesOf(id));
    for (const h of ray.intersectObjects(e.registry.allMeshes().filter((m) => m.visible), false)) {
      const m = Array.isArray(h.object.material) ? h.object.material[0] : h.object.material;
      if (m.transparent && m.opacity < 0.6) continue;
      return !own.has(h.object);
    }
    return false;
  });
  e.labels.setMinPixels(12);
}
// 검색에서 기전을 고르면: 학습 가능 → 시작 링크, 아니면 준비 상태
function showMechanism(id) {
  const m = E.learning.mechanisms[id];
  E.manager.select(null);
  $('info').innerHTML = `<h2>${m.name_ko}</h2><p class="en-name">생리 기전</p>${m.lesson ? `<p><a class="btn" href="play.html?lesson=${encodeURIComponent(m.lesson)}&from=atlas&mechanism_id=${encodeURIComponent(m.id)}&return=${encodeURIComponent('explorer.html?scene=atlas')}">학습 시작</a></p>` : '<p><span class="chip-wait">구현 대기</span> 타이핑 학습 콘텐츠가 아직 없습니다.</p>'}`
    + (m.routes.length ? `<p>${m.routes.map((r, i) => `<button type="button" data-mr="${i}">경로 보기: ${r[0]} → ${r[1]}</button>`).join(' ')}</p>` : '')
    + (m.micro.length ? `<p>미세 장면: ${m.micro.map((x) => `<a href="${microUrl(x)}">${(E.microIndex.models.find((k) => k.id === x) || {}).ko || x}</a>`).join(' · ')}</p>` : '')
    + (devOn() ? `<p class="src">준비도 ${m.readiness} · 부족 ${m.issues.join(', ') || '-'} · 없는 모델 ${m.micro_missing.join(', ') || '-'}</p>` : '');
  $('info').querySelectorAll('[data-mr]').forEach((b) => b.addEventListener('click', () => { const r = m.routes[Number(b.dataset.mr)]; E.atlas.openPanel('route'); E.routeUI.find(r[0], r[1], r[2]); }));
  openRight();
}
// 모델이 없는(또는 이 장면에 없는) 해부학 DB 개념: 이름·상위 구조·상태를 보여 주고 있는 상위 구조로 안내한다
function showConcept(r) {
  E.manager.select(null);
  const micro = E.microIndex ? E.microIndex.models.filter((m) => m.registry_id === r.id) : [];
  const parent = r.parent_id && E.anatomy.has(r.parent_id) ? E.anatomy.get(r.parent_id) : null;
  const box = $('info');
  box.innerHTML = '<h2></h2><p class="en-name"></p><dl class="kv"></dl><p class="note"></p>';
  box.querySelector('h2').textContent = r.name_ko || r.name_en;
  box.querySelector('.en-name').textContent = r.name_en;
  for (const [k, v] of [['계통', r.systems.map((s) => SYSTEM_KO[s] || s).join(' · ')], ['규모', LEVEL_KO[r.level] || r.level], ['상위 구조', r.parent_en || '-'], ['3D 모델', MODEL_KO[r.model_status] || r.model_status], ['FMA · Uberon', `${r.fma_id || '-'} · ${r.uberon_id || '-'}`], ['동의어', [...r.ko_alt, ...r.en_alt].slice(0, 8).join(', ') || '-']]) {
    const dt = document.createElement('dt'); dt.textContent = k;
    const dd = document.createElement('dd'); dd.textContent = v;
    box.querySelector('dl').append(dt, dd);
  }
  box.querySelector('.note').textContent = '이 화면에 이 구조의 3D 모델이 없습니다(임의 형상을 만들지 않음).';
  if (parent) box.appendChild(btn(`상위 구조 보기: ${parent.name_ko}`, () => { E.manager.select(parent.anatomical_id); E.manager.focus(parent.anatomical_id); }));
  for (const m of micro) { const a = document.createElement('a'); a.className = 'btn'; a.href = microUrl(m.id); a.textContent = `미세 장면: ${m.ko}`; box.appendChild(a); }
  openRight();
}

// ---------- UI ----------
function wireUi(e, getStats) {
  E = e;
  e.THREE = THREE;
  e.network = createNetworkPanel({ E: e, select: (id) => e.manager.select(id) });   // STEP 05-D
  statsOf = getStats;
  $('btn-settings').addEventListener('click', () => {
    const s = $('settings');
    s.hidden = !s.hidden;
    $('btn-settings').setAttribute('aria-expanded', String(!s.hidden));
  });
  $('set-label-mode').addEventListener('change', (ev) => { e.labels.setMode(ev.target.value); e.state.setSetting('labelMode', ev.target.value); });
  if ($('set-term')) $('set-term').addEventListener('change', (ev) => { e.state.setSetting('termMode', ev.target.value); e.terms.setMode(ev.target.value); renderLayers(); renderInfo(); if (e.atlas) { e.atlas.renderCrumbs(); e.atlas.renderMulti(); } });
  $('set-label-scope').addEventListener('change', (ev) => { e.labels.setScope(ev.target.value); e.state.setSetting('labelScope', ev.target.value); });
  $('set-dev').addEventListener('change', () => { $('dev').hidden = !devOn(); renderDev(); syncMotion(); });
  $('tg-left').addEventListener('click', () => { $('ex-left').classList.toggle('open'); $('ex-right').classList.remove('open'); });
  $('tg-right').addEventListener('click', () => { $('ex-right').classList.toggle('open'); $('ex-left').classList.remove('open'); });

  // 검색
  $('system-select').value = SCENE_KEY;
  $('system-select').addEventListener('change', (ev) => { location.search = `?scene=${encodeURIComponent(ev.target.value)}`; });
  // 선택 구조 조작
  $('a-focus').addEventListener('click', () => e.manager.selected && e.manager.focus(e.manager.selected));
  $('a-isolate').addEventListener('click', () => e.manager.selected && e.manager.isolate(e.manager.selected));
  $('a-ghost').addEventListener('click', () => e.manager.selected && e.manager.ghostOthers(e.manager.selected));
  $('a-organ').addEventListener('click', () => e.manager.selected && e.atlas.organFocus(e.manager.selected));
  $('a-restore').addEventListener('click', () => { e.atlas.clearOrganFocus(); e.manager.restoreAll(); });
  // V3: 출처 줄은 한 줄로, 누르면 전문
  $('credits').title = '눌러서 출처 전문 보기'; $('credits').setAttribute('role', 'button'); $('credits').tabIndex = 0;
  const crT = () => $('credits').classList.toggle('full'); $('credits').addEventListener('click', crT); $('credits').addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); crT(); } });
  $('lt-allon').addEventListener('click', async () => {
    $('ex-loading').hidden = false;
    for (const l of e.manager.layersList()) if (!l.kind && l.system && !l.visible) await e.manager.setLayerVisible(l.id, true);   // 대체 표면(system 없음)은 켜지 않는다
    $('ex-loading').hidden = true; renderLayers();
  });
  $('a-near').addEventListener('click', () => {
    if (!e.manager.selected) return;
    const n = e.manager.neighbors(e.manager.selected);
    log(`주변 구조만 보기: ${n}개 (전체 복원으로 해제)`);
  });
  $('a-hide').addEventListener('click', () => {
    const id = e.manager.selected;
    if (id) e.manager.setStructureVisible(id, e.manager.isHidden(id));
  });
  $('a-opacity').addEventListener('input', (ev) => {
    const v = Number(ev.target.value);
    $('a-opacity-val').textContent = v.toFixed(2);
    if (e.manager.selected) e.manager.setStructureOpacity(e.manager.selected, v);
  });

  // Anchor
  $('an-show').addEventListener('change', (ev) => { e.anchors.setVisible(ev.target.checked); renderAnchors(); });
  $('an-place').addEventListener('change', (ev) => {
    if (ev.target.checked && !$('an-show').checked) { $('an-show').checked = true; e.anchors.setVisible(true); }
    e.anchors.setPlaceMode(ev.target.checked);
    e.selection.setEnabled(!ev.target.checked);
  });
  $('an-ko').addEventListener('change', (ev) => e.anchors.update(e.anchors.selectedId, { name_ko: ev.target.value }));
  $('an-en').addEventListener('change', (ev) => e.anchors.update(e.anchors.selectedId, { name_en: ev.target.value }));
  document.querySelectorAll('[data-an]').forEach((input) => input.addEventListener('change', () => {
    const space = input.dataset.an;
    const vals = [...document.querySelectorAll(`[data-an="${space}"]`)].map((i) => Number(i.value));
    e.anchors.setPosition(e.anchors.selectedId, vals, space === 'scene' ? 'scene' : 'local');
  }));
  $('an-link').addEventListener('click', () => {
    const sid = e.manager.selected;
    const oid = sid ? e.anatomy.objectIdsOf(sid)[0] : null;
    if (!oid || !e.anchors.selectedId) return;
    const entry = e.registry.get(oid);
    e.anchors.setObject(e.anchors.selectedId, { asset_id: entry.sourceAssetId, node: entry.displayName });
    e.anchors.update(e.anchors.selectedId, { anatomical_id: sid });
    log(`Anchor 연결 변경: ${e.anchors.selectedId} → ${sid}`);
  });
  $('an-del').addEventListener('click', () => e.anchors.selectedId && e.anchors.remove(e.anchors.selectedId));
  $('an-export').addEventListener('click', () => {
    const blob = new Blob([e.anchors.exportJson()], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'anchors.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    log(`Anchor ${e.anchors.list().length}개 내보냄`);
  });
  $('an-import').addEventListener('change', async (ev) => {
    const file = ev.target.files[0];
    ev.target.value = '';
    if (!file) return;
    try {
      const res = e.anchors.load(JSON.parse(await file.text()));
      if (!res.ok) log(`Anchor 불러오기 실패: ${res.errors.join(' / ')}`, 'error');
      else log(`Anchor ${res.anchors.length}개 불러옴${res.errors.length ? ` · 건너뜀 ${res.errors.length}: ${res.errors.join(' / ')}` : ''}`, res.errors.length ? 'warn' : '');
    } catch (err) {
      log(`Anchor JSON 오류: ${err.message}`, 'error');
    }
  });

  // Python
  $('py-test').addEventListener('click', async () => {
    await sendSnapshot(e);
    e.bridge.run('scene_commands.build', [
      { action: 'highlight', target: 'cv.left_ventricle', value: true },
      { action: 'camera_focus', target: 'cv.left_ventricle' },
    ]);
  });
  $('py-clear').addEventListener('click', () => e.bridge.run('scene_commands.build', [{ action: 'highlight', target: 'cv.left_ventricle', value: false }]));
  $('py-motion').addEventListener('click', async () => {
    const a = e.kit.actors.list()[0];
    if (!a || !a.path_id) { log('개발자 모드에서 이동 데이터가 불러와져야 합니다', 'warn'); return; }
    const cp = e.kit.paths.checkpoints(a.path_id).find((c) => c.stop_on_arrival);
    if (!cp) { log('정지 Checkpoint가 없습니다', 'warn'); return; }
    await sendSnapshot(e);
    e.bridge.run('scene_commands.route_demo', a.actor_id, a.path_id, cp.checkpoint_id);
  });

  window.addEventListener('keydown', (ev) => {
    if (ev.isComposing || ev.keyCode === 229) return;        // 한글 조합 중
    if (/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) return;
    if (e.quiz && e.quiz.active) return;
    if (ev.key === 'Escape') { if (e.atlas && e.atlas.tool) e.atlas.openPanel(null); else e.manager.select(null); }
    if ((ev.key === 'f' || ev.key === 'F') && e.manager.selected) e.manager.focus(e.manager.selected);
  });
}

function renderCameraBar(def) {
  const views = $('views');
  views.innerHTML = '';
  for (const v of def.views) views.appendChild(btn(v.name_ko, () => E.manager.view(v.id)));
  const dirs = $('dirs');
  dirs.innerHTML = '';
  for (const d of def.directions) {
    const b = btn(d.name_ko.replace('해부학적 ', '해부학 '), () => E.manager.direction(d.id));
    if (d.note) b.title = d.note;
    dirs.appendChild(b);
  }
}

function btn(label, onClick, cls = '') {
  const b = document.createElement('button');
  b.type = 'button';
  b.textContent = label;
  if (cls) b.className = cls;
  b.addEventListener('click', onClick);
  return b;
}

function openRight() {
  if (window.matchMedia('(max-width: 900px)').matches) { $('ex-right').classList.add('open'); $('ex-left').classList.remove('open'); }
}

function renderLayers() {
  if (!E) return;
  const box = $('layers');
  const open = new Set([...box.querySelectorAll('details[open]')].map((d) => d.dataset.layer));
  box.innerHTML = '';
  for (const l of E.manager.layersList()) {
    const wrap = document.createElement('details');
    wrap.className = 'layer';
    wrap.dataset.layer = l.id;
    const lazy = E.manager.scene.ui && E.manager.scene.ui.tree === 'lazy';
    if (open.has(l.id) || (!lazy && open.size === 0 && ['heart', 'valves'].includes(l.id))) wrap.open = true;
    const head = document.createElement('summary');
    head.className = 'layer-head';
    const cb = document.createElement('input');
    cb.type = 'checkbox';
    cb.checked = l.visible;
    cb.setAttribute('aria-label', `${l.name_ko} 표시`);
    cb.addEventListener('click', (ev) => ev.stopPropagation());
    cb.addEventListener('change', async () => {
      if (l.kind === 'overlay') {
        const st = E.manager.layerState(l.id);
        st.visible = cb.checked;
        if (l.id === 'labels') E.labels.setVisible(cb.checked);
        if (l.id === 'anchors') { E.anchors.setVisible(cb.checked); $('an-show').checked = cb.checked; renderAnchors(); }
        return;
      }
      $('ex-loading').hidden = false;
      await E.manager.setLayerVisible(l.id, cb.checked);
      $('ex-loading').hidden = true;
    });
    const name = document.createElement('span');
    name.className = 'name';
    // V3: 괄호 설명은 둘째 줄(작게)
    const nm = /^(.*?)\s*\((.*)\)$/.exec(l.name_ko);
    if (nm) { name.textContent = nm[1]; const sm = document.createElement('small'); sm.textContent = nm[2]; name.appendChild(sm); } else name.textContent = l.name_ko;
    head.append(cb, name);
    if (!l.kind) {
      const op = document.createElement('input');
      op.type = 'range'; op.min = '0.05'; op.max = '1'; op.step = '0.05'; op.value = String(l.opacity);
      op.setAttribute('aria-label', `${l.name_ko} 투명도`);
      op.addEventListener('click', (ev) => ev.stopPropagation());
      op.addEventListener('input', () => E.manager.setLayerOpacity(l.id, Number(op.value)));
      head.appendChild(op);
      if (lazy) {
        // STEP 05-B: 계통 단독 표시 (같은 계통의 레이어를 함께: 예) 심장 + 혈관)
        const solo = btn('단독', async (ev) => {
          ev.preventDefault();
          ev.stopPropagation();
          $('ex-loading').hidden = false;
          const ids = l.system ? E.manager.layersList().filter((x) => x.system === l.system).map((x) => x.id) : [l.id];
          await E.manager.soloLayers(ids);
          $('ex-loading').hidden = true;
          log(`단독 표시: ${ids.join(', ')}`);
        }, 'solo');
        solo.title = l.system ? '이 계통만 보기 (같은 계통의 레이어 포함)' : '이 레이어만 보기';
        head.appendChild(solo);
        if (l.structures) {
          const n = document.createElement('span');
          n.className = 'count';
          n.textContent = l.structures;
          head.appendChild(n);
        }
      }
    }
    wrap.appendChild(head);
    if (!l.kind) {
      if (!lazy) wrap.appendChild(structureTree(l));
      else {
        const fill = () => { if (wrap.open && !wrap.dataset.filled) { wrap.dataset.filled = '1'; wrap.appendChild(structureTree(l, true)); } };
        wrap.addEventListener('toggle', fill);
        fill();
      }
    }
    box.appendChild(wrap);
  }
  // V3: 'N개 계통 · M개 켜짐'
  const ls = E.manager.layersList().filter((x) => !x.kind);
  const cnt = $('lt-count'); if (cnt) cnt.textContent = `${ls.length}개 계통 · ${ls.filter((x) => x.visible).length}개 켜짐`;
  markActive();
}

// 구조 목록. STEP 05-B: lazy=true면 하위 목록을 펼칠 때만 만든다(구조 수천 개), 루트가 많으면 영역 폴더로 나눈다
const openNodes = new Set();
function structureTree(layer, lazy = false) {
  const inLayer = E.anatomy.list().filter((s) => groupsOf(s).some((g) => layer.groups.includes(g)));
  const ids = new Set(inLayer.map((s) => s.anatomical_id));
  const ul = document.createElement('ul');
  const kidsOf = (s) => s.children.map((c) => E.anatomy.get(c)).filter((c) => c && ids.has(c.anatomical_id));
  const row = (s) => {
    const r = document.createElement('div');
    r.className = 's-row';
    r.dataset.id = s.anatomical_id;
    const status = E.anatomy.status(s.anatomical_id);
    const hiddenNow = E.manager.isHidden(s.anatomical_id);
    if (hiddenNow) r.classList.add('off');
    const eye = btn(hiddenNow ? '○' : '●', (ev) => { ev.preventDefault(); E.manager.setStructureVisible(s.anatomical_id, hiddenNow); }, 'eye');
    eye.title = hiddenNow ? '보이기' : '숨기기';
    eye.disabled = status === 'MISSING';
    const nm = btn(s.name_ko + (s.name_pending ? ' †' : ''), async (ev) => {
      ev.preventDefault();
      if (E.quiz && E.quiz.active) { pickStructure(s.anatomical_id); return; }
      if (E.manager.multiMode || ev.ctrlKey || ev.metaKey) { if (status !== 'MISSING') E.manager.toggleMulti(s.anatomical_id); return; }
      E.manager.select(s.anatomical_id);
      if (status !== 'MISSING') await E.manager.focus(s.anatomical_id);
    }, 'nm');
    nm.title = `${s.name_en} · ${s.anatomical_id}`;
    if (E.manager.multiMode) {
      const ck = document.createElement('input');
      ck.type = 'checkbox'; ck.className = 'ms'; ck.checked = E.manager.isMulti(s.anatomical_id); ck.disabled = status === 'MISSING';
      ck.setAttribute('aria-label', `${s.name_ko} 다중 선택`);
      ck.addEventListener('click', (ev) => ev.stopPropagation());
      ck.addEventListener('change', () => { if (ck.checked !== E.manager.isMulti(s.anatomical_id)) E.manager.toggleMulti(s.anatomical_id); });
      r.append(ck);
    }
    r.append(eye, nm);
    if (s.kind === 'group' && s.leaf_count) {
      const c = document.createElement('span');
      c.className = 'count';
      c.textContent = s.leaf_count;
      r.appendChild(c);
    }
    if (status !== 'AVAILABLE' && !(lazy && status === 'NOT_LOADED')) {
      const b = document.createElement('span');
      b.className = `badge ${status}`;
      b.textContent = STATUS_KO[status] || status;
      r.appendChild(b);
    }
    return r;
  };
  // STEP 05-E: 관계가 순환해도 하위 목록을 끝없이 만들지 않는다(조상에 이미 있으면 멈춤)
  const add = (parentUl, s, path = []) => {
    const li = document.createElement('li');
    const here = [...path, s.anatomical_id];
    const kids = kidsOf(s).filter((k) => !here.includes(k.anatomical_id));
    if (!lazy || !kids.length) {
      li.appendChild(row(s));
      if (kids.length) {
        const sub = document.createElement('ul');
        kids.forEach((k) => add(sub, k, here));
        li.appendChild(sub);
      }
    } else {
      const d = document.createElement('details');
      d.className = 'node';
      const sum = document.createElement('summary');
      sum.appendChild(row(s));
      d.appendChild(sum);
      const fill = () => {
        if (d.open) openNodes.add(s.anatomical_id); else openNodes.delete(s.anatomical_id);
        if (!d.open || d.dataset.filled) return;
        d.dataset.filled = '1';
        const sub = document.createElement('ul');
        kids.forEach((k) => add(sub, k, here));
        d.appendChild(sub);
      };
      d.addEventListener('toggle', fill);
      if (openNodes.has(s.anatomical_id)) { d.open = true; fill(); }
      li.appendChild(d);
    }
    parentUl.appendChild(li);
  };
  const roots = inLayer.filter((s) => !s.parent_id || !ids.has(s.parent_id))
    .sort((a, b) => (b.kind === 'group') - (a.kind === 'group') || String(a.name_ko).localeCompare(String(b.name_ko), 'ko'));
  const folders = lazy && E.manager.scene.ui && E.manager.scene.ui.region_folders && roots.length > 30;
  if (!folders) { for (const s of roots) add(ul, s); return ul; }
  const byRegion = new Map();
  for (const s of roots) {
    const k = s.region || 'whole';
    if (!byRegion.has(k)) byRegion.set(k, []);
    byRegion.get(k).push(s);
  }
  for (const k of ['head_neck', 'thorax', 'abdomen', 'pelvis', 'upper_limb', 'lower_limb', 'whole']) {
    const list = byRegion.get(k);
    if (!list) continue;
    const li = document.createElement('li');
    const d = document.createElement('details');
    d.className = 'folder';
    const sum = document.createElement('summary');
    sum.textContent = `${REGION_KO[k] || k} (${list.length})`;
    d.appendChild(sum);
    const key = `${layer.id}:${k}`;
    const fill = () => {
      if (d.open) openNodes.add(key); else openNodes.delete(key);
      if (!d.open || d.dataset.filled) return;
      d.dataset.filled = '1';
      const sub = document.createElement('ul');
      list.forEach((s) => add(sub, s));
      d.appendChild(sub);
    };
    d.addEventListener('toggle', fill);
    if (openNodes.has(key)) { d.open = true; fill(); }
    li.appendChild(d);
    ul.appendChild(li);
  }
  return ul;
}

function markActive() {
  const sel = E && E.manager.selected;
  document.querySelectorAll('.s-row').forEach((r) => r.classList.toggle('active', r.dataset.id === sel));
  // V3: 선택 구조가 속한 계통 행을 옅게 강조
  const s = sel && E.anatomy.get(sel); const lg = new Set((s && (s.layer_groups || [s.layer])) || []);
  document.querySelectorAll('#layers details.layer').forEach((d) => d.classList.toggle('cur', lg.has(d.dataset.layer)));
}

function renderInfo() {
  if (!E) return;
  const id = E.manager.selected;
  const box = $('info');
  $('info-actions').hidden = !id;
  if (!id) {
    box.innerHTML = (E.atlas && E.atlas.compareHtml()) || '<p class="empty">3D 화면이나 목록에서 구조를 선택하세요.</p>';
    if (devOn()) renderDev();
    return;
  }
  const status = E.anatomy.status(id);
  if (E.infoPanel) E.infoPanel.render(box, id);
  $('a-hide').textContent = E.manager.isHidden(id) ? '보이기' : '숨기기';
  const op = E.manager.opacityOf(id);
  $('a-opacity').value = String(op);
  $('a-opacity-val').textContent = op.toFixed(2);
  const missing = status === 'MISSING';
  for (const b of ['a-focus', 'a-isolate', 'a-ghost', 'a-hide', 'a-near', 'a-organ']) $(b).disabled = missing;
  if (devOn()) renderDev();
}

function renderDev() {
  if (!E || !devOn()) return;
  const st = statsOf();
  const mem = E.viewport.renderer.info.memory;
  const id = E.manager.selected;
  const kv = [
    ['FPS', String(st.fps ?? '-')],
    ['그리기', `draw ${st.calls ?? '-'} · 삼각형 ${(st.triangles ?? 0).toLocaleString()}`],
    ['GPU', `geometry ${mem.geometries} · texture ${mem.textures} · pixelRatio ${E.viewport.renderer.getPixelRatio()}`],
    ['레지스트리', `${E.registry.size}개 · 추적 ${JSON.stringify(E.tracker.stats())}`],
  ];
  if (id) {
    const s = E.anatomy.get(id);
    const box = E.anatomy.worldBox(id);
    const r = (v) => v.toArray().map((n) => n.toFixed(3)).join(', ');
    kv.push(['구조 ID', id], ['객체 ID', E.anatomy.objectIdsOf(id).join(' ') || '(없음)'],
      ['삼각형', s.triangle_count.toLocaleString()], ['검증', s.verification_status]);
    if (!box.isEmpty()) kv.push(['BBox min', r(box.min)], ['BBox max', r(box.max)]);
  }
  const dl = $('dev-kv');
  dl.innerHTML = '';
  for (const [k, v] of kv) {
    const dt = document.createElement('dt'); dt.textContent = k;
    const dd = document.createElement('dd'); dd.textContent = v;
    dl.append(dt, dd);
  }
}

function renderAnchors() {
  if (!E) return;
  const ul = $('an-list');
  ul.innerHTML = '';
  for (const a of E.anchors.list()) {
    const li = document.createElement('li');
    const b = btn('', () => { if (!E.anchors.visible) { $('an-show').checked = true; E.anchors.setVisible(true); } E.anchors.select(a.anchor_id); });
    b.className = a.anchor_id === E.anchors.selectedId ? 'active' : '';
    b.innerHTML = `<span>${a.name_ko}</span><span class="muted">${a.anchor_id}</span>`;
    li.appendChild(b);
    ul.appendChild(li);
  }
  renderAnchorEdit();
}

function renderAnchorEdit() {
  const a = E.anchors.selectedId ? E.anchors.get(E.anchors.selectedId) : null;
  $('an-edit').hidden = !a;
  if (!a) return;
  $('an-id').textContent = a.anchor_id;
  if (document.activeElement !== $('an-ko')) $('an-ko').value = a.name_ko;
  if (document.activeElement !== $('an-en')) $('an-en').value = a.name_en;
  const s = a.anatomical_id ? E.anatomy.get(a.anatomical_id) : null;
  $('an-struct').textContent = `${s ? s.name_ko : '(구조 없음)'} · ${a.object_id || a.coordinate_space}`;
  $('an-status').textContent = a.verification_status;
  const w = E.anchors.worldOf(a.anchor_id);
  const set = (space, vals) => document.querySelectorAll(`[data-an="${space}"]`).forEach((input, i) => {
    if (document.activeElement !== input) input.value = vals ? vals[i].toFixed(4) : '';
  });
  set('local', a.position);
  set('scene', w ? w.toArray() : null);
}
