# STEP 04-D 입자 엔진 시험 장면 데이터 만들기 (개발 도구 — 수업 범위 밖)
# 출력: content/sandbox/particles/*.json (경로·Hero Actor = motion 문서, 입자 종류·Emitter = particles 문서)
#   PA blood   혈류: 기존 혈관 모델 + 기존 내강 경로(Play paths.json에서 Anchor 점을 뺀 사본) + Hero 적혈구 1 + 배경 적혈구 다수
#   PB gas     기체 교환: 폐포 개념 모델 + 개념 모세혈관 경로(분기) + O2·CO2 입자 (교육용 연출)
#   PC neural  신경 신호: 기본 도형 + 축삭 경로 + 신경전달물질 분비 → 수용체 결합 연출
#   PD immune  면역 반응: 조직 모세혈관 개념 모델 + 혈소판 집합 + 백혈구 이동 + 항원·항체 (제한 영역)
# 엔진 검증용 장면이다. 실제 해부학 완성품이 아니며, 입자 수는 실제 세포 수·농도가 아니다.
# 실행: python tools/content/make_particle_scenes.py
import copy
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'content', 'sandbox', 'particles')
NOTE = '엔진 검증용 장면(STEP 04-D). 입자 움직임은 교육용 연출이며 유체역학·화학 반응·분자 동역학 계산이 아니다. 입자 수는 실제 세포 수나 농도가 아니다.'


def write(name, doc):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    json.dump(doc, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('WROTE', os.path.relpath(path, ROOT))


# ---------- PA 혈류 ----------
src = json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'cardiovascular', 'paths.json'), encoding='utf-8'))
by = {p['path_id']: p for p in src['paths']}


def strip_anchors(pid, new_id):
    # Sandbox에는 Anchor가 없어 Anchor 점을 뺀다. 점을 바꿨으므로 검증 상태를 APPROXIMATE로 내린다(편집 규칙과 같음)
    p = copy.deepcopy(by[pid])
    before = len(p['points'])
    p['points'] = [pt for pt in p['points'] if 'anchor_id' not in pt]
    removed = before - len(p['points'])
    p['path_id'] = new_id
    p['checkpoints'] = []
    if removed:
        p['verification_status'] = 'APPROXIMATE'
        p['notes'] = '{} 사본에서 Anchor 점 {}개를 뺐다(Sandbox용). 원본 경로의 기하 검사 결과를 이어받지 않는다.'.format(pid, removed)
    else:
        p['notes'] = '{} 사본(점 그대로). 원본 verification_status 유지.'.format(pid)
    for k in ('geometry_check', 'source_anchor_id', 'target_anchor_id', 'links'):
        p.pop(k, None)   # Anchor·다른 경로 연결은 Sandbox에 없다
    return p


blood_paths = [strip_anchors('cv.aorta', 'px.aorta'), strip_anchors('cv.svc_to_ra', 'px.svc'),
               strip_anchors('cv.ivc_to_ra', 'px.ivc'), strip_anchors('cv.pt_to_lung', 'px.pt_lung')]
