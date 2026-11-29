// STEP 04-D 입자·스트리밍·캐시·품질 브라우저 테스트 (렌더링 루프와 분리된 독립 인스턴스, dt를 직접 넣는다)
// 실행: 로컬 서버에서 /tests/particle-tests.html
// 확인: Object Pool 재사용, Emitter 7종, 이동 방식, Seed 재현성, InstancedMesh(Draw Call·Bounding Sphere·선택),
//       명령 검증, 품질(density)과 생리 배율 분리, Hero Actor 분리, Asset Cache(중복 방지·참조·예산·늦은 결과), 품질 관리자, 매니페스트

import * as THREE from 'three';
import { createResourceTracker } from '../js/engine/resource-tracker.js';
import { createRegistry } from '../js/engine/object-registry.js';
import { createMaterialController } from '../js/engine/material-controller.js';
import { createCommandRunner } from '../js/engine/command-runner.js';
import { createModelLoader } from '../js/engine/model-loader.js';
import { createPathEngine } from '../js/motion/path-engine.js';
import { createActorManager } from '../js/motion/actor-manager.js';
import { createMotionController } from '../js/motion/motion-controller.js';
import { createMotionCommands } from '../js/motion/motion-commands.js';
import { createParticleEngine } from '../js/particles/particle-engine.js';
import { createParticlePool, createRng } from '../js/particles/particle-pool.js';
import { validateEmitter } from '../js/particles/particle-emitter.js';
import { createAssetCache } from '../js/engine/asset-cache.js';
import { createAssetStreaming } from '../js/engine/asset-streaming.js';
import { createQualityManager, QUALITY_PRESETS } from '../js/engine/quality-manager.js';

function rig({ seed = 1, max = 5000 } = {}) {
  const scene = new THREE.Scene();
  const world = new THREE.Group(); scene.add(world);
  const tracker = createResourceTracker();
  const registry = createRegistry(world, tracker);
  const materials = createMaterialController({ registry });
  const paths = createPathEngine({ scene, registry });
  paths.load({ paths: [
    { path_id: 't.line', curve_type: 'linear', verification_status: 'TEST_PATH', points: [{ space: 'scene', position: [0, 0, 0] }, { space: 'scene', position: [1, 0, 0] }] },
    { path_id: 't.up', curve_type: 'linear', verification_status: 'TEST_PATH', points: [{ space: 'scene', position: [1, 0, 0] }, { space: 'scene', position: [1, 1, 0] }] },
    { path_id: 't.down', curve_type: 'linear', verification_status: 'TEST_PATH', points: [{ space: 'scene', position: [1, 0, 0] }, { space: 'scene', position: [1, -1, 0] }] },
  ] });
  paths.setShowPaths(false);   // 경로 선은 Draw Call에 넣지 않는다
  const particles = createParticleEngine({ scene, paths, registry, tracker, seed, maxParticles: max });
  return { scene, tracker, registry, materials, paths, particles };
}
const step = (p, sec, dt = 1 / 30) => { for (let t = 0; t < sec; t += dt) p.update(dt); };

