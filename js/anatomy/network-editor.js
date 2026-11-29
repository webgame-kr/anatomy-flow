// STEP 05-D 경량 해부 연결망 편집기 (개발자용). 교재 연결망 하나를 노드 그래프로 보여 주고 편집·검증·경로 시험을 한다.
// - 데이터: content/anatomy/connectivity/networks/*.json의 교재(curated) 연결망. 편집 결과는 JSON으로 내보낸다(저장소 원본은
//   tools/anatomy/connectivity/curated_networks.json → make_connectivity.py로 다시 만든다. 편집기가 원본을 직접 덮어쓰지 않는다).
// - 경로 시험은 Python(route_finder)이 한다. 편집 중인 그래프를 Python에 다시 불러와 탐색한다.
// - STEP 06 FLOW Studio에서 통합할 수 있게 데이터 규격(관계 = edge 필드)을 그대로 쓴다.
import { createPythonClient } from '../python/py-client.js';

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const FILES = ['cardiovascular', 'respiratory', 'digestive', 'urinary', 'lymphatic', 'nervous', 'endocrine', 'reproductive', 'musculoskeletal', 'exchange'];
const RELS = ['BLOOD_FLOW_TO', 'BRANCHES_INTO', 'MERGES_INTO', 'AIR_FLOW_TO', 'DIGESTIVE_FLOW_TO', 'URINE_FLOW_TO', 'LYMPH_FLOW_TO', 'SECRETES_INTO', 'ABSORBS_FROM',
  'EXCHANGES_WITH', 'DIFFUSES_ACROSS', 'TRANSPORTS_ACROSS', 'SIGNAL_TO', 'ACTIVATES', 'INHIBITS', 'REGULATES', 'CONVERTS_TO', 'BINDS_TO', 'MIGRATES_TO',
  'SPERM_FLOW_TO', 'OOCYTE_FLOW_TO', 'CONTRACTS_TO_MOVE', 'SUPPLIES', 'DRAINS', 'INNERVATES', 'CONTINUOUS_WITH', 'CONNECTED_TO'];
const STATUS = ['NOT_REVIEWED', 'SOURCE_FOUND', 'TEXTBOOK_CHECKED', 'LECTURE_CHECKED', 'LOGICAL_RELATION_CHECKED', 'SOURCE_INSUFFICIENT', 'EXPERT_REVIEW_PENDING'];
const MEDIUM = { CARDIOVASCULAR: ['blood'], RESPIRATORY: ['air'], URINARY: ['filtrate', 'urine'], LYMPHATIC: ['lymph', 'tissue fluid'] };

const S = { all: {}, nets: {}, cur: null, doc: null, sel: null, linkFrom: null, undo: [], redo: [], route: null };
const client = createPythonClient({ onStatus: (st, txt) => { $('py').textContent = txt; $('rt-go').disabled = st !== 'ready'; } });

function snapshot() { S.undo.push(JSON.stringify(S.doc)); if (S.undo.length > 100) S.undo.shift(); S.redo = []; syncUndo(); }
function syncUndo() { $('undo').disabled = !S.undo.length; $('redo').disabled = !S.redo.length; }
function status(t, cls = 'muted') { $('status').className = cls; $('status').textContent = t; }

async function loadAll() {
  for (const f of FILES) {
    const d = await (await fetch(`content/anatomy/connectivity/networks/${f}.json`)).json();
    const nodes = {};
    for (const n of d.nodes) nodes[n.id] = n;
    for (const e of d.edges) {
      if (!e.source.startsWith('curated:')) continue;
      const key = e.source.slice(8);
      const N = S.nets[key] || (S.nets[key] = { id: key, file: f, nodes: {}, edges: [] });
      N.edges.push(e);
      N.nodes[e.source_anatomical_id] = nodes[e.source_anatomical_id];
      N.nodes[e.target_anatomical_id] = nodes[e.target_anatomical_id];
    }
  }
  const sel = $('net-select');
  sel.innerHTML = Object.keys(S.nets).sort().map((k) => `<option>${esc(k)}</option>`).join('');
  sel.value = new URLSearchParams(location.search).get('net') || 'uri.urine_flow';
  if (!S.nets[sel.value]) sel.value = Object.keys(S.nets)[0];
  open(sel.value);
}

