# STEP 05-B: Z-Anatomy 보완 패키지 추출 (개발 도구, 수업 범위 밖)
# 반드시 내장 스크립트 자동 실행을 끄고 연다:
#   blender --background --factory-startup --disable-autoexec <Startup.blend> --python tools/blender/za_library_extract.py -- \
#       <spec.json> <out_dir> <report.json> <bp3d isa dir>
# - 사양(tools/asset-processing/specs/za-library.json)의 포함·제외 규칙으로 객체를 고른다. NC·출처 불명 객체는 제외.
# - 수정자(Mirror·Subsurf 등)를 적용한 평가 메시를 쓴다. 곡선(신경)은 원본 bevel 굵기로 관 메시를 만든다.
# - 좌표: Z-Anatomy = BodyParts3D(m) + T (STEP 04-B+ 측정) → −T. 그 뒤 glTF export_yup 한 번.
# - 패키지마다 별도 GLB (CC BY-SA 4.0). 객체 하나 = 노드 하나.
import json
import os
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

args = sys.argv[sys.argv.index('--') + 1:]
SPEC, OUT_DIR, REPORT, ISA = args[0], args[1], args[2], args[3]
spec = json.load(open(SPEC, encoding='utf-8'))
T = Vector(spec['translation_T_m'])
MIN_FACES = spec['min_faces']
LABEL = tuple(spec['label_suffixes'])
COLORS = {'nerve': '#f0c94a', 'lymphoid': '#9a5a8e', 'eye': '#e8e4dc', 'gut': '#d69a86', 'airway': '#d7a7a4', 'gland': '#c98a6a',
          'ligament': '#c4a86a', 'skin': '#e3bfa4', 'muscle': '#b4534e', 'tendon': '#d9d2c0', 'cartilage': '#b9d3d6', 'bone': '#e6dcc3', 'tooth': '#f2eee2'}


def lin(hexcolor):
    h = hexcolor.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out + [1.0]


def coll_paths():
    paths = {}

    def walk(c, prefix):
        p = prefix + [c.name]
        for o in c.objects:
            paths.setdefault(o.name, []).append('/'.join(p))
        for ch in c.children:
            walk(ch, p)
    walk(bpy.context.scene.collection, [])
    return paths


CP = coll_paths()
LICENSE_EXCLUDE_COLL = ('Internal ear', 'White matter', 'Brain/Cerebrum')
LICENSE_EXCLUDE_NAME = re.compile(r'^(Kidney|Renal pelvis)')


def license_excluded(o):
    cps = CP.get(o.name, [])
    if any(x in p for p in cps for x in LICENSE_EXCLUDE_COLL):
        return 'collection: ' + next(x for p in cps for x in LICENSE_EXCLUDE_COLL if x in p)
    if LICENSE_EXCLUDE_NAME.search(o.name):
        return 'name: NC kidney model'
    return None


def selected(pkg):
    names = set(pkg.get('include_names', []))
    exc_coll = pkg.get('exclude_collections', [])
    exc_re = re.compile(pkg['exclude_name_regex']) if pkg.get('exclude_name_regex') else None
    out, skipped = [], []
    for o in bpy.data.objects:
        if o.type not in ('MESH', 'CURVE'):
            continue
        cps = CP.get(o.name, [])
        hit = o.name in names
        if not hit and pkg.get('include_collections'):
            hit = any(c in p for p in cps for c in pkg['include_collections'])
        if not hit and pkg.get('include_main_collection'):
            hit = any(p.split('/')[1:2] == [pkg['include_main_collection']] for p in cps)
        if not hit:
            continue
        req = pkg.get('require_main_collection')
        if req and o.name not in names and not any(p.split('/')[1:2] == [req] for p in cps):
            continue          # 예: 신경얼기 컬렉션에 함께 묶인 근육(지배 근육)은 신경이 아니다
        if o.name.endswith(LABEL):
            continue
        if o.type == 'CURVE' and not pkg.get('curves') and o.name not in names:
            continue
        if o.type == 'MESH' and len(o.data.polygons) < MIN_FACES and o.name not in names:
            skipped.append({'name': o.name, 'reason': f'faces {len(o.data.polygons)} < {MIN_FACES} (표시점·라벨 객체)'})
            continue
        if any(c in p for p in cps for c in exc_coll):
            skipped.append({'name': o.name, 'reason': 'excluded collection'})
            continue
        if exc_re and exc_re.search(o.name):
            skipped.append({'name': o.name, 'reason': 'excluded name (BodyParts3D에 있음 또는 중복)'})
            continue
        lic = license_excluded(o)
        if lic:
            skipped.append({'name': o.name, 'reason': 'license ' + lic})
            continue
        out.append(o)
    return out, skipped


