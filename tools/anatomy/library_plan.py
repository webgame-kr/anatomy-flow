# STEP 05-B: BodyParts3D 전신 모델 라이브러리 계획 (개발 도구, 수업 범위 밖)
#
# 하는 일
#   1. isa ZIP 안의 OBJ element 2,234개를 실제로 열어 머리글(Concept/이름/경계)·정점·면 수·형상 해시를 읽는다.
#   2. element → 해부학 개념(FMA) → Registry anatomical_id 를 잇는다. 머리글에 개념이 없으면
#      isa_element_parts.txt 에서 그 element를 담은 가장 구체적인(element 수가 가장 적은) 개념을 쓴다.
#   3. 계통(11개)·영역·좌우·조직 종류(재질)를 정한다. 근거를 element마다 남긴다.
#   4. 중복(형상 해시 같음)과 복합 표면(다른 element 개념을 PART_OF로 품는 개념의 element)을 찾는다.
#   5. 계통 × 영역(× 좌우) 패키지로 나누고(삼각형 상한), 필요한 OBJ만 raw-models/.../extracted/isa/ 로 푼다.
#   6. Blender 일괄 변환 계획(tools/out/b05/packages/<id>/plan.json)을 만든다.
# 실행: python tools/anatomy/library_plan.py [--extract]
# 결과: tools/out/b05/library_plan.json (Git 제외), tools/out/b05/packages/*/plan.json
# 원칙: 원본 OBJ는 읽기만 한다. 해부학 ID를 새로 만들지 않는다(Registry에 없는 개념은 기록만).
import argparse
import collections
import csv
import hashlib
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
BP = os.path.join(ROOT, 'raw-models', 'bodyparts3d')
ZIP = os.path.join(BP, 'archives', 'isa_BP3D_4.0_obj_99.zip')
EXTRACT_DIR = os.path.join(BP, 'extracted', 'isa')
EXTRACT_MANIFEST = os.path.join(BP, 'extracted', 'manifest.csv')
OUT = os.path.join(ROOT, 'tools', 'out', 'b05')
SCAN_CACHE = os.path.join(OUT, 'bp3d_elements.json')
SOURCE_URL = 'https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST/isa_BP3D_4.0_obj_99.zip'

TRI_CAP = 260000          # 패키지 하나의 삼각형 상한 (측정 뒤 조정: 모바일 첫 화면 부담)

# ---- IS-A 조상으로 조직 종류를 정하는 기준 개념 (BodyParts3D isa_element_parts.txt 에 있는 FMA) ----
A_ARTERY, A_VEIN = 'FMA50720', 'FMA50723'
A_PULM_ARTERY, A_PULM_VEIN, A_PORTAL = 'FMA66326', 'FMA66643', 'FMA66645'
A_VASCULAR = 'FMA50722'
A_MUSCLE = {'FMA5022', 'FMA10474', 'FMA85453'}
A_BONE, A_CARTILAGE = 'FMA5018', 'FMA55107'
A_BRONCHIAL = 'FMA12224'
A_NEURAL = {'FMA256237', 'FMA55676', 'FMA11195', 'FMA83143', 'FMA61820', 'FMA61996'}