write('blood-flow.motion.json', {
    'version': 1, 'scene_id': 'px_blood', 'description': 'PA 혈류 — ' + NOTE, 'marker_size': 0.002,
    'follow': {'distance': 0.05, 'height': 0.015, 'side': 0},
    'paths': blood_paths,
    'actors': [{'actor_id': 'hero_rbc', 'actor_type': 'red_blood_cell', 'model_id': 'rbc', 'name': 'Hero 적혈구 (교육용 확대)', 'display_size': 0.005,
                'path_id': 'px.aorta', 'speed': 0.03, 'rotation_mode': 'tangent', 'biological_state': {'oxygenation': 'oxygenated'}}],
})
write('blood-flow.particles.json', {
    'version': 1, 'scene_id': 'px_blood', 'note': NOTE,
    'particle_types': {},
    'emitters': [
        {'emitter_id': 'em.rbc_aorta', 'particle_type': 'red_blood_cell', 'emitter_type': 'path', 'mode': 'continuous', 'path_id': 'px.aorta',
         'emission_rate': 120, 'max_particles': 1500, 'lifetime': [0, 0], 'speed': [0.025, 0.04], 'scale': 0.6,
         'motion': {'mode': 'path', 'end': 'loop', 'offset_radius': 0.006}, 'initial_state': 'oxygenated'},
        {'emitter_id': 'em.rbc_venous', 'particle_type': 'red_blood_cell', 'emitter_type': 'path', 'mode': 'continuous',
         'paths': [{'path_id': 'px.svc', 'weight': 1}, {'path_id': 'px.ivc', 'weight': 2}],
         'emission_rate': 80, 'max_particles': 800, 'lifetime': [0, 0], 'speed': [0.02, 0.03], 'scale': 0.6,
         'motion': {'mode': 'path', 'end': 'die', 'offset_radius': 0.005, 'spread_along': True}, 'initial_state': 'deoxygenated'},
        {'emitter_id': 'em.rbc_pulm', 'particle_type': 'red_blood_cell', 'emitter_type': 'path', 'mode': 'continuous', 'path_id': 'px.pt_lung',
         'emission_rate': 60, 'max_particles': 500, 'lifetime': [0, 0], 'speed': [0.02, 0.03], 'scale': 0.6,
         'motion': {'mode': 'path', 'end': 'loop', 'offset_radius': 0.005}, 'initial_state': 'deoxygenated'},
        {'emitter_id': 'em.wbc', 'particle_type': 'white_blood_cell', 'emitter_type': 'path', 'mode': 'continuous', 'path_id': 'px.aorta',
         'emission_rate': 2, 'max_particles': 20, 'lifetime': [0, 0], 'speed': [0.015, 0.02], 'scale': 0.6,
         'motion': {'mode': 'path', 'end': 'loop', 'offset_radius': 0.006}},
        {'emitter_id': 'em.platelet', 'particle_type': 'platelet', 'emitter_type': 'path', 'mode': 'continuous', 'path_id': 'px.aorta',
         'emission_rate': 20, 'max_particles': 200, 'lifetime': [0, 0], 'speed': [0.025, 0.04], 'scale': 0.6,
         'motion': {'mode': 'path', 'end': 'loop', 'offset_radius': 0.007}},
    ],
})

# ---------- PB 기체 교환 ----------
import math


def on_surface(x, y, z, r=0.63, cy=0.0):
    # 폐포 개념 모델 바깥면(모세혈관망이 덮는 곳) 근처로 투영. 개념 배치이며 실제 주행이 아니다
    d = math.sqrt(x * x + (y - cy) ** 2 + z * z) or 1.0
    return [round(x / d * r, 4), round(cy + (y - cy) / d * r, 4), round(z / d * r, 4)]


def branch(pid, name, mids):
    pts = [[-0.34, 0.05, -0.3]] + [on_surface(*m) for m in mids] + [[0.34, 0.05, -0.3]]
    return {'path_id': pid, 'name_ko': name, 'curve_type': 'catmull_rom', 'points': [{'space': 'scene', 'position': q} for q in pts]}


gas_paths = [
    {'path_id': 'px.cap_in', 'name_ko': '모세혈관 유입 (개념)', 'curve_type': 'catmull_rom',
     'points': [{'space': 'scene', 'position': [-0.62, -0.05, -0.3]}, {'space': 'scene', 'position': [-0.45, 0.0, -0.3]}, {'space': 'scene', 'position': [-0.34, 0.05, -0.3]}]},
    branch('px.cap_a', '모세혈관 가지 A (개념)', [(-0.4, 0.3, -0.45), (0.0, 0.4, -0.5), (0.4, 0.3, -0.45)]),
    branch('px.cap_b', '모세혈관 가지 B (개념)', [(-0.45, 0.4, -0.1), (0.0, 0.6, 0.0), (0.45, 0.4, -0.1)]),
    branch('px.cap_c', '모세혈관 가지 C (개념)', [(-0.4, 0.3, 0.3), (0.0, 0.4, 0.45), (0.4, 0.3, 0.3)]),
    {'path_id': 'px.cap_out', 'name_ko': '모세혈관 유출 (개념)', 'curve_type': 'catmull_rom',
     'points': [{'space': 'scene', 'position': [0.34, 0.05, -0.3]}, {'space': 'scene', 'position': [0.45, 0.0, -0.3]}, {'space': 'scene', 'position': [0.62, -0.05, -0.3]}]},
]
for p in gas_paths:
    p.update({'default_speed': 0.15, 'verification_status': 'CONCEPTUAL', 'source': 'project concept path (STEP 04-D test scene)', 'notes': '폐포 개념 모델 위의 교육용 경로. 실제 모세혈관 주행이 아니다.'})