def node_name(name):
    s = re.sub(r'[^0-9A-Za-z]+', '_', name).strip('_').lower()
    return 'za_' + s


rep = {'source': bpy.data.filepath, 'autoexec': 'disabled (--disable-autoexec required)', 'translation_removed_m': list(T),
       'blender': bpy.app.version_string, 'packages': []}
dg = bpy.context.evaluated_depsgraph_get()
made_by_name = {}
for pkg in spec['packages']:
    objs, skipped = selected(pkg)
    # 곡선 굵기 (원본 bevel 우선). 웹용으로 관 분할만 줄인다(경로 제어점·굵기는 그대로): 사양 curve_tessellation
    tess = spec.get('curve_tessellation', {})
    curve_orig = {}
    for o in objs:
        if o.type == 'CURVE':
            curve_orig[o.name] = {'bevel_resolution': o.data.bevel_resolution, 'resolution_u': o.data.resolution_u}
            if tess:
                o.data.bevel_resolution = min(o.data.bevel_resolution, tess['bevel_resolution'])
                o.data.resolution_u = min(o.data.resolution_u, tess['resolution_u'])
        if o.type == 'CURVE' and o.data.bevel_depth <= 0 and not o.data.bevel_object:
            o.data.bevel_depth = spec['nerve_radius_m']
            o.data.bevel_resolution = 2
            o.data.use_fill_caps = True
    dg = bpy.context.evaluated_depsgraph_get()
    scene = bpy.data.scenes.new('nf_' + pkg['package_id'])
    mats = {}
    nodes = []
    used = set()
    for o in sorted(objs, key=lambda x: x.name):
        ev = o.evaluated_get(dg)
        try:
            me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=dg)
        except RuntimeError as err:
            skipped.append({'name': o.name, 'reason': f'mesh conversion failed: {err}'})
            continue
        if len(me.polygons) == 0:
            skipped.append({'name': o.name, 'reason': 'no faces after evaluation'})
            bpy.data.meshes.remove(me)
            continue
        me.transform(o.matrix_world)
        me.transform(Matrix.Translation(-T))
        # STEP 05-F: 좌우 대칭 복사(음수 배율) 객체는 변환을 적용하면 면이 뒤집힌다 → 면 방향을 되돌린다. 닫힌 메시는 부피 부호로 한 번 더 확인한다
        if o.matrix_world.determinant() < 0:
            me.flip_normals()
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
        if all(len(e.link_faces) == 2 for e in bm.edges) and bm.calc_volume(signed=True) < 0:
            me.flip_normals()
        bm.free()
        nm = node_name(o.name)
        while nm in used:
            nm += '_b'
        used.add(nm)
        me.name = nm
        mk = pkg.get('materials_by_name', {}).get(o.name, pkg['material'])
        if mk not in mats:
            m = bpy.data.materials.new('nf_' + mk)
            m.use_nodes = True
            m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin(COLORS[mk])
            m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.5
            mats[mk] = m
        me.materials.clear()
        me.materials.append(mats[mk])
        for p in me.polygons:
            p.use_smooth = True
        no = bpy.data.objects.new(nm, me)
        no['za_object'] = o.name
        no['source'] = 'Z-Anatomy (CC BY-SA 4.0)'
        scene.collection.objects.link(no)
        me.calc_loop_triangles()
        vs = [v.co for v in me.vertices]
        mn = [min(v[i] for v in vs) for i in range(3)]
        mx = [max(v[i] for v in vs) for i in range(3)]
        nodes.append({'node': nm, 'za_object': o.name, 'type': o.type, 'material': mk,
                      'system': pkg.get('systems_by_name', {}).get(o.name, pkg['system']),
                      'modifiers': [m.type for m in o.modifiers] if o.type == 'MESH' else [],
                      'bevel_depth': round(o.data.bevel_depth, 5) if o.type == 'CURVE' else None,
                      'curve_original': curve_orig.get(o.name),
                      'collections': CP.get(o.name, []), 'verts': len(me.vertices), 'triangles': len(me.loop_triangles),
                      'bbox_bp3d_blender_m': [[round(x, 4) for x in mn], [round(x, 4) for x in mx]]})
        made_by_name[o.name] = no
    root = bpy.data.objects.new(pkg['package_id'], None)
    scene.collection.objects.link(root)
    for o in scene.objects:
        if o is not root:
            o.parent = root
    bpy.context.window.scene = scene
    bpy.ops.object.select_all(action='DESELECT')
    for o in scene.objects:
        o.select_set(True)
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, pkg['package_id'] + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=False, use_selection=True, use_active_scene=True,
                              export_animations=False, export_extras=True, export_texcoords=False,
                              export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                              export_draco_position_quantization=14, export_draco_normal_quantization=10)
    rep['packages'].append({'package_id': pkg['package_id'], 'file': os.path.basename(path), 'file_size': os.path.getsize(path),
                            'nodes': nodes, 'skipped': skipped, 'triangles': sum(n['triangles'] for n in nodes)})
    print(f"[za] {pkg['package_id']}: {len(nodes)} nodes · {sum(n['triangles'] for n in nodes)} tri · {os.path.getsize(path)} B · skipped {len(skipped)}", flush=True)

