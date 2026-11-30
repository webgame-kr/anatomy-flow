// STEP 05-D Explorer 정보 패널의 "연결 관계" 구역 + Route Finder 양식
// - 선택한 구조와 직접 이어진 관계만 보여 준다(기본 화면에 모든 연결선을 그리지 않음).
// - 경로를 찾으면 그 경로만 3D 위에 그린다. 실선 = 기존 3D 경로가 있는 구간, 점선 = 논리 연결, ◆ = 독립 미세 장면 전환 지점.
// - 검증 상태(교재·강의 대조 / DB 출처 / 근거 부족)와 기하 상태를 글로도 적는다(색만으로 구분하지 않음).
import { createAnatomyNetwork, drawRoute, disposeOverlay, GROUPS, REL_KO, STATUS_KO, GEOM_KO } from './anatomy-network.js';

const ENTITIES = [['blood', '혈액'], ['air', '공기'], ['O2', '산소(O₂)'], ['CO2', '이산화탄소(CO₂)'], ['bolus', '음식덩이'], ['monosaccharide', '단당류(포도당)'], ['chylomicron', '지질(암죽미립)'],
  ['water', '물(여과)'], ['urine', '소변'], ['lymph', '림프'], ['action potential', '신경 신호'], ['hormone', '호르몬'], ['sperm', '정자'], ['oocyte', '난자']];
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export function createNetworkPanel({ E, select }) {
  const net = createAnatomyNetwork({ client: E.client });
  let overlay = null;
  let lastRoute = null;

  let retried = false;
  async function waitPython(ms = 120000) {
    const t0 = performance.now();
    while (E.client.state !== 'ready') {
      // 엔진 시작이 한 번 실패했으면(네트워크 등) 한 번만 다시 시작한다
      if (E.client.state === 'error' && !retried) { retried = true; await E.client.start().catch(() => {}); continue; }
      if (E.client.state === 'error' || performance.now() - t0 > ms) throw new Error(`Python 엔진을 쓸 수 없습니다(${E.client.state})`);
      await new Promise((r) => setTimeout(r, 200));
    }
  }
  function centerOf(nid) {
    const s = E.anatomy.get(nid);
    if (!s || !s.box) return null;
    const [a, b] = s.box;
    return new E.THREE.Vector3((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2);
  }
  function clearOverlay() {
    disposeOverlay(E.viewport.scene, overlay);
    overlay = null;
  }
  async function render(box, id) {
    const sec = document.createElement('details');
    sec.className = 'net-panel';
    sec.open = new URLSearchParams(location.search).has('relations');
    sec.innerHTML = '<summary>연결 관계 (해부 연결망)</summary><div class="net-body muted">불러오는 중…</div>';
    box.appendChild(sec);
    const body = sec.querySelector('.net-body');
    const fill = async () => {
      if (body.dataset.filled) return;
      body.dataset.filled = '1';
      const rel = (await net.relationsOf(id)).filter((r) => !r[9]);
      const names = (await net.ensureRelations()).names;
      let html = '';
      for (const g of GROUPS) {
        const rows = rel.filter((r) => g.rels.includes(r[0]) && (g.dir === 'any' || r[3] === g.dir));
        if (!rows.length) continue;
        html += `<div class="net-group"><b>${esc(g.ko)}</b> <span class="muted">${rows.length}</span> ${rows.some((r) => E.anatomy.has(r[1])) ? `<button type="button" class="net-hl" aria-pressed="false" data-ids="${esc(rows.map((r) => r[1]).filter((x) => E.anatomy.has(x)).join(' '))}">3D 강조</button>` : ''}<ul>`
          + rows.slice(0, 12).map((r) => `<li><a href="#" data-id="${esc(r[1])}">${esc(r[2])}</a> <span class="net-rel">${esc(REL_KO[r[0]] || r[0])}${r[10] ? ' · ' + esc(r[10]) : ''}</span>`
            + ` <span class="net-st st-${esc(r[4])}">${esc(STATUS_KO[r[4]] || r[4])}</span>${r[6] ? ' <span class="net-geo">3D 경로</span>' : ''}</li>`).join('')
          + (rows.length > 12 ? `<li class="muted">… ${rows.length - 12}개 더</li>` : '') + '</ul></div>';
      }
      if (!html) html = '<p class="muted">등록된 연결 관계가 없습니다(연결망에 없는 구조이거나 관계 근거가 아직 없음).</p>';
      const options = Object.entries(names).slice(0, 4000).map(([k, v]) => `<option value="${esc(v)}" data-id="${esc(k)}"></option>`).join('');
      html += `<div class="net-route"><b>경로 찾기</b> <span class="muted">(Python Route Finder)</span>
        <div class="net-form"><input id="net-target" list="net-targets" placeholder="목표 구조 (예: 사구체 모세혈관)"><datalist id="net-targets">${options}</datalist>
        <select id="net-entity">${ENTITIES.map(([v, k]) => `<option value="${v}">${k}</option>`).join('')}</select>
        <button id="net-go">찾기</button> <button id="net-clear">선 지우기</button></div>
        <div id="net-result" class="net-result"></div>
        <p class="note">주황 실선 = 기존 3D 경로가 있는 구간 · 회색 점선 = 논리 연결(3D 경로 없음) · 보라 ◆ = 독립 미세 장면 전환. 선은 구조 중심을 잇는 표시선이며 실제 내강 경로가 아니다. 최단 경로가 정상 생리 경로라는 뜻은 아니다.</p></div>`;
      body.innerHTML = html;
      body.classList.remove('muted');
      body.querySelectorAll('a[data-id]').forEach((a) => a.addEventListener('click', (ev) => { ev.preventDefault(); if (E.anatomy.get(a.dataset.id)) select(a.dataset.id); }));
      // STEP 05-E: 관계 종류별로 이 장면에 있는 구조만 강조(선택 구조의 관계만, 전신에 선을 그리지 않음)
      body.querySelectorAll('.net-hl').forEach((b) => b.addEventListener('click', async () => {
        const on = b.getAttribute('aria-pressed') !== 'true';
        b.setAttribute('aria-pressed', String(on));
        for (const x of b.dataset.ids.split(' ')) {
          const s = E.anatomy.get(x);
          if (on && s && !E.anatomy.objectIdsOf(x).length) for (const a of s.asset_ids) await E.manager.ensureAsset(a);
          const ls = E.manager.layersOf(x);
          if (on && ls.length && !ls.some((l) => E.manager.layerState(l).visible)) await E.manager.setLayerVisible(ls[0], true);
          for (const oid of E.anatomy.objectIdsOf(x)) E.materials.setHighlight(oid, 'event', on);
        }
      }));
      const idOfName = (txt) => { const hit = Object.entries(names).find(([, v]) => v === txt); return hit ? hit[0] : txt; };
      body.querySelector('#net-go').addEventListener('click', () => runRoute(id, idOfName(body.querySelector('#net-target').value.trim()), body.querySelector('#net-entity').value, body.querySelector('#net-result')));
      body.querySelector('#net-clear').addEventListener('click', clearOverlay);
    };
    sec.addEventListener('toggle', () => { if (sec.open) fill(); });
    if (sec.open) await fill();
    return sec;
  }
  async function runRoute(source, target, entity, out) {
    out.innerHTML = '<p class="muted">탐색 중…</p>';
    try {
      await waitPython();
      const g = await net.ensureGraph();
      const res = await net.route(source, target, { entity });
      if (res.stale) return null;
      lastRoute = res;
      clearOverlay();
      if (!res.ok) {
        out.innerHTML = `<p class="net-fail">경로 없음 — ${esc(res.message)}</p><ul>${(res.reasons || []).slice(1, 5).map((r) => `<li class="muted">${esc(r)}</li>`).join('')}</ul><p class="muted">연결을 임의로 만들지 않았습니다.</p>`;
        return res;
      }
      if (!E.tracedPaths) {
        try { const t = await (await fetch('content/anatomy/connectivity/paths/traced-atlas.json')).json(); E.tracedPaths = Object.fromEntries(t.paths.map((p) => [p.path_id, p.scene_points])); } catch (_) { E.tracedPaths = {}; }
      }
      const d = drawRoute(E.viewport.scene, res, centerOf, { pathPoints: (pid) => (E.manager.scene.motion ? null : E.tracedPaths[pid]) });
      overlay = d.group;
      out.innerHTML = `<p><b>${res.edges.length}단계</b> · 검증 수준(가장 약한 구간): ${esc(res.overall_verification)} · 탐색 ${res.ms} ms${res.cached ? '(캐시)' : ''}</p>`
        + `<ol class="net-steps">${res.edges.map((e) => `<li>${esc(e.source_name)} <b>${esc(REL_KO[e.relationship] || e.relationship)}</b> ${esc(e.target_name)} <span class="net-st st-${esc(e.verification)}">${esc(STATUS_KO[e.verification] || e.verification)}</span> <span class="net-geo">${esc(GEOM_KO[e.geometry] || e.geometry)}</span>${e.gate_id ? ` <span class="net-gate">Gate ${esc(e.gate_id.replace('gate.', ''))}</span>` : ''}${e.scale_transition ? ' <span class="net-scene">◆ 미세 장면</span>' : ''}</li>`).join('')}</ol>`
        + `<p class="muted">3D 경로 ${res.paths_3d.length}개(${esc(res.paths_3d.join(', ') || '없음')}) · 3D 경로 없는 구간 ${res.edges_without_3d_path.length} · 이 화면에 모델이 없어 그리지 못한 구조 ${d.skipped.length}개 · 연결망 ${g.edges}개 간선</p>`;
      return res;
    } catch (err) {
      out.innerHTML = `<p class="net-fail">${esc(err.message || err)}</p>`;
      return null;
    }
  }
  return { render, runRoute, clearOverlay, net, get lastRoute() { return lastRoute; } };
}
