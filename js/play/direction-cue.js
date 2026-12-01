// 다음 방향 단서: 지금 자리에서 다음 목적지로 가는 경로의 앞부분에 작은 화살촉을 흘려보낸다.
// 이미 있는 Path만 쓴다(없으면 그리지 않는다 — 직선으로 잇지 않는다). 장식이라 레지스트리에 등록하지 않고 선택·판정과 무관하다.
import * as THREE from 'three';

const N = 5;
export function createDirectionCue({ scene, paths, camera }) {
  const root = new THREE.Group(); root.visible = false; root.name = 'direction-cue'; scene.add(root);
  const geo = new THREE.ConeGeometry(0.42, 1, 12); geo.rotateX(Math.PI / 2);
  const mat = new THREE.MeshBasicMaterial({ color: 0xf0b44c, transparent: true, opacity: 0.95, depthTest: false, depthWrite: false, toneMapped: false });
  let routes = []; let clock = 0;
  const v = new THREE.Vector3(); const w = new THREE.Vector3();

  function clear() { routes = []; root.visible = false; for (const m of [...root.children]) root.remove(m); }
  // list: [{ path: 그 Edge의 경로, from: 지금 checkpoint, to: 다음 checkpoint }]. 경로가 없는 이동(장면 전환 등)은 그리지 않는다
  function show(list) {
    clear();
    for (const r of list) {
      const b = r.path && r.to && paths.findCheckpoint(r.to); if (!b || b.pathId !== r.path) continue;
      const a = r.from && paths.findCheckpoint(r.from);
      const d1 = b.cp.distance; const d0 = a && a.pathId === r.path ? a.cp.distance : 0;
      if (!(Math.abs(d1 - d0) > 1e-4)) continue;
      const span = Math.sign(d1 - d0) * Math.min(Math.abs(d1 - d0), 0.16);
      const arrows = [];
      for (let i = 0; i < N; i += 1) { const m = new THREE.Mesh(geo, mat); m.renderOrder = 70; m.raycast = () => {}; root.add(m); arrows.push(m); }
      routes.push({ path: b.pathId, d0, span, arrows });
    }
    root.visible = routes.length > 0;
    return routes.length;
  }
  function tick(dt) {
    if (!root.visible) return;
    clock += dt;
    for (const r of routes) for (let i = 0; i < N; i += 1) {
      const k = ((clock * 0.35 + i / N) % 1); const p = paths.pointAt(r.path, r.d0 + r.span * k); const q = paths.pointAt(r.path, r.d0 + r.span * Math.min(1, k + 0.04));
      const m = r.arrows[i]; if (!p || !q) { m.visible = false; continue; }
      m.visible = true; v.copy(p); w.copy(q); m.position.copy(v); if (v.distanceToSquared(w) > 1e-12) m.lookAt(w);
      m.scale.setScalar(camera.position.distanceTo(v) * 0.017 * (0.55 + 0.45 * Math.sin(Math.PI * k)));
    }
  }
  return { show, clear, tick, get count() { return routes.length; } };
}
