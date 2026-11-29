# STEP 05-C 미세 구조 라이브러리 데이터 테스트 (개발 도구 테스트, 수업 범위 밖 모듈 사용)
# 실행: 프로젝트 폴더에서  python tests/test_micro_library.py
# 확인: 파일·해시, 구조 ↔ GLB 노드, 세포 기관 구성(적혈구·혈소판), 출처·검증 상태 정직성, 외부 ID 형식,
#       상위·하위 연결, 대장·매니페스트·Registry 연결, 시험 장면 A~G, 인스턴싱·클립, 결과물 문서, 스케일 수준

import sys
import json
import hashlib
import os
import re
import struct
import csv

passed = 0
failed = 0


def check(name, result):
    global passed, failed
    if result:
        passed += 1
        print('[통과] ' + name)
    else:
        failed += 1
        print('[실패] ' + name)


def load(path):
    f = open(path, encoding='utf-8')
    data = json.load(f)
    f.close()
    return data


def glb_json(path):
    f = open(path, 'rb')
    data = f.read()
    f.close()
    n = struct.unpack('<I', data[12:16])[0]
    return json.loads(data[20:20 + n].decode('utf-8'))


def three_name(n):
    # Three.js GLTFLoader sanitizeNodeName과 같은 규칙
    return re.sub(r'[\[\]\.:\/]', '', re.sub(r'\s', '_', n))


def sha(path):
    h = hashlib.sha256()
    f = open(path, 'rb')
    h.update(f.read())
    f.close()
    return h.hexdigest()


MICRO = 'content/anatomy/micro'
index = load(MICRO + '/index.json')
models = index['models']
by_id = {}
for m in models:
    by_id[m['id']] = m
levels = {}
for m in models:
    levels[m['level']] = levels.get(m['level'], 0) + 1

# 1. 규모·수준
check('세포 모델 50개 이상', levels.get('CELL', 0) >= 50)
check('조직·기능 단위·세포소기관·분자 수준이 모두 있음', levels.get('TISSUE', 0) > 0 and levels.get('FUNCTIONAL_UNIT', 0) > 0 and levels.get('ORGANELLE', 0) > 0 and (levels.get('MOLECULAR_COMPLEX', 0) + levels.get('MOLECULE', 0)) > 0)
check('수준 이름이 정해진 목록 안', all(m['level'] in ('TISSUE', 'FUNCTIONAL_UNIT', 'CELL', 'ORGANELLE', 'MEMBRANE', 'MOLECULAR_COMPLEX', 'MOLECULE') for m in models))

# 2. 파일
missing = []
size_bad = []
hash_bad = []
node_bad = []
for m in models:
    sc_path = MICRO + '/scenes/' + m['id'] + '.json'
    if not (os.path.exists(sc_path) and os.path.exists(MICRO + '/scenes/' + m['id'] + '.structures.json') and os.path.exists(MICRO + '/scenes/' + m['id'] + '.anchors.json')):
        missing.append(m['id'])
        continue
    sc = load(sc_path)
    url = sc['assets'][0]['url']
    if not os.path.exists(url):
        missing.append(url)
        continue
    if os.path.getsize(url) != m['bytes']:
        size_bad.append(m['id'])
    meta_path = url[:-4] + '.meta.json'
    if not os.path.exists(meta_path) or load(meta_path)['sha256'] != sha(url):
        hash_bad.append(m['id'])
    names = set()
    for n in glb_json(url).get('nodes', []):
        names.add(three_name(n.get('name', '')))
    for s in load(MICRO + '/scenes/' + m['id'] + '.structures.json')['structures']:
        for o in s['objects']:
            if o['node'] not in names:
                node_bad.append(m['id'] + ':' + o['node'])
check('모든 모델의 장면·구조·Anchor·GLB 파일이 있음 ({} 없음)'.format(len(missing)), len(missing) == 0)
check('index의 파일 크기 = 실제 크기', len(size_bad) == 0)
check('meta.json sha256 = GLB 해시 ({} 불일치)'.format(len(hash_bad)), len(hash_bad) == 0)
check('구조의 노드가 GLB에 있음(Three.js 이름 규칙) ({} 없음)'.format(len(node_bad)), len(node_bad) == 0)

