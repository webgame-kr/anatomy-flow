// STEP 05-G 단면 마개: 단면 평면과 메시 삼각형의 교차선을 실제로 구해 닫힌 윤곽에 평면 마개를 만든다.
// - 마개는 시각 절단면이다. 조직층·구조로 등록하지 않고(객체 레지스트리에 없음) 선택되지 않는다.
// - 닫힌 윤곽만 채운다(짝홀 규칙 → 벽이 있는 모델은 가운데가 비어 보인다). 열린 윤곽은 채우지 않고 개수만 센다.
// - 내강이 있는 기관을 표면 하나로 나타낸 모델(혈관·장관·심장 내강: capMode hollow)은 조직 색으로 채우지 않는다 → 어두운 색(속 빈 공간 표시).
// - 슬라이더를 끄는 동안은 이전 마개를 숨기고, 멈춘 뒤(120ms) 나눠서 다시 만든다.
import * as THREE from 'three';
import { isShown } from './object-registry.js';

const MAX_TRI = 4000000;       // 한 번에 검사할 삼각형 한도
const DELAY = 120;

export function createSectionCaps({ scene, registry, clipping }) {
  const group = new THREE.Group();
  group.name = 'section-caps';
  scene.add(group);
  const mats = new Map();
  let enabled = true;
  let timer = null;
  let token = 0;
  let last = { caps: 0, open: 0, skipped: 0, hollow: 0, ms: 0, done: true };
  const A = new THREE.Vector3(); const B = new THREE.Vector3(); const C = new THREE.Vector3();

  function clear() { for (const m of [...group.children]) { group.remove(m); m.geometry.dispose(); } }
  function matFor(color, planes, hollow) {
    const k = `${color}|${planes.map((p) => `${p.normal.toArray().map((v) => v.toFixed(2))}`).join(';')}|${hollow}`;
    let m = mats.get(k);
    if (!m) { m = new THREE.MeshStandardMaterial({ color, roughness: 0.75, metalness: 0, side: THREE.DoubleSide, envMapIntensity: 0.4, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }); mats.set(k, m); }
    m.clippingPlanes = planes;
    return m;
  }

  // 메시 하나를 평면으로 자른 선분(장면 좌표) → 닫힌 윤곽
  function sliceMesh(mesh, plane) {
    const g = mesh.geometry;
    const pos = g.attributes.position;
    const idx = g.index;
    const n = (idx ? idx.count : pos.count) / 3;
    const mw = mesh.matrixWorld;
    const cnt = pos.count;
    const d = new Float32Array(cnt);
    const w = new Float32Array(cnt * 3);
    const e = mw.elements;
    const { normal: N, constant: K } = plane;
    for (let i = 0; i < cnt; i += 1) {
      const x = pos.getX(i); const y = pos.getY(i); const z = pos.getZ(i);
      const wx = e[0] * x + e[4] * y + e[8] * z + e[12];
      const wy = e[1] * x + e[5] * y + e[9] * z + e[13];
      const wz = e[2] * x + e[6] * y + e[10] * z + e[14];
      w[i * 3] = wx; w[i * 3 + 1] = wy; w[i * 3 + 2] = wz;
      let s = N.x * wx + N.y * wy + N.z * wz + K;
      if (Math.abs(s) < 1e-9) s = 1e-9;      // 평면 위의 점은 한쪽으로 밀어 겹선을 피한다
      d[i] = s;
    }
    const segs = [];
    const cut = (i, j) => { const t = d[i] / (d[i] - d[j]); return [w[i * 3] + (w[j * 3] - w[i * 3]) * t, w[i * 3 + 1] + (w[j * 3 + 1] - w[i * 3 + 1]) * t, w[i * 3 + 2] + (w[j * 3 + 2] - w[i * 3 + 2]) * t]; };
    for (let t = 0; t < n; t += 1) {
      const a = idx ? idx.getX(t * 3) : t * 3; const b = idx ? idx.getX(t * 3 + 1) : t * 3 + 1; const c = idx ? idx.getX(t * 3 + 2) : t * 3 + 2;
      const sa = d[a] > 0; const sb = d[b] > 0; const sc = d[c] > 0;
      if (sa === sb && sb === sc) continue;
      const pts = [];
      if (sa !== sb) pts.push(a < b ? cut(a, b) : cut(b, a));
      if (sb !== sc) pts.push(b < c ? cut(b, c) : cut(c, b));
      if (sc !== sa) pts.push(c < a ? cut(c, a) : cut(a, c));
      if (pts.length === 2) segs.push(pts);
    }
    return segs;
  }

  function loops(segs, size) {
    // 끝점을 격자에 맞춰 이어 붙인다(중복 정점·부동소수 오차)
    const q = Math.max(size * 1e-5, 1e-7);
    const key = (p) => `${Math.round(p[0] / q)},${Math.round(p[1] / q)},${Math.round(p[2] / q)}`;
    const at = new Map();
    segs.forEach((s, i) => { s.k = [key(s[0]), key(s[1])]; if (s.k[0] === s.k[1]) { s.used = true; return; } for (const k of s.k) { if (!at.has(k)) at.set(k, []); at.get(k).push(i); } });
    const closed = []; let open = 0;
    for (const s0 of segs) {
      if (s0.used) continue;
      s0.used = true;
      const pts = [s0[0], s0[1]];
      const start = s0.k[0]; let cur = s0.k[1]; let ok = false;
      for (let guard = 0; guard < segs.length + 2; guard += 1) {
        if (cur === start) { ok = true; break; }
        const nx = (at.get(cur) || []).find((i) => !segs[i].used);
        if (nx === undefined) break;
        const s = segs[nx]; s.used = true;
        if (s.k[0] === cur) { pts.push(s[1]); cur = s.k[1]; } else { pts.push(s[0]); cur = s.k[0]; }
      }
      if (ok && pts.length > 3) { pts.pop(); closed.push(pts); } else if (pts.length > 6) open += 1;
    }
    return { closed, open };
  }

  function capGeometry(closed, plane) {
    const N = plane.normal;
    const U = new THREE.Vector3(Math.abs(N.x) > 0.8 ? 0 : 1, Math.abs(N.x) > 0.8 ? 1 : 0, 0).cross(N).normalize();
    const V = new THREE.Vector3().crossVectors(N, U);
    const to2 = (p) => new THREE.Vector2(p[0] * U.x + p[1] * U.y + p[2] * U.z, p[0] * V.x + p[1] * V.y + p[2] * V.z);
    const L = closed.map((pts) => { const c = pts.map(to2); return { pts, c, area: Math.abs(THREE.ShapeUtils.area(c)) }; }).filter((l) => l.area > 1e-12).sort((a, b) => b.area - a.area);
    const inside = (pt, poly) => { let r = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i, i += 1) if ((poly[i].y > pt.y) !== (poly[j].y > pt.y) && pt.x < (poly[j].x - poly[i].x) * (pt.y - poly[i].y) / (poly[j].y - poly[i].y) + poly[i].x) r = !r; return r; };
    L.forEach((l, i) => { l.parent = -1; l.depth = 0; for (let j = i - 1; j >= 0; j -= 1) if (inside(l.c[0], L[j].c)) { l.parent = j; l.depth = L[j].depth + 1; break; } });
    const verts = []; const index = [];
    L.forEach((l, i) => {
      if (l.depth % 2) return;                 // 짝홀: 홀수 깊이는 구멍
      const holes = L.filter((h) => h.parent === i && h.depth === l.depth + 1);
      const contour = THREE.ShapeUtils.isClockWise(l.c) ? { c: [...l.c].reverse(), p: [...l.pts].reverse() } : { c: l.c, p: l.pts };
      const hs = holes.map((h) => (THREE.ShapeUtils.isClockWise(h.c) ? { c: h.c, p: h.pts } : { c: [...h.c].reverse(), p: [...h.pts].reverse() }));
      const tri = THREE.ShapeUtils.triangulateShape(contour.c, hs.map((h) => h.c));
      const all = [contour.p, ...hs.map((h) => h.p)].flat();
      const base = verts.length / 3;
      for (const p of all) verts.push(p[0], p[1], p[2]);
      for (const t of tri) index.push(base + t[0], base + t[1], base + t[2]);
    });
    if (!index.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(verts, 3));
    const nn = new Float32Array(verts.length);
    for (let i = 0; i < nn.length; i += 3) { nn[i] = -N.x; nn[i + 1] = -N.y; nn[i + 2] = -N.z; }
    g.setAttribute('normal', new THREE.BufferAttribute(nn, 3));
    g.setIndex(index);
    return g;
  }

  async function build() {
    const my = (token += 1);
    clear();
    const planes = clipping.planes ? clipping.planes() : [];
    if (!enabled || !clipping.state.enabled || !planes.length) { last = { caps: 0, open: 0, skipped: 0, hollow: 0, ms: 0, done: true }; return last; }
    const t0 = performance.now();
    const res = { caps: 0, open: 0, skipped: 0, hollow: 0, meshes: 0, ms: 0, done: false };
    let tris = 0; let slice = performance.now();
    const meshes = registry.allMeshes().filter((m) => {
      if (!isShown(m) || m.isInstancedMesh || m.isSkinnedMesh) return false;
      const mt = [].concat(m.material)[0];
      return mt && mt.clippingPlanes && mt.clippingPlanes.length && mt.opacity > 0.6 && !(mt.medU && mt.medU.uGhost.value > 0.5) && !mt.medMotion;
    });
    for (const m of meshes) {
      const mt = [].concat(m.material)[0];
      const mode = mt.medU ? mt.medU.uCapMode.value : 1;
      if (mode === 0) continue;      // 0 none · 1 solid · 2 hollow (material-library cap_mode)
      if (!m.geometry.boundingBox) m.geometry.computeBoundingBox();
      const box = m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld);
      for (const pl of planes) {
        if (!pl.intersectsBox(box)) continue;
        const nt = (m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count) / 3;
        if (tris + nt > MAX_TRI) { res.skipped += 1; continue; }
        tris += nt; res.meshes += 1;
        const { closed, open } = loops(sliceMesh(m, pl), box.getSize(new THREE.Vector3()).length());
        res.open += open ? 1 : 0;
        if (closed.length && (!open || closed.length >= open)) {
          const g = capGeometry(closed, pl);
          if (g) {
            const hollow = mode === 2;
            const color = `#${new THREE.Color(mt.med && mt.med.cap ? mt.med.cap : `#${mt.color.getHexString()}`).multiplyScalar(hollow ? 0.35 : 1).getHexString()}`;
            const cap = new THREE.Mesh(g, matFor(color, planes.filter((x) => x !== pl), hollow));
            cap.renderOrder = 1; cap.raycast = () => {}; cap.name = `cap:${m.name}`;
            cap.userData.hollow = hollow; cap.userData.source = m.name;
            group.add(cap);
            res.caps += 1; if (hollow) res.hollow += 1;
          }
        }
        if (performance.now() - slice > 12) { await new Promise((r) => setTimeout(r, 0)); slice = performance.now(); if (my !== token) return last; }
      }
    }
    res.ms = Math.round(performance.now() - t0); res.done = true; res.triangles = tris;
    last = res;
    return res;
  }
  function schedule() {
    token += 1;
    if (group.children.length) clear();
    last = { ...last, done: false };
    clearTimeout(timer);
    timer = setTimeout(build, DELAY);
  }

  return {
    schedule, build, clear,
    setEnabled(v) { enabled = !!v; schedule(); },
    get enabled() { return enabled; },
    get stats() { return last; },
    get group() { return group; },
    dispose() { clear(); for (const m of mats.values()) m.dispose(); mats.clear(); },
  };
}