function open(key) {
  S.cur = key;
  S.doc = JSON.parse(JSON.stringify(S.nets[key]));
  S.undo = []; S.redo = []; S.sel = null; S.route = null;
  syncUndo();
  draw();
  status(`${key}: 노드 ${Object.keys(S.doc.nodes).length} · 관계 ${S.doc.edges.length}`);
}

// 층 배치: 들어오는 관계가 없는 노드에서 BFS 깊이(반복문)
function layout() {
  const ids = Object.keys(S.doc.nodes);
  const indeg = {}; const out = {};
  for (const id of ids) { indeg[id] = 0; out[id] = []; }
  for (const e of S.doc.edges) { if (indeg[e.target_anatomical_id] !== undefined) indeg[e.target_anatomical_id] += 1; if (out[e.source_anatomical_id]) out[e.source_anatomical_id].push(e.target_anatomical_id); }
  const depth = {};
  const q = ids.filter((i) => indeg[i] === 0);
  if (!q.length && ids.length) q.push(ids[0]);
  for (const i of q) depth[i] = 0;
  for (let h = 0; h < q.length; h += 1) for (const t of out[q[h]]) if (depth[t] === undefined) { depth[t] = depth[q[h]] + 1; q.push(t); }
  for (const i of ids) if (depth[i] === undefined) depth[i] = 0;
  const cols = {};
  const pos = {};
  for (const i of ids) { const d = depth[i]; cols[d] = (cols[d] || 0) + 1; pos[i] = { x: 40 + d * 190, y: 30 + (cols[d] - 1) * 64 }; }
  return pos;
}

function draw() {
  const pos = layout();
  const W = Math.max(800, ...Object.values(pos).map((p) => p.x + 200));
  const H = Math.max(500, ...Object.values(pos).map((p) => p.y + 80));
  const svg = $('svg');
  svg.setAttribute('width', W); svg.setAttribute('height', H);
  const routeEdges = new Set(S.route ? S.route.edges.map((e) => e.edge_id) : []);
  let h = '<defs><marker id="ar" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L9,4.5 L0,9 z" fill="#5a6577"/></marker></defs>';
  for (const e of S.doc.edges) {
    const a = pos[e.source_anatomical_id]; const b = pos[e.target_anatomical_id];
    if (!a || !b) continue;
    const cls = ['edge', e.path_id ? '' : 'nopath', (e.verification_status === 'SOURCE_INSUFFICIENT') ? 'weak' : '', S.sel === e.edge_id ? 'sel' : '', routeEdges.has(e.edge_id) ? 'route' : ''].join(' ');
    const x1 = a.x + 150; const y1 = a.y + 18; const x2 = b.x; const y2 = b.y + 18;
    const mx = (x1 + x2) / 2;
    h += `<path class="${cls}" data-edge="${esc(e.edge_id)}" d="M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}" marker-end="url(#ar)"><title>${esc(e.relationship_type)} · ${esc(e.verification_status)}</title></path>`;
  }
  for (const [id, p] of Object.entries(pos)) {
    const n = S.doc.nodes[id] || { name_ko: id, in_registry: false };
    h += `<g class="node ${S.sel === id ? 'sel' : ''} ${n.in_registry === false ? 'cx' : ''}" data-node="${esc(id)}" transform="translate(${p.x},${p.y})"><rect width="150" height="36"/>`
      + `<text x="8" y="15">${esc((n.name_ko || id).slice(0, 18))}</text><text x="8" y="29" class="muted" style="font-size:10px;fill:#69707e">${esc(id.slice(0, 24))}</text></g>`;
  }
  svg.innerHTML = h;
  svg.querySelectorAll('[data-node]').forEach((g) => g.addEventListener('click', () => clickNode(g.dataset.node)));
  svg.querySelectorAll('[data-edge]').forEach((p) => p.addEventListener('click', () => { S.sel = p.dataset.edge; draw(); showSel(); }));
  const opts = Object.keys(S.doc.nodes).map((i) => `<option value="${esc(i)}">${esc((S.doc.nodes[i] || {}).name_ko || i)}</option>`).join('');
  const keep = [$('rt-src').value, $('rt-tgt').value];
  $('rt-src').innerHTML = opts; $('rt-tgt').innerHTML = opts;
  if (keep[0] && S.doc.nodes[keep[0]]) $('rt-src').value = keep[0];
  if (keep[1] && S.doc.nodes[keep[1]]) $('rt-tgt').value = keep[1]; else $('rt-tgt').selectedIndex = Math.max(0, Object.keys(S.doc.nodes).length - 1);
}

