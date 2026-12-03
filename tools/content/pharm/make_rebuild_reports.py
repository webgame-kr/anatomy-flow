# STEP 08 REBUILD 산출물(레지스트리·표) 생성기 (개발 도구, 수업 범위 밖: json·csv 사용)
# - 결과: docs/development/step08rebuild/*.json, *.csv
# - 공개 가능한 것만 적는다: 자료 별칭·쪽·직접 쓴 짧은 항목명. 강의 원문·파일 경로·부작용 목록은 넣지 않는다.
# - 실행: python tools/content/pharm/make_rebuild_reports.py
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import mechanism_registry as REG  # noqa: E402
import antimicrobial_flows as AM  # noqa: E402

OUT = os.path.join(ROOT, 'docs', 'development', 'step08rebuild')
DATE = '2026-12-03'
os.makedirs(OUT, exist_ok=True)


def wj(name, obj):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write('\n')


def wc(name, head, rows):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(head)
        for r in rows:
            w.writerow(r)


def flows():
    idx = json.load(open(os.path.join(ROOT, 'content', 'mechanisms', 'index.json'), encoding='utf-8'))['mechanisms']
    return [json.load(open(os.path.join(ROOT, 'content', 'mechanisms', m['mechanism_id'] + '.json'), encoding='utf-8')) for m in idx]


DOCS = flows()
STATUS = {'beta_lactam': 'BROWSER_VALIDATED', 'vancomycin': 'BROWSER_VALIDATED', 'tetracycline': 'BROWSER_VALIDATED'}

# ---------------- 계층 ----------------
meta = {'date': DATE, 'generated_by': 'tools/content/pharm/make_rebuild_reports.py', 'note': '근거는 자료 별칭+쪽. 강의 원문 없음.', 'statuses': REG.STATUSES}
wj('PHARMACOLOGY_CHAPTER_HIERARCHY.json', dict(meta, **REG.PHARM_HIERARCHY))
wj('MICROBIOLOGY_CHAPTER_HIERARCHY.json', dict(meta, **REG.MICRO_HIERARCHY))

# ---------------- 약물 프로필·표적 ----------------
prof = []
for p in REG.PROFILES:
    q = dict(p)
    for mid in q['mechanism_ids']:
        if STATUS.get(mid):
            q['validation_status'] = STATUS[mid]
    prof.append(q)
wj('DRUG_MECHANISM_PROFILE_REGISTRY.json', dict(meta, count=len(prof), profiles=prof,
   privacy='이름·분류·표적·작용 종류·근거(별칭+쪽)만. 부작용·금기·상호작용 목록, 상품명, 용량은 넣지 않는다.'))
wj('DRUG_TARGET_REGISTRY.json', dict(meta, count=len(REG.TARGETS), targets=REG.TARGETS,
   note='STEP 08 REBUILD에서 FLOW에 쓰는 표적만. 이전 전체 목록은 docs/development/DRUG_TARGET_REGISTRY.json.'))

# ---------------- 약물 × 기전 행렬 ----------------
fl = {d['mechanism_id']: d for d in DOCS}
rows = []
for p in prof:
    for mid in p['mechanism_ids']:
        d = fl.get(mid)
        rows.append([p['drug_id'], p['name_ko'], ';'.join(p['drug_class_ids']), mid, ';'.join(p['primary_target_ids']), ';'.join(p['secondary_target_ids']),
                     ';'.join(p['action_types']), 'FLOW' if d else '-', len(d['steps']) if d else 0, p['validation_status'], ';'.join(p['evidence_refs'])])
wc('DRUG_MECHANISM_MATRIX.csv', ['drug_id', 'name_ko', 'drug_class_ids', 'mechanism_id', 'primary_targets', 'secondary_targets', 'action_types', 'flow', 'flow_steps', 'validation_status', 'evidence_refs'], rows)


def modules(h):
    for ch in h['chapters']:
        if not ch['categories']:
            yield ch, None, None
        for cat in ch['categories']:
            for m in cat['modules']:
                yield ch, cat, m


def cov(h, name):
    rows = []
    for ch, cat, m in modules(h):
        if m is None:
            rows.append([ch['chapter_id'], ch['name_ko'], ch['source'], '-', '-', 'NOT_STARTED', '', ';'.join(ch['quiz_lessons']), '', '기전 모듈로 아직 나누지 않음(QUIZ만)'])
            continue
        st = m['status']
        for f in m['flows']:
            st = STATUS.get(f, st)
        rows.append([ch['chapter_id'], ch['name_ko'], ch['source'], cat['name_ko'], m['module_id'], st, ';'.join(m['flows']), ';'.join(m['quiz_lessons']), ';'.join(m['evidence_refs']), m['note']])
    wc(name, ['chapter_id', 'chapter', 'source', 'category', 'module_id', 'status', 'flows', 'quiz_lessons', 'evidence_refs', 'note'], rows)


