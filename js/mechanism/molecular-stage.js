// STEP 08-R 기전 무대: 세포막·수용체·운반체·세포벽 수준의 개념 모형(절차 생성, CONCEPTUAL)
// - 실제 분자 구조(PDB)가 아니다. 크기·개수·속도는 교육용 표현이다.
// - 학습 상태·정답은 모른다. 화면 쪽에서 (단계, 조건, 약물)을 넘기면 그 상태를 보여 준다.
// - 모든 움직임은 엔진의 렌더링 루프(engine.tickers)에서만 갱신한다.
import * as THREE from 'three';

const C = {
  head: '#d9c7a5', tail: '#efe3cc', receptor: '#3a9e96', receptorB: '#6c8fd0', ne: '#e0913a', ach: '#5aa572',
  drug: '#9a5cc8', galpha: '#e07a6a', gbg: '#c9a27a', ac: '#7a8fd6', camp: '#f0c84a', pka: '#b07ad6',
  ca: '#9fe0d0', channel: '#5f9fb8', actin: '#d66a6a', myosin: '#8a5a5a', lumen: '#bfe0f5', cell: '#f3e6dc',
  blood: '#f3c9c9', na: '#f2c94c', k: '#9b6ad6', cl: '#4fb06a', water: '#6ab0e6', pump: '#c9883a',
  glycan: '#6aa56a', cross: '#d8c35a', pbp: '#e0785a', om: '#c7a0d8', porin: '#8a6ab0', gap: '#e04848',
};

function mat(color, o = {}) {
  return new THREE.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.02, transparent: o.opacity !== undefined, opacity: o.opacity === undefined ? 1 : o.opacity, emissive: o.emissive || '#000000', emissiveIntensity: o.ei || 0, depthWrite: o.opacity === undefined || o.opacity > 0.6 });
}
const SPH = new THREE.SphereGeometry(1, 18, 12);
const CYL = new THREE.CylinderGeometry(1, 1, 1, 18);
const BOX = new THREE.BoxGeometry(1, 1, 1);
function ball(r, color, o) { const m = new THREE.Mesh(SPH, mat(color, o)); m.scale.setScalar(r); return m; }
function rod(r, h, color, o) { const m = new THREE.Mesh(CYL, mat(color, o)); m.scale.set(r, h, r); return m; }
function box(w, h, d, color, o) { const m = new THREE.Mesh(BOX, mat(color, o)); m.scale.set(w, h, d); return m; }
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (t) => t * t * (3 - 2 * t);

// 반복 입자(이온·cAMP·물 등): 미리 만든 공을 돌려 쓴다(프레임마다 새로 만들지 않음)
function pool(parent, n, r, color, o) {
  const items = [];
  for (let i = 0; i < n; i += 1) { const m = ball(r, color, o); m.visible = false; parent.add(m); items.push({ m, t: 0, life: 0, on: false, a: new THREE.Vector3(), b: new THREE.Vector3(), c: null, d: 0 }); }
  return {
    items,
    spawn(a, b, life, c = null, delay = 0) { const it = items.find((x) => !x.on); if (!it) return null; it.on = true; it.t = -delay; it.life = life; it.a.copy(a); it.b.copy(b); it.c = c ? c.clone() : null; it.m.visible = false; return it; },
    tick(dt) {
      for (const it of items) {
        if (!it.on) continue;
        it.t += dt;
        if (it.t < 0) continue;
        const k = Math.min(1, it.t / it.life);
        it.m.visible = true;
        if (it.c) { const u = 1 - k; it.m.position.set(u * u * it.a.x + 2 * u * k * it.c.x + k * k * it.b.x, u * u * it.a.y + 2 * u * k * it.c.y + k * k * it.b.y, u * u * it.a.z + 2 * u * k * it.c.z + k * k * it.b.z); } else it.m.position.lerpVectors(it.a, it.b, k);
        if (k >= 1) { it.on = false; it.m.visible = false; }
      }
    },
    clear() { for (const it of items) { it.on = false; it.m.visible = false; } },
  };
}

// 원소 묶음: 단계(phase)·조건에 따라 보이기
function part(group, phase, opts = {}) { group.userData.phase = phase; group.userData.only = opts.only || null; group.userData.gram = opts.gram || null; return group; }

