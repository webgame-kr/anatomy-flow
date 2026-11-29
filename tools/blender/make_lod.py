# LOD 모델 만들기와 형상 차이 측정 (STEP 04-D, 개발 도구 — 수업 범위 밖)
# 실행:
#   blender --background --factory-startup --python tools/blender/make_lod.py -- <in.glb> <out_dir> <이름> <비율1,비율2,...> <report.json>
# 원칙
#   - 원본 GLB는 바꾸지 않는다. LOD마다 새 파일을 만든다(노드 이름·원점·축은 그대로).
#   - Decimate(Collapse, 대칭 끔)만 쓴다. 혈관·판막·신경처럼 형상에 민감한 모델에는 쓰지 않는다(맥락용 외형 모델 전용).
#   - 형상 차이: LOD 정점 → 원본 표면 최근접 거리(BVH), 원본 정점 → LOD 표면 거리를 모두 잰다(mm).
#   - 축: glTF(Y-up)를 불러오면 Blender(Z-up)로 바뀌고, 내보낼 때 다시 Y-up으로 돌린다(export_yup). 왕복 뒤 경계 상자를 비교한다.
import bpy
import sys
import json
import os
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
src, out_dir, name, ratios_text, report_path = args[0], args[1], args[2], args[3], args[4]
ratios = [float(x) for x in ratios_text.split(',')]


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load(path):
    clear()
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.context.scene.objects if o.type == 'MESH']


def tri_count(objs):
    n = 0
    for o in objs:
        o.data.calc_loop_triangles()
        n += len(o.data.loop_triangles)
    return n


def world_bvh(objs):
    deps = bpy.context.evaluated_depsgraph_get()
    verts, polys, off = [], [], 0
    for o in objs:
        e = o.evaluated_get(deps)
        m = e.to_mesh()
        mw = o.matrix_world
        verts.extend([mw @ v.co for v in m.vertices])
        polys.extend([[off + i for i in p.vertices] for p in m.polygons])
        off += len(m.vertices)
        e.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys), verts


def bbox(verts):
    xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
    return [[min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)]]


def distances(verts, tree, step):
    ds = []
    for i in range(0, len(verts), step):
        hit = tree.find_nearest(verts[i])
        if hit[0] is not None:
            ds.append(hit[3] * 1000.0)   # m → mm
    ds.sort()
    if not ds:
        return {}
    return {'samples': len(ds), 'mean_mm': round(sum(ds) / len(ds), 3), 'p95_mm': round(ds[int(0.95 * (len(ds) - 1))], 3), 'max_mm': round(ds[-1], 3)}


objs = load(src)
names0 = sorted(o.name for o in objs)
tri0 = tri_count(objs)
tree0, verts0 = world_bvh(objs)
box0 = bbox(verts0)
report = {'source': src, 'name': name, 'source_triangles': tri0, 'source_nodes': names0, 'source_bbox_blender_m': box0, 'lods': []}

for level, ratio in enumerate(ratios, start=1):
    objs = load(src)
    for o in objs:
        mod = o.modifiers.new('lod', 'DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=mod.name)
    tri = tri_count(objs)
    tree1, verts1 = world_bvh(objs)
    out = os.path.join(out_dir, '{}-lod{}.glb'.format(name, level))
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_apply=True, export_animations=False, export_morph=False, export_materials='EXPORT')
    # 왕복 검사: 내보낸 파일을 다시 불러 노드 이름·경계 상자를 비교
    back = load(out)
    tree2, verts2 = world_bvh(back)
    box2 = bbox(verts2)
    report['lods'].append({
        'lod_level': level,
        'ratio': ratio,
        'file': out,
        'file_size': os.path.getsize(out),
        'triangles': tri,
        'nodes': sorted(o.name for o in back),
        'bbox_blender_m': box2,
        'bbox_delta_mm': round(max(abs(box2[i][k] - box0[i][k]) for i in range(2) for k in range(3)) * 1000.0, 3),
        'lod_to_source': distances(verts2, tree0, max(1, len(verts2) // 20000)),
        'source_to_lod': distances(verts0, tree2, max(1, len(verts0) // 20000)),
    })

with open(report_path, 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
print('LOD REPORT', report_path)
