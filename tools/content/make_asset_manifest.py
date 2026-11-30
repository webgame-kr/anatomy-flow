# 공통 에셋 매니페스트 만들기 (STEP 04-D, 개발 도구 — 수업 범위 밖)
# 입력: docs/references/asset_registry.csv(대장), assets/**/*.meta.json, content/anatomy/*/structures.json, prep-04c.json
# 출력: content/assets/manifest.json — 실행 중 지연 로딩·캐시·LOD가 읽는 자산 목록(배포 가능한 GLB만)
#   asset_id, url(상대 경로), anatomical_system[], anatomical_ids[], scale_level, lod_group, lod_level, file_size, triangles,
#   dependencies[], load_priority(1 높음 ~ 5 낮음), source, source_category, license, license_file, coordinate_system, verification_status
# 원칙
#   - 해부학 개념 ID(anatomical_id)와 3D 자산 ID(asset_id)를 나눈다. 한 구조가 여러 자산을, 한 자산이 여러 구조를 가리킬 수 있다.
#   - 계통 이름은 11개 계통 ID로 맞춘다. 대장의 원래 값은 registry_system에 그대로 남긴다.
#   - 배포할 수 없는 자산(NC, 원본, 라이선스 미확인)은 넣지 않는다.
# 실행: python tools/content/make_asset_manifest.py
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SYSTEMS = ['skeletal', 'muscular', 'nervous', 'cardiovascular', 'respiratory', 'digestive', 'urinary', 'endocrine',
           'lymphatic_immune', 'integumentary', 'reproductive']
SYSTEM_KO = {'skeletal': '골격계', 'muscular': '근육계', 'nervous': '신경계·감각기관', 'cardiovascular': '심혈관계', 'respiratory': '호흡기계',
             'digestive': '소화기계', 'urinary': '비뇨기계', 'endocrine': '내분비계', 'lymphatic_immune': '림프·면역계',
             'integumentary': '외피계', 'reproductive': '생식계'}
SCALES = ['body', 'organ', 'tissue', 'cell', 'molecule']

# 자산 → 계통 (대장의 anatomical_system 값이 단계 이름(regulation-prep 등)인 것을 실제 계통으로 바꾼다)
SYSTEM_OF = {
    'bp3d-cv-lungs-airways': ['respiratory', 'cardiovascular'],
    'bp3d-body-skin': ['integumentary'],
    'bp3d-rib-cage': ['skeletal'],
    'bp3d-reg-brainstem-spinal': ['nervous'],
    'bp3d-reg-kidneys-adrenals': ['urinary', 'endocrine'],
    'bp3d-reg-diaphragm': ['muscular', 'respiratory'],
    'bp3d-reg-pancreas': ['digestive', 'endocrine'],
    'bp3d-reg-carotid-branch': ['cardiovascular'],
    'za-reg-nerves-thyroid': ['nervous', 'endocrine'],
    'nf-micro-alveolus': ['respiratory', 'cardiovascular'],
    'nf-micro-tissue-capillary': ['cardiovascular'],
    'nf-micro-vessel-wall': ['cardiovascular'],
    'za-resp-lung-lobes': ['respiratory'],
    'bp3d-rep-brain': ['nervous'],
    'bp3d-rep-digestive': ['digestive'],
    'bp3d-rep-spleen': ['lymphatic_immune'],
    'bp3d-rep-musculoskeletal': ['skeletal', 'muscular'],
}
SCALE_OF = {'bp3d-body-skin': 'body', 'bp3d-cv-preview': 'organ', 'nf-micro-alveolus': 'tissue', 'nf-micro-tissue-capillary': 'tissue', 'nf-micro-vessel-wall': 'tissue'}
# 낮을수록 먼저 불러온다: 학습 대상 장기 2, 맥락 4, 미리보기·비교용 5
PRIORITY_OF = {'bp3d-body-skin': 4, 'bp3d-rib-cage': 4, 'bp3d-cv-preview': 5, 'bp3d-cv-heart-v2-regions': 3, 'bp3d-cv-heart-v2-valves-rig': 3}
COORDS = {
    'bp3d': 'BodyParts3D 원점, glTF Y-up (+X 환자 왼쪽, +Y 위, +Z 앞), m. glTF (x,y,z) = (X,Z,-Y)×0.001',
    'z-anatomy-aligned': 'Z-Anatomy 좌표에서 측정한 평행 이동 T = (+0.0013, +0.0975, +0.0643) m(Blender Z-up)를 빼서 BodyParts3D 원점에 맞춤(정렬 근사)',
    'concept': '개념 모델 공간 (실제 인체 좌표 아님)',
    'micro-independent': 'STEP 05-C 미세 구조 독립 확대 장면(단위 m, 실제 크기 × display_scale). 장기 안 위치에 정합하지 않음',
}
MICRO_SCALE = {'ORGAN_PART': 'organ', 'TISSUE': 'tissue', 'FUNCTIONAL_UNIT': 'tissue', 'CELL': 'cell', 'ORGANELLE': 'cell', 'MEMBRANE': 'cell', 'MOLECULAR_COMPLEX': 'molecule', 'MOLECULE': 'molecule'}


def rel(path):
    return path.replace('\\', '/')


