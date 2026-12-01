// 사용자가 3D를 건드린 뒤에도 장면이 비지 않는지(play.html 안에서): (await import('/tests/user-camera.js')).run({ steps: 6, how: 'wheel' })
// 단계마다 실제 끌기·휠 이벤트를 보낸 뒤 정답을 내고, 도착·질문 장면에서 보이는 것이 화면 안에 있는지 잰다.
import * as THREE from 'three';
import { inspectFrame } from '../js/engine/scene-status.js';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (f, ms = 40000) => { const t = performance.now(); while (performance.now() - t < ms) { try { if (f()) return true; } catch (e) { /* 준비 중 */ } await sleep(40); } return false; };
export async function run({ steps = 6, how = 'drag', when = 'arrival' } = {}) {
  const { game, engine } = window.__play; const cv = engine.viewport.renderer.domElement; const out = { pass: 0, total: 0, fails: [], took: 0 };
  const waiting = () => ['waiting_input', 'waiting_choice'].includes(game.state);
  const poke = async () => {
    const r = cv.getBoundingClientRect(); const x = r.left + r.width * 0.45; const y = r.top + r.height * 0.4;
    if (how === 'wheel') { for (let i = 0; i < 4; i += 1) cv.dispatchEvent(new WheelEvent('wheel', { deltaY: -240, clientX: x, clientY: y, bubbles: true, cancelable: true })); return; }
    const p = (t, dx) => cv.dispatchEvent(new PointerEvent(t, { pointerId: 7, pointerType: 'mouse', isPrimary: true, clientX: x + dx, clientY: y, button: 0, buttons: t === 'pointerup' ? 0 : 1, bubbles: true }));
    const a = cv.setPointerCapture; cv.setPointerCapture = () => {}; cv.releasePointerCapture = () => {};
    p('pointerdown', 0); if (how === 'drag') for (let i = 1; i < 10; i += 1) { p('pointermove', i * 14); await sleep(12); } p('pointerup', how === 'drag' ? 126 : 0); cv.setPointerCapture = a;
  };
  const visible = () => { const roots = engine.registry.roots().map((id) => engine.registry.get(id).object3D).filter((o) => o.visible); const fr = new THREE.Frustum(); const cam = engine.viewport.camera; cam.updateMatrixWorld(); fr.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); let n = 0; const b = new THREE.Box3(); for (const o of roots) o.traverseVisible((m) => { if (!m.isMesh || !m.geometry) return; const mt = [].concat(m.material)[0]; if (mt && mt.opacity < 0.15) return; b.setFromObject(m); if (fr.intersectsBox(b)) n += 1; }); return n; };
  const look = async (label) => { await sleep(2600); const n = visible(); const t = game.view.candidates[0] && game.nodeOf(game.view.candidates[0].node); out.total += 1; if (n > 0) out.pass += 1; else out.fails.push(`${label} 보이는 구조 0 (${document.getElementById('cine-crumb').textContent.slice(0, 30)}, 다음 ${t && t.name_ko})`); };
  await until(waiting, 60000); await sleep(1200);
  for (let k = 0; k < steps && game.state !== 'completed'; k += 1) {
    const n = game.view.completed.length; const s = game.view.steps;
    if (when === 'question') await poke();
    await game.submit(game.view.candidates[0].answers[0]);
    await until(() => game.state === 'completed' || (waiting() && (game.view.completed.length !== n || game.view.steps !== s)));
    if (when === 'arrival') { await sleep(2300); await poke(); if (engine.director.userTook) out.took += 1; await look(`${k + 1} 도착`); }
    game.showQuestion(); await look(`${k + 1} 질문`);
    if (engine.director.userTook) out.took += 1;
  }
  void inspectFrame; return out;
}