# 재질(교육용 구분 색). 동맥 빨강·정맥 파랑은 관례적 교육 색이며 실제 혈액 색이 아니다.
MATERIALS = {
    'bone': {'color': '#e6dcc3', 'roughness': 0.72, 'ko': '뼈'},
    'tooth': {'color': '#f2eee2', 'roughness': 0.35, 'ko': '치아'},
    'cartilage': {'color': '#b9d3d6', 'roughness': 0.45, 'ko': '연골·원판'},
    'ligament': {'color': '#c4a86a', 'roughness': 0.5, 'ko': '인대·막'},
    'muscle': {'color': '#b4534e', 'roughness': 0.62, 'ko': '골격근'},
    'tendon': {'color': '#d9d2c0', 'roughness': 0.5, 'ko': '힘줄·근막'},
    'heart': {'color': '#a8443f', 'roughness': 0.55, 'ko': '심장'},
    'artery': {'color': '#c8393a', 'roughness': 0.45, 'ko': '동맥(교육용 색)'},
    'vein': {'color': '#3f62b5', 'roughness': 0.45, 'ko': '정맥(교육용 색)'},
    'pulm_artery': {'color': '#5872c2', 'roughness': 0.45, 'ko': '폐동맥(교육용 색: 산소 적은 혈액)'},
    'pulm_vein': {'color': '#d0545a', 'roughness': 0.45, 'ko': '폐정맥(교육용 색: 산소 많은 혈액)'},
    'portal': {'color': '#7d58a8', 'roughness': 0.45, 'ko': '문맥계(교육용 색)'},
    'cns': {'color': '#e9cfc2', 'roughness': 0.6, 'ko': '뇌·척수'},
    'csf': {'color': '#8fc4e6', 'roughness': 0.3, 'ko': '뇌실(공간 형상)'},
    'nerve': {'color': '#f0c94a', 'roughness': 0.5, 'ko': '신경'},
    'eye': {'color': '#e8e4dc', 'roughness': 0.3, 'ko': '눈'},
    'airway': {'color': '#d7a7a4', 'roughness': 0.5, 'ko': '기도'},
    'airway_cartilage': {'color': '#c3d8d8', 'roughness': 0.45, 'ko': '기도 연골'},
    'gut': {'color': '#d69a86', 'roughness': 0.58, 'ko': '소화관'},
    'liver': {'color': '#8a3b2d', 'roughness': 0.55, 'ko': '간'},
    'bile': {'color': '#6b9a4b', 'roughness': 0.5, 'ko': '쓸개·담관'},
    'gland': {'color': '#c98a6a', 'roughness': 0.55, 'ko': '샘'},
    'kidney': {'color': '#8e3f3a', 'roughness': 0.55, 'ko': '콩팥'},
    'urinary': {'color': '#d8b25c', 'roughness': 0.5, 'ko': '요로'},
    'lymphoid': {'color': '#9a5a8e', 'roughness': 0.55, 'ko': '림프 기관'},
    'repro': {'color': '#c97b8e', 'roughness': 0.55, 'ko': '생식기관'},
    'skin': {'color': '#e3bfa4', 'roughness': 0.7, 'ko': '피부'},
    'other': {'color': '#b8b0a6', 'roughness': 0.6, 'ko': '기타'},
}
TISSUE_SYSTEM = {'bone': 'skeletal', 'tooth': 'digestive', 'cartilage': 'skeletal', 'ligament': 'skeletal', 'muscle': 'muscular',
                 'tendon': 'muscular', 'heart': 'cardiovascular', 'artery': 'cardiovascular', 'vein': 'cardiovascular',
                 'pulm_artery': 'cardiovascular', 'pulm_vein': 'cardiovascular', 'portal': 'cardiovascular', 'cns': 'nervous',
                 'csf': 'nervous', 'nerve': 'nervous', 'eye': 'nervous', 'airway': 'respiratory', 'airway_cartilage': 'respiratory',
                 'gut': 'digestive', 'liver': 'digestive', 'bile': 'digestive', 'gland': 'endocrine', 'kidney': 'urinary',
                 'urinary': 'urinary', 'lymphoid': 'lymphatic_immune', 'repro': 'reproductive', 'skin': 'integumentary'}
REGION_KO = {'head_neck': '머리·목', 'thorax': '가슴', 'abdomen': '배', 'pelvis': '골반·샅', 'upper_limb': '팔', 'lower_limb': '다리',
             'trunk_wall': '몸통 벽', 'whole': '전신'}
SIDE_KO = {'left': '왼쪽', 'right': '오른쪽', 'mid': '가운데'}


