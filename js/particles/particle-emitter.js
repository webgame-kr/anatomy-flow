// Particle Emitter (STEP 04-D): 정해진 위치·조건에서 입자를 만든다.
// emitter_type: point | area | volume | path | surface | burst | continuous
//   - point/area/volume/path/surface는 "어디서" 만드는지(모양), burst/continuous는 "어떻게" 만드는지(한 번 / 계속)다.
//   - 둘을 함께 쓰려면 emitter_type에 모양을, mode에 burst|continuous를 적는다. burst·continuous만 적으면 모양은 point.
// 입자 발생량은 화면 표시용이다. 실제 세포 수나 호르몬 농도를 뜻하지 않는다(교육용 밀도).
//
// 정의 예:
// { emitter_id, particle_type, emitter_type: 'path', mode: 'continuous', path_id | paths: [{path_id, weight}],
//   source_anchor | source: [x,y,z] | source_object, target_anchor | target: [x,y,z],
//   size: [w,h,d] | radius, emission_rate: 초당 개수, burst_count, max_particles, lifetime: [min,max] 초,
//   speed: [min,max] m/s, direction: [x,y,z], spread: 0~1, motion: {...}, color, scale,
//   spawn_condition: 'start' | 'manual' | {after_s}, stop_condition: {after_s} | {after_count}, density_scaled: true }

export const EMITTER_TYPES = ['point', 'area', 'volume', 'path', 'surface', 'burst', 'continuous'];
const SHAPES = ['point', 'area', 'volume', 'path', 'surface'];
export const EMITTER_STATES = ['idle', 'running', 'paused', 'stopped'];

const isNum = (n) => typeof n === 'number' && Number.isFinite(n);
const isVec3 = (v) => Array.isArray(v) && v.length === 3 && v.every(isNum);
const range = (v, dflt) => (Array.isArray(v) && v.length === 2 && v.every(isNum) ? [Math.min(v[0], v[1]), Math.max(v[0], v[1])] : (isNum(v) ? [v, v] : dflt));

// 정의 검사. 문제 목록을 돌려준다 (경로·Anchor·입자 종류 존재 여부는 엔진이 넘겨준 has* 함수로 확인)
export function validateEmitter(def, { hasType = () => true, hasPath = () => true, hasAnchor = () => true, hasObject = () => true } = {}) {
  const errors = [];
  if (!def || typeof def !== 'object') return ['Emitter 정의가 객체가 아닙니다'];
  if (typeof def.emitter_id !== 'string' || !def.emitter_id) errors.push('emitter_id가 없습니다');
  if (!hasType(def.particle_type)) errors.push(`없는 입자 종류: ${def.particle_type}`);
  if (def.emitter_type !== undefined && !EMITTER_TYPES.includes(def.emitter_type)) errors.push(`알 수 없는 emitter_type: ${def.emitter_type}`);
  if (def.mode !== undefined && !['burst', 'continuous'].includes(def.mode)) errors.push(`mode는 burst 또는 continuous: ${def.mode}`);
  const shape = shapeOf(def);
  if (shape === 'path') {
    const ps = pathsOf(def);
    if (!ps.length) errors.push('path 모양에는 path_id 또는 paths가 필요합니다');
    for (const p of ps) if (!hasPath(p.path_id)) errors.push(`없는 경로: ${p.path_id}`);
  }
  if (shape === 'surface' && !hasObject(def.source_object)) errors.push(`표면 객체가 없습니다: ${def.source_object}`);
  if (def.source_anchor && !hasAnchor(def.source_anchor)) errors.push(`없는 Anchor: ${def.source_anchor}`);
  if (def.target_anchor && !hasAnchor(def.target_anchor)) errors.push(`없는 Anchor: ${def.target_anchor}`);
  if (def.source !== undefined && !isVec3(def.source)) errors.push('source는 [x, y, z]');
  if (def.target !== undefined && !isVec3(def.target)) errors.push('target은 [x, y, z]');
  if (def.emission_rate !== undefined && (!isNum(def.emission_rate) || def.emission_rate < 0)) errors.push('emission_rate는 0 이상');
  if (def.max_particles !== undefined && (!Number.isInteger(def.max_particles) || def.max_particles < 1 || def.max_particles > 20000)) errors.push('max_particles는 1~20000 정수');
  if (def.burst_count !== undefined && (!Number.isInteger(def.burst_count) || def.burst_count < 1)) errors.push('burst_count는 1 이상 정수');
  if (def.paths && def.paths.some((p) => !isNum(p.weight === undefined ? 1 : p.weight) || (p.weight !== undefined && p.weight < 0))) errors.push('paths.weight는 0 이상');
  return errors;
}

export function shapeOf(def) {
  if (SHAPES.includes(def.emitter_type)) return def.emitter_type;
  if (def.shape && SHAPES.includes(def.shape)) return def.shape;
  if (def.path_id || def.paths) return 'path';
  return 'point';
}

export function modeOf(def) {
  if (def.emitter_type === 'burst' || def.emitter_type === 'continuous') return def.emitter_type;
  return def.mode === 'burst' ? 'burst' : 'continuous';
}

export function pathsOf(def) {
  if (Array.isArray(def.paths)) return def.paths.map((p) => ({ path_id: p.path_id, weight: isNum(p.weight) ? p.weight : 1 }));
  if (def.path_id) return [{ path_id: def.path_id, weight: 1 }];
  return [];
}

// 실행 중 상태(정의와 분리)
export function createEmitterState(def) {
  return {
    def,
    id: def.emitter_id,
    shape: shapeOf(def),
    mode: modeOf(def),
    paths: pathsOf(def),
    state: 'idle',
    rate: isNum(def.emission_rate) ? def.emission_rate : 10,
    rateScale: isNum(def.rate_scale) && def.rate_scale >= 0 ? def.rate_scale : 1,   // 생리 상태 바인딩이 정하는 배율 (Python에서 온 값)
    max: Number.isInteger(def.max_particles) ? def.max_particles : 200,
    lifetime: range(def.lifetime, [4, 6]),
    speed: range(def.speed, [0.3, 0.5]),
    acc: 0,                     // 아직 만들지 못한 소수점 개수
    elapsed: 0,
    spawned: 0,
    alive: 0,
    densityScaled: def.density_scaled !== false,
    stateIndex: 0,              // 입자 visual_state 번호 (particle_set_state)
  };
}

// 이번 프레임에 만들 개수. density: 그래픽 품질 배율(0~1+), 생리 값과 무관
export function emitCount(em, dt, density) {
  if (em.state !== 'running') return 0;
  em.elapsed += dt;
  const stop = em.def.stop_condition || {};
  if (isNum(stop.after_s) && em.elapsed >= stop.after_s) { em.state = 'stopped'; return 0; }
  if (Number.isInteger(stop.after_count) && em.spawned >= stop.after_count) { em.state = 'stopped'; return 0; }
  const d = em.densityScaled ? density : 1;
  const cap = Math.max(0, Math.floor(em.max * d)) - em.alive;
  if (cap <= 0) return 0;
  if (em.mode === 'burst') {
    em.state = 'stopped';     // 한 번만
    const n = Number.isInteger(em.def.burst_count) ? em.def.burst_count : em.max;
    return Math.min(cap, Math.max(0, Math.round(n * d)));
  }
  em.acc += em.rate * em.rateScale * d * dt;
  const n = Math.floor(em.acc);
  em.acc -= n;
  return Math.min(n, cap);
}