write('gas-exchange.motion.json', {'version': 1, 'scene_id': 'px_gas', 'description': 'PB 기체 교환 — ' + NOTE, 'marker_size': 0.01,
                                   'follow': {'distance': 0.35, 'height': 0.12, 'side': 0}, 'paths': gas_paths,
                                   'actors': [{'actor_id': 'hero_rbc_gas', 'actor_type': 'red_blood_cell', 'model_id': 'rbc', 'display_size': 0.06, 'path_id': 'px.cap_b', 'speed': 0.08,
                                               'rotation_mode': 'tangent', 'biological_state': {'oxygenation': 'deoxygenated'}}]})
write('gas-exchange.particles.json', {
    'version': 1, 'scene_id': 'px_gas', 'note': NOTE,
    'particle_types': {'oxygen': {'render': 'points', 'size': 0.03, 'color': '#2f8cff', 'name_ko': '산소 (표시용)'},
                       'carbon_dioxide': {'render': 'points', 'size': 0.03, 'color': '#b0b4ba', 'name_ko': '이산화탄소 (표시용)'},
                       'red_blood_cell': {'render': 'mesh', 'model': 'rbc', 'size': 0.05, 'color': '#c7253e', 'states': {'oxygenated': '#d62839', 'deoxygenated': '#8a1c3c'}, 'orient': 'tangent'}},
    'emitters': [
        {'emitter_id': 'em.rbc_cap', 'particle_type': 'red_blood_cell', 'emitter_type': 'path', 'mode': 'continuous', 'path_id': 'px.cap_in',
         'emission_rate': 6, 'max_particles': 120, 'lifetime': [0, 0], 'speed': [0.1, 0.14], 'motion': {'mode': 'path', 'end': 'branch', 'spread_along': False, 'offset_radius': 0.015,
         'next': {'px.cap_in': [{'path_id': 'px.cap_a', 'weight': 1}, {'path_id': 'px.cap_b', 'weight': 1}, {'path_id': 'px.cap_c', 'weight': 1}],
                  'px.cap_a': [{'path_id': 'px.cap_out', 'weight': 1}], 'px.cap_b': [{'path_id': 'px.cap_out', 'weight': 1}], 'px.cap_c': [{'path_id': 'px.cap_out', 'weight': 1}]},
         'state_on_path': {'px.cap_out': 'oxygenated'}}, 'initial_state': 'deoxygenated'},
        {'emitter_id': 'em.o2', 'particle_type': 'oxygen', 'emitter_type': 'volume', 'mode': 'continuous', 'source': [0.0, 0.05, 0.0], 'size': [0.5, 0.3, 0.5],
         'emission_rate': 60, 'max_particles': 600, 'lifetime': [4, 6], 'speed': [0.06, 0.1],
         'motion': {'mode': 'diffuse', 'end': 'die', 'targets': [on_surface(0, 0.6, 0), on_surface(0, 0.4, -0.5), on_surface(0, 0.4, 0.45), on_surface(-0.45, 0.4, -0.1), on_surface(0.45, 0.4, -0.1)], 'target_radius': 0.06}},
        {'emitter_id': 'em.co2', 'particle_type': 'carbon_dioxide', 'emitter_type': 'path', 'mode': 'continuous', 'paths': [{'path_id': 'px.cap_a'}, {'path_id': 'px.cap_b'}, {'path_id': 'px.cap_c'}],
         'emission_rate': 50, 'max_particles': 500, 'lifetime': [4, 6], 'speed': [0.06, 0.1],
         'motion': {'mode': 'diffuse', 'end': 'die', 'target': [0.0, 0.0, 0.0], 'target_radius': 0.25}},
    ],
})

# ---------- PC 신경 신호 ----------
receptors = [[0.39, 0.15, 0.1], [0.39, -0.1, 0.15], [0.39, 0.05, -0.15], [0.39, -0.18, -0.05], [0.39, 0.2, -0.12]]
neural_paths = [{'path_id': 'px.axon', 'name_ko': '축삭 (개념)', 'curve_type': 'catmull_rom', 'points': [
    {'space': 'scene', 'position': [-1.6, 0.0, 0.0]}, {'space': 'scene', 'position': [-1.0, 0.05, 0.0]}, {'space': 'scene', 'position': [-0.5, -0.03, 0.0]}, {'space': 'scene', 'position': [-0.18, 0.0, 0.0]}],
    'default_speed': 0.6, 'verification_status': 'CONCEPTUAL', 'source': 'project concept path (STEP 04-D test scene)', 'notes': '개념 축삭. 실제 신경 주행이 아니다.'}]
