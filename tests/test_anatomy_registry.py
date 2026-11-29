# STEP 05-A 전신 해부학 Registry 데이터 테스트
# 실행: 프로젝트 폴더에서  python tests/test_anatomy_registry.py
# 확인: 등록 규모, 11개 계통, ID 고정·기존 ID 유지, 개념 ↔ 모델 분리, IS_A/PART_OF 구분, 외부 ID 형식, 좌우·성별,
#       모델 상태, 검색 색인, 검사기(오류 0), 기전 요구사항, 폐엽 모델 연결, 공개 파일에 강의 원문이 없음

import sys
import json
import glob
import os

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


REG = 'content/anatomy/registry/'


def load(path):
    f = open(path, encoding='utf-8')
    data = json.load(f)
    f.close()
    return data


concepts = {}
for path in glob.glob(REG + 'concepts/*.json'):
    doc = load(path)
    for c in doc['concepts']:
        full = {}
        for k in doc['defaults']:
            full[k] = doc['defaults'][k]
        for k in c:
            full[k] = c[k]
        concepts[c['anatomical_id']] = full
manifest = load(REG + 'manifest.json')
edges = load(REG + 'relationships/edges.json')['edges']


def find(name_en):
    for c in concepts.values():
        if c['name_en'].lower() == name_en:
            return c
    return None


check('등록 개념 1만 개 이상', len(concepts) >= 10000)
systems = []
for s in manifest['systems']:
    systems.append(s['id'])
check('11개 계통 + 미지정 분류', len(systems) == 12 and 'reproductive' in systems and 'lymphatic_immune' in systems)
counts = {}
for c in concepts.values():
    for s in c['anatomical_systems']:
        counts[s] = counts.get(s, 0) + 1
ok = True
for s in systems:
    if s != 'unassigned' and counts.get(s, 0) < 100:
        ok = False
check('계통마다 100개 이상 등록', ok)

# 기존 ID 유지
lesson_ids = []
for path in glob.glob('content/lessons/*/*.json'):
    for n in load(path).get('nodes', []):
        if n.get('anatomical_id'):
            lesson_ids.append(n['anatomical_id'])
missing = []
for i in lesson_ids:
    if i not in concepts:
        missing.append(i)
check('학습 콘텐츠의 anatomical_id가 모두 Registry에 있음', len(missing) == 0 and len(lesson_ids) > 10)
check('기존 ID 그대로 사용 (cv.heart, reg.left_kidney)', 'cv.heart' in concepts and 'reg.left_kidney' in concepts)
idmap = load(REG + 'mappings/id_map.json')
check('ID 고정 표: 외부 키 → anatomical_id', idmap['map'].get('UBERON:0000948') == 'cv.heart')

# 개념과 모델 분리
nephron = find('nephron')
# STEP 05-C부터 네프론은 미세 구조 개념 모델(절차 생성)이 있어 CONCEPTUAL이다 — 실제 해부 모델(INTEGRATED)로 올리지 않는다
check('네프론: 등록됨 · 미세 개념 모델만 있음(CONCEPTUAL, INTEGRATED 아님)', nephron != None and nephron['model_status'] == 'CONCEPTUAL' and all(a.startswith('micro-') for a in nephron['asset_ids']))
lobe = find('upper lobe of right lung')
check('오른허파 위엽 → Z-Anatomy 폐엽 모델 연결', lobe != None and 'za-resp-lung-lobes' in lobe['asset_ids'] and lobe['model_status'] == 'INTEGRATED')
liver = find('liver')
check('간 → 대표 장기 모델 연결', liver != None and 'bp3d-rep-digestive' in liver['asset_ids'])
links = load(REG + 'assets/asset_links.json')['links']
check('하나의 모델이 여러 구조를 포함 (소화기 GLB)', len(links.get('bp3d-rep-digestive', [])) >= 5)

# IS_A / PART_OF 구분
lv = concepts.get('cv.left_ventricle')
up_isa = {}
up_any = {}
for e in edges:
    if e[1] == 'IS_A':
        up_isa.setdefault(e[0], []).append(e[2])
    if e[1] == 'IS_A' or e[1] == 'PART_OF':
        up_any.setdefault(e[0], []).append(e[2])


def reach(start, graph):
    seen = []
    todo = [start]
    while len(todo) > 0:
        x = todo.pop()
        for p in graph.get(x, []):
            if p not in seen:
                seen.append(p)
                todo.append(p)
    return seen


