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
}
OVERRIDE = {('mx.glucose_absorption', 'mem.plasma_membrane_transport'): 'small_intestine', ('mx.insulin', 'mem.plasma_membrane_transport'): 'biceps'}
INSIDE = {'camera_mode': 'INTERNAL_VIEW', 'visibility_preset': 'inside'}
# 콘텐츠별: system = 전신에서 먼저 켜지는 묶음, start = 처음 다가갈 곳
LESSONS = {
    'cv.blood_circulation': {'kind': 'anatomy', 'system': ['arteries', 'veins'], 'start': 'heart', 'stage_heart': False, 'nodes': {
        'n.venous_return': {'camera_mode': 'MECHANISM_OVERVIEW', 'focus': 'heart', 'visibility_preset': 'vascular'}, 'n.svc': {'visibility_preset': 'organ'}, 'n.ivc': {'visibility_preset': 'organ'},
        'n.ra': INSIDE, 'n.tricuspid': INSIDE, 'n.rv': INSIDE, 'n.pulm_valve': INSIDE, 'n.pt': {'visibility_preset': 'organ', 'context': ['lungs']},
        'n.pulm_cap': {'camera_mode': 'MULTISCALE_TRANSITION', 'focus': 'lungs'}, 'n.pulm_veins': {'visibility_preset': 'organ', 'context': ['lungs']},
        'n.la': INSIDE, 'n.mitral': INSIDE, 'n.lv': INSIDE, 'n.aortic_valve': INSIDE, 'n.aorta': {'visibility_preset': 'vascular'},
        'n.systemic': {'camera_mode': 'MULTISCALE_TRANSITION', 'focus': 'body'}}},
    'cv.cardiac_cycle': {'kind': 'concept', 'system': ['arteries', 'veins'], 'start': 'heart', 'stage_heart': True},
    'cv.hemodynamics': {'kind': 'concept', 'system': ['arteries', 'veins'], 'start': 'heart', 'stage_heart': True},
    'cv.baroreflex': {'kind': 'concept', 'system': ['arteries', 'veins'], 'start': 'heart', 'stage_heart': True},
    'cv.raas': {'kind': 'concept', 'system': ['arteries', 'veins'], 'start': 'kidneys', 'stage_heart': True, 'nodes': {
        'n.ra.renin': {'insert': 'kidneys'}, 'n.ra.ang1': {'insert': 'liver'}, 'n.ra.ace': {'insert': 'lungs'}, 'n.ra.aldo': {'insert': 'adrenals'}, 'n.ra.na': {'insert': 'kidneys'}, 'n.ra.adh': {'insert': 'pituitary'}, 'n.ra.bp': {'insert': 'body'}}},
}
NODE_KEYS = {'camera_mode', 'focus', 'context', 'visibility_preset', 'camera_distance', 'insert', 'follow_style'}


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