write('neural-signal.motion.json', {'version': 1, 'scene_id': 'px_neural', 'description': 'PC 신경 신호 — ' + NOTE, 'marker_size': 0.01,
                                    'follow': {'distance': 0.6, 'height': 0.2, 'side': 0}, 'paths': neural_paths,
                                    'actors': [{'actor_id': 'hero_signal', 'actor_type': 'nerve_signal', 'model_id': 'nerve_signal', 'display_size': 0.08, 'path_id': 'px.axon', 'speed': 0.6}]})
write('neural-signal.particles.json', {
    'version': 1, 'scene_id': 'px_neural', 'note': NOTE,
    'particle_types': {'action_potential': {'render': 'points', 'size': 0.05, 'color': '#ffd23f', 'name_ko': '활동전위 효과 (표시용)'},
                       'neurotransmitter': {'render': 'points', 'size': 0.025, 'color': '#ffd23f', 'states': {'bound': '#46a758'}, 'name_ko': '신경전달물질 (표시용)'}},
    'emitters': [
        {'emitter_id': 'em.ap', 'particle_type': 'action_potential', 'emitter_type': 'path', 'mode': 'continuous', 'path_id': 'px.axon', 'spawn_condition': 'manual',
         'emission_rate': 80, 'max_particles': 120, 'lifetime': [1.6, 1.8], 'speed': [0.9, 1.0], 'motion': {'mode': 'path', 'end': 'die', 'spread_along': False, 'offset_radius': 0.03},
         'stop_condition': {'after_s': 0.6}},
        {'emitter_id': 'em.nt', 'particle_type': 'neurotransmitter', 'emitter_type': 'volume', 'mode': 'burst', 'burst_count': 160, 'max_particles': 400, 'spawn_condition': 'manual',
         'source': [0.12, 0.0, 0.0], 'size': [0.1, 0.25, 0.25], 'lifetime': [5, 6], 'speed': [0.15, 0.25],
         'motion': {'mode': 'seek', 'end': 'bind', 'targets': receptors, 'target_radius': 0.03, 'jitter': 0.4}},
        {'emitter_id': 'em.nt_free', 'particle_type': 'neurotransmitter', 'emitter_type': 'volume', 'mode': 'burst', 'burst_count': 120, 'max_particles': 300, 'spawn_condition': 'manual',
         'source': [0.22, 0.0, 0.0], 'size': [0.08, 0.4, 0.4], 'lifetime': [3, 4], 'speed': [0.05, 0.08],
         'motion': {'mode': 'wander', 'end': 'die', 'bounds': {'min': [0.14, -0.3, -0.3], 'max': [0.36, 0.3, 0.3]}}},
    ],
    'scene_objects': {'receptors': receptors},
})

# ---------- PD 면역 반응 ----------
injury = [0.15, -0.22, 0.18]
imm_paths = [{'path_id': 'px.tis_cap', 'name_ko': '세동맥 → 모세혈관 → 세정맥 (개념)', 'curve_type': 'catmull_rom', 'points': [
    {'space': 'scene', 'position': [-1.3, 0.05, 0.0]}, {'space': 'scene', 'position': [-0.7, 0.02, 0.0]}, {'space': 'scene', 'position': [0.0, -0.02, -0.01]},
    {'space': 'scene', 'position': [0.7, 0.02, 0.0]}, {'space': 'scene', 'position': [1.3, 0.05, 0.0]}],
    'default_speed': 0.2, 'verification_status': 'CONCEPTUAL', 'source': 'project concept path (STEP 04-D test scene)', 'notes': '조직 모세혈관 개념 모델 위의 교육용 경로.'}]
write('immune.motion.json', {'version': 1, 'scene_id': 'px_immune', 'description': 'PD 면역 반응 — ' + NOTE, 'marker_size': 0.01,
                             'follow': {'distance': 0.4, 'height': 0.12, 'side': 0}, 'paths': imm_paths, 'actors': []})
