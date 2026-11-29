# STEP 05-C 미세 구조 모델 공장 실행기 (Blender 내장 Python, 개발 도구 · 수업 범위 밖)
# 실행: blender --background --factory-startup --python tools/blender/micro/factory.py -- <job.json>
#   job = {"kind": "cells"|"organelles"|"assemblies"|"molecules", "items": [...], "out_root": ..., "report": ...}
# 모델마다 GLB + 사이드카(인스턴스 행렬) + 보고(매개변수·seed·버전·삼각형·부품)를 남긴다. 같은 job = 같은 결과.
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

import lib  # noqa: E402
import cells  # noqa: E402

FACTORY_VERSION = '05c-1'


def part_report(parts):
    out = []
    for key, o in parts.items():
        if o is None or o.type != 'MESH':
            continue
        out.append({'part': key, 'node': o.name, 'triangles': sum(len(p.vertices) - 2 for p in o.data.polygons)})
    return out


def scale_all(s):
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.data.transform(Matrix.Scale(s, 4))
            o.matrix_basis = Matrix.Identity(4)


def build_cell_model(item, out_root):
    lib.reset()
    seed = item.get('seed', 1)
    parts = cells.build(item['id'], item, seed)
    um_per_m = item.get('um_per_m', 10.0)
    scale_all(1.0 / um_per_m)
    root = lib.empty(item['id'])
    for o in parts.values():
        if o.parent is None:
            o.parent = root
        o['part'] = [k for k, v in parts.items() if v is o][0]
    path = os.path.join(out_root, 'cells', item['id'] + '.glb')
    lib.export_glb(path)
    return {'id': item['id'], 'file': os.path.relpath(path, out_root).replace('\\', '/'), 'seed': seed, 'um_per_m': um_per_m,
            'parts': part_report(parts), 'triangles': lib.tri_count(), 'file_size': os.path.getsize(path)}


def main():
    job = json.load(open(sys.argv[sys.argv.index('--') + 1], encoding='utf-8'))
    out_root = job['out_root']
    reports = []
    t0 = time.time()
    for item in job['items']:
        t = time.time()
        try:
            if job['kind'] == 'cells':
                r = build_cell_model(item, out_root)
            else:
                import builders   # 조직·기능 단위·세포소기관·막·분자 (builders.py)
                r = builders.build(job['kind'], item, out_root)
            r['seconds'] = round(time.time() - t, 2)
            r['factory_version'] = FACTORY_VERSION
            reports.append(r)
            print(f"[micro] {item['id']}: {r['triangles']} tri · {r['file_size']} B · {r['seconds']} s", flush=True)
        except Exception as err:   # noqa: BLE001 — 개발 도구: 실패 기록 후 계속
            reports.append({'id': item['id'], 'error': str(err), 'trace': traceback.format_exc(limit=4)})
            print(f"[micro] FAIL {item['id']}: {err}", flush=True)
    lib.write_json(job['report'], {'kind': job['kind'], 'factory_version': FACTORY_VERSION, 'blender': bpy.app.version_string,
                                   'seconds': round(time.time() - t0, 1), 'models': reports})


main()
