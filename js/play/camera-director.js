// Camera Director (STEP 06-B): 학습 단계에 맞춰 카메라·전신 무대·구조 가시성을 함께 움직인다.
// - 새 카메라를 만들지 않는다. camera-controller의 flyTo(구면 보간)·추적(side)을 부른다.
// - 설정은 content/cinema/lessons.json(데이터)에서 읽는다. 콘텐츠마다 카메라 코드를 쓰지 않는다.
// - 연출은 학습 판정과 무관하다: 모든 기다림에 상한이 있고, 실패하거나 취소돼도 학습은 그대로 진행된다.
// - 구조 역할: PRIMARY(지금 대상) · SECONDARY(직접 관련) · CONTEXT(위치 파악) · OCCLUDING(앞을 가림) · IRRELEVANT. 보이기만 바꾼다(생리 상태 아님).

import * as THREE from 'three';
import { createBodyShots } from './body-shots.js';
import { createDirectionCue } from './direction-cue.js';

const URL = 'content/cinema/lessons.json';
// 무대 세기 [고스트, 실체]. f = 집중 장기, c = 함께 볼 장기, sys = 이 학습의 묶음(혈관 등)
const PRESET = {
  body: { skin: [1, 0], skeleton: [0.55, 0], organ: [0.3, 0], sys: [0, 0.95], f: [0, 1], c: [0.3, 0.6] },
  vascular: { skin: [0.5, 0], skeleton: [0.16, 0], organ: [0.12, 0], sys: [0, 1], f: [0, 1], c: [0.3, 0.3] },
  region: { skin: [0.4, 0], skeleton: [0.3, 0], organ: [0.24, 0], sys: [0.3, 0.25], f: [0, 1], c: [0.4, 0.4] },
  organ: { skin: [0.1, 0], skeleton: [0.13, 0], organ: [0.14, 0], sys: [0.2, 0.12], f: [0, 1], c: [0.55, 0] },
  inside: { skin: [0.03, 0], skeleton: [0.04, 0], organ: [0.05, 0], sys: [0.08, 0], f: [0.1, 0], c: [0.14, 0] },
};
const FRONT = new THREE.Vector3(0.12, 0.04, 1).normalize();
const SIDE = new THREE.Vector3(0.42, 0.2, 1).normalize();
const BASE_ORGANS = ['lungs', 'liver', 'stomach', 'small_intestine', 'large_intestine', 'kidneys', 'bladder'];
const MODE_KO = { BODY_OVERVIEW: '전신', REGION_APPROACH: '접근', ORGAN_FOCUS: '장기', INTERNAL_VIEW: '내부', ACTOR_FOLLOW: '추적', PATH_FOLLOW: '경로', MULTISCALE_TRANSITION: '확대', MECHANISM_OVERVIEW: '전체 흐름', RETURN_TO_BODY: '전신으로' };

