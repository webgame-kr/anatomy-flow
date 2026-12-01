// 실제 전신 연출 (STEP 06-C): 이동 경로가 없는 기전(혈압 조절 등)을 전신 좌표의 실제 장기·신경·혈관에서 보여 준다.
// - Camera Director의 한 방식(kind: 'body')이다. 콘텐츠마다 코드를 쓰지 않고 content/cinema/lessons.json의 nodes.<id>.shots만 읽는다.
//   shot = { ids: [PRIMARY], with: [SECONDARY], preset: 'organ'|'vascular'|'body'|'inside', pad, hold, place, note, detail: 상세 모형, detail_focus, dir: 'front'|'side'|'back' }
// - 상세 모형(fu.*)과 세동맥 개념 모형은 장기 안의 실제 위치가 아니다. 막 뒤에서 바꾸고 화면에 적는다.
// - 보이기 세기만 바꾼다(생리 상태·정답과 무관). 기다림은 모두 취소·상한이 있다.

import * as THREE from 'three';

const DIR = { front: new THREE.Vector3(0.12, 0.04, 1).normalize(), side: new THREE.Vector3(0.42, 0.16, 1).normalize(), back: new THREE.Vector3(-0.35, 0.1, -1).normalize(), left: new THREE.Vector3(1, 0.06, 0.35).normalize() };
// 무대(등록되지 않은 배경) 세기 [고스트, 실체]
const STAGE = {
  body: { skin: [0.9, 0], skeleton: [0.42, 0], '*organ': [0.2, 0] },
  vascular: { skin: [0.5, 0], skeleton: [0.14, 0], '*organ': [0.1, 0] },
  organ: { skin: [0.13, 0], skeleton: [0.12, 0], '*organ': [0.1, 0] },
  inside: { skin: [0.03, 0], skeleton: [0.03, 0], '*organ': [0.03, 0] },
};
// 등록된 구조의 역할별 세기 (PRIMARY, SECONDARY, 혈관, 신경, 나머지 장기)
const ROLE = { body: [1, 1, 0.9, 0.5, 0.9], vascular: [1, 0.9, 0.95, 0.12, 0.16], organ: [1, 0.8, 0.11, 0.1, 0.07], inside: [1, 0.85, 0.16, 0.04, 0.04] };
const BULKY = /lung|liver/i;      // 앞을 크게 가리는 구조(OCCLUDING): 대상이 아닐 때는 윤곽만 남긴다

