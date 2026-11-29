# STEP 05-B 전신 모델 라이브러리·Atlas 데이터 테스트
# 실행: 프로젝트 폴더에서  python tests/test_anatomy_library.py
# 확인: 자산 파일·해시, 노드 ↔ 구조 연결, element 중복 없음, 11개 계통, 좌우 폐, 그룹 = 하위 노드 합집합,
#       대체 표면·덮는 막 기본 숨김, 라이선스 분리·제외 객체, 외부 ID 형식, 매니페스트·대장·Registry 연결, 좌표 범위

import sys
import json
import hashlib
import os
import re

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


def sha256(path):
    h = hashlib.sha256()
    f = open(path, 'rb')
    h.update(f.read())
    f.close()
    return h.hexdigest()


scene = load('content/anatomy/atlas/scene.json')
structs = load('content/anatomy/atlas/structures.json')['structures']
lib = load('content/anatomy/atlas/library.json')
by_id = {}
for s in structs:
    by_id[s['anatomical_id']] = s
assets = {}
for a in scene['assets']:
    assets[a['asset_id']] = a
models = [s for s in structs if s['kind'] == 'model']
groups = [s for s in structs if s['kind'] == 'group']

# 1. 자산 파일
missing = [a['url'] for a in scene['assets'] if not os.path.exists(a['url'])]
check('장면 자산 파일이 모두 있다 ({}개)'.format(len(scene['assets'])), len(missing) == 0)
check('모든 자산은 지연 로딩(레이어를 켤 때)', all(a['load'] == 'lazy' for a in scene['assets']))
check('GLB 파일 하나가 10 MB를 넘지 않는다(GitHub 100 MiB 제한보다 훨씬 작게)', all(os.path.getsize(a['url']) < 10 * 1024 * 1024 for a in scene['assets']))

# 2. meta.json 해시와 노드
bad_hash = []
meta_nodes = {}
for a in scene['assets']:
    mp = a['url'][:-4] + '.meta.json'
    if a['asset_id'] == 'za-resp-lung-lobes':
        continue
    if not os.path.exists(mp):
        bad_hash.append(a['asset_id'] + ' (meta 없음)')
        continue
    m = load(mp)
    if m['sha256'] != sha256(a['url']):
        bad_hash.append(a['asset_id'])
    meta_nodes[a['asset_id']] = set(n['node'] for n in m['nodes'])
check('패키지 meta.json의 sha256 = 실제 GLB', len(bad_hash) == 0)

# 3. 구조 → 노드 연결
dangling = []
for s in models:
    for o in s['objects']:
        if o['asset_id'] not in assets:
            dangling.append(s['anatomical_id'])
        elif o['asset_id'] in meta_nodes and o['node'] not in meta_nodes[o['asset_id']]:
            dangling.append(s['anatomical_id'] + ':' + o['node'])
check('모델 구조의 노드가 모두 패키지 안에 있다', len(dangling) == 0)
used = {}
dup = 0
for s in models:
    for o in s['objects']:
        k = o['asset_id'] + ':' + o['node']
        if k in used:
            dup += 1
        used[k] = s['anatomical_id']
check('노드 하나는 모델 구조 하나에만 속한다', dup == 0)

# 4. BodyParts3D element 중복 없음·전부 변환
fj = []
for a in scene['assets']:
    if a['asset_id'].startswith('bp3d-'):
        fj += list(meta_nodes.get(a['asset_id'], []))
check('BodyParts3D element 2,229개가 한 번씩만 들어 있다', len(fj) == 2229 and len(set(fj)) == 2229)

# 5. 계통·레이어
layers = set(l['id'] for l in scene['layers'])
check('레이어 15개 이상 (11개 계통 + 나눔)', len(layers) >= 15)
systems = set()
for s in models:
    if s.get('anatomical_system'):
        systems.add(s['anatomical_system'])
check('모델 구조가 11개 계통 모두에 있다', len(systems & {'skeletal', 'muscular', 'nervous', 'cardiovascular', 'respiratory', 'digestive', 'urinary',
                                               'endocrine', 'lymphatic_immune', 'integumentary', 'reproductive'}) == 11)
check('모든 구조의 레이어가 장면 레이어 안에 있다', all(set(s['layer_groups']) <= layers for s in models))
check('구조 하나가 여러 레이어에 속할 수 있다(공통 ID: 예 이자 → 소화기·내분비)', any(len(s['layer_groups']) > 1 for s in models))

# 6. 주요 장기
for aid, name in [('ana.upper_lobe_of_right_lung', '오른폐 위엽'), ('ana.middle_lobe_of_right_lung', '오른폐 중간엽'), ('ana.upper_lobe_of_left_lung', '왼폐 위엽'),
                  ('cv.heart', '심장(그룹)'), ('ana.liver', '간(그룹)'), ('ana.brain', '뇌(그룹)'), ('reg.right_kidney', '오른콩팥'), ('ana.urinary_bladder', '방광')]:
    check('주요 구조 있음: ' + name, aid in by_id and len(by_id[aid]['objects']) > 0)
rl = by_id.get('cv.right_lung')
ll = by_id.get('cv.left_lung')
check('좌우 폐 그룹: 오른폐 3엽, 왼폐 2엽 (Z-Anatomy 폐엽)', rl is not None and ll is not None and
      sum(1 for c in rl['children'] if 'lobe' in c) == 3 and sum(1 for c in ll['children'] if 'lobe' in c) == 2)

# 7. 그룹 objects = 하위 잎 노드 합집합 (대체 표면 제외)
def leaves(aid, seen):
    out = []
    if aid in seen:
        return out
    seen.add(aid)
    s = by_id[aid]
    if s['kind'] == 'model':
        return [aid]
    for c in s['children']:
        out += leaves(c, seen)
    return out


