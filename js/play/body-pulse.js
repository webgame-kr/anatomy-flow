// 신호 빛 (STEP 06-C): 실제 신경·혈관 모형 위를 from → to 방향으로 지나가는 빛. 장식이며 상태·정답과 무관하다.
// - 같은 Geometry를 빌려 겹쳐 그린다(등록된 재질을 바꾸지 않음). 끝나면 겹친 Mesh와 재질만 지운다.
// - 신경 신호(나아가는 띠)와 혈액 속 물질(넓고 느린 띠)을 폭·색으로 구분한다. 속도·세기는 교육용 표시다.
import * as THREE from 'three';

function material(color) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending,
    uniforms: { uC: { value: new THREE.Color(color) }, uF: { value: new THREE.Vector3() }, uD: { value: new THREE.Vector3(0, -1, 0) }, uT: { value: 0 }, uW: { value: 0.18 }, uA: { value: 1 } },
    vertexShader: `uniform vec3 uF; uniform vec3 uD; varying float vS;
      void main() { vec4 w = modelMatrix * vec4(position, 1.0); vS = dot(w.xyz - uF, uD); gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `uniform vec3 uC; uniform float uT; uniform float uW; uniform float uA; varying float vS;
      void main() { if (vS < -0.12 || vS > 1.12) discard; float b = exp(-pow((vS - uT) / uW, 2.0)); float base = 0.12; gl_FragColor = vec4(uC * (base + b), uA * (base + 0.85 * b)); }`,
  });
}

export function createBodyPulse({ scene, idsOf, meshesOf }) {
  const live = new Set();
  let session = 0;
  let held = false;
  function run({ structures, from, to, color = '#ffffff', kind = 'nerve', duration = 900 }, reduced = false) {
    const my = session;
    const meshes = structures.flatMap((s) => idsOf(s)).flatMap((id) => meshesOf(id)).filter((m) => m && m.isMesh);
    if (!meshes.length) return Promise.resolve({ status: 'completed' });
    const F = new THREE.Vector3(...from);
    const d = new THREE.Vector3(...to).sub(F);
    const len2 = Math.max(1e-6, d.lengthSq());
    const mat = material(color);
    mat.uniforms.uF.value.copy(F);
    mat.uniforms.uD.value.copy(d).multiplyScalar(1 / len2);
    mat.uniforms.uW.value = kind === 'nerve' ? 0.14 : 0.3;
    const group = new THREE.Group();
    group.renderOrder = 40;
    for (const m of meshes) {
      m.updateWorldMatrix(true, false);
      const o = new THREE.Mesh(m.geometry, mat);
      o.matrixAutoUpdate = false;
      o.matrix.copy(m.matrixWorld);
      o.renderOrder = 40;
      o.raycast = () => {};
      group.add(o);
    }
    scene.add(group);
    return new Promise((resolve) => {
      const item = { t: 0, dur: (reduced ? 500 : kind === 'nerve' ? Math.max(900, duration) : Math.max(1500, duration * 1.5)) / 1000, mat, group, reduced, my, done: resolve };
      live.add(item);
    });
  }
  function end(item, status) { live.delete(item); scene.remove(item.group); item.mat.dispose(); item.done({ status: 'completed', note: status }); }
  return {
    run,
    pause(on) { held = !!on; },
    tick(dt) {
      if (held) return;
      for (const it of [...live]) {
        it.t += dt;
        const u = Math.min(1, it.t / it.dur);
        it.mat.uniforms.uT.value = it.reduced ? 0.5 : -0.15 + u * 1.3;
        it.mat.uniforms.uA.value = Math.min(1, u * 8) * Math.min(1, (1 - u) * 5);
        if (u >= 1) end(it, 'completed');
      }
    },
    cancelAll() { session += 1; held = false; for (const it of [...live]) end(it, 'cancelled'); },
    get count() { return live.size; },
  };
}
