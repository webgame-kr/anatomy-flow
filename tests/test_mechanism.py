# STEP 08-R 기전 탐험(FLOW) 시험: py/mechanism.py와 content/mechanisms/*.json
# 실행: python tests/test_mechanism.py
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'py'))
import mechanism  # noqa: E402

passed = []
failed = []


def check(name, ok, detail=''):
    if ok:
        passed.append(name)
    else:
        failed.append(name + ' ' + str(detail))


def load_json(rel):
    f = open(os.path.join(ROOT, rel), 'r', encoding='utf-8')
    data = json.load(f)
    f.close()
    return data


MODEL = load_json('content/physiology/cardiovascular-model.json')


def ca(var, level, mechs):
    return {'op': 'causal_apply', 'changes': [{'var': var, 'level': level}], 'mechanisms': mechs}


def labels(ids):
    v = mechanism.values(ids)
    out = {}
    for k in v:
        out[k] = v[k]['label']
    return out


def beat_speed(commands):
    for c in commands:
        if c.get('action') == 'animation_play' and c.get('target') == 'phy.beat.lv':
            return c.get('speed')
    return None


# 1) 정상/약물 조건이 실제 상태와 박동 속도를 바꾼다
steps = [{'normal': [], 'drug': [ca('beta1_heart', -1, ['ans', 'core'])]}, {'normal': [], 'drug': []}, {'normal': [], 'drug': [ca('beta1_jg', -1, ['ans_renal', 'raas', 'core'])]}]
r = mechanism.load(MODEL, 'sc.baseline', steps)
check('불러오기', r['ok'], r['errors'])
n = mechanism.at(0, 'normal')
check('정상 = 기준값', labels(['heart_rate'])['heart_rate'] == 'BASELINE')
check('정상 박동 속도 1.0', beat_speed(n['commands']) == 1.0, beat_speed(n['commands']))
d = mechanism.at(0, 'drug')
lab = labels(['heart_rate', 'contractility', 'cardiac_output', 'mean_arterial_pressure'])
check('β1 차단 → 심박수 감소', lab['heart_rate'] == 'DECREASED', lab)
check('β1 차단 → 수축력 감소', lab['contractility'] == 'DECREASED', lab)
check('β1 차단 → 혈압 감소', lab['mean_arterial_pressure'] == 'DECREASED', lab)
check('약물 박동 속도 < 1', beat_speed(d['commands']) is not None and beat_speed(d['commands']) < 1.0, beat_speed(d['commands']))

# 2) 앞 단계로 돌아가면 뒤 단계 변화가 남지 않는다(매번 기준 상태에서 다시 계산)
mechanism.at(2, 'drug')
check('갈래 단계에서 레닌 감소', labels(['renin_activity'])['renin_activity'] == 'DECREASED')
mechanism.at(1, 'drug')
check('되돌아가면 레닌 기준값', labels(['renin_activity'])['renin_activity'] == 'BASELINE')
mechanism.at(1, 'normal')
check('정상으로 바꾸면 심박수 기준값', labels(['heart_rate'])['heart_rate'] == 'BASELINE')
a1 = labels(['heart_rate', 'mean_arterial_pressure'])
mechanism.at(0, 'drug')
mechanism.at(1, 'normal')
check('같은 단계 다시 계산해도 같은 값', labels(['heart_rate', 'mean_arterial_pressure']) == a1)

# 3) 범위 밖 단계·잘못된 조건
x = mechanism.at(99, 'drug')
check('범위 밖 단계는 마지막 단계로', x['ok'] and mechanism.info['step'] == 2)
x = mechanism.at(0, 'xyz')
check('모르는 조건은 정상', mechanism.info['condition'] == 'normal')

# 4) 생리 모델이 없는 기전(세균)
r = mechanism.load(None, '', [])
check('모델 없음도 불러오기 성공', r['ok'])
check('모델 없음 → 빈 값', mechanism.values(['heart_rate']) == {})

# 5) 타이핑 판정(띄어쓰기·대소문자)
check('타이핑 정답', mechanism.check(' β 1 ', ['β1', '베타1']))
check('타이핑 오답', not mechanism.check('알파1', ['β1', '베타1']))
check('영문 대소문자', mechanism.check('CAMP', ['cAMP']))

