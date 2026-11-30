# STEP 05-C: 미세 구조 카탈로그·결과물 만들기 (개발 도구, 수업 범위 밖)
# 입력: content/anatomy/micro/{index,scenes/*}.json, tools/anatomy/micro/*.json, tools/out/b05c/*_report.json, raw-data/pdb(분자 메타데이터)
# 출력:
#   content/anatomy/micro/catalog.json                 미세 구조 공통 규격(요구서 5장) — Explorer·도구가 읽는다
#   docs/development/MICRO_ANATOMY_CATALOG.json        (위와 같은 내용, 문서용 사본)
#   docs/development/CELL_MODEL_LIBRARY.json           세포 모델(형태 원형·세포소기관 구성·크기·CL)
#   docs/development/TISSUE_ASSEMBLY_CATALOG.json      조직·기능 단위 조립(빌더/JSON 사양, 세포 배열·배치 규칙·근거)
#   docs/development/MOLECULAR_ASSET_REGISTRY.csv      분자 자산(PDB/CCD ID·생물종·방법·해상도·UniProt·라이선스·가공)
#   docs/development/MICRO_ANATOMY_COVERAGE.md · MICRO_ANATOMY_GAPS.md
#   content/anatomy/registry/coverage/micro-library.json (coverage.html)
#   assets/anatomy/micro/**/*.meta.json, docs/references/asset_registry.csv 행
import csv
import gzip
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
MICRO = os.path.join(ROOT, 'content', 'anatomy', 'micro')
SPEC = os.path.join(ROOT, 'tools', 'anatomy', 'micro')
B05C = os.path.join(ROOT, 'tools', 'out', 'b05c')
DOCS = os.path.join(ROOT, 'docs', 'development')
PDB = os.path.join(ROOT, 'raw-data', 'pdb')
CSV = os.path.join(ROOT, 'docs', 'references', 'asset_registry.csv')


def cif_tokens(lines, j):
    """loop 값 토큰(여러 줄에 걸친 행·; 문단 포함). 다음 loop_/#/_ 줄에서 멈춘다."""
    toks = []
    while j < len(lines):
        l = lines[j]
        if l.startswith(';'):
            buf = [l[1:]]
            j += 1
            while j < len(lines) and not lines[j].startswith(';'):
                buf.append(lines[j])
                j += 1
            toks.append(' '.join(buf).strip())
            j += 1
            continue
        if l.startswith(('loop_', '#', '_')):
            break
        toks += [t.strip("'\"") for t in re.findall(r"'[^']*'|\"[^\"]*\"|\S+", l)]
        j += 1
    return toks


def cif_pairs(text, cat):
    out = {}
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith('_' + cat + '.'):
            parts = line.split(None, 1)
            key = parts[0].split('.', 1)[1]
            if len(parts) == 2:
                out[key] = parts[1].strip().strip("'\"")
            else:
                t = cif_tokens(lines, i + 1)
                if t:
                    out[key] = t[0]
    return out


def cif_loop_col(text, cat, col):
    lines = text.splitlines()
    for i, l in enumerate(lines):
        if l.startswith('loop_') and i + 1 < len(lines) and lines[i + 1].startswith('_' + cat + '.'):
            cols, j = [], i + 1
            while j < len(lines) and lines[j].startswith('_' + cat + '.'):
                cols.append(lines[j].split('.', 1)[1].strip())
                j += 1
            if col not in cols:
                return []
            k = cols.index(col)
            t = cif_tokens(lines, j)
            return [t[r + k] for r in range(0, len(t) - len(cols) + 1, len(cols))]
    return []


