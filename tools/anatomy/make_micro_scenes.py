# STEP 05-C: 미세 구조 Explorer 장면·카탈로그 만들기 (개발 도구, 수업 범위 밖)
# 입력: tools/anatomy/micro/*_specs.json, tools/out/b05c/*_report.json(공장 보고), Registry
# 출력: content/anatomy/micro/index.json (Explorer 미세 구조 목록)
#       content/anatomy/micro/scenes/<id>.json, <id>.structures.json (Explorer ?scene=micro&id=<id>)
#       content/anatomy/micro/catalog.json (MICRO_ANATOMY_CATALOG: 미세 구조 공통 규격)
# 원칙: Registry 개념(CL·GO·UBERON)과는 이름이 정확히 같을 때만 잇는다(REGISTRY_NAME_MATCH). 외부 ID를 만들지 않는다.
#       모델 출처(model_origin)와 검증 상태(verification)를 따로 적는다.
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
MICRO = os.path.join(ROOT, 'content', 'anatomy', 'micro')
SPEC = os.path.join(ROOT, 'tools', 'anatomy', 'micro')
B05C = os.path.join(ROOT, 'tools', 'out', 'b05c')
ASSET_BASE = 'assets/anatomy/micro/'

PART_KO = {
    'membrane': '세포막', 'cell_body': '세포 몸통', 'nucleus': '핵', 'nucleolus': '핵소체', 'chromatin': '염색질', 'mitochondria': '미토콘드리아',
    'rough_er': '거친면소포체', 'ribosomes': '리보솜', 'golgi': '골지체', 'lysosomes': '리소좀', 'peroxisomes': '과산화소체', 'vesicles': '소포',
    'granules': '과립', 'lipid_droplets': '지방 방울', 'lipid_droplet': '지방 방울', 'microvilli': '미세융모', 'cilia': '섬모',
    'mucus_granules': '점액 과립', 'melanin_granules': '멜라닌 과립', 'contractile_filaments': '수축 필라멘트(액틴·미오신 근사)',
    'soma': '신경세포체', 'dendrites': '가지돌기', 'axon_hillock': '축삭둔덕', 'axon': '축삭', 'myelin_sheath': '말이집(수초)', 'nodes_of_ranvier': '랑비에결절(유수신경결절)',
    'axon_terminals': '축삭말단', 'endfeet': '돌기 끝(혈관발·수초판)', 'sarcolemma': '근육세포막', 'nuclei_peripheral': '가장자리 핵(다핵)',
    'myofibrils_A_band': 'A대(어두운 띠)', 'myofibrils_I_band': 'I대(밝은 띠)', 'intercalated_discs': '사이원반', 'z_lines': 'Z선', 'nuclei': '핵(여러 개)',
    'cytoskeleton': '세포골격(미세관 고리)', 'primary_processes': '1차 돌기', 'foot_processes_pedicels': '발돌기', 'head_nucleus': '머리(핵)',
    'acrosome': '첨체', 'midpiece': '중간부분', 'mitochondrial_sheath': '미토콘드리아 나선', 'flagellum': '꼬리(편모)', 'zona_pellucida': '투명층(투명대)',
    'corona_radiata_cells': '부챗살관 세포',
    # 08-B1 미생물 개념 모형
    'cell_wall': '세포벽(펩티도글리칸)', 'outer_membrane': '외막(그람음성)', 'mycolic_layer': '미콜산 층(항산성)', 'capsule': '협막',
    'nucleoid': '핵양체(DNA, 막 없음)', 'ribosomes_70s': '리보솜(70S)', 'ribosomes_80s': '리보솜(80S)', 'plasmid': '플라스미드', 'bact_flagellum': '편모',
    'pili': '선모', 'capsid': '캡시드(단백질 껍질)', 'genome': '유전체(핵산)', 'envelope': '외피(지질막)', 'spikes': '외피 돌기(당단백질)',
    'fungal_cell_wall': '세포벽(진균)', 'bud': '출아(싹)', 'vacuole': '액포',
    'neck': '목', 'centriole': '중심소체', 'dendritic_spines': '가지돌기가시',   # 05-C+ 교재 용어(그림 19-4, 신경조직 강의)
}
PART_GO = {'membrane': 'plasma membrane', 'nucleus': 'nucleus', 'nucleolus': 'nucleolus', 'chromatin': 'chromatin', 'mitochondria': 'mitochondrion',
           'rough_er': 'rough endoplasmic reticulum', 'ribosomes': 'ribosome', 'golgi': 'Golgi apparatus', 'lysosomes': 'lysosome',
           'peroxisomes': 'peroxisome', 'microvilli': 'microvillus', 'cilia': 'cilium', 'lipid_droplets': 'lipid droplet', 'lipid_droplet': 'lipid droplet',
           'dendrites': 'dendrite', 'axon': 'axon', 'axon_hillock': 'axon hillock', 'myelin_sheath': 'myelin sheath', 'axon_terminals': 'axon terminus',
           'nodes_of_ranvier': 'node of Ranvier', 'dendritic_spines': 'dendritic spine', 'centriole': 'centriole', 'sarcolemma': 'sarcolemma', 'intercalated_discs': 'intercalated disc', 'z_lines': 'Z disc',
           'acrosome': 'acrosomal vesicle', 'flagellum': 'sperm flagellum', 'zona_pellucida': 'zona pellucida', 'cytoskeleton': 'cytoskeleton',
           'soma': 'neuronal cell body', 'midpiece': 'sperm midpiece', 'nuclei': 'nucleus', 'nuclei_peripheral': 'nucleus', 'head_nucleus': 'nucleus'}
