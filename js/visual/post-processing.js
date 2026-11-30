// STEP 05-F 후처리: 한 번의 합성 패스에서 차폐(AO)·선택 외곽선·톤매핑·sRGB 변환을 한다(색 변환을 두 번 하지 않음).
// - AO는 깊이만 쓴다(추가 장면 렌더 없음). 투명 구조는 깊이를 쓰지 않으므로 AO를 만들지 않고, 단면으로 잘린 부분도 그대로 맞는다.
// - 외곽선은 선택한 구조만 마스크로 한 번 더 그린다. Bloom·Motion Blur·Film Grain·Depth of Field는 쓰지 않는다(구조가 흐려지지 않게).
// - 끄면 기존 렌더 경로(renderer.render)로 돌아간다. 톤 곡선은 두 경로가 같은 함수(CustomToneMapping)를 쓴다.
import * as THREE from 'three';

// 밝은 부분만 부드럽게 눌러 장기 색이 하얗게 날아가지 않게 한다(0.72 이하는 그대로 → 조직 색 유지)
const CURVE = 'vec3 CustomToneMapping( vec3 color ) { color *= toneMappingExposure; float p = max(color.r, max(color.g, color.b)); if (p <= 0.72) return color; float np = 0.72 + 0.28 * (1.0 - exp(-(p - 0.72) / 0.28)); vec3 c = color * (np / p); float g = 1.0 - 1.0 / (0.12 * (p - np) + 1.0); return mix(c, vec3(np), g); }';
let patched = false;
export function installToneCurve(renderer, exposure = 1) {
  if (!patched) {
    THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }', CURVE);
    patched = true;
  }
  renderer.toneMapping = THREE.CustomToneMapping;
  renderer.toneMappingExposure = exposure;
}

