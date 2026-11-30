// STEP 05-E Route Explorer: 05-D Route Finder(Python)를 학습자용으로 — 시작·목표·이동 대상 선택, 단계 목록, 재생·일시정지·속도·한 단계씩.
// - 3D 경로(중심선 점)가 있는 구간만 표식이 선을 따라 움직인다. 논리 구간에서는 움직이지 않고 다음 구조로 "건너뛴다"(직선 이동을 꾸미지 않음).
// - 분해 관찰 중에는 재생하지 않는다(구조가 원래 위치가 아니므로).
import * as THREE from 'three';
import { REL_KO, STATUS_KO, GEOM_KO } from '../anatomy/anatomy-network.js';

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const ENTITIES = [['blood', '혈액'], ['air', '공기'], ['O2', '산소'], ['CO2', '이산화탄소'], ['lymph', '림프액'], ['bolus', '소화물'], ['monosaccharide', '포도당'], ['water', '물(여과액)'], ['urine', '소변'],
  ['action potential', '신경 신호'], ['hormone', '호르몬'], ['sperm', '정자'], ['oocyte', '난자']];
const EXAMPLES = [['cv.left_ventricle', 'ana.glomerular_capillary', 'blood', '좌심실 → 사구체 (혈액)'], ['ana.nasal_cavity', 'ana.respiratory_bronchiole', 'air', '코안 → 호흡세기관지 (공기)'],
  ['ana.oral_cavity', 'ana.jejunum', 'bolus', '입안 → 빈창자 (소화물)'], ['ana.retinal_rod_cell', 'ana.cranial_nerve_ii', 'action potential', '막대세포 → 시신경 (신경 신호)'],
  ['ana.glomerular_capillary', 'ana.ureter', 'water', '사구체 → 요관 (여과된 물)']];

