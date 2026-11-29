# STEP 05-C 조직·세포소기관·세포막·분자 장면 빌더 (Blender 내장 Python, 개발 도구)
# 모든 형상은 교과서 일반 구조를 단순화한 교육용 개념 모델(PROCEDURAL_CONCEPTUAL)이다. 배열·밀도·개수는 근거 수치가 아니라
# 교육용 배열이다(장면 메모에 적는다). 분자 장면만 PDB 실험 구조(EXPERIMENTAL_STRUCTURE) 좌표를 쓴다.
import math
import os

import bpy
from mathutils import Matrix, Quaternion, Vector

import builders as B
import builders_mol as M
import lib


# =====================================================================================
# 분자
# =====================================================================================
def molecule_scene(item, out_root):
    S = B.Scene(item)
    if item['type'] == 'protein':
        parts, meta = M.protein(item, out_root, S.inst)
        for k, o in parts.items():
            o.parent = S.root
            if k.startswith('ribbon_'):
                S.parts.append({'part': k, 'nodes': [o.name], 'layer': 'ribbon', 'ko': f"사슬 {k.split('_', 1)[1]} 주사슬(리본)", 'en': f'chain {k[7:]} backbone'})
            elif k.startswith('atoms_'):
                S.parts.append({'part': k, 'nodes': [o.name], 'layer': 'spacefill', 'ko': f"원자 {k[6:]} (공간 채움)", 'en': f'{k[6:]} atoms',
                                'instances': len(S.inst.lists.get(o.name, []))})
            elif k == 'surface':
                S.parts.append({'part': k, 'nodes': [o.name], 'layer': 'surface', 'ko': '분자 표면(근사)', 'en': 'molecular surface (approx.)'})
            elif k == 'ligands':
                S.parts.append({'part': k, 'nodes': [o.name], 'layer': 'ligands', 'ko': '결합 분자·보조인자(공-막대)', 'en': 'ligands'})
    else:
        parts, meta = M.small_molecule(item, out_root, S.inst)
        for k, o in parts.items():
            o.parent = S.root
            lay = 'ballstick' if (k.startswith('ball_') or k == 'bonds') else 'spacefill'
            S.parts.append({'part': k, 'nodes': [o.name], 'layer': lay, 'ko': '결합(막대)' if k == 'bonds' else f"{k.split('_', 1)[1]} 원자", 'en': k})
    S.unit = 1.0          # 분자 좌표는 이미 장면 배율 적용(Å → m)
    r = S.finish(out_root, 'molecules')
    r['molecule_meta'] = meta
    return r


# =====================================================================================
# 세포소기관
# =====================================================================================
def _mito_detail(S, loc=(0, 0, 0), L=2.0, R=0.45, name='mito'):
    """미토콘드리아: 바깥막(반투명) + 안쪽막 능선(크리스타) 판 + 기질 과립. 단위 µm."""
    outer = lib.capsule(f'{name}.outer', R, L, loc=loc, direction=(1, 0, 0), seg=24)
    inner = lib.capsule(f'{name}.inner', R * 0.88, L * 0.94, loc=loc, direction=(1, 0, 0), seg=20)
    cr = []
    n = int(L / 0.18)
    for i in range(n):
        x = loc[0] - L * 0.4 + i * (L * 0.8 / max(1, n - 1))
        w = R * 0.75 * (1 - abs(x - loc[0]) / (L * 0.6))
        c = lib.cylinder(f'{name}.cr{i}', max(0.05, w), 0.035, loc=(x, loc[1], loc[2]), seg=14, axis='X')
        c.data.transform(Matrix.Translation((0, (R * 0.18) * (1 if i % 2 else -1), 0)))
        cr.append(c)
    gr = [lib.ico(f'{name}.g{i}', 0.03, loc=(loc[0] + S.rng.uniform(-L * 0.35, L * 0.35), loc[1] + S.rng.uniform(-R * 0.5, R * 0.5), loc[2] + S.rng.uniform(-R * 0.5, R * 0.5)), sub=0) for i in range(30)]
    o1 = lib.join([outer], f'{name}.outer_membrane', 'membrane')
    o2 = lib.join([inner], f'{name}.inner_membrane', 'mito')
    o3 = lib.join(cr, f'{name}.cristae', 'mito_inner')
    o4 = lib.join(gr, f'{name}.matrix_granules', 'ribosome')
    return o1, o2, o3, o4


