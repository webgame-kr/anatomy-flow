// STEP 05-F 움직임 시연(Atlas·미세 장면): 교육용 시각 연출. 생리 상태(Python)와 무관하며 값을 계산하지 않는다.
// - 장기 전체를 확대·축소하지 않는다: 축을 따라 부위마다 다른 변형(가로막 쪽이 더 움직임, 심실은 축 쪽으로 조여짐, 연동파는 축을 따라 이동).
// - 전기 신호 = 축삭을 따라 이동하는 활성 구간(물질 입자 아님), 물질 = 종류별 모양의 입자. 서로 다른 모습으로 나타낸다.
// - 입자는 구조 경계 상자 안 또는 정해진 축 위에서만 움직인다(내강 검증 아님). 수·속도는 실제 농도·시간이 아니다.
// - 시연을 멈추면 재질·위치를 원래대로 되돌린다. 분해 관찰 중에는 시작하지 않는다.
import * as THREE from 'three';
import { rbcGeometry } from '../motion/actor-manager.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const ball = (r, x = 0, y = 0, z = 0) => new THREE.SphereGeometry(r, 14, 10).translate(x, y, z);
const SHAPES = {
  o2: () => mergeGeometries([ball(0.5, -0.34), ball(0.5, 0.34)]),
  co2: () => mergeGeometries([ball(0.42), ball(0.38, -0.62), ball(0.38, 0.62)]),
  rbc: () => { const g = rbcGeometry(8, 22); g.computeBoundingSphere(); const s = 1 / g.boundingSphere.radius; return g.scale(s, s, s); },
  sphere: () => ball(0.6),
  transmitter: () => new THREE.OctahedronGeometry(0.75, 0),
  water: () => mergeGeometries([ball(0.5), ball(0.28, 0.36, 0.34), ball(0.28, -0.36, 0.34)]),
  antibody: () => mergeGeometries([new THREE.CapsuleGeometry(0.16, 0.6, 4, 8).translate(0, -0.4, 0), new THREE.CapsuleGeometry(0.15, 0.5, 4, 8).rotateZ(0.7).translate(-0.28, 0.3, 0), new THREE.CapsuleGeometry(0.15, 0.5, 4, 8).rotateZ(-0.7).translate(0.28, 0.3, 0)].map((g) => g.toNonIndexed())),
};