function clickNode(id) {
  if (S.linkFrom && S.linkFrom !== id) {
    snapshot();
    const e = { edge_id: `edit.${Date.now()}`, source_anatomical_id: S.linkFrom, target_anatomical_id: id, relationship_type: S.doc.edges[0] ? S.doc.edges[0].relationship_type : 'BLOOD_FLOW_TO',
      relationship_class: 'flow', network_type: S.doc.edges[0] ? S.doc.edges[0].network_type : 'CARDIOVASCULAR', direction: 'FORWARD', path_id: null, gate_id: null,
      accepted_entity_types: S.doc.edges[0] ? [...S.doc.edges[0].accepted_entity_types] : [], source: 'editor', source_reference_ids: [], verification_status: 'NOT_REVIEWED', geometry_status: 'LOGICAL_ONLY', limitations: null };
    S.doc.edges.push(e);
    S.linkFrom = null;
    S.sel = e.edge_id;
    status('관계를 추가했습니다(근거 자료를 적기 전에는 NOT_REVIEWED)', 'warn');
  } else {
    S.sel = id;
  }
  draw(); showSel();
}

function showSel() {
  const box = $('sel');
  const e = S.doc.edges.find((x) => x.edge_id === S.sel);
  if (e) {
    box.innerHTML = `<b>관계 ${esc(e.edge_id)}</b><br>${esc((S.doc.nodes[e.source_anatomical_id] || {}).name_ko)} → ${esc((S.doc.nodes[e.target_anatomical_id] || {}).name_ko)}
      <label>관계 종류</label><select id="f-rel">${RELS.map((r) => `<option ${r === e.relationship_type ? 'selected' : ''}>${r}</option>`).join('')}</select>
      <label>이동 대상(쉼표)</label><input id="f-ent" value="${esc(e.accepted_entity_types.join(', '))}">
      <label>방향</label><select id="f-dir">${['FORWARD', 'BIDIRECTIONAL', 'UNDIRECTED'].map((r) => `<option ${r === e.direction ? 'selected' : ''}>${r}</option>`).join('')}</select>
      <label>검증 상태</label><select id="f-st">${STATUS.map((r) => `<option ${r === e.verification_status ? 'selected' : ''}>${r}</option>`).join('')}</select>
      <label>근거(별칭 쪽; 여러 개는 ;)</label><input id="f-ev" value="${esc(e.source_reference_ids.map((x) => x.join(' ')).join('; '))}">
      <label>3D path id</label><input id="f-path" value="${esc(e.path_id || '')}">
      <label>Gate</label><input id="f-gate" value="${esc(e.gate_id || '')}">
      <div class="row"><button id="f-save" class="primary">적용</button><button id="f-del">삭제</button></div>`;
    $('f-save').onclick = () => {
      snapshot();
      e.relationship_type = $('f-rel').value; e.direction = $('f-dir').value; e.verification_status = $('f-st').value;
      e.accepted_entity_types = $('f-ent').value.split(',').map((x) => x.trim()).filter(Boolean);
      e.source_reference_ids = $('f-ev').value.split(';').map((x) => x.trim()).filter(Boolean).map((x) => { const i = x.indexOf(' '); return i > 0 ? [x.slice(0, i), x.slice(i + 1)] : [x, '']; });
      e.path_id = $('f-path').value.trim() || null; e.gate_id = $('f-gate').value.trim() || null;
      draw(); showSel(); status('적용했습니다');
    };
    $('f-del').onclick = () => { snapshot(); S.doc.edges = S.doc.edges.filter((x) => x !== e); S.sel = null; draw(); showSel(); };
    return;
  }
  const n = S.doc.nodes[S.sel];
  if (n) {
    box.innerHTML = `<b>${esc(n.name_ko)}</b> <span class="muted">${esc(S.sel)}</span><br>${n.in_registry === false ? '<span class="warn">Registry에 없는 논리 노드</span><br>' : ''}
      모델 상태 ${esc(n.model_status || '-')} · 미세 장면 ${esc((n.micro || []).join(', ') || '-')}
      <div class="row"><button id="n-link">이 노드에서 관계 시작</button><button id="n-del">노드 삭제</button></div>`;
    $('n-link').onclick = () => { S.linkFrom = S.sel; status('다음에 누르는 노드로 관계를 만듭니다', 'warn'); };
    $('n-del').onclick = () => { snapshot(); const id = S.sel; delete S.doc.nodes[id]; S.doc.edges = S.doc.edges.filter((x) => x.source_anatomical_id !== id && x.target_anatomical_id !== id); S.sel = null; draw(); showSel(); };
    return;
  }
  box.textContent = '노드나 관계를 누르세요.';
}

