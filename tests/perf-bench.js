// STEP 04-D 성능 벤치마크: 개별 Mesh(기존 Actor Engine) ↔ InstancedMesh(Particle Engine)
// - 같은 Geometry(혈소판 형태: SphereGeometry 16×8, 256 삼각형)와 같은 Material 종류(MeshStandardMaterial), 같은 원형 경로 이동.
//   개별 Mesh 방식은 기존 actor-manager + motion-controller를 그대로 쓴다(= 최적화 전 방식).
// - 화면 주사율에 묶이지 않도록 requestAnimationFrame 대신 직접 프레임을 돌린다:
//   한 프레임 = 이동 갱신 + renderer.render + 1픽셀 readPixels(GPU 작업이 끝날 때까지 기다림).
//   → "프레임 처리 시간"은 실제 측정값, "환산 FPS"는 1000 ÷ 평균 프레임 시간(화면 주사율 제한 없음)이다. 실제 화면 FPS와 다르다.
// - 실행: 로컬 서버에서 /tests/perf-bench.html (창이 보이는 상태에서 실행 권장. 결과는 JSON으로 내려받을 수 있다)

import * as THREE from 'three';
import { createResourceTracker } from '../js/engine/resource-tracker.js';
import { createRegistry } from '../js/engine/object-registry.js';
import { createMaterialController } from '../js/engine/material-controller.js';
import { createPathEngine } from '../js/motion/path-engine.js';
import { createActorManager } from '../js/motion/actor-manager.js';
import { createMotionController } from '../js/motion/motion-controller.js';
import { createParticleEngine } from '../js/particles/particle-engine.js';

export const COUNTS = [100, 250, 500, 1000, 2000, 5000];
const FRAMES = 90;
const WARM = 10;

function pct(sorted, p) { return sorted[Math.min(sorted.length - 1, Math.max(0, Math.ceil((p / 100) * sorted.length) - 1))]; }
const r2 = (v) => Math.round(v * 100) / 100;

export function makeRig(width = 960, height = 600) {
  const canvas = document.createElement('canvas');
  canvas.width = width; canvas.height = height;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(1);
  renderer.setSize(width, height, false);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xf3f5f8);
  scene.add(new THREE.AmbientLight(0xffffff, 1.2));
  const sun = new THREE.DirectionalLight(0xffffff, 2.2); sun.position.set(5, 10, 7); scene.add(sun);
  const camera = new THREE.PerspectiveCamera(50, width / height, 0.05, 100);
  camera.position.set(0, 5, 7); camera.lookAt(0, 0, 0);
  const world = new THREE.Group(); scene.add(world);
  const tracker = createResourceTracker();
  const registry = createRegistry(world, tracker);
  const materials = createMaterialController({ registry });
  const paths = createPathEngine({ scene, registry });
  paths.setShowPaths(false);
  paths.load({ paths: [{ path_id: 'bench.ring', curve_type: 'catmull_rom', closed: true, verification_status: 'TEST_PATH',
    points: [[2.5, 0, 0], [0, 0.4, 2.5], [-2.5, 0, 0], [0, -0.4, -2.5]].map((p) => ({ space: 'scene', position: p })) }] });
  const gl = renderer.getContext();
  const px = new Uint8Array(4);
  const sync = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  return { renderer, scene, camera, tracker, registry, materials, paths, sync, canvas };
}

function frameLoop(rig, tick, frames = FRAMES) {
  const dt = 1 / 60;
  const times = [];
  for (let i = 0; i < frames + WARM; i += 1) {
    const t0 = performance.now();
    tick(dt);
    rig.renderer.render(rig.scene, rig.camera);
    rig.sync();
    const ms = performance.now() - t0;
    if (i >= WARM) times.push(ms);
  }
  times.sort((a, b) => a - b);
  const avg = times.reduce((a, b) => a + b, 0) / times.length;
  return { avg: r2(avg), p50: r2(pct(times, 50)), p95: r2(pct(times, 95)), p99: r2(pct(times, 99)), max: r2(times[times.length - 1]), fps_equiv: r2(1000 / avg) };
}

const yieldUi = () => new Promise((r) => setTimeout(r, 0));

