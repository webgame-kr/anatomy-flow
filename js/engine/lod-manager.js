// LOD Manager (STEP 04-D): 관찰 거리와 목적에 따라 같은 구조의 세부 수준(LOD) 모델을 바꾼다.
// - LOD 0: 확대·세부 / 1: 일반 장기 관찰 / 2: 전신 관찰 / 3: 간략한 배경
// - 매니페스트의 lod_groups에 실제로 있는 수준만 쓴다. 없는 수준을 자동으로 만들지 않는다.
// - 고해상도(가장 낮은 번호) 유지: 선택된 구조, 카메라 초점·추적 대상, 단면 관찰 중, 현재 학습 대상(pin), Actor가 지나가는 구조(pin)
// - 바꿀 때 같은 레지스트리 ID(lod_group)와 같은 노드 이름으로 다시 등록한다 → anatomical_id·Anchor·Path(object_local)·상태 색이 이어진다.
//   (LOD 모델의 노드 이름·원점·축이 LOD0과 같은지는 tools/blender/make_lod.py가 측정해 meta에 적었다)
// - 판단은 0.25초마다. 화면에 차지하는 크기(반지름 ÷ 거리) 기준이며, 경계에서 왕복하지 않게 15% 여유를 둔다.

import * as THREE from 'three';
import { boxOf } from './object-registry.js';

const THRESHOLDS = [0.45, 0.2, 0.08];   // 화면 크기 비율: 이보다 크면 해당 수준 (0, 1, 2), 아니면 3

