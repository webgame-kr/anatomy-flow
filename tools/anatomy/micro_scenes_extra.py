# STEP 05-C: 조직·기능 단위·세포소기관·막·분자 → Explorer 미세 장면 데이터 (make_micro_scenes.py가 부른다)
import os
import re

import common

ROOT = common.ROOT
B05C = os.path.join(ROOT, 'tools', 'out', 'b05c')
SPEC = os.path.join(ROOT, 'tools', 'anatomy', 'micro')
ASSET_BASE = 'assets/anatomy/micro/'

LAYER_KO = {
    # 05-C+ 교재 용어·새 레이어
    'photoreceptors': '빛수용기세포(막대·원뿔)', 'lobes': '뇌하수체 엽', 'hypothalamus': '시상하부', 'portal': '시상하부–하수체 문맥',
    'stage1': '욕창 1단계', 'stage2': '욕창 2단계', 'stage3': '욕창 3단계', 'stage4': '욕창 4단계', 'unstageable': '욕창 미분류', 'dti': '심부조직 손상',
    'first': '1도 화상', 'second': '2도 화상', 'third': '3도 화상', 'renal_hilum': '콩팥문', 'uterus': '자궁', 'tubes': '자궁관', 'ovary': '난소', 'pelvis_bone': '골반뼈', 'bladder': '방광', 'ureters': '요관', 'bladder_outer': '방광벽', 'bladder_inner': '방광삼각·요관구멍', 'bladder_wall': '방광벽 층', 'bladder_inside': '방광삼각·구멍', 'sphincters': '조임근', 'female': '여성 요도', 'male': '남성 요도·전립샘', 'bladder_lumen': '내강(표시)', 'stomach_wall_layers': '위벽 층', 'stomach_regions': '위 부위(바깥면)', 'stomach_mucosa': '위주름·위샘 입구', 'stomach_tubes': '식도·샘창자', 'stomach_lumen': '내강(표시)', 'uterine_layers': '자궁벽 층', 'uterine_regions': '자궁 부위', 'uterine_space': '자궁안', 'vagina': '질', 'ligaments': '인대', 'broad': '자궁넓은인대', 'uterine_vessels': '자궁·난소 혈관', 'sag_body': '골반 조직', 'sag_urinary': '비뇨기관', 'sag_genital': '생식기관', 'sag_digestive': '곧창자·항문', 'sag_external': '바깥생식기관', 'corti_membranes': '막(바닥막·덮개막)', 'corti_bone': '뼈·인대', 'corti_support': '지지세포', 'corti_hair': '털세포', 'corti_cilia': '고정섬모', 'corti_spaces': '공간(계단·터널)', 'corti_nerve': '신경', 'gp_zones': '영역(바탕질)', 'gp_bone': '뼈(골단·골간단)', 'gp_cells': '연골세포', 'gp_vessels': '혈관', 'gp_bonecells': '뼈모·뼈파괴세포', 'gp_adult': '성인(닫힌 성장판)', 'renal_capsule_layer': '피막(뒤쪽 겉면)', 'renal_cortex_layer': '겉질', 'renal_medulla_layer': '속질(피라밋)', 'renal_collecting': '술잔·깔때기·요관', 'renal_sinus': '콩팥굴 지방', 'a_injury': 'A 내피 손상', 'b_fatty_streak': 'B 지방줄무늬', 'c_fibrous_plaque': 'C 섬유판', 'd_complicated': 'D 복합 병변',   # 05-E 죽상경화
    'inflammation': '① 응고·염증기', 'formation': '② 조직 형성기', 'remodeling': '③ 조직 성숙기',
    'vessel': '모세혈관 벽(내피·치밀결합·바닥막)', 'germ': '생식세포(정조세포 → 정자)', 'tertiary': '삼차난포', 'after_ovulation': '배란 뒤(황체·백체)',
    'glands': '샘(점막샘·점막밑샘)', 'nerves': '신경얼기·신경', 'structure': '구조', 'primordial': '원시난포', 'primary': '일차난포', 'secondary': '이차난포',
    'membrane': '세포막', 'nucleus': '핵', 'endomembrane': '내막계(소포체·골지·소포)', 'energy': '에너지(미토콘드리아)', 'digestion': '분해(리소좀·과산화소체)',
    'cytoskeleton': '세포골격', 'ribosomes': '리보솜', 'envelope': '핵막·핵공', 'interior': '핵 안(핵소체·염색질)', 'membranes': '막', 'matrix': '기질',
    'er': '소포체', 'golgi': '골지체', 'vesicles': '소포', 'microtubule': '미세관', 'actin': '액틴', 'intermediate': '중간섬유', 'centriole': '중심소체',
    'pcm': '주변 물질', 'subunits': '소단위', 'chains': '사슬(mRNA·폴리펩타이드)', 'lysosome': '리소좀', 'peroxisome': '과산화소체', 'endocytosis': '세포내이입',
    'exocytosis': '세포외배출', 'bilayer': '인지질 이중층', 'proteins': '막단백질(PDB 구조)', 'arrows': '이동 방향(교육용 화살표)', 'ions': '이온(표시용 구)',
    'cells': '세포', 'support': '바닥막·결합조직', 'basal': '바닥층', 'surface': '표면층', 'fibers': '섬유', 'ground': '바탕질', 'plasma': '혈장', 'rbc': '적혈구',
    'wbc': '백혈구', 'platelets': '혈소판', 'connective': '결합조직', 'vessels': '혈관·림프관', 'neurons': '뉴런', 'glia': '신경아교세포', 'sheaths': '신경막',
    'axons': '축삭·말이집', 'axon': '축삭', 'myelin': '말이집(수초)', 'airway': '기도(세기관지·폐포관)', 'alveoli': '폐포', 'membrane_layers': '호흡막 층', 'spaces': '공간(공기·혈액)',
    'nephron0': '피질네프론', 'nephron1': '수질옆네프론', 'collecting': '집합관', 'reference': '기준면', 'glomerulus': '사구체', 'capsule': '보우만주머니',
    'tubules': '세관(토리쪽·먼쪽)', 'jga': '사구체곁장치', 'podocytes': '발세포', 'barrier': '여과장벽', 'artery': '근육형 동맥', 'vein': '정맥', 'arteriole': '세동맥',
    'venule': '세정맥', 'continuous': '연속모세혈관', 'fenestrated': '창모세혈관', 'sinusoid': '굴모세혈관', 'blood': '혈액', 'pre': '시냅스전', 'cleft': '시냅스 틈',
    'post': '시냅스후', 'muscle': '근육', 'nerve': '신경', 'endplate': '운동종판', 'filaments': '필라멘트', 'bands': '띠·선', 'core': '창자융모 속·창자샘',
    'epithelium': '상피', 'layers': '층', 'nerves': '신경얼기', 'structure': '구조', 'cortex': '겉질', 'medulla': '수질', 'zones': '층(대)', 'follicles': '소포',
    'islet': '섬', 'exocrine': '외분비 샘꽈리', 'pulp': '속질', 'compact': '치밀골', 'spongy': '해면골·골수', 'epidermis': '표피', 'dermis': '진피',
    'hypodermis': '피하조직', 'appendages': '부속기(털·샘)', 'receptors': '감각수용체', 'tubule': '정세관', 'interstitium': '간질', 'primordial': '원시난포',
    'primary': '일차난포', 'secondary': '이차난포', 'graafian': '성숙난포', 'maternal': '모체 쪽', 'fetal': '태아 쪽', 'ribbon': '주사슬(리본)',
    'spacefill': '원자(공간 채움)', 'ligands': '결합 분자', 'ballstick': '공-막대', 'lymph': '림프모세혈관', 'intermediate_layer': '중간층',
}
HIDDEN = {'spacefill'}
OPACITY = {'surface': 0.5}
GROUP_KO = {'protein': '단백질', 'pump': '펌프', 'channel': '이온통로', 'transporter': '운반체', 'hormone': '호르몬', 'immune': '면역 분자', 'receptor': '수용체',
            'enzyme': '효소', 'contractile': '근수축 단백질', 'small': '작은 분자', 'ion': '이온', 'drug': '약물 분자'}