// 개별 Mesh (기존 Actor Engine)
async function benchMesh(rig, n) {
  const actors = createActorManager({ registry: rig.registry, tracker: rig.tracker, materials: rig.materials });
  const motion = createMotionController({ paths: rig.paths, actors });
  const mem0 = { ...rig.renderer.info.memory };
  const t0 = performance.now();
  for (let i = 0; i < n; i += 1) {
    const id = `b${i}`;
    actors.create({ actor_id: id, actor_type: 'platelet', model_id: 'platelet', display_size: 0.08, speed: 0.4 + (i % 7) * 0.05 });
    motion.setPath(id, 'bench.ring', { progress: i / n });
    motion.move(id, { loops: 1e9 });
  }
  const createMs = performance.now() - t0;
  await yieldUi();
  const timing = frameLoop(rig, (dt) => { rig.paths.tick(); motion.tick(dt); });
  const info = { calls: rig.renderer.info.render.calls, triangles: rig.renderer.info.render.triangles };
  const memMid = { ...rig.renderer.info.memory, tracker: rig.tracker.stats() };
  // 정리
  motion.cancelAll('bench');
  actors.clear();
  rig.renderer.render(rig.scene, rig.camera);
  const memAfter = { ...rig.renderer.info.memory, tracker: rig.tracker.stats() };
  return { mode: 'mesh', n, create_ms: r2(createMs), ...timing, draw_calls: info.calls, triangles: info.triangles, mem_before: mem0, mem_during: memMid, mem_after: memAfter };
}

// InstancedMesh (Particle Engine)
async function benchInstanced(rig, n) {
  const particles = createParticleEngine({ scene: rig.scene, paths: rig.paths, tracker: rig.tracker, maxParticles: Math.max(n, 100), seed: 7 });
  particles.load({ particle_types: { bench_platelet: { render: 'mesh', model: 'platelet', size: 0.08, color: '#f0c27a' } } });
  const mem0 = { ...rig.renderer.info.memory };
  const t0 = performance.now();
  particles.run({ action: 'particle_spawn', particle_type: 'bench_platelet', count: n, path_id: 'bench.ring', lifetime: 0, speed: [0.4, 0.7], motion: { mode: 'path', end: 'loop' } });
  particles.update(0);
  const createMs = performance.now() - t0;
  await yieldUi();
  const timing = frameLoop(rig, (dt) => { rig.paths.tick(); particles.update(dt); });
  const info = { calls: rig.renderer.info.render.calls, triangles: rig.renderer.info.render.triangles };
  const memMid = { ...rig.renderer.info.memory, tracker: rig.tracker.stats() };
  const st = particles.stats();
  particles.clear();
  rig.renderer.render(rig.scene, rig.camera);
  const memAfter = { ...rig.renderer.info.memory, tracker: rig.tracker.stats() };
  return { mode: 'instanced', n, active: st.active, update_ms: st.updateMs, create_ms: r2(createMs), ...timing, draw_calls: info.calls, triangles: info.triangles, mem_before: mem0, mem_during: memMid, mem_after: memAfter };
}

export async function runBench({ counts = COUNTS, log = console.log } = {}) {
  const rig = makeRig();
  const env = { ua: navigator.userAgent, renderer: (() => { const gl = rig.renderer.getContext(); const ext = gl.getExtension('WEBGL_debug_renderer_info'); return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'unknown'; })(), canvas: '960x600', pixel_ratio: 1, frames: FRAMES, hidden: document.hidden };
  log(`환경: ${env.renderer}`);
  const rows = [];
  for (const n of counts) {
    for (const mode of ['mesh', 'instanced']) {
      const r = mode === 'mesh' ? await benchMesh(rig, n) : await benchInstanced(rig, n);
      rows.push(r);
      log(`${mode.padEnd(9)} ${String(n).padStart(5)}개: 프레임 평균 ${r.avg} ms (p95 ${r.p95}, p99 ${r.p99}) · 환산 ${r.fps_equiv} FPS · Draw ${r.draw_calls} · 삼각형 ${r.triangles} · 생성 ${r.create_ms} ms · geo ${r.mem_during.geometries}→${r.mem_after.geometries}`);
      await yieldUi();
    }
  }
  rig.renderer.dispose();
  return { env, rows };
}
