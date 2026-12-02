# STEP 06-B 연출 데이터 생성: 전신 무대(body-stage.json)와 콘텐츠별 카메라·가시성 설정(lessons.json) (개발 도구, 수업 범위 밖)
# - 몸 모형은 기존 BodyParts3D·Z-Anatomy 라이브러리(같은 좌표)만 다시 쓴다. 새 모델·새 위치를 만들지 않는다.
# - 미세 모형 → 장기 대응(MODEL_AT)은 이 모형이 어느 장기의 것인지 안내일 뿐, 장기 안의 실제 위치를 뜻하지 않는다.
# 실행: python tools/content/make_cinema.py
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
jl = lambda p: json.load(open(p, encoding='utf-8'))
MODES = ('BODY_OVERVIEW', 'REGION_APPROACH', 'ORGAN_FOCUS', 'INTERNAL_VIEW', 'ACTOR_FOLLOW', 'PATH_FOLLOW', 'MULTISCALE_TRANSITION', 'MECHANISM_OVERVIEW', 'RETURN_TO_BODY')
VIS = ('body', 'region', 'organ', 'inside', 'vascular')

# 장기: 키 → (이름, 구조 ID들, 쓸 자산 이름 조건, 색)
ORGANS = {
    'heart': ('심장', ['cv.heart'], 'thorax-heart', '#c8544c'),
    'lungs': ('허파', ['ana.upper_lobe_of_left_lung', 'ana.lower_lobe_of_left_lung', 'ana.upper_lobe_of_right_lung', 'ana.middle_lobe_of_right_lung', 'ana.lower_lobe_of_right_lung'], 'lung-lobes', '#bd7d78'),
    'airway': ('기관·기관지', ['ana.trachea', 'ana.main_bronchus'], 'respiratory-thorax', '#d8c9b0'),
    'esophagus': ('식도', ['ana.esophagus'], 'digestive', '#c98a78'),
    'stomach': ('위', ['ana.stomach'], 'digestive', '#cf8a7c'),
    'small_intestine': ('작은창자', ['ana.small_intestine'], 'digestive', '#d59c86'),
    'large_intestine': ('큰창자', ['ana.large_intestine'], 'digestive', '#b98673'),
    'liver': ('간', ['ana.liver'], 'digestive', '#8e4a3c'),
    'pancreas': ('이자', ['reg.pancreas'], 'digestive', '#d8b58a'),
    'spleen': ('지라', ['ana.spleen'], 'lymphatic', '#7d4658'),
    'kidneys': ('콩팥', ['reg.left_kidney', 'reg.right_kidney'], 'urinary', '#a5524a'),
    'ureters': ('요관', ['ana.ureter'], 'urinary', '#d4b487'),
    'bladder': ('방광', ['ana.urinary_bladder'], 'urinary', '#d0a08c'),
    'adrenals': ('부신', ['reg.left_adrenal_gland', 'reg.right_adrenal_gland'], 'endocrine', '#e0b45c'),
    'thyroid': ('갑상샘', ['ana.thyroid_gland'], 'viscera-extra', '#b86a5c'),
    'brain': ('뇌', ['ana.brain'], 'nervous', '#d8b8ac'),
    'pituitary': ('뇌하수체·시상하부', ['ana.pituitary_gland', 'ana.hypothalamus'], 'nervous', '#e6a85c'),
    'eyes': ('눈', ['ana.eye'], 'nervous', '#e8e4dc'),
    'ears': ('귀', ['ana.middle_ear'], 'sense-organs', '#d8c4a8'),
    'femur': ('넙다리뼈', ['ana.left_femur'], 'skeletal', '#e6dcc4'),
    'biceps': ('위팔두갈래근', ['ana.long_head_of_left_biceps_brachii', 'ana.short_head_of_left_biceps_brachii'], 'muscular', '#a8483e'),
    'testes': ('고환', ['ana.left_testis', 'ana.right_testis'], 'reproductive', '#d8b4a4'),
}
# 상자만 쓰는 부위(모형 없이 위치 안내)
REGIONS = {
    'pelvis': ('골반 부위', ['ana.bony_pelvis'], '전신 모형은 남성 자료다. 여성 구조는 골반 부위의 위치만 안내한다.'),
    'arteries': ('동맥(대동맥활 부근)', ['ana.arch_of_aorta'], '혈관벽을 볼 예시 위치다.'),
    'forearm': ('아래팔 피부', None, '상처를 볼 예시 위치다. 특정 손상 위치가 아니다.'),
    'body': ('몸 전체', None, '여러 곳에서 일어나므로 특정 위치를 가리키지 않는다.'),
}
GROUPS = [
    {'id': 'skin', 'assets': ['assets/anatomy/context/body-skin-lod1.glb'], 'low': ['assets/anatomy/context/body-skin-lod2.glb'], 'color': '#9fc4e8', 'note': '피부(외형)'},
    {'id': 'skeleton', 'assets': ['@skeletal-thorax', '@skeletal-abdomen', '@skeletal-pelvis', '@skeletal-upper-limb', '@skeletal-lower-limb', '@skeletal-head-neck'], 'low': ['@skeletal-thorax', '@skeletal-pelvis'], 'color': '#d9d2c0', 'note': '뼈대'},
    {'id': 'arteries', 'assets': ['assets/anatomy/cardiovascular/systemic-vessels.glb', 'assets/anatomy/cardiovascular/aorta.glb'], 'match': 'arter|aort', 'color': '#e0524a', 'note': '주요 동맥(목·팔·다리는 오른쪽 중심 일부)'},
    {'id': 'veins', 'assets': ['assets/anatomy/cardiovascular/systemic-vessels.glb', 'assets/anatomy/cardiovascular/vena-cava.glb'], 'match': 'vein|vena|cava', 'color': '#4a78d0', 'note': '주요 정맥(일부)'},
]
MODEL_AT = {
    'fu.alveolar_acinus': 'lungs', 'fu.respiratory_membrane': 'lungs', 'fu.villus': 'small_intestine', 'fu.hepatic_lobule': 'liver', 'fu.pancreas_islet': 'pancreas', 'fu.stomach_section': 'stomach',
    'fu.nephron': 'kidneys', 'fu.renal_corpuscle': 'kidneys', 'fu.kidney_hra': 'kidneys', 'fu.bladder_section': 'bladder', 'fu.female_sagittal': 'pelvis', 'fu.lymph_capillary': 'body', 'fu.lymph_node': 'body',
    'fu.nmj': 'biceps', 'fu.sarcomere': 'biceps', 'fu.wound_healing_stages': 'forearm', 'fu.atherosclerosis_stages': 'arteries', 'fu.vessel_walls': 'arteries', 'fu.organ_of_corti': 'ears', 'fu.vestibular_macula': 'ears',
    'fu.retina': 'eyes', 'fu.blood_brain_barrier': 'brain', 'org.vesicle_traffic': 'body', 'fu.growth_plate': 'femur', 'fu.pituitary': 'pituitary', 'fu.thyroid_follicles': 'thyroid', 'fu.uterus_section': 'pelvis',
    'fu.ovarian_follicles': 'pelvis', 'fu.placental_villus': 'pelvis', 'fu.seminiferous_tubule': 'testes', 'tis.cardiac_muscle': 'heart', 'mol.ace': 'lungs', 'fu.capillary_types': 'forearm', 'cell.mast_cell': 'forearm',
    'cell.neutrophil': 'forearm', 'cell.macrophage': 'forearm', 'mem.plasma_membrane_transport': 'body', 'cell.pancreatic_beta': 'pancreas', 'org.lysosome_peroxisome': 'body',
    # STEP 08 약리
    'fu.synapse': 'body', 'fu.bronchiole_wall': 'lungs', 'mol.beta2_adrenergic': 'lungs', 'mol.acetylcholinesterase': 'biceps', 'mol.nachr': 'biceps', 'cell.platelet': 'arteries', 'cell.eosinophil': 'lungs', 'cell.parietal': 'stomach', 'cell.hepatocyte': 'liver', 'cell.proximal_tubule': 'kidneys', 'org.cell_overview': 'body', 'org.nucleus': 'body', 'org.cytoskeleton': 'body', 'cell.t_lymphocyte': 'body', 'mic.gram_positive_coccus': 'body', 'mic.gram_negative_bacillus': 'body', 'mic.enveloped_virus': 'body', 'mic.nonenveloped_virus': 'body', 'mic.yeast': 'body', 'cell.dendritic_cell': 'skin', 'cell.nk_cell': 'body',
}
OVERRIDE = {('mx.glucose_absorption', 'mem.plasma_membrane_transport'): 'small_intestine', ('mx.insulin', 'mem.plasma_membrane_transport'): 'biceps'}
INSIDE = {'camera_mode': 'INTERNAL_VIEW', 'visibility_preset': 'inside'}
# STEP 06-C 실제 전신 연출(kind: body)의 한 장면
def S(ids, with_=(), place='', preset='organ', **k):
    return {**{'ids': list(ids), 'with': list(with_), 'place': place, 'preset': preset}, **k}


