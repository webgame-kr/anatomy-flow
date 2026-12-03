// Play 화면용 엔진 조립 (STEP 03-D)
// STEP 02 엔진 + STEP 03-B 해부학 레이어 + STEP 03-C 이동 엔진을 그대로 조립한다. 새 렌더링 루프를 만들지 않는다.
// 장면 종류
//   anatomy: 해부학 scene.json (Anatomy Manager, 라벨, Anchor, 경로·Actor)
//   sandbox: content/sandbox/scenes.json의 시험 장면(교육용 개념 장면)

import * as THREE from 'three';
import { checkWebGL, createViewport } from '../engine/viewport.js';
import { createSceneStatus, createFrameHold, inspectFrame } from '../engine/scene-status.js';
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
import { createAnatomyRegistry } from '../anatomy/anatomy-registry.js';
import { createAnatomyManager } from '../anatomy/anatomy-manager.js';
import { createAnatomyLabels } from '../anatomy/anatomy-labels.js';
import { createAnchorManager } from '../anatomy/anchor-manager.js';
import { createMotionKit } from '../motion/motion-kit.js';
import { createBodyPulse } from './body-pulse.js';
import { createTerminology } from '../anatomy/terminology.js';
import { createScaleManager } from '../scale/scale-manager.js';
import { createMicroScene } from '../scale/micro-scene.js';
import { createAnimationKit } from '../animation/animation-kit.js';
import { createSignalManager } from '../physiology/signal-manager.js';
import { createParticleEngine } from '../particles/particle-engine.js';
import { createVisualKit } from '../visual/visual-kit.js';
import { createBodyStage } from './body-stage.js';
import { createCameraDirector } from './camera-director.js';
import { createQualityManager } from '../engine/quality-manager.js';
import { createPerformanceMonitor } from '../engine/performance-monitor.js';

export { checkWebGL };
export const DEFAULT_WALL_OPACITY = 0.55;
const WALL_LAYERS = ['heart', 'heart_internal', 'arteries', 'veins'];

