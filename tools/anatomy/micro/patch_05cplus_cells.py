# STEP 05-C+ 교재·강의 대조 결과를 세포 사양(cell_specs.json)에 반영한다 (한 번 실행, 다시 실행해도 같은 결과).
# 근거는 docs/development/ANATOMY_STRUCTURE_AUDIT.csv의 reference_id와 쪽·그림 번호에 있다(원문은 비공개).
import json
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cell_specs.json')
d = json.load(open(P, encoding='utf-8'))
by = {c['id']: c for c in d['cells']}

# 1) 교재 용어를 기본 이름으로(괄호 안은 다른 이름). 근거: 해부 Ch16·Ch19 그림, 비뇨계통 강의
RENAME = {
    'cell.sertoli': '영양세포(세르톨리세포)',
    'cell.leydig': '사이질세포(레이디히세포)',
    'cell.chief': '으뜸세포(위, 주세포)',
    'cell.kupffer': '별큰포식세포(쿠퍼세포)',
    'cell.podocyte': '발세포(족세포)',
    'cell.pancreatic_alpha': '이자섬 알파세포',
    'cell.pancreatic_beta': '이자섬 베타세포',
    'cell.pancreatic_delta': '이자섬 델타세포',
    'cell.proximal_tubule': '토리쪽세관(근위세관) 상피세포',
    'cell.distal_tubule': '먼쪽세관(원위세관) 상피세포',
    'cell.enterocyte': '창자 흡수상피세포(장상피세포)',
    'cell.collecting_duct_principal': '집합관 주세포(밝은세포)',
    'cell.oocyte': '이차난모세포(난자)',
}
for k, v in RENAME.items():
    by[k]['ko'] = v

# 2) 정량: 정자 전체 길이 약 60 µm (교재 그림 19-4)
sp = by['cell.spermatozoon']
sp['size_um'] = 60
sp['features'] = ['머리(핵·첨체)·목(중심소체)·중간부분(사립체 나선)·꼬리(편모) — 교재 그림 19-4', '전체 길이 약 60 µm(교재)']
sp['source_note'] = 'TEXTBOOK_FIGURE: 해부 Ch19 그림 19-4'

# 3) 새 세포(교재·강의에 나오는데 라이브러리에 없던 것)
NEW = [
    {'id': 'cell.spermatogonium', 'ko': '정조세포', 'en': 'spermatogonium', 'cl_name': 'spermatogonium', 'group': 'organ', 'systems': ['reproductive'],
     'arch': 'round', 'size_um': 12, 'p': {'d': 12, 'scale': [1.0, 1.0, 0.85], 'nucleus': {'r': 0.38}, 'organelles': {'mito': 6}},
     'features': ['정세관 바닥막 쪽(두배수체, 유사분열) — 교재 그림 19-2c·19-3'], 'source_note': 'TEXTBOOK_FIGURE: 해부 Ch19 그림 19-2c, 19-3'},
    {'id': 'cell.primary_spermatocyte', 'ko': '일차정모세포(분열 중인 정모세포)', 'en': 'primary spermatocyte', 'cl_name': 'primary spermatocyte', 'group': 'organ',
     'systems': ['reproductive'], 'arch': 'round', 'size_um': 18, 'p': {'d': 18, 'nucleus': {'r': 0.4, 'chromatin': True}, 'organelles': {'mito': 8}},
     'features': ['감수분열 — 정세관 중간층(교재 그림 19-2c·19-3)'], 'source_note': 'TEXTBOOK_FIGURE: 해부 Ch19 그림 19-2c, 19-3'},
    {'id': 'cell.spermatid', 'ko': '정자세포', 'en': 'spermatid', 'cl_name': 'spermatid', 'group': 'organ', 'systems': ['reproductive'],
     'arch': 'round', 'size_um': 8, 'p': {'d': 8, 'nucleus': {'r': 0.33}, 'organelles': {'mito': 3}},
     'features': ['홑배수체, 내강 쪽 — 정자완성으로 정자가 됨(교재 그림 19-3)'], 'source_note': 'TEXTBOOK_FIGURE: 해부 Ch19 그림 19-2c, 19-3'},
    {'id': 'cell.pancreatic_acinar', 'ko': '이자꽈리세포(외분비세포)', 'en': 'pancreatic acinar cell', 'cl_name': 'pancreatic acinar cell', 'group': 'organ',
     'systems': ['digestive'], 'arch': 'prism', 'size_um': 14, 'p': {'r': 5, 'h': 12, 'nucleus': {'rx': 0.42, 'rz': 0.16, 'z': 0.25},
     'organelles': {'rer': 5, 'rer_w': 6, 'rer_h': 3, 'rer_offset': [0, 0, -3], 'granules': {'n': 34, 'r': 0.45, 'mat': 'granule_pale'}, 'golgi': True, 'golgi_offset': [0, 0, 1]}},
     'features': ['이자꽈리(샘꽈리)를 이루는 외분비세포 — 소화효소 과립(교재 그림 16-13b)'], 'source_note': 'TEXTBOOK_FIGURE: 해부 Ch16 그림 16-13b'},
    {'id': 'cell.collecting_duct_intercalated', 'ko': '집합관 사이세포(어두운세포)', 'en': 'collecting duct intercalated cell', 'cl_name': 'kidney collecting duct intercalated cell',
     'group': 'organ', 'systems': ['urinary'], 'arch': 'prism', 'size_um': 10, 'p': {'r': 5, 'h': 9, 'nucleus': {'rx': 0.4, 'rz': 0.22, 'z': 0.55},
     'organelles': {'mito': 22, 'vesicle': 18, 'vesicle_scale': 0.7}, 'microvilli': 14, 'mv_len': 0.8},
     'features': ['미토콘드리아가 많아 어둡게 보임, A형·B형(산·염기 분비) — 비뇨계통 강의 p39'], 'source_note': 'LECTURE: 비뇨계통 p36–39'},
    {'id': 'cell.ependymal', 'ko': '뇌실막세포(상의세포)', 'en': 'ependymal cell', 'cl_name': 'ependymal cell', 'group': 'nervous', 'systems': ['nervous'],
     'arch': 'prism', 'size_um': 12, 'p': {'r': 4, 'h': 10, 'nucleus': {'rx': 0.45, 'rz': 0.2, 'z': 0.4}, 'organelles': {'mito': 6}, 'cilia': 12, 'cilia_len': 5},
     'features': ['뇌실·중심관을 덮는 섬모 상피, 뇌척수액 쪽 — 신경조직 강의 그림 10.6'], 'source_note': 'LECTURE_FIGURE: 신경조직 강의 p9 그림 10.6'},
]
have = {c['id'] for c in d['cells']}
for c in NEW:
    if c['id'] in have:
        by[c['id']].update(c)
    else:
        d['cells'].append(c)
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('cells', len(d['cells']))