write('immune.particles.json', {
    'version': 1, 'scene_id': 'px_immune', 'note': NOTE,
    'particle_types': {'red_blood_cell': {'render': 'mesh', 'model': 'rbc', 'size': 0.04, 'color': '#c7253e', 'orient': 'tangent'},
                       'platelet': {'render': 'mesh', 'model': 'platelet', 'size': 0.025, 'color': '#f0c27a', 'states': {'activated': '#e08a2c'}},
                       'white_blood_cell': {'render': 'mesh', 'model': 'wbc', 'size': 0.06, 'color': '#eef0f4', 'states': {'activated': '#b9d7ff'}, 'selectable': True},
                       'antigen': {'render': 'mesh', 'model': 'food', 'size': 0.02, 'color': '#e5484d'},
                       'antibody': {'render': 'points', 'size': 0.02, 'color': '#3e63dd', 'states': {'bound': '#46a758'}}},
    'emitters': [
        {'emitter_id': 'em.rbc_tis', 'particle_type': 'red_blood_cell', 'emitter_type': 'path', 'mode': 'continuous', 'path_id': 'px.tis_cap',
         'emission_rate': 12, 'max_particles': 150, 'lifetime': [0, 0], 'speed': [0.15, 0.2], 'motion': {'mode': 'path', 'end': 'loop', 'offset_radius': 0.02}},
        {'emitter_id': 'em.antigen', 'particle_type': 'antigen', 'emitter_type': 'volume', 'mode': 'burst', 'burst_count': 40, 'max_particles': 40,
         'source': injury, 'size': [0.2, 0.1, 0.2], 'lifetime': [0, 0], 'speed': [0.01, 0.02],
         'motion': {'mode': 'wander', 'end': 'loop', 'wander_radius': 0.08}},
        {'emitter_id': 'em.platelet', 'particle_type': 'platelet', 'emitter_type': 'volume', 'mode': 'continuous', 'spawn_condition': 'manual',
         'source': [0.12, -0.03, 0.05], 'size': [0.2, 0.04, 0.1], 'emission_rate': 25, 'max_particles': 120, 'lifetime': [0, 0], 'speed': [0.04, 0.06],
         'motion': {'mode': 'seek', 'end': 'stop', 'target': [0.13, -0.08, 0.1], 'target_radius': 0.04, 'jitter': 0.05}, 'initial_state': 'activated',
         'stop_condition': {'after_count': 120}},
        {'emitter_id': 'em.wbc', 'particle_type': 'white_blood_cell', 'emitter_type': 'volume', 'mode': 'continuous', 'spawn_condition': 'manual',
         'source': [0.0, -0.02, 0.0], 'size': [0.6, 0.04, 0.05], 'emission_rate': 3, 'max_particles': 24, 'lifetime': [0, 0], 'speed': [0.025, 0.035],
         'motion': {'mode': 'seek', 'end': 'stop', 'target': injury, 'target_radius': 0.08, 'jitter': 0.06}, 'initial_state': 'activated'},
        {'emitter_id': 'em.antibody', 'particle_type': 'antibody', 'emitter_type': 'volume', 'mode': 'continuous', 'spawn_condition': 'manual',
         'source': [0.0, -0.02, 0.0], 'size': [0.8, 0.04, 0.05], 'emission_rate': 40, 'max_particles': 300, 'lifetime': [6, 8], 'speed': [0.04, 0.06],
         'motion': {'mode': 'seek', 'end': 'bind', 'target': injury, 'target_radius': 0.09, 'jitter': 0.15}},
    ],
    'scene_objects': {'injury': injury},
})