bad = 0
for g in groups[:400]:
    want = set()
    for l in leaves(g['anatomical_id'], set()):
        if 'alternates' in by_id[l]['layer_groups']:
            continue
        for o in by_id[l]['objects']:
            want.add(o['asset_id'] + ':' + o['node'])
    have = set(o['asset_id'] + ':' + o['node'] for o in g['objects'])
    if want != have:
        bad += 1
check('상위 구조의 노드 = 하위 구조 노드의 합집합 (그룹 400개 검사)', bad == 0)
check('부모·자식 연결이 서로 맞다', all(by_id[s['parent_id']] and s['anatomical_id'] in by_id[s['parent_id']]['children'] for s in structs if s['parent_id']))

# 8. 겹침·덮는 막
alt = [s for s in models if 'alternates' in s['layer_groups']]
check('복합 대체 표면은 대체 표면 레이어에만 (기본 숨김 레이어)', len(alt) >= 5 and all(s['layer_groups'] == ['alternates'] for s in alt)
      and not [l for l in scene['layers'] if l['id'] == 'alternates'][0]['visible'])
hidden_names = set(s['name_en'].lower() for s in models if s.get('default_hidden'))
check('가슴막·큰그물막은 기본 숨김', any('pleura' in n for n in hidden_names) and any('omentum' in n for n in hidden_names))

# 9. 라이선스
za_assets = [a for a in lib['assets'] if a['asset_id'].startswith('za-')]
bp_assets = [a for a in lib['assets'] if a['asset_id'].startswith('bp3d-')]
check('Z-Anatomy 자산은 모두 CC-BY-SA-4.0, BodyParts3D 자산은 CC-BY-4.0 (파일 분리)',
      all(a['license'] == 'CC-BY-SA-4.0' for a in za_assets) and all(a['license'] == 'CC-BY-4.0' for a in bp_assets))
za_names = []
for a in scene['assets']:
    if a['asset_id'].startswith('za-') and a['asset_id'] in meta_nodes:
        m = load(a['url'][:-4] + '.meta.json')
        for n in m['nodes']:
            za_names.append(n['original_object_id'])
excl = [n for n in za_names if re.search(r'^(Kidney|Renal pelvis|Cochlea(?! nerve)|Vestibule|Malleus|Incus|Stapes)|semicircular|White matter', n)]
check('NC·출처 불명 Z-Anatomy 객체(속귀·콩팥·White matter·귓속뼈)가 없다', len(excl) == 0)
check('화면 출처 표기에 BodyParts3D와 Z-Anatomy가 모두 있다', 'BodyParts3D' in scene['credits'] and 'Z-Anatomy' in scene['credits'] and 'CC-BY-SA' in scene['credits'])

# 10. ID 형식 (외부 ID를 만들지 않음)
fma_ok = all(s['fma_id'] is None or re.match(r'^FMA:\d+$', s['fma_id']) for s in structs)
uber_ok = all(s['uberon_id'] is None or re.match(r'^UBERON:\d{7}$', s['uberon_id']) for s in structs)
za_internal = [s for s in models if s['anatomical_id'].startswith('za.')]
check('FMA·UBERON ID 형식이 원본 형식', fma_ok and uber_ok)
check('Registry 밖 Z-Anatomy 구조(za.*)에는 외부 ID가 없다', all(not s['fma_id'] and not s['uberon_id'] for s in za_internal))

# 11. 매니페스트·대장·Registry
man = load('content/assets/manifest.json')
man_ids = set(a['asset_id'] for a in man['assets'])
check('라이브러리 자산이 모두 content/assets/manifest.json에 있다', all(a['asset_id'] in man_ids for a in lib['assets']))
f = open('docs/references/asset_registry.csv', encoding='utf-8')
csv_text = f.read()
f.close()
check('라이브러리 자산이 모두 asset_registry.csv에 있다', all((a['asset_id'] + ',') in csv_text for a in lib['assets']))
links = load('content/anatomy/registry/assets/asset_links.json')['links']
check('Registry asset_links에 Atlas 노드 연결이 있다', sum(1 for k in links if k.startswith('bp3d-') and k in assets) >= 60)
cov = load('content/anatomy/registry/coverage/coverage.json')
check('Registry 엔진 연결 개념이 05-A(750)보다 많다', cov['totals']['integrated'] > 2000)
ml = load('content/anatomy/registry/coverage/model-library.json')
check('모델 확보 현황: 파일 수 ≠ 구조 수, 전문가 검토 0으로 표시', ml['summary']['model_files_library'] < ml['summary']['atlas_model_structures'] and ml['summary']['expert_reviewed'] == 0)

# 12. 좌표 (BodyParts3D 원점·단위 m, 중심 정렬 없음)
skin = [s for s in models if s['name_en'].lower() in ('skin', 'skin of body')]
check('피부 경계: 높이 약 1.6~1.8 m, 발바닥 근처 원점', len(skin) == 1 and -0.1 < skin[0]['box'][0][1] < 0.05 and 1.55 < skin[0]['box'][1][1] < 1.8)
heart = by_id['cv.heart']['box']
check('심장은 가슴 높이(1.1~1.4 m), 가운데 약간 왼쪽', 1.1 < (heart[0][1] + heart[1][1]) / 2 < 1.4 and -0.05 < (heart[0][0] + heart[1][0]) / 2 < 0.08)
regions = [v for v in scene['views'] if v.get('box')]
check('영역 보기 6개(머리·목, 가슴, 배, 골반, 팔, 다리)', len(regions) == 6)

print('')
print('결과: {}개 통과, {}개 실패'.format(passed, failed))
if failed > 0:
    sys.exit(1)
