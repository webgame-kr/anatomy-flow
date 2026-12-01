// 전신 무대 (STEP 06-B): 학습 장면 뒤에 두는 반투명 전신. 같은 BodyParts3D 좌표의 기존 모형을 묶어서 그린다.
// - 장식용 배경이다: Object Registry에 등록하지 않고(선택·정답·상태와 무관), 지워도 학습은 그대로 진행된다.
// - 묶음(피부·뼈대·동맥·정맥)과 장기마다 두 겹을 둔다: 고스트(윤곽만 보이는 엑스선 모양)와 실체(조직 재질). 세기(0~1)만 서서히 바꾼다.
// - 투명도·윤곽 세기는 시각 설정이며 조직의 광학 성질이 아니다.

import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const URL = 'content/cinema/body-stage.json';

function ghostMaterial(color) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.FrontSide,
    uniforms: { uColor: { value: new THREE.Color(color) }, uA: { value: 0 }, uPulse: { value: 0 } },
    vertexShader: `#include <common>
      #include <logdepthbuf_pars_vertex>
      varying vec3 vN; varying vec3 vV;
      void main() { vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec3 uColor; uniform float uA; uniform float uPulse; varying vec3 vN; varying vec3 vV;
      void main() { float nv = abs(dot(normalize(vN), normalize(vV))); float rim = pow(1.0 - nv, 2.4);
        gl_FragColor = vec4(uColor * (0.75 + 0.6 * rim + uPulse), uA * (0.05 + 0.62 * rim));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
}

export function createBodyStage({ scene, loader, log = () => {} }) {
  const root = new THREE.Group();
  root.name = 'body-stage';
  root.visible = false;
  scene.add(root);
  let def = null;
  const parts = new Map();          // 키 → { key, kind, ghost, solid, g, s, tg, ts, box, pulse }
  const building = new Map();
  const roots = new Map();          // url → Promise<root> (묶는 동안만)
  let rate = 3.2;                   // 세기가 바뀌는 빠르기(1/초)
  let clock = 0;
  const box = new THREE.Box3();

  async function define() {
    if (!def) def = await (await fetch(URL, { cache: 'no-cache' })).json();
    return def;
  }
  const fetchRoot = (url) => {
    if (!roots.has(url)) roots.set(url, loader.loadUrl(url, `stage:${url}`).then((r) => { r.root.updateMatrixWorld(true); return r.root; }));
    return roots.get(url);
  };
  const clean = (n) => THREE.PropertyBinding.sanitizeNodeName(n || '');

  // 조건에 맞는 메시를 한 덩어리로 합친다(위치·법선만, 모델 좌표 그대로)
  async function build(key, sources, color, kind) {
    const geos = [];
    let sample = null;
    for (const s of sources) {
      const r = await fetchRoot(s.url);
      const want = s.nodes ? new Set(s.nodes.map(clean)) : null;
      const meshes = [];
      r.traverse((o) => { if (o.isMesh && o.geometry.attributes.position) meshes.push(o); });
      let at = performance.now();
      for (const o of meshes) {
        // 한 번에 오래 붙잡지 않는다(입력·카메라가 끊기지 않게)
        if (performance.now() - at > 6) { await new Promise((res) => setTimeout(res, 0)); at = performance.now(); }
        if (want) { let p = o; let hit = false; while (p) { if (want.has(p.name)) { hit = true; break; } p = p.parent; } if (!hit) continue; }
        if (s.match && !s.match.test(`${o.name} ${o.material && o.material.name} ${o.parent && o.parent.name}`)) continue;
        if (!sample) sample = Array.isArray(o.material) ? o.material[0] : o.material;
        let g = new THREE.BufferGeometry();
        g.setAttribute('position', o.geometry.attributes.position.clone());
        if (o.geometry.attributes.normal) g.setAttribute('normal', o.geometry.attributes.normal.clone());
        if (o.geometry.index) g.setIndex(o.geometry.index.clone());
        else { const n = g.attributes.position.count; g.setIndex([...Array(n).keys()]); }
        // 압축된 정수 좌표는 실수로 풀어서 합친다
        for (const k of ['position', 'normal']) {
          const a = g.attributes[k];
          if (a && (!(a.array instanceof Float32Array) || a.normalized || a.isInterleavedBufferAttribute)) {
            const f = new Float32Array(a.count * 3);
            for (let i = 0; i < a.count; i += 1) { f[i * 3] = a.getX(i); f[i * 3 + 1] = a.getY(i); f[i * 3 + 2] = a.getZ(i); }
            g.setAttribute(k, new THREE.BufferAttribute(f, 3));
          }
        }
        g.applyMatrix4(o.matrixWorld);
        if (!g.attributes.normal) g.computeVertexNormals();
        geos.push(g);
      }
    }
    await new Promise((res) => setTimeout(res, 0));
    if (!geos.length) throw new Error(`무대 조각이 비어 있음: ${key}`);
    const geo = geos.length === 1 ? geos[0] : mergeGeometries(geos, false);
    if (geos.length > 1) for (const g of geos) g.dispose();
    geo.computeBoundingBox();
    geo.computeBoundingSphere();
    const ghost = new THREE.Mesh(geo, ghostMaterial(color));
    ghost.renderOrder = 6;
    const solidMat = new THREE.MeshStandardMaterial({ color: new THREE.Color(color), roughness: 0.52, metalness: 0, transparent: true, opacity: 0, envMapIntensity: 0.5 });
    const solid = new THREE.Mesh(geo, solidMat);
    solid.renderOrder = 4;
    for (const m of [ghost, solid]) { m.visible = false; m.raycast = () => {}; root.add(m); }
    parts.set(key, { key, kind, ghost, solid, g: 0, s: 0, tg: 0, ts: 0, box: geo.boundingBox.clone(), pulse: 0, sample: !!sample });
  }

  async function ensure(key, { low = false } = {}) {
    await define();
    if (parts.has(key)) return true;
    if (building.has(key)) return building.get(key);
    const job = (async () => {
      try {
        const g = def.groups.find((x) => x.id === key);
        if (g) {
          const urls = (low && g.low) || g.assets;
          await build(key, urls.filter((u) => !(excludeAorta && /\/(aorta|vena-cava)\.glb$/.test(u))).map((url) => ({ url, match: g.match ? new RegExp(g.match, 'i') : null })), g.color, 'group');
        } else if (def.organs[key]) await build(key, def.organs[key].parts, def.organs[key].color, 'organ');
        else return false;
        return true;
      } catch (err) {
        log(`전신 무대 조각을 불러오지 못했습니다(${key}, 학습에는 영향 없음): ${err.message}`, 'warn');
        return false;
      } finally { building.delete(key); }
    })();
    building.set(key, job);
    return job;
  }
  let excludeAorta = false;

  // 여러 조각을 차례로(동시에 3개) 불러온다. 끝나면 원본 모델을 해제한다
  async function prepare(keys, opts = {}) {
    const queue = keys.filter((k) => !parts.has(k));
    const worker = async () => { while (queue.length) { await ensure(queue.shift(), opts); await new Promise((res) => setTimeout(res, 30)); } };
    await Promise.all([worker(), worker()]);
    if (!building.size) releaseSources();
  }
  async function releaseSources() {
    for (const [u, p] of [...roots]) {
      roots.delete(u);
      try { (await p).traverse((o) => { if (o.isMesh) { o.geometry.dispose(); for (const m of Array.isArray(o.material) ? o.material : [o.material]) m.dispose(); } }); } catch (err) { /* 이미 실패로 기록 */ }
    }
  }

  // 세기 목표: { skin: [고스트, 실체], … , '*organ': [..] }  지정하지 않은 조각은 0
  function setLevels(levels) {
    for (const p of parts.values()) {
      const v = levels[p.key] || levels[`*${p.kind}`] || [0, 0];
      p.tg = v[0]; p.ts = v[1];
    }
  }
  function setPulse(key) { for (const p of parts.values()) p.pulse = p.key === key ? 1 : 0; }

  function tick(dt) {
    if (!root.visible) return;
    clock += dt;
    const k = 1 - Math.exp(-dt * rate);
    for (const p of parts.values()) {
      p.g += (p.tg - p.g) * k; p.s += (p.ts - p.s) * k;
      if (Math.abs(p.tg - p.g) < 0.004) p.g = p.tg;
      if (Math.abs(p.ts - p.s) < 0.004) p.s = p.ts;
      const beat = p.pulse ? 0.5 + 0.5 * Math.sin(clock * 3.4) : 0;
      p.ghost.visible = p.g > 0.01;
      p.ghost.material.uniforms.uA.value = p.g;
      p.ghost.material.uniforms.uPulse.value = beat * 0.5;
      p.solid.visible = p.s > 0.01;
      p.solid.material.opacity = p.s;
      const opaque = p.s > 0.985;
      if (p.solid.material.depthWrite !== opaque || p.solid.material.transparent === opaque) { p.solid.material.depthWrite = opaque; p.solid.material.transparent = !opaque; p.solid.material.needsUpdate = true; }
      p.solid.material.emissive.copy(p.solid.material.color);
      p.solid.material.emissiveIntensity = beat * 0.28;
    }
    if (marker.visible) { const s = 1 + 0.05 * Math.sin(clock * 3.4); marker.scale.setScalar(markerR * s); }
  }

  // 모형이 없는 부위의 위치 안내 고리
  const marker = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 28), ghostMaterial('#ffc766'));
  marker.material.uniforms.uA.value = 0.85;
  marker.renderOrder = 7;
  marker.visible = false;
  marker.raycast = () => {};
  root.add(marker);
  let markerR = 0.05;
  function mark(b) {
    if (!b) { marker.visible = false; return; }
    b.getCenter(marker.position);
    markerR = Math.min(0.14, Math.max(0.025, b.getSize(new THREE.Vector3()).length() * 0.34));
    marker.visible = true;
  }

  function boxOf(key) {
    if (parts.has(key)) return parts.get(key).box.clone();
    const r = def && def.regions[key];
    if (r && r.box) return new THREE.Box3(new THREE.Vector3(...r.box[0]), new THREE.Vector3(...r.box[1]));
    if (key === 'body') return bodyBox();
    return null;
  }
  function bodyBox() {
    if (parts.has('skin')) return parts.get('skin').box.clone();
    box.makeEmpty();
    for (const p of parts.values()) box.union(p.box);
    return box.isEmpty() ? null : box.clone();
  }

  // 처음 보일 때 멈칫하지 않게, 불러오는 화면 뒤에서 아주 옅게 한 번 그려 셰이더·버퍼를 미리 올린다
  async function warm() {
    const fresh = [...parts.values()].filter((p) => !p.warmed);
    if (!fresh.length) return;
    const was = root.visible;
    root.visible = true;
    for (const p of fresh) { p.warmed = true; p.tg = 0.02; p.ts = 0.02; p.g = 0.02; p.s = 0.02; }
    for (let i = 0; i < 3; i += 1) await new Promise((r) => setTimeout(r, 34));
    for (const p of fresh) { p.tg = 0; p.ts = 0; p.g = 0; p.s = 0; }
    root.visible = was;
  }

  // 미니맵 윤곽: 피부 점을 앞에서 본 그림으로 한 번 그린다. 장면 좌표 → 그림 좌표 함수를 돌려준다
  function outline(canvas, w, h) {
    const p = parts.get('skin');
    if (!p) return null;
    canvas.width = w; canvas.height = h;
    const g = canvas.getContext('2d');
    g.clearRect(0, 0, w, h);
    const b = p.box;
    const k = Math.min((w - 8) / (b.max.x - b.min.x), (h - 8) / (b.max.y - b.min.y));
    const cx = (b.min.x + b.max.x) / 2;
    const cy = (b.min.y + b.max.y) / 2;
    const map2 = (v) => [w / 2 + (v.x - cx) * k, h / 2 - (v.y - cy) * k];
    const a = p.ghost.geometry.attributes.position;
    g.fillStyle = 'rgba(150,190,230,.16)';
    for (let i = 0; i < a.count; i += 3) { const [x, y] = map2({ x: a.getX(i), y: a.getY(i) }); g.fillRect(x, y, 1.3, 1.3); }
    return map2;
  }

  return {
    outline,
    warm, define, ensure, prepare, setLevels, setPulse, tick, mark, boxOf, bodyBox,
    setRate(v) { rate = v; },
    setExcludeAorta(on) {
      if (on === excludeAorta) return;
      excludeAorta = on;
      for (const k of ['arteries', 'veins']) { const p = parts.get(k); if (p) { root.remove(p.ghost, p.solid); p.ghost.geometry.dispose(); p.ghost.material.dispose(); p.solid.material.dispose(); parts.delete(k); } }
    },
    show(on) { root.visible = on; },
    snapTo() { for (const p of parts.values()) { p.g = p.tg; p.s = p.ts; } },
    has: (k) => parts.has(k),
    keys: () => [...parts.keys()],
    nameOf: (k) => (def && ((def.organs[k] || def.regions[k] || {}).name_ko)) || '',
    noteOf: (k) => (def && def.regions[k] && def.regions[k].note) || '',
    isRegion: (k) => !!(def && def.regions[k] && !parts.has(k)),
    levels: () => Object.fromEntries([...parts.values()].map((p) => [p.key, [+p.g.toFixed(2), +p.s.toFixed(2)]])),
    get visible() { return root.visible; },
    get root() { return root; },
    get credits() { return def ? def.credits : ''; },
  };
}
