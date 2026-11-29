# STEP 05-B: 전신 모델 라이브러리 등록 (개발 도구, 수업 범위 밖)
# 입력: content/anatomy/atlas/{library,structures}.json, tools/out/b05/{library_plan,build_state,za_library_report}.json
# 출력:
#   assets/anatomy/library/**/<asset>.meta.json        패키지별 출처·노드·개념·해시
#   docs/references/asset_registry.csv                 대장 행 추가·갱신 (asset_id 기준, 다른 행은 그대로)
#   docs/development/ANATOMY_ASSET_MANIFEST.json       요구서 14장 필드 (자산 단위)
#   docs/development/ANATOMY_ASSET_INVENTORY.csv       노드(구조) 단위 목록
#   docs/development/ANATOMY_LICENSE_REGISTRY.csv      자산 단위 라이선스 대장
# 실행 순서: library_plan → library_build → (za_library_extract) → make_atlas → library_register → make_asset_manifest → merge_catalogs …
import collections
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
B05 = os.path.join(ROOT, 'tools', 'out', 'b05')
DOCS = os.path.join(ROOT, 'docs', 'development')
CSV = os.path.join(ROOT, 'docs', 'references', 'asset_registry.csv')
BP3D_VERSION = 'BodyParts3D 4.0 (isa_BP3D_4.0_obj_99.zip)'