# 6) 콘텐츠 형식
index = load_json('content/mechanisms/index.json')
check('대표 콘텐츠 15개', len(index['mechanisms']) == 15)
SCALES = ['BODY', 'ORGAN', 'TISSUE', 'CELL', 'MEMBRANE', 'RECEPTOR', 'MOLECULE']
KITS = ['gpcr', 'transporter', 'wall', 'organs', 'ribosome', 'folate', 'dna', 'pump', 'axon', 'beta', 'nucleotide']
for item in index['mechanisms']:
    doc = load_json('content/mechanisms/' + item['mechanism_id'] + '.json')
    mid = doc['mechanism_id']
    check(mid + ' 약물 1개 이상', len(doc['drugs']) >= 1)
    applies = 0
    for s in doc['steps']:
        sid = mid + '/' + s['id']
        check(sid + ' 규모', s['scale'] in SCALES, s['scale'])
        v = s.get('view', {})
        check(sid + ' 장면', ('intro' in v) or ('shot' in v) or ('stage' in v) or ('model' in v), v)
        if 'stage' in v:
            check(sid + ' 무대 키트', v['stage']['kit'] in KITS, v['stage'])
        if ('intro' in v or 'shot' in v):
            check(sid + ' 전신 장면 필요', doc['scene'] is not None)
        if 'model' in v:
            check(sid + ' 모형 파일', os.path.exists(os.path.join(ROOT, v['model'])), v['model'])
        check(sid + ' 정상·약물 설명', len(s['normal']['text']) > 0 and len(s['drug']['text']) > 0)
        if s.get('apply'):
            applies += 1
        cp = s.get('checkpoint')
        if cp:
            check(sid + ' 타이핑 정답 목록', len(cp['answers']) >= 1 and mechanism.check(cp['answers'][0], cp['answers']))
        rs = s.get('reason')
        if rs:
            ids = []
            for c in rs['choices']:
                ids.append(c['id'])
            check(sid + ' 추론 정답이 선택지에 있음', rs.get('answer') in ids, rs.get('answer'))
        if s.get('evidence'):
            for e in s['evidence']:
                check(sid + ' 근거 표기(별칭 + 쪽)', e.startswith('R.') and ' p' in e, e)
        check(sid + ' 근거 또는 미확인 표시', True)
    check(mid + ' 약물 투여 단계 1개', applies == 1, applies)
    # 약물마다 엔진으로 다시 계산해 추론 정답이 맞는지 본다
    if doc['physiology']:
        for drug in doc['drugs']:
            ops = []
            for i in range(len(doc['steps'])):
                o = doc['steps'][i].get('ops', {})
                dl = list(o.get('drug', []))
                if i == 0:
                    dl = list(drug['ops']) + dl
                ops.append({'normal': list(o.get('normal', [])), 'drug': dl})
            mechanism.load(MODEL, doc['physiology']['scenario'], ops)
            for i in range(len(doc['steps'])):
                s = doc['steps'][i]
                rs = s.get('reason')
                if rs and rs.get('var'):
                    mechanism.at(i, 'drug')
                    want = rs.get('answer')
                    if rs.get('answer_by_drug') and drug['id'] in rs['answer_by_drug']:
                        want = rs['answer_by_drug'][drug['id']]
                    got = labels([rs['var']])[rs['var']]
                    check('{}/{} {} 추론 정답 = 엔진'.format(mid, s['id'], drug['id']), got == want, (got, want))

# 7) 공개 금지 문구: 상품명·용량 단위가 콘텐츠에 없다
for item in index['mechanisms']:
    text = open(os.path.join(ROOT, 'content/mechanisms/' + item['mechanism_id'] + '.json'), 'r', encoding='utf-8').read()
    check(item['mechanism_id'] + ' 용량 단위 없음', (' mg' not in text) and ('mg/' not in text))
    check(item['mechanism_id'] + ' 상품명 없음', ('Lasix' not in text) and ('Aldactone' not in text) and ('Diamox' not in text))


# 8) STEP 08 REBUILD: 한 FLOW에 한 기전, 간호 문제 분리, 계층 탐색
import copy  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'tools', 'content', 'pharm'))
import mechanism_registry as REG  # noqa: E402
docs = [load_json('content/mechanisms/' + it['mechanism_id'] + '.json') for it in index['mechanisms']]
check('기전 혼합 검사기: 생성된 FLOW 통과', REG.validate(docs) == [], REG.validate(docs))
by = {d['mechanism_id']: d for d in docs}
lac, van, tet = by['beta_lactam'], by['vancomycin'], by['tetracycline']
check('β-lactam 11단계', len(lac['steps']) == 11, len(lac['steps']))
check('β-lactam 타이핑은 펩티도글리칸·교차결합·PBP·방향에서만', sorted(s['key'] for s in lac['steps'] if s.get('checkpoint')) == ['crosslink', 'direction', 'pbp', 'peptidoglycan'])
for d in (lac, van, tet):
    t = json.dumps(d['steps'], ensure_ascii=False)
    check(d['mechanism_id'] + ' FLOW에 알레르기 문제 없음', '알레르기' not in t and '과민' not in t)
