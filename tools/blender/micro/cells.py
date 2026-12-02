# STEP 05-C 세포 라이브러리 — 세포 형태 원형 + 세포별 매개변수 (Blender 내장 Python, 개발 도구)
# 단위: 1 = 1 µm (세포 좌표). 장면 배율은 내보낼 때 정한다.
# 크기는 일반 교과서 참고 수치를 쓴 교육용 근사다(강의자료와 대조하지 않음). 모양은 대표 형태를 단순화했다.
# 세포마다 가진 세포소기관을 따로 정한다(예: 성숙 적혈구는 핵·미토콘드리아 없음, 혈소판은 핵 없는 세포 조각).
import math
import random

import bmesh
from mathutils import Matrix, Vector

import lib
import microbes  # STEP 08-B1 미생물 개념 모형

# ---------- 세포 안 작은 세포소기관 (세포 맥락용, 상세 모델은 organelles.py) ----------


def _mito(name, rng, pts, size=0.5):
    objs = []
    for i, p in enumerate(pts):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        objs.append(lib.capsule(f'{name}{i}', size * 0.28, size * rng.uniform(1.4, 2.4), loc=p, direction=d, seg=10))
    return lib.join(objs, name, 'mito')


def _spheres(name, pts, r, material, rng=None, jitter=0.0, sub=1):
    objs = []
    for i, p in enumerate(pts):
        rr = r * (1 + (rng.uniform(-jitter, jitter) if rng else 0))
        objs.append(lib.ico(f'{name}{i}', rr, loc=p, sub=sub))
    return lib.join(objs, name, material)


def _rer(name, center, n=4, w=2.4, h=1.4, gap=0.32, normal_axis='Z', rng=None):
    """거친면소포체: 휘어진 납작한 막 주머니 여러 장 + 리보솜 점."""
    sheets, ribos = [], []
    for k in range(n):
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=8, y_segments=5, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((w / 2, h / 2, 1)), verts=bm.verts)
        for v in bm.verts:
            v.co.z = 0.18 * math.sin(v.co.x * 1.2) + k * gap
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.07)
        bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
        sheets.append(lib.from_bm(f'{name}_s{k}', bm))
        if rng:
            for j in range(18):
                x, y = rng.uniform(-w / 2, w / 2), rng.uniform(-h / 2, h / 2)
                z = 0.18 * math.sin(x * 1.2) + k * gap + 0.07
                ribos.append(lib.ico(f'{name}_r{k}_{j}', 0.035, loc=(center[0] + x, center[1] + y, center[2] + z), sub=0))
    o = lib.join(sheets, name, 'rer')
    r = lib.join(ribos, name + '_ribosomes', 'ribosome') if ribos else None
    return o, r


