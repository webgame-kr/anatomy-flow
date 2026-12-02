# STEP 08-B1 미생물 개념 모형 — 세균·바이러스·진균 형태 원형 (Blender 내장 Python, 개발 도구)
# 단위: 1 = 1 µm. 모양·두께·개수는 강의자료의 구조 설명(세포벽·외막·핵양체·편모·외피·캡시드 등)을 단순화한 교육용 개념이다.
# 실제 종의 형태·크기·성분 비율을 재현하지 않는다. 배양·실험 절차와 무관한 형태 학습용이다.
import math

from mathutils import Vector

import lib


def _shell(name, r, length, rod, material, seg=24):
    if rod:
        return lib.capsule(name, r, length, direction=(1, 0, 0), material=material, seg=seg)
    return lib.sphere(name, r, seg=seg, rings=seg // 2 + 2, material=material)


def _spheres(name, pts, r, material):
    objs = [lib.ico(f'{name}{i}', r, loc=tuple(p), sub=1) for i, p in enumerate(pts)]
    return lib.join(objs, name, material)


def bacterium(prefix, p, rng):
    """세균: 막대(rod) 또는 알균(coccus). gram = pos | neg | acid_fast."""
    rod = p.get('shape', 'rod') == 'rod'
    r = p.get('r', 0.4)
    L = p.get('L', 2.0) if rod else 2 * r
    gram = p.get('gram', 'pos')
    parts = {}
    parts['membrane'] = _shell(prefix + 'membrane', r, L, rod, 'bact_membrane')
    wall_t = {'pos': 0.09, 'neg': 0.03, 'acid_fast': 0.05}[gram]
    parts['cell_wall'] = _shell(prefix + 'cell_wall', r + wall_t, L + 2 * wall_t, rod, 'peptidoglycan')
    outer = r + wall_t
    if gram == 'neg':
        outer += 0.05
        parts['outer_membrane'] = _shell(prefix + 'outer_membrane', outer, L + 2 * (outer - r), rod, 'outer_membrane')
    if gram == 'acid_fast':
        outer += 0.08
        parts['mycolic_layer'] = _shell(prefix + 'mycolic_layer', outer, L + 2 * (outer - r), rod, 'mycolic')
    if p.get('capsule'):
        cap = outer + 0.16
        parts['capsule'] = _shell(prefix + 'capsule', cap, L + 2 * (cap - r), rod, 'bact_capsule')
    # 핵양체: 막 없이 세포질에 엉킨 DNA(구불구불한 관)
    half = (L / 2 - r) if rod else 0.0
    pts, cur = [], Vector((0, 0, 0))
    for i in range(70):
        cur = cur + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * r * 0.18
        cur.x = max(-half - r * 0.4, min(half + r * 0.4, cur.x))
        cur.y = max(-r * 0.45, min(r * 0.45, cur.y))
        cur.z = max(-r * 0.45, min(r * 0.45, cur.z))
        pts.append(tuple(cur))
    parts['nucleoid'] = lib.tube(prefix + 'nucleoid', lib.smooth_path(pts, 3), r * 0.035, material='nucleoid', res=6)
    rib = lib.sample_in_ellipsoid(rng, p.get('ribosomes', 70), ((half + r) * 0.85, r * 0.78, r * 0.78), avoid=(0, 0, 0), avoid_r=r * 0.3)
    parts['ribosomes_70s'] = _spheres(prefix + 'ribosomes_70s', rib, r * 0.05, 'ribosome')
    if p.get('plasmid'):
        parts['plasmid'] = lib.torus(prefix + 'plasmid', r * 0.16, r * 0.025, loc=((half + r) * 0.55, r * 0.3, 0), seg=20, sides=6, material='nucleoid')
    if p.get('flagella'):
        objs = []
        for k in range(p['flagella']):
            ang = 2 * math.pi * k / p['flagella']
            start = Vector((-(half + outer), 0.12 * math.cos(ang), 0.12 * math.sin(ang)))
            hp = []
            for i in range(60):
                t = i / 59
                x = start.x - t * L * 1.6
                hp.append((x, start.y + 0.14 * math.sin(t * 12 + ang), start.z + 0.14 * math.cos(t * 12 + ang)))
            objs.append(lib.tube(f'{prefix}fl{k}', hp, 0.022, res=6))
        parts['bact_flagellum'] = lib.join(objs, prefix + 'bact_flagellum', 'flagellum_b')
    if p.get('pili'):
        objs = []
        for k in range(p['pili']):
            d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
            base = Vector((max(-half, min(half, d.x * (half + r))), d.y * outer, d.z * outer))
            if abs(base.x) < half:
                n = Vector((0, d.y, d.z)).normalized()
                base = Vector((base.x, n.y * outer, n.z * outer))
                d = n
            objs.append(lib.tube(f'{prefix}pi{k}', [tuple(base), tuple(base + d * r * 0.55)], 0.012, res=4))
        parts['pili'] = lib.join(objs, prefix + 'pili', 'pili')
    return parts


def virus(prefix, p, rng):
    """바이러스: 캡시드(정이십면체 근사) + 유전체(구불구불한 관) ± 외피·스파이크. 세포가 아니다."""
    R = p.get('r', 0.05)
    parts = {}
    cap_r = R * (0.72 if p.get('envelope') else 1.0)
    parts['capsid'] = lib.ico(prefix + 'capsid', cap_r, sub=1, material='capsid')
    pts, cur = [], Vector((0, 0, 0))
    for i in range(50):
        cur = cur + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * cap_r * 0.2
        if cur.length > cap_r * 0.6:
            cur = cur.normalized() * cap_r * 0.6
        pts.append(tuple(cur))
    parts['genome'] = lib.tube(prefix + 'genome', lib.smooth_path(pts, 3), cap_r * 0.045, material='genome', res=6)
    if p.get('envelope'):
        parts['envelope'] = lib.sphere(prefix + 'envelope', R, seg=28, rings=16, material='viral_envelope')
        objs = []
        n = p.get('spikes', 40)
        for k in range(n):
            # 피보나치 구면 배치
            y = 1 - 2 * (k + 0.5) / n
            rr = math.sqrt(max(0.0, 1 - y * y))
            th = math.pi * (3 - math.sqrt(5)) * k
            d = Vector((rr * math.cos(th), y, rr * math.sin(th)))
            base, tip = d * R, d * R * 1.22
            objs.append(lib.tube(f'{prefix}sp{k}', [tuple(base), tuple(tip)], R * 0.03, res=4))
            objs.append(lib.ico(f'{prefix}sh{k}', R * 0.06, loc=tuple(tip), sub=0))
        parts['spikes'] = lib.join(objs, prefix + 'spikes', 'spike')
    return parts


def yeast(prefix, p, rng):
    """효모형 진균: 세포벽 + 세포막(ergosterol) + 핵 + 미토콘드리아 + 액포 + 출아. 진핵세포다."""
    R = p.get('r', 2.5)
    sc = (1.0, 0.85, 0.85)
    parts = {}
    parts['membrane'] = lib.sphere(prefix + 'membrane', R, seg=28, rings=16, material='fungal_membrane', scale=sc)
    parts['fungal_cell_wall'] = lib.sphere(prefix + 'fungal_cell_wall', R + 0.22, seg=28, rings=16, material='fungal_wall', scale=sc)
    bud_c = (R * 1.15, 0, 0)
    parts['bud'] = lib.sphere(prefix + 'bud', R * 0.45, loc=bud_c, seg=20, rings=12, material='fungal_wall')
    parts['nucleus'] = lib.sphere(prefix + 'nucleus', R * 0.32, loc=(-R * 0.15, R * 0.1, 0), seg=20, rings=12, material='nucleus')
    parts['vacuole'] = lib.sphere(prefix + 'vacuole', R * 0.38, loc=(R * 0.2, -R * 0.2, 0.1), seg=20, rings=12, material='vacuole')
    objs = []
    for i, q in enumerate(lib.sample_in_ellipsoid(rng, 6, (R * 0.7, R * 0.6, R * 0.6), avoid=(0, 0, 0), avoid_r=R * 0.35)):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        objs.append(lib.capsule(f'{prefix}mi{i}', R * 0.06, R * 0.3, loc=tuple(q), direction=tuple(d), seg=10))
    parts['mitochondria'] = lib.join(objs, prefix + 'mitochondria', 'mito')
    rib = lib.sample_in_ellipsoid(rng, 60, (R * 0.8, R * 0.7, R * 0.7), avoid=(0, 0, 0), avoid_r=R * 0.4)
    parts['ribosomes_80s'] = _spheres(prefix + 'ribosomes_80s', rib, R * 0.025, 'ribosome')
    return parts


ARCH = {'bacterium': bacterium, 'virus': virus, 'yeast': yeast}
