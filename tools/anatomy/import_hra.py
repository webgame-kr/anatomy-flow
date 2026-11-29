# Human Reference Atlas 가져오기 (STEP 05-A, 개발 도구 — 수업 범위 밖)
# 입력(Git 제외, raw-data/hra/):
#   asctb/*.csv           ASCT+B 표 12개 장기 (cdn.humanatlas.io/digital-objects/asct-b/<organ>/<ver>/assets/…)
#   catalog.json          HRA 디지털 객체 목록(버전·라이선스)  https://cdn.humanatlas.io/digital-objects/catalog.json
#   reference-organs.json 3D 참조 장기 목록(메타데이터만)       https://apps.humanatlas.io/api/v1/reference-organs
# 출력: tools/out/anatomy/hra.json
#   장기별: 해부 구조(AS: Uberon ID·라벨·상하 경로), 세포 유형(CT: CL ID·라벨, 어느 AS에 있는지), 바이오마커 수(유전자·단백질)
#   3D 참조 장기: Uberon 표현 대상, 성별, 파일 URL, 라이선스 (GLB는 받지 않았다 → SOURCE_AVAILABLE)
# 원칙: 바이오마커가 있다고 분자 3D 모델이 있다고 보지 않는다(수만 센다). HRA 좌표는 BodyParts3D와 같다고 가정하지 않는다.
# 실행: python tools/anatomy/import_hra.py
import csv
import glob
import os
import re
from common import ROOT, OUT, jdump, jload, sha256, TODAY

HRA = os.path.join(ROOT, 'raw-data', 'hra')
ORGAN_OF_FILE = {'asct-b-vh-heart': 'heart', 'asct-b-vh-lung': 'lung', 'asct-b-vh-kidney': 'kidney', 'asct-b-vh-liver': 'liver',
                 'asct-b-vh-pancreas': 'pancreas', 'asct-b-allen-brain': 'allen-brain', 'asct-b-vh-skin': 'skin',
                 'asct-b-vh-small-intestine': 'small-intestine', 'asct-b-vh-large-intestine': 'large-intestine', 'asct-b-vh-spleen': 'spleen',
                 'asct-b-vh-bone-marrow': 'bone-marrow', 'asct-b-vh-lymph-node': 'lymph-node'}


def norm_id(x):
    x = (x or '').strip()
    m = re.match(r'^(UBERON|CL|FMA|PCL|LMHA)[:_](\d+)$', x)
    return f'{m.group(1)}:{m.group(2)}' if m else None


def parse_asctb(path):
    rows = list(csv.reader(open(path, encoding='utf-8-sig')))
    hi = next(i for i, r in enumerate(rows) if r and r[0].strip() == 'AS/1')
    head = [h.strip() for h in rows[hi]]
    meta = {}
    for r in rows[:hi]:
        if r and r[0].strip().endswith(':') and len(r) > 1:
            meta[r[0].strip().rstrip(':')] = r[1].strip()
    col = {h: i for i, h in enumerate(head)}
    as_ids = [h for h in head if re.match(r'^AS/\d+$', h)]
    ct_ids = [h for h in head if re.match(r'^CT/\d+$', h)]
    bg = [h for h in head if re.match(r'^BGene/\d+$', h)]
    bp = [h for h in head if re.match(r'^BProtein/\d+$', h)]
    structures = {}
    cells = {}
    genes = set()
    proteins = set()
    unmapped_as = set()
    for r in rows[hi + 1:]:
        if not any(c.strip() for c in r):
            continue
        get = lambda k: r[col[k]].strip() if k in col and col[k] < len(r) else ''
        path = []
        for a in as_ids:
            name = get(a)
            if not name:
                continue
            sid = norm_id(get(a + '/ID'))
            label = get(a + '/LABEL') or name
            if sid:
                s = structures.setdefault(sid, {'id': sid, 'label': label, 'names': set(), 'parents': set()})
                s['names'].add(name)
                if path:
                    s['parents'].add(path[-1])
                path.append(sid)
            else:
                unmapped_as.add(name)
        for c in ct_ids:
            name = get(c)
            cid = norm_id(get(c + '/ID'))
            if not name or not cid:
                continue
            ce = cells.setdefault(cid, {'id': cid, 'label': get(c + '/LABEL') or name, 'in_structures': set()})
            if path:
                ce['in_structures'].add(path[-1])
        for g in bg:
            if get(g):
                genes.add(get(g))
        for p in bp:
            if get(p):
                proteins.add(get(p))
    return {
        'title': rows[0][0].strip() if rows and rows[0] else '', 'meta': {k: v for k, v in meta.items() if k in ('Version Number', 'Date', 'DOI')},
        'structures': [{'id': s['id'], 'label': s['label'], 'names': sorted(s['names']), 'parents': sorted(s['parents'])} for s in structures.values()],
        'cells': [{'id': c['id'], 'label': c['label'], 'in_structures': sorted(c['in_structures'])} for c in cells.values()],
        'biomarker_genes': len(genes), 'biomarker_proteins': len(proteins), 'unmapped_structure_names': sorted(unmapped_as),
    }


