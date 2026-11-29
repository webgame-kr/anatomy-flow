# Z-Anatomy 폐엽(폐 실질 표면) 5개를 별도 CC BY-SA 4.0 GLB로 만든다 (STEP 05-A, 개발 도구 — 수업 범위 밖)
# - 반드시 내장 스크립트 자동 실행을 끄고 연다:
#   blender --background --factory-startup --disable-autoexec <Startup.blend> --python tools/blender/za_extract_lungs.py -- <out.glb> <report.json> <bp3d partof dir>
# - 이유: BodyParts3D의 폐엽(FMA7333 등)은 기관지 가지·구역 혈관 element만 있고 폐 실질 표면이 없다(STEP 05-A 확인).
# - 대상: Superior/Middle/Inferior lobe of right lung, Superior/Inferior lobe of left lung (Z-Anatomy 'Respiratory system')
#   제외: 출처 불명 "White matter" 계열, NC 조건 모델(해당 없음)
# - 수정자(Subsurf)를 적용한 평가 메시를 쓴다. 좌표는 za_extract_regulation.py와 같은 평행 이동 T를 빼서 BodyParts3D 원점에 맞춘다.
# - 정렬 검사: BodyParts3D 기관지 가지(폐엽 compound의 bronchial tree element) 정점 중 폐엽 메시 안에 들어오는 비율(광선 교차 홀짝).
#   기하 근거일 뿐 해부학 검증이 아니다.
import bpy
import sys
import os
import json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
OUT, REPORT, PARTOF = args[0], args[1], args[2]
T = Vector((0.0013, 0.0975, 0.0643))     # m, Blender Z-up (STEP 04-B+ 측정값)
WANT = {
    'Superior lobe of right lung': ('upper_lobe_of_right_lung', (0.93, 0.68, 0.70, 1)),
    'Middle lobe of right lung': ('middle_lobe_of_right_lung', (0.90, 0.62, 0.66, 1)),
    'Inferior lobe of right lung': ('lower_lobe_of_right_lung', (0.86, 0.57, 0.62, 1)),
    'Superior lobe of left lung': ('upper_lobe_of_left_lung', (0.93, 0.68, 0.70, 1)),
    'Inferior lobe of left lung': ('lower_lobe_of_left_lung', (0.86, 0.57, 0.62, 1)),
}
# 폐엽별 BodyParts3D 기관지 가지 element (FMA7333 등 compound의 bronchial tree 표본)
BRONCHI = {'upper_lobe_of_right_lung': ['FJ2453', 'FJ2454', 'FJ2458'], 'lower_lobe_of_right_lung': ['FJ2449'],
           'upper_lobe_of_left_lung': ['FJ2441', 'FJ2527'], 'lower_lobe_of_left_lung': []}
rep = {'source': bpy.data.filepath, 'autoexec': 'disabled by --disable-autoexec (required)', 'translation_removed_m': list(T), 'objects': {}}
dg = bpy.context.evaluated_depsgraph_get()
new_scene = bpy.data.scenes.new('nf_export')
made = []
for name, (nid, col) in WANT.items():
    o = bpy.data.objects.get(name)
    if not o or o.type != 'MESH':
        rep['objects'][name] = 'MISSING'
        continue
    ev = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=dg)
    me.transform(o.matrix_world)
    me.transform(Matrix.Translation(-T))
    me.name = nid
    me.materials.clear()
    mat = bpy.data.materials.new('za_' + nid)
    mat.diffuse_color = col
    mat.use_nodes = True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = col
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    no = bpy.data.objects.new(nid, me)
    new_scene.collection.objects.link(no)
    made.append(no)
    me.calc_loop_triangles()
    vs = [v.co for v in me.vertices]
    rep['objects'][name] = {'node': nid, 'modifiers': [m.type for m in o.modifiers], 'verts': len(me.vertices), 'triangles': len(me.loop_triangles),
                            'bbox_bp3d_m': [[round(min(v[i] for v in vs), 4) for i in range(3)], [round(max(v[i] for v in vs), 4) for i in range(3)]]}


def inside(tree, p):
    # +X 방향 광선 교차 수가 홀수면 안
    n = 0
    origin = p.copy()
    d = Vector((1, 0, 0))
    for _ in range(64):
        hit = tree.ray_cast(origin, d)
        if hit[0] is None:
            break
        n += 1
        origin = hit[0] + d * 1e-5
    return n % 2 == 1


bpy.context.window.scene = new_scene
checks = {}
union_trees = []
for no in made:
    me = no.data
    union_trees.append((no.name, BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])))
for lobe, fjs in BRONCHI.items():
    pts = []
    for fj in fjs:
        path = os.path.join(PARTOF, fj + '.obj')
        if not os.path.exists(path):
            continue
        before = set(bpy.data.objects)
        bpy.ops.wm.obj_import(filepath=path, forward_axis='Y', up_axis='Z', global_scale=0.001)
        for ob in [x for x in bpy.data.objects if x not in before and x.type == 'MESH']:
            pts += [ob.matrix_world @ v.co for v in ob.data.vertices]
            bpy.data.objects.remove(ob, do_unlink=True)
    if not pts:
        continue
    step = max(1, len(pts) // 2000)
    sample = pts[::step]
    own = next((t for n, t in union_trees if n == lobe), None)
    in_own = sum(1 for p in sample if own and inside(own, p))
    in_any = sum(1 for p in sample if any(inside(t, p) for _, t in union_trees))
    checks[lobe] = {'bp3d_elements': fjs, 'samples': len(sample), 'inside_same_lobe_pct': round(100 * in_own / len(sample), 1),
                    'inside_any_lobe_pct': round(100 * in_any / len(sample), 1)}
rep['alignment_check'] = {'method': 'BodyParts3D 기관지 가지 정점이 Z-Anatomy 폐엽 메시(평행 이동 후) 안에 있는 비율. 높을수록 좌표가 맞는다. 해부학 검증이 아니다.', 'lobes': checks}

root = bpy.data.objects.new('za_lung_lobes', None)
new_scene.collection.objects.link(root)
for o in made:
    o.parent = root
for o in new_scene.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=False, use_selection=True, export_animations=False)
rep['file'] = OUT
rep['bytes'] = os.path.getsize(OUT)
rep['license'] = 'CC BY-SA 4.0 (Z-Anatomy). Z-Anatomy attribution also lists BodyParts3D (CC-BY-SA 2.1 Japan) as a model source.'
json.dump(rep, open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('[za-lungs]', json.dumps({k: (v if isinstance(v, str) else v.get('triangles')) for k, v in rep['objects'].items()}), json.dumps(checks), rep['bytes'])