def D(model, focus, place, **k):
    return {'detail': model, 'detail_focus': focus, 'place': place, 'preset': 'organ', **k}


LUNG = ['ana.upper_lobe_of_left_lung', 'ana.lower_lobe_of_left_lung', 'ana.upper_lobe_of_right_lung', 'ana.middle_lobe_of_right_lung', 'ana.lower_lobe_of_right_lung']
WALL = D('fu.vessel_walls', 'fu.vessel_walls.arteriole_media', ['동맥', '세동맥 벽'], hold=1500, note='혈관벽 개념 모형. 가운데 층의 민무늬근육이 굵기를 바꾼다.')
ART = {'detail': 'detail.arteriole', 'place': ['동맥', '세동맥'], 'preset': 'organ', 'hold': 1600, 'note': '세동맥은 전신 모형에 없어 개념 모형으로 보인다. 굵기 변화는 교육용이다.'}


VALVE_AV = ['cv.valve.tricuspid', 'cv.valve.mitral']
VALVE_SL = ['cv.valve.pulmonary', 'cv.valve.aortic']
WALLS = ['cv.left_ventricle.wall', 'cv.right_ventricle.wall', 'cv.interventricular_septum']
# 콘텐츠별: system = 전신에서 먼저 켜지는 묶음, start = 처음 다가갈 곳
LESSONS = {
    'cv.blood_circulation': {'kind': 'anatomy', 'system': [], 'start': 'heart', 'stage_heart': False, 'show_layers': True, 'nodes': {
        'n.venous_return': {'camera_mode': 'MECHANISM_OVERVIEW', 'focus': 'heart', 'visibility_preset': 'vascular'}, 'n.svc': {'visibility_preset': 'organ'}, 'n.ivc': {'visibility_preset': 'organ'},
        'n.ra': INSIDE, 'n.tricuspid': INSIDE, 'n.rv': INSIDE, 'n.pulm_valve': INSIDE, 'n.pt': {'visibility_preset': 'organ', 'context': ['lungs']}, 'n.rpa': {'visibility_preset': 'organ', 'context': ['lungs'], 'region': '오른허파 입구'},
        'n.pulm_cap': {'camera_mode': 'MULTISCALE_TRANSITION', 'focus': 'lungs'}, 'n.gas': {'camera_mode': 'MULTISCALE_TRANSITION', 'focus': 'lungs'}, 'n.pulm_veins': {'visibility_preset': 'organ', 'context': ['lungs'], 'region': '오른허파'},
        'n.la': INSIDE, 'n.mitral': INSIDE, 'n.lv': INSIDE, 'n.aortic_valve': INSIDE, 'n.aorta': {'visibility_preset': 'organ'},
        'n.desc_aorta': {'visibility_preset': 'vascular', 'region': '가슴·배'}, 'n.leg_artery': {'visibility_preset': 'vascular', 'region': '오른다리'}, 'n.bca': {'visibility_preset': 'organ'}, 'n.arm_artery': {'visibility_preset': 'vascular', 'region': '오른팔'},
        'n.arteriole': {'camera_mode': 'MULTISCALE_TRANSITION', 'focus': 'body'}, 'n.systemic': {}, 'n.venule': {}, 'n.leg_vein': {'visibility_preset': 'vascular', 'region': '오른다리'}, 'n.arm_vein': {'visibility_preset': 'vascular', 'region': '오른팔'},
        'n.ivc_return': {'visibility_preset': 'vascular', 'region': '배'}, 'n.svc_return': {'visibility_preset': 'organ'}, 'n.ra_return': {'visibility_preset': 'organ'}}},
    'cv.cardiac_cycle': {'kind': 'body', 'system': [], 'start': 'heart', 'stage_heart': False, 'show_actors': True, 'start_ids': ['cv.heart'], 'start_place': '심장', 'summary_ids': ['cv.heart', 'cv.aorta'], 'nodes': {
        'n.cc.start': {'shots': [S(['cv.heart'], ['cv.aorta'], '심장', pad=1.4, dir='front')]},
        'n.cc.filling': {'shots': [S(VALVE_AV, WALLS, '방실판막', preset='inside', pad=1.0, dir='front')]}, 'n.cc.atrial': {'shots': [S(VALVE_AV + ['cv.left_atrium', 'cv.right_atrium'], WALLS, '심방·방실판막', preset='inside', pad=0.9, dir='front')]},
        'n.cc.ivc': {'shots': [S(WALLS, VALVE_AV + VALVE_SL, '심실 벽', preset='inside', pad=0.95, dir='front')]}, 'n.cc.eject': {'shots': [S(VALVE_SL, WALLS + ['cv.aorta', 'cv.pulmonary_trunk'], '반달판막', preset='inside', pad=1.35, dir='front')]},
        'n.cc.ivr': {'shots': [S(WALLS + VALVE_SL, VALVE_AV, '심실 벽·반달판막', preset='inside', pad=0.9, dir='front')]}}},
    'cv.hemodynamics': {'kind': 'body', 'system': [], 'start': 'heart', 'stage_heart': False, 'start_ids': ['cv.heart'], 'start_place': '심장', 'summary_ids': ['cv.heart', 'cv.aorta'], 'nodes': {
        'n.hd.co': {'shots': [S(['cv.heart'], ['cv.aorta'], '심장', pad=1.7)]},
        'n.hd.sv': {'shots': [S(['cv.left_ventricle', 'cv.left_ventricle.wall', 'cv.interventricular_septum'], ['cv.aorta', 'cv.valve.aortic'], '왼심실', preset='inside', pad=1.7)]},
        'n.hd.calc_sv': {'shots': [S(['cv.left_ventricle', 'cv.left_ventricle.wall', 'cv.interventricular_septum'], ['cv.aorta', 'cv.valve.aortic'], '왼심실', preset='inside', pad=1.7)]},
        'n.hd.calc_co': {'shots': [S(['cv.heart'], ['cv.aorta'], '심장', pad=1.7)]}, 'n.hd.calc_hr': {'shots': [S(['cv.heart'], ['cv.aorta'], '심장', pad=1.6)]},
        'n.hd.preload': {'shots': [S(['cv.inferior_vena_cava', 'cv.superior_vena_cava', 'cv.heart'], [], '정맥 환류', preset='vascular', pad=1.1), S(['cv.left_ventricle', 'cv.left_ventricle.wall', 'cv.valve.mitral'], ['cv.left_atrium'], '왼심실', preset='inside', pad=1.7)]},
        'n.hd.dir_preload': {'shots': [S(['cv.left_ventricle', 'cv.left_ventricle.wall', 'cv.valve.mitral'], ['cv.left_atrium'], '왼심실', preset='inside', pad=1.7)]},
        'n.hd.afterload': {'shots': [S(['cv.aorta'], ['cv.heart'], '대동맥', preset='vascular', pad=1.05)]}, 'n.hd.dir_afterload': {'shots': [S(['cv.aorta', 'cv.valve.aortic'], ['cv.left_ventricle.wall'], '대동맥', preset='vascular', pad=1.05)]},
        'n.hd.contr': {'shots': [S(['cv.left_ventricle.wall', 'cv.interventricular_septum'], ['cv.right_ventricle.wall'], '왼심실 벽', preset='inside', pad=1.6)]}, 'n.hd.dir_contr': {'shots': [S(['cv.left_ventricle.wall', 'cv.interventricular_septum'], ['cv.right_ventricle.wall'], '왼심실 벽', preset='inside', pad=1.6)]},
        'n.hd.map_rel': {'shots': [S(['cv.aorta', 'ctx.abdomen_arteries'], ['cv.heart'], '동맥', preset='vascular', pad=1.0, hold=900), WALL, ART]},
        'n.hd.calc_map': {'shots': [S([], [], '', preset='body')]}}},
    'cv.baroreflex': {'kind': 'body', 'system': [], 'start': 'heart', 'stage_heart': False, 'start_ids': ['ana.internal_carotid_artery', 'cv.aorta'], 'start_place': '목·가슴', 'summary_ids': ['cv.heart', 'ana.vagus_nerve', 'ana.sympathetic_trunk'],
        'start_shot': S(['ana.internal_carotid_artery', 'cv.heart'], ['cv.aorta', 'cv.right_common_carotid_artery', 'cv.left_common_carotid_artery'], '목·가슴', pad=1.0, dir='front'), 'nodes': {
        'n.br.receptor': {'shots': [S(['ana.internal_carotid_artery'], ['cv.right_common_carotid_artery', 'cv.left_common_carotid_artery', 'cv.brachiocephalic_artery'], '목동맥', pad=1.15, hold=1300, note='목동맥팽대의 모형은 없다. 속목동맥이 시작하는 자리를 본다.'),
                                S(['cv.aorta'], ['cv.heart'], '대동맥활', pad=1.5, y=[1.25, 1.36], note='대동맥활의 압력수용체 자체는 모형이 없다.')]},
        'n.br.firing': {'shots': [S(['ana.glossopharyngeal_nerve', 'ana.vagus_nerve'], ['reg.medulla_oblongata', 'ana.internal_carotid_artery'], '혀인두신경·미주신경', pad=1.25, dir='left', y=[1.4, 1.54])]},
        'n.br.center': {'shots': [S(['reg.medulla_oblongata'], ['ana.pons', 'ana.midbrain', 'reg.spinal_cord'], '숨뇌', pad=2.6, dir='left')]},
        'n.br.symp': {'shots': [S(['ana.sympathetic_trunk', 'za.ganglia_of_sympathetic_trunk'], ['reg.medulla_oblongata'], '교감신경줄기', pad=1.05, dir='front', y=[1.05, 1.5])]},
        'n.br.para': {'shots': [S(['ana.vagus_nerve'], ['reg.medulla_oblongata', 'cv.heart'], '미주신경', pad=1.05, dir='front', y=[1.15, 1.55])]},
        'n.br.b1': {'shots': [S(['cv.heart'], ['cv.aorta', 'ana.sympathetic_trunk'], '심장', pad=1.6)]},
        'n.br.a1': {'shots': [S(['cv.aorta', 'ctx.abdomen_arteries'], ['cv.heart'], '동맥', preset='vascular', pad=1.0, hold=900), WALL, ART]},
        'n.br.map': {'shots': [S(['cv.aorta', 'cv.heart'], ['ctx.abdomen_arteries'], '심장·동맥', preset='vascular', pad=1.0)]},
        'n.br.negfb': {'shots': [S(['reg.medulla_oblongata', 'cv.heart', 'ana.vagus_nerve', 'ana.sympathetic_trunk', 'ana.glossopharyngeal_nerve'], ['cv.aorta', 'ana.internal_carotid_artery'], '되먹임 전체', pad=1.05, dir='front', y=[1.1, 1.55])]},
        'n.br.rise': {'shots': [S(['cv.heart', 'ana.vagus_nerve'], ['reg.medulla_oblongata'], '심장·미주신경', pad=1.05, dir='front', y=[1.15, 1.55])]}}},
    'cv.raas': {'kind': 'body', 'system': [], 'start': 'kidneys', 'stage_heart': False, 'start_ids': ['ana.kidney'], 'start_place': '콩팥', 'summary_ids': ['ana.kidney', 'ana.adrenal_gland', 'cv.heart', 'cv.aorta'],
        'start_shot': S(['ana.kidney'], ['ana.left_renal_artery', 'ana.right_renal_artery', 'ana.renal_vein', 'ana.adrenal_gland'], '콩팥', pad=1.35, dir='front'), 'nodes': {
        'n.ra.renin': {'shots': [S(['ana.kidney'], ['ana.left_renal_artery', 'ana.right_renal_artery', 'ana.renal_vein'], '콩팥', pad=1.3, hold=900, dir='front'), D('fu.renal_corpuscle', 'fu.renal_corpuscle.jg_cells', ['콩팥', '콩팥소체'], hold=2200),
                             S(['ana.renal_vein'], ['cv.inferior_vena_cava', 'ana.kidney'], ['콩팥', '콩팥정맥'], pad=1.5, dir='front', note='레닌은 혈액으로 나온다.')]},
        'n.ra.ang1': {'shots': [S(['ana.liver'], ['cv.inferior_vena_cava', 'ana.hepatic_vein'], '간', pad=1.3, hold=1500, dir='front', note='간은 안지오텐시노겐을 만들어 혈액에 내보낸다.'),
                            S(['cv.inferior_vena_cava', 'cv.aorta', 'ana.renal_vein'], ['ana.kidney', 'ana.liver', 'cv.heart'], '혈액', preset='vascular', pad=0.9, note='반응은 혈액 속에서 일어난다. 레닌이 간을 찾아가는 것이 아니다.')]},
        'n.ra.ace': {'shots': [S(LUNG, ['cv.pulmonary_arteries', 'cv.pulmonary_veins', 'cv.pulmonary_trunk'], '허파 혈관', pad=1.25, dir='front', note='허파 혈관에 특히 많지만 다른 혈관의 안쪽 벽에도 있다.')]},
        'n.ra.vaso': {'shots': [S(['cv.aorta', 'ctx.abdomen_arteries'], ['cv.heart'], '동맥', preset='vascular', pad=1.0, hold=900), WALL, ART]},
        'n.ra.aldo': {'shots': [S(['ana.adrenal_gland'], ['ana.kidney', 'ana.suprarenal_vein'], '부신', pad=1.7, hold=1000, dir='front'), D('fu.adrenal_cortex', 'fu.adrenal_cortex.zona_glomerulosa', ['부신', '부신겉질'], hold=2000)]},
        'n.ra.na': {'shots': [S(['ana.kidney'], ['ana.left_renal_artery', 'ana.right_renal_artery', 'ana.adrenal_gland'], '콩팥', pad=1.3, hold=800, dir='front'), D('fu.nephron', 'fu.nephron.dct_0', ['콩팥', '네프론'], hold=2000)]},
        'n.ra.adh': {'shots': [S(['ana.pituitary_gland', 'ana.hypothalamus'], ['reg.medulla_oblongata', 'ana.internal_carotid_artery'], '시상하부·뇌하수체', pad=2.2, hold=1300, dir='left'), D('fu.pituitary', 'fu.pituitary.posterior_lobe', ['뇌하수체', '뒤엽'], hold=1800)]},
        'n.ra.volume': {'shots': [S(['cv.inferior_vena_cava', 'cv.superior_vena_cava', 'cv.heart'], ['ana.renal_vein', 'ana.kidney'], '정맥 환류', preset='vascular', pad=1.05, note='혈액량은 구조가 아니라 상태 값이라 화면 표시로만 보인다.')]},
        'n.ra.bp': {'shots': [S(['cv.heart', 'cv.aorta', 'ctx.abdomen_arteries'], ['ana.kidney', 'ana.adrenal_gland'], '심장·동맥', preset='vascular', pad=0.95)]},
        'n.ra.speed': {'shots': [S([], [], '', preset='body')]}}},
}
NODE_KEYS = {'camera_mode', 'focus', 'context', 'visibility_preset', 'camera_distance', 'insert', 'follow_style', 'region', 'wide', 'shots'}