export function createBodyShots({ engine, stage, h }) {
  const { registry } = engine;
  let cfgOf = () => ({});
  let L = null;
  let def = null;
  let inDetail = null;
  let labelIds = [];
  let seq = 0;
  const started = { on: false };

  function load(lessonCfg, getCfg) {
    L = lessonCfg; cfgOf = getCfg;
    def = engine.sceneInfo ? engine.sceneInfo.def : null;
    inDetail = null; labelIds = []; started.on = false;
    showDetail(null);
  }
  const detailAssets = () => new Map(Object.entries((def && def.body_details) || {}).map(([m, d]) => [m, d.asset_id]));
  const isDetail = (oid) => { const a = String(oid).split('/')[0]; return [...detailAssets().values()].includes(a) || a.startsWith('micro-'); };
  const idsOf = (sid) => (engine.anatomy.has(sid) ? engine.anatomy.objectIdsOf(sid) : []);

  // ---------- 가시성 ----------
  // 몸(전신 좌표) ↔ 상세 모형: 자산 뿌리 단위로만 켜고 끈다
  function showDetail(m) {
    inDetail = m;
    const det = detailAssets();
    for (const a of (def && def.assets) || []) {
      if (!registry.has(a.asset_id)) continue;
      const own = [...det.entries()].find(([, id]) => id === a.asset_id);
      registry.get(a.asset_id).object3D.visible = own ? own[0] === m : !m;
    }
    if (engine.anim && engine.anim.builder) for (const g of ['detail.arteriole']) { try { engine.anim.builder.setVisible(g, m === g); } catch (err) { /* 이 장면에 없는 묶음 */ } }
    if (m) stage.show(false);
    if (engine.refreshQuality && engine.particles) engine.particles.setVisible && engine.particles.setVisible(!m);
  }
  function weights(shot) {
    // 아주 작은 대상(뇌하수체 등)은 겹겹의 뼈·장기가 앞을 가린다(OCCLUDING): 배경을 더 걷는다
    const tight = isTight(shot);
    const p = tight ? [1, 0.7, 0.1, 0.06, 0.02] : ROLE[shot.preset] || ROLE.organ;
    const prim = new Set((shot.ids || []).flatMap(idsOf));
    const sec = new Set((shot.with || []).flatMap(idsOf));
    const w = new Map();
    for (const s of engine.anatomy.list()) {
      const g = s.anatomical_group;
      for (const id of idsOf(s.anatomical_id)) {
        if (isDetail(id) || g === 'bp_hidden') continue;
        if (prim.has(id)) { w.set(id, 1); continue; }
        if (sec.has(id)) { w.set(id, Math.max(w.get(id) || 0, p[1])); continue; }
        if (w.has(id)) continue;
        const v = /^(bp_artery|bp_vein|arteries|veins|arteries_branch|veins_branch)$/.test(g) || /aorta|vena|pulmonary|vein|arter/i.test(id) ? p[2] : g === 'bp_nerve' ? p[3] : BULKY.test(s.anatomical_id) && shot.preset !== 'body' ? Math.min(p[4], 0.03) : p[4];
        w.set(id, v);
      }
    }
    h.fadeObjects(w);
  }
  function isTight(shot) { if (shot.preset !== 'organ' || shot.detail) return false; const b = boxOf(shot.ids); return !b.isEmpty() && Math.max(...b.getSize(new THREE.Vector3()).toArray()) < 0.06; }
  function stageLevels(preset, tight = false) {
    const out = tight ? { skin: [0.1, 0], skeleton: [0.035, 0], '*organ': [0.04, 0] } : { ...(STAGE[preset] || STAGE.organ) };
    for (const k of (def && def.body_owned) || []) out[k] = [0, 0];
    stage.setLevels(out);
  }
  function boxOf(ids) {
    const b = new THREE.Box3();
    for (const i of ids || []) if (engine.anatomy.has(i)) { const x = engine.anatomy.worldBox(i); if (!x.isEmpty()) b.union(x); }
    return b;
  }
  const grow = h.grow;
  function shotBox(shot) {
    let b = boxOf(shot.ids);
    if (b.isEmpty()) b = stage.bodyBox() || b;
    // 길게 뻗은 구조(신경·대동맥)는 볼 높이만 잘라 쓴다(모형은 그대로)
    else if (shot.y) { b = b.clone(); b.min.y = Math.max(b.min.y, shot.y[0]); b.max.y = Math.min(b.max.y, shot.y[1]); if (b.max.y <= b.min.y) b = boxOf(shot.ids); }
    if (shot.preset === 'body') { const bb = stage.bodyBox(); if (bb) b = bb; }
    return b;
  }
  const padOf = (shot) => shot.pad || (shot.preset === 'body' ? 0.86 : shot.preset === 'vascular' ? 1.15 : 1.9);
  const dirOf = (shot) => DIR[shot.dir] || DIR.side;

  // ---------- 한 장면 ----------
  async function play(shot, t, { duration = 1250, instant = false } = {}) {
    if (!shot || !h.alive(t)) return false;
    if (shot.detail) { if (inDetail === shot.detail && engine.scale && !instant) { labelIds = shot.detail_focus ? [].concat(shot.detail_focus) : []; h.crumb(['전신', ...(shot.place && h.canName() ? [].concat(shot.place) : []), shot.detail.startsWith('detail.') ? '개념 모형' : '상세 모형'], shot.note || '장기 안의 실제 위치에 놓인 것이 아닙니다.'); h.emit('labels', {}); return h.alive(t); } return playDetail(shot, t, instant); }
    const from = inDetail;
    const enter = () => { showDetail(null); stage.show(true); stageLevels(shot.preset, isTight(shot)); weights(shot); };
    labelIds = shot.labels || shot.ids || [];
    if (from) {
      await h.dip(() => {
        if (!h.alive(t)) return;
        enter();
        stage.snapTo();
        const b = shotBox(shot);
        if (h.canDrive() && !b.isEmpty()) engine.camera.flyToBox(grow(b, padOf(shot) * 0.9), { direction: dirOf(shot), duration: 0 });
      }, 220);
    } else enter();
    if (!h.alive(t)) return false;
    h.setMode(shot.preset === 'body' ? 'BODY_OVERVIEW' : shot.preset === 'vascular' ? 'MECHANISM_OVERVIEW' : shot.preset === 'inside' ? 'INTERNAL_VIEW' : 'ORGAN_FOCUS');
    h.crumb(['전신', ...(shot.place && h.canName() ? [].concat(shot.place) : [])], shot.note || '');
    h.emit('labels', {});
    const b = shotBox(shot);
    if (!b.isEmpty()) await h.fly(grow(b, padOf(shot)), { duration: instant ? 0 : duration, dir: dirOf(shot), arc: 0.18, t });
    return h.alive(t);
  }
  async function playDetail(shot, t, instant) {
    const m = shot.detail;
    const concept = m.startsWith('detail.');
    const aid = detailAssets().get(m);
    if (!concept && (!aid || !registry.has(aid))) return false;
    h.setMode('MULTISCALE_TRANSITION');
    const focus = () => {
      const all = concept ? engine.anim.builder.bounds(m) : new THREE.Box3().setFromObject(registry.get(aid).object3D);
      if (!all || all.isEmpty()) return null;
      const want = shot.detail_focus ? boxOf([].concat(shot.detail_focus)) : new THREE.Box3();
      const size = all.getSize(new THREE.Vector3());
      if (want.isEmpty()) return all;
      const r = Math.max(want.getSize(new THREE.Vector3()).length() * 1.2, size.length() * 0.34);
      return new THREE.Box3().setFromCenterAndSize(want.getCenter(new THREE.Vector3()), new THREE.Vector3(r, r, r).multiplyScalar(0.62));
    };
    await h.dip(() => {
      if (!h.alive(t)) return;
      showDetail(m);
      if (engine.pulse) engine.pulse.cancelAll();
      labelIds = shot.detail_focus ? [].concat(shot.detail_focus) : [];
      const b = focus();
      if (b && h.canDrive()) engine.camera.flyToBox(grow(b, 0.72), { direction: new THREE.Vector3(0.22, 0.2, 1).normalize(), duration: 0 });
    }, 240);
    if (!h.alive(t)) return false;
    h.crumb(['전신', ...(shot.place && h.canName() ? [].concat(shot.place) : []), concept ? '개념 모형' : '상세 모형'], shot.note || '장기 안의 실제 위치에 놓인 것이 아닙니다.');
    h.emit('labels', {});
    const b = focus();
    if (b) await h.fly(grow(b, 1.05), { duration: instant ? 0 : 1000, dir: new THREE.Vector3(0.22, 0.2, 1).normalize(), t });
    if (shot.detail_focus && engine.flashStructure) for (const i of [].concat(shot.detail_focus)) engine.flashStructure(i);
    return h.alive(t);
  }
  const shotsOf = (node) => { const c = cfgOf(node); return c.shots && c.shots.length ? c.shots : [{ ids: node && node.anatomical_id ? [node.anatomical_id] : L.start_ids, preset: 'organ' }]; };

  return {
    load,
    get labelIds() { return labelIds; },
    get detail() { return inDetail; },
    // 전신 → 처음 볼 장기
    async intro(node, t, full) {
      seq += 1;
      h.setActors(!!L.show_actors);
      showDetail(null);
      stage.show(true);
      stage.setRate(full ? 3.2 : 9);
      const body = { ids: [], preset: 'body' };
      stageLevels('body'); weights(body); stage.snapTo();
      labelIds = [];
      h.setMode('BODY_OVERVIEW');
      h.crumb(['전신'], '');
      const bb = stage.bodyBox();
      if (bb && h.canDrive()) engine.camera.flyToBox(bb, { direction: DIR.front, duration: 0, pad: 0.84 });
      if (full) { await h.sleep(1500); if (!h.alive(t)) return false; }
      h.setMode('REGION_APPROACH');
      const first = L.start_shot || { ids: L.start_ids, preset: 'organ', place: L.start_place };
      // 시작 장소 이름은 길 안내 정책(canName)을 따른다
      const ok = await play(first, t, { duration: 1900 });
      stage.setRate(3.2);
      return ok;
    },
    // 정답 뒤: 이 단계의 첫 장면으로 간다(신호·상태 변화는 그다음에 보인다)
    async beforeMove(node, t) {
      seq += 1;
      h.setActors(!!L.show_actors);
      const s = shotsOf(node)[0];
      if (s.ids && s.ids[0] && engine.flashStructure) engine.flashStructure(s.ids[0]);
      return play(s, t, { duration: 1100 });
    },
    // 도착: 나머지 장면을 이어서 보여 준다(입력을 막지 않는다)
    async arrived(node, t) {
      const list = shotsOf(node);
      const my = (seq += 1);
      const rest = list.slice(1);
      if (!rest.length) return true;
      for (let i = 0; i < rest.length; i += 1) {
        await h.sleep(h.reduced() ? 300 : (list[i].hold || 1100));
        if (!h.alive(t) || my !== seq) return false;
        if (h.study() && i < rest.length - 1) continue;        // 빠른 학습: 마지막 장면만
        await play(rest[i], t, { duration: 1200 });
      }
      return true;
    },
    // 질문 장면: 기전이면 작용 위치(적힌 단서 장면 또는 이 단계의 첫 장면), 다음 구조면 지금 자리와 함께
    async ask(cands, current, t, { type, showTarget, shot }) {
      seq += 1;
      h.setActors(!!L.show_actors);
      stage.show(true);
      const firsts = cands.map((n) => shotsOf(n)[0]).filter(Boolean);
      const cur = current ? shotsOf(current)[0] : null;
      const strip = (s) => ({ ...s, note: '' });        // 도착 설명은 정답 뒤에만
      if (!showTarget) return play(strip(cur && cur.ids ? { ...cur, pad: padOf(cur) * 1.25 } : { ids: L.start_ids, preset: 'organ', place: L.start_place }), t, { duration: 1000 });
      if (shot) return play(strip(shot), t, { duration: 1000 });
      const ids = [...new Set(firsts.flatMap((s) => s.ids || []))];
      if (type === 'next' && cur && cur.ids) return play({ ids: [...new Set([...cur.ids, ...ids])], with: firsts.flatMap((s) => s.with || []), preset: 'organ', place: cur.place, pad: 1.35, dir: firsts[0] && firsts[0].dir, y: firsts[0] && firsts[0].y, labels: cur.ids }, t, { duration: 1000 });
      const s0 = firsts[0];
      if (!s0) return false;
      return play(cands.length > 1 ? { ids, with: cur && cur.ids ? cur.ids : [], preset: 'vascular', place: '', pad: 1.1 } : strip(s0), t, { duration: 1000 });
    },
    async restored(node, t) { seq += 1; h.setActors(!!L.show_actors); const l = shotsOf(node); return play(l[l.length - 1], t, { instant: true }); },
    async lookAt(sid, t) { seq += 1; return play({ ids: [sid], preset: 'organ', place: '' }, t, { duration: 1200 }); },
    positionOf(node) {
      const s = node && shotsOf(node).find((x) => x.ids && x.ids.length && x.preset !== 'body');
      const b = s ? boxOf(s.ids) : null;
      return b && !b.isEmpty() ? b.getCenter(new THREE.Vector3()) : null;
    },
    async outro(t) {
      seq += 1;
      const shot = { ids: [], preset: 'vascular', pad: 1 };
      const bb = stage.bodyBox();
      const run = () => { showDetail(null); stage.show(true); stageLevels('vascular'); weights({ ids: L.summary_ids || [], preset: 'vascular' }); };
      if (inDetail) await h.dip(() => { run(); stage.snapTo(); }, 240); else run();
      if (!h.alive(t) || !bb) return false;
      labelIds = [];
      h.setMode('RETURN_TO_BODY');
      h.crumb(['전신'], '');
      h.emit('body', { on: true });
      await h.fly(bb, { duration: 2200, pad: 0.86, t, dir: DIR.front });
      h.setMode('BODY_OVERVIEW');
      return !!shot;
    },
    clear() { seq += 1; showDetail(null); labelIds = []; },
  };
}
