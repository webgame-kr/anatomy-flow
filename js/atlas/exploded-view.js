// STEP 05-E Exploded View: 선택 구조의 하위 구성 요소를 중심에서 바깥으로 벌려 보여 준다.
// - 원래 Transform(로컬 위치)을 처음 움직일 때 저장하고, 복원하면 정확히 그 값으로 되돌린다.
// - 벌린 위치는 관찰용이며 해부학 좌표로 저장하지 않는다(Anchor·Path·Registry 데이터는 바꾸지 않음).
// - 분해 중에는 경로 재생·기전 실행을 막는다(isActive로 확인 → 호출 쪽이 먼저 restore).
import * as THREE from 'three';

export function createExplodedView({ anatomy, registry }) {
  const saved = new Map();       // registry object id → 원래 로컬 position(Vector3)
  let target = null;
  let factor = 0;
  const tmpC = new THREE.Vector3();
  const tmpP = new THREE.Vector3();

  // 벌릴 부품: 구조의 하위 구조 중 모델 객체가 있는 것. 없으면 그 구조를 이루는 객체들(여러 노드 구조)
  const sets = new Map();        // 묶음 id → 구조 id 목록(상위 구조가 없는 묶음: 머리뼈 등)
  function parts(id) {
    if (sets.has(id)) return sets.get(id).map((x) => ({ id: x, objects: anatomy.objectIdsOf(x) })).filter((x) => x.objects.length);
    const s = anatomy.get(id);
    if (!s) return [];
    const groups = [];
    const seen = new Set();
    const walk = (cid, depth) => {
      const c = anatomy.get(cid);
      if (!c || depth > 6) return;
      const objs = anatomy.objectIdsOf(cid).filter((o) => !seen.has(o));
      if (c.kind !== 'group' && objs.length) { objs.forEach((o) => seen.add(o)); groups.push({ id: cid, objects: objs }); return; }
      for (const k of c.children || []) walk(k, depth + 1);
    };
    for (const k of s.children || []) walk(k, 1);
    if (groups.length < 2) {
      const objs = anatomy.objectIdsOf(id);
      return objs.length >= 2 ? objs.map((o) => ({ id: o, objects: [o] })) : [];
    }
    return groups;
  }

  function canExplode(id) { return parts(id).length >= 2; }

  // amount: 0(원래 위치) ~ 1.5. 부품 중심 → 전체 중심 방향 벡터 × amount 만큼 옮긴다(월드 기준 → 부모 로컬로 바꿔 적용)
  function set(id, amount) {
    if (target && target !== id) restore();
    const ps = parts(id);
    if (ps.length < 2) return { ok: false, reason: '나눌 하위 구성 요소가 2개 미만입니다.' };
    target = id;
    factor = Math.max(0, Math.min(1.5, amount));
    // 원래 위치 기준으로 계산하기 위해 먼저 되돌린다
    for (const [oid, pos] of saved) { const e = registry.get(oid); if (e) e.object3D.position.copy(pos); }
    for (const p of ps) for (const oid of p.objects) { const e = registry.get(oid); if (e) e.object3D.updateMatrixWorld(true); }
    const whole = new THREE.Box3();
    const boxes = ps.map((p) => {
      const b = new THREE.Box3();
      for (const oid of p.objects) { const e = registry.get(oid); if (e) b.expandByObject(e.object3D); }
      whole.union(b);
      return b;
    });
    whole.getCenter(tmpC);
    const size = whole.getSize(new THREE.Vector3()).length();
    ps.forEach((p, i) => {
      if (boxes[i].isEmpty()) return;
      const dir = boxes[i].getCenter(new THREE.Vector3()).sub(tmpC);
      if (dir.lengthSq() < 1e-10) dir.set(0, 1, 0).multiplyScalar(0.001);
      const off = dir.clone().normalize().multiplyScalar(size * 0.12 * factor).add(dir.multiplyScalar(factor * 0.7));
      for (const oid of p.objects) {
        const e = registry.get(oid);
        if (!e) continue;
        const o = e.object3D;
        if (!saved.has(oid)) saved.set(oid, o.position.clone());
        // 월드 이동량 → 부모 로컬 이동량
        o.getWorldPosition(tmpP);
        tmpP.add(off);
        if (o.parent) o.parent.worldToLocal(tmpP);
        o.position.copy(tmpP);
        o.updateMatrixWorld(true);
      }
    });
    return { ok: true, parts: ps.length, factor };
  }

  // 벌린 상태의 전체 상자(카메라 맞춤용)
  function bounds() {
    const b = new THREE.Box3();
    if (target) for (const p of parts(target)) for (const oid of p.objects) { const e = registry.get(oid); if (e) b.expandByObject(e.object3D); }
    return b;
  }

  function restore() {
    for (const [oid, pos] of saved) {
      const e = registry.get(oid);
      if (e) { e.object3D.position.copy(pos); e.object3D.updateMatrixWorld(true); }
    }
    saved.clear();
    target = null;
    factor = 0;
  }

  // 객체가 레지스트리에서 빠지면(장면 전환) 기록도 버린다
  registry.onChange((kind) => { if (kind === 'structure') for (const oid of [...saved.keys()]) if (!registry.has(oid)) saved.delete(oid); });

  return {
    set, restore, bounds, canExplode, parts,
    addSet(id, ids) { sets.set(id, ids); },
    get isActive() { return saved.size > 0; },
    get target() { return target; },
    get factor() { return factor; },
    savedPositions: () => [...saved.entries()].map(([k, v]) => [k, v.toArray()]),
  };
}
