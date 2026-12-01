// 장면 상태 기록: 장면마다 무엇을 기다리고 어디서 멈췄는지 남긴다(화면·학습 상태는 바꾸지 않는다).
// stage: request(내려받기) → parse(해석) → webgl(그래픽) → mesh(대상이 실제로 보이는지) → frame(화면 안에 들어왔는지)
// 실패 code: DOWNLOAD · PARSE · WEBGL_INIT · WEBGL_LOST · MESH_HIDDEN · FRAMING · TIMEOUT · UNKNOWN
import * as THREE from 'three';

const MAX = 40;
export const CODE_KO = {
  DOWNLOAD: '3D 모형을 내려받지 못했습니다. 인터넷 연결을 확인하고 다시 시도하세요.', PARSE: '3D 모형 파일을 읽지 못했습니다(파일 손상 또는 형식 오류). 다시 시도해도 같으면 알려 주세요.',
  WEBGL_INIT: '이 브라우저에서 3D 그래픽(WebGL)을 시작하지 못했습니다.', WEBGL_LOST: '그래픽 연결이 끊겼습니다. 복구를 기다리거나 다시 시도하세요.',
  MESH_HIDDEN: '장면의 구조가 보이지 않는 상태입니다.', FRAMING: '카메라가 대상을 벗어났습니다.', TIMEOUT: '응답이 늦습니다.', UNKNOWN: '3D 장면을 준비하지 못했습니다.',
};
// 내려받기 실패와 해석 실패를 나눈다(로더는 오류 문구만 준다)
export function classify(err) {
  if (err && err.code && CODE_KO[err.code]) return err.code;
  const m = String((err && err.message) || err || '');
  if (/WebGL|context/i.test(m)) return 'WEBGL_INIT';
  if (/fetch|network|내려받|응답|status|HTTP|40\d|50\d|Load failed|ERR_|aborted|timeout/i.test(m)) return 'DOWNLOAD';
  if (/JSON|parse|Unexpected|glTF|GLB|magic|Draco|decode|buffer|RangeError|Invalid|형식|손상|해석/i.test(m)) return 'PARSE';
  return 'UNKNOWN';
}

export function createSceneStatus({ log = () => {} } = {}) {
  const rows = []; const fns = new Set(); let no = 0;
  const emit = (r) => { for (const f of fns) f(r); };
  const api = {
    begin(sceneId, kind = 'load') { const r = { no: ++no, scene: sceneId, kind, stage: 'request', state: 'loading', at: Math.round(performance.now()), ms: 0, code: '', detail: '', loaded: 0, total: 0 }; rows.push(r); if (rows.length > MAX) rows.shift(); emit(r); return r; },
    stage(r, stage, extra = {}) { if (!r || r.state !== 'loading') return; r.stage = stage; Object.assign(r, extra); emit(r); },
    done(r, extra = {}) { if (!r || r.state !== 'loading') return; r.state = 'ready'; r.ms = Math.round(performance.now() - r.at); Object.assign(r, extra); emit(r); },
    fail(r, err, code = '') { if (!r) return; r.state = 'failed'; r.code = code || classify(err); r.stage = { DOWNLOAD: 'request', TIMEOUT: 'request', PARSE: 'parse', WEBGL_INIT: 'webgl', WEBGL_LOST: 'webgl', MESH_HIDDEN: 'mesh', FRAMING: 'frame' }[r.code] || r.stage; r.detail = String((err && err.message) || err || '').slice(0, 160); r.ms = Math.round(performance.now() - r.at); log(`장면 실패 ${r.scene} [${r.code}/${r.stage}] ${r.detail}`, 'error'); emit(r); },
    warn(sceneId, code, detail = '') { const r = { no: ++no, scene: sceneId, kind: 'check', stage: code === 'FRAMING' ? 'frame' : code === 'MESH_HIDDEN' ? 'mesh' : 'webgl', state: 'recovered', at: Math.round(performance.now()), ms: 0, code, detail, loaded: 0, total: 0 }; rows.push(r); if (rows.length > MAX) rows.shift(); log(`장면 점검 ${sceneId} [${code}] ${detail}`, 'warn'); emit(r); return r; },
    list: () => rows.map((r) => ({ ...r })), last: () => (rows.length ? { ...rows[rows.length - 1] } : null), current: () => [...rows].reverse().find((r) => r.state === 'loading') || null,
    onChange(f) { fns.add(f); return () => fns.delete(f); },
  };
  window.__scenes = api;
  return api;
}