LAYER_OF = {
    'surface': {'membrane', 'cell_body', 'sarcolemma', 'soma', 'zona_pellucida', 'cell_wall', 'outer_membrane', 'mycolic_layer', 'capsule', 'envelope', 'fungal_cell_wall', 'capsid'},
    'nucleus': {'nucleoid', 'genome', 'plasmid', 'nucleus', 'nucleolus', 'chromatin', 'nuclei', 'nuclei_peripheral', 'head_nucleus'},
    'organelles': {'mitochondria', 'rough_er', 'ribosomes', 'golgi', 'lysosomes', 'peroxisomes', 'vesicles', 'lipid_droplets', 'lipid_droplet',
                   'cytoskeleton', 'mitochondrial_sheath', 'ribosomes_70s', 'ribosomes_80s', 'vacuole'},
}
LAYER_KO = {'surface': '세포 표면(막)', 'nucleus': '핵', 'organelles': '세포소기관', 'specialized': '세포 특수 구조'}
GROUP_KO = {'blood_immune': '혈액·면역세포', 'tissue': '조직 구성 세포', 'nervous': '신경계 세포', 'organ': '장기 특이 세포'}


def registry_index():
    concepts = common.load_concepts()
    idx = {}
    for c in concepts.values():
        for t in [c.get('name_en')] + list(c.get('synonyms_en') or []):
            if t:
                idx.setdefault(t.lower(), c)
    return concepts, idx


def layer_of(part):
    for k, v in LAYER_OF.items():
        if part in v:
            return k
    return 'specialized'