def pdb_meta(pdb_id):
    """원본 mmCIF에서 직접 읽은 메타데이터(추측하지 않음)."""
    text = gzip.open(os.path.join(PDB, 'entries', pdb_id + '.cif.gz'), 'rt', encoding='utf-8', errors='replace').read()
    method = cif_pairs(text, 'exptl').get('method') or ';'.join(cif_loop_col(text, 'exptl', 'method'))
    res = cif_pairs(text, 'refine').get('ls_d_res_high') or cif_pairs(text, 'em_3d_reconstruction').get('resolution') or cif_pairs(text, 'reflns').get('d_resolution_high')
    org = set(cif_loop_col(text, 'entity_src_gen', 'pdbx_gene_src_scientific_name')) | set(cif_loop_col(text, 'entity_src_nat', 'pdbx_organism_scientific'))
    for k in ('entity_src_gen', 'entity_src_nat', 'pdbx_entity_src_syn'):
        p = cif_pairs(text, k)
        for key in ('pdbx_gene_src_scientific_name', 'pdbx_organism_scientific', 'organism_scientific'):
            if p.get(key):
                org.add(p[key])
    title = cif_pairs(text, 'struct').get('title', '')
    asm = cif_pairs(text, 'pdbx_struct_assembly').get('oligomeric_details') or ';'.join(cif_loop_col(text, 'pdbx_struct_assembly', 'oligomeric_details'))
    return {'method': method, 'resolution_A': res, 'organisms': sorted(o for o in org if o and o not in ('?', '.')), 'title': title, 'oligomeric_details': asm}