cov(REG.PHARM_HIERARCHY, 'PHARMACOLOGY_MECHANISM_COVERAGE.csv')
cov(REG.MICRO_HIERARCHY, 'MICROBIOLOGY_MECHANISM_COVERAGE.csv')

# ---------------- 미생물·면역 ----------------
wj('MICROORGANISM_REGISTRY.json', dict(meta, organisms=[
    {'organism_id': 'mic.gram_positive_coccus', 'name_ko': '그람양성 알균(계열 대표)', 'model': AM.COCCUS, 'model_status': 'PROCEDURAL_CONCEPTUAL', 'used_in': ['beta_lactam'], 'evidence_refs': ['R.MI p11'], 'note': '특정 종이 아님'},
    {'organism_id': 'mic.gram_negative_bacillus', 'name_ko': '그람음성 막대균(계열 대표)', 'model': AM.BACILLUS, 'model_status': 'PROCEDURAL_CONCEPTUAL', 'used_in': ['tetracycline'], 'evidence_refs': ['R.MI p11'], 'note': '특정 종이 아님'},
], note='이번 FLOW에서 쓴 세균 모형만. 전체 목록은 docs/development/MICROORGANISM_REGISTRY.json. 배양·병원성·내성 유도 내용 없음.'))
wj('MICROBIOLOGY_MECHANISM_REGISTRY.json', dict(meta, mechanisms=[
    {'mechanism_id': 'mic.peptidoglycan_wall', 'name_ko': '세균 세포벽(펩티도글리칸)', 'normal_function': '모양 유지·삼투압으로부터 보호', 'gram_difference': '양성: 두꺼운 층·외막 없음 / 음성: 얇은 층 + 외막(LPS)', 'evidence_refs': ['R.MI p10', 'R.MI p11'],
     'stage_kit': 'wall', 'used_by_flows': ['beta_lactam', 'vancomycin'], 'status': 'BROWSER_VALIDATED'},
    {'mechanism_id': 'mic.ribosome_70s', 'name_ko': '세균 리보솜 70S(30S+50S)', 'normal_function': '번역(단백질 합성)', 'host_difference': '사람 80S(40S+60S)', 'evidence_refs': ['R.MI p12', 'R.P13 p36'],
     'stage_kit': 'ribosome', 'used_by_flows': ['tetracycline'], 'status': 'BROWSER_VALIDATED'},
    {'mechanism_id': 'mic.plasmid_resistance', 'name_ko': '플라스미드와 내성 유전자', 'normal_function': '-', 'evidence_refs': ['R.MI p12'], 'stage_kit': None, 'used_by_flows': [], 'status': 'SOURCE_REVIEWED',
     'note': '개념 시각화만 허용. 내성 획득 절차·유전자 조작은 만들지 않는다.'},
]))
wj('IMMUNOLOGY_MECHANISM_REGISTRY.json', dict(meta, mechanisms=[
    {'mechanism_id': 'imm.type1_hypersensitivity', 'name_ko': '제I형(즉시형) 과민반응', 'linked_drug_topic': '페니실린 과민반응(QUIZ에서 분리 예정 FLOW)', 'evidence_refs': ['R.M p34', 'R.M p35', 'R.M p36', 'R.P13 p22'],
     'status': 'SOURCE_REVIEWED', 'flow': None, 'note': '세포벽 FLOW와 섞지 않는다. 다음 단계에서 IgE·비만세포 단계로 별도 FLOW를 만든다(사용자 승인 후).'},
    {'mechanism_id': 'imm.hypersensitivity_types', 'name_ko': '과민반응 1~4형 구분', 'evidence_refs': ['R.M p34', 'R.M p37', 'R.M p38', 'R.M p39'], 'status': 'SOURCE_REVIEWED', 'flow': None},
]))

# ---------------- 강의자료 목록(12개 PDF, 582쪽) ----------------
LECT = [('R.P1', '약력학·약동학', 46), ('R.P2', '중추신경계 약물 1', 46), ('R.P3', '중추신경계 약물 2', 48), ('R.P5', '항암제·내분비계 약물', 71), ('R.P6', '호흡기계·위장관계 약물', 60),
        ('R.P7', '자율신경계 약물', 54), ('R.PA', '자율신경 기관별·수용체별 표', 3), ('R.P9', '심혈관계 약물 1', 66), ('R.P10', '심혈관계 약물 2', 48), ('R.P13', '항균제·항결핵제', 64),
        ('R.MI', '감염성 미생물과 감염병', 37), ('R.M', '미생물과 숙주의 방어', 39)]