def cell_scenes(specs, report, idx):
    rep = {r['id']: r for r in report['models'] if 'error' not in r}
    out = []
    for c in specs['cells']:
        r = rep.get(c['id'])
        if not r:
            continue
        reg = idx.get(c['cl_name'].lower()) if c.get('cl_name') else None
        aid = c['id']
        asset = 'micro-' + c['id'].replace('.', '-')
        structs = []
        layer_parts = {}
        for p in r['parts']:
            part = p['part']
            go = idx.get(PART_GO.get(part, '').lower()) if PART_GO.get(part) else None
            sid = f"{aid}.{part}"
            lay = layer_of(part)
            layer_parts.setdefault(lay, []).append(sid)
            ko = PART_KO.get(part, part)
            if part == 'rough_er' and aid.startswith('cell.neuron'):
                ko = '호색소물질(니슬소체 · 거친면소포체)'   # 05-C+ 신경조직 강의 p5
            if part == 'granules':
                ko = {'cell.neutrophil': '특수과립', 'cell.eosinophil': '호산성 과립', 'cell.basophil': '호염기성 과립', 'cell.mast_cell': '히스타민 과립',
                      'cell.nk_cell': '세포독성 과립', 'cell.pancreatic_alpha': '글루카곤 과립', 'cell.pancreatic_beta': '인슐린 과립',
                      'cell.pancreatic_delta': '소마토스타틴 과립', 'cell.type2_pneumocyte': '층판소체(표면활성제)', 'cell.chief': '효소원 과립',
                      'cell.parafollicular': '칼시토닌 과립', 'cell.melanocyte': '멜라닌소체', 'cell.platelet': '혈소판 과립'}.get(aid, '과립')
            structs.append({'anatomical_id': sid, 'name_ko': ko, 'name_en': part.replace('_', ' '), 'aliases': [], 'fma_id': None, 'uberon_id': None,
                            'concept_id': go['anatomical_id'] if go else None, 'go_id': (go.get('external_ids') or {}).get('go') if go else None,
                            'anatomical_system': None, 'anatomical_group': lay, 'layer_groups': [lay], 'parent_id': aid, 'children': [],
                            'objects': [{'asset_id': asset, 'node': p['node']}], 'asset_ids': [asset], 'element_file_ids': [], 'triangle_count': p['triangles'],
                            'model_status': 'AVAILABLE', 'selectable': True, 'internal_structure_available': False, 'source': 'NURSE FLOW 절차 모델(직접 제작)',
                            'license': 'CC-BY-4.0 (프로젝트 제작, 출처 표기)', 'verification_status': 'PROCEDURAL_CONCEPTUAL · EXPERT_REVIEW_PENDING',
                            'laterality': None, 'region': None, 'flags': [], 'kind': 'model'})
        root = {'anatomical_id': aid, 'name_ko': c['ko'], 'name_en': c['en'], 'aliases': [], 'fma_id': None, 'uberon_id': None,
                'concept_id': reg['anatomical_id'] if reg else None, 'anatomical_system': (c['systems'] or [None])[0], 'anatomical_group': 'surface',
                'layer_groups': sorted(layer_parts), 'parent_id': None, 'children': [s['anatomical_id'] for s in structs],
                'objects': [o for s in structs for o in s['objects']], 'asset_ids': [asset], 'element_file_ids': [], 'triangle_count': r['triangles'],
                'model_status': 'AVAILABLE', 'selectable': True, 'internal_structure_available': True, 'source': 'NURSE FLOW 절차 모델(직접 제작)',
                'license': 'CC-BY-4.0 (프로젝트 제작, 출처 표기)', 'verification_status': 'PROCEDURAL_CONCEPTUAL · EXPERT_REVIEW_PENDING',
                'laterality': None, 'region': None, 'flags': [], 'kind': 'group', 'leaf_count': len(structs),
                'notes': ' · '.join(c.get('features', []))}
        out.append({'id': aid, 'level': 'CELL', 'group': c['group'], 'ko': c['ko'], 'en': c['en'], 'systems': c['systems'],
                    'asset': {'asset_id': asset, 'url': ASSET_BASE + r['file'], 'bytes': r['file_size'], 'triangles': r['triangles']},
                    'structures': [root] + structs, 'layers': [l for l in ['surface', 'nucleus', 'organelles', 'specialized'] if l in layer_parts],
                    'scale': {'um_per_m': r['um_per_m'], 'real_size_um': c['size_um']},
                    'model_origin': 'PROCEDURAL_CONCEPTUAL', 'verification': 'EXPERT_REVIEW_PENDING', 'registry_id': reg['anatomical_id'] if reg else None,
                    'cl_id': (reg.get('external_ids') or {}).get('cl') if reg else None, 'seed': r['seed'], 'features': c.get('features', []),
                    'parts': r['parts'], 'file_size': r['file_size'], 'triangles': r['triangles']})
    return out