def main():
    cat = jload(os.path.join(HRA, 'catalog.json'))['@graph']
    lic = {}
    for x in cat:
        if isinstance(x, dict) and x.get('@id', '').startswith('https://lod.humanatlas.io/') and x.get('dct:license'):
            lic[x['@id'].split('#')[0]] = x['dct:license']
    organs = {}
    for path in sorted(glob.glob(os.path.join(HRA, 'asctb', '*.csv'))):
        base = os.path.splitext(os.path.basename(path))[0]
        organ = ORGAN_OF_FILE.get(base, base)
        d = parse_asctb(path)
        ver = next((k.split('/')[-1] for k in lic if f'/asct-b/{organ}/' in k and lic.get(k)), None)
        vers = sorted([k for k in lic if f'/asct-b/{organ}/v' in k], key=lambda k: [int(p) for p in k.rsplit('/v', 1)[1].split('.')])
        latest = vers[-1] if vers else None
        d.update({'organ': organ, 'file': os.path.basename(path), 'sha256': sha256(path), 'bytes': os.path.getsize(path),
                  'lod_id': latest, 'license': lic.get(latest, 'UNKNOWN') if latest else 'UNKNOWN'})
        organs[organ] = d
    refs = []
    for r in jload(os.path.join(HRA, 'reference-organs.json')):
        rep = r.get('representation_of', '')
        m = re.search(r'UBERON_(\d+)', rep)
        f = (r.get('object') or {}).get('file', '')
        mm = re.search(r'/ref-organ/([^/]+)/(v[\d.]+)/', f)
        lod = f'https://lod.humanatlas.io/ref-organ/{mm.group(1)}/{mm.group(2)}' if mm else None
        refs.append({'label': r.get('label'), 'sex': r.get('sex'), 'uberon': f'UBERON:{m.group(1)}' if m else None, 'file': f,
                     'lod_id': lod, 'license': lic.get(lod, 'UNKNOWN') if lod else 'UNKNOWN', 'dimension_units': r.get('dimension_units')})
    doc = {'source': 'Human Reference Atlas (HuBMAP)', 'downloaded': TODAY,
           'files': {'catalog.json': sha256(os.path.join(HRA, 'catalog.json')), 'reference-organs.json': sha256(os.path.join(HRA, 'reference-organs.json'))},
           'urls': {'catalog': 'https://cdn.humanatlas.io/digital-objects/catalog.json', 'reference_organs': 'https://apps.humanatlas.io/api/v1/reference-organs',
                    'asctb_pattern': 'https://cdn.humanatlas.io/digital-objects/asct-b/<organ>/<version>/assets/<file>.csv'},
           'organs': organs, 'reference_organs': refs}
    size = jdump(os.path.join(OUT, 'hra.json'), doc, compact=True)
    for o, d in organs.items():
        print(f'  {o:16s} {d["lod_id"].rsplit("/", 1)[-1] if d["lod_id"] else "?":6s} AS {len(d["structures"]):4d} CT {len(d["cells"]):4d} 유전자 {d["biomarker_genes"]:4d} 단백질 {d["biomarker_proteins"]:4d} 라이선스 {str(d["license"])[:40]}')
    lics = {}
    for r in refs:
        lics[r['license'][:60] if isinstance(r['license'], str) else str(r['license'])] = lics.get(r['license'][:60] if isinstance(r['license'], str) else str(r['license']), 0) + 1
    print(f'3D 참조 장기 {len(refs)}개, 라이선스 {lics} · {size} bytes')


main()
