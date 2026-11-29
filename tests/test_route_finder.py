# STEP 05-D 연결망·Route Finder 테스트
# 실행: 프로젝트 폴더에서  python tests/test_route_finder.py
# 확인: 연결망 불러오기, 시범 기전 경로(A~Q 중 논리 경로가 있는 것), 필수 부정 테스트(요구서 45장), 캐시·검증 수준·병태 상태

import sys
import json

sys.path.insert(0, 'py')
import anatomical_graph as G
import route_finder as R

passed = 0
failed = 0


def check(name, result):
    global passed, failed
    if result:
        passed += 1
        print('[통과] ' + name)
    else:
        failed += 1
        print('[실패] ' + name)


f = open('content/anatomy/connectivity/runtime/graph.json', encoding='utf-8')
data = json.load(f)
f.close()
r = G.load(data)
check('연결망 불러오기', r['ok'] and r['nodes'] > 300 and r['edges'] > 300)
check('잘못된 데이터는 실패로 돌려줌', G.load({'x': 1})['ok'] == False)
G.load(data)

# 이름(교재 용어) → id
NAME = {}
for nid in G.NODES:
    NAME[G.NODES[nid][0]] = nid
EN = {}
f = open('content/anatomy/connectivity/manifests/manifest.json', encoding='utf-8')
f.close()


def nid_of(text):
    if text in G.NODES:
        return text
    return NAME.get(text, text)


def route(a, b, **opts):
    return R.find_route(nid_of(a), nid_of(b), opts)


def names(res):
    return res.get('names', [])


# ---- 시범 기전 (논리 경로) ----
a = route('좌심실', '사구체 모세혈관', entity='blood')
check('Test A 혈액: 좌심실 → 대동맥 → 콩팥동맥 → 수입소동맥 → 사구체', a['ok'] and '콩팥동맥' in names(a) and '수입소동맥' in names(a) and names(a)[-1] == '사구체 모세혈관')
check('Test A: 3D 경로 구간(대동맥)과 3D 없는 구간을 구분', a['ok'] and 'cv.aorta' in a['paths_3d'] and len(a['edges_without_3d_path']) > 0)
check('Test A: 미세 장면 전환 지점 표시', a['ok'] and len(a['scale_transitions']) > 0)
b = route('ana.nasal_cavity', 'ana.respiratory_bronchiole', entity='air')
check('Test B 공기: 코안 → … → 종말세기관지 → 호흡세기관지', b['ok'] and '기관' in names(b) and len(b['edges']) >= 8)
alv = [n for n in G.NODES if 'alveol' in n and G.NODES[n][0] in ('폐포', '허파꽈리')]
cap = nid_of('폐 모세혈관')
o2 = R.find_route(alv[0], cap, {'entity': 'O2'}) if alv else {'ok': False}
check('Test B: O₂는 호흡막(교환 인터페이스)으로 폐포 → 폐 모세혈관', o2['ok'] and o2['edges'][0]['relationship'] == 'DIFFUSES_ACROSS')
c = route('창자 내강', '간문맥', entity='monosaccharide')
check('Test C 포도당: 창자 내강 → 융모 모세혈관 → 간문맥', c['ok'] and names(c)[1] == '창자융모 모세혈관그물')
fat = route('창자 내강', '왼빗장밑정맥', entity='chylomicron')
check('Test C: 지질(암죽미립)은 암죽관 → 가슴림프관 → 왼빗장밑정맥', fat['ok'] and '암죽관' in names(fat) and '가슴림프관' in names(fat))
d = route('베타세포', '혈액', entity='hormone')
check('Test D 인슐린: 베타세포 → 혈액(분비)', d['ok'])
e = route('사구체 모세혈관', 'ana.ureter', entity='water')
check('Test E 소변: 물은 여과 후 세관 → 집합관 → 요관', e['ok'] and '보우만공간' in names(e) and '먼쪽곱슬세관' in names(e))
fr = route('치밀반점', '집합관 주세포', entity='hormone')
check('Test F RAAS 일부: 치밀반점 → 토리곁세포 → 혈액 → 부신겉질 → 집합관 주세포', fr['ok'] and '토리곁세포' in names(fr))
check('Test F: ACE 단계 미확인 구간이 근거 부족으로 표시', fr['ok'] and len(fr['unverified_edges']) > 0)
g = route('배뇨근 신전수용체', '배뇨근', entity='action potential')
check('Test G 배뇨 반사: 신전수용체 → 구심 → S2–4 중추 → 부교감 → 배뇨근', g['ok'] and '배뇨반사중추(척수 S2–4)' in names(g))
h = route('조직액', '왼빗장밑정맥', entity='lymph')
check('Test H 림프: 조직액 → 림프모세혈관 → 림프절 → 가슴림프관 → 정맥', h['ok'] and len(h['edges']) >= 5)
check('Test H: 강의 미확인 구간은 근거 부족', h['ok'] and h['overall_verification'] == '근거 부족')
i = route('ana.motor_neuron', 'ana.skeletal_muscle_fiber', entity='action potential')
check('Test I 근수축 시작: 운동신경 → (신경근육접합부) → 골격근섬유, 미세 장면 전환', i['ok'] and len(i['scale_transitions']) > 0)
i2 = route('ana.motor_neuron', 'ana.skeletal_muscle_fiber', entity='acetylcholine')
check('Test I: 아세틸콜린은 신경근육접합부 교환 인터페이스로', i2['ok'] and i2['edges'][0]['relationship'] == 'SECRETES_INTO')
l = route('ana.retinal_rod_cell', 'ana.cranial_nerve_ii', entity='action potential')
check('Test L 감각: 막대세포 → 양극세포 → 신경절세포 → 시신경', l['ok'] and len(l['edges']) == 3)
p = route('시상하부', '갑상샘', entity='hormone')
check('Test P 뇌하수체 축: 시상하부 → 앞엽 → 갑상샘', p['ok'] and len(p['edges']) == 2)
fb = route('갑상샘', '시상하부', entity='hormone')
check('Test P: 갑상샘에서 시상하부로 직접 가는 경로는 없음(되먹임은 앞엽 억제로만 등록)', not fb['ok'] or nid_of('뇌하수체 앞엽') in fb['nodes'])
q = route('정세관', '요도', entity='sperm')
check('Test Q 생식: 정세관 → 고환그물 → 부고환 → 정관 → 사정관 → 요도', q['ok'] and '부고환' in names(q) and '사정관' in names(q))
pupil = route('망막', '동공괄약근', entity='action potential')
check('동공빛반사: 망막 → 시신경 → pretectal → EW핵 → 동안신경 → 동공괄약근', pupil['ok'] and len(pupil['edges']) == 5)