def generic_cell(S):
    """일반 동물세포(잘라 본 모습): 모든 주요 세포소기관을 한 장면에서. 단위 µm."""
    R = 12.0
    rng = S.rng
    mem = lib.sphere('cell.membrane', R, seg=48, rings=24)
    import bmesh
    # 앞쪽 1/4 를 잘라 안을 보인다(단면 표시)
    bm = bmesh.new()
    bm.from_mesh(mem.data)
    kill = [f for f in bm.faces if f.calc_center_median().x > 2 and f.calc_center_median().y < -2]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(mem.data)
    bm.free()
    S.add('plasma_membrane', lib.join([mem], 'plasma_membrane', 'membrane'), 'membrane', '세포막', 'plasma membrane')
    nuc_c = (-2.5, 1.5, 0)
    env_o = lib.sphere('env.outer', 4.0, loc=nuc_c, seg=36, rings=18)
    env_i = lib.sphere('env.inner', 3.82, loc=nuc_c, seg=36, rings=18)
    S.add('nuclear_envelope', lib.join([env_o, env_i], 'nuclear_envelope', 'envelope'), 'nucleus', '핵막(이중막)', 'nuclear envelope')
    pores = lib.torus('pore_tpl', 0.22, 0.07, seg=12, sides=6, material='nucleolus')
    lib.bake(pores)
    pores.name = 'nuclear_pores'
    pores.parent = S.root
    for m in B.on_sphere(4.02, 60, inward=False, center=nuc_c):
        S.inst.add(['nuclear_pores'], m)
    S.parts.append({'part': 'nuclear_pores', 'nodes': ['nuclear_pores'], 'layer': 'nucleus', 'ko': '핵공', 'go': 'nuclear pore', 'instances': 60})
    S.add('nucleolus', lib.sphere('nucleolus', 1.2, loc=(nuc_c[0] + 1, nuc_c[1], nuc_c[2] + 0.5), material='nucleolus'), 'nucleus', '핵소체', 'nucleolus')
    chrom = [lib.ico(f'chr{i}', 0.35 * rng.uniform(0.6, 1.2), loc=tuple(Vector(nuc_c) + p), sub=1) for i, p in enumerate(lib.sample_in_ellipsoid(rng, 40, (3.3, 3.3, 3.3)))]
    S.add('chromatin', lib.join(chrom, 'chromatin', 'chromatin'), 'nucleus', '염색질', 'chromatin')
    rer, ribo = [], []
    for k in range(5):
        import bmesh as bm2
        b = bm2.new()
        bm2.ops.create_grid(b, x_segments=14, y_segments=8, size=1.0)
        bm2.ops.scale(b, vec=Vector((3.2, 2.2, 1)), verts=b.verts)
        for v in b.verts:
            v.co.z = 0.4 * math.sin(v.co.x * 1.1 + k) + 0.25 * k
        bm2.ops.solidify(b, geom=b.faces[:], thickness=0.1)
        bm2.ops.rotate(b, verts=b.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(0.4, 3, 'Y'))
        bm2.ops.translate(b, vec=Vector((3.5, 3.0, -2.5 + k * 0.6)), verts=b.verts)
        rer.append(lib.from_bm(f'rer{k}', b))
    S.add('rough_er', lib.join(rer, 'rough_er', 'rer'), 'endomembrane', '거친면소포체', 'rough endoplasmic reticulum')
    rt = lib.ico('ribosome_tpl', 0.09, sub=1, material='ribosome')
    lib.bake(rt)
    rt.name = 'ribosomes'
    rt.parent = S.root
    for p in lib.sample_in_ellipsoid(rng, 260, (3.6, 2.6, 1.8), center=(3.5, 3.0, -1.3)):
        S.inst.add(['ribosomes'], lib.trs(p))
    for p in lib.sample_in_ellipsoid(rng, 220, (R * 0.8, R * 0.8, R * 0.75), avoid=nuc_c, avoid_r=4.5):
        S.inst.add(['ribosomes'], lib.trs(p))
    S.parts.append({'part': 'ribosomes', 'nodes': ['ribosomes'], 'layer': 'ribosomes', 'ko': '리보솜(부착·자유)', 'go': 'ribosome', 'instances': 480})
    ser = []
    for i in range(10):
        pts = [(rng.uniform(-8, -3), rng.uniform(-8, -4), rng.uniform(-4, 4)) for _ in range(4)]
        ser.append(lib.tube(f'ser{i}', lib.smooth_path(pts, 5), 0.18, res=6))
    S.add('smooth_er', lib.join(ser, 'smooth_er', 'ser'), 'endomembrane', '매끈면소포체', 'smooth endoplasmic reticulum')
    gol = []
    for k in range(6):
        import bmesh as bm3
        b = bm3.new()
        bm3.ops.create_circle(b, cap_ends=True, segments=24, radius=2.2 - 0.12 * abs(k - 3))
        for v in b.verts:
            v.co.z = -0.5 * (v.co.x / 2.2) ** 2 + k * 0.32
        bm3.ops.solidify(b, geom=b.faces[:], thickness=0.1)
        bm3.ops.translate(b, vec=Vector((4.0, -4.0, 1.0)), verts=b.verts)
        gol.append(lib.from_bm(f'golgi{k}', b))
    S.add('golgi', lib.join(gol, 'golgi_apparatus', 'golgi'), 'endomembrane', '골지체', 'Golgi apparatus')
    ves = [lib.ico(f'tv{i}', 0.28, loc=(rng.uniform(2.5, 6), rng.uniform(-6, -1), rng.uniform(-1, 3.5)), sub=2) for i in range(14)]
    S.add('transport_vesicles', lib.join(ves, 'transport_vesicles', 'vesicle'), 'endomembrane', '수송소포', 'transport vesicle')
    sec = []
    for i in range(10):
        d = Vector((rng.uniform(0.2, 1), rng.uniform(-1, -0.2), rng.uniform(-0.5, 0.5))).normalized()
        sec.append(lib.ico(f'sv{i}', 0.45, loc=tuple(d * (R - 1.0)), sub=2))
    S.add('secretory_vesicles', lib.join(sec, 'secretory_vesicles', 'golgi'), 'endomembrane', '분비소포', 'secretory vesicle')
    mt = lib.capsule('mito_tpl', 0.45, 2.0, direction=(1, 0, 0), seg=14)
    lib.bake(mt)
    mt.data.materials.append(lib.mat('mito'))
    mt.name = 'mitochondria'
    mt.parent = S.root
    for p in lib.sample_in_ellipsoid(rng, 22, (R * 0.75, R * 0.75, R * 0.7), avoid=nuc_c, avoid_r=5.2):
        S.inst.add(['mitochondria'], lib.trs(p, lib.rand_quat(rng)))
    S.parts.append({'part': 'mitochondria', 'nodes': ['mitochondria'], 'layer': 'energy', 'ko': '미토콘드리아', 'go': 'mitochondrion', 'instances': 22})
    lys = [lib.ico(f'ly{i}', 0.55, loc=tuple(p), sub=2) for i, p in enumerate(lib.sample_in_ellipsoid(rng, 8, (R * 0.7,) * 3, avoid=nuc_c, avoid_r=5))]
    S.add('lysosomes', lib.join(lys, 'lysosomes', 'lysosome'), 'digestion', '리소좀', 'lysosome')
    per = [lib.ico(f'pe{i}', 0.4, loc=tuple(p), sub=2) for i, p in enumerate(lib.sample_in_ellipsoid(rng, 8, (R * 0.7,) * 3, avoid=nuc_c, avoid_r=5))]
    S.add('peroxisomes', lib.join(per, 'peroxisomes', 'peroxisome'), 'digestion', '과산화소체', 'peroxisome')
    cen = Vector((1.5, -1.0, 2.5))
    c1 = lib.cylinder('centriole1', 0.12, 0.5, loc=tuple(cen), seg=9)
    c2 = lib.cylinder('centriole2', 0.12, 0.5, loc=tuple(cen + Vector((0.35, 0, 0))), seg=9, axis='X')
    S.add('centrosome', lib.join([c1, c2], 'centrosome', 'centriole'), 'cytoskeleton', '중심체(중심소체 2개)', 'centrosome')
    mts = []
    for i in range(28):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        end = cen + d * (R - 1.2 - (cen.length * 0.3))
        mid = cen.lerp(end, 0.5) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        mts.append(lib.tube(f'mt{i}', lib.smooth_path([tuple(cen), tuple(mid), tuple(end)], 6), 0.06, res=4))
    S.add('microtubules', lib.join(mts, 'microtubules', 'cytoskeleton'), 'cytoskeleton', '미세관', 'microtubule')
    act = []
    for i in range(40):
        a, b = rng.uniform(0, math.tau), rng.uniform(-1, 1)
        p = Vector((math.cos(a) * math.sqrt(1 - b * b), math.sin(a) * math.sqrt(1 - b * b), b)) * (R - 0.5)
        t = p.cross(Vector((0, 0, 1))).normalized() * 2.0
        act.append(lib.tube(f'ac{i}', [tuple(p - t), tuple(p + t)], 0.035, res=4))
    S.add('actin_cortex', lib.join(act, 'actin_filaments', 'actin'), 'cytoskeleton', '액틴 미세섬유(세포 피질)', 'actin filament')
    S.anchor('exocytosis', '세포외배출 지점', 'plasma_membrane', tuple(Vector((0.6, -0.8, 0.0)).normalized() * R), 'event')
    S.anchor('nucleus_center', '핵 중심', 'nuclear_envelope', nuc_c, 'focus')


def nucleus_detail(S):
    """핵(반쪽 단면): 핵막 이중막·핵공·핵소체·이질/진정 염색질·핵라미나. 단위 µm."""
    import bmesh
    rng = S.rng

    def half(name, r, mat):
        o = lib.sphere(name, r, seg=48, rings=24)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < 0], context='FACES')
        bm.to_mesh(o.data)
        bm.free()
        o.data.materials.append(lib.mat(mat))
        return o
    S.add('outer_nuclear_membrane', half('outer_nuclear_membrane', 5.0, 'envelope'), 'envelope', '바깥 핵막', 'nuclear outer membrane')
    S.add('inner_nuclear_membrane', half('inner_nuclear_membrane', 4.8, 'envelope'), 'envelope', '안쪽 핵막', 'nuclear inner membrane')
    S.add('nuclear_lamina', half('nuclear_lamina', 4.7, 'cytoskeleton'), 'envelope', '핵라미나', 'nuclear lamina')
    p = lib.torus('pore', 0.35, 0.1, seg=16, sides=8, material='nucleolus')
    lib.bake(p)
    p.name = 'nuclear_pore_complexes'
    p.parent = S.root
    n = 0
    for m in B.on_sphere(4.92, 140, inward=False):
        if m.translation.y >= 0:
            S.inst.add([p.name], m)
            n += 1
    S.parts.append({'part': 'nuclear_pores', 'nodes': [p.name], 'layer': 'envelope', 'ko': '핵공 복합체', 'go': 'nuclear pore', 'instances': n})
    S.add('nucleolus', lib.sphere('nucleolus', 1.4, loc=(0.8, 0.6, 0.5), material='nucleolus'), 'interior', '핵소체', 'nucleolus')
    het = [lib.ico(f'h{i}', rng.uniform(0.25, 0.5), loc=tuple(Vector((rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(-1, 1))).normalized() * 4.4), sub=1) for i in range(45)]
    S.add('heterochromatin', lib.join(het, 'heterochromatin', 'chromatin'), 'interior', '이질염색질(핵막 가까이 응축)', 'heterochromatin')
    eu = []
    for i in range(14):
        pts = [tuple(v) for v in lib.sample_in_ellipsoid(rng, 6, (3.5, 3.5, 3.5)) if v.y > 0]
        if len(pts) >= 2:
            eu.append(lib.tube(f'eu{i}', lib.smooth_path(pts, 5), 0.07, res=4))
    S.add('euchromatin', lib.join(eu, 'euchromatin', 'nucleus'), 'interior', '진정염색질(풀린 섬유)', 'euchromatin')


