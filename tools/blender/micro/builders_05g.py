# STEP 05-G 누락 모델 (Blender 내장 Python, 개발 도구 · 수업 범위 밖)
# 1) HRA(Human Reference Atlas, CC BY 4.0, Visible Human 여성·남성) 실제 영상 기반 모델 → 노드를 구조로 나눠 다시 내보낸다(정점 위치 그대로, 가운데 정렬·배율만).
# 2) 교재 그림(위 16-8, 자궁 19-8·19-11)과 강의(달팽이, 배뇨)를 보고 만든 교육용 개념 모델. 성장판은 교재 근거 없음(일반 조직학).
#    그림 이미지는 넣지 않는다. 개수·두께·크기는 실제 수치가 아니다.
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import lib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
HRA = os.path.join(ROOT, 'raw-data', 'hra', 'glb')
CM = 10000.0      # µm

lib.PALETTE.update({
    'hra_bone': ('#e6dcc3', 1.0), 'hra_capsule': ('#8f4a3c', 0.22), 'hra_hilum': ('#e8d0b0', 1.0), 'uterus_wall': ('#c8837c', 1.0), 'uterus_ant': ('#c8837c', 1.0), 'cervix': ('#d8968c', 1.0), 'ovary_surface': ('#d8c4cc', 1.0),
    'ovary_cortex': ('#d8bcc0', 1.0), 'ovary_medulla': ('#b87078', 1.0), 'corpus_luteum': ('#e8c060', 1.0), 'tube_wall': ('#d08a80', 1.0), 'fimbria': ('#d89a90', 1.0), 'vagina_wall': ('#d09088', 1.0), 'ligament_pale': ('#e8d8b8', 1.0),
    'broad_ligament': ('#ecdcb4', 0.4), 'bladder_dome': ('#c98a80', 1.0), 'bladder_base': ('#c07c74', 1.0), 'trigone': ('#e0b0a0', 1.0), 'orifice': ('#8f4444', 1.0), 'detrusor': ('#b4605a', 1.0), 'urothelium': ('#e8bca8', 1.0), 'sphincter_smooth': ('#9c4a52', 1.0),
    'sphincter_skeletal': ('#a83c38', 1.0), 'prostate': ('#b88878', 1.0), 'urethra': ('#e0b0a0', 1.0), 'muscle_longitudinal': ('#b4534e', 1.0), 'muscle_circular': ('#a0443f', 1.0), 'muscle_oblique': ('#c46a60', 1.0), 'rugae': ('#d08078', 1.0),
    'stomach_outer': ('#dca89c', 1.0), 'lumen_faint': ('#f0c8c0', 0.08), 'tectorial': ('#b8c8e0', 0.75), 'basilar': ('#c8b080', 1.0), 'hair_inner': ('#d07a6a', 1.0), 'hair_outer': ('#d8a060', 1.0), 'stereocilia': ('#5a6ea8', 1.0), 'pillar': ('#8ab0a0', 1.0),
    'deiters': ('#a8c8a0', 1.0), 'hensen': ('#c8d0a8', 1.0), 'bone_lamina': ('#e2d8c0', 1.0), 'stria': ('#c87080', 1.0), 'reissner': ('#d8e0e8', 0.5), 'scala': ('#a8d0e8', 0.16), 'endolymph': ('#c8e8c0', 0.16),
    'cart_rest': ('#b8d0d8', 0.45), 'cart_prolif': ('#a8c4d4', 0.45), 'cart_hyper': ('#c4d4c8', 0.45), 'cart_calc': ('#d8d4b8', 0.7), 'chondro_rest': ('#7a9cb8', 1.0), 'chondro_prolif': ('#5a84a8', 1.0), 'chondro_hyper': ('#88b098', 1.0), 'chondro_dead': ('#b0a890', 1.0),
    'bone_new': ('#e8dcc0', 1.0), 'osteoblast': ('#8a70b0', 1.0), 'osteoclast': ('#b06a90', 1.0), 'fat_pale': ('#f0e0a8', 1.0), 'skin_pale': ('#dcb49c', 1.0), 'pelvis_fat': ('#f0dca0', 1.0),
})


def _obj(name, verts, faces, material, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    me.materials.append(lib.mat(material))
    return lib.link(o)


def _frames(path):
    P = [Vector(p) for p in path]
    T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]
    ref = Vector((0, 1, 0))
    out = []
    for p, t in zip(P, T):
        b = ref - t * ref.dot(t)
        b = b.normalized() if b.length > 1e-6 else Vector((1, 0, 0))
        a = t.cross(b).normalized()
        out.append((p, a, b))        # a = 옆, b = 뒤쪽(+Y). 각도 0 = a, 90° = 뒤, 270°(−90°) = 앞
    return out


def shell(name, path, radii, off_out, off_in, material, a0=0.0, a1=360.0, i0=0, i1=None, seg=48, flat=1.0, wave=None):
    """중심선을 따라 반지름 radii의 벽 일부(off_in~off_out)를 만드는 두꺼운 껍질. a0~a1 각도만(나머지는 열린 창). 닫힌 메시."""
    fr = _frames(path)
    i1 = len(fr) - 1 if i1 is None else i1
    full = abs((a1 - a0) - 360) < 1e-6
    nA = max(6, int(seg * (a1 - a0) / 360))
    angs = [math.radians(a0 + (a1 - a0) * k / nA) for k in range(nA if full else nA + 1)]
    verts, faces = [], []

    def ring(i, off):
        p, a, b = fr[i]
        r = max(radii[i] + off, 1.0)
        out = []
        for g in angs:
            rr = r + (wave(i, g) if wave and off == off_in else 0)
            out.append(p + a * (math.cos(g) * rr) + b * (math.sin(g) * rr * flat))
        return out
    n = len(angs)
    for i in range(i0, i1 + 1):
        verts += ring(i, off_out)
        verts += ring(i, off_in)
    rows = i1 - i0 + 1
    O = lambda r, k: r * 2 * n + k
    I = lambda r, k: r * 2 * n + n + k
    kk = range(n) if full else range(n - 1)
    for r in range(rows - 1):
        for k in kk:
            k2 = (k + 1) % n
            faces.append((O(r, k), O(r, k2), O(r + 1, k2), O(r + 1, k)))
            faces.append((I(r, k), I(r + 1, k), I(r + 1, k2), I(r, k2)))
        if not full:
            for k in (0, n - 1):
                faces.append((O(r, k), O(r + 1, k), I(r + 1, k), I(r, k)))
    for r in (0, rows - 1):
        for k in kk:
            k2 = (k + 1) % n
            faces.append((O(r, k), I(r, k), I(r, k2), O(r, k2)))
    return _obj(name, verts, faces, material)


def plate(name, pts, y0, y1, material):
    bm = bmesh.new()
    vs = [bm.verts.new((p[0], y0, p[1])) for p in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y = y1
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    me.materials.append(lib.mat(material))
    return lib.link(o)


def lerp_list(v, n):
    out = []
    for i in range(n):
        t = i / (n - 1) * (len(v) - 1)
        k = min(int(t), len(v) - 2)
        out.append(v[k] + (v[k + 1] - v[k]) * (t - k))
    return out


# ------------------------------------------------------------------ HRA
def _load(files):
    objs = []
    for f in files:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(HRA, f + '.glb'))
        for o in [x for x in bpy.data.objects if x not in before]:
            if o.type == 'MESH':
                o['src'] = f
                objs.append(o)
    bpy.context.view_layer.update()
    return objs


def _hra(S, files, table, center=None):
    """table: [(노드 이름 앞부분, 부품 키, 레이어, 한글, 영어, 재질)] — 같은 키의 노드는 하나로 합친다."""
    objs = _load(files)
    mats = {}
    for o in objs:
        o.data = o.data.copy()
        o.data.transform(o.matrix_world)
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
    lo = Vector((1e9,) * 3)
    hi = Vector((-1e9,) * 3)
    picked = []
    for o in objs:
        n = o.name.split('.')[0]
        row = next((t for t in table if n.startswith(t[0])), None)
        if not row:
            continue
        picked.append((o, row))
        for v in o.data.vertices:
            for i in range(3):
                lo[i] = min(lo[i], v.co[i])
                hi[i] = max(hi[i], v.co[i])
    c = (lo + hi) / 2 if center is None else Vector(center)
    by = {}
    for o, row in picked:
        o.data.transform(Matrix.Scale(1e6, 4) @ Matrix.Translation(-c))
        for p in o.data.polygons:
            p.use_smooth = True
        by.setdefault(row[1], (row, []))[1].append(o)
    for o in [x for x in bpy.data.objects if x not in [p[0] for p in picked] and x is not S.root]:
        if o.type in ('MESH', 'EMPTY') and o.get('src') is None and o is not S.root and o.parent is not S.root:
            pass
    for key, (row, os_) in by.items():
        o = lib.join(os_, key)
        o.data.materials.clear()
        o.data.materials.append(lib.mat(row[5]))
        S.add(key, o, row[2], row[3], en=row[4])
    # 쓰지 않은 노드는 지운다
    keep = {S.root} | set(S.root.children_recursive)
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o)
    return c