# 문항이 묻는 것(asks): next = 다음 이동 대상, here = 지금 보는 구조의 이름, mechanism = 기전·반응·물질
# 적지 않은 노드는 콘텐츠의 기본값(ASK_DEFAULT)을 쓴다. 번호는 1부터.
ASK_DEFAULT = {'cv.blood_circulation': 'next', 'cv.cardiac_cycle': 'mechanism', 'cv.hemodynamics': 'mechanism', 'cv.baroreflex': 'mechanism', 'cv.raas': 'mechanism', 'mx.growth_plate': 'here', 'mx.wound_healing': 'mechanism', 'mx.atherosclerosis': 'mechanism',
               'cl.urinary_catheter': 'mechanism', 'rx.antihypertensive': 'mechanism', 'rx.autonomic': 'mechanism', 'rx.pharmacokinetics': 'mechanism', 'rx.cns': 'mechanism', 'rx.cardiovascular': 'mechanism', 'rx.respiratory_gi': 'mechanism', 'rx.endocrine': 'mechanism', 'rx.anticancer': 'mechanism', 'mi.microbes': 'here', 'mi.host_defense': 'mechanism', 'rx.antimicrobial': 'mechanism', 'mx.inflammation': 'mechanism', 'mx.insulin': 'here', 'mx.muscle_contraction': 'here', 'mx.bbb': 'here', 'mx.endocytosis': 'here', 'mx.pituitary_axis': 'here', 'mx.micturition': 'here'}