export function createLodManager({ streaming, cache, registry, materials, camera3d, selection = null, cameraCtl = null, clipping = null, addModel, removeModel, log = () => {} }) {
  const groups = new Map();    // lod_group → { levels: [asset], current, registryId, busy, pins:Set }
  const listeners = new Set();
  let distanceScale = 1;       // 품질: 클수록 고해상도를 더 오래 유지
  let acc = 0;
  let enabled = true;
  const swaps = [];            // 기록

  function emit(kind, data) { for (const fn of listeners) fn(kind, data); }

  // 이미 장면에 놓인 LOD 그룹을 관리 대상으로 등록
  function track(groupId, currentAssetId) {
    const levels = streaming.query.lodLevels(groupId);
    if (levels.length < 2) return false;
    const cur = levels.find((a) => a.asset_id === currentAssetId) || levels[0];
    groups.set(groupId, { levels, current: cur.lod_level, currentAsset: cur.asset_id, registryId: groupId, busy: false, pins: new Set() });
    return true;
  }

  function pinned(g) {
    if (g.pins.size) return true;
    const id = g.registryId;
    const under = (x) => !!x && (x === id || x.startsWith(`${id}/`));
    if (selection && under(selection.selectedId)) return true;
    if (cameraCtl && under(cameraCtl.followTarget)) return true;
    if (clipping && typeof clipping.planes === 'function' && clipping.planes()) return true;
    return false;
  }

  function desiredLevel(g) {
    const available = g.levels.map((a) => a.lod_level);
    if (pinned(g)) return available[0];
    const entry = registry.get(g.registryId);
    if (!entry) return g.current;
    const sphere = boxOf(entry.object3D, false).getBoundingSphere(new THREE.Sphere());
    const dist = Math.max(1e-3, camera3d.position.distanceTo(sphere.center));
    const ratio = (sphere.radius / dist) * distanceScale;
    let want = 3;
    for (let i = 0; i < THRESHOLDS.length; i += 1) {
      // 지금보다 높은 해상도로 갈 때는 기준을 15% 더 넘어야 한다 (왕복 방지)
      const th = THRESHOLDS[i] * (i < g.current ? 1.15 : 0.87);
      if (ratio >= th) { want = i; break; }
    }
    // 있는 수준 중 가장 가까운 것 (원하는 수준이 없으면 더 세밀한 쪽을 쓴다)
    let best = available[0];
    for (const l of available) if (l <= want) best = l;
    return best;
  }

  async function swap(groupId, level, reason = 'distance') {
    const g = groups.get(groupId);
    if (!g || g.busy || g.current === level) return false;
    const target = g.levels.find((a) => a.lod_level === level);
    if (!target) return false;
    g.busy = true;
    const t0 = performance.now();
    const session = streaming.session;
    try {
      const res = await cache.acquire(target.asset_id, { url: target.url, bytes: target.file_size, priority: 2, isCurrent: () => session === streaming.session && groups.has(groupId) });
      if (!res) return false;
      const old = registry.get(g.registryId);
      if (!old) { cache.release(target.asset_id); return false; }
      // 상태 옮기기: 변환, 표시, 상태 색·투명도 (노드 이름이 같아 ID가 같다)
      const carried = {};
      for (const id of registry.ids()) if (id === g.registryId || id.startsWith(`${g.registryId}/`)) carried[id] = materials.getState(id);
      const pos = old.object3D.position.clone();
      const quat = old.object3D.quaternion.clone();
      const scl = old.object3D.scale.clone();
      const parent = old.object3D.parent;
      const prevAsset = g.currentAsset;
      // 선택·추적 대상이 이 구조 안이면 바꾼 뒤 다시 잡는다 (노드 ID가 같다)
      const under = (x) => !!x && (x === g.registryId || x.startsWith(`${g.registryId}/`));
      const keepSelected = selection && under(selection.selectedId) ? selection.selectedId : null;
      removeModel(g.registryId);
      cache.release(prevAsset);
      const regId = addModel(res, groupId, { display_name: target.display_name, keepTransform: true });
      const entry = registry.get(regId);
      if (entry) {
        if (parent && entry.object3D.parent !== parent) parent.add(entry.object3D);
        entry.object3D.position.copy(pos); entry.object3D.quaternion.copy(quat); entry.object3D.scale.copy(scl);
        entry.object3D.updateMatrixWorld(true);
      }
      for (const [id, st] of Object.entries(carried)) if (st && registry.has(id)) materials.setState(id, st);
      if (keepSelected && registry.has(keepSelected)) selection.select(keepSelected);
      streaming.replacePlaced(prevAsset, target.asset_id, regId);
      const from = g.current;
      g.current = level;
      g.currentAsset = target.asset_id;
      const ms = Math.round((performance.now() - t0) * 10) / 10;
      swaps.push({ group: groupId, from, to: level, reason, ms, triangles: target.triangles });
      if (swaps.length > 50) swaps.shift();
      emit('swap', { group: groupId, from, to: level, asset_id: target.asset_id, ms, registryId: regId });
      return true;
    } finally {
      g.busy = false;
    }
  }

  function tick(dt) {
    if (!enabled || !groups.size) return;
    acc += dt;
    if (acc < 0.25) return;
    acc = 0;
    for (const [id, g] of groups) {
      if (g.busy) continue;
      const want = desiredLevel(g);
      if (want !== g.current) swap(id, want, pinned(g) ? 'pinned' : 'distance');
    }
  }

  return {
    track,
    untrack: (id) => groups.delete(id),
    clear: () => groups.clear(),
    tick,
    swap,
    pin(groupId, reason) { const g = groups.get(groupId); if (g) g.pins.add(reason); },
    unpin(groupId, reason) { const g = groups.get(groupId); if (g) g.pins.delete(reason); },
    setDistanceScale(s) { if (s > 0) distanceScale = s; },
    setEnabled(on) { enabled = !!on; },
    current: (id) => { const g = groups.get(id); return g ? { level: g.current, asset_id: g.currentAsset, levels: g.levels.map((a) => a.lod_level), pinned: pinned(g), busy: g.busy } : null; },
    groupIds: () => [...groups.keys()],
    swaps: () => swaps.slice(),
    onChange(fn) { listeners.add(fn); return () => listeners.delete(fn); },
  };
}