// ---------------- 키트 1: G단백질 연결 수용체 (β1·M2) ----------------
function gpcrKit(P) {
  const g = new THREE.Group();
  const p = { receptor: 'β1 아드레날린 수용체', ligand: '노르에피네프린(NE)', ligandColor: C.ne, drugName: '메토프롤롤', effector: 'gs', g: 'Gs', effectLabel: '심근 수축(박동 속도·수축력)', ...P };
  const L = [];
  // 세포막: 머리(공) 두 겹 + 꼬리(반투명 판)
  const mem = part(new THREE.Group(), 0);
  const heads = new THREE.InstancedMesh(SPH, mat(C.head), 2 * 25 * 11);
  const m4 = new THREE.Matrix4(); let n = 0;
  for (const y of [0.95, -0.95]) for (let i = 0; i < 25; i += 1) for (let j = 0; j < 11; j += 1) { m4.compose(new THREE.Vector3(-6 + i * 0.5, y, -2.5 + j * 0.5), new THREE.Quaternion(), new THREE.Vector3(0.24, 0.24, 0.24)); heads.setMatrixAt(n, m4); n += 1; }
  mem.add(heads, box(12.4, 1.6, 5.4, C.tail, { opacity: 0.3 }));
  g.add(mem);
  L.push({ text: '세포 밖', at: [-5.2, 2.4, 0], phase: 0, cls: 'side' }, { text: '세포 안', at: [-5.2, -2.4, 0], phase: 0, cls: 'side' }, { text: '세포막(지질 이중층)', at: [5.4, 1.3, 2.6], phase: 0 });
  // 수용체: 막을 일곱 번 지나는 나선 7개(개념)
  const rec = part(new THREE.Group(), 1); rec.position.set(-1.6, 0, 0);
  for (let i = 0; i < 7; i += 1) { const a = (i / 7) * Math.PI * 2; const h = rod(0.26, 2.8, i % 2 ? p.receptorColor || C.receptor : '#2f8a82'); h.position.set(Math.cos(a) * 0.62, 0, Math.sin(a) * 0.62); h.rotation.z = (i % 2 ? 1 : -1) * 0.12; rec.add(h); }
  g.add(rec);
  L.push({ text: p.receptor, at: [-1.6, -1.9, 1.4], phase: 1, key: 'receptor' });
  const pocket = new THREE.Vector3(-1.6, 0.85, 0);
  // 전달물질(리간드)과 약물
  const lig = part(new THREE.Group(), 2); g.add(lig);
  const ligs = [];
  for (let i = 0; i < 4; i += 1) { const q = new THREE.Group(); q.add(ball(0.26, p.ligandColor)); const b2 = ball(0.18, p.ligandColor); b2.position.set(0.3, 0.12, 0); q.add(b2); const b3 = ball(0.15, '#ffffff'); b3.position.set(-0.26, 0.1, 0.1); q.add(b3); lig.add(q); ligs.push({ q, ph: i / 4 }); }
  const drugM = part(new THREE.Group(), 2, { only: 'drug' }); const capsule = rod(0.22, 0.95, C.drug); capsule.rotation.z = Math.PI / 2; drugM.add(capsule, ball(0.27, C.drug)); drugM.position.copy(pocket).add(new THREE.Vector3(0, 0.15, 0)); g.add(drugM);
  L.push({ text: p.ligand, at: [-3.6, 3.6, 0], phase: 2, key: 'ligand' }, { text: `${p.drugName}(약물)`, at: [-0.2, 2.2, 0.8], phase: 2, only: 'drug', cls: 'drug' });
  // G단백질(α·βγ), 효소(AC), cAMP, PKA
  const gp = part(new THREE.Group(), 3); const ga = ball(0.45, C.galpha); const gb = ball(0.36, C.gbg); const gg = ball(0.26, C.gbg);
  gb.position.set(-0.55, 0.15, 0.1); gg.position.set(-0.85, -0.2, 0.15); gp.add(ga, gb, gg); gp.position.set(-1.6, -1.75, 0); g.add(gp);
  L.push({ text: `${p.g} 단백질(α·βγ)`, at: [-2.8, -2.9, 0.8], phase: 3, key: 'g' });
  const ac = part(new THREE.Group(), 4); ac.add(rod(0.55, 2.7, C.ac), rod(0.75, 0.6, C.ac)); ac.children[1].position.y = -1.6; ac.position.set(1.8, 0, 0); g.add(ac);
  L.push({ text: '아데닐산 고리화효소(AC)', at: [1.8, 2.0, 1.0], phase: 4 });
  const cpool = pool(g, 46, 0.13, C.camp, { emissive: C.camp, ei: 0.5 });
  L.push({ text: 'cAMP', at: [1.6, -3.0, 1.2], phase: 4, cls: 'small' });
  const pka = part(new THREE.Group(), 5); const pkaM = new THREE.Mesh(new THREE.IcosahedronGeometry(0.75, 1), mat(C.pka, { emissive: C.pka, ei: 0.2 })); pka.add(pkaM); pka.position.set(0.6, -4.4, 0); g.add(pka);
  L.push({ text: '단백질인산화효소 A(PKA)', at: [0.6, -5.4, 1.0], phase: 5 });
  // Ca²⁺ 통로와 이온, 수축 단위
  const ch = part(new THREE.Group(), 6); for (let i = 0; i < 4; i += 1) { const a = (i / 4) * Math.PI * 2; const s = rod(0.3, 2.7, C.channel); s.position.set(Math.cos(a) * 0.42, 0, Math.sin(a) * 0.42); ch.add(s); } ch.position.set(4.4, 0, 0); g.add(ch);
  const capool = pool(g, 30, 0.12, C.ca, { emissive: C.ca, ei: 0.4 });
  L.push({ text: 'Ca²⁺ 통로 → Ca²⁺ 유입', at: [4.4, 2.1, 1.0], phase: 6 });
  const eff = part(new THREE.Group(), 7); eff.position.set(3.2, -5.6, 0);
  const thick = box(2.2, 0.32, 0.32, C.myosin); const thinL = box(2.0, 0.16, 0.16, C.actin); const thinR = box(2.0, 0.16, 0.16, C.actin); const zl = box(0.12, 1.2, 0.6, '#555'); const zr = box(0.12, 1.2, 0.6, '#555');
  eff.add(thick, thinL, thinR, zl, zr); g.add(eff);
  L.push({ text: p.effectLabel, at: [3.2, -6.7, 0.6], phase: 7 });

  let tAcc = 0; let cAcc = 0; let caAcc = 0; let phase = 0;
  const focus = {
    all: () => [mem], membrane: () => [mem], receptor: () => [rec, lig], pocket: () => [rec], gprotein: () => [rec, gp, ac], ac: () => [ac, gp, pka], pka: () => [ac, pka], channel: () => [pka, ch], effect: () => [ch, eff, pka],
  };
  return {
    group: g, labels: L, focus,
    // s: { phase, drug(0~1 차단 세기), rate(박동 배율) }
    update(dt, s) {
      phase = s.phase; tAcc += dt;
      const block = s.block;                         // 수용체 차단 정도(약물)
      const act = 1 - block;                        // 수용체 활성
      // 리간드: 결합 자리로 왔다가 떠난다. 차단되면 가까이 와서 튕겨 나간다
      for (const l of ligs) {
        const k = ((tAcc * 0.28) + l.ph) % 1;
        const start = new THREE.Vector3(-4.5 + l.ph * 2.2, 4.2, -1.5 + l.ph * 3);
        const stop = block > 0.5 ? pocket.clone().add(new THREE.Vector3(0.3 - l.ph, 1.0, 0.4)) : pocket;
        const away = new THREE.Vector3(1.5 + l.ph * 2, 4.4, 1.5 - l.ph * 2);
        if (k < 0.4) l.q.position.lerpVectors(start, stop, smooth(k / 0.4));
        else if (k < 0.6) l.q.position.copy(stop);
        else l.q.position.lerpVectors(stop, away, smooth((k - 0.6) / 0.4));
        l.q.rotation.y += dt * 1.4;
      }
      // G단백질: 활성이면 α가 AC로 갔다 온다
      const gk = phase >= 3 ? (Math.sin(tAcc * 1.6) * 0.5 + 0.5) * act : 0;
      ga.position.set(lerp(0, 3.0, smooth(gk)), lerp(0, 0.25, gk), 0);
      ga.material.emissive.set(C.galpha); ga.material.emissiveIntensity = 0.45 * act;
      for (const h of rec.children) { h.material.emissive.set(p.ligandColor); h.material.emissiveIntensity = phase >= 2 ? 0.28 * act : 0; }
      // cAMP: Gs는 활성일수록 많이, Gi(M2)는 활성일수록 적게
      const campRate = phase >= 4 ? (p.effector === 'gi' ? 9 * (1 - 0.75 * act) : 9 * (0.15 + 0.85 * act)) : 0;
      cAcc += dt * campRate;
      while (cAcc >= 1) { cAcc -= 1; cpool.spawn(new THREE.Vector3(1.8 + (Math.random() - 0.5) * 0.6, -1.9, (Math.random() - 0.5) * 0.6), new THREE.Vector3(0.6 + (Math.random() - 0.5) * 0.8, -4.2, (Math.random() - 0.5) * 0.8), 1.6, new THREE.Vector3(1.4, -3.0, (Math.random() - 0.5) * 1.6)); }
      cpool.tick(dt);
      const level = campRate / 9;                    // 0~1
      pkaM.material.emissiveIntensity = phase >= 5 ? 0.1 + 0.7 * level : 0.05;
      pkaM.rotation.y += dt * (0.3 + level);
      // Ca²⁺ 유입: PKA 활성에 비례(개념)
      const caRate = phase >= 6 ? 10 * (0.2 + 0.8 * level) : 0;
      caAcc += dt * caRate;
      while (caAcc >= 1) { caAcc -= 1; const x = 4.4 + (Math.random() - 0.5) * 0.3; capool.spawn(new THREE.Vector3(x, 2.6, (Math.random() - 0.5) * 0.3), new THREE.Vector3(x - 0.4 + Math.random() * 0.8, -4.6, (Math.random() - 0.5) * 1.2), 1.4); }
      capool.tick(dt);
      // 수축: 박동 배율(rate)과 세기(level)
      const beat = Math.max(0, Math.sin(tAcc * Math.PI * 2 * 0.9 * s.rate));
      const amp = 0.25 + 0.55 * (p.effector === 'gi' ? s.force : level);
      const sh = beat * amp * 0.5;
      thinL.position.x = -1.1 + sh; thinR.position.x = 1.1 - sh; zl.position.x = -2.1 + sh; zr.position.x = 2.1 - sh;
      for (const o of [ch, eff]) o.visible = o.visible && true;
    },
    reset() { cpool.clear(); capool.clear(); },
  };
}

// ---------------- 키트 2: 운반체 (굵은오름다리 NKCC2) ----------------
function transporterKit(P) {
  const p = { drugName: '푸로세미드', ...P };
  const g = new THREE.Group(); const L = [];
  const regions = part(new THREE.Group(), 0);
  const lumen = box(4.2, 9, 4, C.lumen, { opacity: 0.35 }); lumen.position.x = -5.1;
  const cell = box(5.8, 6, 4, C.cell, { opacity: 0.28 });
  const blood = box(4.2, 9, 4, C.blood, { opacity: 0.35 }); blood.position.x = 5.1;
  const ap = box(0.18, 6, 4, '#c9b28f'); ap.position.x = -2.95; const bl = box(0.18, 6, 4, '#c9b28f'); bl.position.x = 2.95;
  regions.add(lumen, cell, blood, ap, bl); g.add(regions);
  L.push({ text: '세뇨관 내강(소변 쪽)', at: [-5.1, 4.9, 0], phase: 0 }, { text: '굵은오름다리 상피세포', at: [0, 3.5, 0], phase: 0 }, { text: '사이질·모세혈관(혈액 쪽)', at: [5.1, 4.9, 0], phase: 0 });
  L.push({ text: '↓ 소변 흐름(원위로)', at: [-5.1, -4.9, 0], phase: 0, cls: 'side' });
  // NKCC2
  const nk = part(new THREE.Group(), 1); nk.position.set(-2.95, 0.6, 0);
  const nkBody = box(0.7, 1.6, 1.3, '#3f8f86'); nk.add(nkBody);
  for (const [i, c] of [[0.5, C.na], [0.15, C.k], [-0.2, C.cl], [-0.55, C.cl]].map((x) => x)) { const d = ball(0.14, c); d.position.set(-0.38, i, 0.45); nk.add(d); }
  g.add(nk);
  L.push({ text: 'NKCC2 (Na⁺·K⁺·2Cl⁻ 공동수송체)', at: [-2.95, 2.1, 1.6], phase: 1, key: 'nkcc2' });
  const pump = part(new THREE.Group(), 3); pump.add(rod(0.55, 1.2, C.pump)); pump.children[0].rotation.z = Math.PI / 2; pump.position.set(2.95, -1.3, 0); g.add(pump);
  L.push({ text: 'Na⁺/K⁺-ATPase', at: [2.95, -2.4, 1.4], phase: 3 });
  const drugM = part(new THREE.Group(), 2, { only: 'drug' }); const cap = rod(0.2, 0.9, C.drug); cap.rotation.z = Math.PI / 2; drugM.add(cap, ball(0.25, C.drug)); drugM.position.set(-3.65, 0.6, 0.2); g.add(drugM);
  L.push({ text: `${p.drugName}(약물)`, at: [-4.3, 1.5, 1.0], phase: 2, only: 'drug', cls: 'drug' });
  const na = pool(g, 40, 0.16, C.na); const k = pool(g, 30, 0.17, C.k); const cl = pool(g, 60, 0.15, C.cl); const w = pool(g, 60, 0.1, C.water, { opacity: 0.85 });
  L.push({ text: 'Na⁺', at: [-6.4, 2.6, 1.6], phase: 2, cls: 'small na' }, { text: 'K⁺', at: [-6.4, 2.0, 1.6], phase: 2, cls: 'small k' }, { text: 'Cl⁻', at: [-6.4, 1.4, 1.6], phase: 2, cls: 'small cl' }, { text: '물', at: [-6.4, 0.8, 1.6], phase: 5, cls: 'small w' });
  let acc = 0; let wacc = 0; let pacc = 0; let t = 0;
  const focus = { all: () => [regions], nkcc2: () => [nk, ap, lumen], ions: () => [nk, lumen, cell], pump: () => [pump, bl], lumen: () => [lumen], water: () => [lumen] };
  return {
    group: g, labels: L, focus,
    update(dt, s) {
      t += dt;
      const act = 1 - s.block;
      if (s.phase >= 2) {
        acc += dt * 2.4;
        while (acc >= 1) {
          acc -= 1;
          const y0 = 3.8; const z = (Math.random() - 0.5) * 2.6; const xx = -5.6 + Math.random() * 1.6;
          const go = Math.random() < act;       // 이 묶음이 운반체로 들어가는가
          if (go) {
            const tgt = new THREE.Vector3(-2.95, 0.6, 0.2);
            const end = new THREE.Vector3(-0.8 + Math.random() * 2.4, -1.2 + Math.random() * 2.4, z * 0.5);
            na.spawn(new THREE.Vector3(xx, y0, z), end, 2.4, tgt); k.spawn(new THREE.Vector3(xx + 0.3, y0, z), end.clone().add(new THREE.Vector3(0.2, 0.3, 0)), 2.4, tgt);
            cl.spawn(new THREE.Vector3(xx, y0 + 0.3, z), end.clone().add(new THREE.Vector3(-0.2, -0.3, 0)), 2.4, tgt); cl.spawn(new THREE.Vector3(xx + 0.2, y0 + 0.4, z), end.clone().add(new THREE.Vector3(0.3, -0.5, 0.2)), 2.4, tgt);
          } else {
            const end = new THREE.Vector3(xx, -4.6, z);
            na.spawn(new THREE.Vector3(xx, y0, z), end, 3.2); k.spawn(new THREE.Vector3(xx + 0.3, y0, z), end.clone().add(new THREE.Vector3(0.3, 0, 0)), 3.2);
            cl.spawn(new THREE.Vector3(xx, y0 + 0.3, z), end.clone().add(new THREE.Vector3(-0.2, 0, 0)), 3.2); cl.spawn(new THREE.Vector3(xx + 0.2, y0 + 0.4, z), end.clone().add(new THREE.Vector3(0.2, 0, 0.2)), 3.2);
          }
        }
      }
      // Na⁺/K⁺-ATPase: 세포 안 Na⁺를 혈액 쪽으로(들어온 만큼)
      if (s.phase >= 3) { pacc += dt * 2.0 * act; while (pacc >= 1) { pacc -= 1; na.spawn(new THREE.Vector3(1.6, -1.3, 0), new THREE.Vector3(4.8 + Math.random(), -1.3 + (Math.random() - 0.5) * 2, (Math.random() - 0.5) * 2), 1.6, new THREE.Vector3(2.95, -1.3, 0)); } }
      // 물: 굵은오름다리는 물이 통과하지 않는다. 남은 용질과 함께 하류로 내려가는 물의 양(개념)
      if (s.phase >= 5) { wacc += dt * (3 + 6 * s.block); while (wacc >= 1) { wacc -= 1; const z = (Math.random() - 0.5) * 2.8; const x = -6.6 + Math.random() * 3; w.spawn(new THREE.Vector3(x, 4.2, z), new THREE.Vector3(x, -4.6, z), 2.6); } }
      na.tick(dt); k.tick(dt); cl.tick(dt); w.tick(dt);
      nkBody.material.emissive.set('#3fd0b0'); nkBody.material.emissiveIntensity = s.phase >= 1 ? 0.12 + 0.3 * act * (0.5 + 0.5 * Math.sin(t * 5)) : 0;
    },
    reset() { na.clear(); k.clear(); cl.clear(); w.clear(); },
  };
}

