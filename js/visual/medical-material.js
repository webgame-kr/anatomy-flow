// STEP 05-F 의료 재질: MeshStandardMaterial(PBR) + 조직 질감·부드러운 빛 근사·고스트 윤곽·단면 마개
// - 모델 5천여 개에 UV가 없어 텍스처 대신 객체 좌표 기반 절차 질감을 쓴다(이음새 없음). 멀어지면 자동으로 사라진다(깜빡임 방지).
// - 질감은 시각 표현이다: 근섬유 줄무늬·소엽 무늬는 실제 섬유·소엽의 위치가 아니다(구조로 등록하지 않음).
// - "부드러운 빛"(wrap·역광)은 실제 Subsurface Scattering이 아닌 근사다. 조직 광학 물성 값이 아니다.
// - 단면 마개: 자른 안쪽 면(뒷면)을 단색으로 칠해 속이 찬 것처럼 보이게 하는 시각 보조다. 실제 절단면 조직이 아니다.
// - clone()·copy()가 모든 설정을 옮긴다(material-controller의 복제본이 같은 모습이 되게).
import * as THREE from 'three';

export const PATTERNS = { none: 0, fiber: 1, bone: 2, lobule: 3, skin: 4, fat: 5, mottle: 6, vessel: 7, lung: 8, membrane: 9 };
// 모든 의료 재질이 함께 쓰는 값(품질·조명) — 재컴파일 없이 바뀐다
export const SHARED = { uDetail: { value: 1 }, uSoft: { value: 1 }, uCapOn: { value: 1 }, uKeyDir: { value: new THREE.Vector3(0.4, 0.6, 0.7).normalize() }, uTime: { value: 0 } };

const NO_MOTION = { uMotion: { value: 0 }, uMO: { value: new THREE.Vector3() }, uMD: { value: new THREE.Vector3(0, 1, 0) }, uMP: { value: new THREE.Vector4(0, 1, 0, 0) }, uMC: { value: new THREE.Color(0) } };
const DEFAULTS = { pattern: 'none', scale: 500, bump: 0, mottle: 0, color2: '#ffffff', soft: '#000000', wrap: 0, fresnel: 0, cap: '#b5736c', capMode: 'solid', tissue: 'generic', fiber: false };

const NOISE = /* glsl */`
float mHash(vec3 p){ uvec3 q = uvec3(ivec3(floor(p)) + 32768) * uvec3(1597334673u, 3812015801u, 2798796415u); uint n = (q.x ^ q.y ^ q.z) * 1597334673u; return float(n) * (1.0 / 4294967295.0); }
float mNoise(vec3 x){ vec3 i = floor(x); vec3 f = fract(x); f = f*f*(3.0-2.0*f);
  return mix(mix(mix(mHash(i),mHash(i+vec3(1,0,0)),f.x),mix(mHash(i+vec3(0,1,0)),mHash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(mHash(i+vec3(0,0,1)),mHash(i+vec3(1,0,1)),f.x),mix(mHash(i+vec3(0,1,1)),mHash(i+vec3(1,1,1)),f.x),f.y),f.z); }
vec2 mCell(vec3 x){ vec3 n = floor(x); vec3 f = fract(x); float d1 = 8.0; float d2 = 8.0;
  for(int k=-1;k<=1;k++) for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec3 g = vec3(float(i),float(j),float(k));
    vec3 o = vec3(mHash(n+g), mHash(n+g+31.0), mHash(n+g+57.0)); vec3 r = g + o - f; float d = dot(r,r);
    if(d<d1){ d2=d1; d1=d; } else if(d<d2) d2=d; }
  return vec2(sqrt(d1), sqrt(d2)-sqrt(d1)); }
`;

