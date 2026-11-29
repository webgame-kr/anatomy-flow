# STEP 05-B: Z-Anatomy 보완 후보 중 BodyParts3D와 겹치지 않는 객체 고르기 (개발 도구, 수업 범위 밖)
# 입력: tools/out/b05/za_candidates.json (tools/blender/za_candidates_dump.py), BodyParts3D isa ZIP(정점), za-library 사양
# 판정: 후보 정점 표본 중 같은 조직 종류의 BodyParts3D 정점 격자(2 mm, 이웃 포함 ≈ 2~6 mm) 가까이에 있는 비율(coverage)
#   + 정규화한 이름이 BodyParts3D에 없을 것 (뼈는 허용 목록만)
#   - coverage ≥ 0.5 → BodyParts3D에 같은 구조가 이미 있다고 보고 제외(같은 표본에서 온 중복 표면)
#   - coverage < 0.5 → 보완 후보로 사양에 추가(이름 검사 아님, 형상 기준)
# 출력: tools/out/b05/za_supplement.json, 사양(tools/asset-processing/specs/za-library.json)의 보완 패키지 include_names 갱신
import json
import os
import re
import sys
import zipfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
B05 = os.path.join(ROOT, 'tools', 'out', 'b05')
SPEC = os.path.join(ROOT, 'tools', 'asset-processing', 'specs', 'za-library.json')
CELL = 2.0
PACK = {'muscular': ('za-muscular-extra', 'muscular', 'muscle', '근육·근막·윤활주머니 보완 (Z-Anatomy)'),
        'joints': ('za-joints-extra', 'skeletal', 'ligament', '관절주머니·인대·관절원판 보완 (Z-Anatomy)'),
        'skeletal': ('za-skeletal-extra', 'skeletal', 'bone', '뼈·갈비연골 보완 (Z-Anatomy)'),
        'visceral': ('za-visceral-extra2', 'digestive', 'gut', '내장 보완 (Z-Anatomy)')}


def key(a):
    a = np.floor(a / CELL).astype(np.int64) + 2000
    return (a[:, 0] << 42) | (a[:, 1] << 21) | a[:, 2]


