# STEP 05-B: 전신 Atlas 장면 만들기 (개발 도구, 수업 범위 밖)
#
# 입력: tools/out/b05/library_plan.json · build_state.json (BodyParts3D 패키지 변환 결과)
#       tools/out/b05/za_library_report.json (Z-Anatomy 보완 패키지) · Registry · Z-Anatomy 이름 매핑
#       기존 Z-Anatomy 폐엽 자산(assets/anatomy/respiratory/za-lung-lobes.glb, STEP 05-A)
# 출력: content/anatomy/atlas/{scene,structures,anchors}.json
#       content/anatomy/atlas/library.json (패키지·노드 목록: 매니페스트·보고서·커버리지가 쓴다)
# 원칙
#   - 구조(structure) = Registry 개념 하나. 모델 노드는 "asset:node"로 명시적으로 잇는다.
#   - 상위 구조(그룹)는 Registry PART_OF(영역·전신 개념에서 멈춤)와 좌우 짝(IS_A)에서만 만든다. 파일 이름으로 계층을 만들지 않는다.
#   - Registry에 없는 개념은 만들지 않는다. Z-Anatomy 객체가 매핑되지 않으면 za.<slug> (원본 객체 표시용 내부 ID)로 두고 검토 목록에 남긴다.
#   - 좌우 Z-Anatomy 객체가 양측 개념 하나에 매핑되면 <id>.left / <id>.right 내부 하위 구조를 둔다(외부 ID가 아님).
import collections
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from library_plan import region_of  # noqa: E402  (같은 영역 규칙: 경계 상자 중심, GEOMETRY_DERIVED)

ROOT = common.ROOT
B05 = os.path.join(ROOT, 'tools', 'out', 'b05')
OUT = os.path.join(ROOT, 'content', 'anatomy', 'atlas')
LIB = 'assets/anatomy/library'
BP3D_LICENSE = 'CC-BY-4.0'
BP3D_ATTR = 'BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International'
ZA_LICENSE = 'CC-BY-SA-4.0'
ZA_ATTR = 'Z-Anatomy - The libre 3D atlas of anatomy - CC-BY-SA 4.0 (BodyParts3D CC-BY-SA 2.1 JP 포함)'

# 레이어: id → (이름, 계통, 기본 표시, 기본 투명도)
LAYERS = [
    ('skin', '피부', 'Skin', 'integumentary', True, 0.14),
    ('skeletal', '골격계', 'Skeletal', 'skeletal', True, 1.0),
    ('joints', '관절·연골·인대', 'Joints & ligaments', 'skeletal', False, 1.0),
    ('muscular', '근육계', 'Muscular', 'muscular', False, 1.0),
    ('nervous_cns', '뇌·척수', 'Brain & spinal cord', 'nervous', True, 1.0),
    ('nervous_pns', '말초신경·감각기관', 'Nerves & sense organs', 'nervous', False, 1.0),
    ('heart', '심장', 'Heart', 'cardiovascular', True, 1.0),
    ('vessels', '혈관', 'Blood vessels', 'cardiovascular', False, 1.0),
    ('respiratory', '호흡기계', 'Respiratory', 'respiratory', True, 1.0),
    ('digestive', '소화기계', 'Digestive', 'digestive', True, 1.0),
    ('urinary', '비뇨기계', 'Urinary', 'urinary', True, 1.0),
    ('endocrine', '내분비계', 'Endocrine', 'endocrine', True, 1.0),
    ('lymphatic', '림프·면역계 (지라·가슴샘·편도)', 'Lymphoid organs', 'lymphatic_immune', True, 1.0),
    ('lymph_nodes', '림프절 (Z-Anatomy 위치 표시 형상)', 'Lymph nodes (schematic)', 'lymphatic_immune', False, 1.0),
    ('reproductive', '생식계 (남성 모델)', 'Reproductive (male model)', 'reproductive', False, 1.0),
    ('alternates', '대체 표면 (겹침, 기본 숨김)', 'Alternate composite surfaces', None, False, 1.0),
]
SYSTEM_LAYER = {'integumentary': 'skin', 'skeletal': 'skeletal', 'muscular': 'muscular', 'respiratory': 'respiratory',
                'digestive': 'digestive', 'urinary': 'urinary', 'endocrine': 'endocrine', 'lymphatic_immune': 'lymphatic',
                'reproductive': 'reproductive'}