def mitochondrion_detail(S):
    o1, o2, o3, o4 = _mito_detail(S, L=3.0, R=0.6)
    import bmesh
    for o in (o1,):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -0.05], context='FACES')
        bm.to_mesh(o.data)
        bm.free()
    S.add('outer_membrane', o1, 'membranes', '바깥막(앞쪽 잘라냄)', 'mitochondrial outer membrane')
    S.add('inner_membrane', o2, 'membranes', '안쪽막', 'mitochondrial inner membrane')
    S.add('cristae', o3, 'membranes', '능선(크리스타)', 'mitochondrial crista')
    S.add('matrix_granules', o4, 'matrix', '기질 과립', 'mitochondrial matrix')
    tpl = lib.ico('atp_synthase', 0.025, sub=1, material='pump')
    lib.bake(tpl)
    tpl.parent = S.root
    for i in range(160):
        x = S.rng.uniform(-1.1, 1.1)
        a = S.rng.uniform(0, math.tau)
        S.inst.add([tpl.name], lib.trs((x, 0.5 * math.cos(a) * 0.6, 0.5 * math.sin(a) * 0.6)))
    S.parts.append({'part': 'atp_synthase', 'nodes': [tpl.name], 'layer': 'matrix', 'ko': 'ATP 합성효소(위치 표시)', 'go': 'mitochondrial proton-transporting ATP synthase complex', 'instances': 160})
    S.add('mtDNA', lib.torus('mtDNA', 0.15, 0.012, seg=24, sides=4, material='nucleolus', loc=(0.6, 0, 0)), 'matrix', '미토콘드리아 DNA(고리)', 'mitochondrial DNA')


def er_golgi(S):
    rng = S.rng
    import bmesh
    rer = []
    for k in range(4):
        b = bmesh.new()
        bmesh.ops.create_grid(b, x_segments=16, y_segments=10, size=1.0)
        bmesh.ops.scale(b, vec=Vector((3, 2, 1)), verts=b.verts)
        for v in b.verts:
            v.co.z = 0.3 * math.sin(v.co.x * 1.4) + k * 0.45
        bmesh.ops.solidify(b, geom=b.faces[:], thickness=0.12)
        bmesh.ops.translate(b, vec=Vector((-4, 0, 0)), verts=b.verts)
        rer.append(lib.from_bm(f'rer{k}', b))
    S.add('rough_er', lib.join(rer, 'rough_er', 'rer'), 'er', '거친면소포체', 'rough endoplasmic reticulum')
    rt = lib.ico('bound_ribosomes', 0.07, sub=1, material='ribosome')
    lib.bake(rt)
    rt.parent = S.root
    n = 0
    for k in range(4):
        for i in range(70):
            x, y = rng.uniform(-3, 3), rng.uniform(-2, 2)
            S.inst.add([rt.name], lib.trs((x - 4, y, 0.3 * math.sin(x * 1.4) + k * 0.45 + 0.13 * (1 if i % 2 else -1))))
            n += 1
    S.parts.append({'part': 'ribosomes', 'nodes': [rt.name], 'layer': 'er', 'ko': '부착 리보솜', 'go': 'ribosome', 'instances': n})
    ser = []
    for i in range(14):
        pts = [(rng.uniform(-7.5, -4.5), rng.uniform(-3.5, 3.5), rng.uniform(-2.5, -0.6)) for _ in range(4)]
        ser.append(lib.tube(f'ser{i}', lib.smooth_path(pts, 5), 0.13, res=6))
    S.add('smooth_er', lib.join(ser, 'smooth_er', 'ser'), 'er', '매끈면소포체(관 그물)', 'smooth endoplasmic reticulum')
    gol = []
    for k in range(6):
        b = bmesh.new()
        bmesh.ops.create_circle(b, cap_ends=True, segments=28, radius=1.8 - 0.1 * abs(k - 3))
        for v in b.verts:
            v.co.z = -0.45 * (v.co.x / 1.8) ** 2 + k * 0.3
        bmesh.ops.solidify(b, geom=b.faces[:], thickness=0.09)
        bmesh.ops.translate(b, vec=Vector((2.5, 0, -0.6)), verts=b.verts)
        gol.append(lib.from_bm(f'g{k}', b))
    S.add('golgi', lib.join(gol, 'golgi_cisternae', 'golgi'), 'golgi', '골지체 주머니(시스 → 트랜스)', 'Golgi apparatus')
    v1 = [lib.ico(f'copii{i}', 0.16, loc=(rng.uniform(-1.2, 0.8), rng.uniform(-1.5, 1.5), rng.uniform(-0.8, 0.5)), sub=2) for i in range(10)]
    S.add('er_to_golgi_vesicles', lib.join(v1, 'er_to_golgi_vesicles', 'vesicle'), 'vesicles', '소포체 → 골지 수송소포', 'COPII-coated ER to Golgi transport vesicle')
    v2 = [lib.ico(f'sec{i}', 0.3, loc=(rng.uniform(3.5, 6), rng.uniform(-1.8, 1.8), rng.uniform(1.0, 2.5)), sub=2) for i in range(9)]
    S.add('secretory_vesicles', lib.join(v2, 'secretory_vesicles', 'golgi'), 'vesicles', '분비소포(트랜스면에서)', 'secretory vesicle')
    S.anchor('cis_face', '시스면(받는 쪽)', 'golgi_cisternae', (2.5, 0, -0.8), 'flow')
    S.anchor('trans_face', '트랜스면(내보내는 쪽)', 'golgi_cisternae', (2.5, 0, 1.2), 'flow')


def cytoskeleton(S):
    """세 종류 세포골격 단면 비교(단위 nm): 미세관(튜불린 이량체 13원섬유)·액틴(이중 나선)·중간섬유(밧줄)."""
    rng = S.rng
    tu = lib.ico('tubulin_tpl', 2.0, sub=1, material='cytoskeleton')
    lib.bake(tu)
    tu.name = 'tubulin_dimers'
    tu.parent = S.root
    n = 0
    for k in range(13):
        a = 2 * math.pi * k / 13
        for i in range(40):
            z = i * 4.0 + k * (12.0 / 13)
            S.inst.add([tu.name], lib.trs((12 * math.cos(a), 12 * math.sin(a) - 40, z - 80), scale=(1, 1, 1.9)))
            n += 1
    S.parts.append({'part': 'microtubule', 'nodes': [tu.name], 'layer': 'microtubule', 'ko': '미세관(지름 약 25 nm, 13원섬유)', 'go': 'microtubule', 'instances': n})
    ac = lib.ico('actin_tpl', 2.7, sub=1, material='actin')
    lib.bake(ac)
    ac.name = 'actin_monomers'
    ac.parent = S.root
    n = 0
    for i in range(60):
        for s in (0, 1):
            a = i * (2 * math.pi / 13) + s * math.pi
            S.inst.add([ac.name], lib.trs((2.8 * math.cos(a), 2.8 * math.sin(a), i * 2.75 - 80)))
            n += 1
    S.parts.append({'part': 'actin', 'nodes': [ac.name], 'layer': 'actin', 'ko': '액틴 미세섬유(지름 약 7 nm, 이중 나선)', 'go': 'actin filament', 'instances': n})
    strands = []
    for k in range(8):
        pts = []
        for i in range(60):
            a = i * 0.25 + k * math.pi / 4
            pts.append((40 + 4.5 * math.cos(a), 4.5 * math.sin(a), i * 2.7 - 80))
        strands.append(lib.tube(f'if{k}', pts, 1.2, res=6))
    S.add('intermediate_filament', lib.join(strands, 'intermediate_filament', 'collagen'), 'intermediate', '중간섬유(지름 약 10 nm, 밧줄 모양)', 'intermediate filament')


