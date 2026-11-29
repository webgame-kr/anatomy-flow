// STEP 05-D 브라우저 테스트: Path Composer · 경로 세션(늦은 응답 버림) · 경로 그리기(실선·점선·장면 표시)
import * as THREE from 'three';
import { composePaths } from '../js/anatomy/path-composer.js';
import { createAnatomyNetwork, drawRoute, disposeOverlay } from '../js/anatomy/anatomy-network.js';

export async function run({ log }) {
  let passed = 0;
  let total = 0;
  const check = (name, ok) => { total += 1; if (ok) passed += 1; log(`${ok ? 'PASS' : 'FAIL'} ${name}`); };
  const defs = {
    a: { path_id: 'a', links: [{ to: 'b' }], verification_status: 'GEOMETRY_CHECKED', source_anchor_id: 'x', target_anchor_id: 'y' },
    b: { path_id: 'b', links: [], verification_status: 'GEOMETRY_CHECKED', source_anchor_id: 'y', target_anchor_id: 'z' },
    c: { path_id: 'c', links: [], verification_status: 'APPROXIMATE', source_anchor_id: 'q', target_anchor_id: 'r' },
  };
  const E = (id, path, scene = false) => ({ edge_id: id, path_id: path || '', scale_transition: scene });
  // 1) 이어진 경로는 한 조각, links 없는 경로는 끊는다(직선으로 잇지 않음)
  let c = composePaths({ edges: [E('e1', 'a'), E('e2', 'b'), E('e3', 'c')] }, defs);
  check('links로 이어진 a→b는 한 조각', c.segments[0].kind === 'path' && c.segments[0].paths.join() === 'a,b');
  check('links 없는 b→c는 새 조각(직선 연결 안 함)', c.segments.length === 2 && c.continuity.some((x) => x.from === 'b' && x.to === 'c' && !x.linked));
  check('Anchor 일치 기록', c.continuity[0].anchor_match === true);
  check('복합 경로 검증 수준 = 가장 약한 조각(APPROXIMATE)', c.weakest === 'APPROXIMATE');
  // 2) 3D 경로 없는 구간은 logical / scene 조각
  c = composePaths({ edges: [E('e1', 'a'), E('e2', ''), E('e3', '', true)] }, defs);
  check('경로 없는 구간 = logical, 미세 장면 = scene', c.segments.map((s) => s.kind).join() === 'path,logical,scene');
  check('논리 구간이 있으면 전체 수준은 LOGICAL_ONLY', c.weakest === 'LOGICAL_ONLY');
  check('Actor 명령: 첫 3D 조각만(actor_set_path + actor_move route, 중간 정지 통과)', c.commands.length === 2 && c.commands[1].route.length === 0 && c.commands[1].pass_stops === true);
  c = composePaths({ edges: [E('e1', ''), E('e2', '')] }, defs);
  check('3D 경로가 하나도 없으면 이동 명령을 만들지 않음', c.commands.length === 0 && c.segments.length === 1);
  // 3) 세션: 늦게 온 이전 탐색 응답은 버린다
  let resolveSlow;
  const fakeClient = {
    async call(fn, ...args) {
      if (fn === 'anatomical_graph.load') return { ok: true, nodes: 2, edges: 1 };
      if (fn === 'route_finder.find_route' && args[0] === 'slow') return new Promise((r) => { resolveSlow = () => r({ ok: true, nodes: ['slow'], edges: [] }); });
      return { ok: true, nodes: [args[0]], edges: [] };
    },
  };
  const origFetch = window.fetch;
  window.fetch = async () => ({ json: async () => ({ nodes: {}, edges: [] }) });
  const net = createAnatomyNetwork({ client: fakeClient });
  const p1 = net.route('slow', 't');
  await new Promise((r) => setTimeout(r, 20));
  const r2 = await net.route('fast', 't');
  resolveSlow();
  const r1 = await p1;
  window.fetch = origFetch;
  check('새 탐색 결과는 반영', r2.ok && r2.nodes[0] === 'fast');
  check('이전 세션의 늦은 응답은 버림(stale)', r1.stale === true && r1.ok === false);
  // 4) 그리기: 3D 경로 구간 = 실선 관 1개, 논리 구간 = 짧은 관 여러 개, 장면 전환 = 마름모, 모델 없는 구조는 건너뜀
  const scene = new THREE.Scene();
  const pos = { n1: new THREE.Vector3(0, 0, 0), n2: new THREE.Vector3(0.1, 0, 0), n4: new THREE.Vector3(0.2, 0, 0) };
  const res = { nodes: ['n1', 'n2', 'n3', 'n4'], edges: [{ edge_id: 'x1', path_id: 'a' }, { edge_id: 'x2', path_id: '' , scale_transition: true }, { edge_id: 'x3', path_id: '' }] };
  const d = drawRoute(scene, res, (id) => pos[id] || null);
  const tubes = d.group.children.filter((o) => o.geometry && o.geometry.type === 'TubeGeometry');
  check('모델 없는 구조(n3)는 그리지 않고 skipped', d.skipped.join() === 'n3');
  check('실선 1개 + 점선 여러 조각', tubes.length > 2);
  check('경로 그룹은 장면에 하나만', scene.children.filter((o) => o.name === 'route-overlay').length === 1);
  disposeOverlay(scene, d.group);
  check('지우면 장면에서 빠짐', scene.children.length === 0);
  return { passed, total };
}
