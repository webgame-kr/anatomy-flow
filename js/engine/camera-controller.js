// Camera Controller: Orbit(OrbitControls) 위에 Focus · Overview · Presets · 부드러운 이동
// 모델 크기가 달라도 Bounding Sphere 반지름으로 거리·near·far·확대 범위를 계산한다.

import * as THREE from 'three';
import { boxOf } from './object-registry.js';

// 프리셋 방향 (모델이 +Z 쪽을 바라보고 Y가 위인 기준. 장면의 coordinate_system으로 바꿀 수 있다)
// 좌측/우측 = 모델의 해부학적 좌측/우측 면을 보는 시점 (+Z를 보는 모델의 왼쪽은 +X)
const PRESETS = {
  front: new THREE.Vector3(0, 0, 1),
  back: new THREE.Vector3(0, 0, -1),
  left: new THREE.Vector3(1, 0, 0),
  right: new THREE.Vector3(-1, 0, 0),
  top: new THREE.Vector3(0, 1, 0.0001),
  bottom: new THREE.Vector3(0, -1, 0.0001),   // STEP 05-E: 아래쪽(maxPolarAngle을 푼 화면에서만 의미)
  iso: new THREE.Vector3(1, 0.75, 1),
};
const PRESET_NAMES = { front: '정면', back: '후면', left: '좌측', right: '우측', top: '상단', bottom: '하단', iso: '사선' };

