# STEP 05-F 모델 형상 감사 (개발 도구): GLB를 노드별로 열어 메시 품질을 잰다. 원본·GLB를 고치지 않는다.
# 실행: blender --background --factory-startup --python geometry_audit.py -- <repo root> <out.json>
# 법선 방향 판정: 닫힌 메시의 부호 있는 부피(<0이면 뒤집힘). 열린 메시는 판정하지 않는다(INCONCLUSIVE).
import glob
import json
import os
import sys

import bmesh
import bpy

root, out = sys.argv[sys.argv.index('--') + 1:][:2]
rows = []
files = sorted(glob.glob(os.path.join(root, 'assets', 'anatomy', 'library', '**', '*.glb'), recursive=True)
               + glob.glob(os.path.join(root, 'assets', 'anatomy', '*', '*.glb')))
for f in files:
    rel = os.path.relpath(f, root).replace('\\', '/')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.ops.import_scene.gltf(filepath=f)
    except Exception as e:  # noqa: BLE001
        rows.append({'file': rel, 'node': None, 'error': str(e)[:200]})
        continue
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        n0 = len(bm.verts)
        # Draco·법선 분할로 나뉜 정점을 위치로 합쳐야 실제 열린 가장자리를 알 수 있다
        ext = max(o.dimensions) or 1
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=ext * 1e-5)
        open_e = sum(1 for e in bm.edges if len(e.link_faces) == 1)
        multi = sum(1 for e in bm.edges if len(e.link_faces) > 2)
        degen = sum(1 for fc in bm.faces if fc.calc_area() < (ext * 1e-6) ** 2)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        bad_orient = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
        vol = bm.calc_volume(signed=True)
        sharp = sum(1 for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1.2)
        tris = sum(len(fc.verts) - 2 for fc in bm.faces)
        rows.append({'file': rel, 'node': o.name, 'tris': tris, 'verts': len(bm.verts), 'split_verts': n0, 'open_edges': open_e, 'nonmanifold_edges': multi,
                     'degenerate_faces': degen, 'loose_verts': loose, 'inconsistent_edges': bad_orient, 'signed_volume': vol, 'closed': open_e == 0 and multi == 0,
                     'sharp_edge_ratio': round(sharp / max(1, len(bm.edges)), 4), 'size_m': round(ext, 5), 'scale': [round(x, 4) for x in o.matrix_world.to_scale()],
                     'has_uv': bool(o.data.uv_layers)})
        bm.free()
    print('[audit]', rel, len(rows), flush=True)
json.dump(rows, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