def _golgi(name, center, n=5, r=0.9):
    objs = []
    for k in range(n):
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, segments=16, radius=r * (1 - 0.08 * abs(k - n // 2)))
        for v in bm.verts:
            v.co.z = -0.25 * (v.co.x / r) ** 2 + k * 0.16
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.06)
        bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
        objs.append(lib.from_bm(f'{name}{k}', bm))
    return lib.join(objs, name, 'golgi')


def _nucleus(prefix, loc, radii, rng, lobes=None, nucleolus=True, chromatin=False):
    """핵(+핵소체). lobes: 분엽핵 중심 목록(호중구 등). radii: 타원체 반지름."""
    parts = {}
    if lobes:
        objs = [lib.sphere(f'{prefix}nl{i}', radii[0], loc=c, seg=16, rings=10) for i, c in enumerate(lobes)]
        for i in range(len(lobes) - 1):
            a, b = Vector(lobes[i]), Vector(lobes[i + 1])
            objs.append(lib.tube(f'{prefix}nb{i}', [tuple(a), tuple(b)], radii[0] * 0.3))
        parts['nucleus'] = lib.join(objs, prefix + 'nucleus', 'nucleus')
    else:
        n = lib.sphere(prefix + 'nucleus', 1.0, seg=24, rings=14, material='nucleus', scale=radii)
        n.data.transform(Matrix.Translation(Vector(loc)))
        parts['nucleus'] = n
        if nucleolus:
            parts['nucleolus'] = lib.sphere(prefix + 'nucleolus', min(radii) * 0.32, loc=(loc[0] + radii[0] * 0.25, loc[1], loc[2] + radii[2] * 0.2), material='nucleolus')
        if chromatin:
            pts = lib.sample_in_ellipsoid(rng, 14, [r * 0.85 for r in radii], center=loc)
            parts['chromatin'] = _spheres(prefix + 'chromatin', pts, min(radii) * 0.12, 'chromatin', rng, 0.3)
    return parts


def _membrane_from(o, name, displace=0.0, seed=0, size=0.6):
    if displace:
        lib.displace(o, displace, size, seed)
    o.name = name
    o.data.name = name
    o.data.materials.clear()
    o.data.materials.append(lib.mat('membrane'))
    return o


def _cyto_organelles(prefix, rng, spec, region, avoid, avoid_r):
    """세포질 세포소기관을 세포 안(타원체 영역)에 놓는다. spec: {'mito': n, 'lysosome': n, ...}"""
    parts = {}
    if spec.get('mito'):
        pts = lib.sample_in_ellipsoid(rng, spec['mito'], region['radii'], region['center'], avoid, avoid_r)
        parts['mitochondria'] = _mito(prefix + 'mitochondria', rng, pts, spec.get('mito_size', 0.6))
    for key, mtl, r in (('lysosome', 'lysosome', 0.22), ('peroxisome', 'peroxisome', 0.17), ('vesicle', 'vesicle', 0.13)):
        if spec.get(key):
            pts = lib.sample_in_ellipsoid(rng, spec[key], region['radii'], region['center'], avoid, avoid_r)
            parts[{'lysosome': 'lysosomes', 'peroxisome': 'peroxisomes', 'vesicle': 'vesicles'}[key]] = _spheres(prefix + key + 's', pts, r * spec.get(key + '_scale', 1.0), mtl, rng, 0.2)
    if spec.get('granules'):
        g = spec['granules']
        pts = lib.sample_in_ellipsoid(rng, g['n'], region['radii'], region['center'], avoid, avoid_r * 0.95)
        parts['granules'] = _spheres(prefix + 'granules', pts, g['r'], g['mat'], rng, 0.25, sub=1)
    if spec.get('lipid'):
        pts = lib.sample_in_ellipsoid(rng, spec['lipid'], region['radii'], region['center'], avoid, avoid_r)
        parts['lipid_droplets'] = _spheres(prefix + 'lipid', pts, 0.35, 'lipid', rng, 0.4)
    if spec.get('rer'):
        c = Vector(region['center']) + Vector(spec.get('rer_offset', (0, 0, 0)))
        o, ribo = _rer(prefix + 'rer', tuple(c), n=spec['rer'], w=spec.get('rer_w', 2.4), h=spec.get('rer_h', 1.4), rng=rng)
        parts['rough_er'] = o
        if ribo:
            parts['ribosomes'] = ribo
    if spec.get('golgi'):
        c = Vector(region['center']) + Vector(spec.get('golgi_offset', (0, 0, 0)))
        parts['golgi'] = _golgi(prefix + 'golgi', tuple(c), r=spec.get('golgi_r', 0.9))
    return parts


# ---------- 형태 원형 ----------


def rbc(prefix, p, rng):
    """양오목 원반 (Evans–Fung 식). 핵·미토콘드리아 없음."""
    R = p.get('d', 7.8) / 2
    bm = bmesh.new()
    seg, rings = 40, 16
    top, bot = [], []
    for i in range(rings + 1):
        rr = R * i / rings
        x = rr / R
        h = 0.5 * R * math.sqrt(max(0.0, 1 - x * x)) * (0.207 + 2.003 * x * x - 1.123 * x ** 4) * 0.62
        ring_t, ring_b = [], []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ring_t.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), max(h, 0.02))))
            ring_b.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), -max(h, 0.02))))
        top.append(ring_t)
        bot.append(ring_b)
    for i in range(rings):
        for j in range(seg):
            k = (j + 1) % seg
            bm.faces.new((top[i][j], top[i][k], top[i + 1][k], top[i + 1][j]))
            bm.faces.new((bot[i][j], bot[i + 1][j], bot[i + 1][k], bot[i][k]))
    for j in range(seg):
        k = (j + 1) % seg
        bm.faces.new((top[rings][j], top[rings][k], bot[rings][k], bot[rings][j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    o = lib.from_bm(prefix + 'cell_body', bm, 'rbc')
    return {'cell_body': o}


def platelet(prefix, p, rng):
    o = lib.sphere(prefix + 'membrane', 1.0, seg=20, rings=10, scale=(1.5, 1.2, 0.45))
    _membrane_from(o, prefix + 'membrane', 0.12, rng.randint(0, 999), 0.8)
    parts = {'membrane': o}
    pts = lib.sample_in_ellipsoid(rng, 12, (1.1, 0.9, 0.25))
    parts['granules'] = _spheres(prefix + 'granules', pts, 0.13, 'granule_purple', rng, 0.3)
    pts = lib.sample_in_ellipsoid(rng, 3, (1.0, 0.8, 0.2))
    parts['mitochondria'] = _mito(prefix + 'mitochondria', rng, pts, 0.35)
    ring = lib.torus(prefix + 'microtubule_ring', 1.28, 0.035, seg=32, sides=6, material='cytoskeleton')   # 가장자리 미세관 고리
    for v in ring.data.vertices:
        v.co.y *= 0.8
    parts['cytoskeleton'] = ring
    return parts


def round_cell(prefix, p, rng):
    """둥근 세포(백혈구 계열·림프구·형질세포·비만세포·난자 등)."""
    R = p['d'] / 2
    o = lib.sphere(prefix + 'membrane', R, seg=28, rings=16, scale=p.get('scale', (1, 1, 1)))
    _membrane_from(o, prefix + 'membrane', p.get('ruffle', 0.15) * R, rng.randint(0, 999), R * 0.35)
    parts = {'membrane': o}
    nl = p.get('nucleus', {})
    off = Vector(nl.get('offset', (0, 0, 0))) * R
    if nl.get('lobes'):
        k = nl['lobes']
        lobes = []
        for i in range(k):
            a = math.pi * (0.2 + 0.6 * i / max(1, k - 1)) + rng.uniform(-0.15, 0.15)
            lobes.append((off.x + R * 0.42 * math.cos(a * 2), off.y + R * 0.35 * math.sin(a * 2), off.z + rng.uniform(-0.1, 0.1) * R))
        parts.update(_nucleus(prefix, tuple(off), (R * nl.get('lobe_r', 0.24),) * 3, rng, lobes=lobes))
    elif nl.get('kidney'):
        n = lib.torus(prefix + 'nucleus', R * 0.32, R * 0.22, seg=20, sides=10, material='nucleus')
        for v in n.data.vertices:
            ang = math.atan2(v.co.y, v.co.x)
            if abs(ang) < 0.9:
                v.co *= 0.75   # 콩팥 모양(한쪽이 오목)
        n.data.transform(Matrix.Translation(off))
        parts['nucleus'] = n
    elif nl:
        nr = nl.get('r', 0.45)
        parts.update(_nucleus(prefix, tuple(off), (R * nr, R * nr * nl.get('flat', 1.0), R * nr), rng, nucleolus=nl.get('nucleolus', True),
                              chromatin=nl.get('chromatin', False)))
    region = {'center': tuple(-off * 0.3), 'radii': (R * 0.75, R * 0.75, R * 0.7)}
    parts.update(_cyto_organelles(prefix, rng, p.get('organelles', {}), region, tuple(off), R * nl.get('r', 0.45) * 1.05 if nl else 0))
    if p.get('processes'):
        # 수지상세포·미세아교세포 등: 가늘어지는 돌기
        objs = []
        for i in range(p['processes']):
            d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 0.6))).normalized()
            L = R * rng.uniform(1.2, p.get('process_len', 2.2))
            pts = [tuple(d * R * 0.8), tuple(d * (R + L * 0.5) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * R * 0.2), tuple(d * (R + L))]
            objs.append(lib.tube(f'{prefix}proc{i}', lib.smooth_path(pts, 6), R * 0.16, radii=[R * 0.2 * (1 - k / 13) + 0.05 for k in range(13)]))
        mem = lib.join([parts['membrane']] + objs, prefix + 'membrane', 'membrane')
        parts['membrane'] = mem
    return parts


