# 기전 탐험(FLOW) 재생용 상태 계산 (STEP 08-R)
# - 기전 Timeline의 한 단계까지 정상 또는 약물 적용 조건으로 생리 상태를 다시 계산한다.
# - 이전 단계로 돌아가도 상태가 맞도록, 매번 기준 상태로 되돌린 뒤 처음부터 그 단계까지 다시 적용한다.
# - 상태 변화는 기존 생리 엔진(physiology_commands)의 연산(run_ops)을 그대로 쓴다. 새 계산 엔진을 만들지 않는다.
# - 교육용 단순화 모델이다. 실제 환자의 투여량·반응을 예측하지 않는다.

import physiology_commands as pc
import typing_engine

info = {'loaded': False, 'step': -1, 'condition': 'normal', 'scenario': 'sc.baseline'}
base = {'snap': None}
steps = []             # [{'normal': [ops], 'drug': [ops]}, ...]


def load(model, scenario, step_ops):
    # model: 생리 모델(dict). step_ops: 단계별 {'normal': [...], 'drug': [...]}
    info['loaded'] = False
    while len(steps) > 0:      # 이전 단계 목록 비우기
        steps.pop()
    if model == None:
        return {'ok': True, 'errors': [], 'commands': [], 'view': None}
    r = pc.load(model)
    if not r['ok']:
        return {'ok': False, 'errors': r['errors'], 'commands': [], 'view': None}
    if scenario == '' or scenario == None:
        scenario = 'sc.baseline'
    info['scenario'] = scenario
    out = pc.run_ops([{'op': 'scenario_start', 'scenario_id': scenario}], 'mech/start')
    if not out['ok']:
        return {'ok': False, 'errors': out['errors'], 'commands': [], 'view': None}
    base['snap'] = pc.state_snapshot()
    for item in step_ops:
        if type(item) != dict:
            item = {}
        steps.append({'normal': list(item.get('normal', [])), 'drug': list(item.get('drug', []))})
    info['loaded'] = True
    info['step'] = -1
    info['condition'] = 'normal'
    first = pc.state_restore(base['snap'])
    return {'ok': True, 'errors': [], 'commands': first['commands'], 'view': pc.view()}


def at(step, condition):
    # step 단계까지(포함) condition('normal' 또는 'drug') 쪽 연산을 적용한 상태
    if not info['loaded']:
        return {'ok': True, 'errors': [], 'commands': [], 'changes': [], 'view': None}
    if condition != 'drug':
        condition = 'normal'
    if step >= len(steps):
        step = len(steps) - 1
    pc.state_restore(base['snap'])
    step_cmds = []         # 이 단계에서 새로 생긴 명령(신호 이동 등)
    changes = []
    errors = []
    k = 0
    while k <= step:
        ops = steps[k][condition]
        if len(ops) > 0:
            out = pc.run_ops(ops, 'mech/{}/{}/{}'.format(condition, k, len(ops)))
            for e in out['errors']:
                errors.append('{}단계: {}'.format(k + 1, e))
            if k == step:
                for c in out['commands']:
                    step_cmds.append(c)
                for c in out['changes']:
                    changes.append(c)
        k += 1
    # 최종 상태의 시각 명령 전체(박동 속도·혈관·색) + 이 단계의 신호 명령
    commands = pc.state_bind_visual()['commands']
    for c in step_cmds:
        if c.get('action') == 'signal_emit':
            commands.append(c)
    info['step'] = step
    info['condition'] = condition
    return {'ok': len(errors) == 0, 'errors': errors, 'commands': commands, 'changes': changes, 'view': pc.view()}


def values(var_ids):
    # 화면 표시용: 변수 id → {'value', 'baseline', 'level', 'label', 'unit', 'name_ko', ...}
    result = {}
    if not info['loaded']:
        return result
    v = pc.view(var_ids)
    for item in v['vars']:
        result[item['variable_id']] = item
    return result


def check(text, answers):
    # 타이핑 Checkpoint: 허용 정답 중 하나와 같으면 True (띄어쓰기 무시)
    return typing_engine.is_correct(text, answers, True)
