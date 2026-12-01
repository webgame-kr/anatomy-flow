# STEP 07 대표 콘텐츠·모드별 문제·이어하기·오답 복습 Python 테스트
# 실행: 프로젝트 폴더에서  python tests/test_flagship.py

import sys
import json
sys.path.insert(0, 'py')

import lesson
import game
import content_loader
import review_engine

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


f = open('content/lessons/cardiovascular/blood-circulation.json', encoding='utf-8')
DATA = json.load(f)
f.close()


def copy():
    return json.loads(json.dumps(DATA))


def play(mode, pick):
    view = lesson.reset(mode)
    route = []
    while view['phase'] != 'done' and len(route) < 60:
        c = view['candidates'][0]
        if len(view['candidates']) > 1:
            c = view['candidates'][pick]
        before = len(view['completed'])
        w = lesson.submit('틀린답')
        if len(w['view']['completed']) != before:
            return None
        s = lesson.submit(c['answers'][-1])
        if s['result'] != 'correct':
            return None
        view = s['view']
        if s['edge'] != None:
            view = lesson.arrived('arrived')['view']
        route.append(c['node'])
    return route


r = lesson.load(copy(), 'rbc_01')
check('불러오기 오류 없음', r['ok'])
for mode in ['guide', 'memory', 'reasoning']:
    leg = play(mode, 0)
    arm = play(mode, 1)
    check(mode + ': 다리 순환 완주', leg != None and 'n.leg_vein' in leg and 'n.arm_vein' not in leg and leg[-1] == 'n.ra_return')
    check(mode + ': 팔 순환 완주', arm != None and 'n.arm_vein' in arm and 'n.leg_vein' not in arm and arm[-1] == 'n.ra_return')
order = play('guide', 0)
want = ['n.ra', 'n.tricuspid', 'n.rv', 'n.pulm_valve', 'n.pt', 'n.rpa', 'n.pulm_cap', 'n.gas', 'n.pulm_veins', 'n.la', 'n.mitral', 'n.lv', 'n.aortic_valve', 'n.aorta']
pos = []
for n in want:
    pos.append(order.index(n))
check('구조 순서: 우심방 → … → 대동맥', pos == sorted(pos))

# 모드별 문제
lesson.reset('guide')
a = game.index['nodes']['n.tricuspid']['answers']
lesson.reset('reasoning')
b = game.index['nodes']['n.tricuspid']['answers']
check('모드마다 정답이 다르다', '삼첨판' in a and '삼첨판' not in b)
check('구조·경로는 바뀌지 않는다', game.index['nodes']['n.tricuspid']['checkpoint_id'] == 'cp.tricuspid')
lesson.reset('guide')
check('가이드로 돌아오면 원래 문제', '삼첨판' in game.index['nodes']['n.tricuspid']['answers'])
for node in DATA['nodes']:
    for mode in node.get('variants', {}):
        v = node['variants'][mode]
        check('{} {}: 근거와 정답'.format(node['node_id'], mode), len(v['accepted_answers']) > 0 and len(v.get('lecture_check', {}).get('refs', [])) > 0)

# 잘못된 variants
for name, change in [('정답 없음', {'accepted_answers': []}), ('구조 바꾸기', {'anatomical_id': 'cv.aorta'}), ('질문 없음', {'prompt': ''})]:
    bad = copy()
    for key in change:
        bad['nodes'][3]['variants']['reasoning'][key] = change[key]
    check('variants 오류: ' + name, lesson.load(bad, 'rbc_01')['ok'] == False)
bad = copy()
bad['nodes'][3]['variants']['easy'] = bad['nodes'][3]['variants']['reasoning']
check('variants 오류: 모르는 모드', lesson.load(bad, 'rbc_01')['ok'] == False)
bad = copy()
bad['nodes'][4]['variants']['reasoning']['question']['choices'][0]['why'] = ''
check('variants 오류: 까닭 없음', lesson.load(bad, 'rbc_01')['ok'] == False)

# 판막이 먼저 열린다
lesson.load(copy(), 'rbc_01')
lesson.jump('guide', 'n.tricuspid')
s = lesson.submit('삼첨판')
acts = []
for c in s['commands']:
    acts.append(c['action'])
check('이동 앞에 판막 타임라인', acts[0] == 'timeline_play' and s['commands'][0]['target'] == 'fl.fill' and 'actor_move_to_checkpoint' in acts[1:])
check('실패하면 진행하지 않음', lesson.arrived('failed')['view']['current'] == 'n.ra')
q = lesson.recover('시험')
check('복구: 자리와 판막 상태', q['checkpoint_id'] == 'cp.ra' and q['visual_state']['valve.tricuspid'] == 'CLOSED')

# 이어하기
route = order[:8]
r = lesson.restore('memory', route, {'correct': 8, 'wrong': 2, 'hints': 1, 'wrong_nodes': {'n.ra': 2, '없는': 3}})
check('이어하기: 그 자리', r['ok'] and r['view']['current'] == route[-1])
check('이어하기: 통계', r['view']['correct'] == 8 and r['view']['wrong'] == 2 and r['view']['wrong_nodes'] == {'n.ra': 2})
check('이어하기: 모드', r['view']['mode'] == 'memory')
check('이어하기: 갈 수 없는 순서는 처음부터', lesson.restore('guide', ['n.venous_return', 'n.lv'], {})['ok'] == False and lesson.view()['current'] == None)
check('이어하기: 이상한 저장값', lesson.restore('guide', '문자', 'x')['ok'] == False)
check('이어하기: 끝난 기록은 처음부터', lesson.restore('guide', order, {})['ok'] == False)
check('이어하기: 변수도 되살림', lesson.restore('guide', order[:order.index('n.gas') + 1], {})['view']['vars']['oxygenation'] == 'oxygenated')
check('장면으로: 조직 교환', lesson.jump('guide', 'n.systemic')['view']['candidates'][0]['node'] == 'n.systemic')
check('장면으로: 없는 노드', lesson.jump('guide', 'n.none')['ok'] == False)
check('장면으로: 첫 노드', lesson.jump('guide', 'n.venous_return')['ok'])

# 오답 복습
lesson.reset('reasoning')
v = lesson.review_start(['n.ra', 'n.lv', 'n.none', 'n.ra'])
check('복습: 없는 노드·중복 제거', v['total'] == 2)
check('복습: 틀리면 그대로', lesson.review_submit('아무거나')['result'] == 'wrong' and review_engine.view()['item']['node'] == 'n.ra')
lesson.review_skip()
check('복습: 나중에 풀기', review_engine.view()['item']['node'] == 'n.lv')
x = lesson.review_submit('감소')
check('복습: 추론 모드 문제로 판정', x['result'] == 'correct' and x['view']['left'] == 1)
lesson.review_submit(v['item']['answers'][0])
check('복습: 끝', lesson.review_submit('x')['result'] == 'done')
check('복습은 학습 진행을 바꾸지 않는다', lesson.view()['current'] == None and lesson.view()['correct'] == 0)
check('복습: 빈 목록', lesson.review_start([])['item'] == None)

print('통과 {}개, 실패 {}개'.format(passed, failed))
