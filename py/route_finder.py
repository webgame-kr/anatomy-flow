# 해부학 Route Finder (STEP 05-D)
# 시작 구조에서 목표 구조까지 연결망에서 유효한 이동 경로를 찾는다(반복문 BFS, 재귀 없음).
# 규칙
#   - 이동 대상(entity)이 간선의 매체에 맞아야 지나간다. 혈액·림프·소변 같은 운반 매체(CARRIERS)는
#     물질이 교환 인터페이스(흡수·여과·확산)를 지난 뒤에만 그 매체를 따라 이동한다.
#   - 역방향은 allow_reverse(조건 설명)가 있을 때만. 교환 간선은 양방향 인터페이스만 거꾸로 지난다.
#   - 닫힌 Gate, 켜진 병태 상태(BLOCK)는 지나지 않는다. 실패하면 이유를 돌려주고 연결을 만들지 않는다.
#   - 최단 경로가 정상 생리 경로라는 보장은 없다 — 연결망 종류·매체·조건으로 걸러서 찾는다.
import anatomical_graph as G

CARRIERS = ['blood', 'lymph', 'urine', 'filtrate', 'tissue fluid']
EXCHANGE_RELS = ['EXCHANGES_WITH', 'DIFFUSES_ACROSS', 'TRANSPORTS_ACROSS', 'ABSORBS_FROM', 'SECRETES_INTO']
STRUCTURE_ONLY = ['SUPPLIES', 'DRAINS', 'INNERVATES']
LEVEL = {'SOURCE_INSUFFICIENT': 0, 'NOT_REVIEWED': 0, 'SOURCE_FOUND': 1, 'LOGICAL_RELATION_CHECKED': 1, 'LECTURE_CHECKED': 2, 'TEXTBOOK_CHECKED': 2,
         'LECTURE_TRANSCRIPT_CHECKED': 2, 'EXPERT_REVIEWED': 3}
NEED = {'ANY': 0, 'SOURCE': 1, 'LECTURE': 2, 'EXPERT': 3}
MAX_VISIT = 20000
CACHE = {}


def fail(message, extra=None):
    out = {'ok': False, 'message': message, 'reasons': [message]}
    if extra:
        for k in extra:
            out[k] = extra[k]
    return out


def blocked_edges(pathology_ids):
    # 켜진 병태 상태가 막는 간선 id 집합
    out = set()
    for sid in pathology_ids:
        if sid not in G.PATHOLOGY:
            continue
        for a in G.PATHOLOGY[sid]:
            if a.get('effect') == 'BLOCK':
                for eid in a.get('edge_ids', []):
                    out.add(eid)
    return out


def edge_allowed(e, entity, in_carrier, opts, closed, blocked, reasons):
    rel = e[3]
    if rel in STRUCTURE_ONLY:
        return False
    nets = opts.get('networks', [])
    if len(nets) > 0 and e[4] not in nets and e[4] != 'EXCHANGE':
        return False
    rels = opts.get('relationships', [])
    if len(rels) > 0 and rel not in rels and rel not in EXCHANGE_RELS:
        return False
    if e[0] in blocked:
        reasons.add('병태 상태가 막음: {}→{}'.format(G.node_name(e[1]), G.node_name(e[2])))
        return False
    if e[7] != '' and e[7] in closed:
        reasons.add('닫힌 Gate: {}'.format(e[7]))
        return False
    need = NEED.get(opts.get('min_verification', 'ANY'), 0)
    if LEVEL.get(e[8], 0) < need:
        reasons.add('검증 수준 부족: {}→{} ({})'.format(G.node_name(e[1]), G.node_name(e[2]), e[8]))
        return False
    ents = e[5]
    if len(ents) == 0:
        return True
    if entity in ents:
        return True
    carried = True
    for x in ents:
        if x not in CARRIERS:
            carried = False
    if carried and in_carrier:
        return True
    return False


