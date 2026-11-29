# STEP 05-B: BodyParts3D element → 패키지 GLB 일괄 변환 (Blender 5.x 내장 Python, 개발 도구 — 수업 범위 밖)
#
# 실행 (tools/anatomy/library_build.py가 대신 실행한다):
#   blender --background --factory-startup --python tools/blender/bp3d_library_glb.py -- <batch.json>
#
# 원칙 (STEP 03-A 좌표 규칙 그대로)
#   - OBJ 불러오기 forward_axis=Y, up_axis=Z (축 변환 없음, 시작 시 자체 검사)
#   - 모든 메시에 같은 배율 0.001(mm → m). 장기별 중심 이동·크기 정규화 없음.
#   - glTF export_yup=True에서만 축 변환: glTF (x, y, z) = (X, Z, -Y) × 0.001
#   - element 하나 = glTF 노드 하나(이름 = element file ID). 합치지 않는다 → 구조별 선택·강조·숨김 가능.
#   - 원본 법선(vn)을 그대로 쓴다. Decimate 등 형태 변경 없음. 압축은 Draco(양자화: 위치 14bit, 법선 10bit).
#   - element 하나가 실패해도 패키지 변환을 멈추지 않는다(실패 기록). 패키지 하나가 실패해도 다음 패키지를 계속한다.
import json
import math
import os
import sys
import time
import traceback

import bpy
from mathutils import Matrix

LOG = []


def log(msg):
    line = f'[lib] {msg}'
    print(line, flush=True)
    LOG.append(line)


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for item in list(coll):
            coll.remove(item)


def import_obj(path):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=path, forward_axis='Y', up_axis='Z', global_scale=1.0,
                          use_split_objects=True, use_split_groups=False, validate_meshes=False)
    return [o for o in bpy.data.objects if o not in before and o.type == 'MESH']


def first_vertex(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            if line.startswith('v '):
                return [float(x) for x in line.split()[1:4]]
    return None


def axis_self_check(path):
    exp = first_vertex(path)
    objs = import_obj(path)
    got = list(objs[0].matrix_world @ objs[0].data.vertices[0].co)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    diff = max(abs(a - b) for a, b in zip(exp, got))
    log(f'axis self-check {os.path.basename(path)}: max diff {diff:.6f}')
    if diff > 1e-3:
        raise SystemExit('OBJ 불러오기 축이 원본과 다릅니다. 변환을 중단합니다.')


def srgb_to_linear(hexcolor):
    h = hexcolor.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out


def make_material(key, spec):
    mat = bpy.data.materials.new('nf_' + key)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    r, g, b = srgb_to_linear(spec['color'])
    bsdf.inputs['Base Color'].default_value = (r, g, b, 1.0)
    bsdf.inputs['Roughness'].default_value = spec.get('roughness', 0.55)
    bsdf.inputs['Metallic'].default_value = 0.0
    return mat


def bbox_gltf(obs):
    mn = [math.inf] * 3
    mx = [-math.inf] * 3
    for ob in obs:
        mw = ob.matrix_world
        for v in ob.data.vertices:
            p = mw @ v.co
            g = (p.x, p.z, -p.y)
            for i in range(3):
                mn[i] = min(mn[i], g[i])
                mx[i] = max(mx[i], g[i])
    return mn, mx


def build_element(el, root, materials, extracted, scale):
    path = os.path.join(extracted, el['file_id'] + '.obj')
    if not os.path.exists(path):
        raise RuntimeError(f'OBJ 없음: {path}')
    objs = import_obj(path)
    if not objs:
        raise RuntimeError('메시가 없음')
    for ob in objs:
        if ob.location.length > 1e-9 or abs(ob.matrix_world.to_scale().length - math.sqrt(3)) > 1e-6:
            raise RuntimeError('불러온 객체 변환이 단위 행렬이 아님')
    if len(objs) > 1:
        bpy.ops.object.select_all(action='DESELECT')
        for ob in objs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active if len(objs) > 1 else objs[0]
    me = ob.data
    nverts = len(me.vertices)
    nfaces = len(me.polygons)
    # 원본 머리글 경계(mm)와 비교 (불러오기 검증)
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    got = [[min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)]]
    hb = el.get('bounds_mm')
    bdiff = max(abs(got[i][j] - hb[i][j]) for i in range(2) for j in range(3)) if hb and len(hb) == 2 else None
    me.transform(Matrix.Scale(scale, 4))            # 모든 메시에 같은 배율 (중심 이동 없음)
    me.update()
    me.materials.clear()
    me.materials.append(materials[el['material']])
    ob.name = el['file_id']
    me.name = el['file_id']
    ob.parent = root
    ob['file_id'] = el['file_id']
    ob['concept_id'] = el.get('concept_id') or ''
    ob['anatomical_id'] = el.get('anatomical_id') or ''
    ob['name_en'] = el.get('name_en') or ''
    ob['tissue'] = el['material']
    ob['source'] = 'BodyParts3D 4.0 isa (CC BY 4.0)'
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    return ob, {'file_id': el['file_id'], 'vertices': nverts, 'faces': nfaces, 'triangles': tris,
                'obj_vertices': el.get('vertices'), 'obj_triangles': el.get('triangles_obj'),
                'header_bbox_max_diff_mm': round(bdiff, 4) if bdiff is not None else None,
                'has_custom_normals': bool(me.has_custom_normals)}


