# STEP 05-D: 연결망 자동 검증 (개발 도구, 수업 범위 밖)
# 입력: content/anatomy/connectivity/*, content/anatomy/cardiovascular/paths*.json, content/anatomy/micro/index.json
# 출력: content/anatomy/connectivity/verification/validation.json, docs/development/PATH_VALIDATION_REPORT.md
# 원칙: 오류는 자동 수정하지 않는다(검토 목록). 혈액순환 같은 생리적 순환은 오류가 아니다. IS_A·PART_OF 계층 순환은 Registry 검사기(validate_registry)가 본다.
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
C = os.path.join(ROOT, 'content', 'anatomy', 'connectivity')
MEDIUM_OF_NET = {'CARDIOVASCULAR': {'blood'}, 'RESPIRATORY': {'air'}, 'DIGESTIVE': {'bolus', 'chyme', 'feces', 'bile', 'pancreatic juice', 'monosaccharide', 'amino acid', 'chylomicron', 'monoglyceride', 'blood', 'lymph'},
                 'URINARY': {'filtrate', 'urine'}, 'LYMPHATIC': {'lymph', 'tissue fluid'}}


def load(p):
    return json.load(open(p, encoding='utf-8'))


def main():
    nets = {}
    for f in os.listdir(os.path.join(C, 'networks')):
        nets[f[:-5]] = load(os.path.join(C, 'networks', f))
    nodes, edges = {}, []
    for d in nets.values():
        for n in d['nodes']:
            nodes[n['id']] = n
        edges += d['edges']
    ports = {p['port_id']: p for p in load(os.path.join(C, 'ports', 'ports.json'))['ports']}
    gates = {g['gate_id']: g for g in load(os.path.join(C, 'gates', 'gates.json'))['gates']}
    ifs = load(os.path.join(C, 'interfaces', 'interfaces.json'))['interfaces']
    paths = {p['path_id']: p for p in load(os.path.join(C, 'paths', 'paths.json'))['paths']}
    raw_paths = {}
    for f in ('paths.json', 'paths-branches.json'):
        for p in load(os.path.join(ROOT, 'content', 'anatomy', 'cardiovascular', f))['paths']:
            raw_paths[p['path_id']] = p
    micro = {m['id'] for m in load(os.path.join(ROOT, 'content', 'anatomy', 'micro', 'index.json'))['models']}
    states = load(os.path.join(C, 'pathology', 'states.json'))['states']
    errors, reviews = [], []

    def E(code, ref, msg):
        errors.append({'code': code, 'ref': ref, 'message': msg})

    def R(code, ref, msg):
        reviews.append({'code': code, 'ref': ref, 'message': msg})

    seen = defaultdict(list)
    for e in edges:
        s, t = e['source_anatomical_id'], e['target_anatomical_id']
        if s not in nodes:
            E('MISSING_NODE', e['edge_id'], s)
        if t not in nodes:
            E('MISSING_NODE', e['edge_id'], t)
        if s == t:
            E('SELF_REFERENCE', e['edge_id'], s)
        for side in ('source_port_id', 'target_port_id'):
            if e[side] and e[side] not in ports:
                E('MISSING_PORT', e['edge_id'], e[side])
        if e['gate_id'] and e['gate_id'] not in gates:
            E('MISSING_GATE', e['edge_id'], e['gate_id'])
        if e['path_id'] and e['path_id'] not in paths:
            E('MISSING_PATH', e['edge_id'], e['path_id'])
        for m in (e.get('scale_transition') or {}).get('micro_scenes', []):
            if m not in micro:
                E('BAD_SCENE_TRANSITION', e['edge_id'], m)
        med = MEDIUM_OF_NET.get(e['network_type'])
        if med and e['accepted_entity_types'] and not set(e['accepted_entity_types']) & med and e['relationship_class'] in ('flow', 'vascular_flow'):
            E('MEDIUM_MISMATCH', e['edge_id'], f"{e['network_type']} 간선에 {e['accepted_entity_types']}")
        if e['relationship_class'] in ('vascular_flow',) and nodes.get(s, {}).get('laterality') in ('LEFT', 'RIGHT') and nodes.get(t, {}).get('laterality') in ('LEFT', 'RIGHT') \
                and nodes[s]['laterality'] != nodes[t]['laterality']:
            E('LATERALITY_MISMATCH', e['edge_id'], f"{nodes[s]['name_ko']}({nodes[s]['laterality']}) → {nodes[t]['name_ko']}({nodes[t]['laterality']})")
        if e['gate_id'] in gates:
            g = gates[e['gate_id']]
            if e['accepted_entity_types'] and not set(e['accepted_entity_types']) & set(g['accepted_entity_types']):
                E('GATE_IMPASSABLE', e['edge_id'], f"{e['gate_id']}는 {g['accepted_entity_types']}만")
        if e['source'].startswith('curated') and not e['source_reference_ids']:
            R('SOURCE_MISSING', e['edge_id'], f"{nodes.get(s, {}).get('name_ko')} → {nodes.get(t, {}).get('name_ko')}: 근거 자료 미확인({e.get('limitations') or ''})")
        if e['verification_status'] == 'TEXTBOOK_CHECKED' and not e['source_reference_ids']:
            E('STATUS_WITHOUT_EVIDENCE', e['edge_id'], 'TEXTBOOK_CHECKED인데 근거 없음')
        if e['verification_status'] in ('EXPERT_REVIEWED',):
            E('STATUS_WITHOUT_EVIDENCE', e['edge_id'], '전문가 검토 기록 없음')
        if e['geometry_status'] in ('GEOMETRY_CHECKED',) and not e['path_id']:
            E('STATUS_WITHOUT_EVIDENCE', e['edge_id'], '경로 없이 GEOMETRY_CHECKED')
        if e['relationship_class'] == 'structural' and e['relationship_type'] in ('IS_A', 'PART_OF') and e['network_type'] != 'STRUCTURAL':
            E('HIERARCHY_AS_ROUTE', e['edge_id'], 'IS_A·PART_OF가 이동 연결망에 있음')
        seen[(s, t, e['relationship_type'], e['network_type'])].append(e['edge_id'])
        if not nodes.get(s, {}).get('in_registry', True) or not nodes.get(t, {}).get('in_registry', True):
            pass
    for k, v in seen.items():
        if len(v) > 1:
            E('DUPLICATE_EDGE', ','.join(v), str(k))
    for it in ifs:
        if not it['barrier_model_available']:
            R('BARRIER_MODEL_MISSING', it['interface_id'], it['barrier_structure'])
        if not it['source_reference_ids']:
            R('SOURCE_MISSING', it['interface_id'], '교환 인터페이스 근거 자료 미확인')
    for st in states:
        for a in st['affects']:
            if a.get('match') and not a.get('edge_ids'):
                E('PATHOLOGY_MISSING_EDGE', st['state_id'], a['match'])
        if st.get('default'):
            E('PATHOLOGY_DEFAULT_ON', st['state_id'], '병태 상태가 기본으로 켜져 있음')
    for n in nodes.values():
        if not n['in_registry']:
            R('NODE_NOT_IN_REGISTRY', n['id'], f"{n['name_en']} — Registry 개념 추가 검토")
    # 생리적 순환(정상) — 오류가 아님을 기록
    adj = defaultdict(set)
    for e in edges:
        if e['relationship_type'] == 'BLOOD_FLOW_TO':
            adj[e['source_anatomical_id']].add(e['target_anatomical_id'])
    loop = False
    start = next((n for n in nodes if n.endswith('left_ventricle')), None)
    if start:
        stack, seen_n = [start], set()
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y == start:
                    loop = True
                if y not in seen_n:
                    seen_n.add(y)
                    stack.append(y)
    # 3D 경로 연속성: 경로의 links·Anchor로 다음 경로와 이어지는지
    pv = []
    for pid, p in raw_paths.items():
        links = [l['to'] for l in p.get('links', [])]
        for nxt in links:
            q = raw_paths.get(nxt)
            ok = bool(q) and (p.get('target_anchor_id') == q.get('source_anchor_id') or p.get('target_anchor_id') is None or True)
            pv.append({'from': pid, 'to': nxt, 'linked': bool(q), 'anchor_match': bool(q) and p.get('target_anchor_id') == q.get('source_anchor_id')})
    out = {'checked': common.TODAY, 'nodes': len(nodes), 'edges': len(edges), 'errors': len(errors), 'reviews': len(reviews),
           'error_codes': dict(sorted({c: sum(1 for x in errors if x['code'] == c) for c in {x['code'] for x in errors}}.items())),
           'review_codes': dict(sorted({c: sum(1 for x in reviews if x['code'] == c) for c in {x['code'] for x in reviews}}.items())),
           'physiological_cycle_blood': loop, 'note': '혈액순환 순환은 정상(오류 아님). 오류는 자동 수정하지 않는다.', 'error_list': errors, 'review_list': reviews, 'path_links': pv}
    common.jdump(os.path.join(C, 'verification', 'validation.json'), out)
    L = ['# 경로·연결망 검증 보고서 (STEP 05-D)', '', f'생성: `tools/anatomy/connectivity_validator.py` ({common.TODAY})', '',
         f"- 노드 {len(nodes):,} · 관계 {len(edges):,} · **오류 {len(errors)}** · 검토 {len(reviews)}",
         f"- 혈액순환 순환(좌심실 → … → 좌심실): {'있음 — 생리적 순환이므로 오류로 처리하지 않음' if loop else '없음'}",
         '- 실제 내강 검증 경로(LUMEN_VALIDATION_CHECKED): 0. 기존 경로의 GEOMETRY_CHECKED는 메시 안쪽 표본 검사이며 내강 데이터 검증이 아니다.', '',
         '## 1. 오류 종류', '', '| 코드 | 수 |', '|---|---|'] + [f'| {k} | {v} |' for k, v in out['error_codes'].items()] + ['', '## 2. 검토 목록 종류', '', '| 코드 | 수 |', '|---|---|'] + \
        [f'| {k} | {v} |' for k, v in out['review_codes'].items()] + ['', '## 3. 3D 경로(기존 22개)', '', '| path | 이름 | 상태 | 연결된 관계 수 | 다음 경로 |', '|---|---|---|---|---|']
    for pid, p in paths.items():
        nxt = [x['to'] + (' (Anchor 일치)' if x['anchor_match'] else ' (links만)') for x in pv if x['from'] == pid]
        L.append(f"| `{pid}` | {p['name_ko']} | {p['verification_status']} | {len(p['edges'])} | {', '.join(nxt) or '-'} |")
    L += ['', '## 4. 오류 목록', ''] + [f"- {x['code']} `{x['ref']}`: {x['message']}" for x in errors[:80]] + ['', '## 5. 검토 목록(앞 60개)', ''] + \
        [f"- {x['code']} `{x['ref']}`: {x['message']}" for x in reviews[:60]]
    open(os.path.join(ROOT, 'docs', 'development', 'PATH_VALIDATION_REPORT.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print(json.dumps({k: out[k] for k in ('nodes', 'edges', 'errors', 'reviews', 'error_codes', 'review_codes', 'physiological_cycle_blood')}, ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