def centrosome(S):
    """중심체: 서로 직각인 중심소체 2개(각 9개 삼중 미세관) + 주변 물질. 단위 nm."""
    trip = []
    for c, axis in ((Vector((0, 0, 0)), 'Z'), (Vector((0, 260, 0)), 'X')):
        for k in range(9):
            a = 2 * math.pi * k / 9
            for t in range(3):
                r = 90 + t * 18
                pos = Vector((r * math.cos(a + 0.25 * t), r * math.sin(a + 0.25 * t), 0))
                if axis == 'X':
                    pos = Vector((0, pos.y, pos.x))
                trip.append(lib.cylinder(f'tr{len(trip)}', 11, 400, loc=tuple(c + pos), seg=10, axis=axis))
    S.add('centrioles', lib.join(trip, 'centrioles_triplets', 'centriole'), 'centriole', '중심소체 2개(9×3 미세관)', 'centriole')
    S.add('pericentriolar_material', lib.sphere('pcm', 380, loc=(0, 130, 0), seg=24, rings=12, material='ecm'), 'pcm', '중심소체 주변 물질', 'pericentriolar material')


def ribosome_concept(S):
    """리보솜(개념 모델): 큰·작은 소단위 + mRNA + 신생 폴리펩타이드. PDB 리보솜 구조는 받지 않았다. 단위 nm."""
    big = lib.sphere('large_subunit', 11, seg=32, rings=16, scale=(1.1, 1, 0.85))
    lib.displace(big, 1.5, 6, S.item.get('seed', 1))
    small = lib.sphere('small_subunit', 8.5, loc=(0, 0, 11), seg=32, rings=16, scale=(1.2, 0.8, 0.55))
    lib.displace(small, 1.2, 5, S.item.get('seed', 1) + 1)
    S.add('large_subunit', lib.join([big], 'large_subunit_60S', 'ribosome'), 'subunits', '큰 소단위(60S)', 'cytosolic large ribosomal subunit')
    S.add('small_subunit', lib.join([small], 'small_subunit_40S', 'rer'), 'subunits', '작은 소단위(40S)', 'cytosolic small ribosomal subunit')
    S.add('mrna', lib.tube('mrna', [(-30, 0, 8.5), (-10, 0, 8.0), (10, 0, 8.0), (30, 0, 8.5)], 0.8), 'chains', 'mRNA', 'mRNA')
    S.lib_mat = None
    pp = lib.tube('nascent_polypeptide', lib.smooth_path([(0, 0, -6), (4, 3, -14), (-3, 6, -20), (5, 2, -26)], 5), 1.0)
    pp.data.materials.append(lib.mat('granule_red'))
    S.add('polypeptide', pp, 'chains', '새로 만들어지는 폴리펩타이드', 'nascent polypeptide')


def lysosome_peroxisome(S):
    rng = S.rng
    ly = lib.sphere('lysosome_membrane', 0.5, loc=(-0.8, 0, 0), seg=32, rings=16)
    S.add('lysosome_membrane', lib.join([ly], 'lysosome_membrane', 'lysosome'), 'lysosome', '리소좀 막', 'lysosomal membrane')
    pumps = [lib.ico(f'vp{i}', 0.04, loc=tuple(Vector((-0.8, 0, 0)) + v.normalized() * 0.5), sub=1) for i, v in enumerate(lib.sample_in_ellipsoid(rng, 24, (1, 1, 1)))]
    S.add('proton_pumps', lib.join(pumps, 'v_atpase_proton_pumps', 'pump'), 'lysosome', 'H⁺ 펌프(V-ATPase, 산성 유지 — 위치 표시)', 'vacuolar proton-transporting V-type ATPase complex')
    ct = [lib.ico(f'lc{i}', rng.uniform(0.04, 0.09), loc=tuple(Vector((-0.8, 0, 0)) + p), sub=1) for i, p in enumerate(lib.sample_in_ellipsoid(rng, 30, (0.38,) * 3))]
    S.add('hydrolytic_contents', lib.join(ct, 'hydrolase_contents', 'granule_purple'), 'lysosome', '가수분해효소·분해 중인 물질', 'lysosomal lumen')
    px = lib.sphere('peroxisome_membrane', 0.35, loc=(0.8, 0, 0), seg=28, rings=14)
    S.add('peroxisome_membrane', lib.join([px], 'peroxisome_membrane', 'peroxisome'), 'peroxisome', '과산화소체 막', 'peroxisomal membrane')
    core = lib.cylinder('crystalloid_core', 0.1, 0.25, loc=(0.8, 0, 0), seg=4)
    S.add('crystalloid_core', lib.join([core], 'crystalloid_core', 'chromatin'), 'peroxisome', '결정 모양 핵(요산 산화효소 — 동물종에 따라 다름)', 'peroxisomal matrix')


def vesicle_traffic(S):
    """세포내이입(클라트린 피복 함입 → 소포)과 세포외배출(소포 융합) 단계 비교. 단위 nm."""
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_grid(b, x_segments=60, y_segments=20, size=1.0)
    bmesh.ops.scale(b, vec=Vector((600, 150, 1)), verts=b.verts)
    for v in b.verts:
        for cx, depth in ((-380, 70), (-200, 140)):
            r = abs(v.co.x - cx)
            if r < 70:
                v.co.z -= depth * (1 - (r / 70) ** 2)
        for cx, h in ((250, 80), (430, 120)):
            r = abs(v.co.x - cx)
            if r < 50:
                v.co.z += h * (1 - (r / 50) ** 2)
    bmesh.ops.solidify(b, geom=b.faces[:], thickness=8)
    S.add('plasma_membrane', lib.from_bm('plasma_membrane', b, 'membrane'), 'membrane', '세포막(단면 띠)', 'plasma membrane')
    v = lib.sphere('endocytic_vesicle', 50, loc=(-20, 0, -160), seg=24, rings=12)
    coat = [lib.ico(f'cl{i}', 9, loc=tuple(Vector((-20, 0, -160)) + d * 60), sub=0) for i, d in enumerate(B.on_sphere(1, 40) and [Vector(m.translation) for m in B.on_sphere(1, 40)])]
    S.add('endocytic_vesicle', lib.join([v], 'endocytic_vesicle', 'vesicle'), 'endocytosis', '세포내이입 소포', 'endocytic vesicle')
    S.add('clathrin_coat', lib.join(coat, 'clathrin_coat', 'cytoskeleton'), 'endocytosis', '클라트린 피복(개념)', 'clathrin coat')
    sv = lib.sphere('secretory_vesicle', 55, loc=(600, 0, -100), seg=24, rings=12)
    S.add('secretory_vesicle', lib.join([sv], 'secretory_vesicle_docking', 'golgi'), 'exocytosis', '분비소포(막에 다가감)', 'secretory vesicle')
    cargo = [lib.ico(f'cg{i}', 6, loc=(430 + S.rng.uniform(-30, 30), S.rng.uniform(-30, 30), 140 + S.rng.uniform(0, 60)), sub=1) for i in range(14)]
    S.add('released_cargo', lib.join(cargo, 'released_cargo', 'granule_red'), 'exocytosis', '내보낸 물질(융합 뒤)', 'extracellular space')
    S.anchor('outside', '세포 밖', 'plasma_membrane', (0, 0, 120), 'compartment')
    S.anchor('inside', '세포 안', 'plasma_membrane', (0, 0, -120), 'compartment')


# =====================================================================================
# 세포막·물질 수송 (분자 수준, 단위 Å) — 실제 단백질 표면(PDB) + 교육용 배치
# =====================================================================================
def _pca_axis(pts):
    import numpy as np
    A = np.array([tuple(p) for p in pts])
    A = A - A.mean(axis=0)
    w, V = np.linalg.eigh(A.T @ A / len(A))
    # 고유값이 가장 다른 축 = 대칭축(통로의 구멍 방향)으로 본다(근사)
    d = [abs(w[i] - (sum(w) - w[i]) / 2) for i in range(3)]
    k = int(max(range(3), key=lambda i: d[i]))
    return Vector(tuple(V[:, k]))


