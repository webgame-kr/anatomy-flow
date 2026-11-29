# Explorer 전신 시범 장면 만들기 (STEP 05-A, 개발 도구 — 수업 범위 밖)
# 입력: content/anatomy/registry (전신 Registry), content/assets/manifest.json
# 출력: content/anatomy/whole-body/scene.json, structures.json, anchors.json(빈 목록)
# - 구조 ID는 Registry anatomical_id를 그대로 쓴다(기존 cv.*·reg.* 유지). 자산 노드가 직접 연결된 구조만 선택할 수 있다.
# - 처음에는 일부만 불러오고 나머지는 레이어를 켤 때 불러온다(지연 로딩). 서로 다른 라이선스 자산은 별도 파일 그대로다.
# - Play가 쓰는 cardiovascular/scene.json은 바꾸지 않는다.
# 실행: python tools/anatomy/make_whole_body_scene.py
import glob
import os
from common import ROOT, REG, jdump, jload, load_concepts

OUT = os.path.join(ROOT, 'content', 'anatomy', 'whole-body')
# (asset_id, layer, initial)
ASSETS = [
    ('bp3d-cv-heart', 'cardiovascular', True), ('bp3d-cv-aorta', 'cardiovascular', True), ('bp3d-cv-vena-cava', 'cardiovascular', True),
    ('bp3d-cv-pulmonary-vessels', 'cardiovascular', False), ('bp3d-cv-systemic-vessels', 'cardiovascular', False), ('bp3d-reg-carotid-branch', 'cardiovascular', False),
    ('za-resp-lung-lobes', 'respiratory', True), ('bp3d-cv-lungs-airways', 'airways', False),
    ('bp3d-rep-brain', 'nervous', True), ('bp3d-reg-brainstem-spinal', 'nervous', True), ('za-reg-nerves-thyroid', 'nerves_endocrine_za', False),
    ('bp3d-rep-digestive', 'digestive', True), ('bp3d-reg-pancreas', 'digestive', True),
    ('bp3d-reg-kidneys-adrenals', 'urinary_endocrine', True), ('bp3d-rep-spleen', 'lymphatic', True),
    ('bp3d-reg-diaphragm', 'musculoskeletal', True), ('bp3d-rep-musculoskeletal', 'musculoskeletal', False), ('bp3d-rib-cage', 'musculoskeletal', False),
    ('bp3d-body-skin', 'body', False),
]
LAYERS = [
    ('body', '인체 외형', 'Body outline', False, 0.12), ('cardiovascular', '심혈관', 'Cardiovascular', True, 1), ('respiratory', '허파(폐엽, Z-Anatomy)', 'Lungs (lobes)', True, 0.55),
    ('airways', '기관지·폐 혈관(BodyParts3D)', 'Airways', False, 1), ('nervous', '뇌·숨뇌·척수 일부', 'CNS', True, 1),
    ('nerves_endocrine_za', '미주신경·교감신경줄기·갑상샘(Z-Anatomy)', 'Nerves/thyroid (Z-Anatomy)', False, 1), ('digestive', '소화기', 'Digestive', True, 1),
    ('urinary_endocrine', '콩팥·부신', 'Kidneys/adrenals', True, 1), ('lymphatic', '지라', 'Spleen', True, 1), ('musculoskeletal', '뼈·근육·가로막', 'Bones/muscles', True, 1),
]


