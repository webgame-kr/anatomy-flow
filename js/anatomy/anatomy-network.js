// STEP 05-D 통합 해부학 연결망 (Explorer·Network Editor 공용)
// - 데이터: content/anatomy/connectivity/runtime/graph.json(경로 탐색용) · relations.json(구조별 관계, 처음 필요할 때만 불러옴)
// - 경로 탐색은 Python(route_finder.find_route)이 한다. JS는 결과를 그리기만 한다. 렌더링 프레임마다 부르지 않는다.
// - 세션: 새 탐색을 시작하면 session이 올라가고, 이전 탐색의 늦은 응답은 버린다(이전 세션 이벤트가 새 화면을 바꾸지 않게).
// - 그리기: 3D 경로가 있는 구간 = 주황 실선 관, 논리 연결 = 회색 점선 관(+ 상태 설명), 장면 전환(독립 미세 장면) = 보라 마름모. 선은 선택한 경로만 그린다.
//   선은 구조 경계 상자 중심을 잇는 표시선이다(실제 혈관 내강 경로가 아님 — 실제 3D 경로는 심혈관 장면의 Path).
import * as THREE from 'three';

const BASE = 'content/anatomy/connectivity/';
export const REL_KO = {
  BLOOD_FLOW_TO: '혈류 →', BRANCHES_INTO: '분지 →', MERGES_INTO: '합류 →', SUPPLIES: '혈액 공급', DRAINS: '정맥 배액', INNERVATES: '신경 지배', SIGNAL_TO: '신호 →',
  AIR_FLOW_TO: '공기 →', DIGESTIVE_FLOW_TO: '소화물 →', URINE_FLOW_TO: '소변·여과액 →', LYMPH_FLOW_TO: '림프 →', SECRETES_INTO: '분비 →', ABSORBS_FROM: '흡수 →',
  EXCHANGES_WITH: '교환', DIFFUSES_ACROSS: '확산', TRANSPORTS_ACROSS: '막 수송', CONTINUOUS_WITH: '연속', CONNECTED_TO: '연결', ATTACHES_TO: '부착',
  ORIGIN_ATTACHMENT: '근육 시작 부착', INSERTION_ATTACHMENT: '근육 끝 부착', CONTRACTS_TO_MOVE: '수축 → 운동', ACTIVATES: '활성화', INHIBITS: '억제', REGULATES: '조절',
  CONVERTS_TO: '전환', BINDS_TO: '결합', MIGRATES_TO: '이동(세포)', SPERM_FLOW_TO: '정자 이동 →', OOCYTE_FLOW_TO: '난자 이동 →', LOCATED_IN: '위치', ADJACENT_TO: '인접',
};
export const GROUPS = [
  { id: 'supply', ko: '혈액 공급', rels: ['SUPPLIES'], dir: 'in' },
  { id: 'drain', ko: '정맥 배액', rels: ['DRAINS'], dir: 'in' },
  { id: 'nerve', ko: '신경 지배', rels: ['INNERVATES'], dir: 'in' },
  { id: 'flow_in', ko: '들어오는 흐름', rels: ['BLOOD_FLOW_TO', 'BRANCHES_INTO', 'MERGES_INTO', 'AIR_FLOW_TO', 'DIGESTIVE_FLOW_TO', 'URINE_FLOW_TO', 'LYMPH_FLOW_TO', 'SECRETES_INTO', 'SIGNAL_TO', 'SPERM_FLOW_TO', 'OOCYTE_FLOW_TO'], dir: 'in' },
  { id: 'flow_out', ko: '나가는 흐름', rels: ['BLOOD_FLOW_TO', 'BRANCHES_INTO', 'MERGES_INTO', 'AIR_FLOW_TO', 'DIGESTIVE_FLOW_TO', 'URINE_FLOW_TO', 'LYMPH_FLOW_TO', 'SECRETES_INTO', 'SIGNAL_TO', 'SPERM_FLOW_TO', 'OOCYTE_FLOW_TO'], dir: 'out' },
  { id: 'exchange', ko: '물질 교환', rels: ['EXCHANGES_WITH', 'DIFFUSES_ACROSS', 'TRANSPORTS_ACROSS', 'ABSORBS_FROM'], dir: 'any' },
  { id: 'msk', ko: '근골격(부착·작용)', rels: ['ORIGIN_ATTACHMENT', 'INSERTION_ATTACHMENT', 'CONTRACTS_TO_MOVE', 'ATTACHES_TO'], dir: 'any' },
  { id: 'regulate', ko: '조절(활성·억제)', rels: ['ACTIVATES', 'INHIBITS', 'REGULATES', 'CONVERTS_TO', 'BINDS_TO'], dir: 'any' },
  { id: 'struct', ko: '구조적 연결(이동 아님)', rels: ['CONTINUOUS_WITH', 'CONNECTED_TO'], dir: 'any' },
];
export const STATUS_KO = { TEXTBOOK_CHECKED: '교재 대조', LECTURE_CHECKED: '강의 대조', SOURCE_FOUND: 'DB 출처(Uberon)', SOURCE_INSUFFICIENT: '근거 부족' };
export const GEOM_KO = { GEOMETRY_CHECKED: '3D 경로(기하 검사)', APPROXIMATE_PATH: '3D 경로(근사)', MODEL_AVAILABLE: '모델 있음·경로 없음', CONCEPTUAL_PATH: '미세 장면 연결(개념)', LOGICAL_ONLY: '논리 연결만', NOT_A_PATH: '이동 경로 아님' };

