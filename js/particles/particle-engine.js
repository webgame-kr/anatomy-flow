// Particle Engine (STEP 04-D): 배경 입자(Background Particle)를 대량으로 움직이고 그린다.
// - Hero Actor(actor-manager, 학습·카메라·Checkpoint와 연결)와 분리된 층이다. Object Registry에 등록하지 않는다.
//   → 입자를 줄이거나 지워도 Python 학습 상태·판정·Checkpoint에 영향이 없다.
// - 이동은 기존 Path Engine의 곡선을 표본표(LUT)로 바꿔 쓴다(경로 데이터·검증 상태는 그대로).
// - 움직임은 교육용 연출이다. 유체역학, 화학 반응, 분자 동역학을 계산하지 않는다.
// - 생리 값(Python)과 화면 입자 수·크기·속도를 분리한다: 품질(density)은 화면 개수만 바꾼다.
//
// 이동 방식(motion.mode): path, directional, wander, seek, diffuse, disperse, still
//   path: 경로 이동 (끝에서 end: die|stop|loop|branch, branch는 motion.next[path_id] = [{path_id, weight}])
//   directional: 방향 이동 / wander: 영역 안 무작위 이동 / seek: 목표 접근(도착 뒤 end: stop|die|bind)
//   diffuse: 개념적 확산(무작위 + 목표 쪽 약한 이동) / disperse: 중심에서 흩어짐 / still: 제자리

import * as THREE from 'three';
import { ACTOR_MODELS, rbcGeometry } from '../motion/actor-manager.js';
import { createParticlePool, createRng, MODE, END } from './particle-pool.js';
import { createInstancedRenderer } from './instanced-renderer.js';
import { validateEmitter, createEmitterState, emitCount } from './particle-emitter.js';

// 입자 종류 표: render(mesh|points), model(ACTOR_MODELS 형태 재사용) 또는 make, 기본 색, 시각 상태별 색, 표시 크기(m)
export const PARTICLE_TYPES = {
  red_blood_cell: { name_ko: '적혈구 (교육용 형태)', render: 'mesh', model: 'rbc', size: 0.006, color: '#c7253e', states: { oxygenated: '#d62839', deoxygenated: '#8a1c3c' }, orient: 'tangent' },
  white_blood_cell: { name_ko: '백혈구 (단순 형태)', render: 'mesh', model: 'wbc', size: 0.009, color: '#eef0f4', states: { activated: '#b9d7ff' } },
  platelet: { name_ko: '혈소판 (단순 형태)', render: 'mesh', model: 'platelet', size: 0.003, color: '#f0c27a', states: { activated: '#e08a2c' } },
  lymph: { name_ko: '림프액 입자 (표시용)', render: 'points', size: 0.004, color: '#f3e7a1' },
  oxygen: { name_ko: '산소 (표시용)', render: 'points', size: 0.004, color: '#2f8cff' },
  carbon_dioxide: { name_ko: '이산화탄소 (표시용)', render: 'points', size: 0.004, color: '#9aa0a6' },
  nutrient: { name_ko: '영양소 (표시용)', render: 'mesh', model: 'nutrient', size: 0.003, color: '#46a758' },
  water: { name_ko: '수분 (표시용)', render: 'points', size: 0.003, color: '#7cc7ff' },
  electrolyte: { name_ko: '전해질 (표시용)', render: 'points', size: 0.003, color: '#ffb224', states: { sodium: '#ffb224', potassium: '#a35ee0' } },
  hormone: { name_ko: '호르몬 (표시용)', render: 'mesh', model: 'hormone', size: 0.004, color: '#8e4ec6' },
  neurotransmitter: { name_ko: '신경전달물질 (표시용)', render: 'points', size: 0.003, color: '#ffd23f', states: { bound: '#46a758' } },
  enzyme: { name_ko: '효소 (표시용)', render: 'mesh', model: 'marker', size: 0.004, color: '#f5d90a' },
  antigen: { name_ko: '항원 (표시용)', render: 'mesh', model: 'food', size: 0.003, color: '#e5484d' },
  antibody: { name_ko: '항체 (표시용)', render: 'points', size: 0.004, color: '#3e63dd', states: { bound: '#46a758' } },
  drug: { name_ko: '약물 분자 (표시용)', render: 'points', size: 0.003, color: '#12a594' },
  custom: { name_ko: '사용자 정의 (표시용)', render: 'points', size: 0.004, color: '#ffffff' },
};

const LUT_N = 128;

// 배경 입자용 형태: Hero Actor(actor-manager)와 같은 모양을 쓰되 분할 수를 줄인다(입자 수 × 삼각형 수가 커지므로).
// 적혈구는 같은 Evans–Fung 단면 식으로 만든다(Hero 약 4,000 삼각형 → 배경 약 260 삼각형).
const PARTICLE_GEOMETRY = {
  rbc: () => rbcGeometry(5, 12),
};
const isNum = (n) => typeof n === 'number' && Number.isFinite(n);
const isVec3 = (v) => Array.isArray(v) && v.length === 3 && v.every(isNum);

export const PARTICLE_ACTIONS = ['particle_spawn', 'particle_remove', 'emitter_start', 'emitter_stop', 'emitter_pause', 'emitter_set_rate',
  'particle_set_state', 'particle_set_path', 'particle_clear', 'particle_quality'];
export const QUALITY_NAMES = ['low', 'medium', 'high', 'ultra', 'auto'];