def scan_zip():
    """ZIP 안의 OBJ를 실제로 열어 머리글·크기·형상 해시를 읽는다 (캐시: ZIP sha256이 같으면 다시 읽지 않음)."""
    zsha = common.sha256(ZIP)
    if os.path.exists(SCAN_CACHE):
        cached = common.jload(SCAN_CACHE)
        if cached.get('_zip_sha256') == zsha:
            return cached['elements'], zsha
    z = zipfile.ZipFile(ZIP)
    out = {}
    for info in z.infolist():
        if not info.filename.endswith('.obj'):
            continue
        data = z.read(info)
        fid = info.filename.split('/')[-1][:-4]
        head, v, f, geo = {}, 0, 0, hashlib.sha1()
        for line in data.split(b'\n'):
            if line.startswith(b'#'):
                m = re.match(rb'# ([^:(]+?)\s*(?:\(mm\)|\(cm3\))?\s*: (.*)', line)
                if m:
                    head[m.group(1).decode().strip()] = m.group(2).decode(errors='replace').strip()
                continue
            geo.update(line)
            if line.startswith(b'v '):
                v += 1
            elif line.startswith(b'f '):
                f += 1
        b = re.findall(r'\(([-\d.]+),([-\d.]+),([-\d.]+)\)', head.get('Bounds', ''))
        out[fid] = {'member': info.filename, 'crc32': '%08x' % info.CRC, 'bytes': info.file_size,
                    'concept': head.get('Concept ID') or None, 'name': head.get('English name') or None,
                    'rep': head.get('Representation ID') or None, 'volume_cm3': head.get('Volume'),
                    'bounds': [[float(x) for x in t] for t in b], 'v': v, 'f': f, 'geo_sha1': geo.hexdigest()}
    common.jdump(SCAN_CACHE, {'_zip_sha256': zsha, 'elements': out}, compact=True)
    return out, zsha


def read_element_parts():
    """concept → element 목록, element → 조상 concept 집합 (IS-A 트리, 원본 파일 그대로)."""
    by_el = collections.defaultdict(set)
    cnt = collections.Counter()
    names = {}
    with open(os.path.join(BP, 'metadata', 'isa_element_parts.txt'), encoding='utf-8') as fh:
        for line in fh:
            p = line.rstrip('\r\n').split('\t')
            if len(p) < 3 or p[0] == 'concept id':
                continue
            by_el[p[2]].add(p[0])
            cnt[p[0]] += 1
            names[p[0]] = p[1]
    return by_el, cnt, names