def membrane_transport(S):
    import gzip
    import numpy as np
    rng = S.rng
    W, D = S.item.get('w', 420), S.item.get('d', 180)
    head = lib.ico('lipid_head', 4.2, sub=1, material='head_group')
    t1 = lib.cylinder('lipid_tail_a', 1.3, 15, loc=(-2.2, 0, -10.5), seg=6, material='tail')
    t2 = lib.cylinder('lipid_tail_b', 1.3, 15, loc=(2.2, 0, -10.5), seg=6, material='tail')
    lipid_nodes = []
    for o in (head, t1, t2):
        lib.bake(o)
        o.parent = S.root
        lipid_nodes.append(o.name)
    chol = lib.cylinder('cholesterol', 1.8, 12, loc=(0, 0, -8), seg=6, material='cholesterol')
    lib.bake(chol)
    chol.parent = S.root
    # 단백질 자리 (x 위치, PDB 파일, 이름, 종류)
    prots = S.item['proteins']
    slots = [p['x'] for p in prots]
    n_out = n_in = n_ch = 0
    for i in range(int(W / 8.5)):
        for j in range(int(D / 8.5)):
            x = -W / 2 + i * 8.5 + (4.2 if j % 2 else 0)
            y = -D / 2 + j * 8.5
            if any(abs(x - sx) < pp.get('gap', 55) and abs(y) < pp.get('gap', 55) for sx, pp in zip(slots, prots)):
                continue
            if rng.random() < 0.12:
                S.inst.add([chol.name], lib.trs((x, y, 0)))
                S.inst.add([chol.name], lib.trs((x + 3, y + 2, 0), Quaternion((1, 0, 0), math.pi)))
                n_ch += 2
                continue
            S.inst.add(lipid_nodes, lib.trs((x, y, 20), Quaternion((0, 0, 1), rng.uniform(0, 6.28))))
            n_out += 1
            S.inst.add(lipid_nodes, lib.trs((x + 1.5, y + 1.5, -20), Quaternion((1, 0, 0), math.pi) @ Quaternion((0, 0, 1), rng.uniform(0, 6.28))))
            n_in += 1
    S.parts.append({'part': 'phospholipids', 'nodes': lipid_nodes, 'layer': 'bilayer', 'ko': '인지질 이중층(머리·꼬리)', 'go': 'plasma membrane',
                    'instances': n_out + n_in})
    S.parts.append({'part': 'cholesterol', 'nodes': [chol.name], 'layer': 'bilayer', 'ko': '콜레스테롤', 'instances': n_ch})
    # 당단백질·당사슬(세포 밖)
    gly = []
    for k in range(5):
        x, y = rng.uniform(-W / 2 + 20, W / 2 - 20), rng.uniform(-D / 2 + 20, D / 2 - 20)
        if any(abs(x - sx) < 60 for sx in slots):
            continue
        gly.append(lib.cylinder(f'gp{k}', 6, 60, loc=(x, y, 10), seg=10))
        for b in range(6):
            a = b * 1.05
            gly.append(lib.tube(f'gs{k}_{b}', [(x, y, 40), (x + 14 * math.cos(a), y + 14 * math.sin(a), 58 + b * 2)], 1.6, res=4))
    S.add('glycoproteins', lib.join(gly, 'glycoproteins_glycocalyx', 'glyco'), 'proteins', '당단백질·당사슬(당질층, 개념)', 'glycocalyx')
    # 실제 단백질 표면(PDB)
    import builders_mol as Mm
    for k, pp in enumerate(prots):
        atoms, refs, ent = Mm.load_entry(pp['path'])
        ca = [Vector((float(a['Cartn_x']), float(a['Cartn_y']), float(a['Cartn_z']))) for a in atoms if a.get('label_atom_id') == 'CA']
        heavy = [Vector((float(a['Cartn_x']), float(a['Cartn_y']), float(a['Cartn_z']))) for a in atoms
                 if a.get('label_comp_id') != 'HOH' and (a.get('type_symbol') or '') != 'H' and (not pp.get('chains') or a.get('auth_asym_id') in pp['chains'])]
        cen = sum(heavy, Vector()) / len(heavy)
        ax = _pca_axis(ca if not pp.get('chains') else [v for v in heavy[::8]])
        q = ax.rotation_difference(Vector((0, 0, 1)))
        R = q.to_matrix()
        loc = [R @ (v - cen) for v in heavy]
        zs = np.array([v.z for v in loc])
        # 막 밖으로 더 많이 나온 쪽을 세포 안(−Z)으로: 큰 세포질 영역(예: Na⁺/K⁺-ATPase 머리)이 세포 안이라는 일반 지식에 따른 근사
        if pp.get('cyto_big', True) and (zs > 25).sum() > (zs < -25).sum():
            R = Matrix.Rotation(math.pi, 3, 'X') @ R
            loc = [Matrix.Rotation(math.pi, 3, 'X') @ v for v in loc]
        off = Vector((pp['x'], 0, pp.get('z', 0)))
        me = bpy.data.meshes.new(pp['id'])
        me.from_pydata([tuple(v + off) for v in loc], [], [])
        ob = lib.link(bpy.data.objects.new(pp['id'], me))
        tree = bpy.data.node_groups.new('s' + pp['id'], 'GeometryNodeTree')
        tree.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
        tree.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        gi, go = tree.nodes.new('NodeGroupInput'), tree.nodes.new('NodeGroupOutput')
        m2p, p2v, v2m = tree.nodes.new('GeometryNodeMeshToPoints'), tree.nodes.new('GeometryNodePointsToVolume'), tree.nodes.new('GeometryNodeVolumeToMesh')
        p2v.inputs['Radius'].default_value = 2.2
        try:
            p2v.resolution_mode = 'VOXEL_SIZE'
            p2v.inputs['Voxel Size'].default_value = 1.8
        except Exception:   # noqa: BLE001
            pass
        tree.links.new(gi.outputs[0], m2p.inputs[0])
        tree.links.new(m2p.outputs[0], p2v.inputs['Points'])
        tree.links.new(p2v.outputs[0], v2m.inputs['Volume'])
        tree.links.new(v2m.outputs[0], go.inputs[0])
        ob.modifiers.new('s', 'NODES').node_group = tree
        lib.apply_mods(ob)
        if len(ob.data.polygons) > 30000:
            dm = ob.modifiers.new('d', 'DECIMATE')
            dm.ratio = 30000 / len(ob.data.polygons)
            lib.apply_mods(ob)
        lib.outward_normals(ob)
        for poly in ob.data.polygons:
            poly.use_smooth = True
        ob.data.materials.clear()          # GN이 만든 빈 재질 칸(0번)을 비운다 — 안 비우면 재질 없이 내보내진다
        ob.data.materials.append(lib.mat(pp.get('mat', 'channel')))
        S.add(pp['id'], ob, 'proteins', pp['ko'], pp.get('go'))
        S.parts[-1]['pdb_id'] = pp['pdb']
        S.parts[-1]['transport'] = pp.get('transport')
        S.anchor(pp['id'] + '.out', pp['ko'] + ' 세포 밖 입구', pp['id'], (pp['x'], 0, 45), 'transport_port')
        S.anchor(pp['id'] + '.in', pp['ko'] + ' 세포 안 출구', pp['id'], (pp['x'], 0, -45), 'transport_port')
    # 수송 방향 화살표(교육용)
    arrows = {}
    for pp in prots:
        for (sym, direction, mat) in pp.get('arrows', []):
            dz = 1 if direction == 'out' else -1
            x = pp['x'] + {'Na': -18, 'K': 18, 'glc': 18, 'H2O': 0, 'Ca': 0, 'ion': 0}.get(sym, 0)
            shaft = lib.cylinder(f'ar_{pp["id"]}_{sym}', 1.6, 70, loc=(x, -42, 0), seg=8)
            # 화살촉: 이동 방향 끝에 뾰족한 쪽(out = 세포 밖 +Z, in = 세포 안 −Z)
            head2 = lib.cylinder(f'ah_{pp["id"]}_{sym}', 4.5 if dz > 0 else 0.1, 12, loc=(x, -42, dz * 40), seg=10, r2=0.1 if dz > 0 else 4.5)
            arrows.setdefault(mat, []).extend([shaft, head2])
    for mat, objs in arrows.items():
        S.add('arrows_' + mat, lib.join(objs, 'direction_arrows_' + mat, mat), 'arrows', {'ion_na': '이동 방향: Na⁺', 'ion_k': '이동 방향: K⁺', 'glucose': '이동 방향: 포도당',
                                                                                          'water': '이동 방향: 물', 'ion_ca': '이동 방향: Ca²⁺'}.get(mat, '이동 방향'))
    # 이온(교육용 구: 실제 크기·모양과 다름)
    ions = {}
    for sym, mat, r, n_o, n_i in (('Na', 'ion_na', 1.9, 26, 6), ('K', 'ion_k', 2.4, 5, 26), ('Ca', 'ion_ca', 1.9, 8, 1), ('Cl', 'ion_cl', 3.0, 18, 4)):
        tpl = lib.ico(f'ion_{sym}', r, sub=1, material=mat)
        lib.bake(tpl)
        tpl.parent = S.root
        for _ in range(n_o):
            S.inst.add([tpl.name], lib.trs((rng.uniform(-W / 2, W / 2), rng.uniform(-D / 2, D / 2), rng.uniform(45, 110))))
        for _ in range(n_i):
            S.inst.add([tpl.name], lib.trs((rng.uniform(-W / 2, W / 2), rng.uniform(-D / 2, D / 2), rng.uniform(-110, -45))))
        ions[sym] = n_o + n_i
        S.parts.append({'part': 'ions_' + sym, 'nodes': [tpl.name], 'layer': 'ions', 'ko': {'Na': 'Na⁺ (세포 밖에 많음)', 'K': 'K⁺ (세포 안에 많음)',
                                                                                         'Ca': 'Ca²⁺ (세포 밖에 많음)', 'Cl': 'Cl⁻'}[sym] + ' — 표시용 구', 'instances': n_o + n_i})
    S.anchor('extracellular', '세포 밖(세포외액)', 'glycoproteins_glycocalyx', (0, 0, 80), 'compartment')
    S.anchor('intracellular', '세포 안(세포질)', 'glycoproteins_glycocalyx', (0, 0, -80), 'compartment')
    S.anchor('diffusion', '단순 확산 지점(O₂·CO₂ 이중층 통과)', 'glycoproteins_glycocalyx', (-W / 2 + 30, 0, 0), 'transport_port')


