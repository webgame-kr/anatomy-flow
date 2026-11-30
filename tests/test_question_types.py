# STEP 06 문제 종류·병렬 갈래 Python 테스트
# 실행: 프로젝트 폴더에서  python tests/test_question_types.py

import sys
import json
sys.path.insert(0, 'py')

import lesson
import content_loader
import typing_engine
import biological_state as bs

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


def read(path):
    f = open(path, encoding='utf-8')
    data = json.load(f)
    f.close()
    return data


MODEL = read('content/physiology/cardiovascular-model.json')


def start(path):
    data = read(path)
    if 'physiology' in data:
        data['physiology_model'] = json.loads(json.dumps(MODEL))
    r = lesson.load(data, data['actor_id'])
    return data, r


def node_with(question, answers):
    return {'id': 'n', 'answers': answers, 'anatomical_id': 'a.b', 'question': question}


def bad(question, answers):
    errors = []
    content_loader.check_question(node_with(question, answers), 'n', errors)
    return len(errors) > 0


C = [{'text': '가', 'correct': True, 'why': 'x'}, {'text': '나', 'correct': False, 'why': 'y'}]
check('하나 고르기 정상', not bad({'input': 'choice', 'kind': 'choice', 'choices': C}, ['가']))
check('정답 글자가 허용 정답에 없으면 오류', bad({'input': 'choice', 'kind': 'choice', 'choices': C}, ['나']))
check('까닭이 없는 선택지는 오류', bad({'input': 'choice', 'kind': 'choice', 'choices': [{'text': '가', 'correct': True}, C[1]]}, ['가']))
check('정답이 둘이면 하나 고르기 오류', bad({'input': 'choice', 'kind': 'choice', 'choices': [C[0], {'text': '나', 'correct': True, 'why': 'y'}]}, ['가']))
check('선택지 중복 오류', bad({'input': 'choice', 'kind': 'choice', 'choices': [C[0], C[0]]}, ['가']))
check('여러 개 고르기 정답 글자', content_loader.question_answer({'input': 'multi', 'choices': [C[0], {'text': '다', 'correct': True, 'why': 'z'}, C[1]]}) == '가 | 다')
check('순서 문제 정상', not bad({'input': 'order', 'kind': 'order', 'items': ['1', '2']}, ['1 > 2']))
check('순서 항목 중복 오류', bad({'input': 'order', 'kind': 'order', 'items': ['1', '1']}, ['1 > 1']))
check('구조 찾기: anatomical_id가 정답에 있어야 함', bad({'input': 'pick', 'kind': 'structure'}, ['x']))
check('모르는 입력 방법 오류', bad({'input': 'code', 'kind': 'choice'}, ['x']))
check('모르는 문제 종류 오류', bad({'input': 'typing', 'kind': 'zzz'}, ['x']))
check('순서가 다르면 오답', typing_engine.is_correct('2 > 1', ['1 > 2'], True) == False)
check('여러 개 중 하나가 빠지면 오답', typing_engine.is_correct('가', ['가 | 다'], True) == False)

# 모든 콘텐츠: 처음부터 끝까지 (규칙만)
for path in ['content/lessons/flow/urinary_catheter/lesson.json', 'content/lessons/flow/antihypertensive/lesson.json',
             'content/lessons/flow/inflammation/lesson.json']:
    data, r = start(path)
    check('{}: 불러오기 오류 없음 {}'.format(data['id'], r.get('errors')), r['ok'])
    if not r['ok']:
        continue
    view = lesson.reset()
    steps = 0
    wrong_kept = True
    opened_early = False
    while view['phase'] != 'done' and steps < 60:
        cand = view['candidates'][0]
        for c in view['candidates']:
            for need in data['nodes']:
                if need['node_id'] == c['node']:
                    for req in need.get('requires', []):
                        if req not in view['completed']:
                            opened_early = True
        before = len(view['completed'])
        w = lesson.submit('틀린답')
        if len(w['view']['completed']) != before:
            wrong_kept = False
        s = lesson.submit(cand['answers'][0])
        if s['result'] != 'correct':
            check('{} {}: 정답 판정'.format(data['id'], cand['node']), False)
            break
        view = s['view']
        if s.get('edge') != None and s['edge'] != '':
            view = lesson.arrived('arrived')['view']
        steps += 1
    check('{}: 끝까지 진행 {}단계'.format(data['id'], steps), view['phase'] == 'done' and steps == len(data['nodes']))
    check('{}: 오답이면 진행하지 않음'.format(data['id']), wrong_kept)
    check('{}: 앞 조건이 끝나기 전에 합류하지 않음'.format(data['id']), opened_early == False)

# 병렬 갈래: 시작 뒤 세 갈래가 모두 열리고, 순서를 바꿔도 합류한다
data, r = start('content/lessons/flow/inflammation/lesson.json')
view = lesson.reset()
view = lesson.submit('히스타민')['view']
check('병렬: 세 갈래가 함께 열림', len(view['candidates']) == 3)
for word in ['중성구', '투과성', '혈관확장']:
    open_nodes = []
    for c in view['candidates']:
        open_nodes.append(c['node'])
    check('병렬: {} 전에 합류 노드는 닫힘'.format(word), 'n.inflammation.5' not in open_nodes)
    lesson.submit(word)
    view = lesson.arrived('arrived')['view']
check('병렬: 역순으로 풀어도 합류만 열림', len(view['candidates']) == 1 and view['candidates'][0]['node'] == 'n.inflammation.5')

# 실패·복구: 이동 실패면 생리 상태를 되돌린다
data, r = start('content/lessons/flow/antihypertensive/lesson.json')
lesson.reset()
lesson.submit('심박출량 | 혈액량 | 혈류에 대한 저항')
s = lesson.submit('감소')
check('약물: 정답 뒤 이동 중', s['result'] == 'correct')
check('약물: 이동 중에는 심박수가 감소 단계', bs.level_of('heart_rate') == -1)
f = lesson.arrived('failed')
check('약물: 이동 실패면 진행하지 않음', len(f['view']['completed']) == 1)
lesson.recover('시험')
check('약물: 복구하면 심박수 단계가 기준으로', bs.level_of('heart_rate') == 0)

print('통과 {}개, 실패 {}개'.format(passed, failed))
