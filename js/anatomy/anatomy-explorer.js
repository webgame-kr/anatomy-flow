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
import { createAnatomySearch } from './anatomy-search.js';
import { createRegistryPanel } from './registry-panel.js';
import { loadMicroIndex, createMicroPanel, renderMicroBadge, microUrl } from './micro-panel.js';
import { createNetworkPanel } from './network-panel.js';   // STEP 05-D 연결 관계·Route Finder
import { composePaths } from './path-composer.js';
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
  fatal('이 환경에서는 3D 화면을 표시할 수 없습니다', `${gl.reason}<br>최신 Chrome, Edge, Safari, Firefox에서 하드웨어 가속을 켜고 열어 주세요.`);
} else {
  try {
    boot();
  } catch (err) {
    fatal('3D 화면을 시작하지 못했습니다', String(err.message || err));
  }
}

function boot() {
  const e = {};
  let stats = { fps: 0, calls: 0, triangles: 0 };
  e.viewport = createViewport($('viewport'), {
    onFrame: (dt) => {
      e.objects.tick(dt);
      e.kit.tick(dt);          // STEP 03-C: 경로·Actor 이동 (카메라 추적보다 먼저)
      e.camera.tick(dt);
      e.manager.tick();
      e.anchors.tick();
      e.labels.update();
    },
    onStats: (s) => { stats = s; if (devOn()) renderDev(); },
    onContextLost: () => fatal('그래픽 컨텍스트를 잃었습니다', 'GPU 메모리가 부족하거나 드라이버가 재설정되었습니다. 페이지를 새로고침하세요.'),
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
  e.objects.setMaterialController(e.materials);
  e.camera = createCameraController({ camera, controls, registry: e.registry });
  e.clipping = createClippingController({ renderer, scene, registry: e.registry, materials: e.materials });
  e.selection = createSelectionController({ renderer, camera, registry: e.registry, materials: e.materials, getClipPlanes: () => e.clipping.planes() });
  e.loader = createModelLoader({ onStatus: (state, d) => { if (state === 'error') log(`모델 오류: ${d.message}`, 'error'); } });
  e.scenes = createSceneManager({
    viewport: e.viewport, registry: e.registry, tracker: e.tracker, objects: e.objects, materials: e.materials,
    selection: e.selection, clipping: e.clipping, camera: e.camera, loader: e.loader, log,
  });
  e.anatomy = createAnatomyRegistry({ registry: e.registry });
  e.manager = createAnatomyManager({
    scene, registry: e.registry, anatomy: e.anatomy, scenes: e.scenes, loader: e.loader, materials: e.materials,
    camera: e.camera, clipping: e.clipping, selection: e.selection, log,
  });
  e.labels = createAnatomyLabels({ container: $('viewport'), camera, anatomy: e.anatomy });
  e.search = createAnatomySearch({ anatomy: e.anatomy });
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
    e.manager.select(oid ? e.anatomy.structureForObject(oid) : null);
  });
  e.selection.onHover((oid) => {
    const sid = oid ? e.anatomy.structureForObject(oid) : null;
    const s = sid ? e.anatomy.get(sid) : null;
    e.labels.setHover(sid);
    $('hover-tip').hidden = !s;
    if (s) $('hover-tip').textContent = `${s.name_ko} · ${s.name_en}`;
  });

  e.manager.onChange((kind, data) => {
    if (kind === 'select') { e.labels.setSelected(data.id); renderInfo(); markActive(); if (data.id) openRight(); }
    if (kind === 'state' || kind === 'layer' || kind === 'assets') { renderLayers(); renderInfo(); }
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
  start(e);
}

async function start(e) {
  try {
    let microIndex = null;
    try { microIndex = await loadMicroIndex(); } catch (_) { /* 없으면 미세 구조 패널 생략 */ }
    if (SCENE_KEY === 'micro') {
      const id = PARAMS.get('id');
      if (!microIndex || !microIndex.models.some((m) => m.id === id)) throw new Error(`미세 구조 목록에 없는 id: ${id}`);
      SCENE_URL = `content/anatomy/micro/scenes/${id}.json`;
    }
    const def = await e.manager.loadScene(SCENE_URL);
    $('credits').textContent = def.credits;
    $('credits').hidden = false;
    e.labels.setMajor(def.labels.major);
    e.labels.setMode(def.labels.default_mode);
    e.labels.setScope(def.labels.default_scope);
    renderCameraBar(def);
    const anchorsJson = await (await fetch(def.anchors, { cache: 'no-cache' })).json();
    e.anchors.load(anchorsJson);
    // STEP 05-B: ?layers= 가 있으면 그 레이어만 처음부터 불러온다
    const preset = (PARAMS.get('layers') || '').split(',').map((x) => x.trim()).filter((x) => def.layers.some((l) => l.id === x && !l.kind));
    if (preset.length) e.manager.presetLayers(preset);
    const ms = await e.manager.start();
    $('ex-loading').hidden = true;
    // STEP 05-C: 미세 구조 패널·배지·시작 화면 맞춤
    if (microIndex) createMicroPanel({ container: $('micro-panel'), index: microIndex, currentId: def.micro ? def.micro.id : null });
    if (def.micro && microIndex) renderMicroBadge({ container: $('micro-badge'), def, index: microIndex, from: PARAMS.get('from') });
    if (def.ui && def.ui.fit_on_start) await e.manager.view('whole');
    e.microIndex = microIndex;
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
    if (PARAMS.get('route')) {
      const [src, tgt, ent] = PARAMS.get('route').split('~');
      if (e.anatomy.get(src)) e.manager.select(src);
      const out = document.createElement('div');
      out.id = 'route-auto';
      out.className = 'net-result';
      $('info').appendChild(out);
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
    fatal('해부학 장면을 불러오지 못했습니다', String(err.message || err));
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

// ---------- UI ----------
function wireUi(e, getStats) {
  E = e;
  e.THREE = THREE;
  e.network = createNetworkPanel({ E: e, select: (id) => e.manager.select(id) });   // STEP 05-D
  statsOf = getStats;
  $('btn-whole').addEventListener('click', () => e.manager.view('whole'));
  $('btn-reset').addEventListener('click', async () => {
    e.manager.select(null);
    e.clipping.reset();
    syncClip();
    $('ex-loading').hidden = false;
    e.kit.unload();                 // 이동·이벤트 취소(session 증가), 경로 제거
    motionLoaded = false;
    const ms = await e.manager.start();
    $('ex-loading').hidden = true;
    syncMotion();
    const ov = (id) => e.manager.layerState(id).visible;
    e.labels.setVisible(ov('labels'));
    e.anchors.setVisible(ov('anchors'));
    $('an-show').checked = ov('anchors');
    renderLayers();
    log(`초기화 (${ms}ms)`);
  });
  $('btn-settings').addEventListener('click', () => {
    const s = $('settings');
    s.hidden = !s.hidden;
    $('btn-settings').setAttribute('aria-expanded', String(!s.hidden));
  });
  $('set-label-mode').addEventListener('change', (ev) => e.labels.setMode(ev.target.value));
  $('set-label-scope').addEventListener('change', (ev) => e.labels.setScope(ev.target.value));
  $('set-dev').addEventListener('change', () => { $('dev').hidden = !devOn(); renderDev(); syncMotion(); });
  $('tg-left').addEventListener('click', () => { $('ex-left').classList.toggle('open'); $('ex-right').classList.remove('open'); });
  $('tg-right').addEventListener('click', () => { $('ex-right').classList.toggle('open'); $('ex-left').classList.remove('open'); });

  // 검색
  $('system-select').value = SCENE_KEY;
  $('system-select').addEventListener('change', (ev) => { location.search = `?scene=${encodeURIComponent(ev.target.value)}`; });
  $('search').addEventListener('input', () => renderSearch());
  $('search').addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter') { const first = $('search-results').querySelector('button'); if (first) first.click(); }
  });

  // 선택 구조 조작
  $('a-focus').addEventListener('click', () => e.manager.selected && e.manager.focus(e.manager.selected));
  $('a-isolate').addEventListener('click', () => e.manager.selected && e.manager.isolate(e.manager.selected));
  $('a-ghost').addEventListener('click', () => e.manager.selected && e.manager.ghostOthers(e.manager.selected));
  $('a-restore').addEventListener('click', () => e.manager.restoreAll());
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

  // 단면
  const clip = () => {
    const res = e.manager.setClip({
      enabled: $('c-on').checked, flip: $('c-flip').checked, scope: $('c-scope').value,
      axis: document.querySelector('input[name="c-axis"]:checked').value, t: Number($('c-pos').value) / 100,
    });
    $('c-val').textContent = res.active ? `${res.position} m · ${res.meshes} Mesh` : (res.reason || '꺼짐');
  };
  for (const el of [$('c-on'), $('c-flip'), $('c-scope'), ...document.querySelectorAll('input[name="c-axis"]')]) el.addEventListener('change', clip);
  $('c-pos').addEventListener('input', clip);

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
    if (/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) return;
    if (ev.key === 'Escape') e.manager.select(null);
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

function renderSearch() {
  const ul = $('search-results');
  ul.innerHTML = '';
  const q = $('search').value;
  if (!q.trim()) return;
  const rows = E.search.search(q);
  if (rows.length === 0) { ul.innerHTML = '<li class="muted" style="padding:4px 6px">검색 결과 없음</li>'; return; }
  for (const r of rows) {
    const li = document.createElement('li');
    const b = btn('', async () => {
      if (r.status === 'MISSING') { E.manager.select(r.id); log(`${r.name_ko}: 사용 가능한 3D 모델이 없습니다`, 'warn'); return; }
      await E.manager.focus(r.id);
      E.manager.select(r.id);
    });
    b.innerHTML = `<span>${r.name_ko} <span class="en">${r.name_en}</span></span>`;
    if (r.status !== 'AVAILABLE') {
      const badge = document.createElement('span');
      badge.className = `badge ${r.status}`;
      badge.textContent = STATUS_KO[r.status] || r.status;
      b.appendChild(badge);
    }
    li.appendChild(b);
    ul.appendChild(li);
  }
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
    name.textContent = l.name_ko;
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
    const nm = btn(s.name_ko, async (ev) => {
      ev.preventDefault();
      if (status === 'MISSING') { E.manager.select(s.anatomical_id); return; }
      E.manager.select(s.anatomical_id);
      await E.manager.focus(s.anatomical_id);
    }, 'nm');
    nm.title = `${s.name_en} · ${s.anatomical_id}`;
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
  const add = (parentUl, s) => {
    const li = document.createElement('li');
    const kids = kidsOf(s);
    if (!lazy || !kids.length) {
      li.appendChild(row(s));
      if (kids.length) {
        const sub = document.createElement('ul');
        kids.forEach((k) => add(sub, k));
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
        kids.forEach((k) => add(sub, k));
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
}

function renderInfo() {
  if (!E) return;
  const id = E.manager.selected;
  const box = $('info');
  $('info-actions').hidden = !id;
  if (!id) {
    box.innerHTML = '<p class="empty">3D 화면이나 목록에서 구조를 선택하세요.</p>';
    if (devOn()) renderDev();
    return;
  }
  const s = E.anatomy.get(id);
  const status = E.anatomy.status(id);
  const parent = s.parent_id ? E.anatomy.get(s.parent_id) : null;
  box.innerHTML = '';
  const h = document.createElement('h2');
  h.textContent = s.name_ko;
  const en = document.createElement('p');
  en.className = 'en-name';
  en.textContent = s.name_en + (s.aliases.length ? ` · ${s.aliases.join(', ')}` : '');
  const dl = document.createElement('dl');
  dl.className = 'kv';
  const rows = [
    ['분류', groupsOf(s).map(layerName).join(' · ')],
    ['3D 모델', STATUS_KO[status] || status],
    ['FMA', s.fma_id || '-'],
    ['내부 구조', s.internal_structure_available ? '있음 (원본 모델)' : '없음'],
    ['구성 파일', (s.element_file_ids || []).length ? `BodyParts3D element ${s.element_file_ids.length}개` : '-'],
    // STEP 05-A: 자산마다 출처·라이선스가 다르다(Z-Anatomy는 CC BY-SA 4.0) → 구조 데이터의 값을 그대로 보여 준다
    ['출처', s.source ? (/z-anatomy/i.test(s.source) ? `Z-Anatomy (${s.license || 'CC BY-SA 4.0'})` : `BodyParts3D (${s.license && /SA/.test(s.license) ? s.license : 'CC BY 4.0'})`) : '-'],
  ];
  // STEP 05-B: Atlas 구조의 추가 정보
  if (s.kind) {
    rows[3] = ['구성', s.kind === 'group' ? `하위 구조 ${s.leaf_count || 0}개 (Registry 관계로 묶음)` : `모델 노드 ${s.objects.length}개`];
    rows[4] = ['구성 파일', (s.element_file_ids || []).length ? `BodyParts3D element ${s.element_file_ids.length}개` : (s.source || '-')];
    rows[5] = ['출처·라이선스', s.source ? `${s.source} (${s.license})` : '-'];
    rows.push(['좌우', SIDE_KO[s.laterality] || s.laterality || '-'], ['영역', REGION_KO[s.region] || '-'], ['Uberon', s.uberon_id || '-']);
    if (s.name_ko_status && s.name_ko_status !== 'REGISTRY') rows.push(['한글 이름', s.name_ko_status === 'TRANSLATION_NEEDED' ? '번역 필요 (영문 표시)' : '좌우 접두어로 만든 이름 (검토 전)']);
    rows.push(['검증', s.verification_status]);
  }
  for (const [k, v] of rows) {
    const dt = document.createElement('dt'); dt.textContent = k;
    const dd = document.createElement('dd'); dd.textContent = v;
    dl.append(dt, dd);
  }
  box.append(h, en, dl);
  // STEP 05-C: 이 구조의 미세 구조(하위 규모) 링크 — 전신 Atlas 구조 → 조직·기능 단위, 미세 장면 부품 → 세포소기관·분자
  const micro = E.microIndex ? E.microIndex.models.filter((m) => (m.parents || []).includes(`atlas:${id}`) || (m.parents || []).includes(id)
    || (m.registry_id && (m.registry_id === s.concept_id || m.registry_id === id))) : [];
  if (micro.length) {
    const box2 = document.createElement('p');
    box2.className = 'micro-links';
    box2.innerHTML = '▼ 미세 구조로 확대: ' + micro.slice(0, 8).map((m) => `<a href="${microUrl(m.id, E.manager.scene.micro ? E.manager.scene.micro.id : `atlas:${id}`)}">${m.ko}</a>`).join(' · ');
    box.appendChild(box2);
  }
  // STEP 05-D: 선택한 구조와 직접 이어진 연결 관계(공급·배액·신경 지배·흐름·교환·부착) + 경로 찾기
  if (E.network && !E.manager.scene.micro) E.network.render(box, id);
  if (s.notes) {
    const n = document.createElement('p');
    n.className = 'note';
    n.textContent = s.notes;
    box.appendChild(n);
  }
  const chips = document.createElement('div');
  chips.className = 'chips';
  if (parent) chips.appendChild(btn(`↑ ${parent.name_ko}`, () => E.manager.select(parent.anatomical_id)));
  for (const c of s.children.slice(0, 40)) {
    const k = E.anatomy.get(c);
    if (k) chips.appendChild(btn(k.name_ko, () => E.manager.select(c)));
  }
  if (s.children.length > 40) { const more = document.createElement('span'); more.className = 'muted'; more.textContent = ` 외 ${s.children.length - 40}개`; chips.appendChild(more); }
  if (chips.children.length) box.appendChild(chips);
  $('a-hide').textContent = E.manager.isHidden(id) ? '보이기' : '숨기기';
  const op = E.manager.opacityOf(id);
  $('a-opacity').value = String(op);
  $('a-opacity-val').textContent = op.toFixed(2);
  const missing = status === 'MISSING';
  for (const b of ['a-focus', 'a-isolate', 'a-ghost', 'a-hide', 'a-near']) $(b).disabled = missing;
  if (devOn()) renderDev();
}

function syncClip() {
  const s = E.clipping.state;
  $('c-on').checked = s.enabled;
  $('c-flip').checked = s.flip;
  $('c-val').textContent = '꺼짐';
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
