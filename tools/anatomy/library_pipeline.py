# STEP 05-B: 전신 모델 라이브러리 전체 다시 만들기 (개발 도구, 수업 범위 밖)
# 실행: python tools/anatomy/library_pipeline.py [--with-blender]
#   --with-blender: BodyParts3D 패키지 변환(바뀐 것만)과 Z-Anatomy 추출까지 실행(수 분). 없으면 데이터 단계만.
# 순서: library_plan → (library_build → za_candidates_dump → za_supplement → za_library_extract) → make_atlas → library_register
#       → make_asset_manifest → merge_catalogs → validate_registry → build_search_index → generate_coverage → resolve_requirements → library_coverage
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
ZA = os.path.join(ROOT, 'raw-models', 'z-anatomy', 'extracted', 'Z-Anatomy', 'Startup.blend')
PY = [sys.executable]


def run(cmd):
    print('>>', ' '.join(os.path.relpath(c, ROOT) if os.path.isabs(c) and c.startswith(ROOT) else c for c in cmd), flush=True)
    r = subprocess.run(cmd, cwd=ROOT, env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
    if r.returncode != 0:
        raise SystemExit(f'실패: {cmd}')


def main():
    blender = '--with-blender' in sys.argv
    a = os.path.join(ROOT, 'tools', 'anatomy')
    run(PY + [os.path.join(a, 'library_plan.py'), '--extract'])
    if blender:
        run(PY + [os.path.join(a, 'library_build.py'), '--jobs', '4'])
        run([BLENDER, '--background', '--factory-startup', '--disable-autoexec', ZA, '--python',
             os.path.join(ROOT, 'tools', 'blender', 'za_candidates_dump.py'), '--', os.path.join(ROOT, 'tools', 'out', 'b05', 'za_candidates.json')])
        run(PY + [os.path.join(a, 'za_supplement.py')])
        run([BLENDER, '--background', '--factory-startup', '--disable-autoexec', ZA, '--python',
             os.path.join(ROOT, 'tools', 'blender', 'za_library_extract.py'), '--',
             os.path.join(ROOT, 'tools', 'asset-processing', 'specs', 'za-library.json'), os.path.join(ROOT, 'assets', 'anatomy', 'library', 'za'),
             os.path.join(ROOT, 'tools', 'out', 'b05', 'za_library_report.json'), os.path.join(ROOT, 'raw-models', 'bodyparts3d', 'extracted', 'isa')])
    for t in ['make_atlas', 'library_register']:
        run(PY + [os.path.join(a, t + '.py')])
    run(PY + [os.path.join(ROOT, 'tools', 'content', 'make_asset_manifest.py')])
    for t in ['merge_catalogs', 'validate_registry', 'build_search_index', 'generate_coverage', 'resolve_requirements', 'library_coverage']:
        run(PY + [os.path.join(a, t + '.py')])
    print('done')


if __name__ == '__main__':
    main()