// 편집 중 검사(브라우저). 저장소 전체 검사는 tools/anatomy/connectivity_validator.py
function validate() {
  const out = [];
  const seen = new Set();
  for (const e of S.doc.edges) {
    if (!S.doc.nodes[e.source_anatomical_id] || !S.doc.nodes[e.target_anatomical_id]) out.push(['err', `없는 노드 참조: ${e.edge_id}`]);
    if (e.source_anatomical_id === e.target_anatomical_id) out.push(['err', `자기 참조: ${e.edge_id}`]);
    const k = `${e.source_anatomical_id}|${e.target_anatomical_id}|${e.relationship_type}`;
    if (seen.has(k)) out.push(['err', `중복 관계: ${k}`]); seen.add(k);
    const med = MEDIUM[e.network_type];
    if (med && e.accepted_entity_types.length && !e.accepted_entity_types.some((x) => med.includes(x)) && /FLOW|BRANCH|MERGE/.test(e.relationship_type)) out.push(['err', `이동 매체 불일치: ${e.edge_id} (${e.network_type} ↔ ${e.accepted_entity_types})`]);
    if (!e.source_reference_ids.length) out.push(['warn', `근거 자료 없음: ${(S.doc.nodes[e.source_anatomical_id] || {}).name_ko} → ${(S.doc.nodes[e.target_anatomical_id] || {}).name_ko}`]);
    if ((e.verification_status === 'TEXTBOOK_CHECKED' || e.verification_status === 'LECTURE_CHECKED') && !e.source_reference_ids.length) out.push(['err', `근거 없이 ${e.verification_status}: ${e.edge_id}`]);
    if (e.verification_status === 'EXPERT_REVIEWED') out.push(['err', `전문가 검토 기록 없이 EXPERT_REVIEWED: ${e.edge_id}`]);
  }
  for (const id of Object.keys(S.doc.nodes)) if (!S.doc.edges.some((e) => e.source_anatomical_id === id || e.target_anatomical_id === id)) out.push(['warn', `연결 없는 노드: ${id}`]);
  $('val').innerHTML = out.length ? `<ul>${out.map(([c, t]) => `<li class="${c === 'err' ? 'err' : 'warn'}">${esc(t)}</li>`).join('')}</ul>` : '<span class="ok">오류 없음</span>';
  return out;
}