// ---------------- 키트 3: 세균 세포벽(펩티도글리칸)과 β-락탐 ----------------
function wallKit(P) {
  // mode 'lactam': PBP(효소)가 약물에 묶인다. mode 'vanco': 효소는 그대로이고 약물이 벽 재료(전구체)의 끝에 붙는다.
  const p = { gram: 'pos', drugName: '페니실린 G', reach: 1, mode: 'lactam', hl: '', ...P };
  const vanco = p.mode === 'vanco';
  const g = new THREE.Group(); const L = [];
  const pos = p.gram !== 'neg';
  const mem = part(new THREE.Group(), 0); mem.add(box(12, 0.5, 5, C.head), box(12, 0.25, 5, C.tail)); mem.children[1].position.y = -0.4; g.add(mem);
  L.push({ text: '세포막', at: [-6.6, 0, 0], phase: 0 }, { text: '세균 안(세포질)', at: [-4.5, -1.6, 0], phase: 0, cls: 'side' });
  // 펩티도글리칸: 글리칸 사슬(가로) + 펩타이드 교차결합(세로)
  const pg = part(new THREE.Group(), 1); g.add(pg);
  const layers = pos ? 4 : 1;
  const cross = [];
  for (let l = 0; l < layers; l += 1) {
    const y = 0.75 + l * 0.42;
    for (let zi = 0; zi < 5; zi += 1) { const z = -2 + zi; const s = rod(0.08, 11.2, C.glycan); s.rotation.z = Math.PI / 2; s.position.set(-0.2, y, z); pg.add(s); }
    for (let xi = 0; xi < 12; xi += 1) for (let zi = 0; zi < 4; zi += 1) {
      const x = -5.4 + xi * 0.95; const c = rod(l === layers - 1 && xi >= 8 ? 0.09 : 0.05, 0.92, C.cross); c.rotation.x = Math.PI / 2; c.position.set(x, y, -1.5 + zi); pg.add(c);
      cross.push({ m: c, grow: l === layers - 1 && xi >= 8, x, z: -1.5 + zi, y });
    }
  }
  const topY = 0.75 + (layers - 1) * 0.42;
  L.push({ text: pos ? '두꺼운 펩티도글리칸(그람양성)' : '얇은 펩티도글리칸(그람음성)', at: [-3.5, topY + 0.8, 2.8], phase: 1, key: 'pg' }, { text: '글리칸 사슬', at: [-5.8, topY + 0.3, -2.4], phase: 1, cls: 'small' }, { text: '펩타이드 교차결합', at: [3.0, topY + 0.7, 2.3], phase: 1, cls: 'small' });
  // 그람음성: 바깥막과 포린
  const om = part(new THREE.Group(), 0, { gram: 'neg' }); if (!pos) { const o = box(12, 0.4, 5, C.om, { opacity: 0.8 }); o.position.y = 2.4; om.add(o); for (const x of [-3, 0.5, 3.6]) { const r = rod(0.32, 0.6, C.porin); r.position.set(x, 2.4, 0.5); om.add(r); } g.add(om); L.push({ text: '바깥막(그람음성)', at: [-6.4, 2.4, 0], phase: 0 }, { text: '포린', at: [0.5, 3.1, 1.2], phase: 3, cls: 'small' }); }
  // 새로 자라는 구역(교차결합이 새로 생기는 곳)
  const growZone = part(new THREE.Group(), 2); const gz = box(3.6, 0.5, 4.4, C.cross, { opacity: 0.12 }); gz.position.set(3.25, topY, 0); growZone.add(gz); g.add(growZone);
  L.push({ text: '새로 자라는 벽 구역', at: [4.4, topY - 0.6, -2.6], phase: 2, cls: 'side' });
  // PBP(교차결합을 만드는 효소)
  const pbp = part(new THREE.Group(), 2); const pbpM = ball(p.hl === 'pbp' ? 0.55 : 0.42, C.pbp); pbp.add(pbpM); g.add(pbp);
  L.push({ text: 'PBP(교차결합을 만드는 효소)', at: [4.0, topY + 1.4, 0], phase: 2, key: 'pbp' });
  // 전구체(반코마이신 갈래): 세포 안에서 만든 벽 재료 한 단위. 끝에 D-Ala-D-Ala(보충 설명)
  const pre = []; const preG = part(new THREE.Group(), 2); g.add(preG);
  if (vanco) {
    for (let i = 0; i < 6; i += 1) {
      const u = new THREE.Group(); const sug = ball(0.2, C.glycan); const stem = rod(0.05, 0.45, C.cross); stem.position.set(0, 0.28, 0);
      const t1 = ball(0.09, '#8fd0f0'); t1.position.set(0, 0.55, 0); const t2 = ball(0.09, '#8fd0f0'); t2.position.set(0, 0.7, 0);
      const vb = ball(0.22, C.drug); vb.position.set(0, 0.68, 0); vb.visible = false;
      u.add(sug, stem, t1, t2, vb); u.scale.setScalar(1.5); u.visible = false; preG.add(u); pre.push({ u, vb, t: i / 6, x: 2.0 + (i % 3) * 1.0, z: -1.5 + (i % 4) });
    }
    L.push({ text: '전구체(벽 재료 한 단위)', at: [0.2, 0.3, 2.6], phase: 2, key: 'precursor' }, { text: '끝부분 D-Ala-D-Ala(보충 설명)', at: [-1.4, 1.5, 2.2], phase: 3, key: 'term', cls: 'small' });
  }
  // 약물 분자
  const dpool = pool(g, 24, 0.16, C.drug);
  const bound = part(new THREE.Group(), 3, { only: 'drug' }); if (!vanco) { const bm = ball(0.2, C.drug); bm.position.set(0, 0.42, 0); bound.add(bm); pbp.add(bound); }
  L.push({ text: vanco ? `${p.drugName}: 전구체 끝에 붙음` : `${p.drugName}(β-락탐): PBP에 붙음`, at: [1.8, 4.4, 0], phase: vanco ? 4 : 3, only: 'drug', cls: 'drug' });
  if (vanco) L.push({ text: 'PBP는 묶이지 않음 — 붙일 재료가 오지 않음', at: [5.0, topY + 2.2, -1.0], phase: 5, only: 'drug', cls: 'drug' });
  // 교차결합 결손(4) → 벽 약화·막 돌출(5) → 용해(6, 개념)
  L.push({ text: '새 교차결합이 빠짐(빨강)', at: [2.0, topY + 0.2, 2.9], phase: 4, only: 'drug', cls: 'drug' });
  const BP = vanco ? 6 : 5;   // 반코마이신은 5단계가 '합성 차단'이라 돌출을 한 단계 늦춘다
  const bulge = part(new THREE.Group(), BP, { only: 'drug' }); const bb = ball(1, C.head, { opacity: 0.85 }); bulge.add(bb); bulge.position.set(4.3, 0.2, 0); g.add(bulge);
  const burst = pool(g, 40, 0.12, '#e8d6b0');
  L.push({ text: '벽이 약해져 막이 밀려 나옴', at: [4.3, topY + 2.0, 1.6], phase: BP, only: 'drug', cls: 'drug' }, { text: '자라는 세균: 삼투압을 버티지 못하고 터질 수 있음(개념)', at: [4.3, -2.0, 1.6], phase: 6, only: 'drug', cls: 'drug' });
  let t = 0; let dacc = 0; let pop = 0;
  const vals = { made: 0, total: 0 };
  const focus = { all: () => [mem, pg, om], envelope: () => [mem, pg, om], pg: () => [pg], grow: () => [growZone, pbp], pbp: () => [pbp, growZone], drug: () => [pbp, pg, om], bulge: () => [bulge, pg], precursor: () => [preG, growZone] };
  return {
    group: g, labels: L, focus, vals,
    update(dt, s) {
      t += dt;
      const blocked = s.drug ? s.block : 0;
      // 새 구역 교차결합: 정상이면 PBP가 차례로 이어 준다(주기). 약물이면 그만큼 비어 있다.
      const cycle = (t * 0.35) % 1;
      const growing = cross.filter((c) => c.grow);
      let made = 0;
      growing.forEach((c, i) => {
        const on = s.phase < 2 || i / growing.length < cycle * (1 - blocked) || (!s.drug && s.phase >= 2 && i / growing.length < cycle);
        const show = s.phase < 2 ? true : on;
        if (show) made += 1;
        if (!show && s.drug && s.phase >= 4) { c.m.visible = true; c.m.material.color.set(C.gap); c.m.material.emissive.set(C.gap); c.m.material.emissiveIntensity = 0.25 + 0.25 * Math.sin(t * 5 + i); } else { c.m.visible = show; c.m.material.color.set(C.cross); c.m.material.emissiveIntensity = 0; }
      });
      vals.made = made; vals.total = growing.length;
      const tgt = growing.length ? growing[Math.min(growing.length - 1, Math.floor(cycle * growing.length))] : null;
      if (tgt) pbp.position.set(tgt.x, tgt.y + 0.55, tgt.z);
      // 반코마이신 갈래: PBP는 늘 켜져 있다(효소는 막히지 않음)
      const pbpOff = !vanco && blocked > 0.5;
      pbpM.material.color.set(pbpOff ? '#9a8a86' : C.pbp);
      pbpM.material.emissive.set(C.pbp); pbpM.material.emissiveIntensity = pbpOff ? 0 : (p.hl === 'pbp' ? 0.5 + 0.3 * Math.sin(t * 4) : 0.35);
      // 전구체가 막에서 자라는 구역으로 올라간다. 약물이 끝에 붙으면 올라가지 못하고 막 위에 머문다.
      if (vanco) for (const q of pre) {
        q.u.visible = s.phase >= 2;
        const k = (t * 0.3 + q.t) % 1;
        const caught = s.drug && s.phase >= 4;
        q.vb.visible = caught;
        if (caught) q.u.position.set(q.x - 3.2 + Math.sin(t + q.t * 6) * 0.08, 0.45, q.z);
        else q.u.position.set(lerp(q.x - 3.2, q.x, smooth(k)), lerp(0.45, topY + 0.2, smooth(k)), q.z);
      }
      // β-락탐 약물 분자가 PBP로(그람음성은 바깥막의 포린을 지나야 한다: 도달 비율 reach)
      if (!vanco && s.drug && s.phase >= 3) {
        dacc += dt * 2.2;
        while (dacc >= 1) {
          dacc -= 1;
          const a = new THREE.Vector3(-4 + Math.random() * 8, 4.6, (Math.random() - 0.5) * 3);
          if (!pos && Math.random() > p.reach) { dpool.spawn(a, new THREE.Vector3(a.x + (Math.random() - 0.5), 2.75, a.z), 1.2); continue; }
          const through = pos ? null : new THREE.Vector3([-3, 0.5, 3.6][Math.floor(Math.random() * 3)], 2.4, 0.5);
          dpool.spawn(a, pbp.position.clone(), 2.0, through);
        }
      }
      // 반코마이신 분자는 전구체 쪽으로
      if (vanco && s.drug && s.phase >= 4) {
        dacc += dt * 1.6;
        while (dacc >= 1) { dacc -= 1; const q = pre[Math.floor(Math.random() * pre.length)]; dpool.spawn(new THREE.Vector3(-4 + Math.random() * 6, 4.6, q.z), q.u.position.clone().add(new THREE.Vector3(0, 0.68, 0)), 2.0); }
      }
      dpool.tick(dt);
      // 막 돌출과 터짐(개념)
      const grow = s.drug && s.phase >= BP ? (s.phase >= 6 ? Math.min(1, (t % 4) / 2.5) : 0.45 + 0.08 * Math.sin(t * 2)) : 0;
      bb.scale.set(0.6 + grow * 1.4, 0.4 + grow * 1.6, 0.6 + grow * 1.2); bulge.position.y = 0.2 + grow * (topY + 0.4);
      if (s.drug && s.phase >= 6 && (t % 4) > 2.5) { bb.visible = false; if (pop <= 0) { for (let i = 0; i < 18; i += 1) burst.spawn(bulge.position, bulge.position.clone().add(new THREE.Vector3((Math.random() - 0.5) * 5, Math.random() * 3, (Math.random() - 0.5) * 4)), 1.2); pop = 1; } } else { bb.visible = s.drug && s.phase >= BP; pop = 0; }
      burst.tick(dt);
    },
    reset() { dpool.clear(); burst.clear(); },
  };
}

