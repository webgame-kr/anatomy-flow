# 실제 전신 혈압 조절 장면 생성 (STEP 06-C, 개발 도구 — 수업 범위 밖)
# 출력: content/anatomy/regulation/{scene-bp, structures-bp, paths-bp, actors-bp, particles-bp}.json, content/animations/physiology-body.json
# - 새 모델·새 위치를 만들지 않는다. BodyParts3D·Z-Anatomy 모형을 원래 전신 좌표 그대로 쓴다.
# - 구체·원통 장기(physiology-concept.json)를 대신한다. 혈액량처럼 장기가 아닌 값은 공간에 놓지 않고 화면 표시(HUD)로만 보인다.
# - 상세 모형(콩팥소체·부신겉질·네프론·뇌하수체·혈관벽)은 멀리 떨어진 곳에 두고 필요할 때만 보인다(장기 안의 실제 위치가 아니다).
# - 세동맥 굵기 변화만 교육용 관(CONCEPTUAL)이다. 전신 모형에 세동맥이 없다.
# - 신경 신호는 실제 신경 모형 위의 빛으로 보인다. 교감신경의 척수 부분은 모형이 없어 교감신경줄기만 켠다.
# 실행: python tools/content/make_body_scene.py → python tools/content/make_physiology_lessons.py → make_cinema.py
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
jl = lambda *a: json.load(open(P(*a), encoding='utf-8'))
OUT = P('content', 'anatomy', 'regulation')


def jd(path, d):
    json.dump(d, open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)


sys.stdout.reconfigure(encoding='utf-8')
base = jl('content', 'anatomy', 'cardiovascular', 'scene-flagship.json')
cvst = jl('content', 'anatomy', 'cardiovascular', 'structures-flagship.json')
TERMS = jl('content', 'anatomy', 'terminology', 'atlas-terms.json')
CF = set(TERMS['confirmed_statuses'])
atlas = {s['anatomical_id']: s for s in jl('content', 'anatomy', 'atlas', 'structures.json')['structures']}
ascene = {a['asset_id']: a for a in jl('content', 'anatomy', 'atlas', 'scene.json')['assets']}

# 쓸 자산과 구조 (전신 좌표 그대로)
USE = {
    'bp3d-urinary-whole': ['reg.left_kidney', 'reg.right_kidney', 'ana.kidney'],
    'bp3d-endocrine-whole': ['reg.left_adrenal_gland', 'reg.right_adrenal_gland', 'ana.adrenal_gland'],
    'bp3d-digestive-abdomen': ['ana.liver'],
    'za-resp-lung-lobes': ['ana.upper_lobe_of_left_lung', 'ana.lower_lobe_of_left_lung', 'ana.upper_lobe_of_right_lung', 'ana.middle_lobe_of_right_lung', 'ana.lower_lobe_of_right_lung'],
    'bp3d-nervous-head-neck-brain-left': ['reg.medulla_oblongata', 'ana.hypothalamus', 'ana.pons', 'ana.midbrain'],
    'bp3d-nervous-head-neck-brain-right1': ['reg.medulla_oblongata', 'ana.pons', 'ana.midbrain', 'ana.hypothalamus', 'reg.spinal_cord'],
    'bp3d-nervous-head-neck-brain-mid': ['ana.pituitary_gland'],
    'za-nervous-peripheral': ['ana.vagus_nerve.left', 'ana.vagus_nerve.right', 'ana.vagus_nerve', 'ana.glossopharyngeal_nerve.left', 'ana.glossopharyngeal_nerve.right', 'ana.glossopharyngeal_nerve',
                              'ana.sympathetic_trunk.left', 'ana.sympathetic_trunk.right', 'ana.sympathetic_trunk', 'za.ganglia_of_sympathetic_trunk'],
    'bp3d-cardiovascular-abdomen-arteries': ['ana.trunk_of_left_renal_artery', 'ana.trunk_of_right_renal_artery'],
    'bp3d-cardiovascular-abdomen-arteries-composite': ['ana.left_renal_artery', 'ana.right_renal_artery'],
    'bp3d-cardiovascular-abdomen-veins': ['ana.left_renal_vein', 'ana.right_renal_vein', 'ana.renal_vein', 'ana.left_suprarenal_vein', 'ana.right_suprarenal_vein', 'ana.suprarenal_vein', 'ana.hepatic_vein'],
    'bp3d-cardiovascular-head-neck-arteries': ['reg.right_internal_carotid', 'ana.left_internal_carotid_artery', 'ana.internal_carotid_artery'],
}
GROUP = {'bp3d-urinary-whole': 'bp_organ', 'bp3d-endocrine-whole': 'bp_organ', 'bp3d-digestive-abdomen': 'bp_organ', 'za-resp-lung-lobes': 'bp_organ', 'bp3d-nervous-head-neck-brain-left': 'bp_brain',
         'bp3d-nervous-head-neck-brain-right1': 'bp_brain', 'bp3d-nervous-head-neck-brain-mid': 'bp_brain', 'za-nervous-peripheral': 'bp_nerve', 'bp3d-cardiovascular-abdomen-arteries': 'bp_artery',
         'bp3d-cardiovascular-abdomen-arteries-composite': 'bp_artery', 'bp3d-cardiovascular-abdomen-veins': 'bp_vein', 'bp3d-cardiovascular-head-neck-arteries': 'bp_artery'}