check('좌심실 → 심장: PART_OF 경로로 닿고 IS_A만으로는 닿지 않음', lv != None and 'cv.heart' in reach('cv.left_ventricle', up_any) and 'cv.heart' not in reach('cv.left_ventricle', up_isa))
types = load(REG + 'relationships/edges.json')['types']
check('관계 유형 5종 이상 (IS_A, PART_OF, SUPPLIED_BY …)', 'IS_A' in types and 'PART_OF' in types and 'SUPPLIED_BY' in types and len(types) >= 5)

# 외부 ID 형식
bad = 0
for c in concepts.values():
    if c['fma_id'] != None and not c['fma_id'].startswith('FMA:'):
        bad += 1
    if c['uberon_id'] != None and not c['uberon_id'].startswith('UBERON:'):
        bad += 1
check('FMA·UBERON ID 형식', bad == 0)
fu = load(REG + 'mappings/fma_uberon.json')
check('FMA ↔ Uberon은 공식 xref로만 병합(병합 수 기록)', fu['merged_bp3d_into_uberon'] > 1000)

# 좌우·성별·규모
lk = concepts['reg.left_kidney']
check('좌우: 왼콩팥 LEFT, 콩팥(일반) BILATERAL', lk['laterality'] == 'LEFT' and find('kidney')['laterality'] == 'BILATERAL')
check('성별: 난소 FEMALE, 전립샘 MALE', find('ovary')['sex_specificity'] == 'FEMALE' and find('prostate gland')['sex_specificity'] == 'MALE')
levels = {}
for c in concepts.values():
    levels[c['anatomical_level']] = levels.get(c['anatomical_level'], 0) + 1
check('규모: 장기·조직·기능 단위·세포가 모두 있음', levels.get('ORGAN', 0) > 0 and levels.get('TISSUE', 0) > 0 and levels.get('FUNCTIONAL_UNIT', 0) > 0 and levels.get('CELL', 0) > 0)

# 한글 용어
check('한글: 콩팥(신장) 검색 동의어', find('kidney')['name_ko'] == '콩팥' and '신장' in find('kidney')['synonyms_ko'])

# 검색 색인
meta = load(REG + 'search-index/meta.json')
check('검색 색인 행 수 = 개념 수 (중복 없이 계통별 조각)', meta['total_rows'] == len(concepts) and len(meta['shards']) == 12)

# 검사기 결과
val = load(REG + 'coverage/validation.json')
check('검사기: 기술 오류 0 (검토 목록은 따로)', val['summary']['errors'] == 0 and val['summary']['reviews'] > 0)
cov = load(REG + 'coverage/coverage.json')
check('확보율마다 분모(정의) 명시', len(cov['rates']['core']['definition']) > 10 and cov['rates']['core']['denominator'] > 100)
check('전문가 검토 0으로 표시', cov['totals']['expert_reviewed'] == 0)

# 기전 요구사항
req = load(REG + 'coverage/requirements-report.json')
raas = None
for m in req['mechanisms']:
    if m['mechanism_id'] == 'cv.raas':
        raas = m
check('Resolver: RAAS 필요 구조·상태 변수·콘텐츠', raas != None and len(raas['structures']) >= 3 and raas['lesson_content'] == 'cv.raas' and 'aldosterone' in raas['state_variables']['in_physiology_model'])

# 공개 파일에 강의 원문 없음 (용어 출현은 과목별 횟수만)
ko = load(REG + 'terminology/ko.json')['terms']
long_text = 0
for k in ko:
    v = ko[k]
    for subj in v.get('lecture_subjects', {}):
        if type(v['lecture_subjects'][subj]) != int:
            long_text += 1
check('용어 강의 출현은 횟수만 기록', long_text == 0)
reqs = load(REG + 'mechanisms/requirements.json')['mechanisms']
fields = []
for m in reqs:
    for k in m:
        if k not in fields:
            fields.append(k)
check('기전 요구사항에 단계 설명(steps 등 원문)이 없음', 'steps' not in fields and 'cause_effect' not in fields)

# 전신 시범 장면
scene = load('content/anatomy/whole-body/scene.json')
structs = load('content/anatomy/whole-body/structures.json')['structures']
ids = []
for s in structs:
    ids.append(s['anatomical_id'])
check('Explorer 전신 시범 장면: 폐엽·간·뇌·콩팥 선택 가능', lobe['anatomical_id'] in ids and liver['anatomical_id'] in ids and 'reg.left_kidney' in ids and find('brain')['anatomical_id'] in ids)
lazy = 0
for a in scene['assets']:
    if a['load'] == 'lazy':
        lazy += 1
check('전신 장면 일부 자산은 지연 로딩', lazy >= 5)

print('')
print('결과: {}개 통과, {}개 실패'.format(passed, failed))
if failed > 0:
    sys.exit(1)