export function createPlayEngine({ container, labelContainer, log, onStats = () => {}, onPythonStatus = () => {} }) {
  const e = { kind: null, stats: { fps: 0 }, tickers: [] };
  e.status = createSceneStatus({ log });
  e.viewport = createViewport(container, {
    onFrame: (dt) => {
      e.objects.tick(dt);
      e.visual.tick(dt);
      e.anim.tick(dt);         // STEP 04-B: 애니메이션 (경로 갱신·이동보다 먼저)
      e.kit.tick(dt);
      e.particles.update(dt);  // STEP 04-D: 배경 입자 (학습 상태와 무관한 장식, Python 호출 없음)
      e.camera.tick(dt);
      if (e.manager) e.manager.tick();
      if (e.anchors) e.anchors.tick();
      if (e.labels) e.labels.update();
      for (const m of e.micro) m.tick(dt, camera);
      viewTick(dt);
      e.pulse.tick(dt);        // STEP 06-C: 실제 신경·혈관 위의 신호 빛(장식)
      e.director.tick(dt);     // STEP 06-B: 전신 무대·구조 가시성
      for (const f of e.tickers) f(dt, camera);   // STEP 08-R: 기전 무대 등 화면 쪽 추가 갱신(같은 루프)
      conceptLabelsTick();
    },
    onStats: (s) => { e.stats = s; onStats(s); },
    onFrameTime: (interval, work, info) => { if (e.quality) e.quality.feed(interval, work); if (e.perf) e.perf.frame(interval, work, info); },
    onContextLost: () => { log('그래픽 컨텍스트를 잃었습니다.', 'error'); e.status.warn(e.scale && e.scale.current || 'play', 'WEBGL_LOST', '컨텍스트 잃음'); if (e.onGraphics) e.onGraphics('lost'); },
    onContextRestored: () => { log('그래픽 컨텍스트를 되찾았습니다.'); e.status.warn(e.scale && e.scale.current || 'play', 'WEBGL_LOST', '복구됨'); if (e.onGraphics) e.onGraphics('restored'); },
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
  // STEP 05-G: GLB에 든 클립(근절 수축 등)을 애니메이션 엔진에 등록하려고 기억한다
  e.modelClips = new Map();
  { const lu = e.loader.loadUrl; e.loader.loadUrl = async (url, label) => { const r = await lu(url, label); if (r.animations && r.animations.length) e.modelClips.set(label, r.animations); return r; }; }
  e.scenes = createSceneManager({
    viewport: e.viewport, registry: e.registry, tracker: e.tracker, objects: e.objects, materials: e.materials,
    selection: e.selection, clipping: e.clipping, camera: e.camera, loader: e.loader, log,
  });
  e.anatomy = createAnatomyRegistry({ registry: e.registry });
  e.anchors = createAnchorManager({ scene, camera, renderer, controls, registry: e.registry, anatomy: e.anatomy, log });
  e.kit = createMotionKit({ scene, registry: e.registry, tracker: e.tracker, materials: e.materials, camera: e.camera, anchors: e.anchors, log });
  e.kit.paths.setShowPaths(false);
  // STEP 04-A 다중 스케일: 전환 때 덮는 막(페이드)과 스케일 관리자
  const fadeEl = document.createElement('div');
  fadeEl.className = 'scale-fade';
  container.appendChild(fadeEl);
  e.micro = [];
  e.scale = createScaleManager({
    camera: e.camera, actors: e.kit.actors, motion: e.kit.motion, paths: e.kit.paths, overlay: fadeEl, log,
    hooks: { fade: (on, ms) => e.veil(on, ms), beforeFade: (cmd, spec) => e.director.beforeScale(cmd, spec), entered: (spec, box, dir) => e.director.scaleEntered(spec, box, dir),
      onChanged: (id, spec) => { e.checkFrame(900); if (e.labels) e.labels.setVisible(spec.level === 'ORGAN' && e.userLabels !== false); } },
  });
  // STEP 04-B: 애니메이션·타임라인·구조 상태. 실제 모델 대상(anatomical_id)은 Anatomy Manager로 풀어 준다
  const resolveAny = (t) => (e.registry.has(t) ? [t] : (e.manager ? e.manager.resolveTargets(t) : []));
  e.anim = createAnimationKit({ scene, registry: e.registry, tracker: e.tracker, materials: e.materials, resolve: resolveAny, log });
  e.kit.paths.setVertexResolver((mesh, i) => e.anim.morph.deformedVertex(mesh, i));
  // STEP 04-C: 생리 신호 표시 (신경 신호·호르몬 Actor). 생리 상태는 Python이 정하고 여기서는 보여 주기만 한다
  e.signals = createSignalManager({ kit: e.kit, materials: e.materials, registry: e.registry, log });
  e.pulse = createBodyPulse({ scene, idsOf: (s) => (e.manager ? e.manager.resolveTargets(s) : []), meshesOf: (id) => e.registry.meshesOf(id) });
  // STEP 04-D: 배경 입자 엔진. Hero Actor(rbc_01)와 분리되어 있고, 입자 수·품질은 학습 판정에 영향을 주지 않는다
  e.particles = createParticleEngine({ scene, paths: e.kit.paths, registry: e.registry, tracker: e.tracker, log });
  e.quality = createQualityManager();
  e.particles.setQualityHook((m) => e.quality.setMode(m));
  let decorativeOff = false;      // 애니메이션 줄이기: 장식용 배경 입자를 끈다
  function applyQuality(q) {
    e.viewport.setPixelRatioCap(q.pixelRatio);
    if (e.visual.ready) e.visual.applyQuality(q.level);
    // 품질은 개수만 줄이고(Low 25%), 배경 입자를 완전히 끄는 것은 '애니메이션 줄이기'만 한다
    e.particles.setQuality({ density: decorativeOff ? 0 : q.particleDensity * (e.director && e.director.active && !e.director.off ? 0.24 : 1), maxParticles: q.maxParticles });
  }
  e.quality.onChange((q) => applyQuality(q));
  applyQuality(e.quality.settings());
  e.refreshQuality = () => applyQuality(e.quality.settings());
  e.setDecorativeParticles = (on) => { decorativeOff = !on; applyQuality(e.quality.settings()); };
  // 개발용 성능 정보 (?perf=1일 때만 만든다)
  if (new URLSearchParams(location.search).get('perf') === '1') e.perf = createPerformanceMonitor({ renderer, scene, providers: { '입자': () => e.particles.stats().active } });
  e.runner = createCommandRunner(e.objects, {
    registry: e.registry, materials: e.materials, camera: e.camera, scenes: e.scenes, onLog: log,
    resolve: (t) => (e.manager ? e.manager.resolveTargets(t) : []), focusMany: (ids) => (e.manager ? e.manager.focusObjects(ids) : null),
    motion: e.kit.commands,
    scale: e.scale.commands,
    animation: e.anim.commands,
    physiology: e.signals,
    particles: e.particles,
  });
  e.anim.setRunner(e.runner);
  // STEP 06-B: 전신 무대 + Camera Director
  const cineFade = document.createElement('div');
  cineFade.className = 'scale-fade cine-fade';
  container.appendChild(cineFade);
  // 장면을 바꾸는 동안: 직전 그림을 덮어 두고(있으면), 새 장면이 그려지면 걷는다. 처음 시작할 때만 어두운 막을 쓴다
  const hold = createFrameHold({ container, renderer, render: () => e.viewport.renderNow() });
  e.hold = hold;
  e.veil = (on, ms, black = false) => {
    const wait = new Promise((r) => setTimeout(r, on && !black ? Math.min(ms, 60) : ms));
    if (on) { container.classList.add('holding'); if (black || !hold.hold()) { cineFade.style.transitionDuration = `${ms}ms`; cineFade.classList.add('on'); } } else { container.classList.remove('holding'); cineFade.style.transitionDuration = `${ms}ms`; cineFade.classList.remove('on'); hold.release(Math.max(120, ms)); }
    return wait;
  };
  // 바뀐 장면이 실제로 보이는지 본다. 카메라가 벗어났으면 한 번 다시 맞추고(사용자가 돌리는 중이면 기록만) 남긴다
  let checkTimer = null;
  e.checkFrame = (delay = 700) => {
    clearTimeout(checkTimer);
    checkTimer = setTimeout(() => {
      const sp = e.scale.currentSpec; const inOrgan = e.scale.current === organSceneId; const d = e.director;
      const m = d && (d.shownModel || d.bodyDetail); let name = e.scale.current; let objs = null; let box = null;
      if (!inOrgan && sp) box = sp.bounds();
      else if (m && e.anatomy.has(m)) { name = m; objs = e.anatomy.get(m).asset_ids.filter((a) => e.registry.has(a)).map((a) => e.registry.get(a).object3D); }
      else if (d && d.bodyDetail && e.sceneInfo && e.sceneInfo.def.body_details && e.sceneInfo.def.body_details[d.bodyDetail]) { name = d.bodyDetail; const a = e.sceneInfo.def.body_details[name].asset_id; objs = e.registry.has(a) ? [e.registry.get(a).object3D] : []; }
      else return;
      const all = objs || e.registry.roots().map((id) => e.registry.get(id).object3D);
      const r = inspectFrame({ camera, objects: all, box });
      if (!r.code) { e.status.done(e.status.begin(name, 'swap'), { stage: 'frame', detail: `mesh ${r.meshes} · 높이 ${r.height}%` }); return; }
      e.status.warn(name, r.code, `mesh ${r.meshes} · 높이 ${r.height}%`);
      if (d && d.userTook) return;
      if (r.code === 'MESH_HIDDEN' && objs) for (const o of objs) o.visible = true;
      const b = box && !box.isEmpty() ? box : (() => { const x = new THREE.Box3(); for (const o of all) x.expandByObject(o); return x; })();
      if (!b.isEmpty()) e.camera.flyToBox(b, { direction: new THREE.Vector3(0.22, 0.2, 1).normalize(), duration: 400 });
    }, delay);
  };
  e.stage = createBodyStage({ scene, loader: e.loader, log });
  e.materials.setHighlightStyle('event', '#ffd98a', 0.14);      // 연출 화면에서는 강조를 부드럽게
  e.director = createCameraDirector({ engine: e, stage: e.stage, log, ui: { fade: (on, ms, black) => { e.veil(on, ms, black); }, swapped: () => e.checkFrame() } });
  e.client = createPythonClient({ onStatus: onPythonStatus });
  // STEP 05-G 학습 장면: 카메라가 입자를 따라 모형 안으로 들어가지 않게, 지금 모형 전체를 앞에서 보여 준다. 입자는 벽 뒤에서도 보이게 그린다
  { const sf = e.camera.startFollow; e.camera.startFollow = (...a) => (e.flow ? false : sf(...a)); }
  e.focusFlow = (structureId, duration = 900) => {
    const s = e.manager && structureId ? e.anatomy.get(structureId) : null;
    const root = s && s.asset_ids && e.registry.has(s.asset_ids[0]) ? e.registry.get(s.asset_ids[0]).object3D : null;
    if (!root) return false;
    const box = new THREE.Box3();
    const want = e.anatomy.worldBox(structureId);
    const all = new THREE.Box3().setFromObject(root);
    // 작은 구조는 모형의 60% 정도까지 가까이(모형 밖에서)
    const size = all.getSize(new THREE.Vector3()).length();
    const c = want.isEmpty() ? all.getCenter(new THREE.Vector3()) : want.getCenter(new THREE.Vector3());
    const near = !want.isEmpty() && want.getSize(new THREE.Vector3()).length() < size * 0.35;
    if (near) { box.setFromCenterAndSize(c, all.getSize(new THREE.Vector3()).multiplyScalar(0.62)); } else box.setFromCenterAndSize(all.getCenter(new THREE.Vector3()), all.getSize(new THREE.Vector3()).multiplyScalar(0.8));
    return e.camera.focusBox(box, { duration, direction: new THREE.Vector3(...((sceneInfo && sceneInfo.def && sceneInfo.def.flow_view) || [0.22, 0.18, 1])).normalize() });
  };
  function showActorThrough() {
    if (!e.flow) return;
    for (const a of e.kit.actors.list()) { const m = a.object3D; m.material = m.material.clone(); m.material.depthTest = false; m.material.transparent = true; m.renderOrder = 50; }
  }
  e.selection.onSelect(() => e.selection.select(null));   // Play 화면은 클릭 선택을 쓰지 않는다 (Hover만)

  let sceneInfo = null;
  if (new URLSearchParams(location.search).get('director') === 'off') e.director.off = true;   // 개선 전 화면 비교용

  // 개념 장면(content/micro/*.json) 불러오기: 경로는 이동 엔진에, 장면은 스케일 관리자에 등록
  async function loadMicro(url) {
    for (const m of e.micro) { e.scale.unregister(m.def.scene_id); m.destroy(); }
    e.micro = [];
    if (!url) return;
    const doc = await (await fetch(url, { cache: 'no-cache' })).json();
    for (const def of doc.scenes || []) {
      const m = createMicroScene({ scene, paths: e.kit.paths, def, labelContainer, loader: e.loader, log, getActor: () => actorObj(), showGuideLabels: () => !e.hideMicroLabels || !e.hideMicroLabels() });
      m.addPaths();
      e.micro.push(m);
      e.scale.register(def.scene_id, {
        level: def.level, conceptual: def.verification_status === 'CONCEPTUAL', title_ko: def.title_ko,
        unit_note: def.unit_note, magnification_note: def.magnification_note, notes: def.notes,
        actor_display_size: def.actor_display_size, follow: def.follow, view_direction: def.view_direction,
        enter: () => m.setVisible(true), exit: () => m.setVisible(false), bounds: () => m.bounds(),
        setReducedMotion: (on) => m.setReducedMotion(on), path_ids: [def.path.path_id],
      });
    }
  }

  // STEP 05-F: 다음 구조를 1.2초 강조(장식). 실패해도 무시
  e.flashStructure = (id) => {
    if (!e.manager) return;
    const ids = e.manager.resolveTargets(id);
    for (const o of ids) e.materials.setHighlight(o, 'event', true);
    setTimeout(() => { for (const o of ids) if (e.registry.has(o)) e.materials.setHighlight(o, 'event', false); }, 1200);
  };
  function registerOrgan(def) {
    const actor = e.kit.actors.list()[0];
    const size = actor ? actor.display_size : null;
    e.flow = !!def.flow;      // STEP 05-G: 확대 모형을 나란히 놓은 학습 장면
    e.scale.register(def.scene_id || 'organ', {
      level: 'ORGAN', conceptual: e.flow, title_ko: def.title_ko || def.name_ko || '기관 (BodyParts3D)',
      unit_note: def.unit_note || '1 장면 m = 실제 1 m (BodyParts3D 실제 크기)',
      magnification_note: def.magnification_note || 'Actor(적혈구)만 보이도록 크게 표시한다 (약 385배). 기관 모델은 실제 크기다.',
      actor_display_size: size, follow: { ...e.camera.followOptions },
      enter: () => {}, exit: () => {},
      // 도착 확대: Actor 주변 4 cm
      bounds: () => { const a = e.kit.actors.list()[0]; return a ? new THREE.Box3().setFromCenterAndSize(a.object3D.position, new THREE.Vector3(0.04, 0.04, 0.04)) : null; },
    });
    organSceneId = def.scene_id || 'organ';
  }
  let organSceneId = null;

  // ---------- 애니메이션 개념 모델 (STEP 04-B, content/animations/*.json) ----------
  // 개념 모델·애니메이션·구조 상태·타임라인을 불러오고, 그 장면을 스케일 장면(scale_scene)으로 등록한다.
  // 같은 논리 Actor(rbc_01)를 쓴다: 개념 장면으로 전환하면 그 장면 Checkpoint로 옮기고 표시 크기만 바꾼다.
  let conceptDoc = null;
  const conceptLabels = { layer: null, items: [], on: false };
  function addConceptMotion() {
    const m = conceptDoc && conceptDoc.motion;
    if (!m) return;
    for (const p of m.paths || []) if (!e.kit.paths.has(p.path_id)) e.kit.paths.create(p);
    for (const a of m.actors || []) {
      if (e.kit.actors.has(a.actor_id)) continue;
      const r = e.kit.actors.create(a);
      if (r.ok && a.path_id) e.kit.motion.setPath(a.actor_id, a.path_id);
    }
    // 신호 Actor는 신호를 보낼 때만 보인다
    e.signals.setSignalActors((m.actors || []).filter((a) => a.signal_actor).map((a) => a.actor_id));
  }
  function buildConceptLabels() {
    if (conceptLabels.layer) conceptLabels.layer.remove();
    conceptLabels.items = [];
    conceptLabels.layer = null;
    if (!conceptDoc || !conceptDoc.labels) return;
    const layer = document.createElement('div');
    layer.className = 'micro-labels';
    layer.hidden = true;
    labelContainer.appendChild(layer);
    for (const l of conceptDoc.labels) {
      const el = document.createElement('div');
      el.className = 'micro-label';
      el.textContent = l.text;
      layer.appendChild(el);
      conceptLabels.items.push({ el, pos: new THREE.Vector3(...l.position) });
    }
    conceptLabels.layer = layer;
  }
  const projV = new THREE.Vector3();
  function conceptLabelsTick() {
    if (!conceptLabels.on || !conceptLabels.layer) return;
    const w = labelContainer.clientWidth;
    const h = labelContainer.clientHeight;
    for (const it of conceptLabels.items) {
      projV.copy(it.pos).project(camera);
      const vis = projV.z < 1 && projV.z > -1;
      it.el.hidden = !vis;
      if (vis) it.el.style.transform = `translate(-50%, -50%) translate(${((projV.x + 1) / 2) * w}px, ${((1 - projV.y) / 2) * h}px)`;
    }
  }
  async function loadConcept(url) {
    if (conceptDoc && conceptDoc.scale_scene) e.scale.unregister(conceptDoc.scale_scene.scene_id);
    conceptDoc = null;
    if (!url) { e.anim.unload(); buildConceptLabels(); return; }
    const r = await e.anim.loadUrl(url);
    if (!r.ok) log(`애니메이션 데이터 오류: ${r.errors.slice(0, 3).join(' / ')}`, 'error');
    conceptDoc = e.anim.data;
    addConceptMotion();
    buildConceptLabels();
    const sc = conceptDoc.scale_scene;
    if (sc) {
      const groups = (conceptDoc.groups || []).map((g) => g.group_id);
      e.scale.register(sc.scene_id, {
        level: sc.level || 'ORGAN', conceptual: conceptDoc.verification_status === 'CONCEPTUAL', title_ko: sc.title_ko,
        unit_note: sc.unit_note, magnification_note: sc.magnification_note, actor_display_size: sc.actor_display_size, follow: sc.follow, view_direction: sc.view_direction,
        enter: () => { for (const g of groups) e.anim.builder.setVisible(g, true); conceptLabels.on = true; if (conceptLabels.layer) conceptLabels.layer.hidden = false; },
        exit: () => { for (const g of groups) e.anim.builder.setVisible(g, false); conceptLabels.on = false; if (conceptLabels.layer) conceptLabels.layer.hidden = true; },
        bounds: () => { const b = new THREE.Box3(); for (const g of groups) { const x = e.anim.builder.bounds(g); if (x) b.union(x); } if (!b.isEmpty()) b.expandByScalar(0.08); return b; },
        path_ids: ((conceptDoc.motion && conceptDoc.motion.paths) || []).map((p) => p.path_id),
      });
      for (const g of groups) e.anim.builder.setVisible(g, false);
    }
  }
  // 단계가 끝난 모습으로 즉시 맞추기 (자유 관찰 종료·복구·재시작). 학습 상태(Python)는 바꾸지 않는다
  e.applyVisualState = (map) => e.anim.visual.setMany(map || {}, { instant: true });
  e.applyPhaseEnd = async (phaseKey) => {
    const ph = conceptDoc && (conceptDoc.phases || []).find((p) => p.phase_key === phaseKey);
    if (!ph) return false;
    e.anim.cancelAll('phase_restore');
    await e.applyVisualState(ph.visual_state);
    const end = ph.end_state || {};
    for (const [id, w] of Object.entries(end.morph || {})) e.anim.morph.setMany(id, w);
    for (const id of ['cc.lv', 'cc.rv']) if (e.registry.has(id)) e.materials.setColor(id, (end.tint || {})[id] || null);
    for (const [aid, cp] of Object.entries(end.actors || {})) if (e.kit.actors.has(aid)) e.kit.motion.placeAtCheckpoint(aid, cp);
    e.anim.timeline.setPhase(ph.phase);
    return true;
  };
  e.conceptPhases = () => (conceptDoc && conceptDoc.phases) || [];
  e.conceptSceneId = () => (conceptDoc && conceptDoc.scale_scene ? conceptDoc.scale_scene.scene_id : null);
  e.organSceneId = () => organSceneId;

  async function loadAnatomy(url, { micro = null, animations = null, start_scale = null } = {}) {
    e.kind = 'anatomy';
    e.pulse.cancelAll();
    const st = e.status.begin(url.replace(/^content\/|\.json$/g, ''), 'load');
    if (!e.manager) {
      e.manager = createAnatomyManager({
        scene, registry: e.registry, anatomy: e.anatomy, scenes: e.scenes, loader: e.loader, materials: e.materials,
        camera: e.camera, clipping: e.clipping, selection: e.selection, log,
      });
      e.labels = createAnatomyLabels({ container: labelContainer, camera, anatomy: e.anatomy });
    }
    // STEP 05-F: 조직 재질·조명(실패해도 기본 재질로 학습은 계속)
    if (!e.visual.ready) { try { if (await e.visual.install()) applyQuality(e.quality.settings()); } catch (err) { log(`시각 시스템을 쓰지 못합니다: ${err.message}`, 'warn'); } }
    const def = await e.manager.loadScene(url);
    const anchors = await (await fetch(def.anchors, { cache: 'no-cache' })).json();
    e.anchors.load(anchors);
    e.anchors.setVisible(false);
    const ms = await e.manager.start();
    e.status.stage(st, 'parse', { loaded: e.loader.stats.done, total: e.loader.stats.want });
    // STEP 07-B: 모형을 못 불러오면 한 번 더 받아 보고, 그래도 안 되면 멈춘다(빈 화면이나 다른 모형으로 학습하지 않는다)
    if (e.manager.failedAssets().length) await e.manager.retryFailed();
    { const bad = e.manager.failedAssets(); if (bad.length) { const net = bad.filter((f) => f.kind === 'NETWORK').length; const err = new Error(net ? `3D 모형 ${bad.length}개를 내려받지 못했습니다. 인터넷 연결을 확인하고 다시 시도하세요.` : `3D 모형 ${bad.length}개를 읽지 못했습니다(파일 손상 또는 형식 오류). 다시 시도해도 같으면 알려 주세요.`); err.code = net ? 'DOWNLOAD' : 'PARSE'; e.status.fail(st, err, err.code); throw err; } }
    // STEP 06-C: Atlas와 같은 용어 데이터로 이름표를 보인다(정답 판정과는 무관)
    if (!e.terms) { e.terms = createTerminology(); await Promise.race([e.terms.load(), new Promise((r) => setTimeout(r, 3000))]); e.terms.setMode(e.termMode || 'both'); }
    e.terms.apply(e.anatomy);
    if (e.visual.ready) e.visual.setPreset('flow');
    e.sceneInfo = sceneInfo = { def, motion: def.motion, credits: def.credits };
    e.body = !!def.body;      // STEP 06-C: 실제 전신을 처음부터 끝까지 쓰는 장면
    e.signals.setBody(def.body_signals || null, e.pulse);
    await e.kit.loadUrl(def.motion.paths, def.motion.actors);
    registerOrgan(def);
    showActorThrough();
    await loadMicro(micro);
    sceneInfo.micro = micro;
    for (const [aid, clips] of e.modelClips) if (e.registry.has(aid)) e.anim.registerClips(aid, e.registry.get(aid).object3D, clips);
    await loadConcept(animations);
    sceneInfo.animations = animations;
    sceneInfo.start_scale = start_scale;
    e.scale.reset(organSceneId);
    await enterStartScale();
    e.kit.paths.setShowPaths(false);
    particleDocs = { anatomy: null };
    await loadParticles();
    e.labels.setMode('both');
    // 물질이 심장·혈관 안쪽을 지나므로 기본으로 반투명하게 둔다 (설정에서 바꿀 수 있음)
    viewSt.heartBox = null;
    viewSt.applied = null;
    e.setWallOpacity(viewSt.opacity);
    applyView(wantedView());
    { const r = inspectFrame({ camera, objects: e.registry.roots().map((id) => e.registry.get(id).object3D) }); if (!r.meshes) e.status.fail(st, new Error('보이는 구조가 없음'), 'MESH_HIDDEN'); else e.status.done(st, { stage: 'mesh', detail: `mesh ${r.meshes}`, loaded: e.loader.stats.done, total: e.loader.stats.want }); }
    return ms;
  }

  // 콘텐츠가 시작 장면을 정하면(예: 심장주기 개념 모델) 그 장면으로 즉시 전환
  async function enterStartScale() {
    const sid = sceneInfo && sceneInfo.start_scale;
    if (!sid || !e.scale.has(sid)) return;
    const spec = e.scale.get(sid);
    const actor = e.kit.actors.list()[0];
    const first = ((conceptDoc && conceptDoc.motion && conceptDoc.motion.paths) || [])[0];
    const cp = first && first.checkpoints && first.checkpoints[0] ? first.checkpoints[0].checkpoint_id : null;
    if (actor) await e.scale.change({ action: 'scale_change', target: actor.actor_id, level: spec.level, scene_id: sid, checkpoint_id: cp, duration: 0 });
  }

  async function loadSandbox(catalogUrl, sceneId) {
    e.kind = 'sandbox';
    e.particles.clear();
    await loadMicro(null);
    await loadConcept(null);
    e.viewport.grid.visible = true;
    const t0 = performance.now();
    await e.scenes.loadCatalog(catalogUrl);
    const def = await e.scenes.load(sceneId, { remember: false });
    e.sceneInfo = sceneInfo = { def, motion: { paths: def.motion }, credits: def.credits || '' };
    await e.kit.loadUrl(def.motion);
    e.kit.paths.setShowPaths(true);
    return Math.round(performance.now() - t0);
  }

  // STEP 04-D: 배경 입자 데이터 (경로를 쓰므로 경로·개념 장면 뒤에 부른다). 실패해도 학습은 계속된다
  let particleDocs = { anatomy: null };
  async function loadParticles() {
    e.particles.clear();
    const url = sceneInfo && sceneInfo.motion && sceneInfo.motion.particles;
    try {
      if (url && !particleDocs.anatomy) particleDocs.anatomy = await (await fetch(url, { cache: 'no-cache' })).json();
      if (url && particleDocs.anatomy) e.particles.load(particleDocs.anatomy);
      if (conceptDoc && conceptDoc.particles) e.particles.load(conceptDoc.particles);
    } catch (err) {
      log(`배경 입자 데이터를 읽지 못했습니다 (학습에는 영향 없음): ${err.message}`, 'warn');
    }
  }

  // 시작 위치로 (Actor·경로·카메라). 모델은 다시 불러오지 않는다
  async function resetMotion() {
    e.kit.unload();
    if (e.kind === 'anatomy') {
      await e.kit.loadUrl(sceneInfo.motion.paths, sceneInfo.motion.actors);
      showActorThrough();
      for (const m of e.micro) m.addPaths();
      // 개념 모델: 형태·판막·타임라인을 처음 상태로 (데이터를 다시 적용) 뒤 경로·Actor 다시 추가
      if (conceptDoc) { const doc = conceptDoc; e.anim.apply(doc); conceptDoc = e.anim.data; addConceptMotion(); }
      e.scale.reset(organSceneId);
      if (conceptDoc && conceptDoc.scale_scene) for (const g of conceptDoc.groups || []) e.anim.builder.setVisible(g.group_id, false);
      await enterStartScale();
    } else await e.kit.loadUrl(sceneInfo.motion.paths);
    e.kit.paths.setShowPaths(e.kind === 'sandbox');
    if (e.kind === 'anatomy') await loadParticles();
    else e.particles.clear();
  }

  function structureBox(id) {
    if (!e.manager || !id || !e.anatomy.has(id)) return null;
    const box = e.anatomy.worldBox(id);
    return box.isEmpty() ? null : box;
  }

  const rawWallOpacity = (v) => { if (e.manager) for (const l of WALL_LAYERS) e.manager.setLayerOpacity(l, v); };

  // ---------- 심장 내부 보기 (STEP 04-A) ----------
  // normal: 불투명 / translucent: 사용자 투명도(기본 0.55) / ghost: 아주 옅게(0.2)
  // cutaway: 켤 때의 카메라 방향으로 심장·혈관의 앞쪽 절반을 자른다(고정)
  // dynamic: Actor와 카메라 사이를 자르는 평면이 Actor를 따라 움직인다
  // section_x: 좌우(x축) 단면 (STEP 03-D 설정)
  // auto: Actor가 심장 상자 안에 있으면 dynamic, 밖이면 translucent. 개념 장면(TISSUE)에서는 적용하지 않는다.
  // 학습 Actor는 자르지 않는다(clipping excludeTypes: actor). 모드를 바꿀 때마다 clipping.reset()으로 재질 단면을 되돌린다.
  const CLIP_STRUCTURES = ['cv.heart', 'cv.aorta', 'cv.pulmonary_trunk', 'cv.pulmonary_arteries', 'cv.superior_vena_cava', 'cv.inferior_vena_cava', 'cv.pulmonary_veins'];
  const viewSt = { mode: 'auto', applied: null, opacity: DEFAULT_WALL_OPACITY, sectionT: 0.5, acc: 0, heartBox: null };
  const tmpV = new THREE.Vector3();
  const tmpC = new THREE.Vector3();
  function clipTargets() {
    if (!e.manager) return [];
    return [...new Set(CLIP_STRUCTURES.filter((id) => e.anatomy.has(id)).flatMap((id) => e.anatomy.objectIdsOf(id)))];
  }
  function heartBox() {
    if (!viewSt.heartBox && e.manager && e.anatomy.has('cv.heart')) {
      const b = e.anatomy.worldBox('cv.heart');
      if (!b.isEmpty()) viewSt.heartBox = b.clone();
    }
    return viewSt.heartBox;
  }
  function actorObj() { const a = e.kit.actors.list()[0]; return a ? a.object3D : null; }
  function cutPlane(point) {
    const toCam = tmpV.copy(camera.position).sub(point).normalize();
    return { normal: toCam.clone().negate(), point };
  }
  function applyView(kind) {
    viewSt.applied = kind;
    e.clipping.reset();
    if (kind === 'normal') rawWallOpacity(1);
    else if (kind === 'ghost') rawWallOpacity(0.2);
    else rawWallOpacity(viewSt.opacity);
    if (kind === 'cutaway') {
      const hb = heartBox();
      if (hb) { const pl = cutPlane(hb.getCenter(new THREE.Vector3())); e.clipping.set({ enabled: true, scope: 'selected', targetIds: clipTargets(), custom: { normal: pl.normal.toArray(), point: pl.point.toArray() }, showHelper: false }); }
    } else if (kind === 'dynamic') {
      const a = actorObj();
      if (a) { const pl = dynamicPlane(a); e.clipping.set({ enabled: true, scope: 'selected', targetIds: clipTargets(), custom: { normal: pl.normal.toArray(), point: pl.point.toArray() }, showHelper: false }); }
    } else if (kind === 'section_x') {
      e.clipping.set({ enabled: true, scope: 'all', axis: 'x', t: viewSt.sectionT, flip: false, showHelper: true });
    }
  }
  function dynamicPlane(a) {
    const p = a.getWorldPosition(tmpC);
    const toCam = tmpV.copy(camera.position).sub(p);
    const dist = toCam.length();
    toCam.normalize();
    const actor = e.kit.actors.list()[0];
    const gap = Math.min(dist * 0.5, Math.max((actor ? actor.display_size : 0.003) * 2.5, 0.003));
    return { normal: toCam.clone().negate(), point: p.clone().addScaledVector(toCam, gap) };
  }
  function wantedView() {
    if (viewSt.mode !== 'auto') return viewSt.mode;
    if (e.body) return 'normal';          // 실제 전신 연출은 역할별 세기로 안을 보인다(자동 단면을 쓰지 않음)
    const sp = e.scale.currentSpec;
    if (sp && e.scale.current !== organSceneId) return 'translucent';   // 기관 모델이 아닌 장면에는 자동 단면을 쓰지 않는다
    const hb = heartBox();
    const a = actorObj();
    if (hb && a && hb.containsPoint(a.getWorldPosition(tmpC))) return 'dynamic';
    return 'translucent';
  }
  function viewTick(dt) {
    if (e.kind !== 'anatomy' || !e.manager) return;
    viewSt.acc += dt;
    if (viewSt.acc > 0.2) {          // 자동 판단은 0.2초마다 (프레임마다 재질을 바꾸지 않는다)
      viewSt.acc = 0;
      const w = wantedView();
      if (w !== viewSt.applied) applyView(w);
    }
    if (viewSt.applied === 'dynamic') { const a = actorObj(); if (a) { const pl = dynamicPlane(a); e.clipping.movePlane(pl.normal, pl.point); } }
  }
  e.setViewMode = (mode) => { viewSt.mode = mode; applyView(wantedView()); };
  e.viewState = () => ({ mode: viewSt.mode, applied: viewSt.applied, opacity: viewSt.opacity, clipped: e.clipping.appliedCount });
  e.setSectionPosition = (t) => { viewSt.sectionT = t; if (viewSt.applied === 'section_x') applyView('section_x'); };
  e.setWallOpacity = (v) => {
    viewSt.opacity = v;
    if (viewSt.applied !== 'normal' && viewSt.applied !== 'ghost') rawWallOpacity(v);
  };

  return Object.assign(e, {
    loadAnatomy,
    loadSandbox,
    resetMotion,
    // 구조 초점: 지연 로딩 레이어면 불러온다(manager.focus)
    async focusStructure(id, duration = 700) {
      if (e.flow) return e.focusFlow(id, duration);
      if (e.manager && id && e.anatomy.has(id)) {
        if (e.anatomy.objectIdsOf(id).length === 0) return e.manager.focus(id);
        const box = structureBox(id);
        return box ? e.camera.focusBox(box, { duration }) : false;
      }
      return false;
    },
    focusActor(actorId, size, duration = 700) {
      const a = e.kit.actors.get(actorId);
      if (!a) return false;
      if (e.flow) { const s = 0.9; return e.camera.focusBox(new THREE.Box3().setFromCenterAndSize(a.object3D.position, new THREE.Vector3(s, s, s)), { duration, direction: new THREE.Vector3(...((sceneInfo && sceneInfo.def && sceneInfo.def.flow_view) || [0.22, 0.18, 1])).normalize() }); }
      const s = size || Math.max(e.kit.paths.markerSize * 10, a.display_size * 6);
      const box = new THREE.Box3().setFromCenterAndSize(a.object3D.position, new THREE.Vector3(s, s, s));
      return e.camera.focusBox(box, { duration });
    },
    overview(duration = 700) {
      const sp = e.scale.currentSpec;
      // 기관 모델(BodyParts3D)이 아닌 장면: 그 장면의 범위로 (개념 장면은 ORGAN 수준이어도 여기로)
      if (sp && e.scale.current !== organSceneId) { const b = sp.bounds(); return b ? e.camera.focusBox(b, { duration, direction: sp.view_direction ? new THREE.Vector3(...sp.view_direction) : null }) : false; }
      if (e.manager) return e.manager.view('heart');
      return e.camera.overview({ duration });
    },
    // 구조 강조 (다음 위치 안내): 이전 강조는 지운다
    highlightStructures(ids) {
      if (!e.manager) return;
      for (const oid of e.registry.ids()) e.materials.setHighlight(oid, 'event', false);
      for (const id of ids || []) for (const oid of e.anatomy.objectIdsOf(id)) e.materials.setHighlight(oid, 'event', true);
    },
  });
}