# 혈관 자산에서 이름을 붙이지 않은 나머지: 배 혈관은 배경으로 보이고, 나머지(위·창자·대뇌·다른 신경·머리 동맥)는 숨긴다
SHOW_REST = {'bp3d-cardiovascular-abdomen-arteries': ('ctx.abdomen_arteries', '배의 동맥', 'bp_artery'), 'bp3d-cardiovascular-abdomen-veins': ('ctx.abdomen_veins', '배의 정맥', 'bp_vein')}

sts = {s['anatomical_id']: json.loads(json.dumps(s)) for s in cvst['structures']}
used_nodes = set()
structures = list(sts.values())
keep_assets = [a for a in base['assets'] if a['asset_id'] in ('bp3d-cv-heart', 'bp3d-cv-aorta', 'bp3d-cv-vena-cava', 'bp3d-cv-pulmonary-vessels', 'bp3d-cv-systemic-vessels', 'bp3d-cv-heart-v2-regions', 'bp3d-cv-heart-v2-valves-rig')]
kept = {a['asset_id'] for a in keep_assets}
for s in structures:
    s['objects'] = [o for o in s['objects'] if o['asset_id'] in kept]
    s['asset_ids'] = [a for a in s.get('asset_ids', []) if a in kept]
structures = [s for s in structures if s['objects'] or s.get('children')]
have = {s['anatomical_id'] for s in structures}
assets = list(keep_assets)
for aid, ids in USE.items():
    assets.append({'asset_id': aid, 'url': ascene[aid]['url'], 'load': 'initial'})
    for i in ids:
        src = atlas[i]
        objs = [o for o in src['objects'] if o['asset_id'] in USE]
        if i in have:
            continue
        have.add(i)
        d = {k: src[k] for k in ('anatomical_id', 'name_ko', 'name_en', 'aliases', 'fma_id', 'uberon_id', 'anatomical_system', 'parent_id', 'source', 'license', 'coordinate_frame', 'verification_status', 'laterality') if k in src}
        d.update({'anatomical_group': GROUP[aid], 'layer_groups': [GROUP[aid]], 'children': [c for c in src.get('children', []) if any(c in x for x in USE.values())], 'objects': objs,
                  'asset_ids': sorted({o['asset_id'] for o in objs}), 'element_file_ids': [], 'model_status': 'AVAILABLE', 'selectable': True, 'internal_structure_available': False})
        if d.get('parent_id') not in have and not any(d.get('parent_id') in x for x in USE.values()):
            d['parent_id'] = None
        assert objs, i
        t = TERMS['terms'].get(i)
        if t and t.get('s'):      # 화면 이름은 공통 용어 데이터(확정 전이면 † 표시)
            d['name_ko'] = t['s']
            d['name_pending'] = not (CF & set(t['st']) and t['s'] in t.get('cf', []))
        structures.append(d)