// 장면이 실제로 보이는지: 보이는 Mesh 수, 카메라 절두체 안의 경계, 화면에서 차지하는 높이(%)
const fr = new THREE.Frustum(); const m4 = new THREE.Matrix4(); const v = new THREE.Vector3();
export function inspectFrame({ camera, objects, box }) {
  let meshes = 0; const b = box && !box.isEmpty() ? box.clone() : new THREE.Box3();
  for (const o of objects || []) o.traverseVisible((x) => { if (x.isMesh && x.geometry) { const mat = [].concat(x.material)[0]; if (!mat || mat.opacity === undefined || mat.opacity > 0.02) { meshes += 1; if (!box || box.isEmpty()) b.expandByObject(x); } } });
  if (b.isEmpty()) return { meshes, visible: false, height: 0, code: 'MESH_HIDDEN' };
  camera.updateMatrixWorld(); fr.setFromProjectionMatrix(m4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  const inView = fr.intersectsBox(b);
  let lo = Infinity; let hi = -Infinity; let ok = 0;
  for (let i = 0; i < 8; i += 1) { v.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).project(camera); if (v.z < 1) { ok += 1; lo = Math.min(lo, v.y); hi = Math.max(hi, v.y); } }
  const height = ok ? Math.round(((hi - lo) / 2) * 100) : 0;
  return { meshes, visible: inView && ok > 0, height, code: !meshes ? 'MESH_HIDDEN' : !inView || !ok || height < 1 ? 'FRAMING' : '' };
}

// 막 대신 직전 프레임: 장면을 바꾸는 동안 마지막 그림을 덮어 두었다가 새 장면이 그려지면 걷는다
export function createFrameHold({ container, renderer, render }) {
  const cv = document.createElement('canvas'); cv.className = 'frame-hold'; cv.setAttribute('aria-hidden', 'true');
  const tip = document.createElement('div'); tip.className = 'hold-tip'; tip.hidden = true; tip.textContent = '장면을 준비하는 중…';
  container.append(cv, tip);
  let timer = null; let has = false; let holding = false;
  function capture() {
    try {
      const s = renderer.domElement; if (!s.width || renderer.getContext().isContextLost()) return false;
      render();                                   // 같은 순간에 그려야 그림이 남아 있다
      const k = Math.min(1, 1600 / s.width); cv.width = Math.max(1, Math.round(s.width * k)); cv.height = Math.max(1, Math.round(s.height * k));
      cv.getContext('2d').drawImage(s, 0, 0, cv.width, cv.height);
      return true;
    } catch (e) { return false; }
  }
  return {
    get holding() { return holding; },
    hold() { holding = true; has = capture(); cv.style.transitionDuration = '0ms'; cv.classList.toggle('on', has); clearTimeout(timer); timer = setTimeout(() => { tip.hidden = !holding; }, 700); return has; },
    release(ms = 260) { if (!holding) return; holding = false; clearTimeout(timer); tip.hidden = true; requestAnimationFrame(() => requestAnimationFrame(() => { if (holding) return; cv.style.transitionDuration = `${ms}ms`; cv.classList.remove('on'); })); },
    snapshot(max = 900, q = 0.6) { if (!capture()) return ''; const k = Math.min(1, max / cv.width); const c = document.createElement('canvas'); c.width = Math.round(cv.width * k); c.height = Math.round(cv.height * k); c.getContext('2d').drawImage(cv, 0, 0, c.width, c.height); try { return c.toDataURL('image/jpeg', q); } catch (e) { return ''; } },
  };
}
