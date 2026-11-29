# 통합 해부학 연결망 (STEP 05-D)
# JS가 content/anatomy/connectivity/runtime/graph.json을 읽어 load(data)로 넘긴다.
# 간선 한 개 = [id, 출발, 도착, 관계, 연결망, 매체 목록, path, gate, 검증, 기하, 장면전환]
# 구조 관계(IS_A·PART_OF 등)는 이 그래프에 넣지 않는다. 이동·신호·교환·기능 관계만 있다.

NODES = {}
EDGES = {}
OUT = {}
IN = {}
GATES = {}
PATHOLOGY = {}
LOADED = False


def fail(message):
    return {'ok': False, 'message': message}


def load(data):
    global NODES, EDGES, OUT, IN, GATES, PATHOLOGY, LOADED
    if type(data) != dict or 'edges' not in data or 'nodes' not in data:
        return fail('연결망 데이터 형식이 아닙니다')
    NODES = {}
    EDGES = {}
    OUT = {}
    IN = {}
    for nid in data['nodes']:
        NODES[nid] = list(data['nodes'][nid])
        OUT[nid] = []
        IN[nid] = []
    bad = 0
    for e in data['edges']:
        if type(e) != list or len(e) < 11:
            bad = bad + 1
            continue
        if e[1] not in NODES or e[2] not in NODES:
            bad = bad + 1
            continue
        EDGES[e[0]] = list(e)
        OUT[e[1]].append(e[0])
        IN[e[2]].append(e[0])
    GATES = {}
    gates = data.get('gates', {})
    for gid in gates:
        GATES[gid] = list(gates[gid])
    PATHOLOGY = {}
    path_states = data.get('pathology', {})
    for sid in path_states:
        PATHOLOGY[sid] = list(path_states[sid])
    LOADED = True
    return {'ok': True, 'nodes': len(NODES), 'edges': len(EDGES), 'skipped': bad, 'message': '연결망을 불러왔습니다'}


def node_name(nid):
    if nid in NODES:
        return NODES[nid][0]
    return nid


def edge_info(eid):
    e = EDGES[eid]
    return {'edge_id': e[0], 'source': e[1], 'target': e[2], 'source_name': node_name(e[1]), 'target_name': node_name(e[2]),
            'relationship': e[3], 'network': e[4], 'entities': list(e[5]), 'path_id': e[6], 'gate_id': e[7],
            'verification': e[8], 'geometry': e[9], 'scale_transition': e[10] == 1}


def neighbors(nid):
    # 선택한 구조와 직접 이어진 관계(Explorer 정보 패널용)
    if nid not in NODES:
        return fail('연결망에 없는 구조: {}'.format(nid))
    outs = []
    for eid in OUT[nid]:
        outs.append(edge_info(eid))
    ins = []
    for eid in IN[nid]:
        ins.append(edge_info(eid))
    return {'ok': True, 'id': nid, 'name': node_name(nid), 'outgoing': outs, 'incoming': ins}


def summary():
    count = {}
    for eid in EDGES:
        net = EDGES[eid][4]
        count[net] = count.get(net, 0) + 1
    return {'ok': True, 'loaded': LOADED, 'nodes': len(NODES), 'edges': len(EDGES), 'by_network': count}
