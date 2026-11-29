# STEP 05-D: 기전 지식 그래프 + 기전 요구사항 검사기 (개발 도구, 수업 범위 밖)
# 기존 Anatomy Requirement Resolver(resolve_requirements.py — 용어·구조·모델)를 확장해, 기전마다
#   구조 등록 · 실제 모델 · 미세 모델 · 분자 · 연결 관계(Route Finder로 실제 탐색) · 3D 경로 · 교환 인터페이스 · 상태 변수 · 애니메이션 · 근거 · 전문가 검토
# 를 검사하고 READY / PARTIALLY_READY / MISSING_ASSET / MISSING_CONNECTION / MISSING_PATH / MISSING_ANIMATION / MISSING_RULE / INSUFFICIENT_EVIDENCE / BLOCKED 로 판정한다.
# 자연어 문제만으로 기전을 자동 생성하지 않는다. 필요한 개발 작업을 구체적으로 출력할 뿐이다.
# 입력: tools/anatomy/connectivity/mechanisms.json, content/anatomy/registry/mechanisms/requirements.json, content/anatomy/connectivity/*, content/anatomy/micro/index.json
# 출력: docs/development/MECHANISM_KNOWLEDGE_GRAPH.json, MECHANISM_REQUIREMENTS_REPORT.md, content/physiology/requirements/mechanism-readiness.json
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
sys.path.insert(0, os.path.join(ROOT, 'py'))
import anatomical_graph as G  # noqa: E402
import route_finder as RF  # noqa: E402

ORDER = ['BLOCKED', 'MISSING_CONNECTION', 'MISSING_ASSET', 'INSUFFICIENT_EVIDENCE', 'MISSING_RULE', 'MISSING_PATH', 'MISSING_ANIMATION', 'PARTIALLY_READY', 'READY']