# 3. 세포 기관 구성
cat = load(MICRO + '/catalog.json')
entry = {}
for e in cat['entries']:
    entry[e['anatomical_id']] = e
cells = {}
for c in load('docs/development/CELL_MODEL_LIBRARY.json')['cells']:
    cells[c['id']] = c
rbc = cells.get('cell.erythrocyte', {})
check('성숙 적혈구: 핵·미토콘드리아 없음', rbc.get('has_nucleus') == False and rbc.get('has_mitochondria') == False)
check('혈소판: 핵 없음(세포 조각)', cells.get('cell.platelet', {}).get('has_nucleus') == False)
check('호중구: 핵 있음(분엽핵)', cells.get('cell.neutrophil', {}).get('has_nucleus') == True)
check('골격근섬유: 다핵 근섬유 원형', cells.get('cell.skeletal_muscle_fiber', {}).get('archetype') == 'muscle_fiber')
check('세포 원형이 10종 이상(모양 다양성)', len(set(c['archetype'] for c in cells.values())) >= 10)

# 4. 출처·검증 상태의 정직성
mols = [m for m in models if m['id'].startswith('mol.')]
spec = load('tools/anatomy/micro/model_specs.json')
mspec = {}
for s in spec['molecules']:
    mspec[s['id']] = s
bad_origin = []
for m in mols:
    s = mspec[m['id']]
    want = 'EXPERIMENTAL_STRUCTURE' if s.get('pdb') else 'REFERENCE_COORDINATES'
    if m['model_origin'] != want:
        bad_origin.append(m['id'])
check('PDB 분자 = 실험 구조, CCD 소분자 = 표준 좌표(실험 구조 아님)', len(bad_origin) == 0)
check('예측 구조를 실험 구조로 적지 않음(PREDICTED 0개 · AlphaFold ID 없음)', not any(m['model_origin'] == 'PREDICTED_STRUCTURE' for m in models) and not any('AF-' in json.dumps(e['external_database_ids']) for e in cat['entries']))
check('전문가 검토 완료 모델 없음', not any(m['verification'] == 'EXPERT_REVIEWED' or entry[m['id']]['expert_reviewed'] for m in models))
check('절차 생성 모델은 PROCEDURAL_CONCEPTUAL', all(m['model_origin'] == 'PROCEDURAL_CONCEPTUAL' for m in models if not m['id'].startswith('mol.')))
txt = json.dumps(cat, ensure_ascii=False)
check('분자 동역학 시뮬레이션이라고 쓰지 않음', ('분자 동역학 시뮬레이션이 아니' in open('docs/development/MICRO_ANATOMY_GAPS.md', encoding='utf-8').read()) and ('molecular dynamics simulation' not in txt.lower()))

# 5. 외부 ID 형식
id_bad = []
for e in cat['entries']:
    x = e['external_database_ids']
    if 'CL' in x and not re.match(r'^CL:\d{7}$', str(x['CL'])):
        id_bad.append(e['anatomical_id'])
    if 'GO' in x and not re.match(r'^GO:\d{7}$', str(x['GO'])):
        id_bad.append(e['anatomical_id'])
    if 'PDB' in x and not re.match(r'^[0-9][A-Z0-9]{3}$', x['PDB']):
        id_bad.append(e['anatomical_id'])
    for u in x.get('UNIPROT', []):
        if not re.match(r'^[OPQ][0-9][A-Z0-9]{3}[0-9]$|^[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2}$', u):
            id_bad.append(e['anatomical_id'])
    for c in e['components']:
        if c.get('go_id') and not re.match(r'^GO:\d{7}$', c['go_id']):
            id_bad.append(c['id'])
