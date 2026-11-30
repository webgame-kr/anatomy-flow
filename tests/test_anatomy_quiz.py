# STEP 05-E 해부학 퀴즈 테스트: 문제 만들기·정답 판정·정답 노출 방지·범위·결과
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'py'))
import anatomy_quiz as Q  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')
L = json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'atlas', 'learning.json'), encoding='utf-8'))
BANK = L['quiz']
ok = 0
bad = 0


def check(name, cond):
    global ok, bad
    if cond:
        ok += 1
    else:
        bad += 1
    print(('PASS ' if cond else 'FAIL ') + name)


check('불러오기 전에는 문제를 만들지 않음', Q.make({'count': 3})['ok'] is False)
check('잘못된 문제 은행은 실패', Q.load({'x': 1})['ok'] is False)
check('문제 은행 불러오기', Q.load(BANK)['ok'])
check('문제 수 0은 실패', Q.make({'count': 0})['ok'] is False)

# 유형마다 실제로 풀기
for t in Q.TYPES:
    r = Q.make({'types': [t], 'count': 4, 'seed': 7})
    check(f'{t}: 문제 만들기', r['ok'] and r['count'] >= 1)
    n = r['count']
    leak = False
    good = True
    for _ in range(n):
        v = Q.view()
        if 'answers' in v or 'explain' in v or 'name' in v:
            leak = True
        if t in ('locate', 'sequence', 'relation', 'function', 'pathology') and 'target' in v:
            leak = True
        q = Q.QUIZ[Q.POS]
        a = Q.answer([q['target']] if t == 'locate' else q['answers'][0])
        good = good and a['correct']
    check(f'{t}: 제출 전 정답·해설을 보내지 않음', not leak)
    check(f'{t}: 등록된 정답을 정답으로 판정', good)
    check(f'{t}: 끝나면 더 풀 문제 없음', Q.answer('x')['ok'] is False and Q.view() is None)

# 오답
Q.make({'types': ['identify'], 'count': 3, 'seed': 1})
a = Q.answer('아무말')
check('틀린 입력은 오답', a['correct'] is False and a['right'] != '')
check('비슷한 말(일부 글자)은 정답이 아님', Q.answer(Q.QUIZ[Q.POS]['answers'][0][:-1] + '것')['correct'] is False)
q = Q.QUIZ[Q.POS]
check('띄어쓰기·영문 대소문자 차이는 허용', Q.answer(' ' + q['answers'][1].upper() + ' ')['correct'])
s = Q.summary()
check('결과: 정답률·오답 목록', s['total'] == 3 and s['right'] == 1 and len(s['wrong']) == 2 and s['rate'] == 33.3)
Q.make({'types': ['locate'], 'count': 2, 'seed': 2})
check('3D 선택: 다른 구조면 오답', Q.answer(['ana.none'])['correct'] is False)
check('3D 선택: 하위 구조를 골라 상위가 정답이면 정답', Q.answer(['x.part', Q.QUIZ[Q.POS]['target']])['correct'])
check('3D 선택: 포기(빈 목록)는 오답 처리', Q.make({'types': ['locate'], 'count': 1})['ok'] and Q.answer([])['correct'] is False)

# 범위
r = Q.make({'types': ['identify'], 'scope': {'kind': 'system', 'value': 'urinary'}, 'count': 20})
check('계통 범위: 비뇨기계만', r['ok'] and all(Q.BY_ID[q['target']]['system'] == 'urinary' for q in Q.QUIZ))
r = Q.make({'types': ['identify', 'choice'], 'scope': {'kind': 'ids', 'ids': ['cv.heart']}, 'count': 10})
check('구조 목록 범위', r['ok'] and all(q['target'] == 'cv.heart' for q in Q.QUIZ) and r['count'] == 2)
check('맞는 문제가 없으면 실패 이유', Q.make({'types': ['locate'], 'scope': {'kind': 'ids', 'ids': ['none']}, 'count': 3})['ok'] is False)

# 선지 품질
bad_choice = 0
for seed in range(12):
    Q.make({'types': ['choice', 'relation', 'function', 'pathology'], 'count': 40, 'seed': seed})
    for q in Q.QUIZ:
        c = q['choices']
        if len(c) != len(set(c)) or c.count(q['answers'][0]) != 1 or len(c) < 4:
            bad_choice += 1
check('선지 4개·중복 없음·정답 1개(12회 × 40문제)', bad_choice == 0)
dup = 0
for seed in range(6):
    Q.make({'count': 30, 'seed': seed})
    keys = [(q['type'], q['text'], q['target']) for q in Q.QUIZ]
    dup += len(keys) - len(set(keys))
check('한 회에 같은 문제 중복 없음', dup == 0)
a1 = [q['text'] + str(q.get('choices')) for q in (Q.make({'count': 8, 'seed': 3}) and Q.QUIZ)]
a2 = [q['text'] + str(q.get('choices')) for q in (Q.make({'count': 8, 'seed': 4}) and Q.QUIZ)]
check('순서·선지가 무작위로 바뀜', a1 != a2)

