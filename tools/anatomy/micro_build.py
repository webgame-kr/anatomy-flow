# STEP 05-C: 미세 구조 모델 일괄 생성 (개발 도구, 수업 범위 밖)
# 실행: python tools/anatomy/micro_build.py [--only 정규식] [--kinds cells,organelles,membrane,tissues,units,molecules]
# - 종류별 Blender 작업(tools/blender/micro/factory.py)을 병렬로 돌리고, GLB에 GPU 인스턴싱(EXT_mesh_gpu_instancing)을 붙인다.
# - 보고: tools/out/b05c/<kind>_report.json (매개변수·seed·버전·삼각형·부품·인스턴스·Anchor)
# - 원본 분자 좌표: raw-data/pdb (Git 제외, 사용자 승인 후 다운로드). 웹용 GLB만 assets/anatomy/micro/에 둔다.
import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import micro_instancer  # noqa: E402

ROOT = common.ROOT
OUT = os.path.join(ROOT, 'tools', 'out', 'b05c')
ASSETS = os.path.join(ROOT, 'assets', 'anatomy', 'micro')
SPEC = os.path.join(ROOT, 'tools', 'anatomy', 'micro')
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
FACTORY = os.path.join(ROOT, 'tools', 'blender', 'micro', 'factory.py')
PDB = os.path.join(ROOT, 'raw-data', 'pdb')
CATEGORY = {'organelles': 'organelles', 'membrane': 'membranes', 'tissues': 'tissues', 'units': 'functional-units', 'molecules': 'molecules'}


def items_for(kind, specs, cells, asm=None):
    if kind == 'cells':
        out = []
        for i, c in enumerate(cells['cells']):
            it = dict(c)
            it['seed'] = 1000 + i
            it['um_per_m'] = c.get('um_per_m') or (10.0 if c['size_um'] <= 40 else 50.0)
            out.append(it)
        return out
    if kind == 'molecules':
        out = []
        for m in specs['molecules']:
            if m.get('pdb'):
                out.append({**m, 'type': 'protein', 'path': os.path.join(PDB, 'entries', m['pdb'] + '.cif.gz'), 'a_per_m': 10.0, 'surface': True,
                            'surface_mat': {'channel': 'channel', 'pump': 'pump', 'transporter': 'transporter', 'hormone': 'granule_pale', 'immune': 'lymphocyte_zone',
                                            'receptor': 'receptor', 'enzyme': 'gland', 'contractile': 'actin', 'protein': 'rbc'}.get(m.get('group'), 'receptor')})
            else:
                out.append({**m, 'type': 'small', 'path': os.path.join(PDB, 'ccd', m['ccd'] + '.cif'), 'a_per_m': 1.0})
        return out
    key = {'organelles': 'organelles', 'membrane': 'membrane', 'tissues': 'tissues', 'units': 'units'}[kind]
    out = []
    for it in specs[key]:
        it = dict(it)
        it['category'] = CATEGORY[kind]
        if it.get('builder') == 'assembly':
            it['assembly'] = asm['assemblies'][it['id']]     # Tissue Assembly System: JSON 사양만으로 장면
        if kind == 'membrane':
            it['proteins'] = [{**p, 'path': os.path.join(PDB, 'entries', p['pdb'] + '.cif.gz')} for p in it['proteins']]
        out.append(it)
    return out


def run(kind, items, tag):
    job = {'kind': kind if kind in ('cells', 'molecules') else 'assemblies', 'items': items, 'out_root': ASSETS.replace('\\', '/'),
           'report': os.path.join(OUT, f'job_{tag}_report.json').replace('\\', '/')}
    jp = os.path.join(OUT, f'job_{tag}.json')
    common.jdump(jp, job)
    t0 = time.time()
    log = open(os.path.join(OUT, f'{tag}.log'), 'w', encoding='utf-8')
    subprocess.run([BLENDER, '--background', '--factory-startup', '--python', FACTORY, '--', jp], stdout=log, stderr=subprocess.STDOUT)
    log.close()
    rep = common.jload(job['report']) if os.path.exists(job['report']) else {'models': [{'id': i['id'], 'error': 'no report'} for i in items]}
    # GPU 인스턴싱 붙이기
    for r in rep['models']:
        if 'error' in r or not r.get('sidecar'):
            continue
        side = os.path.join(ASSETS, r['sidecar'])
        lists = common.jload(side)
        if lists:
            done, missing = micro_instancer.patch(os.path.join(ASSETS, r['file']), lists)
            r['instanced_nodes'] = done
            r['instancing_missing'] = missing
            r['file_size'] = os.path.getsize(os.path.join(ASSETS, r['file']))
        os.remove(side)            # 사이드카는 GLB에 들어갔으므로 배포하지 않는다
        r.pop('sidecar', None)
    common.jdump(job['report'], rep)
    ok = sum(1 for r in rep['models'] if 'error' not in r)
    print(f'{tag}: {ok}/{len(items)} ok · {time.time() - t0:.0f} s', flush=True)
    for r in rep['models']:
        if 'error' in r:
            print('   FAIL', r['id'], r['error'][:200])
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kinds', default='cells,organelles,membrane,tissues,units,molecules')
    ap.add_argument('--only', default=None)
    a = ap.parse_args()
    specs = common.jload(os.path.join(SPEC, 'model_specs.json'))
    cells = common.jload(os.path.join(SPEC, 'cell_specs.json'))
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    for kind in a.kinds.split(','):
        items = items_for(kind, specs, cells, common.jload(os.path.join(SPEC, 'assembly_specs.json')))
        if a.only:
            items = [i for i in items if re.search(a.only, i['id'])]
        if not items:
            continue
        if kind in ('units', 'tissues') and len(items) > 6 and not a.only:
            half = len(items) // 2
            jobs += [(kind, items[:half], kind + '_a'), (kind, items[half:], kind + '_b')]
        else:
            jobs.append((kind, items, kind))
    with ThreadPoolExecutor(max_workers=4) as ex:
        reps = list(ex.map(lambda j: run(*j), jobs))
    # 같은 종류의 나뉜 보고를 합친다(부분 실행이면 이전 보고와 합침)
    merged = {}
    for (kind, _, tag), rep in zip(jobs, reps):
        merged.setdefault(kind, []).extend(rep['models'])
    for kind, models in merged.items():
        path = os.path.join(OUT, f'{kind}_report.json')
        old = common.jload(path)['models'] if os.path.exists(path) and a.only else []
        keep = {m['id']: m for m in old}
        for m in models:
            keep[m['id']] = m
        common.jdump(path, {'kind': kind, 'models': list(keep.values())})


if __name__ == '__main__':
    main()
