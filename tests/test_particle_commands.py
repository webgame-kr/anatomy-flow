# STEP 04-D 입자 명령 검사와 생리 상태 → 입자 바인딩 테스트
# 실행: 프로젝트 폴더에서  python tests/test_particle_commands.py
# 확인: Python이 입자 명령을 검사한다(없는 Emitter·종류·경로, 값 범위). 생리 상태는 입자 "발생 배율"만 정하고,
#       입자 수·그래픽 품질은 Python 상태에 들어가지 않는다.

import sys
import json
sys.path.insert(0, 'py')

import scene_commands as sc
import physiology_commands as pc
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


# ---------- scene_commands: 입자 명령 검사 ----------
sc.set_snapshot([{'id': 'hero', 'type': 'actor', 'visible': True}], ['px_blood'], 'px_blood')
sc.set_paths([{'id': 'px.aorta', 'checkpoints': []}])
r = sc.set_particles({'emitters': ['em.rbc', 'em.wbc'], 'types': ['red_blood_cell', 'oxygen'], 'particles': ['cell_a']})
check('Emitter·입자 종류 목록 저장', r['emitters'] == 2 and r['types'] == 2)

good = [
    {'action': 'emitter_start', 'target': 'em.rbc'},
    {'action': 'emitter_stop', 'target': 'em.rbc'},
    {'action': 'emitter_pause', 'target': 'em.wbc'},
    {'action': 'emitter_set_rate', 'target': 'em.rbc', 'value': 30},
    {'action': 'emitter_set_rate', 'target': 'em.rbc', 'scale': 0},
    {'action': 'particle_set_state', 'target': 'em.rbc', 'value': 'deoxygenated'},
    {'action': 'particle_set_state', 'target': 'red_blood_cell', 'value': 'oxygenated'},
    {'action': 'particle_set_path', 'target': 'em.rbc', 'path_id': 'px.aorta'},
    {'action': 'particle_spawn', 'particle_type': 'oxygen', 'count': 10, 'path_id': 'px.aorta'},
    {'action': 'particle_spawn', 'particle_type': 'oxygen', 'position': [0, 0, 0]},
    {'action': 'particle_remove', 'target': 'cell_a'},
    {'action': 'particle_remove', 'target': 'em.wbc'},
    {'action': 'particle_clear'},
    {'action': 'particle_clear', 'target': 'oxygen'},
    {'action': 'particle_quality', 'value': 'low'},
    {'action': 'particle_quality', 'value': 'auto'},
]
out = sc.build(good)
check('올바른 입자 명령 16개 통과', out['ok'] and len(out['commands']) == 16)

bad = [
    {'action': 'emitter_start', 'target': 'em.nope'},
    {'action': 'emitter_set_rate', 'target': 'em.rbc'},
    {'action': 'emitter_set_rate', 'target': 'em.rbc', 'value': -1},
    {'action': 'emitter_set_rate', 'target': 'em.rbc', 'scale': 'x'},
    {'action': 'particle_set_state', 'target': 'em.rbc', 'value': ''},
    {'action': 'particle_set_state', 'target': 'unicorn', 'value': 'a'},
    {'action': 'particle_set_path', 'target': 'em.rbc', 'path_id': 'no.path'},
    {'action': 'particle_spawn', 'particle_type': 'unicorn', 'position': [0, 0, 0]},
    {'action': 'particle_spawn', 'particle_type': 'oxygen', 'count': 0, 'position': [0, 0, 0]},
    {'action': 'particle_spawn', 'particle_type': 'oxygen', 'count': 6000, 'position': [0, 0, 0]},
    {'action': 'particle_spawn', 'particle_type': 'oxygen'},
    {'action': 'particle_spawn', 'particle_type': 'oxygen', 'path_id': 'no.path'},
    {'action': 'particle_remove', 'target': 'ghost'},
    {'action': 'particle_clear', 'target': 'ghost'},
    {'action': 'particle_quality', 'value': 'max'},
]
out = sc.build(bad)
check('잘못된 입자 명령 15개 모두 거부', len(out['commands']) == 0 and len(out['errors']) == 15)
check('오류 문구에 원인 표시', '없는 Emitter: em.nope' in out['errors'][0] and '0 이상' in out['errors'][2])
check('기존 명령 검사는 그대로 (없는 객체)', sc.validate({'action': 'set_color', 'target': 'ghost', 'value': '#ffffff'}) != '')

# ---------- 생리 상태 → 입자 바인딩 ----------
model = json.load(open('content/physiology/cardiovascular-model.json', encoding='utf-8'))
r = pc.load(model)
check('생리 모델 불러오기 (입자 바인딩 포함)', r['ok'])
px = []
for b in model['visual_bindings']:
    if b['kind'] == 'particles':
        px.append(b)
check('입자 바인딩 4개 (레닌·안지오텐신 II·알도스테론·ADH)', len(px) == 4)

base = pc.bind_all()
rates = {}
for c in base:
    if c['action'] == 'emitter_set_rate':
        rates[c['target']] = c['scale']
check('기준 상태: 입자 배율 0 (명령 형식 emitter_set_rate + scale)', len(rates) == 4 and rates.get('em.phy.renin') == 0 and rates.get('em.phy.adh') == 0)

pc.run_ops([{'op': 'scenario_start', 'scenario_id': 'sc.volume_loss'}], 'tp1')
pc.feedback_engine.start('fb.raas', 0)
pc.feedback_engine.running['fb.raas']['next_t'] = 0
step = pc.feedback_step('fb.raas')
rates = {}
for c in step['commands']:
    if c['action'] == 'emitter_set_rate':
        rates[c['target']] = c['scale']
check('RAAS 한 단계: 증가한 호르몬의 입자 배율 1', rates.get('em.phy.renin') == 1 and rates.get('em.phy.ang2') == 1)
snap = bs.snapshot()
has_count = False
for key in snap:
    if 'particle' in str(key) or 'quality' in str(key):
        has_count = True
check('Python 생리 상태에 입자 수·그래픽 품질 값이 없음', not has_count)
names = []
for v in bs.order:
    names.append(v)
check('입자 바인딩은 변수를 바꾸지 않음 (변수 39개 그대로)', len(names) == 39)

sc.set_particles({'emitters': ['em.phy.renin', 'em.phy.ang2', 'em.phy.aldo', 'em.phy.adh'], 'types': ['enzyme', 'hormone'], 'particles': []})
checked = sc.build(base)
pxcmds = []
for c in checked['commands']:
    if c['action'] == 'emitter_set_rate':
        pxcmds.append(c)
check('생리 엔진이 만든 입자 명령이 scene_commands 검사 통과', len(pxcmds) == 4)

print('')
print('결과: {}개 통과, {}개 실패'.format(passed, failed))
if failed > 0:
    sys.exit(1)