# =====================================================================================
# 기본 조직 (단위 µm)
# =====================================================================================
def _basement(S, w, d, z=0.0, name='basement_membrane'):
    return S.add('basement_membrane', B.slab(name, w, d, 0.4, z - 0.4, 'basement'), 'support', '바닥막', 'basement membrane')


def _ct_below(S, w, d, z_top, h, fib=40):
    o = B.slab('connective_tissue', w, d, h, z_top - h, 'ecm')
    S.add('lamina_propria', o, 'support', '밑에 있는 결합조직(바탕질)', 'connective tissue')
    f = B.fibers('collagen_fibers', S.rng, fib, (w / 2, d / 2, h / 2 - 0.5), 0.35, 'collagen', 0.8)
    f.data.transform(Matrix.Translation((0, 0, z_top - h / 2)))
    S.add('collagen', f, 'support', '아교섬유', 'collagen fibril')


def simple_squamous(S):
    S.cell_array('cell.squamous_epithelial', B.hex_grid(5, 5, 22, rng=S.rng, rot_jitter=0.3), 'cells', '편평상피세포', key='squamous')
    _basement(S, 110, 100)
    _ct_below(S, 110, 100, -0.4, 10, 30)


def simple_cuboidal(S):
    S.cell_array('cell.cuboidal_epithelial', B.hex_grid(10, 10, 9.2, rng=S.rng, rot_jitter=0.2), 'cells', '입방상피세포', key='cuboidal', keep=('mito',))
    _basement(S, 95, 85)
    _ct_below(S, 95, 85, -0.4, 12, 30)


def simple_columnar(S):
    S.cell_array('cell.columnar_epithelial', B.hex_grid(10, 10, 8.4, rng=S.rng), 'cells', '원주상피세포', key='columnar')
    mats = [m for m in B.hex_grid(10, 10, 8.4, rng=S.rng)]
    S.cell_array('cell.goblet', mats[::9], 'cells', '술잔세포(일부)', key='goblet')
    _basement(S, 90, 80)
    _ct_below(S, 90, 80, -0.4, 12, 30)


def pseudostratified(S):
    """거짓중층섬모원주상피: 모든 세포가 바닥막에 닿지만 높이가 달라 핵이 여러 층처럼 보인다."""
    g = B.hex_grid(9, 9, 8.4, rng=S.rng)
    S.cell_array('cell.ciliated_epithelial', [m for i, m in enumerate(g) if i % 3 != 0], 'cells', '섬모원주세포', key='ciliated', size=1.2)
    S.cell_array('cell.goblet', [m for i, m in enumerate(g) if i % 6 == 0], 'cells', '술잔세포', key='goblet', size=1.1)
    basal = [lib.trs(m.translation + Vector((4, 2, 0)), scale=0.45) for i, m in enumerate(g) if i % 6 == 3]
    S.cell_array('cell.cuboidal_epithelial', basal, 'cells', '바닥세포(줄기세포)', key='basal')
    _basement(S, 80, 75)
    _ct_below(S, 80, 75, -0.4, 14, 35)


def stratified_squamous(S):
    """중층편평상피: 바닥층(입방) → 위로 갈수록 납작해지는 층."""
    rng = S.rng
    S.cell_array('cell.cuboidal_epithelial', B.hex_grid(9, 9, 9, rng=rng), 'basal', '바닥층 세포(분열)', key='basal')
    mid = []
    for layer in range(1, 4):
        for m in B.hex_grid(8, 8, 11, rng=rng, jitter=1.0):
            mid.append(lib.trs(m.translation + Vector((0, 0, 10 + layer * 8)), scale=(1.1, 1.1, 0.75)))
    S.cell_array('cell.keratinocyte', mid, 'intermediate', '중간층 세포', key='mid')
    top = []
    for layer in range(3):
        for m in B.hex_grid(5, 5, 20, rng=rng, jitter=2):
            top.append(lib.trs(m.translation + Vector((0, 0, 42 + layer * 2.6)), Quaternion((0, 0, 1), rng.uniform(0, 1))))
    S.cell_array('cell.squamous_epithelial', top, 'surface', '표면의 납작한 세포', key='surface')
    _basement(S, 85, 80)
    _ct_below(S, 85, 80, -0.4, 14, 35)


def transitional(S):
    """이행상피(방광, 이완 상태): 바닥 입방 → 위쪽 크고 둥근 덮개세포(우산세포)."""
    rng = S.rng
    S.cell_array('cell.cuboidal_epithelial', B.hex_grid(9, 9, 9, rng=rng), 'basal', '바닥 세포', key='basal')
    S.cell_array('cell.cuboidal_epithelial', [lib.trs(m.translation + Vector((0, 0, 10)), scale=(1.2, 1.2, 1.0)) for m in B.hex_grid(8, 8, 10.5, rng=rng)], 'intermediate', '중간 세포', key='mid')
    S.cell_array('cell.cuboidal_epithelial', [lib.trs(m.translation + Vector((0, 0, 21)), scale=(2.4, 2.4, 1.1)) for m in B.hex_grid(4, 4, 20, rng=rng)], 'surface', '덮개세포(우산세포, 크고 둥근 위쪽)', key='umbrella')
    _basement(S, 85, 80)
    _ct_below(S, 85, 80, -0.4, 14, 30)


