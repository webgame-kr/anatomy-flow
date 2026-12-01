// Anatomy Manager: 해부학 장면(scene.json) 불러오기, 레이어, 시점, 구조 선택·격리·투명도·단면
// 기존 엔진(Scene Manager, Material/Camera/Clipping Controller)을 그대로 쓰고, 해부학 의미만 얹는다.
// 레이어 숨김과 구조별 숨김은 따로 기억한다 → 상위 레이어를 껐다 켜도 하위 구조의 개별 상태가 유지된다.

import * as THREE from 'three';

export function createAnatomyManager(ctx) {
  const { registry, anatomy, scenes, loader, materials, camera, clipping, selection, log } = ctx;
  let sceneDef = null;
  const assetUrl = new Map();
  const layers = new Map();          // layer id → { def, visible, opacity }
  const hidden = new Set();          // 개별로 숨긴 구조
  const opacityOf = new Map();       // 구조별 투명도
  let selected = null;
  const listeners = new Set();
  const loading = new Map();         // asset id → Promise
  const failed = new Map();          // STEP 05-E: asset id → { kind: NETWORK|CORRUPT, message }
  let focusToken = 0;                // STEP 05-E: 빠르게 다른 구조를 고르면 늦게 끝난 이전 초점 이동을 버린다
  const selectBox = new THREE.Box3Helper(new THREE.Box3(), 0x2f6fde);
  selectBox.visible = false;
  selectBox.material.depthTest = false;
  selectBox.renderOrder = 10;
  ctx.scene.add(selectBox);

  function emit(kind, data) { for (const fn of listeners) fn(kind, data); }
  // STEP 05-B: 구조 하나가 여러 레이어에 속할 수 있다(예: 이자 → 소화기·내분비). 없으면 anatomical_group 하나.
  const groupsOf = (s) => (s ? (s.layer_groups && s.layer_groups.length ? s.layer_groups : [s.anatomical_group]) : []);
  const LOAD_LIMIT = 4;              // 동시에 받는 GLB 수
  let layerPreset = null;

  async function runLimited(items, fn) {
    const queue = [...items];
    const workers = Array.from({ length: Math.min(LOAD_LIMIT, queue.length) }, async () => {
      while (queue.length) await fn(queue.shift());
    });
    await Promise.all(workers);
  }

  // STEP 05-E: compareUrl — 정상·병태 비교용 두 번째 미세 장면을 같은 장면에 나란히 합친다.
  //   비교 장면의 레이어·구조 그룹은 'cmp.' 접두어로 분리한다(같은 이름의 레이어가 함께 켜지지 않게). 원본 파일은 바꾸지 않는다.
  async function loadScene(url, { compareUrl = null } = {}) {
    const res = await fetch(url, { cache: 'no-cache' });
    if (!res.ok) throw new Error(`장면 정의를 읽지 못했습니다: ${url} (${res.status})`);
    sceneDef = await res.json();
    const structures = await (await fetch(sceneDef.object_mapping, { cache: 'no-cache' })).json();
    sceneDef.compare = null;
    if (compareUrl) {
      const r2 = await fetch(compareUrl, { cache: 'no-cache' });
      if (!r2.ok) throw new Error(`비교 장면을 읽지 못했습니다: ${compareUrl} (${r2.status})`);
      const def2 = await r2.json();
      const st2 = await (await fetch(def2.object_mapping, { cache: 'no-cache' })).json();
      const pre = (g) => `cmp.${g}`;
      for (const s of st2.structures) {
        s.anatomical_group = pre(s.anatomical_group);
        if (s.layer_groups) s.layer_groups = s.layer_groups.map(pre);
        s.compare_side = 'right';
        structures.structures.push(s);
      }
      for (const s of structures.structures) if (!s.compare_side) s.compare_side = 'left';
      sceneDef = { ...sceneDef, assets: [...sceneDef.assets, ...def2.assets.map((a) => ({ ...a, layers: (a.layers || []).map(pre), compare: true }))],
        layers: [...sceneDef.layers, ...def2.layers.map((l) => ({ ...l, id: pre(l.id), groups: l.groups.map(pre), name_ko: `[비교] ${l.name_ko}` }))],
        compare: { def: def2, asset_ids: def2.assets.map((a) => a.asset_id) } };
    }
    anatomy.load(structures);
    for (const a of sceneDef.assets) assetUrl.set(a.asset_id, a.url);
    layers.clear();
    for (const l of sceneDef.layers) layers.set(l.id, { def: l, visible: l.visible !== false, opacity: l.opacity ?? 1 });

    // 기존 Scene Manager 형식으로 바꿔 넣는다 (처음 불러올 자산만)
    scenes.useCatalog({
      assets: Object.fromEntries(sceneDef.assets.map((a) => [a.asset_id, { url: a.url, public: true }])),
      scenes: [{
        scene_id: sceneDef.scene_id, scene_name: sceneDef.scene_name,
        coordinate_system: sceneDef.coordinate_system, camera_defaults: sceneDef.default_camera,
        lighting: sceneDef.lighting, background: sceneDef.background, credits: sceneDef.credits,
        assets: sceneDef.assets.filter((a) => a.load !== 'lazy').map((a) => ({ asset_id: a.asset_id, display_name: a.asset_id, ...(a.fit ? { fit: a.fit } : {}), ...(a.position ? { position: a.position } : {}) })),   // 05-G 학습 장면: 모형을 나란히 놓는다
        objects: [],
      }],
    });
    return sceneDef;
  }

  // STEP 05-B: 장면 정의의 기본 숨김 구조(다른 장기를 덮는 막 등)
  function defaultHidden() {
    hidden.clear();
    for (const s of anatomy.list()) if (s.default_hidden) hidden.add(s.anatomical_id);
  }

  async function start() {
    failed.clear();      // 장면을 새로 열면 이전 실패 기록을 지운다
    defaultHidden();
    opacityOf.clear();
    selected = null;
    multi.clear();
    // 초기화하면 레이어도 장면 정의의 기본값으로 (지연 로딩 자산은 다시 불러오지 않는다)
    // STEP 05-B: 공유 링크(?layers=)로 처음 켤 레이어가 정해졌으면 기본 레이어를 불러오지 않는다(한 번만 적용)
    for (const [id, l] of layers) {
      l.visible = layerPreset && !l.def.kind ? layerPreset.has(id) : l.def.visible !== false;
      l.opacity = l.def.opacity ?? 1;
    }
    layerPreset = null;
    const t0 = performance.now();
    await scenes.load(sceneDef.scene_id, { remember: false });
    anatomy.resolve();
    // 처음부터 켜진 레이어 중 지연 로딩 자산이 있으면 불러온다 (STEP 05-B: 여러 개를 함께)
    const first = new Set();
    for (const [id, l] of layers) if (l.visible && !l.def.kind) assetsOfLayer(id).forEach((a) => first.add(a));
    await runLimited([...first].filter((a) => !registry.has(a)), ensureAsset);
    layoutCompare();
    apply();
    const ms = Math.round(performance.now() - t0);
    emit('ready', { ms });
    return ms;
  }

  // ---------- 지연 로딩 ----------
  function assetsOfLayer(layerId) {
    const l = layers.get(layerId);
    if (!l || l.def.kind) return [];
    // STEP 05-B: 장면 정의의 자산에 layers가 있으면 그것을 쓴다(구조 수천 개를 돌지 않음)
    if (sceneDef.assets.some((a) => a.layers)) {
      return sceneDef.assets.filter((a) => (a.layers || []).some((g) => l.def.groups.includes(g))).map((a) => a.asset_id);
    }
    const ids = new Set();
    for (const s of anatomy.list()) if (groupsOf(s).some((g) => l.def.groups.includes(g))) s.asset_ids.forEach((a) => ids.add(a));
    return [...ids];
  }

  async function ensureAsset(assetId) {
    if (registry.has(assetId)) return true;
    if (loading.has(assetId)) return loading.get(assetId);
    const url = assetUrl.get(assetId);
    if (!url) { log(`장면 정의에 없는 자산: ${assetId}`, 'error'); return false; }
    const job = (async () => {
      const t0 = performance.now();
      failed.delete(assetId);
      emit('asset-status', { assetId, state: 'loading' });
      try {
        const result = await loader.loadUrl(url, assetId);
        if (!registry.has(assetId)) scenes.addModel(result, assetId, { display_name: assetId });
        placeCompare(assetId);
        anatomy.resolve();
        // 꺼진 레이어의 자산을 다른 이유(예: 경로 점)로 불러와도 레이어 표시 상태를 따르게 한다 (STEP 04-B+)
        apply({ silent: true });
        log(`지연 로딩: ${assetId} ${Math.round(performance.now() - t0)}ms`);
        emit('assets', { assetId });
        emit('asset-status', { assetId, state: 'ready' });
        return true;
      } catch (err) {
        // STEP 05-E: 실패 원인을 남기고(네트워크·파일 손상 구분) 다시 시도할 수 있게 한다. 전체 화면은 멈추지 않는다.
        const msg = String(err && err.message || err);
        const kind = err && err.code === 'DOWNLOAD' ? 'NETWORK' : err && err.code === 'PARSE' ? 'CORRUPT' : /fetch|network|Failed to|404|HTTP/i.test(msg) ? 'NETWORK' : 'CORRUPT';
        failed.set(assetId, { kind, message: msg, at: Date.now() });
        log(`모델을 불러오지 못했습니다 (${assetId}): ${msg}`, 'error');
        emit('asset-status', { assetId, state: 'error', kind, message: msg });
        return false;
      } finally {
        loading.delete(assetId);
      }
    })();
    loading.set(assetId, job);
    return job;
  }

  // STEP 05-E 정상·병태 비교: 비교 자산을 기본 모델 오른쪽에 나란히 놓는다(두 모델 모두 독립 확대 장면, 같은 카메라).
  function layoutCompare() {
    if (!sceneDef || !sceneDef.compare) return false;
    const baseIds = sceneDef.assets.filter((a) => !a.compare).map((a) => a.asset_id).filter((a) => registry.has(a));
    const cmpIds = sceneDef.compare.asset_ids.filter((a) => registry.has(a));
    if (!baseIds.length || !cmpIds.length) return false;
    const base = new THREE.Box3();
    for (const a of baseIds) base.expandByObject(registry.get(a).object3D);
    // 두 장면의 배율(1 장면 m = 실제 몇 µm)이 다르면 비교 모델 크기를 맞춘다 → 같은 배율로 나란히
    const um = (d) => { const m = /실제 ([\d.]+) µm/.exec((d && d.scale_note) || ''); return m ? Number(m[1]) : null; };
    const uBase = um(sceneDef.micro);
    const uCmp = um(sceneDef.compare.def.micro);
    const ratio = uBase && uCmp ? uCmp / uBase : 1;
    sceneDef.compare.scale_ratio = ratio;
    for (const a of cmpIds) { registry.get(a).object3D.position.x = 0; registry.get(a).object3D.scale.setScalar(ratio); }
    const cmp = new THREE.Box3();
    for (const a of cmpIds) { registry.get(a).object3D.updateMatrixWorld(true); cmp.expandByObject(registry.get(a).object3D); }
    const gap = Math.max(base.getSize(new THREE.Vector3()).x, 0.2) * 0.25;
    const dx = base.max.x - cmp.min.x + gap;
    for (const a of cmpIds) { registry.get(a).object3D.position.x = dx; registry.get(a).object3D.updateMatrixWorld(true); }
    return true;
  }
  function placeCompare(assetId) {
    if (sceneDef && sceneDef.compare) layoutCompare();
    return assetId;
  }

  // STEP 05-E 관찰 상태 스냅샷(가상 해부 Undo·Redo, 사용자 Preset). 시각 상태만 — 생리 상태와 무관하다.
  function snapshot() {
    return {
      hidden: [...hidden], opacity: [...opacityOf.entries()],
      layers: [...layers.entries()].filter(([, l]) => !l.def.kind).map(([id, l]) => [id, l.visible, l.opacity]),
      isolated: materials.isolatedId || null, ghost: materials.ghostId || null,
    };
  }
  async function restoreSnapshot(snap, { loadAssets = true } = {}) {
    if (!snap) return;
    hidden.clear();
    for (const id of snap.hidden || []) hidden.add(id);
    opacityOf.clear();
    for (const [id, v] of snap.opacity || []) opacityOf.set(id, v);
    for (const [id, vis, op] of snap.layers || []) { const l = layers.get(id); if (l) { l.visible = vis; l.opacity = op; } }
    if (loadAssets) {
      const need = new Set();
      for (const [id, l] of layers) if (l.visible && !l.def.kind) assetsOfLayer(id).forEach((a) => need.add(a));
      await runLimited([...need].filter((a) => !registry.has(a)), ensureAsset);
    }
    apply();
    emit('layer', { restored: true });
  }
  function setStructuresVisible(ids, visible) {
    for (const id of ids) { if (visible) hidden.delete(id); else hidden.add(id); }
    apply();
  }

  async function ensureLayerAssets(layerId) {
    await runLimited(assetsOfLayer(layerId).filter((a) => !registry.has(a)), ensureAsset);
  }

  // ---------- 표시 상태 적용 ----------
  function layersOf(structureId) {
    const gs = groupsOf(anatomy.get(structureId));
    const out = [];
    for (const [id, l] of layers) if (!l.def.kind && gs.some((g) => l.def.groups.includes(g))) out.push({ id, ...l });
    return out;
  }

  function layerOf(structureId) {
    const ls = layersOf(structureId);
    return ls.find((l) => l.visible) || ls[0] || null;
  }

  function apply({ silent = false } = {}) {
    const seen = new Set();
    for (const s of anatomy.list()) {
      for (const oid of anatomy.objectIdsOf(s.anatomical_id)) {
        if (seen.has(oid)) continue;
        seen.add(oid);
        const owners = anatomy.structuresForObject(oid);
        const ls = layersOf(owners[0]);
        const on = ls.filter((l) => l.visible);
        const layerOn = ls.length ? on.length > 0 : true;
        const indivOn = owners.every((sid) => !hidden.has(sid));
        let op = on.length ? Math.max(...on.map((l) => l.opacity)) : (ls[0] ? ls[0].opacity : 1);
        for (const sid of owners) if (opacityOf.has(sid)) op = Math.min(op, opacityOf.get(sid));
        materials.setVisible(oid, layerOn && indivOn);
        materials.setOpacity(oid, op);
      }
    }
    updateSelectBox();
    if (!silent) emit('state');
  }

  async function setLayerVisible(layerId, visible) {
    const l = layers.get(layerId);
    if (!l) return;
    l.visible = visible;
    if (visible && !l.def.kind) await ensureLayerAssets(layerId);
    apply();
    emit('layer', { layerId, visible });
  }

  function setLayerOpacity(layerId, opacity) {
    const l = layers.get(layerId);
    if (!l) return;
    l.opacity = opacity;
    apply({ silent: true });          // 슬라이더를 끄는 동안 목록을 다시 그리지 않는다
  }

  function setStructureVisible(id, visible) {
    if (visible) hidden.delete(id);
    else hidden.add(id);
    apply();
  }

  function setStructureOpacity(id, opacity) {
    if (opacity >= 1) opacityOf.delete(id);
    else opacityOf.set(id, opacity);
    apply({ silent: true });
  }

  // ---------- 선택 ----------
  function select(id) {
    const prev = selected;
    if (prev && !multi.has(prev)) for (const oid of anatomy.objectIdsOf(prev)) materials.setHighlight(oid, 'select', false);
    selected = id && anatomy.has(id) ? id : null;
    if (selected) for (const oid of anatomy.objectIdsOf(selected)) materials.setHighlight(oid, 'select', true);
    if (clipping.state.enabled && clipping.state.scope === 'selected') setClip({});
    updateSelectBox();
    emit('select', { id: selected });
  }

  // ---------- STEP 05-G 다중 선택 ----------
  // 선택 목록은 표시 여부와 별개다(숨긴 구조도 목록에 남는다). 재질·모델을 복제하지 않고 기존 강조 층(select)을 쓴다.
  const multi = new Set();
  let multiMode = false;
  const loadedMeshes = (ids) => ids.flatMap((id) => anatomy.meshesOf(id));
  function paintMulti(id, on) { for (const oid of anatomy.objectIdsOf(id)) materials.setHighlight(oid, 'select', on); }
  function toggleMulti(id) {
    if (!id || !anatomy.has(id)) return false;
    if (multi.has(id)) { multi.delete(id); if (id !== selected) paintMulti(id, false); for (const x of multi) paintMulti(x, true); }
    else { multi.add(id); paintMulti(id, true); }
    emit('multi', { ids: [...multi] });
    return multi.has(id);
  }
  function setMulti(ids) {
    for (const id of multi) if (id !== selected) paintMulti(id, false);
    multi.clear();
    for (const id of ids) if (anatomy.has(id)) { multi.add(id); paintMulti(id, true); }
    emit('multi', { ids: [...multi] });
  }
  function clearMulti() { setMulti([]); if (selected) paintMulti(selected, true); }
  function isolateMany(ids) { materials.clearGhost(); materials.isolateSet(loadedMeshes(ids), 'multi'); emit('state'); }
  function ghostExcept(ids) { materials.clearIsolation(); materials.ghostSet(loadedMeshes(ids), 'multi'); emit('state'); }
  async function focusMany(ids) {
    const need = new Set();
    for (const id of ids) if (!anatomy.objectIdsOf(id).length) for (const a of anatomy.get(id).asset_ids || []) if (!registry.has(a)) need.add(a);
    await runLimited([...need], ensureAsset);
    for (const id of ids) { const ls = layersOf(id); if (ls.length && !ls.some((l) => l.visible)) await setLayerVisible((ls.find((l) => l.id !== 'alternates') || ls[0]).id, true); }
    for (const id of multi) paintMulti(id, true);      // 늦게 불러온 모델도 강조
    const box = boxOfStructures(ids);
    return box.isEmpty() ? false : camera.focusBox(box, {});
  }

  let boxOn = true;      // STEP 05-F: 외곽선을 쓰는 화면에서는 상자를 끈다
  function updateSelectBox() {
    if (!boxOn) { selectBox.visible = false; return; }
    if (!selected || anatomy.objectIdsOf(selected).length === 0) {
      selectBox.visible = false;
      return;
    }
    const box = anatomy.worldBox(selected, true);
    selectBox.visible = !box.isEmpty();
    if (!box.isEmpty()) selectBox.box.copy(box);
  }

  function boxOfStructures(ids) {
    const box = new THREE.Box3();
    for (const id of ids) box.union(anatomy.worldBox(id));
    return box;
  }

  async function focus(id, direction = null) {
    const s = anatomy.get(id);
    if (!s) return false;
    const token = ++focusToken;
    if (anatomy.objectIdsOf(id).length === 0) {
      // 지연 로딩 레이어의 구조면 불러온 뒤 초점
      await runLimited(s.asset_ids.filter((a) => !registry.has(a)), ensureAsset);
    }
    if (token !== focusToken) return false;      // 그 사이 다른 구조를 골랐다
    // 꺼진 레이어의 구조에 초점을 맞추면 그 레이어를 켠다 (구조가 속한 레이어 중 켜진 것이 하나도 없을 때)
    const ls = layersOf(id);
    if (ls.length && !ls.some((l) => l.visible)) await setLayerVisible((ls.find((l) => l.id !== 'alternates') || ls[0]).id, true);
    if (token !== focusToken) return false;
    const box = anatomy.worldBox(id);
    if (box.isEmpty()) return false;
    return camera.focusBox(box, { direction: direction ? camera.directionOf(direction) : null });
  }

  async function view(viewId) {
    const v = (sceneDef.views || []).find((x) => x.id === viewId);
    if (!v) return false;
    for (const l of v.show_layers || []) await setLayerVisible(l, true);
    if (v.targets === 'loaded') return camera.overview({ direction: camera.directionOf(v.direction) });
    // STEP 05-B: 영역 보기(머리·목, 가슴 …)는 장면 좌표 상자로 정의한다 (구조 ID 목록 대신)
    const box = v.box ? new THREE.Box3(new THREE.Vector3(...v.box[0]), new THREE.Vector3(...v.box[1])) : boxOfStructures(v.targets);
    if (box.isEmpty()) return false;
    return camera.focusBox(box, { direction: camera.directionOf(v.direction) });
  }

  // 정면·후면·해부학적 좌/우·상단·사선: 선택 구조가 있으면 그것, 없으면 불러온 전체
  function direction(name) {
    const box = selected ? anatomy.worldBox(selected) : null;
    if (box && !box.isEmpty()) return camera.focusBox(box, { direction: camera.directionOf(name) });
    return camera.preset(name);
  }

  function isolate(id) {
    materials.clearGhost();
    materials.isolateSet(anatomy.meshesOf(id), id);
    emit('state');
  }

  function ghostOthers(id) {
    materials.clearIsolation();
    materials.ghostSet(anatomy.meshesOf(id), id);
    emit('state');
  }

  // STEP 05-B: 계통 단독 표시 — 이 레이어(들)만 켜고 나머지 레이어는 끈다 (개별 숨김 상태는 유지)
  async function soloLayers(ids) {
    const keep = new Set(ids);
    for (const [id, l] of layers) if (!l.def.kind) l.visible = keep.has(id);
    const need = new Set();
    for (const id of keep) assetsOfLayer(id).forEach((a) => need.add(a));
    await runLimited([...need].filter((a) => !registry.has(a)), ensureAsset);
    apply();
    emit('layer', { solo: [...keep] });
  }

  // STEP 05-B: 선택 구조 주변만 보기 — 선택 구조 상자를 키운 범위와 겹치는 구조만 남긴다(격리 층 사용, 전체 복원으로 해제)
  function neighbors(id, grow = 0.6) {
    const box = anatomy.worldBox(id);
    if (box.isEmpty()) return 0;
    const size = box.getSize(new THREE.Vector3());
    const pad = Math.max(size.x, size.y, size.z) * grow + 0.02;
    box.expandByScalar(pad);
    const keep = [...anatomy.meshesOf(id)];
    let count = 1;
    const vol = (b) => { const v = b.getSize(new THREE.Vector3()); return Math.max(v.x, 1e-3) * Math.max(v.y, 1e-3) * Math.max(v.z, 1e-3); };
    const limit = vol(box) * 8;      // 주변 범위보다 훨씬 큰 구조(피부·전신 근막·긴 혈관)는 "주변"으로 치지 않는다
    for (const s of anatomy.list()) {
      if (s.kind === 'group' || s.anatomical_id === id) continue;
      const b = anatomy.worldBox(s.anatomical_id, true);
      if (!b.isEmpty() && b.intersectsBox(box) && vol(b) <= limit) { keep.push(...anatomy.meshesOf(s.anatomical_id)); count += 1; }
    }
    materials.clearGhost();
    materials.isolateSet(keep, `near:${id}`);
    emit('state');
    return count;
  }

  // 전체 복원: 격리·고스트·개별 숨김·개별 투명도 해제 (레이어 설정은 유지)
  function restoreAll() {
    materials.clearIsolation();
    materials.clearGhost();
    defaultHidden();
    opacityOf.clear();
    apply();
  }

  function setClip(changes) {
    const ids = [...new Set([...(selected ? anatomy.objectIdsOf(selected) : []), ...[...multi].flatMap((x) => anatomy.objectIdsOf(x))])];
    return clipping.set({ ...changes, targetIds: ids, targetId: null });
  }

  return {
    loadScene,
    start,
    ensureAsset,
    setLayerVisible,
    setLayerOpacity,
    setStructureVisible,
    setStructureOpacity,
    select,
    focus,
    view,
    direction,
    isolate,
    ghostOthers,
    restoreAll,
    soloLayers,
    presetLayers: (ids) => { layerPreset = new Set(ids); },
    setSelectBox(on) { boxOn = on; updateSelectBox(); },
    snapshot,
    restoreSnapshot,
    setStructuresVisible,
    layoutCompare,
    failedAssets: () => [...failed.entries()].map(([id, f]) => ({ asset_id: id, ...f })),
    loadingAssets: () => [...loading.keys()],
    retryFailed: async () => { const ids = [...failed.keys()]; await runLimited(ids, ensureAsset); apply(); return ids.length; },
    hiddenList: () => [...hidden],
    neighbors,
    layersOf: (id) => layersOf(id).map((l) => l.id),
    assetsOfLayer,
    setClip,
    apply,
    resolveTargets: (target) => (anatomy.has(target) ? anatomy.objectIdsOf(target) : []),
    focusObjects: (ids) => {
      const box = new THREE.Box3();
      for (const oid of ids) for (const m of registry.meshesOf(oid)) box.expandByObject(m);
      return camera.focusBox(box);
    },
    layersList: () => [...layers.entries()].map(([id, l]) => ({ id, ...l.def, visible: l.visible, opacity: l.opacity })),
    layerState: (id) => layers.get(id),
    isHidden: (id) => hidden.has(id),
    toggleMulti, setMulti, clearMulti, isolateMany, ghostExcept, focusMany,
    multiList: () => [...multi],
    isMulti: (id) => multi.has(id),
    setMultiMode(v) { multiMode = !!v; emit('multi', { ids: [...multi], mode: multiMode }); },
    get multiMode() { return multiMode; },
    opacityOf: (id) => opacityOf.get(id) ?? 1,
    tick: () => { if (selected) updateSelectBox(); },
    onChange(fn) { listeners.add(fn); },
    get selected() { return selected; },
    get scene() { return sceneDef; },
  };
}
