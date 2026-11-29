# STEP 05-D: 통합 해부학 연결망 만들기 (개발 도구, 수업 범위 밖)
# 입력
#   tools/anatomy/connectivity/curated_networks.json  교재·강의 근거 연결망(직접 작성, 쪽·그림 근거)
#   raw-data/uberon/human-view.obo                     Uberon 공식 관계(혈관 분지·합류·공급·배액·신경 지배·근육 부착·관 흐름) — Git 제외 원본
#   content/anatomy/registry (개념), content/anatomy/cardiovascular/paths*.json (기존 3D 경로), content/anatomy/micro/index.json (미세 장면)
# 출력
#   content/anatomy/connectivity/{networks/*.json, ports/, junctions/, interfaces/, gates/, paths/, scale-links/, pathology/, manifests/, runtime/graph.json}
#   docs/development/{ANATOMICAL_NETWORK_MANIFEST.json, ANATOMICAL_RELATIONSHIP_CATALOG.csv, ANATOMICAL_PORT_REGISTRY.json, ANATOMICAL_INTERFACE_REGISTRY.json,
#                     ANATOMICAL_GATE_REGISTRY.json, TEXTBOOK_CONNECTIVITY_AUDIT.csv}
# 원칙
#   - 근거 없는 연결을 만들지 않는다. 공간이 가깝다고 잇지 않는다. Uberon 조건부 공리(GCI, {gci_...})는 읽지 않는다.
#   - IS_A·PART_OF는 이동 경로로 쓰지 않는다(이 그래프의 흐름 관계와 분리, Registry에 그대로 있음).
#   - 관계 종류(구조·혈관·신경·이동·기능)와 이동 매체(entity)를 구분한다. 신호는 혈액처럼 흐르지 않는다.
import csv
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
OUT = os.path.join(ROOT, 'content', 'anatomy', 'connectivity')
DOCS = os.path.join(ROOT, 'docs', 'development')
SRC = json.load(open(os.path.join(ROOT, 'tools', 'anatomy', 'connectivity', 'curated_networks.json'), encoding='utf-8'))
EVID = json.load(open(os.path.join(ROOT, 'tools', 'references', 'evidence_src.json'), encoding='utf-8'))

# 관계 종류 → 분류(요구서 10장). FLOW 종류만 이동 경로 탐색에 쓴다.
REL_CLASS = {
    'IS_A': 'structural', 'PART_OF': 'structural', 'HAS_PART': 'structural', 'LOCATED_IN': 'structural', 'ADJACENT_TO': 'structural', 'CONTINUOUS_WITH': 'structural',
    'CONNECTED_TO': 'structural', 'COMPOSED_OF': 'structural',
    'BRANCHES_INTO': 'vascular_flow', 'MERGES_INTO': 'vascular_flow', 'SUPPLIES': 'vascular_function', 'DRAINS': 'vascular_function', 'ANASTOMOSES_WITH': 'vascular_flow', 'BLOOD_FLOW_TO': 'vascular_flow',
    'INNERVATES': 'neural_function', 'AFFERENT_TO': 'neural_signal', 'EFFERENT_TO': 'neural_signal', 'SYNAPSES_WITH': 'neural_signal', 'SIGNAL_TO': 'neural_signal',
    'AIR_FLOW_TO': 'flow', 'LYMPH_FLOW_TO': 'flow', 'DIGESTIVE_FLOW_TO': 'flow', 'URINE_FLOW_TO': 'flow', 'SECRETES_INTO': 'flow', 'ABSORBS_FROM': 'exchange', 'EXCHANGES_WITH': 'exchange',
    'DIFFUSES_ACROSS': 'exchange', 'TRANSPORTS_ACROSS': 'exchange', 'SPERM_FLOW_TO': 'flow', 'OOCYTE_FLOW_TO': 'flow',
    'DIFFERENTIATES_INTO': 'cellular', 'ATTACHES_TO': 'structural', 'MIGRATES_TO': 'cellular', 'REGENERATES': 'cellular', 'DEGRADES': 'cellular', 'REMODELS': 'cellular',
    'BINDS_TO': 'molecular', 'ACTIVATES': 'functional', 'INHIBITS': 'functional', 'CATALYZES': 'molecular', 'REGULATES': 'functional', 'CONVERTS_TO': 'molecular',
    'ARTICULATES_WITH': 'musculoskeletal', 'ORIGIN_ATTACHMENT': 'musculoskeletal', 'INSERTION_ATTACHMENT': 'musculoskeletal', 'CONTRACTS_TO_MOVE': 'musculoskeletal',
}
FLOW_RELS = {k for k, v in REL_CLASS.items() if v in ('vascular_flow', 'flow', 'neural_signal', 'exchange', 'cellular')} | {'ACTIVATES', 'INHIBITS', 'REGULATES', 'CONVERTS_TO', 'BINDS_TO', 'CONTRACTS_TO_MOVE'}
# Uberon 관계 → (우리 관계, 방향 뒤집기)
UBERON_MAP = {'branching_part_of': ('BRANCHES_INTO', True), 'connecting_branch_of': ('BRANCHES_INTO', True), 'tributary_of': ('MERGES_INTO', False),
              'vessel_supplies_blood_to': ('SUPPLIES', False), 'vessel_drains_blood_from': ('DRAINS', False), 'innervates': ('INNERVATES', False),
              'innervated_by': ('INNERVATES', True), 'has_muscle_origin': ('ORIGIN_ATTACHMENT', False), 'has_muscle_insertion': ('INSERTION_ATTACHMENT', False),
              'continuous_with': ('CONTINUOUS_WITH', False), 'channels_into': ('FLOW', False), 'channels_from': ('FLOW', True), 'connected_to': ('CONNECTED_TO', False),
              'attaches_to': ('ATTACHES_TO', False), 'proximally_connected_to': ('CONNECTED_TO', False), 'distally_connected_to': ('CONNECTED_TO', False)}