# ---------- Sandbox 장면 등록 (content/sandbox/scenes.json, scene_id 기준으로 덮어쓴다) ----------
BP_CREDITS = '3D 모델: BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International (변형: 파트 결합·단위·축 변환·재질)'
COORD = {'up': '+Y', 'front': '+Z', 'unit': 'm'}
P = 'content/sandbox/particles/'
BLOOD_EM = ['em.rbc_aorta', 'em.rbc_venous', 'em.rbc_pulm', 'em.wbc', 'em.platelet']
IMM_EM = ['em.platelet', 'em.wbc', 'em.antibody']
SCENES = [
    {'scene_id': 'px_blood', 'scene_name': 'PA — Particles: Blood Flow (STEP 04-D)', 'description': 'Hero 적혈구 1 + 배경 적혈구·백혈구·혈소판 (InstancedMesh). ' + NOTE,
     'python': 'particles', 'motion': P + 'blood-flow.motion.json', 'particles': P + 'blood-flow.particles.json', 'credits': BP_CREDITS,
     'coordinate_system': COORD, 'camera_defaults': {'position': [0.42, 1.28, 0.62], 'target': [0.0, 1.2, 0.08], 'fov': 40}, 'lighting': 'soft', 'background': '#eef1f5',
     'assets': [{'asset_id': 'bp3d-cv-aorta', 'display_name': 'Aorta (대동맥)'}, {'asset_id': 'bp3d-cv-vena-cava', 'display_name': 'Venae cavae (대정맥)'},
                {'asset_id': 'bp3d-cv-pulmonary-vessels', 'display_name': 'Pulmonary vessels (폐혈관)'}],
     'particle_actions': [
         {'label': 'Hero 추적 + 이동', 'primary': True, 'commands': [{'action': 'set_opacity', 'target': v, 'value': 0.18} for v in ['bp3d-cv-aorta', 'bp3d-cv-vena-cava', 'bp3d-cv-pulmonary-vessels']]
          + [{'action': 'camera_follow', 'target': 'hero_rbc'}, {'action': 'actor_move', 'target': 'hero_rbc', 'until': 'end'}]},
         {'label': 'Hero 정지·추적 해제', 'commands': [{'action': 'actor_pause', 'target': 'hero_rbc'}, {'action': 'camera_unfollow'}]
          + [{'action': 'set_opacity', 'target': v, 'value': 1} for v in ['bp3d-cv-aorta', 'bp3d-cv-vena-cava', 'bp3d-cv-pulmonary-vessels']]},
         {'label': '동맥 입자: 탈산소 색', 'commands': [{'action': 'particle_set_state', 'target': 'em.rbc_aorta', 'value': 'deoxygenated'}]},
         {'label': '동맥 입자: 산소화 색', 'commands': [{'action': 'particle_set_state', 'target': 'em.rbc_aorta', 'value': 'oxygenated'}]},
         {'label': '배경 입자 모두 지우기', 'commands': [{'action': 'emitter_stop', 'target': i} for i in BLOOD_EM] + [{'action': 'particle_clear'}]},
         {'label': '배경 입자 다시 시작', 'commands': [{'action': 'emitter_start', 'target': i} for i in BLOOD_EM]},
         {'label': '잘못된 명령 시험', 'commands': [{'action': 'emitter_start', 'target': 'em.nope'}, {'action': 'emitter_set_rate', 'target': 'em.wbc', 'value': -1}, {'action': 'particle_quality', 'value': 'max'}]},
     ]},
    {'scene_id': 'px_gas', 'scene_name': 'PB — Particles: Gas Exchange (STEP 04-D)', 'description': '폐포 개념 모델 + O2·CO2 입자 + 모세혈관 분기 경로의 적혈구. ' + NOTE,
     'python': 'particles', 'motion': P + 'gas-exchange.motion.json', 'particles': P + 'gas-exchange.particles.json',
     'coordinate_system': COORD, 'camera_defaults': {'position': [0.6, 0.9, 2.0], 'target': [0.0, 0.15, 0], 'fov': 45}, 'lighting': 'studio', 'background': '#1d2130',
     'assets': [{'asset_id': 'nf-micro-alveolus', 'display_name': 'Alveolus (concept)', 'position': [0, 0, 0]}],
     'particle_actions': [
         {'label': '적혈구 추적 + 이동', 'primary': True, 'commands': [{'action': 'camera_follow', 'target': 'hero_rbc_gas'}, {'action': 'actor_move', 'target': 'hero_rbc_gas', 'until': 'end'}]},
         {'label': '추적 해제', 'commands': [{'action': 'camera_unfollow'}]},
         {'label': 'O2 확산 멈춤', 'commands': [{'action': 'emitter_pause', 'target': 'em.o2'}]},
         {'label': 'O2 확산 다시', 'commands': [{'action': 'emitter_start', 'target': 'em.o2'}]},
         {'label': 'O2 발생 ×2 (표시 배율)', 'commands': [{'action': 'emitter_set_rate', 'target': 'em.o2', 'scale': 2}]},
         {'label': 'O2 발생 ×1', 'commands': [{'action': 'emitter_set_rate', 'target': 'em.o2', 'scale': 1}]},
     ]},
    {'scene_id': 'px_neural', 'scene_name': 'PC — Particles: Neural Signal (STEP 04-D)', 'description': '개념 축삭·시냅스: 활동전위 효과 → 신경전달물질 분비 → 수용체 결합 연출. ' + NOTE,
     'python': 'particles', 'motion': P + 'neural-signal.motion.json', 'particles': P + 'neural-signal.particles.json',
     'coordinate_system': COORD, 'camera_defaults': {'position': [0.15, 0.55, 2.3], 'target': [0.05, 0, 0], 'fov': 45}, 'lighting': 'studio', 'background': '#141824',
     'objects': [
         {'id': 'axon', 'kind': 'cylinder', 'name': '축삭 (개념)', 'position': [-0.9, 0, 0], 'rotation': [0, 0, 90], 'scale': [0.08, 1.45, 0.08], 'color': '#5b6b8c'},
         {'id': 'presynaptic', 'kind': 'sphere', 'name': '시냅스 앞 말단 (개념)', 'position': [0.0, 0, 0], 'scale': 0.42, 'color': '#6e7fa3'},
         {'id': 'postsynaptic', 'kind': 'box', 'name': '시냅스 뒤 막 (개념)', 'position': [0.42, 0, 0], 'scale': [0.04, 0.7, 0.7], 'color': '#8c6ea3'},
     ] + [{'id': 'receptor_{}'.format(i + 1), 'kind': 'box', 'name': '수용체 {} (개념)'.format(i + 1), 'position': r, 'scale': [0.02, 0.05, 0.05], 'color': '#46a758'} for i, r in enumerate(receptors)],
     'particle_actions': [
         {'label': '자극: 활동전위 → 분비 → 결합', 'primary': True, 'commands': [
             {'action': 'actor_reset', 'target': 'hero_signal'}, {'action': 'emitter_start', 'target': 'em.ap'},
             {'action': 'actor_move', 'target': 'hero_signal', 'until': 'end', 'wait': True},
             {'action': 'emitter_start', 'target': 'em.nt'}, {'action': 'emitter_start', 'target': 'em.nt_free'}]},
         {'label': '분비만', 'commands': [{'action': 'emitter_start', 'target': 'em.nt'}, {'action': 'emitter_start', 'target': 'em.nt_free'}]},
         {'label': '지우기', 'commands': [{'action': 'particle_clear'}]},
     ]},
    {'scene_id': 'px_immune', 'scene_name': 'PD — Particles: Immune Response (STEP 04-D)', 'description': '조직 모세혈관 개념 모델: 혈소판 집합, 백혈구 이동, 항원·항체(제한 영역). ' + NOTE,
     'python': 'particles', 'motion': P + 'immune.motion.json', 'particles': P + 'immune.particles.json',
     'coordinate_system': COORD, 'camera_defaults': {'position': [0.5, 0.8, 1.8], 'target': [0.05, -0.08, 0.08], 'fov': 45}, 'lighting': 'studio', 'background': '#1d2130',
     'assets': [{'asset_id': 'nf-micro-tissue-capillary', 'display_name': 'Tissue capillary (concept)', 'position': [0, 0, 0]}],
     'objects': [{'id': 'injury_site', 'kind': 'sphere', 'name': '조직 손상 부위 (개념 표시)', 'position': injury, 'scale': 0.08, 'color': '#e5484d'}],
     'particle_actions': [
         {'label': '조직 손상·염증 시작', 'primary': True, 'commands': [{'action': 'emitter_start', 'target': i} for i in IMM_EM]},
         {'label': '반응 멈춤', 'commands': [{'action': 'emitter_pause', 'target': i} for i in IMM_EM]},
         {'label': '면역세포·혈소판 지우기', 'commands': [{'action': 'particle_clear', 'target': i} for i in IMM_EM]},
     ]},
    {'scene_id': 'px_stream', 'scene_name': 'PS — Asset Streaming · Cache · LOD (STEP 04-D)', 'description': '처음에는 모델이 없다. 계통·구조별 지연 로딩, 캐시 재사용, 해제, LOD 교체(body-skin LOD0~3).',
     'streaming': True, 'credits': BP_CREDITS + ' · Z-Anatomy - The libre 3D atlas of anatomy - CC-BY-SA 4.0 (신경계·내분비계 일부, 별도 파일)',
     'coordinate_system': COORD, 'camera_defaults': {'position': [0.9, 1.3, 2.2], 'target': [0, 1.0, 0.05], 'fov': 40}, 'lighting': 'soft', 'background': '#eef1f5', 'assets': []},
]
sp = os.path.join(ROOT, 'content', 'sandbox', 'scenes.json')
import re
original = open(sp, encoding='utf-8').read()
cat = json.loads(original)
ids = [s['scene_id'] for s in SCENES]