def prism_cell(prefix, p, rng):
    """상피세포(편평·입방·원주): 육각기둥 + 핵 위치 + 꼭대기 특수 구조(미세융모·섬모)."""
    r, h = p['r'], p['h']
    o = lib.hex_prism(prefix + 'membrane', r, h, loc=(0, 0, h / 2), bevel=min(r, h) * 0.12)
    lib.subsurf(o, 1)
    _membrane_from(o, prefix + 'membrane')
    parts = {'membrane': o}
    nl = p['nucleus']
    nz = h * nl.get('z', 0.4)
    parts.update(_nucleus(prefix, (0, 0, nz), (r * nl['rx'], r * nl['rx'], h * nl['rz']), rng, nucleolus=nl.get('nucleolus', True)))
    region = {'center': (0, 0, h * 0.5), 'radii': (r * 0.65, r * 0.65, h * 0.42)}
    parts.update(_cyto_organelles(prefix, rng, p.get('organelles', {}), region, (0, 0, nz), max(r * nl['rx'], h * nl['rz']) * 1.05))
    if p.get('microvilli'):
        objs = []
        n = p['microvilli']
        for i in range(n):
            a, rr = rng.uniform(0, math.tau), r * 0.8 * math.sqrt(rng.random())
            objs.append(lib.cylinder(f'{prefix}mv{i}', 0.05, p.get('mv_len', 1.0), loc=(rr * math.cos(a), rr * math.sin(a), h + p.get('mv_len', 1.0) / 2), seg=6))
        parts['microvilli'] = lib.join(objs, prefix + 'microvilli', 'microvilli')
    if p.get('cilia'):
        objs = []
        for i in range(p['cilia']):
            a, rr = rng.uniform(0, math.tau), r * 0.75 * math.sqrt(rng.random())
            base = Vector((rr * math.cos(a), rr * math.sin(a), h))
            L = p.get('cilia_len', 6.0)
            bend = rng.uniform(0.15, 0.3)
            pts = [tuple(base), tuple(base + Vector((L * bend * 0.3, 0, L * 0.5))), tuple(base + Vector((L * bend, 0, L * 0.95)))]
            objs.append(lib.tube(f'{prefix}ci{i}', lib.smooth_path(pts, 4), 0.11, res=6))
        parts['cilia'] = lib.join(objs, prefix + 'cilia', 'cilia')
    if p.get('mucus'):
        pts = lib.sample_in_ellipsoid(rng, p['mucus'], (r * 0.7, r * 0.7, h * 0.18), center=(0, 0, h * 0.75))
        parts['mucus_granules'] = _spheres(prefix + 'mucus', pts, r * 0.16, 'mucus', rng, 0.2)
    if p.get('melanin'):
        pts = lib.sample_in_ellipsoid(rng, p['melanin'], (r * 0.6, r * 0.6, h * 0.12), center=(0, 0, nz + h * nl['rz'] * 1.1))
        parts['melanin_granules'] = _spheres(prefix + 'melanin', pts, 0.12, 'melanin', rng, 0.3)
    return parts