// ---------------- 키트 5: 세균 리보솜(70S)과 단백질 합성 ----------------
// 30S·50S 모양과 tRNA 'L' 모양은 개념 표현이다(실제 구조 아님).
// mode 'tetra': 30S에 붙어 tRNA가 A 자리에 붙지 못함(정균)
// mode 'amino': 30S에 붙어 잘못 읽기·조기 종결 → 비정상 단백질이 막에 끼어 내용물이 샘(살균)
// mode 'macro': 50S에 붙어 새 아미노산이 사슬에 붙지 못함(대개 정균)
function ribosomeKit(P) {
  const p = { drugName: '테트라사이클린', mode: 'tetra', ...P };
  const amino = p.mode === 'amino'; const macro = p.mode === 'macro';
  const g = new THREE.Group(); const L = [];
  // 50S(큰 소단위) 위, 30S(작은 소단위) 아래
  const rib = part(new THREE.Group(), 0); g.add(rib);
  const ZF = 1.55;   // 움직이는 분자는 리보솜 앞면에 둔다(가리지 않게)
  const big = ball(1, '#6c8fd0', { opacity: 0.8 }); big.scale.set(3.0, 1.7, 1.3); big.position.set(0, 1.1, 0);
  const small = ball(1, '#e0a24a', { opacity: 0.9 }); small.scale.set(2.8, 0.9, 1.2); small.position.set(0, -0.9, 0);
  rib.add(big, small);
  L.push({ text: '50S(큰 소단위)', at: [-3.8, 2.2, 0], phase: 0, key: 'big' }, { text: '30S(작은 소단위)', at: [-3.8, -1.4, 0], phase: 0, key: 'small' }, { text: '세균 리보솜 70S', at: [0, 3.4, 0], phase: 0, cls: 'side' });
  // mRNA: 30S 위를 지나는 염기 줄
  const mrna = part(new THREE.Group(), 1); g.add(mrna);
  const COD = ['#e05a5a', '#5aa572', '#f0c84a', '#5a8fe0'];
  const beads = [];
  for (let i = 0; i < 30; i += 1) { const b = ball(0.13, COD[i % 4]); mrna.add(b); beads.push(b); }
  L.push({ text: 'mRNA(유전 정보)', at: [5.2, -0.3, 1.0], phase: 1, key: 'mrna' });
  // 자리: A(들어오는 자리), P(펩타이드가 붙어 있는 자리)
  const A = new THREE.Vector3(0.65, 0.15, ZF); const Pp = new THREE.Vector3(-0.65, 0.15, ZF);
  // tRNA(아미노산을 실어 온다)
  function trna(color) { const q = new THREE.Group(); const s1 = rod(0.12, 1.0, '#c9a0e0'); s1.position.set(0, 0.5, 0); const s2 = rod(0.1, 0.55, '#c9a0e0'); s2.rotation.z = Math.PI / 2; s2.position.set(0.25, 1.0, 0); const aa = ball(0.2, color); aa.position.set(0.55, 1.05, 0); q.add(s1, s2, aa); q.userData.aa = aa; return q; }
  const tin = part(new THREE.Group(), 2); g.add(tin); const T1 = trna('#f2994a'); tin.add(T1);
  const tP = part(new THREE.Group(), 3); g.add(tP); const T2 = trna('#9bd06a'); T2.position.copy(Pp); tP.add(T2);
  L.push({ text: 'tRNA + 아미노산', at: [3.2, 3.2, 0.8], phase: 2, key: 'trna' }, { text: 'A 자리', at: [1.4, -0.6, ZF + 0.3], phase: 2, cls: 'small' });
  // 자라는 펩타이드 사슬(50S 위로 빠져나온다)
  const pep = part(new THREE.Group(), 3); g.add(pep); const chain = [];
  const AA = ['#f2994a', '#9bd06a', '#e07ad0', '#6ac0e0']; const WRONG = '#e04848';
  for (let i = 0; i < 14; i += 1) { const b = ball(0.17, AA[i % 4]); b.visible = false; pep.add(b); chain.push({ b, wrong: false }); }
  L.push({ text: '자라는 단백질(펩타이드)', at: [-2.6, 3.6, 0.6], phase: 3, key: 'pep' });
  // 약물이 붙는 곳: tetra·amino = 30S, macro = 50S(사슬이 빠져나가는 쪽)
  const DPOS = macro ? new THREE.Vector3(-0.45, 1.7, ZF + 0.15) : amino ? new THREE.Vector3(0.05, -0.5, ZF + 0.15) : new THREE.Vector3(0.65, -0.35, ZF + 0.15);
  const drugM = part(new THREE.Group(), 4, { only: 'drug' }); const dm = ball(0.32, C.drug); dm.position.copy(DPOS); drugM.add(dm); g.add(drugM);
  const dpool = pool(g, 16, 0.14, C.drug);
  const sub = macro ? '50S' : '30S';
  L.push({ text: `${p.drugName}: ${sub}에 붙음`, at: macro ? [-3.4, 4.6, 1.2] : [2.6, -2.4, 1.4], phase: 4, only: 'drug', cls: 'drug' });
  if (macro) L.push({ text: 'tRNA는 들어오지만 새 아미노산이 사슬에 붙지 못함', at: [3.6, 2.4, 1.4], phase: 5, only: 'drug', cls: 'drug' }, { text: '단백질 합성 감소 → 증식 억제(대개 정균)', at: [-2.6, 5.4, 0.6], phase: 6, only: 'drug', cls: 'drug' });
  else if (amino) L.push({ text: '부호를 잘못 읽어 틀린 아미노산(빨강)이 들어감', at: [3.4, 2.6, 1.4], phase: 5, only: 'drug', cls: 'drug' }, { text: '번역이 일찍 끝나 짧은 사슬이 떨어져 나감', at: [-3.6, 5.0, 0.6], phase: 5, only: 'drug', cls: 'drug' });
  else L.push({ text: 'tRNA가 A 자리에 붙지 못함', at: [3.6, 2.2, 1.4], phase: 5, only: 'drug', cls: 'drug' }, { text: '단백질 합성 감소 → 세균 증식 억제(정균)', at: [-2.6, 4.4, 0.6], phase: 6, only: 'drug', cls: 'drug' });
  // 아미노글리코사이드: 비정상 단백질이 세포막에 끼어 구멍 → 세포 내용물이 샌다(6단계)
  const memb = part(new THREE.Group(), 6, { only: 'drug' }); const pores = []; const leak = pool(g, 50, 0.1, '#e8d6b0');
  if (amino) {
    const mb = box(13, 0.4, 3.2, C.head); mb.position.set(0, 6.4, 0); memb.add(mb);
    for (const x of [-3.2, 0.4, 3.6]) { const pr = rod(0.28, 0.5, WRONG, { emissive: WRONG, ei: 0.4 }); pr.position.set(x, 6.4, 0.6); memb.add(pr); pores.push(pr); }
    g.add(memb);
    L.push({ text: '세포막', at: [-6.8, 6.4, 0], phase: 6, only: 'drug' }, { text: '비정상 단백질이 막에 끼어 구멍 → 내용물이 샘(살균)', at: [1.0, 7.6, 1.0], phase: 6, only: 'drug', cls: 'drug' });
  }
  let t = 0; let n = 4; let dacc = 0; let cyc = -1; let rel = 0; let lacc = 0;
  const vals = { length: 4, wrong: 0 };
  const focus = { all: () => [rib, mrna, tin, pep], ribosome: () => [rib], mrna: () => [rib, mrna], trna: () => [rib, tin, tP], pep: () => [rib, pep, tP], drug: () => [rib, drugM, tin], membrane: () => [rib, pep, memb] };
  const colorChain = () => chain.forEach((c, i) => { c.b.material.color.set(c.wrong ? WRONG : AA[i % 4]); c.b.material.emissive.set(c.wrong ? WRONG : '#000000'); c.b.material.emissiveIntensity = c.wrong ? 0.35 : 0; });
  return {
    group: g, labels: L, focus, vals,
    update(dt, s) {
      t += dt;
      const on = s.drug && s.phase >= 4;            // 약물이 붙어 있음
      const stopTrna = on && !amino && !macro;      // 테트라사이클린: tRNA가 못 들어옴
      const stopChain = on && !amino;               // 테트라·마크로: 사슬이 더 길어지지 않음
      // mRNA는 한 칸씩 흐른다(사슬이 자랄 때만)
      const shift = s.phase >= 3 && !stopChain ? (t * 0.45) % 1 : 0;
      beads.forEach((b, i) => b.position.set(-5.2 + (i - shift) * 0.36, -0.05, ZF));
      // tRNA 들어오기
      const k = (t * 0.45) % 1;
      const from = new THREE.Vector3(3.6, 2.6, ZF + 0.4);
      if (s.phase >= 2) {
        if (!stopTrna) T1.position.lerpVectors(from, A, smooth(Math.min(1, k * 1.6)));
        else { const kk = Math.min(1, k * 1.6); const near = A.clone().add(new THREE.Vector3(0.9, 0.7, 0.4)); T1.position.lerpVectors(from, near, kk < 0.6 ? smooth(kk / 0.6) : 1 - smooth((kk - 0.6) / 0.4)); }
      }
      // 아미노글리코사이드: 들어오는 아미노산 색이 틀릴 수 있다
      T1.userData.aa.material.color.set(amino && on && cyc % 2 === 0 ? WRONG : '#f2994a');
      // 펩타이드 사슬: 주기마다 한 알
      const c2 = Math.floor(t * 0.45);
      if (s.phase >= 3 && c2 !== cyc) {
        cyc = c2;
        if (rel > 0) { /* 떨어져 나가는 중 */ } else if (!on) { n = n >= 13 ? 4 : n + 1; for (const c of chain) c.wrong = false; } else if (amino) {
          n += 1; if (chain[n - 1]) chain[n - 1].wrong = cyc % 2 === 0;
          if (n >= 8) rel = 1.4;                      // 조기 종결: 짧은 사슬이 떨어져 나간다
        }
        colorChain();
      }
      if (!on && chain.some((c) => c.wrong)) { for (const c of chain) c.wrong = false; colorChain(); }
      vals.length = n; vals.wrong = chain.slice(0, n).filter((c) => c.wrong).length;
      const off = rel > 0 ? (1.4 - rel) : 0;
      chain.forEach((c, i) => { c.b.visible = s.phase >= 3 && i < n; c.b.position.set(-0.65 + 0.15 - Math.sin(i * 0.7) * 0.4 - off * 1.6, 1.35 + i * 0.3 + off * 2.6, ZF + 0.1 + Math.cos(i * 0.7) * 0.2); });
      if (rel > 0) { rel -= dt; if (rel <= 0) { rel = 0; n = 2; for (const c of chain) c.wrong = false; colorChain(); } }
      // 막의 구멍과 새는 내용물(아미노글리코사이드 6단계)
      if (amino && on && s.phase >= 6) {
        lacc += dt * 9;
        while (lacc >= 1) { lacc -= 1; const pr = pores[Math.floor(Math.random() * pores.length)]; leak.spawn(new THREE.Vector3(pr.position.x, 5.6, 0.6), new THREE.Vector3(pr.position.x + (Math.random() - 0.5) * 2, 8.6, 0.6 + (Math.random() - 0.5)), 1.3, new THREE.Vector3(pr.position.x, 6.6, 0.6)); }
        for (const pr of pores) pr.material.emissiveIntensity = 0.3 + 0.3 * Math.sin(t * 5);
      }
      leak.tick(dt);
      dm.scale.setScalar(0.32 + (on ? 0.04 * Math.sin(t * 5) : 0));
      if (on) { dacc += dt * 1.2; while (dacc >= 1) { dacc -= 1; dpool.spawn(new THREE.Vector3(5 + Math.random(), macro ? 3 + Math.random() : -2.5 + Math.random(), 1), dm.position.clone(), 1.8); } }
      dpool.tick(dt);
    },
    reset() { dpool.clear(); leak.clear(); n = 4; rel = 0; for (const c of chain) c.wrong = false; colorChain(); },
  };
}