# ---- 필수 부정 테스트 (요구서 45장) ----
cap2 = route('폐 모세혈관', alv[0] if alv else 'x', entity='blood')
check('부정: 혈액이 폐포 공기 공간으로 흐르지 않음', not cap2['ok'])
co2 = route('폐 모세혈관', alv[0] if alv else 'x', entity='CO2')
check('  대조: CO₂는 폐 모세혈관 → 폐포(양방향 교환 인터페이스)', co2['ok'])
check('부정: 혈액이 사구체를 지나 요관에 들어가지 않음', not route('사구체 모세혈관', 'ana.ureter', entity='blood')['ok'])
check('부정: 신경 신호가 혈관을 따라 이동하지 않음', not route('좌심실', '망막', entity='action potential')['ok'])
check('부정: 소화물이 장벽을 지나지 않고 혈관에 들어가지 않음', not route('창자 내강', '간문맥', entity='bolus')['ok'])
check('부정: 호르몬이 표적이 아닌 곳(망막)으로 가지 않음', not route('베타세포', '망막', entity='hormone')['ok'])
check('부정: 닫힌 Gate(대동맥판)는 지나지 않음', not route('좌심실', '오름대동맥', entity='blood', closed_gates=['gate.aortic_valve'])['ok'])
rev = route('오름대동맥', '좌심실', entity='blood')
no_rev = rev['ok'] and len([x for x in rev['edges'] if x['reverse']]) == 0
check('부정: 정상 혈류 반대 방향을 조건 없이 쓰지 않음(돌아가는 정방향 순환만)', no_rev and len(rev['edges']) > 10)
rev2 = route('오름대동맥', '좌심실', entity='blood', allow_reverse='역류 시험(판막 기능 이상 조건)')
check('  대조: 조건(allow_reverse)을 주면 역방향 1단계 허용', rev2['ok'] and len(rev2['edges']) <= 2 and rev2['edges'][0]['reverse'])
check('부정: 병태 상태(요도 폐쇄 시험)를 켜면 방광 → 요도가 막힘', not route('방광', '요도', entity='urine', pathology=['path.urethral_obstruction_test'])['ok'])
check('  대조: 병태 상태가 꺼져 있으면(기본) 정상 경로', route('방광', '요도', entity='urine')['ok'])
close = route('방광', '요도', entity='urine', closed_gates=['gate.internal_urethral_sphincter'])
check('부정: 속요도조임근이 닫히면 배뇨 경로 없음', not close['ok'])
noedge = R.find_route('cx.nonexistent', 'ana.urethra', {})
check('부정: 없는 구조는 연결을 만들지 않고 실패 이유를 돌려줌', not noedge['ok'] and '없는' in noedge['message'])
lym = route('조직액', '왼빗장밑정맥', entity='lymph', min_verification='LECTURE')
check('검증 수준 LECTURE를 요구하면 근거 부족 구간에서 멈춤', not lym['ok'] and any('검증 수준' in x for x in lym['reasons']))
miss = route('창자 내강', '간문맥', entity='monosaccharide')
check('모델·경로가 없는 구간을 3D 경로 확보로 표시하지 않음', miss['ok'] and miss['paths_3d'] == [] and len(miss['edges_without_3d_path']) == len(miss['edges']))
st = 0
for eid in G.EDGES:
    if G.EDGES[eid][3] in ('IS_A', 'PART_OF', 'HAS_PART', 'LOCATED_IN', 'ADJACENT_TO'):
        st += 1
check('구조 관계(IS_A·PART_OF·인접)는 이동 그래프에 없음', st == 0)
again = route('좌심실', '사구체 모세혈관', entity='blood')
check('같은 조건의 탐색은 캐시에서 재현', again['cached'] and again['nodes'] == a['nodes'])
R.clear_cache()
check('캐시 비우기 후 같은 결과', route('좌심실', '사구체 모세혈관', entity='blood')['nodes'] == a['nodes'])
nb = G.neighbors(nid_of('콩팥동맥'))
check('구조 주변 관계 조회(Explorer용)', nb['ok'] and len(nb['incoming']) > 0)

print()
print('통과 {} / 실패 {}'.format(passed, failed))
if failed > 0:
    sys.exit(1)