export class MedicalMaterial extends THREE.MeshStandardMaterial {
  constructor(params) {
    super();
    this.isMedicalMaterial = true;
    this.med = { ...DEFAULTS };
    this.medU = {
      uScale: { value: 500 }, uBump: { value: 0 }, uMottle: { value: 0 }, uColor2: { value: new THREE.Color('#fff') }, uSoftColor: { value: new THREE.Color(0) }, uWrap: { value: 0 },
      uFresnel: { value: 0 }, uGhost: { value: 0 }, uRimColor: { value: new THREE.Color(0) }, uRim: { value: 0 }, uCap: { value: new THREE.Color('#b5736c') }, uCapMode: { value: 1 }, uWave: { value: new THREE.Vector4(0, 0, 0, 0) },
    };
    if (params) this.setValues(params);
  }

  // 조직 설정(라이브러리 항목)을 넣는다
  setMedical(o) {
    Object.assign(this.med, o);
    const m = this.med;
    const u = this.medU;
    u.uScale.value = m.scale; u.uBump.value = m.bump; u.uMottle.value = m.mottle; u.uWrap.value = m.wrap; u.uFresnel.value = m.fresnel;
    u.uColor2.value.set(m.color2); u.uSoftColor.value.set(m.soft); u.uCap.value.set(m.cap);
    u.uCapMode.value = m.capMode === 'hollow' ? 2 : m.capMode === 'none' ? 0 : 1;
    this.needsUpdate = true;
    return this;
  }

  setGhost(on) { this.medU.uGhost.value = on ? 1 : 0; }
  setRim(color, amount) { if (color) this.medU.uRimColor.value.copy(color); this.medU.uRim.value = amount; }

  copy(source) {
    super.copy(source);
    if (source.med) {
      this.med = { ...source.med };
      this.medMotion = source.medMotion || null;      // 움직임 값은 함께 쓴다(선택 강조 복제본도 같이 움직임)
      for (const k of Object.keys(this.medU)) {
        const v = source.medU[k].value;
        this.medU[k].value = v && v.clone ? v.clone() : v;
      }
    }
    return this;
  }

  customProgramCacheKey() { return `${this.medMotion ? 'mv:' : ''}med:${this.med.pattern}:${this.med.fiber ? 1 : 0}`; }

