# STEP 06: 공통 이벤트 17종 → 기존 엔진 데이터 (개발 도구, 수업 범위 밖)
# 새 이벤트 엔진을 만들지 않는다. 콘텐츠에 적은 이벤트 이름을 이미 있는 명령·타임라인·Edge·조건으로 바꾼다.
# scene = 노드 도착 이벤트 안의 3D 명령, edge = Edge 필드, node = 문제 노드, timeline = 타임라인 단계, lesson = 콘텐츠 필드

EVENTS = {
    'LOAD_SCENE': ('lesson', 'lesson.scene (콘텐츠를 열 때) · transition_type scene'),
    'FOCUS_STRUCTURE': ('scene', 'camera_focus'),
    'HIGHLIGHT_STRUCTURE': ('scene', 'highlight'),
    'SHOW_STRUCTURE': ('scene', 'set_visibility true'),
    'HIDE_STRUCTURE': ('scene', 'set_visibility false'),
    'MOVE_ACTOR': ('edge', 'path_id·checkpoint_id → actor_move_to_checkpoint'),
    'PLAY_ANIMATION': ('edge', 'timeline_id → timeline_play (끝나야 진행)'),
    'CHANGE_STATE': ('edge', 'set_variable 이벤트 · physiology.ops causal_apply/state_set'),
    'EMIT_SIGNAL': ('edge', 'physiology.ops signal_emit'),
    'TRANSFER_SUBSTANCE': ('edge', '물질 Actor의 경로 이동 · 교환 경로'),
    'SWITCH_SCALE': ('edge', 'transition_type scene → scale_change'),
    'ASK_QUESTION': ('node', 'prompt·accepted_answers·question'),
    'WAIT_FOR_CONDITION': ('edge', 'condition · requires'),
    'START_PARALLEL': ('timeline', '타임라인 parallel · 병렬 갈래(par)'),
    'END_PARALLEL': ('timeline', 'parallel 끝 · 합류 노드 requires'),
    'CHECKPOINT': ('edge', 'checkpoint_id + Python commit (실패하면 rollback)'),
    'COMPLETE_LESSON': ('lesson', 'complete'),
}


def compile_scene_event(ev, event_id, refs):
    """콘텐츠 이벤트 하나 → 노드 도착 이벤트(scene). (명령, 오류) 중 하나를 돌려준다."""
    name = ev.get('event')
    if name not in EVENTS:
        return None, f'모르는 이벤트 {name}'
    if EVENTS[name][0] != 'scene':
        return None, f'{name}은 {EVENTS[name][1]} 로 쓴다'
    if not ev.get('target'):
        return None, f'{name}: target이 없다'
    cmd = {'target': ev['target'], 'duration': ev.get('duration', 400)}
    if name == 'FOCUS_STRUCTURE':
        cmd['action'] = 'camera_focus'
    elif name == 'HIGHLIGHT_STRUCTURE':
        cmd.update({'action': 'highlight', 'value': ev.get('value', True)})
    else:
        cmd.update({'action': 'set_visibility', 'value': name == 'SHOW_STRUCTURE'})
    blocking = bool(ev.get('blocking', False))
    return {'type': 'scene', 'mode': 'sequential' if blocking else 'parallel', 'required': bool(ev.get('required', False)), 'command': cmd,
            'event': name, 'event_id': event_id, 'target_id': ev['target'], 'blocking': blocking,
            'completion_condition': 'command_done' if blocking else 'fire_and_forget', 'failure': 'stop' if ev.get('required') else 'log_and_continue',
            'source_reference_ids': refs}, None