check('외부 ID 형식(CL·GO·PDB·UniProt)', len(id_bad) == 0)
fm = 'raw-data/pdb/FILE_MAP.csv'
if os.path.exists(fm):
    have = set()
    for r in csv.DictReader(open(fm, encoding='utf-8')):
        have.add(r['file'].split('/')[-1].split('.')[0].upper())
    ids = [mspec[m['id']].get('pdb') or mspec[m['id']].get('ccd') for m in mols]
    check('분자 외부 ID는 실제로 받은 파일에 있음(FILE_MAP)', all(i.upper() in have for i in ids))
else:
    print('[건너뜀] raw-data/pdb 없음 — 받은 파일 대조 생략')

# 6. 상위·하위 연결
atlas = set()
for s in load('content/anatomy/atlas/structures.json')['structures']:
    atlas.add(s['anatomical_id'])
link_bad = []
for m in models:
    for p in m.get('parents', []):
        if p.startswith('atlas:'):
            if p[6:] not in atlas:
                link_bad.append(m['id'] + '<-' + p)
        elif p not in by_id or m['id'] not in by_id[p].get('children', []):
            link_bad.append(m['id'] + '<-' + p)
    for c in m.get('children', []):
        if c not in by_id or m['id'] not in by_id[c].get('parents', []):
            link_bad.append(m['id'] + '->' + c)
check('상위·하위 연결이 서로 맞고 Atlas ID가 있음 ({} 오류)'.format(len(link_bad)), len(link_bad) == 0)
tr = load(MICRO + '/scale-transitions.json')
check('스케일 전환 표: 모든 끝점이 있음', all((e['from'].startswith('atlas:') or e['from'] in by_id) and e['to'] in by_id for e in tr['edges']))
check('장기 Atlas → 미세 장면 연결이 있음', any(e['from'].startswith('atlas:') for e in tr['edges']))

# 7. 대장·매니페스트·Registry
rows = {}
for r in csv.DictReader(open('docs/references/asset_registry.csv', encoding='utf-8')):
    rows[r['asset_id']] = r
man = {}
for a in load('content/assets/manifest.json')['assets']:
    man[a['asset_id']] = a
aids = [entry[m['id']]['asset_ids'][0] for m in models]
check('모든 미세 자산이 자산 대장에 있음', all(a in rows for a in aids))
check('대장의 sha256 = meta.json', all(rows[a]['sha256'] == load(rows[a]['metadata_file'])['sha256'] for a in aids if a in rows))
check('모든 미세 자산이 매니페스트에 있음(micro_level·독립 좌표)', all(a in man and man[a].get('micro_level') and man[a]['coordinate_system'] == 'micro-independent' for a in aids))
check('PDB 파생 분자 자산의 출처 표기(RCSB PDB)', all('RCSB' in rows[entry[m['id']]['asset_ids'][0]]['attribution'] for m in mols))
reg_ids = set(m['registry_id'] for m in models if m.get('registry_id'))
found = 0
micro_status = []
import glob
for f in glob.glob('content/anatomy/registry/concepts/*.json'):
    d = load(f)
    for c in d['concepts']:
        if c['anatomical_id'] in reg_ids:
            found += 1
        ms = c.get('model_sources') or {}
        if 'micro_model' in ms:
            micro_status.append(c.get('model_status', d.get('defaults', {}).get('model_status')))
check('모델의 registry_id가 Registry에 있음 ({}/{})'.format(found, len(reg_ids)), found == len(reg_ids))
check('Registry에 미세 모델 연결 개념이 있고 CONCEPTUAL로 표시(INTEGRATED로 올리지 않음)', len(micro_status) > 50 and all(s == 'CONCEPTUAL' for s in micro_status))

# 8. 시험 장면 A~G
scenes = {}
for s in load('content/sandbox/scenes.json')['scenes']:
    scenes[s['scene_id']] = s
sb_assets = load('content/sandbox/scenes.json')['assets']
ok = True
for k in ('mt_a', 'mt_b', 'mt_c', 'mt_d', 'mt_e', 'mt_f', 'mt_g'):
    s = scenes.get(k)
    if not s:
        ok = False
        continue
    for a in s['assets']:
        if a['asset_id'] not in sb_assets or not os.path.exists(sb_assets[a['asset_id']]['url']):
            ok = False
    for key in ('motion', 'particles', 'animation'):
        if s.get(key) and not os.path.exists(s[key]):
            ok = False