export function createAnatomyNetwork({ client }) {
  let graphLoaded = null;
  let relations = null;
  let session = 0;

  async function ensureGraph() {
    if (!graphLoaded) {
      graphLoaded = (async () => {
        const t0 = performance.now();
        const data = await (await fetch(BASE + 'runtime/graph.json')).json();
        const t1 = performance.now();
        const r = await client.call('anatomical_graph.load', data);
        return { ...r, data, fetch_ms: Math.round(t1 - t0), load_ms: Math.round(performance.now() - t1) };
      })();
    }
    return graphLoaded;
  }
  async function ensureRelations() {
    if (!relations) relations = (await fetch(BASE + 'runtime/relations.json')).json();
    return relations;
  }
  async function relationsOf(id) {
    const r = await ensureRelations();
    return r.relations[id] || [];
  }
  // 경로 탐색 — 늦게 온 이전 세션 응답은 버린다
  async function route(source, target, opts = {}) {
    const my = ++session;
    await ensureGraph();
    const t0 = performance.now();
    const res = await client.call('route_finder.find_route', source, target, opts);
    if (my !== session) return { ok: false, stale: true, message: '이전 세션 결과 — 버림' };
    return { ...res, ms: Math.round((performance.now() - t0) * 10) / 10 };
  }
  return { ensureGraph, ensureRelations, relationsOf, route, get session() { return session; }, newSession() { session += 1; return session; } };
}

// 경로를 장면에 그린다. centerOf(anatomical_id) → THREE.Vector3 | null (장면에 모델이 있는 구조만).
// 반환: { group, drawn, skipped } — 모델이 없는 구조는 그리지 않고 skipped에 남긴다.
export function drawRoute(scene, res, centerOf, { color = 0xff7a00, radius = 0.004, pathPoints = null } = {}) {
  const group = new THREE.Group();
  group.name = 'route-overlay';
  const drawn = [];
  const skipped = [];
  let prev = null;
  let gap = false;   // 모델이 없는 구조를 건너뛰었으면 그 구간은 점선(추정 연결)
  const solidMat = new THREE.MeshBasicMaterial({ color, depthTest: false, transparent: true, opacity: 0.95 });
  const dashMat = new THREE.MeshBasicMaterial({ color: 0x404040, depthTest: false, transparent: true, opacity: 0.9 });
  const nodeMat = new THREE.MeshBasicMaterial({ color, depthTest: false });
  const sceneMat = new THREE.MeshBasicMaterial({ color: 0x7a3db8, depthTest: false });
  const sphere = new THREE.SphereGeometry(radius * 2.2, 14, 10);
  const diamond = new THREE.OctahedronGeometry(radius * 3.2);
  const seg = (a, b, mat, dashed) => {
    // 실선 = 관 하나, 점선 = 짧은 관 여러 개(선 모양으로도 구분)
    const len = a.distanceTo(b);
    const pieces = dashed ? Math.max(2, Math.floor(len / (radius * 6))) : 1;
    for (let k = 0; k < pieces; k += 1) {
      const t0 = k / pieces;
      const t1 = dashed ? t0 + 0.55 / pieces : 1;
      const p0 = a.clone().lerp(b, t0);
      const p1 = a.clone().lerp(b, t1);
      const geo = new THREE.TubeGeometry(new THREE.LineCurve3(p0, p1), 1, dashed ? radius * 0.7 : radius, 6, false);
      const m = new THREE.Mesh(geo, mat);
      m.renderOrder = 998;
      group.add(m);
    }
  };
  res.nodes.forEach((nid, i) => {
    let c = centerOf(nid);
    const inEdge = i > 0 ? res.edges[i - 1] : null;
    const inPts = inEdge && inEdge.path_id && pathPoints ? pathPoints(inEdge.path_id) : null;
    if (!c && inPts && inPts.length) c = new THREE.Vector3(...inPts[inPts.length - 1]);   // 묶음 구조(위치 상자 없음)는 중심선 끝점을 위치로
    if (!c) { skipped.push(nid); gap = true; return; }
    const m = new THREE.Mesh(sphere, nodeMat);
    m.position.copy(c);
    m.renderOrder = 999;
    m.userData = { anatomical_id: nid };
    group.add(m);
    if (prev && i > 0) {
      const e = res.edges[i - 1];
      const hasPath = e && e.path_id && !gap;
      const pts = hasPath && pathPoints ? pathPoints(e.path_id) : null;
      if (pts && pts.length > 1) {
        // 05-D 새 중심선(Atlas 좌표): 직선 대신 실제 중심선을 따라 그린다
        const curve = new THREE.CatmullRomCurve3(pts.map((q) => new THREE.Vector3(...q)));
        const mm = new THREE.Mesh(new THREE.TubeGeometry(curve, pts.length * 4, radius * 1.2, 8, false), solidMat);
        mm.renderOrder = 998;
        group.add(mm);
      } else {
        // STEP 05-E: 이 화면에 경로 점이 없으면(다른 장면의 3D 경로) 직선 실선으로 꾸미지 않고 점선으로 그린다
        const solid = hasPath && !pathPoints;
        seg(prev, c, solid ? solidMat : dashMat, !solid);
      }
      if (e && e.scale_transition) {
        const d = new THREE.Mesh(diamond, sceneMat);
        d.position.copy(prev.clone().lerp(c, 0.5));
        d.renderOrder = 999;
        group.add(d);
      }
      drawn.push(e ? e.edge_id : null);
    }
    prev = c;
    gap = false;
  });
  scene.add(group);
  return { group, drawn, skipped };
}

export function disposeOverlay(scene, group) {
  if (!group) return;
  scene.remove(group);
  group.traverse((o) => { if (o.geometry) o.geometry.dispose(); });
}