# 정렬 검사: Z-Anatomy 신경(−T 적용) ↔ BodyParts3D 동맥 표면 거리
checks = []
for c in spec['alignment_checks']:
    no = made_by_name.get(c['za'])
    path = os.path.join(ISA, c['bp3d'] + '.obj')
    if not no or not os.path.exists(path):
        checks.append({**c, 'result': 'NOT_TESTED (object or OBJ missing)'})
        continue
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=path, forward_axis='Y', up_axis='Z', global_scale=0.001)
    ref = [o for o in bpy.data.objects if o not in before and o.type == 'MESH'][0]
    cv = [ref.matrix_world @ v.co for v in ref.data.vertices]
    kd = KDTree(len(cv))
    for i, v in enumerate(cv):
        kd.insert(v, i)
    kd.balance()
    zmin, zmax = min(v.z for v in cv), max(v.z for v in cv)
    ds = sorted(kd.find(v.co)[2] * 1000 for v in no.data.vertices if zmin <= v.co.z <= zmax)
    checks.append({**c, 'samples': len(ds), 'median_mm': round(ds[len(ds) // 2], 1) if ds else None,
                   'p10_mm': round(ds[len(ds) // 10], 1) if ds else None, 'p90_mm': round(ds[len(ds) * 9 // 10], 1) if ds else None,
                   'note': '해부학 검증이 아니다. 평행 이동 T 보정이 맞는지 보는 기하 근거.'})
    bpy.data.objects.remove(ref, do_unlink=True)
rep['alignment_checks'] = checks
json.dump(rep, open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('[za] alignment', json.dumps([(c['za'], c.get('median_mm')) for c in checks], ensure_ascii=False))