check('Sandbox 시험 장면 A~G와 데이터·자산 파일이 있음', ok)
check('시험 장면 설명에 교육용 연출 표시', all('교육용' in scenes[k]['description'] for k in scenes if k.startswith('mt_')))

# 9. 인스턴싱·클립·조립
inst = 0
inst_declared = True
for m in models:
    g = glb_json(entry[m['id']]['asset_url'])
    uses = any('EXT_mesh_gpu_instancing' in (n.get('extensions') or {}) for n in g.get('nodes', []))
    if uses:
        inst += 1
        if 'EXT_mesh_gpu_instancing' not in g.get('extensionsUsed', []):
            inst_declared = False
check('GPU 인스턴싱 사용 모델 20개 이상 ({})'.format(inst), inst >= 20)
check('인스턴싱 확장을 extensionsUsed에 선언', inst_declared)
sar = glb_json(entry['fu.sarcomere']['asset_url'])
check('근절 GLB에 contract 클립 1개', [a.get('name') for a in sar.get('animations', [])] == ['contract'])
asm = load('tools/anatomy/micro/assembly_specs.json')['assemblies']
check('JSON 조립 사양 장면 5개 이상이 실제 모델로 있음', len(asm) >= 5 and all(k in by_id for k in asm))
check('조립 사양마다 배열 근거(arrangement_basis)', all(v.get('arrangement_basis') for v in asm.values()))

# 10. 분리 원칙
check('정상 피부 모델에 손상 상태를 섞지 않음', not any(re.search('damaged|burn|ulcer|wound', c['id']) for c in entry['fu.skin']['components']))
check('남녀 생식 미세 구조와 임신(태반)을 따로 둠', 'fu.seminiferous_tubule' in by_id and 'fu.ovarian_follicles' in by_id and 'fu.placental_villus' in by_id)
check('막 수송 장면에 방향 Anchor·화살표', len(entry['mem.plasma_membrane_transport']['interaction_points']) >= 5 and any('arrow' in c['id'] for c in entry['mem.plasma_membrane_transport']['components']))
check('장면마다 독립 확대 장면 표시', all('독립 확대 장면' in load(MICRO + '/scenes/' + m['id'] + '.json')['micro']['scale_note'] for m in models))

# 11. 결과물 문서·스케일 수준
docs = ['MICRO_ANATOMY_CATALOG.json', 'CELL_MODEL_LIBRARY.json', 'TISSUE_ASSEMBLY_CATALOG.json', 'MOLECULAR_ASSET_REGISTRY.csv', 'MICRO_ANATOMY_COVERAGE.md', 'MICRO_ANATOMY_GAPS.md']
check('결과물 문서 6개가 있음', all(os.path.exists('docs/development/' + d) for d in docs))
mrows = list(csv.DictReader(open('docs/development/MOLECULAR_ASSET_REGISTRY.csv', encoding='utf-8-sig')))
check('분자 대장: 모든 PDB 행에 방법·생물종', all(r['method'] and r['organisms'] for r in mrows if r['source_db'] == 'RCSB PDB'))
sys.path.insert(0, 'py')
import scene_commands
check('Python 스케일 수준에 FUNCTIONAL_UNIT·ORGANELLE', 'FUNCTIONAL_UNIT' in scene_commands.LEVELS and 'ORGANELLE' in scene_commands.LEVELS)
sm = open('js/scale/scale-manager.js', encoding='utf-8').read()
check('JS 스케일 수준과 Python이 같음', all((lv + ':') in sm for lv in scene_commands.LEVELS))
check('강의자료 원문 경로를 공개 데이터에 적지 않음', 'references/nursing' not in txt and '_text/' not in txt)

print()
print('통과 {} / 실패 {}'.format(passed, failed))
if failed > 0:
    sys.exit(1)