def goblet(prefix, p, rng):
    """술잔세포: 좁은 바닥 + 점액 과립이 찬 넓은 위쪽."""
    h, rb, rt = p['h'], p['rb'], p['rt']
    pts = [(0, 0, 0), (0, 0, h * 0.35), (0, 0, h * 0.7), (0, 0, h)]
    o = lib.tube(prefix + 'membrane', lib.smooth_path(pts, 6), rt, radii=[rb, rb * 1.1, rb * 1.4, rt * 0.9, rt, rt, rt * 1.05, rt * 1.05, rt, rt * 0.95, rt * 0.9, rt * 0.85, rt * 0.7, rt * 0.6, rt * 0.55, rt * 0.5, rt * 0.4, rt * 0.3, rt * 0.2][:19])
    _membrane_from(o, prefix + 'membrane')
    parts = {'membrane': o}
    parts.update(_nucleus(prefix, (0, 0, h * 0.18), (rb * 0.75, rb * 0.75, h * 0.08), rng, nucleolus=False))
    pts = lib.sample_in_ellipsoid(rng, 26, (rt * 0.75, rt * 0.75, h * 0.25), center=(0, 0, h * 0.68))
    parts['mucus_granules'] = _spheres(prefix + 'mucus', pts, rt * 0.2, 'mucus', rng, 0.2)
    parts.update(_cyto_organelles(prefix, rng, {'golgi': True, 'golgi_r': rb * 0.9, 'rer': 2, 'rer_w': rb * 1.4, 'rer_h': rb}, {'center': (0, 0, h * 0.35), 'radii': (rb, rb, h * 0.1)}, (0, 0, 0), 0))
    return parts


def spindle(prefix, p, rng):
    """방추형(섬유아세포·민무늬근세포)."""
    L, R = p['l'], p['r']
    o = lib.sphere(prefix + 'membrane', 1.0, seg=24, rings=14, scale=(L / 2, R, R * p.get('flat', 0.8)))
    for v in o.data.vertices:
        t = abs(v.co.x) / (L / 2)
        k = max(0.12, 1 - t ** 1.6)
        v.co.y *= k            # 양끝으로 가늘어짐
    _membrane_from(o, prefix + 'membrane', R * 0.08, rng.randint(0, 999), R)
    parts = {'membrane': o}
    nl = p.get('nucleus', {'rx': 0.18, 'r': 0.5})
    parts.update(_nucleus(prefix, (0, 0, 0), (L * nl['rx'], R * nl['r'], R * nl['r'] * 0.8), rng))
    parts.update(_cyto_organelles(prefix, rng, p.get('organelles', {}), {'center': (0, 0, 0), 'radii': (L * 0.35, R * 0.6, R * 0.5)}, (0, 0, 0), L * nl['rx'] * 1.05))
    if p.get('fibers'):
        objs = []
        for i in range(p['fibers']):
            y, z = rng.uniform(-R * 0.5, R * 0.5), rng.uniform(-R * 0.4, R * 0.4)
            objs.append(lib.cylinder(f'{prefix}f{i}', 0.04, L * 0.7, loc=(0, y, z), seg=5, axis='X'))
        parts['contractile_filaments'] = lib.join(objs, prefix + 'filaments', 'actin')
    return parts


def adipocyte(prefix, p, rng):
    R = p['d'] / 2
    o = lib.sphere(prefix + 'membrane', R, seg=32, rings=18)
    _membrane_from(o, prefix + 'membrane', R * 0.03, rng.randint(0, 999), R)
    parts = {'membrane': o, 'lipid_droplet': lib.sphere(prefix + 'lipid_droplet', R * 0.9, seg=32, rings=18, material='lipid')}
    n = lib.sphere(prefix + 'nucleus', 1.0, seg=16, rings=10, material='nucleus', scale=(R * 0.18, R * 0.18, R * 0.06))
    n.data.transform(Matrix.Translation((0, 0, R * 0.93)))
    parts['nucleus'] = n
    return parts