// ---------------- 키트 6: 세균 엽산 합성 경로(설폰아마이드·트리메토프림) ----------------
// 단계 이름은 강의자료 그림(R.P13 p51)을 따른다. 효소·분자 모양은 개념 표현이다.
function folateKit(P) {
  const p = { drugName: '설파메톡사졸', tmp: false, ...P };
  const g = new THREE.Group(); const L = [];
  const Y = 0;
  const X = { start: -6.2, e1: -4.3, dhp: -2.6, e2: -0.9, dhf: 0.8, e3: 2.5, thf: 4.2, out: 6.4 };
  // 경로 뼈대: 효소 3개 + 중간 물질 자리
  const path = part(new THREE.Group(), 0); g.add(path);
  const line = box(X.thf - X.start, 0.06, 0.06, '#9aa4ae'); line.position.set((X.thf + X.start) / 2, Y, 0); path.add(line);
  const enzyme = (x, color) => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.62, 1), mat(color, { emissive: color, ei: 0.15 })); m.position.set(x, Y + 1.05, 0); path.add(m); return m; };
  const E1 = enzyme(X.e1, '#4f9f99'); const E2 = enzyme(X.e2, '#7a8fd6'); const E3 = enzyme(X.e3, '#c9883a');
  const node = (x, color) => { const m = ball(0.32, color); m.position.set(x, Y, 0); path.add(m); return m; };
  node(X.dhp, '#8fbf6a'); node(X.dhf, '#6ab07a'); const thfN = node(X.thf, '#3f9f5a');
  L.push({ text: 'PABA + 프테리딘', at: [X.start, Y - 1.3, 0], phase: 0, key: 'paba' },
    { text: '디히드로프테로산 합성효소', at: [X.e1, Y + 2.0, 0], phase: 0, key: 'e1', cls: 'small' },
    { text: '디히드로프테로산', at: [X.dhp, Y - 0.8, 0], phase: 0, cls: 'small' },
    { text: '디히드로엽산 합성효소', at: [X.e2, Y + 2.9, 0], phase: 0, cls: 'small' },
    { text: '디히드로엽산', at: [X.dhf, Y - 0.8, 0], phase: 0, cls: 'small' },
    { text: '디히드로엽산 환원효소', at: [X.e3, Y + 2.0, 0], phase: 0, key: 'e3', cls: 'small' },
    { text: '테트라히드로엽산(활성형)', at: [X.thf, Y - 1.3, 0], phase: 0, key: 'thf' },
    { text: '글루탐산', at: [X.e2 - 0.4, Y - 2.0, 0], phase: 1, cls: 'small' });
  // 결과물: DNA · RNA · 단백질
  const outs = part(new THREE.Group(), 2); g.add(outs);
  const OUT = [['DNA', 1.4], ['RNA', 0], ['단백질', -1.4]].map(([name, y]) => { const m = box(1.0, 0.8, 0.8, '#d9c7a5', { emissive: '#7fd08a', ei: 0 }); m.position.set(X.out, y, 0); outs.add(m); L.push({ text: name, at: [X.out + 1.2, y, 0], phase: 2, key: name === 'DNA' ? 'out' : undefined }); return m; });
  // 재료 알갱이: PABA(노랑)+프테리딘(파랑)이 합쳐져 경로를 따라 간다
  const N = 14; const toks = [];
  for (let i = 0; i < N; i += 1) { const q = new THREE.Group(); const a = ball(0.2, '#f0c84a'); const b = ball(0.2, '#5a8fe0'); b.position.x = 0.28; q.add(a, b); q.visible = false; g.add(q); toks.push({ q, a, b, on: false, u: 0, k: 0, stop: 0, back: 0, out: 0 }); }
  const glut = pool(g, 10, 0.16, '#d66a6a');
  // 약물: 설폰아마이드는 PABA를 닮았다(구조 유사체) → 첫 효소에 붙는다
  const d1 = part(new THREE.Group(), 3, { only: 'drug' }); const dm1 = ball(0.3, C.drug); dm1.position.set(X.e1 - 0.2, Y + 0.45, 0.4); d1.add(dm1); g.add(d1);
  L.push({ text: `${p.drugName}: PABA를 닮아 첫 효소 자리를 차지`, at: [X.e1 - 0.6, Y + 3.4, 0.6], phase: 3, only: 'drug', cls: 'drug' },
    { text: 'PABA와 프테리딘이 이어지지 못함', at: [X.start, Y - 2.4, 0.6], phase: 4, only: 'drug', cls: 'drug' },
    { text: '활성형 엽산 부족 → DNA·RNA·단백질 합성 감소(정균)', at: [X.out - 1.6, Y - 2.8, 0.6], phase: 4, only: 'drug', cls: 'drug' });
  const d3 = part(new THREE.Group(), 6, { only: 'drug' }); if (p.tmp) { const dm3 = ball(0.3, '#c060a0'); dm3.position.set(X.e3 - 0.2, Y + 0.45, 0.4); d3.add(dm3); g.add(d3); L.push({ text: '트리메토프림: 환원효소를 막음(뒤 단계)', at: [X.e3 + 0.6, Y + 3.4, 0.6], phase: 6, only: 'drug', cls: 'drug' }); }
  const dpool = pool(g, 16, 0.14, C.drug);
  let t = 0; let acc = 0; let seq = 0; let dacc = 0; const res = [];   // 최근 10개 재료의 결과(1 = 끝까지 감)
  const vals = { made: 0, total: 10 };
  const done = (ok) => { res.push(ok ? 1 : 0); if (res.length > 10) res.shift(); vals.made = res.reduce((a, b) => a + b, 0); };
  const focus = { all: () => [E1, thfN], start: () => [E1, E2], e1: () => [E1, d1], e3: () => [E3, d3], thf: () => [E3, thfN, outs], out: () => [thfN, outs], path: () => [E1, thfN] };
  const pts = [X.start, X.e1, X.dhp, X.e2, X.dhf, X.e3, X.thf];   // 경로 위 x
  return {
    group: g, labels: L, focus, vals,
    update(dt, s) {
      t += dt;
      const on = s.drug && s.phase >= 4;
      const tmpOn = on && p.tmp && s.phase >= 6;
      const pass = Math.round(10 * (1 - (s.drug ? s.block : 0)));   // 10개 가운데 지나가는 수
      if (s.phase >= 1) {
        acc += dt * 1.6;
        while (acc >= 1) {
          acc -= 1;
          const tk = toks.find((x) => !x.on); if (!tk) break;
          tk.on = true; tk.u = 0; tk.k = seq; tk.back = 0; tk.out = 0; tk.q.visible = true; tk.b.position.x = 0.28;
          // 첫 효소에서 막히는가(약물), 환원효소에서 막히는가(트리메토프림)
          tk.stop = on && (seq % 10) >= pass ? 1 : tmpOn && (seq % 10) % 2 === 0 ? 5 : 0;
          seq += 1;
        }
      }
      for (const tk of toks) {
        if (!tk.on) continue;
        if (tk.back > 0) { tk.back -= dt; tk.q.position.y -= dt * 1.6; tk.q.position.x -= dt * 0.6; tk.b.position.x = 0.28 + (1 - tk.back) * 0.8; if (tk.back <= 0) { tk.on = false; tk.q.visible = false; } continue; }
        if (tk.out > 0) { tk.out -= dt; const o = OUT[tk.k % 3]; tk.q.position.lerpVectors(new THREE.Vector3(X.thf, Y, 0), o.position, smooth(1 - tk.out)); if (tk.out <= 0) { tk.on = false; tk.q.visible = false; } continue; }
        tk.u += dt * 1.0;
        const seg = Math.min(pts.length - 1, Math.floor(tk.u));
        const f = tk.u - Math.floor(tk.u);
        const x = seg >= pts.length - 1 ? pts[pts.length - 1] : lerp(pts[seg], pts[seg + 1], smooth(f));
        tk.q.position.set(x, Y + 0.05, 0.05);
        // 효소 자리에서 막히면 튕겨 나간다
        if (tk.stop && seg >= tk.stop) { tk.back = 1; done(false); continue; }
        // 첫 효소를 지나면 PABA·프테리딘이 붙는다(한 알처럼)
        tk.b.position.x = seg >= 1 ? 0.16 : 0.28;
        if (seg === 3 && f > 0.4 && f < 0.5 && s.phase >= 1) glut.spawn(new THREE.Vector3(X.e2 - 0.4, Y - 2.0, 0), new THREE.Vector3(X.e2, Y, 0), 0.6);
        if (tk.u >= pts.length - 1) {
          done(true);
          if (s.phase >= 2) tk.out = 1; else { tk.on = false; tk.q.visible = false; }
        }
      }
      glut.tick(dt);
      // 효소 빛: 막히면 꺼진다
      E1.material.emissiveIntensity = on ? 0.02 : 0.15 + 0.12 * Math.sin(t * 4);
      E3.material.emissiveIntensity = tmpOn ? 0.02 : 0.15 + 0.12 * Math.sin(t * 4 + 1);
      E1.material.color.set(on ? '#8a9a98' : '#4f9f99');
      const lvl = vals.made / 10;
      for (const o of OUT) o.material.emissiveIntensity = s.phase >= 2 ? 0.05 + 0.5 * lvl : 0;
      thfN.material.emissive.set('#3f9f5a'); thfN.material.emissiveIntensity = 0.2 + 0.6 * lvl;
      if (s.drug && s.phase >= 3) { dacc += dt * 1.2; while (dacc >= 1) { dacc -= 1; dpool.spawn(new THREE.Vector3(X.e1 - 2 + Math.random() * 2, Y + 3.4, 1), dm1.position.clone(), 1.6); } }
      dpool.tick(dt);
    },
    reset() { for (const tk of toks) { tk.on = false; tk.q.visible = false; } glut.clear(); dpool.clear(); res.length = 0; vals.made = 0; seq = 0; },
  };
}