def glandular(S):
    """샘상피(샘꽈리): 둥근 샘꽈리 안쪽에 분비세포가 내강을 향해 늘어선다 + 도관."""
    for k, c in enumerate([(-30, 0, 0), (30, 0, 0), (0, 32, 0)]):
        ms = [lib.trs(Vector(c) + m.translation, m.to_quaternion(), 1.0) for m in B.on_sphere(18, 46, inward=True)]
        S.cell_array('cell.chief', ms, 'cells', f'샘꽈리 분비세포 {k + 1}', key=f'acinus{k}', keep=('granules',))
    duct = lib.tube('duct', lib.smooth_path([(-30, 0, 0), (0, 0, 20), (30, 0, 0)], 6), 3.0)
    duct2 = lib.tube('duct2', [(0, 0, 20), (0, 32, 0)], 3.0)
    duct3 = lib.tube('duct3', [(0, 0, 20), (0, 0, 60)], 4.0)
    S.add('ducts', lib.join([duct, duct2, duct3], 'ducts', 'lumen_blood'), 'support', '도관(분비물 통로)', 'duct')
    for k, c in enumerate([(-30, 0, 0), (30, 0, 0), (0, 32, 0)]):
        S.anchor(f'lumen{k}', f'샘꽈리 내강 {k + 1}', 'ducts', c, 'secretion')


def loose_ct(S):
    rng = S.rng
    S.add('ground_substance', B.slab('ground_substance', 100, 100, 60, -30, 'ecm'), 'matrix', '바탕질(무정형 기질)', 'extracellular matrix')
    S.add('collagen_fibers', B.fibers('collagen', rng, 45, (48, 48, 28), 0.9, 'collagen', 2.0), 'fibers', '아교섬유(굵고 물결)', 'collagen fibril')
    S.add('elastic_fibers', B.fibers('elastic', rng, 30, (48, 48, 28), 0.3, 'elastic', 0.5), 'fibers', '탄력섬유(가늘고 가지)', 'elastic fiber')
    S.add('reticular_fibers', B.fibers('reticular', rng, 25, (48, 48, 28), 0.15, 'plain', 0.3), 'fibers', '그물섬유', 'reticular fiber')
    S.cell_array('cell.fibroblast', B.scatter_box(rng, 10, (40, 40, 22), 0.6), 'cells', '섬유아세포', key='fibroblast')
    S.cell_array('cell.macrophage', B.scatter_box(rng, 3, (40, 40, 22), 0.6), 'cells', '대식세포', key='macrophage')
    S.cell_array('cell.mast_cell', B.scatter_box(rng, 3, (40, 40, 22), 0.7), 'cells', '비만세포', key='mast')
    S.cell_array('cell.adipocyte', B.scatter_box(rng, 2, (35, 35, 15), 0.35), 'cells', '지방세포', key='fat')
    cap = lib.tube('capillary', lib.smooth_path([(-50, -20, -5), (0, 0, 5), (50, 25, -5)], 8), 4.0)
    S.add('capillary', lib.join([cap], 'capillary', 'capillary'), 'vessels', '모세혈관', 'capillary')


def dense_regular_ct(S):
    rng = S.rng
    bundles = []
    for i in range(7):
        for j in range(4):
            y, z = (i - 3) * 9, (j - 1.5) * 9
            pts = [(-60 + k * 20, y + 1.2 * math.sin(k * 1.3 + i), z) for k in range(7)]
            bundles.append(lib.tube(f'cb{i}_{j}', lib.smooth_path(pts, 4), 3.8, res=8))
    S.add('collagen_bundles', lib.join(bundles, 'collagen_bundles', 'collagen'), 'fibers', '나란한 아교섬유 다발', 'collagen fibril')
    mats = []
    for i in range(7):
        for j in range(4):
            for k in range(3):
                mats.append(lib.trs(((k - 1) * 38 + rng.uniform(-5, 5), (i - 3) * 9 + 4.5, (j - 1.5) * 9 + 4.5), Quaternion((1, 0, 0), 0.0), (0.7, 0.3, 0.3)))
    S.cell_array('cell.fibroblast', mats, 'cells', '섬유세포(다발 사이 납작한 핵)', key='fibrocyte')


def adipose(S):
    rng = S.rng
    mats = []
    for i in range(4):
        for j in range(4):
            for k in range(2):
                mats.append(lib.trs(((i - 1.5) * 80 + (40 if j % 2 else 0), (j - 1.5) * 70, (k - 0.5) * 75), lib.rand_quat(rng)))
    S.cell_array('cell.adipocyte', mats, 'cells', '지방세포(큰 지방 방울 + 가장자리 핵)', key='adipocyte')
    caps = [lib.tube(f'cap{i}', lib.smooth_path([(-180, (i - 1) * 70 + 35, -40), (0, (i - 1) * 70 + 35, 0), (180, (i - 1) * 70 + 35, 40)], 6), 3.5) for i in range(3)]
    S.add('capillaries', lib.join(caps, 'capillaries', 'capillary'), 'vessels', '모세혈관(지방세포 사이)', 'capillary')


def hyaline_cartilage(S):
    rng = S.rng
    S.add('matrix', B.slab('cartilage_matrix', 120, 100, 60, -30, 'cartilage_matrix'), 'matrix', '연골 바탕질(반투명)', 'cartilage matrix')
    S.add('perichondrium', B.slab('perichondrium', 120, 100, 6, 30, 'collagen'), 'matrix', '연골막', 'perichondrium')
    mats = []
    lac = []
    for g in range(16):
        c = Vector((rng.uniform(-50, 50), rng.uniform(-40, 40), rng.uniform(-22, 20)))
        n = rng.choice([1, 2, 2, 4])
        for k in range(n):
            p = c + Vector((k * 9 - n * 4, 0, 0))
            mats.append(lib.trs(p, scale=0.7))
            lac.append(lib.sphere(f'lac{g}_{k}', 6.0, loc=tuple(p), seg=14, rings=8))
    S.add('lacunae', lib.join(lac, 'lacunae', 'air'), 'matrix', '연골소강', 'lacuna')
    S.cell_array('cell.chondrocyte', mats, 'cells', '연골세포(같은 세포에서 나눈 무리)', key='chondrocyte')


def blood(S):
    rng = S.rng
    S.add('plasma', lib.sphere('plasma_volume', 40, seg=24, rings=12, material='lumen_blood', scale=(1.5, 1.0, 1.0)), 'plasma', '혈장(공간)', 'blood plasma')
    S.cell_array('cell.erythrocyte', B.scatter_box(rng, 120, (52, 33, 33)), 'rbc', '적혈구', key='rbc')
    S.cell_array('cell.neutrophil', B.scatter_box(rng, 3, (45, 28, 28)), 'wbc', '호중구', key='neutrophil')
    S.cell_array('cell.t_lymphocyte', B.scatter_box(rng, 2, (45, 28, 28)), 'wbc', '림프구', key='lymphocyte')
    S.cell_array('cell.monocyte', B.scatter_box(rng, 1, (40, 25, 25)), 'wbc', '단핵구', key='monocyte')
    S.cell_array('cell.eosinophil', B.scatter_box(rng, 1, (40, 25, 25)), 'wbc', '호산구', key='eosinophil')
    S.cell_array('cell.basophil', B.scatter_box(rng, 1, (40, 25, 25)), 'wbc', '호염기구', key='basophil')
    S.cell_array('cell.platelet', B.scatter_box(rng, 25, (52, 33, 33)), 'platelets', '혈소판', key='platelet')


def ecm(S):
    rng = S.rng
    fib = []
    for i in range(12):
        pts = [(-30 + k * 10, rng.uniform(-20, 20), rng.uniform(-15, 15)) for k in range(7)]
        fib.append(lib.tube(f'cf{i}', lib.smooth_path(pts, 4), 0.9, res=8))
    S.add('collagen_fibrils', lib.join(fib, 'collagen_fibrils', 'collagen'), 'fibers', '아교원섬유', 'collagen fibril')
    S.add('elastic', B.fibers('elastic_net', rng, 18, (30, 22, 16), 0.4, 'elastic', 1.0), 'fibers', '탄력섬유', 'elastic fiber')
    pg = []
    for i in range(6):
        c = Vector((rng.uniform(-25, 25), rng.uniform(-18, 18), rng.uniform(-12, 12)))
        core = [tuple(c + Vector((k * 2.5 - 10, 0, 0))) for k in range(9)]
        pg.append(lib.tube(f'ha{i}', core, 0.25, res=4))
        for k in range(9):
            for s in (-1, 1):
                pg.append(lib.tube(f'pg{i}_{k}_{s}', [core[k], tuple(Vector(core[k]) + Vector((0, s * 4, rng.uniform(-1, 1))))], 0.15, res=4))
    S.add('proteoglycans', lib.join(pg, 'proteoglycan_aggregates', 'glyco'), 'ground', '프로테오글리칸 집합체(히알루론산 축)', 'proteoglycan')
    S.add('ground_substance', lib.sphere('ground_substance', 34, seg=20, rings=10, scale=(1.1, 0.75, 0.6), material='ecm'), 'ground', '바탕질(물·당단백질)', 'extracellular matrix')