def neuron(prefix, p, rng):
    """다극 뉴런: 세포체·가지돌기·축삭둔덕·축삭(수초 선택)·축삭말단."""
    S = p.get('soma', 12.0) / 2
    soma = lib.sphere(prefix + 'soma', S, seg=28, rings=16, scale=(1, 1, 0.9))
    lib.displace(soma, S * 0.08, S, rng.randint(0, 999))
    parts = {}
    dend = []
    for i in range(p.get('dendrites', 6)):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.6))).normalized()
        if d.z < -0.2:
            d.z = -d.z
        pts = [tuple(d * S * 0.7)]
        cur = d * S
        for k in range(4):
            cur = cur + (d + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(-0.3, 0.3)))).normalized() * S * 1.1
            pts.append(tuple(cur))
        sp = lib.smooth_path(pts, 5)
        dend.append(lib.tube(f'{prefix}d{i}', sp, S * 0.22, radii=[S * 0.25 * (1 - k / len(sp)) + 0.15 for k in range(len(sp))]))
        if rng.random() < 0.8:
            b0 = Vector(sp[len(sp) // 2])
            bd = (d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0.3))).normalized()
            bp = lib.smooth_path([tuple(b0), tuple(b0 + bd * S * 0.8), tuple(b0 + bd * S * 1.6)], 4)
            dend.append(lib.tube(f'{prefix}db{i}', bp, S * 0.1, radii=[S * 0.1 * (1 - k / len(bp)) + 0.1 for k in range(len(bp))]))
    parts['soma'] = soma
    soma.data.materials.append(lib.mat('neuron'))
    # 05-C+: 가지돌기가시(dendritic spine) — 강의(신경조직 p6) 근거. 가지돌기 표면의 작은 돌기
    spines = []
    for i, dt in enumerate(dend):
        vs = [dt.matrix_world @ v.co for v in dt.data.vertices]
        for j in range(0, len(vs), max(1, len(vs) // 10)):
            v = vs[j]
            if v.length > S * 1.2:
                spines.append(lib.sphere(f'{prefix}sp{i}_{j}', S * 0.05, loc=tuple(v * 1.02), seg=6, rings=4))
    parts['dendrites'] = lib.join(dend, prefix + 'dendrites', 'neuron')
    if spines and p.get('spines', True):
        parts['dendritic_spines'] = lib.join(spines, prefix + 'dendritic_spines', 'neuron')
    hill = lib.cylinder(prefix + 'axon_hillock', S * 0.35, S * 0.9, loc=(0, 0, -S * 1.15), r2=S * 0.12, seg=16, material='neuron')
    parts['axon_hillock'] = hill
    L = p.get('axon_len', 120.0)
    ax_pts = lib.smooth_path([(0, 0, -S * 1.5), (S * 0.5, 0, -S * 1.5 - L * 0.3), (-S * 0.3, 0, -S * 1.5 - L * 0.7), (0, 0, -S * 1.5 - L)], 10)
    ar = p.get('axon_r', 0.6)
    parts['axon'] = lib.tube(prefix + 'axon', ax_pts, ar, material='axon', res=8)
    if p.get('myelin'):
        seg_len = p.get('internode', 18.0)
        my, nodes = [], []
        total = 0.0
        acc = [0.0]
        for i in range(1, len(ax_pts)):
            total += (Vector(ax_pts[i]) - Vector(ax_pts[i - 1])).length
            acc.append(total)
        s = 3.0
        k = 0
        while s + seg_len < total - 3:
            a, b = s, s + seg_len
            sub = [ax_pts[i] for i in range(len(ax_pts)) if a <= acc[i] <= b]
            if len(sub) >= 2:
                my.append(lib.tube(f'{prefix}my{k}', sub, ar * 2.2, res=10))
                nodes.append(Vector(ax_pts[min(range(len(acc)), key=lambda i: abs(acc[i] - (b + 0.5)))]))
            s = b + 1.0
            k += 1
        parts['myelin_sheath'] = lib.join(my, prefix + 'myelin', 'myelin')
        parts['nodes_of_ranvier'] = _spheres(prefix + 'nodes', [tuple(n) for n in nodes], ar * 1.25, 'receptor')
    end = Vector(ax_pts[-1])
    term = []
    for i in range(p.get('terminals', 5)):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), -1.0)).normalized()
        tp = lib.smooth_path([tuple(end), tuple(end + d * 4), tuple(end + d * 8)], 4)
        term.append(lib.tube(f'{prefix}t{i}', tp, ar * 0.5))
        term.append(lib.sphere(f'{prefix}tb{i}', ar * 1.5, loc=tuple(end + d * 8.5), seg=12, rings=8))
    parts['axon_terminals'] = lib.join(term, prefix + 'axon_terminals', 'axon')
    parts.update(_nucleus(prefix, (0, 0, S * 0.1), (S * 0.42,) * 3, rng))
    parts.update(_cyto_organelles(prefix, rng, {'mito': 10, 'rer': 3, 'rer_w': S * 0.8, 'rer_h': S * 0.5, 'rer_offset': (S * 0.45, 0, 0),
                                                'golgi': True, 'golgi_r': S * 0.25, 'golgi_offset': (-S * 0.5, 0, 0.2)},
                                  {'center': (0, 0, 0), 'radii': (S * 0.75, S * 0.75, S * 0.6)}, (0, 0, S * 0.1), S * 0.46))
    parts['rough_er'].name = prefix + 'nissl_bodies_rough_er'
    return parts


def branched(prefix, p, rng):
    """별아교세포·뼈세포·멜라닌세포처럼 몸통 + 여러 돌기(끝이 넓어지는 혈관발 선택)."""
    R = p['d'] / 2
    body = lib.sphere(prefix + 'membrane', R, seg=20, rings=12, scale=p.get('scale', (1, 1, 0.8)))
    objs = [body]
    feet = []
    for i in range(p.get('processes', 8)):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 0.5))).normalized()
        L = R * rng.uniform(2.0, p.get('len', 4.0))
        pts = [tuple(d * R * 0.6)]
        cur = d * R
        for k in range(3):
            cur = cur + (d + Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(-0.3, 0.3)))).normalized() * L / 3
            pts.append(tuple(cur))
        sp = lib.smooth_path(pts, 5)
        objs.append(lib.tube(f'{prefix}p{i}', sp, R * 0.15, radii=[R * 0.2 * (1 - k / len(sp)) + R * 0.03 for k in range(len(sp))]))
        if p.get('endfeet') and i % 2 == 0:
            feet.append(lib.sphere(f'{prefix}ef{i}', R * 0.3, loc=sp[-1], seg=12, rings=8, scale=(1, 1, 0.4)))
    parts = {'membrane': lib.join(objs, prefix + 'membrane', p.get('mat', 'membrane'))}
    if feet:
        parts['endfeet'] = lib.join(feet, prefix + 'endfeet', p.get('mat', 'membrane'))
    parts.update(_nucleus(prefix, (0, 0, 0), (R * 0.55, R * 0.5, R * 0.45), rng))
    if p.get('organelles'):
        parts.update(_cyto_organelles(prefix, rng, p['organelles'], {'center': (0, 0, 0), 'radii': (R * 0.8, R * 0.8, R * 0.6)}, (0, 0, 0), R * 0.58))
    return parts