// ---------------- 키트 7: 세균 DNA 복제와 DNA 선회효소(플루오로퀴놀론) ----------------
// 이중나선·효소 모양은 개념 표현이다. 꼬임(긴장)을 푸는 설명은 강의자료 밖 보충 설명이다.
function dnaKit(P) {
  const p = { drugName: '시프로플록사신', ...P };
  const g = new THREE.Group(); const L = [];
  const NB = 50; const X0 = -6.2; const DX = 0.25;
  const dna = part(new THREE.Group(), 0); g.add(dna);
  const mk = (color) => { const arr = []; for (let i = 0; i < NB; i += 1) { const b = ball(0.12, color); dna.add(b); arr.push(b); } return arr; };
  const sA = mk('#5a8fe0'); const sB = mk('#e0a24a');
  const nw = part(new THREE.Group(), 1); g.add(nw);
  const mk2 = (color) => { const arr = []; for (let i = 0; i < NB; i += 1) { const b = ball(0.12, color); b.visible = false; nw.add(b); arr.push(b); } return arr; };
  const nA = mk2('#9bd06a'); const nB = mk2('#9bd06a');
  L.push({ text: '세균 DNA(이중나선)', at: [6.6, 1.4, 0], phase: 0, key: 'dna' }, { text: '새로 복제된 가닥(초록)', at: [-6.2, 2.6, 0], phase: 1, cls: 'small' });
  // 복제 효소(복제 갈래)
  const fork = part(new THREE.Group(), 1); const pol = new THREE.Mesh(new THREE.IcosahedronGeometry(0.5, 1), mat('#e0913a', { emissive: '#e0913a', ei: 0.2 })); fork.add(pol); g.add(fork);
  L.push({ text: '복제 갈래(DNA를 복사하는 효소)', at: [0, -2.4, 0.6], phase: 1, key: 'fork' });
  // 꼬임(긴장): 복제 갈래 앞에 쌓인다(보충 설명)
  const tens = part(new THREE.Group(), 2); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.08, 10, 30), mat('#f0c84a', { emissive: '#f0c84a', ei: 0.3 })); ring.rotation.y = Math.PI / 2; tens.add(ring); g.add(tens);
  L.push({ text: '앞쪽에 쌓이는 꼬임(보충 설명)', at: [3.2, 2.2, 0.6], phase: 2, cls: 'small' });
  // DNA 선회효소(앞), 국소이성화효소 IV(뒤)
  const gy = part(new THREE.Group(), 3); const gyM = new THREE.Mesh(new THREE.IcosahedronGeometry(0.6, 1), mat('#3f9f6a', { emissive: '#3f9f6a', ei: 0.25 })); gy.add(gyM); g.add(gy);
  const t4 = part(new THREE.Group(), 3); const t4M = new THREE.Mesh(new THREE.IcosahedronGeometry(0.45, 1), mat('#4f7fb0', { emissive: '#4f7fb0', ei: 0.2 })); t4.add(t4M); g.add(t4);
  L.push({ text: 'DNA 선회효소(DNA gyrase)', at: [2.4, -2.0, 0.6], phase: 3, key: 'gyrase' }, { text: '국소이성화효소 IV', at: [-4.0, -2.6, 0.6], phase: 3, cls: 'small' });
  // 약물: 효소에 붙어 효소가 DNA를 자른 채로 멈춘다(끊긴 자리 빨강)
  const dpool = pool(g, 16, 0.14, C.drug);
  const bound = part(new THREE.Group(), 4, { only: 'drug' }); const bm = ball(0.22, C.drug); bm.position.set(0, 0.55, 0.3); bound.add(bm); gy.add(bound);
  const cut = part(new THREE.Group(), 5, { only: 'drug' }); const c1 = ball(0.18, C.gap, { emissive: C.gap, ei: 0.6 }); const c2 = ball(0.18, C.gap, { emissive: C.gap, ei: 0.6 }); cut.add(c1, c2); g.add(cut);
  const frag = pool(g, 30, 0.12, C.gap);
  L.push({ text: `${p.drugName}: 선회효소·국소이성화효소 IV에 붙음`, at: [3.0, 3.4, 0.8], phase: 4, only: 'drug', cls: 'drug' },
    { text: '효소가 멈춰 복제 갈래가 나아가지 못함', at: [-1.0, 3.0, 0.8], phase: 5, only: 'drug', cls: 'drug' },
    { text: 'DNA 복제·세포분열 억제 → 빠른 살균', at: [0, -3.6, 0.8], phase: 6, only: 'drug', cls: 'drug' });
  let t = 0; let f = -5.0; let dacc = 0; let facc = 0; let tension = 0;
  const F0 = -5.0; const F1 = 4.6;
  const vals = { copied: 0 };
  const focus = { all: () => [dna, fork, gy], dna: () => [dna], fork: () => [fork, dna, nw], gyrase: () => [gy, fork, tens], drug: () => [gy, fork, cut] };
  return {
    group: g, labels: L, focus, vals,
    update(dt, s) {
      t += dt;
      const on = s.drug && s.phase >= 5;
      // 복제 갈래: 정상이면 오른쪽으로 나아가고 끝나면 다시 시작한다. 약물이면 멈춘다.
      if (s.phase >= 1 && !on) { f += dt * 1.1; if (f > F1) f = F0; }
      if (s.phase < 1) f = F0;
      vals.copied = Math.round(((f - F0) / (F1 - F0)) * 100);
      // 꼬임: 정상이면 선회효소가 주기적으로 풀어 준다. 약물이면 계속 쌓인다.
      if (s.phase >= 2) { tension += dt * (on ? 0.6 : 0.9); if (!on && s.phase >= 3 && (t % 1.2) < dt * 1.5) tension = 0.1; if (s.phase === 2) tension = Math.min(tension, 1); tension = Math.min(tension, on ? 2.2 : 1.2); }
      for (let i = 0; i < NB; i += 1) {
        const x = X0 + i * DX; const ph = i * 0.55 + (s.phase >= 1 && !on ? t * 0.5 : 0);
        const behind = s.phase >= 1 && x < f - 0.3;
        const split = behind ? Math.min(1, (f - 0.3 - x) / 0.9) : 0;
        const r = 0.36;
        sA[i].position.set(x, r * Math.cos(ph) + split * 1.1, r * Math.sin(ph));
        sB[i].position.set(x, -r * Math.cos(ph) - split * 1.1, -r * Math.sin(ph));
        nA[i].visible = behind; nB[i].visible = behind;
        if (behind) { nA[i].position.set(x, split * 1.1 - r * Math.cos(ph) * 0.9, -r * Math.sin(ph)); nB[i].position.set(x, -split * 1.1 + r * Math.cos(ph) * 0.9, r * Math.sin(ph)); }
      }
      pol.position.set(f, 0, 0.4); pol.rotation.y += dt * (on ? 0 : 2);
      const gx = Math.min(F1 + 1.2, f + 2.0);
      gyM.position.set(gx, 0, 0.5); t4M.position.set(f - 2.6, -1.1, 0.5);
      ring.position.set(f + 1.0, 0, 0); ring.scale.setScalar(0.8 + tension * 0.5);
      ring.material.color.set(on ? C.gap : '#f0c84a'); ring.material.emissive.set(on ? C.gap : '#f0c84a');
      gyM.material.color.set(on ? '#8a9a8e' : '#3f9f6a'); gyM.material.emissiveIntensity = on ? 0.02 : 0.2 + 0.3 * Math.max(0, Math.sin(t * 5.2));
      t4M.material.color.set(on ? '#8a96a4' : '#4f7fb0');
      c1.position.set(gx - 0.15, 0.25, 0.2); c2.position.set(gx + 0.15, -0.25, 0.2);
      if (s.drug && s.phase >= 4) { dacc += dt * 1.4; while (dacc >= 1) { dacc -= 1; dpool.spawn(new THREE.Vector3(gx + 3 + Math.random() * 2, 3 + Math.random(), 1), new THREE.Vector3(gx, 0.55, 0.8), 1.6); } }
      dpool.tick(dt);
      // 끊긴 DNA 조각(6단계, 개념)
      if (on && s.phase >= 6) { facc += dt * 4; while (facc >= 1) { facc -= 1; frag.spawn(new THREE.Vector3(gx, 0, 0.3), new THREE.Vector3(gx + (Math.random() - 0.5) * 4, -3 - Math.random() * 1.5, (Math.random() - 0.5) * 2), 1.4); } }
      frag.tick(dt);
    },
    reset() { dpool.clear(); frag.clear(); tension = 0; },
  };
}