export function createMotionDemos({ E, banner, log }) {
  let doc = null;
  let run = null;       // 실행 중인 시연
  let speed = 1;
  const listeners = new Set();
  const rand = (() => { let s = 7; return () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; })();

  async function load() { if (!doc) doc = await (await fetch('content/visual/motion-demos.json', { cache: 'no-cache' })).json(); return doc; }
  const sceneKey = () => { const m = E.manager.scene && E.manager.scene.micro; return m ? `micro:${m.id}` : E.manager.scene && E.manager.scene.scene_id && E.anatomy.has('cv.heart') && E.manager.layerState('skeletal') ? 'atlas' : 'other'; };
  function available() { return doc ? doc.demos.filter((d) => d.scene === sceneKey() || (d.scenes || []).includes(sceneKey())) : []; }
  const full = (id) => (E.anatomy.has(id) ? id : E.manager.scene.micro ? `${E.manager.scene.micro.id}.${id}` : id);
  function boxOf(id) { return E.anatomy.worldBox(full(id)); }

  // ---------- 재질 변형(호흡·연동·수축·활동전위) ----------
  function deform(ids, type, opts) {
    const shared = { uMotion: { value: type }, uMO: { value: new THREE.Vector3(...opts.origin) }, uMD: { value: new THREE.Vector3(...opts.dir).normalize() }, uMP: { value: new THREE.Vector4(opts.amp, opts.width, 0, 0) }, uMC: { value: new THREE.Color(opts.color || '#000') } };
    const clones = new Map();
    const touched = [];
    for (const id of ids) for (const mesh of E.anatomy.meshesOf(full(id))) {
      const st = E.materials.getState ? null : null;
      const orig = E.materials.baseOf(mesh);
      if (!orig || !orig.isMedicalMaterial) continue;
      let c = clones.get(orig);
      if (!c) { c = orig.clone(); c.medMotion = shared; c.userData = { ...orig.userData }; c.needsUpdate = true; clones.set(orig, c); }
      touched.push([mesh, orig]);
      E.materials.setBaseMaterial(mesh, c);
      mesh.userData.demoCull = mesh.frustumCulled; mesh.frustumCulled = false;
    }
    return { shared, stop() { for (const [m, o] of touched) { if (m.parent) E.materials.setBaseMaterial(m, o); m.frustumCulled = m.userData.demoCull !== false; } for (const c of clones.values()) c.dispose(); } };
  }
  // 구조들의 경계 상자에서 축을 정한다: {axis:'y', from:'max'} = 위에서 아래로
  function axisOf(spec, ids) {
    const b = new THREE.Box3();
    for (const i of ids) b.union(boxOf(i));
    const c = b.getCenter(new THREE.Vector3());
    const s = b.getSize(new THREE.Vector3());
    const a = spec.axis || 'y';
    const o = c.clone();
    const d = new THREE.Vector3();
    const sign = spec.from === 'min' ? 1 : -1;
    o[a] = spec.from === 'min' ? b.min[a] : b.max[a];
    d[a] = sign;
    return { origin: o.toArray(), dir: d.toArray(), length: s[a], size: s };
  }

  // ---------- 입자 ----------
  function particles(fx) {
    const A = boxOf(fx.from);
    const B = fx.to ? boxOf(fx.to) : A;
    if (A.isEmpty() || B.isEmpty()) return null;
    const ref = (fx.size_ref ? boxOf(fx.size_ref) : A.clone().union(B)).getSize(new THREE.Vector3()).length();
    const geo = (SHAPES[fx.shape] || SHAPES.sphere)();
    const mat = new THREE.MeshStandardMaterial({ color: fx.color, roughness: 0.4 });
    const n = Math.max(2, Math.round(fx.count * (E.quality && E.quality.level === 'low' ? 0.5 : 1)));
    const im = new THREE.InstancedMesh(geo, mat, n);
    im.name = `demo:${fx.shape}`;
    im.frustumCulled = false;
    E.viewport.scene.add(im);
    const inA = new THREE.Vector3(); const inB = new THREE.Vector3();
    const cA = A.getCenter(new THREE.Vector3()); const cB = B.getCenter(new THREE.Vector3());
    const sA = A.getSize(new THREE.Vector3()); const sB = B.getSize(new THREE.Vector3());
    const shrink = fx.spread ?? 0.8;
    const ps = [];
    for (let i = 0; i < n; i += 1) {
      const u = [rand() - 0.5, rand() - 0.5, rand() - 0.5].map((v) => v * shrink);
      const p = { t: rand(), v: 0.75 + rand() * 0.5, spin: new THREE.Vector3(rand() - 0.5, rand() - 0.5, rand() - 0.5).multiplyScalar(3), rot: new THREE.Euler(rand() * 6, rand() * 6, rand() * 6), a: new THREE.Vector3(), b: new THREE.Vector3(), s: 0.85 + rand() * 0.3 };
      if (fx.mode === 'axis') {          // 관 축을 따라: 축 = A 상자의 긴 변(또는 fx.axis), 반지름 방향은 radius 비율 안
        const ax = fx.axis || ['x', 'y', 'z'].sort((x, y) => sA[y] - sA[x])[0];
        const o = ['x', 'y', 'z'].filter((k) => k !== ax);
        const ang = rand() * Math.PI * 2; const r = Math.sqrt(rand()) * (fx.radius ?? 0.3) * Math.min(sA[o[0]], sA[o[1]]);
        p.a.copy(cA); p.a[o[0]] += Math.cos(ang) * r; p.a[o[1]] += Math.sin(ang) * r; p.b.copy(p.a);
        p.a[ax] = A.min[ax]; p.b[ax] = A.max[ax];
        if (fx.reverse) { const t = p.a.clone(); p.a.copy(p.b); p.b.copy(t); }
      } else {                            // 교환: A 안의 한 점 → 같은 옆 위치의 B 안의 점(막을 곧게 지남)
        inA.set(cA.x + u[0] * sA.x, cA.y + u[1] * sA.y, cA.z + u[2] * sA.z);
        if (fx.through) {                  // 정해진 축(through)으로만 옮긴다
          inB.copy(inA); inB[fx.through] = cB[fx.through] + (rand() - 0.5) * sB[fx.through] * 0.5;
          inA[fx.through] = cA[fx.through] + (rand() - 0.5) * sA[fx.through] * 0.5;
          for (const k of ['x', 'y', 'z']) if (k !== fx.through) { const lo = Math.max(A.min[k], B.min[k]); const hi = Math.min(A.max[k], B.max[k]); const v = lo + (hi - lo) * (0.5 + (rand() - 0.5) * shrink); inA[k] = v; inB[k] = v; }
        } else inB.set(cB.x + u[0] * sB.x, cB.y + u[1] * sB.y, cB.z + u[2] * sB.z);
        p.a.copy(inA); p.b.copy(inB);
      }
      ps.push(p);
    }
    const m4 = new THREE.Matrix4(); const q = new THREE.Quaternion(); const pos = new THREE.Vector3(); const sc = new THREE.Vector3();
    const base = ref * (fx.size || 0.02);
    return {
      tick(dt) {
        ps.forEach((p, i) => {
          p.t += dt * p.v / (fx.seconds || 4);
          if (p.t > 1) p.t -= 1;
          p.rot.x += p.spin.x * dt; p.rot.y += p.spin.y * dt; p.rot.z += p.spin.z * dt;
          const e = fx.mode === 'axis' ? p.t : p.t * p.t * (3 - 2 * p.t);
          pos.lerpVectors(p.a, p.b, e);
          if (fx.mode !== 'axis') { pos.x += Math.sin(p.t * 19 + i) * base * 0.5; pos.y += Math.cos(p.t * 23 + i * 2) * base * 0.5; }
          const fade = Math.min(1, p.t * 8, (1 - p.t) * 8);
          m4.compose(pos, q.setFromEuler(p.rot), sc.setScalar(base * p.s * fade));
          im.setMatrixAt(i, m4);
        });
        im.instanceMatrix.needsUpdate = true;
      },
      stop() { E.viewport.scene.remove(im); im.dispose(); geo.dispose(); mat.dispose(); },
    };
  }

  function clip(fx) {
    const asset = E.manager.scene.assets[0].asset_id;
    const root = E.registry.get(asset) && E.registry.get(asset).object3D;
    const c = E.modelClips && (E.modelClips.get(asset) || []).find((k) => k.name === fx.clip);
    if (!root || !c) return null;
    const mixer = new THREE.AnimationMixer(root);
    const act = mixer.clipAction(c);
    act.setLoop(fx.pingpong ? THREE.LoopPingPong : THREE.LoopRepeat, Infinity);
    act.play();
    return { tick(dt) { mixer.update(dt); }, stop() { act.reset(); act.paused = true; mixer.setTime(0); mixer.stopAllAction(); mixer.uncacheRoot(root); } };
  }

  async function start(id) {
    stop();
    await load();
    const d = doc.demos.find((x) => x.id === id);
    if (!d) return { ok: false, message: '없는 시연' };
    if (E.exploded && E.exploded.isActive) { banner('분해 관찰 중에는 움직임을 시작할 수 없습니다.', 2500); return { ok: false, message: '분해 중' }; }
    for (const i of d.requires || []) { const s = E.anatomy.get(i); if (s) { for (const a of s.asset_ids) await E.manager.ensureAsset(a); const ls = E.manager.layersOf(i); if (ls.length && !ls.some((l) => E.manager.layerState(l).visible)) await E.manager.setLayerVisible(ls[0], true); } }
    const parts = [];
    for (const fx of d.effects) {
      if (fx.type === 'particles') { const p = particles(fx); if (p) parts.push({ fx, ...p }); }
      if (fx.type === 'clip') { const c = clip(fx); if (c) parts.push({ fx, ...c }); }
      if (['breathe', 'peristalsis', 'squeeze', 'signal'].includes(fx.type)) {
        const ids = fx.structures.filter((s) => E.anatomy.meshesOf(full(s)).length);
        if (!ids.length) continue;
        const ax = axisOf(fx, fx.axis_structures || ids);
        const T = { breathe: 1, peristalsis: 2, squeeze: 3, signal: 4 }[fx.type];
        const amp = T === 1 ? ax.length * fx.amp : fx.amp;
        const g = deform(ids, T, { origin: ax.origin, dir: ax.dir, amp, width: T === 1 || T === 3 ? ax.length : ax.length * (fx.width || 0.1), color: fx.color });
        let t = fx.phase || 0;
        parts.push({ fx, tick(dt) {
          t += dt / (fx.seconds || 4);
          const k = t % 1;
          if (T === 1) g.shared.uMP.value.z = 0.5 - 0.5 * Math.cos(k * Math.PI * 2);
          else if (T === 3) g.shared.uMP.value.z = k < 0.35 ? Math.sin((k / 0.35) * Math.PI) : 0;       // 수축 1/3, 이완 2/3(교육용 시간 배분)
          else g.shared.uMP.value.z = -ax.length * 0.15 + k * ax.length * 1.3;
        }, stop: g.stop });
      }
    }
    if (!parts.length) return { ok: false, message: '이 장면에 필요한 구조가 없습니다.' };
    run = { d, parts };
    banner(`움직임: ${d.title} — 교육용 연출(실제 시간·수·농도 아님)`, 6000);
    for (const fn of listeners) fn(d.id);
    return { ok: true, effects: parts.length };
  }
  function stop() {
    if (!run) return;
    for (const p of run.parts) p.stop();
    run = null;
    for (const fn of listeners) fn(null);
  }
  function tick(dt) { if (run) for (const p of run.parts) p.tick(Math.min(dt, 0.1) * speed); }

  async function render(el, close) {
    await load();
    const list = available();
    el.innerHTML = `<h3>움직임 ${close}</h3>${list.length ? `<ul class="mech-list">${list.map((d) => `<li><span><b>${d.title}</b><br><span class="src">${d.note}${d.evidence ? ` · 근거 ${d.evidence}` : ''}</span></span><button type="button" data-demo="${d.id}">${run && run.d.id === d.id ? '■ 멈춤' : '▶ 재생'}</button></li>`).join('')}</ul>
      <div class="row"><label>속도 <input type="range" id="md-speed" min="0.25" max="2" step="0.25" value="${speed}" aria-label="움직임 속도"></label></div>` : '<p class="muted">이 장면에 준비된 움직임이 없습니다. 심장·허파·식도는 전신 Atlas에서, 시냅스·호흡막·근절 등은 미세 장면에서 볼 수 있습니다.</p>'}
      <p class="note">움직임은 이해를 돕는 시각 연출입니다. 실제 시간·이동량·입자 수·농도가 아니며, 생리 상태 계산에 쓰이지 않습니다. 신호의 빛은 실제 발광이 아닙니다.</p>`;
    el.querySelectorAll('[data-demo]').forEach((b) => b.addEventListener('click', async () => {
      if (run && run.d.id === b.dataset.demo) stop();
      else { b.disabled = true; const r = await start(b.dataset.demo); if (!r.ok) banner(r.message, 2500); }
      render(el, close);
    }));
    const sp = el.querySelector('#md-speed');
    if (sp) sp.addEventListener('input', () => { speed = Number(sp.value); });
    const c = el.querySelector('.tp-close');
    if (c) c.addEventListener('click', () => E.atlas.openPanel(null));
  }

  return { load, available, start, stop, tick, render, get active() { return run ? run.d.id : null; }, onChange(fn) { listeners.add(fn); } };
}
