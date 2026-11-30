# STEP 05-F 콩팥 단면(장기 부분, 교육용 개념 모델). 근거: 비뇨계통 강의 p2 그림(콩팥 세로 단면 라벨) — 그림을 직접 보고 구성 요소와 배치를 옮겼다.
# 실제 환자 영상·측정에서 만든 것이 아니며 피라밋 수(7)와 크기는 그림의 배치다. 전신 Atlas의 콩팥 표면 모델(BodyParts3D)과 별도 장면이다.
import math

import bmesh
import bpy
from mathutils import Vector

import lib

PX = 110000.0 / 1300.0            # 그림 세로 1300 px = 약 110 mm(µm 단위, 표시용)


def P(x, y, d=0.0):
    """그림 좌표(px) → (X 오른쪽, Y 깊이(앞 −), Z 위) µm."""
    return Vector(((x - 690) * PX, d, (735 - y) * PX))


def _plate(name, pts, y_front, y_back, bevel=0.0, smooth=False):
    bm = bmesh.new()
    vs = [bm.verts.new((p.x, y_front, p.z)) for p in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y = y_back
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    lib.link(o)
    return o


def _smooth(poly, n=5, closed=True):
    pts = [P(*p) for p in poly]
    if closed:
        pts = [pts[-1]] + pts + [pts[0], pts[1]]
        out = lib.smooth_path([tuple(p) for p in pts], n)
        return [Vector(p) for p in out[n:-n - 1]]
    return [Vector(p) for p in lib.smooth_path([tuple(p) for p in pts], n)]


OUTER = [(600, 85), (760, 108), (895, 200), (975, 340), (1018, 520), (1028, 700), (1008, 900), (945, 1090), (840, 1250), (710, 1355), (600, 1385), (480, 1345), (400, 1240), (370, 1110), (392, 995), (470, 930)]
SINUS = [(560, 945), (580, 1030), (640, 1085), (700, 1050), (740, 985), (752, 900), (742, 790), (748, 690), (740, 590), (706, 480), (655, 415), (600, 410), (560, 460), (570, 540), (560, 600)]
UPPER = [(480, 625), (395, 580), (345, 490), (325, 400), (345, 290), (410, 180), (500, 110)]
PYR = [((548, 468), (425, 335), 118), ((655, 402), (718, 178), 100), ((762, 560), (905, 455), 125), ((760, 700), (965, 770), 108), ((762, 945), (935, 1050), 105), ((668, 1078), (748, 1285), 105), ((592, 1045), (470, 1190), 118)]


def kidney_section(S):
    """콩팥 세로 단면: 피막·겉질·속질(피라밋 7)·콩팥기둥·콩팥유두·작은술잔·큰술잔·콩팥깔때기·요관·콩팥동맥/정맥·엽사이혈관·콩팥굴 지방."""
    outline = _smooth(OUTER + SINUS + UPPER)
    cortex = _plate('renal_cortex', outline, -2500, 9000)
    cortex.data.materials.append(lib.mat('renal_cortex'))
    S.add('renal_cortex', cortex, 'renal_cortex_layer', '콩팥겉질(피질) — 피라밋 사이로 들어간 부분이 콩팥기둥', 'cortex of kidney')
    # 뒤쪽 절반 겉면(피막): 바깥 윤곽을 깊이 방향으로 줄여 쌓는다
    body = [P(*p) for p in OUTER + [(470, 900), (440, 780), (450, 660)] + UPPER]
    body = [Vector(p) for p in lib.smooth_path([tuple(p) for p in [body[-1]] + body + [body[0], body[1]]], 4)[4:-5]]
    cx = sum(p.x for p in body) / len(body)
    cz = sum(p.z for p in body) / len(body)
    bm = bmesh.new()
    rings = []
    N = 12
    D = 26000
    for k in range(N + 1):
        a = k / N * math.pi / 2
        s = math.cos(a)
        rings.append([bm.verts.new((cx + (p.x - cx) * (0.02 + 0.98 * s) * 1.012, 1500 + D * math.sin(a), cz + (p.z - cz) * (0.02 + 0.98 * s) * 1.012)) for p in body])
    n = len(body)
    for k in range(N):
        for i in range(n):
            bm.faces.new((rings[k][i], rings[k][(i + 1) % n], rings[k + 1][(i + 1) % n], rings[k + 1][i]))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('renal_capsule')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    cap = bpy.data.objects.new('renal_capsule', me)
    lib.link(cap)
    cap.data.materials.append(lib.mat('renal_capsule'))
    S.add('renal_capsule', cap, 'renal_capsule_layer', '섬유피막과 뒤쪽 겉면(자르지 않은 쪽)', 'renal capsule')
    for i, (tip, base, hw) in enumerate(PYR):
        t, b = Vector((*tip, 0)), Vector((*base, 0))
        b = t.lerp(b, 0.82)                          # 부챗살이 겉질 안에 남도록 피라밋을 조금 줄인다(배치는 그림)
        d = (b - t).normalized()
        q = Vector((-d.y, d.x, 0))
        pts = []
        for k in range(9):                          # 바닥(겉질 쪽) 둥근 가장자리
            u = -1 + k / 4
            pts.append(b + q * hw * u + d * (26 * (1 - u * u)))
        pts += [b.lerp(t, 0.45) + q * hw * 0.74, t + q * 24, t - d * 10, t - q * 24, b.lerp(t, 0.45) - q * hw * 0.74]
        poly = [P(p.x, p.y) for p in pts]
        o = _plate(f'renal_pyramid_{i + 1}', poly, -3600, 4000)
        o.data.materials.append(lib.mat('renal_medulla'))
        S.add(f'pyramid_{i + 1}', o, 'renal_medulla_layer', f'콩팥피라밋 {i + 1}(속질) — 끝이 콩팥유두', 'renal pyramid')
        # 속질부챗살: 피라밋 바닥에서 겉질로 뻗는 줄
        rays = []
        for k in range(9):
            u = -0.9 + k * 0.225
            a = b + q * hw * u + d * (26 * (1 - u * u))
            e = a + (d + q * u * 0.25) * 24
            rays.append(lib.tube(f'ray{i}_{k}', [tuple(P(a.x, a.y, -2600)), tuple(P(e.x, e.y, -2600))], 420, radii=[420, 90]))
        S.add(f'medullary_rays_{i + 1}', lib.join(rays, f'medullary_rays_{i + 1}', 'renal_ray'), 'renal_cortex_layer', '속질부챗살', 'medullary ray')
        # 줄무늬(곧은 세관 방향, 표시)
        stri = []
        for k in range(13):
            u = -0.86 + k * 0.1433
            a = b + q * hw * u * 0.95 + d * (18 * (1 - u * u))
            e = t + q * 20 * u
            stri.append(lib.tube(f'st{i}_{k}', [tuple(P(a.x, a.y, -3650)), tuple(P(e.x, e.y, -3650))], 260))
        S.add(f'striations_{i + 1}', lib.join(stri, f'pyramid_striation_{i + 1}', 'renal_stripe'), 'renal_medulla_layer', '피라밋 줄무늬(곧은 세관·집합관 방향, 표시)', 'renal medulla')
        # 작은술잔: 유두를 감싸는 컵
        c1 = t - d * 34
        cup = lib.tube(f'minor_calyx_{i + 1}', [tuple(P((t + d * 14).x, (t + d * 14).y, -300)), tuple(P(t.x, t.y, -300)), tuple(P(c1.x, c1.y, -300))], 2600, radii=[3600, 3100, 1900], cap=False, res=16)
        S.add(f'minor_calyx_{i + 1}', lib.join([cup], f'minor_calyx_{i + 1}', 'renal_pelvis'), 'renal_collecting', f'작은술잔(소신배) {i + 1}', 'minor calyx')
        # 엽사이동맥(피라밋 옆 기둥을 지나감)
        e1, e2 = t + q * (hw * 0.42 + 26), b + q * (hw + 12)
        S.add(f'interlobar_{i + 1}', lib.tube(f'interlobar_artery_{i + 1}', [tuple(P(e1.x, e1.y, -2800)), tuple(P(((e1 + e2) / 2).x, ((e1 + e2) / 2).y, -2900)), tuple(P(e2.x, e2.y, -2800))], 620, 'artery_wall', radii=[760, 620, 380]), 'vessels', '엽사이혈관(콩팥기둥)', 'interlobar artery')
    # 큰술잔 → 깔때기 → 요관
    T = lambda nm, pts, r: lib.tube(nm, lib.smooth_path([tuple(P(*p)) for p in pts], 6), r[0], radii=[r[0] + (r[1] - r[0]) * k / ((len(pts) - 1) * 6) for k in range((len(pts) - 1) * 6 + 1)], res=16)   # noqa: E731
    major = [T('mj1', [(560, 480, -300), (590, 560, -300), (610, 640, -300)], (1900, 3600)), T('mj1b', [(642, 438, -300), (625, 530, -300), (612, 640, -300)], (1900, 3600)),
             T('mj2', [(728, 575, -300), (690, 640, -300), (620, 690, -300)], (2000, 3600)), T('mj2b', [(722, 690, -300), (690, 690, -300), (620, 700, -300)], (2000, 3400)),
             T('mj3', [(728, 930, -300), (670, 890, -300), (560, 830, -300)], (2000, 4200)), T('mj3b', [(655, 1045, -300), (635, 960, -300), (570, 850, -300)], (1900, 3800)), T('mj3c', [(608, 1015, -300), (625, 950, -300), (580, 860, -300)], (1700, 3400))]
    S.add('major_calyces', lib.join(major, 'major_calyces', 'renal_pelvis'), 'renal_collecting', '큰술잔(대신배)', 'major calyx')
    pel = T('pelvis', [(640, 660, -300), (560, 740, -300), (470, 800, -300), (390, 850, -300), (330, 960, -300)], (6600, 3200))
    S.add('renal_pelvis', lib.join([pel], 'renal_pelvis', 'renal_pelvis'), 'renal_collecting', '콩팥깔때기(신우)', 'renal pelvis')
    ure = T('ureter', [(345, 930, -300), (318, 1040, -300), (305, 1150, -300), (303, 1255, -300)], (3000, 2000))
    S.add('ureter', lib.join([ure], 'ureter', 'renal_pelvis'), 'renal_collecting', '요관', 'ureter')
    S.add('renal_artery', lib.tube('renal_artery', lib.smooth_path([tuple(P(*p)) for p in ((150, 745, 4500), (300, 715, 4500), (430, 690, 4200), (540, 640, 3500))], 6), 4200, 'artery_wall', res=16), 'vessels', '콩팥동맥', 'renal artery')
    S.add('renal_vein', lib.tube('renal_vein', lib.smooth_path([tuple(P(*p)) for p in ((85, 750, 9500), (260, 735, 9500), (420, 720, 8500), (540, 700, 7000))], 6), 5200, 'vein_wall', res=16), 'vessels', '콩팥정맥', 'renal vein')
    rng = S.rng
    fat = [lib.ico(f'fat{k}', rng.uniform(1300, 2300), tuple(P(x + rng.uniform(-26, 26), y + rng.uniform(-40, 40), rng.uniform(200, 5200))), 2) for x, y in ((690, 540), (650, 760), (700, 800), (665, 985), (600, 900), (705, 860), (560, 700)) for k in range(7)]
    S.add('sinus_fat', lib.join(fat, 'renal_sinus_fat', 'adipose'), 'renal_sinus', '콩팥굴 지방', 'renal sinus fat')
    S.anchor('papilla', '콩팥유두(소변이 작은술잔으로)', 'renal_pyramid_4', tuple(P(760, 700, -3000)), 'flow')
    S.anchor('pelvis', '콩팥깔때기', 'renal_pelvis', tuple(P(500, 780, -300)), 'flow')
    S.anchor('hilum', '콩팥문', 'renal_artery', tuple(P(430, 690, 4200)), 'label')