  onBeforeCompile(shader) {
    Object.assign(shader.uniforms, this.medU, SHARED, this.medMotion || NO_MOTION);
    const P = PATTERNS[this.med.pattern] || 0;
    const fiber = this.med.fiber ? 1 : 0;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>\nuniform float uMotion; uniform vec3 uMO, uMD; uniform vec4 uMP; varying float vMedW;\nvarying vec3 vMedP;\n${fiber ? 'attribute vec3 aFiber;\nvarying vec3 vMedF;' : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvMedP = position; vMedW = 0.0;\nif (uMotion > 0.5) { vec3 wp = (modelMatrix * vec4(position, 1.0)).xyz - uMO; float s = dot(wp, uMD); vec3 r = wp - uMD * s; vec3 disp = vec3(0.0); float t = clamp(s / uMP.y, 0.0, 1.0);\n if (uMotion < 1.5) disp = uMD * uMP.x * t * t * uMP.z + r * 0.05 * t * uMP.z;\n else if (uMotion < 2.5) disp = -r * uMP.x * exp(-pow((s - uMP.z) / uMP.y, 2.0));\n else if (uMotion < 3.5) disp = -r * uMP.x * uMP.z * (0.3 + 0.7 * t) - uMD * uMP.y * uMP.x * 0.35 * uMP.z * t;\n else vMedW = exp(-pow((s - uMP.z) / uMP.y, 2.0));\n transformed += inverse(mat3(modelMatrix)) * disp; }\n${fiber ? 'vMedF = aFiber;' : ''}`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
varying vec3 vMedP; ${fiber ? 'varying vec3 vMedF;' : ''}
uniform float uScale, uBump, uMottle, uWrap, uFresnel, uGhost, uRim, uCapMode, uDetail, uSoft, uCapOn, uTime;
uniform vec3 uMC; varying float vMedW;
uniform vec3 uColor2, uSoftColor, uRimColor, uCap, uKeyDir; uniform vec4 uWave;
${NOISE}
float medH = 0.5; float medFade = 0.0;
float medPattern(vec3 p, out float fade){
  vec3 q = p * uScale;
  ${P === 1 ? `vec3 fd = ${fiber ? 'normalize(vMedF + vec3(1e-5))' : 'vec3(0.,1.,0.)'}; q = q - fd * dot(q, fd) * 0.97;` : ''}
  float fw = length(fwidth(q)); fade = 1.0 - smoothstep(0.35, 1.1, fw);
  ${P === 1 ? 'float n = mNoise(q); float n2 = mNoise(q*0.23 + 7.0); fade = max(fade, (1.0 - smoothstep(0.35,1.1,fw*0.23))*0.8); return mix(n2, n*0.6+n2*0.4, 1.0 - smoothstep(0.35,1.1,fw));'
    : P === 2 ? 'float n = mNoise(q*0.16)*0.5 + mNoise(q)*0.35 + mNoise(q*2.3)*0.15; fade = max(fade, (1.0-smoothstep(0.35,1.1,fw*0.16))*0.7); return n;'
    : P === 3 ? 'vec2 c = mCell(q); float n = mNoise(q*0.2); return 0.35 + smoothstep(0.0,0.35,c.y)*0.35 + n*0.3;'
    : P === 4 ? 'vec2 c = mCell(q); float n = mNoise(q*0.12); return smoothstep(0.0,0.22,c.y)*0.55 + n*0.45;'
    : P === 5 ? 'vec2 c = mCell(q); return clamp(1.15 - c.x*1.1, 0.0, 1.0);'
    : P === 6 ? 'float n = mNoise(q)*0.6 + mNoise(q*2.7)*0.4; return n;'
    : P === 7 ? 'float n = mNoise(q*vec3(0.5)) * 0.6 + mNoise(q*2.0)*0.4; return n;'
    : P === 8 ? 'vec2 c = mCell(q); vec2 c2 = mCell(q*0.25+3.0); return 0.3 + smoothstep(0.0,0.3,c.y)*0.25 + smoothstep(0.0,0.14,c2.y)*0.45;'
    : P === 9 ? 'return mNoise(q)*0.5 + mNoise(q*2.1)*0.5;'
    : 'return 0.5;'}
}
vec3 medPerturb(vec3 pos, vec3 n, float h, float amt, float face){
  vec3 sx = dFdx(pos); vec3 sy = dFdy(pos);
  // 이웃 픽셀 차분(2×2 격자)은 각져 보인다 → 옆 픽셀 위치에서 무늬를 다시 구해 차이를 낸다(세포 무늬는 비용 때문에 픽셀 차분)
  ${[3, 4, 5, 8].includes(P) ? 'vec2 dH = vec2(dFdx(h), dFdy(h)) * amt;' : 'float ff; vec2 dH = vec2(medPattern(vMedP + dFdx(vMedP), ff) - h, medPattern(vMedP + dFdy(vMedP), ff) - h) * amt;'}
  vec3 r1 = cross(sy, n); vec3 r2 = cross(n, sx); float det = dot(sx, r1) * face;
  vec3 g = sign(det) * (dH.x * r1 + dH.y * r2);
  // 가장자리(시선과 거의 평행)에서 법선이 튀어 검은 점이 생기지 않게 기울기를 제한한다
  float gl = length(g); float lim = abs(det) * 0.75; if (gl > lim) g *= lim / gl;
  return normalize(abs(det) * n - g);
}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
${P ? `if (uDetail > 0.0) { medH = medPattern(vMedP, medFade); medFade *= uDetail; diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * uColor2 * 1.02, uMottle * medFade * (1.0 - medH)); }` : ''}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
${P ? 'roughnessFactor = clamp(roughnessFactor + (0.5 - medH) * 0.22 * medFade, 0.12, 1.0);' : ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
${P ? 'if (uDetail > 0.0 && uBump > 0.0) normal = medPerturb(-vViewPosition, normal, medH, uBump * medFade / uScale, faceDirection);' : ''}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
if (uSoft > 0.0) {
  float ndl = dot(normal, uKeyDir);
  float wrapL = clamp((ndl + uWrap) / ((1.0 + uWrap) * (1.0 + uWrap)), 0.0, 1.0) - clamp(ndl, 0.0, 1.0) * 0.9;
  float back = pow(clamp(dot(normalize(vViewPosition), -normalize(uKeyDir + normal * 0.35)), 0.0, 1.0), 3.0);
  reflectedLight.directDiffuse += uSoft * uSoftColor * (max(wrapL, 0.0) * 1.1 + back * 0.25 * uWrap);
}`)
      .replace('#include <opaque_fragment>', `float medNV = clamp(dot(normalize(vViewPosition), normal), 0.0, 1.0);
float medRim = pow(1.0 - medNV, 2.5);
if (uFresnel > 0.0) { diffuseColor.a = clamp(diffuseColor.a + uFresnel * pow(1.0 - medNV, 2.0) * step(diffuseColor.a, 0.98), 0.0, 1.0); }
if (uGhost > 0.5) { if (!gl_FrontFacing) discard; diffuseColor.a = diffuseColor.a * 0.12 + pow(1.0 - medNV, 3.5) * 0.10; outgoingLight = mix(outgoingLight, vec3(0.50,0.56,0.64), 0.55); }
outgoingLight += uRimColor * uRim * medRim;
if (vMedW > 0.001) outgoingLight = mix(outgoingLight, uMC, clamp(vMedW, 0.0, 1.0) * 0.8);
#include <opaque_fragment>
#if NUM_CLIPPING_PLANES > 0
if (!gl_FrontFacing && uCapOn > 0.5 && uCapMode > 0.5) {
  float g = mNoise(vMedP * uScale * 0.4);
  gl_FragColor.rgb = uCap * (uCapMode > 1.5 ? 0.45 : 0.85) * (0.92 + 0.16 * g);
}
#endif`);
  }
}