ASK = {'cv.blood_circulation': {'mechanism': [1, 11]}, 'cv.baroreflex': {'next': [3]}, 'mx.gas_exchange': {'mechanism': [1, 2, 5, 8, 9, 10]}, 'mx.glucose_absorption': {'mechanism': [3, 5, 6, 9]}, 'mx.insulin': {'mechanism': [3, 4, 5, 7, 8, 9]}, 'mx.urine_formation': {'mechanism': [3, 6, 7]},
       'mx.micturition': {'mechanism': [2, 4, 5, 6, 9], 'next': [3, 8]}, 'mx.lymph': {'mechanism': [2], 'here': [1, 3, 5, 6]}, 'mx.muscle_contraction': {'mechanism': [3, 5, 8, 9, 10]}, 'mx.hearing': {'mechanism': [8], 'here': [5, 6, 7]}, 'mx.vision_balance': {'mechanism': [4], 'here': [2, 3, 5, 8, 9]}, 'mx.bbb': {'mechanism': [4, 5, 8]},
       'mx.endocytosis': {'mechanism': [2, 3, 6, 7]}, 'mx.pituitary_axis': {'mechanism': [2, 5, 7, 8, 9], 'next': [3, 4, 6]}, 'mx.reproduction': {'mechanism': [5, 6, 7, 14, 15], 'here': [1, 4, 8, 13]}, 'mx.atherosclerosis': {'here': [1]}, 'cl.urinary_catheter': {'here': [4]}}