def main():
    index = common.jload(os.path.join(MICRO, 'index.json'))
    specs = common.jload(os.path.join(SPEC, 'model_specs.json'))
    cells = {c['id']: c for c in common.jload(os.path.join(SPEC, 'cell_specs.json'))['cells']}
    asm = common.jload(os.path.join(SPEC, 'assembly_specs.json'))['assemblies']
    concepts = common.load_concepts()
    reports = {}
    for k in ('cells', 'organelles', 'membrane', 'tissues', 'units', 'molecules'):
        p = os.path.join(B05C, f'{k}_report.json')
        if os.path.exists(p):
            for r in common.jload(p)['models']:
                if 'error' not in r:
                    reports[r['id']] = r
    spec_by = {}
    for key in ('organelles', 'membrane', 'molecules', 'tissues', 'units'):
        for s in specs[key]:
            spec_by[s['id']] = s
    entries, cell_lib, assembly_cat, mol_rows = [], [], [], []
    for m in index['models']:
        mid = m['id']
        sc = common.jload(os.path.join(MICRO, 'scenes', mid + '.json'))
        st = common.jload(os.path.join(MICRO, 'scenes', mid + '.structures.json'))['structures']
        an = common.jload(os.path.join(MICRO, 'scenes', mid + '.anchors.json'))['anchors']
        r = reports.get(mid, {})
        sp = spec_by.get(mid) or cells.get(mid) or {}
        root = st[0]
        reg = concepts.get(m.get('registry_id') or '') or {}
        ext = {}
        for k, v in (reg.get('external_ids') or {}).items():
            ext[k.upper()] = v
        if reg.get('uberon_id'):
            ext['UBERON'] = reg['uberon_id']
        if sp.get('pdb'):
            ext['PDB'] = sp['pdb']
        if sp.get('ccd'):
            ext['PDB_CCD'] = sp['ccd']
        uni = [u for u in (r.get('molecule_meta') or {}).get('uniprot_from_mmcif', []) if re.match(r'^[OPQ][0-9][A-Z0-9]{3}[0-9]$|^[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2}$', u)]
        if uni:
            ext['UNIPROT'] = uni
        cell_types = sorted({s.get('cell_id') for s in st if s.get('cell_id')})
        scale = sc['micro']['scale_note']
        real = {}
        if m['level'] == 'CELL':
            real = {'size_um': cells[mid]['size_um'], 'note': '교과서 일반 수치(강의자료 대조 전)'}
        elif (r.get('molecule_meta') or {}).get('size_nm'):
            real = {'extent_nm': r['molecule_meta']['size_nm'], 'note': '원자 좌표 경계 상자(PDB 원본 좌표)'}
        entry = {
            'anatomical_id': mid, 'level': m['level'], 'name_ko': m['ko'], 'name_en': m['en'], 'synonyms': list(reg.get('synonyms_en') or [])[:6],
            'anatomical_systems': m.get('systems') or [], 'parent_structure_ids': m.get('parents', []), 'child_structure_ids': m.get('children', []),
            'cell_type_ids': cell_types, 'registry_concept_id': m.get('registry_id'), 'external_database_ids': ext,
            'related_mechanisms': (sp.get('mechanisms') or []), 'real_dimensions': real, 'display_scale': scale,
            'coordinate_frame': 'INDEPENDENT_MICRO_SCENE (장기 안 위치에 정합하지 않은 독립 확대 장면, 단위 m)',
            'asset_ids': [a['asset_id'] for a in sc['assets']], 'asset_url': sc['assets'][0]['url'],
            'animation_ids': ['contract'] if mid == 'fu.sarcomere' else [],
            'interaction_points': [{'id': a['anchor_id'], 'name_ko': a['name_ko'], 'kind': a.get('interaction_kind'), 'node': a['object']['node'], 'position': a['position']} for a in an],
            'components': [{'id': s['anatomical_id'], 'name_ko': s['name_ko'], 'layer': s['anatomical_group'], 'registry_concept_id': s.get('concept_id'),
                            'go_id': s.get('go_id'), 'cell_id': s.get('cell_id'), 'nodes': [o['node'] for o in s['objects']], 'triangles': s.get('triangle_count')}
                           for s in st[1:]],
            'source': sc['source'], 'license': sc['license'], 'model_origin': m['model_origin'], 'verification_status': m['verification'],
            'verification_checks': m.get('checks', []), 'condition': m.get('condition', 'NORMAL'),
            'expert_reviewed': False, 'file_size': m.get('bytes'), 'triangles_stored': m.get('triangles'), 'triangles_drawn': r.get('triangles_drawn', m.get('triangles')),
            'generator': {'seed': r.get('seed'), 'factory_version': r.get('factory_version'), 'params': {k: v for k, v in (r.get('params') or {}).items() if k in ('um_per_m', 'builder', 'seed')}},
        }
        entries.append(entry)
        if m['level'] == 'CELL':
            c = cells[mid]
            cell_lib.append({'id': mid, 'name_ko': c['ko'], 'name_en': c['en'], 'group': c['group'], 'archetype': c['arch'], 'size_um': c['size_um'], 'params': c['p'],
                             'features': c.get('features', []), 'parts': [p['part'] for p in r.get('parts', [])],
                             'has_nucleus': any(p['part'] in ('nucleus', 'nuclei', 'nuclei_peripheral', 'head_nucleus') for p in r.get('parts', [])),
                             'has_mitochondria': any(p['part'] in ('mitochondria', 'mitochondrial_sheath') for p in r.get('parts', [])),
                             'registry_concept_id': m.get('registry_id'), 'cl_id': ext.get('CL'), 'used_in': [x['id'] for x in index['models'] if mid in [s for s in []]] or
                             sorted({e2['anatomical_id'] for e2 in entries if mid in e2['cell_type_ids']}), 'asset_url': entry['asset_url'],
                             'model_origin': 'PROCEDURAL_CONCEPTUAL', 'verification_status': 'EXPERT_REVIEW_PENDING'})
        if m['level'] in ('TISSUE', 'FUNCTIONAL_UNIT') or mid.startswith('mem.') or mid.startswith('org.'):
            arrays = [{'cell_id': s.get('cell_id'), 'name_ko': s['name_ko'], 'instances': next((p.get('instances') for p in r.get('parts', []) if f"{mid}.{p['part']}" == s['anatomical_id']), None),
                       'layer': s['anatomical_group']} for s in st[1:] if s.get('cell_id')]
            assembly_cat.append({'id': mid, 'name_ko': m['ko'], 'level': m['level'], 'definition': 'JSON 조립 사양(tools/anatomy/micro/assembly_specs.json)' if mid in asm else
                                 'Python 빌더(tools/blender/micro/builders_*.py: ' + (sp.get('builder') or '') + ')',
                                 'arrangement_basis': (asm.get(mid) or {}).get('arrangement_basis') or '교육용 배열 — 세포 수·밀도·비율은 정량 근거가 아니다.',
                                 'cell_arrays': arrays, 'unique_structures': [s['name_ko'] for s in st[1:] if not s.get('cell_id')],
                                 'interaction_points': len(an), 'scale': scale, 'seed': r.get('seed'), 'gpu_instances': sum((r.get('instanced_nodes') or {}).values()) if r.get('instanced_nodes') else 0})
        if mid.startswith('mol.'):
            row = {'molecule_id': mid, 'name_ko': m['ko'], 'name_en': m['en'], 'group': sp.get('group'), 'source_db': 'RCSB PDB' if sp.get('pdb') else 'PDB Chemical Component Dictionary',
                   'external_id': sp.get('pdb') or sp.get('ccd'), 'structure_type': 'EXPERIMENTAL_STRUCTURE' if sp.get('pdb') else 'REFERENCE_COORDINATES (CCD ideal, 실험 구조 아님)',
                   'method': '', 'resolution_A': '', 'organisms': '', 'oligomer_or_complex': '', 'uniprot': ';'.join(uni), 'prediction_confidence': 'N/A (예측 구조 아님)',
                   'license': 'CC0 1.0 (PDB archive)', 'attribution': 'RCSB PDB (rcsb.org); Berman et al. 2000; 원저자 인용 권장',
                   'processing': ('mmCIF 모델 1 → Cα 관(리본)·원소별 구(공간 채움, GPU 인스턴싱)·원자 부피 → 메시(근사 표면, 필요 시 Decimate)·리간드 공-막대' if sp.get('pdb')
                                  else 'CCD 이상 좌표 → 공-막대·공간 채움(판데르발스 반지름)'),
                   'asset_url': entry['asset_url'], 'file_size': m.get('bytes'), 'triangles': m.get('triangles'), 'notes': sp.get('note', '')}
            if sp.get('pdb'):
                pm = pdb_meta(sp['pdb'])
                row.update({'method': pm['method'], 'resolution_A': pm['resolution_A'] or '', 'organisms': '; '.join(pm['organisms']), 'oligomer_or_complex': pm['oligomeric_details'] or ''})
            mol_rows.append(row)
    for c in cell_lib:
        c['used_in'] = sorted({e2['anatomical_id'] for e2 in entries if c['id'] in e2['cell_type_ids'] and e2['anatomical_id'] != c['id']})
    cat = {'generated_by': 'tools/anatomy/make_micro_catalog.py', 'date': common.TODAY,
           'note': '미세 구조 공통 규격(STEP 05-C). 등록 구조 수 ≠ 모델 수 ≠ 관찰 가능한 구성 요소 수. model_origin과 verification_status는 따로 적는다. 전문가 검토 전.',
           'levels': ['ORGAN_PART', 'TISSUE', 'FUNCTIONAL_UNIT', 'CELL', 'ORGANELLE', 'MEMBRANE', 'MOLECULAR_COMPLEX', 'MOLECULE'],
           'model_origins': ['EXPERIMENTAL_STRUCTURE', 'PREDICTED_STRUCTURE', 'IMAGING_DERIVED', 'PROCEDURAL_CONCEPTUAL', 'MANUAL_CONCEPTUAL', 'REFERENCE_COORDINATES'],
           'verification_states': ['SOURCE_CONFIRMED', 'GEOMETRY_CHECKED', 'COURSE_MATERIAL_CHECKED', 'EXPERT_REVIEW_PENDING', 'EXPERT_REVIEWED'],
           'entries': entries}
    common.jdump(os.path.join(MICRO, 'catalog.json'), cat, compact=True)
    common.jdump(os.path.join(DOCS, 'MICRO_ANATOMY_CATALOG.json'), cat)
    common.jdump(os.path.join(DOCS, 'CELL_MODEL_LIBRARY.json'), {'generated_by': 'tools/anatomy/make_micro_catalog.py', 'note': '세포 모델은 모두 절차 생성 교육용 개념 모델이다. 크기는 교과서 일반 수치.', 'cells': cell_lib})
    common.jdump(os.path.join(DOCS, 'TISSUE_ASSEMBLY_CATALOG.json'), {'generated_by': 'tools/anatomy/make_micro_catalog.py',
                                                                      'note': 'Tissue Assembly System: 세포 라이브러리 템플릿 + 배치 규칙(hex_grid·on_cylinder·on_sphere·scatter_box·along_path·explicit) + 층·관·섬유 → GPU 인스턴싱. JSON 사양만으로 만든 장면과 Python 빌더 장면을 구분한다.',
                                                                      'json_defined': sorted(asm), 'assemblies': assembly_cat})
    with open(os.path.join(DOCS, 'MOLECULAR_ASSET_REGISTRY.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(mol_rows[0].keys()))
        w.writeheader()
        w.writerows(mol_rows)
    # meta.json + 자산 대장
    with open(CSV, encoding='utf-8') as fh:
        rd = csv.DictReader(fh)
        fields = rd.fieldnames
        old = list(rd)
    new_rows = {}
    for e in entries:
        path = os.path.join(ROOT, e['asset_url'])
        sha = common.sha256(path)
        common.jdump(path[:-4] + '.meta.json', {'asset_id': e['asset_ids'][0], 'micro_id': e['anatomical_id'], 'file': e['asset_url'], 'sha256': sha,
                                                'level': e['level'], 'model_origin': e['model_origin'], 'verification_status': e['verification_status'],
                                                'source': e['source'], 'license': e['license'], 'display_scale': e['display_scale'], 'generator': e['generator'],
                                                'components': [{'id': c['id'], 'nodes': c['nodes']} for c in e['components']]})
        aid = e['asset_ids'][0]
        is_mol = e['anatomical_id'].startswith('mol.')
        new_rows[aid] = {k: '' for k in fields}
        new_rows[aid].update({
            'asset_id': aid, 'file_name': e['asset_url'], 'anatomical_system': ','.join(e['anatomical_systems']) or 'micro',
            'anatomical_structure': f"{e['name_ko']} ({e['level']})", 'source': e['source'],
            'source_url': 'https://www.rcsb.org/' if is_mol else 'https://humanatlas.io/3d-reference-library' if e['model_origin'] == 'IMAGING_DERIVED' else '', 'license': 'CC0 source (RCSB PDB) → processed' if is_mol else 'CC-BY-4.0 (HRA 3D Reference Organs)' if e['model_origin'] == 'IMAGING_DERIVED' else 'CC-BY-4.0 (project-made)',
            'attribution': 'RCSB PDB (rcsb.org), CC0' if is_mol else 'Human Reference Atlas (HuBMAP), humanatlas.io, CC BY 4.0' if e['model_origin'] == 'IMAGING_DERIVED' else 'NURSE FLOW 3D procedural model', 'file_format': 'GLB (glTF 2.0 binary, Draco, EXT_mesh_gpu_instancing)',
            'file_size': str(e['file_size']), 'processing_status': 'GENERATED (STEP 05-C micro library)', 'verification_status': f"{e['model_origin']} · {e['verification_status']}",
            'notes': 'STEP 05-C 미세 구조 라이브러리. 독립 확대 장면(장기 안 위치 정합 아님).', 'display_name': e['name_ko'], 'coordinate_system': e['display_scale'], 'unit': 'm',
            'triangle_count': str(e['triangles_stored']), 'mesh_count': str(len(e['components'])), 'metadata_file': e['asset_url'][:-4] + '.meta.json',
            'source_category': 'RCSB PDB' if is_mol else 'HRA' if e['model_origin'] == 'IMAGING_DERIVED' else 'Self-made', 'source_version': (e['external_database_ids'].get('PDB') or e['external_database_ids'].get('PDB_CCD') or 'factory 05c-1'),
            'animation': 'contract (clip)' if e['animation_ids'] else 'none', 'rig': 'none', 'technical_status': 'BUILT; loaded in Explorer micro scene',
            'anatomy_review_status': 'NOT_REVIEWED (no expert review)', 'deployable': 'YES', 'license_file': 'assets/licenses/hra.md' if e['model_origin'] == 'IMAGING_DERIVED' else 'assets/licenses/micro-models.md', 'sha256': sha})
    kept = [r for r in old if r['asset_id'] not in new_rows and not r['asset_id'].startswith('micro-')]
    with open(CSV, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(kept + list(new_rows.values()))
    # 확보 현황
    chk = common.jload(os.path.join(SPEC, 'micro_checklist.json'))
    names = {e['anatomical_id']: (e['name_ko'] + ' ' + e['name_en'] + ' ' + ' '.join(c['name_ko'] + ' ' + c['id'] for c in e['components'])).lower() for e in entries}
    rows_out = []
    for sec, items in chk['sections'].items():
        for it in items:
            label, pat = it[0], it[1]
            rx = re.compile(pat, re.I)
            hits = sorted({k for k, t in names.items() if rx.search(t)})
            rows_out.append({'section': sec, 'item': label, 'status': 'PRESENT' if hits else 'MISSING', 'models': hits[:5],
                             'gap': it[2] if len(it) > 2 and not hits else None})
    by_level = {}
    for e in entries:
        by_level.setdefault(e['level'], 0)
        by_level[e['level']] += 1
    comps = sum(len(e['components']) for e in entries)
    summary = {'micro_models': len(entries), 'by_level': by_level, 'observable_components': comps,
               'registry_linked_models': sum(1 for e in entries if e['registry_concept_id']), 'registry_linked_components': sum(1 for e in entries for c in e['components'] if c['registry_concept_id']),
               'experimental_structures': sum(1 for e in entries if e['model_origin'] == 'EXPERIMENTAL_STRUCTURE'),
               'reference_coordinates': sum(1 for e in entries if e['model_origin'] == 'REFERENCE_COORDINATES'),
               'procedural_conceptual': sum(1 for e in entries if e['model_origin'] == 'PROCEDURAL_CONCEPTUAL'),
               'predicted_structures': 0, 'imaging_derived': 0, 'expert_reviewed': 0, 'json_assemblies': len(asm),
               'interaction_points': sum(len(e['interaction_points']) for e in entries), 'files': len(entries),
               'bytes': sum(e['file_size'] or 0 for e in entries), 'triangles_stored': sum(e['triangles_stored'] or 0 for e in entries),
               'checklist_items': len(rows_out), 'checklist_present': sum(1 for r in rows_out if r['status'] == 'PRESENT')}
    common.jdump(os.path.join(common.REG, 'coverage', 'micro-library.json'), {'generated': common.TODAY, 'summary': summary, 'checklist': rows_out})
    L = ['# 미세 해부학 라이브러리 확보 현황 (STEP 05-C)', '', f'생성: `tools/anatomy/make_micro_catalog.py` ({common.TODAY}).',
         '- 모든 미세 모델은 독립 확대 장면이다.',
         '- 절차 생성 모델은 교육용 개념 모델이며, 분자는 PDB 실험 구조 또는 CCD 표준 좌표다.',
         '- 전문가 검토 전이다.',
         '- 기준 목록 일치는 이름 검사일 뿐이며 해부학 검증이 아니다.', '',
         '## 1. 요약', '', '| 항목 | 값 |', '|---|---|']
    ko = {'micro_models': '미세 모델(장면)', 'observable_components': '관찰·선택 가능한 구성 요소', 'registry_linked_models': 'Registry 개념에 연결된 모델',
          'registry_linked_components': 'Registry 개념(GO·CL·Uberon)에 연결된 구성 요소', 'experimental_structures': '실험 구조(PDB)', 'reference_coordinates': '표준 좌표(CCD)',
          'procedural_conceptual': '절차 생성 개념 모델', 'predicted_structures': '예측 구조(AlphaFold)', 'imaging_derived': '영상 기반', 'expert_reviewed': '전문가 검토 완료',
          'json_assemblies': 'JSON 조립 사양 장면', 'interaction_points': '상호작용 지점(Anchor)', 'files': 'GLB 파일', 'bytes': '파일 크기(byte)', 'triangles_stored': '저장 삼각형',
          'checklist_items': '기준 목록 항목', 'checklist_present': '  └ 모델 있음'}
    for k, v in summary.items():
        if k == 'by_level':
            for lv, n in v.items():
                L.append(f'| 수준 {lv} | {n} |')
        else:
            L.append(f'| {ko.get(k, k)} | {v:,} |' if isinstance(v, int) else f'| {ko.get(k, k)} | {v} |')
    L += ['', '## 2. 기준 목록(요구서 6~23장)', '']
    cur = None
    for r in rows_out:
        if r['section'] != cur:
            cur = r['section']
            L += ['', f'### {cur}', '', '| 구조 | 상태 | 모델 |', '|---|---|---|']
        L.append(f"| {r['item']} | {'있음' if r['status'] == 'PRESENT' else '없음'} | {', '.join(r['models'][:3])} |")
    L += ['', '## 3. 모델 목록', '', '| ID | 이름 | 수준 | 출처 | 구성 요소 | 삼각형 | 크기(KB) |', '|---|---|---|---|---|---|---|']
    for e in entries:
        L.append(f"| `{e['anatomical_id']}` | {e['name_ko']} | {e['level']} | {e['model_origin']} | {len(e['components'])} | {e['triangles_stored']:,} | {round((e['file_size'] or 0) / 1024)} |")
    open(os.path.join(DOCS, 'MICRO_ANATOMY_COVERAGE.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    G = ['# 미세 해부학 미확보·제한 목록 (STEP 05-C)', '', '기준 목록에서 "없음"인 항목과 모델은 있으나 제한이 있는 항목. 임의 형상을 실제 모델처럼 표시하지 않았다.', '',
         '| 구역 | 구조 | 상태 | 원인·다음 방법 |', '|---|---|---|---|']
    for r in rows_out:
        if r['status'] != 'PRESENT':
            G.append(f"| {r['section']} | {r['item']} | 없음 | {r.get('gap') or '모델 없음 — 다음 단계에서 제작·조사'} |")
    G += ['', '## 모델은 있으나 제한이 있는 항목', ''] + [f'- {x}' for x in chk['limitations']]
    open(os.path.join(DOCS, 'MICRO_ANATOMY_GAPS.md'), 'w', encoding='utf-8').write('\n'.join(G) + '\n')
    # 스케일 전환 표: 모델 parents/children(장기 Atlas → 기능 단위 → 조직 → 세포 → 세포소기관 → 분자)
    lv_of = {e['anatomical_id']: e['level'] for e in entries}
    edges = []
    for e in entries:
        for p in e['parent_structure_ids']:
            edges.append({'from': p, 'from_level': 'ORGAN' if p.startswith('atlas:') else lv_of.get(p), 'to': e['anatomical_id'], 'to_level': e['level'], 'kind': 'zoom_in'})
    def chain(start):
        out, cur, seen = [start], start, {start}
        while True:
            kids = [c for c in next(x for x in entries if x['anatomical_id'] == cur)['child_structure_ids'] if c in lv_of and c not in seen]
            if not kids:
                return out
            cur = kids[0]
            seen.add(cur)
            out.append(cur)
    examples = {k: chain(k) for k in ('fu.alveolar_acinus', 'fu.nephron', 'fu.villus', 'fu.sarcomere', 'fu.synapse', 'fu.skin', 'org.cell_overview') if k in lv_of}
    common.jdump(os.path.join(MICRO, 'scale-transitions.json'), {
        'generated_by': 'tools/anatomy/make_micro_catalog.py',
        'levels': ['BODY', 'ORGAN', 'TISSUE', 'FUNCTIONAL_UNIT', 'CELL', 'ORGANELLE', 'MOLECULAR'],
        'note': '미세 장면은 모두 독립 확대 장면(INDEPENDENT_MICRO_SCENE)이다. 장기 안 실제 위치에 정합하지 않는다. Explorer는 URL(?scene=micro&id=…&from=…)로 옮기고 돌아가기 링크를 남긴다. Play 학습 전환(scale_change)은 scale-manager가 같은 Actor와 Python 학습·생리 상태를 유지한다.',
        'edges': edges, 'example_chains': examples})
    print({k: summary[k] for k in ('micro_models', 'observable_components', 'registry_linked_models', 'registry_linked_components', 'checklist_items', 'checklist_present')})


if __name__ == '__main__':
    main()