export function createRouteExplorer({ E, state, log, banner }) {
  let res = null;
  let names = null;
  let step = -1;
  let playing = false;
  let speed = 1;
  let followCam = true;
  let clock = 0;
  let curve = null;
  let box = null;
  let lit = [];
  const d = new THREE.Vector3();
  const marker = new THREE.Mesh(new THREE.SphereGeometry(0.009, 18, 14), new THREE.MeshBasicMaterial({ color: 0xffd24a, depthTest: false }));
  marker.renderOrder = 1000;
  marker.visible = false;
  E.viewport.scene.add(marker);

  function unlight() { for (const oid of lit) E.materials.setHighlight(oid, 'event', false); lit = []; }
  function pointsOf(e) { return e && e.path_id && E.tracedPaths && !(E.manager.scene && E.manager.scene.motion) ? E.tracedPaths[e.path_id] : null; }

  function render(el) {
    box = el;
    el.innerHTML = `<div class="row"><select class="rx-ex" aria-label="경로 예시"><option value="">예시 경로 고르기…</option>${EXAMPLES.map((x, i) => `<option value="${i}">${esc(x[3])}</option>`).join('')}</select></div>
      <div class="row"><input class="rx-a" list="rx-names" placeholder="시작 구조" aria-label="시작 구조"><button type="button" class="rx-usea">선택 구조</button></div>
      <div class="row"><input class="rx-b" list="rx-names" placeholder="목표 구조" aria-label="목표 구조"><button type="button" class="rx-useb">선택 구조</button>
        <select class="rx-e" aria-label="이동 대상">${ENTITIES.map(([v, k]) => `<option value="${v}">${k}</option>`).join('')}</select></div>
      <div class="row"><button type="button" class="rx-go primary">경로 찾기</button><button type="button" class="rx-clear">지우기</button></div><datalist id="rx-names"></datalist>
      <div class="rx-out" aria-live="polite"></div>
      <p class="note">주황 실선 = 3D 경로(외부 표면 기준 중심선, 내강 검증 아님) · 회색 점선 = 이 화면에 3D 경로 점이 없는 구간(표시선 — 실제 주행 아님) · 보라 ◆ = 미세 장면 전환. 논리 구간은 움직임을 만들지 않고 다음 구조로 건너뜁니다.</p>`;
    const $c = (c) => el.querySelector(c);
    E.network.net.ensureRelations().then((r) => {
      names = r.names;
      el.querySelector('#rx-names').innerHTML = [...new Set(Object.values(names))].slice(0, 4000).map((v) => `<option value="${esc(v)}"></option>`).join('');
    }).catch(() => {});
    const set = (c, id) => { $c(c).value = (names && names[id]) || id; $c(c).dataset.id = id; };
    for (const c of ['.rx-a', '.rx-b']) $c(c).addEventListener('input', (ev) => { delete ev.target.dataset.id; });
    $c('.rx-usea').addEventListener('click', () => E.manager.selected && set('.rx-a', E.manager.selected));
    $c('.rx-useb').addEventListener('click', () => E.manager.selected && set('.rx-b', E.manager.selected));
    $c('.rx-ex').addEventListener('change', (ev) => { const x = EXAMPLES[ev.target.value]; if (!x) return; set('.rx-a', x[0]); set('.rx-b', x[1]); $c('.rx-e').value = x[2]; });
    const idOf = (i) => { if (i.dataset.id) return i.dataset.id; const t = i.value.trim(); const hit = names && Object.entries(names).find(([, v]) => v === t); return hit ? hit[0] : t; };
    $c('.rx-go').addEventListener('click', () => find(idOf($c('.rx-a')), idOf($c('.rx-b')), $c('.rx-e').value));
    $c('.rx-clear').addEventListener('click', () => { stop(); E.network.clearOverlay(); res = null; $c('.rx-out').innerHTML = ''; });
    if (res) show();
  }

  async function find(a, b, entity) {
    stop();
    if (!a || !b) { if (box) box.querySelector('.rx-out').innerHTML = '<p class="net-fail">시작과 목표 구조를 정하세요.</p>'; return null; }
    const tmp = document.createElement('div');
    if (box) box.querySelector('.rx-out').innerHTML = '<p class="muted">찾는 중… (처음에는 Python을 준비하느라 시간이 걸립니다)</p>';
    const r = await E.network.runRoute(a, b, entity, tmp);
    if (!r) { if (box && tmp.querySelector('.net-fail')) box.querySelector('.rx-out').innerHTML = tmp.innerHTML; return null; }
    res = r.ok ? r : null;
    state.view.network = r.ok ? { a, b, entity } : null;
    if (!r.ok) { if (box) box.querySelector('.rx-out').innerHTML = tmp.innerHTML; return r; }
    show();
    return r;
  }

  function show() {
    if (!box) return;
    const out = box.querySelector('.rx-out');
    const n3 = res.edges.filter((e) => e.path_id).length;
    out.innerHTML = `<p><b>${res.edges.length}단계</b> · 3D 경로 ${n3}구간 · 논리 ${res.edges.length - n3}구간 · 검증(가장 약한 구간): ${esc(res.overall_verification)}</p>
      <div class="row"><button type="button" class="rx-prev" aria-label="이전 단계">⏮</button><button type="button" class="rx-play primary">▶ 재생</button><button type="button" class="rx-next" aria-label="다음 단계">⏭</button><button type="button" class="rx-reset">처음으로</button>
      <label class="chk"><input type="checkbox" class="rx-follow" ${followCam ? 'checked' : ''}> 카메라 따라가기</label> <label>속도 <select class="rx-speed">${[0.5, 1, 2].map((v) => `<option value="${v}" ${v === speed ? 'selected' : ''}>${v}×</option>`).join('')}</select></label></div>
      <p class="rx-now" aria-live="polite"></p>
      <ol class="route-steps">${res.nodes.map((nid, i) => { const e = i ? res.edges[i - 1] : null; return `<li data-i="${i}" class="${e && !e.path_id ? 'logical' : ''}">${e ? `<span class="muted">${esc(REL_KO[e.relationship] || e.relationship)}</span> ` : ''}${esc(res.names[i])}${e ? ` <span class="net-st st-${esc(e.verification)}">${esc(STATUS_KO[e.verification] || e.verification)}</span> <span class="net-geo">${esc(GEOM_KO[e.geometry] || e.geometry)}</span>${e.scale_transition ? ' ◆' : ''}` : ''}</li>`; }).join('')}</ol>`;
    const q = (c) => out.querySelector(c);
    q('.rx-prev').addEventListener('click', () => { pause(); go(Math.max(0, step - 1)); });
    q('.rx-next').addEventListener('click', () => { pause(); go(Math.min(res.nodes.length - 1, step + 1)); });
    q('.rx-play').addEventListener('click', () => (playing ? pause() : play()));
    q('.rx-reset').addEventListener('click', () => { pause(); go(0); });
    q('.rx-follow').addEventListener('change', (ev) => { followCam = ev.target.checked; });
    q('.rx-speed').addEventListener('change', (ev) => { speed = Number(ev.target.value); });
    out.querySelectorAll('li[data-i]').forEach((li) => li.addEventListener('click', () => { pause(); go(Number(li.dataset.i)); }));
    if (step >= 0) go(step);
  }

  function go(i) {
    if (!res || !res.nodes[i]) return;
    step = i;
    clock = 0;
    unlight();
    const nid = res.nodes[i];
    const e = i ? res.edges[i - 1] : null;
    const pts = pointsOf(e);
    curve = pts && pts.length > 1 ? new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))) : null;
    marker.visible = !!curve;
    if (curve) marker.position.copy(curve.getPointAt(0));
    if (E.anatomy.has(nid)) {
      for (const oid of E.anatomy.objectIdsOf(nid)) { E.materials.setHighlight(oid, 'event', true); lit.push(oid); }
      const ls = E.manager.layersOf(nid);
      // 대체 표면(겹침)에만 있는 구조는 그 레이어를 켜지 않고 위치만 보여 준다
      if (ls.length && ls.every((l) => l === 'alternates')) { const b = E.anatomy.worldBox(nid); if (!b.isEmpty()) E.camera.focusBox(b); } else E.manager.focus(nid);
    }
    if (!box) return;
    const now = box.querySelector('.rx-now');
    if (now) now.textContent = `${i + 1}/${res.nodes.length} ${res.names[i]} — ${!e ? '시작' : curve ? '3D 경로를 따라 이동' : e.path_id ? '3D 경로는 심혈관 장면에 있음(이 화면에서는 점선 표시)' : '논리 구간: 이 화면에 3D 경로 없음'}${E.anatomy.has(nid) ? '' : ' · 이 장면에 모델 없음'}`;
    box.querySelectorAll('.route-steps li').forEach((li) => li.classList.toggle('cur', Number(li.dataset.i) === i));
    const cur = box.querySelector('.route-steps li.cur');
    if (cur) cur.scrollIntoView({ block: 'nearest' });
  }
  function play() {
    if (!res) return;
    if (E.exploded && E.exploded.isActive) { banner('분해 관찰 중에는 재생할 수 없습니다 — 원래 위치로 복원하세요.', 3000); return; }
    playing = true;
    if (step < 0 || step >= res.nodes.length - 1) go(0);
    label();
  }
  function pause() { playing = false; label(); }
  function label() { const b = box && box.querySelector('.rx-play'); if (b) b.textContent = playing ? '⏸ 일시정지' : '▶ 재생'; }
  function stop() { playing = false; step = -1; curve = null; marker.visible = false; unlight(); label(); }

  // 기존 렌더링 루프에서 호출
  function tick(dt) {
    if (!playing || !res) return;
    if (E.exploded && E.exploded.isActive) { pause(); return; }
    clock += Math.min(dt, 0.25) * speed;
    const dur = curve ? 3 : 1.8;
    if (curve) {
      marker.position.copy(curve.getPointAt(Math.min(1, clock / dur)));
      // 경로 안내 카메라: 표식과 같은 만큼 부드럽게 옮긴다(방향은 사용자가 정한 그대로, 조작하면 그 시점 유지)
      if (followCam && !E.camera.animating) { const c = E.viewport.controls; d.copy(marker.position).sub(c.target).multiplyScalar(Math.min(1, dt * 3)); c.target.add(d); E.viewport.camera.position.add(d); }
    }
    if (clock >= dur) {
      if (step >= res.nodes.length - 1) { pause(); log('경로 재생 끝'); return; }
      go(step + 1);
    }
  }
  return { render, find, play, pause, go, stop, tick, get playing() { return playing; }, get step() { return step; }, get result() { return res; }, get marker() { return marker; } };
}
