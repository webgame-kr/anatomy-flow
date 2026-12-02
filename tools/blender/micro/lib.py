# STEP 05-C 미세 구조 모델 공장 — 공통 도구 (Blender 내장 Python, 개발 도구 · 수업 범위 밖)
# - 모든 형상은 매개변수 + seed로 만든다(같은 설정 = 같은 모델). 무작위는 random.Random(seed)만 쓴다.
# - 단위: 장면 m. 모델마다 '1 장면 m = 실제 몇 µm(nm)'를 meta에 적는다(display_scale).
# - 반복 구조(세포 배열·인지질 등)는 템플릿 하나 + 인스턴스 행렬 목록으로 남긴다.
#   내보낸 뒤 tools/anatomy/micro_instancer.py가 EXT_mesh_gpu_instancing을 붙인다 → Three.js InstancedMesh.
import json
import math
import os
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

PALETTE = {
    # 교육용 색(의사색). 실제 현미경 염색 색이 아니다. 채도를 낮췄다.
    'membrane': ('#d9c7b8', 0.28), 'cytoplasm': ('#efe2d6', 0.18), 'nucleus': ('#6e6aa8', 1.0), 'nucleolus': ('#3f3a78', 1.0),
    'envelope': ('#8e88c4', 0.55), 'chromatin': ('#4b4688', 1.0), 'mito': ('#c98257', 1.0), 'mito_inner': ('#a8613e', 1.0),
    'rer': ('#7aa6c2', 1.0), 'ser': ('#93b8a0', 1.0), 'golgi': ('#d1a64a', 1.0), 'ribosome': ('#5a5f7a', 1.0),
    'lysosome': ('#a6688f', 1.0), 'peroxisome': ('#8fa65a', 1.0), 'vesicle': ('#e0c068', 1.0), 'granule_red': ('#c45a4f', 1.0),
    'granule_blue': ('#5b5fa8', 1.0), 'granule_purple': ('#8a5aa0', 1.0), 'granule_pale': ('#d8cfa8', 1.0), 'lipid': ('#f2dc8a', 1.0),
    'cytoskeleton': ('#b8bcc8', 1.0), 'centriole': ('#7d8296', 1.0), 'cilia': ('#c9b4d6', 1.0), 'microvilli': ('#d9b8a6', 1.0),
    'rbc': ('#b8333d', 1.0), 'platelet': ('#c9a1b0', 1.0), 'mucus': ('#b8d4e6', 0.85), 'melanin': ('#5a3d2b', 1.0),
    'ecm': ('#e8dcc4', 0.35), 'collagen': ('#e3d2b0', 1.0), 'elastic': ('#c9b46a', 1.0), 'basement': ('#bfb3d6', 0.9),
    'bone_matrix': ('#e6dcc3', 1.0), 'cartilage_matrix': ('#b9d3d6', 0.6), 'muscle': ('#b4534e', 1.0), 'muscle_light': ('#d08a84', 1.0),
    'actin': ('#d98a7a', 1.0), 'myosin': ('#7d5aa6', 1.0), 'zline': ('#3e4a66', 1.0), 'titin': ('#b0b8a0', 1.0), 'sr': ('#8fb8c9', 0.7),
    'ttubule': ('#e0d38a', 0.9), 'myelin': ('#eef0f2', 1.0), 'axon': ('#f0c94a', 1.0), 'neuron': ('#e8b86a', 1.0), 'glia': ('#9fc79a', 1.0),
    'astro': ('#7fb5a8', 1.0), 'microglia': ('#c79a7a', 1.0), 'synaptic_vesicle': ('#f2d64a', 1.0), 'receptor': ('#5f9fd0', 1.0),
    'endothelium': ('#e0a7a0', 1.0), 'smooth_muscle': ('#c06a62', 1.0), 'adventitia': ('#e3cfa8', 1.0), 'lumen_blood': ('#9c2a33', 0.25),
    'capillary': ('#d06060', 0.55), 'vein_wall': ('#6b7fb8', 1.0), 'artery_wall': ('#c25a5a', 1.0), 'lymph': ('#d8e6a0', 0.6),
    'alveolar_wall': ('#e6b8b4', 0.55), 'type1': ('#e8c4be', 1.0), 'type2': ('#c98ea0', 1.0), 'surfactant': ('#f2e6a0', 0.55),
    'air': ('#bfe3ff', 0.15), 'epithelium': ('#e0b0a0', 1.0), 'goblet': ('#b8d4e6', 1.0), 'tubule': ('#d8a08a', 1.0),
    'podocyte': ('#b88ac8', 1.0), 'glomerulus': ('#c04a4a', 0.9), 'bowman': ('#d9c2a6', 0.45), 'filtrate': ('#f0e8a0', 0.25),
    'keratin': ('#efe3c8', 1.0), 'stratum_basale': ('#c98a70', 1.0), 'dermis': ('#e8c6b0', 1.0), 'hypodermis': ('#f2dfa0', 1.0),
    'hair': ('#4a3a2e', 1.0), 'sebaceous': ('#f0d890', 1.0), 'sweat': ('#a8c8e0', 1.0), 'receptor_capsule': ('#d8c8e8', 1.0),
    'hepatocyte': ('#b8735a', 1.0), 'sinusoid': ('#c86a6a', 0.7), 'bile': ('#6b9a4b', 1.0), 'portal_vein': ('#7d58a8', 1.0),
    'hepatic_artery': ('#c8393a', 1.0), 'central_vein': ('#3f62b5', 1.0), 'kupffer': ('#c79a7a', 1.0),
    'colloid': ('#e8b860', 0.75), 'follicle_cell': ('#c98a70', 1.0), 'islet': ('#e0c8a0', 1.0), 'alpha': ('#d68a6a', 1.0),
    'beta': ('#6a9ad6', 1.0), 'delta': ('#8ad66a', 1.0), 'acinar': ('#c6a2c4', 1.0), 'cortex_zg': ('#e8d080', 1.0),
    'cortex_zf': ('#f0c070', 1.0), 'cortex_zr': ('#d89860', 1.0), 'medulla_adrenal': ('#a86a6a', 1.0), 'capsule': ('#d8cdb4', 1.0),
    'lymphocyte_zone': ('#6f7fb8', 1.0), 'germinal': ('#a8b8e0', 1.0), 'medulla_lymph': ('#c0a8c8', 1.0), 'red_pulp': ('#a8404a', 1.0),
    'white_pulp': ('#e8e0f0', 1.0), 'marrow': ('#c86868', 1.0), 'osteon_lamella': ('#e6dcc3', 1.0), 'canal': ('#a83a3a', 1.0),
    'oocyte': ('#f0dcc8', 1.0), 'zona': ('#d8e8f0', 0.6), 'granulosa': ('#d8b888', 1.0), 'theca': ('#c89878', 1.0), 'antrum': ('#e0f0f8', 0.3),
    'sperm': ('#d8d0f0', 1.0), 'sertoli': ('#e0c0a0', 1.0), 'leydig': ('#c88a60', 1.0), 'endometrium': ('#d89090', 1.0),
    'gland': ('#c98a6a', 1.0), 'villus': ('#e0a898', 1.0), 'lacteal': ('#e8f0c0', 0.9), 'maternal_blood': ('#9c2a33', 0.35),
    'fetal_capillary': ('#d05050', 1.0), 'trophoblast': ('#d8a8b8', 1.0), 'serosa': ('#e8d8c8', 1.0), 'submucosa': ('#ecd6c4', 1.0),
    'mucosa': ('#d8988a', 1.0), 'muscularis': ('#b4534e', 1.0), 'parietal': ('#e08a8a', 1.0), 'chief': ('#8a8ad0', 1.0),
    'head_group': ('#e2a35a', 1.0), 'tail': ('#efe6c8', 1.0), 'cholesterol': ('#a8c86a', 1.0), 'glyco': ('#8ac8b8', 1.0),
    'channel': ('#5f9fd0', 1.0), 'pump': ('#c87a50', 1.0), 'transporter': ('#7ab87a', 1.0), 'aquaporin': ('#60b8d8', 1.0),
    'ion_na': ('#a070e0', 1.0), 'ion_k': ('#e0a030', 1.0), 'ion_ca': ('#80c0a0', 1.0), 'ion_cl': ('#60c060', 1.0),
    'water': ('#70b0f0', 1.0), 'glucose': ('#f0e070', 1.0), 'o2': ('#2f8cff', 1.0), 'co2': ('#b0b4ba', 1.0),
    'airway': ('#d9aaa6', 0.55), 'pulm_artery': ('#5872c2', 1.0), 'pulm_vein': ('#d0545a', 1.0), 'urinary': ('#d8b25c', 1.0),
    'plain': ('#c8c0b8', 1.0),
    # 05-C+ 손상 피부·감각 (의사색)
    'renal_cortex': ('#b4654e', 1.0), 'renal_medulla': ('#d89a80', 1.0), 'renal_ray': ('#8f4a38', 1.0), 'renal_stripe': ('#a85f4a', 1.0), 'renal_pelvis': ('#e6c878', 1.0), 'renal_capsule': ('#6e312b', 1.0),
    'epidermis': ('#e6bfa6', 1.0), 'adipose': ('#f3dfa0', 1.0), 'bone': ('#e6dcc3', 1.0), 'erythema': ('#c8555a', 1.0), 'eschar': ('#4a3a32', 1.0),
    # 08-B1 미생물 개념 모형 (의사색, 그람 염색 색이 아님)
    'bact_membrane': ('#d9b48a', 0.55), 'peptidoglycan': ('#8fb06a', 0.45), 'outer_membrane': ('#c89a6a', 0.35), 'mycolic': ('#d8c890', 0.4),
    'bact_capsule': ('#cfe0ea', 0.18), 'nucleoid': ('#4b4688', 1.0), 'flagellum_b': ('#b0a080', 1.0), 'pili': ('#a89878', 1.0),
    'capsid': ('#6a9ac8', 1.0), 'genome': ('#c84a5a', 1.0), 'viral_envelope': ('#d8b8a0', 0.35), 'spike': ('#c86a4a', 1.0),
    'fungal_wall': ('#a8b878', 0.4), 'fungal_membrane': ('#e0c070', 0.5), 'vacuole': ('#a8c8e0', 0.6),
    'bruise': ('#6b3f6e', 0.8), 'fibrin': ('#d8c070', 0.85), 'scar': ('#e9cfc4', 1.0),
}
_MATS = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()