FLOW_OF_SYSTEM = {'cardiovascular': 'BLOOD_FLOW_TO', 'respiratory': 'AIR_FLOW_TO', 'digestive': 'DIGESTIVE_FLOW_TO', 'urinary': 'URINE_FLOW_TO', 'lymphatic_immune': 'LYMPH_FLOW_TO'}
ENTITY_OF_REL = {'BLOOD_FLOW_TO': ['blood'], 'BRANCHES_INTO': ['blood'], 'MERGES_INTO': ['blood'], 'AIR_FLOW_TO': ['air'], 'DIGESTIVE_FLOW_TO': ['bolus', 'chyme', 'feces'],
                 'URINE_FLOW_TO': ['filtrate', 'urine'], 'LYMPH_FLOW_TO': ['lymph', 'tissue fluid'], 'SIGNAL_TO': ['action potential']}
NET_OF_SYSTEM = {'cardiovascular': 'CARDIOVASCULAR', 'respiratory': 'RESPIRATORY', 'digestive': 'DIGESTIVE', 'urinary': 'URINARY', 'lymphatic_immune': 'LYMPHATIC',
                 'nervous': 'NEURAL', 'endocrine': 'ENDOCRINE', 'skeletal': 'MUSCULOSKELETAL', 'muscular': 'MUSCULOSKELETAL', 'integumentary': 'INTEGUMENTARY', 'reproductive': 'REPRODUCTIVE'}
NET_FILE = {'CARDIOVASCULAR': 'cardiovascular', 'RESPIRATORY': 'respiratory', 'DIGESTIVE': 'digestive', 'URINARY': 'urinary', 'LYMPHATIC': 'lymphatic', 'IMMUNE': 'lymphatic',
            'NEURAL': 'nervous', 'ENDOCRINE': 'endocrine', 'MUSCULOSKELETAL': 'musculoskeletal', 'INTEGUMENTARY': 'integumentary', 'REPRODUCTIVE': 'reproductive', 'STRUCTURAL': 'structural'}


def slug(s):
    return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')


