// Instanced Renderer (STEP 04-D): 같은 Geometry + 같은 Material을 쓰는 입자를 InstancedMesh 하나(Draw Call 1)로 그린다.
// - 입자 종류(type)마다 그룹 하나. 재질·투명도·Morph·뼈대가 다른 모델은 같은 그룹에 넣지 않는다(그룹 = 종류).
// - 형태 관찰이 필요한 입자(적혈구 등)는 Mesh(InstancedMesh), 멀리서 보는 분자·신호는 Points로 그린다.
// - 매 프레임 활성 입자를 앞에서부터 채우고 count(또는 drawRange)만 바꾼다. 행렬은 배열에 직접 쓴다(객체 생성 없음).
// - 위치를 바꾼 뒤 Bounding Sphere를 입자 범위로 직접 갱신한다(Frustum Culling이 잘못 잘라내지 않게).
// - Raycast 선택: InstancedMesh의 instanceId → slotMap으로 입자 슬롯을 찾는다(Points는 선택 대상에서 뺀다).

import * as THREE from 'three';

function makeGroup(type, geometry, material, capacity, kind) {
  let object;
  if (kind === 'points') {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(capacity * 3), 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(capacity * 3), 3).setUsage(THREE.DynamicDrawUsage));
    g.setDrawRange(0, 0);
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1);
    object = new THREE.Points(g, material);
  } else {
    object = new THREE.InstancedMesh(geometry, material, capacity);
    object.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    object.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(capacity * 3), 3).setUsage(THREE.DynamicDrawUsage);
    object.count = 0;
    object.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1);
    if (!geometry.boundingSphere) geometry.computeBoundingSphere();
  }
  object.name = `particles:${type}`;
  object.userData.particleGroup = type;
  return { type, kind, object, capacity, slotMap: new Int32Array(capacity), count: 0, geometry, material };
}