async function routeTest() {
  const data = { nodes: {}, edges: [], gates: {}, pathology: {} };
  for (const [id, n] of Object.entries(S.doc.nodes)) data.nodes[id] = [n ? n.name_ko : id, '', n ? n.model_status || 'NONE' : 'NONE', '', []];
  for (const e of S.doc.edges) data.edges.push([e.edge_id, e.source_anatomical_id, e.target_anatomical_id, e.relationship_type, e.network_type, e.accepted_entity_types, e.path_id || '', e.gate_id || '',
    e.verification_status, e.geometry_status || 'LOGICAL_ONLY', e.scale_transition ? 1 : 0, e.direction === 'BIDIRECTIONAL' ? 1 : 0]);
  const t0 = performance.now();
  await client.call('anatomical_graph.load', data);
  await client.call('route_finder.clear_cache');
  const r = await client.call('route_finder.find_route', $('rt-src').value, $('rt-tgt').value, { entity: $('rt-ent').value.trim() });
  S.route = r.ok ? r : null;
  $('rt-out').innerHTML = r.ok ? `<span class="ok">${r.edges.length}단계 (${Math.round(performance.now() - t0)} ms)</span>: ${esc(r.names.join(' → '))}<br>3D 경로 ${r.paths_3d.length} · 검증 ${esc(r.overall_verification)}`
    : `<span class="err">${esc(r.message)}</span><ul>${(r.reasons || []).slice(1).map((x) => `<li>${esc(x)}</li>`).join('')}</ul>`;
  draw();
  window.__editorRoute = r;
  return r;
}

$('net-select').addEventListener('change', (ev) => open(ev.target.value));
$('undo').addEventListener('click', () => { if (!S.undo.length) return; S.redo.push(JSON.stringify(S.doc)); S.doc = JSON.parse(S.undo.pop()); syncUndo(); draw(); showSel(); });
$('redo').addEventListener('click', () => { if (!S.redo.length) return; S.undo.push(JSON.stringify(S.doc)); S.doc = JSON.parse(S.redo.pop()); syncUndo(); draw(); showSel(); });
$('validate').addEventListener('click', validate);
$('add-node').addEventListener('click', () => {
  const id = $('new-id').value.trim(); if (!id) return;
  snapshot();
  S.doc.nodes[id] = { id, name_ko: $('new-name').value.trim() || id, in_registry: /^(ana|cv|reg)\./.test(id), model_status: 'NONE', micro: [] };
  S.sel = id; draw(); showSel(); status('노드를 추가했습니다');
});
$('add-edge').addEventListener('click', () => { if (S.doc.nodes[S.sel]) { S.linkFrom = S.sel; status('다음에 누르는 노드로 관계를 만듭니다', 'warn'); } else status('먼저 노드를 선택하세요', 'err'); });
$('export').addEventListener('click', () => {
  const blob = new Blob([JSON.stringify({ network: S.cur, edited: new Date().toISOString(), note: '편집기 내보내기 — curated_networks.json에 옮긴 뒤 make_connectivity.py로 다시 만든다', ...S.doc }, null, 1)], { type: 'application/json' });
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `${S.cur}.network.json`; a.click(); URL.revokeObjectURL(a.href);
});
$('import').addEventListener('change', async (ev) => {
  const f = ev.target.files[0]; if (!f) return;
  const d = JSON.parse(await f.text());
  if (!d.nodes || !d.edges) { status('연결망 JSON 형식이 아닙니다', 'err'); return; }
  snapshot(); S.doc = { id: d.id || d.network, file: d.file, nodes: d.nodes, edges: d.edges }; draw(); status('가져왔습니다');
});
$('rt-go').addEventListener('click', routeTest);
window.__editor = { S, validate, routeTest, open, clickNode };
client.start().catch(() => {});
loadAll().then(() => { document.body.dataset.ready = '1'; });