REGION_KO = {'head_neck': '머리·목', 'thorax': '가슴', 'abdomen': '배', 'pelvis': '골반·샅', 'upper_limb': '팔', 'lower_limb': '다리', 'whole': '전신'}
BROAD = {'ana.anatomical_structure', 'ana.organism_subdivision', 'ana.multicellular_organism', 'ana.body_proper', 'ana.whole_body'}


def layer_of_element(r):
    if 'COMPOSITE_SURFACE' in r['flags']:
        return 'alternates'
    t = r['tissue']
    if r['system'] == 'cardiovascular':
        return 'heart' if t == 'heart' else 'vessels'
    if r['system'] == 'nervous':
        return 'nervous_cns' if t in ('cns', 'csf') else 'nervous_pns'
    if r['system'] == 'skeletal':
        return 'joints' if t in ('ligament', 'cartilage') else 'skeletal'
    return SYSTEM_LAYER.get(r['system'], 'digestive')


def gltf_box_mm(b):
    (x0, y0, z0), (x1, y1, z1) = b
    return [[x0 / 1000, z0 / 1000, -y1 / 1000], [x1 / 1000, z1 / 1000, -y0 / 1000]]


def main():
    plan = common.jload(os.path.join(B05, 'library_plan.json'))
    state = common.jload(os.path.join(B05, 'build_state.json'))['packages']
    za = common.jload(os.path.join(B05, 'za_library_report.json'))
    zmap = {l['object']: l for l in common.jload(os.path.join(common.REG, 'mappings', 'z_anatomy.json'))['links']}
    concepts = common.load_concepts()
    rows = plan['elements']

    def norm(t):
        t = (t or '').lower()
        t = re.sub(r'\s*\((i|ii|iii|iv|v|vi|vii|viii|ix|x|xi|xii)\)', '', t)
        t = t.replace('(', '').replace(')', '').replace('-', '').replace(',', '')
        return re.sub(r'\s+', ' ', t).strip()
    by_name = {}
    for c in concepts.values():
        for t in [c.get('name_en')] + list(c.get('synonyms_en') or []):
            k = norm(t)
            if k and k not in by_name:
                by_name[k] = c['anatomical_id']

    assets, nodes = [], []           # 자산 목록, 노드 목록(구조 연결 전)
    for p in plan['packages']:
        st = state.get(p['package_id'])
        if not st or 'error' in st:
            continue
        ok = {e['file_id']: e for e in st['elements']}
        layers = sorted({layer_of_element(rows[f]) for f in p['elements'] if f in ok})
        assets.append({'asset_id': p['package_id'], 'url': f"{LIB}/{st['file']}", 'source_dataset': 'BodyParts3D 4.0 (isa)',
                       'system': p['system'], 'region': p['region'], 'layers': layers, 'file_size': st['file_size'],
                       'triangles': st['triangles'], 'mesh_count': st['elements_ok'], 'material_count': st['material_count'],
                       'license': BP3D_LICENSE, 'attribution': BP3D_ATTR, 'coordinate_frame': 'bp3d_gltf (BodyParts3D 원본 좌표 그대로)',
                       'compression': 'KHR_draco_mesh_compression (pos 14bit, normal 10bit)', 'input_hash': st['input_hash'],
                       'roundtrip_max_bbox_diff_m': st['roundtrip']['max_bbox_diff_m']})
        for f in p['elements']:
            if f not in ok:
                continue
            r = rows[f]
            nodes.append({'asset_id': p['package_id'], 'node': f, 'aid': r['anatomical_id'], 'name_en': r['name_en'],
                          'layer': layer_of_element(r), 'region': r['region'], 'side': r['side'], 'tris': ok[f]['triangles'],
                          'box': gltf_box_mm(r['bounds_mm']), 'source': 'bp3d', 'file_id': f, 'flags': r['flags'],
                          'concept_id': r['concept_id'], 'systems': r['layer_systems']})
    # Z-Anatomy 보완 패키지
    za_layer = {'za-nervous-peripheral': 'nervous_pns', 'za-lymphoid': 'lymph_nodes', 'za-sense-organs': 'nervous_pns',
                'za-viscera-extra': 'digestive', 'za-meninges': 'nervous_cns', 'za-muscular-extra': 'muscular', 'za-joints-extra': 'joints',
                'za-skeletal-extra': 'skeletal', 'za-visceral-extra2': 'digestive'}
    sys_layer = {'respiratory': 'respiratory', 'endocrine': 'endocrine', 'digestive': 'digestive', 'nervous': None, 'lymphatic_immune': 'lymphatic',
                 'integumentary': 'skin'}
    for p in za['packages']:
        layers = set()
        for n in p['nodes']:
            lay = za_layer[p['package_id']] if p['package_id'] == 'za-lymphoid' and 'tonsil' not in n['za_object'].lower() else (sys_layer.get(n['system']) or za_layer[p['package_id']])
            layers.add(lay)
            base = re.sub(r'\.(l|r)$', '', n['za_object'])
            side = {'.l': 'left', '.r': 'right'}.get(n['za_object'][-2:], 'mid')
            link = zmap.get(n['za_object']) or zmap.get(base)
            aid = link['anatomical_ids'][0] if link and link.get('anatomical_ids') else None
            how = 'NAME_MATCH_CANDIDATE (05-A)' if aid else None
            if not aid:
                k = norm(base)
                aid = by_name.get(k) or by_name.get(re.sub(r'^(left|right) ', '', k))
                how = 'NAME_MATCH_CANDIDATE (정규화 이름 일치, 05-B)' if aid else None
            (x0, y0, z0), (x1, y1, z1) = n['bbox_bp3d_blender_m']
            nodes.append({'asset_id': p['package_id'], 'node': n['node'], 'aid': aid, 'name_en': base, 'layer': lay,
                          'region': region_of([[x0 * 1000, y0 * 1000, z0 * 1000], [x1 * 1000, y1 * 1000, z1 * 1000]]), 'side': side,
                          'tris': n['triangles'], 'box': [[x0, z0, -y1], [x1, z1, -y0]],
                          'source': 'za', 'za_object': n['za_object'], 'flags': [], 'systems': [n['system']], 'map_how': how})
        assets.append({'asset_id': p['package_id'], 'url': f"{LIB}/za/{p['file']}", 'source_dataset': 'Z-Anatomy Startup.blend',
                       'system': p['nodes'][0]['system'] if p['nodes'] else None, 'region': 'whole', 'layers': sorted(layers),
                       'file_size': p['file_size'], 'triangles': p['triangles'], 'mesh_count': len(p['nodes']), 'material_count': len({n['material'] for n in p['nodes']}),
                       'license': ZA_LICENSE, 'attribution': ZA_ATTR, 'coordinate_frame': 'za → bp3d (평행 이동 −T, STEP 04-B+ 측정)',
                       'compression': 'KHR_draco_mesh_compression (pos 14bit, normal 10bit)'})
    # 기존 Z-Anatomy 폐엽 (STEP 05-A 자산 재사용)
    lungs = [('upper_lobe_of_right_lung', 'ana.upper_lobe_of_right_lung', 'right'), ('middle_lobe_of_right_lung', 'ana.middle_lobe_of_right_lung', 'right'),
             ('lower_lobe_of_right_lung', 'ana.lower_lobe_of_right_lung', 'right'), ('upper_lobe_of_left_lung', 'ana.upper_lobe_of_left_lung', 'left'),
             ('lower_lobe_of_left_lung', 'ana.lower_lobe_of_left_lung', 'left')]
    lung_meta = common.jload(os.path.join(ROOT, 'content', 'assets', 'manifest.json'))
    lm = next(a for a in lung_meta['assets'] if a['asset_id'] == 'za-resp-lung-lobes')
    assets.append({'asset_id': 'za-resp-lung-lobes', 'url': lm['url'], 'source_dataset': 'Z-Anatomy Startup.blend (STEP 05-A)', 'system': 'respiratory',
                   'region': 'thorax', 'layers': ['respiratory'], 'file_size': lm['file_size'], 'triangles': lm['triangles'], 'mesh_count': lm['mesh_count'],
                   'material_count': 1, 'license': ZA_LICENSE, 'attribution': ZA_ATTR, 'coordinate_frame': 'za → bp3d (평행 이동 −T)', 'compression': 'none',
                   'reused_from': 'STEP 05-A'})
    for node, aid, side in lungs:
        nodes.append({'asset_id': 'za-resp-lung-lobes', 'node': node, 'aid': aid, 'name_en': aid[4:].replace('_', ' '), 'layer': 'respiratory',
                      'region': 'thorax', 'side': side, 'tris': 0, 'box': None, 'source': 'za', 'za_object': node, 'flags': [], 'systems': ['respiratory']})

    # ---- 구조(잎): 개념 하나 = 구조 하나 ----
    leaf = collections.OrderedDict()
    unmapped = []
    # 같은 개념에 일반 노드와 복합 대체 표면 노드가 함께 있으면(예: 좌문맥) 복합 노드는 내부 하위 구조 <id>.composite 로 뗀다
    plain_aids = {n['aid'] for n in nodes if n['aid'] and n['layer'] != 'alternates'}
    for n in nodes:
        if n['layer'] == 'alternates' and n['aid'] in plain_aids:
            n['composite_parent'] = n['aid']
            n['aid'] = n['aid'] + '.composite'
        aid = n['aid']
        if not aid:
            aid = 'za.' + re.sub(r'[^0-9a-z]+', '_', n['name_en'].lower()).strip('_')
            unmapped.append({'node': f"{n['asset_id']}:{n['node']}", 'object': n.get('za_object'), 'internal_id': aid})
        c = concepts.get(n.get('composite_parent') or aid)
        # 좌우 Z-Anatomy 객체가 양측 개념 하나에 매핑되면 쪽별 내부 하위 구조
        if n['source'] == 'za' and n['side'] in ('left', 'right') and c and c.get('laterality') not in ('LEFT', 'RIGHT') and not re.search(r'\b(left|right)\b', aid):
            parent_aid = aid
            aid = f"{aid}.{n['side']}"
            n['side_parent'] = parent_aid
        s = leaf.get(aid)
        if not s:
            s = leaf[aid] = {'anatomical_id': aid, 'nodes': [], 'concept': c, 'side_parent': n.get('side_parent'), 'composite_parent': n.get('composite_parent')}
        s['nodes'].append(n)

    def ko_name(aid, c, en, side=None):
        if c and c.get('name_ko'):
            return c['name_ko'], 'REGISTRY'
        if side and c and c.get('name_ko'):
            return ('왼' if side == 'left' else '오른') + c['name_ko'], 'DERIVED_SIDE_PREFIX'
        m = re.match(r'^(left|right) (.+)$', (en or '').lower())
        if m and c:
            for p in c.get('is_a_ids') or []:
                pc = concepts.get(p)
                if pc and pc.get('name_ko') and (pc.get('name_en') or '').lower() == m.group(2):
                    return ('왼' if m.group(1) == 'left' else '오른') + pc['name_ko'], 'DERIVED_SIDE_PREFIX'
        return None, None

    structs = {}
    for aid, s in leaf.items():
        c = s['concept']
        ns = s['nodes']
        sp = s['side_parent']
        side = ns[0]['side'] if all(x['side'] == ns[0]['side'] for x in ns) else 'both'
        pc = concepts.get(sp) if sp else None
        en = (c or pc or {}).get('name_en') or ns[0]['name_en']
        if sp:
            en = f"{'left' if side == 'left' else 'right'} {pc.get('name_en') if pc else ns[0]['name_en']}"
        ko, ko_src = ko_name(aid, c, en)
        if sp and pc and pc.get('name_ko'):
            ko, ko_src = ('왼' if side == 'left' else '오른') + pc['name_ko'], 'DERIVED_SIDE_PREFIX'
        layers = []
        for x in ns:
            if x['layer'] not in layers:
                layers.append(x['layer'])
        # 다른 계통에도 속하는 구조(예: 이자 → 소화기·내분비)는 그 계통 레이어에도 넣는다 (공통 ID, 모델 하나)
        extra = set()
        for x in ns:
            for sy in x['systems']:
                lay = SYSTEM_LAYER.get(sy)
                if lay and lay not in layers and 'alternates' not in layers and 'lymph_nodes' not in layers and sy in ('endocrine', 'digestive', 'lymphatic_immune', 'reproductive', 'urinary', 'respiratory'):
                    extra.add(lay)
        src_bp = any(x['source'] == 'bp3d' for x in ns)
        src_za = any(x['source'] == 'za' for x in ns)
        boxes = [x['box'] for x in ns if x['box']]
        region = collections.Counter(x['region'] for x in ns if x['region']).most_common(1)
        structs[aid] = {
            'anatomical_id': aid, 'name_ko': ko or en, 'name_en': en, 'name_ko_status': ko_src or 'TRANSLATION_NEEDED',
            'aliases': list((c or {}).get('synonyms_ko') or [])[:4], 'fma_id': (c or {}).get('fma_id'), 'uberon_id': (c or {}).get('uberon_id'),
            'anatomical_system': ns[0]['systems'][0] if ns[0]['systems'] else None, 'anatomical_group': layers[0],
            'layer_groups': layers + sorted(extra), 'parent_id': None, 'children': [],
            'objects': [{'asset_id': x['asset_id'], 'node': x['node']} for x in ns], 'asset_ids': sorted({x['asset_id'] for x in ns}),
            'element_file_ids': [x['file_id'] for x in ns if x.get('file_id')], 'triangle_count': sum(x['tris'] for x in ns),
            'model_status': 'AVAILABLE', 'selectable': True, 'internal_structure_available': False,
            'source': ('BodyParts3D 4.0' if src_bp else '') + (' + ' if src_bp and src_za else '') + ('Z-Anatomy' if src_za else ''),
            'license': ' / '.join(x for x in [BP3D_LICENSE if src_bp else '', ZA_LICENSE if src_za else ''] if x),
            'coordinate_frame': 'bp3d' if not src_za else 'za_translated_to_bp3d',
            'verification_status': 'MODEL_LINKED (원본 노드 ↔ 개념, 의학적 검토 전)' if c else 'UNMAPPED_SOURCE_OBJECT (Registry 개념 없음, 검토 필요)',
            'laterality': {'left': 'LEFT', 'right': 'RIGHT', 'mid': 'MIDLINE', 'both': 'BILATERAL'}.get(side, 'UNKNOWN'),
            'region': region[0][0] if region else None, 'flags': sorted({f for x in ns for f in x['flags']}),
            'box': [[min(b[0][i] for b in boxes) for i in range(3)], [max(b[1][i] for b in boxes) for i in range(3)]] if boxes else None,
            'kind': 'model',
        }
        if 'COMPOSITE_SURFACE' in structs[aid]['flags']:
            structs[aid]['notes'] = '부분 element들과 표면이 겹치는 복합 표면(BodyParts3D 원본에 함께 있음). 겹침을 피하려고 기본으로 숨긴다(삭제하지 않음).'
        if s.get('composite_parent'):
            structs[aid]['composite_of'] = s['composite_parent']
            structs[aid]['name_ko'] += ' (복합 표면)'
            structs[aid]['name_en'] += ' (composite surface)'
            structs[aid]['notes'] = '같은 개념의 부분 element들과 표면이 겹치는 복합 element. 내부 하위 구조로 떼어 기본으로 숨긴다(삭제하지 않음).'
        if sp:
            structs[aid]['side_of'] = sp
            structs[aid]['notes'] = f'Z-Anatomy 쪽별 객체. Registry 개념 {sp}(양측)의 {"왼쪽" if side == "left" else "오른쪽"} 표시용 내부 구조 ID.'
        if any(x['asset_id'] == 'za-lymphoid' for x in ns):
            structs[aid]['notes'] = 'Z-Anatomy 림프절은 위치를 나타내는 단순한 둥근 형상이다(실제 림프절 형태·개수 아님).'
        # 다른 장기 표면을 덮는 막(가슴막·그물막·창자간막·척수경막)은 기본으로 숨긴다(표면이 겹쳐 깜박임, 장기를 가림). 목록에서 켤 수 있다.
        if any(re.match(r'^(Pleura|Greater omentum|Lesser omentum|Mesocolon|Meso-appendix|Spinal dura)$', x.get('za_object') or '')
               or (x['asset_id'] == 'za-muscular-extra' and re.search(r'fascia|bursa|sheath|retinacul|septum|aponeuros', x.get('za_object') or '', re.I))
               for x in ns):
            structs[aid]['default_hidden'] = True
            structs[aid]['notes'] = (structs[aid].get('notes') or '') + ' 다른 장기 표면을 덮는 막이라 기본으로 숨긴다(목록에서 켜기).'

    # ---- 상위 구조(그룹): Registry PART_OF (영역·전신 개념 제외) + 좌우 짝 IS_A ----
    def parent_candidates(aid):
        c = concepts.get(aid)
        if not c:
            return []
        out = []
        for p in c.get('parent_ids') or []:
            pc = concepts.get(p)
            if pc and pc.get('anatomical_level') not in ('REGION', 'BODY') and p not in BROAD:
                out.append(p)
        en = (c.get('name_en') or '').lower()
        m = re.match(r'^(left|right) (.+)$', en)
        if m:
            for p in c.get('is_a_ids') or []:
                pc = concepts.get(p)
                if pc and (pc.get('name_en') or '').lower() == m.group(2):
                    out.insert(0, p)           # 좌우 짝을 먼저 (예: 왼넙다리뼈 → 넙다리뼈)
        return out

    groups = {}

    def ensure_group(gid):
        if gid in structs or gid in groups:
            return
        c = concepts[gid]
        groups[gid] = {'anatomical_id': gid, 'name_ko': c.get('name_ko') or c.get('name_en'), 'name_en': c.get('name_en'),
                       'name_ko_status': 'REGISTRY' if c.get('name_ko') else 'TRANSLATION_NEEDED', 'aliases': list(c.get('synonyms_ko') or [])[:4],
                       'fma_id': c.get('fma_id'), 'uberon_id': c.get('uberon_id'), 'anatomical_system': c.get('primary_system'),
                       'anatomical_group': None, 'layer_groups': [], 'parent_id': None, 'children': [], 'objects': [], 'asset_ids': [],
                       'element_file_ids': [], 'triangle_count': 0, 'model_status': 'AVAILABLE', 'selectable': True,
                       'internal_structure_available': False, 'source': '', 'license': '', 'coordinate_frame': None,
                       'verification_status': 'GROUP (Registry 관계로 묶은 상위 구조, 의학적 검토 전)', 'laterality': c.get('laterality'),
                       'region': None, 'flags': [], 'box': None, 'kind': 'group'}

    parent = {}
    frontier = [a for a in structs if not structs[a].get('side_of') and not structs[a].get('composite_of')]
    for a in structs:
        if structs[a].get('composite_of') and structs[a]['composite_of'] in structs:
            parent[a] = structs[a]['composite_of']
        if structs[a].get('side_of'):
            sp = structs[a]['side_of']
            if sp in concepts:
                ensure_group(sp)
                parent[a] = sp
                frontier.append(sp)
    depth = 0
    while frontier and depth < 8:
        nxt = []
        for a in frontier:
            if a in parent and depth > 0:
                continue
            if a in parent and parent[a]:
                continue
            cands = [p for p in parent_candidates(a) if p in concepts]
            if not cands:
                parent[a] = None
                continue
            p = cands[0]
            # 순환 방지
            cur, ok = p, True
            while cur:
                if cur == a:
                    ok = False
                    break
                cur = parent.get(cur)
            if not ok:
                parent[a] = None
                continue
            ensure_group(p)
            parent[a] = p
            nxt.append(p)
        frontier = list(dict.fromkeys(nxt))
        depth += 1
    allS = {**structs, **groups}
    for a, p in parent.items():
        if p and a in allS and p in allS:
            allS[a]['parent_id'] = p
    # 잎 집합 계산 → 그룹의 objects = 하위 잎 objects 합집합
    kids = collections.defaultdict(list)
    for a, s in allS.items():
        if s['parent_id']:
            kids[s['parent_id']].append(a)

    def leaves(a, seen=None):
        seen = seen or set()
        if a in seen:
            return []
        seen.add(a)
        if allS[a]['kind'] == 'model':
            return [a]
        out = []
        for k in kids.get(a, []):
            out += leaves(k, seen)
        return out

    # 너무 넓은 그룹(잎 400개 초과)과 자식 하나짜리 사슬은 없앤다(자식을 조부모로 올림)
    changed = True
    while changed:
        changed = False
        for g in list(groups):
            lv = leaves(g)
            if len(lv) > 400 or len(lv) == 0 or len(kids.get(g, [])) == 1 and allS[kids[g][0]]['kind'] == 'group':
                gp = allS[g]['parent_id'] if len(lv) <= 400 else None
                for k in kids.get(g, []):
                    allS[k]['parent_id'] = gp
                    if gp:
                        kids[gp].append(k)
                if gp and g in kids[gp]:
                    kids[gp].remove(g)
                kids.pop(g, None)
                groups.pop(g)
                allS.pop(g)
                changed = True
                break
    for a, s in allS.items():
        s['children'] = sorted(kids.get(a, []), key=lambda k: allS[k]['name_en'] or '')
    for g, s in groups.items():
        lv = leaves(g)
        objs, aset, tris, lay, boxes = [], set(), 0, [], []
        for l in lv:
            ls = allS[l]
            if 'alternates' in ls['layer_groups']:
                continue
            objs += ls['objects']
            aset.update(ls['asset_ids'])
            tris += ls['triangle_count']
            for x in ls['layer_groups']:
                if x not in lay:
                    lay.append(x)
            if ls['box']:
                boxes.append(ls['box'])
        s['objects'] = objs
        s['asset_ids'] = sorted(aset)
        s['triangle_count'] = tris
        s['layer_groups'] = lay
        s['anatomical_group'] = lay[0] if lay else 'alternates'
        s['leaf_count'] = len(lv)
        s['box'] = [[min(b[0][i] for b in boxes) for i in range(3)], [max(b[1][i] for b in boxes) for i in range(3)]] if boxes else None
        srcs = {allS[l]['source'] for l in lv}
        s['source'] = ' + '.join(sorted(srcs))
        s['license'] = ' / '.join(sorted({x for l in lv for x in allS[l]['license'].split(' / ')}))
    # 그룹에 영역: 잎 영역 중 가장 많은 것
    for g, s in groups.items():
        rc = collections.Counter(allS[l]['region'] for l in leaves(g) if allS[l]['region'])
        s['region'] = rc.most_common(1)[0][0] if rc else None

    # ---- 장면 ----
    regions = collections.defaultdict(list)
    for s in structs.values():
        if s['box'] and s['region'] and 'alternates' not in s['layer_groups'] and 'skin' not in s['layer_groups']:
            regions[s['region']].append(s['box'])

    def pbox(bs):
        import statistics  # noqa
        mins = [sorted(b[0][i] for b in bs) for i in range(3)]
        maxs = [sorted(b[1][i] for b in bs) for i in range(3)]
        k = max(0, len(bs) // 12)          # 양 끝 약 8%를 잘라 넓게 퍼진 구조(긴 근육·혈관)의 영향 줄이기
        return [[round(mins[i][k], 3) for i in range(3)], [round(maxs[i][-1 - k], 3) for i in range(3)]]

    views = [{'id': 'whole', 'name_ko': '전신', 'targets': 'loaded', 'direction': 'front'}]
    for rid in ['head_neck', 'thorax', 'abdomen', 'pelvis', 'upper_limb', 'lower_limb']:
        if regions.get(rid):
            v = {'id': rid, 'name_ko': REGION_KO[rid], 'box': pbox(regions[rid]), 'direction': 'front'}
            if rid == 'upper_limb':
                v['box'] = [[0.12, v['box'][0][1], v['box'][0][2]], [v['box'][1][0], v['box'][1][1], v['box'][1][2]]]  # 왼팔 (+X = 환자 왼쪽)
                v['name_ko'] = '팔 (왼쪽)'
                v['direction'] = 'left'
            if rid == 'lower_limb':
                v['direction'] = 'front'
            views.append(v)
    layer_defs = []
    present = collections.Counter(l for s in structs.values() for l in s['layer_groups'])
    for lid, ko, en, system, vis, op in LAYERS:
        if not present.get(lid):
            continue
        layer_defs.append({'id': lid, 'name_ko': ko, 'name_en': en, 'system': system, 'groups': [lid], 'visible': vis, 'opacity': op,
                           'structures': present[lid]})
    major = [a for a in ['cv.heart', 'ana.brain', 'ana.liver', 'ana.stomach', 'ana.left_kidney', 'ana.right_kidney', 'ana.urinary_bladder', 'ana.spleen',
                         'ana.right_lung', 'ana.left_lung', 'cv.left_lung', 'cv.right_lung', 'ana.diaphragm', 'ana.skull', 'ana.pancreas', 'ana.sternum',
                         'ana.left_femur', 'ana.right_femur', 'ana.pelvis', 'ana.trachea', 'ana.esophagus'] if a in allS]
    for lid in [l['id'] for l in layer_defs]:
        pass
    credits = (f'3D 모델: {BP3D_ATTR} (변형: element별 노드 유지, mm→m·축 변환, Draco 압축, 교육용 재질) · '
               f'{ZA_ATTR} — 폐엽·말초신경·림프절·눈물기관·고막·가슴막·그물막·수막 등, 별도 파일(동일조건변경허락). '
               '혈관 색(동맥 빨강·정맥 파랑)은 교육용 구분이다. 의학적 검토 전.')
    scene = {
        'scene_id': 'anatomy_atlas', 'scene_name': '전신 해부학 Atlas (STEP 05-B)', 'anatomical_system': 'multiple',
        'description': 'BodyParts3D 전신 element 2,229개(계통·영역 패키지, 지연 로딩) + Z-Anatomy 보완 패키지. 정상 성인 남성 표본 하나(BodyParts3D). 의학적 검토 전.',
        'coordinate_system': {'up': '+Y', 'front': '+Z', 'unit': 'm', 'origin': 'BodyParts3D 원점 (발바닥 근처, 중심 정렬 없음)'},
        'unit': 'm', 'object_mapping': 'content/anatomy/atlas/structures.json', 'anchors': 'content/anatomy/atlas/anchors.json',
        'source': 'BodyParts3D 4.0 + Z-Anatomy (별도 파일)', 'license': 'CC-BY-4.0 / CC-BY-SA-4.0 (자산별)', 'credits': credits,
        'lighting': 'soft', 'background': '#eef1f5', 'ui': {'tree': 'lazy', 'region_folders': True},
        'assets': [{'asset_id': a['asset_id'], 'url': a['url'], 'load': 'lazy', 'layers': a['layers'], 'bytes': a['file_size'], 'triangles': a['triangles']}
                   for a in assets],
        'layers': layer_defs,
        'default_camera': {'position': [0.0, 0.95, 3.1], 'target': [0.0, 0.88, 0.08], 'fov': 40},
        'views': views,
        'directions': [{'id': 'front', 'name_ko': '정면 (앞)'}, {'id': 'back', 'name_ko': '후면 (뒤)'}, {'id': 'left', 'name_ko': '해부학적 좌측'},
                       {'id': 'right', 'name_ko': '해부학적 우측'}, {'id': 'top', 'name_ko': '위 (상단)'}, {'id': 'iso', 'name_ko': '사선'}],
        'labels': {'default_mode': 'both', 'default_scope': 'selected', 'major': major},
    }
    os.makedirs(OUT, exist_ok=True)
    out_structs = sorted(allS.values(), key=lambda s: (s['kind'] != 'group', s['anatomical_id']))
    for s in out_structs:
        if s['box']:
            s['box'] = [[round(v, 4) for v in s['box'][0]], [round(v, 4) for v in s['box'][1]]]
    sz = common.jdump(os.path.join(OUT, 'structures.json'), {'system': 'atlas', 'generated_by': 'tools/anatomy/make_atlas.py',
                                                             'source_definition': 'content/anatomy/registry + tools/out/b05', 'structures': out_structs}, compact=True)
    common.jdump(os.path.join(OUT, 'anchors.json'), {'note': '전신 Atlas에는 아직 Anchor가 없다(경로·Anchor는 기존 심혈관 장면에 있다, STEP 05-D에서 연결).', 'anchors': []})
    common.jdump(os.path.join(OUT, 'scene.json'), scene)
    common.jdump(os.path.join(OUT, 'library.json'), {'generated_by': 'tools/anatomy/make_atlas.py', 'assets': assets,
                                                     'unmapped_za_objects': unmapped,
                                                     'counts': {'model_structures': len(structs), 'group_structures': len(groups),
                                                                'nodes': len(nodes), 'assets': len(assets)}})
    print(f'structures {len(structs)} model + {len(groups)} group · nodes {len(nodes)} · assets {len(assets)} · unmapped za {len(unmapped)} · structures.json {sz / 1e6:.2f} MB')
    print('layers', [(l['id'], l['structures']) for l in layer_defs])
    print('major', major)


if __name__ == '__main__':
    main()
