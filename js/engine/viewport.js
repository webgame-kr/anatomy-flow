// 3D Viewport: Scene, Renderer, Camera, Light, Helper, OrbitControls, 반응형, 렌더링 루프

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const CAMERA_HOME = new THREE.Vector3(7, 6, 9);
const TARGET_HOME = new THREE.Vector3(0, 0.5, 0);

export function checkWebGL() {
  try {
    const canvas = document.createElement('canvas');
    const gl = canvas.getContext('webgl2') || canvas.getContext('webgl');
    if (!gl) return { ok: false, reason: '이 브라우저 또는 그래픽 드라이버가 WebGL을 지원하지 않습니다.' };
    return { ok: true, version: canvas.getContext('webgl2') ? 'WebGL 2' : 'WebGL 1' };
  } catch (err) {
    return { ok: false, reason: `WebGL 확인 중 오류: ${err.message}` };
  }
}

export function createViewport(container, { onFrame, onStats, onContextLost, onContextRestored, onFrameTime } = {}) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(getComputedStyle(document.body).getPropertyValue('--viewport-bg').trim() || 0xf3f5f8);   // 불러오는 동안 밝은 화면이 번쩍이지 않게

  const renderer = new THREE.WebGLRenderer({ antialias: true });
  let pixelRatioCap = 2;            // STEP 04-D: 그래픽 품질이 정한다 (기본은 기존과 같이 최대 2)
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, pixelRatioCap));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  container.appendChild(renderer.domElement);

  const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 500);
  camera.position.copy(CAMERA_HOME);

  // 조명
  const ambient = new THREE.AmbientLight(0xffffff, 1.2);
  const sun = new THREE.DirectionalLight(0xffffff, 2.2);
  sun.position.set(5, 10, 7);
  scene.add(ambient, sun);

  // 보조 도구 (바닥 격자, 축: x 빨강 · y 초록 · z 파랑)
  const grid = new THREE.GridHelper(20, 20, 0x9aa4b2, 0xd5dae2);
  const axes = new THREE.AxesHelper(3);
  axes.position.y = 0.002;
  scene.add(grid, axes);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.copy(TARGET_HOME);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.minDistance = 2;
  controls.maxDistance = 60;
  controls.maxPolarAngle = Math.PI * 0.495;   // 바닥 아래로 내려가지 않게
  controls.update();

  // 화면 크기 변화 대응
  function resize() {
    const w = Math.max(1, container.clientWidth);
    const h = Math.max(1, container.clientHeight);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  // 크기를 바꾸면 캔버스가 지워진다. 바로 바꾸면 한 프레임이 하얗게 비므로 다음 프레임을 그리기 직전에 바꾼다(STEP 07)
  let resizePending = false;
  const observer = new ResizeObserver(() => { resizePending = true; });
  observer.observe(container);
  resize();

  renderer.domElement.addEventListener('webglcontextlost', (e) => {
    e.preventDefault();
    if (onContextLost) onContextLost();
  });
  renderer.domElement.addEventListener('webglcontextrestored', () => { resizePending = true; if (onContextRestored) onContextRestored(); });

  // 렌더링 루프 (Python은 여기서 부르지 않는다)
  let renderOverride = null;
  let baseLights = true;
  const clock = new THREE.Clock();
  let frames = 0;
  let statTime = 0;
  renderer.setAnimationLoop(() => {
    const raw = clock.getDelta();
    const dt = Math.min(raw, 0.1);
    const t0 = performance.now();
    if (resizePending) { resizePending = false; resize(); }
    if (onFrame) onFrame(dt);
    controls.update();
    // STEP 05-F: 후처리 렌더러가 있으면 그것을 쓴다(통계는 한 프레임의 모든 패스를 더한 값)
    if (renderOverride) { renderer.info.autoReset = false; renderer.info.reset(); renderOverride(); } else { renderer.info.autoReset = true; renderer.render(scene, camera); }
    // STEP 04-D: 프레임 간격(raw, 초)과 이번 프레임 처리 시간(ms, CPU 제출 기준 — GPU 완료 시간은 아님)
    if (onFrameTime) onFrameTime(raw, performance.now() - t0, renderer.info.render);
    frames += 1;
    statTime += dt;
    if (statTime >= 0.5) {
      if (onStats) {
        onStats({
          fps: Math.round(frames / statTime),
          calls: renderer.info.render.calls,
          triangles: renderer.info.render.triangles,
          geometries: renderer.info.memory.geometries,
          textures: renderer.info.memory.textures,
          size: `${renderer.domElement.width}×${renderer.domElement.height}`,
        });
      }
      frames = 0;
      statTime = 0;
    }
  });

  // 클릭(드래그가 아닌 짧은 클릭)으로 객체 선택
  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();
  let downAt = null;
  function pick(clientX, clientY, meshes) {
    const rect = renderer.domElement.getBoundingClientRect();
    pointer.x = ((clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);
    const hits = raycaster.intersectObjects(meshes, false);
    return hits.length > 0 ? hits[0].object : null;
  }
  function onPick(handler, getMeshes) {
    renderer.domElement.addEventListener('pointerdown', (e) => { downAt = { x: e.clientX, y: e.clientY }; });
    renderer.domElement.addEventListener('pointerup', (e) => {
      if (!downAt) return;
      const moved = Math.abs(e.clientX - downAt.x) + Math.abs(e.clientY - downAt.y);
      downAt = null;
      if (moved > 5) return;   // 회전 드래그였음
      handler(pick(e.clientX, e.clientY, getMeshes()));
    });
  }

  function resetCamera() {
    camera.position.copy(CAMERA_HOME);
    controls.target.copy(TARGET_HOME);
    controls.update();
  }

  // STEP 02: 장면별 조명·배경 (studio: STEP 01 기본값, soft: 그림자 대비가 약한 관찰용)
  function setLighting(name, background) {
    if (!baseLights) { if (background) scene.background = new THREE.Color(background); return; }
    if (name === 'soft') {
      ambient.intensity = 1.8;
      sun.intensity = 1.2;
    } else {
      ambient.intensity = 1.2;
      sun.intensity = 2.2;
    }
    if (background) scene.background = new THREE.Color(background);
  }

  // STEP 04-D: 픽셀 비율 상한 (그래픽 품질). 화면 크기를 다시 맞춘다
  function setPixelRatioCap(cap) {
    if (!(cap > 0)) return;
    pixelRatioCap = cap;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, pixelRatioCap));
    resizePending = true;
  }

  // STEP 05-F: 의료 조명을 쓰는 화면에서는 기본 조명을 끈다
  function setBaseLights(on) { baseLights = on; ambient.visible = on; sun.visible = on; }
  function setRenderOverride(fn) { renderOverride = fn; }
  function renderNow() { if (renderOverride) renderOverride(); else renderer.render(scene, camera); }

  return { renderNow, setBaseLights, setRenderOverride, THREE, scene, renderer, camera, controls, grid, axes, onPick, resetCamera, setLighting, setPixelRatioCap, get pixelRatio() { return renderer.getPixelRatio(); } };
}
