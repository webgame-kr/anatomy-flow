# STEP 07 대표 콘텐츠(혈액순환) 생성기 (개발 도구, 수업 범위 밖)
# 출력: content/anatomy/cardiovascular/{scene-flagship,structures-flagship,paths-flagship}.json, content/animations/heart-flagship.json,
#       content/micro/flagship-scenes.json, content/lessons/cardiovascular/blood-circulation.json
# - 새 모델을 만들지 않는다: 심실 벽(heart-v2-ventricle-regions)·판막 리깅(heart-v2-valves-rig)·팔다리 혈관은 STEP 04-B+ 자산이다.
# - 이어 붙인 경로는 원래 중심선 점만 쓴다. 이음매 거리(mm)를 notes에 남기고, 검사 전 상태는 APPROXIMATE다.
# - 질문·해설은 직접 썼다. 근거는 자료 별칭 + PDF 쪽만 적는다.
# 실행: python tools/content/make_flagship.py
import copy
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
CV = P('content', 'anatomy', 'cardiovascular')
jl = lambda p: json.load(open(p, encoding='utf-8'))
DATE = '2026-12-01'


def jd(p, o):
    json.dump(o, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- 경로
paths = jl(os.path.join(CV, 'paths.json'))
branch = {p['path_id']: p for p in jl(os.path.join(CV, 'paths-branches.json'))['paths']}
base = {p['path_id']: p for p in paths['paths']}
anchors = {a['anchor_id']: a['position'] for a in jl(os.path.join(CV, 'anchors.json'))['anchors']}
xyz = lambda q: q['position'] if 'position' in q else anchors[q['anchor_id']]
pts = lambda pid: (base.get(pid) or branch[pid])['points']
# 검사 결과(브라우저 checkPathGeometryAsync)를 여기 모아 둔다. 없으면 APPROXIMATE
CHECK = P('tools', 'content', 'flagship-path-check.json')
checked = jl(CHECK) if os.path.exists(CHECK) else {}


def compose(pid, name, parts, cps, note):
    """parts = [(경로, 처음, 끝)] 점 구간. cps = [(checkpoint, 조각 번호 또는 'end', 이름, 구조)] — 조각의 시작 위치"""
    out, starts, gaps = [], [], []
    for path, a, b in parts:
        seg = pts(path)[a:b]
        if out:
            gaps.append(round(math.dist(xyz(out[-1]), xyz(seg[0])) * 1000, 1))
        starts.append(len(out))
        out += copy.deepcopy(seg)
    acc = [0]
    for i in range(1, len(out)):
        acc.append(acc[-1] + math.dist(xyz(out[i - 1]), xyz(out[i])))
    total = acc[-1]
    items = []
    for cid, at, label, sid in cps:
        prog = 1 if at == 'end' else 0 if at == 0 else round(acc[starts[at]] / total, 4) if isinstance(at, int) else at
        items.append({'checkpoint_id': cid, 'path_progress': prog, 'stop_on_arrival': True, 'label': label, 'anatomical_id': sid, 'event_ids': [], 'verification_status': 'APPROXIMATE'})
    ck = checked.get(pid)
    st = 'GEOMETRY_CHECKED' if ck and ck.get('ok') else 'APPROXIMATE'
    for i in items:
        i['verification_status'] = st
    d = {'path_id': pid, 'name_ko': name, 'curve_type': 'catmull_rom', 'points': out, 'checkpoints': items, 'default_speed': 0.03, 'verification_status': st,
         'method': '기존 중심선 조립', 'notes': f'{note} 이음매 거리 {gaps} mm(같은 혈관·가지 입구 안의 겹침). 길이 {total * 100:.1f} cm. 내강 검증이 아니라 외부 표면 기준 검사다.'}
    if ck:
        d['geometry_check'] = ck
    return d


ART = [p['path_id'] for p in paths['paths']]
new = [
    compose('cv.fl.av_arch', '대동맥판 → 오름대동맥 → 대동맥활 시작', [('cv.aorta', 0, 6)], [('cp.fl.arch', 'end', '대동맥활', 'cv.aorta')], '대동맥 중심선의 앞부분.'),
    compose('cv.fl.leg_artery', '대동맥활 → 내림·배대동맥 → 오른온엉덩·바깥엉덩·넙다리동맥', [('cv.aorta', 5, 38), ('cv.aorta_to_r_leg', 0, 999)],
            [('cp.fl.abd', 1, '배대동맥 끝', 'cv.aorta'), ('cp.fl.femoral_a', 'end', '넙다리동맥', 'cv.right_femoral_artery')], '대동맥 + 다리 동맥 가지.'),
    compose('cv.fl.arm_artery', '대동맥활 → 팔머리동맥 → 빗장밑·겨드랑·위팔동맥', [('cv.aorta', 5, 6), ('cv.arch_to_r_carotid', 0, 7), ('cv.bca_to_r_arm', 0, 999)],
            [('cp.fl.bca', 1, '팔머리동맥', 'cv.brachiocephalic_artery'), ('cp.fl.brachial_a', 'end', '위팔동맥', 'cv.right_brachial_artery')], '대동맥활 + 오른팔 동맥 가지.'),
    compose('cv.fl.leg_vein', '넙다리정맥 → 엉덩정맥 → 하대정맥 → 우심방', [('cv.r_leg_vein_to_ivc', 0, 999), ('cv.ivc_to_ra', 1, 999)],
            [('cp.fl.femoral_v', 0, '넙다리정맥', 'cv.right_femoral_vein'), ('cp.fl.ivc', 1, '하대정맥', 'cv.inferior_vena_cava'), ('cp.fl.ra_leg', 'end', '우심방', 'cv.right_atrium')], '다리 정맥 + 하대정맥.'),
    compose('cv.fl.arm_vein', '자쪽피부정맥(팔꿈치 부근) → 겨드랑·빗장밑·팔머리정맥 → 상대정맥 → 우심방', [('cv.r_arm_vein_to_svc', 38, 999), ('cv.svc_to_ra', 2, 999)],
            [('cp.fl.basilic_v', 0, '자쪽피부정맥', 'cv.right_basilic_vein'), ('cp.fl.svc', 1, '상대정맥', 'cv.superior_vena_cava'), ('cp.fl.ra_arm', 'end', '우심방', 'cv.right_atrium')], '팔 정맥 + 상대정맥.'),
]
fp = {**paths, 'scene_id': 'anatomy_cardiovascular', 'description': 'STEP 07 대표 콘텐츠 경로: 기존 심장 경로 + 팔다리 혈관 조립', 'generator': 'tools/content/make_flagship.py', 'paths': paths['paths'] + new}
jd(os.path.join(CV, 'paths-flagship.json'), fp)

# ---------------------------------------------------------------- 장면·구조
RIG, REG = 'bp3d-cv-heart-v2-valves-rig', 'bp3d-cv-heart-v2-regions'
scene = jl(os.path.join(CV, 'scene.json'))
scene['description'] += ' (STEP 07: 심실 벽·판막 리깅·팔다리 혈관을 더한 학습 장면)'
scene['object_mapping'] = 'content/anatomy/cardiovascular/structures-flagship.json'
scene['motion'] = {**scene['motion'], 'paths': 'content/anatomy/cardiovascular/paths-flagship.json'}
for a in scene['assets']:
    if a['asset_id'] == 'bp3d-cv-systemic-vessels':
        a['load'] = 'initial'
scene['assets'] += [{'asset_id': REG, 'url': 'assets/anatomy/cardiovascular/heart-v2-ventricle-regions.glb', 'load': 'initial'},
                    {'asset_id': RIG, 'url': 'assets/anatomy/cardiovascular/heart-v2-valves-rig.glb', 'load': 'initial'}]
for l in scene['layers']:
    if l['id'] in ('arteries_branch', 'veins_branch'):
        l['visible'] = True
scene['generator'] = 'tools/content/make_flagship.py'
jd(os.path.join(CV, 'scene-flagship.json'), scene)

st = jl(os.path.join(CV, 'structures.json'))
by = {s['anatomical_id']: s for s in st['structures']}
LEAF = {'tricuspid': ['heart_leaflet_tv_anterior', 'heart_leaflet_tv_posterior', 'heart_leaflet_tv_septal'], 'mitral': ['heart_leaflet_mv_anterior', 'heart_leaflet_mv_posterior'],
        'pulmonary': ['heart_cusp_pv_left_anterior', 'heart_cusp_pv_posterior', 'heart_cusp_pv_right_anterior'], 'aortic': ['heart_cusp_av_anterior', 'heart_cusp_av_left_posterior', 'heart_cusp_av_right_posterior']}
PAP = ['heart_papillary_lv_FJ2418', 'heart_papillary_lv_FJ2429', 'heart_papillary_rv_FJ2419', 'heart_papillary_rv_FJ2430', 'heart_papillary_rv_FJ2437']
o = lambda a, n: {'asset_id': a, 'node': n}
NOTE = 'STEP 07 학습 장면: heart-v2 자산(BodyParts3D 파생). 판막 개폐·심실 벽 움직임은 교육용 근사다.'


def setobj(sid, objs, **kw):
    s = by[sid]
    s['objects'] = objs
    s['asset_ids'] = sorted({x['asset_id'] for x in objs})
    s.update(kw)


old_valves = [f'heart_valve_{v}' for v in LEAF]
for v, nodes in LEAF.items():
    setobj(f'cv.valve.{v}', [o(RIG, n) for n in nodes], notes=NOTE)
setobj('cv.valves', [o(RIG, n) for ns in LEAF.values() for n in ns], notes=NOTE)
setobj('cv.papillary_muscles', [o(RIG, n) for n in PAP], notes=NOTE)
by['cv.valves']['anatomical_group'] = 'valves'
WALL = {'cv.right_ventricle.wall': ('우심실 벽(자유벽)', 'Right ventricular free wall', 'heart_wall_rv_free', 'cv.right_ventricle'), 'cv.left_ventricle.wall': ('좌심실 벽(자유벽)', 'Left ventricular free wall', 'heart_wall_lv_free', 'cv.left_ventricle')}
for sid, (ko, en, node, parent) in WALL.items():
    s = copy.deepcopy(by['cv.right_atrium.wall'])
    s.update({'anatomical_id': sid, 'name_ko': ko, 'name_en': en, 'aliases': [], 'fma_id': None, 'anatomical_group': 'heart', 'parent_id': parent, 'children': [], 'objects': [o(REG, node)], 'asset_ids': [REG], 'element_file_ids': ['FJ2428'], 'triangle_count': 0,
              'verification_status': 'GEOMETRY_DERIVED 영역 분할 (FJ2428), 의학적 검토 전', 'notes': NOTE})
    st['structures'].append(s)
    by[sid] = s
    by[parent]['children'].append(sid)
    by[parent]['objects'].append(o(REG, node))
    by[parent]['asset_ids'] = sorted(set(by[parent]['asset_ids']) | {REG})
setobj('cv.interventricular_septum', [o(REG, 'heart_wall_septum')], model_status='AVAILABLE', selectable=True, source=by['cv.heart']['source'], license='CC-BY-4.0', verification_status='GEOMETRY_DERIVED 영역 분할 (FJ2428), 의학적 검토 전', notes=NOTE + ' 심실 벽 한 덩어리를 기하로 나눈 영역이다.')
h = by['cv.heart']
h['objects'] = [x for x in h['objects'] if x['node'] not in old_valves + ['heart_papillary_muscles']] + [o(RIG, n) for ns in LEAF.values() for n in ns] + [o(RIG, n) for n in PAP] + [o(REG, n) for n in ('heart_wall_rv_free', 'heart_wall_lv_free', 'heart_wall_septum')]
h['asset_ids'] = sorted({x['asset_id'] for x in h['objects']})
# 움직이지 않는 예전 판막·유두근은 장면에 남지만 보이지 않게 한다(같은 자리에 두 번 그리지 않음)
hid = copy.deepcopy(by['cv.papillary_muscles'])
hid.update({'anatomical_id': 'cv.legacy_static_valves', 'name_ko': '이전 정적 판막(숨김)', 'name_en': 'legacy static valves (hidden)', 'aliases': [], 'parent_id': None, 'children': [], 'selectable': False, 'default_hidden': True,
            'objects': [o('bp3d-cv-heart', n) for n in old_valves + ['heart_papillary_muscles']], 'asset_ids': ['bp3d-cv-heart'], 'notes': '학습 장면에서만 숨긴다.'})
st['structures'].append(hid)
jd(os.path.join(CV, 'structures-flagship.json'), {**st, 'generator': 'tools/content/make_flagship.py'})

# ---------------------------------------------------------------- 애니메이션(판막·심실 벽)
hv = jl(P('content', 'animations', 'heart-v2-valves.json'))
anims = [a for a in hv['animations'] if a['animation_type'] == 'morph']
structs = [s for s in hv['structures'] if s['structure_id'].startswith('valve.')]
for w in ('lv_free', 'rv_free', 'septum'):
    structs.append({'structure_id': f'wall.{w}', 'name_ko': {'lv_free': '좌심실 벽', 'rv_free': '우심실 벽', 'septum': '심실사이막'}[w], 'kind': 'wall', 'states': ['RELAXED', 'CONTRACTED'], 'initial': 'RELAXED',
                    'transitions': {'RELAXED->CONTRACTED': {'animation': f'hv2.{w}.contract'}, 'CONTRACTED->RELAXED': {'animation': f'hv2.{w}.relax'}}, 'indicators': [], 'verification_status': 'EDUCATIONAL_APPROXIMATION'})
V = lambda av, sl: {'valve.tricuspid': av, 'valve.mitral': av, 'valve.pulmonary': sl, 'valve.aortic': sl}
WL = lambda s: {'wall.lv_free': s, 'wall.rv_free': s, 'wall.septum': s}
FILL = {**V('OPEN', 'CLOSED'), **WL('RELAXED')}
EJECT = {**V('CLOSED', 'OPEN'), **WL('CONTRACTED')}
REST = {**V('CLOSED', 'CLOSED'), **WL('RELAXED')}
tl = [
    {'timeline_id': 'fl.fill', 'blocking': True, 'name_ko': '심실 충만: 방실판막이 열린다', 'steps': [{'type': 'state', 'set': {**V('CLOSED', 'CLOSED'), **WL('RELAXED')}, 'wait': True}, {'type': 'state', 'set': FILL, 'wait': True}]},
    {'timeline_id': 'fl.eject', 'blocking': True, 'name_ko': '등용적 수축 → 박출: 방실판막이 닫힌 뒤 반달판막이 열린다', 'steps': [{'type': 'state', 'set': V('CLOSED', 'CLOSED'), 'wait': True}, {'type': 'state', 'set': WL('CONTRACTED'), 'wait': True}, {'type': 'state', 'set': EJECT, 'wait': True}]},
    {'timeline_id': 'fl.relax', 'blocking': True, 'name_ko': '등용적 이완: 반달판막이 닫힌다', 'steps': [{'type': 'state', 'set': V('CLOSED', 'CLOSED'), 'wait': True}, {'type': 'state', 'set': WL('RELAXED'), 'wait': True}]},
]
jd(P('content', 'animations', 'heart-flagship.json'), {'version': 1, 'scene_id': 'anatomy_cardiovascular', 'verification_status': 'EDUCATIONAL_APPROXIMATION', 'description': '실제 좌표의 판막 리깅(경첩 회전 근사)·심실 벽 영역(수축 근사). 시간은 교육용 값이며 실제 심장주기 시간이 아니다.',
                                                        'units': {'time': 'ms'}, 'groups': [], 'animations': anims, 'structures': structs, 'timelines': tl, 'generator': 'tools/content/make_flagship.py'})

# ---------------------------------------------------------------- 미세 장면
mic = jl(P('content', 'micro', 'capillary-scenes.json'))
pul, sysm = copy.deepcopy(mic['scenes'][0]), copy.deepcopy(mic['scenes'][1])
CELLS = 'assets/anatomy/micro/cells/'
pul['title_ko'] = '폐포와 폐 모세혈관 (개념 모델)'
pul['models'] = [{'url': CELLS + 'cell.type2_pneumocyte.glb', 'position': [-0.42, -0.8, 0.38], 'size': 0.3, 'rotation': [0, 0, 0]}]
pul['labels'] = [{**l, 'guide_only': l.get('kind') not in ('o2', 'co2')} for l in pul['labels']] + [{'text': '제2형 폐포세포(표면활성물질)', 'position': [-0.42, -1.02, 0.4], 'kind': 'struct', 'guide_only': True}]
for g in pul['gases']:
    g['count'] = 16
# 호흡막: STEP 05-C 기능 단위 모형을 그대로 쓴다
mem = {'scene_id': 'micro.membrane', 'level': 'FUNCTIONAL_UNIT', 'mode': 'membrane', 'title_ko': '호흡막 (개념 모형)', 'verification_status': 'CONCEPTUAL', 'origin': [80, 0, 0], 'backdrop_radius': 7, 'background': '#182230',
       'unit_note': '모형 두께·배열은 교육용이다(05-C 호흡막 모형).', 'magnification_note': '적혈구는 벽 두께와 견주어 실제보다 훨씬 작게 그렸다. 기체 알갱이 수·크기·속도는 실제가 아니다.',
       'notes': '허파 안의 실제 위치에 맞춰 놓은 장면이 아니다. 위쪽이 폐포 공기, 아래쪽이 혈액이다. 적혈구는 혈액 공간을 벗어나지 않는다.',
       'actor_display_size': 0.42, 'follow': {'distance': 2.2, 'height': 0.4, 'side': 0, 'smooth': 4}, 'view_direction': [0.28, 0.12, 1],
       'capillary': {'radius': 0.05, 'hidden': True, 'points': [[-1.35, -0.46, 0.1], [-0.6, -0.46, 0.1], [0, -0.46, 0.1], [0.6, -0.46, 0.1], [1.35, -0.46, 0.1]]},
       'models': [{'url': 'assets/anatomy/micro/functional-units/fu.respiratory_membrane.glb', 'position': [0, 0, 0], 'scale': 1, 'hide': 'rbc', 'opacity': {'alveolar_air': 0.14, 'capillary_lumen': 0.2}}],
       'structures': [], 'gases': [
           {'id': 'o2', 'label': 'O₂', 'color': '#4fc3f7', 'count': 22, 'size': 0.035, 'speed': 0.22, 'from': [[-1.1, 0.62, 0.15], [1.1, 0.62, 0.15]], 'to': [[-1.1, -0.38, 0.12], [1.1, -0.38, 0.12]], 'direction_ko': '폐포 → 혈액', 'to_actor': True},
           {'id': 'co2', 'label': 'CO₂', 'color': '#ffb74d', 'count': 14, 'size': 0.035, 'speed': 0.22, 'from': [[-1.0, -0.6, -0.2], [1.2, -0.6, -0.2]], 'to': [[-1.0, 0.6, -0.2], [1.2, 0.6, -0.2]], 'direction_ko': '혈액 → 폐포'}],
       'labels': [{'text': '폐포 공기', 'position': [-1.5, 0.45, 0.9], 'kind': 'struct', 'guide_only': True}, {'text': '표면활성물질 · 제1형 폐포세포 · 바닥막 · 모세혈관 내피', 'position': [0.2, 0.06, 1.02], 'kind': 'struct', 'guide_only': True},
                  {'text': '혈액(모세혈관 속)', 'position': [-1.5, -0.7, 0.9], 'kind': 'struct', 'guide_only': True}, {'text': 'O₂ 들어옴', 'position': [1.45, 0.25, 0.3], 'kind': 'o2'}, {'text': 'CO₂ 나감', 'position': [1.45, -0.25, -0.2], 'kind': 'co2'}],
       'path': {'path_id': 'micro.mem', 'name_ko': '호흡막 옆 혈액 공간 (개념)', 'default_speed': 0.5, 'checkpoints': [
           {'checkpoint_id': 'cp.mem_in', 'path_progress': 0.0, 'stop_on_arrival': False, 'label': '들어옴', 'anatomical_id': None}, {'checkpoint_id': 'cp.mem_exchange', 'path_progress': 0.5, 'stop_on_arrival': True, 'label': '교환', 'anatomical_id': None},
           {'checkpoint_id': 'cp.mem_out', 'path_progress': 1.0, 'stop_on_arrival': True, 'label': '나감', 'anatomical_id': None}]}}
# 조직 미세순환: 세동맥(굵음) → 모세혈관 → 세정맥
P3 = [[-2.1, 0.1, 0], [-1.6, 0.08, 0], [-1.2, 0.02, 0], [-0.8, 0.0, 0], [-0.3, 0.04, 0], [0.3, -0.03, 0], [0.8, 0.0, 0], [1.2, -0.02, 0], [1.6, -0.06, 0], [2.1, -0.1, 0]]
sysm['title_ko'] = '조직 미세순환: 세동맥 · 모세혈관 · 세정맥 (개념 모델)'
sysm['capillary'] = {'radius': 0.05, 'color': '#d65a5a', 'points': P3, 'radii': [0.16, 0.15, 0.1, 0.055, 0.05, 0.05, 0.055, 0.09, 0.14, 0.16], 'endothelium': True, 'muscle_to': 0.17}
for g in sysm['gases']:
    g['count'] = 14
sysm['gases'].append({'id': 'glucose', 'label': '포도당', 'color': '#b7e08a', 'count': 8, 'size': 0.018, 'speed': 0.2, 'from': [[-0.5, 0.02, -0.03], [0.5, 0.02, -0.03]], 'to': [[-0.5, 0.26, -0.05], [0.5, 0.3, -0.05]], 'direction_ko': '혈액 → 조직'})
sysm['notes'] = '특정 장기의 조직이 아니라 온몸 조직의 미세순환을 단순화한 개념 형태다. 굵기 비율·세포 배열은 교육용이다. 적혈구는 혈관 벽을 지나가지 않는다.'
sysm['labels'] = [{'text': '조직세포', 'position': [0, 0.56, 0], 'kind': 'struct', 'guide_only': True}, {'text': '세동맥', 'position': [-1.75, 0.34, 0], 'kind': 'struct', 'guide_only': True}, {'text': '모세혈관', 'position': [0, -0.14, 0.05], 'kind': 'struct', 'guide_only': True},
                  {'text': '세정맥', 'position': [1.75, 0.18, 0], 'kind': 'struct', 'guide_only': True}, {'text': '조직액(세포 사이)', 'position': [0.55, 0.16, 0.2], 'kind': 'struct', 'guide_only': True},
                  {'text': 'O₂·포도당 → 조직', 'position': [1.0, 0.36, 0.03], 'kind': 'o2'}, {'text': 'CO₂ → 혈액', 'position': [1.0, -0.22, 0.03], 'kind': 'co2'}]
c = sysm['path']['checkpoints'][0]
sysm['path']['checkpoints'] = [{**c, 'checkpoint_id': 'cp.scap_in', 'path_progress': 0.0}, {**c, 'checkpoint_id': 'cp.arteriole', 'path_progress': 0.16, 'stop_on_arrival': True, 'label': '세동맥'},
                               {**c, 'checkpoint_id': 'cp.scap_exchange', 'path_progress': 0.5, 'stop_on_arrival': True, 'label': '모세혈관'}, {**c, 'checkpoint_id': 'cp.venule', 'path_progress': 0.86, 'stop_on_arrival': True, 'label': '세정맥'},
                               {**c, 'checkpoint_id': 'cp.scap_out', 'path_progress': 1.0, 'stop_on_arrival': True, 'label': '나감'}]
jd(P('content', 'micro', 'flagship-scenes.json'), {'version': 1, 'description': 'STEP 07 대표 콘텐츠 미세 장면(CONCEPTUAL). capillary-scenes.json을 바탕으로 호흡막 모형과 세동맥·세정맥을 더했다.', 'generator': 'tools/content/make_flagship.py', 'scenes': [pul, mem, sysm]})

# ---------------------------------------------------------------- 문제
AT = lambda p: f'R.AT p{p}'
HA = lambda p: f'R.HA6 p{p}'


def ch(*rows, multi=False, kind='choice'):
    return {'input': 'multi' if multi else 'choice', 'kind': kind, 'choices': [{'text': t, 'correct': bool(c), 'why': w} for t, c, w in rows]}


def order(items, why, kind='order'):
    return {'input': 'order', 'kind': kind, 'items': items, 'why': why}


def ans(q):
    return ' | '.join(x['text'] for x in q['choices'] if x['correct']) if q['input'] in ('choice', 'multi') else ' > '.join(q['items'])


def var(prompt, q=None, answers=None, exp='', hint='', refs=None):
    d = {'prompt': prompt, 'reason_prompt': prompt, 'accepted_answers': [ans(q)] if q else answers, 'hint': hint}
    if q:
        d['question'] = q
    if exp:
        d['explanation'] = exp
    if refs:
        d['lecture_check'] = {'status': 'MATCH', 'refs': refs, 'unconfirmed': [], 'date': DATE}
    return d


OXY = lambda s: [{'type': 'set_variable', 'var': 'oxygenation', 'value': s}, {'type': 'scene', 'command': {'action': 'actor_set_state', 'target': 'rbc_01', 'value': {'oxygenation': s}}, 'mode': 'parallel'}]
CUR = lambda n: [{'type': 'set_variable', 'var': 'current_structure', 'value': n}]
N = []


def node(nid, ko, en, answers, prompt, reason, exp, hint, refs, sid=None, cp=None, st='GEOMETRY_CHECKED', circuit='', events=None, vis=None, q=None, memory=None, reasoning=None, un=None, anchor=None):
    d = {'node_id': nid, 'name_ko': ko, 'name_en': en, 'accepted_answers': answers, 'prompt': prompt, 'reason_prompt': reason, 'explanation': exp, 'hint': hint, 'verification_status': st, 'circuit': circuit,
         'lecture_check': {'status': 'PARTIAL' if un else 'MATCH', 'refs': refs, 'unconfirmed': un or [], 'date': DATE}, 'events': (events or []) + (CUR(ko) if st != 'CONCEPT' else [])}
    if sid:
        d['anatomical_id'] = sid
    if cp:
        d['checkpoint_id'] = cp
    if anchor:
        d['anchor_id'] = anchor
    if vis:
        d['visual_state'] = vis
    if q:
        d['question'] = q
    v = {}
    if memory:
        v['memory'] = memory
    if reasoning:
        v['reasoning'] = reasoning
    if v:
        d['variants'] = v
    N.append(d)


R, PU, LH, SY, VR = 'right_heart', 'pulmonary', 'left_heart', 'systemic', 'venous'
node('n.venous_return', '정맥 환류', 'venous return', ['정맥 환류', '정맥 귀환', 'venous return'], '온몸을 돈 혈액이 정맥을 따라 심장으로 돌아오는 것을 무엇이라 할까요?', '심실이 이완된 동안 채워질 혈액은 어떤 흐름으로 마련될까요?',
     '정맥 환류는 온몸의 정맥혈이 대정맥을 거쳐 우심방으로 돌아오는 흐름입니다. 실제 몸에서는 상대정맥과 하대정맥으로 동시에 들어옵니다. 여기서는 하나를 골라 따라갑니다.', '정맥이 되돌아온다', ['R.P9 p36', AT(186)], st='CONCEPT', circuit=VR, vis=REST)
node('n.svc', '상대정맥', 'superior vena cava', ['상대정맥', '위대정맥', 'superior vena cava', 'SVC'], '머리·목·팔의 정맥혈을 모아 우심방으로 보내는 큰 정맥은?', '위쪽 몸의 혈액이 우심방으로 들어오는 길은?', '상대정맥은 위쪽 몸의 정맥혈을 모아 우심방 위쪽으로 들어갑니다.', '위쪽', [HA(2), HA(5)], 'cv.superior_vena_cava', 'cp.svc', circuit=VR, vis=REST)
node('n.ivc', '하대정맥', 'inferior vena cava', ['하대정맥', '아래대정맥', 'inferior vena cava', 'IVC'], '다리·배·골반의 정맥혈을 모아 우심방으로 보내는 큰 정맥은?', '아래쪽 몸의 혈액이 우심방으로 들어오는 길은?', '하대정맥은 아래쪽 몸의 정맥혈을 모아 우심방 아래쪽으로 들어갑니다.', '아래쪽', [HA(5)], 'cv.inferior_vena_cava', 'cp.ivc', circuit=VR, vis=REST)
node('n.ra', '우심방', 'right atrium', ['우심방', '오른심방', 'right atrium', 'RA'], '대정맥의 혈액을 받아들이는 심장의 방은?', '대정맥으로 돌아온 혈액이 심장에서 가장 먼저 모이는 방은?', '우심방은 상대정맥·하대정맥과 심장정맥굴(관상정맥동)의 혈액을 받아 우심실로 보냅니다.', '오른쪽 + 받는 방', [HA(5), AT(184)], 'cv.right_atrium', 'cp.ra', circuit=R, vis=REST, anchor='a.ra.cavity',
     reasoning=var('[기전] 우심방으로 돌아오는 혈액(정맥 환류)을 늘려 심실을 더 채우는 것을 모두 고르세요.', ch(('뼈대근육이 정맥을 짜 준다', 1, '근육 펌프가 혈액을 심장 쪽으로 밀어 준다.'), ('정맥의 긴장도가 커진다', 1, '정맥에 머물던 혈액이 심장으로 옮겨진다.'), ('총 혈액량이 늘어난다', 1, '돌아올 혈액이 많아진다.'), ('출혈로 혈액량이 줄어든다', 0, '돌아오는 혈액이 줄어 심실이 덜 채워진다.'), multi=True, kind='cause'),
                   exp='돌아오는 혈액이 많을수록 심실이 더 늘어난 상태(전부하)에서 수축합니다. 혈액량·체위·흉곽 안 압력·정맥 긴장도·근육 펌프가 영향을 줍니다. 혈액은 우심방에 모입니다.', hint='심장으로 밀어 주는 것', refs=[AT(186)]))
node('n.tricuspid', '삼첨판', 'tricuspid valve', ['삼첨판', '삼첨판막', '오른방실판막', '우방실판', 'tricuspid valve', 'tricuspid'], '우심방과 우심실 사이에서 역류를 막는 판막은?', '우심실의 혈액이 우심방으로 돌아가지 않게 막는 구조는?', '삼첨판은 첨판이 세 개인 오른쪽 방실판막입니다. 우심방 압력이 우심실보다 높으면 열리고, 우심실 압력이 더 높아지면 닫힙니다. 첨판의 움직임은 경첩 회전으로 나타낸 교육용 근사입니다.', '첨판이 세 개', [HA(3), HA(5), AT(183), AT(185)], 'cv.valve.tricuspid', 'cp.tricuspid', circuit=R, vis=FILL, anchor='a.tv.center',
     reasoning=var('[판막] 심실이 이완해 우심방 압력이 우심실 압력보다 높아지면 삼첨판은?', ch(('열린다', 1, '압력이 높은 심방 쪽에서 낮은 심실 쪽으로 열린다.'), ('닫힌다', 0, '심실 압력이 더 높을 때 닫힌다.'), ('압력과 관계없이 전기 신호로만 움직인다', 0, '판막은 양쪽 압력 차이에 따라 열리고 닫힌다.'), kind='cause'), exp='빠른 심실 충만기: 심방 압력이 상대적으로 높아져 방실판막이 열리고 혈액이 심실로 흘러듭니다.', hint='압력이 높은 쪽 → 낮은 쪽', refs=[AT(185)]))
node('n.rv', '우심실', 'right ventricle', ['우심실', '오른심실', 'right ventricle', 'RV'], '혈액을 폐동맥으로 내보내는 심장의 방은?', '삼첨판을 지난 혈액이 모여 폐로 보내질 준비를 하는 방은?', '우심실은 수축해 혈액을 폐동맥으로 보냅니다. 심실 벽(자유벽)과 심실사이막은 원본 모델을 기하로 나눈 영역이며 수축 모양은 교육용 근사입니다.', '오른쪽 + 내보내는 방', [HA(5), AT(74)], 'cv.right_ventricle', 'cp.rv', circuit=R, vis=FILL, anchor='a.rv.cavity', events=[{'type': 'set_variable', 'var': 'current_circulation', 'value': 'pulmonary'}],
     reasoning=var('[판막] 우심실이 수축을 시작하면 삼첨판이 닫히는 까닭은?', ch(('우심실 압력이 우심방 압력보다 높아지기 때문', 1, '압력이 뒤집혀 첨판이 밀려 닫힌다.'), ('유두근이 판막을 잡아당겨 닫기 때문', 0, '유두근과 힘줄끈은 첨판이 심방 쪽으로 뒤집히지 않게 잡아 준다.'), ('우심방이 동시에 수축하기 때문', 0, '심방수축은 심실 수축 앞에 일어난다.'), kind='cause'), exp='심실 압력이 심방보다 높은 동안 방실판막은 닫혀 있습니다. 힘줄끈과 유두근은 첨판이 뒤집히지 않게 붙잡습니다.', hint='압력', refs=[AT(185), AT(183)]))
node('n.pulm_valve', '폐동맥판', 'pulmonary valve', ['폐동맥판', '허파동맥판막', '폐동맥판막', 'pulmonary valve', 'pulmonic valve', '폐동맥반달판막', '허파동맥반달판막'], '우심실과 폐동맥 사이의 반달판은?', '우심실이 이완할 때 폐동맥의 혈액이 되돌아오지 않게 막는 구조는?', '폐동맥판은 반달 모양 첨판으로 된 판막입니다. 수축기에 열리고, 이완기에 닫혀 역류를 막습니다. 방실판막과 달리 힘줄끈이 없습니다.', '반달 모양', [HA(3), HA(5), AT(183)], 'cv.valve.pulmonary', 'cp.pulmonary_valve', circuit=R, vis=EJECT, un=['힘줄끈 유무 비교는 그림 라벨과 일반 해부학'],
     reasoning=var('[판막] 심실 수축기에 폐동맥판과 삼첨판의 상태를 바르게 짝지은 것은?', ch(('폐동맥판 열림 · 삼첨판 닫힘', 1, '혈액이 앞으로만 나가도록 짝을 이룬다.'), ('폐동맥판 닫힘 · 삼첨판 열림', 0, '이완기(심실 충만) 상태다.'), ('둘 다 열림', 0, '둘 다 열리면 혈액이 심방으로도 되돌아간다.'), kind='result'), exp='수축기에는 반달판막이 열리고 방실판막은 닫혀 있습니다.', hint='앞쪽 문만 열린다', refs=[AT(183), AT(185)]))
node('n.pt', '폐동맥줄기', 'pulmonary trunk', ['폐동맥줄기', '폐동맥', '폐동맥간', '허파동맥', 'pulmonary trunk', 'pulmonary artery', '허파동맥줄기'], '폐동맥판을 지나 산소가 적은 혈액이 처음 들어가는 큰 동맥은?', '우심실에서 나온 혈액이 다음으로 이동하는 주요 혈관은?', '폐동맥줄기는 우심실에서 나와 좌우 폐동맥으로 갈라집니다. 동맥과 정맥은 산소량이 아니라 흐름 방향(심장에서 나감/들어옴)으로 나뉩니다.', '폐로 가는 동맥의 줄기', [AT(74), HA(24)], 'cv.pulmonary_trunk', 'cp.pt', circuit=PU, vis=REST,
     reasoning=var('[개념] 폐동맥에는 산소가 적은 혈액이 흐르는데도 동맥이라 부르는 까닭은?', ch(('심장에서 나가는 혈관이기 때문', 1, '동맥과 정맥은 흐름 방향으로 나눈다.'), ('산소가 많기 때문', 0, '폐동맥의 혈액은 산소가 적다.'), ('벽이 얇기 때문', 0, '벽 두께로 이름을 정하지 않는다.'), kind='rationale'), exp='동맥은 산소가 풍부한 혈액을 운반하지만 폐동맥은 예외입니다. 이름은 흐름 방향을 따릅니다.', hint='방향', refs=[HA(24)]))
node('n.rpa', '오른폐동맥', 'right pulmonary artery', ['오른폐동맥', '우폐동맥', '오른허파동맥', '오른쪽 폐동맥', 'right pulmonary artery'], '폐동맥줄기에서 갈라져 오른쪽 허파로 들어가는 혈관은?', '폐동맥줄기는 둘로 갈라집니다. 오른쪽 허파로 가는 쪽은?', '폐동맥줄기는 왼쪽과 오른쪽으로 갈라집니다. 실제로는 양쪽으로 함께 흐르며, 3D에서는 오른쪽 중심선을 따라갑니다. 혈액은 기관지 안으로 들어가지 않습니다.', '오른쪽', [AT(74)], 'cv.right_pulmonary_artery', 'cp.lung_in', circuit=PU, vis=REST,
     reasoning=var('[상태 예측] 지금 이 혈관 속 혈액의 산소 상태는 폐정맥과 비교해 어떨까요? (많다/적다)', answers=['적다', '산소가 적다', '낮다', '부족하다', '적음', 'low', 'less'], exp='아직 폐포를 지나지 않아 산소가 적습니다. 색은 교육용 구분이며, 산소가 적은 혈액은 파란색이 아니라 어두운 붉은색입니다.', hint='폐포를 지나기 전', refs=[AT(74)]))
node('n.pulm_cap', '폐 모세혈관', 'pulmonary capillaries', ['폐 모세혈관', '폐포 모세혈관', '허파 모세혈관', 'pulmonary capillaries', 'pulmonary capillary'], '폐포를 둘러싸고 가스 교환이 일어나는 가는 혈관은?', '혈액과 폐포 공기가 가장 가까이 만나는 혈관은?', '폐 모세혈관은 폐포를 그물처럼 둘러쌉니다. 이 장면은 실제 허파 위치에 맞춘 것이 아니라 확대한 개념 장면입니다.', '폐포를 둘러싼 가는 혈관', [AT(74), 'R.F2 p28'], 'cv.right_lung', 'cp.pcap_exchange', 'CONCEPTUAL', PU, vis=REST,
     reasoning=var('[기전] 기체 교환 동안 적혈구는 어디에 있을까요?', ch(('모세혈관 안에 머물고 기체만 호흡막을 지난다', 1, '산소와 이산화탄소만 확산으로 오간다.'), ('호흡막을 지나 폐포 공기로 나간다', 0, '적혈구는 정상 호흡막을 지나지 않는다.'), ('기관지를 지나 나간다', 0, '혈액은 공기 길로 들어가지 않는다.'), kind='result'), exp='적혈구는 혈관 안에 머물고 기체가 확산합니다.', hint='움직이는 것은 기체', refs=[AT(74), 'R.F2 p28']))
node('n.gas', '확산', 'diffusion', ['확산', '단순확산', 'diffusion'], '산소와 이산화탄소가 분압이 높은 곳에서 낮은 곳으로 이동하는 방식은?', '호흡막에서 기체가 이동하는 원리는?', '폐포 공기의 산소분압(약 100 mmHg)이 혈액(약 40 mmHg)보다 높아 산소는 혈액으로 들어오고, 이산화탄소는 혈액 쪽이 높아 폐포로 나갑니다. 들어온 산소는 대부분(97–98%) 적혈구의 혈색소와 결합합니다. 알갱이 수·속도는 실제가 아닙니다.', '높은 곳 → 낮은 곳', ['R.F2 p28', 'R.F2 p29', AT(74), AT(75)], None, 'cp.mem_exchange', 'CONCEPTUAL', PU, vis=REST, events=OXY('oxygenated'),
     memory=var('호흡막의 층을 폐포 공기 쪽에서 혈액 쪽 순서로 누르세요.', order(['제1형 폐포세포', '바닥막', '모세혈관 내피'], ['폐포 벽을 이루는 납작한 세포다.', '두 세포층 사이의 얇은 막이다.', '혈액과 맞닿는 세포층이다.']), hint='공기 쪽부터', exp='산소는 이 얇은 층을 확산으로 지나 혈액에 들어옵니다.', refs=['R.F2 p28']),
     reasoning=var('[기전] 호흡막에서 기체 교환에 영향을 주는 것을 모두 고르세요.', ch(('폐포와 혈액 사이의 분압차', 1, '차이가 클수록 많이 확산한다.'), ('호흡막의 두께', 1, '두꺼워지면 확산이 줄어든다.'), ('호흡막의 표면적', 1, '줄어들면 확산이 줄어든다.'), ('혈액형', 0, '기체 확산과 관계없다.'), multi=True, kind='cause'), exp='분압차, 호흡막의 두께와 표면적, 기체의 확산 속도, 폐포 모세혈관의 혈액량이 영향을 줍니다. 폐포막이 두꺼워지거나 혈류가 막히면 교환이 줄어듭니다.', hint='차이·두께·넓이', refs=['R.F2 p29', AT(75)]))
node('n.pulm_veins', '폐정맥', 'pulmonary veins', ['폐정맥', '허파정맥', 'pulmonary veins', 'pulmonary vein'], '산소가 많은 혈액을 폐에서 좌심방으로 보내는 혈관은?', '폐에서 산소를 받은 혈액이 심장으로 돌아오는 길은?', '폐정맥(4개)은 산소가 많은 혈액을 좌심방으로 보냅니다. 3D에서는 오른위폐정맥의 중심선을 따라갑니다.', '폐에서 들어오는', [AT(74), HA(25)], 'cv.pulmonary_veins', 'cp.pv_lung', circuit=PU, vis=REST,
     reasoning=var('[운반] 혈액에 들어온 산소의 대부분은 무엇에 실려 운반될까요?', answers=['혈색소', '헤모글로빈', '적혈구의 혈색소', '적혈구의 헤모글로빈', 'hemoglobin', 'hb'], exp='산소의 97–98%는 혈색소와 결합해 운반되고 나머지는 녹아서 운반됩니다.', hint='적혈구 속 단백질', refs=['R.F2 p29']))
node('n.la', '좌심방', 'left atrium', ['좌심방', '왼심방', 'left atrium', 'LA'], '폐정맥의 혈액을 받아들이는 심장의 방은?', '폐에서 돌아온 혈액이 심장에서 가장 먼저 모이는 방은?', '좌심방은 폐정맥에서 산소가 많은 혈액을 받아 좌심실로 보냅니다.', '왼쪽 + 받는 방', [AT(74), HA(5)], 'cv.left_atrium', 'cp.la', circuit=LH, vis=REST,
     memory=var('지나온 폐순환을 순서대로 누르세요.', order(['우심실', '폐동맥', '폐 모세혈관', '폐정맥', '좌심방'], ['폐순환의 시작이다.', '산소가 적은 혈액이 나간다.', '기체를 교환한다.', '산소가 많은 혈액이 돌아온다.', '폐순환의 끝이다.']), hint='우심실에서 좌심방까지', exp='우심실 → 폐동맥 → 폐 모세혈관 → 폐정맥 → 좌심방이 폐순환입니다.', refs=[AT(74)]),
     reasoning=var('[개념] 폐정맥은 정맥인데 산소가 많은 까닭은?', ch(('폐에서 산소를 받은 뒤 심장으로 들어오는 혈관이기 때문', 1, '정맥은 심장으로 들어오는 혈관이다.'), ('벽이 두껍기 때문', 0, '벽 두께와 산소량은 관계없다.'), ('좌심실에서 나온 혈액이기 때문', 0, '폐정맥은 좌심방으로 들어오는 길이다.'), kind='rationale'), exp='정맥은 산소가 적은 혈액을 나르지만 폐정맥은 예외입니다.', hint='폐를 지난 뒤', refs=[HA(25)]))
node('n.mitral', '승모판', 'mitral valve', ['승모판', '승모판막', '이첨판', '왼방실판막', '좌방실판', 'mitral valve', 'bicuspid valve', 'mitral'], '좌심방과 좌심실 사이에서 역류를 막는 판막은?', '좌심실의 혈액이 좌심방으로 돌아가지 않게 막는 구조는?', '승모판(이첨판)은 왼쪽 방실판막입니다. 좌심실이 수축할 때 닫히며, 이 소리가 제1심음의 주된 성분입니다.', '첨판이 두 개', [HA(3), HA(5), HA(17), AT(183)], 'cv.valve.mitral', 'cp.mitral', circuit=LH, vis=FILL,
     reasoning=var('[임상] 승모판이 좁아지면(협착) 잡음은 주로 언제 들릴까요?', ch(('심실이 이완해 심방의 혈액이 들어올 때(이완기)', 1, '좁아진 방실판막을 지나는 흐름이 방해받는다.'), ('심실이 수축할 때(수축기)', 0, '수축기 잡음은 반달판막 협착이나 방실판막 기능부전에서 들린다.'), ('심장주기와 관계없이 계속', 0, '판막 이상에 따라 들리는 때가 다르다.'), kind='result'), exp='방실판막 협착은 이완기 잡음, 반달판막 협착은 수축기 잡음을 일으킵니다.', hint='승모판이 열려 있을 때', refs=['R.HK p216']))
node('n.lv', '좌심실', 'left ventricle', ['좌심실', '왼심실', 'left ventricle', 'LV'], '혈액을 대동맥으로 내보내 온몸으로 보내는 심장의 방은?', '온몸의 저항을 이기고 혈액을 내보내야 하는 방은?', '좌심실은 온몸으로 혈액을 보냅니다. 심실 수축기에 대동맥으로 혈액이 나갑니다.', '왼쪽 + 내보내는 방', [AT(185), AT(186), HA(12)], 'cv.left_ventricle', 'cp.lv', circuit=LH, vis=FILL, events=[{'type': 'set_variable', 'var': 'current_circulation', 'value': 'systemic'}],
     reasoning=var('[변수 예측] 말초혈관저항이 커져 후부하가 지나치게 높아지면 일회박출량은? (증가/감소)', answers=['감소', '감소한다', '줄어든다', '낮아진다', '감소함', 'decrease'], exp='후부하는 좌심실이 혈액을 내보낼 때 이겨야 하는 긴장입니다. 지나치게 높으면 심실을 쉽게 비우지 못해 박출량이 줄어듭니다.', hint='내보내기 힘들다', refs=[AT(186)]))
node('n.aortic_valve', '대동맥판', 'aortic valve', ['대동맥판', '대동맥판막', 'aortic valve', '대동맥반달판막'], '좌심실과 대동맥 사이의 반달판은?', '좌심실이 이완할 때 대동맥의 혈액이 되돌아오지 않게 막는 구조는?', '대동맥판은 수축기에 열리고 이완기에 닫힙니다. 대동맥판이 닫히는 소리가 제2심음의 주된 성분입니다.', '대동맥 입구', [HA(3), HA(5), HA(17), AT(183)], 'cv.valve.aortic', 'cp.aortic_valve', circuit=LH, vis=EJECT,
     memory=var('지나온 심장판막을 혈액이 지난 순서대로 누르세요.', order(['삼첨판', '폐동맥판', '승모판', '대동맥판'], ['우심방 → 우심실', '우심실 → 폐동맥', '좌심방 → 좌심실', '좌심실 → 대동맥']), hint='오른심장부터', exp='삼첨판 → 폐동맥판 → 승모판 → 대동맥판 순서입니다.', refs=[AT(183)]),
     reasoning=var('[판막] 심실이 이완을 시작해 반달판막이 닫히는 까닭으로 알맞은 것은?', ch(('좌심실 압력이 대동맥 압력보다 낮아져 혈액이 되돌아오려 하기 때문', 1, '되돌아오려는 혈액이 반달 모양 첨판을 닫는다.'), ('좌심방이 수축하기 때문', 0, '심방수축은 이완기 끝에 일어난다.'), ('승모판이 먼저 열리기 때문', 0, '승모판은 반달판막이 닫힌 뒤 열린다.'), kind='cause'), exp='이완기 초기에 반달판막이 닫히고(제2심음), 아직 심실 압력이 심방보다 높아 방실판막도 닫혀 있습니다(등용적 이완).', hint='압력이 뒤집힌다', refs=[AT(183), AT(185)]))
node('n.aorta', '대동맥', 'aorta', ['대동맥', '대동맥활', '대동맥궁', 'aorta', 'aortic arch'], '좌심실의 혈액을 온몸으로 보내는 가장 큰 동맥은?', '온몸의 동맥이 갈라져 나오는 가장 큰 혈관은?', '대동맥은 오름대동맥 → 대동맥활 → 내림대동맥으로 이어지며 가지를 냅니다. 여기서 팔 쪽과 다리 쪽 가운데 하나를 골라 따라갑니다.', '가장 큰 동맥', [HA(5), AT(74)], 'cv.aorta', 'cp.fl.arch', circuit=SY, vis=REST, un=['구간 이름은 건강사정 강의 그림 9-1'],
     reasoning=var('[개념] 대동맥에서 나온 한 적혈구는 이번 바퀴에 어떤 길을 지날까요?', ch(('갈라진 가지 가운데 하나로 가서 한 조직의 모세혈관을 지난다', 1, '장기들은 나란히 갈라진 가지로 동시에 혈액을 받는다.'), ('모든 장기를 차례로 지난다', 0, '장기들은 한 줄로 이어져 있지 않다.'), ('동맥에서 바로 정맥으로 간다', 0, '세동맥과 모세혈관을 지난다.'), kind='result'), exp='체순환은 여러 가지로 나뉘어 나란히 흐릅니다.', hint='갈라진다', refs=[HA(23), HA(26)]))
node('n.desc_aorta', '내림대동맥', 'descending aorta', ['내림대동맥', '하행대동맥', '배대동맥', '복대동맥', 'descending aorta', 'abdominal aorta'], '[다리 쪽] 대동맥활 다음에 가슴과 배를 따라 내려가는 대동맥 부분은?', '[다리 쪽] 다리로 가려면 대동맥의 어느 부분을 따라 내려갈까요?', '내림대동맥은 가슴과 배를 지나 아래 끝에서 좌우 엉덩동맥으로 갈라집니다. 도중에 여러 장기로 가지를 냅니다.', '아래로 내려가는', [HA(5)], 'cv.aorta', 'cp.fl.abd', circuit=SY, vis=REST, un=['배대동맥 끝의 갈림은 원본 모델의 연결로 확인'])
node('n.leg_artery', '넙다리동맥', 'femoral artery', ['넙다리동맥', '대퇴동맥', 'femoral artery'], '[다리 쪽] 엉덩동맥에서 이어져 넙다리를 지나는 동맥은?', '[다리 쪽] 엉덩동맥을 지난 혈액이 넙다리에서 들어가는 혈관은?', '온엉덩동맥 → 바깥엉덩동맥 → 넙다리동맥으로 이어져 다리에 혈액을 보냅니다.', '넙다리', [HA(24)], 'cv.right_femoral_artery', 'cp.fl.femoral_a', circuit=SY, vis=REST, un=['가지 이름 순서는 원본 모델과 일반 해부학'])
node('n.bca', '팔머리동맥', 'brachiocephalic artery', ['팔머리동맥', '완두동맥', '무명동맥', '팔머리동맥줄기', 'brachiocephalic artery', 'brachiocephalic trunk'], '[팔 쪽] 대동맥활에서 처음 갈라져 오른팔과 머리로 가는 동맥은?', '[팔 쪽] 오른팔로 가려면 대동맥활의 어느 가지로 들어갈까요?', '팔머리동맥은 오른빗장밑동맥과 오른온목동맥으로 갈라집니다. 실제로는 다른 가지에도 동시에 흐릅니다.', '팔 + 머리', [HA(24)], 'cv.brachiocephalic_artery', 'cp.fl.bca', circuit=SY, vis=REST, un=['가지 순서는 원본 모델과 일반 해부학'])
node('n.arm_artery', '위팔동맥', 'brachial artery', ['위팔동맥', '상완동맥', 'brachial artery'], '[팔 쪽] 겨드랑동맥에서 이어져 위팔을 지나는 동맥은? (혈압을 잴 때 청진하는 동맥)', '[팔 쪽] 겨드랑동맥을 지난 혈액이 위팔에서 들어가는 혈관은?', '빗장밑동맥 → 겨드랑동맥 → 위팔동맥으로 이어집니다. 모델의 동맥은 팔꿈치 부근까지입니다.', '위팔', [HA(24)], 'cv.right_brachial_artery', 'cp.fl.brachial_a', circuit=SY, vis=REST, un=['혈압 청진 위치는 활력징후 일반 지식'])
node('n.arteriole', '세동맥', 'arteriole', ['세동맥', '소동맥', 'arteriole', 'arterioles'], '동맥이 가늘어져 모세혈관으로 이어지는, 저항을 조절하는 혈관은?', '혈액이 모세혈관에 들어가기 바로 앞에서 저항을 조절하는 혈관은?', '세동맥은 벽의 민무늬근육을 조이고 풀어 저항과 혈류를 조절합니다. 굵기 비율은 교육용입니다.', '가는 동맥', [HA(23), HA(26), AT(186)], None, 'cp.arteriole', 'CONCEPTUAL', SY, vis=REST,
     reasoning=var('[변수 예측] 온몸의 세동맥이 수축하면 말초혈관저항은? (증가/감소)', answers=['증가', '증가한다', '커진다', '늘어난다', '높아진다', '상승', 'increase'], exp='세동맥의 수축 정도는 말초저항을 결정하는 요인입니다. 저항이 커지면 좌심실의 후부하도 커집니다.', hint='좁아지면', refs=[AT(186)]))
node('n.systemic', '조직 모세혈관', 'systemic capillaries', ['조직 모세혈관', '모세혈관', '체순환 모세혈관', '전신 모세혈관', 'systemic capillaries', 'capillary', 'capillaries'], '혈액과 조직 사이에서 산소·영양물질·노폐물을 교환하는 혈관은?', '혈액과 세포가 물질을 교환하는 곳은?', '모세혈관에서 산소와 영양물질은 조직액을 거쳐 세포로, 이산화탄소 같은 노폐물은 혈액으로 이동합니다. 적혈구는 혈관 안에 머뭅니다. 교환량은 계산하지 않습니다.', '세동맥과 세정맥 사이', [HA(23), HA(26), 'R.F2 p28'], None, 'cp.scap_exchange', 'CONCEPTUAL', SY, vis=REST, events=OXY('deoxygenated'),
     reasoning=var('[방향 예측] 안정 상태의 조직에서 산소와 이산화탄소의 이동 방향은?', ch(('산소는 혈액 → 조직, 이산화탄소는 조직 → 혈액', 1, '세포가 산소를 쓰고 이산화탄소를 만들기 때문에 분압차가 생긴다.'), ('산소는 조직 → 혈액, 이산화탄소는 혈액 → 조직', 0, '폐에서 일어나는 방향과도 다르다.'), ('둘 다 혈액 → 조직', 0, '이산화탄소는 조직에서 만들어져 혈액으로 나온다.'), kind='direction'), exp='기체는 분압이 높은 곳에서 낮은 곳으로 확산합니다. 조직에서는 세포가 이산화탄소를 계속 만듭니다.', hint='세포가 쓰는 것과 만드는 것', refs=['R.F2 p28', 'R.F2 p29']))
node('n.venule', '세정맥', 'venule', ['세정맥', '소정맥', 'venule', 'venules'], '모세혈관을 지난 혈액이 처음 모이는 가는 정맥은?', '산소를 내준 혈액이 모여 정맥으로 이어지는 혈관은?', '모세혈관은 세동맥과 세정맥 사이에 있습니다. 세정맥이 모여 정맥이 됩니다.', '가는 정맥', [HA(23), HA(26)], None, 'cp.venule', 'CONCEPTUAL', VR, vis=REST,
     reasoning=var('[운반] 조직에서 나온 이산화탄소가 가장 많이 운반되는 형태는?', ch(('중탄산이온', 1, '약 60%로 가장 많다.'), ('혈색소와 결합한 카바미노 화합물', 0, '약 30%다.'), ('혈장에 녹은 이산화탄소', 0, '약 10%다.'), kind='choice'), exp='이산화탄소는 중탄산이온(60%), 카바미노 화합물(30%), 녹은 상태(10%)로 운반됩니다.', hint='이온', refs=['R.F2 p29']))
node('n.leg_vein', '넙다리정맥', 'femoral vein', ['넙다리정맥', '대퇴정맥', 'femoral vein'], '[다리 쪽] 다리의 혈액을 모아 올라가는, 넙다리동맥 옆의 정맥은?', '[다리 쪽] 다리 조직을 지난 혈액이 심장 쪽으로 올라가는 혈관은?', '넙다리정맥 → 바깥엉덩정맥 → 온엉덩정맥으로 이어집니다. 정맥의 판막이 거꾸로 흐르는 것을 막습니다.', '넙다리', [HA(25)], 'cv.right_femoral_vein', 'cp.fl.femoral_v', circuit=VR, vis=REST, un=['이름 순서는 원본 모델과 일반 해부학'],
     reasoning=var('[기전] 다리 정맥에서 혈액이 거꾸로 흐르지 않게 하는 구조는?', answers=['판막', '정맥판막', '정맥 판막', '정맥판', 'valve', 'venous valve'], exp='정맥에는 판막이 있어 역류를 막고, 근육 펌프가 혈액을 위로 밀어 줍니다. 이 혈관은 넙다리정맥입니다.', hint='심장에도 있는 것', refs=[HA(25), AT(186)]))
node('n.arm_vein', '자쪽피부정맥', 'basilic vein', ['자쪽피부정맥', '척측피부정맥', '척측정맥', '겨드랑정맥', '액와정맥', 'basilic vein', 'axillary vein'], '[팔 쪽] 팔의 혈액을 모아 겨드랑 쪽으로 올라가는 정맥은? (자뼈 쪽)', '[팔 쪽] 팔 조직을 지난 혈액이 심장 쪽으로 올라가는 혈관은?', '자쪽피부정맥 → 겨드랑정맥 → 빗장밑정맥 → 팔머리정맥으로 이어집니다. 정맥의 판막이 역류를 막습니다.', '자뼈 쪽', [HA(25)], 'cv.right_basilic_vein', 'cp.fl.basilic_v', circuit=VR, vis=REST, un=['이름 순서는 원본 모델과 일반 해부학'],
     reasoning=var('[기전] 팔 정맥에서 혈액이 거꾸로 흐르지 않게 하는 구조는?', answers=['판막', '정맥판막', '정맥 판막', '정맥판', 'valve', 'venous valve'], exp='정맥에는 판막이 있어 역류를 막습니다. 이 혈관은 자쪽피부정맥입니다.', hint='심장에도 있는 것', refs=[HA(25)]))
node('n.ivc_return', '하대정맥', 'inferior vena cava', ['하대정맥', '아래대정맥', 'inferior vena cava', 'IVC'], '다리에서 올라온 혈액이 우심방으로 들어가기 바로 앞의 큰 정맥은?', '좌우 엉덩정맥이 합쳐져 만드는 큰 정맥은?', '좌우 엉덩정맥이 합쳐져 하대정맥이 되고 우심방으로 들어갑니다.', '아래쪽 큰 정맥', [HA(5)], 'cv.inferior_vena_cava', 'cp.fl.ivc', circuit=VR, vis=REST)
node('n.svc_return', '상대정맥', 'superior vena cava', ['상대정맥', '위대정맥', 'superior vena cava', 'SVC'], '팔에서 올라온 혈액이 우심방으로 들어가기 바로 앞의 큰 정맥은?', '좌우 팔머리정맥이 합쳐져 만드는 큰 정맥은?', '좌우 팔머리정맥이 합쳐져 상대정맥이 되고 우심방으로 들어갑니다.', '위쪽 큰 정맥', [HA(5)], 'cv.superior_vena_cava', 'cp.fl.svc', circuit=VR, vis=REST)
node('n.ra_return', '우심방', 'right atrium', ['우심방', '오른심방', 'right atrium', 'RA'], '온몸을 돌아온 혈액이 다시 들어가는 심장의 방은?', '한 바퀴를 마친 혈액이 처음 자리로 돌아온 방은?', '다시 우심방에 도착해 한 바퀴를 마쳤습니다. 폐순환(우심실 → 폐 → 좌심방)과 체순환(좌심실 → 온몸 → 우심방)이 이어져 하나의 순환이 됩니다.', '처음 그 방', [AT(74), HA(5)], 'cv.right_atrium', 'cp.ra', circuit=R, vis=REST, events=[{'type': 'add', 'var': 'completed_cycles', 'value': 1}],
     memory=var('체순환을 순서대로 누르세요.', order(['좌심실', '대동맥', '세동맥', '조직 모세혈관', '세정맥과 정맥', '우심방'], ['체순환의 시작이다.', '가장 큰 동맥이다.', '저항을 조절한다.', '물질을 교환한다.', '혈액이 모여 돌아온다.', '체순환의 끝이다.']), hint='좌심실에서 우심방까지', exp='좌심실 → 대동맥 → 세동맥 → 모세혈관 → 세정맥·정맥 → 대정맥 → 우심방이 체순환입니다.', refs=[HA(23), HA(26), HA(5)]),
     reasoning=var('[임상] 오른쪽 심장의 펌프 기능이 떨어지면(우심부전) 정맥 쪽에서 생길 수 있는 변화를 모두 고르세요.', ch(('목정맥이 팽만한다', 1, '정맥 쪽 압력이 높아진 것을 보여 준다.'), ('간이 커지고 단단해진다', 1, '정맥 순환이 정체해 간이 충혈된다.'), ('폐정맥의 산소가 우심방으로 바로 들어온다', 0, '정상 연결에서는 폐정맥이 좌심방으로 들어간다.'), multi=True, kind='result'), exp='우심방 쪽 압력이 높아지면 목정맥 팽만과 간의 충혈이 나타날 수 있습니다.', hint='심장 앞에서 밀린다', refs=[AT(192), AT(193)]))

ID = {n['node_id']: n for n in N}
E = []


def edge(eid, a, b, path=None, cp=None, dur=1800, pre=None, post=None, jump=False, scale=None, pre_cp=None, cond=None):
    e = {'edge_id': eid, 'source_node': a, 'target_node': b, 'duration': dur}
    if jump:
        e['transition_type'] = 'jump'
    if path:
        e['path_id'] = path
    if cp:
        e['checkpoint_id'] = cp
    if pre:
        e['pre_timeline_id'] = pre
    if post:
        e['timeline_id'] = post
    if scale:
        e['transition_type'] = 'scene'
        e['scale'] = scale
    if pre_cp:
        e['pre_checkpoint_id'] = pre_cp
    if cond:
        e['condition'] = {'visited': cond}
    E.append(e)


ORG = lambda cp: {'level': 'ORGAN', 'scene_id': 'anatomy_cardiovascular', 'checkpoint_id': cp}
edge('e.vr_svc', 'n.venous_return', 'n.svc', jump=True, dur=600)
edge('e.vr_ivc', 'n.venous_return', 'n.ivc', jump=True, dur=600)
edge('e.svc_ra', 'n.svc', 'n.ra', 'cv.svc_to_ra', 'cp.ra', 2500)
edge('e.ivc_ra', 'n.ivc', 'n.ra', 'cv.ivc_to_ra', 'cp.ivc_ra', 3500)
edge('e.ra_tv', 'n.ra', 'n.tricuspid', 'cv.ra_to_rv', dur=1800, pre='fl.fill')
edge('e.tv_rv', 'n.tricuspid', 'n.rv', 'cv.ra_to_rv', dur=1800, pre='fl.fill')
edge('e.rv_pv', 'n.rv', 'n.pulm_valve', 'cv.rv_to_pt', dur=2000, pre='fl.eject')
edge('e.pv_pt', 'n.pulm_valve', 'n.pt', 'cv.rv_to_pt', dur=1600, post='fl.relax')
edge('e.pt_rpa', 'n.pt', 'n.rpa', 'cv.pt_to_lung', 'cp.lung_in', 3000)
edge('e.rpa_cap', 'n.rpa', 'n.pulm_cap', cp='cp.pcap_exchange', dur=2600, scale={'level': 'TISSUE', 'scene_id': 'micro.pulmonary', 'checkpoint_id': 'cp.pcap_in'})
edge('e.cap_gas', 'n.pulm_cap', 'n.gas', cp='cp.mem_exchange', dur=2600, scale={'level': 'FUNCTIONAL_UNIT', 'scene_id': 'micro.membrane', 'checkpoint_id': 'cp.mem_in'})
edge('e.gas_pvn', 'n.gas', 'n.pulm_veins', dur=2000, scale=ORG('cp.pv_lung'), pre_cp='cp.mem_out')
edge('e.pvn_la', 'n.pulm_veins', 'n.la', 'cv.pv_to_la', 'cp.pv_la', 3000)
edge('e.la_mv', 'n.la', 'n.mitral', 'cv.la_to_lv', dur=2300, pre='fl.fill')
edge('e.mv_lv', 'n.mitral', 'n.lv', 'cv.la_to_lv', dur=1600, pre='fl.fill')
edge('e.lv_av', 'n.lv', 'n.aortic_valve', 'cv.lv_to_av', dur=1800, pre='fl.eject')
edge('e.av_ao', 'n.aortic_valve', 'n.aorta', 'cv.fl.av_arch', 'cp.fl.arch', 2400, post='fl.relax')
edge('e.ao_desc', 'n.aorta', 'n.desc_aorta', 'cv.fl.leg_artery', 'cp.fl.abd', 4200)
edge('e.desc_leg', 'n.desc_aorta', 'n.leg_artery', 'cv.fl.leg_artery', 'cp.fl.femoral_a', 4200)
edge('e.ao_bca', 'n.aorta', 'n.bca', 'cv.fl.arm_artery', 'cp.fl.bca', 1500)
edge('e.bca_arm', 'n.bca', 'n.arm_artery', 'cv.fl.arm_artery', 'cp.fl.brachial_a', 4200)
T = {'level': 'TISSUE', 'scene_id': 'micro.systemic', 'checkpoint_id': 'cp.scap_in'}
edge('e.leg_art', 'n.leg_artery', 'n.arteriole', cp='cp.arteriole', dur=1600, scale=T)
edge('e.arm_art', 'n.arm_artery', 'n.arteriole', cp='cp.arteriole', dur=1600, scale=T)
edge('e.art_cap', 'n.arteriole', 'n.systemic', 'micro.scap', 'cp.scap_exchange', 2600)
edge('e.cap_ven', 'n.systemic', 'n.venule', 'micro.scap', 'cp.venule', 2600)
edge('e.ven_leg', 'n.venule', 'n.leg_vein', dur=1800, scale=ORG('cp.fl.femoral_v'), pre_cp='cp.scap_out', cond='n.leg_artery')
edge('e.ven_arm', 'n.venule', 'n.arm_vein', dur=1800, scale=ORG('cp.fl.basilic_v'), pre_cp='cp.scap_out', cond='n.arm_artery')
edge('e.leg_ivc', 'n.leg_vein', 'n.ivc_return', 'cv.fl.leg_vein', 'cp.fl.ivc', 4200)
edge('e.ivc_ra2', 'n.ivc_return', 'n.ra_return', 'cv.fl.leg_vein', 'cp.fl.ra_leg', 3000)
edge('e.arm_svc', 'n.arm_vein', 'n.svc_return', 'cv.fl.arm_vein', 'cp.fl.svc', 4200)
edge('e.svc_ra2', 'n.svc_return', 'n.ra_return', 'cv.fl.arm_vein', 'cp.fl.ra_arm', 2400)

lesson = {
    'version': 2, 'id': 'cv.blood_circulation', 'content_version': '1.0.0', 'title': '혈액순환: 온몸에서 심장, 폐, 다시 온몸으로', 'system': 'cardiovascular',
    'scene': {'type': 'anatomy', 'url': 'content/anatomy/cardiovascular/scene-flagship.json', 'micro': 'content/micro/flagship-scenes.json', 'animations': 'content/animations/heart-flagship.json'},
    'actor_id': 'rbc_01', 'start': 'n.venous_return', 'max_steps': 80, 'options': {'ignore_spaces': True},
    'variables': {'oxygenation': 'deoxygenated', 'current_circulation': 'systemic', 'current_structure': '', 'completed_cycles': 0},
    'initial_visual_state': REST,
    'objectives': ['폐순환과 체순환의 길과 순서를 설명한다.', '네 판막이 압력 차이에 따라 열리고 닫히는 때를 설명한다.', '폐와 조직에서 기체가 이동하는 방향과 까닭을 설명한다.'],
    'subjects': ['해부학', '생리학', '성인간호학', '건강사정'],
    'limits': '기하 검사만 한 경로이며 내강을 의학적으로 검증하지 않았다. 판막·심실 벽 움직임, 미세 장면, 시간·속도·입자 수는 교육용이다. 문제를 기다리는 동안 멈춘 것은 학습을 위한 것이며 실제 심장이 멈춘 것이 아니다.',
    'verification_note': '3D 경로는 BodyParts3D 모델 중심선이며 기하 검사만 했습니다(전문가 검토 전). 판막 개폐와 심실 수축은 교육용 근사, 폐포·호흡막·조직 미세순환은 개념 장면입니다. 산소가 적은 혈액은 파란색이 아니라 어두운 붉은색이며, 파란 혈관은 교육용 구분입니다.',
    'sections': [{'id': R, 'title': '오른심장', 'node': 'n.ra'}, {'id': PU, 'title': '폐순환', 'node': 'n.pt'}, {'id': LH, 'title': '왼심장', 'node': 'n.la'}, {'id': SY, 'title': '체순환', 'node': 'n.aorta'}, {'id': VR, 'title': '정맥 환류', 'node': 'n.venule'}],
    'scenes': [{'title': '삼첨판', 'node': 'n.tricuspid'}, {'title': '폐동맥판', 'node': 'n.pulm_valve'}, {'title': '폐포와 호흡막', 'node': 'n.pulm_cap'}, {'title': '기체 교환', 'node': 'n.gas'}, {'title': '승모판', 'node': 'n.mitral'}, {'title': '대동맥판', 'node': 'n.aortic_valve'}, {'title': '조직 교환', 'node': 'n.systemic'}],
    'hud': {'type': 'states', 'title': '심장주기', 'items': [{'id': 'valve.tricuspid', 'name': '삼첨판'}, {'id': 'valve.pulmonary', 'name': '폐동맥판'}, {'id': 'valve.mitral', 'name': '승모판'}, {'id': 'valve.aortic', 'name': '대동맥판'}],
            'phases': [{'when': FILL, 'name': '심실 충만기', 'text': '심방 압력 > 심실 압력 → 방실판막 열림'}, {'when': EJECT, 'name': '심실 박출기', 'text': '심실 압력 > 동맥 압력 → 반달판막 열림'},
                       {'when': {**V('CLOSED', 'CLOSED'), **WL('CONTRACTED')}, 'name': '등용적 수축', 'text': '심방 < 심실 < 동맥 → 네 판막이 모두 닫힘'}, {'when': REST, 'name': '등용적 이완·대기', 'text': '심방 < 심실 < 동맥 → 네 판막이 모두 닫힘'}],
            'note': '교육용 시간. 좌우 심장은 거의 동시에 움직입니다.'},
    'source': '직접 작성. 자료 별칭과 쪽만 적었다(원문 미전재).', 'lecture_check_note': 'lecture_check: 자료 별칭 + PDF 쪽. 3D 경로 상태(verification_status)와 별개다.',
    'changelog': [{'version': '1.0.0', 'date': DATE, 'changes': ['STEP 07: 판막 리깅·심실 벽, 호흡막, 세동맥·세정맥, 팔·다리 체순환과 정맥 환류 경로, 모드별 문제', '이전 0.2.0은 tests/fixtures/blood-circulation-v02.json']}],
    'nodes': N, 'edges': E, 'complete': {'node': 'n.ra_return'}, 'generator': 'tools/content/make_flagship.py',
}
jd(P('content', 'lessons', 'cardiovascular', 'blood-circulation.json'), lesson)
sys.stdout.reconfigure(encoding='utf-8')
print('노드', len(N), '엣지', len(E), '모드별 문제', sum(len(n.get('variants', {})) for n in N))
for p in new:
    print(p['path_id'], p['verification_status'], p['notes'][:120])
