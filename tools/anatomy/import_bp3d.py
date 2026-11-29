# BodyParts3D 전체 카탈로그 색인 (STEP 05-A, 개발 도구 — 수업 범위 밖)
# 입력(로컬, Git 제외): raw-models/bodyparts3d/metadata/*_parts_list_e.txt, *_element_parts.txt, *_inclusion_relation_list.txt,
#                       raw-models/bodyparts3d/archives/{isa,partof}_BP3D_4.0_obj_99.zip (ZIP 안 실제 OBJ 목록)
#                       assets/**/*.meta.json (이미 변환한 element)
# 출력: tools/out/anatomy/bp3d.json — 개념(FMA)마다 이름, 트리별 대표 ID·element·상위·하위, 좌우, OBJ 존재, 변환 여부, 누락 매핑
# 원칙: IS-A와 PART-OF의 같은 FMA ID는 하나의 개념으로 묶되, 트리별 element·관계는 따로 보존한다(병합하지 않음).
#       한 개념에 OBJ 여러 개가 대응할 수 있다. ZIP을 풀지 않고 이름 목록만 읽는다. GLB 변환은 하지 않는다.
# 실행: python tools/anatomy/import_bp3d.py
import csv
import glob
import json
import os
import zipfile
from common import ROOT, OUT, jdump, fma, laterality_from_name, sha256, TODAY

META = os.path.join(ROOT, 'raw-models', 'bodyparts3d', 'metadata')
ARCH = os.path.join(ROOT, 'raw-models', 'bodyparts3d', 'archives')
ZIPS = {'isa': 'isa_BP3D_4.0_obj_99.zip', 'partof': 'partof_BP3D_4.0_obj_99.zip'}


def tsv(path):
    with open(path, encoding='utf-8') as f:
        r = csv.reader(f, delimiter='\t')
        next(r)
        return [row for row in r if len(row) >= 3]


def main():
    concepts = {}
    missing = []
    zip_info = {}
    for tree, zname in ZIPS.items():
        zpath = os.path.join(ARCH, zname)
        names = set()
        if os.path.exists(zpath):
            with zipfile.ZipFile(zpath) as z:
                for n in z.namelist():
                    if n.lower().endswith('.obj'):
                        names.add(os.path.splitext(os.path.basename(n))[0])
            zip_info[tree] = {'file': zname, 'bytes': os.path.getsize(zpath), 'sha256': sha256(zpath), 'obj_files': len(names)}
        else:
            zip_info[tree] = {'file': zname, 'missing': True}
        for cid, bp, en in tsv(os.path.join(META, tree + '_parts_list_e.txt')):
            c = concepts.setdefault(fma(cid), {'fma_id': fma(cid), 'names': set(), 'trees': {}})
            c['names'].add(en.strip())
            c['trees'][tree] = {'representation_id': bp, 'elements': [], 'parents': [], 'children': []}
        for cid, name, fj in tsv(os.path.join(META, tree + '_element_parts.txt')):
            c = concepts.setdefault(fma(cid), {'fma_id': fma(cid), 'names': set(), 'trees': {}})
            c['names'].add(name.strip())
            t = c['trees'].setdefault(tree, {'representation_id': None, 'elements': [], 'parents': [], 'children': []})
            t['elements'].append(fj)
            if fj not in names:
                missing.append({'tree': tree, 'concept': fma(cid), 'element': fj, 'reason': 'element_parts에 있으나 ZIP에 OBJ 없음'})
        for pid, pname, cid, cname in tsv(os.path.join(META, tree + '_inclusion_relation_list.txt')):
            for i, n in ((pid, pname), (cid, cname)):
                c = concepts.setdefault(fma(i), {'fma_id': fma(i), 'names': set(), 'trees': {}})
                c['names'].add(n.strip())
                c['trees'].setdefault(tree, {'representation_id': None, 'elements': [], 'parents': [], 'children': []})
            concepts[fma(cid)]['trees'][tree]['parents'].append(fma(pid))
            concepts[fma(pid)]['trees'][tree]['children'].append(fma(cid))
        # ZIP에 있으나 어떤 개념에도 연결되지 않은 OBJ
        used = set()
        for c in concepts.values():
            if tree in c['trees']:
                used.update(c['trees'][tree]['elements'])
        for fj in sorted(names - used):
            missing.append({'tree': tree, 'concept': None, 'element': fj, 'reason': 'ZIP에 OBJ가 있으나 element_parts 매핑 없음'})

    # 이미 변환한 element (자산 meta)
    converted = {}
    for mp in glob.glob(os.path.join(ROOT, 'assets', '**', '*.meta.json'), recursive=True):
        try:
            m = json.load(open(mp, encoding='utf-8'))
        except Exception:
            continue
        aid = m.get('asset_id')
        efi = m.get('element_file_ids') or {}
        if isinstance(efi, dict):
            for part, fjs in efi.items():
                for fj in fjs:
                    converted.setdefault(fj, []).append({'asset_id': aid, 'node': part})

    missing_by = {}
    for m in missing:
        if m['concept']:
            missing_by.setdefault(m['concept'], set()).add(m['element'])
    out = []
    for key, c in concepts.items():
        if not key:
            continue
        names = sorted(c['names'])
        name = names[0]
        els = sorted(set(e for t in c['trees'].values() for e in t['elements']))
        conv = []
        for e in els:
            conv += converted.get(e, [])
        rec = {
            'fma_id': key,
            'name': name,
            'names': names,
            'laterality': laterality_from_name(name),
            'trees': {t: {'representation_id': v['representation_id'], 'element_count': len(v['elements']), 'elements': sorted(set(v['elements'])),
                          'parents': sorted(set(v['parents'])), 'children': sorted(set(v['children']))} for t, v in c['trees'].items()},
            'element_count': len(els),
            'obj_present': len(els) > 0 and not missing_by.get(key),
            'converted_in': sorted({(x['asset_id'], x['node']) for x in conv}),
        }
        out.append(rec)
    out.sort(key=lambda r: int(r['fma_id'].split(':')[1]))
    doc = {'source': 'BodyParts3D 4.0 (obj_99)', 'license': 'CC BY 4.0', 'license_url': 'https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html',
           'download_url': 'https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html', 'indexed': TODAY, 'zips': zip_info,
           'concept_count': len(out), 'concepts': out, 'missing_mappings': missing}
    size = jdump(os.path.join(OUT, 'bp3d.json'), doc, compact=True)
    trees = {t: sum(1 for r in out if t in r['trees']) for t in ZIPS}
    both = sum(1 for r in out if len(r['trees']) == 2)
    with_el = sum(1 for r in out if r['element_count'])
    print(f'BodyParts3D: 개념 {len(out)} (IS-A {trees["isa"]}, PART-OF {trees["partof"]}, 양쪽 {both}), element 있는 개념 {with_el}, '
          f'변환된 개념 {sum(1 for r in out if r["converted_in"])}, 누락 매핑 {len(missing)} · {size} bytes')


main()