// ---------------- 키트 4: 장기별 반응 비교(무스카린 차단) ----------------
// 각 장기의 움직임은 교육용 표현이다. 크기·속도는 실제 값이 아니다.
function organsKit(P) {
  const p = { ...P };
  const g = new THREE.Group(); const L = [];
  const spots = { heart: [-6, 2.2], eye: [0, 2.2], gland: [6, 2.2], bronchus: [-6, -2.6], gut: [0, -2.6], bladder: [6, -2.6] };
  const pane = (k, text) => { const q = part(new THREE.Group(), 0); q.position.set(spots[k][0], spots[k][1], 0); const back = box(4.6, 4.2, 0.1, '#e9edf0', { opacity: 0.35 }); back.position.z = -1.2; q.add(back); g.add(q); L.push({ text, at: [spots[k][0], spots[k][1] + 2.4, 0], phase: 0, key: k }); return q; };
  const heart = pane('heart', '심장(굴심방결절)'); const hb = ball(1.1, '#c0504d'); heart.add(hb);
  const eye = pane('eye', '눈(동공)'); const iris = new THREE.Mesh(new THREE.RingGeometry(0.5, 1.4, 40), mat('#5a7fa8')); const pupil = new THREE.Mesh(new THREE.CircleGeometry(1, 40), mat('#111111')); pupil.position.z = 0.01; const white = new THREE.Mesh(new THREE.CircleGeometry(1.7, 40), mat('#f4f1ea')); white.position.z = -0.02; eye.add(white, iris, pupil);
  const gland = pane('gland', '침샘·땀샘 등 외분비샘'); const gb = ball(0.9, '#d8a878'); gb.scale.set(1.1, 0.8, 0.8); gland.add(gb); const drops = pool(gland, 20, 0.12, C.water);
  const br = pane('bronchus', '기관지 민무늬근'); const tube = new THREE.Mesh(new THREE.TorusGeometry(1, 0.22, 12, 40), mat('#c98a8a')); br.add(tube); const air = new THREE.Mesh(new THREE.CircleGeometry(1, 40), mat('#f6f2ea', { opacity: 0.6 })); air.position.z = -0.05; br.add(air);
  const gut = pane('gut', '위장관(운동성)'); const segs = []; for (let i = 0; i < 9; i += 1) { const s2 = rod(0.5, 0.42, '#d89a8a'); s2.rotation.z = Math.PI / 2; s2.position.x = -1.7 + i * 0.42; gut.add(s2); segs.push(s2); }
  const bl = pane('bladder', '방광(배뇨근)'); const bm = ball(1.05, '#d9b25a'); bl.add(bm); const urine = ball(0.75, '#f2d77a', { opacity: 0.7 }); bl.add(urine);
  const vals = {};
  let t = 0;
  const focus = { all: () => [heart, eye, gland, br, gut, bl], heart: () => [heart], eye: () => [eye], gland: () => [gland], bronchus: () => [br], gut: () => [gut], bladder: () => [bl] };
  let dacc = 0;
  return {
    group: g, labels: L, focus, vals,
    update(dt, s) {
      t += dt;
      const b = s.block;            // 무스카린 차단 정도
      const hr = 1.0 + 0.45 * b;    // 부교감 영향이 빠져 박동이 빨라진다
      const beat = Math.max(0, Math.sin(t * Math.PI * 2 * 1.1 * hr));
      hb.scale.setScalar(1.1 * (1 - 0.12 * beat));
      const pr = lerp(0.48, 0.95, b); pupil.scale.setScalar(pr); iris.geometry.parameters && null;
      dacc += dt * lerp(4, 0.4, b); while (dacc >= 1) { dacc -= 1; drops.spawn(new THREE.Vector3((Math.random() - 0.5), -0.6, 0.4), new THREE.Vector3((Math.random() - 0.5) * 1.2, -1.8, 0.4), 0.9); } drops.tick(dt);
      const lum = lerp(0.62, 0.82, b); tube.scale.setScalar(lum); air.scale.setScalar(lum * 0.85);
      const amp = lerp(0.35, 0.08, b); segs.forEach((s2, i) => { const w = 1 - amp * Math.max(0, Math.sin(t * 3 - i * 0.7)); s2.scale.set(0.5 * w, 0.42, 0.5 * w); });
      const sq = lerp(0.18, 0.03, b) * Math.max(0, Math.sin(t * 1.3)); bm.scale.set(1.05 * (1 - sq), 1.05 * (1 - sq), 1.05); urine.scale.setScalar(lerp(0.62, 0.92, b));
      vals.heart = hr; vals.pupil = pr; vals.gland = lerp(1, 0.1, b);
    },
    reset() { drops.clear(); },
  };
}