def skeletal_muscle_tissue(S):
    rng = S.rng
    fibers = []
    for i in range(5):
        for j in range(4):
            fibers.append(lib.trs(((0, (i - 2) * 26 + (13 if j % 2 else 0), (j - 1.5) * 24)), Quaternion((1, 0, 0), rng.uniform(0, 6.3)), (2.0, 0.5, 0.5)))
    S.cell_array('cell.skeletal_muscle_fiber', fibers, 'fibers', '골격근섬유(다핵·가로무늬)', key='fiber')
    S.add('endomysium', B.slab('endomysium_matrix', 130, 140, 110, -55, 'ecm'), 'connective', '근내막·근다발막(결합조직)', 'endomysium')
    caps = [lib.tube(f'cap{i}', [(-60, (i - 2) * 26 + 13, 12), (60, (i - 2) * 26 + 13, 12)], 2.5) for i in range(5)]
    S.add('capillaries', lib.join(caps, 'capillaries', 'capillary'), 'vessels', '모세혈관', 'capillary')


def cardiac_muscle_tissue(S):
    rng = S.rng
    ms = []
    for i in range(4):
        for j in range(3):
            for k in range(2):
                x = (i - 1.5) * 102 + (50 if j % 2 else 0)
                ms.append(lib.trs((x, (j - 1) * 20, (k - 0.5) * 17), Quaternion((0, 0, 1), rng.uniform(-0.15, 0.15))))
    S.cell_array('cell.cardiomyocyte', ms, 'cells', '심근세포(가지·사이원반으로 이어짐)', key='cardiomyocyte', keep=('mito',))
    caps = [lib.tube(f'cap{i}', [(-230, (i - 1) * 20 + 10, 9), (230, (i - 1) * 20 + 10, 9)], 2.5) for i in range(3)]
    S.add('capillaries', lib.join(caps, 'capillaries', 'capillary'), 'vessels', '모세혈관', 'capillary')


def smooth_muscle_tissue(S):
    rng = S.rng
    ms = []
    for i in range(3):
        for j in range(8):
            for k in range(3):
                ms.append(lib.trs(((i - 1) * 60 + (30 if j % 2 else 0) + rng.uniform(-8, 8), (j - 3.5) * 7, (k - 1) * 7), Quaternion((0, 0, 1), rng.uniform(-0.05, 0.05))))
    S.cell_array('cell.smooth_muscle', ms, 'cells', '평활근세포(서로 엇갈린 방추형)', key='smc', keep=('mito',))


def nervous_tissue(S):
    rng = S.rng
    S.cell_array('cell.neuron_multipolar', [lib.trs((0, 0, 60), scale=0.45), lib.trs((60, 30, 40), Quaternion((0, 0, 1), 1.2), 0.4)], 'neurons', '뉴런', key='neuron')
    S.cell_array('cell.astrocyte', B.scatter_box(rng, 6, (70, 50, 30)), 'glia', '별아교세포', key='astro')
    S.cell_array('cell.oligodendrocyte', B.scatter_box(rng, 4, (70, 50, 30)), 'glia', '희소돌기아교세포', key='oligo')
    S.cell_array('cell.microglia', B.scatter_box(rng, 3, (70, 50, 30)), 'glia', '미세아교세포', key='microglia')
    cap = lib.tube('capillary', lib.smooth_path([(-80, -40, -10), (0, -10, 10), (80, 30, -10)], 8), 4)
    S.add('capillary', lib.join([cap], 'capillary', 'capillary'), 'vessels', '모세혈관(별아교세포 혈관발과 맞닿음)', 'capillary')


def peripheral_nerve(S):
    """말초신경 단면 조각: 신경바깥막 → 신경다발막 → 신경내막 속 수초 축삭·민말이 축삭. 단위 µm."""
    rng = S.rng
    L = 120
    S.add('epineurium', lib.join([lib.cylinder('epi', 110, L, seg=48, axis='X')], 'epineurium', 'adventitia'), 'sheaths', '신경바깥막', 'epineurium')
    fas, axons, myelin = [], [], []
    for f in range(4):
        a = f * math.pi / 2 + 0.3
        c = Vector((0, 55 * math.cos(a), 55 * math.sin(a)))
        fas.append(lib.cylinder(f'peri{f}', 38, L * 1.02, loc=tuple(c), seg=36, axis='X'))
        for k in range(22):
            p = c + Vector((0, rng.uniform(-30, 30), rng.uniform(-30, 30)))
            if (p - c).length > 32:
                continue
            r = rng.uniform(1.0, 3.0)
            axons.append(lib.cylinder(f'ax{f}_{k}', r * 0.6, L * 1.04, loc=tuple(p), seg=10, axis='X'))
            if rng.random() < 0.7:
                myelin.append(lib.cylinder(f'my{f}_{k}', r, L * 0.9, loc=tuple(p), seg=14, axis='X'))
    S.add('perineurium', lib.join(fas, 'perineurium', 'capsule'), 'sheaths', '신경다발막(다발 4개)', 'perineurium')
    S.add('axons', lib.join(axons, 'axons', 'axon'), 'axons', '축삭', 'axon')
    S.add('myelin', lib.join(myelin, 'myelin_sheaths', 'myelin'), 'axons', '수초(슈반세포가 만든)', 'myelin sheath')
    vs = [lib.cylinder(f'v{i}', 8, L * 1.05, loc=(0, 90 * math.cos(i * 2.4), 90 * math.sin(i * 2.4)), seg=16, axis='X') for i in range(3)]
    S.add('vasa_nervorum', lib.join(vs, 'vasa_nervorum', 'capillary'), 'vessels', '신경 영양혈관', 'vasa nervorum')


def myelinated_fiber(S):
    """수초 신경섬유: 축삭 + 슈반세포 수초 마디 + 랑비에결절(축삭 노출)."""
    L = 240
    S.add('axon', lib.join([lib.cylinder('axon', 2.0, L, seg=20, axis='X')], 'axon', 'axon'), 'axon', '축삭', 'axon')
    my, sw, nodes = [], [], []
    seg_len = 50
    for i in range(4):
        x0 = -L / 2 + 8 + i * (seg_len + 6)
        my.append(lib.cylinder(f'my{i}', 5.0, seg_len, loc=(x0 + seg_len / 2, 0, 0), seg=28, axis='X'))
        for r in (3.0, 3.8, 4.5):
            my.append(lib.cylinder(f'myl{i}_{r}', r, seg_len - 2, loc=(x0 + seg_len / 2, 0, 0), seg=24, axis='X'))
        sw.append(lib.sphere(f'sn{i}', 1.0, loc=(x0 + seg_len / 2, 0, 5.4), seg=14, rings=8, scale=(8, 3, 1.5)))
        nodes.append(lib.cylinder(f'nd{i}', 2.3, 5.5, loc=(x0 + seg_len + 3, 0, 0), seg=16, axis='X'))
    S.add('myelin', lib.join(my, 'myelin_sheath', 'myelin'), 'myelin', '수초(겹겹이 감긴 막)', 'myelin sheath')
    S.add('schwann_nuclei', lib.join(sw, 'schwann_cell_nuclei', 'nucleus'), 'myelin', '슈반세포 핵(마디마다 하나)', 'Schwann cell')
    S.add('nodes', lib.join(nodes, 'nodes_of_ranvier', 'receptor'), 'axon', '랑비에결절(Na⁺ 통로 많음 — 도약전도 지점)', 'node of Ranvier')
    for i in range(4):
        S.anchor(f'node{i}', f'랑비에결절 {i + 1}', 'nodes_of_ranvier', (-L / 2 + 8 + i * (seg_len + 6) + seg_len + 3, 0, 0), 'signal')