def find_route(source, target, options=None):
    if not G.LOADED:
        return fail('연결망을 먼저 불러와야 합니다')
    opts = options
    if type(opts) != dict:
        opts = {}
    if source not in G.NODES:
        return fail('연결망에 없는 시작 구조: {}'.format(source))
    if target not in G.NODES:
        return fail('연결망에 없는 목표 구조: {}'.format(target))
    entity = opts.get('entity', 'blood')
    key = '{}|{}|{}|{}|{}|{}|{}|{}'.format(source, target, entity, ','.join(opts.get('networks', [])), ','.join(opts.get('closed_gates', [])),
                                         ','.join(opts.get('pathology', [])), opts.get('min_verification', 'ANY'), opts.get('allow_reverse', ''))
    if key in CACHE:
        hit = dict(CACHE[key])
        hit['cached'] = True
        return hit
    closed = set(opts.get('closed_gates', []))
    blocked = blocked_edges(opts.get('pathology', []))
    reverse_ok = opts.get('allow_reverse', '') != ''
    start_carrier = entity in CARRIERS
    reasons = set()
    # BFS 상태 = (노드, 운반 매체에 실렸는지)
    start = (source, start_carrier)
    prev = {start: None}
    queue = [start]
    head = 0
    found = None
    while head < len(queue) and head < MAX_VISIT:
        cur = queue[head]
        head = head + 1
        nid = cur[0]
        if nid == target:
            found = cur
            break
        steps = []
        for eid in G.OUT[nid]:
            steps.append((eid, 1))
        for eid in G.IN[nid]:
            steps.append((eid, -1))
        for st in steps:
            e = G.EDGES[st[0]]
            if st[1] == -1:
                bidir = e[4] == 'EXCHANGE' and len(e) > 11 and e[11] == 1
                if not reverse_ok and not bidir:
                    continue
            if not edge_allowed(e, entity, cur[1], opts, closed, blocked, reasons):
                continue
            nxt_node = e[2]
            if st[1] == -1:
                nxt_node = e[1]
            carrier = cur[1]
            if e[3] in EXCHANGE_RELS and entity in e[5]:
                carrier = True
            nxt = (nxt_node, carrier)
            if nxt in prev:
                continue
            prev[nxt] = (cur, st[0], st[1])
            queue.append(nxt)
    if found is None:
        msg = '경로 없음: {} → {} ({})'.format(G.node_name(source), G.node_name(target), entity)
        res = fail(msg, {'visited': head, 'reasons': [msg] + list(reasons)})
        CACHE[key] = res
        return res
    chain = []
    cur = found
    while prev[cur] is not None:
        p = prev[cur]
        chain.append((p[1], p[2]))
        cur = p[0]
    chain.reverse()
    nodes = [source]
    edges = []
    paths = []
    gates = []
    scenes = []
    missing = []
    unverified = []
    weakest = 3
    for item in chain:
        info = G.edge_info(item[0])
        info['reverse'] = item[1] == -1
        edges.append(info)
        if item[1] == -1:
            nodes.append(info['source'])
        else:
            nodes.append(info['target'])
        if info['path_id'] != '' and info['path_id'] not in paths:
            paths.append(info['path_id'])
        if info['path_id'] == '':
            missing.append(info['edge_id'])
        if info['gate_id'] != '':
            gates.append(info['gate_id'])
        if info['scale_transition']:
            scenes.append(info['edge_id'])
        lv = LEVEL.get(info['verification'], 0)
        if lv < 2:
            unverified.append(info['edge_id'])
        if lv < weakest:
            weakest = lv
    names = []
    for n in nodes:
        names.append(G.node_name(n))
    res = {'ok': True, 'message': '경로 {}단계'.format(len(edges)), 'nodes': nodes, 'names': names, 'edges': edges, 'paths_3d': paths,
           'edges_without_3d_path': missing, 'gates': gates, 'scale_transitions': scenes, 'unverified_edges': unverified,
           'overall_verification': ['근거 부족', 'DB 출처', '교재·강의', '전문가'][weakest], 'visited': head, 'cached': False,
           'note': '전체 경로의 검증 수준은 가장 약한 구간을 따른다. 최단 경로가 정상 생리 경로라는 뜻은 아니다.'}
    CACHE[key] = res
    return res


def clear_cache():
    global CACHE
    CACHE = {}
    return {'ok': True}