def tissue_of(anc, name, reg):
    n = (name or '').lower()
    syss = set(reg.get('anatomical_systems') or []) if reg else set()
    prim = reg.get('primary_system') if reg else None
    if n in ('skin', 'eyebrow'):
        return 'skin', 'name'
    if 'tooth' in n or 'teeth' in n:
        return 'tooth', 'name'
    if 'hepatovenous segment' in n or re.search(r'lobe of liver', n):
        return 'liver', 'name'               # 간 구역(Couinaud, 간정맥 기준) = 간 실질. 'venous'가 들어 있어도 혈관이 아니다
    if A_PULM_ARTERY in anc:
        return 'pulm_artery', 'isa:pulmonary artery'
    if A_PULM_VEIN in anc:
        return 'pulm_vein', 'isa:pulmonary vein'
    if A_PORTAL in anc or 'portal vein' in n:
        return 'portal', 'isa:portal vein'
    if A_ARTERY in anc or re.search(r'arter|aorta|arterial arch|palmar arch', n):
        return 'artery', 'isa:artery' if A_ARTERY in anc else 'name'
    if A_VEIN in anc or re.search(r'\bvein|venous|sinus of dura|coronary sinus|vena', n):
        return 'vein', 'isa:vein' if A_VEIN in anc else 'name'
    if A_VASCULAR in anc:
        return 'artery', 'isa:vascular tree'
    if anc & A_MUSCLE:
        return 'muscle', 'isa:muscle organ'
    if re.search(r'trapezius|deltoid|pectoralis|longus colli|cricothyroid|muscle|levator|sphincter|constrictor', n):
        return 'muscle', 'name'
    if 'interpeduncular fossa' in n:
        return 'cns', 'name'
    if re.search(r'tendon|aponeuros|tract\b|retinacul|linea alba|fascia|tendinous', n):
        return 'tendon', 'name'
    if A_BONE in anc:
        return 'bone', 'isa:bone organ'
    if A_BRONCHIAL in anc or 'bronch' in n:
        return 'airway', 'isa:tracheobronchial tree'
    if A_CARTILAGE in anc:
        return ('airway_cartilage' if prim == 'respiratory' or re.search(r'thyroid cart|cricoid|arytenoid|epiglott|trache|corniculate|cuneiform cart', n)
                else 'cartilage'), 'isa:cartilage organ'
    if re.search(r'intervertebral disc|meniscus|articular disc|labrum', n):
        return 'cartilage', 'name'
    if re.search(r'ligament|membrane|capsule|interosseous|conus elasticus|tendinous ring', n):
        return 'ligament', 'name'
    if re.search(r'\bnerve\b|nerve$|ganglion|plexus of nerve|chiasm|optic tract', n):
        return 'nerve', 'name'
    if re.search(r'ventricle|aqueduct|central canal|interventricular foramen', n) and 'nervous' in syss | {prim}:
        return 'csf', 'name'
    if re.search(r'eyeball|cornea|lens|retina|iris|sclera|vitreous|choroid of eye|ciliary body', n):
        return 'eye', 'name'
    if anc & A_NEURAL or prim == 'nervous':
        return 'cns', 'isa:neuraxis' if anc & A_NEURAL else 'registry'
    if prim == 'cardiovascular' or 'heart' in n or re.search(r'atri|ventric|valve|cusp|papillary|chorda', n):
        return 'heart', 'registry' if prim == 'cardiovascular' else 'name'
    if re.search(r'liver|hepat|caudate lobe|quadrate lobe', n):
        return ('bile' if re.search(r'duct', n) else 'liver'), 'name'
    if re.search(r'gallbladder|bile|cystic duct', n):
        return 'bile', 'name'
    if re.search(r'adrenal gland|suprarenal gland', n):
        return 'gland', 'name'
    if re.search(r'kidney|renal', n):
        return 'kidney', 'name'
    if re.search(r'ureter|bladder|urethra', n):
        return 'urinary', 'name'
    if re.search(r'thym|spleen|tonsil|lymph', n):
        return 'lymphoid', 'name'
    if re.search(r'testis|epididym|prostat|seminal|penis|glans|scrot|ovar|uter|vagin|ductus deferens|spermatic', n):
        return 'repro', 'name'
    if re.search(r'thyroid gland|parathyroid|adrenal|suprarenal gland|pituitar|pineal|pancrea|hypophys', n):
        return 'gland', 'name'
    if re.search(r'gland', n):
        return 'gland', 'name'
    if prim == 'respiratory' or re.search(r'trachea|larynx|pharynx|nasal|lung', n):
        return 'airway', 'registry' if prim == 'respiratory' else 'name'
    if prim == 'digestive' or re.search(r'esophag|stomach|duoden|jejun|ileum|colon|cecum|rectum|anal|tongue|gingiva|palate|intestin|appendix|mesenter', n):
        return 'gut', 'registry' if prim == 'digestive' else 'name'
    if prim in TISSUE_SYSTEM.values():
        return {'urinary': 'urinary', 'lymphatic_immune': 'lymphoid', 'reproductive': 'repro', 'endocrine': 'gland',
                'integumentary': 'skin', 'skeletal': 'bone', 'muscular': 'muscle'}.get(prim, 'other'), 'registry'
    return 'other', 'none'