export function createParticleEngine({ scene, paths = null, registry = null, tracker = null, log = () => {}, seed = 1, maxParticles = 5000 }) {
  const pool = createParticlePool(256);
  const d = pool.data;
  const renderer = createInstancedRenderer({ scene, tracker });
  const rng = createRng(seed);
  const types = { ...PARTICLE_TYPES };
  const typeNames = [];          // 번호 → 종류 이름
  const typeIndex = new Map();
  const typeColors = new Map();  // 종류 → {default: [r,g,b], 상태: [r,g,b]}
  const emitters = new Map();    // emitter_id → 실행 상태
  const emitterList = [];        // 번호 → 실행 상태 (pool.emitter 값)
  const luts = new Map();        // path_id → {pos, tan, length}
  const motions = [];            // 번호 → motion 정의 (emitter별)
  const listeners = new Set();
  const stats = { spawned: 0, slotsUsed: 0, lastUpdateMs: 0, peak: 0 };
  const ensured = new Set();     // 그룹을 만든 입자 종류
  const motionKeys = new Map();  // particle_spawn motion 정의 → 번호 (같은 정의를 다시 쓰기)
  let density = 1;               // 그래픽 품질 배율
  let limit = maxParticles;      // 최대 활성 입자 수 (품질)
  let paused = false;
  let session = 0;
  const tmp = new THREE.Vector3();
  const tmp2 = new THREE.Vector3();
  const col = new THREE.Color();

  if (paths && paths.onChange) {
    paths.onChange((kind, info) => {
      if (kind === 'rebuild' || kind === 'change' || kind === 'move') { if (info && info.id) luts.delete(info.id); }
      if (kind === 'load') luts.clear();
    });
  }

  function emit(kind, data) { for (const fn of listeners) fn(kind, data); }

  function rgbOf(hex) { col.set(hex); return [col.r, col.g, col.b]; }

  function registerType(name, def) {
    types[name] = def;
    if (!typeIndex.has(name)) { typeIndex.set(name, typeNames.length); typeNames.push(name); }
    const c = { default: rgbOf(def.color || '#ffffff') };
    for (const [k, v] of Object.entries(def.states || {})) c[k] = rgbOf(v);
    typeColors.set(name, c);
  }
  for (const [name, def] of Object.entries(types)) registerType(name, def);

  // 그룹(InstancedMesh/Points)은 처음 쓰일 때 만든다
  const geoCache = new Map();
  function groupFor(name) {
    const def = types[name];
    ensured.add(name);
    const cap = Math.max(64, Math.min(limit, 20000));
    if (renderer.capacityOf(name) >= cap) return null;   // 이미 충분한 그룹이 있다 (재질을 새로 만들지 않음)
    if (def.render === 'points') {
      const mat = new THREE.PointsMaterial({ size: def.size * 1.0, sizeAttenuation: true, vertexColors: true, transparent: true, opacity: 0.9, depthWrite: false });
      mat.name = `particles:${name}`;
      // 둥근 점: 텍스처 없이 셰이더에서 원 밖 픽셀을 버린다 (Texture 수가 늘지 않는다)
      mat.onBeforeCompile = (shader) => {
        shader.fragmentShader = shader.fragmentShader.replace('void main() {', 'void main() {\n\tif ( length( gl_PointCoord - vec2( 0.5 ) ) > 0.5 ) discard;');
      };
      mat.customProgramCacheKey = () => 'nf-round-points';
      return renderer.ensure(name, { geometry: null, material: mat, kind: 'points', capacity: cap });
    }
    if (!geoCache.has(def.model)) {
      const make = PARTICLE_GEOMETRY[def.model] || (ACTOR_MODELS[def.model] || ACTOR_MODELS.marker).make;
      geoCache.set(def.model, make());
    }
    const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5, metalness: 0 });
    mat.name = `particles:${name}`;
    const g = renderer.ensure(name, { geometry: geoCache.get(def.model), material: mat, kind: 'mesh', capacity: cap });
    renderer.setSelectable(name, !!def.selectable);
    return g;
  }

  // ---------- 경로 표본표 (LUT) ----------
  function lutOf(pathId) {
    if (luts.has(pathId)) return luts.get(pathId);
    if (!paths || !paths.has(pathId)) return null;
    const length = paths.length(pathId);
    if (!(length > 0)) return null;
    const pos = new Float32Array(LUT_N * 3);
    const tan = new Float32Array(LUT_N * 3);
    for (let i = 0; i < LUT_N; i += 1) {
      const dist = (i / (LUT_N - 1)) * length;
      if (!paths.pointAt(pathId, dist, tmp)) return null;
      paths.tangentAt(pathId, dist, tmp2);
      pos.set([tmp.x, tmp.y, tmp.z], i * 3);
      tan.set([tmp2.x, tmp2.y, tmp2.z], i * 3);
    }
    const lut = { pos, tan, length, pathId };
    luts.set(pathId, lut);
    return lut;
  }
  const pathSlots = [];          // 번호 → path_id
  const pathSlotOf = new Map();
  function pathSlot(id) {
    if (!pathSlotOf.has(id)) { pathSlotOf.set(id, pathSlots.length); pathSlots.push(id); }
    return pathSlotOf.get(id);
  }

  function resolvePoint(spec, out) {
    if (!spec) return null;
    if (isVec3(spec)) return out.set(spec[0], spec[1], spec[2]);
    if (typeof spec === 'string') return paths ? paths.resolvePoint({ anchor_id: spec }, out) : null;
    if (paths) return paths.resolvePoint(spec, out);
    return isVec3(spec.position) ? out.set(...spec.position) : null;
  }

  function objectOf(id) {
    if (!registry || !id || !registry.has(id)) return null;
    return registry.get(id).object3D || null;
  }

  // ---------- 생성 ----------
  function setQuatFromDir(s, x, y, z) {
    // +Z → (x,y,z) 회전
    const w = 1 + z;
    if (w < 1e-6) { d.quat[s * 4] = 1; d.quat[s * 4 + 1] = 0; d.quat[s * 4 + 2] = 0; d.quat[s * 4 + 3] = 0; return; }
    const qx = -y; const qy = x;
    const n = Math.sqrt(qx * qx + qy * qy + w * w);
    d.quat[s * 4] = qx / n; d.quat[s * 4 + 1] = qy / n; d.quat[s * 4 + 2] = 0; d.quat[s * 4 + 3] = w / n;
  }
  function randomQuat(s) {
    const u1 = rng.next(); const u2 = rng.next() * Math.PI * 2; const u3 = rng.next() * Math.PI * 2;
    const a = Math.sqrt(1 - u1); const b = Math.sqrt(u1);
    d.quat[s * 4] = a * Math.sin(u2); d.quat[s * 4 + 1] = a * Math.cos(u2); d.quat[s * 4 + 2] = b * Math.sin(u3); d.quat[s * 4 + 3] = b * Math.cos(u3);
  }

  function pickPath(list) {
    if (!list || !list.length) return null;
    let total = 0;
    for (const p of list) total += p.weight;
    let r = rng.next() * total;
    for (const p of list) { r -= p.weight; if (r <= 0) return p.path_id; }
    return list[list.length - 1].path_id;
  }

  function surfacePoint(obj, out) {
    // 표면 객체의 임의 정점(교육용 표면 근사). 정점 수가 많아도 한 번 고르는 비용만 든다
    let mesh = null;
    obj.traverse((o) => { if (!mesh && o.isMesh && o.geometry && o.geometry.attributes.position) mesh = o; });
    if (!mesh) return null;
    const a = mesh.geometry.attributes.position;
    const i = Math.floor(rng.next() * a.count);
    mesh.updateWorldMatrix(true, false);
    return out.fromBufferAttribute(a, i).applyMatrix4(mesh.matrixWorld);
  }

  // 슬롯 하나에 입자 하나 만들기. 실패하면 -1
  function spawnOne(name, em, emIndex, motionIndex, opts = {}) {
    if (pool.count >= limit) return -1;
    if (pool.freeCount === 0) {
      if (pool.capacity >= limit) return -1;
      pool.grow(Math.min(limit, pool.capacity * 2));
    }
    const s = pool.acquire();
    if (s < 0) return -1;
    stats.spawned += 1;
    const def = types[name];
    const ti = typeIndex.get(name);
    d.type[s] = ti;
    d.emitter[s] = emIndex;
    d.state[s] = em ? em.stateIndex : 0;
    const motion = motions[motionIndex] || {};
    const mode = MODE[motion.mode] || (em && em.shape === 'path' ? MODE.path : MODE.wander);
    d.mode[s] = mode;
    d.end[s] = END[motion.end] !== undefined ? END[motion.end] : (mode === MODE.path ? END.loop : END.die);
    const lt = em ? em.lifetime : (Array.isArray(opts.lifetime) ? opts.lifetime : [0, 0]);
    d.life[s] = opts.lifetime === 0 ? 0 : rng.range(lt[0], lt[1]);
    const sp = em ? em.speed : (Array.isArray(opts.speed) ? opts.speed : [0.3, 0.5]);
    d.speed[s] = rng.range(sp[0], sp[1]);
    d.dir[s] = 1;
    const scaleMul = (em && isNum(em.def.scale)) ? em.def.scale : (isNum(opts.scale) ? opts.scale : 1);
    d.scale[s] = (def.size || 0.004) * scaleMul * (0.85 + rng.next() * 0.3);
    d.jitter[s] = isNum(motion.jitter) ? motion.jitter : 0.02;
    const colors = typeColors.get(name);
    const stName = em && em.stateName ? em.stateName : (opts.state || 'default');
    const c = colors[stName] || colors.default;
    d.color.set(c, s * 3);
    // 위치
    const shape = em ? em.shape : (opts.path_id ? 'path' : 'point');
    let pathId = null;
    if (shape === 'path') pathId = opts.path_id || pickPath(em ? em.paths : null);
    d.path[s] = -1;
    if (pathId) {
      const lut = lutOf(pathId);
      if (!lut) { pool.release(s); return -1; }
      d.path[s] = pathSlot(pathId);
      const startAt = isNum(motion.start_progress) ? motion.start_progress : (motion.spread_along === false ? 0 : rng.next());
      d.dist[s] = startAt * lut.length;
      const r = isNum(motion.offset_radius) ? motion.offset_radius : 0;
      // 경로 주변 무작위 위치(내강 반지름 안쪽 근사). 세계 좌표 고정 오프셋
      const th = rng.next() * Math.PI * 2; const ph = Math.acos(2 * rng.next() - 1); const rr = r * Math.cbrt(rng.next());
      d.off[s * 3] = rr * Math.sin(ph) * Math.cos(th); d.off[s * 3 + 1] = rr * Math.sin(ph) * Math.sin(th); d.off[s * 3 + 2] = rr * Math.cos(ph);
      placeOnPath(s, lut);
    }
    if (!pathId || mode !== MODE.path) {
      // 경로 위에서 생겨 다른 방식(확산·접근 등)으로 움직이는 입자도 여기서 속도·목표를 정한다
      const p = tmp.set(0, 0, 0);
      let ok = false;
      if (pathId) { p.set(d.pos[s * 3], d.pos[s * 3 + 1], d.pos[s * 3 + 2]); ok = true; d.path[s] = -1; }
      else if (opts.position && resolvePoint(opts.position, p)) ok = true;
      else if (em && em.shape === 'surface') ok = !!surfacePoint(objectOf(em.def.source_object), p);
      else if (em && (em.def.source || em.def.source_anchor)) ok = !!resolvePoint(em.def.source || em.def.source_anchor, p);
      const hasSource = !!(opts.position || (em && (em.def.source || em.def.source_anchor || em.shape === 'surface')));
      if (!ok && hasSource) { pool.release(s); return -1; }   // 출처 위치를 찾지 못하면 만들지 않는다 (원점에 잘못 생기지 않게)
      if (em && (em.shape === 'area' || em.shape === 'volume')) {
        const size = isVec3(em.def.size) ? em.def.size : [0.02, em.shape === 'area' ? 0 : 0.02, 0.02];
        p.x += (rng.next() - 0.5) * size[0]; p.y += (rng.next() - 0.5) * size[1]; p.z += (rng.next() - 0.5) * size[2];
      } else if (em && isNum(em.def.radius)) {
        const th = rng.next() * Math.PI * 2; const ph = Math.acos(2 * rng.next() - 1); const rr = em.def.radius * Math.cbrt(rng.next());
        p.x += rr * Math.sin(ph) * Math.cos(th); p.y += rr * Math.sin(ph) * Math.sin(th); p.z += rr * Math.cos(ph);
      }
      d.pos[s * 3] = p.x; d.pos[s * 3 + 1] = p.y; d.pos[s * 3 + 2] = p.z;
      // 방향·속도
      const dir = (em && isVec3(em.def.direction)) ? em.def.direction : (isVec3(motion.direction) ? motion.direction : null);
      const spread = em && isNum(em.def.spread) ? em.def.spread : 0.3;
      let vx = rng.next() - 0.5; let vy = rng.next() - 0.5; let vz = rng.next() - 0.5;
      if (dir) { vx = dir[0] + vx * spread * 2; vy = dir[1] + vy * spread * 2; vz = dir[2] + vz * spread * 2; }
      const n = Math.hypot(vx, vy, vz) || 1;
      if (mode === MODE.disperse) {
        // 중심에서 바깥쪽
        const cx = isVec3(motion.center) ? motion.center : [p.x, p.y, p.z];
        let ox = p.x - cx[0]; let oy = p.y - cx[1]; let oz = p.z - cx[2];
        const on = Math.hypot(ox, oy, oz);
        if (on < 1e-6) { ox = vx / n; oy = vy / n; oz = vz / n; } else { ox /= on; oy /= on; oz /= on; }   // 중심에서 생기면 임의 방향(단위 벡터)
        d.vel[s * 3] = ox * d.speed[s]; d.vel[s * 3 + 1] = oy * d.speed[s]; d.vel[s * 3 + 2] = oz * d.speed[s];
      } else {
        d.vel[s * 3] = (vx / n) * d.speed[s]; d.vel[s * 3 + 1] = (vy / n) * d.speed[s]; d.vel[s * 3 + 2] = (vz / n) * d.speed[s];
      }
      // 목표
      let tgtSpec = opts.target || motion.target || (em && (em.def.target || em.def.target_anchor));
      if (!opts.target && Array.isArray(motion.targets) && motion.targets.length) tgtSpec = motion.targets[Math.floor(rng.next() * motion.targets.length)];   // 여러 목표(수용체 등) 중 하나
      if (tgtSpec && resolvePoint(tgtSpec, tmp2)) {
        const tr = isNum(motion.target_radius) ? motion.target_radius : 0;
        d.target[s * 3] = tmp2.x + (rng.next() - 0.5) * tr * 2; d.target[s * 3 + 1] = tmp2.y + (rng.next() - 0.5) * tr * 2; d.target[s * 3 + 2] = tmp2.z + (rng.next() - 0.5) * tr * 2;
      } else { d.target[s * 3] = p.x; d.target[s * 3 + 1] = p.y; d.target[s * 3 + 2] = p.z; }
      // 영역 (wander·diffuse 상자)
      const box = motion.bounds;
      if (box && isVec3(box.min) && isVec3(box.max)) { d.bmin.set(box.min, s * 3); d.bmax.set(box.max, s * 3); }
      else if (mode !== MODE.wander) {
        // 확산 등은 영역을 따로 주지 않으면 가두지 않는다
        d.bmin.fill(-Infinity, s * 3, s * 3 + 3); d.bmax.fill(Infinity, s * 3, s * 3 + 3);
      } else {
        const r = isNum(motion.wander_radius) ? motion.wander_radius : 0.03;
        d.bmin[s * 3] = p.x - r; d.bmin[s * 3 + 1] = p.y - r; d.bmin[s * 3 + 2] = p.z - r;
        d.bmax[s * 3] = p.x + r; d.bmax[s * 3 + 1] = p.y + r; d.bmax[s * 3 + 2] = p.z + r;
      }
      if (def.orient === 'tangent') setQuatFromDir(s, d.vel[s * 3] / d.speed[s] || 0, d.vel[s * 3 + 1] / d.speed[s] || 0, d.vel[s * 3 + 2] / d.speed[s] || 1);
      else randomQuat(s);
    }
    if (em) em.alive += 1;
    if (!ensured.has(name)) groupFor(name);
    if (s + 1 > stats.slotsUsed) stats.slotsUsed = s + 1;
    if (opts.particle_id) pool.setName(s, opts.particle_id);
    if (pool.count > stats.peak) stats.peak = pool.count;
    return s;
  }

  function placeOnPath(s, lut) {
    const f = THREE.MathUtils.clamp(d.dist[s] / lut.length, 0, 1) * (LUT_N - 1);
    const i = Math.min(LUT_N - 2, Math.floor(f));
    const t = f - i;
    const a = i * 3; const b = a + 3;
    const P = lut.pos; const T = lut.tan;
    d.pos[s * 3] = P[a] + (P[b] - P[a]) * t + d.off[s * 3];
    d.pos[s * 3 + 1] = P[a + 1] + (P[b + 1] - P[a + 1]) * t + d.off[s * 3 + 1];
    d.pos[s * 3 + 2] = P[a + 2] + (P[b + 2] - P[a + 2]) * t + d.off[s * 3 + 2];
    if (types[typeNames[d.type[s]]].orient === 'tangent') {
      const sg = d.dir[s] === 1 ? 1 : -1;
      setQuatFromDir(s, (T[a] + (T[b] - T[a]) * t) * sg, (T[a + 1] + (T[b + 1] - T[a + 1]) * t) * sg, (T[a + 2] + (T[b + 2] - T[a + 2]) * t) * sg);
    }
  }

  function kill(s) {
    const ei = d.emitter[s];
    if (ei >= 0 && emitterList[ei]) emitterList[ei].alive -= 1;
    pool.release(s);
  }

  // ---------- 이동 ----------
  function step(s, dt) {
    const mode = d.mode[s];
    const i3 = s * 3;
    if (mode === MODE.path) {
      const lut = lutOf(pathSlots[d.path[s]]);
      if (!lut) { kill(s); return; }
      d.dist[s] += d.speed[s] * dt * (d.dir[s] === 1 ? 1 : -1);
      if (d.dist[s] >= lut.length || d.dist[s] < 0) {
        const end = d.end[s];
        if (end === END.loop) d.dist[s] = ((d.dist[s] % lut.length) + lut.length) % lut.length;
        else if (end === END.branch) {
          const motion = motions[d.emitter[s] >= 0 ? emitterList[d.emitter[s]].motionIndex : 0] || {};
          const next = motion.next ? pickPath(motion.next[pathSlots[d.path[s]]]) : null;
          const nl = next ? lutOf(next) : null;
          if (!nl) { kill(s); return; }
          d.path[s] = pathSlot(next);
          d.dist[s] = Math.max(0, d.dist[s] - lut.length);
          // 경로에 들어갈 때 시각 상태 바꾸기 (예: 폐 모세혈관을 지난 뒤 산소화 색). 교육용 색 구분이다
          if (motion.state_on_path && motion.state_on_path[next]) {
            const colors = typeColors.get(typeNames[d.type[s]]);
            const c = colors[motion.state_on_path[next]];
            if (c) d.color.set(c, s * 3);
          }
          placeOnPath(s, nl);
          return;
        } else if (end === END.stop) { d.dist[s] = THREE.MathUtils.clamp(d.dist[s], 0, lut.length); d.mode[s] = MODE.still; }
        else { kill(s); return; }
      }
      placeOnPath(s, lut);
      return;
    }
    const p = d.pos; const v = d.vel; const j = d.jitter[s];
    if (mode === MODE.directional || mode === MODE.disperse) {
      p[i3] += v[i3] * dt; p[i3 + 1] += v[i3 + 1] * dt; p[i3 + 2] += v[i3 + 2] * dt;
      if (j > 0) { p[i3] += (rng.next() - 0.5) * j * dt; p[i3 + 1] += (rng.next() - 0.5) * j * dt; p[i3 + 2] += (rng.next() - 0.5) * j * dt; }
      return;
    }
    if (mode === MODE.wander || mode === MODE.diffuse) {
      // 무작위 가속 + 감쇠 (diffuse는 목표 쪽으로 약하게 끌림). 상자를 벗어나면 반사
      const sp = d.speed[s];
      v[i3] += (rng.next() - 0.5) * sp * 4 * dt; v[i3 + 1] += (rng.next() - 0.5) * sp * 4 * dt; v[i3 + 2] += (rng.next() - 0.5) * sp * 4 * dt;
      if (mode === MODE.diffuse) {
        const tx = d.target[i3] - p[i3]; const ty = d.target[i3 + 1] - p[i3 + 1]; const tz = d.target[i3 + 2] - p[i3 + 2];
        const dd = Math.hypot(tx, ty, tz);
        if (dd < 0.002 && d.end[s] !== END.loop) { arrive(s); return; }
        if (dd > 1e-6) { v[i3] += (tx / dd) * sp * 0.8 * dt; v[i3 + 1] += (ty / dd) * sp * 0.8 * dt; v[i3 + 2] += (tz / dd) * sp * 0.8 * dt; }
      }
      const damp = Math.max(0, 1 - 1.5 * dt);
      v[i3] *= damp; v[i3 + 1] *= damp; v[i3 + 2] *= damp;
      p[i3] += v[i3] * dt; p[i3 + 1] += v[i3 + 1] * dt; p[i3 + 2] += v[i3 + 2] * dt;
      for (let k = 0; k < 3; k += 1) {
        if (p[i3 + k] < d.bmin[i3 + k]) { p[i3 + k] = d.bmin[i3 + k]; v[i3 + k] = Math.abs(v[i3 + k]); }
        else if (p[i3 + k] > d.bmax[i3 + k]) { p[i3 + k] = d.bmax[i3 + k]; v[i3 + k] = -Math.abs(v[i3 + k]); }
      }
      return;
    }
    if (mode === MODE.seek) {
      const tx = d.target[i3] - p[i3]; const ty = d.target[i3 + 1] - p[i3 + 1]; const tz = d.target[i3 + 2] - p[i3 + 2];
      const dd = Math.hypot(tx, ty, tz);
      const stepLen = d.speed[s] * dt;
      if (dd <= stepLen + 1e-5) { p[i3] = d.target[i3]; p[i3 + 1] = d.target[i3 + 1]; p[i3 + 2] = d.target[i3 + 2]; arrive(s); return; }
      p[i3] += (tx / dd) * stepLen + (rng.next() - 0.5) * j * dt;
      p[i3 + 1] += (ty / dd) * stepLen + (rng.next() - 0.5) * j * dt;
      p[i3 + 2] += (tz / dd) * stepLen + (rng.next() - 0.5) * j * dt;
    }
  }

  function arrive(s) {
    const end = d.end[s];
    if (end === END.die) { kill(s); return; }
    d.mode[s] = MODE.still;
    if (end === END.bind) {
      d.bound[s] = 1;
      const colors = typeColors.get(typeNames[d.type[s]]);
      if (colors.bound) d.color.set(colors.bound, s * 3);
      stats.bound = (stats.bound || 0) + 1;
    }
  }

  // ---------- 매 프레임 ----------
  function update(dt) {
    const t0 = performance.now();
    if (!paused && dt > 0) {
      // 생성
      for (let e = 0; e < emitterList.length; e += 1) {
        const em = emitterList[e];
        if (!em) continue;
        const n = emitCount(em, dt, density);
        for (let k = 0; k < n; k += 1) {
          if (spawnOne(em.def.particle_type, em, e, em.motionIndex) < 0) break;
          em.spawned += 1;
        }
        if (em.state === 'stopped' && em.def.clear_on_stop) clearEmitter(em.id);
      }
      // 이동·수명 (뒤에서부터: kill이 목록 끝 항목을 당겨오므로)
      const act = pool.active;
      for (let k = pool.count - 1; k >= 0; k -= 1) {
        const s = act[k];
        d.age[s] += dt;
        const life = d.life[s];
        if (life > 0) {
          if (d.age[s] >= life) { kill(s); continue; }
          const left = life - d.age[s];
          d.fade[s] = Math.min(1, d.age[s] / 0.25, left / 0.4);
        } else d.fade[s] = Math.min(1, d.age[s] / 0.25);
        if (d.mode[s] !== MODE.still) step(s, dt);
      }
    }
    renderer.sync(d, pool.active, pool.count, typeNames);
    stats.lastUpdateMs = performance.now() - t0;
  }

  // ---------- Emitter ----------
  function addEmitter(def) {
    const errors = validateEmitter(def, {
      hasType: (t) => !!types[t],
      hasPath: (p) => !paths || paths.has(p),
      hasAnchor: (a) => !!(paths && paths.resolvePoint({ anchor_id: a }, tmp)),
      hasObject: (o) => !!objectOf(o),
    });
    if (emitters.has(def.emitter_id)) errors.push(`이미 있는 emitter_id: ${def.emitter_id}`);
    if (errors.length) return { ok: false, errors };
    const em = createEmitterState(def);
    em.index = emitterList.length;
    motions.push(def.motion || {});
    em.motionIndex = motions.length - 1;
    if (def.initial_state && typeColors.get(def.particle_type)[def.initial_state]) em.stateName = def.initial_state;
    emitterList.push(em);
    emitters.set(em.id, em);
    groupFor(def.particle_type);
    if (def.spawn_condition === undefined || def.spawn_condition === 'start') em.state = 'running';
    emit('emitter', { id: em.id, state: em.state });
    return { ok: true, emitter: em };
  }

  function clearEmitter(id) {
    const em = emitters.get(id);
    if (!em) return 0;
    let n = 0;
    const act = pool.active;
    for (let k = pool.count - 1; k >= 0; k -= 1) { const s = act[k]; if (d.emitter[s] === em.index) { kill(s); n += 1; } }
    return n;
  }

  function removeEmitter(id) {
    const em = emitters.get(id);
    if (!em) return false;
    clearEmitter(id);
    emitters.delete(id);
    emitterList[em.index] = null;
    return true;
  }

  function setEmitterState(id, state) {
    const em = emitters.get(id);
    if (!em) return false;
    if (state === 'running' && em.state === 'stopped') { em.elapsed = 0; em.spawned = 0; if (em.mode === 'burst') em.acc = 0; }
    em.state = state;
    emit('emitter', { id, state });
    return true;
  }

  // 시각 상태 변경 (예: 산소화). 이미 있는 입자 색도 바꾼다
  function setParticleState(targetId, stateName) {
    const ems = emitters.has(targetId) ? [emitters.get(targetId)] : [...emitters.values()].filter((e) => e.def.particle_type === targetId);
    if (!ems.length) return false;
    for (const em of ems) {
      const colors = typeColors.get(em.def.particle_type);
      em.stateName = colors[stateName] ? stateName : 'default';
      const c = colors[em.stateName];
      const act = pool.active;
      for (let k = 0; k < pool.count; k += 1) { const s = act[k]; if (d.emitter[s] === em.index && !d.bound[s]) d.color.set(c, s * 3); }
    }
    return true;
  }

  function setEmitterPath(id, pathId) {
    const em = emitters.get(id);
    if (!em || !lutOf(pathId)) return false;
    em.paths = [{ path_id: pathId, weight: 1 }];
    em.shape = 'path';
    return true;
  }

  function load(doc) {
    const errors = [];
    for (const [name, def] of Object.entries(doc.particle_types || {})) {
      if (!def || !['mesh', 'points'].includes(def.render)) { errors.push(`입자 종류 ${name}: render는 mesh 또는 points`); continue; }
      registerType(name, { ...(PARTICLE_TYPES[name] || { color: '#ffffff', size: 0.004 }), ...def });
    }
    for (const def of doc.emitters || []) {
      const r = addEmitter(def);
      if (!r.ok) errors.push(...r.errors.map((e) => `${def.emitter_id || '?'}: ${e}`));
    }
    for (const e of errors) log(`입자 데이터: ${e}`, 'error');
    return { ok: errors.length === 0, errors, emitters: emitters.size };
  }

  // 장면 정리: 입자·Emitter·그룹 해제. 세션 번호를 올려 이전 장면의 지연 명령을 무시한다
  function clear() {
    pool.clear();
    emitters.clear();
    emitterList.length = 0;
    motions.length = 0;
    luts.clear();
    renderer.clear();
    for (const g of geoCache.values()) if (!tracker) g.dispose();
    geoCache.clear();
    ensured.clear();
    motionKeys.clear();
    paused = false;                // 장면을 다시 시작하면 일시정지도 푼다 (motion.cancelAll과 같은 규칙)
    // 장면이 바꾼 입자 종류(크기·색)를 기본값으로 되돌린다
    for (const name of Object.keys(types)) if (!PARTICLE_TYPES[name]) delete types[name];
    for (const [name, def] of Object.entries(PARTICLE_TYPES)) registerType(name, def);
    session += 1;
    stats.bound = 0;
  }

  // 품질: density(배율)와 최대 입자 수. 생리 값과 무관한 화면 설정이다
  function setQuality({ density: dd, maxParticles: mp } = {}) {
    if (isNum(dd) && dd >= 0) density = dd;
    if (Number.isInteger(mp) && mp >= 0) {
      const grew = mp > limit;
      limit = mp;
      if (grew) for (const name of ensured) groupFor(name);   // 그룹 용량이 모자라면 다시 만든다
      // 초과분은 배경 입자부터 정리한다 (이름 붙인 입자는 남긴다)
      const act = pool.active;
      for (let k = pool.count - 1; k >= 0 && pool.count > limit; k -= 1) { const s = act[k]; if (!pool.nameOf(s)) kill(s); }
    }
    // Emitter별 최대 개수(밀도 반영)를 넘는 입자 정리
    for (const em of emitters.values()) {
      if (!em.densityScaled) continue;
      const cap = Math.floor(em.max * density);
      if (em.alive <= cap) continue;
      const act = pool.active;
      for (let k = pool.count - 1; k >= 0 && em.alive > cap; k -= 1) { const s = act[k]; if (d.emitter[s] === em.index && !pool.nameOf(s)) kill(s); }
    }
    return { density, maxParticles: limit };
  }

  // ---------- 명령 (command-runner 처리기) ----------
  let qualityHook = null;
  function validate(cmd) {
    const a = cmd.action;
    if (!PARTICLE_ACTIONS.includes(a)) return `지원하지 않는 입자 명령: ${a}`;
    const needEmitter = ['emitter_start', 'emitter_stop', 'emitter_pause', 'emitter_set_rate', 'particle_set_path'];
    if (needEmitter.includes(a) && !emitters.has(cmd.target)) return `없는 Emitter: ${cmd.target}`;
    if (a === 'emitter_set_rate') {
      const hasValue = cmd.value !== undefined; const hasScale = cmd.scale !== undefined;
      if (!hasValue && !hasScale) return 'value(초당 개수) 또는 scale(배율)이 필요합니다';
      if (hasValue && (!isNum(cmd.value) || cmd.value < 0)) return 'value는 0 이상 숫자';
      if (hasScale && (!isNum(cmd.scale) || cmd.scale < 0)) return 'scale은 0 이상 숫자';
    }
    if (a === 'particle_set_path' && !lutOf(cmd.path_id)) return `없는 경로: ${cmd.path_id}`;
    if (a === 'particle_set_state') {
      if (!emitters.has(cmd.target) && !types[cmd.target]) return `없는 Emitter 또는 입자 종류: ${cmd.target}`;
      if (typeof cmd.value !== 'string' || !cmd.value) return 'value는 상태 이름';
    }
    if (a === 'particle_spawn') {
      if (!types[cmd.particle_type]) return `없는 입자 종류: ${cmd.particle_type}`;
      if (cmd.count !== undefined && (!Number.isInteger(cmd.count) || cmd.count < 1 || cmd.count > 5000)) return 'count는 1~5000 정수';
      if (cmd.path_id !== undefined && !lutOf(cmd.path_id)) return `없는 경로: ${cmd.path_id}`;
      if (cmd.position !== undefined && !resolvePoint(cmd.position, tmp)) return '위치를 찾을 수 없습니다';
      if (cmd.particle_id !== undefined && (typeof cmd.particle_id !== 'string' || pool.slotOf(cmd.particle_id) >= 0)) return `particle_id 오류 또는 중복: ${cmd.particle_id}`;
      if (cmd.path_id === undefined && cmd.position === undefined) return 'path_id 또는 position이 필요합니다';
    }
    if (a === 'particle_remove') {
      if (!emitters.has(cmd.target) && pool.slotOf(cmd.target) < 0) return `없는 입자 또는 Emitter: ${cmd.target}`;
    }
    if (a === 'particle_clear' && cmd.target !== undefined && !emitters.has(cmd.target) && !types[cmd.target]) return `없는 Emitter 또는 입자 종류: ${cmd.target}`;
    if (a === 'particle_quality' && !QUALITY_NAMES.includes(cmd.value)) return `value는 ${QUALITY_NAMES.join(', ')} 중 하나`;
    return '';
  }

  function run(cmd) {
    const a = cmd.action;
    switch (a) {
      case 'emitter_start': setEmitterState(cmd.target, 'running'); break;
      case 'emitter_stop': setEmitterState(cmd.target, 'stopped'); if (cmd.clear) clearEmitter(cmd.target); break;
      case 'emitter_pause': setEmitterState(cmd.target, 'paused'); break;
      case 'emitter_set_rate': {
        const em = emitters.get(cmd.target);
        if (cmd.value !== undefined) em.rate = cmd.value;
        if (cmd.scale !== undefined) em.rateScale = cmd.scale;
        break;
      }
      case 'particle_set_state': setParticleState(cmd.target, cmd.value); break;
      case 'particle_set_path': setEmitterPath(cmd.target, cmd.path_id); break;
      case 'particle_spawn': {
        const n = cmd.count || 1;
        const key = JSON.stringify(cmd.motion || {});
        if (!motionKeys.has(key)) { motionKeys.set(key, motions.length); motions.push(cmd.motion || {}); }
        const mi = motionKeys.get(key);
        let made = 0;
        for (let k = 0; k < n; k += 1) {
          const s = spawnOne(cmd.particle_type, null, -1, mi, { path_id: cmd.path_id, position: cmd.position, target: cmd.target_position, lifetime: cmd.lifetime, speed: cmd.speed, state: cmd.state, particle_id: n === 1 ? cmd.particle_id : undefined, scale: cmd.scale });
          if (s >= 0) made += 1;
        }
        return { status: 'completed', spawned: made };
      }
      case 'particle_remove': {
        if (emitters.has(cmd.target)) removeEmitter(cmd.target);
        else kill(pool.slotOf(cmd.target));
        break;
      }
      case 'particle_clear': {
        if (cmd.target === undefined) { const act = pool.active; for (let k = pool.count - 1; k >= 0; k -= 1) kill(act[k]); }
        else if (emitters.has(cmd.target)) clearEmitter(cmd.target);
        else { const ti = typeIndex.get(cmd.target); const act = pool.active; for (let k = pool.count - 1; k >= 0; k -= 1) if (d.type[act[k]] === ti) kill(act[k]); }
        break;
      }
      case 'particle_quality': if (qualityHook) qualityHook(cmd.value); break;
      default: break;
    }
    return { status: 'completed' };
  }

  return {
    // 엔진
    update,
    load,
    clear,
    addEmitter,
    removeEmitter,
    setEmitterState,
    setParticleState,
    setQuality,
    pick(raycaster) { const r = renderer.pick(raycaster); return r ? { ...r, particle_id: pool.nameOf(r.slot), serial: d.serial[r.slot] } : null; },
    invalidatePaths() { luts.clear(); },   // 경로가 참조하는 객체가 바뀌었을 때 (LOD 교체 등)
    pause() { paused = true; },
    resume() { paused = false; },
    get paused() { return paused; },
    get session() { return session; },
    reseed(s) { rng.reseed(s); },
    // command-runner 처리기
    handles: (action) => PARTICLE_ACTIONS.includes(action),
    validate,
    run,
    setQualityHook(fn) { qualityHook = fn; },
    // 조회
    types: () => Object.keys(types),
    typeInfo: (n) => types[n] || null,
    emitter: (id) => { const e = emitters.get(id); return e ? { id: e.id, state: e.state, rate: e.rate, rateScale: e.rateScale, alive: e.alive, spawned: e.spawned, max: e.max, particle_type: e.def.particle_type } : null; },
    emitterIds: () => [...emitters.keys()],
    position(slot, out = new THREE.Vector3()) { return out.set(d.pos[slot * 3], d.pos[slot * 3 + 1], d.pos[slot * 3 + 2]); },
    slotOf: (id) => pool.slotOf(id),
    isActive: (slot) => slot >= 0 && slot < pool.capacity && d.active[slot] === 1,
    stats: () => ({
      active: pool.count, capacity: pool.capacity, free: pool.freeCount, peak: stats.peak, spawned: stats.spawned, bound: stats.bound || 0,
      slotsUsed: stats.slotsUsed, reused: Math.max(0, stats.spawned - stats.slotsUsed),
      groups: renderer.groupCount, instanceCapacity: renderer.capacity, emitters: emitters.size, density, maxParticles: limit, updateMs: Math.round(stats.lastUpdateMs * 1000) / 1000,
    }),
    groups: () => renderer.groups(),
    onChange(fn) { listeners.add(fn); return () => listeners.delete(fn); },
    renderer,
    pool,
  };
}