const KITS = { gpcr: gpcrKit, transporter: transporterKit, wall: wallKit, organs: organsKit, ribosome: ribosomeKit, folate: folateKit, dna: dnaKit };

export function createMolecularStage({ scene, camera, container, loader, log = () => {} }) {
  const root = new THREE.Group(); root.name = 'mechanism-stage'; root.position.set(60, 0, 0); root.visible = false; scene.add(root);
  const fill = new THREE.HemisphereLight('#ffffff', '#8a8a96', 1.2); root.add(fill);
  const layer = document.createElement('div'); layer.className = 'ms-labels'; container.appendChild(layer);
  let kit = null; let kitKey = ''; let labels = [];
  let model = null; let modelUrl = '';
  const st = { phase: 0, drug: false, block: 0, rate: 1, force: 1 };

  function clearKit() {
    if (!kit) return;
    root.remove(kit.group);
    kit.group.traverse((o) => { if (o.isMesh && o.geometry !== SPH && o.geometry !== CYL && o.geometry !== BOX) o.geometry.dispose(); if (o.isMesh) o.material.dispose(); });
    for (const l of labels) l.el.remove();
    labels = []; kit = null; kitKey = '';
  }
  function build(kitId, params) {
    const key = `${kitId}:${JSON.stringify(params || {})}`;
    if (kit && kitKey === key) return kit;
    clearKit();
    const make = KITS[kitId];
    if (!make) { log(`기전 무대 키트 없음: ${kitId}`, 'warn'); return null; }
    kit = make(params || {}); kitKey = key;
    root.add(kit.group);
    labels = kit.labels.map((l) => { const el = document.createElement('div'); el.className = `ms-label ${l.cls || ''}`; el.textContent = l.text; layer.appendChild(el); return { ...l, el, v: new THREE.Vector3(...l.at) }; });
    return kit;
  }
  function applyVisibility() {
    if (!kit) return;
    kit.group.traverse((o) => {
      const u = o.userData;
      if (u.phase === undefined) return;
      let on = st.phase >= u.phase;
      if (u.only === 'drug' && !st.drug) on = false;
      o.visible = on;
    });
  }
  // 실제 미생물 모형(세포 수준): 무대 가운데에 따로 둔다
  async function showModel(url) {
    if (modelUrl === url && model) { model.visible = true; return true; }
    if (model) { root.remove(model); model = null; }
    modelUrl = url;
    if (!url) return false;
    const r = await loader.loadUrl(url, url.split('/').pop());
    model = r.root;
    const b = new THREE.Box3().setFromObject(model);
    const sz = b.getSize(new THREE.Vector3()).length() || 1;
    model.scale.setScalar(12 / sz);
    const c = new THREE.Box3().setFromObject(model).getCenter(new THREE.Vector3());
    model.position.sub(c);
    root.add(model);
    return true;
  }
  const api = {
    root,
    get kit() { return kit; },
    get state() { return { ...st, kit: kitKey.split(':')[0] || null, model: model && model.visible ? modelUrl : null }; },
    // spec: { kit, params, phase, focus } 또는 { model: url }
    async show(spec, cond) {
      root.visible = true;
      layer.hidden = false;
      if (spec.model) {
        clearKit();
        const ok = await showModel(spec.model);
        return ok;
      }
      if (model) model.visible = false;
      const k = build(spec.kit, spec.params);
      if (!k) return false;
      api.set(spec.phase || 0, cond);
      return true;
    },
    set(phase, cond) {
      const was = st.drug;
      st.phase = phase;
      st.drug = !!cond.drug;
      st.block = cond.drug ? (cond.block === undefined ? 0.9 : cond.block) : 0;
      st.rate = cond.rate || 1; st.force = cond.force || 1;
      if (kit && was !== st.drug && kit.reset) kit.reset();
      applyVisibility();
    },
    hide() { root.visible = false; layer.hidden = true; },
    // 카메라 초점 상자(세계 좌표)
    box(name) {
      const b = new THREE.Box3();
      if (model && model.visible) return b.setFromObject(model);
      if (!kit) return b;
      const objs = (kit.focus[name] || kit.focus.all)();
      root.updateMatrixWorld(true);
      for (const o of objs) if (o) b.expandByObject(o);
      return b;
    },
    values() { return kit && kit.vals ? { ...kit.vals } : {}; },
    tick(dt) {
      if (!root.visible) return;
      if (kit) kit.update(dt, st);
      // 이름표: 보이는 원소의 이름만
      if (!labels.length) return;
      // 캔버스의 실제 표시 크기 기준(캔버스가 화면보다 크게 잡혀도 이름표가 물체에 붙게)
      const cv = container.querySelector('canvas'); const cr = cv ? cv.getBoundingClientRect() : null; const pr = container.getBoundingClientRect();
      const w = cr ? cr.width : container.clientWidth; const h = cr ? cr.height : container.clientHeight; const ox = cr ? cr.left - pr.left : 0; const oy = cr ? cr.top - pr.top : 0;
      for (const l of labels) {
        const on = st.phase >= l.phase && (l.only !== 'drug' || st.drug) && !(model && model.visible);
        if (!on) { l.el.style.display = 'none'; continue; }
        const v = l.v.clone(); kit.group.localToWorld(v); v.project(camera);
        if (v.z > 1 || Math.abs(v.x) > 1.1 || Math.abs(v.y) > 1.1) { l.el.style.display = 'none'; continue; }
        l.el.style.display = '';
        l.el.style.transform = `translate(-50%, -50%) translate(${ox + ((v.x + 1) / 2) * w}px, ${oy + ((1 - v.y) / 2) * h}px)`;
      }
    },
    dispose() { clearKit(); scene.remove(root); layer.remove(); },
  };
  return api;
}
