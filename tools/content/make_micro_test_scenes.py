# STEP 05-C 미세 구조 라이브러리 시범 장면 A~G (Sandbox, 개발 도구 — 수업 범위 밖)
# 라이브러리 GLB(assets/anatomy/micro)를 기존 엔진(Path·Actor·Particle·Animation·Command)에 그대로 얹어 연동을 검증한다.
# 출력: content/sandbox/micro/*.motion.json · *.particles.json · *.anim.json, content/sandbox/scenes.json(끝에 덧붙이기/교체)
# 좌표: 각 GLB의 장면 좌표(glTF, m). Blender 좌표(µm 등) → 장면 m: (x, z, -y) / 배율. 입자·이동은 교육용 연출이며
#       확산·여과·전달 속도와 입자 수는 실제 값이 아니다(유체역학·분자 동역학 계산 아님).
# 실행: python tools/content/make_micro_test_scenes.py
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'content', 'sandbox', 'micro')
NOTE = '엔진 연동 시범 장면(STEP 05-C). 입자 움직임은 교육용 연출이며 확산·여과·분자 동역학 계산이 아니다. 입자 수·속도는 실제 값이 아니다.'


def g(p, unit):
    """Blender 좌표(공장 단위) → glTF 장면 m."""
    x, y, z = p
    return [round(x / unit, 4), round(z / unit, 4), round(-y / unit, 4)]


def path(pid, ko, pts, unit, speed=0.1):
    return {'path_id': pid, 'name_ko': ko, 'curve_type': 'catmull_rom', 'points': [{'space': 'scene', 'position': g(p, unit)} for p in pts],
            'default_speed': speed, 'verification_status': 'CONCEPTUAL', 'source': 'project concept path (STEP 05-C micro test scene)',
            'notes': '교육용 경로. 실제 흐름 경로를 측정한 것이 아니다.'}