def three_name(n):
    """Three.js GLTFLoader가 노드 이름에 적용하는 규칙(PropertyBinding.sanitizeNodeName): 공백 → _, [ ] . : / 제거.
    구조 → 노드 연결(asset:node)은 불러온 뒤의 이름으로 적어야 한다."""
    return re.sub(r'[\[\]\.:/]', '', re.sub(r'\s', '_', n))


def write_scene(m, extra_views=None):
    sid = m['id']
    for s in m['structures']:
        for o in s['objects']:
            o['node'] = three_name(o['node'])
    for a in m.get('anchors', []):
        a['object']['node'] = three_name(a['object']['node'])
        a['object_id'] = a['object']['asset_id'] + '/' + a['object']['node']
    scale = m['scale']
    scale_note = (f"독립 확대 장면 · 1 장면 m = 실제 {scale['um_per_m']:g} µm" if 'um_per_m' in scale else
                  f"독립 확대 장면 · 1 장면 m = 실제 {scale['nm_per_m']:g} nm")
    if scale.get('real_size_um'):
        scale_note += f" · 실제 크기 약 {scale['real_size_um']:g} µm"
    scene = {
        'scene_id': 'micro:' + sid, 'scene_name': f"{m['ko']} — {m['en']}", 'level': m['level'], 'anatomical_system': (m['systems'] or ['multiple'])[0],
        'description': '; '.join(m.get('features', [])), 'coordinate_system': {'up': '+Y', 'front': '+Z', 'unit': 'm (장면 배율 따로)'},
        'object_mapping': f'content/anatomy/micro/scenes/{sid}.structures.json', 'anchors': f'content/anatomy/micro/scenes/{sid}.anchors.json',
        'source': m.get('source_label', 'NURSE FLOW 절차 모델(Blender, 매개변수·seed 기록)'), 'license': m.get('license', 'CC-BY-4.0 (프로젝트 제작)'),
        'credits': m.get('credits', '미세 구조 모델: NURSE FLOW 3D 절차 모델(교육용 개념 모델, PROCEDURAL_CONCEPTUAL). 형태·크기는 교과서 일반 수치를 단순화했으며 현미경 영상에서 만든 것이 아니다. 색은 교육용 의사색(염색 색 아님). 전문가 검토 전.'),
        'lighting': 'soft', 'background': '#eef1f5',
        'ui': {'tree': 'lazy', 'region_folders': False, 'fit_on_start': True, 'micro': True},
        'micro': {'id': sid, 'level': m['level'], 'scale_note': scale_note, 'model_origin': m['model_origin'], 'verification': m['verification'],
                  'magnification_note': m.get('magnification_note', '실제 장기 내부 위치에 맞춰 놓은 것이 아니라 따로 확대한 장면이다.')},
        'assets': [{'asset_id': a['asset_id'], 'url': a['url'], 'load': 'lazy', 'layers': m['layers'], 'bytes': a.get('bytes'), 'triangles': a.get('triangles')}
                   for a in ([m['asset']] + m.get('extra_assets', []))],
        'layers': [{'id': l, 'name_ko': m.get('layer_ko', {}).get(l, LAYER_KO.get(l, l)), 'groups': [l], 'visible': l not in m.get('hidden_layers', []),
                    'opacity': m.get('layer_opacity', {}).get(l, 1.0), 'system': None,
                    'structures': sum(1 for s in m['structures'] if l in s['layer_groups'] and s['kind'] == 'model')} for l in m['layers']],
        'default_camera': {'position': [0, 0.6, 3.2], 'target': [0, 0, 0], 'fov': 40},
        'views': [{'id': 'whole', 'name_ko': '전체', 'targets': 'loaded', 'direction': 'iso'}] + (extra_views or []),
        'directions': [{'id': 'front', 'name_ko': '앞'}, {'id': 'back', 'name_ko': '뒤'}, {'id': 'left', 'name_ko': '왼쪽'}, {'id': 'right', 'name_ko': '오른쪽'},
                       {'id': 'top', 'name_ko': '위'}, {'id': 'iso', 'name_ko': '사선'}],
        'labels': {'default_mode': 'both', 'default_scope': 'selected', 'major': []},
    }
    os.makedirs(os.path.join(MICRO, 'scenes'), exist_ok=True)
    common.jdump(os.path.join(MICRO, 'scenes', sid + '.json'), scene)
    common.jdump(os.path.join(MICRO, 'scenes', sid + '.structures.json'), {'system': 'micro', 'generated_by': 'tools/anatomy/make_micro_scenes.py',
                                                                            'structures': m['structures']}, compact=True)
    common.jdump(os.path.join(MICRO, 'scenes', sid + '.anchors.json'), {'note': '상호작용 지점(물질 이동·결합·이벤트 대상). 위치는 노드 로컬 좌표(m).',
                                                                         'anchors': m.get('anchors', [])})