READ = {'R.P13': ['p4', 'p6', 'p16', 'p17', 'p20', 'p22', 'p23', 'p33', 'p36', 'p41', 'p43', 'p45', 'p46', 'p51', 'p52', 'p53', 'p56', 'p57'], 'R.P10': ['p19', 'p20'], 'R.P2': ['p26', 'p27', 'p29'], 'R.P6': ['p42', 'p44', 'p45', 'p46', 'p47'], 'R.P5': ['p9', 'p10', 'p15', 'p16', 'p20', 'p21', 'p53', 'p54', 'p55'], 'R.MI': ['p10', 'p11', 'p12', 'p13'], 'R.M': ['p34', 'p35', 'p36', 'p37', 'p38', 'p39']}
used = {}
for d in DOCS:
    for s in d['steps']:
        for e in s.get('evidence', []):
            a, pg = e.split(' ')
            used.setdefault(a, set()).add(pg)
rows = []
for a, t, n in LECT:
    rows.append([a, t, n, ';'.join(READ.get(a, [])), ';'.join(sorted(used.get(a, []), key=lambda x: int(x[1:]))), 'LECTURE', '비공개(공개 번들 제외)'])
rows.append(['합계', '12개 PDF', sum(x[2] for x in LECT), '', '', '', ''])
wc('TEXTBOOK_COVERAGE_MATRIX.csv', ['alias', 'title', 'pages', 'pages_read_in_rebuild', 'pages_cited_by_flows', 'source_type', 'distribution'], rows)

# ---------------- 근거 레지스트리(단계별 주장) ----------------
claims = []
for d in DOCS:
    if d['mechanism_id'] not in STATUS:
        continue
    for s in d['steps']:
        claims.append({'mechanism_id': d['mechanism_id'], 'step_id': s['id'], 'claim': s['title'], 'evidence_refs': s.get('evidence', []),
                       'basis': 'SUPPLEMENTARY' if s.get('supplementary') else ('LECTURE' if s.get('evidence') else 'CONNECTOR'),
                       'supplementary_note': s.get('supplementary', ''), 'professor_emphasis': None})
wj('MEDICAL_EVIDENCE_REGISTRY.json', dict(meta, claims=claims, reviewer='AI 자료 대조(Claude) — 전문가 검토 아님',
   professor_emphasis_note='녹음 전사본이 없어 교수님 강조 표시는 0건이다. 임의로 만들지 않았다.'))

# ---------------- 기전 분리 감사(QUIZ 문제 + FLOW) ----------------
sys.path.insert(0, os.path.join(ROOT, 'tools', 'content'))
import flow_lessons_06 as S06  # noqa: E402
import flow_lessons_rx as RX  # noqa: E402
NURSE = ['간호', '환자', '교육', '투여', '복용', '알레르기', '모니터']
old_am = [x for x in S06.LESSONS if x['id'] == 'rx.antimicrobial'][0]['steps']
OLD_GROUP = {0: '왜 세균만', 1: 'β-lactam', 2: 'β-lactam', 5: 'β-lactam', 3: 'β-lactam', 6: '단백질 합성 억제제', 8: '단백질 합성 억제제', 7: '단백질 합성 억제제',
             10: '엽산 합성 억제제', 11: 'DNA 복제 억제제', 12: '혐기균', 13: '내성', 14: '내성', 4: '(빠짐)', 9: '(빠짐)'}
NEW_GROUP = {0: '왜 세균만', 1: 'β-lactam', 5: 'vancomycin', 6: '단백질 합성 억제제', 8: '단백질 합성 억제제', 10: '엽산 합성 억제제', 11: 'DNA 복제 억제제', 12: '혐기균',
             2: '내성', 13: '내성', 14: '내성', 3: '간호 판단(기전과 별개)', 7: '간호 판단(기전과 별개)', 4: '(빠짐, 원본 보존)', 9: '(빠짐, 원본 보존)'}
ISSUE = {2: '내성 효소 문제가 β-lactam 작용 사슬 안에 있었음 → 내성 묶음으로', 5: '다른 기전(전구체 결합)이 β-lactam 사슬 안에 있었음 → 별도 묶음',
         3: '간호(알레르기) 문제가 기전 사슬 안에 있었음 → 간호 판단 묶음', 7: '복용 교육 문제가 단백질 합성 사슬 안에 있었음 → 간호 판단 묶음'}