def main(state=None):
    state = state or {'age_group': 'adult'}
    G.load(json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'connectivity', 'runtime', 'graph.json'), encoding='utf-8')))
    names = {}
    for nid, v in G.NODES.items():
        names.setdefault(v[0], nid)
    micro = {m['id']: m for m in json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'micro', 'index.json'), encoding='utf-8'))['models']}
    ifs = {i['interface_id']: i for i in json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'connectivity', 'interfaces', 'interfaces.json'), encoding='utf-8'))['interfaces']}
    gates = {g['gate_id'] for g in json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'connectivity', 'gates', 'gates.json'), encoding='utf-8'))['gates']}
    pstates = {s['state_id'] for s in json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'connectivity', 'pathology', 'states.json'), encoding='utf-8'))['states']}
    svars = {v['variable_id'] for v in json.load(open(os.path.join(ROOT, 'content', 'physiology', 'cardiovascular-model.json'), encoding='utf-8'))['variables']}
    reg = {m['mechanism_id']: m for m in json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'registry', 'mechanisms', 'requirements.json'), encoding='utf-8'))['mechanisms']}
    anim_files = set()
    for d in ('content/animations', 'content/sandbox/micro'):
        for f in os.listdir(os.path.join(ROOT, d)):
            anim_files.add(f)
    src = json.load(open(os.path.join(ROOT, 'tools', 'anatomy', 'connectivity', 'mechanisms.json'), encoding='utf-8'))
    graph, rows = [], []
    for m in src['mechanisms']:
        res = {'checks': {}, 'tasks': []}
        cats = set()
        # 상태 조건(예: 성장판 골화는 성장기에만)
        for k, v in (m.get('requires_state') or {}).items():
            if state.get(k) != v:
                cats.add('BLOCKED')
                res['tasks'].append(f'상태 조건 불일치: {k}={state.get(k)} (필요: {v}) — 실행하지 않음')
        # 연결 경로(Route Finder로 실제 탐색)
        routes = []
        for a, b, ent in m.get('routes', []):
            r = RF.find_route(names.get(a, a), names.get(b, b), {'entity': ent})
            routes.append({'from': a, 'to': b, 'entity': ent, 'ok': r['ok'], 'steps': len(r.get('edges', [])), 'paths_3d': r.get('paths_3d', []),
                           'edges_without_3d_path': len(r.get('edges_without_3d_path', [])), 'scale_transitions': len(r.get('scale_transitions', [])),
                           'overall_verification': r.get('overall_verification'), 'reason': None if r['ok'] else r['reasons'][:2]})
            if not r['ok']:
                cats.add('MISSING_CONNECTION')
                res['tasks'].append(f'연결 없음: {a} → {b} ({ent}) — 근거 자료로 관계를 등록해야 함')
            elif r.get('edges_without_3d_path'):
                cats.add('MISSING_PATH')
            if r['ok'] and r.get('overall_verification') == '근거 부족':
                cats.add('INSUFFICIENT_EVIDENCE')
        if routes and any(r['ok'] and r['edges_without_3d_path'] for r in routes):
            res['tasks'].append('3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)')
        # 미세 모델·분자
        miss_micro = [x for x in m.get('micro', []) if x not in micro]
        miss_mol = [x for x in m.get('molecules', []) if x not in micro]
        if miss_micro or miss_mol:
            cats.add('MISSING_ASSET')
            res['tasks'].append('모델 없음: ' + ', '.join(miss_micro + miss_mol))
        # 인터페이스·Gate·병태
        bad_if = [x for x in m.get('interfaces', []) if x not in ifs]
        weak_if = [x for x in m.get('interfaces', []) if x in ifs and not ifs[x]['source_reference_ids']]
        if bad_if:
            cats.add('MISSING_CONNECTION')
            res['tasks'].append('교환 인터페이스 없음: ' + ', '.join(bad_if))
        if weak_if:
            cats.add('INSUFFICIENT_EVIDENCE')
            res['tasks'].append('교환 인터페이스 근거 미확인: ' + ', '.join(weak_if))
        for g in m.get('gates', []):
            if g not in gates:
                cats.add('MISSING_RULE')
                res['tasks'].append('Gate 없음: ' + g)
        for p in m.get('pathology', []):
            if p not in pstates:
                cats.add('MISSING_RULE')
        # 상태 변수·규칙
        miss_var = [v for v in m.get('state_variables', []) if v not in svars]
        if miss_var:
            cats.add('MISSING_RULE')
            res['tasks'].append('생리 상태 변수 없음: ' + ', '.join(miss_var))
        if m.get('missing_rules'):
            cats.add('MISSING_RULE')
            res['tasks'] += ['규칙·데이터 필요: ' + x for x in m['missing_rules']]
        # 애니메이션
        miss_anim = [a for a in m.get('animations', []) if a not in anim_files]
        if not m.get('animations') or miss_anim:
            cats.add('MISSING_ANIMATION')
            res['tasks'].append('애니메이션·입자 연출 없음' + (': ' + ', '.join(miss_anim) if miss_anim else ''))
        # 근거
        if not m.get('evidence'):
            cats.add('INSUFFICIENT_EVIDENCE')
            res['tasks'].append('교재·강의 근거 없음 — 자료 확인 필요')
        status = 'READY'
        for c in ORDER:
            if c in cats:
                status = c
                break
        if status in ('MISSING_PATH', 'MISSING_ANIMATION') and not ({'BLOCKED', 'MISSING_CONNECTION', 'MISSING_ASSET', 'INSUFFICIENT_EVIDENCE', 'MISSING_RULE'} & cats):
            status = 'PARTIALLY_READY'
        rm = reg.get(m.get('registry_mechanism') or '')
        node = {k: m.get(k) for k in ('mechanism_id', 'test', 'name_ko', 'name_en', 'pattern', 'subjects', 'trigger', 'interfaces', 'micro', 'molecules', 'state_variables', 'animations', 'gates', 'pathology', 'limitations')}
        node.update({'registry_mechanism': m.get('registry_mechanism'), 'required_anatomical_ids_from_registry': [x for s in (rm or {}).get('required_structures', []) for x in s.get('anatomical_ids', [])][:30],
                     'required_routes': routes, 'source_reference_ids': m.get('evidence', []), 'readiness': status, 'issue_categories': sorted(cats), 'development_tasks': res['tasks'],
                     'expert_review': 'NOT_REVIEWED', 'completion_conditions': '경로 도착 + 필수 애니메이션 완료 후 학습 상태 확정(기존 두 단계 처리)'})
        graph.append(node)
        rows.append(node)
    # 기존 31개 기전(Registry 요구사항)도 준비도 요약
    for mid, rm in reg.items():
        if any(g.get('registry_mechanism') == mid for g in graph):
            continue
        graph.append({'mechanism_id': mid, 'name_ko': rm['name_ko'], 'pattern': '/'.join(rm.get('types', [])), 'registry_mechanism': mid, 'required_routes': [],
                      'readiness': 'MISSING_CONNECTION', 'issue_categories': ['MISSING_CONNECTION'], 'development_tasks': ['05-D 시범 기전으로 경로를 아직 정의하지 않음(Registry 요구사항만 있음)'],
                      'expert_review': 'NOT_REVIEWED', 'source_reference_ids': [['비공개 기전 DB', 'references_pages']], 'limitations': None})
    common.jdump(os.path.join(ROOT, 'docs', 'development', 'MECHANISM_KNOWLEDGE_GRAPH.json'),
                 {'generated': common.TODAY, 'note': '기전 지식 그래프. 해부 연결망과 별개다. readiness는 데이터 검사 결과이며 의학적 검증이 아니다. 자연어만으로 기전을 자동 생성하지 않는다.', 'state': state, 'mechanisms': graph})
    common.jdump(os.path.join(ROOT, 'content', 'physiology', 'requirements', 'mechanism-readiness.json'), {'generated': common.TODAY, 'mechanisms': [{k: g.get(k) for k in ('mechanism_id', 'name_ko', 'readiness', 'issue_categories')} for g in graph]})
    L = ['# 기전 요구사항 검사 보고서 (STEP 05-D)', '', f'생성: `tools/anatomy/mechanism_resolver.py` ({common.TODAY}) · 상태 {state}', '',
         '- 시범 기전 A~Q 17개는 연결망에서 경로를 **실제로 탐색**해 판정했다. 나머지 Registry 기전은 경로를 정의하지 않아 MISSING_CONNECTION이다.',
         '- READY는 데이터가 갖춰졌다는 뜻이다. 의학적 검증·완성형 게임이라는 뜻이 아니다.', '',
         '| 시험 | 기전 | 판정 | 경로(탐색 결과) | 개발 작업 |', '|---|---|---|---|---|']
    for g in rows:
        rr = '<br>'.join(f"{r['from']}→{r['to']}({r['entity']}): {'OK ' + str(r['steps']) + '단계, 3D ' + str(len(r['paths_3d'])) + ', 장면전환 ' + str(r['scale_transitions']) + ', ' + str(r['overall_verification']) if r['ok'] else '없음'}" for r in g['required_routes']) or '-'
        L.append(f"| {g['test']} | {g['name_ko']} | **{g['readiness']}** | {rr} | {'<br>'.join(g['development_tasks'][:4]) or '-'} |")
    cnt = {}
    for g in graph:
        cnt[g['readiness']] = cnt.get(g['readiness'], 0) + 1
    L += ['', '## 판정 분포(전체 기전)', '', '| 판정 | 수 |', '|---|---|'] + [f'| {k} | {v} |' for k, v in sorted(cnt.items())]
    open(os.path.join(ROOT, 'docs', 'development', 'MECHANISM_REQUIREMENTS_REPORT.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    # coverage.html 연결망 지표(분모 명시)
    man = json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'connectivity', 'manifests', 'manifest.json'), encoding='utf-8'))
    edges = []
    for f in os.listdir(os.path.join(ROOT, 'content', 'anatomy', 'connectivity', 'networks')):
        edges += json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'connectivity', 'networks', f), encoding='utf-8'))['edges']
    tv = json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'registry', 'coverage', 'textbook-validation.json'), encoding='utf-8'))['metrics']
    cats = [set(g.get('issue_categories', [])) for g in graph]
    met = {
        'textbook_structures_checked': [tv['textbook_structures_identified']['value'] + tv['lecture_structures_identified']['value'], '05-C+ 교재·강의 대조 구조 항목(교재 2개 장 + 강의 9개 — 교재 전체 아님)'],
        'textbook_relations': [sum(1 for e in edges if e['verification_status'] == 'TEXTBOOK_CHECKED'), f"관계 {len(edges)}개 중"],
        'lecture_relations': [sum(1 for e in edges if e['verification_status'] == 'LECTURE_CHECKED'), f"관계 {len(edges)}개 중"],
        'registered_relations': [len(edges), 'Uberon 2,005 + 교재·강의 연결망 239(교환 인터페이스 포함)'],
        'relations_with_model': [sum(1 for e in edges if e['geometry_status'] in ('MODEL_AVAILABLE', 'GEOMETRY_CHECKED', 'APPROXIMATE_PATH')), f"관계 {len(edges)}개 중 — 양 끝 구조에 3D 모델"],
        'logical_routes': [sum(1 for e in edges if e['relationship_class'] in ('vascular_flow', 'flow', 'exchange', 'neural_signal') and not e.get('superseded_by_curated')), '이동·신호·교환 관계(탐색 그래프)'],
        'paths_3d': [man['counts']['paths_3d'], '기존 STEP 04 경로 재사용 — 05-D 새 3D 경로 0'],
        'paths_geometry_checked': [man['counts']['paths_geometry_checked'], f"3D 경로 {man['counts']['paths_3d']}개 중"],
        'paths_lumen_validated': [0, '내강 데이터 검증 경로 없음'],
        'mechanisms_registered': [len(graph), '시범 17 + Registry 기전 31(중복 제외)'],
        'mechanisms_demo_ready': [sum(1 for g in graph if g['readiness'] in ('READY', 'PARTIALLY_READY')), f"기전 {len(graph)}개 중 READY·PARTIALLY_READY"],
        'mechanisms_missing_asset': [sum(1 for c in cats if 'MISSING_ASSET' in c), f"기전 {len(graph)}개 중"],
        'mechanisms_missing_path': [sum(1 for c in cats if 'MISSING_PATH' in c), f"기전 {len(graph)}개 중 — 3D 경로 없는 구간 포함"],
        'mechanisms_missing_rule': [sum(1 for c in cats if 'MISSING_RULE' in c), f"기전 {len(graph)}개 중"],
        'mechanisms_insufficient_evidence': [sum(1 for c in cats if 'INSUFFICIENT_EVIDENCE' in c), f"기전 {len(graph)}개 중"],
        'expert_reviewed': [0, '관계·기전 모두'],
    }
    common.jdump(os.path.join(ROOT, 'content', 'anatomy', 'registry', 'coverage', 'connectivity.json'), {'generated': common.TODAY, 'metrics': met})
    print(json.dumps(cnt, ensure_ascii=False))
    print([(g['test'], g['readiness']) for g in rows])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
