# STEP 06 콘텐츠 검사기 시험 (개발 도구): 일부러 망가뜨린 콘텐츠를 오류로 잡는지, 등록이 되돌려지는지
# 실행: python tests/test_content_factory.py
import copy
import json
import os
import sys

sys.path.insert(0, 'tools/content')
import content_factory as F  # noqa: E402
import event_map  # noqa: E402

passed = failed = 0


def check(name, ok):
    global passed, failed
    if ok:
        passed += 1
    else:
        failed += 1
        print('[실패]', name)


every = F.lessons()
meta = F.jl('tools/content/lesson_meta.json')['lessons']


def errs(lid, change, m=None):
    url, d = every[lid]
    d = copy.deepcopy(d)
    mm = copy.deepcopy(m or meta)
    change(d, mm)
    return F.validate_one(lid, url, d, every, mm)[0]


CL, RX, IN = 'cl.urinary_catheter', 'rx.antihypertensive', 'mx.inflammation'
for lid in every:
    check(f'{lid} 오류 0', errs(lid, lambda d, m: None) == [])


def bad(name, lid, change, word):
    e = errs(lid, change)
    check(f'{name}: {e[:2]}', any(word in x for x in e))


def setq(d, i, **kw):
    d['nodes'][i]['question'].update(kw)


bad('없는 구조', CL, lambda d, m: d['nodes'][0].update(anatomical_id='fu.none.x'), '없는 구조')
bad('없는 경로', CL, lambda d, m: d['edges'][0].update(path_id='p.none'), '없는 path_id')
bad('없는 Checkpoint', CL, lambda d, m: d['edges'][0].update(checkpoint_id='cp.none'), '없는 checkpoint_id')
bad('없는 애니메이션', CL, lambda d, m: d['edges'][0].update(timeline_id='tl.none'), '없는 timeline_id')
bad('없는 생리 변수', RX, lambda d, m: d['edges'][0]['physiology']['ops'][1]['changes'][0].update(var='zzz'), '없는 상태 변수')
bad('없는 생리 모델', RX, lambda d, m: d['physiology'].update(model='content/none.json'), '생리 모델 없음')
bad('없는 자료 별칭', CL, lambda d, m: d['nodes'][0]['lecture_check'].update(refs=['R.ZZ p1']), '없는 자료 별칭')
bad('쪽 번호 없음', CL, lambda d, m: d['nodes'][0]['lecture_check'].update(refs=['R.F2']), '쪽 번호 없는')
bad('코드 문자열', CL, lambda d, m: d['nodes'][0].update(hint='eval(1)'), '실행 코드')
bad('비공개 경로', CL, lambda d, m: d['nodes'][0].update(hint='references/nursing/a.pdf'), '비공개')
bad('전문가 검토 사칭', CL, lambda d, m: d['nodes'][0].update(verification_status='EXPERT_REVIEWED'), 'EXPERT_REVIEWED')
bad('선택지 까닭 없음', CL, lambda d, m: d['nodes'][0]['question']['choices'][0].update(why=''), '까닭')
bad('정답 없는 문제', CL, lambda d, m: d['nodes'][0].update(accepted_answers=[]), '')
bad('정답 불일치', CL, lambda d, m: d['nodes'][1].update(accepted_answers=['딴 답']), '허용 정답')
bad('끊긴 Edge', CL, lambda d, m: d['edges'][2].update(target_node='n.none'), '')
bad('임상 필드 누락', CL, lambda d, m: d['clinical'].pop('contraindications'), 'contraindications')
bad('모르는 흐름 종류', IN, lambda d, m: m[IN].update(flow_types=['X_FLOW']), 'flow_type')
bad('없는 선행 콘텐츠', IN, lambda d, m: m[IN].update(prerequisites=['mx.none']), '선행')
bad('갈림길 정답 겹침', IN, lambda d, m: [n.update(accepted_answers=['같은답']) for n in d['nodes'][1:4]] and [e.pop('condition', 0) for e in d['edges']], '겹침')
bad('분류 정보 없음', IN, lambda d, m: m.pop(IN), 'lesson_meta')
bad('한계 설명 없음', IN, lambda d, m: (d.pop('limits'), d.pop('verification_note')), '한계')

# 공개 조건: 완주 기록이 없거나 콘텐츠가 바뀌면 공개하지 않는다
url, d = every[CL]
check('기록 없으면 비공개', F.status_of(CL, url, d, [], None) == ('NOT_RUN', False))
check('내용이 바뀌면 비공개', F.status_of(CL, url, d, [], {'ok': True, 'hash': 'old'}) == ('NOT_RUN', False))
check('오류가 있으면 비공개', F.status_of(CL, url, d, ['x'], {'ok': True, 'hash': F.digest(url)}) == ('BLOCKED', False))
check('통과하면 PLAYABLE', F.status_of(CL, url, d, [], {'ok': True, 'hash': F.digest(url)}) == ('PLAYABLE', True))
g = every['mx.growth_plate']
check('근거 절반 미만은 PARTIALLY_PLAYABLE', F.status_of('mx.growth_plate', g[0], g[1], [], {'ok': True, 'hash': F.digest(g[0])}) == ('PARTIALLY_PLAYABLE', True))

# 두 단계 저장: 쓸 수 없는 값이면 이전 파일이 남는다
p = os.path.abspath('tools/out/b06_commit_test.json')
os.makedirs(os.path.dirname(p), exist_ok=True)
F.jd(p, {'a': 1})
try:
    F.jd(p, {'a': {1, 2}})
    check('쓸 수 없는 값은 실패', False)
except TypeError:
    check('쓸 수 없는 값은 실패하고 이전 값 유지', json.load(open(p))['a'] == 1)

# 공통 이벤트 17종
check('이벤트 17종', len(event_map.EVENTS) == 17)
check('모르는 이벤트 오류', event_map.compile_scene_event({'event': 'XX', 'target': 'a'}, 'e', [])[1] is not None)
check('target 없는 이벤트 오류', event_map.compile_scene_event({'event': 'FOCUS_STRUCTURE'}, 'e', [])[1] is not None)
c, e = event_map.compile_scene_event({'event': 'HIDE_STRUCTURE', 'target': 'a', 'blocking': True, 'required': True}, 'e', ['R.K p1'])
check('필수 이벤트는 기다리고 실패하면 멈춘다', c['mode'] == 'sequential' and c['failure'] == 'stop' and c['command']['value'] is False)
print(f'통과 {passed}개, 실패 {failed}개')
raise SystemExit(1 if failed else 0)