def kidney_hra(S):
    """왼콩팥 내부: HRA v1.3 여성(Visible Human). 피막·겉질·기둥·피라미드·유두·작은술잔·큰술잔·깔때기·요관 — 모두 같은 HRA 좌표."""
    t = [('VH_F_kidney_capsule_L', 'capsule', 'renal_capsule_layer', '콩팥피막(신장피막)', 'renal capsule', 'hra_capsule'),
         ('VH_F_outer_cortex_of_kidney_L', 'cortex', 'renal_cortex_layer', '콩팥겉질(신피질)', 'cortex of kidney', 'renal_cortex'),
         ('VH_F_renal_column_L', 'column', 'renal_cortex_layer', '콩팥기둥(신장기둥)', 'renal column', 'renal_ray'),
         ('VH_F_renal_pyramid_L', 'pyramid', 'renal_medulla_layer', '콩팥피라미드(속질)', 'renal pyramid', 'renal_medulla'),
         ('VH_F_renal_papilla_L', 'papilla', 'renal_medulla_layer', '콩팥유두', 'renal papilla', 'renal_stripe'),
         ('VH_F_hilum_of_kidney_L', 'hilum', 'renal_hilum', '콩팥문(신장문)', 'hilum of kidney', 'hra_hilum'),
         ('VH_F_minor_calyx_L', 'minor_calyx', 'renal_collecting', '작은콩팥잔(소신배)', 'minor calyx', 'renal_pelvis'),
         ('VH_F_major_calyx_L', 'major_calyx', 'renal_collecting', '큰콩팥잔(대신배)', 'major calyx', 'renal_pelvis'),
         ('VH_F_renal_pelvis_L', 'pelvis', 'renal_collecting', '콩팥깔때기(신우)', 'renal pelvis', 'renal_pelvis'),
         ('VH_F_left_ureter', 'ureter', 'renal_collecting', '왼요관', 'left ureter', 'urinary')]
    # 피라미드마다 따로 고를 수 있게 유두·피라미드는 a~k 하나씩
    tt = []
    for r in t:
        if r[1] in ('pyramid', 'papilla'):
            for i, ch in enumerate('abcdefghijk'):
                tt.append((f'{r[0]}_{ch}', f'{r[1]}_{ch}', r[2], f'{r[3]} {i + 1}', r[4], r[5]))
        else:
            tt.append(r)
    _hra(S, ['kidney-female-left', 'ureter-female-left'], tt)


def female_pelvis_hra(S):
    """여성 골반 장기: HRA 여성(Visible Human). 자궁·자궁관·난소·방광·요관·골반뼈. 질·바깥생식기관·곧창자는 HRA 참조 장기에 없다."""
    t = [('VH_F_fundus_of_uterus', 'uterine_fundus', 'uterus', '자궁바닥(자궁저부)', 'fundus of uterus', 'uterus_wall'),
         ('VH_F_body_of_uterus', 'uterine_body', 'uterus', '자궁몸통(자궁체부)', 'body of uterus', 'uterus_wall'),
         ('VH_F_cornua', 'uterine_horn', 'uterus', '자궁뿔', 'uterine horn', 'uterus_wall'),
         ('VH_F_anterior_wall_of_uterus', 'anterior_wall', 'uterus', '자궁 앞벽', 'anterior wall of uterus', 'uterus_ant'),
         ('VH_F_posterior_wall_of_uterus', 'posterior_wall', 'uterus', '자궁 뒤벽', 'posterior wall of uterus', 'uterus_ant'),
         ('VH_F_lower_uterine_segment', 'lower_segment', 'uterus', '자궁 아래부분(자궁잘록)', 'lower uterine segment', 'uterus_wall'),
         ('VH_F_cervicovaginal_junction', 'cervicovaginal', 'uterus', '자궁목질이음부', 'cervicovaginal junction', 'cervix'),
         ('VH_F_internal_cervical_os', 'internal_os', 'uterus', '속구멍(내자궁구)', 'internal os of uterus', 'orifice'),
         ('VH_F_external_cervical_os', 'external_os', 'uterus', '자궁구멍(외자궁구)', 'external os of uterus', 'orifice'),
         ('VH_F_cervix', 'cervix', 'uterus', '자궁목(자궁경부)', 'cervix', 'cervix'),
         ('VH_F_abdominal_ostium_of_uterine_tube', 'ostium', 'tubes', '자궁관배안구멍', 'abdominal ostium of uterine tube', 'orifice')]
    for sd, k in (('L', '왼'), ('R', '오른')):
        s = sd.lower()
        t += [(f'VH_F_uterine_tube_infundibulum_{sd}', f'infundibulum_{s}', 'tubes', f'{k}자궁관깔때기', 'infundibulum of uterine tube', 'tube_wall'),
              (f'VH_F_fibria_of_uterine_tube_{sd}', f'fimbriae_{s}', 'tubes', f'{k}자궁관술', 'fimbriae of uterine tube', 'fimbria'),
              (f'VH_F_ampulla_of_uterine_tube_{sd}', f'ampulla_{s}', 'tubes', f'{k}자궁관팽대', 'ampulla of uterine tube', 'tube_wall'),
              (f'VH_F_isthmus_of_fallopian_tube_{sd}', f'isthmus_{s}', 'tubes', f'{k}자궁관잘록', 'isthmus of uterine tube', 'tube_wall'),
              (f'VH_F_ilium_compact_bone_{sd}', f'ilium_{s}', 'pelvis_bone', f'{k}엉덩뼈', 'ilium', 'hra_bone'),
              (f'VH_F_ischium_compact_bone_{sd}', f'ischium_{s}', 'pelvis_bone', f'{k}궁둥뼈', 'ischium', 'hra_bone'),
              (f'VH_F_pubis_compact_bone_{sd}', f'pubis_{s}', 'pelvis_bone', f'{k}두덩뼈', 'pubis', 'hra_bone'),
              (f'VH_F_ureteral_orifice_{sd}', f'ureteral_orifice_{s}', 'bladder', f'{k}요관구멍', 'ureteral orifice', 'orifice')]
    t += [('VH_F_left_ovary', 'ovary_l', 'ovary', '왼난소', 'left ovary', 'ovary_surface'), ('VH_F_right_ovary', 'ovary_r', 'ovary', '오른난소', 'right ovary', 'ovary_surface'),
          ('VH_F_sacrum', 'sacrum', 'pelvis_bone', '엉치뼈', 'sacrum', 'hra_bone'), ('VH_F_coccyx', 'coccyx', 'pelvis_bone', '꼬리뼈', 'coccyx', 'hra_bone'),
          ('VH_F_fundus_of_urinary_bladder_dome', 'bladder_dome', 'bladder', '방광 지붕', 'dome of urinary bladder', 'bladder_dome'),
          ('VH_F_fundus_of_urinary_bladder_base', 'bladder_base', 'bladder', '방광바닥', 'base of urinary bladder', 'bladder_base'),
          ('VH_F_trigone_of_urinary_bladder', 'trigone', 'bladder', '방광삼각', 'trigone of urinary bladder', 'trigone'),
          ('VH_F_urinary_bladder_neck_smooth_muscle', 'bladder_neck', 'bladder', '방광목(민무늬근)', 'neck of urinary bladder', 'detrusor'),
          ('VH_F_left_ureter', 'ureter_l', 'ureters', '왼요관', 'left ureter', 'urinary'), ('VH_F_right_ureter', 'ureter_r', 'ureters', '오른요관', 'right ureter', 'urinary')]
    _hra(S, ['uterus-female', 'ovary-female-left', 'ovary-female-right', 'fallopian-tube-female-left', 'fallopian-tube-female-right', 'urinary-bladder-female', 'ureter-female-left', 'ureter-female-right', 'pelvis-female'], t)


def _bladder(S, f, sx):
    t = [(f'VH_{sx}_fundus_of_urinary_bladder_dome', 'dome', 'bladder_outer', '방광 지붕', 'dome of urinary bladder', 'bladder_dome'),
         (f'VH_{sx}_fundus_of_urinary_bladder_base', 'base', 'bladder_outer', '방광바닥', 'base of urinary bladder', 'bladder_base'),
         (f'VH_{sx}_trigone_of_urinary_bladder', 'trigone', 'bladder_inner', '방광삼각', 'trigone of urinary bladder', 'trigone'),
         (f'VH_{sx}_ureteral_orifice_R', 'orifice_r', 'bladder_inner', '오른요관구멍', 'right ureteral orifice', 'orifice'),
         (f'VH_{sx}_ureteral_orifice_L', 'orifice_l', 'bladder_inner', '왼요관구멍', 'left ureteral orifice', 'orifice'),
         (f'VH_{sx}_urinary_bladder_neck_smooth_muscle', 'neck', 'bladder_outer', '방광목(민무늬근)', 'neck of urinary bladder', 'detrusor')]
    _hra(S, [f], t)