def main():
    cand = common.jload(os.path.join(B05, 'za_candidates.json'))['objects']
    plan = common.jload(os.path.join(B05, 'library_plan.json'))
    spec = common.jload(SPEC)
    taken = set()
    for p in spec['packages']:
        if p['package_id'] not in [v[0] for v in PACK.values()]:
            taken.update(p.get('include_names', []))
    # 같은 조직 종류끼리만 비교한다: 얇은 근육은 뼈·이웃 근육에 붙어 있어 전체 표면과 비교하면 겹침이 과대평가된다
    CLASS = {'muscular': ('muscle', 'tendon'), 'joints': ('ligament', 'cartilage', 'airway_cartilage'), 'skeletal': ('bone', 'cartilage', 'tooth'),
             'visceral': ('gut', 'liver', 'bile', 'gland', 'kidney', 'urinary', 'lymphoid', 'repro', 'airway')}
    z = None
    grids = {}
    for cls, tissues in CLASS.items():
        cache = os.path.join(B05, f'bp3d_voxels_{cls}.npy')
        if os.path.exists(cache):
            grids[cls] = np.load(cache)
            continue
        if z is None:
            z = zipfile.ZipFile(os.path.join(ROOT, 'raw-models', 'bodyparts3d', 'archives', 'isa_BP3D_4.0_obj_99.zip'))
        keys = []
        for f, r in plan['elements'].items():
            if 'DUPLICATE_GEOMETRY' in r['flags'] or r['tissue'] not in tissues:
                continue
            pts = [line.split()[1:4] for line in z.read(r['zip_member']).splitlines() if line.startswith(b'v ')]
            keys.append(np.unique(key(np.array(pts, dtype=np.float64))))
        grids[cls] = np.unique(np.concatenate(keys))
        np.save(cache, grids[cls])
    offs = [(dx << 42) + (dy << 21) + dz for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)]

    def norm(t):
        t = (t or '').lower()
        t = re.sub(r'\.(l|r)$', '', t)
        t = t.replace('(', '').replace(')', '')
        t = re.sub(r'\b(left|right)\b', '', t)
        t = re.sub(r'\b(muscle|muscles|bone)\b', '', t).replace('-', ' ')
        t = re.sub(r'\bof\s*$', '', re.sub(r'\s+', ' ', t).strip())
        return re.sub(r'\s+', ' ', t).strip()
    bp_names = {norm(r['name_en']) for r in plan['elements'].values() if r['name_en']}
    # 뼈는 같은 표본이라도 손·발 자세가 달라 형상 겹침으로 중복을 가려내지 못한다 → 원본에 없는 것만 허용 목록으로
    SKELETAL_ALLOW = re.compile(r'^(Coccyx|Costal cartilage of )')
    VISCERAL_ALLOW = re.compile(r'^(Sigmoid colon|Uvula of palate|Soft palate)$')
    # BodyParts3D 4.0에 없음을 이름 검색으로 확인한 배벽 근육: 배바깥빗근(BodyParts3D)과 맞닿아 겹침 비율이 높게 나와 기준을 0.8로
    GAP_MUSCLE = re.compile(r'^(Rectus abdominis|Internal abdominal oblique|Transversus abdominis|Pyramidalis)')
    keep, drop = [], []
    for c in cand:
        if c['license_excluded']:
            drop.append({'name': c['name'], 'reason': 'license: ' + c['license_excluded']})
            continue
        if c['name'] in taken:
            continue
        if norm(c['name']) in bp_names:
            drop.append({'name': c['name'], 'reason': 'BodyParts3D에 같은 이름의 구조가 있음'})
            continue
        if c['main'] == 'skeletal' and not SKELETAL_ALLOW.search(c['name']):
            drop.append({'name': c['name'], 'reason': '뼈: 허용 목록 밖(중복 위험)'})
            continue
        # 내장은 다른 이름으로 이미 있는 것이 많다(폐엽·간 구역·솔방울샘 등) → 원본에 없음을 확인한 것만
        if c['main'] == 'visceral' and not VISCERAL_ALLOW.search(c['name']):
            drop.append({'name': c['name'], 'reason': '내장: 허용 목록 밖(다른 이름으로 이미 있음·중복 위험)'})
            continue
        grid = grids[c['main']]
        pts = np.array(c['sample_mm'], dtype=np.float64)
        k = key(pts)
        hit = np.zeros(len(k), dtype=bool)
        for o in offs:
            q = k + o
            i = np.minimum(np.searchsorted(grid, q), len(grid) - 1)     # grid는 np.unique 결과(정렬됨)
            hit |= grid[i] == q
        cov = float(hit.mean()) if len(k) else 1.0
        row = {'name': c['name'], 'main': c['main'], 'triangles': c['triangles'], 'coverage_by_bp3d': round(cov, 3)}
        limit = 0.8 if GAP_MUSCLE.search(c['name']) else 0.5
        (keep if cov < limit else drop).append(row if cov < limit else {**row, 'reason': 'BodyParts3D 표면과 겹침(같은 구조가 이미 있음)'})
    # 사양에 보완 패키지 반영
    pk_by = {p['package_id']: p for p in spec['packages']}
    for main, (pid, system, mat, ko) in PACK.items():
        names = sorted(r['name'] for r in keep if r['main'] == main)
        mats = {}
        for n in names:
            ln = n.lower()
            if re.search(r'fascia|aponeuros|sheath|retinacul|bursa|tendon|septum', ln):
                mats[n] = 'tendon'
            elif re.search(r'cartilage|disc\b|labrum|meniscus|fat pad', ln):
                mats[n] = 'cartilage'
            elif re.search(r'ligament|capsule|membrane|frenul', ln):
                mats[n] = 'ligament'
            elif re.search(r'incisor|canine|molar|premolar|tooth', ln):
                mats[n] = 'tooth'
        entry = {'package_id': pid, 'system': system, 'material': mat, 'display_ko': ko, 'include_names': names,
                 'materials_by_name': mats, 'systems_by_name': {},
                 'note': 'tools/anatomy/za_supplement.py가 고른 객체: BodyParts3D 표면과 겹치는 비율 < 0.5 (형상 기준). 의학적 검토 전.'}
        if main == 'visceral':
            for n in names:
                ln = n.lower()
                if re.search(r'gland|hypophys|pineal', ln):
                    entry['systems_by_name'][n] = 'endocrine'
                    mats[n] = 'gland'
                elif re.search(r'lung|pleura|pharynx|nasal', ln):
                    entry['systems_by_name'][n] = 'respiratory'
                    mats[n] = 'airway'
        if pid in pk_by:
            pk_by[pid].update(entry)
        else:
            spec['packages'].append(entry)
    json.dump(spec, open(SPEC, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    common.jdump(os.path.join(B05, 'za_supplement.json'), {'cell_mm': CELL, 'threshold': 0.5, 'keep': keep, 'drop': drop})
    by = {}
    for r in keep:
        by.setdefault(r['main'], []).append(r)
    for m, v in by.items():
        print(m, len(v), sum(x['triangles'] for x in v), [x['name'] for x in v][:25])
    print('dropped', len(drop), 'of which license', sum(1 for d in drop if d['reason'].startswith('license')))


if __name__ == '__main__':
    main()