def region_of(bounds):
    """경계 상자 중심으로 정한 패키지 영역 (GEOMETRY_DERIVED — 해부학 영역 판정이 아니다). 원본 mm, +X=왼쪽, +Z=위."""
    (x0, y0, z0), (x1, y1, z1) = bounds
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    ax = abs(cx)
    if ax > 175:
        return 'upper_limb'                 # 손·아래팔 (팔을 몸 옆에 내린 자세: |x| > 175 mm)
    if cz < 770:
        return 'lower_limb'
    if ax > 140 and cz < 1330:
        return 'upper_limb'
    if cz > 1345:
        return 'head_neck'
    if cz > 1150:
        return 'thorax'
    if cz > 930:
        return 'abdomen'
    return 'pelvis'


def side_of(name, bounds):
    n = (name or '').lower()
    if re.match(r'^(left|.* of left)\b', n) or ' left ' in f' {n} ':
        return 'left', 'name'
    if re.match(r'^(right|.* of right)\b', n) or ' right ' in f' {n} ':
        return 'right', 'name'
    (x0, _, _), (x1, _, _) = bounds
    cx = (x0 + x1) / 2
    if x0 < -5 and x1 > 5 and abs(cx) < 25:
        return 'mid', 'geometry'
    return ('left' if cx > 0 else 'right'), 'geometry'      # BodyParts3D +X = 환자 왼쪽


def load_part_of():
    edges = common.jload(os.path.join(common.REG, 'relationships', 'edges.json'))['edges']
    up = collections.defaultdict(set)
    for e in edges:
        if e[1] == 'PART_OF':
            up[e[0]].add(e[2])
    return up