def compact(text):
    # 숫자 배열([x, y, z] 등)은 한 줄로
    return re.sub(r'\[\s*(-?[0-9.eE+-]+(?:,\s*-?[0-9.eE+-]+)*)\s*\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', text)


# 기존 장면 정의는 글자 그대로 두고, 새 장면을 scenes 배열 끝에 붙인다 (다시 실행하면 앞에서 붙인 것을 지우고 다시 붙인다)
first = '{\n      "scene_id": "' + ids[0] + '"'
if first in original:
    # 앞에서 붙인 블록(첫 새 장면부터 배열 끝까지)을 잘라낸다
    cut = original.rfind(',', 0, original.index(first))
    original = original[:cut] + '\n  ]\n}\n'
    json.loads(original)
elif any(s['scene_id'] in ids for s in cat['scenes']):
    raise SystemExit('scenes.json의 새 장면 위치를 찾지 못했습니다. 직접 확인하세요.')
end = original.rstrip().rfind(']')
body = ',\n'.join('    ' + compact(json.dumps(s, ensure_ascii=False, indent=2)).replace('\n', '\n    ') for s in SCENES)
head = original[:end].rstrip()
text = head + ',\n' + body + '\n  ' + original[end:].lstrip()
json.loads(text)   # 형식 검사
open(sp, 'w', encoding='utf-8').write(text if text.endswith('\n') else text + '\n')
print('scenes.json: +{} scenes ({})'.format(len(SCENES), ', '.join(ids)))