export async function run({ log = console.log } = {}) {
  const results = [];
  const check = (name, ok, detail = '') => { results.push({ name, ok: !!ok, detail }); log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail ? ` — ${detail}` : ''}`); };

  // ---------- Object Pool ----------
  {
    const pool = createParticlePool(16);
    const a = [];
    for (let i = 0; i < 16; i += 1) a.push(pool.acquire());
    const full = pool.acquire();
    for (const s of a) pool.release(s);
    const b = pool.acquire();
    check('Pool: 용량만큼 할당, 꽉 차면 -1, 반납한 슬롯 재사용', full === -1 && a.includes(b) && pool.capacity === 16, `capacity ${pool.capacity}`);
    for (let k = 0; k < 2000; k += 1) { const s = pool.acquire(); pool.release(s); }
    check('Pool: 2,000번 생성·반납해도 용량이 늘지 않음 (TypedArray 재사용)', pool.capacity === 16 && pool.count === 1);
    pool.grow(64);
    check('Pool: 용량 늘리기 뒤 기존 활성 입자 유지', pool.capacity === 64 && pool.count === 1 && pool.data.active[b] === 1);
  }
  // ---------- 재현 가능한 난수 ----------
  {
    const r1 = createRng(42); const r2 = createRng(42);
    const s1 = [r1.next(), r1.next(), r1.next()].join(); const s2 = [r2.next(), r2.next(), r2.next()].join();
    const A = rig({ seed: 9 }); const B = rig({ seed: 9 });
    const def = { emitters: [{ emitter_id: 'e', particle_type: 'oxygen', emitter_type: 'volume', source: [0, 0, 0], size: [1, 1, 1], emission_rate: 50, max_particles: 50, lifetime: [5, 5], motion: { mode: 'wander', wander_radius: 0.3 } }] };
    A.particles.load(def); B.particles.load(def);
    step(A.particles, 1); step(B.particles, 1);
    const pa = A.particles.position(A.particles.pool.active[3]); const pb = B.particles.position(B.particles.pool.active[3]);
    check('Seed가 같으면 같은 결과 (무작위 이동 재현)', s1 === s2 && pa.distanceTo(pb) < 1e-9, `Δ ${pa.distanceTo(pb)}`);
  }
  // ---------- Emitter 검사 ----------
  {
    const errs = validateEmitter({ emitter_id: 'x', particle_type: 'nope', emitter_type: 'spray', emission_rate: -1, max_particles: 0 }, { hasType: () => false });
    check('Emitter 정의 검사: 종류·형태·발생률·최대 개수 오류', errs.length >= 4, errs.join(' / '));
    const R = rig();
    const r = R.particles.load({ emitters: [{ emitter_id: 'bad', particle_type: 'oxygen', emitter_type: 'path', path_id: 'no.path' }] });
    check('없는 경로를 쓰는 Emitter는 불러오지 않음', !r.ok && R.particles.emitterIds().length === 0, r.errors[0]);
  }
  // ---------- Emitter 7종 ----------
  {
    const R = rig();
    R.registry.attach(new THREE.Mesh(new THREE.SphereGeometry(0.5, 8, 6), new THREE.MeshBasicMaterial()), null);
    const surf = new THREE.Mesh(new THREE.SphereGeometry(0.5, 8, 6), new THREE.MeshBasicMaterial());
    surf.position.set(5, 0, 0);
    R.registry.attach(surf, null);
    R.registry.register(surf, { id: 'surf', type: 'primitive' });
    R.particles.load({ emitters: [
      { emitter_id: 'p', particle_type: 'oxygen', emitter_type: 'point', source: [0, 2, 0], emission_rate: 20, max_particles: 10, lifetime: [9, 9], motion: { mode: 'still' } },
      { emitter_id: 'a', particle_type: 'oxygen', emitter_type: 'area', source: [0, 3, 0], size: [1, 0, 1], emission_rate: 20, max_particles: 10, lifetime: [9, 9], motion: { mode: 'still' } },
      { emitter_id: 'v', particle_type: 'oxygen', emitter_type: 'volume', source: [0, 4, 0], size: [1, 1, 1], emission_rate: 20, max_particles: 10, lifetime: [9, 9], motion: { mode: 'still' } },
      { emitter_id: 'pa', particle_type: 'oxygen', emitter_type: 'path', path_id: 't.line', emission_rate: 20, max_particles: 10, lifetime: [0, 0], speed: [0, 0], motion: { mode: 'path', end: 'loop' } },
      { emitter_id: 's', particle_type: 'oxygen', emitter_type: 'surface', source_object: 'surf', emission_rate: 20, max_particles: 10, lifetime: [9, 9], motion: { mode: 'still' } },
      { emitter_id: 'b', particle_type: 'carbon_dioxide', emitter_type: 'burst', burst_count: 25, max_particles: 25, source: [0, 5, 0], lifetime: [9, 9], motion: { mode: 'still' } },
      { emitter_id: 'c', particle_type: 'carbon_dioxide', emitter_type: 'continuous', source: [0, 6, 0], emission_rate: 30, max_particles: 100, lifetime: [9, 9], motion: { mode: 'still' }, stop_condition: { after_s: 1 } },
    ] });
    step(R.particles, 1.6);
    const P = R.particles; const d = P.pool.data;
    const ys = (em) => { const out = []; for (let k = 0; k < P.pool.count; k += 1) { const s = P.pool.active[k]; if (P.emitter(em) && d.emitter[s] === P.emitterIds().indexOf(em)) out.push([d.pos[s * 3], d.pos[s * 3 + 1], d.pos[s * 3 + 2]]); } return out; };
    const pt = ys('p'); const ar = ys('a'); const vo = ys('v'); const pth = ys('pa'); const su = ys('s');
    const okPoint = pt.length === 10 && pt.every((q) => q[1] === 2 && q[0] === 0);
    const okArea = ar.length === 10 && ar.every((q) => q[1] === 3 && Math.abs(q[0]) <= 0.5 && Math.abs(q[2]) <= 0.5) && new Set(ar.map((q) => q[0])).size > 1;
    const okVol = vo.length === 10 && vo.every((q) => Math.abs(q[1] - 4) <= 0.5) && new Set(vo.map((q) => q[1])).size > 1;
    const okPath = pth.length === 10 && pth.every((q) => q[1] === 0 && q[0] >= -1e-6 && q[0] <= 1 + 1e-6);
    const okSurf = su.length === 10 && su.every((q) => Math.abs(Math.hypot(q[0] - 5, q[1], q[2]) - 0.5) < 0.02);
    check('Point·Area·Volume·Path·Surface Emitter 위치', okPoint && okArea && okVol && okPath && okSurf, `point ${okPoint} area ${okArea} volume ${okVol} path ${okPath} surface ${okSurf}`);
    const eb = P.emitter('b'); const ec = P.emitter('c');
    check('Burst: 한 번에 25개 후 정지 / Continuous: 초당 30개, 1초 뒤 정지 조건', eb.spawned === 25 && eb.state === 'stopped' && ec.state === 'stopped' && ec.spawned >= 28 && ec.spawned <= 31, `burst ${eb.spawned} ${eb.state}, continuous ${ec.spawned} ${ec.state}`);
  }
  // ---------- 이동 방식 ----------
  {
    const R = rig(); const P = R.particles;
    P.run({ action: 'particle_spawn', particle_type: 'oxygen', path_id: 't.line', count: 1, particle_id: 'loop1', lifetime: 0, speed: [1, 1], motion: { mode: 'path', end: 'loop', start_progress: 0 } });
    P.run({ action: 'particle_spawn', particle_type: 'oxygen', path_id: 't.line', count: 1, particle_id: 'die1', lifetime: 0, speed: [1, 1], motion: { mode: 'path', end: 'die', start_progress: 0 } });
    P.run({ action: 'particle_spawn', particle_type: 'oxygen', path_id: 't.line', count: 1, particle_id: 'stop1', lifetime: 0, speed: [1, 1], motion: { mode: 'path', end: 'stop', start_progress: 0 } });
    step(P, 1.5);
    const sl = P.slotOf('loop1'); const ss = P.slotOf('stop1');
    check('경로 이동: 끝에서 loop는 처음으로, die는 소멸, stop은 끝에서 정지', sl >= 0 && P.isActive(sl) && P.position(sl).x < 0.7 && P.slotOf('die1') < 0 && ss >= 0 && Math.abs(P.position(ss).x - 1) < 1e-3,
      `loop x ${sl >= 0 ? P.position(sl).x.toFixed(2) : '-'}, stop x ${ss >= 0 ? P.position(ss).x.toFixed(3) : '-'}`);
    // 분기
    P.load({ emitters: [{ emitter_id: 'br', particle_type: 'oxygen', emitter_type: 'burst', burst_count: 200, max_particles: 200, path_id: 't.line', lifetime: [0, 0], speed: [2, 2],
      motion: { mode: 'path', end: 'branch', spread_along: false, next: { 't.line': [{ path_id: 't.up', weight: 1 }, { path_id: 't.down', weight: 3 }], 't.up': [], 't.down': [] } } }] });
    step(P, 0.75, 1 / 60);
    let up = 0; let down = 0;
    for (let k = 0; k < P.pool.count; k += 1) { const s = P.pool.active[k]; const y = P.pool.data.pos[s * 3 + 1]; if (y > 0.05) up += 1; if (y < -0.05) down += 1; }
    check('경로 분기: 가중치(1:3) 비율로 다음 경로 선택', up > 20 && down > up * 2 && up + down >= 190, `위 ${up} · 아래 ${down}`);
    step(P, 2);
    check('분기 뒤 다음 경로가 없으면 소멸', P.emitter('br').alive === 0);
  }
  {
    const R = rig(); const P = R.particles;
    P.load({ emitters: [
      { emitter_id: 'w', particle_type: 'oxygen', emitter_type: 'volume', mode: 'burst', burst_count: 50, max_particles: 50, source: [0, 0, 0], size: [0.1, 0.1, 0.1], lifetime: [0, 0], speed: [0.5, 0.5], motion: { mode: 'wander', bounds: { min: [-0.2, -0.2, -0.2], max: [0.2, 0.2, 0.2] } } },
      { emitter_id: 'k', particle_type: 'neurotransmitter', emitter_type: 'point', mode: 'burst', burst_count: 30, max_particles: 30, source: [2, 0, 0], lifetime: [0, 0], speed: [1, 1], motion: { mode: 'seek', end: 'bind', targets: [[3, 0, 0], [3, 0.5, 0]], jitter: 0 } },
      { emitter_id: 'g', particle_type: 'platelet', emitter_type: 'volume', mode: 'burst', burst_count: 30, max_particles: 30, source: [0, 3, 0], size: [1, 1, 1], lifetime: [0, 0], speed: [1, 1], motion: { mode: 'seek', end: 'stop', target: [0, 5, 0], target_radius: 0.1 } },
      { emitter_id: 'x', particle_type: 'oxygen', emitter_type: 'point', mode: 'burst', burst_count: 20, max_particles: 20, source: [0, -3, 0], lifetime: [0, 0], speed: [1, 1], motion: { mode: 'disperse', center: [0, -3, 0] } },
      { emitter_id: 'f', particle_type: 'oxygen', emitter_type: 'volume', mode: 'burst', burst_count: 40, max_particles: 40, source: [-3, 0, 0], size: [0.2, 0.2, 0.2], lifetime: [0, 0], speed: [0.3, 0.3], motion: { mode: 'diffuse', end: 'die', target: [-2, 0, 0] } },
    ] });
    const d = P.pool.data; const idx = (id) => P.emitterIds().indexOf(id);
    const of = (id) => { const out = []; for (let k = 0; k < P.pool.count; k += 1) { const s = P.pool.active[k]; if (d.emitter[s] === idx(id)) out.push(s); } return out; };
    step(P, 0.05);
    const fx0 = of('f').reduce((a, s) => a + d.pos[s * 3], 0) / of('f').length;
    step(P, 4);
    const inBox = of('w').every((s) => [0, 1, 2].every((k) => Math.abs(d.pos[s * 3 + k]) <= 0.2 + 1e-6));
    check('제한 영역 무작위 이동: 50개 모두 상자 안', of('w').length === 50 && inBox);
    const bound = of('k').filter((s) => d.bound[s] === 1).length;
    check('수용체 결합 연출: 목표 도착 → 결합 상태·색 변경', bound === 30 && P.stats().bound >= 30, `결합 ${bound}`);
    const g = of('g'); const near = g.filter((s) => Math.hypot(d.pos[s * 3], d.pos[s * 3 + 1] - 5, d.pos[s * 3 + 2]) <= 0.18).length;   // 목표는 ±0.1 상자 안 (꼭짓점 0.173)
    check('집합: 목표 주변(±0.1 상자)에서 정지', near === 30, `${near}/30`);
    const xs = of('x'); const spread = xs.reduce((a, s) => a + Math.hypot(d.pos[s * 3], d.pos[s * 3 + 1] + 3, d.pos[s * 3 + 2]), 0) / xs.length;
    check('분산: 중심에서 바깥으로 (4초 뒤 평균 거리 > 3)', spread > 3, spread.toFixed(2));
    const fl = of('f'); const fx1 = fl.length ? fl.reduce((a, s) => a + d.pos[s * 3], 0) / fl.length : -2;
    check('개념적 확산: 목표 쪽으로 이동하거나 도착해 사라짐', fx1 > fx0 + 0.2 || fl.length < 40, `평균 x ${fx0.toFixed(2)} → ${fx1.toFixed(2)}, 남은 ${fl.length}`);
  }
  // ---------- InstancedMesh ----------
  {
    const R = rig(); const P = R.particles;
    const renderer = new THREE.WebGLRenderer({ canvas: document.createElement('canvas') });
    renderer.setSize(320, 240, false);
    const cam = new THREE.PerspectiveCamera(50, 4 / 3, 0.01, 100); cam.position.set(0.5, 0, 3); cam.lookAt(0.5, 0, 0);
    P.run({ action: 'particle_spawn', particle_type: 'platelet', path_id: 't.line', count: 1000, lifetime: 0, speed: [0.1, 0.2], motion: { mode: 'path', end: 'loop' } });
    P.run({ action: 'particle_spawn', particle_type: 'oxygen', path_id: 't.line', count: 500, lifetime: 0, speed: [0.1, 0.2], motion: { mode: 'path', end: 'loop' } });
    P.update(1 / 30);
    renderer.render(R.scene, cam);
    const calls = renderer.info.render.calls;
    check('InstancedMesh: 혈소판 1,000개 + 산소 500개 = Draw Call 2', calls === 2 && P.stats().groups === 2, `calls ${calls}`);
    const g = P.renderer.root.children.find((o) => o.isInstancedMesh);
    const bs = g.boundingSphere;
    check('위치를 바꾼 뒤 Bounding Sphere 갱신 (입자 범위 포함)', bs.center.x > 0.3 && bs.center.x < 0.7 && bs.radius >= 0.49, `center ${bs.center.x.toFixed(2)} r ${bs.radius.toFixed(3)}`);
    // 화면 밖이면 그리지 않음 (Frustum Culling)
    cam.position.set(50, 50, 50); cam.lookAt(60, 60, 60); cam.updateMatrixWorld();
    renderer.render(R.scene, cam);
    check('Frustum Culling: 화면 밖 입자 그룹은 그리지 않음', renderer.info.render.calls === 0, `calls ${renderer.info.render.calls}`);
    // 선택 (instanceId → 슬롯)
    P.clear();
    P.load({ particle_types: { pick_cell: { render: 'mesh', model: 'wbc', size: 0.2, color: '#ffffff', selectable: true } } });
    P.run({ action: 'particle_spawn', particle_type: 'pick_cell', position: [0, 0, 0], count: 1, particle_id: 'cell_a', lifetime: 0, motion: { mode: 'still' } });
    P.update(1 / 30);
    const ray = new THREE.Raycaster(new THREE.Vector3(0, 0, 5), new THREE.Vector3(0, 0, -1));
    const hit = P.pick(ray);
    check('필요한 경우 개별 인스턴스 선택 (instanceId → particle_id)', hit && hit.particle_id === 'cell_a', JSON.stringify(hit && { type: hit.type, id: hit.particle_id }));
    // 품질: density
    P.clear();
    P.load({ emitters: [{ emitter_id: 'q', particle_type: 'oxygen', emitter_type: 'path', path_id: 't.line', emission_rate: 1000, max_particles: 400, lifetime: [0, 0], speed: [0.1, 0.1], motion: { mode: 'path', end: 'loop' } }] });
    step(P, 1);
    const hi = P.stats().active;
    P.setQuality({ density: 0.25 });
    const lo = P.stats().active;
    P.run({ action: 'emitter_set_rate', target: 'q', scale: 2 });
    P.setQuality({ density: 0.5 });
    step(P, 1);
    check('품질 배율: 화면 개수만 바뀜(400 → 100 → 200), 생리 배율(scale 2)은 그대로', hi === 400 && lo === 100 && P.stats().active === 200 && P.emitter('q').rateScale === 2, `${hi} → ${lo} → ${P.stats().active}`);
    P.setQuality({ maxParticles: 50 });
    check('최대 입자 수 낮추면 초과분 정리', P.stats().active <= 50);
    P.clear();
    renderer.render(R.scene, cam);
    check('장면 정리: 그룹·Geometry·Material 해제', P.stats().groups === 0 && R.tracker.stats().geometries === 0 && R.tracker.stats().materials === 0, JSON.stringify(R.tracker.stats()));
    renderer.dispose();
  }
  // ---------- 명령 검증 · Hero 분리 ----------
  {
    const R = rig(); const P = R.particles;
    const actors = createActorManager({ registry: R.registry, tracker: R.tracker, materials: R.materials });
    const motion = createMotionController({ paths: R.paths, actors });
    const mcmd = createMotionCommands({ paths: R.paths, actors, motion, camera: { startFollow() { return true; }, stopFollow() {} } });
    const runner = createCommandRunner({ whenSettled: () => Promise.resolve() }, { registry: R.registry, materials: R.materials, camera: {}, motion: mcmd, particles: P });
    actors.create({ actor_id: 'hero', actor_type: 'red_blood_cell', path_id: 't.line', speed: 0.5 });
    motion.setPath('hero', 't.line', { progress: 0 });
    P.load({ emitters: [{ emitter_id: 'bg', particle_type: 'red_blood_cell', emitter_type: 'path', path_id: 't.line', emission_rate: 100, max_particles: 50, lifetime: [0, 0], motion: { mode: 'path', end: 'loop' } }] });
    const bad = await runner.run([
      { action: 'emitter_start', target: 'nope' }, { action: 'emitter_set_rate', target: 'bg', value: -1 }, { action: 'particle_quality', value: 'max' },
      { action: 'particle_spawn', particle_type: 'unicorn', position: [0, 0, 0] }, { action: 'particle_set_path', target: 'bg', path_id: 'x' }, { action: 'particle_remove', target: 'ghost' },
    ]);
    check('잘못된 입자 명령 6개 모두 거부 (실행 전 검증)', bad.failed === 6 && bad.applied === 0, bad.errors.slice(0, 2).join(' / '));
    const good = await runner.run([{ action: 'emitter_pause', target: 'bg' }, { action: 'emitter_start', target: 'bg' }, { action: 'particle_set_path', target: 'bg', path_id: 't.up' }, { action: 'particle_set_state', target: 'bg', value: 'deoxygenated' }]);
    step(P, 1);
    const reg0 = R.registry.size;
    check('올바른 명령 적용 + 배경 입자는 Registry에 등록되지 않음', good.applied === 4 && R.registry.size === reg0 && R.registry.has('hero') && !R.registry.ids().some((id) => id.startsWith('p')), `registry ${R.registry.size}`);
    motion.move('hero', {});
    for (let i = 0; i < 30; i += 1) { motion.tick(1 / 30); P.update(1 / 30); }
    const heroBefore = actors.get('hero').distance;
    await runner.run([{ action: 'particle_clear' }]);
    P.setQuality({ density: 0 });
    for (let i = 0; i < 30; i += 1) { motion.tick(1 / 30); P.update(1 / 30); }
    check('배경 입자를 지우거나 품질 0이어도 Hero 이동은 그대로', P.stats().active === 0 && actors.get('hero').distance > heroBefore, `hero ${heroBefore.toFixed(3)} → ${actors.get('hero').distance.toFixed(3)}`);
    P.pause();
    const before = P.stats().spawned;
    P.setQuality({ density: 1 }); step(P, 1);
    check('일시정지 중에는 생성·이동 없음', P.stats().spawned === before && P.paused);
    P.clear();
    check('장면 정리(clear)는 일시정지를 풀고 세션 번호를 올림', !P.paused && P.session >= 1);
  }
  // ---------- Asset Cache ----------
  {
    const tracker = createResourceTracker();
    const loader = createModelLoader();
    const cache = createAssetCache({ loader, tracker, budgetBytes: 10 * 1024 * 1024 });
    const url = '../assets/anatomy/regulation/internal-carotid.glb';
    const [a, b] = await Promise.all([cache.acquire('carotid', { url }), cache.acquire('carotid', { url })]);
    const st = cache.stats();
    let geoA = null; a.root.traverse((o) => { if (o.isMesh && !geoA) geoA = o.geometry; });
    let geoB = null; b.root.traverse((o) => { if (o.isMesh && !geoB) geoB = o.geometry; });
    check('같은 모델 동시 요청: 한 번만 내려받고 Promise 공유, 복제본은 Geometry 공유', st.misses === 1 && st.shared === 1 && a.root !== b.root && geoA === geoB, JSON.stringify({ miss: st.misses, shared: st.shared }));
    tracker.retain(a.root); tracker.retain(b.root);      // 장면에 넣은 것처럼
    tracker.release(a.root); cache.release('carotid');   // 하나를 장면에서 뺌
    check('한 장면이 빼도 다른 장면이 쓰는 공유 Geometry는 해제되지 않음', tracker.count(geoA) >= 2 && cache.refs('carotid') === 1, `geo refs ${tracker.count(geoA)}`);
    tracker.release(b.root); cache.release('carotid');
    check('참조 0이 되어도 예산 안이면 캐시에 남음 (재사용)', cache.has('carotid') && tracker.count(geoA) === 1);
    const c = await cache.acquire('carotid', { url });
    check('다시 요청하면 캐시 hit (내려받지 않음)', cache.stats().hits >= 1 && cache.stats().misses === 1 && c.fromCache);
    cache.release('carotid');
    cache.setBudget(0);
    check('예산을 넘으면 참조 0인 모델을 내보내고 자원 해제', !cache.has('carotid') && tracker.count(geoA) === 0 && cache.stats().evictions === 1);
    let current = true;
    const p = cache.acquire('carotid2', { url: '../assets/anatomy/regulation/pancreas.glb', isCurrent: () => current });
    current = false;   // 기다리는 사이 장면 전환
    const late = await p;
    check('로딩 중 장면이 바뀌면 늦게 온 결과를 쓰지 않음 (참조 반환)', late === null && cache.stats().stale === 1 && cache.refs('carotid2') === 0);
  }
  // ---------- 스트리밍·매니페스트 ----------
  {
    const manifest = await (await fetch('../content/assets/manifest.json', { cache: 'no-cache' })).json();
    const ids = new Set(manifest.assets.map((a) => a.asset_id));
    const systems = manifest.systems.map((s) => s.id);
    check('매니페스트: 11개 계통 ID, 자산마다 필수 필드·상대 경로', systems.length === 11 && manifest.assets.every((a) => a.url && !a.url.startsWith('/') && !/^https?:/.test(a.url) && a.license && a.coordinate_system && a.verification_status && Array.isArray(a.anatomical_ids)),
      `자산 ${manifest.assets.length}개`);
    check('매니페스트: LOD 그룹은 실제 파일이 있는 수준만 (body-skin 0~3)', JSON.stringify(manifest.lod_groups) === JSON.stringify({ 'bp3d-body-skin': [0, 1, 2, 3] }) && ids.has('bp3d-body-skin-lod3'));
    check('해부학 ID와 자산 ID 분리: 한 자산이 여러 구조, 구조 → 자산 질의', manifest.assets.some((a) => a.anatomical_ids.length > 5));
    const tracker = createResourceTracker();
    const cache = createAssetCache({ loader: createModelLoader(), tracker });
    const placed = [];
    const local = { ...manifest, assets: manifest.assets.map((a) => ({ ...a, url: `../${a.url}` })) };   // 테스트 페이지(/tests/) 기준 경로
    const st = createAssetStreaming({ manifest: local, cache, addModel: (res, id) => { placed.push(id); tracker.retain(res.root); return id; }, removeModel: () => {}, concurrency: 1 });
    const q1 = st.query.bySystem('urinary').map((a) => a.asset_id);
    const q2 = st.query.byStructure(manifest.assets.find((a) => a.asset_id === 'bp3d-cv-aorta').anatomical_ids[0]).map((a) => a.asset_id);
    const req = st.request(['bp3d-reg-pancreas', 'bp3d-reg-carotid-branch']);
    await new Promise((r) => setTimeout(r, 0));   // 첫 요청은 이미 내려받는 중, 둘째는 대기열
    st.nextSession();
    const res = await req;
    check('계통·구조별 질의, 세션이 바뀌면 대기 요청 취소', q1.includes('bp3d-reg-kidneys-adrenals') && q2.includes('bp3d-cv-aorta') && res.every((x) => x === null) && placed.length === 0, `urinary ${q1.join(',')}`);
    const r2 = await st.request(['bp3d-reg-pancreas']);
    const r3 = await st.request(['bp3d-reg-pancreas']);
    check('이미 장면에 있는 자산은 다시 넣지 않음', r2[0] && r2[0].registryId === 'bp3d-reg-pancreas' && r3[0] && r3[0].already && placed.length === 1, JSON.stringify({ r2: r2[0], r3: r3[0], placed }));
  }
  // ---------- 품질 관리자 ----------
  {
    const q = createQualityManager({ initial: 'high', storageKey: 'nf3d.quality.test' });
    let got = null;
    q.onChange((s) => { got = s; });
    q.setMode('low');
    check('품질 프리셋 적용 (Low: 입자 25%, 픽셀 비율 1, 동시 로딩 1)', got && got.level === 'low' && got.particleDensity === 0.25 && got.pixelRatio === 1 && got.loadConcurrency === 1);
    check('프리셋 4종과 Auto, 그림자·후처리는 항상 꺼짐(엔진에 없음)', ['low', 'medium', 'high', 'ultra'].every((k) => QUALITY_PRESETS[k] && QUALITY_PRESETS[k].shadows === false && QUALITY_PRESETS[k].postprocessing === false) && q.setMode('auto') && !q.setMode('max'));
    try { localStorage.removeItem('nf3d.quality.test'); } catch (_) { /* 없음 */ }
  }
  const passed = results.filter((x) => x.ok).length;
  return { passed, total: results.length, results };
}