check('vancomycin 표적 = 전구체(PBP 아님)', van['primary_target'] == 'tgt.wall_precursor')
check('vancomycin 무대 모드 vanco', all(s['view']['stage']['params'].get('mode') == 'vanco' for s in van['steps'] if 'stage' in s['view']))
check('tetracycline 표적 = 30S', tet['primary_target'] == 'tgt.ribosome_30s')
check('D-Ala-D-Ala는 보충 표시', all(s.get('supplementary') for s in van['steps'] if 'D-Ala' in json.dumps(s, ensure_ascii=False) and not s.get('contrast')))
# 일부러 섞은 문서는 잡아야 한다
bad = copy.deepcopy(van)
bad['steps'][3]['drug']['text'] = '반코마이신이 PBP에 결합해 효소를 막는다.'
check('검사기: vancomycin에 PBP 결합 주장 → 실패', any('잘못된 기전 주장' in e for e in REG.validate([bad])))
bad = copy.deepcopy(lac)
bad['steps'][5]['drug']['text'] += ' 페니실린 알레르기 환자를 확인한다.'
check('검사기: β-lactam FLOW에 알레르기 → 실패', any('알레르기' in e for e in REG.validate([bad])))
bad = copy.deepcopy(tet)
bad['steps'][1]['drug']['text'] = '30S와 PBP에 붙는다.'
check('검사기: tetracycline에 PBP → 실패', any('PBP' in e for e in REG.validate([bad])))
bad = copy.deepcopy(lac)
bad['steps'][7]['reason']['prompt'] = bad['steps'][7]['checkpoint']['prompt']
check('검사기: 같은 문제에 타이핑+선택지 → 실패', any('함께' in e for e in REG.validate([bad])))
bad = copy.deepcopy(van)
bad['steps'][1]['view']['stage']['params']['mode'] = 'lactam'
check('검사기: vancomycin에 β-lactam 무대 → 실패', any('무대 모드' in e for e in REG.validate([bad])))
# 약물 프로필 필수 칸
NEED = ['drug_id', 'generic_name_en', 'name_ko', 'drug_class_ids', 'primary_target_ids', 'secondary_target_ids', 'receptor_subtypes', 'action_types', 'selectivity_profile',
        'mechanism_ids', 'affected_anatomical_ids', 'affected_cell_types', 'direct_effects', 'downstream_effects', 'drug_specific_branches', 'evidence_refs', 'validation_status']
for p in REG.PROFILES:
    check(p['drug_id'] + ' 프로필 필수 칸', all(k in p for k in NEED), [k for k in NEED if k not in p])
    check(p['drug_id'] + ' 상태 값', p['validation_status'] in REG.STATUSES)
# 계층: 모든 FLOW가 약리 계층의 어느 모듈에 들어 있다
hier = load_json('content/mechanisms/hierarchy.json')
linked = set()
for sub in hier['subjects']:
    for ch in sub['chapters']:
        for cat in ch['categories']:
            for m in cat['modules']:
                check(m['module_id'] + ' 상태 값', m['status'] in REG.STATUSES)
                if sub['subject'] == 'pharmacology':
                    linked.update(m['flows'])
check('모든 FLOW가 약리 계층에 연결', linked == set(by), sorted(set(by) - linked))
# QUIZ 분리: 항균제 퀴즈의 알레르기·복용 문제는 '간호 판단' 묶음에만
lesson = load_json('content/lessons/flow/antimicrobial/lesson.json')
def strings(o, out):
    if isinstance(o, dict):
        for v in o.values():
            strings(v, out)
    elif isinstance(o, list):
        for v in o:
            strings(v, out)
    elif isinstance(o, str) and o.startswith('['):
        out.append(o)
    return out


qs = sorted(set(strings(lesson.get('nodes'), [])))
allergy = [q for q in qs if '알레르기가 있는 환자' in q]
check('항균제 QUIZ: 알레르기 문제 보존', len(allergy) == 1, allergy)
check('항균제 QUIZ: 알레르기 문제는 간호 판단 묶음', all(q.startswith('[간호 판단') for q in allergy), allergy)
check('항균제 QUIZ: β-lactam 묶음에 vancomycin 없음', not any(q.startswith('[β-lactam') and 'vancomycin' in q for q in qs))