def main():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'docs', 'references', 'asset_registry.csv'), encoding='utf-8')))
    # 구조 ↔ 자산
    by_asset = {}
    for f in ['content/anatomy/cardiovascular/structures.json']:
        for s in json.load(open(os.path.join(ROOT, f), encoding='utf-8'))['structures']:
            for a in s.get('asset_ids', []):
                by_asset.setdefault(a, []).append(s['anatomical_id'])
    # STEP 05-B: 전신 Atlas 구조(모델 구조만) ↔ 라이브러리 패키지
    atlas_path = os.path.join(ROOT, 'content/anatomy/atlas/structures.json')
    if os.path.exists(atlas_path):
        for s in json.load(open(atlas_path, encoding='utf-8'))['structures']:
            if s.get('kind') == 'model':
                for a in s.get('asset_ids', []):
                    by_asset.setdefault(a, []).append(s.get('side_of') or s['anatomical_id'])
    # STEP 05-C: 미세 구조 카탈로그(모델 개념 + 구성 요소 개념) ↔ 미세 자산
    micro_level = {}
    micro_path = os.path.join(ROOT, 'content/anatomy/micro/catalog.json')
    if os.path.exists(micro_path):
        for e in json.load(open(micro_path, encoding='utf-8'))['entries']:
            aid = e['asset_ids'][0]
            micro_level[aid] = e['level']
            ids = [e['registry_concept_id']] + [c['registry_concept_id'] for c in e['components']]
            for x in ids:
                if x and x not in by_asset.get(aid, []):
                    by_asset.setdefault(aid, []).append(x)
    for s in json.load(open(os.path.join(ROOT, 'content/anatomy/regulation/prep-04c.json'), encoding='utf-8'))['structures']:
        m = s.get('model') or ''
        if ':' in m:
            by_asset.setdefault(m.split(':')[0], []).append(s['id'])
    assets = []
    for r in rows:
        fn = r.get('file_name', '')
        if not fn.endswith('.glb') or not r.get('deployable', '').startswith('YES'):
            continue
        if not (fn.startswith('assets/anatomy/') or fn.startswith('assets/micro/')):
            continue   # 엔진 시험 자산(nf-test-rig 등)은 해부학 매니페스트에서 뺀다
        aid = r['asset_id']
        lod_group, lod_level = aid, 0
        if '-lod' in aid:
            lod_group, lod_level = aid.split('-lod')[0], int(aid.split('-lod')[1])
        base = lod_group
        systems = SYSTEM_OF.get(base)
        if not systems:
            reg = r.get('anatomical_system', '')
            micro_sys = [x for x in reg.split(',') if x in SYSTEMS] if base in micro_level else []
            systems = micro_sys if base in micro_level else [reg] if reg in SYSTEMS else (['cardiovascular'] if 'cardiovascular' in reg or 'systemic' in reg else ['UNKNOWN'])
        cat = r.get('source_category', '')
        coord = 'micro-independent' if base in micro_level else 'concept' if cat == 'Self-made' else ('z-anatomy-aligned' if cat == 'Z-Anatomy' else 'bp3d')
        deps = []
        ids = sorted(set(by_asset.get(base, [])))
        assets.append({
            'asset_id': aid,
            'url': rel(fn),
            'display_name': r.get('display_name') or r.get('anatomical_structure', '')[:80],
            'anatomical_system': systems,
            'registry_system': r.get('anatomical_system', ''),
            'anatomical_ids': ids,
            'scale_level': MICRO_SCALE[micro_level[base]] if base in micro_level else SCALE_OF.get(base, 'organ'),
            'micro_level': micro_level.get(base),
            'lod_group': lod_group,
            'lod_level': lod_level,
            'file_size': int(r['file_size']) if r.get('file_size', '').isdigit() else None,
            'triangles': int(r['triangle_count']) if r.get('triangle_count', '').isdigit() else None,
            'mesh_count': int(r['mesh_count']) if r.get('mesh_count', '').isdigit() else None,
            'dependencies': deps,
            'load_priority': PRIORITY_OF.get(base, 2),
            'source': r.get('source', ''),
            'source_category': cat,
            'license': r.get('license', ''),
            'license_file': r.get('license_file', ''),
            'attribution': r.get('attribution', ''),
            'coordinate_system': coord,
            'verification_status': r.get('verification_status', ''),
            'anatomy_review_status': r.get('anatomy_review_status', ''),
            'sha256': r.get('sha256', ''),
        })
    # LOD 그룹: 실제로 있는 수준만
    groups = {}
    for a in assets:
        groups.setdefault(a['lod_group'], []).append(a['lod_level'])
    lods = {g: sorted(v) for g, v in groups.items() if len(v) > 1}
    for a in assets:
        if not os.path.exists(os.path.join(ROOT, a['url'])):
            raise SystemExit('파일 없음: ' + a['url'])
    out = {
        'version': 1,
        'generated_by': 'tools/content/make_asset_manifest.py',
        'note': '배포 가능한 해부학·개념 GLB 목록. 해부학 개념 ID(anatomical_ids)와 자산 ID를 나눈다. 계통 이름은 11개 계통 ID. 등록 구조 수와 모델 확보 수는 다르다(docs/development/ANATOMY_COVERAGE.md).',
        'systems': [{'id': s, 'name_ko': SYSTEM_KO[s], 'assets': sorted(a['asset_id'] for a in assets if s in a['anatomical_system'])} for s in SYSTEMS],
        'scale_levels': SCALES,
        'coordinate_systems': COORDS,
        'lod_groups': lods,
        'assets': assets,
    }
    os.makedirs(os.path.join(ROOT, 'content', 'assets'), exist_ok=True)
    path = os.path.join(ROOT, 'content', 'assets', 'manifest.json')
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('WROTE', path, len(assets), 'assets; lod groups', lods)
    for s in out['systems']:
        print(' ', s['id'], len(s['assets']))


main()