def muscle_fiber(prefix, p, rng):
    """골격근섬유 일부: 긴 원기둥 + 가장자리 다핵 + 근원섬유 가로무늬(A대·I대 색 띠)."""
    R, L = p['r'], p['l']
    o = lib.cylinder(prefix + 'sarcolemma', R, L, seg=28, axis='X', material='membrane')
    parts = {'sarcolemma': o}
    nuc = []
    for i in range(p.get('nuclei', 6)):
        a = rng.uniform(0, math.tau)
        x = -L / 2 + L * (i + 0.5) / p.get('nuclei', 6)
        n = lib.sphere(f'{prefix}n{i}', 1.0, seg=12, rings=8, scale=(R * 0.35, R * 0.12, R * 0.12))
        n.data.transform(Matrix.Translation((x, R * 0.9 * math.cos(a), R * 0.9 * math.sin(a))))
        nuc.append(n)
    parts['nuclei_peripheral'] = lib.join(nuc, prefix + 'nuclei', 'nucleus')
    sl = p.get('sarcomere', 2.5)
    bands_a, bands_i = [], []
    x = -L / 2
    while x < L / 2 - sl:
        bands_i.append(lib.cylinder(f'{prefix}i{len(bands_i)}', R * 0.93, sl * 0.4, loc=(x + sl * 0.2, 0, 0), seg=28, axis='X'))
        bands_a.append(lib.cylinder(f'{prefix}a{len(bands_a)}', R * 0.93, sl * 0.6, loc=(x + sl * 0.7, 0, 0), seg=28, axis='X'))
        x += sl
    parts['myofibrils_A_band'] = lib.join(bands_a, prefix + 'A_bands', 'muscle')
    parts['myofibrils_I_band'] = lib.join(bands_i, prefix + 'I_bands', 'muscle_light')
    return parts


def cardiomyocyte(prefix, p, rng):
    """심근세포: 가지 친 짧은 세포 + 중앙 핵 1~2 + 양 끝 사이원반."""
    L, W, H = p['l'], p['w'], p['h']
    body = lib.sphere(prefix + 'membrane', 1.0, seg=24, rings=12, scale=(L / 2, W / 2, H / 2))
    for v in body.data.vertices:
        v.co.x = max(-L / 2, min(L / 2, v.co.x * 1.35))
    br = lib.cylinder(prefix + 'branch', W * 0.3, L * 0.4, loc=(L * 0.35, W * 0.45, 0), seg=14, axis='X')
    br.data.transform(Matrix.Rotation(0.5, 4, 'Z'))
    parts = {'membrane': lib.join([body, br], prefix + 'membrane', 'membrane')}
    parts.update(_nucleus(prefix, (0, 0, 0), (L * 0.12, W * 0.18, H * 0.2), rng))
    discs = [lib.cylinder(prefix + 'id0', H * 0.48, 0.4, loc=(-L / 2, 0, 0), seg=16, axis='X'), lib.cylinder(prefix + 'id1', H * 0.48, 0.4, loc=(L / 2, 0, 0), seg=16, axis='X')]
    parts['intercalated_discs'] = lib.join(discs, prefix + 'intercalated_discs', 'zline')
    parts.update(_cyto_organelles(prefix, rng, {'mito': 40, 'mito_size': 0.9}, {'center': (0, 0, 0), 'radii': (L * 0.42, W * 0.35, H * 0.35)}, (0, 0, 0), L * 0.13))
    sl = 2.2
    bands = []
    x = -L / 2 + 1
    while x < L / 2 - 1:
        bands.append(lib.cylinder(f'{prefix}z{len(bands)}', H * 0.44, 0.12, loc=(x, 0, 0), seg=16, axis='X'))
        x += sl
    parts['z_lines'] = lib.join(bands, prefix + 'z_lines', 'zline')
    return parts


def osteoclast(prefix, p, rng):
    R = p['d'] / 2
    o = lib.sphere(prefix + 'membrane', R, seg=28, rings=16, scale=(1.3, 1.0, 0.6))
    for v in o.data.vertices:
        if v.co.z < 0:
            v.co.z = -R * 0.15 + 0.25 * math.sin(v.co.x * 3) * math.cos(v.co.y * 3)   # 주름진 가장자리(ruffled border)
    _membrane_from(o, prefix + 'membrane')
    parts = {'membrane': o}
    nucs = [lib.sphere(f'{prefix}n{i}', R * 0.15, loc=(R * 0.6 * math.cos(i * 1.1), R * 0.45 * math.sin(i * 1.1), R * 0.15), seg=12, rings=8) for i in range(p.get('nuclei', 6))]
    parts['nuclei'] = lib.join(nucs, prefix + 'nuclei', 'nucleus')
    parts.update(_cyto_organelles(prefix, rng, {'mito': 30, 'lysosome': 25, 'vesicle': 20}, {'center': (0, 0, 0), 'radii': (R * 1.0, R * 0.75, R * 0.3)}, (0, 0, R * 0.15), R * 0.2))
    return parts