def ancestors(aid, up, limit=40):
    seen, stack = set(), [aid]
    while stack and len(seen) < 400:
        cur = stack.pop()
        for p in up.get(cur, ()):
            if p not in seen:
                seen.add(p)
                stack.append(p)
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--extract', action='store_true', help='계획에 든 OBJ를 extracted/isa 로 푼다')
    args = ap.parse_args()

    els, zsha = scan_zip()
    by_el, cnt, parts_names = read_element_parts()
    concepts = common.load_concepts()
    byfma = {}
    for c in concepts.values():
        for f in [c.get('fma_id')] + list(c.get('fma_ids_all') or []):
            if f and f not in byfma:
                byfma[f] = c
    up = load_part_of()

    rows = {}
    for fid, e in sorted(els.items()):
        anc = by_el.get(fid, set())
        concept, cname, csrc = e['concept'], e['name'], 'obj_header'
        if not concept:
            # 머리글에 개념이 없는 element: 이 element를 담은 가장 구체적인 개념 (element 수 최소, 이름 순)
            cands = sorted(anc, key=lambda c: (cnt[c], parts_names.get(c, '')))
            concept = cands[0] if cands else None
            cname = parts_names.get(concept) if concept else None
            csrc = 'isa_element_parts:most_specific'
        reg = byfma.get('FMA:' + concept[3:]) if concept else None
        tissue, tsrc = tissue_of(anc, cname, reg)
        prim = reg.get('primary_system') if reg else None
        systems = [s for s in (reg.get('anatomical_systems') or []) if s in common.SYSTEMS] if reg else []
        if prim in common.SYSTEMS:
            system, ssrc = prim, 'registry_primary'
        else:
            system, ssrc = TISSUE_SYSTEM.get(tissue, 'other'), f'tissue:{tissue}'
        # 혈관·근육·뼈는 조직 기준이 더 확실하다 (05-A 계통 추론이 다른 계통으로 보낸 경우를 바로잡음)
        tsys = TISSUE_SYSTEM.get(tissue)
        if tissue in ('artery', 'vein', 'pulm_artery', 'pulm_vein', 'portal', 'muscle', 'bone', 'nerve') and tsys and system != tsys:
            system, ssrc = tsys, f'tissue_override:{tissue} (registry {prim})'
        package_system = system
        if 'endocrine' in systems and system in ('digestive', 'endocrine') and tissue == 'gland':
            package_system = 'endocrine'
        layer_systems = sorted(set(systems + [system, package_system]) & set(common.SYSTEMS)) or [system]
        side, sdsrc = side_of(cname, e['bounds'])
        rows[fid] = {
            'file_id': fid, 'zip_member': e['member'], 'zip_crc32': e['crc32'], 'bytes': e['bytes'],
            'concept_id': concept, 'concept_source': csrc, 'name_en': cname, 'representation_id': e['rep'],
            'anatomical_id': reg['anatomical_id'] if reg else None, 'registry_name_ko': reg.get('name_ko') if reg else None,
            'tissue': tissue, 'tissue_source': tsrc, 'system': system, 'system_source': ssrc, 'package_system': package_system,
            'layer_systems': layer_systems, 'region': region_of(e['bounds']), 'side': side, 'side_source': sdsrc,
            'bounds_mm': e['bounds'], 'vertices': e['v'], 'triangles_obj': e['f'], 'geo_sha1': e['geo_sha1'],
            'flags': [],
        }

    # ---- 중복 형상 ----
    by_geo = collections.defaultdict(list)
    for fid, r in rows.items():
        by_geo[r['geo_sha1']].append(fid)
    for fids in by_geo.values():
        if len(fids) > 1:
            keep = sorted(fids)[0]
            for f in sorted(fids)[1:]:
                rows[f]['flags'].append('DUPLICATE_GEOMETRY')
                rows[f]['duplicate_of'] = keep

    # ---- 복합 표면: 다른 element 개념을 PART_OF 로 품는 개념의 element, 경계 상자도 겹칠 때 ----
    by_aid = collections.defaultdict(list)
    for fid, r in rows.items():
        if r['anatomical_id']:
            by_aid[r['anatomical_id']].append(fid)

    def contains(a, b):
        (ax0, ay0, az0), (ax1, ay1, az1) = a
        (bx0, by0, bz0), (bx1, by1, bz1) = b
        c = ((bx0 + bx1) / 2, (by0 + by1) / 2, (bz0 + bz1) / 2)
        m = 2.0
        return ax0 - m <= c[0] <= ax1 + m and ay0 - m <= c[1] <= ay1 + m and az0 - m <= c[2] <= az1 + m

    for fid, r in rows.items():
        if not r['anatomical_id']:
            continue
        for anc_id in ancestors(r['anatomical_id'], up):
            for other in by_aid.get(anc_id, []):
                if other != fid and contains(rows[other]['bounds_mm'], r['bounds_mm']):
                    rows[other].setdefault('composite_of', []).append(fid)
    # 개념 관계만으로는 겹침이 아니다(동맥 줄기와 가지는 다른 메시). 정점을 2 mm 격자로 비교해
    # 부분 element 정점 중 복합 element 표면 가까이(이웃 격자 포함)에 있는 비율을 잰다. 0.5 이상이면 실제로 겹치는 표면.
    zf = zipfile.ZipFile(ZIP)
    vcache = {}

    def verts(fid):
        if fid not in vcache:
            pts = []
            for line in zf.read(rows[fid]['zip_member']).splitlines():
                if line.startswith(b'v '):
                    x, y, zz = line.split()[1:4]
                    pts.append((float(x), float(y), float(zz)))
            vcache[fid] = pts
        return vcache[fid]

    def grid_of(fids, cell):
        g = set()
        for f in fids:
            g.update((int(x // cell), int(y // cell), int(zz // cell)) for x, y, zz in verts(f))
        return g

    def coverage(target, sources, cell=2.0):
        """target 정점 중 sources 표면(정점 격자, 이웃 포함) 가까이에 있는 비율."""
        grid = grid_of(sources, cell)
        pts = verts(target)
        step = max(1, len(pts) // 3000)
        hit = tot = 0
        for x, y, zz in pts[::step]:
            tot += 1
            i, j, k = int(x // cell), int(y // cell), int(zz // cell)
            if any((i + di, j + dj, k + dk) in grid for di in (-1, 0, 1) for dj in (-1, 0, 1) for dk in (-1, 0, 1)):
                hit += 1
        return hit / tot if tot else 0.0

    # 복합 표면 = 이 element 표면의 80% 이상을 부분 element들이 덮는다 → 부분과 겹치는 대체 표면(기본 숨김, 삭제하지 않음)
    # 일치 부분 = 부분 element가 85% 이상 이 표면 위에 있지만, 이 element에 고유 표면이 남아 있다 → 둘 다 표시(겹침 기록)
    for fid, r in rows.items():
        if not r.get('composite_of'):
            continue
        cands = sorted(set(r['composite_of']))
        r.pop('composite_of')
        cov = round(coverage(fid, cands), 3)
        inside = {b: round(coverage(b, [fid]), 3) for b in cands}
        r['overlap'] = {'self_covered_by_parts': cov, 'part_on_this_surface': inside}
        if cov >= 0.8:
            r['flags'].append('COMPOSITE_SURFACE')
            r['composite_of'] = cands
        elif any(v >= 0.85 for v in inside.values()):
            r['flags'].append('COINCIDENT_PART_SURFACE')
        else:
            r['flags'].append('PART_OF_RELATED_NO_OVERLAP')

    # ---- 패키지 ----
    def pkg_key(r):
        if 'DUPLICATE_GEOMETRY' in r['flags']:
            return None
        if r['package_system'] == 'integumentary':
            return ('integumentary', 'whole', '')
        sub = ''
        if r['package_system'] == 'cardiovascular':
            sub = {'heart': 'heart', 'artery': 'arteries', 'pulm_artery': 'pulmonary', 'pulm_vein': 'pulmonary',
                   'vein': 'veins', 'portal': 'veins'}.get(r['tissue'], 'other')
            if sub == 'heart':
                return ('cardiovascular', 'thorax', 'heart')
            if sub == 'pulmonary':
                return ('cardiovascular', 'thorax', 'pulmonary')
        if r['package_system'] == 'skeletal':
            sub = 'joints' if r['tissue'] in ('ligament', 'cartilage') else ''
        if r['package_system'] in ('endocrine', 'lymphatic_immune', 'urinary', 'reproductive'):
            return (r['package_system'], 'whole', '')
        if r['package_system'] == 'nervous' and r['tissue'] in ('cns', 'csf'):
            return ('nervous', 'head_neck', 'brain')
        reg = r['region']
        if r['package_system'] in ('digestive', 'respiratory') and reg in ('upper_limb', 'lower_limb'):
            reg = 'abdomen'
        if 'COMPOSITE_SURFACE' in r['flags']:
            sub = (sub + '-' if sub else '') + 'composite'
        return (r['package_system'], reg, sub)

    groups = collections.defaultdict(list)
    for fid, r in rows.items():
        k = pkg_key(r)
        if k:
            groups[k].append(fid)
    packages = []
    for (system, region, sub), fids in sorted(groups.items()):
        tris = sum(rows[f]['triangles_obj'] for f in fids)
        chunks = [('', fids)]
        if tris > TRI_CAP:
            by_side = collections.defaultdict(list)
            for f in fids:
                by_side[rows[f]['side']].append(f)
            chunks = []
            for side in ('left', 'right', 'mid'):
                if by_side[side]:
                    chunks.append((side, by_side[side]))
            # 좌우로 나눠도 크면 이름 순으로 자른다
            final = []
            for side, part in chunks:
                part = sorted(part, key=lambda f: (rows[f]['name_en'] or '', f))
                t = sum(rows[f]['triangles_obj'] for f in part)
                if t <= TRI_CAP:
                    final.append((side, part))
                    continue
                n = int(t // TRI_CAP) + 1
                acc, cur, idx = 0, [], 1
                for f in part:
                    cur.append(f)
                    acc += rows[f]['triangles_obj']
                    if acc >= t / n and idx < n:
                        final.append((f'{side}{idx}' if side else str(idx), cur))
                        cur, acc, idx = [], 0, idx + 1
                if cur:
                    final.append((f'{side}{idx}' if side else str(idx), cur))
            chunks = final
        for suffix, part in chunks:
            pid = '-'.join(x for x in ['bp3d', system.replace('_immune', ''), region.replace('_', '-'), sub, suffix] if x)
            packages.append({'package_id': pid, 'system': system, 'region': region, 'subset': sub, 'split': suffix,
                             'elements': sorted(part), 'triangles_obj': sum(rows[f]['triangles_obj'] for f in part)})
    for p in packages:
        for f in p['elements']:
            rows[f]['package_id'] = p['package_id']

    plan = {'generated_by': 'tools/anatomy/library_plan.py', 'zip': os.path.basename(ZIP), 'zip_sha256': zsha, 'source_url': SOURCE_URL,
            'tri_cap': TRI_CAP, 'materials': MATERIALS, 'elements': rows, 'packages': packages}
    common.jdump(os.path.join(OUT, 'library_plan.json'), plan)

    # ---- OBJ 풀기 (필요한 것만, 이미 있고 CRC가 같으면 건너뜀) ----
    if args.extract:
        os.makedirs(EXTRACT_DIR, exist_ok=True)
        z = zipfile.ZipFile(ZIP)
        have = set()
        if os.path.exists(EXTRACT_MANIFEST):
            with open(EXTRACT_MANIFEST, encoding='utf-8') as fh:
                for r in csv.DictReader(fh):
                    if r['tree'] == 'isa':
                        have.add((r['file_id'], r['zip_crc32']))
        new_rows = []
        for p in packages:
            for f in p['elements']:
                r = rows[f]
                dst = os.path.join(EXTRACT_DIR, f + '.obj')
                if (f, r['zip_crc32']) in have and os.path.exists(dst):
                    continue
                data = z.read(r['zip_member'])
                with open(dst, 'wb') as fh:
                    fh.write(data)
                new_rows.append({'tree': 'isa', 'file_id': f, 'source_zip': os.path.basename(ZIP), 'zip_member': r['zip_member'],
                                 'zip_crc32': r['zip_crc32'], 'sha256': hashlib.sha256(data).hexdigest(), 'size': len(data),
                                 'concept_id': r['concept_id'] or '', 'name': r['name_en'] or '',
                                 'extracted_to': os.path.relpath(dst, ROOT).replace('\\', '/'), 'source_url': SOURCE_URL})
                have.add((f, r['zip_crc32']))
        if new_rows:
            exists = os.path.exists(EXTRACT_MANIFEST)
            with open(EXTRACT_MANIFEST, 'a', encoding='utf-8', newline='') as fh:
                w = csv.DictWriter(fh, fieldnames=list(new_rows[0].keys()))
                if not exists:
                    w.writeheader()
                w.writerows(new_rows)
        print(f'extracted {len(new_rows)} OBJ → {os.path.relpath(EXTRACT_DIR, ROOT)}')

    # ---- 요약 ----
    st = collections.Counter(r['system'] for r in rows.values())
    print('elements', len(rows), 'unmapped', sum(1 for r in rows.values() if not r['anatomical_id']),
          'dup', sum('DUPLICATE_GEOMETRY' in r['flags'] for r in rows.values()),
          'composite', sum('COMPOSITE_SURFACE' in r['flags'] for r in rows.values()))
    print('systems', dict(st))
    print('packages', len(packages))
    for p in packages:
        print(f"  {p['package_id']:45s} {len(p['elements']):4d} el {p['triangles_obj']:8d} tri")


if __name__ == '__main__':
    main()