def main():
    concepts = common.load_concepts()
    by_name = {}
    by_uberon = {}
    for c in concepts.values():
        for t in [c.get('name_en')] + list(c.get('synonyms_en') or []):
            if t:
                by_name.setdefault(t.lower(), c)
        if c.get('uberon_id'):
            by_uberon[c['uberon_id']] = c
    micro = {m['id']: m for m in json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'micro', 'index.json'), encoding='utf-8'))['models']}
    refs = dict(EVID['refs'])
    for k, r in SRC['extra_refs'].items():
        refs.setdefault(k, r)
    nodes = {}

    def node_of(spec, system_hint=None):
        name, ko = (spec if isinstance(spec, list) else [spec, None])
        c = by_name.get(name.lower())
        if c:
            nid = c['anatomical_id']
            if nid not in nodes:
                nodes[nid] = {'id': nid, 'name_en': c['name_en'], 'name_ko': c.get('name_ko') or ko or c['name_en'], 'systems': c.get('anatomical_systems') or [], 'in_registry': True,
                              'model_status': c.get('model_status'), 'laterality': c.get('laterality'), 'level': c.get('anatomical_level'), 'micro': []}
            if ko and not nodes[nid]['name_ko']:
                nodes[nid]['name_ko'] = ko
            return nid
        nid = 'cx.' + slug(name)
        if nid not in nodes:
            nodes[nid] = {'id': nid, 'name_en': name, 'name_ko': ko or name, 'systems': [system_hint] if system_hint else [], 'in_registry': False,
                          'model_status': 'NONE', 'laterality': None, 'level': 'FUNCTIONAL_POINT', 'micro': [],
                          'note': 'Registry에 같은 이름 개념 없음 — 연결망용 논리 노드(교재·강의 근거 이름)'}
        return nid

    edges = []
    seen = set()

    def add_edge(src, tgt, rel, net, entities, source, refs_, path=None, gate=None, note=None, label=None, direction='FORWARD', status=None, scale=None):
        if src == tgt:
            return None
        key = (src, tgt, rel, net)
        if key in seen:
            for e in edges:
                if (e['source_anatomical_id'], e['target_anatomical_id'], e['relationship_type'], e['network_type']) == key:
                    for r in refs_:
                        if r not in e['source_reference_ids']:
                            e['source_reference_ids'].append(r)
                    if path and not e['path_id']:
                        e['path_id'] = path
            return None
        seen.add(key)
        eid = f'e.{len(edges) + 1:05d}'
        rc = REL_CLASS.get(rel, 'functional')
        if net == 'STRUCTURAL' and rc in ('vascular_flow', 'flow'):
            rc = 'structural'
        e = {'edge_id': eid, 'source_anatomical_id': src, 'target_anatomical_id': tgt, 'relationship_type': rel, 'relationship_class': rc,
             'network_type': net, 'direction': direction, 'source_port_id': None, 'target_port_id': None, 'path_id': path, 'gate_id': gate,
             'accepted_entity_types': entities, 'required_conditions': [], 'blocking_conditions': [], 'scale_transition': scale,
             'biological_state_dependencies': [], 'source': source, 'source_reference_ids': list(refs_), 'label': label,
             'verification_status': status or ('TEXTBOOK_CHECKED' if any(r[0] in refs and refs[r[0]]['source_type'] == 'TEXTBOOK' for r in refs_) else
                                               'LECTURE_CHECKED' if any(r[0] in refs for r in refs_) else 'SOURCE_INSUFFICIENT'),
             'geometry_status': None, 'limitations': note}
        edges.append(e)
        return e

    # ---------- 1) 교재·강의 근거 연결망 ----------
    audit = []
    curated_net = {}
    for net in SRC['networks']:
        nt = net['network_type']
        rel = net.get('flow_name') or net['relationship']
        ev = [tuple(x) for x in net['evidence']]
        edge_ev = {k: [tuple(x) for x in v] for k, v in net.get('edge_evidence', {}).items()}
        sysh = {'CARDIOVASCULAR': 'cardiovascular', 'RESPIRATORY': 'respiratory', 'DIGESTIVE': 'digestive', 'URINARY': 'urinary', 'LYMPHATIC': 'lymphatic_immune',
                'NEURAL': 'nervous', 'ENDOCRINE': 'endocrine', 'REPRODUCTIVE': 'reproductive', 'IMMUNE': 'lymphatic_immune', 'MUSCULOSKELETAL': 'muscular'}.get(nt)
        pairs = []
        if net.get('chain'):
            ch = net['chain']
            for i in range(len(ch) - 1):
                pairs.append((ch[i], ch[i + 1], None, None, rel, None))
        for b in net.get('branches', []):
            pairs.append((b[0], b[1], None, None, rel, b[2]))
        for ed in net.get('edges', []):
            lab = ed[2] if net.get('hormone_edges') else None
            path = None if net.get('hormone_edges') else ed[2]
            ent = ed[3] if len(ed) > 3 else None
            pairs.append((ed[0], ed[1], path, ent, rel, lab))
        for x in net.get('extra_edges', []):
            pairs.append((x[0], x[1], None, None, x[2], None, [tuple(r) for r in x[3]]))
        curated_net[net['id']] = []
        for pr in pairs:
            a, b = pr[0], pr[1]
            an = a[0] if isinstance(a, list) else a
            bn = b[0] if isinstance(b, list) else b
            k = f'{an}>{bn}'
            r = (net.get('edge_rel') or {}).get(k, pr[4])
            refs_ = pr[6] if len(pr) > 6 else (edge_ev.get(k) or ev)
            refs_ = [x for x in refs_ if x[0] != '-'] or []
            missing_note = '; '.join(x[1] for x in (edge_ev.get(k) or []) if x[0] == '-')
            path = pr[2] or (net.get('paths') or {}).get(k)
            s, t = node_of(a, sysh), node_of(b, sysh)
            gate = (net.get('gates') or {}).get(bn) or (net.get('gates') or {}).get(an)
            ent = pr[3] or net['entity'] or ENTITY_OF_REL.get(r)   # 교재 연결망이 정한 매체(예: 기계 자극 → 털세포에서 활동전위로)가 우선
            e = add_edge(s, t, r, nt, ent, 'curated:' + net['id'], refs_, path=path, gate=gate,
                         note=(missing_note or None) if not pr[5] or net.get('hormone_edges') else pr[5] + (('; ' + missing_note) if missing_note else ''),
                         label=pr[5] if net.get('hormone_edges') else None, status=None if refs_ else 'SOURCE_INSUFFICIENT')
            if e:
                curated_net[net['id']].append(e['edge_id'])
                audit.append([net['id'], e['edge_id'], nodes[s]['name_ko'], r, nodes[t]['name_ko'], e['verification_status'],
                              ' / '.join(f"{refs[x[0]]['label'] if x[0] in refs else x[0]} {x[1]}" for x in refs_) or '-', missing_note or ''])
        for nm, mid in (net.get('micro') or {}).items():
            nid = node_of([nm, None], sysh)
            if mid in micro and mid not in nodes[nid]['micro']:
                nodes[nid]['micro'].append(mid)

    # ---------- 2) Uberon 공식 관계 ----------
    obo = os.path.join(ROOT, 'raw-data', 'uberon', 'human-view.obo')
    uber_count = defaultdict(int)
    if os.path.exists(obo):
        cur = None
        for line in open(obo, encoding='utf-8'):
            if line.startswith('[Term]'):
                cur = None
            elif line.startswith('id: UBERON:'):
                cur = line.split()[1]
            elif line.startswith('relationship: ') and cur:
                m = re.match(r'relationship: (\S+) (UBERON:\d+)(.*)', line)
                if not m or m.group(1) not in UBERON_MAP or 'gci_' in m.group(3):
                    continue
                a, b = by_uberon.get(cur), by_uberon.get(m.group(2))
                if not a or not b:
                    continue
                rel, rev = UBERON_MAP[m.group(1)]
                if rev:
                    a, b = b, a
                sysa = (a.get('anatomical_systems') or ['unassigned'])[0]
                if rel == 'FLOW':
                    rel = FLOW_OF_SYSTEM.get(sysa)
                    if not rel:
                        continue
                net = 'MUSCULOSKELETAL' if rel in ('ORIGIN_ATTACHMENT', 'INSERTION_ATTACHMENT') else 'NEURAL' if rel == 'INNERVATES' else \
                    'CARDIOVASCULAR' if rel in ('BRANCHES_INTO', 'MERGES_INTO', 'SUPPLIES', 'DRAINS') and sysa == 'cardiovascular' else NET_OF_SYSTEM.get(sysa, 'STRUCTURAL')
                if rel in ('CONTINUOUS_WITH', 'CONNECTED_TO', 'ATTACHES_TO'):
                    net = 'STRUCTURAL'
                for c in (a, b):
                    if c['anatomical_id'] not in nodes:
                        nodes[c['anatomical_id']] = {'id': c['anatomical_id'], 'name_en': c['name_en'], 'name_ko': c.get('name_ko') or c['name_en'], 'systems': c.get('anatomical_systems') or [],
                                                     'in_registry': True, 'model_status': c.get('model_status'), 'laterality': c.get('laterality'), 'level': c.get('anatomical_level'), 'micro': []}
                notes = re.search(r'notes="([^"]*)"', m.group(3))
                ents = ENTITY_OF_REL.get(rel, [])
                if rel in ('BRANCHES_INTO', 'MERGES_INTO'):
                    # 분지·합류의 이동 매체는 계통에 따름. 신경·뼈 등의 '가지'는 이동이 아니라 구조 관계
                    ents = {'cardiovascular': ['blood'], 'respiratory': ['air'], 'lymphatic_immune': ['lymph']}.get(sysa, [])
                    if not ents:
                        net = 'STRUCTURAL'
                e = add_edge(a['anatomical_id'], b['anatomical_id'], rel, net, ents, 'uberon:' + m.group(1), [],
                             note=('Uberon notes: ' + notes.group(1)) if notes else None, status='SOURCE_FOUND',
                             direction='UNDIRECTED' if rel in ('CONTINUOUS_WITH', 'CONNECTED_TO') else 'FORWARD')
                if e:
                    uber_count[rel] += 1

    # ---------- 3) 노드에 미세 장면(Atlas 부모) 연결 ----------
    for m in micro.values():
        for p in m.get('parents', []):
            if p.startswith('atlas:') and p[6:] in nodes and m['id'] not in nodes[p[6:]]['micro']:
                nodes[p[6:]]['micro'].append(m['id'])

    # ---------- 4) 기존 3D 경로 ----------
    paths = {}
    for f in ('paths.json', 'paths-branches.json'):
        d = json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'cardiovascular', f), encoding='utf-8'))
        for p in d['paths']:
            paths[p['path_id']] = {'path_id': p['path_id'], 'name_ko': p.get('name_ko'), 'scene_id': 'anatomy_cardiovascular', 'file': 'content/anatomy/cardiovascular/' + f,
                                   'verification_status': p.get('verification_status'), 'checkpoints': [c.get('checkpoint_id') for c in p.get('checkpoints', [])],
                                   'lazy_assets': d.get('requires_assets', []), 'edges': []}
    # 05-D 새 중심선(Atlas 장면)
    tp = os.path.join(OUT, 'paths', 'traced-atlas.json')
    if os.path.exists(tp):
        td = json.load(open(tp, encoding='utf-8'))
        for p in td['paths']:
            paths[p['path_id']] = {'path_id': p['path_id'], 'name_ko': p['name_ko'], 'scene_id': 'atlas', 'file': 'content/anatomy/connectivity/paths/traced-atlas.json',
                                   'verification_status': p['verification_status'], 'checkpoints': [], 'lazy_assets': td['requires_assets'], 'edges': [], 'new_in_05d': True,
                                   'geometry_check': p.get('geometry_check'), 'method': p.get('method')}
    # 같은 콩팥동맥 관계에 왼쪽 경로도 대안으로 기록
    for e in edges:
        nd_s, nd_t = nodes[e['source_anatomical_id']], nodes[e['target_anatomical_id']]
        if e['path_id'] and e['path_id'] in paths:
            paths[e['path_id']]['edges'].append(e['edge_id'])
            st = paths[e['path_id']]['verification_status']
            e['geometry_status'] = {'GEOMETRY_CHECKED': 'GEOMETRY_CHECKED', 'APPROXIMATE': 'APPROXIMATE_PATH'}.get(st, 'APPROXIMATE_PATH')
        elif e['relationship_class'] in ('structural', 'vascular_function', 'neural_function', 'musculoskeletal') and e['relationship_type'] != 'CONTRACTS_TO_MOVE':
            e['geometry_status'] = 'NOT_A_PATH'
        elif nd_s.get('micro') or nd_t.get('micro'):
            e['geometry_status'] = 'CONCEPTUAL_PATH'
        elif nd_s['model_status'] in ('INTEGRATED',) and nd_t['model_status'] in ('INTEGRATED',):
            e['geometry_status'] = 'MODEL_AVAILABLE'
        else:
            e['geometry_status'] = 'LOGICAL_ONLY'
        if e['relationship_class'] == 'exchange' or e['scale_transition']:
            pass
        mt = [x for x in nd_s.get('micro', []) + nd_t.get('micro', [])]
        if mt and e['relationship_class'] in ('vascular_flow', 'flow', 'exchange', 'neural_signal'):
            e['scale_transition'] = {'micro_scenes': sorted(set(mt)), 'kind': 'INDEPENDENT_MICRO_SCENE(공간 정합 아님)'}

    # ---------- 5) Gate·Interface·병태 ----------
    gates = []
    for g in SRC['gates']:
        nid = node_of([g['structure'], None])
        gates.append({'gate_id': g['gate_id'], 'anatomical_id': nid, 'name_ko': nodes[nid]['name_ko'], 'open_condition': g['open_condition'], 'close_condition': g['close_condition'],
                      'allowed_direction': g['allowed_direction'], 'accepted_entity_types': g['entities'], 'biological_state_dependencies': [g['state']] if g.get('state') else [],
                      'animation_ids': [g['animation']] if g.get('animation') else [], 'source_reference_ids': [x for x in g['evidence'] if x[0] != '-'],
                      'limitations': g.get('limitations') or ('근거 자료 미확인' if all(x[0] == '-' for x in g['evidence']) else None),
                      'model': 'state-only(개폐 상태 모델 — 실제 판막·조임근 변형 아님)'})
    gate_ids = {g['gate_id'] for g in gates}
    for e in edges:
        if e['gate_id'] and e['gate_id'] in gate_ids:
            e['required_conditions'].append('gate_open:' + e['gate_id'])
    interfaces = []
    for it in SRC['interfaces']:
        s, t = node_of([it['source'], None]), node_of([it['target'], None])
        interfaces.append({'interface_id': it['interface_id'], 'source_compartment': s, 'target_compartment': t, 'source_name_ko': nodes[s]['name_ko'], 'target_name_ko': nodes[t]['name_ko'],
                           'barrier_structure': it['barrier_model'], 'barrier_model_available': it['barrier_model'] in micro, 'transport_type': it['transport'],
                           'accepted_entities': it['entities'], 'blocked_entities': it.get('blocked', []), 'direction': it['direction'], 'required_conditions': it['conditions'],
                           'state_dependencies': it.get('state', []), 'animation_ids': [it['animation']] if it.get('animation') else [], 'transforms': it.get('transforms'),
                           'source_reference_ids': [x for x in it['evidence'] if x[0] != '-'], 'limitations': it.get('limitations'),
                           'verification_status': 'LECTURE_CHECKED' if any(x[0] != '-' for x in it['evidence']) else 'SOURCE_INSUFFICIENT'})
        bidir = ('↔' in it['direction']) or (it['direction'].count('→') >= 2 and '/' not in it['direction'] and ',' in it['direction'])
        ee = add_edge(s, t, it['transport'], 'EXCHANGE', it['entities'], 'curated:' + it['interface_id'], [tuple(x) for x in it['evidence'] if x[0] != '-'],
                      note='교환 인터페이스 ' + it['interface_id'] + ' — 장벽 ' + it['barrier_model'], status=None if any(x[0] != '-' for x in it['evidence']) else 'SOURCE_INSUFFICIENT',
                      direction='BIDIRECTIONAL' if bidir else 'FORWARD')
        if ee:
            ee['blocking_conditions'] = ['blocked_entity:' + b for b in it.get('blocked', [])]
    pathology = json.loads(json.dumps(SRC['pathology_states']))
    for st in pathology:
        for a in st['affects']:
            if a.get('match'):
                an, bn = a['match'].split('>')
                ia, ib = by_name.get(an.lower()), by_name.get(bn.lower())
                ida = ia['anatomical_id'] if ia else 'cx.' + slug(an)
                idb = ib['anatomical_id'] if ib else 'cx.' + slug(bn)
                a['edge_ids'] = [e['edge_id'] for e in edges if e['source_anatomical_id'] == ida and e['target_anatomical_id'] == idb]

    # ---------- 6) Port·Junction ----------
    ports = {}
    outs, ins = defaultdict(list), defaultdict(list)
    for e in edges:
        if e['relationship_class'] not in ('vascular_flow', 'flow', 'exchange'):
            continue
        medium = (e['accepted_entity_types'] or ['unknown'])[0]
        for side, nid, d in (('source', e['source_anatomical_id'], 'out'), ('target', e['target_anatomical_id'], 'in')):
            pid = f"{nid}.{d}.{slug(medium)}"
            if pid not in ports:
                ports[pid] = {'port_id': pid, 'anatomical_id': nid, 'port_type': {'blood': 'BLOOD', 'air': 'AIRWAY', 'bolus': 'DIGESTIVE', 'chyme': 'DIGESTIVE', 'filtrate': 'URINE',
                              'urine': 'URINE', 'lymph': 'LYMPH', 'tissue fluid': 'LYMPH', 'sperm': 'DUCT', 'oocyte': 'DUCT', 'bile': 'SECRETION_DUCT', 'pancreatic juice': 'SECRETION_DUCT'}.get(medium, 'EXCHANGE'),
                              'direction': 'OUTLET' if d == 'out' else 'INLET', 'coordinate_frame': None, 'anchor_id': None, 'connected_port_ids': [],
                              'accepted_entity_types': list(e['accepted_entity_types']), 'gate_id': e['gate_id'] if d == 'in' else None, 'source': e['source'],
                              'verification_status': 'LOGICAL_PORT'}
            else:
                for x in e['accepted_entity_types']:
                    if x not in ports[pid]['accepted_entity_types']:
                        ports[pid]['accepted_entity_types'].append(x)
            e[side + '_port_id'] = pid
        ports[e['source_port_id']]['connected_port_ids'].append(e['target_port_id'])
        ports[e['target_port_id']]['connected_port_ids'].append(e['source_port_id'])
        outs[e['source_anatomical_id']].append(e)
        ins[e['target_anatomical_id']].append(e)
        if e['path_id'] in paths:
            cps = paths[e['path_id']]['checkpoints']
            if cps:
                ports[e['source_port_id']].update({'anchor_id': cps[0], 'coordinate_frame': 'bp3d (anatomy_cardiovascular)', 'verification_status': 'ANCHOR_AVAILABLE'})
                ports[e['target_port_id']].update({'anchor_id': cps[-1], 'coordinate_frame': 'bp3d (anatomy_cardiovascular)', 'verification_status': 'ANCHOR_AVAILABLE'})
    junctions = []
    for nid in set(outs) | set(ins):
        o = [x for x in outs[nid] if x['relationship_class'] != 'exchange']
        i = [x for x in ins[nid] if x['relationship_class'] != 'exchange']
        if len(o) > 1 or len(i) > 1:
            junctions.append({'junction_id': 'j.' + nid, 'anatomical_id': nid, 'name_ko': nodes[nid]['name_ko'], 'kind': 'BRANCH' if len(o) > 1 and len(i) <= 1 else 'MERGE' if len(i) > 1 and len(o) <= 1 else 'BRANCH_AND_MERGE',
                              'inbound_edges': [x['edge_id'] for x in i], 'outbound_edges': [x['edge_id'] for x in o]})

    # ---------- 7) 쓰기 ----------
    by_net = defaultdict(list)
    for e in edges:
        by_net[NET_FILE.get(e['network_type'], 'exchange' if e['network_type'] == 'EXCHANGE' else 'structural')].append(e)
    for k, es in by_net.items():
        ids = {x['source_anatomical_id'] for x in es} | {x['target_anatomical_id'] for x in es}
        common.jdump(os.path.join(OUT, 'networks', k + '.json'), {'network': k, 'note': '05-D 연결망. 관계 종류와 이동 매체를 구분한다. Uberon 관계는 SOURCE_FOUND(DB 출처), 교재·강의 관계는 TEXTBOOK/LECTURE_CHECKED.',
                                                                   'nodes': [nodes[i] for i in sorted(ids)], 'edges': es})
    common.jdump(os.path.join(OUT, 'ports', 'ports.json'), {'ports': sorted(ports.values(), key=lambda p: p['port_id'])})
    common.jdump(os.path.join(OUT, 'junctions', 'junctions.json'), {'junctions': junctions})
    common.jdump(os.path.join(OUT, 'gates', 'gates.json'), {'gates': gates})
    common.jdump(os.path.join(OUT, 'interfaces', 'interfaces.json'), {'interfaces': interfaces})
    common.jdump(os.path.join(OUT, 'paths', 'paths.json'), {'note': '실제 3D 경로: 기존 STEP 04 경로 22개(심혈관 장면) + 05-D 새 중심선(Atlas, traced-atlas.json). 나머지 연결은 LOGICAL_ONLY·CONCEPTUAL_PATH.', 'paths': list(paths.values())})
    scale = []
    for nid, n in nodes.items():
        for mid in n.get('micro', []):
            scale.append({'from': nid, 'from_name_ko': n['name_ko'], 'to': mid, 'to_name_ko': micro[mid]['ko'], 'to_level': micro[mid]['level'],
                          'registration': 'INDEPENDENT_SCENE(교육용 독립 장면 — 실제 공간 정합 아님)', 'scene_url': f'explorer.html?scene=micro&id={mid}'})
    common.jdump(os.path.join(OUT, 'scale-links', 'scale-links.json'), {'links': scale})
    common.jdump(os.path.join(OUT, 'pathology', 'states.json'), {'note': '정상 그래프를 덮어쓰지 않는 상태별 변경. test_only 상태는 엔진 시험용이다.', 'states': pathology})
    # Python 실행용 압축 그래프(Route Finder) — 흐름·신호·교환·기능 관계만(구조 관계 제외)
    rt_nodes = {nid: [n['name_ko'] or n['name_en'], (n['systems'] or [''])[0], n['model_status'] or 'NONE', n.get('laterality') or '', n['micro'][:3]] for nid, n in nodes.items()}
    # 교재·강의 연결망이 같은 두 구조 사이를 더 자세히(중간 구조·Gate 포함) 정의했으면 Uberon 직접 흐름 간선은 탐색에서 뺀다(카탈로그에는 SUPERSEDED로 남김)
    curated_nodes = defaultdict(set)
    for e in edges:
        if e['source'].startswith('curated'):
            curated_nodes[e['network_type']].add(e['source_anatomical_id'])
            curated_nodes[e['network_type']].add(e['target_anatomical_id'])
    for e in edges:
        if e['source'].startswith('uberon') and e['relationship_class'] in ('vascular_flow', 'flow') and                 e['source_anatomical_id'] in curated_nodes[e['network_type']] and e['target_anatomical_id'] in curated_nodes[e['network_type']]:
            e['superseded_by_curated'] = True
            e['limitations'] = ((e['limitations'] + '; ') if e['limitations'] else '') + 'SUPERSEDED: 교재·강의 연결망이 같은 구간을 더 자세히 정의 — 탐색에서 제외'
    rt_edges = []
    for e in edges:
        if e.get('superseded_by_curated'):
            continue
        if e['relationship_class'] == 'structural':
            continue
        if e['relationship_type'] in FLOW_RELS or e['relationship_class'] in ('exchange',):
            rt_edges.append([e['edge_id'], e['source_anatomical_id'], e['target_anatomical_id'], e['relationship_type'], e['network_type'],
                             list(e['accepted_entity_types']), e['path_id'] or '', e['gate_id'] or '', e['verification_status'], e['geometry_status'], 1 if e['scale_transition'] else 0,
                             1 if e['direction'] == 'BIDIRECTIONAL' else 0])
    used = {x[1] for x in rt_edges} | {x[2] for x in rt_edges}
    common.jdump(os.path.join(OUT, 'runtime', 'graph.json'), {'version': 1, 'note': 'Route Finder 입력(Python). [id, 출발, 도착, 관계, 연결망, 매체, path, gate, 검증, 기하, 장면전환, 양방향]',
                                                              'nodes': {k: v for k, v in rt_nodes.items() if k in used}, 'edges': rt_edges,
                                                              'gates': {g['gate_id']: [g['anatomical_id'], g['accepted_entity_types']] for g in gates},
                                                              'pathology': {p['state_id']: p['affects'] for p in pathology}}, compact=True)
    # 구조별 관계 색인(Explorer 정보 패널: 공급·배액·신경 지배·흐름·부착·교환). [관계, 상대 id, 상대 이름, 방향(out/in), 검증, 기하, path, 출처]
    rel_index = defaultdict(list)
    for e in edges:
        if e['relationship_type'] in ('IS_A', 'PART_OF', 'HAS_PART'):
            continue
        s_, t_ = e['source_anatomical_id'], e['target_anatomical_id']
        sup = 1 if e.get('superseded_by_curated') else 0
        rel_index[s_].append([e['relationship_type'], t_, nodes[t_]['name_ko'], 'out', e['verification_status'], e['geometry_status'], e['path_id'] or '', e['source'].split(':')[0], e['edge_id'], sup, e.get('label') or ''])
        rel_index[t_].append([e['relationship_type'], s_, nodes[s_]['name_ko'], 'in', e['verification_status'], e['geometry_status'], e['path_id'] or '', e['source'].split(':')[0], e['edge_id'], sup, e.get('label') or ''])
    common.jdump(os.path.join(OUT, 'runtime', 'relations.json'), {'version': 1, 'note': '[관계, 상대 id, 상대 이름, out/in, 검증, 기하, path, 출처, edge, 대체됨, 라벨]',
                                                                  'names': {k: n['name_ko'] for k, n in nodes.items()}, 'relations': rel_index}, compact=True)
    # ---------- 8) 문서 ----------
    rel_counts = defaultdict(int)
    for e in edges:
        rel_counts[(e['network_type'], e['relationship_type'], e['source'].split(':')[0])] += 1
    manifest = {'generated': common.TODAY, 'generated_by': 'tools/anatomy/make_connectivity.py',
                'counts': {'nodes': len(nodes), 'nodes_not_in_registry': sum(1 for n in nodes.values() if not n['in_registry']), 'edges': len(edges),
                           'edges_curated': sum(1 for e in edges if e['source'].startswith('curated')), 'edges_uberon': sum(1 for e in edges if e['source'].startswith('uberon')),
                           'edges_with_3d_path': sum(1 for e in edges if e['path_id'] in paths), 'paths_3d': len(paths),
                           'paths_geometry_checked': sum(1 for p in paths.values() if p['verification_status'] == 'GEOMETRY_CHECKED'),
                           'paths_lumen_validated': 0, 'ports': len(ports), 'ports_with_anchor': sum(1 for p in ports.values() if p['anchor_id']), 'junctions': len(junctions),
                           'gates': len(gates), 'interfaces': len(interfaces), 'scale_links': len(scale), 'pathology_states': len(pathology), 'expert_reviewed': 0},
                'by_network': {}, 'uberon_relations_imported': dict(uber_count), 'curated_networks': {k: len(v) for k, v in curated_net.items()},
                'files': sorted(os.path.relpath(os.path.join(dp, f), ROOT).replace('\\', '/') for dp, _, fs in os.walk(OUT) for f in fs)}
    for e in edges:
        b = manifest['by_network'].setdefault(e['network_type'], {'edges': 0, 'textbook_or_lecture': 0, 'uberon': 0, 'with_3d_path': 0})
        b['edges'] += 1
        b['textbook_or_lecture'] += e['verification_status'] in ('TEXTBOOK_CHECKED', 'LECTURE_CHECKED')
        b['uberon'] += e['source'].startswith('uberon')
        b['with_3d_path'] += e['path_id'] in paths
    common.jdump(os.path.join(OUT, 'manifests', 'manifest.json'), manifest)
    common.jdump(os.path.join(DOCS, 'ANATOMICAL_NETWORK_MANIFEST.json'), manifest)
    with open(os.path.join(DOCS, 'ANATOMICAL_RELATIONSHIP_CATALOG.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['edge_id', 'source_id', 'source_ko', 'relationship_type', 'relationship_class', 'target_id', 'target_ko', 'network_type', 'direction', 'entities', 'path_id', 'gate_id',
                    'scale_transition', 'source', 'reference', 'verification_status', 'geometry_status', 'limitations'])
        for e in edges:
            w.writerow([e['edge_id'], e['source_anatomical_id'], nodes[e['source_anatomical_id']]['name_ko'], e['relationship_type'], e['relationship_class'], e['target_anatomical_id'],
                        nodes[e['target_anatomical_id']]['name_ko'], e['network_type'], e['direction'], ';'.join(e['accepted_entity_types']), e['path_id'] or '', e['gate_id'] or '',
                        ';'.join((e['scale_transition'] or {}).get('micro_scenes', [])), e['source'],
                        ' / '.join(f"{x[0]} {x[1]}" for x in e['source_reference_ids']), e['verification_status'], e['geometry_status'], e['limitations'] or ''])
    common.jdump(os.path.join(DOCS, 'ANATOMICAL_PORT_REGISTRY.json'), {'note': 'Port: 이동 매체별 진입·종료점. anchor_id가 있으면 기존 3D 경로 Checkpoint, 없으면 논리 Port.', 'ports': sorted(ports.values(), key=lambda p: p['port_id'])})
    common.jdump(os.path.join(DOCS, 'ANATOMICAL_INTERFACE_REGISTRY.json'), {'interfaces': interfaces})
    common.jdump(os.path.join(DOCS, 'ANATOMICAL_GATE_REGISTRY.json'), {'gates': gates})
    with open(os.path.join(DOCS, 'TEXTBOOK_CONNECTIVITY_AUDIT.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['network', 'edge_id', 'source_ko', 'relationship', 'target_ko', 'verification_status', 'evidence(자료 별칭·쪽·그림)', 'unverified_note'])
        w.writerows(audit)
    # 의학 근거 레지스트리(05-C+ 생성본)에 연결망 근거를 더한다(make_evidence_registry.py 다음에 실행)
    regp = os.path.join(DOCS, 'MEDICAL_EVIDENCE_REGISTRY.json')
    if os.path.exists(regp):
        reg = json.load(open(regp, encoding='utf-8'))
        ce = []
        for e in edges:
            if not e['source'].startswith('curated'):
                continue
            for r in (e['source_reference_ids'] or [('-', '')]):
                rr = refs.get(r[0], {})
                ce.append({'evidence_id': 'evc.' + e['edge_id'], 'reference_id': rr.get('reference_id'), 'source_type': rr.get('source_type'), 'source_file': rr.get('label'),
                           'subject': rr.get('subject'), 'page': r[1] if str(r[1]).startswith('p') else None, 'figure_number': r[1] if '그림' in str(r[1]) or '표' in str(r[1]) else None,
                           'lecture_timestamp': '80:51' if r[0] == 'R.ET' else None, 'checked_claim': f"{nodes[e['source_anatomical_id']]['name_ko']} {e['relationship_type']} {nodes[e['target_anatomical_id']]['name_ko']}",
                           'applicable_conditions': e['required_conditions'], 'anatomical_ids': [e['source_anatomical_id'], e['target_anatomical_id']], 'relationship_ids': [e['edge_id']],
                           'mechanism_ids': [e['source'][8:]], 'limitations': e['limitations'], 'review_status': e['verification_status'] if r[0] != '-' else 'SOURCE_INSUFFICIENT'})
        reg['connectivity_entries'] = ce
        reg['connectivity_note'] = '05-D 연결망 관계의 근거(교재·강의 연결망만). Uberon 관계는 DB 출처(SOURCE_FOUND)이며 교재 대조가 아니다.'
        json.dump(reg, open(regp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(manifest['counts'], ensure_ascii=False))
    print('uberon', dict(uber_count))
    print('not in registry', [n['name_en'] for n in nodes.values() if not n['in_registry']][:80])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