def main():
    manifest = {a['asset_id']: a for a in jload(os.path.join(ROOT, 'content', 'assets', 'manifest.json'))['assets']}
    allc = load_concepts()
    layer_of = {a: l for a, l, _ in ASSETS}
    node_elements = {}       # (asset_id, node) → BodyParts3D element file ID (자산 meta)
    node_tris = {}
    for mp in glob.glob(os.path.join(ROOT, 'assets', '**', '*.meta.json'), recursive=True):
        m = jload(mp)
        for node, fjs in (m.get('element_file_ids') or {}).items() if isinstance(m.get('element_file_ids'), dict) else []:
            node_elements[(m.get('asset_id'), node)] = fjs
        for p in m.get('parts') or []:
            node_tris[(m.get('asset_id'), p.get('id'))] = p.get('triangles')
    structs = []
    for c in allc.values():
        objs = [n for n in (c.get('asset_nodes') or []) if n['node'] and n['asset_id'] in layer_of and n['how'] in ('BP3D_PART_CONCEPT', 'Z_ANATOMY_NODE_NAME', 'LEGACY_REGISTRY')]
        if not objs:
            continue
        uniq = []
        for o in objs:
            if not any(u['asset_id'] == o['asset_id'] and u['node'] == o['node'] for u in uniq):
                uniq.append({'asset_id': o['asset_id'], 'node': o['node']})
        asset_ids = sorted({o['asset_id'] for o in uniq})
        lic = sorted({manifest[a]['license'] for a in asset_ids})
        structs.append({
            'anatomical_id': c['anatomical_id'], 'name_ko': c['name_ko'] or c['name_en'], 'name_en': c['name_en'],
            'aliases': (c['synonyms_ko'] + c['synonyms_en'])[:8], 'fma_id': (c['fma_id'] or '').replace(':', '') or None, 'uberon_id': c['uberon_id'],
            'anatomical_system': (c['anatomical_systems'] or ['unassigned'])[0], 'anatomical_group': layer_of[asset_ids[0]],
            'parent_id': None, 'children': [], 'objects': uniq, 'asset_ids': asset_ids,
            'element_file_ids': sorted({fj for o in uniq for fj in node_elements.get((o['asset_id'], o['node']), [])}),
            'triangle_count': sum(node_tris.get((o['asset_id'], o['node'])) or 0 for o in uniq) or None,
            'model_status': 'AVAILABLE', 'selectable': True,
            'internal_structure_available': False, 'source': '; '.join(sorted({manifest[a]['attribution'][:80] for a in asset_ids})), 'license': ', '.join(lic),
            'verification_status': 'REGISTRY_LINKED (모델 노드 ↔ 개념, 의학적 검토 전)', 'registry_model_status': c['model_status'],
            'laterality': c['laterality'], 'notes': '전신 Registry에서 생성(tools/anatomy/make_whole_body_scene.py). 이름이 없는 구조는 영문으로 표시.'})
    ids = {s['anatomical_id'] for s in structs}
    for s in structs:
        p = next((x for x in (allc[s['anatomical_id']]['parent_ids'] or []) if x in ids), None)
        s['parent_id'] = p
    for s in structs:
        if s['parent_id']:
            next(x for x in structs if x['anatomical_id'] == s['parent_id'])['children'].append(s['anatomical_id'])
    structs.sort(key=lambda s: (s['anatomical_group'], s['anatomical_id']))
    jdump(os.path.join(OUT, 'structures.json'), {'system': 'whole-body', 'generated_by': 'tools/anatomy/make_whole_body_scene.py', 'source_definition': 'content/anatomy/registry', 'structures': structs})
    jdump(os.path.join(OUT, 'anchors.json'), {'note': '전신 시범 장면에는 아직 Anchor가 없다(STEP 05-D).', 'anchors': []})
    credits = ('3D 모델: BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International (변형: 파트 결합·단위·축 변환·재질) · '
               'Z-Anatomy - The libre 3D atlas of anatomy - CC-BY-SA 4.0 (폐엽·미주신경·교감신경줄기·갑상샘, 별도 파일; BodyParts3D CC-BY-SA 2.1 JP 포함)')
    pick = lambda *names: [s['anatomical_id'] for s in structs if s['name_en'].lower() in names]
    scene = {
        'scene_id': 'whole_body_pilot', 'scene_name': '전신 해부학 시범 (STEP 05-A)', 'anatomical_system': 'multiple',
        'description': '전신 Registry와 실제 모델 연결 시범. 계통마다 대표 장기만 있다(모든 구조가 아님). 의학적 검토 전.',
        'coordinate_system': {'up': '+Y', 'front': '+Z', 'unit': 'm'}, 'unit': 'm',
        'object_mapping': 'content/anatomy/whole-body/structures.json', 'anchors': 'content/anatomy/whole-body/anchors.json',
        'source': 'BodyParts3D 4.0 + Z-Anatomy(별도 파일)', 'license': 'CC-BY-4.0 / CC-BY-SA-4.0 (자산별)', 'credits': credits,
        'lighting': 'soft', 'background': '#eef1f5',
        'assets': [{'asset_id': a, 'url': manifest[a]['url'], 'load': 'initial' if init else 'lazy'} for a, _, init in ASSETS if a in manifest],
        'layers': [{'id': l, 'name_ko': ko, 'name_en': en, 'groups': [l], 'visible': vis, 'opacity': op} for l, ko, en, vis, op in LAYERS],
        'default_camera': {'position': [0.95, 1.25, 1.75], 'target': [0.0, 1.15, 0.05], 'fov': 40},
        'views': [{'id': 'whole', 'name_ko': '전체 보기', 'targets': 'loaded', 'direction': 'front'},
                  {'id': 'chest', 'name_ko': '가슴', 'targets': pick('heart', 'upper lobe of right lung', 'upper lobe of left lung'), 'direction': 'front'},
                  {'id': 'abdomen', 'name_ko': '배', 'targets': pick('liver', 'stomach', 'transverse colon', 'right kidney', 'left kidney'), 'direction': 'front'},
                  {'id': 'head', 'name_ko': '머리', 'targets': pick('brain'), 'direction': 'iso'}],
        'directions': [{'id': 'front', 'name_ko': '정면 (앞)'}, {'id': 'back', 'name_ko': '후면 (뒤)'}, {'id': 'left', 'name_ko': '해부학적 좌측'},
                       {'id': 'right', 'name_ko': '해부학적 우측'}, {'id': 'top', 'name_ko': '위 (상단)'}, {'id': 'iso', 'name_ko': '사선'}],
        'labels': {'default_mode': 'both', 'default_scope': 'major',
                   'major': pick('heart', 'brain', 'liver', 'stomach', 'spleen', 'right kidney', 'left kidney', 'upper lobe of right lung', 'upper lobe of left lung', 'diaphragm', 'aorta')},
    }
    jdump(os.path.join(OUT, 'scene.json'), scene)
    print(f'전신 시범 장면: 자산 {len(scene["assets"])} (처음 {sum(1 for a in scene["assets"] if a["load"] == "initial")}), 구조 {len(structs)}, 레이어 {len(LAYERS)}')


main()