# 도착 장면과 다른 단서 장면이 필요한 문항 (정답을 보이지 않는 실제 작용 위치)
ASK_SHOT = {('cv.raas', 'n.ra.vaso'): ART, ('cv.raas', 'n.ra.aldo'): D('fu.adrenal_cortex', 'fu.adrenal_cortex.zona_glomerulosa', ['부신', '부신겉질']), ('cv.raas', 'n.ra.na'): D('fu.nephron', 'fu.nephron.dct_0', ['콩팥', '네프론']), ('cv.baroreflex', 'n.br.a1'): ART}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    st = {s['anatomical_id']: s for s in jl(P('content', 'anatomy', 'atlas', 'structures.json'))['structures']}
    sc = {a['asset_id']: a['url'] for a in jl(P('content', 'anatomy', 'atlas', 'scene.json'))['assets']}
    err = []
    organs = {}
    for k, (ko, ids, want, color) in ORGANS.items():
        parts = {}
        for i in ids:
            if i not in st:
                err.append(f'{k}: 없는 구조 {i}')
                continue
            for o in st[i]['objects']:
                if want in o['asset_id']:
                    parts.setdefault(sc[o['asset_id']], []).append(re.sub(r'[\[\]\.:/]', '', re.sub(r'\s', '_', o['node'])))
        if not parts:
            err.append(f'{k}: 모형을 찾지 못함')
        organs[k] = {'name_ko': ko, 'anatomical_ids': ids, 'color': color, 'parts': [{'url': u, 'nodes': sorted(set(n))} for u, n in parts.items()]}
    regions = {}
    for k, (ko, ids, note) in REGIONS.items():
        box = st[ids[0]]['box'] if ids else None
        if k == 'forearm':      # 왼 노뼈·자뼈 상자
            r = [s for i, s in st.items() if re.fullmatch(r'ana\.left_(radius|ulna)(_bone)?', i) and s.get('box')]
            box = [[min(s['box'][0][a] for s in r) for a in range(3)], [max(s['box'][1][a] for s in r) for a in range(3)]] if r else None
            if not box:
                err.append('아래팔 상자 없음')
        regions[k] = {'name_ko': ko, 'anatomical_ids': ids or [], 'box': box, 'note': note}
    groups = []
    for g in GROUPS:
        res = lambda xs: [sc['bp3d-' + x[1:]] if x.startswith('@') else x for x in xs]
        groups.append({**g, 'assets': res(g['assets']), **({'low': res(g['low'])} if 'low' in g else {})})
        for u in groups[-1]['assets']:
            if not os.path.exists(P(u)):
                err.append('없는 파일 ' + u)
    lessons = {}
    for x in jl(P('content', 'lessons', 'index.json'))['lessons']:
        if x['id'].startswith('test.'):
            continue
        d = jl(P(x['url']))
        nodes = {n['node_id'] for n in d['nodes']}
        L = LESSONS.get(x['id'])
        if L is None:
            at = {}
            for m in d.get('required_models', []):
                o = OVERRIDE.get((x['id'], m)) or MODEL_AT.get(m)
                if not o:
                    err.append(f'{x["id"]}: 모형 위치 미지정 {m}')
                at[m] = o
            L = {'kind': 'models', 'system': [], 'start': at[d['required_models'][0]], 'stage_heart': True, 'models': at}
        order = [n['node_id'] for n in d['nodes']]
        L = dict(L)
        L['asks'] = {}
        base = ASK_DEFAULT.get(x['id'], 'next')
        for i, nid in enumerate(order, 1):
            kind = next((k for k, v in (ASK.get(x['id']) or {}).items() if i in v), base)
            L['asks'][nid] = {'type': kind, **({'shot': ASK_SHOT[(x['id'], nid)]} if (x['id'], nid) in ASK_SHOT else {})}
        # 모드별 문항(variants)이 까닭·비교처럼 다른 것을 물으면 그 모드에서는 기전 문항이다
        for n in d['nodes']:
            for mid, v in (n.get('variants') or {}).items():
                pr = str(v.get('prompt') or v.get('reason_prompt') or '')
                if pr.startswith('[') or (v.get('question') or {}).get('input') in ('choice', 'multi', 'order'):
                    L['asks'][n['node_id']][mid] = 'mechanism'
        for k, v in (ASK.get(x['id']) or {}).items():
            for i in v:
                if i < 1 or i > len(order):
                    err.append(f'{x["id"]}: 문항 번호 {i}')
        for nid, n in (L.get('nodes') or {}).items():
            if nid not in nodes:
                err.append(f'{x["id"]}: 없는 노드 {nid}')
            for k in n:
                if k not in NODE_KEYS:
                    err.append(f'{x["id"]} {nid}: 모르는 설정 {k}')
            if n.get('camera_mode') and n['camera_mode'] not in MODES:
                err.append(f'{nid}: 모르는 카메라 {n["camera_mode"]}')
            if n.get('visibility_preset') and n['visibility_preset'] not in VIS:
                err.append(f'{nid}: 모르는 가시성 {n["visibility_preset"]}')
            for f in [n.get('focus'), n.get('insert')] + list(n.get('context') or []):
                if f and f not in organs and f not in regions:
                    err.append(f'{nid}: 없는 장기 {f}')
        if L['start'] not in organs and L['start'] not in regions:
            err.append(f'{x["id"]}: 없는 시작 {L["start"]}')
        lessons[x['id']] = L
    if err:
        print('오류', len(err))
        for e in err:
            print('  ', e)
        raise SystemExit(1)
    os.makedirs(P('content', 'cinema'), exist_ok=True)
    w = lambda n, o: json.dump(o, open(P('content', 'cinema', n), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    w('body-stage.json', {'version': 1, 'generated_by': 'tools/content/make_cinema.py', 'note': '전신 무대: 같은 BodyParts3D 좌표의 기존 모형. 장식용 배경이며 학습 판정·선택 대상이 아니다. 투명도는 시각 설정이다.',
                          'credits': 'BodyParts3D © DBCLS CC BY 4.0 · Z-Anatomy(허파엽·갑상샘·귀) CC BY-SA 4.0', 'groups': groups, 'organs': organs, 'regions': regions})
    w('lessons.json', {'version': 1, 'generated_by': 'tools/content/make_cinema.py', 'camera_modes': MODES, 'visibility_presets': VIS, 'lessons': lessons})
    print('장기', len(organs), '부위', len(regions), '콘텐츠', len(lessons))


if __name__ == '__main__':
    main()