export function createInstancedRenderer({ scene, tracker = null }) {
  const root = new THREE.Group();
  root.name = 'particle-layer';
  scene.add(root);
  const groups = new Map();     // type → group
  let totalCapacity = 0;

  function ensure(type, { geometry, material, kind = 'mesh', capacity = 256 }) {
    let g = groups.get(type);
    if (g && g.capacity >= capacity) return g;
    if (g) remove(type);          // 용량이 모자라면 새로 만든다 (드묾: 품질을 올릴 때)
    g = makeGroup(type, geometry, material, capacity, kind);
    root.add(g.object);
    if (tracker) { tracker.retainResource(material); if (kind === 'mesh') tracker.retainResource(geometry); else tracker.retainResource(g.object.geometry); }
    groups.set(type, g);
    totalCapacity += capacity;
    return g;
  }

  function remove(type) {
    const g = groups.get(type);
    if (!g) return false;
    root.remove(g.object);
    if (g.kind === 'mesh') g.object.dispose();   // instanceMatrix·instanceColor 버퍼 해제
    if (tracker) {
      tracker.releaseResource(g.material);
      tracker.releaseResource(g.kind === 'mesh' ? g.geometry : g.object.geometry);
    } else if (g.kind === 'points') g.object.geometry.dispose();
    totalCapacity -= g.capacity;
    groups.delete(type);
    return true;
  }

  function clear() { for (const t of [...groups.keys()]) remove(t); }

  // 매 프레임: 활성 입자를 그룹별로 채운다.
  // pool: createParticlePool().data, active: 활성 슬롯 목록, n: 개수, typeNames: 종류 번호 → 이름
  const counts = new Map();
  function sync(pool, active, n, typeNames) {
    for (const g of groups.values()) { g.count = 0; g._minx = Infinity; g._miny = Infinity; g._minz = Infinity; g._maxx = -Infinity; g._maxy = -Infinity; g._maxz = -Infinity; g._maxs = 0; }
    const { pos, quat, scale, color, type, fade } = pool;
    for (let k = 0; k < n; k += 1) {
      const s = active[k];
      const g = groups.get(typeNames[type[s]]);
      if (!g || g.count >= g.capacity) continue;
      const i = g.count++;
      g.slotMap[i] = s;
      const x = pos[s * 3]; const y = pos[s * 3 + 1]; const z = pos[s * 3 + 2];
      if (x < g._minx) g._minx = x; if (x > g._maxx) g._maxx = x;
      if (y < g._miny) g._miny = y; if (y > g._maxy) g._maxy = y;
      if (z < g._minz) g._minz = z; if (z > g._maxz) g._maxz = z;
      const sc = scale[s] * fade[s];
      if (sc > g._maxs) g._maxs = sc;
      if (g.kind === 'points') {
        const pa = g.object.geometry.attributes.position.array;
        const ca = g.object.geometry.attributes.color.array;
        pa[i * 3] = x; pa[i * 3 + 1] = y; pa[i * 3 + 2] = z;
        ca[i * 3] = color[s * 3]; ca[i * 3 + 1] = color[s * 3 + 1]; ca[i * 3 + 2] = color[s * 3 + 2];
      } else {
        // TRS → 4x4 (열 우선). 쿼터니언 qx,qy,qz,qw
        const m = g.object.instanceMatrix.array;
        const qx = quat[s * 4]; const qy = quat[s * 4 + 1]; const qz = quat[s * 4 + 2]; const qw = quat[s * 4 + 3];
        const x2 = qx + qx; const y2 = qy + qy; const z2 = qz + qz;
        const xx = qx * x2; const xy = qx * y2; const xz = qx * z2;
        const yy = qy * y2; const yz = qy * z2; const zz = qz * z2;
        const wx = qw * x2; const wy = qw * y2; const wz = qw * z2;
        const o = i * 16;
        m[o] = (1 - (yy + zz)) * sc; m[o + 1] = (xy + wz) * sc; m[o + 2] = (xz - wy) * sc; m[o + 3] = 0;
        m[o + 4] = (xy - wz) * sc; m[o + 5] = (1 - (xx + zz)) * sc; m[o + 6] = (yz + wx) * sc; m[o + 7] = 0;
        m[o + 8] = (xz + wy) * sc; m[o + 9] = (yz - wx) * sc; m[o + 10] = (1 - (xx + yy)) * sc; m[o + 11] = 0;
        m[o + 12] = x; m[o + 13] = y; m[o + 14] = z; m[o + 15] = 1;
        const ca = g.object.instanceColor.array;
        ca[i * 3] = color[s * 3]; ca[i * 3 + 1] = color[s * 3 + 1]; ca[i * 3 + 2] = color[s * 3 + 2];
      }
    }
    counts.clear();
    for (const g of groups.values()) {
      const c = g.count;
      counts.set(g.type, c);
      const obj = g.object;
      if (g.kind === 'points') {
        obj.geometry.setDrawRange(0, c);
        if (c > 0) {
          obj.geometry.attributes.position.addUpdateRange(0, c * 3);
          obj.geometry.attributes.position.needsUpdate = true;
          obj.geometry.attributes.color.addUpdateRange(0, c * 3);
          obj.geometry.attributes.color.needsUpdate = true;
        }
      } else {
        obj.count = c;
        if (c > 0) {
          obj.instanceMatrix.addUpdateRange(0, c * 16);
          obj.instanceMatrix.needsUpdate = true;
          obj.instanceColor.addUpdateRange(0, c * 3);
          obj.instanceColor.needsUpdate = true;
        }
      }
      obj.visible = c > 0;
      if (c > 0) {
        // 입자 범위로 Bounding Sphere 갱신 (+ 입자 크기). 부모(root)는 단위 변환이라 그대로 쓴다
        const bs = g.kind === 'points' ? obj.geometry.boundingSphere : obj.boundingSphere;
        bs.center.set((g._minx + g._maxx) / 2, (g._miny + g._maxy) / 2, (g._minz + g._maxz) / 2);
        const dx = g._maxx - g._minx; const dy = g._maxy - g._miny; const dz = g._maxz - g._minz;
        const geoR = g.kind === 'points' ? 0 : (g.geometry.boundingSphere ? g.geometry.boundingSphere.radius : 1);
        bs.radius = Math.sqrt(dx * dx + dy * dy + dz * dz) / 2 + geoR * g._maxs + 1e-4;
      }
    }
    return counts;
  }

  // Raycast로 입자 선택: 맞힌 InstancedMesh의 instanceId → 슬롯
  function pick(raycaster) {
    const meshes = [...groups.values()].filter((g) => g.kind === 'mesh' && g.count > 0 && g.selectable).map((g) => g.object);
    if (!meshes.length) return null;
    const hits = raycaster.intersectObjects(meshes, false);
    if (!hits.length || hits[0].instanceId === undefined) return null;
    const g = groups.get(hits[0].object.userData.particleGroup);
    return { type: g.type, slot: g.slotMap[hits[0].instanceId], instanceId: hits[0].instanceId, point: hits[0].point };
  }

  return {
    root,
    ensure,
    remove,
    clear,
    sync,
    pick,
    capacityOf(type) { const g = groups.get(type); return g ? g.capacity : 0; },
    setSelectable(type, on) { const g = groups.get(type); if (g) g.selectable = !!on; },
    groups: () => [...groups.values()].map((g) => ({ type: g.type, kind: g.kind, capacity: g.capacity, count: g.count })),
    get groupCount() { return groups.size; },
    get capacity() { return totalCapacity; },
    setVisible(on) { root.visible = !!on; },
    dispose() { clear(); scene.remove(root); },
  };
}