for s in structures:
    for o in s['objects']:
        used_nodes.add((o['asset_id'], o['node']))


def glb_nodes(url):
    import struct
    b = open(P(url), 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    return [x['name'] for x in j['nodes'] if 'mesh' in x]


for aid in USE:
    rest = [n for n in glb_nodes(ascene[aid]['url']) if (aid, n) not in used_nodes]
    if not rest:
        continue
    sid, ko, grp = SHOW_REST.get(aid, ('ctx.hidden.' + aid, '이 장면에서 쓰지 않는 구조', 'bp_hidden'))
    structures.append({'anatomical_id': sid, 'name_ko': ko, 'name_en': ko, 'aliases': [], 'fma_id': None, 'uberon_id': None, 'anatomical_system': 'context', 'anatomical_group': grp, 'layer_groups': [grp], 'parent_id': None,
                       'children': [], 'objects': [{'asset_id': aid, 'node': n} for n in rest], 'asset_ids': [aid], 'element_file_ids': [], 'model_status': 'AVAILABLE', 'selectable': False,
                       'internal_structure_available': False, 'source': atlas['reg.left_kidney']['source'] if aid.startswith('bp3d') else 'Z-Anatomy', 'verification_status': '장면 배경 묶음(해부 구조 ID 아님)', 'context_only': True})
# 실제 구조를 시각적으로 나눌 때 쓸 목동맥팽대·대동맥활 자리(모형 없음, 근사 위치): HUD·강조 고리용
PREP = {a['anchor_id']: a for a in jl('content', 'anatomy', 'regulation', 'prep-04c.json')['anchors']}

# 상세 모형
DET = {'fu.renal_corpuscle': [30, 0, 0], 'fu.adrenal_cortex': [34, 0, 0], 'fu.nephron': [38, 0, 0], 'fu.pituitary': [42, 0, 0], 'fu.vessel_walls': [46, 0, 0]}
details = {}
for m, pos in DET.items():
    sc = jl('content', 'anatomy', 'micro', 'scenes', m + '.json')
    ss = json.load(open(P(sc['object_mapping']), encoding='utf-8'))['structures']
    a = sc['assets'][0]
    assets.append({'asset_id': a['asset_id'], 'url': a['url'], 'load': 'initial', 'fit': {'size': 1.1}, 'position': pos})
    for s in ss:
        s = json.loads(json.dumps(s))
        s['anatomical_group'] = 'bp_detail'
        s['layer_groups'] = ['bp_detail']
        structures.append(s)
    details[m] = {'asset_id': a['asset_id'], 'title_ko': sc['scene_name']}

KEEPL = [l for l in base['layers'] if l['id'] in ('heart', 'heart_internal', 'valves', 'arteries', 'veins', 'arteries_branch', 'veins_branch', 'labels', 'anchors')]
layers = KEEPL + [{'id': g, 'name_ko': ko, 'name_en': en, 'groups': [g], 'visible': v, 'opacity': 1} for g, ko, en, v in (
    ('bp_organ', '장기', 'Organs', True), ('bp_brain', '뇌줄기·시상하부·뇌하수체', 'Brainstem', True), ('bp_nerve', '자율신경', 'Autonomic nerves', True), ('bp_artery', '배·목 동맥', 'Arteries', True),
    ('bp_vein', '배 정맥', 'Veins', True), ('bp_detail', '상세 모형', 'Detail models', True), ('bp_hidden', '쓰지 않음', 'Hidden', False))]

# ---------------------------------------------------------------- 경로: 기존 심장 경로 + 콩팥동맥(05-D) + 콩팥정맥(추적 결과가 있으면)
paths = jl('content', 'anatomy', 'cardiovascular', 'paths-flagship.json')
pl = {p['path_id']: p for p in paths['paths']}
want = ['cv.svc_to_ra', 'cv.ivc_to_ra', 'cv.ra_to_rv', 'cv.rv_to_pt', 'cv.pt_to_lung', 'cv.pv_to_la', 'cv.la_to_lv', 'cv.lv_to_av', 'cv.aorta', 'cv.fl.leg_artery']
out_paths = [pl[p] for p in want]
for p in jl('content', 'anatomy', 'connectivity', 'paths', 'traced-atlas.json')['paths']:
    out_paths.append(p)
extra = P('tools', 'content', 'bp-traced.json')
if os.path.exists(extra):
    out_paths += json.load(open(extra, encoding='utf-8'))['paths']
br = {p['path_id']: p for p in jl('content', 'anatomy', 'cardiovascular', 'paths-branches.json')['paths']}
for k in ('cv.arch_to_r_carotid', 'cv.r_ij_to_svc'):
    out_paths.append(br[k])
out_paths = json.loads(json.dumps(out_paths))
ids = {p['path_id'] for p in out_paths}
for p in out_paths:
    p['links'] = [l for l in p.get('links', []) if l['to'] in ids]
jd(os.path.join(OUT, 'paths-bp.json'), {**{k: v for k, v in paths.items() if k != 'paths'}, 'scene_id': 'anatomy_regulation', 'description': '혈압 조절 실제 전신 장면: 기존 중심선 경로만 다시 쓴다.', 'generator': 'tools/content/make_body_scene.py', 'paths': out_paths})
jd(os.path.join(OUT, 'actors-bp.json'), {'version': 1, 'scene_id': 'anatomy_regulation', 'scale_note': '적혈구는 보이도록 크게 그린 표시다.', 'actors': [
    {'actor_id': 'rbc_01', 'actor_type': 'red_blood_cell', 'model_id': 'rbc', 'name': '적혈구 (교육용 확대)', 'display_size': 0.003, 'path_id': 'cv.aorta', 'speed': 0.02, 'rotation_mode': 'tangent', 'biological_state': {'oxygenation': 'oxygenated'}}]})

# ---------------------------------------------------------------- 입자(장식): 호르몬은 실제 혈관 중심선을 따라간다
renal_v = [p for p in ids if p.startswith('bp.')]
em = []


def emitter(eid, kind, plist, rate):
    em.append({'emitter_id': eid, 'particle_type': kind, 'emitter_type': 'path', 'mode': 'continuous', 'paths': [{'path_id': p, 'weight': 1} for p in plist], 'rate_scale': 0, 'emission_rate': rate, 'max_particles': 90,
               'lifetime': [0, 0], 'speed': [0.045, 0.07], 'motion': {'mode': 'path', 'end': 'die', 'spread_along': False, 'offset_radius': 0.003}})


emitter('em.phy.renin', 'enzyme', (renal_v or []) + ['cv.ivc_to_ra'], 9)
emitter('em.phy.ang2', 'hormone', ['cv.aorta', 'cx.aorta_to_left_renal_artery', 'cx.aorta_to_right_renal_artery'], 14)
emitter('em.phy.aldo', 'hormone', ['cx.aorta_to_left_renal_artery', 'cx.aorta_to_right_renal_artery'], 10)
emitter('em.phy.adh', 'hormone', ['cv.r_ij_to_svc', 'cv.aorta', 'cx.aorta_to_left_renal_artery', 'cx.aorta_to_right_renal_artery'], 10)
flow = {'particle_type': 'red_blood_cell', 'emitter_type': 'path', 'mode': 'continuous', 'lifetime': [0, 0], 'speed': [0.015, 0.025], 'scale': 0.5, 'motion': {'mode': 'path', 'end': 'loop', 'offset_radius': 0.004}}
em.append({'emitter_id': 'em.bg_arterial', **flow, 'paths': [{'path_id': 'cv.aorta', 'weight': 1}], 'emission_rate': 26, 'max_particles': 160, 'initial_state': 'oxygenated'})
em.append({'emitter_id': 'em.bg_venous', **flow, 'paths': [{'path_id': 'cv.ivc_to_ra', 'weight': 1}, {'path_id': 'cv.svc_to_ra', 'weight': 1}], 'emission_rate': 20, 'max_particles': 120, 'initial_state': 'deoxygenated'})
jd(os.path.join(OUT, 'particles-bp.json'), {'version': 1, 'scene_id': 'anatomy_regulation', 'note': '장식용 입자. 수·속도는 교육용이며 실제 농도·세포 수가 아니다. 호르몬은 혈액을 따라 온몸으로 간다(한 장기로만 가는 길이 아니다).',
                                             'particle_types': {'enzyme': {'render': 'points', 'size': 0.006, 'color': '#f5d90a'}, 'hormone': {'render': 'points', 'size': 0.006, 'color': '#b07de8'}}, 'emitters': em})

# ---------------------------------------------------------------- 신호: 실제 신경·혈관 위의 빛 (from → to 방향으로 지나간다)
MED = PREP['a.04c.medulla_cv_center']['position']
CAR = PREP['a.04c.carotid_sinus_r']['position']
ARCH = PREP['a.04c.aortic_arch_baroreceptor']['position']
HEART = [0.01, 1.22, 0.12]
LOW = [0.0, 1.0, 0.06]
VAG = ['ana.vagus_nerve.left', 'ana.vagus_nerve.right']
GLO = ['ana.glossopharyngeal_nerve.left', 'ana.glossopharyngeal_nerve.right']
SYM = ['ana.sympathetic_trunk.left', 'ana.sympathetic_trunk.right', 'za.ganglia_of_sympathetic_trunk']
REN_V = ['ana.left_renal_vein', 'ana.right_renal_vein']
SIG = {
    'sig.baro_carotid': (GLO, CAR, MED, '#4fc3f7', '목동맥팽대 → 숨뇌(혀인두신경). 팽대 자체의 모형은 없고 위치만 근사다.'),
    'sig.baro_aortic': (VAG, ARCH, MED, '#4fc3f7', '대동맥활 → 숨뇌(미주신경 구심).'),
    'sig.symp_heart': (SYM, [0, 1.45, 0.05], HEART, '#ff8a3d', '교감신경줄기. 척수와 심장신경 모형은 없다.'),
    'sig.symp_vessel': (SYM, [0, 1.45, 0.05], LOW, '#ff8a3d', '교감신경줄기. 혈관까지의 가는 신경 모형은 없다.'),
    'sig.symp_kidney': (SYM, [0, 1.3, 0.05], LOW, '#ff8a3d', '교감신경줄기. 콩팥신경 모형은 없다.'),
    'sig.vagal_heart': (VAG, MED, HEART, '#5ad17a', '숨뇌 → 심장 쪽 미주신경.'),
    'sig.renin': (REN_V + ['cv.inferior_vena_cava'], [0.04, 1.03, 0.1], [0, 1.2, 0.1], '#f5d90a', '콩팥정맥 → 하대정맥(혈액). 간으로 찾아가는 길이 아니다.'),
    'sig.ang1': (['cv.inferior_vena_cava', 'cv.pulmonary_trunk', 'cv.pulmonary_arteries'], [0, 1.0, 0.1], [0, 1.3, 0.1], '#e0c35a', '혈액 속에서 만들어져 온몸을 돈다.'),
    'sig.ang2_vessel': (['cv.aorta', 'ctx.abdomen_arteries'], [0, 1.32, 0.1], LOW, '#b07de8', '혈액을 따라 온몸의 혈관으로.'),
    'sig.ang2_adrenal': (['ana.left_renal_artery', 'ana.right_renal_artery', 'cv.aorta'], [0, 1.3, 0.1], [0, 1.02, 0.1], '#b07de8', '혈액을 따라 부신으로(부신동맥은 배의 동맥에 들어 있다).'),
    'sig.aldosterone': (['ana.left_suprarenal_vein', 'ana.right_suprarenal_vein', 'ana.left_renal_artery', 'ana.right_renal_artery'], [0, 1.1, 0.08], [0, 1.0, 0.1], '#ffb84d', '부신정맥으로 나와 혈액을 돌아 콩팥동맥으로.'),
    'sig.adh': (['ana.internal_carotid_artery', 'cv.aorta', 'ana.left_renal_artery', 'ana.right_renal_artery'], [0, 1.6, 0.08], [0, 1.02, 0.1], '#8ec5ff', '뇌하수체 뒤엽에서 혈액으로 나와 온몸을 돈다.'),
}
model = jl('content', 'physiology', 'cardiovascular-model.json')
sigs = {s['signal_id'] for s in model['signals']}
sid_have = {s['anatomical_id'] for s in structures}
signals = {}
for k, (ids_, a, b, color, note) in SIG.items():
    assert k in sigs, k
    for i in ids_:
        assert i in sid_have, (k, i)
    signals[k] = {'structures': ids_, 'from': a, 'to': b, 'color': color, 'note': note, 'kind': 'nerve' if k.startswith(('sig.baro', 'sig.symp', 'sig.vagal')) else 'blood'}
missing = sorted(sigs - set(signals))
print('신호 정의', len(signals), '빠진 신호', missing)

credits = base['credits'] + ' · 허파엽·자율신경: Z-Anatomy CC BY-SA 4.0 · 상세 모형: NURSE FLOW 절차 모델(교육용 개념 모델)'
scene = {**{k: base[k] for k in ('coordinate_system', 'unit', 'lighting', 'background', 'directions')}, 'scene_id': 'anatomy_regulation', 'scene_name': '혈압 조절 (실제 전신)', 'title_ko': '전신 (BodyParts3D)',
         'anatomical_system': 'cardiovascular', 'description': '혈압 조절에 쓰는 실제 장기·신경·혈관을 원래 전신 좌표로 놓은 장면. 상세 모형은 장기 안의 실제 위치가 아니다.',
         'object_mapping': 'content/anatomy/regulation/structures-bp.json', 'anchors': 'content/anatomy/cardiovascular/anchors.json',
         'motion': {'paths': 'content/anatomy/regulation/paths-bp.json', 'actors': 'content/anatomy/regulation/actors-bp.json', 'particles': 'content/anatomy/regulation/particles-bp.json'},
         'body': True, 'body_details': details, 'body_signals': signals,
         'body_owned': ['heart', 'kidneys', 'adrenals', 'liver', 'lungs', 'pituitary', 'arteries', 'veins'],
         'source': base['source'] + ' + Z-Anatomy(허파엽·자율신경)', 'license': 'CC-BY-4.0 + CC-BY-SA-4.0(Z-Anatomy 파일)', 'credits': credits, 'assets': assets, 'layers': layers, 'default_camera': base['default_camera'],
         'views': [{'id': 'whole', 'name_ko': '전체 보기', 'targets': ['cv.heart'], 'direction': 'front'}], 'labels': {'default_mode': 'both', 'default_scope': 'major', 'major': []}, 'generator': 'tools/content/make_body_scene.py'}
jd(os.path.join(OUT, 'scene-bp.json'), scene)
jd(os.path.join(OUT, 'structures-bp.json'), {**{k: v for k, v in cvst.items() if k != 'structures'}, 'generator': 'tools/content/make_body_scene.py', 'structures': structures})

# ---------------------------------------------------------------- 애니메이션: 실제 심실 벽 박동(교육용 근사) + 세동맥 굵기(개념 관)
old = jl('content', 'animations', 'physiology-concept.json')
fl = jl('content', 'animations', 'heart-flagship.json')
REG = 'bp3d-cv-heart-v2-regions/'
wall = {a['animation_id']: a for a in fl['animations']}
anims = []
for side, src in (('lv', 'hv2.lv_free.contract'), ('rv', 'hv2.rv_free.contract')):
    w = wall[src]
    anims.append({'animation_id': 'phy.beat.' + side, 'target_id': w['target_id'], 'animation_type': 'procedural', 'procedure': 'morph_cycle', 'morph_target': w['morph_target'], 'duration_ms': 800,
                  'params': {'period_ms': 800, 'min': 0, 'max': 1}, 'loop': True, 'verification_status': 'EDUCATIONAL_APPROXIMATION', 'notes': '실제 심실 벽 모형을 안쪽으로 당기는 근사. 속도 = 심박수 배율(교육용). 실제 용적 변화가 아니다.'})
w = wall['hv2.septum.contract']
anims.append({'animation_id': 'phy.beat.sep', 'target_id': w['target_id'], 'animation_type': 'procedural', 'procedure': 'morph_cycle', 'morph_target': w['morph_target'], 'duration_ms': 800, 'params': {'period_ms': 800, 'min': 0, 'max': 1},
              'loop': True, 'verification_status': 'EDUCATIONAL_APPROXIMATION', 'notes': '사이막(근사)'})
anims += [a for a in old['animations'] if a['animation_id'].startswith('phy.arteriole.')]
O = [50.0, 0.0, 0.0]
doc = {'version': 1, 'scene_id': 'anatomy_regulation', 'verification_status': 'CONCEPTUAL', 'description': '실제 전신 혈압 조절 장면의 움직임. 세동맥 관만 개념 모형이다.', 'units': old['units'],
       'groups': [{'group_id': 'detail.arteriole', 'name_ko': '세동맥 (개념 모형)', 'origin': O, 'verification_status': 'CONCEPTUAL', 'objects': [
           {'id': 'phy.arteriole', 'name_ko': '세동맥 (개념, 지름 변형)', 'shape': 'tube', 'points': [[-0.5, 0.02, 0], [-0.17, -0.01, 0], [0.17, 0.01, 0], [0.5, -0.02, 0]], 'radius': 0.12, 'color': '#c8564e', 'opacity': 0.92}]}],
       'animations': anims, 'structures': [s for s in old['structures'] if s['structure_id'] == 'vessel.phy_arteriole'], 'timelines': [], 'generator': 'tools/content/make_body_scene.py'}
jd(P('content', 'animations', 'physiology-body.json'), doc)
# ---------------------------------------------------------------- 심장주기: 같은 단계·타임라인 이름을 실제 심장(판막 리깅·심실 벽)에 옮긴다
cc = jl('content', 'animations', 'cardiac-concept.json')
LVW, RVW, SEP = wall['hv2.lv_free.contract']['target_id'], wall['hv2.rv_free.contract']['target_id'], wall['hv2.septum.contract']['target_id']
AT = {'la': 'bp3d-cv-heart/heart_wall_left_atrium', 'ra': 'bp3d-cv-heart/heart_wall_right_atrium'}
SWAP = {'cc.lv.contract': ['hv2.lv_free.contract', 'hv2.septum.contract'], 'cc.rv.contract': ['hv2.rv_free.contract'], 'cc.lv.relax': ['hv2.lv_free.relax', 'hv2.septum.relax'], 'cc.rv.relax': ['hv2.rv_free.relax']}
HI = {'cc.lv.pressure_up': ([LVW, SEP], True), 'cc.rv.pressure_up': ([RVW], True), 'cc.lv.pressure_down': ([LVW, SEP], False), 'cc.rv.pressure_down': ([RVW], False),
      'cc.la.contract': ([AT['la']], True), 'cc.ra.contract': ([AT['ra']], True), 'cc.la.relax': ([AT['la']], False), 'cc.ra.relax': ([AT['ra']], False)}


def conv(step):
    # 개념 심장의 애니메이션 단계를 실제 모형의 것으로 바꾼다. 심방·등용적 단계는 모양을 바꾸지 않고 강조로만 보인다
    if step['type'] == 'animation':
        a = step['animation_id']
        if a in SWAP:
            return [{**step, 'animation_id': x} for x in SWAP[a]]
        if a in HI:
            ids_, on = HI[a]
            return [{'type': 'command', 'command': {'action': 'highlight', 'target': i, 'value': on}, 'wait': False} for i in ids_] + ([{'type': 'delay', 'ms': 500}] if on else [])
        return []
    if step['type'] == 'command' and step['command'].get('action') == 'animation_stop':
        return []
    if 'steps' in step:
        return [{**step, 'steps': [y for x in step['steps'] for y in conv(x)]}]
    return [step]


def real_path(pid, ko, parts, cps, links):
    pts = []
    for k in parts:
        q = json.loads(json.dumps(pl[k]['points']))
        pts += q if not pts else q[1:]
    return {'path_id': pid, 'name_ko': ko, 'curve_type': 'catmull_rom', 'verification_status': 'APPROXIMATE', 'points': pts, 'checkpoints': cps, 'links': links, 'source': 'STEP 04 심장 경로를 그대로 이은 것', 'notes': '표면 기준 중심선. 내강 검증이 아니다.'}


old_m = {p['path_id']: p for p in cc['motion']['paths']}
mp = [real_path('cc.left_fill', '좌심방 → 승모판 → 좌심실', ['cv.la_to_lv'], old_m['cc.left_fill']['checkpoints'], [{'to': 'cc.left_eject'}]),
      real_path('cc.left_eject', '좌심실 → 대동맥판 → 대동맥', ['cv.lv_to_av', 'cv.fl.av_arch'], old_m['cc.left_eject']['checkpoints'], []),
      real_path('cc.right_fill', '우심방 → 삼첨판 → 우심실', ['cv.ra_to_rv'], old_m['cc.right_fill']['checkpoints'], [{'to': 'cc.right_eject'}]),
      real_path('cc.right_eject', '우심실 → 폐동맥판 → 폐동맥줄기', ['cv.rv_to_pt'], old_m['cc.right_eject']['checkpoints'], [])]
phases = json.loads(json.dumps(cc['phases']))
for ph in phases:
    c = ph['end_state']['morph'].get('cc.lv', {}).get('contract', 0)
    ph['end_state'] = {'morph': {LVW: {'contract': c}, RVW: {'contract': c}, SEP: {'contract': c}}, 'tint': {}, 'actors': ph['end_state']['actors']}
tl = [{**x, 'steps': [y for z in x['steps'] for y in conv(z)]} for x in cc['timelines']]
ra = dict(next(a for a in cc['motion']['actors'] if a['actor_id'] == 'rbc_right'))
ra.update({'display_size': 0.003, 'speed': 0.02, 'path_id': 'cc.right_fill'})
jd(P('content', 'animations', 'cardiac-body.json'), {
    'version': 1, 'scene_id': 'anatomy_cardiovascular', 'verification_status': 'EDUCATIONAL_APPROXIMATION',
    'description': '심장주기(실제 심장): 판막은 첨판 경첩 회전, 심실 벽은 안쪽으로 당기는 근사. 심방 수축과 등용적 단계의 압력 변화는 모양을 바꾸지 않고 강조로만 보인다.', 'units': cc['units'], 'lecture_refs': cc['lecture_refs'],
    'groups': [], 'animations': fl['animations'], 'structures': [s for s in fl['structures'] if s['structure_id'].startswith('valve.')], 'timelines': tl, 'phases': phases,
    'motion': {'scene_id': 'cardiac.body', 'marker_size': 0.002, 'paths': mp, 'actors': [ra]}, 'generator': 'tools/content/make_body_scene.py'})
print('심장주기(실제) 타임라인', len(tl), '경로', len(mp))
print('자산', len(assets), '구조', len(structures), '경로', len(out_paths), '상세 모형', len(details), '신호', len(signals))