export function createCameraDirector({ engine, stage, ui = null, log = () => {} }) {
  const { camera, registry, materials } = engine;
  let data = null;
  let L = null;                 // 이 콘텐츠의 연출 설정
  let lesson = null;
  let mode = 'BODY_OVERVIEW';
  let pace = 'immersive';       // immersive | study
  let reduced = false;
  let auto = true;              // 자동 카메라(설정)
  let userTook = false;         // 사용자가 직접 돌리는 중
  let token = 0;                // 새 연출·재시작이 올린다: 이전 연출은 멈춘다
  let nextNode = null;
  let place = null;             // 지금 보는 장기 키
  let shownModel = null;
  let canName = () => true;
  let lowQuality = false;
  let prepared = null;
  const cine = new Map();       // 객체 ID → { w, t } (보이기 세기)
  const listeners = new Set();
  const emit = (kind, d = {}) => { for (const fn of listeners) fn(kind, d); };
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const alive = (t) => t === token;
  const T = (ms) => (reduced ? 0 : pace === 'study' ? ms * 0.42 : ms) / Math.max(0.5, speed);
  let speed = 1;

  function setMode(m) { if (m !== mode) { mode = m; emit('mode', { mode: m, name: MODE_KO[m] }); } }

  // 길 안내: 전신 ▸ 장기 ▸ (규모)
  function crumb(list, note = '') { emit('crumb', { list: list.filter(Boolean), note }); }
  const organName = (k) => (k && canName() ? stage.nameOf(k) : k ? '학습 부위' : '');

  // ---------- 준비 ----------
  async function load(content, { quality = 'high', config = null } = {}) {
    token += 1;
    lesson = content;
    lowQuality = quality === 'low';
    L = null;
    reset();
    try {
      if (!data) data = await (await fetch(URL, { cache: 'no-cache' })).json();
      await stage.define();
      L = config || data.lessons[content.id] || null;      // STEP 08-R: 기전 탐험은 연출 설정을 직접 넘긴다
      if (!L) { stage.show(false); return false; }
      stage.setExcludeAorta(L.kind !== 'models');      // 심혈관 장면에는 실제 대동맥·대정맥이 있다(겹쳐 그리지 않음)
      const need = new Set(['skin', ...(L.system || [])]);
      const want = new Set([L.start]);
      for (const n of Object.values(L.nodes || {})) for (const k of [n.focus, n.insert, ...(n.context || [])]) if (k) want.add(k);
      for (const k of Object.values(L.models || {})) want.add(k);
      const owned = new Set(L.kind === 'body' && engine.sceneInfo && engine.sceneInfo.def.body_owned ? engine.sceneInfo.def.body_owned : []);
      const organs = [...want].filter((k) => k && !owned.has(k) && !(k === 'heart' && L.kind !== 'models'));
      if (L.kind === 'body') shots.load(L, cfg);
      prepared = (async () => {
        await stage.prepare([...need, ...organs], { low: lowQuality });
        await stage.prepare(['skeleton', ...(lowQuality ? [] : [...BASE_ORGANS, ...(L.kind === 'body' ? ['brain'] : [])].filter((k) => !owned.has(k)))], { low: lowQuality });
      })().catch((err) => log(`전신 무대 준비 실패(학습에는 영향 없음): ${err.message}`, 'warn'));
      // 처음 화면에 필요한 조각만 잠깐 기다린다
      await Promise.race([stage.prepare([...need, ...organs.slice(0, 1)], { low: lowQuality }), sleep(5000)]);
      await stage.warm();
      return true;
    } catch (err) {
      log(`연출 설정을 읽지 못했습니다(학습에는 영향 없음): ${err.message}`, 'warn');
      L = null;
      return false;
    }
  }

  function reset() {
    token += 1;
    if (cue) cue.clear();
    if (L && L.kind === 'body') shots.clear();
    place = null;
    shownModel = null;
    stage.setPulse(null);
    stage.mark(null);
    stage.show(false);
    for (const [id] of cine) if (registry.has(id)) materials.setCinematic(id, 1);
    cine.clear();
    showModels(null);
    setActors(true);
    userTook = false;
    if (ui) ui.fade(false, 0);
  }
  // 시작 직전 잠깐 덮어 장면이 튀어 보이지 않게 한다(연출이 못 나와도 1.5초 뒤 걷힌다)
  function cover() {
    if (!L || !ui) return;
    ui.fade(true, 0, true);
    const t = token;
    setTimeout(() => { if (t === token || !stage.visible) ui.fade(false, 300); }, 1500);
  }

  const cue = engine.kit ? createDirectionCue({ scene: engine.viewport.scene, paths: engine.kit.paths, camera: engine.viewport.camera }) : null;
  // ---------- 가시성 ----------
  function levels(presetId, focus, context = []) {
    const p = PRESET[presetId] || PRESET.organ;
    const out = { skin: p.skin, skeleton: p.skeleton, '*organ': p.organ };
    for (const g of (L && L.system) || []) out[g] = p.sys;
    for (const c of context) out[c] = p.c;
    if (focus) out[focus] = p.f;
    if (L && L.kind === 'anatomy' && focus === 'lungs') out.lungs = [0.9, 0.42];
    stage.setLevels(out);
    stage.setPulse(focus && (presetId === 'body' || presetId === 'region' || presetId === 'vascular') ? focus : null);
    stage.mark(stage.isRegion(focus) && focus !== 'body' && presetId !== 'inside' ? stage.boxOf(focus) : null);
  }
  // 등록된 학습 구조의 보이기 세기(서서히)
  function fadeObjects(weights) {
    for (const [id, w] of weights) { const c = cine.get(id) || { w: 1, t: 1 }; c.t = w; cine.set(id, c); }
  }
  function roles(node, preset) {
    if (!engine.manager || !L || L.kind !== 'anatomy') return;
    const idsOf = (n) => (n && n.anatomical_id && engine.anatomy.has(n.anatomical_id) ? engine.anatomy.objectIdsOf(n.anatomical_id) : []);
    const prim = new Set(idsOf(node));
    const sec = new Set();
    if (node && lesson) for (const ed of lesson.edges) {
      const nid = node.node_id || node.id;
      for (const [a, b] of [[ed.source_node, ed.target_node], [ed.target_node, ed.source_node]]) if (a === nid) for (const id of idsOf(lesson.nodes.find((x) => x.node_id === b))) sec.add(id);
    }
    const w = new Map();
    const vessel = (id) => /aorta|vena|pulmonary|vein|arter/i.test(id);
    for (const s of engine.anatomy.list()) {
      for (const id of engine.anatomy.objectIdsOf(s.anatomical_id)) {
        if (prim.has(id)) { w.set(id, 1); continue; }
        if (w.has(id)) continue;
        if (preset === 'inside') w.set(id, sec.has(id) ? 0.85 : /ventricle|wall_lv|wall_rv|septum/.test(id) ? 0.4 : vessel(id) ? 0.22 : 0.5);
        else if (preset === 'organ') w.set(id, sec.has(id) ? 0.95 : 0.7);
        else w.set(id, 1);
      }
    }
    fadeObjects(w);
  }
  // 앞을 가리는 구조(OCCLUDING): 카메라와 대상 사이에 걸린 구조를 옅게
  const ray = new THREE.Raycaster();
  function clearOccluders(targetBox, keep) {
    if (!targetBox || targetBox.isEmpty()) return [];
    const cam = engine.viewport.camera;
    const c = targetBox.getCenter(new THREE.Vector3());
    const dir = c.clone().sub(cam.position);
    const dist = dir.length();
    ray.set(cam.position, dir.normalize());
    ray.far = dist * 0.96;
    const hits = ray.intersectObjects(registry.allMeshes().filter((m) => m.visible && !keep.has(m)), false);
    const ids = new Set();
    for (const h of hits) { let o = h.object; while (o && !o.userData.nfId) o = o.parent; if (o) ids.add(o.userData.nfId); }
    fadeObjects(new Map([...ids].map((id) => [id, 0.22])));
    return [...ids];
  }

  function rootsOfModel(m) {
    const s = engine.anatomy && engine.anatomy.has(m) ? engine.anatomy.get(m) : null;
    return s ? (s.asset_ids || []).filter((a) => registry.has(a)).map((a) => registry.get(a).object3D) : [];
  }
  // 확대 모형: 지금 모형만 보인다 (null = 모두 보임, '' = 모두 숨김)
  function showModels(m) {
    if (!L || L.kind !== 'models') { shownModel = m; return; }
    for (const k of Object.keys(L.models)) for (const o of rootsOfModel(k)) o.visible = m === null || m === k;
    shownModel = m;
    if (engine.labels) engine.labels.setVisible(m !== '' && engine.userLabels !== false);
  }
  function setActors(on) { for (const a of engine.kit.actors.list()) a.object3D.visible = on; }
  const modelOf = (node) => {
    if (!node || !L || !L.models) return null;
    const sid = node.anatomical_id || '';
    return Object.keys(L.models).filter((m) => sid === m || sid.startsWith(`${m}.`)).sort((a, b) => b.length - a.length)[0] || null;
  };
  const preciseName = (n) => (n ? n.name_ko || n.ko : '');
  const cfg = (node) => (node && L && L.nodes && L.nodes[node.node_id || node.id]) || {};

  // ---------- 카메라 ----------
  const canDrive = () => auto && !userTook;
  const retake = () => { if (!userTook) return; userTook = false; emit('drive', { auto, userTook }); };
  // 좌표가 이어지지 않는 장면으로 바뀌면 사용자의 카메라는 뜻이 없다: 자유 보기라도 새 장면을 화면에 넣는다
  function jump(box, opts = {}) { retake(); if (!box || box.isEmpty()) return Promise.resolve(false); return camera.flyToBox(box, { ...opts, duration: 0 }); }
  const fru = new THREE.Frustum(); const pm = new THREE.Matrix4();
  function inSight(box) {
    const cam = engine.viewport.camera; cam.updateMatrixWorld(); fru.setFromProjectionMatrix(pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const c = box.getCenter(new THREE.Vector3()); const size = box.getSize(new THREE.Vector3()).length();
    const d = cam.position.distanceTo(c); const look = c.clone().project(cam);
    return fru.intersectsBox(box) && look.z < 1 && d < size * 14 + 0.2 && d > size * 0.12 && Math.abs(look.x) < 1.25 && Math.abs(look.y) < 1.25;
  }
  function fly(box, { duration = 1400, dir = FRONT, arc = 0, pad = 1, t = token } = {}) {
    if (!box || box.isEmpty()) return Promise.resolve(false);
    // 사용자가 잡은 카메라는 존중하되, 볼 것이 화면 밖이면(빈 화면) 다시 잡는다. 자유 보기에서는 그대로 둔다
    if (!canDrive()) { if (!auto || inSight(box)) return Promise.resolve(false); retake(); }
    return camera.flyToBox(box, { direction: dir, duration: T(duration), arc, pad }).then((r) => r && alive(t));
  }
  const grow = (b, k) => { const c = b.getCenter(new THREE.Vector3()); return new THREE.Box3().setFromCenterAndSize(c, b.getSize(new THREE.Vector3()).multiplyScalar(k)); };
  const organBox = (k) => {
    if (k === 'heart' && L && L.kind !== 'models' && engine.anatomy.has('cv.heart')) { const b = engine.anatomy.worldBox('cv.heart'); if (!b.isEmpty()) return b; }
    return stage.boxOf(k) || stage.bodyBox();
  };
  const organPad = (k) => (k === 'body' ? 1 : stage.isRegion(k) ? 2.2 : 1.5);

  // 막 뒤에서 장면 바꾸기(좌표가 이어지지 않는 곳)
  async function dip(fn, ms = 260) {
    const d = reduced ? 120 : ms;
    if (ui) ui.fade(true, d);
    await sleep(d);
    try { fn(); } finally { if (ui) ui.fade(false, d); }
    if (ui && ui.swapped) ui.swapped();
  }

  // STEP 06-C: 실제 전신 연출(이동 경로가 없는 기전)
  const shots = createBodyShots({ engine, stage, h: { alive, fly, grow, dip, jump, sleep: (ms) => sleep(T(ms)), canDrive, crumb, setMode, emit, fadeObjects, setActors, canName: () => canName(), reduced: () => reduced, study: () => pace === 'study' } });

  // ---------- 시작: 전신 → 부위 → 장기 (→ 확대 모형) ----------
  async function intro(firstNode) {
    if (!L) return false;
    const t = ++token;
    const full = pace === 'immersive' && !reduced && auto;
    if (ui) ui.fade(false, reduced ? 0 : 500);
    if (L.kind === 'body') return shots.intro(firstNode, t, full);
    stage.show(true);
    showModels('');
    setActors(L.kind === 'models' ? false : true);
    levels('body', L.start, []);
    if (full) stage.setRate(3.2); else stage.setRate(9);
    const bb = stage.bodyBox();
    setMode('BODY_OVERVIEW');
    crumb(['전신', organName(L.start)], stage.noteOf(L.start));
    if (bb) await jump(bb, { direction: FRONT, pad: 0.82 });
    if (full) { await sleep(1500 / speed); if (!alive(t)) return false; }
    // 접근
    setMode('REGION_APPROACH');
    levels('region', L.start, []);
    const ob = organBox(L.start);
    if (ob) await fly(grow(ob, organPad(L.start) * 2.4), { duration: 1500, t });
    if (!alive(t)) return false;
    setMode('ORGAN_FOCUS');
    if (L.kind === 'anatomy') {
      levels('organ', null, []);
      if (ob) await fly(grow(ob, 1.5), { duration: 1300, t });
      stage.setRate(3.2);
      return alive(t);
    }
    if (ob) await fly(grow(ob, organPad(L.start)), { duration: 1000, t });
    if (!alive(t)) return false;
    place = L.start;
    if (full) await sleep(350);
    if (!alive(t)) return false;
    await enterDetail(firstNode, t);
    stage.setRate(3.2);
    return alive(t);
  }

  // 전신 무대 → 상세 장면(확대 모형·개념 장면)
  async function enterDetail(node, t) {
    setMode('MULTISCALE_TRANSITION');
    if (L.kind === 'models') {
      const m = modelOf(node) || Object.keys(L.models)[0];
      const ob = organBox(L.models[m]);
      if (ob && L.models[m] !== 'body') fly(grow(ob, 0.7), { duration: 420, t });
      await dip(() => {
        if (!alive(t)) return;
        stage.show(false);
        showModels(m);
        setActors(true);
        focusModel(node, m, { duration: 0, zoom: 0.62 });
      });
      if (!alive(t)) return;
      focusModel(node, m, { duration: 1000 });
      crumb(['전신', stage.nameOf(L.models[m]), '확대 모형'], '확대 모형은 장기 안의 실제 위치에 놓인 것이 아닙니다.');
    } else {
      await dip(() => { if (!alive(t)) return; stage.show(false); engine.overview(0); });
      crumb(['전신', stage.nameOf(L.start), '개념 장면'], '');
    }
    setMode('ORGAN_FOCUS');
  }

  // 확대 모형 안에서 구조에 맞추기
  function focusModel(node, m, { duration = 1000, zoom = 1 } = {}) {
    const root = rootsOfModel(m)[0];
    if (!root) return Promise.resolve(false);
    const all = new THREE.Box3().setFromObject(root);
    if (!canDrive()) { if (duration > 0 && (!auto || inSight(all))) return Promise.resolve(false); retake(); }
    const want = node && node.anatomical_id && engine.anatomy.has(node.anatomical_id) ? engine.anatomy.worldBox(node.anatomical_id) : new THREE.Box3();
    const size = all.getSize(new THREE.Vector3());
    const small = !want.isEmpty() && want.getSize(new THREE.Vector3()).length() < size.length() * 0.35;
    // 길고 가는 모형(근절 등)은 굵기에 맞춰 더 가까이 간다
    const dims = [size.x, size.y, size.z].sort((p, q) => q - p);
    const near = Math.min(dims[0] * 0.55, Math.max(dims[0] * 0.3, dims[1] * 2.2));
    const b = small ? new THREE.Box3().setFromCenterAndSize(want.getCenter(new THREE.Vector3()), new THREE.Vector3().setScalar(near * zoom)) : new THREE.Box3().setFromCenterAndSize(all.getCenter(new THREE.Vector3()), size.clone().multiplyScalar(0.8 * zoom));
    const v = (engine.sceneInfo && engine.sceneInfo.def && engine.sceneInfo.def.flow_view) || [0.22, 0.18, 1];
    return camera.flyToBox(b, { direction: new THREE.Vector3(...v).normalize(), duration: duration ? T(duration) : 0 });
  }

  // ---------- 정답 뒤, 이동 앞 ----------
  async function beforeMove({ node, moving }) {
    if (!L) return false;
    if (cue) cue.clear();
    const t = ++token;
    userTook = false;                  // 다음 단계로 넘어가면 자동 카메라를 다시 잡는다(자유 보기 설정이면 그대로)
    emit('drive', { auto, userTook });
    const c = cfg(node);
    nextNode = node;
    if (L.kind === 'body') return shots.beforeMove(node, t);
    if (L.kind === 'models') {
      const m = modelOf(node);
      // 시작 연출이 덜 끝났으면 상세 장면으로 바로
      if (stage.visible) await dip(() => { stage.show(false); setActors(true); showModels(m || shownModel || Object.keys(L.models)[0]); focusModel(node, m || shownModel, { duration: 0 }); }, 160);
      if (!alive(t)) return false;
      if (m && shownModel && m !== shownModel) await travel(shownModel, m, node, t);
      else focusModel(node, m, { duration: 900 });
      return true;
    }
    if (L.kind === 'anatomy') {
      stage.show(true);
      const preset = c.visibility_preset || 'organ';
      roles(node, preset);
      levels(preset, c.focus && c.focus !== 'heart' ? c.focus : null, c.context || []);
      if (c.camera_mode === 'MULTISCALE_TRANSITION') { setMode('REGION_APPROACH'); if (c.focus !== 'body') levels('organ', c.focus, []); }
      const a = actor();
      // 이동 대상에게 먼저 다가간다(입자가 화면 밖에서 출발하지 않게)
      if (moving && a && engine.scale.current === engine.organSceneId()) {
        setMode(c.camera_mode === 'INTERNAL_VIEW' ? 'INTERNAL_VIEW' : 'ACTOR_FOLLOW');
        await fly(around(a, c.camera_distance || followDist(c)), { duration: 700, dir: SIDE, t });
      }
      return alive(t);
    }
    // concept: 전신 장면이 떠 있으면 개념 장면으로 돌아간다
    if (stage.visible) { await dip(() => { stage.show(false); engine.overview(0); }, 160); }
    return alive(t);
  }

  // 장기 → 다른 장기: 전신으로 물러났다가 다가간다. 좌표가 이어지지 않는 확대 모형끼리는 막 뒤에서 바꾼다
  async function travel(from, to, node, t) {
    const A = L.models[from];
    const B = L.models[to];
    const far = A !== B && pace === 'immersive' && !reduced && canDrive() && !(A === 'body' && B === 'body');
    setMode('MULTISCALE_TRANSITION');
    if (!far) {
      await dip(() => { if (!alive(t)) return; showModels(to); focusModel(node, to, { duration: 0, zoom: 0.6 }); }, 220);
      if (alive(t)) focusModel(node, to, { duration: 800 });
      crumb(['전신', stage.nameOf(B), '확대 모형'], A === B ? '' : '확대 모형은 장기 안의 실제 위치에 놓인 것이 아닙니다.');
      return;
    }
    await stage.ensure(B, { low: lowQuality });
    const ab = organBox(A);
    const bb = organBox(B);
    await dip(() => {
      if (!alive(t)) return;
      showModels('');
      setActors(false);
      stage.show(true);
      levels('region', B, [A]);
      stage.snapTo();
      if (ab) jump(grow(ab, organPad(A) * 1.3), { direction: FRONT });
    }, 240);
    if (!alive(t)) return;
    setMode('PATH_FOLLOW');
    crumb(['전신', stage.nameOf(A), stage.nameOf(B)], stage.noteOf(B));
    if (bb) await fly(grow(bb, organPad(B) * 1.2), { duration: 1500, arc: 0.55, t });
    if (!alive(t)) return;
    await enterDetail(node, t);
    place = B;
  }

  // 이어서 학습·장면으로 돌아가기: 전신을 잠깐 보인 뒤 그 자리로
  async function restored({ node }) {
    if (!L) return false;
    const t = ++token;
    if (ui) ui.fade(false, 300);
    if (L.kind === 'body') return shots.restored(node, t);
    if (L.kind === 'models') {
      const m = modelOf(node) || Object.keys(L.models)[0];
      stage.show(false); showModels(m); setActors(true);
      focusModel(node, m, { duration: 0 });
      setMode('ORGAN_FOCUS');
      return true;
    }
    if (L.kind === 'anatomy' && engine.scale.current === engine.organSceneId()) stage.show(true);
    if (!alive(t)) return false;
    return arrived({ node });
  }
  // 미니맵용 위치: 실제 좌표가 있는 구조는 그 중심, 확대 모형·개념 장면은 해당 장기의 중심(안내)
  function positionOf(node) {
    if (!L || !node) return null;
    const c = cfg(node);
    if (L.kind === 'body') return shots.positionOf(node);
    if (L.kind === 'anatomy' && node.anatomical_id && engine.anatomy.has(node.anatomical_id) && c.camera_mode !== 'MULTISCALE_TRANSITION') {
      const cp = node.checkpoint_id && engine.kit.paths.findCheckpoint(node.checkpoint_id);
      const pt = cp ? engine.kit.paths.pointAt(cp.pathId, cp.cp.distance) : null;
      if (pt && pt.x < 5) return pt;
      const b = engine.anatomy.worldBox(node.anatomical_id);
      return b.isEmpty() ? null : b.getCenter(new THREE.Vector3());
    }
    const k = L.kind === 'models' ? L.models[modelOf(node)] : c.insert || c.focus || (L.kind === 'concept' ? L.start : null);
    if (!k || k === 'body') return null;
    const b = organBox(k);
    return b ? b.getCenter(new THREE.Vector3()) : null;
  }
  // 결과 화면에서 구조 다시 보기
  // STEP 08-R: 기전 탐험의 한 장면(ids·with·preset·detail …)을 그대로 보여 준다(전신 연출 장면만)
  async function show(shot) {
    const t = ++token;
    userTook = false;
    if (!L || L.kind !== 'body') return false;
    return shots.show(shot, t);
  }
  async function lookAt(structureId) {
    const t = ++token;
    userTook = false;
    if (!structureId || !engine.anatomy.has(structureId)) return false;
    if (L && L.kind === 'body') return shots.lookAt(structureId, t);
    if (L && L.kind === 'models') { const m = Object.keys(L.models).filter((k) => structureId.startsWith(k)).sort((a, b) => b.length - a.length)[0]; if (!m) return false; stage.show(false); showModels(m); return focusModel({ anatomical_id: structureId }, m, { duration: 900 }); }
    engine.scale.hideDetail();
    stage.show(true);
    levels('organ', null, []);
    roles({ anatomical_id: structureId, node_id: '' }, 'organ');
    const b = engine.anatomy.worldBox(structureId);
    setMode('ORGAN_FOCUS');
    return b.isEmpty() ? false : fly(grow(b, 1.6), { duration: 1300, dir: SIDE, t });
  }

  const actor = () => engine.kit.actors.list().find((x) => x.actor_id === (lesson && lesson.actor_id)) || engine.kit.actors.list()[0];
  const followDist = (c) => (c.camera_mode === 'INTERNAL_VIEW' ? 0.075 : c.visibility_preset === 'vascular' ? 0.26 : 0.14);
  const around = (a, s) => new THREE.Box3().setFromCenterAndSize(a.object3D.getWorldPosition(new THREE.Vector3()), new THREE.Vector3(s, s, s).multiplyScalar(0.55));

  // 이동 시작: 추적 카메라(대상의 회전을 따라 돌지 않는다)
  function moveStart({ node }) {
    if (!L || L.kind !== 'anatomy' || !canDrive() || reduced) return;
    const a = actor();
    if (!a || engine.scale.current !== engine.organSceneId()) return;
    const c = cfg(node);
    setMode(c.camera_mode === 'INTERNAL_VIEW' ? 'INTERNAL_VIEW' : 'ACTOR_FOLLOW');
    camera.startFollow(a.actor_id, { style: c.follow_style || 'side', direction: SIDE, distance: (c.camera_distance || followDist(c)) * 1.15, smooth: 3.2 });
  }

  // 도착: 대상 구조가 보이는 거리로 물러난다
  async function arrived({ node }) {
    camera.stopFollow();
    if (!L) return false;
    const t = token;
    const c = cfg(node);
    if (L.kind === 'body') return shots.arrived(node, t);
    if (L.kind === 'models') {
      const m = modelOf(node);
      if (m && !stage.visible) { if (m !== shownModel) showModels(m); focusModel(node, m, { duration: 700 }); }
      setMode('ORGAN_FOCUS');
      return true;
    }
    const inOrgan = engine.scale.current === engine.organSceneId();
    if (L.kind === 'anatomy' && inOrgan) {
      crumb(['전신', stage.nameOf(c.region) || c.region || '가슴', preciseName(node)], '');
      const preset = c.visibility_preset || 'organ';
      levels(preset, c.focus && c.focus !== 'heart' ? c.focus : null, c.context || []);
      roles(node, preset);
      const a = actor();
      if (c.camera_mode === 'MECHANISM_OVERVIEW') {
        setMode('MECHANISM_OVERVIEW');
        const hb = organBox('heart');
        await fly(grow(hb, 2.6), { duration: 1300, t });
        return true;
      }
      const sb = node && node.anatomical_id && engine.anatomy.has(node.anatomical_id) ? engine.anatomy.worldBox(node.anatomical_id) : null;
      if (c.camera_mode === 'INTERNAL_VIEW' && a) {
        setMode('INTERNAL_VIEW');
        await fly(around(a, 0.1), { duration: 800, dir: SIDE, t });
      } else if (preset === 'vascular') {
        // 긴 혈관: 물질이 도착한 곳과 지나온 길이 함께 보이게
        setMode('MECHANISM_OVERVIEW');
        const b = sb && !sb.isEmpty() ? sb.clone() : organBox('heart');
        const h = organBox('heart');
        if (c.wide && h) b.union(h);
        await fly(grow(b, 1.2), { duration: 1500, dir: FRONT, t });
      } else if (sb && !sb.isEmpty()) {
        setMode('ORGAN_FOCUS');
        await fly(grow(sb, 1.5), { duration: 1100, dir: SIDE, t });
        if (alive(t)) clearOccluders(sb, new Set(engine.anatomy.objectIdsOf(node.anatomical_id).flatMap((id) => registry.meshesOf(id))));
      } else if (a) await fly(around(a, 0.16), { duration: 900, dir: SIDE, t });
      return true;
    }
    if (c.insert) { await insertShot(c.insert, t); return true; }
    if (!inOrgan && L.kind === 'anatomy') { const sp = engine.scale.currentSpec; let b = sp && sp.bounds(); const ac = actor(); if (b && ac) { const z = b.getSize(new THREE.Vector3()); b = new THREE.Box3().setFromCenterAndSize(ac.object3D.position.clone().lerp(b.getCenter(new THREE.Vector3()), 0.35), z.multiplyScalar(0.62)); } if (b) fly(b, { duration: 900, dir: sp.view_direction ? new THREE.Vector3(...sp.view_direction).normalize() : FRONT, t }); return true; }
    if (L.kind === 'concept') engine.overview(T(700));
    return true;
  }

  // 개념 장면 사이에 실제 장기 위치를 보여 주고 돌아온다(RAAS 등 이동 경로가 없는 기전)
  async function insertShot(key, t) {
    if (reduced || !canDrive() || pace === 'study') return false;
    await stage.ensure(key, { low: lowQuality });
    if (!alive(t)) return false;
    await dip(() => {
      stage.show(true);
      levels(key === 'body' ? 'vascular' : 'region', key === 'body' ? null : key, []);
      stage.snapTo();
      setMode(key === 'body' ? 'RETURN_TO_BODY' : 'REGION_APPROACH');
      const bb = stage.bodyBox();
      if (bb) jump(key === 'body' ? grow(bb, 0.6) : grow(bb, 0.75), { direction: FRONT });
      crumb(['전신', stage.nameOf(key)], '');
    }, 220);
    if (!alive(t)) return false;
    const b = organBox(key);
    if (b) await fly(key === 'body' ? grow(b, 0.82) : grow(b, organPad(key) * 1.6), { duration: 1400, t });
    if (!alive(t)) return false;
    await sleep(600);
    if (!alive(t)) return false;
    await dip(() => { stage.show(false); engine.overview(0); setMode('ORGAN_FOCUS'); }, 220);
    return true;
  }

  // ---------- 규모 전환(scale-manager가 부른다) ----------
  async function beforeScale(cmd, spec) {
    if (!L || L.kind !== 'anatomy' || !canDrive() || reduced) return;
    const t = token;
    setMode('MULTISCALE_TRANSITION');
    camera.stopFollow();
    const a = actor();
    const c = cfg(nextNode);
    if (spec.level !== 'ORGAN' && engine.scale.current === engine.organSceneId()) {
      if (c.focus && c.focus !== 'body') levels('region', c.focus, []);
      stage.setRate(6);
      if (a && pace === 'immersive') {
        // 어디를 확대하는지 먼저 보여 준 뒤 그 자리로 다가간다
        const ob = c.focus && c.focus !== 'body' ? organBox(c.focus) : null;
        if (ob) await fly(grow(ob, 1.55), { duration: 900, t });
        if (!alive(t)) return;
      }
      if (a) await fly(around(a, 0.03), { duration: c.focus && c.focus !== 'body' ? 620 : 900, dir: SIDE, t });
      stage.setRate(3.2);
    }
  }
  // 새 장면에 들어간 직후(막이 걷히기 전): 가까이에서 시작해 물러난다
  function scaleEntered(spec, box, dir) {
    if (!L) return false;
    const organ = spec.level === 'ORGAN';
    if (L.kind === 'anatomy') stage.show(organ);
    crumb(organ ? ['전신', '가슴', '심장·큰혈관'] : ['전신', spec.title_ko || '', '개념 장면'], organ ? '' : '실제 조직 위치와 공간이 이어진 장면이 아닙니다.');
    if (organ) { retake(); return false; }
    if (!box || box.isEmpty()) return false;
    if (!auto) { jump(box, { direction: dir || new THREE.Vector3(0.2, 0.2, 1) }); return true; }
    retake();
    const d = dir || new THREE.Vector3(0.2, 0.2, 1);
    if (reduced) { camera.flyToBox(box, { direction: d, duration: 0 }); return true; }
    const size = box.getSize(new THREE.Vector3()).length();
    const a = actor();
    camera.flyToBox(grow(box, 0.3), { direction: d, duration: 0 });
    // 개념 장면에서도 같은 물질을 옆에서 따라간다(장면 전체가 보이는 거리까지 물러나며)
    if (a) { setMode('ACTOR_FOLLOW'); camera.startFollow(a.actor_id, { style: 'side', direction: d, distance: size * 0.5, smooth: 2.4 }); } else camera.flyToBox(box, { direction: d, duration: T(1300) });
    return true;
  }

  // ---------- 끝: 전신으로 ----------
  async function outro() {
    if (cue) cue.clear();
    if (!L || !auto) return false;
    retake();
    const t = ++token;
    const run = async () => {
      setMode('RETURN_TO_BODY');
      camera.stopFollow();
      if (L.kind === 'body') { await shots.outro(t); return; }
      for (const [id, c] of cine) c.t = 1;
      const bb = stage.bodyBox();
      if (!bb) return;
      const inBody = L.kind === 'anatomy' && engine.scale.current === engine.organSceneId();
      if (!inBody) {
        await dip(() => {
          if (!alive(t)) return;
          if (L.kind === 'anatomy') engine.scale.hideDetail();
          showModels('');
          setActors(L.kind === 'anatomy');
          stage.show(true);
          levels('vascular', L.start, Object.values(L.models || {}));
          stage.snapTo();
          const ob = organBox(L.start);
          if (ob) camera.flyToBox(grow(ob, 2), { direction: FRONT, duration: 0 });
        }, 260);
      }
      if (!alive(t)) return;
      levels(L.system && L.system.length ? 'vascular' : 'body', L.start, Object.values(L.models || {}));
      roles(null, 'body');
      if (stage.has('veins')) stage.setPulse('veins');      // 조직에서 심장으로 돌아가는 정맥을 강조하며 끝낸다
      crumb(['전신'], '');
      emit('body', { on: true });
      await fly(bb, { duration: 2200, pad: 0.85, t });
      setMode('BODY_OVERVIEW');
      if (pace === 'immersive' && !reduced) await sleep(700 / speed);
    };
    await Promise.race([run(), sleep(6000)]);
    return alive(t);
  }

  // ---------- 질문 단서 (STEP 07 뒤 수정) ----------
  // 질문이 보일 때의 장면. 도착 장면(arrived)과 따로다: 다음 이동 대상을 묻으면 지금 자리와 다음 방향, 기전을 묻으면 작용 위치를 보인다.
  // cands = [노드], current = 지금 노드, hide = 위치를 숨기는 모드(추론)
  let askMode = 'guide';
  const askOf = (node) => { const a = (node && L && L.asks && L.asks[node.node_id || node.id]) || { type: 'next' }; return a[askMode] ? { ...a, type: a[askMode] } : a; };
  async function ask({ cands = [], current = null, hide = false }) {
    if (cue) cue.clear();
    if (!L || !cands.length) return false;
    const t = ++token;
    camera.stopFollow();
    const type = askOf(cands[0]).type;
    const showTarget = !hide || type === 'mechanism';
    if (L.kind === 'body') return shots.ask(cands, current, t, { type, showTarget, shot: askOf(cands[0]).shot });
    if (L.kind === 'models') {
      const m = modelOf(cands[0]); const here = shownModel || (current && modelOf(current)) || m;
      if (stage.visible) await dip(() => { if (!alive(t)) return; stage.show(false); setActors(true); showModels(here); focusModel(current, here, { duration: 0 }); }, 160);
      if (!alive(t)) return false;
      setMode('ORGAN_FOCUS');
      if (type === 'next') {
        // 지금 자리와 다음 자리가 같은 모형이면 둘이 함께 보이게, 다른 모형이면 지금 모형 전체
        crumb(['전신', stage.nameOf(L.models[here]), '확대 모형'], '확대 모형은 장기 안의 실제 위치에 놓인 것이 아닙니다.');
        if (showTarget && m === here) return focusPair(current, cands, here);
        return focusModel(null, here, { duration: 900 });
      }
      if (showTarget && m && m !== here) { await travel(here, m, cands[0], t); return alive(t); }
      crumb(['전신', stage.nameOf(L.models[m || here]), '확대 모형'], '확대 모형은 장기 안의 실제 위치에 놓인 것이 아닙니다.');
      return focusModel(showTarget ? cands[0] : null, m || here, { duration: 900 });
    }
    if (L.kind !== 'anatomy') return false;
    if (engine.scale.current !== engine.organSceneId()) {
      // 개념 장면: 전체를 보인다(다음 자리가 실제 몸이면 글로 알린다)
      const sp = engine.scale.currentSpec; const b = sp && sp.bounds();
      setMode('MULTISCALE_TRANSITION');
      if (b) await fly(grow(b, 0.85), { duration: 900, dir: sp.view_direction ? new THREE.Vector3(...sp.view_direction).normalize() : FRONT, t });
      return alive(t);
    }
    stage.show(true);
    const c = cfg(cands[0]); const a = actor();
    const boxNode = (n) => (n && n.anatomical_id && engine.anatomy.has(n.anatomical_id) ? engine.anatomy.worldBox(n.anatomical_id) : new THREE.Box3());
    if (c.camera_mode === 'MULTISCALE_TRANSITION' && c.focus && c.focus !== 'body' && showTarget) {
      levels('region', c.focus, []); setMode('REGION_APPROACH');
      crumb(['전신', stage.nameOf(c.focus) || '', ''].filter(Boolean), '');
      const b = organBox(c.focus).clone(); if (current) b.union(boxNode(current));
      await fly(grow(b, 1.25), { duration: 1100, t });
      return alive(t);
    }
    if (type === 'mechanism') {
      // 작용 위치: 그 구조가 작으면 구조를, 아니면 심장 둘레를
      const nb = boxNode(cands[0]); const small = !nb.isEmpty() && nb.getSize(new THREE.Vector3()).length() < 0.3;
      setMode(small ? 'ORGAN_FOCUS' : 'MECHANISM_OVERVIEW'); levels('organ', null, c.context || []); roles(cands[0], 'organ');
      crumb(['전신', stage.nameOf(c.region) || c.region || '가슴', canName() && !hide ? preciseName(cands[0]) : '심장·큰혈관'], '');
      await fly(small ? grow(nb, 1.9) : grow(organBox('heart'), 2.2), { duration: 1000, dir: small ? SIDE : FRONT, t });
      return alive(t);
    }
    // 다음 이동 대상: 물질이 있는 자리 + 다음 구조(추론에서는 둘레만)
    const pos = new THREE.Box3(); if (a) pos.expandByPoint(a.object3D.getWorldPosition(new THREE.Vector3()));
    const b = pos.clone();
    if (current) { const cb = boxNode(current); if (!cb.isEmpty() && cb.getSize(new THREE.Vector3()).length() < 0.3) b.union(cb); }
    let near = null;
    if (showTarget) for (const n of cands) {
      const cp = n.checkpoint_id && engine.kit.paths.findCheckpoint(n.checkpoint_id); const pt = cp && engine.kit.paths.pointAt(cp.pathId, cp.cp.distance);
      if (pt) b.expandByPoint(pt); const nb = boxNode(n); if (!nb.isEmpty() && nb.getSize(new THREE.Vector3()).length() < 0.35) b.union(nb); near = near || n;
    }
    const size = Math.max(0.1, b.getSize(new THREE.Vector3()).length());
    const inside = (cfg(current).camera_mode === 'INTERNAL_VIEW' && c.camera_mode === 'INTERNAL_VIEW');
    levels(inside ? 'inside' : size > 0.35 ? 'vascular' : 'organ', null, c.context || []);
    roles(near || current, inside ? 'inside' : 'organ');
    if (current) for (const id of (boxNode(current).isEmpty() ? [] : engine.anatomy.objectIdsOf(current.anatomical_id))) fadeObjects(new Map([[id, 1]]));
    setMode(inside ? 'INTERNAL_VIEW' : 'ORGAN_FOCUS');
    const ctr = b.getCenter(new THREE.Vector3());
    await fly(new THREE.Box3().setFromCenterAndSize(ctr, new THREE.Vector3(1, 1, 1).multiplyScalar(Math.max(0.1, size * 1.05))), { duration: 1100, dir: size > 0.35 ? FRONT : SIDE, t });
    if (!alive(t)) return false;
    if (showTarget && cue) cue.show(routesTo(current, cands));
    return true;
  }
  function routesTo(current, cands) {
    if (!current || !lesson) return [];
    const id = (n) => n.node_id || n.id;
    return cands.map((n) => { const ed = lesson.edges.find((x) => x.source_node === id(current) && x.target_node === id(n)); return ed && ed.path_id ? { path: ed.path_id, from: current.checkpoint_id, to: ed.checkpoint_id || n.checkpoint_id } : null; }).filter(Boolean);
  }
  function focusPair(current, cands, m) {
    if (!canDrive()) return focusModel(null, m, { duration: 900 });
    const root = rootsOfModel(m)[0]; if (!root) return Promise.resolve(false);
    const all = new THREE.Box3().setFromObject(root); const b = new THREE.Box3();
    for (const n of [current, ...cands]) if (n && n.anatomical_id && engine.anatomy.has(n.anatomical_id)) b.union(engine.anatomy.worldBox(n.anatomical_id));
    if (b.isEmpty()) return focusModel(null, m, { duration: 900 });
    const lim = all.getSize(new THREE.Vector3()).length(); const s = Math.max(lim * 0.3, Math.min(lim * 0.62, b.getSize(new THREE.Vector3()).length()));
    const v = (engine.sceneInfo && engine.sceneInfo.def && engine.sceneInfo.def.flow_view) || [0.22, 0.18, 1];
    if (cue) cue.show(routesTo(current, cands));
    return camera.flyToBox(new THREE.Box3().setFromCenterAndSize(b.getCenter(new THREE.Vector3()), new THREE.Vector3().setScalar(s * 0.75)), { direction: new THREE.Vector3(...v).normalize(), duration: T(900) });
  }

  // ---------- 프레임 ----------
  let halo = null;
  function haloTick() {
    const a = L && lesson ? actor() : null;
    const on = !!a && a.object3D.visible && L.kind !== 'body' && !['BODY_OVERVIEW', 'RETURN_TO_BODY', 'REGION_APPROACH'].includes(mode) && !(stage.visible && L.kind !== 'anatomy');
    if (!halo) {
      if (!on) return;
      const c = document.createElement('canvas');
      c.width = 128; c.height = 128;
      const g = c.getContext('2d');
      const r = g.createRadialGradient(64, 64, 22, 64, 64, 64);
      r.addColorStop(0, 'rgba(255,255,255,0)'); r.addColorStop(0.35, 'rgba(255,244,214,0.75)'); r.addColorStop(0.55, 'rgba(255,220,150,0.28)'); r.addColorStop(1, 'rgba(255,210,130,0)');
      g.fillStyle = r; g.fillRect(0, 0, 128, 128);
      halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthTest: false, depthWrite: false }));
      halo.renderOrder = 60;
      halo.raycast = () => {};
      engine.viewport.scene.add(halo);
    }
    halo.visible = on;
    if (!on) return;
    a.object3D.getWorldPosition(halo.position);
    halo.scale.setScalar(Math.min(a.display_size * 3.4, engine.viewport.camera.position.distanceTo(halo.position) * 0.085));
  }

  function tick(dt) {
    stage.tick(dt);
    if (cue) cue.tick(dt);
    haloTick();
    const k = 1 - Math.exp(-dt * 4.5);
    for (const [id, c] of cine) {
      if (c.w === c.t) continue;
      c.w += (c.t - c.w) * k;
      if (Math.abs(c.t - c.w) < 0.01) c.w = c.t;
      if (registry.has(id)) materials.setCinematic(id, c.w);
      else cine.delete(id);
    }
  }

  // 실제로 돌리거나 확대했을 때만 사용자가 잡은 것으로 본다(누르기만 한 것은 세지 않는다)
  const take = () => { if (!L || userTook) return; userTook = true; emit('drive', { auto, userTook }); };
  { const dom = engine.viewport.renderer.domElement; let at = null;
    dom.addEventListener('pointerdown', (e) => { at = { x: e.clientX, y: e.clientY }; });
    dom.addEventListener('pointermove', (e) => { if (at && e.buttons && Math.hypot(e.clientX - at.x, e.clientY - at.y) > 8) { at = null; take(); } });
    for (const k of ['pointerup', 'pointercancel']) dom.addEventListener(k, () => { at = null; });
    dom.addEventListener('wheel', (e) => { if (Math.abs(e.deltaY) > 0) take(); }, { passive: true }); }

  return {
    setAskMode(m) { askMode = m; }, get introLong() { return !!L && pace === 'immersive' && !reduced && auto; }, ask, askOf, get cueCount() { return cue ? cue.count : 0; }, load, reset, show, cover, intro, restored, lookAt, positionOf, beforeMove, moveStart, arrived, beforeScale, scaleEntered, outro, tick,
    // 자유 보기에서 자동 카메라로
    resume(node) { userTook = false; emit('drive', { auto, userTook }); camera.resumeFollow(); if (!camera.followTarget) arrived({ node }); },
    setAuto(on) { auto = on; if (!on) camera.stopFly(); emit('drive', { auto, userTook }); },
    setPace(p) { pace = p === 'study' || p === 'simple' ? 'study' : 'immersive'; },
    setReduced(on) { reduced = !!on; },
    setSpeed(v) { speed = v > 0 ? v : 1; },
    setNamePolicy(fn) { canName = fn; },
    onChange(fn) { listeners.add(fn); },
    // 이름표: 전신·접근 장면에서는 숨긴다
    get labelsOff() { return !!L && ['BODY_OVERVIEW', 'REGION_APPROACH', 'RETURN_TO_BODY', 'MECHANISM_OVERVIEW'].includes(mode); },
    // 실제 전신 연출: 지금 장면의 이름표 대상(정책은 화면 쪽에서 거친다)
    get bodyLabels() { return L && L.kind === 'body' ? shots.labelIds : null; },
    get bodyDetail() { return L && L.kind === 'body' ? shots.detail : null; },
    get mode() { return mode; },
    get place() { return place; },
    get active() { return !!L; },
    get userTook() { return userTook; },
    get config() { return L; },
    get shownModel() { return shownModel; },
    ready: () => prepared,
    stage,
    state: () => ({ mode, place, shownModel, auto, userTook, pace, reduced, stage: stage.visible, levels: stage.levels(), cine: Object.fromEntries([...cine].map(([k, v]) => [k, +v.w.toFixed(2)])) }),
  };
}