def podocyte(prefix, p, rng):
    R = p['d'] / 2
    body = lib.sphere(prefix + 'cell_body', R, seg=20, rings=12, scale=(1, 1, 0.8))
    prim, feet = [], []
    for i in range(5):
        a = i * math.tau / 5 + rng.uniform(-0.2, 0.2)
        d = Vector((math.cos(a), math.sin(a), -0.5)).normalized()
        sp = lib.smooth_path([tuple(d * R * 0.6), tuple(d * R * 2.2), tuple(d * R * 3.4 + Vector((0, 0, -R * 0.3)))], 5)
        prim.append(lib.tube(f'{prefix}pp{i}', sp, R * 0.25, radii=[R * 0.28 * (1 - k / len(sp) * 0.5) for k in range(len(sp))]))
        end = Vector(sp[-1])
        side = Vector((-math.sin(a), math.cos(a), 0))
        for j in range(-4, 5):
            fp = end - Vector((0, 0, R * 0.5)) + side * j * R * 0.32
            feet.append(lib.capsule(f'{prefix}fp{i}_{j}', R * 0.08, R * 0.5, loc=tuple(fp), direction=(0, 0, 1), seg=8))
    parts = {'cell_body': lib.join([body], prefix + 'cell_body', 'podocyte'), 'primary_processes': lib.join(prim, prefix + 'primary_processes', 'podocyte'),
             'foot_processes_pedicels': lib.join(feet, prefix + 'pedicels', 'podocyte')}
    parts.update(_nucleus(prefix, (0, 0, 0), (R * 0.55,) * 3, rng))
    return parts


def sperm(prefix, p, rng):
    head = lib.sphere(prefix + 'head', 1.0, seg=20, rings=12, scale=(2.5, 1.5, 0.6))
    acro = lib.sphere(prefix + 'acrosome', 1.0, seg=20, rings=12, scale=(1.6, 1.55, 0.65))
    acro.data.transform(Matrix.Translation((1.1, 0, 0)))
    mid = lib.cylinder(prefix + 'midpiece', 0.45, 5.0, loc=(-5.3, 0, 0), seg=10, axis='X')
    # 05-C+: 목(neck)과 중심소체 — 교재 그림 19-4 근거. 전체 길이 약 60 µm(교재)에 맞춤: 머리 5 + 목 0.6 + 중간부 5 + 꼬리 약 49
    neck = lib.cylinder(prefix + 'neck', 0.35, 0.6, loc=(-2.5, 0, 0), seg=10, axis='X')
    cen = lib.cylinder(prefix + 'centriole', 0.22, 0.4, loc=(-2.5, 0, 0.0), seg=9, axis='Y')
    tail_pts = [(-7.8 - i * 2.5, 0.8 * math.sin(i * 0.9), 0) for i in range(20)]
    tail = lib.tube(prefix + 'tail_flagellum', lib.smooth_path(tail_pts, 4), 0.25, radii=[0.25 * (1 - k / 77 * 0.6) for k in range(77)])
    spiral = []
    for i in range(24):
        a = i * 0.9
        spiral.append(lib.sphere(f'{prefix}mt{i}', 0.22, loc=(-2.9 - i * 0.2, 0.45 * math.cos(a), 0.45 * math.sin(a)), seg=8, rings=6))
    return {'head_nucleus': lib.join([head], prefix + 'head', 'nucleus'), 'acrosome': lib.join([acro], prefix + 'acrosome', 'vesicle'),
            'neck': lib.join([neck], prefix + 'neck', 'sperm'), 'centriole': lib.join([cen], prefix + 'centriole', 'centriole'),
            'midpiece': lib.join([mid], prefix + 'midpiece', 'sperm'), 'mitochondrial_sheath': lib.join(spiral, prefix + 'mito_sheath', 'mito'),
            'flagellum': lib.join([tail], prefix + 'flagellum', 'sperm')}


def oocyte(prefix, p, rng):
    R = p['d'] / 2
    parts = round_cell(prefix, {'d': p['d'], 'ruffle': 0.02, 'nucleus': {'r': 0.22, 'offset': (0.2, 0, 0)},
                                'organelles': {'mito': 60, 'mito_size': 3, 'vesicle': 40, 'vesicle_scale': 6}}, rng)
    z = lib.sphere(prefix + 'zona_pellucida', R * 1.12, seg=32, rings=18, material='zona')
    parts['zona_pellucida'] = z
    cells = []
    for i in range(40):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        cells.append(lib.sphere(f'{prefix}cr{i}', R * 0.08, loc=tuple(d * R * 1.25), seg=10, rings=6, scale=(1, 1, 0.7)))
    parts['corona_radiata_cells'] = lib.join(cells, prefix + 'corona', 'granulosa')
    return parts