def write(name, doc):
    os.makedirs(OUT, exist_ok=True)
    json.dump(doc, open(os.path.join(OUT, name), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def volume(eid, ptype, center, size, unit, rate, maxp, life, speed, targets, tr):
    return {'emitter_id': eid, 'particle_type': ptype, 'emitter_type': 'volume', 'mode': 'continuous', 'source': g(center, unit),
            'size': [round(s / unit, 4) for s in (size[0], size[2], size[1])], 'emission_rate': rate, 'max_particles': maxp, 'lifetime': life,
            'speed': speed, 'motion': {'mode': 'diffuse', 'end': 'die', 'targets': [g(t, unit) for t in targets], 'target_radius': tr}}


def along(eid, ptype, pid, rate, maxp, speed, off=0.01):
    return {'emitter_id': eid, 'particle_type': ptype, 'emitter_type': 'path', 'mode': 'continuous', 'path_id': pid, 'emission_rate': rate,
            'max_particles': maxp, 'lifetime': [0, 0], 'speed': speed, 'motion': {'mode': 'path', 'end': 'die', 'spread_along': False, 'offset_radius': off}}


PT = {
    'oxygen': {'render': 'points', 'size': 0.035, 'color': '#2f8cff', 'name_ko': 'O₂ (표시용 점)'},
    'carbon_dioxide': {'render': 'points', 'size': 0.035, 'color': '#9aa0aa', 'name_ko': 'CO₂ (표시용 점)'},
    'red_blood_cell': {'render': 'mesh', 'model': 'rbc', 'size': 0.5, 'color': '#c7253e', 'states': {'oxygenated': '#d62839', 'deoxygenated': '#8a1c3c'}, 'orient': 'tangent'},
}

scenes = []

# ---------------- Test A: 폐포 기체 교환 (fu.respiratory_membrane, 1 m = 4 µm) ----------------
U = 4.0
write('test-a.motion.json', {'version': 1, 'scene_id': 'mt_a', 'description': '호흡막 아래 모세혈관 속 적혈구 경로', 'marker_size': 0.05,
                             'paths': [path('ma.cap', '모세혈관 속 적혈구 경로', [(-6, 0, -1.8), (-2, 0.4, -2.0), (2, -0.3, -1.9), (6, 0, -1.8)], U, 0.25)],
                             'actors': [{'actor_id': 'hero_rbc_a', 'actor_type': 'red_blood_cell', 'model_id': 'rbc', 'display_size': 0.45, 'path_id': 'ma.cap', 'speed': 0.25,
                                         'rotation_mode': 'tangent', 'biological_state': {'oxygenation': 'deoxygenated'}}]})
write('test-a.particles.json', {'version': 1, 'scene_id': 'mt_a', 'note': NOTE, 'particle_types': {k: PT[k] for k in ('oxygen', 'carbon_dioxide', 'red_blood_cell')},
                                'emitters': [volume('em.o2', 'oxygen', (0, 0, 1.6), (9, 5, 1.6), U, 40, 400, [3, 5], [0.12, 0.2], [(-2, 0, -1.6), (2, 0, -1.6), (0, 1, -1.6)], 0.1),
                                             volume('em.co2', 'carbon_dioxide', (0, 0, -1.8), (9, 5, 1.2), U, 30, 300, [3, 5], [0.12, 0.2], [(-2, 0, 1.6), (2, 0, 1.8), (0, -1, 1.7)], 0.1),
                                             along('em.rbc', 'red_blood_cell', 'ma.cap', 0.6, 6, [0.2, 0.25], 0.05)]})
scenes.append({'scene_id': 'mt_a', 'scene_name': 'MTA — Test A 폐포 기체 교환 (STEP 05-C 라이브러리)', 'asset': 'fu.respiratory_membrane', 'unit_note': '1 장면 m = 4 µm',
               'description': '호흡막(표면활성제·제1형 폐포세포·융합 바닥막·내피) + O₂·CO₂ 입자 + 모세혈관 속 적혈구. ' + NOTE,
               'camera': {'position': [0, 1.2, 3.6], 'target': [0, -0.1, 0]}, 'motion': 'test-a.motion.json', 'particles': 'test-a.particles.json',
               'actions': [{'label': '적혈구 추적 + 이동', 'primary': True, 'commands': [{'action': 'camera_follow', 'target': 'hero_rbc_a'}, {'action': 'actor_move', 'target': 'hero_rbc_a', 'until': 'end'}]},
                           {'label': '추적 해제', 'commands': [{'action': 'camera_unfollow'}]}, {'label': 'O₂ 확산 멈춤', 'commands': [{'action': 'emitter_pause', 'target': 'em.o2'}]},
                           {'label': 'O₂ 확산 다시', 'commands': [{'action': 'emitter_start', 'target': 'em.o2'}]}]})

# ---------------- Test B: 사구체 여과 (fu.renal_corpuscle, 1 m = 80 µm) ----------------
U = 80.0
PT['filtrate'] = {'render': 'points', 'size': 0.03, 'color': '#e8c43a', 'name_ko': '여과되는 작은 물질(물·이온·포도당 표시)'}
PT['protein'] = {'render': 'points', 'size': 0.06, 'color': '#8e4ec6', 'name_ko': '혈장 단백질(여과되지 않음, 표시용)'}
write('test-b.motion.json', {'version': 1, 'scene_id': 'mt_b', 'description': '들세동맥 → 사구체 → 날세동맥, 여과액 → 근위세뇨관', 'marker_size': 0.05,
                             'paths': [path('mb.blood', '들세동맥 → 사구체 → 날세동맥', [(-160, 0, 220), (-90, 0, 120), (-10, 0, 20), (30, 20, 0), (60, 30, 130), (110, 60, 230)], U, 0.3),
                                       path('mb.filtrate', '보우만주머니 공간 → 근위세뇨관', [(0, 0, -60), (0, 0, -95), (20, 0, -160), (80, 20, -220)], U, 0.25)],
                             'actors': [{'actor_id': 'hero_rbc_b', 'actor_type': 'red_blood_cell', 'model_id': 'rbc', 'display_size': 0.12, 'path_id': 'mb.blood', 'speed': 0.3, 'rotation_mode': 'tangent'}]})
write('test-b.particles.json', {'version': 1, 'scene_id': 'mt_b', 'note': NOTE, 'particle_types': {k: PT[k] for k in ('filtrate', 'protein', 'red_blood_cell')},
                                'emitters': [volume('em.filter', 'filtrate', (0, 0, 0), (60, 60, 60), U, 50, 500, [3, 5], [0.1, 0.16], [(0, 0, -90), (70, 0, -40), (-70, 0, -40)], 0.08),
                                             along('em.flow_out', 'filtrate', 'mb.filtrate', 8, 60, [0.18, 0.25], 0.06),
                                             along('em.blood', 'red_blood_cell', 'mb.blood', 1.0, 8, [0.25, 0.3], 0.04),
                                             volume('em.protein', 'protein', (0, 0, 0), (50, 50, 50), U, 6, 40, [2, 4], [0.02, 0.04], [(0, 0, 0)], 0.3)]})
scenes.append({'scene_id': 'mt_b', 'scene_name': 'MTB — Test B 사구체 여과 (STEP 05-C 라이브러리)', 'asset': 'fu.renal_corpuscle', 'unit_note': '1 장면 m = 80 µm',
               'description': '사구체·보우만주머니·족세포 + 여과되는 작은 물질(노랑)과 남는 단백질(보라) 입자 + 혈류 적혈구. ' + NOTE,
               'camera': {'position': [2.4, 1.4, 3.4], 'target': [0, 0.3, 0]}, 'motion': 'test-b.motion.json', 'particles': 'test-b.particles.json',
               'actions': [{'label': '적혈구 이동(들 → 날세동맥)', 'primary': True, 'commands': [{'action': 'actor_move', 'target': 'hero_rbc_b', 'until': 'end'}]},
                           {'label': '여과 멈춤', 'commands': [{'action': 'emitter_pause', 'target': 'em.filter'}]}, {'label': '여과 다시', 'commands': [{'action': 'emitter_start', 'target': 'em.filter'}]},
                           {'label': '여과 ×2 (표시 배율)', 'commands': [{'action': 'emitter_set_rate', 'target': 'em.filter', 'scale': 2}]}]})

# ---------------- Test C: 신경 전달 (fu.synapse, 1 m = 400 nm) ----------------
U = 400.0
PT['neurotransmitter'] = {'render': 'points', 'size': 0.025, 'color': '#f2c230', 'name_ko': '신경전달물질(표시용 점)'}
PT['calcium'] = {'render': 'points', 'size': 0.03, 'color': '#3fb98a', 'name_ko': 'Ca²⁺ (표시용 점)'}
write('test-c.motion.json', {'version': 1, 'scene_id': 'mt_c', 'description': '활동전위(전기 신호)가 축삭말단에 도착', 'marker_size': 0.05,
                             'paths': [path('mc.ap', '활동전위 도착 경로(전기 신호, 개념)', [(0, 0, 1300), (0, 0, 900), (0, 0, 500), (0, 0, 120)], U, 0.6)],
                             'actors': [{'actor_id': 'ap_signal', 'actor_type': 'nerve_signal', 'model_id': 'nerve_signal', 'display_size': 0.15, 'path_id': 'mc.ap', 'speed': 0.6,
                                         'rotation_mode': 'none'}]})
write('test-c.particles.json', {'version': 1, 'scene_id': 'mt_c', 'note': NOTE, 'particle_types': {k: PT[k] for k in ('neurotransmitter', 'calcium')},
                                'emitters': [volume('em.nt', 'neurotransmitter', (0, 0, 45), (300, 300, 10), U, 80, 500, [1.5, 2.5], [0.03, 0.06], [(0, 0, -5), (100, 80, -5), (-100, -80, -5)], 0.05),
                                             volume('em.ca', 'calcium', (0, 0, 300), (500, 500, 200), U, 20, 120, [1, 2], [0.05, 0.08], [(0, 0, 50)], 0.15)]})
scenes.append({'scene_id': 'mt_c', 'scene_name': 'MTC — Test C 신경 전달 (STEP 05-C 라이브러리)', 'asset': 'fu.synapse', 'unit_note': '1 장면 m = 400 nm',
               'description': '전기 신호(노란 구, 개념 경로)가 말단에 도착 → Ca²⁺ 유입(초록) → 신경전달물질 분비(노랑) → 시냅스 틈 확산 → 수용체. 화학 신호와 전기 신호를 다른 표시로 구분. ' + NOTE,
               'camera': {'position': [2.6, 1.6, 3.4], 'target': [0, 0.6, 0]}, 'motion': 'test-c.motion.json', 'particles': 'test-c.particles.json',
               'actions': [{'label': '활동전위 도착(전기 신호)', 'primary': True, 'commands': [{'action': 'actor_move', 'target': 'ap_signal', 'until': 'end'},
                                                                                         {'action': 'emitter_start', 'target': 'em.ca'}, {'action': 'emitter_start', 'target': 'em.nt'}]},
                           {'label': '분비 멈춤', 'commands': [{'action': 'emitter_pause', 'target': 'em.nt'}, {'action': 'emitter_pause', 'target': 'em.ca'}]}]})

# ---------------- Test D: 근수축 (fu.sarcomere, 1 m = 1500 nm, 클립 contract) ----------------
write('test-d.anim.json', {'version': 1, 'scene_id': 'mt_d', 'verification_status': 'CONCEPTUAL', 'description': '근절 수축 클립(필라멘트 길이 그대로, 겹침만 변화)', 'units': {'time': 'ms'},
                           'groups': [], 'animations': [{'animation_id': 'md.contract', 'target_id': 'micro-fu-sarcomere', 'animation_type': 'clip', 'clip_name': 'contract', 'loop': True,
                                                         'verification_status': 'CONCEPTUAL', 'notes': '가는 필라멘트가 M선 쪽으로 미끄러지고 Z선이 가까워진다. 필라멘트 길이는 바뀌지 않는다.'}],
                           'structures': [], 'timelines': []})
scenes.append({'scene_id': 'mt_d', 'scene_name': 'MTD — Test D 근수축 (STEP 05-C 라이브러리)', 'asset': 'fu.sarcomere', 'unit_note': '1 장면 m = 1.5 µm',
               'description': '근절 3개: 수축 클립 재생(액틴이 미오신 위로 미끄러짐, Z선 사이 거리 감소). 필라멘트 자체 길이는 일정. 교육용 근사(가로다리 주기·Ca²⁺ 결합은 표시하지 않음).',
               'camera': {'position': [0, 1.2, 4.2], 'target': [0, 0, 0]}, 'animation': 'test-d.anim.json',
               'actions': [{'label': '수축·이완 반복 재생', 'primary': True, 'commands': [{'action': 'animation_play', 'target': 'md.contract'}]},
                           {'label': '멈춤', 'commands': [{'action': 'animation_pause', 'target': 'md.contract'}]}]})

# ---------------- Test E: 장융모 흡수 (fu.villus, 1 m = 150 µm) ----------------
U = 150.0
PT['glucose'] = {'render': 'points', 'size': 0.04, 'color': '#e8c43a', 'name_ko': '포도당·아미노산(표시용)'}
PT['lipid'] = {'render': 'points', 'size': 0.05, 'color': '#f2e6a0', 'name_ko': '지방(킬로미크론, 표시용)'}
write('test-e.motion.json', {'version': 1, 'scene_id': 'mt_e', 'description': '융모 모세혈관 → 문맥 쪽, 유미관 → 림프 쪽', 'marker_size': 0.05,
                             'paths': [path('me.cap', '융모 모세혈관(아래로 → 문맥계)', [(36, 0, 470), (30, 20, 300), (36, 0, 120), (36, 0, -20)], U, 0.3),
                                       path('me.lacteal', '중심 유미관(아래로 → 림프)', [(0, 0, 430), (0, 0, 250), (0, 0, 60), (0, 0, -40)], U, 0.2)],
                             'actors': []})
write('test-e.particles.json', {'version': 1, 'scene_id': 'mt_e', 'note': NOTE, 'particle_types': {k: PT[k] for k in ('glucose', 'lipid')},
                                'emitters': [volume('em.lumen_glc', 'glucose', (0, 0, 600), (420, 160, 60), U, 30, 300, [3, 5], [0.12, 0.2], [(36, 0, 380), (-36, 0, 300)], 0.1),
                                             along('em.portal', 'glucose', 'me.cap', 6, 60, [0.25, 0.32], 0.02), along('em.lymph', 'lipid', 'me.lacteal', 4, 40, [0.15, 0.2], 0.02)]})
scenes.append({'scene_id': 'mt_e', 'scene_name': 'MTE — Test E 장융모 흡수 (STEP 05-C 라이브러리)', 'asset': 'fu.villus', 'unit_note': '1 장면 m = 150 µm',
               'description': '장 내강의 포도당·아미노산(노랑) → 융모 모세혈관 → 문맥계, 지방(연노랑) → 중심 유미관 → 림프. ' + NOTE,
               'camera': {'position': [3.6, 2.6, 6.0], 'target': [0, 1.8, 0]}, 'motion': 'test-e.motion.json', 'particles': 'test-e.particles.json',
               'actions': [{'label': '흡수 멈춤', 'commands': [{'action': 'emitter_pause', 'target': 'em.lumen_glc'}]}, {'label': '흡수 다시', 'primary': True, 'commands': [{'action': 'emitter_start', 'target': 'em.lumen_glc'}]}]})

# ---------------- Test F: 피부 조직 (fu.skin, 1 m = 600 µm) ----------------
U = 600.0
write('test-f.motion.json', {'version': 1, 'scene_id': 'mt_f', 'description': '진피 혈관 혈류', 'marker_size': 0.05,
                             'paths': [path('mf.vessel', '진피 얕은 혈관 그물', [(-600, 0, 1350), (0, -80 + 90, 1380), (600, -60 + 80, 1340)], U, 0.3)], 'actors': []})
write('test-f.particles.json', {'version': 1, 'scene_id': 'mt_f', 'note': NOTE, 'particle_types': {'red_blood_cell': PT['red_blood_cell']},
                                'emitters': [along('em.dermal', 'red_blood_cell', 'mf.vessel', 1.5, 12, [0.25, 0.3], 0.004)]})
scenes.append({'scene_id': 'mt_f', 'scene_name': 'MTF — Test F 피부 조직 (STEP 05-C 라이브러리)', 'asset': 'fu.skin', 'unit_note': '1 장면 m = 600 µm',
               'description': '피부 층(표피 5층·진피·피하) + 모낭·피지샘·땀샘·감각수용체 + 진피 혈관 혈류. 손상 상태(욕창·화상)는 이 정상 모델을 바꾸지 않고 별도 상태 모델로 연결할 자리(Anchor)만 있다. ' + NOTE,
               'camera': {'position': [2.6, 2.4, 3.4], 'target': [0, 1.8, 0]}, 'motion': 'test-f.motion.json', 'particles': 'test-f.particles.json', 'actions': []})

# ---------------- Test G: 세포막 물질수송 (mem.plasma_membrane_transport, 1 m = 60 Å) ----------------
U = 60.0
PT['na'] = {'render': 'points', 'size': 0.08, 'color': '#a070e0', 'name_ko': 'Na⁺ (표시용 점)'}
PT['k'] = {'render': 'points', 'size': 0.09, 'color': '#e0a030', 'name_ko': 'K⁺ (표시용 점)'}
PT['glc'] = {'render': 'points', 'size': 0.09, 'color': '#e8d84a', 'name_ko': '포도당(표시용 점)'}
PT['water'] = {'render': 'points', 'size': 0.06, 'color': '#70b0f0', 'name_ko': '물(표시용 점)'}
spec = json.load(open(os.path.join(ROOT, 'tools', 'anatomy', 'micro', 'model_specs.json'), encoding='utf-8'))['membrane'][0]
X = {p['id']: p['x'] for p in spec['proteins']}


def through(pid, ko, x, inward, speed=0.25):
    a, b = (x, 0, 110), (x, 0, -110)
    pts = [a, (x, 0, 30), (x, 0, -30), b] if inward else [b, (x, 0, -30), (x, 0, 30), a]
    return path(pid, ko, pts, U, speed)


paths_g = [through('mg.pump_na', 'Na⁺/K⁺-ATPase: Na⁺ 세포 밖으로', X['na_k_atpase'] - 12, False), through('mg.pump_k', 'Na⁺/K⁺-ATPase: K⁺ 세포 안으로', X['na_k_atpase'] + 12, True),
           through('mg.sglt_na', 'SGLT1: Na⁺ 안으로(공동수송)', X['sglt1'] - 8, True), through('mg.sglt_glc', 'SGLT1: 포도당 안으로(공동수송)', X['sglt1'] + 8, True),
           through('mg.glut', 'GLUT1: 포도당 안으로(촉진 확산)', X['glut1'], True), through('mg.aqp', '아쿠아포린: 물(삼투)', X['aquaporin1'], True),
           through('mg.nav', '나트륨통로: Na⁺ 안으로', X['nav15'], True), through('mg.kv', '칼륨통로: K⁺ 밖으로', X['kv_chimera'], False)]
write('test-g.motion.json', {'version': 1, 'scene_id': 'mt_g', 'description': '단백질별 수송 방향 경로', 'marker_size': 0.06, 'paths': paths_g, 'actors': []})
write('test-g.particles.json', {'version': 1, 'scene_id': 'mt_g', 'note': NOTE + ' 비율 3 Na⁺ : 2 K⁺ (펌프)는 발생 속도 비로만 표시.',
                                'particle_types': {k: PT[k] for k in ('na', 'k', 'glc', 'water')},
                                'emitters': [along('em.pump_na', 'na', 'mg.pump_na', 3, 30, [0.5, 0.6], 0.02), along('em.pump_k', 'k', 'mg.pump_k', 2, 20, [0.5, 0.6], 0.02),
                                             along('em.sglt_na', 'na', 'mg.sglt_na', 2, 20, [0.4, 0.5], 0.02), along('em.sglt_glc', 'glc', 'mg.sglt_glc', 1, 10, [0.4, 0.5], 0.02),
                                             along('em.glut', 'glc', 'mg.glut', 1.5, 15, [0.4, 0.5], 0.02), along('em.aqp', 'water', 'mg.aqp', 6, 60, [0.6, 0.7], 0.01),
                                             along('em.nav', 'na', 'mg.nav', 4, 40, [0.7, 0.8], 0.02), along('em.kv', 'k', 'mg.kv', 3, 30, [0.6, 0.7], 0.02)]})
scenes.append({'scene_id': 'mt_g', 'scene_name': 'MTG — Test G 세포막 물질수송 (STEP 05-C 라이브러리)', 'asset': 'mem.plasma_membrane_transport', 'unit_note': '1 장면 m = 6 nm',
               'description': '인지질 이중층 + 실제 막단백질 표면(PDB) + 수송 방향 입자: 능동수송·역수송(펌프), 공동수송(SGLT1), 촉진 확산(GLUT1·통로), 삼투(아쿠아포린). 위 = 세포 밖, 아래 = 세포 안. ' + NOTE,
               'camera': {'position': [0, 4.5, 16], 'target': [0, 0, 0]}, 'motion': 'test-g.motion.json', 'particles': 'test-g.particles.json',
               'actions': [{'label': '펌프만 보기(나머지 멈춤)', 'commands': [{'action': 'emitter_pause', 'target': e} for e in ('em.sglt_na', 'em.sglt_glc', 'em.glut', 'em.aqp', 'em.nav', 'em.kv')]},
                           {'label': '모두 다시', 'primary': True, 'commands': [{'action': 'emitter_start', 'target': e} for e in ('em.pump_na', 'em.pump_k', 'em.sglt_na', 'em.sglt_glc', 'em.glut', 'em.aqp', 'em.nav', 'em.kv')]}]})

# ---------------- scenes.json에 반영 (원래 텍스트 형식 유지: 끝에 덧붙이기) ----------------
import subprocess  # noqa: E402

cat_path = os.path.join(ROOT, 'content', 'sandbox', 'scenes.json')
text = open(cat_path, encoding='utf-8').read()
if '"scene_id": "mt_a"' in text:
    # 이미 덧붙인 상태면 Git의 마지막 커밋 원본에서 다시 시작한다(다시 실행해도 같은 결과)
    text = subprocess.run(['git', 'show', 'HEAD:content/sandbox/scenes.json'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout
cat = json.loads(text)
index = json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'micro', 'index.json'), encoding='utf-8'))
mids = {m['id'] for m in index['models']}
asset_lines, scene_blocks = [], []
for s in scenes:
    mid = s['asset']
    assert mid in mids, mid
    sc = json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'micro', 'scenes', mid + '.json'), encoding='utf-8'))
    a = sc['assets'][0]
    if a['asset_id'] not in cat['assets']:
        asset_lines.append('    ' + json.dumps(a['asset_id'], ensure_ascii=False) + ': ' + json.dumps(
            {'url': a['url'], 'license': 'CC-BY-4.0 NURSE FLOW 절차 모델' + (' + PDB 막단백질 CC0' if mid.startswith('mem.') else ''), 'public': True}, ensure_ascii=False))
    entry = {'scene_id': s['scene_id'], 'scene_name': s['scene_name'], 'description': s['description'] + f" ({s['unit_note']}, 독립 확대 장면)",
             'credits': sc['credits'], 'coordinate_system': {'up': '+Y', 'front': '+Z', 'unit': 'm (' + s['unit_note'] + ')'},
             'camera_defaults': {**s['camera'], 'fov': 45}, 'lighting': 'studio', 'background': '#1d2130',
             'assets': [{'asset_id': a['asset_id'], 'display_name': sc['scene_name'], 'position': [0, 0, 0]}], 'objects': []}
    for k in ('motion', 'particles', 'animation'):
        if s.get(k):
            entry[k] = 'content/sandbox/micro/' + s[k]
    if s.get('particles'):
        entry['python'] = 'particles'
    if s.get('actions'):
        entry['particle_actions'] = s['actions']
    scene_blocks.append('    ' + json.dumps(entry, ensure_ascii=False))
NL = chr(10)
head = '"assets": {'
i = text.index(head) + len(head)
if asset_lines:
    text = text[:i] + NL + (',' + NL).join(asset_lines) + ',' + text[i:]
j = text.rstrip().rfind(']')
text = text[:j].rstrip() + ',' + NL + (',' + NL).join(scene_blocks) + NL + '  ' + text[j:]
json.loads(text)       # 형식 검사
open(cat_path, 'w', encoding='utf-8').write(text)
print('WROTE', len(scenes), 'micro test scenes →', os.path.relpath(cat_path, ROOT))