def main():
    concepts, idx = registry_index()
    models = []
    specs = common.jload(os.path.join(SPEC, 'cell_specs.json'))
    if os.path.exists(os.path.join(B05C, 'cells_report.json')):
        models += cell_scenes(specs, common.jload(os.path.join(B05C, 'cells_report.json')), idx)
    try:
        import micro_scenes_extra   # 조직·기능 단위·세포소기관·막·분자 장면 (make_micro_scenes_extra.py)
        models += micro_scenes_extra.build(idx, concepts)
    except ImportError:
        pass
    # 규모 연결: 조직·기능 단위가 쓰는 세포 → 그 세포의 상위, 그리고 모든 모델의 하위 목록
    by_id = {m['id']: m for m in models}
    for m in models:
        for s in m['structures']:
            cid = s.get('cell_id')
            if cid and cid in by_id and m['id'] not in by_id[cid].setdefault('parents', []):
                by_id[cid]['parents'].append(m['id'])
    for m in models:
        m['children'] = sorted({x['id'] for x in models if m['id'] in x.get('parents', [])})
    # 05-C+: 교재·강의 대조 결과(tools/references/make_evidence_registry.py가 만든 evidence.json)를 붙인다
    ev_path = os.path.join(MICRO, 'evidence.json')
    EV = common.jload(ev_path)['models'] if os.path.exists(ev_path) else {}
    for m in models:
        m['checks'] = (EV.get(m['id']) or {}).get('verification_checks', ['EXPERT_REVIEW_PENDING'])
        m['condition'] = m.get('condition') or 'NORMAL'
    for m in models:
        write_scene(m, m.get('views'))
    index = {'generated_by': 'tools/anatomy/make_micro_scenes.py',
             'note': '미세 구조 모델 목록(Explorer ?scene=micro&id=<id>). 모두 독립 확대 장면이다. model_origin과 verification을 따로 적는다.',
             'levels': ['ORGAN_PART', 'TISSUE', 'FUNCTIONAL_UNIT', 'CELL', 'ORGANELLE', 'MEMBRANE', 'MOLECULAR_COMPLEX', 'MOLECULE'],
             'models': [{'id': m['id'], 'level': m['level'], 'group': m.get('group'), 'group_ko': GROUP_KO.get(m.get('group'), m.get('group_ko', '')),
                         'ko': m['ko'], 'en': m['en'], 'systems': m['systems'], 'model_origin': m['model_origin'], 'verification': m['verification'],
                         'checks': m['checks'], 'condition': m['condition'],
                         'registry_id': m.get('registry_id'), 'parents': m.get('parents', []), 'children': m.get('children', []),
                         'mechanisms': m.get('mechanisms', []), 'bytes': m['asset'].get('bytes'), 'triangles': m['asset'].get('triangles')}
                        for m in models]}
    common.jdump(os.path.join(MICRO, 'index.json'), index)
    print('micro models', len(models), 'registry-linked', sum(1 for m in models if m.get('registry_id')))


if __name__ == '__main__':
    main()
