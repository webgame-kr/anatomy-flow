// STEP 05-D Path Composer — Route Finder의 논리 경로를 실제 3D 경로 조각으로 나눈다.
// 규칙
//   - 이어 붙일 수 있는 것은 기존 경로의 links(다음 경로)로 이어진 3D 경로뿐이다. 경로 사이에 간격이 있으면 직선으로 잇지 않고 조각을 끊는다.
//   - 3D 경로가 없는 구간은 'logical'(설명만) 또는 'scene'(독립 미세 장면 전환) 조각이 된다.
//   - 복합 경로의 검증 수준은 가장 약한 조각을 따른다(전체를 더 높게 표시하지 않는다).
// 입력: route(Python find_route 결과), pathDefs: { path_id: { links:[{to}], verification_status, source_anchor_id, target_anchor_id } }
// 출력: { segments:[{kind:'path', paths:[...], status} | {kind:'logical', edges:[...]} | {kind:'scene', edges:[...], scenes}], continuity:[...], weakest, commands }
const RANK = { GEOMETRY_CHECKED: 3, APPROXIMATE: 2, APPROXIMATE_PATH: 2, CONCEPTUAL: 1, LOGICAL_ONLY: 0 };

export function composePaths(route, pathDefs, { actorId = 'rbc_01', speed = 0.03 } = {}) {
  const segments = [];
  const continuity = [];
  let cur = null;
  for (const e of route.edges || []) {
    if (e.path_id && pathDefs[e.path_id]) {
      if (cur && cur.kind === 'path') {
        const last = cur.paths[cur.paths.length - 1];
        if (last === e.path_id) continue;
        const def = pathDefs[last];
        const linked = (def.links || []).some((l) => l.to === e.path_id);
        const anchorMatch = def.target_anchor_id && def.target_anchor_id === pathDefs[e.path_id].source_anchor_id;
        continuity.push({ from: last, to: e.path_id, linked, anchor_match: !!anchorMatch });
        if (linked) { cur.paths.push(e.path_id); continue; }
        // 이어지지 않음 — 직선으로 잇지 않고 새 조각
      }
      cur = { kind: 'path', paths: [e.path_id], edges: [e.edge_id] };
      segments.push(cur);
    } else {
      const kind = e.scale_transition ? 'scene' : 'logical';
      if (cur && cur.kind === kind) { cur.edges.push(e.edge_id); continue; }
      cur = { kind, edges: [e.edge_id], names: [] };
      segments.push(cur);
    }
  }
  let weakest = 3;
  for (const s of segments) {
    if (s.kind === 'path') {
      s.status = s.paths.map((p) => pathDefs[p].verification_status).reduce((a, b) => ((RANK[a] ?? 0) <= (RANK[b] ?? 0) ? a : b));
      weakest = Math.min(weakest, RANK[s.status] ?? 0);
    } else {
      weakest = Math.min(weakest, s.kind === 'scene' ? 1 : 0);
    }
  }
  // 첫 3D 경로 조각을 Actor 이동 명령으로(기존 motion 명령: actor_set_path + actor_move route)
  const first = segments.find((s) => s.kind === 'path');
  const commands = first ? [
    { action: 'actor_set_path', target: actorId, path_id: first.paths[0], progress: 0 },
    { action: 'actor_move', target: actorId, speed, until: 'end', route: first.paths.slice(1), pass_stops: true, wait: true },
  ] : [];
  return { segments, continuity, weakest: ['LOGICAL_ONLY', 'CONCEPTUAL', 'APPROXIMATE', 'GEOMETRY_CHECKED'][weakest], commands };
}