def srgb_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def mat(key, rough=0.6):
    if key in _MATS:
        return _MATS[key]
    col, alpha = PALETTE.get(key, PALETTE['plain'])
    h = col.lstrip('#')
    rgb = [srgb_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    m = bpy.data.materials.new('nf_' + key)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = 0.0
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:   # noqa: BLE001 — 버전별 속성
            m.blend_method = 'BLEND'
    _MATS[key] = m
    return m


def link(o, parent=None):
    if o.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def empty(name, parent=None):
    o = bpy.data.objects.new(name, None)
    return link(o, parent)


def from_bm(name, bm, material=None, smooth=True, parent=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    if material:
        me.materials.append(mat(material) if isinstance(material, str) else material)
    return link(o, parent)


def sphere(name, r, loc=(0, 0, 0), seg=20, rings=12, material=None, scale=(1, 1, 1), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return from_bm(name, bm, material, parent=parent)


def ico(name, r, loc=(0, 0, 0), sub=2, material=None, scale=(1, 1, 1), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return from_bm(name, bm, material, parent=parent)


def cylinder(name, r, h, loc=(0, 0, 0), seg=16, material=None, cap=True, axis='Z', r2=None, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if axis == 'X':
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    elif axis == 'Y':
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return from_bm(name, bm, material, smooth=True, parent=parent)


def hex_prism(name, r, h, loc=(0, 0, 0), material=None, bevel=0.0, parent=None):
    o = cylinder(name, r, h, loc=(0, 0, 0), seg=6, material=material)
    if bevel:
        m = o.modifiers.new('bev', 'BEVEL')
        m.width = bevel
        m.segments = 2
        apply_mods(o)
    o.data.transform(Matrix.Translation(Vector(loc)))
    if parent is not None:
        o.parent = parent
    return o


def capsule(name, r, length, loc=(0, 0, 0), direction=(0, 0, 1), material=None, seg=12, parent=None):
    """캡슐(양끝 반구) — 미토콘드리아·세균 모양 등."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2 + 2), radius=r)
    half = max(0.0, length / 2 - r)
    for v in bm.verts:
        v.co.z += half if v.co.z > 0 else -half
    d = Vector(direction).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=q.to_matrix())
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return from_bm(name, bm, material, parent=parent)


def torus(name, R, r, loc=(0, 0, 0), seg=24, sides=8, material=None, parent=None):
    bm = bmesh.new()
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(sides):
            b = 2 * math.pi * j / sides
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            bm.verts.new((x + loc[0], y + loc[1], z + loc[2]))
    bm.verts.ensure_lookup_table()
    for i in range(seg):
        for j in range(sides):
            a = i * sides + j
            b = ((i + 1) % seg) * sides + j
            c = ((i + 1) % seg) * sides + (j + 1) % sides
            d = i * sides + (j + 1) % sides
            bm.faces.new((bm.verts[a], bm.verts[b], bm.verts[c], bm.verts[d]))
    return from_bm(name, bm, material, parent=parent)


def tube(name, pts, radius, material=None, res=8, radii=None, cap=True, parent=None, closed=False):
    """점 목록(장면 좌표)을 따라가는 관. radii: 점별 반지름(가늘어지는 돌기·축삭 등)."""
    cu = bpy.data.curves.new(name + '_c', 'CURVE')
    cu.dimensions = '3D'
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1)
        sp.points[i].radius = (radii[i] / radius) if radii else 1.0
    sp.use_cyclic_u = closed
    cu.bevel_depth = radius
    cu.bevel_resolution = max(1, res // 4)
    cu.use_fill_caps = cap
    o = bpy.data.objects.new(name + '_tmp', cu)
    link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if material:
        me.materials.append(mat(material))
    return link(ob, parent)


def smooth_path(pts, n=8):
    """Catmull-Rom으로 점 사이를 부드럽게."""
    out = []
    P = [Vector(p) for p in pts]
    for i in range(len(P) - 1):
        p0 = P[i - 1] if i > 0 else P[i]
        p1, p2 = P[i], P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else P[i + 1]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            v = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            out.append(tuple(v))
    out.append(tuple(P[-1]))
    return out


def apply_mods(o):
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def subsurf(o, level=1):
    m = o.modifiers.new('ss', 'SUBSURF')
    m.levels = level
    m.render_levels = level
    apply_mods(o)
    return o


def displace(o, strength, size, seed=0):
    """절차적 잡음으로 표면 요철(세포막 주름 등). seed로 재현."""
    tex = bpy.data.textures.new(o.name + '_n', 'CLOUDS')
    tex.noise_scale = size
    tex.noise_depth = 1
    m = o.modifiers.new('disp', 'DISPLACE')
    m.texture = tex
    m.strength = strength
    m.texture_coords = 'OBJECT'
    off = empty(o.name + '_noff')
    r = random.Random(seed)
    off.location = (r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50))
    m.texture_coords_object = off
    apply_mods(o)
    bpy.data.objects.remove(off)
    return o


def join(objs, name, material=None, parent=None):
    """같은 종류 부품을 하나의 메시로 합친다(예: 미토콘드리아 30개 → 노드 하나)."""
    objs = [o for o in objs if o is not None]
    if not objs:
        return None
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.name = name
    if material:
        o.data.materials.clear()
        o.data.materials.append(mat(material))
    if parent is not None:
        mw = o.matrix_world.copy()
        o.parent = parent
        o.matrix_world = mw
    return o


def bake(o):
    """객체 변환을 메시에 적용(노드 변환 = 단위 행렬). 인스턴스 템플릿에 필요."""
    o.data.transform(o.matrix_basis)
    o.matrix_basis = Matrix.Identity(4)
    return o


def sample_in_ellipsoid(rng, n, radii, center=(0, 0, 0), avoid=None, avoid_r=0.0, tries=4000):
    out = []
    c = Vector(center)
    a = Vector(avoid) if avoid is not None else None
    t = 0
    while len(out) < n and t < tries:
        t += 1
        p = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        if p.length > 1:
            continue
        q = c + Vector((p.x * radii[0], p.y * radii[1], p.z * radii[2]))
        if a is not None and (q - a).length < avoid_r:
            continue
        out.append(q)
    return out


def rand_quat(rng):
    return Euler((rng.uniform(0, math.tau), rng.uniform(0, math.tau), rng.uniform(0, math.tau))).to_quaternion()


class Instancer:
    """템플릿 노드별 인스턴스 행렬(Blender 좌표) 기록 → 사이드카 JSON."""

    def __init__(self):
        self.lists = {}

    def add(self, template_names, matrix):
        for n in template_names:
            self.lists.setdefault(n, []).append([list(r) for r in matrix])

    def count(self):
        return {k: len(v) for k, v in self.lists.items()}


def trs(loc, quat=None, scale=1.0):
    q = quat if quat is not None else Quaternion()
    s = scale if isinstance(scale, (tuple, list)) else (scale, scale, scale)
    return Matrix.LocRotScale(Vector(loc), q, Vector(s))


def export_glb(path, root=None, draco=True, animations=False):
    bpy.ops.object.select_all(action='SELECT')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_extras=True,
              export_normals=True, export_texcoords=False, export_materials='EXPORT', export_animations=animations)
    if animations:
        kw.update(export_animation_mode='NLA_TRACKS', export_force_sampling=True)
    if draco:
        kw.update(export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                  export_draco_position_quantization=14, export_draco_normal_quantization=10)
    bpy.ops.export_scene.gltf(**kw)


def tri_count():
    n = 0
    for o in bpy.data.objects:
        if o.type == 'MESH':
            n += sum(len(p.vertices) - 2 for p in o.data.polygons)
    return n


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def outward_normals(o):
    """부피 → 메시 결과의 면 방향을 바깥쪽으로 맞춘다(안쪽을 향하면 어둡게 보인다)."""
    import bmesh as _bm
    b = _bm.new()
    b.from_mesh(o.data)
    _bm.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    o.data.update()
    return o