def cls(s):
    q = s['q']
    inp = (s.get('question') or {}).get('input') if isinstance(s.get('question'), dict) else None
    if any(w in q for w in NURSE) or '잘못된 수행' in q:
        return 'QUIZ_ONLY'
    if s.get('ops'):
        return 'INTERACTIVE_MECHANISM'
    if s.get('fx'):
        return 'ANIMATED_MECHANISM'
    if inp == 'pick' or '[구조 찾기]' in q:
        return 'STRUCTURE_VIEW'
    return 'QUIZ_ONLY'


rows = []
for i, s in enumerate(old_am):
    c = cls(s)
    if i in (2, 3, 5, 7):
        before = 'INVALID_MECHANISM_BINDING'
    else:
        before = c
    rows.append(['rx.antimicrobial', i, s['q'][:60].replace('\n', ' '), OLD_GROUP.get(i, ''), NEW_GROUP.get(i, ''), before, c, ISSUE.get(i, ''), 'FIXED' if i in ISSUE else ('KEPT' if '빠짐' not in NEW_GROUP.get(i, '') else 'REMOVED_IN_R4_SOURCE_KEPT')])
# 다른 약리 QUIZ (2026-12-03 사용자 승인 "다른 단원도 분리"): 간호 판단 문제는 단원 끝 '간호 판단(기전과 별개)' 묶음으로 옮겼다.
# 자동 탐지 후보 중 기전 질문인데 '환자'라는 말만 들어간 것은 사람이 읽고 사슬에 남겼다(KEPT_MECHANISM).
KEPT_MECH = {
    '손 떨림': 'β2가 뼈대근육에도 있어 생기는 기전 질문', '천식 환자에게 더 피해야 할': 'β2 차단(선택성) 기전 비교', 'bethanechol을 특히': '무스카린 자극 → 기관지 수축 기전 결과',
    'neostigmine': '효소 억제 → ACh 증가 기전', '반감기가 몇 번': '약동학 계산', '티라민': 'MAO 억제 → 티라민 분해 안 됨 기전',
    '히스타민을 내보내': '알레르기 기전(비만세포)', 'H1 항히스타민제': 'H1 차단 작용', 'acarbose': '탄수화물 흡수 지연 기전', '그레이브스병': 'β 차단으로 증상 억제 기전',
}
for L in RX.LESSONS:
    if L['id'] == 'rx.antimicrobial':
        continue
    names = RX.HUD[L['id']][1]
    nodes = RX.HUD[L['id']][2]
    for gi, name in enumerate(names):
        for n in nodes[gi]:
            s = L['steps'][n - 1]
            c = cls(s)
            nursing_group = name.startswith('간호 판단')
            cand = c == 'QUIZ_ONLY' and any(w in s['q'] for w in NURSE)
            kept = next((v for k, v in KEPT_MECH.items() if k in s['q']), '')
            if nursing_group and '(기전과 별개)' in name:
                rows.append([L['id'], n - 1, s['q'][:60].replace(chr(10), ' '), '(기전 사슬 안)', name, 'INVALID_MECHANISM_BINDING', 'QUIZ_ONLY', '간호 판단 문제가 기전 사슬 안에 있었음 → 간호 판단 묶음', 'FIXED'])
            elif cand and not nursing_group:
                rows.append([L['id'], n - 1, s['q'][:60].replace(chr(10), ' '), name, name, c, 'INTERACTIVE_MECHANISM' if kept else c, '자동 탐지 후보였으나 기전 질문: ' + kept if kept else '검토 필요', 'KEPT_MECHANISM' if kept else 'REVIEW_NEXT'])
            else:
                rows.append([L['id'], n - 1, s['q'][:60].replace(chr(10), ' '), name, name, c, c, '', 'KEPT'])
for d in DOCS:
    rows.append([d['mechanism_id'] + ' (FLOW)', '-', d['title'], '-', d.get('mechanism_class', '-'), '-', 'MULTISCALE_INTERACTIVE', '기전 혼합 검사기 통과', STATUS.get(d['mechanism_id'], 'FLOW_PLAYABLE')])
wc('MECHANISM_SEPARATION_AUDIT.csv', ['content', 'index', 'question_or_title', 'group_before', 'group_after', 'class_before', 'class_after', 'issue', 'action'], rows)
print('rebuild reports ->', os.path.relpath(OUT, ROOT), 'audit rows', len(rows))
inv = [r for r in rows if r[5] == 'INVALID_MECHANISM_BINDING']
print('INVALID_MECHANISM_BINDING', len(inv), 'fixed', len([r for r in inv if r[8] == 'FIXED']), 'review_next', len([r for r in rows if r[8] == 'REVIEW_NEXT']), 'kept_mech', len([r for r in rows if r[8] == 'KEPT_MECHANISM']))