# ---------- Play 해부학 장면의 배경 적혈구 (content/anatomy/cardiovascular/particles.json) ----------
# Hero 적혈구(actors.json)는 그대로 두고, 같은 경로에 장식용 배경 입자만 더한다. 학습 진행·Checkpoint와 연결하지 않는다.
# 색: 정맥·오른심장·폐동맥 = 탈산소 표시, 폐정맥·왼심장·대동맥 = 산소화 표시 (교육용 구분, 혈액은 실제로 붉다)
VENOUS = ['cv.svc_to_ra', 'cv.ivc_to_ra', 'cv.ra_to_rv', 'cv.rv_to_pt', 'cv.pt_to_lung']
ARTERIAL = ['cv.pv_to_la', 'cv.la_to_lv', 'cv.lv_to_av', 'cv.aorta']
play_doc = {
    'version': 1, 'scene_id': 'cardiovascular', 'note': 'Play 배경 입자(장식). ' + NOTE,
    'particle_types': {},
    'emitters': [
        {'emitter_id': 'em.bg_venous', 'particle_type': 'red_blood_cell', 'emitter_type': 'path', 'mode': 'continuous',
         'paths': [{'path_id': pid, 'weight': 1} for pid in VENOUS], 'emission_rate': 40, 'max_particles': 400, 'lifetime': [0, 0],
         'speed': [0.012, 0.02], 'scale': 0.5, 'initial_state': 'deoxygenated', 'motion': {'mode': 'path', 'end': 'loop', 'offset_radius': 0.004}},
        {'emitter_id': 'em.bg_arterial', 'particle_type': 'red_blood_cell', 'emitter_type': 'path', 'mode': 'continuous',
         'paths': [{'path_id': pid, 'weight': 2 if pid == 'cv.aorta' else 1} for pid in ARTERIAL], 'emission_rate': 40, 'max_particles': 400, 'lifetime': [0, 0],
         'speed': [0.015, 0.025], 'scale': 0.5, 'initial_state': 'oxygenated', 'motion': {'mode': 'path', 'end': 'loop', 'offset_radius': 0.004}},
    ],
}
write_path = os.path.join(ROOT, 'content', 'anatomy', 'cardiovascular', 'particles.json')
json.dump(play_doc, open(write_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('WROTE', os.path.relpath(write_path, ROOT))