const VERT = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const AO = /* glsl */`
#include <packing>
varying vec2 vUv; uniform sampler2D tDepth; uniform mat4 uProj, uInv; uniform vec2 uRes; uniform float uRadius, uStrength;
vec3 posAt(vec2 uv){ float d = texture2D(tDepth, uv).x; vec4 c = uInv * vec4(vec3(uv, d) * 2.0 - 1.0, 1.0); return c.xyz / c.w; }
float rnd(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
void main(){
  float d = texture2D(tDepth, vUv).x; if (d >= 0.99999) { gl_FragColor = vec4(1.0); return; }
  vec3 p = posAt(vUv); vec2 px = 1.0 / uRes;
  vec3 dl = p - posAt(vUv - vec2(px.x, 0.)); vec3 dr = posAt(vUv + vec2(px.x, 0.)) - p; vec3 db = p - posAt(vUv - vec2(0., px.y)); vec3 du = posAt(vUv + vec2(0., px.y)) - p;
  vec3 n = normalize(cross(abs(dl.z) < abs(dr.z) ? dl : dr, abs(db.z) < abs(du.z) ? db : du));
  float r = uRadius * -p.z; float occ = 0.0; float ang = rnd(gl_FragCoord.xy) * 6.2831853; const int N = 14;
  for (int i = 0; i < N; i++) {
    float t = (float(i) + 0.6) / float(N); float a = ang + float(i) * 2.3999632; vec2 off = vec2(cos(a), sin(a)) * t * uRadius * 0.5 * vec2(uProj[0][0], uProj[1][1]);
    vec2 uv = vUv + off; if (uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1.) continue;
    vec3 q = posAt(uv) - p; float l = length(q); if (l < 1e-9) continue;
    occ += max(0.0, dot(n, q / l) - 0.12) * smoothstep(1.0, 0.0, l / r);
  }
  gl_FragColor = vec4(vec3(clamp(1.0 - occ / float(N) * uStrength * 2.6, 0.0, 1.0)), 1.0);
}`;
const FINAL = /* glsl */`
varying vec2 vUv; uniform sampler2D tColor, tDepth, tAO, tMask; uniform vec2 uRes; uniform float uAO, uOutline, uBg; uniform vec3 uLine;
float ao(){ if (uAO < 0.5) return 1.0; float d0 = texture2D(tDepth, vUv).x; float s = 0.0; float w = 0.0;
  for (int y = -2; y <= 1; y++) for (int x = -2; x <= 1; x++) { vec2 uv = vUv + (vec2(float(x), float(y)) + 0.5) * 2.0 / uRes; float d = texture2D(tDepth, uv).x; float k = exp(-abs(d - d0) * 4000.0 / max(1e-4, 1.0 - d0) * 0.02); s += texture2D(tAO, uv).x * k; w += k; }
  return w > 0.0 ? s / w : 1.0; }
void main(){
  vec4 c = texture2D(tColor, vUv); float d = texture2D(tDepth, vUv).x;
  float a = ao(); c.rgb *= mix(vec3(a), vec3(1.0), 0.0) * vec3(1.0) + (1.0 - a) * c.rgb * vec3(0.10, 0.02, 0.0);
  if (d >= 0.99999) c.rgb *= 1.0 + uBg * (0.10 - 0.34 * dot(vUv - vec2(0.5, 0.52), vUv - vec2(0.5, 0.52)));
  if (uOutline > 0.5) { vec2 px = 1.5 / uRes; float m = texture2D(tMask, vUv).r; float mx = m; float mn = m;
    for (int i = 0; i < 8; i++) { float an = float(i) * 0.7853982; float v = texture2D(tMask, vUv + vec2(cos(an), sin(an)) * px).r; mx = max(mx, v); mn = min(mn, v); }
    c.rgb = mix(c.rgb, uLine, clamp(mx - mn, 0.0, 1.0) * 0.95); }
  gl_FragColor = vec4(c.rgb, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export function createPostProcessing({ renderer, scene, camera }) {
  const st = { enabled: false, ao: true, aoStrength: 0.9, aoRadius: 0.07, outline: true, samples: 4, bg: 1 };
  let rt = null; let aoRt = null; let maskRt = null;
  const size = new THREE.Vector2();
  const quadScene = new THREE.Scene();
  const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
  quad.frustumCulled = false;
  quadScene.add(quad);
  const aoMat = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: AO, depthTest: false, depthWrite: false, toneMapped: false,
    uniforms: { tDepth: { value: null }, uProj: { value: new THREE.Matrix4() }, uInv: { value: new THREE.Matrix4() }, uRes: { value: new THREE.Vector2() }, uRadius: { value: 0.06 }, uStrength: { value: 1 } } });
  const finalMat = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FINAL, depthTest: false, depthWrite: false,
    uniforms: { tColor: { value: null }, tDepth: { value: null }, tAO: { value: null }, tMask: { value: null }, uRes: { value: new THREE.Vector2() }, uAO: { value: 1 }, uOutline: { value: 0 }, uBg: { value: 1 }, uLine: { value: new THREE.Color('#ffd27a') } } });
  const maskMat = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, toneMapped: false });
  const maskScene = new THREE.Scene();
  let selected = [];

  function ensure() {
    renderer.getDrawingBufferSize(size);
    if (rt && rt.width === size.x && rt.height === size.y && rt.samples === st.samples) return;
    dispose();
    rt = new THREE.WebGLRenderTarget(size.x, size.y, { type: THREE.HalfFloatType, samples: st.samples, depthBuffer: true });
    rt.depthTexture = new THREE.DepthTexture(size.x, size.y, THREE.UnsignedIntType);
    aoRt = new THREE.WebGLRenderTarget(Math.max(1, size.x >> 1), Math.max(1, size.y >> 1), { depthBuffer: false });
    maskRt = new THREE.WebGLRenderTarget(size.x, size.y, { depthBuffer: false, samples: 0 });
  }
  function dispose() { for (const t of [rt, aoRt, maskRt]) if (t) { if (t.depthTexture) t.depthTexture.dispose(); t.dispose(); } rt = aoRt = maskRt = null; }
  function pass(mat, target) { quad.material = mat; renderer.setRenderTarget(target); renderer.render(quadScene, quadCam); }

  function render() {
    ensure();
    renderer.setRenderTarget(rt);
    renderer.render(scene, camera);
    if (st.ao) {
      const u = aoMat.uniforms;
      u.tDepth.value = rt.depthTexture; u.uProj.value.copy(camera.projectionMatrix); u.uInv.value.copy(camera.projectionMatrixInverse); u.uRes.value.set(aoRt.width, aoRt.height);
      u.uRadius.value = st.aoRadius; u.uStrength.value = st.aoStrength;
      pass(aoMat, aoRt);
    }
    const shown = st.outline ? selected.filter((m) => m.visible && m.parent) : [];
    if (shown.length) {
      // 선택 구조만 흰색으로(가려져 있어도 윤곽이 보이게). 원래 부모를 바꾸지 않도록 같은 행렬의 대역 메시를 쓴다
      maskScene.clear();
      for (const m of shown) { const k = m.isInstancedMesh ? null : new THREE.Mesh(m.geometry, maskMat); if (!k) continue; k.matrixAutoUpdate = false; k.matrixWorldAutoUpdate = false; k.matrixWorld.copy(m.matrixWorld); k.frustumCulled = false;
        if (m.material && !Array.isArray(m.material) && m.material.clippingPlanes) maskMat.clippingPlanes = m.material.clippingPlanes; maskScene.add(k); }
      const bg = new THREE.Color(); const alpha = renderer.getClearAlpha(); renderer.getClearColor(bg);
      renderer.setClearColor(0x000000, 1);
      renderer.setRenderTarget(maskRt); renderer.clear(); renderer.render(maskScene, camera);
      renderer.setClearColor(bg, alpha);
      maskMat.clippingPlanes = null;
    }
    const f = finalMat.uniforms;
    f.tColor.value = rt.texture; f.tDepth.value = rt.depthTexture; f.tAO.value = aoRt.texture; f.tMask.value = maskRt.texture; f.uRes.value.copy(size);
    f.uAO.value = st.ao ? 1 : 0; f.uOutline.value = shown.length ? 1 : 0; f.uBg.value = st.bg;
    pass(finalMat, null);
  }

  return {
    render, dispose,
    set(o) { Object.assign(st, o); },
    setSelected(meshes) { selected = meshes || []; },
    get state() { return { ...st }; },
    targets: () => [rt, aoRt, maskRt].filter(Boolean).length,
  };
}