def photoreceptor(prefix, p, rng):
    """05-C+ 빛수용기세포(막대·원뿔). 근거: 감각계통 강의 p46–49.
    바깥분절(막 원반 — 막대: 원통형·김, 원뿔: 짧은 원뿔형) · 속분절(사립체) · 핵 · 시냅스 말단(양극세포 쪽). +Z = 바깥분절(색소상피 쪽)."""
    cone = p.get('cone', False)
    r = p.get('r', 1.0)
    os_len = p.get('os_len', 12.0 if not cone else 6.0)
    is_len = p.get('is_len', 8.0)
    z0 = 0.0
    term = lib.sphere(prefix + 'synaptic_terminal', r * 1.1, loc=(0, 0, z0), seg=12, rings=8)
    fiber = lib.cylinder(prefix + 'inner_fiber', r * 0.35, 6.0, loc=(0, 0, z0 + 3.5), seg=8)
    nuc_z = z0 + 8.0
    body = lib.sphere(prefix + 'cell_body', r * 1.5, loc=(0, 0, nuc_z), seg=14, rings=10, scale=(1, 1, 1.4))
    is_z = nuc_z + 2.5 + is_len / 2
    inner = lib.cylinder(prefix + 'inner_segment', r * (1.4 if cone else 1.0), is_len, loc=(0, 0, is_z), seg=14, r2=r * (1.1 if cone else 1.0))
    mito = [lib.capsule(f'{prefix}m{i}', r * 0.25, is_len * 0.35, loc=(r * 0.45 * math.cos(i * 1.3), r * 0.45 * math.sin(i * 1.3), is_z + is_len * 0.15)) for i in range(6)]
    os_z = is_z + is_len / 2
    discs = []
    n = int(os_len / 0.5)
    for k in range(n):
        t = k / max(1, n - 1)
        rr = r * (1.0 if not cone else (1.15 - 0.85 * t))
        discs.append(lib.cylinder(f'{prefix}d{k}', rr * 0.92, 0.22, loc=(0, 0, os_z + 0.3 + k * 0.5), seg=14))
    sheath = lib.cylinder(prefix + 'os_membrane', r, os_len, loc=(0, 0, os_z + os_len / 2), seg=14, r2=(r if not cone else r * 0.3), cap=False)
    pigment = 'photopsin' if cone else 'rhodopsin'
    out = {'synaptic_terminal': lib.join([term, fiber], prefix + 'synaptic_terminal', 'axon'), 'cell_body': lib.join([body], prefix + 'cell_body', 'neuron'),
           'inner_segment': lib.join([inner], prefix + 'inner_segment', 'neuron'), 'mitochondria': lib.join(mito, prefix + 'mitochondria', 'mito'),
           'outer_segment_discs': lib.join(discs, prefix + 'outer_segment_discs_' + pigment, 'granule_purple' if not cone else 'granule_blue'),
           'outer_segment_membrane': lib.join([sheath], prefix + 'outer_segment_membrane', 'membrane')}
    out.update(_nucleus(prefix, (0, 0, nuc_z), (r * 1.1, r * 1.1, r * 1.5), rng, nucleolus=False))
    return out


def hair_cell(prefix, p, rng):
    """05-C+ 털세포(안뜰 반·팽대능선). 근거: 감각계통 강의 p27–29.
    세포 몸통 위 고정섬모 다발(키 순서 배열), 바닥 연접소포 → 감각신경섬유. +Z = 꼭대기(속림프 쪽)."""
    r, h = p.get('r', 4.0), p.get('h', 12.0)
    body = lib.capsule(prefix + 'cell_body', r, h - 2 * r, loc=(0, 0, h / 2))
    st = []
    for row in range(5):
        for col in range(5):
            x = (col - 2) * 0.7
            y = (row - 2) * 0.5 + 0.3 * (col % 2)
            L = 2.0 + row * 1.0
            st.append(lib.cylinder(f'{prefix}s{row}_{col}', 0.16, L, loc=(x, y, h + L / 2), seg=6))
    ves = [lib.sphere(f'{prefix}v{i}', 0.25, loc=(rng.uniform(-r * 0.5, r * 0.5), rng.uniform(-r * 0.5, r * 0.5), 0.6), seg=6, rings=4) for i in range(14)]
    out = {'cell_body': lib.join([body], prefix + 'cell_body', 'neuron'), 'stereocilia': lib.join(st, prefix + 'stereocilia', 'cilia'),
           'synaptic_vesicles': lib.join(ves, prefix + 'synaptic_vesicles', 'synaptic_vesicle')}
    out.update(_nucleus(prefix, (0, 0, h * 0.4), (r * 0.5,) * 3, rng))
    return out


ARCH = {'photoreceptor': photoreceptor, 'hair_cell': hair_cell, 'rbc': rbc, 'platelet': platelet, 'round': round_cell, 'prism': prism_cell, 'goblet': goblet, 'spindle': spindle, 'adipocyte': adipocyte,
        'neuron': neuron, 'branched': branched, 'muscle_fiber': muscle_fiber, 'cardiomyocyte': cardiomyocyte, 'osteoclast': osteoclast,
        'podocyte': podocyte, 'sperm': sperm, 'oocyte': oocyte}


ARCH.update(microbes.ARCH)


def build(cell_id, spec, seed):
    rng = random.Random(seed)
    prefix = cell_id + '.'
    parts = ARCH[spec['arch']](prefix, spec['p'], rng)
    return {k: v for k, v in parts.items() if v is not None}