def export_glb(root, path, draco):
    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for ch in root.children_recursive:
        ch.select_set(True)
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
              export_extras=True, export_normals=True, export_texcoords=False, export_materials='EXPORT',
              export_animations=False, export_morph=False, export_skins=False)
    if draco:
        kw.update(export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                  export_draco_position_quantization=14, export_draco_normal_quantization=10)
    bpy.ops.export_scene.gltf(**kw)


def roundtrip(path, expected):
    """내보낸 GLB를 다시 불러와 노드별 경계 상자(glTF 좌표)를 비교한다 (축 변환·양자화 오차 측정)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    meshes = {o.name.split('.')[0]: o for o in new if o.type == 'MESH'}
    worst = 0.0
    missing = []
    for fid, (mn, mx) in expected.items():
        o = meshes.get(fid)
        if not o:
            missing.append(fid)
            continue
        # 다시 불러온 glTF는 Blender가 Y-up → Z-up으로 바꾼다 → bbox_gltf 로 다시 glTF 좌표
        a, b = bbox_gltf([o])
        worst = max(worst, max(abs(a[i] - mn[i]) for i in range(3)), max(abs(b[i] - mx[i]) for i in range(3)))
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    return {'nodes_found': len(expected) - len(missing), 'nodes_missing': missing, 'max_bbox_diff_m': round(worst, 7)}


def build_package(pkg, plan):
    clear_scene()
    materials = {k: make_material(k, v) for k, v in plan['materials'].items()}
    root = bpy.data.objects.new(pkg['package_id'], None)
    bpy.context.scene.collection.objects.link(root)
    root['package_id'] = pkg['package_id']
    done, failed, expected = [], [], {}
    for el in pkg['elements']:
        try:
            ob, st = build_element(el, root, materials, plan['extracted_dir'], plan['scale'])
            done.append(st)
            expected[el['file_id']] = bbox_gltf([ob])
        except Exception as err:   # noqa: BLE001 — 개발 도구: 실패를 기록하고 계속
            failed.append({'file_id': el['file_id'], 'error': str(err), 'trace': traceback.format_exc(limit=2)})
            log(f"  FAIL {el['file_id']}: {err}")
    out = os.path.join(plan['output_root'], pkg['file'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    t0 = time.time()
    export_glb(root, out, plan.get('draco', True))
    rt = roundtrip(out, expected)
    rep = {'package_id': pkg['package_id'], 'file': pkg['file'], 'input_hash': pkg['input_hash'], 'file_size': os.path.getsize(out),
           'elements_ok': len(done), 'elements_failed': failed, 'triangles': sum(d['triangles'] for d in done),
           'vertices': sum(d['vertices'] for d in done), 'material_count': len({e['material'] for e in pkg['elements']}),
           'draco': plan.get('draco', True), 'export_seconds': round(time.time() - t0, 1), 'roundtrip': rt, 'elements': done,
           'blender': bpy.app.version_string}
    return rep


def main():
    batch_path = sys.argv[sys.argv.index('--') + 1]
    plan = json.load(open(batch_path, encoding='utf-8'))
    log(f'Blender {bpy.app.version_string} · {len(plan["packages"])} packages')
    first = plan['packages'][0]['elements'][0]['file_id']
    clear_scene()
    axis_self_check(os.path.join(plan['extracted_dir'], first + '.obj'))
    reports = []
    for pkg in plan['packages']:
        t0 = time.time()
        try:
            rep = build_package(pkg, plan)
        except Exception as err:   # noqa: BLE001
            rep = {'package_id': pkg['package_id'], 'error': str(err), 'trace': traceback.format_exc(limit=3)}
            log(f"PACKAGE FAIL {pkg['package_id']}: {err}")
        rep['seconds'] = round(time.time() - t0, 1)
        reports.append(rep)
        if 'error' not in rep:
            log(f"{pkg['package_id']}: {rep['elements_ok']} ok / {len(rep['elements_failed'])} fail · {rep['triangles']} tri · "
                f"{rep['file_size']} B · roundtrip {rep['roundtrip']['max_bbox_diff_m']} m · {rep['seconds']} s")
        json.dump({'reports': reports, 'log': LOG}, open(plan['report_path'], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


main()
