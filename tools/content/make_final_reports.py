"""STEP 07 FINAL 집계 (개발 도구): 콘텐츠 전수 감사, 혈압 조절 검증, 기전 재사용, 용어 검증, 연출 프리셋 목록.

먼저 tools/content/audit_lesson_terms.py를 실행한다. 사람이 적는 보고서(STEP_07_FINAL_REPORT 등)는 여기서 만들지 않는다.
"""
import csv
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
D = 'docs/development/'


def jl(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def w(n, t):
    with open(D + n, 'w', encoding='utf-8', newline='\n') as f:
        f.write(t.strip() + '\n')


idx = [x for x in jl('content/lessons/index.json')['lessons'] if not x['id'].startswith('test.')]
cine = jl('content/cinema/lessons.json')
hud = jl('content/hud/lessons.json')['lessons']
terms = {}
with open(D + 'LESSON_TERM_AUDIT.csv', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        terms.setdefault(r['콘텐츠'], []).append(r)
runs = jl('content/lessons/runs.json')
REP = {'cv.blood_circulation': '혈액순환', 'cv.cardiac_cycle': '심장주기', 'cv.hemodynamics': '혈역학', 'cv.baroreflex': '압력수용체 반사', 'cv.raas': 'RAAS', 'mx.gas_exchange': '기체 교환', 'mx.urine_formation': '소변 생성', 'mx.muscle_contraction': '근수축', 'mx.wound_healing': '상처 치유'}

# ---------- 6. 전수 감사
rows = []
used = {}
for x in idx:
    d = jl(x['url'])
    L = cine['lessons'].get(x['id'], {})
    sc = d.get('scene') or {}
    glb = []
    if sc.get('type') == 'anatomy':
        s = jl(sc['url'])
        glb = [a['url'] for a in s.get('assets', [])]
    for g in glb:
        used.setdefault(g, set()).add(x['id'])
    t = terms.get(x['id'], [])
    ok = sum(r['자료 대조'] in ('PAIR', 'KO') for r in t)
    shots = sum(len(n.get('shots', [])) for n in (L.get('nodes') or {}).values())
    kinds = sorted({(n.get('question') or {}).get('input', 'typing') for n in d['nodes']})
    det = sorted({s['detail'] for n in (L.get('nodes') or {}).values() for s in n.get('shots', []) if s.get('detail')})
    concept = {'anatomy': '폐포·조직 모세혈관', 'body': ' '.join(det) or '없음', 'models': ' '.join(L.get('models') or {})}.get(L.get('kind'), '')
    lc = [((n.get('lecture_check') or {}).get('status') or '') for n in d['nodes']]
    rows.append([x['id'], ' '.join(x.get('mechanism_ids', [])), '·'.join(x.get('subjects', [])), '·'.join(x.get('flow_types', [])), ' '.join(x.get('models', [])), len(glb), '예' if L.get('kind') in ('anatomy', 'body') else '전신에서 시작', concept, '%d/%d' % (ok, len(t)), L.get('kind', '없음'), shots or '자동', ' '.join(kinds), x['questions'], '%d/%d' % (lc.count('MATCH'), len(lc)), x['status'], '예' if x['id'] in str(runs) else '기록 없음', hud.get(x['id'], {}).get('type', '')])
with open(D + 'CONTENT_FINAL_AUDIT.csv', 'w', encoding='utf-8-sig', newline='') as f:
    c = csv.writer(f)
    c.writerow(['Lesson ID', 'Mechanism ID', '교과목', '학습 유형', '모델', '장면 GLB 수', '실제 전신에서 진행', '개념 모형을 쓰는 곳', '정답 용어 자료 확인', '연출', '연출 장면 수', '문제 입력', '문제 수', '해설 자료 일치', '상태', '자동 완주 기록', 'HUD'])
    c.writerows(rows)
missing_glb = sorted(g for g in used if not os.path.isfile(g))

# ---------- 연출 프리셋
P = [
    ('BODY_OVERVIEW', '전신 개요', 'shot.preset = body', 'preset:body'), ('ORGAN_HIGHLIGHT', '장기 강조', 'shot.ids (PRIMARY) · with (SECONDARY)', 'preset:organ'),
    ('ORGAN_ZOOM', '장기 자동 확대', 'shot.pad · dir (Bounding Box에서 거리 계산)', 'preset:organ'), ('GHOST_CONTEXT', '주변 조직 투명화', 'visibility_preset organ/inside/vascular (자동: 작은 대상은 앞을 가리는 뼈·장기를 더 걷음)', 'any'),
    ('INTERNAL_VIEW', '장기 내부 관찰', 'shot.preset = inside · node.camera_mode = INTERNAL_VIEW', 'preset:inside'), ('VESSEL_OVERVIEW', '혈관 이동', 'shot.preset = vascular · body_signals', 'preset:vascular'),
    ('ACTOR_FOLLOW', 'Actor 추적', 'kind = anatomy · path_id (Path Engine)', 'kind:anatomy'), ('TISSUE_ZOOM', '조직 확대', 'shot.detail = fu.* · detail_focus', 'detail:fu'),
    ('CELL_ZOOM', '세포 확대', 'models[cell.*] → 장기 · scale_scene', 'model:cell'), ('MOLECULAR_VIEW', '분자 반응', 'models[mol.*|mem.*]', 'model:mol'),
    ('STATE_CHANGE', '상태 변화', 'timeline_id · visual_state · physiology.ops', 'any'), ('COMPARE', '정상·병태 비교', 'Atlas ?scene=micro&id=&compare= (학습 장면에서는 HUD PATHOLOGY)', 'hud:PATHOLOGY'), ('RETURN_TO_BODY', '전신 복귀', '완료 때 자동(summary_ids)', 'any'),
]


def use(key):
    n = []
    for i, L in cine['lessons'].items():
        sh = [s for q in (L.get('nodes') or {}).values() for s in q.get('shots', [])] + ([L['start_shot']] if L.get('start_shot') else [])
        k, _, v = key.partition(':')
        if k == 'any' or (k == 'kind' and L.get('kind') == v) or (k == 'preset' and any(s.get('preset') == v for s in sh)) or (k == 'detail' and any(str(s.get('detail', '')).startswith(v) for s in sh)) or (k == 'model' and any(m.startswith(v) or (v == 'mol' and m.startswith('mem.')) for m in (L.get('models') or {}))) or (k == 'hud' and hud.get(i, {}).get('type') == v):
            n.append(i)
    return n


with open(D + 'CINEMATIC_PRESET_REGISTRY.json', 'w', encoding='utf-8', newline='\n') as f:
    json.dump({'version': 1, 'generated_by': 'tools/content/make_final_reports.py', 'note': '새 카메라 코드를 쓰지 않는다. 데이터 칸만 적으면 Camera Director(js/play/camera-director.js)와 body-shots.js가 실행한다. 원본은 tools/content/make_cinema.py.', 'camera_modes': list(cine['camera_modes']), 'visibility_presets': cine['visibility_presets'], 'roles': {'PRIMARY': 'shot.ids', 'SECONDARY': 'shot.with', 'CONTEXT': '혈관·신경', 'OCCLUDING': '허파·간, 작은 대상 앞의 뼈·장기', 'IRRELEVANT': '나머지'}, 'presets': [{'id': a, 'name_ko': b, 'data': c, 'used_by': len(use(k)), 'example': use(k)[:3]} for a, b, c, k in P]}, f, ensure_ascii=False, indent=1)

# ---------- 혈압 조절
BP = ['cv.hemodynamics', 'cv.baroreflex', 'cv.raas', 'cv.cardiac_cycle']
out = ['# 혈압 조절 콘텐츠 검증 (STEP 07 FINAL)', '', '생성: `tools/content/make_final_reports.py`. 의학 내용은 이전 단계의 교재·강의 대조를 그대로 쓰고, 이번에는 정답 용어 전체를 자료 쪽과 다시 대조했다. 전문가 검토 0.', '']
for i in BP:
    x = next(q for q in idx if q['id'] == i)
    d = jl(x['url'])
    L = cine['lessons'][i]
    t = {r['노드']: r for r in terms[i]}
    out += ['## ' + x['title'], '', '| 문제(노드) | 정답 | 용어 자료 | 해설 대조 | 근거 쪽 | 장면(실제 구조 → 확대) |', '|---|---|---|---|---|---|']
    for n in d['nodes']:
        sh = (L.get('nodes') or {}).get(n['node_id'], {}).get('shots', [])
        real = [p for s in sh if not s.get('detail') for p in s.get('ids', [])]
        det = [s['detail'] for s in sh if s.get('detail')]
        lc = n.get('lecture_check') or {}
        out.append('| %s | %s | %s | %s | %s | %s%s |' % (n['node_id'], n['name_ko'], t[n['node_id']]['자료 대조'], lc.get('status', ''), ', '.join(lc.get('refs') or []), ', '.join(real[:3]) + (' 외' if len(real) > 3 else ''), (' → ' + ', '.join(det)) if det else ''))
    out += ['', '알아 둘 점: ' + (d.get('verification_note') or ''), '']
out += ['## 확인한 것', '', '- 혈압·혈액량을 공간의 물체로 두지 않는다. HUD 칩과 상태 표로만 보인다(`body-scenarios`).', '- 레닌이 간으로 가는 이동을 만들지 않는다(장면 설명에 적음). ACE가 폐에만 있다고 하지 않는다(해설).', '- 갈래는 "함께 일어난다"고 적고, 문제 순서는 학습 순서다.', '- 중단했다가 이어 하면 생리 상태를 같은 순서로 다시 계산해 되살린다(Python 시험 9개, 화면 시험 H).', '- 세동맥·혈관벽·콩팥소체·부신겉질·네프론 확대는 개념 모형이며 장기 안의 실제 위치가 아니라고 적는다. 목동맥팽대 모형은 없다.', '- 정량: MAP·CO 계산은 교재 식과 예시 값만, 나머지는 방향(증가·감소)만 쓴다.']
w('BLOOD_PRESSURE_CONTENT_VALIDATION.md', '\n'.join(out))

# ---------- 재사용
types = {}
for i, h in hud.items():
    types.setdefault(h['type'], []).append(i)
shared = sorted(((len(v), k) for k, v in used.items()), reverse=True)[:12]
out = ['# 기전 재사용 (STEP 07 FINAL)', '', '생성: `tools/content/make_final_reports.py`', '', '| HUD 유형 | 콘텐츠 |', '|---|---|'] + ['| %s | %s |' % (k, ', '.join(v)) for k, v in sorted(types.items())]
out += ['', '| 연출 종류 | 콘텐츠 수 |', '|---|---|'] + ['| %s | %d |' % (k, sum(L.get('kind') == k for L in cine['lessons'].values())) for k in ('anatomy', 'body', 'models')]
out += ['', '같은 모형을 함께 쓰는 예(장면 GLB):', ''] + ['- %s: %d개 콘텐츠' % (k.split('/')[-1], n) for n, k in shared]
out += ['', '## 대표 기전', '', '| 기전 | 연출 | HUD | 문제 입력 | 정답 용어 자료 확인 | 해설 자료 일치 | 이어하기 |', '|---|---|---|---|---|---|---|']
for i, n in REP.items():
    r = next(q for q in rows if q[0] == i)
    out.append('| %s | %s | %s | %s | %s | %s | 예 |' % (n, r[9], r[16], r[11], r[8], r[13]))
w('MECHANISM_REUSE_REPORT.md', '\n'.join(out))

# ---------- 용어
st = jl('content/anatomy/terminology/registry-terms.json')['stats']
cnt = {True: {}, False: {}}
for i, l in terms.items():
    for r in l:
        c = cnt[r['대표'] == 'Y']
        c[r['자료 대조']] = c.get(r['자료 대조'], 0) + 1
S = ['PAIR', 'KO', 'EN', 'CHOICE', 'DIRECTION', 'NUMBER', 'NONE']
none = [r for l in terms.values() for r in l if r['자료 대조'] == 'NONE']
w('TERMINOLOGY_VALIDATION_REPORT.md', '''# 용어 검증 (STEP 07 FINAL)

생성: `tools/content/make_final_reports.py`. 표: `LESSON_TERM_AUDIT.csv`

## 학습 정답 용어 ↔ 교재·강의 쪽

| 범위 | %s |
|---|%s
| 대표 9개 콘텐츠 | %s |
| 나머지 15개 | %s |

- PAIR = 한글 정답과 영어가 같은 쪽에 있음, KO = 한글 정답이 있음, EN = 영어·수치만, CHOICE = 보기가 있는 문제, DIRECTION·NUMBER = 방향·수치 정답.
- 글자가 자료에 쓰인다는 확인이다. 기전 설명의 확인은 노드의 `lecture_check`(쪽 번호)이며 따로 센다.
- 대표 콘텐츠에서 자료에 없는 용어는 0개다. EN 4개는 계산 수치와 ATP처럼 한글로 쓰지 않는 것이다.
- 근육 수축의 "운동종판"은 자료 그림 라벨에 이름이 있으나 "접합 주름에 수용체가 있다"는 설명은 자료 쪽이 없다(일반 생리학, PARTIAL 그대로 둠).
- 나머지 콘텐츠에서 찾지 못한 용어: %s

## 해부학 이름 전체

| 구분 | 수 |
|---|---|
| 입력 매핑(전체 개념) | %s |
| 지금 Registry | %s |
| 이전 확정(보존) | %s |
| 확정 가운데 바뀐 것 | %s |
| 새로 확인 | %s |
| 이름이 있는 후보(비공개, REVIEW_ONLY) | %s |
| 후보 없음 | %s |
| 충돌 보류 | %s |

전체 17,952개가 확정된 것이 아니다. 전문가 검토 0. 후보를 공식 이름이나 정답으로 쓰지 않는다.
대한의사협회 용어집·KMLE는 재배포할 수 없고 FIPAT TA2는 CC BY-ND라 가공해 배포하지 않는다. 대한해부학회 용어집은 열지 않았다(NOT TESTED).
''' % (' | '.join(S), '---|' * len(S), ' | '.join(str(cnt[True].get(s, 0)) for s in S), ' | '.join(str(cnt[False].get(s, 0)) for s in S), ', '.join('%s(%s)' % (r['한글'], r['콘텐츠']) for r in none), st['input'], st['registry'], st['confirmed_before'], st['protected_changed'], st['newly_verified'], st['candidate_names'], st['by_confidence'].get('UNRESOLVED'), st['by_confidence'].get('CONFLICT_HOLD')))
print('콘텐츠', len(rows), '없는 GLB', missing_glb, '유형', {k: len(v) for k, v in types.items()})