// GLTF가 만든 MeshStandardMaterial을 의료 재질로 바꾼다(이름·색·투명도 유지)
export function fromStandard(src) {
  const m = new MedicalMaterial();
  THREE.MeshStandardMaterial.prototype.copy.call(m, src);
  m.name = src.name;
  return m;
}

// 메시의 긴 방향(주성분)을 구해 정점 속성 aFiber로 넣는다. 근섬유 줄무늬 방향의 근사이며 실제 섬유 주행이 아니다.
export function addFiberAttribute(geometry) {
  if (geometry.getAttribute('aFiber')) return geometry.userData.fiberAxis;
  const pos = geometry.getAttribute('position');
  const n = pos.count;
  const step = Math.max(1, Math.floor(n / 1500));
  let cx = 0; let cy = 0; let cz = 0; let k = 0;
  for (let i = 0; i < n; i += step) { cx += pos.getX(i); cy += pos.getY(i); cz += pos.getZ(i); k += 1; }
  cx /= k; cy /= k; cz /= k;
  const c = [0, 0, 0, 0, 0, 0];
  for (let i = 0; i < n; i += step) {
    const x = pos.getX(i) - cx; const y = pos.getY(i) - cy; const z = pos.getZ(i) - cz;
    c[0] += x * x; c[1] += x * y; c[2] += x * z; c[3] += y * y; c[4] += y * z; c[5] += z * z;
  }
  let v = [0.3, 0.9, 0.2];
  for (let it = 0; it < 24; it += 1) {
    const w = [c[0] * v[0] + c[1] * v[1] + c[2] * v[2], c[1] * v[0] + c[3] * v[1] + c[4] * v[2], c[2] * v[0] + c[4] * v[1] + c[5] * v[2]];
    const l = Math.hypot(...w) || 1;
    v = w.map((a) => a / l);
  }
  const arr = new Int8Array(n * 3);
  for (let i = 0; i < n; i += 1) { arr[i * 3] = Math.round(v[0] * 127); arr[i * 3 + 1] = Math.round(v[1] * 127); arr[i * 3 + 2] = Math.round(v[2] * 127); }
  geometry.setAttribute('aFiber', new THREE.BufferAttribute(arr, 3, true));
  geometry.userData.fiberAxis = v;
  return v;
}