def main():
    lib = common.jload(os.path.join(ROOT, 'content', 'anatomy', 'atlas', 'library.json'))
    structs = common.jload(os.path.join(ROOT, 'content', 'anatomy', 'atlas', 'structures.json'))['structures']
    plan = common.jload(os.path.join(B05, 'library_plan.json'))
    state = common.jload(os.path.join(B05, 'build_state.json'))['packages']
    za = {p['package_id']: p for p in common.jload(os.path.join(B05, 'za_library_report.json'))['packages']}
    rows_el = plan['elements']
    by_node = collections.defaultdict(list)            # (asset, node) → [structure]
    for s in structs:
        if s['kind'] != 'model':
            continue
        for o in s['objects']:
            by_node[(o['asset_id'], o['node'])].append(s)

    manifest, inventory, licenses, csv_rows = [], [], [], {}
    for a in lib['assets']:
        aid = a['asset_id']
        if a.get('reused_from'):
            continue                                    # STEP 05-A 자산(폐엽)은 이미 대장에 있다
        path = os.path.join(ROOT, a['url'])
        sha = common.sha256(path)
        is_bp = aid.startswith('bp3d-')
        nodes = []
        if is_bp:
            st = state[aid]
            for e in st['elements']:
                r = rows_el[e['file_id']]
                ss = by_node.get((aid, e['file_id']), [])
                nodes.append({'node': e['file_id'], 'original_object_id': e['file_id'], 'concept_id': r['concept_id'],
                              'concept_source': r['concept_source'], 'name_en': r['name_en'], 'anatomical_id': ss[0]['anatomical_id'] if ss else r['anatomical_id'],
                              'tissue': r['tissue'], 'region': r['region'], 'side': r['side'], 'flags': r['flags'], 'triangles': e['triangles'],
                              'vertices': e['vertices'], 'zip_crc32': r['zip_crc32']})
        else:
            for n in za[aid]['nodes']:
                ss = by_node.get((aid, n['node']), [])
                nodes.append({'node': n['node'], 'original_object_id': n['za_object'], 'concept_id': None, 'name_en': n['za_object'],
                              'anatomical_id': ss[0]['anatomical_id'] if ss else None, 'tissue': n['material'], 'region': None,
                              'side': {'.l': 'left', '.r': 'right'}.get(n['za_object'][-2:], 'mid'), 'flags': [], 'triangles': n['triangles'],
                              'vertices': n['verts'], 'source_type': n['type'], 'modifiers': n['modifiers'], 'curve_original': n.get('curve_original')})
        sides = {n['side'] for n in nodes}
        laterality = 'LEFT' if sides == {'left'} else 'RIGHT' if sides == {'right'} else 'MIDLINE' if sides == {'mid'} else 'MIXED'
        anat_ids = sorted({n['anatomical_id'] for n in nodes if n['anatomical_id']})
        sex = 'MALE_SPECIFIC_PRESENT' if a['system'] == 'reproductive' else 'NOT_SEX_SPECIFIC_OR_MALE_SPECIMEN'
        meta = {
            'asset_id': aid, 'file': a['url'], 'sha256': sha, 'file_size': os.path.getsize(path),
            'source_dataset': a['source_dataset'], 'source_version': BP3D_VERSION if is_bp else 'Z-Anatomy Startup.blend (Z-Anatomy.zip, downloaded 2026-11-28)',
            'license': a['license'], 'attribution': a['attribution'], 'coordinate_frame': a['coordinate_frame'], 'compression': a['compression'],
            'generated_by': 'tools/blender/bp3d_library_glb.py (via tools/anatomy/library_build.py)' if is_bp else 'tools/blender/za_library_extract.py',
            'input_hash': a.get('input_hash'), 'nodes': nodes,
        }
        common.jdump(path[:-4] + '.meta.json', meta)
        entry = {
            'asset_id': aid, 'anatomical_ids': anat_ids, 'source_dataset': a['source_dataset'], 'source_version': meta['source_version'],
            'original_object_ids': [n['original_object_id'] for n in nodes], 'file_path': a['url'],
            'anatomical_system': a['system'], 'anatomical_region': a['region'], 'layers': a['layers'], 'laterality': laterality,
            'sex_specificity': sex, 'coordinate_frame': a['coordinate_frame'], 'lod_level': 0,
            'lod_note': '원본 해상도(LOD0)만. 감소 모델은 만들지 않았다(작은 혈관·신경 보존, 측정 근거 없음).',
            'triangle_count': a['triangles'], 'mesh_count': a['mesh_count'], 'material_count': a['material_count'], 'file_size': a['file_size'],
            'dependencies': [], 'license': a['license'], 'attribution': a['attribution'],
            'conversion_status': 'CONVERTED (모든 element 성공)' if is_bp and not state[aid]['elements_failed'] else ('CONVERTED' if not is_bp else 'PARTIAL'),
            'integration_status': 'INTEGRATED (Explorer ?scene=atlas, 지연 로딩)',
            'verification_status': ('TECH_CHECKED (정점·삼각형 수 = 원본 OBJ, 원본 경계 비교, GLB 왕복 경계 오차 '
                                    f"{state[aid]['roundtrip']['max_bbox_diff_m'] * 1000:.3f} mm); 의학적 검토 전") if is_bp else
                                   'TECH_CHECKED (노드 수·삼각형 수, −T 정렬 거리 검사); 의학적 검토 전',
            'anatomy_review_status': 'NOT_REVIEWED (전문가 검토 전)', 'sha256': sha,
        }
        manifest.append(entry)
        for n in nodes:
            inventory.append({'asset_id': aid, 'node': n['node'], 'original_object_id': n['original_object_id'], 'concept_id': n['concept_id'] or '',
                              'anatomical_id': n['anatomical_id'] or '', 'name_en': n['name_en'] or '', 'tissue': n['tissue'],
                              'system': a['system'], 'region': n['region'] or a['region'], 'side': n['side'], 'triangles': n['triangles'],
                              'flags': ';'.join(n['flags']), 'license': a['license'], 'file': a['url']})
        licenses.append({'asset_id': aid, 'file': a['url'], 'source': a['source_dataset'], 'license': a['license'],
                         'attribution': a['attribution'], 'modification_allowed': 'YES', 'redistribution_allowed': 'YES',
                         'attribution_required': 'YES', 'share_alike': 'YES (별도 파일, 같은 조건으로 배포)' if 'SA' in a['license'] else 'NO',
                         'non_commercial_restriction': 'NO', 'license_file': 'assets/licenses/bodyparts3d.md' if is_bp else 'assets/licenses/z-anatomy.md',
                         'excluded_items': '' if is_bp else 'NC: Inner ear (Dundee), Kidney (Lissie Cowley); 출처 불명: White matter·Brainder 계열 — 선택 규칙에서 제외',
                         'verified_by': 'Claude (라이선스 문서 대조, 법률 검토 아님)'})
        csv_rows[aid] = {
            'asset_id': aid, 'file_name': a['url'], 'original_file_name': '', 'anatomical_system': a['system'],
            'anatomical_structure': f"{len(nodes)} nodes ({a['region']})", 'source': a['source_dataset'] + ' — derived',
            'source_url': 'https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html' if is_bp else 'https://www.z-anatomy.com/',
            'license': a['license'], 'attribution': a['attribution'], 'file_format': 'GLB (glTF 2.0 binary, Draco)', 'file_size': str(a['file_size']),
            'processing_status': 'GENERATED (STEP 05-B library)', 'verification_status': entry['verification_status'],
            'notes': 'STEP 05-B 전신 모델 라이브러리 패키지. element/객체 하나 = 노드 하나.', 'display_name': aid, 'concept_id': '',
            'representation_id': '', 'element_file_ids': ' '.join(n['original_object_id'] for n in nodes) if is_bp else '',
            'source_archive': 'isa_BP3D_4.0_obj_99.zip' if is_bp else 'Z-Anatomy.zip', 'coordinate_system': a['coordinate_frame'], 'unit': 'm',
            'transformation': 'mm→m ×0.001, glTF export_yup' if is_bp else '−T (0.0013,0.0975,0.0643) m, glTF export_yup', 'mesh_count': str(a['mesh_count']),
            'triangle_count': str(a['triangles']), 'bounding_box': '', 'modifications': 'Draco 압축(위치 14bit·법선 10bit), 교육용 재질' + ('' if is_bp else ', 수정자 적용, 곡선 → 관 메시(분할 축소)'),
            'metadata_file': a['url'][:-4] + '.meta.json', 'source_category': 'BodyParts3D' if is_bp else 'Z-Anatomy', 'source_version': meta['source_version'],
            'animation': 'none', 'rig': 'none', 'technical_status': 'BUILT; loaded in Explorer atlas', 'anatomy_review_status': 'NOT_REVIEWED (no expert review)',
            'deployable': 'YES', 'license_file': licenses[-1]['license_file'], 'sha256': sha,
        }
    common.jdump(os.path.join(DOCS, 'ANATOMY_ASSET_MANIFEST.json'), {
        'generated_by': 'tools/anatomy/library_register.py', 'date': common.TODAY,
        'note': '파일 수와 해부학 구조 수는 다르다(파일 하나에 노드 여러 개). 의학적 검토 전. 폐엽(za-resp-lung-lobes)은 STEP 05-A 자산이라 content/assets/manifest.json에 있다.',
        'assets': manifest})
    for path, rows in ((os.path.join(DOCS, 'ANATOMY_ASSET_INVENTORY.csv'), inventory), (os.path.join(DOCS, 'ANATOMY_LICENSE_REGISTRY.csv'), licenses)):
        with open(path, 'w', encoding='utf-8-sig', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    # 대장: 같은 asset_id 행은 바꾸고 나머지는 그대로
    with open(CSV, encoding='utf-8') as fh:
        rd = csv.DictReader(fh)
        fields = rd.fieldnames
        old = list(rd)
    kept = [r for r in old if r['asset_id'] not in csv_rows and not (r['asset_id'].startswith('bp3d-') and r['file_name'].startswith('assets/anatomy/library/'))]
    with open(CSV, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(kept + [{k: v.get(k, '') for k in fields} for v in csv_rows.values()])
    print(f'assets {len(manifest)} · inventory nodes {len(inventory)} · csv rows {len(kept)} + {len(csv_rows)}')


if __name__ == '__main__':
    main()