def _struct(sid, ko, en, layer, nodes, asset, tris, parent, origin, verif, concept=None, go=None, notes=None, extra=None):
    s = {'anatomical_id': sid, 'name_ko': ko, 'name_en': en, 'aliases': [], 'fma_id': None, 'uberon_id': None, 'concept_id': concept, 'go_id': go,
         'anatomical_system': None, 'anatomical_group': layer, 'layer_groups': [layer], 'parent_id': parent, 'children': [],
         'objects': [{'asset_id': asset, 'node': n} for n in nodes], 'asset_ids': [asset], 'element_file_ids': [], 'triangle_count': tris,
         'model_status': 'AVAILABLE', 'selectable': True, 'internal_structure_available': False, 'source': origin, 'license': '', 'verification_status': verif,
         'laterality': None, 'region': None, 'flags': [], 'kind': 'model'}
    if notes:
        s['notes'] = notes
    if extra:
        s.update(extra)
    return s


def build(idx, concepts):
    specs = common.jload(os.path.join(SPEC, 'model_specs.json'))
    by = {}
    for kind, key, level_default in (('organelles', 'organelles', 'ORGANELLE'), ('membrane', 'membrane', 'MEMBRANE'), ('tissues', 'tissues', 'TISSUE'),
                                     ('units', 'units', 'FUNCTIONAL_UNIT'), ('molecules', 'molecules', None)):
        path = os.path.join(B05C, f'{kind}_report.json')
        if not os.path.exists(path):
            continue
        reps = {r['id']: r for r in common.jload(path)['models'] if 'error' not in r}
        for sp in specs[key]:
            r = reps.get(sp['id'])
            if r:
                by[sp['id']] = (kind, sp, r, level_default)
    models = []
    for mid, (kind, sp, r, level_default) in by.items():
        asset = 'micro-' + mid.replace('.', '-').replace('_', '-')
        is_mol = kind == 'molecules'
        is_pdb = is_mol and sp.get('pdb')
        is_ccd = is_mol and sp.get('ccd')
        origin = 'EXPERIMENTAL_STRUCTURE' if is_pdb else ('EXPERIMENTAL_STRUCTURE' if is_ccd else 'PROCEDURAL_CONCEPTUAL')
        if is_ccd:
            origin = 'REFERENCE_COORDINATES'     # CCD 이상(ideal) 좌표: 실험 구조가 아니라 표준 기하
        verif = 'SOURCE_CONFIRMED' if is_mol else 'EXPERT_REVIEW_PENDING'
        src = ('RCSB PDB ' + sp['pdb'] + ' (mmCIF, CC0)') if is_pdb else (('PDB Chemical Component Dictionary ' + sp['ccd'] + ' (이상 좌표, CC0)') if is_ccd
                                                                         else 'NURSE FLOW 절차 모델(직접 제작)')
        if mid == 'mem.plasma_membrane_transport':
            origin = 'PROCEDURAL_CONCEPTUAL'
            src = 'NURSE FLOW 절차 모델 + 막단백질 표면은 RCSB PDB 실험 구조(3KDP·7WMV·4PYP·1FQY·6LQA·2R9R·5GJV, CC0)'
        if sp.get('origin'):                          # 05-G: 실제 영상 기반(HRA) 모델
            origin, src = sp['origin'], sp['source']
        level = sp.get('level') or level_default or ('MOLECULAR_COMPLEX' if is_pdb else 'MOLECULE')
        structs = []
        layers = []
        for p in r['parts']:
            sid = f"{mid}.{p['part']}"
            lay = p['layer']
            if lay not in layers:
                layers.append(lay)
            go_rec = idx.get((p.get('go') or '').lower()) if p.get('go') else None
            notes = None
            if p.get('instances'):
                notes = f"반복 구조 {p['instances']}개(GPU 인스턴싱). " + ('교육용 배열 — 실제 세포 수·밀도가 아니다.' if p.get('cell_id') else '')
            if p.get('pdb_id'):
                notes = (notes or '') + f"실제 구조: PDB {p['pdb_id']} 표면(근사). 막 안 높이·방향은 교육용 배치(막 배치 데이터 미사용)."
            extra = {}
            if p.get('cell_id'):
                extra['cell_id'] = p['cell_id']
            if p.get('transport'):
                extra['transport'] = p['transport']
            nodes = p['nodes']
            structs.append(_struct(sid, p['ko'] or p['part'], p.get('en') or p['part'], lay, nodes, asset, p.get('triangles', 0), mid,
                                   src, f"{origin} · {verif}", go_rec['anatomical_id'] if go_rec else None,
                                   (go_rec.get('external_ids') or {}).get('go') if go_rec else None, notes, extra))
        reg = idx.get((sp.get('uberon') or sp.get('go') or sp.get('en', '')).lower())
        meta = r.get('molecule_meta') or {}
        unp = [u for u in meta.get('uniprot_from_mmcif', []) if re.match(r'^[OPQ][0-9][A-Z0-9]{3}[0-9]$|^[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2}$', u)]
        feats = []
        if is_pdb:
            feats = [f"PDB {sp['pdb']} 실험 구조(CC0)", f"원자 {meta.get('atoms_model1', 0):,}개 · 사슬 {len(meta.get('chains', []))}개",
                     f"크기 약 {' × '.join(str(x) for x in meta.get('size_nm', []))} nm", '정적 구조: 결합·활성화 과정(분자 동역학)을 계산하지 않음']
            if sp.get('note'):
                feats.append(sp['note'])
        elif is_ccd:
            feats = [f"PDB CCD {sp['ccd']} 이상 좌표(표준 기하, 실험 구조 아님)", f"화학식 {meta.get('formula')}", '공간 채움 구는 판데르발스 반지름 표시']
            if sp.get('note'):
                feats.append(sp['note'])
        elif sp.get('origin') == 'IMAGING_DERIVED':
            feats = ['실제 영상 기반 참조 장기(HRA, CC BY 4.0)', '전신 Atlas와 다른 사람의 모델(좌표 정합 안 함, 독립 장면)', sp.get('note', '')]
        else:
            feats = ['교육용 개념 모델(절차 생성): 형태·배열·개수는 단순화', '실제 장기 안 위치에 맞춰 놓은 것이 아니라 독립 확대 장면']
            if sp.get('note'):
                feats.append(sp['note'])
        root = _struct(mid, sp['ko'], sp.get('en', sp['ko']), layers[0] if layers else 'structure', [], asset, r['triangles'], None, src, f"{origin} · {verif}",
                       reg['anatomical_id'] if reg else None, None, ' · '.join(feats))
        root['kind'] = 'group'
        root['children'] = [s['anatomical_id'] for s in structs]
        root['objects'] = [o for s in structs for o in s['objects']]
        root['layer_groups'] = layers
        root['leaf_count'] = len(structs)
        unit = sp.get('unit', 'µm')
        if is_mol:
            scale = {'nm_per_m': 1.0 if is_pdb else 0.1}
        elif unit == 'nm':
            scale = {'nm_per_m': sp['um_per_m']}
        elif unit == 'Å':
            scale = {'nm_per_m': sp['um_per_m'] / 10}
        else:
            scale = {'um_per_m': sp['um_per_m']}
        anchors = []
        for a in r.get('anchors', []):
            anchors.append({'anchor_id': a['anchor_id'], 'scene_id': 'micro:' + mid, 'anatomical_id': mid, 'object': {'asset_id': asset, 'node': a['node']},
                            'object_id': f"{asset}/{a['node']}", 'name_ko': a['name_ko'], 'name_en': a['kind'], 'position': a['position'],
                            'coordinate_space': 'object_local', 'optional_direction': None, 'interaction_kind': a['kind'],
                            'verification_status': 'CONCEPTUAL (교육용 상호작용 지점, 해부학 검증 아님)', 'notes': a.get('note', '')})
        models.append({'id': mid, 'level': level, 'group': sp.get('group') or kind, 'group_ko': GROUP_KO.get(sp.get('group'), ''), 'ko': sp['ko'],
                       'en': sp.get('en', sp['ko']), 'systems': sp.get('systems', []),
                       'asset': {'asset_id': asset, 'url': ASSET_BASE + r['file'], 'bytes': r['file_size'], 'triangles': r['triangles'],
                                 'triangles_drawn': r.get('triangles_drawn')},
                       'structures': [root] + structs, 'layers': layers,
                       'layer_ko': {l: ('분자 표면(근사)' if (is_mol and l == 'surface') else LAYER_KO.get(l, l)) for l in layers},
                       'hidden_layers': [l for l in layers if (l in HIDDEN and len(layers) > 1) or l in sp.get('hidden_layers', [])],
                       'layer_opacity': {**{l: OPACITY[l] for l in layers if l in OPACITY}, **sp.get('layer_opacity', {})},
                       'assembly': sp.get('builder') == 'assembly',
                       'scale': scale, 'model_origin': origin, 'verification': verif, 'condition': sp.get('condition', 'NORMAL'), 'registry_id': reg['anatomical_id'] if reg else None,
                       'parents': sp.get('parents', []), 'mechanisms': sp.get('mechanisms', []), 'features': feats, 'anchors': anchors,
                       'pdb_id': sp.get('pdb'), 'ccd_id': sp.get('ccd'), 'uniprot': unp, 'molecule_meta': meta, 'source_label': src,
                       'license': sp['license'] if sp.get('license') else 'CC0 원본(RCSB PDB) → 프로젝트 가공(CC-BY-4.0 표기)' if is_mol else 'CC-BY-4.0 (프로젝트 제작)',
                       'credits': ('분자 구조: RCSB PDB (rcsb.org, CC0) — ' + (f"PDB {sp['pdb']} 원저자 구조" if is_pdb else f"Chemical Component Dictionary {sp['ccd']}")
                                   + '. Berman et al. (2000) Nucleic Acids Res. 28:235. 표면은 원자 반지름 기반 근사. 색은 교육용.') if is_mol else None,
                       'animations': r['params'].get('animations', False), 'file_size': r['file_size'], 'triangles': r['triangles'],
                       'triangles_drawn': r.get('triangles_drawn'), 'seed': r.get('seed'), 'params': {k: v for k, v in r['params'].items() if k in ('um_per_m', 'seed', 'builder', 'w', 'd')},
                       'instanced_nodes': r.get('instanced_nodes', {})})
        if sp.get('credits'):
            models[-1]['credits'] = sp['credits']
        if models[-1]['credits'] is None:
            models[-1].pop('credits')
    # 상위 → 하위 연결(children)
    ids = {m['id'] for m in models}
    atlas_ids = set()
    try:
        atlas_ids = {s['anatomical_id'] for s in common.jload(os.path.join(ROOT, 'content', 'anatomy', 'atlas', 'structures.json'))['structures']}
    except FileNotFoundError:
        pass
    for m in models:
        m['parents'] = [p for p in m['parents'] if (p.startswith('atlas:') and p[6:] in atlas_ids) or (not p.startswith('atlas:'))]
    return models
