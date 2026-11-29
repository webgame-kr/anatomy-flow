# STEP 05-B: 전신 모델 라이브러리 일괄 변환 실행기 (개발 도구, 수업 범위 밖)
#
# library_plan.py 결과를 읽어 패키지별 Blender 변환을 실행한다.
#   - 변경 감지: 패키지 입력 해시(element ID·CRC·재질·변환 스크립트 해시)가 같고 GLB가 있으면 다시 변환하지 않는다.
#   - 여러 Blender 프로세스를 동시에 돌릴 수 있다(--jobs). 실패 패키지·element는 build_state.json 에 남는다.
# 실행: python tools/anatomy/library_build.py [--jobs 3] [--only 정규식] [--force]
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
OUT = os.path.join(ROOT, 'tools', 'out', 'b05')
PLAN = os.path.join(OUT, 'library_plan.json')
STATE = os.path.join(OUT, 'build_state.json')
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
SCRIPT = os.path.join(ROOT, 'tools', 'blender', 'bp3d_library_glb.py')
ASSET_ROOT = 'assets/anatomy/library'


def package_file(p):
    return f"{p['system'].replace('_immune', '')}/{p['package_id']}.glb"


def input_hash(p, rows, materials, script_hash):
    h = hashlib.sha256(script_hash.encode())
    for f in p['elements']:
        r = rows[f]
        h.update(f"{f}:{r['zip_crc32']}:{r['tissue']}:{r['anatomical_id']}".encode())
    for k in sorted({rows[f]['tissue'] for f in p['elements']}):
        h.update(json.dumps(materials[k], sort_keys=True).encode())
    return h.hexdigest()[:16]


def run_batch(idx, pkgs, plan, rows):
    batch = {'extracted_dir': os.path.join(ROOT, 'raw-models', 'bodyparts3d', 'extracted', 'isa'), 'scale': 0.001,
             'output_root': os.path.join(ROOT, ASSET_ROOT), 'draco': True, 'materials': plan['materials'],
             'report_path': os.path.join(OUT, f'batch_{idx}_report.json'), 'packages': []}
    for p in pkgs:
        batch['packages'].append({'package_id': p['package_id'], 'file': package_file(p), 'input_hash': p['input_hash'],
                                  'elements': [{'file_id': f, 'material': rows[f]['tissue'], 'concept_id': rows[f]['concept_id'],
                                                'anatomical_id': rows[f]['anatomical_id'], 'name_en': rows[f]['name_en'],
                                                'bounds_mm': rows[f]['bounds_mm'], 'vertices': rows[f]['vertices'],
                                                'triangles_obj': rows[f]['triangles_obj']} for f in p['elements']]})
    bpath = os.path.join(OUT, f'batch_{idx}.json')
    common.jdump(bpath, batch)
    t0 = time.time()
    logf = open(os.path.join(OUT, f'batch_{idx}.log'), 'w', encoding='utf-8')
    proc = subprocess.run([BLENDER, '--background', '--factory-startup', '--python', SCRIPT, '--', bpath],
                          stdout=logf, stderr=subprocess.STDOUT)
    logf.close()
    reps = []
    if os.path.exists(batch['report_path']):
        reps = common.jload(batch['report_path'])['reports']
    print(f'batch {idx}: {len(pkgs)} packages · exit {proc.returncode} · {time.time() - t0:.0f} s', flush=True)
    return reps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--only', default=None)
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()
    plan = common.jload(PLAN)
    rows = plan['elements']
    script_hash = common.sha256(SCRIPT)[:16]
    state = common.jload(STATE) if os.path.exists(STATE) else {'packages': {}}
    todo = []
    for p in plan['packages']:
        p['input_hash'] = input_hash(p, rows, plan['materials'], script_hash)
        if args.only and not re.search(args.only, p['package_id']):
            continue
        prev = state['packages'].get(p['package_id'])
        out = os.path.join(ROOT, ASSET_ROOT, package_file(p))
        if not args.force and prev and prev.get('input_hash') == p['input_hash'] and os.path.exists(out) and 'error' not in prev:
            continue
        todo.append(p)
    print(f'packages {len(plan["packages"])} · to build {len(todo)} · jobs {args.jobs}')
    if todo:
        # 큰 것부터 나눠 담아 작업 시간을 고르게
        todo.sort(key=lambda p: -p['triangles_obj'])
        bins = [[] for _ in range(max(1, min(args.jobs, len(todo))))]
        load = [0] * len(bins)
        for p in todo:
            i = load.index(min(load))
            bins[i].append(p)
            load[i] += p['triangles_obj'] + 20000
        with ThreadPoolExecutor(max_workers=len(bins)) as ex:
            results = list(ex.map(lambda a: run_batch(a[0], a[1], plan, rows), enumerate(bins)))
        for reps in results:
            for r in reps:
                state['packages'][r['package_id']] = r
        built = {p['package_id'] for p in todo}
        for pid in built:
            if pid not in state['packages']:
                state['packages'][pid] = {'package_id': pid, 'error': 'Blender 보고서 없음 (프로세스 실패)'}
    # 계획에서 사라진 패키지는 상태에서 지운다(파일은 지우지 않음 → 보고서에 기록)
    valid = {p['package_id'] for p in plan['packages']}
    stale = [k for k in state['packages'] if k not in valid]
    for k in stale:
        state['packages'].pop(k)
    state['stale_removed'] = stale
    # 이 도구가 만든 BodyParts3D 패키지 중 계획에서 사라진 GLB는 지운다(za/ 폴더와 다른 자산은 건드리지 않음)
    keep = {os.path.normpath(os.path.join(ROOT, ASSET_ROOT, package_file(p))) for p in plan['packages']}
    removed = []
    for dirpath, _, files in os.walk(os.path.join(ROOT, ASSET_ROOT)):
        if os.path.basename(dirpath) == 'za':
            continue
        for fn in files:
            fp = os.path.normpath(os.path.join(dirpath, fn))
            if fn.startswith('bp3d-') and fn.endswith('.glb') and fp not in keep:
                os.remove(fp)
                removed.append(os.path.relpath(fp, ROOT).replace('\\', '/'))
    state['stale_files_deleted'] = removed
    if removed:
        print('deleted stale package files:', removed)
    state['updated'] = common.TODAY
    common.jdump(STATE, state)
    ok = [r for r in state['packages'].values() if 'error' not in r]
    print(f"ok {len(ok)} · failed packages {len(state['packages']) - len(ok)} · failed elements {sum(len(r['elements_failed']) for r in ok)}")
    print(f"total size {sum(r['file_size'] for r in ok) / 1e6:.1f} MB · tris {sum(r['triangles'] for r in ok):,}")


if __name__ == '__main__':
    main()