def bladder_female_hra(S):
    _bladder(S, 'urinary-bladder-female', 'F')


def bladder_male_hra(S):
    _bladder(S, 'urinary-bladder-male', 'M')


# ------------------------------------------------------------------ 위 (교재 그림 16-8)
def stomach_section(S):
    ctrl = [(3.2, 0, 12.0), (3.4, 0, 11.2), (3.5, 0, 9.4), (3.1, 0, 7.0), (2.1, 0, 4.4), (0.3, 0, 2.2), (-2.0, 0, 1.2), (-4.0, 0, 1.6), (-5.4, 0, 2.4), (-6.2, 0, 3.0)]
    rad = [0.35, 2.3, 3.2, 3.3, 3.0, 2.6, 2.1, 1.6, 1.15, 1.0]
    path = [tuple(CM * v for v in p) for p in lib.smooth_path(ctrl, 5)]
    n = len(path)
    r = [CM * x for x in lerp_list(rad, n)]
    # 앞쪽(−Y) 창: 각도 a0~a1만 남긴다. 위바닥·날문은 온전한 고리
    w0, w1 = 12, n - 12           # 창이 있는 구간
    A0, A1 = -20.0, 200.0         # 뒤쪽 220°
    layers = [('serosa', '장막', 'serosa', 'stomach_outer', 0.0, -0.06), ('longitudinal', '세로근육', 'longitudinal muscle layer', 'muscle_longitudinal', -0.06, -0.16), ('circular', '돌림근육', 'circular muscle layer', 'muscle_circular', -0.16, -0.27),
              ('oblique', '빗근육', 'oblique muscle layer', 'muscle_oblique', -0.27, -0.36), ('submucosa', '점막밑층', 'submucosa', 'submucosa', -0.36, -0.48), ('mucosa', '점막', 'mucosa of stomach', 'mucosa', -0.48, -0.66)]
    for key, ko, en, mt, o, i in layers:
        if key == 'serosa':
            continue
        S.add(key, shell(key, path, r, o * CM, i * CM, mt, A0, A1, w0 - 2, w1 + 2), 'stomach_wall_layers', ko, en=en)
        capt = shell(key + '_top', path, r, o * CM, i * CM, mt, 0, 360, 0, w0 - 2)
        cape = shell(key + '_end', path, r, o * CM, i * CM, mt, 0, 360, w1 + 2, n - 1)
        base = bpy.data.objects[key]
        lib.join([base, capt, cape], key)
    # 바깥면(장막)을 부위별로 나눈다
    regs = [('fundus', '위바닥', 'fundus of stomach', 0, 10, True), ('body_upper', None, None, 10, w0 - 2, True), ('body', '위몸통', 'body of stomach', w0 - 2, 27, False), ('antrum', '날문방', 'pyloric antrum', 27, w1 + 2, False),
            ('canal', '날문관', 'pyloric canal', w1 + 2, n - 3, True), ('pylorus', '날문', 'pylorus', n - 3, n - 1, True)]
    tmp = {}
    for k, ko, en, a, b, full in regs:
        tmp[k] = shell('reg_' + k, path, r, 0.0, -0.06 * CM, 'stomach_outer', 0 if full else A0, 360 if full else A1, a, b)
    lib.join([tmp['body'], tmp['body_upper']], 'reg_body')
    for k, ko, en, a, b, full in regs:
        if ko:
            S.add(k, bpy.data.objects['reg_' + k], 'stomach_regions', ko + '(바깥면: 장막)', en=en)
    # 위주름: 안쪽 면을 따라 세로로 흐르는 능선
    rng = random.Random(7)
    fr = _frames(path)
    ridges = []
    for k in range(17):
        g0 = math.radians(A0 + 12 + (A1 - A0 - 24) * k / 16)
        pts = []
        for i in range(8, n - 8):
            p, a, b = fr[i]
            g = g0 + 0.10 * math.sin(i * 0.75 + k * 1.7) + 0.02 * rng.uniform(-1, 1)
            rr = r[i] - 0.68 * CM
            pts.append(tuple(p + a * math.cos(g) * rr + b * math.sin(g) * rr))
        ridges.append(lib.tube(f'ruga{k}', pts, 0.16 * CM, 'rugae', res=8))
    S.add('rugae', lib.join(ridges, 'rugae', 'rugae'), 'stomach_mucosa', '위주름(위점막 주름)', en='gastric rugae')
    # 식도·들문: 위바닥 안쪽(환자 오른쪽)에서 들어온다
    es = [tuple(CM * v for v in p) for p in lib.smooth_path([(-0.6, 0.4, 14.2), (-0.4, 0.3, 12.4), (0.0, 0.1, 10.8), (0.9, 0, 9.8)], 5)]
    er = [0.85 * CM] * len(es)
    S.add('esophagus', shell('esophagus', es, er, 0, -0.28 * CM, 'muscularis', 0, 360, 0, len(es) - 5), 'stomach_tubes', '식도(아래쪽)', en='esophagus')
    S.add('cardia', shell('cardia', es, [x * 1.25 for x in er], 0, -0.34 * CM, 'stomach_outer', 0, 360, len(es) - 6, len(es) - 1), 'stomach_regions', '들문', en='cardia of stomach')
    # 날문조임근: 두꺼운 돌림근육 고리 + 샘창자 시작부분
    ring_path = [tuple(Vector(path[n - 4]).lerp(Vector(path[n - 1]), t / 4)) for t in range(5)]
    S.add('pyloric_sphincter', shell('pyloric_sphincter', ring_path, [0.98 * CM] * 5, 0, -0.62 * CM, 'sphincter_smooth', 0, 360), 'stomach_wall_layers', '날문조임근', en='pyloric sphincter')
    du = [tuple(CM * v for v in p) for p in lib.smooth_path([(-6.3, 0, 3.1), (-7.2, 0, 3.5), (-7.9, 0, 2.6), (-8.0, 0, 0.8)], 4)]
    S.add('duodenum', shell('duodenum', du, [1.05 * CM] * len(du), 0, -0.25 * CM, 'mucosa', 0, 360), 'stomach_tubes', '샘창자(십이지장) 시작부분', en='duodenum')
    # 내강(속 공간 표시)
    S.add('lumen', shell('lumen', path, r, -0.70 * CM, -0.74 * CM, 'lumen_faint', 0, 360, 2, n - 2, seg=32), 'stomach_lumen', '위 내강(속 공간 표시)', en='lumen of stomach')
    # 굽이(위치 표시)
    for k, ko, en, ang in (('greater_curvature', '큰굽이', 'greater curvature of stomach', 180 if False else 0), ('lesser_curvature', '작은굽이', 'lesser curvature of stomach', 180)):
        pts = []
        for i in range(7, n - 4):
            p, a, b = fr[i]
            g = math.radians(ang)
            pts.append(tuple(p + a * math.cos(g) * (r[i] + 0.06 * CM)))
        S.add(k, lib.tube(k, pts, 0.09 * CM, 'ligament_pale'), 'stomach_regions', ko + '(선)', en=en)
    # 위샘 구역 표시(점막 안쪽 점들)
    dots = []
    for i in range(10, n - 14, 3):
        for k in range(9):
            g = math.radians(A0 + 18 + (A1 - A0 - 36) * k / 8)
            p, a, b = fr[i]
            rr = r[i] - 0.67 * CM
            dots.append(lib.ico(f'pit{i}_{k}', 0.055 * CM, tuple(p + a * math.cos(g) * rr + b * math.sin(g) * rr), 1))
    S.add('gastric_glands', lib.join(dots, 'gastric_glands', 'orifice'), 'stomach_mucosa', '위오목·위샘 입구(표시, 개수 아님)', en='gastric pit')
    mid = Vector(path[n // 2])
    S.anchor('inlet', '들문(식도 → 위)', 'cardia', [v for v in es[-1]], 'PORT_IN', '음식덩이가 들어오는 곳')
    S.anchor('lumen', '위 내강 가운데', 'lumen', [mid.x, mid.y, mid.z], 'LUMEN', '위액과 섞이는 곳')
    S.anchor('gland', '위샘(점막)', 'mucosa', [mid.x, mid.y + r[n // 2] * 0.8, mid.z], 'SECRETION', '위액 분비 지점')
    S.anchor('outlet', '날문(위 → 샘창자)', 'reg_pylorus', list(path[n - 1]), 'PORT_OUT', '미즙이 나가는 곳')


# ------------------------------------------------------------------ 방광 (배뇨 강의 p4, 교재 그림 19-8a·19-6)
def bladder_section(S):
    n = 26
    H, R = 9.0, 4.2
    path = [(0, 0, CM * (H / 2 - H * i / (n - 1))) for i in range(n)]
    r = [CM * R * math.sqrt(max(1 - ((i / (n - 1) - 0.42) / (0.42 if i / (n - 1) < 0.42 else 0.62)) ** 2, 0.004)) for i in range(n)]
    r = [max(x, 0.5 * CM) if i > n // 2 else x for i, x in enumerate(r)]
    A0, A1 = -25.0, 205.0
    for key, ko, en, mt, o, i in (('adventitia', '바깥막(장막·외막)', 'serosa of urinary bladder', 'stomach_outer', 0, -0.08), ('detrusor', '배뇨근(민무늬근육)', 'detrusor muscle', 'detrusor', -0.08, -0.42),
                                  ('submucosa', '점막밑층', 'submucosa', 'submucosa', -0.42, -0.52), ('mucosa', '방광점막(이행상피)', 'mucosa of urinary bladder', 'urothelium', -0.52, -0.66)):
        wv = (lambda i, g: -0.05 * CM * (1 + math.sin(g * 14 + i * 0.9)) if 4 < i < 17 else 0) if key == 'mucosa' else None
        S.add(key, shell(key, path, r, o * CM, i * CM, mt, A0, A1, 0, n - 1, seg=72, wave=wv), 'bladder_wall', ko, en=en)
    # 방광삼각: 뒤아래 벽 안쪽의 매끈한 세모(두 요관구멍 + 속요도구멍)
    fr = _frames(path)

    def wall(i, deg, off):
        p, a, b = fr[i]
        g = math.radians(deg)
        rr = r[i] + off * CM
        return p + a * math.cos(g) * rr + b * math.sin(g) * rr
    iu = 17
    ie = max(i for i in range(n) if r[i] > 1.7 * CM)
    N = 9
    rows = []
    for k in range(N):
        t = k / (N - 1)
        i = int(round(iu + (ie - iu) * t))
        half = 42 * (1 - t) + 12 * t
        rows.append([wall(i, 90 - half + 2 * half * m / 8, -0.80) for m in range(9)])
    verts = [v for row in rows for v in row]
    faces = [(a * 9 + m, a * 9 + m + 1, (a + 1) * 9 + m + 1, (a + 1) * 9 + m) for a in range(N - 1) for m in range(8)]
    tri = _obj('trigone', verts, faces, 'trigone')
    md = tri.modifiers.new('s', 'SOLIDIFY')
    md.thickness = 0.06 * CM
    lib.apply_mods(tri)
    S.add('trigone', tri, 'bladder_inside', '방광삼각', en='trigone of urinary bladder')
    for sd, ko, deg in (('l', '왼', 90 - 42), ('r', '오른', 90 + 42)):
        q = wall(iu, deg, -0.72)
        S.add(f'ureteral_orifice_{sd}', lib.torus(f'ureteral_orifice_{sd}', 0.22 * CM, 0.07 * CM, tuple(q), material='orifice'), 'bladder_inside', f'{ko}요관구멍', en='ureteral orifice')
        out = wall(iu, deg, 0.1)
        sx = 1 if out.x > 0 else -1
        pts = lib.smooth_path([tuple(q), tuple(out), (out.x + sx * 0.6 * CM, out.y + 0.7 * CM, out.z + 2.2 * CM), (out.x + sx * 1.0 * CM, out.y + 0.9 * CM, out.z + 5.5 * CM)], 5)
        S.add(f'ureter_{sd}', lib.tube(f'ureter_{sd}', pts, 0.26 * CM, 'urinary', res=12), 'ureters', f'{ko}요관(방광벽을 비스듬히 지남)', en='ureter')
    zb = path[-1][2]
    S.add('internal_orifice', lib.torus('internal_orifice', 0.42 * CM, 0.10 * CM, (0, 0, zb + 0.15 * CM), material='orifice'), 'bladder_inside', '속요도구멍(내요도구)', en='internal urethral orifice')
    nk = [(0, 0, zb + CM * 0.9), (0, 0, zb), (0, 0, zb - CM * 0.7)]
    S.add('neck', shell('neck', nk, [1.25 * CM, 0.85 * CM, 0.75 * CM], 0, -0.4 * CM, 'detrusor', A0, A1), 'bladder_wall', '방광목', en='neck of urinary bladder')
    S.add('internal_sphincter', lib.torus('internal_sphincter', 0.72 * CM, 0.22 * CM, (0, 0, zb - 0.15 * CM), material='sphincter_smooth'), 'sphincters', '속요도조임근(민무늬근육)', en='internal urethral sphincter')
    # 여성 요도(짧다) / 남성(전립샘을 지나 길다) — 남성 쪽은 기본 숨김 레이어
    uf = [(0, 0, zb - 0.6 * CM), (0, -0.2 * CM, zb - 2.0 * CM), (0, -0.4 * CM, zb - 3.6 * CM)]
    S.add('urethra_f', shell('urethra_f', [tuple(p) for p in lib.smooth_path(uf, 4)], [0.42 * CM] * 9, 0, -0.16 * CM, 'urethra', A0, A1), 'female', '요도(여성)', en='female urethra')
    S.add('external_sphincter_f', lib.torus('external_sphincter_f', 0.62 * CM, 0.22 * CM, (0, -0.25 * CM, zb - 2.6 * CM), material='sphincter_skeletal'), 'female', '바깥요도조임근(뼈대근육, 여성)', en='external urethral sphincter')
    S.add('external_orifice_f', lib.torus('external_orifice_f', 0.34 * CM, 0.08 * CM, (0, -0.4 * CM, zb - 3.7 * CM), material='orifice'), 'female', '바깥요도구멍(여성)', en='external urethral orifice')
    um = [(0, 0, zb - 0.6 * CM), (0, 0, zb - 3.4 * CM), (0, -0.3 * CM, zb - 5.0 * CM), (0, -2.2 * CM, zb - 6.2 * CM), (0, -5.0 * CM, zb - 5.6 * CM), (0, -8.5 * CM, zb - 7.5 * CM)]
    pm = [tuple(p) for p in lib.smooth_path(um, 5)]
    S.add('urethra_m', shell('urethra_m', pm, [0.40 * CM] * len(pm), 0, -0.15 * CM, 'urethra', 0, 360, seg=24), 'male', '요도(남성: 전립샘·막·해면체 부분)', en='male urethra')
    pr = [(0, 0, zb - 0.6 * CM), (0, 0, zb - 1.4 * CM), (0, 0, zb - 2.4 * CM), (0, 0, zb - 3.2 * CM)]
    S.add('prostate', shell('prostate', pr, [1.3 * CM, 2.0 * CM, 1.8 * CM, 0.9 * CM], 0, -0.02 * CM - 0.75 * CM, 'prostate', A0, A1), 'male', '전립샘', en='prostate gland')
    S.add('external_sphincter_m', lib.torus('external_sphincter_m', 0.62 * CM, 0.24 * CM, (0, -0.05 * CM, zb - 3.9 * CM), material='sphincter_skeletal'), 'male', '바깥요도조임근(뼈대근육, 남성)', en='external urethral sphincter')
    S.add('lumen', shell('lumen', path, r, -0.72 * CM, -0.76 * CM, 'lumen_faint', 0, 360, 1, n - 2, seg=32), 'bladder_lumen', '방광 내강(속 공간 표시)', en='lumen of urinary bladder')
    for sd in ('l', 'r'):
        q = wall(iu, 48 if sd == 'l' else 132, -0.72)
        S.anchor(f'ureter_{sd}', '요관구멍', f'ureteral_orifice_{sd}', list(q), 'PORT_IN', '소변이 들어오는 곳')
    S.anchor('lumen', '방광 내강', 'lumen', [0, 0, 0], 'LUMEN', '소변이 모이는 곳')
    S.anchor('stretch', '방광벽(신전수용체 위치 표시)', 'detrusor', [R * 0.9 * CM, 0, 0], 'RECEPTOR', '강의 p4: 배뇨근 안의 신전수용체')
    S.anchor('outlet', '속요도구멍', 'internal_orifice', [0, 0, zb], 'PORT_OUT', '배뇨 때 나가는 곳')


# ------------------------------------------------------------------ 자궁·자궁관·난소 (교재 그림 19-10, 19-11)
def uterus_section(S):
    zs = [3.6, 3.3, 2.6, 1.4, 0.0, -1.4, -2.4, -3.0, -3.8, -4.6, -5.2]
    ro = [0.4, 1.7, 2.45, 2.65, 2.35, 1.8, 1.35, 1.2, 1.35, 1.4, 1.1]
    ri = [0.05, 0.05, 1.15, 0.95, 0.55, 0.30, 0.16, 0.20, 0.24, 0.20, 0.12]
    n = 41
    z = lerp_list(zs, n)
    path = [(0, 0, CM * v) for v in z]
    r = [CM * v for v in lerp_list(ro, n)]
    ri = [CM * v for v in lerp_list(ri, n)]
    F = 0.62
    A0, A1 = -15.0, 195.0
    endo = 0.28 * CM

    def layer(name, outer, inner, mt, i0, i1):
        fr = _frames(path)
        nA = 44
        angs = [math.radians(A0 + (A1 - A0) * k / nA) for k in range(nA + 1)]
        verts, faces = [], []
        m = nA + 1
        for i in range(i0, i1 + 1):
            p, a, b = fr[i]
            for R in (outer[i], inner[i]):
                fl = F if R is outer[i] else (0.35 if inner[i] < outer[i] * 0.6 else F)
                for g in angs:
                    verts.append(p + a * math.cos(g) * R + b * math.sin(g) * R * fl)
        rows = i1 - i0 + 1
        for q in range(rows - 1):
            for k in range(m - 1):
                o = q * 2 * m
                o2 = (q + 1) * 2 * m
                faces += [(o + k, o + k + 1, o2 + k + 1, o2 + k), (o + m + k, o2 + m + k, o2 + m + k + 1, o + m + k + 1)]
            for k in (0, m - 1):
                faces.append((q * 2 * m + k, (q + 1) * 2 * m + k, (q + 1) * 2 * m + m + k, q * 2 * m + m + k))
        for q in (0, rows - 1):
            for k in range(m - 1):
                o = q * 2 * m
                faces.append((o + k, o + m + k, o + m + k + 1, o + k + 1))
        return _obj(name, verts, faces, mt)
    peri_in = [x - 0.10 * CM for x in r]
    en_out = [min(max(a + endo, 0.12 * CM), b - 0.25 * CM) for a, b in zip(ri, peri_in)]
    S.add('perimetrium', layer('perimetrium', r, peri_in, 'serosa', 0, 30), 'uterine_layers', '자궁바깥막', en='perimetrium')
    S.add('myometrium', layer('myometrium', peri_in, en_out, 'muscularis', 1, 30), 'uterine_layers', '자궁근육층(자궁근층)', en='myometrium')
    S.add('endometrium', layer('endometrium', en_out, ri, 'endometrium', 3, 25), 'uterine_layers', '자궁속막(자궁내막)', en='endometrium')
    S.add('cervix', layer('cervix', r, ri, 'cervix', 28, 40), 'uterine_regions', '자궁목(자궁경부)', en='cervix')
    S.add('isthmus_of_uterus', lib.torus('isthmus_of_uterus', 1.36 * CM, 0.05 * CM, (0, 0, -2.4 * CM), material='ligament_pale'), 'uterine_regions', '자궁잘록(위치 표시)', en='isthmus of uterus')
    bpy.data.objects['isthmus_of_uterus'].data.transform(Matrix.Diagonal((1, F, 1, 1)))
    for k, ko, en, zz, rr in (('internal_os', '속구멍(내자궁구)', 'internal os of uterus', -2.55, 0.2), ('external_os', '자궁구멍(외자궁구)', 'external os of uterus', -5.2, 0.22)):
        S.add(k, lib.torus(k, rr * CM, 0.07 * CM, (0, 0, zz * CM), material='orifice'), 'uterine_regions', ko, en=en)
    for k, ko, en, zz in (('fundus', '자궁바닥(자궁저부)', 'fundus of uterus', 3.75), ('body', '자궁몸통(자궁체부)', 'body of uterus', 0.8)):
        S.add(k, lib.ico(k, 0.16 * CM, (1.9 * CM if k == 'body' else 0, 1.2 * CM if k == 'body' else 0, zz * CM), 2, 'ligament_pale'), 'uterine_regions', ko + '(위치 표시)', en=en)
    cav = [(x * CM, v * CM) for x, v in ((-1.0, 2.35), (0, 2.2), (1.0, 2.35), (0.55, 0.6), (0.22, -1.6), (0.12, -2.4), (0.18, -3.8), (0.1, -5.1), (-0.1, -5.1), (-0.18, -3.8), (-0.12, -2.4), (-0.22, -1.6), (-0.55, 0.6))]
    S.add('uterine_cavity', plate('uterine_cavity', cav, 0.02 * CM, 0.12 * CM, 'orifice'), 'uterine_space', '자궁안(자궁강)·자궁목관(속 공간 표시)', en='uterine cavity')
    # 질
    vp = [(0, 0, -4.2 * CM), (0, 0.1 * CM, -6 * CM), (0, 0.1 * CM, -8.5 * CM), (0, 0, -11.5 * CM)]
    vp = [tuple(p) for p in lib.smooth_path(vp, 6)]
    S.add('vagina', shell('vagina', vp, [1.75 * CM] * len(vp), 0, -0.28 * CM, 'vagina_wall', A0, A1, wave=lambda i, g: -0.06 * CM * (1 + math.sin(i * 2.6))), 'vagina', '질(질점막주름)', en='vagina')
    S.add('fornix', lib.torus('fornix', 1.42 * CM, 0.12 * CM, (0, 0, -4.3 * CM), material='vagina_wall'), 'vagina', '질천장', en='vaginal fornix')
    # 자궁관·난소·인대·혈관 (양쪽)
    for sx, sd, ko in ((1, 'l', '왼'), (-1, 'r', '오른')):
        tp = lib.smooth_path([(sx * 1.2 * CM, 0, 2.6 * CM), (sx * 2.4 * CM, 0, 3.0 * CM), (sx * 4.2 * CM, 0, 3.7 * CM), (sx * 6.0 * CM, 0.1 * CM, 4.2 * CM), (sx * 7.6 * CM, 0.3 * CM, 3.8 * CM), (sx * 8.3 * CM, 0.3 * CM, 2.6 * CM)], 6)
        m = len(tp)
        rr = [CM * v for v in lerp_list([0.16, 0.18, 0.22, 0.36, 0.46, 0.62], m)]
        for k, kn, en, a, b, mt in ((f'intramural_{sd}', '자궁관 자궁부분', 'uterine part of uterine tube', 0, 6, 'tube_wall'), (f'isthmus_{sd}', '자궁관잘록(협부)', 'isthmus of uterine tube', 6, 13, 'tube_wall'), (f'ampulla_{sd}', '자궁관팽대(팽대부)', 'ampulla of uterine tube', 13, 25, 'tube_wall'), (f'infundibulum_{sd}', '자궁관깔때기', 'infundibulum of uterine tube', 25, m - 1, 'tube_wall')):
            S.add(k, shell(k, tp, rr, 0, -0.1 * CM, mt, 0, 360, a, b, seg=20), 'tubes', ko + kn, en=en)
        fm = []
        e = Vector(tp[-1])
        for q in range(9):
            g = q / 9 * math.tau
            s0 = e + Vector((math.cos(g) * 0.5, math.sin(g) * 0.5, 0)) * CM
            fm.append(lib.tube(f'fim{sd}{q}', [tuple(s0), tuple(s0 + Vector((math.cos(g) * 0.35 - sx * 0.25, math.sin(g) * 0.3, -0.55)) * CM), tuple(s0 + Vector((math.cos(g) * 0.5 - sx * 0.6, math.sin(g) * 0.4, -1.0)) * CM)], 0.13 * CM, radii=[0.13 * CM, 0.1 * CM, 0.03 * CM]))
        S.add(f'fimbriae_{sd}', lib.join(fm, f'fimbriae_{sd}', 'fimbria'), 'tubes', f'{ko}자궁관술', en='fimbriae of uterine tube')
        c = Vector((sx * 5.6 * CM, 0.1 * CM, 1.5 * CM))
        for k, kn, en, f, mt in ((f'ovary_cortex_{sd}', '난소겉질(피질)', 'cortex of ovary', 1.0, 'ovary_cortex'), (f'ovary_medulla_{sd}', '난소속질(수질)', 'medulla of ovary', 0.55, 'ovary_medulla')):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=20, radius=1.0)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -0.02 if f == 1 else -0.06, 0), plane_no=(0, 1, 0), clear_inner=True)
            bmesh.ops.holes_fill(bm, edges=[x for x in bm.edges if x.is_boundary])
            bmesh.ops.scale(bm, vec=(1.6 * CM * f, 0.8 * CM * f, 1.0 * CM * f), verts=bm.verts)
            bmesh.ops.translate(bm, vec=c, verts=bm.verts)
            S.add(k, lib.from_bm(k, bm, mt), 'ovary', ko + kn, en=en)
        if sd == 'r':
            fol = [('primordial', '원시난포', 'primordial ovarian follicle', [(-1.35, 0.25), (-1.2, 0.55), (-0.95, 0.72), (-1.42, -0.1)], 0.06, 'granulosa'), ('primary', '일차난포', 'primary ovarian follicle', [(-0.55, 0.78), (-0.2, 0.84)], 0.10, 'granulosa'), ('secondary', '이차난포', 'secondary ovarian follicle', [(0.2, 0.76)], 0.15, 'granulosa'),
                   ('tertiary', '성숙난포(삼차난포)', 'mature ovarian follicle', [(0.75, 0.45)], 0.33, 'antrum'), ('corpus_luteum', '황체', 'corpus luteum', [(0.85, -0.45)], 0.32, 'corpus_luteum'), ('corpus_albicans', '백체', 'corpus albicans', [(0.0, -0.8)], 0.16, 'ligament_pale')]
            for k, kn, en, ps, rad, mt in fol:
                sp = [lib.ico(f'{k}{q}', rad * CM, (c.x + x * CM, c.y - 0.03 * CM, c.z + zz * CM), 2) for q, (x, zz) in enumerate(ps)]
                S.add(k, lib.join(sp, k, mt), 'ovary', kn, en=en)
            S.add('oocyte', lib.ico('oocyte', 0.07 * CM, (c.x + 0.6 * CM, c.y - 0.30 * CM, c.z + 0.55 * CM), 2, 'oocyte'), 'ovary', '난모세포(성숙난포 안)', en='oocyte')
        lig = [(f'ovarian_ligament_{sd}', '난소인대', 'ovarian ligament', [(sx * 2.2, 0.1, 2.0), (sx * 4.1, 0.1, 1.5)], 0.14), (f'suspensory_{sd}', '난소걸이인대', 'suspensory ligament of ovary', [(sx * 7.1, 0.2, 1.6), (sx * 8.6, 0.6, 2.6), (sx * 9.6, 1.0, 4.4)], 0.16), (f'round_ligament_{sd}', '자궁원인대', 'round ligament of uterus', [(sx * 2.2, -0.6, 2.2), (sx * 5.0, -1.4, 0.8), (sx * 8.0, -2.0, -0.6)], 0.15)]
        for k, kn, en, ps, rad in lig:
            S.add(k, lib.tube(k, lib.smooth_path([tuple(CM * v for v in p) for p in ps], 5), rad * CM, 'ligament_pale'), 'ligaments', ko + kn, en=en)
        br = [(sx * x * CM, v * CM) for x, v in ((2.3, 2.3), (4.2, 3.4), (6.0, 3.8), (8.8, 3.0), (8.6, 0.4), (6.8, -1.8), (3.6, -3.0), (1.5, -2.9), (2.0, -0.6))]
        S.add(f'broad_ligament_{sd}', plate(f'broad_ligament_{sd}', br, 0.55 * CM, 0.62 * CM, 'broad_ligament'), 'broad', f'{ko}자궁넓은인대', en='broad ligament of uterus')
        for k, kn, en, mt, dy, ps in ((f'uterine_artery_{sd}', '자궁동맥', 'uterine artery', 'artery_wall', 0.9, [(8.0, -2.6), (5.0, -2.4), (2.6, -2.9), (2.3, -1.2), (2.9, 0.8), (2.8, 2.2)]), (f'uterine_vein_{sd}', '자궁정맥', 'uterine vein', 'vein_wall', 1.15, [(8.1, -3.0), (5.0, -2.9), (2.9, -3.2), (2.6, -1.2), (3.1, 0.8), (3.0, 2.2)]),
                                      (f'ovarian_artery_{sd}', '난소동맥', 'ovarian artery', 'artery_wall', 0.7, [(9.4, 5.2), (8.4, 3.0), (7.0, 2.0), (6.0, 2.2)]), (f'ovarian_vein_{sd}', '난소정맥', 'ovarian vein', 'vein_wall', 0.9, [(9.7, 5.2), (8.7, 2.8), (7.1, 1.7), (6.0, 1.9)])):
            S.add(k, lib.tube(k, lib.smooth_path([(sx * x * CM, dy * CM, v * CM) for x, v in ps], 6), 0.14 * CM, mt), 'uterine_vessels', ko + kn, en=en)
        if sd == 'r':
            S.anchor('ovulation', '배란 지점(성숙난포)', 'tertiary', [c.x + 0.75 * CM, c.y - 0.35 * CM, c.z + 0.7 * CM], 'RELEASE', '')
            S.anchor('fimbriae', '자궁관술', f'fimbriae_{sd}', list(e), 'CAPTURE', '')
            k = tp[20]
            S.anchor('ampulla', '자궁관팽대(수정 위치 표시)', f'ampulla_{sd}', list(k), 'FERTILIZATION', '')
            S.anchor('intramural', '자궁관 자궁부분', f'intramural_{sd}', list(tp[2]), 'PASSAGE', '')
    S.anchor('implantation', '자궁속막(착상 위치 표시)', 'endometrium', [0, 0.3 * CM, 1.8 * CM], 'IMPLANTATION', '')


def female_sagittal(S):
    """여성 골반 시상단면(교재 그림 19-8a의 배치). 바깥생식기관과 방광·곧창자 위치 관계를 보여 주는 판 모형."""
    K = CM * 24.0 / 1000
    P = lambda pts: [((x - 660) * K, (420 - y) * K) for x, y in pts]

    def sm(pts, n=4):
        q = [(x, 0, y) for x, y in P(pts)]
        q = [q[-1]] + q + [q[0], q[1]]
        return [(p[0], p[2]) for p in lib.smooth_path(q, n)[n:-n - 1]]
    items = [('pelvic_fat', '골반 지방·결합조직', 'pelvic connective tissue', 'sag_body', 'pelvis_fat', [(330, 270), (370, 380), (400, 470), (440, 560), (520, 600), (640, 640), (720, 640), (830, 600), (930, 560), (960, 470), (960, 300), (900, 180), (840, 240), (800, 270), (560, 330), (440, 400), (380, 300)], 900, 1400),
             ('pubic_symphysis', '두덩결합', 'pubic symphysis', 'sag_body', 'cartilage_matrix', [(428, 455), (455, 440), (500, 465), (530, 500), (532, 528), (505, 530), (465, 515), (432, 485)], 100, 900),
             ('bladder_wall', '방광벽(배뇨근)', 'wall of urinary bladder', 'sag_urinary', 'detrusor', [(470, 415), (500, 392), (560, 385), (640, 392), (690, 408), (690, 440), (650, 470), (615, 480), (600, 500), (582, 470), (520, 455), (478, 440)], 0, 900),
             ('bladder_lumen', '방광 내강', 'lumen of urinary bladder', 'sag_urinary', 'orifice', [(500, 422), (530, 408), (600, 415), (660, 425), (650, 440), (620, 450), (600, 468), (588, 448), (530, 440)], -120, 100),
             ('urethra', '요도', 'female urethra', 'sag_urinary', 'urethra', [(590, 480), (612, 480), (570, 570), (548, 574)], -60, 700),
             ('uterus_myometrium', '자궁(근육층)', 'uterus', 'sag_genital', 'muscularis', [(552, 330), (560, 300), (600, 278), (660, 285), (720, 325), (752, 375), (752, 420), (730, 440), (700, 430), (640, 385), (580, 365), (556, 350)], 0, 900),
             ('uterine_cavity', '자궁안(속막)', 'uterine cavity', 'sag_genital', 'endometrium', [(604, 322), (640, 325), (690, 360), (735, 405), (722, 412), (670, 375), (615, 338)], -120, 100),
             ('cervix', '자궁목', 'cervix', 'sag_genital', 'cervix', [(720, 392), (756, 385), (765, 420), (748, 448), (722, 440), (712, 420)], -80, 820),
             ('fornix', '질천장', 'vaginal fornix', 'sag_genital', 'orifice', [(752, 372), (768, 378), (770, 412), (760, 420), (756, 390)], -140, 60),
             ('vagina', '질', 'vagina', 'sag_genital', 'vagina_wall', [(712, 432), (760, 428), (700, 480), (640, 520), (600, 566), (576, 572), (604, 520), (660, 470)], -40, 700),
             ('rectum', '곧창자·구불잘록창자', 'rectum', 'sag_digestive', 'mucosa', [(800, 290), (820, 272), (860, 300), (872, 360), (870, 420), (850, 480), (800, 520), (740, 540), (712, 592), (690, 590), (676, 530), (690, 490), (760, 470), (800, 430), (810, 360)], 0, 900),
             ('rectal_lumen', '곧창자 내강', 'lumen of rectum', 'sag_digestive', 'orifice', [(818, 300), (838, 320), (850, 380), (842, 440), (800, 490), (730, 520), (702, 580), (696, 560), (704, 515), (770, 480), (815, 430), (824, 360)], -120, 100),
             ('anus', '항문', 'anus', 'sag_digestive', 'sphincter_skeletal', [(676, 590), (725, 592), (722, 612), (680, 612)], -100, 600),
             ('ovary', '난소', 'ovary', 'sag_genital', 'ovary_surface', [(582, 235), (600, 198), (628, 205), (638, 240), (622, 275), (594, 272)], -200, 500),
             ('uterine_tube', '자궁관', 'uterine tube', 'sag_genital', 'tube_wall', [(562, 330), (548, 290), (562, 230), (580, 180), (612, 168), (634, 182), (640, 206), (626, 200), (606, 184), (588, 196), (572, 244), (562, 290), (574, 320)], -300, 100),
             ('labium_minus', '소음순', 'labium minus', 'sag_external', 'cervix', [(520, 590), (560, 582), (610, 590), (600, 612), (540, 614)], -400, 300),
             ('labium_majus', '대음순', 'labium majus', 'sag_external', 'skin_pale', [(470, 580), (500, 590), (540, 618), (610, 620), (680, 640), (640, 672), (560, 668), (496, 640)], -300, 600),
             ('clitoris', '음핵', 'clitoris', 'sag_external', 'orifice', [(474, 560), (492, 556), (500, 576), (484, 588)], -420, 200),
             ('vestibular_gland', '큰질어귀샘', 'greater vestibular gland', 'sag_external', 'gland', [(600, 560), (616, 558), (620, 572), (604, 574)], -300, 100)]
    for k, ko, en, lay, mt, pts, y0, y1 in items:
        S.add(k, plate(k, sm(pts), y0 * K * 0.06, y1 * K * 0.06, mt), lay, ko, en=en)


# ------------------------------------------------------------------ 코르티기관(나선기관) — 강의 감각계통 p30–32, 건강사정 p23
def organ_of_corti(S):
    U = 1.0                       # µm
    L = 320.0                     # 길이(달팽이를 따라)
    N = 16
    xs = [-L / 2 + L * (i + 0.5) / N for i in range(N)]

    def ext(name, pts, mt, x0=-L / 2, x1=L / 2):
        bm = bmesh.new()
        vs = [bm.verts.new((x0, y, z)) for y, z in pts]
        f = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        for v in [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]:
            v.co.x = x1
        bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        me.materials.append(lib.mat(mt))
        return lib.link(o)

    def arc(cy, cz, r, a0, a1, n=20):
        return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    # y: 안쪽(축, −) → 바깥쪽(+). z 위 = 안뜰계단 쪽
    S.add('basilar_membrane', ext('basilar_membrane', [(-110, -4), (190, -4), (190, 3), (-110, 3)], 'basilar'), 'corti_membranes', '바닥막(기저막)', en='basilar membrane')
    S.add('spiral_lamina', ext('spiral_lamina', [(-300, -30), (-110, -8), (-110, 6), (-150, 40), (-300, 46)], 'bone_lamina'), 'corti_bone', '뼈나선판', en='osseous spiral lamina')
    S.add('spiral_limbus', ext('spiral_limbus', [(-200, 44), (-150, 40), (-112, 8), (-92, 10), (-96, 40), (-110, 74), (-190, 92)], 'ligament_pale'), 'corti_support', '나선가장자리', en='spiral limbus')
    S.add('spiral_ligament', ext('spiral_ligament', [(190, -60), (250, -70), (290, 60), (270, 200), (230, 190), (214, 90), (190, 4)], 'ligament_pale'), 'corti_bone', '나선인대', en='spiral ligament')
    S.add('stria_vascularis', ext('stria_vascularis', [(214, 60), (226, 60), (242, 186), (230, 190)], 'stria'), 'corti_support', '혈관줄', en='stria vascularis')
    S.add('tectorial_membrane', ext('tectorial_membrane', [(-190, 94), (-110, 78), (-20, 74), (70, 78), (92, 88), (84, 98), (20, 104), (-80, 106), (-180, 104)], 'tectorial'), 'corti_membranes', '덮개막', en='tectorial membrane')
    S.add('reissner', ext('reissner', [(-186, 92), (-180, 96), (246, 250), (242, 256)], 'reissner'), 'corti_membranes', '안뜰막(라이스너막)', en='vestibular membrane')
    S.add('reticular_lamina', ext('reticular_lamina', [(-52, 58), (86, 62), (86, 65), (-52, 61)], 'pillar'), 'corti_support', '그물막', en='reticular membrane')
    S.add('cochlear_duct', ext('cochlear_duct', [(-100, 106), (60, 100), (190, 60), (224, 70), (238, 186), (150, 210)], 'endolymph'), 'corti_spaces', '달팽이관(속림프 공간)', en='cochlear duct')
    S.add('scala_vestibuli', ext('scala_vestibuli', [(-290, 60), (-200, 96), (-60, 150), (236, 256)] + arc(-20, 160, 300, 30, 160, 14), 'scala'), 'corti_spaces', '안뜰계단(바깥림프)', en='scala vestibuli')
    S.add('scala_tympani', ext('scala_tympani', [(-290, -34), (-110, -12), (186, -8), (246, -74)] + arc(-20, -60, 270, -20, -160, 14), 'scala'), 'corti_spaces', '고실계단(바깥림프)', en='scala tympani')
    ihc, ohc = [], [[], [], []]
    ist, ost = [], [[], [], []]
    ip, op, dt, hn, ipc = [], [], [], [], []
    for i, x in enumerate(xs):
        ihc.append(lib.capsule(f'ih{i}', 8, 46, (x, -46, 34), (0, -0.35, 1), seg=12))
        for k in range(5):
            ist.append(lib.cylinder(f'is{i}{k}', 0.9, 9, (x - 5 + k * 2.5, -54, 64), seg=6))
        for row in range(3):
            y = 26 + row * 22
            xo = x + (L / N / 3) * (row - 1)
            ohc[row].append(lib.capsule(f'oh{i}{row}', 5.2, 34, (xo, y, 43 + row), (0, 0.18, 1), seg=10))
            for k in range(7):      # V자 고정섬모
                d = abs(k - 3)
                ost[row].append(lib.cylinder(f'os{i}{row}{k}', 0.8, 8, (xo - 4.5 + k * 1.5, y + 2 - d * 1.6 + 3, 67 + row), seg=6))
            dt.append(lib.capsule(f'dt{i}{row}', 5.5, 30, (xo, y - 1, 14), (0, 0.1, 1), seg=8))
        ip.append(lib.tube(f'ip{i}', [(x, -26, 3), (x, -16, 30), (x, -6, 58)], 3.4, radii=[5, 3, 5]))
        op.append(lib.tube(f'op{i}', [(x + 5, 16, 3), (x + 5, 8, 30), (x + 5, -2, 58)], 3.2, radii=[5, 2.8, 4.5]))
        hn.append(lib.capsule(f'hn{i}', 10, 56, (x, 108, 30), (0, 0.15, 1), seg=10))
        hn.append(lib.capsule(f'cl{i}', 8, 30, (x, 136, 17), (0, 0.1, 1), seg=10))
        ipc.append(lib.capsule(f'iph{i}', 7, 40, (x, -66, 24), (0, -0.4, 1), seg=8))
    S.add('inner_hair_cells', lib.join(ihc, 'inner_hair_cells', 'hair_inner'), 'corti_hair', '속털세포(내유모세포, 한 줄)', en='inner hair cell')
    S.add('inner_stereocilia', lib.join(ist, 'inner_stereocilia', 'stereocilia'), 'corti_cilia', '속털세포 고정섬모(부동섬모)', en='stereocilium')
    for row in range(3):
        S.add(f'outer_hair_cells_{row + 1}', lib.join(ohc[row], f'outer_hair_cells_{row + 1}', 'hair_outer'), 'corti_hair', f'바깥털세포(외유모세포) {row + 1}줄', en='outer hair cell')
        S.add(f'outer_stereocilia_{row + 1}', lib.join(ost[row], f'outer_stereocilia_{row + 1}', 'stereocilia'), 'corti_cilia', f'바깥털세포 고정섬모 {row + 1}줄(V자)', en='stereocilium')
    S.add('inner_pillars', lib.join(ip, 'inner_pillars', 'pillar'), 'corti_support', '속기둥세포', en='inner pillar cell')
    S.add('outer_pillars', lib.join(op, 'outer_pillars', 'pillar'), 'corti_support', '바깥기둥세포', en='outer pillar cell')
    S.add('tunnel_of_corti', ext('tunnel_of_corti', [(-20, 5), (12, 5), (2, 34), (-4, 50), (-11, 34)], 'scala'), 'corti_spaces', '코르티터널(굴)', en='tunnel of Corti')
    S.add('deiters_cells', lib.join(dt, 'deiters_cells', 'deiters'), 'corti_support', '바깥지지세포(바깥손가락세포)', en='outer phalangeal cell')
    S.add('inner_phalangeal', lib.join(ipc, 'inner_phalangeal', 'deiters'), 'corti_support', '속지지세포(속손가락세포)', en='inner phalangeal cell')
    S.add('hensen_cells', lib.join(hn, 'hensen_cells', 'hensen'), 'corti_support', '가장자리 지지세포', en='Hensen cell')
    nf, ef, sg = [], [], []
    for i, x in enumerate(xs):
        nf.append(lib.tube(f'nf{i}', lib.smooth_path([(x, -42, 12), (x, -70, 6), (x, -130, 4), (x, -210, 10), (x, -300, 4)], 4), 1.6, 'axon'))
        ef.append(lib.tube(f'ef{i}', lib.smooth_path([(x, 70, 24), (x, 30, 10), (x, 0, 14), (x, -60, 2), (x, -140, 0), (x, -300, -8)], 4), 1.0, 'axon'))
    for i in range(40):
        rng = S.rng
        sg.append(lib.ico(f'sg{i}', 9, (rng.uniform(-L / 2, L / 2), rng.uniform(-420, -320), rng.uniform(-30, 30)), 2))
    S.add('nerve_fibers', lib.join(nf, 'nerve_fibers', 'axon'), 'corti_nerve', '달팽이신경 섬유(속털세포)', en='cochlear nerve fiber')
    S.add('outer_nerve_fibers', lib.join(ef, 'outer_nerve_fibers', 'axon'), 'corti_nerve', '신경섬유(바깥털세포)', en='cochlear nerve fiber')
    S.add('spiral_ganglion', lib.join(sg, 'spiral_ganglion', 'neuron'), 'corti_nerve', '나선신경절 세포체', en='spiral ganglion')
    S.anchor('vibration', '바닥막 진동', 'basilar_membrane', [0, 40, 0], 'VIBRATION', '소리 → 바닥막 흔들림')
    S.anchor('bend', '고정섬모 굽음', 'inner_stereocilia', [0, -54, 66], 'MECHANICAL', '털세포 구부러짐')
    S.anchor('synapse', '속털세포–신경 연접', 'nerve_fibers', [0, -44, 12], 'SYNAPSE', '신경신호로 바뀜')
    S.anchor('nerve', '달팽이신경', 'spiral_ganglion', [0, -370, 0], 'NERVE', '뇌로 전달')


# ------------------------------------------------------------------ 성장판 (교재 근거 없음: 일반 조직학 구성)
def growth_plate(S):
    W, D = 520.0, 180.0
    rng = S.rng

    def box(name, z0, z1, mt, x0=-W / 2, x1=W / 2):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=(x1 - x0, D, z1 - z0), verts=bm.verts)
        bmesh.ops.translate(bm, vec=((x0 + x1) / 2, 0, (z0 + z1) / 2), verts=bm.verts)
        return lib.from_bm(name, bm, mt, smooth=False)
    zones = [('resting', '휴지 영역(저장대)', 'resting zone', 250, 330, 'cart_rest'), ('proliferative', '증식 영역', 'proliferative zone', 90, 250, 'cart_prolif'), ('hypertrophic', '비대 영역', 'hypertrophic zone', -60, 90, 'cart_hyper'), ('calcification', '석회화 영역', 'zone of provisional calcification', -110, -60, 'cart_calc')]
    for k, ko, en, z0, z1, mt in zones:
        S.add(k, box(k + '_matrix', z0, z1, mt), 'gp_zones', ko + ' 바탕질', en=en)
    # 골단(뼈끝)·골간단(뼈몸통끝) 뼈잔기둥
    ep, mt_ = [], []
    for i in range(16):
        x = -W / 2 + W * (i + 0.5) / 16
        ep.append(lib.tube(f'ep{i}', [(x, rng.uniform(-60, 60), 336), (x + rng.uniform(-30, 30), rng.uniform(-60, 60), 400), (x + rng.uniform(-40, 40), rng.uniform(-70, 70), 480)], 15))
    S.add('epiphysis', lib.join(ep + [box('ep_plate', 330, 344, 'bone_new')], 'epiphysis', 'bone_new'), 'gp_bone', '골단(뼈끝) 해면뼈', en='epiphysis')
    for i in range(13):
        x = -W / 2 + W * (i + 0.5) / 13
        mt_.append(lib.tube(f'mt{i}', [(x, rng.uniform(-40, 40), -108), (x + rng.uniform(-12, 12), rng.uniform(-50, 50), -230), (x + rng.uniform(-30, 30), rng.uniform(-60, 60), -400)], 13, radii=[10, 13, 17]))
    S.add('metaphysis', lib.join(mt_, 'metaphysis', 'bone_new'), 'gp_bone', '골간단(뼈몸통끝) — 일차해면뼈', en='metaphysis')
    S.add('ossification', box('ossification_matrix', -220, -110, 'cart_calc').__class__ and bpy.data.objects['ossification_matrix'], 'gp_zones', '골화 영역(바탕)', en='zone of ossification')
    # 연골세포: 영역마다 모양·배열이 달라진다
    rest, pro, hyp, dead = [], [], [], []
    for i in range(46):
        rest.append(lib.ico(f'r{i}', rng.uniform(7, 9.5), (rng.uniform(-W / 2 + 12, W / 2 - 12), rng.choice([-D / 2 + 6, rng.uniform(-60, 60)]), rng.uniform(260, 322)), 1))
    cols = 15
    for c in range(cols):
        for dpt, y in enumerate((-D / 2 + 8, -20, 45)):
            x = -W / 2 + W * (c + 0.5) / cols + (dpt * 6 - 6)
            for k in range(9):
                pro.append(lib.ico(f'p{c}{dpt}{k}', 12, (x, y, 100 + k * 16.5), 1, scale=(1, 1, 0.36)))
            for k in range(5):
                q = 1 + (4 - k) * 0.20
                hyp.append(lib.ico(f'h{c}{dpt}{k}', 9.2 * q, (x, y, -42 + k * 28), 1))
            dead.append(lib.ico(f'd{c}{dpt}', 14, (x, y, -86), 1, scale=(1, 1, 0.9)))
    S.add('chondro_resting', lib.join(rest, 'chondro_resting', 'chondro_rest'), 'gp_cells', '연골세포(휴지) — 흩어진 작은 세포', en='chondrocyte')
    S.add('chondro_proliferative', lib.join(pro, 'chondro_proliferative', 'chondro_prolif'), 'gp_cells', '연골세포(증식) — 납작한 세포가 기둥으로 쌓임', en='chondrocyte')
    S.add('chondro_hypertrophic', lib.join(hyp, 'chondro_hypertrophic', 'chondro_hyper'), 'gp_cells', '연골세포(비대) — 아래로 갈수록 커짐', en='hypertrophic chondrocyte')
    S.add('chondro_calcified', lib.join(dead, 'chondro_calcified', 'chondro_dead'), 'gp_cells', '석회화 영역의 연골세포(퇴화)', en='chondrocyte')
    ves, ob, oc = [], [], []
    for c in range(8):
        x = -W / 2 + W * (c + 0.5) / 8
        y = -D / 2 + 14
        ves.append(lib.tube(f'v{c}', lib.smooth_path([(x - 14, y, -400), (x - 12, y, -230), (x - 6, y, -128), (x + 6, y, -128), (x + 12, y, -230), (x + 14, y, -400)], 5), 6.0, 'artery_wall'))
        for k in range(6):
            ob.append(lib.ico(f'ob{c}{k}', 7.5, (x + 26 + rng.uniform(-4, 4), y + rng.uniform(0, 30), -150 - k * 34), 1, scale=(1, 1, 0.8)))
        oc.append(lib.ico(f'oc{c}', 15, (x - 28, y + 10, -190 - (c % 3) * 60), 1, scale=(1.2, 0.9, 0.8)))
    S.add('vascular_invasion', lib.join(ves, 'vascular_invasion', 'artery_wall'), 'gp_vessels', '혈관 침입 영역(혈관고리)', en='blood vessel')
    S.add('osteoblasts', lib.join(ob, 'osteoblasts', 'osteoblast'), 'gp_bonecells', '뼈모세포(조골세포)', en='osteoblast')
    S.add('osteoclasts', lib.join(oc, 'osteoclasts', 'osteoclast'), 'gp_bonecells', '뼈파괴세포(파골세포)', en='osteoclast')
    # 성인: 닫힌 성장판(뼈끝선) — 기본 숨김, 옆에 따로
    ox = W + 120
    ad = []
    for i in range(16):
        x = ox - W / 2 + W * (i + 0.5) / 16
        ad.append(lib.tube(f'ad{i}', [(x, rng.uniform(-60, 60), -400), (x + rng.uniform(-25, 25), rng.uniform(-60, 60), 0), (x + rng.uniform(-25, 25), rng.uniform(-60, 60), 480)], 15))
    S.add('adult_bone', lib.join(ad, 'adult_bone', 'bone_new'), 'gp_adult', '성인 뼈(성장판 없음)', en='adult long bone end')
    S.add('epiphyseal_line', box('epiphyseal_line', 100, 116, 'hra_bone', ox - W / 2, ox + W / 2), 'gp_adult', '뼈끝선(닫힌 성장판)', en='epiphyseal line')
    for k, ko, zz, kind in (('rest', '① 휴지', 290, 'STAGE'), ('prolif', '② 증식', 170, 'STAGE'), ('hyper', '③ 비대', 10, 'STAGE'), ('calc', '④ 석회화', -85, 'STAGE'), ('oss', '⑤ 골화·혈관 침입', -150, 'STAGE')):
        node = {'rest': 'chondro_resting', 'prolif': 'chondro_proliferative', 'hyper': 'chondro_hypertrophic', 'calc': 'chondro_calcified', 'oss': 'vascular_invasion'}[k]
        S.anchor(k, ko, node, [0, -D / 2, zz], kind, '연골내 골화 단계')