# 문제 은행 내용
names = [x['name_ko'] for x in BANK['structures']]
check('식별 문제: 같은 이름 구조 없음', len(names) == len(set(names)))
atlas = {x['anatomical_id']: x for x in json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'atlas', 'structures.json'), encoding='utf-8'))['structures']}
check('식별·위치 문제 구조는 모두 실제 3D 모델이 있음', all(atlas[x['id']]['objects'] for x in BANK['structures']))
terms = json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'terminology', 'atlas-terms.json'), encoding='utf-8'))
CONF = terms['confirmed_statuses']
check('한글 이름에 근거가 있는 구조만(기존 등록 또는 용어 근거 확인)', all(atlas[x['id']]['name_ko_status'] != 'TRANSLATION_NEEDED' or (set(terms['terms'][x['id']]['st']) & set(CONF) and x['name_ko'] in terms['terms'][x['id']]['cf']) for x in BANK['structures']))
# STEP 05-G 난이도
check('모든 문제에 난이도(1~3)', all(q.get('difficulty') in (1, 2, 3) for k in ('structures', 'relations', 'sequences', 'functions', 'pathology', 'mechanisms') for q in BANK[k]))
for lv in (1, 2, 3):
    r = Q.make({'scope': {'kind': 'all'}, 'types': Q.TYPES, 'count': 20, 'seed': lv, 'level': lv})
    lv_ok = r['ok'] and all(q['difficulty'] == lv for q in Q.QUIZ)
    check('난이도 {} 문제만 출제'.format(lv), lv_ok)
    check('난이도 {} 화면 문제에 정답이 없음'.format(lv), 'answers' not in r['question'] and 'name' not in r['question'] and 'explain' not in r['question'])
    check('난이도 {} 문제가 서로 다른 유형'.format(lv), len({q['type'] for q in Q.QUIZ}) >= 3)
check('잘못된 난이도 거절', not Q.make({'level': 9})['ok'])
left = [x for x in BANK['structures'] if x['name_en'].lower().startswith('left ')]
right = [x for x in BANK['structures'] if x['name_en'].lower().startswith('right ')]
import re as _re
check('왼쪽 구조의 정답에 오른쪽·쪽 없는 한글 이름 없음', len(left) > 50 and all(a.startswith(('왼', '좌')) for x in left for a in x['answers'] if _re.search('[가-힣]', a)))
check('오른쪽 구조의 정답에 왼쪽·쪽 없는 한글 이름 없음', len(right) > 50 and all(a.startswith(('오른', '우')) for x in right for a in x['answers'] if _re.search('[가-힣]', a)))
Q.make({'scope': {'kind': 'all'}, 'types': ['term'], 'count': 5, 'seed': 3})
q0 = Q.QUIZ[0]
en0 = Q.BY_ID[q0['target']]['name_en']
check('용어 문제: 영어 이름은 정답이 아님', Q.answer(en0)['correct'] is False)
check('용어 문제: 동의어도 정답', Q.answer(Q.QUIZ[1]['answers'][-1])['correct'] is True)
for a, b in (('콩팥', '신장'), ('넙다리뼈', '대퇴골'), ('가로막', '횡격막'), ('이자', '췌장')):
    f = [x for x in BANK['structures'] if a in x['answers'] or b in x['answers']]
    check('동의어 {}/{} 같은 구조{}'.format(a, b, '' if f else ' (이 장면에 구조 없음, 생략)'), not f or any(a in x['answers'] and b in x['answers'] for x in f))
Q.make({'scope': {'kind': 'all'}, 'types': ['mechanism'], 'count': 10, 'seed': 5, 'level': 3})
check('기전 문제 근거 있음', all(q['evidence'] for q in Q.QUIZ))
r = Q.answer('틀린 답')
check('결과에 난이도별 성적', 'by_level' in Q.summary())
check('관계 문제: 같은 질문에 정답 하나', len({r['q'] for r in BANK['relations']}) == len(BANK['relations']))
check('관계·순서 문제: 교재·강의 근거 있음', all(r['evidence'] for r in BANK['relations']) and all(x['evidence'] for x in BANK['sequences']))
check('갈래가 여럿인 자리(폐동맥줄기·배대동맥·대동맥활 다음)는 묻지 않음',
      not any(x['names'][i - 1] in ('폐동맥줄기', '배대동맥', '대동맥활', '내림대동맥') for x in BANK['sequences'] for i in x['ask'])
      and not any(r['q'].startswith(('폐동맥줄기', '배대동맥', '대동맥활')) for r in BANK['relations']))
check('기능·병태 문제 근거 별칭이 등록됨', all(f['evidence'][0] in L['refs'] for f in BANK['functions'] + BANK['pathology']))
check('정보 요약 근거 별칭이 모두 등록됨', all(e['alias'] in L['refs'] for o in L['organs'] + L['groups'] for e in o['evidence']))
text = json.dumps(L, ensure_ascii=False)
check('공개 학습 데이터에 교재 파일 경로 없음', '.pdf' not in text and 'references/' not in text and 'nursing/' not in text)

# 수업 범위 문법(py/anatomy_quiz.py)
src = open(os.path.join(ROOT, 'py', 'anatomy_quiz.py'), encoding='utf-8').read()
code = '\n'.join(line.split('#')[0] for line in src.splitlines())
check('수업 범위 밖 문법 없음', not any(k in code for k in ('class ', 'try:', 'except', 'enumerate(', 'zip(', 'lambda', 'yield', 'sorted(', '->', '@')))
print(f'\n통과 {ok} / 실패 {bad}')
sys.exit(1 if bad else 0)
