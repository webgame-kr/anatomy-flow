# STEP 05-D 보고 문서: ROUTE_COVERAGE_REPORT.md · CONNECTIVITY_GAPS.md · PATHOLOGY_CONNECTIVITY_REPORT.md (개발 도구)
# 연결망·검증·기전 결과 파일에서 숫자를 읽어 만든다(손으로 숫자를 적지 않음).
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
C = os.path.join(ROOT, 'content', 'anatomy', 'connectivity')
D = os.path.join(ROOT, 'docs', 'development')


def load(p):
    return json.load(open(p, encoding='utf-8'))


def main():
    edges, nodes = [], {}
    for f in os.listdir(os.path.join(C, 'networks')):
        d = load(os.path.join(C, 'networks', f))
        edges += d['edges']
        for n in d['nodes']:
            nodes[n['id']] = n
    man = load(os.path.join(C, 'manifests', 'manifest.json'))
    val = load(os.path.join(C, 'verification', 'validation.json'))
    paths = load(os.path.join(C, 'paths', 'paths.json'))['paths']
    mk = load(os.path.join(D, 'MECHANISM_KNOWLEDGE_GRAPH.json'))['mechanisms']
    src = load(os.path.join(ROOT, 'tools', 'anatomy', 'connectivity', 'curated_networks.json'))
    by_net = defaultdict(lambda: defaultdict(int))
    for e in edges:
        b = by_net[e['network_type']]
        b['관계'] += 1
        b[e['verification_status']] += 1
        b['geom:' + (e['geometry_status'] or '-')] += 1
    L = ['# 경로 확보 현황 (STEP 05-D)', '', f'생성: `tools/anatomy/make_connectivity_reports.py` ({common.TODAY})', '',
         '- **세 가지 수를 구분한다:** 등록된 관계 수 ≠ 실제 3D 경로 수 ≠ 기하 검사 완료 수. 의학적 검토 완료는 0이다.',
         f"- 노드 {man['counts']['nodes']:,} (Registry에 없는 논리 노드 {man['counts']['nodes_not_in_registry']}) · 관계 {man['counts']['edges']:,} (교재·강의 {man['counts']['edges_curated']}, Uberon {man['counts']['edges_uberon']:,})",
         f"- 실제 3D 경로 {man['counts']['paths_3d']}개(기하 검사 {man['counts']['paths_geometry_checked']}, 내강 검증 0) · 3D 경로가 붙은 관계 {man['counts']['edges_with_3d_path']}",
         f"- Port {man['counts']['ports']} (기존 경로 Checkpoint에 연결된 Port {man['counts']['ports_with_anchor']}) · Junction {man['counts']['junctions']} · Gate {man['counts']['gates']} · 교환 인터페이스 {man['counts']['interfaces']} · 미세 장면 연결 {man['counts']['scale_links']}",
         '', '## 1. 연결망별', '', '| 연결망 | 관계 | 교재 대조 | 강의 대조 | DB 출처(Uberon) | 근거 부족 | 3D 경로(기하) | 3D 경로(근사) | 모델만 | 미세 장면(개념) | 논리만 | 이동 경로 아님 |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for k in sorted(by_net):
        b = by_net[k]
        L.append(f"| {k} | {b['관계']} | {b['TEXTBOOK_CHECKED']} | {b['LECTURE_CHECKED']} | {b['SOURCE_FOUND']} | {b['SOURCE_INSUFFICIENT']} | {b['geom:GEOMETRY_CHECKED']} | {b['geom:APPROXIMATE_PATH']} | "
                 f"{b['geom:MODEL_AVAILABLE']} | {b['geom:CONCEPTUAL_PATH']} | {b['geom:LOGICAL_ONLY']} | {b['geom:NOT_A_PATH']} |")
    L += ['', '## 2. 실제 3D 경로', '', '| path | 이름 | 장면 | 상태 | 05-D 새 경로 | 연결된 관계 |', '|---|---|---|---|---|---|']
    for p in paths:
        L.append(f"| `{p['path_id']}` | {p['name_ko']} | {p['scene_id']} | {p['verification_status']} | {'예' if p.get('new_in_05d') else '-'} | {len(p['edges'])} |")
    L += ['', '## 3. 교재·강의 연결망별', '', '| 연결망 | 관계 수 | 근거 |', '|---|---|---|']
    for n in src['networks']:
        L.append(f"| `{n['id']}` | {man['curated_networks'].get(n['id'], 0)} | {', '.join(a + ' ' + b for a, b in n['evidence'])} |")
    L += ['', '## 4. Uberon에서 가져온 관계', '', '| 관계 | 수 |', '|---|---|'] + [f'| {k} | {v} |' for k, v in sorted(man['uberon_relations_imported'].items())]
    L += ['', '- Uberon 관계는 공식 DB 출처(SOURCE_FOUND)다. 교재·강의 대조가 아니다. 조건부 공리(GCI)는 읽지 않았다.',
          f"- 교재 연결망이 같은 구간을 더 자세히 정의한 Uberon 흐름 관계 {sum(1 for e in edges if e.get('superseded_by_curated'))}개는 탐색에서 뺐다(SUPERSEDED, 카탈로그에는 남김).",
          '', '## 5. 시범 기전 경로 탐색 결과(요약)', '', '| 시험 | 기전 | 판정 | 3D 경로 수(합) | 3D 없는 구간 | 장면 전환 |', '|---|---|---|---|---|---|']
    for g in mk:
        if not g.get('test'):
            continue
        rs = g['required_routes']
        L.append(f"| {g['test']} | {g['name_ko']} | {g['readiness']} | {sum(len(r['paths_3d']) for r in rs)} | {sum(r['edges_without_3d_path'] for r in rs)} | {sum(r['scale_transitions'] for r in rs)} |")
    open(os.path.join(D, 'ROUTE_COVERAGE_REPORT.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    G = ['# 연결망 누락·미확인 목록 (STEP 05-D)', '', '근거가 없어 연결을 만들지 않았거나, 근거 없이 논리로만 둔 관계다. 공간이 가깝다는 이유로 잇지 않았다.', '',
         '## 1. 연결망을 만들지 않은 부분', '', '| 항목 | 이유 |', '|---|---|'] + [f'| {a} | {b} |' for a, b in src['gaps']]
    G += ['', '## 2. 근거 자료가 확인되지 않은 관계(검토 목록)', ''] + [f"- `{x['ref']}` {x['message']}" for x in val['review_list'] if x['code'] == 'SOURCE_MISSING']
    G += ['', '## 3. Registry에 개념이 없는 논리 노드', ''] + [f"- `{x['ref']}` {x['message']}" for x in val['review_list'] if x['code'] == 'NODE_NOT_IN_REGISTRY']
    G += ['', '## 4. 기전별 부족한 것', '', '| 기전 | 판정 | 필요한 개발 작업 |', '|---|---|---|']
    for g in mk:
        if g.get('test'):
            G.append(f"| {g['test']} {g['name_ko']} | {g['readiness']} | {'<br>'.join(g['development_tasks']) or '-'} |")
    open(os.path.join(D, 'CONNECTIVITY_GAPS.md'), 'w', encoding='utf-8').write('\n'.join(G) + '\n')
    st = load(os.path.join(C, 'pathology', 'states.json'))['states']
    P = ['# 병태 연결 보고서 (STEP 05-D)', '', '정상 연결망을 덮어쓰지 않고, 병태 상태가 켜졌을 때만 바뀌는 관계·인터페이스를 따로 둔다. 기본값은 모두 꺼짐이다.',
         '실제 환자의 진행·예후·치료 효과를 예측하는 임상 시뮬레이터가 아니다.', '', '| 상태 | 이름 | 모델 | 영향 | 근거 | 시험용 |', '|---|---|---|---|---|---|']
    for s in st:
        aff = '; '.join(f"{a['kind']} {a.get('id') or a.get('match')} → {a['effect']}" + (f" (간선 {','.join(a.get('edge_ids', []))})" if a.get('edge_ids') else '') for a in s['affects'])
        P.append(f"| `{s['state_id']}` | {s['name_ko']} | {s.get('model') or '-'} | {aff} | {', '.join(x[0] + ' ' + x[1] for x in s['evidence'])} | {'예' if s.get('test_only') else '-'} |")
    P += ['', '## Route Finder 확인', '', '- 병태 상태를 켜지 않으면(기본) 정상 경로를 쓴다. 켜면 막힌 관계를 지나지 않고 실패 이유를 돌려준다(`tests/test_route_finder.py`).',
          '- 죽상경화·혈전·장벽 손상 같은 병태 모델은 05-C+에서 확보하지 못해 연결하지 않았다(CONNECTIVITY_GAPS).',
          '- 상처치유·욕창은 단계별 정지 장면(05-C+ 모델)만 있다. 단계 전환 애니메이션·병렬 이벤트 타임라인은 없다.']
    open(os.path.join(D, 'PATHOLOGY_CONNECTIVITY_REPORT.md'), 'w', encoding='utf-8').write('\n'.join(P) + '\n')
    print('reports ok')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
