// STEP 05-F 시각 시스템 조립(Atlas·Play 공용): 재질 라이브러리 · 조명 · 색 모드 · 후처리 · 시각 Preset · 품질 연결
// - 보이는 방식만 바꾼다. 해부 ID·모델·생리 상태·학습 판정은 건드리지 않는다.
// - ?visual=off 이면 아무것도 설치하지 않는다(개선 전 화면, 전후 비교용).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { MedicalMaterial, fromStandard, addFiberAttribute, SHARED } from './medical-material.js';
import { createPostProcessing, installToneCurve } from './post-processing.js';

export const visualOff = () => new URLSearchParams(location.search).get('visual') === 'off';
const BASE = 'content/visual/';
let dataP = null;
export function loadVisualData() {
  if (!dataP) dataP = Promise.all(['material-library', 'lighting-presets', 'visual-presets', 'quality-profiles'].map((n) => fetch(`${BASE}${n}.json`, { cache: 'no-cache' }).then((r) => r.json())))
    .then(([materials, lighting, presets, quality]) => ({ materials, lighting, presets, quality }));
  return dataP;
}

export function createVisualKit({ viewport, materials, log = () => {} }) {
  const { renderer, scene, camera } = viewport;
  let data = null;
  let rules = [];
  const originals = new Set();      // 라이브러리로 바꾼 원본 재질(복제본 제외)
  let colorMode = 'anatomical';
  let preset = null;
  let quality = { detail: 1, soft: 1, post: true, ao: true, samples: 4, shadows: false };
  const post = createPostProcessing({ renderer, scene, camera });
  const listeners = new Set();

  // ---------- 조명: 카메라를 따라다니는 3점 조명 + 환경광 ----------
  const key = new THREE.DirectionalLight(0xffffff, 0);
  const fill = new THREE.DirectionalLight(0xffffff, 0);
  const rim = new THREE.DirectionalLight(0xffffff, 0);
  const hemi = new THREE.HemisphereLight(0xffffff, 0x444444, 0);
  const rig = new THREE.Group();
  rig.name = 'medical-lights';
  rig.add(key, key.target, fill, fill.target, rim, rim.target, hemi);
  let light = null;
  let envTex = null;
  const right = new THREE.Vector3(); const up = new THREE.Vector3(); const dir = new THREE.Vector3(); const c = new THREE.Vector3();
  function place(l, spec, dist) {
    c.copy(viewport.controls.target);
    l.target.position.copy(c);
    l.position.copy(c).addScaledVector(right, spec.x * dist).addScaledVector(up, spec.y * dist).addScaledVector(dir, spec.z * dist);
    l.target.updateMatrixWorld();
  }
  function tick(dt = 0) {
    if (!data || !light) return;
    SHARED.uTime.value += dt;
    camera.matrixWorld.extractBasis(right, up, dir);
    const dist = Math.max(camera.position.distanceTo(viewport.controls.target), 0.001) * 1.5;
    place(key, light.key, dist); place(fill, light.fill, dist); place(rim, light.rim, dist);
    // 부드러운 빛 근사는 시야 좌표의 주광 방향을 쓴다
    SHARED.uKeyDir.value.set(light.key.x, light.key.y, light.key.z).normalize();
    if (quality.shadows && key.castShadow) { const s = key.shadow.camera; const r = dist * 0.5; s.left = -r; s.right = r; s.top = r; s.bottom = -r; s.near = dist * 0.05; s.far = dist * 2.4; s.updateProjectionMatrix(); key.shadow.bias = -0.0004; key.shadow.normalBias = dist * 0.0012; }
  }
  function setLighting(id) {
    const p = data && data.lighting.presets.find((x) => x.id === id);
    if (!p) return false;
    light = p;
    key.color.set(p.key.color); key.intensity = p.key.intensity;
    fill.color.set(p.fill.color); fill.intensity = p.fill.intensity;
    rim.color.set(p.rim.color); rim.intensity = p.rim.intensity;
    hemi.color.set(p.hemi.sky); hemi.groundColor.set(p.hemi.ground); hemi.intensity = p.hemi.intensity;
    renderer.toneMappingExposure = p.exposure;
    post.set({ aoRadius: p.ao.radius, aoStrength: p.ao.strength });
    return true;
  }

  // ---------- 재질 라이브러리 ----------
  function tissueOf(name, micro) {
    const n = String(name || '').replace(/\.\d+$/, '');
    for (const r of rules) if ((r.scope === 'any' || r.scope === (micro ? 'micro' : 'body')) && r.re.test(n)) return r.tissue;
    return null;
  }
  function colorFor(t, orig) {
    const a = t.colors || {};
    const v = a[colorMode] || a.anatomical;
    return v && v !== 'keep' ? new THREE.Color(v) : orig.clone();
  }
  // 모델 하나를 불러온 직후(레지스트리 등록 전) 부른다
  function upgrade(root, { url = '', size = 1 } = {}) {
    if (!data) return 0;
    const micro = /\/micro\//.test(url);
    const map = new Map();
    const old = new Set();
    let n = 0;
    root.traverse((o) => {
      if (!o.isMesh) return;
      const nodeRule = micro ? null : rules.find((r) => r.scope === 'node' && r.re.test(o.name));
      const conv = (m) => {
        if (!m || !m.isMeshStandardMaterial || m.isMedicalMaterial) return m;
        const mk = nodeRule ? `${m.uuid}:${nodeRule.tissue}` : m;      // 같은 GLB 재질이라도 노드 규칙이 있으면 따로 만든다
        if (map.has(mk)) return map.get(mk);
        const id = nodeRule ? nodeRule.tissue : tissueOf(m.name, micro);
        const t = data.materials.materials.find((x) => x.material_id === id) || (micro ? data.materials.materials.find((x) => x.material_id === 'micro_generic') : null);
        if (!t) { map.set(mk, m); return m; }
        const mm = fromStandard(m);
        mm.userData = { ...m.userData, tissue: t.material_id, baseColor: m.color.clone(), baseOpacity: m.opacity };
        mm.color.copy(colorFor(t, m.color));
        mm.roughness = t.roughness; mm.metalness = 0; mm.envMapIntensity = t.env ?? 0.5;
        if (t.opacity != null && t.opacity < 1) { mm.opacity = t.opacity; mm.transparent = true; mm.depthWrite = false; }
        const cap = (t.colors && t.colors.cap) || `#${mm.color.getHexString()}`;
        // 질감 배율: 전신 모델은 실제 m 단위, 미세 장면은 장면 크기 기준(실제 크기 아님)
        mm.setMedical({ tissue: t.material_id, pattern: t.pattern, scale: micro ? (t.texture_scale_micro || 40) / Math.max(size, 1e-3) : t.texture_scale, bump: t.bump, mottle: t.mottle, color2: t.color2 || '#ffffff',
          soft: t.subsurface ? t.subsurface.color : '#000000', wrap: t.subsurface ? t.subsurface.wrap : 0, fresnel: t.fresnel || 0, cap, capMode: t.cap_mode || 'solid', fiber: t.pattern === 'fiber' });
        map.set(mk, mm); old.add(m); originals.add(mm); n += 1;
        mm.addEventListener('dispose', () => originals.delete(mm));
        return mm;
      };
      o.material = Array.isArray(o.material) ? o.material.map(conv) : conv(o.material);
      const list = Array.isArray(o.material) ? o.material : [o.material];
      if (list.some((m) => m.isMedicalMaterial && m.med.fiber)) addFiberAttribute(o.geometry);
      if (list.some((m) => m.isMedicalMaterial && !m.transparent)) { o.castShadow = true; o.receiveShadow = true; }
    });
    for (const a of old) a.dispose();
    return n;
  }
  function setColorMode(mode) {
    colorMode = mode;
    for (const m of originals) {
      const t = data.materials.materials.find((x) => x.material_id === m.userData.tissue);
      if (t) m.color.copy(colorFor(t, m.userData.baseColor));
    }
    materials.refreshAll();
  }

  // ---------- 품질 ----------
  function applyQuality(level) {
    const q = data && data.quality.profiles[level];
    if (!q) return;
    quality = q;
    SHARED.uDetail.value = q.detail; SHARED.uSoft.value = q.soft;
    post.set({ ao: q.ao, samples: q.samples, outline: q.outline });
    viewport.setRenderOverride(q.post ? post.render : null);
    const sh = !!q.shadows;
    if (renderer.shadowMap.enabled !== sh) { renderer.shadowMap.enabled = sh; renderer.shadowMap.type = THREE.PCFSoftShadowMap; for (const m of originals) m.needsUpdate = true; materials.refreshAll(true); }
    key.castShadow = sh;
    if (sh) { key.shadow.mapSize.set(q.shadow_map, q.shadow_map); if (key.shadow.map) { key.shadow.map.dispose(); key.shadow.map = null; } }
    if (!q.post) post.dispose();
  }

  // ---------- 시각 Preset ----------
  function setPreset(id) {
    const p = data && data.presets.presets.find((x) => x.id === id);
    if (!p) return false;
    preset = id;
    setLighting(p.lighting);
    if (colorMode !== p.color_mode) setColorMode(p.color_mode);
    if (p.background) scene.background = new THREE.Color(p.background);
    SHARED.uCapOn.value = p.section_cap === false ? 0 : 1;
    if (materials.setGhostOpacity && p.ghost != null) materials.setGhostOpacity(p.ghost);
    for (const fn of listeners) fn(p);
    return true;
  }

  async function install() {
    if (visualOff()) return false;
    data = await loadVisualData();
    rules = data.materials.rules.map((r) => ({ ...r, re: new RegExp(r.match, 'i') }));
    const pm = new THREE.PMREMGenerator(renderer);
    envTex = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    pm.dispose();
    scene.environment = envTex;
    scene.add(rig);
    viewport.setBaseLights(false);
    installToneCurve(renderer);
    setPreset('realistic');
    applyQuality('high');
    log('시각 시스템 준비');
    return true;
  }

  return {
    install, upgrade, tick, setLighting, setColorMode, setPreset, applyQuality, post,
    onPreset(fn) { listeners.add(fn); },
    setSelected: (meshes) => post.setSelected(meshes),
    get ready() { return !!data; },
    get preset() { return preset; },
    get colorMode() { return colorMode; },
    get presets() { return data ? data.presets.presets : []; },
    get quality() { return quality; },
    get lighting() { return light && light.id; },
    materialsInUse: () => [...originals].map((m) => ({ name: m.name, tissue: m.userData.tissue })),
    MedicalMaterial,
  };
}