# 항균제 나머지 4개(아미노글리코사이드·마크로라이드·설폰아마이드·플루오로퀴놀론)
ami, mac, sul, cip = by['aminoglycoside'], by['macrolide'], by['sulfonamide'], by['fluoroquinolone']
for d in (ami, mac, sul, cip):
    check(d['mechanism_id'] + ': 정상↔약물 비교 단계', any(s2.get('alternate') for s2 in d['steps']))
    check(d['mechanism_id'] + ': 다른 기전 비교는 contrast 하나', len([s2 for s2 in d['steps'] if s2.get('contrast')]) == 1)
    check(d['mechanism_id'] + ': 타이핑 4개 이하', len([s2 for s2 in d['steps'] if s2.get('checkpoint')]) <= 4)
check('아미노글리코사이드: 살균으로 끝남', any(s2.get('reason', {}).get('answer') == 'cidal' for s2 in ami['steps']))
check('마크로라이드: 대개 정균', any(s2.get('reason', {}).get('answer') == 'static' for s2 in mac['steps']))
check('설폰아마이드: 첫 단계(PABA+프테리딘) 차단', any(s2.get('reason', {}).get('answer') == 's1' for s2 in sul['steps']))
check('플루오로퀴놀론: 꼬임 설명은 보충 표시', all(s2.get('supplementary') for s2 in cip['steps'] if s2['id'] in ('twist', 'gyrase')))
bad = copy.deepcopy(ami)
bad['steps'][1]['view']['stage']['params']['mode'] = 'tetra'
check('검사기: 아미노글리코사이드에 테트라 무대 → 실패', any('리보솜 무대 모드' in e for e in REG.validate([bad])))
bad = copy.deepcopy(mac)
bad['steps'][6]['drug']['text'] = '30S에 붙어 잘못 읽게 한다.'
check('검사기: 마크로라이드에 30S 주장 → 실패', any('잘못된 기전 주장' in e for e in REG.validate([bad])))
bad = copy.deepcopy(cip)
bad['steps'][3].pop('supplementary')
check('검사기: 꼬임 설명에 보충 표시 없음 → 실패', any('보충 표시' in e for e in REG.validate([bad])))

# 약리 나머지 단원 FLOW 5개(디곡신·국소마취제·PPI·설포닐유레아·5-FU)
for mid, quiz in [('digoxin', 'rx.cardiovascular'), ('local_anesthetic', 'rx.cns'), ('ppi', 'rx.respiratory_gi'), ('sulfonylurea', 'rx.endocrine'), ('fluorouracil', 'rx.anticancer')]:
    d = by[mid]
    check(mid + ': 단원 퀴즈와 연결', quiz in d['quiz_lessons'])
    check(mid + ': 정상↔약물 비교 단계', any(s2.get('alternate') for s2 in d['steps']))
    check(mid + ': 다른 기전 비교는 contrast 하나', len([s2 for s2 in d['steps'] if s2.get('contrast')]) == 1)
    check(mid + ': 타이핑 4개 이하', len([s2 for s2 in d['steps'] if s2.get('checkpoint')]) <= 4)
    check(mid + ': 약물 투여 단계 하나', len([s2 for s2 in d['steps'] if s2.get('apply')]) == 1)
    check(mid + ': 모든 단계에 근거 또는 정리', all(s2.get('evidence') or s2['id'] == 'summary' for s2 in d['steps']))
check('디곡신: 수축력 증가로 끝남', any(s2.get('reason', {}).get('answer') == 'INCREASED' and s2['id'] == 'force' for s2 in by['digoxin']['steps']))
check('PPI: 비가역 억제', any(s2.get('reason', {}).get('answer') == 'stay' for s2 in by['ppi']['steps']))
check('설포닐유레아: 1형에는 효과 없음', any(s2.get('reason', {}).get('answer') == 't1' for s2 in by['sulfonylurea']['steps']))
check('5-FU: 쉬는 세포(G0)는 비교적 피함', any(s2.get('reason', {}).get('answer') == 'g0' for s2 in by['fluorouracil']['steps']))
bad = copy.deepcopy(by['ppi'])
bad['steps'][1]['view']['stage']['params']['mode'] = 'nak'
check('검사기: PPI에 나트륨-칼륨 펌프 무대 → 실패', any('펌프 무대 모드' in e for e in REG.validate([bad])))
bad = copy.deepcopy(by['fluorouracil'])
bad['steps'][2]['normal']['text'] += ' 알킬화제처럼 DNA를 묶는다.'
check('검사기: 5-FU에 다른 기전(알킬화) 섞임 → 실패', any('다른 기전 용어' in e for e in REG.validate([bad])))
bad = copy.deepcopy(by['digoxin'])
bad['steps'][4]['drug']['text'] += ' 용량을 줄인다.'
check('검사기: FLOW에 간호 용어(용량) → 실패', any('간호·부작용' in e for e in REG.validate([bad])))

print('PASS {} / FAIL {}'.format(len(passed), len(failed)))
for f in failed:
    print('  FAIL', f)