export function createCameraController({ camera, controls, registry }) {
  let anim = null;          // 진행 중인 카메라 이동 (하나만)
  let reduced = false;      // STEP 05-E: 움직임 줄이기 — 카메라 전환을 즉시 한다
  let home = { position: camera.position.clone(), target: controls.target.clone(), fov: camera.fov };
  let followId = null;      // STEP 03 확장: 추적 대상
  let frame = { front: new THREE.Vector3(0, 0, 1), up: new THREE.Vector3(0, 1, 0) };

  // 사용자가 직접 조작하면 진행 중인 이동을 멈춘다
  controls.addEventListener('start', () => { stopAnim(false); });
  function stopAnim(done) { const a = anim; anim = null; if (a && a.resolve) a.resolve(done); }

  function setHome(position, target, fov) {
    home = { position: new THREE.Vector3(...position), target: new THREE.Vector3(...target), fov: fov || camera.fov };
  }

  // 장면 좌표계: front 방향(예: '+Z', '-Y')을 프리셋 기준으로 쓴다
  function setCoordinateSystem(cs = {}) {
    const parse = (s, fallback) => {
      const m = /^([+-])([XYZ])$/i.exec(String(s || ''));
      if (!m) return fallback.clone();
      const v = new THREE.Vector3();
      v[m[2].toLowerCase()] = m[1] === '-' ? -1 : 1;
      return v;
    };
    frame = { front: parse(cs.front, new THREE.Vector3(0, 0, 1)), up: parse(cs.up, new THREE.Vector3(0, 1, 0)) };
  }

  function presetDirection(name) {
    // 기본 프리셋(+Z front, +Y up)을 장면 좌표계로 회전
    const base = PRESETS[name];
    if (!base) return null;
    const m = new THREE.Matrix4().makeBasis(
      new THREE.Vector3().crossVectors(frame.up, frame.front).normalize(), frame.up, frame.front,
    );
    return base.clone().applyMatrix4(m).normalize();
  }

  function fitDistance(radius) {
    const vFov = THREE.MathUtils.degToRad(camera.fov);
    const hFov = 2 * Math.atan(Math.tan(vFov / 2) * camera.aspect);
    const fov = Math.min(vFov, hFov);
    return (radius / Math.sin(fov / 2)) * 1.1;
  }

  // 크기에 맞춰 near/far와 확대 범위를 조정
  function adaptRange(radius, distance) {
    camera.near = Math.max(0.001, distance / 500);
    camera.far = Math.max(100, distance * 50 + radius * 10);
    camera.updateProjectionMatrix();
    controls.minDistance = Math.max(0.01, radius * 0.15);
    controls.maxDistance = Math.max(controls.minDistance * 10, distance * 8);
  }

  function animateTo(position, target, duration = 700) {
    if (reduced) duration = 0;
    stopAnim(false);
    anim = {
      t: 0,
      duration: Math.max(0.001, duration / 1000),
      fromPos: camera.position.clone(),
      fromTarget: controls.target.clone(),
      toPos: position.clone(),
      toTarget: target.clone(),
    };
    if (duration <= 0) tick(1);
  }

  // ---------- STEP 03-C: 추적 카메라 ----------
  // mode: 'overview' | 'orbit' | 'follow'(Actor 뒤에서) | 'checkpoint' | 'first_person'
  // follow 대상은 레지스트리 객체 ID. 이동 방향은 객체의 앞쪽(+Z, 회전 반영)으로 본다.
  let mode = 'orbit';
  const follow = { distance: 1, height: 0.35, side: 0, smooth: 6, lookAhead: 0.5, suspended: false, savedNear: null };
  const fv = { pos: new THREE.Vector3(), look: new THREE.Vector3(), fwd: new THREE.Vector3(), up: new THREE.Vector3(), right: new THREE.Vector3(), q: new THREE.Quaternion() };

  // 사용자가 직접 돌리거나 확대하면 추적을 잠시 멈춘다 (resumeFollow로 다시)
  controls.addEventListener('start', () => {
    if (followId && (mode === 'follow' || mode === 'first_person')) follow.suspended = true;
  });

  function startFollow(id, opts = {}) {
    if (!registry.has(id)) return false;
    followId = id;
    mode = opts.firstPerson ? 'first_person' : 'follow';
    follow.style = opts.style || 'chase';
    if (opts.direction) follow.dir = opts.direction.clone().normalize();
    follow.lastLook = null;
    for (const k of ['distance', 'height', 'side', 'smooth', 'lookAhead']) if (Number.isFinite(opts[k])) follow[k] = opts[k];
    follow.suspended = false;
    stopAnim(false);
    // 작은 모델 안쪽을 볼 때 near가 크면 화면이 잘린다 → 추적 중에는 near를 거리에 맞춰 줄인다
    if (follow.savedNear === null) {
      follow.savedNear = camera.near;
      // OrbitControls의 거리·각도 제한이 추적 위치와 싸우지 않도록 잠시 푼다
      follow.savedLimits = { min: controls.minDistance, polar: controls.maxPolarAngle };
      controls.minDistance = 0.00001;
      controls.maxPolarAngle = Math.PI;
    }
    camera.near = Math.max(0.0001, Math.min(camera.near, follow.distance / 50, 0.01));
    camera.updateProjectionMatrix();
    return true;
  }

  function stopFollow() {
    followId = null;
    follow.suspended = false;
    if (mode === 'follow' || mode === 'first_person') mode = 'orbit';
    if (follow.savedNear !== null) {
      controls.minDistance = follow.savedLimits.min;
      controls.maxPolarAngle = follow.savedLimits.polar;
      camera.near = follow.savedNear;
      camera.updateProjectionMatrix();
      follow.savedNear = null;
    }
  }

  function followPose(dt) {
    const obj = registry.get(followId).object3D;
    obj.updateWorldMatrix(true, false);
    obj.getWorldPosition(fv.look);
    obj.getWorldQuaternion(fv.q);
    fv.fwd.set(0, 0, 1).applyQuaternion(fv.q).normalize();
    fv.up.set(0, 1, 0);
    fv.right.crossVectors(fv.fwd, fv.up);
    if (fv.right.lengthSq() < 1e-6) fv.right.set(1, 0, 0);   // 수직 이동 때 기준축 대체
    fv.right.normalize();
    const k = 1 - Math.exp(-dt * follow.smooth);
    if (mode === 'follow' && follow.style !== 'chase') {
      // STEP 06-B: side = 대상의 회전을 따라 돌지 않고 정해 둔 쪽에서 나란히 간다 / ahead = 진행 방향을 조금 앞서 본다
      if (!follow.lastLook) follow.lastLook = controls.target.clone();
      fv.look.addScaledVector(fv.fwd, follow.distance * (follow.style === 'ahead' ? 0.45 : 0.12));
      follow.lastLook.lerp(fv.look, k);
      const off = fv.pos.copy(camera.position).sub(controls.target);
      const len = Math.max(1e-6, off.length());
      const want = fv.right.copy(follow.dir || fv.up);
      off.normalize().lerp(want, 1 - Math.exp(-dt * 0.9)).normalize();
      const dist = len + (follow.distance - len) * (1 - Math.exp(-dt * 2.2));
      controls.target.copy(follow.lastLook);
      camera.position.copy(follow.lastLook).addScaledVector(off, dist);
      setNear(dist);
      return;
    }
    if (mode === 'first_person') {
      // 1인칭: 객체 바로 뒤에서 진행 방향을 본다
      fv.pos.copy(fv.look).addScaledVector(fv.fwd, -follow.distance * 0.15);
      fv.look.addScaledVector(fv.fwd, follow.distance);
    } else {
      fv.pos.copy(fv.look).addScaledVector(fv.fwd, -follow.distance)
        .addScaledVector(fv.up, follow.height).addScaledVector(fv.right, follow.side);
      fv.look.addScaledVector(fv.fwd, follow.distance * follow.lookAhead * 0.3);
    }
    camera.position.lerp(fv.pos, k);
    controls.target.lerp(fv.look, k);
  }

  // 렌더링 루프에서 매 프레임 호출
  function tick(dt) {
    if (anim) {
      anim.t = Math.min(anim.duration, anim.t + dt);
      const p = anim.t / anim.duration;
      if (anim.fly) flyPose(anim, p);
      else {
        const k = 1 - Math.pow(1 - p, 3);
        camera.position.lerpVectors(anim.fromPos, anim.toPos, k);
        controls.target.lerpVectors(anim.fromTarget, anim.toTarget, k);
      }
      if (p >= 1) stopAnim(true);
    } else if (followId && !registry.has(followId)) {
      // 추적 대상이 사라짐(제거·장면 전환) → 오류 없이 추적 종료
      stopFollow();
    } else if (followId && (mode === 'follow' || mode === 'first_person')) {
      if (!follow.suspended) followPose(dt);
    } else if (followId) {
      // STEP 02 호환: 대상 중심으로 target만 따라간다
      const c = boxOf(registry.get(followId).object3D).getCenter(new THREE.Vector3());
      const delta = c.sub(controls.target).multiplyScalar(Math.min(1, dt * 4));
      controls.target.add(delta);
      camera.position.add(delta);
    }
  }

  // ---------- STEP 06-B: 연출 이동 ----------
  // 거리는 비율(로그)로, 방향은 구면으로 보간한다 → 전신(2.5 m)에서 심장 안(7 cm)까지 속도가 고르게 느껴진다.
  // arc > 0이면 가운데에서 물러났다가 다가간다(다른 장기로 갈 때). 사용자가 조작하면 false로 끝난다.
  const sph = { a: new THREE.Vector3(), b: new THREE.Vector3(), q: new THREE.Quaternion(), q0: new THREE.Quaternion(), q1: new THREE.Quaternion() };
  function setNear(distance) {
    camera.near = Math.max(0.0004, distance * 0.02);
    camera.far = Math.max(20, distance * 60);
    camera.updateProjectionMatrix();
  }
  function flyPose(a, p) {
    const k = Math.min(1, p * p * p * (p * (p * 6 - 15) + 10));       // 시작과 끝이 모두 느리다
    const bulge = a.arc ? Math.sin(Math.PI * k) * a.arc : 0;
    const d = Math.exp(Math.log(a.d0) + (Math.log(a.d1) - Math.log(a.d0)) * k) * (1 + bulge) + bulge * a.gap;
    sph.q.copy(sph.q0.identity()).slerp(sph.q1.setFromUnitVectors(a.n0, a.n1), k);
    sph.a.copy(a.n0).applyQuaternion(sph.q);
    // 초점은 거리보다 조금 먼저 도착한다(대상이 화면 밖으로 나가지 않게)
    const kt = a.d1 < a.d0 ? 1 - Math.pow(1 - k, 1.6) : k;
    controls.target.lerpVectors(a.fromTarget, a.toTarget, kt);
    camera.position.copy(controls.target).addScaledVector(sph.a, d);
    setNear(d);
  }
  function flyTo(position, target, duration = 1200, { arc = 0 } = {}) {
    stopFollow();
    stopAnim(false);
    controls.minDistance = 0.0005;
    controls.maxDistance = 1000;
    controls.maxPolarAngle = Math.PI;
    const from = camera.position.clone().sub(controls.target);
    const to = position.clone().sub(target);
    const d0 = Math.max(1e-5, from.length());
    const d1 = Math.max(1e-5, to.length());
    if (reduced || duration <= 0) {
      camera.position.copy(position);
      controls.target.copy(target);
      setNear(d1);
      return Promise.resolve(true);
    }
    return new Promise((resolve) => {
      anim = { fly: true, t: 0, duration: duration / 1000, fromPos: camera.position.clone(), fromTarget: controls.target.clone(), toPos: position.clone(), toTarget: target.clone(),
        d0, d1, n0: from.normalize(), n1: to.normalize(), arc, gap: controls.target.distanceTo(target), resolve };
    });
  }
  function flyToBox(box, { direction = null, duration = 1200, arc = 0, pad = 1 } = {}) {
    if (!box || box.isEmpty()) return Promise.resolve(false);
    const size = box.getSize(new THREE.Vector3());
    const c = box.getCenter(new THREE.Vector3());
    const dir = (direction || camera.position.clone().sub(controls.target)).clone().normalize();
    if (!isFinite(dir.x) || dir.lengthSq() === 0) dir.set(0, 0, 1);
    // 세로로 긴 전신은 높이에, 나머지는 바깥 구에 맞춘다
    const vf = THREE.MathUtils.degToRad(camera.fov);
    const tall = size.y > size.x * 1.8;
    const dist = tall ? Math.max((size.y / 2) / Math.tan(vf / 2), (size.x / 2) / (Math.tan(vf / 2) * camera.aspect)) * 1.12 * (pad * 1.2) : fitDistance(Math.max(size.length() / 2, 0.0005)) * pad;
    return flyTo(c.clone().addScaledVector(dir, dist), c, duration, { arc });
  }

  function focusBox(box, { direction = null, duration = 700 } = {}) {
    if (!box || box.isEmpty()) return false;
    const sphere = box.getBoundingSphere(new THREE.Sphere());
    const radius = Math.max(sphere.radius, 0.001);
    const distance = fitDistance(radius);
    const dir = direction ? direction.clone().normalize()
      : camera.position.clone().sub(controls.target).normalize();
    if (!isFinite(dir.x) || dir.lengthSq() === 0) dir.set(1, 0.75, 1).normalize();
    adaptRange(radius, distance);
    animateTo(sphere.center.clone().add(dir.multiplyScalar(distance)), sphere.center, duration);
    return true;
  }

  function focus(id, opts) {
    const entry = registry.get(id);
    if (!entry) return false;
    return focusBox(boxOf(entry.object3D), opts);
  }

  let extraBounds = null;    // STEP 03-C: 레지스트리 밖 표시물(경로 등)의 범위
  function sceneBox() {
    const box = new THREE.Box3();
    for (const id of registry.roots()) box.union(boxOf(registry.get(id).object3D));
    if (extraBounds) { const b = extraBounds(); if (b && !b.isEmpty()) box.union(b); }
    return box;
  }

  function overview(opts = {}) {
    const box = sceneBox();
    if (box.isEmpty()) {
      animateTo(home.position, home.target, opts.duration ?? 700);
      return false;
    }
    return focusBox(box, { direction: opts.direction || presetDirection('iso'), duration: opts.duration ?? 700 });
  }

  function preset(name, id = null) {
    const dir = presetDirection(name);
    if (!dir) return false;
    const box = id && registry.has(id) ? boxOf(registry.get(id).object3D) : sceneBox();
    if (box.isEmpty()) return false;
    return focusBox(box, { direction: dir });
  }

  function resetHome(duration = 0) {
    stopFollow();
    if (home.fov !== camera.fov) {
      camera.fov = home.fov;
      camera.updateProjectionMatrix();
    }
    camera.near = 0.1;
    camera.far = 500;
    camera.updateProjectionMatrix();
    controls.minDistance = 0.5;
    controls.maxDistance = 80;
    animateTo(home.position, home.target, duration);
  }

  function state() {
    return { position: camera.position.toArray(), target: controls.target.toArray() };
  }

  function restoreState(s) {
    if (!s) return;
    animateTo(new THREE.Vector3(...s.position), new THREE.Vector3(...s.target), 0);
  }

  return {
    tick,
    focus,
    focusBox,
    overview,
    preset,
    resetHome,
    setHome,
    setCoordinateSystem,
    state,
    restoreState,
    directionOf: presetDirection,       // STEP 03-B: 여러 객체 상자에 프리셋 방향을 쓰기 위해
    setFollowTarget(id) { followId = id; if (!id) stopFollow(); },
    startFollow,
    stopFollow,
    setExtraBounds(fn) { extraBounds = fn; },
    resumeFollow() { follow.suspended = false; },
    setFollowOptions(o) { for (const k of ['distance', 'height', 'side', 'smooth', 'lookAhead']) if (Number.isFinite(o[k])) follow[k] = o[k]; },
    setMode(m) { mode = m; },
    get mode() { return mode; },
    get followOptions() { return { ...follow }; },
    get followSuspended() { return follow.suspended; },
    get followTarget() { return followId; },
    get animating() { return !!anim; },
    setReducedMotion(v) { reduced = !!v; },
    animateTo,
    flyTo,
    flyToBox,
    stopFly() { stopAnim(false); },
    presetNames: PRESET_NAMES,
  };
}
