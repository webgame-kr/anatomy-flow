# STEP 05-F 보고 자료 생성(개발 도구): 모델 감사표·전후 비교 그림·벤치마크·라이선스·카메라 레지스트리. 숫자는 측정 파일에서 읽는다.
import csv
import glob
import json
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEV = os.path.join(ROOT, 'docs', 'development')
W = os.path.join(ROOT, 'tools', 'out', 'b05f')
J = lambda *p: json.load(open(os.path.join(*p), encoding='utf-8'))  # noqa: E731


def write(n, lines):
    open(os.path.join(DEV, n), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')


def audit():
    before = {(r['file'], r['node']): r for r in J(W, 'geometry.json') if not r.get('error')}
    after = {(r['file'], r['node']): r for r in J(W, 'geometry2.json') if not r.get('error')}
    S = J(ROOT, 'content', 'anatomy', 'atlas', 'structures.json')['structures']
    byobj = {}
    for s in S:
        if s['kind'] == 'model':
            for o in s['objects']:
                byobj[(o['asset_id'], o['node'])] = s['anatomical_id']
    rows, cnt = [], {}
    for k, r in sorted(after.items()):
        p = []
        b = before.get(k)
        if r['closed'] and r['signed_volume'] < 0:
            p.append('GEOMETRY_PROBLEM:FLIPPED')
        if r['nonmanifold_edges']:
            p.append('GEOMETRY_PROBLEM:NONMANIFOLD')
        if r['degenerate_faces']:
            p.append('GEOMETRY_PROBLEM:DEGENERATE')
        if r['inconsistent_edges']:
            p.append('GEOMETRY_PROBLEM:INCONSISTENT_WINDING')
        if r['open_edges']:
            p.append('GEOMETRY_PROBLEM:OPEN_SURFACE')
        if r['tris'] < 200 and r['size_m'] > .03:
            p.append('GEOMETRY_PROBLEM:LOW_DENSITY')
        fixed = 'FLIPPED_FACES_FIXED' if b and b['closed'] and b['signed_volume'] < 0 and r['signed_volume'] > 0 else ''
        asset = os.path.splitext(os.path.basename(r['file']))[0]
        rows.append([byobj.get((asset, r['node']), ''), asset, r['node'], r['tris'], r['open_edges'], r['nonmanifold_edges'], r['degenerate_faces'], r['inconsistent_edges'], 'Y' if r['closed'] else 'N', r['size_m'], ';'.join(p) or 'OK', fixed])
        for x in p or ['OK']:
            cnt[x] = cnt.get(x, 0) + 1
        if fixed:
            cnt[fixed] = cnt.get(fixed, 0) + 1
    with open(os.path.join(DEV, 'ANATOMICAL_MODEL_QUALITY_AUDIT.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        c = csv.writer(f)
        c.writerow(['anatomical_id', 'asset_id', 'node', 'triangles', 'open_edges', 'nonmanifold_edges', 'degenerate_faces', 'inconsistent_edges', 'closed', 'size_m', 'problems', 'fixed_in_05f'])
        c.writerows(rows)
    return len(rows), cnt


def before_after():
    T = {'01': '전신 정면', '02': '근육 뒷면', '03': '골격', '04': '가슴 근육', '05': '내부 장기', '06': '심장', '07': '심장 단면', '08': '허파', '09': '콩팥과 혈관', '10': '뇌', '11': '간', '12': '몸통 단면', '13': '폐포', '14': '네프론', '15': '콩팥소체', '16': '피부', '17': '뉴런', '18': '시냅스', '19': '근절', '20': '세포막', '21': '죽상경화', '22': '상처치유', '23': '간세포', '24': '헤모글로빈', '25': '고스트', '26': '학습 화면'}
    out = []
    for n, ko in T.items():
        b = glob.glob(os.path.join(W, 'before', n + '-*.png'))
        a = glob.glob(os.path.join(W, 'after', n + '-*.png'))
        if not a or not b:
            continue
        im = Image.new('RGB', (1220, 590), 'white')
        for i, f in enumerate((b[0], a[0])):
            x = Image.open(f).convert('RGB')
            x = x.crop((290, 48, 1100, 815)) if n != '26' else x.crop((230, 48, 1200, 815))
            x = x.resize((606, int(x.height * 606 / x.width)))
            im.paste(x.crop((0, 0, 606, 574)), (i * 612, 16))
        fn = f'step05f-{n}.jpg'
        im.save(os.path.join(DEV, 'img', fn), quality=82)
        out.append((n, ko, fn))
    for f in glob.glob(os.path.join(W, 'after', '*.png')):
        b = os.path.basename(f)[:-4]
        if b.startswith('m-') or b[:2] in ('27', '28', '29', '30'):
            x = Image.open(f).convert('RGB')
            if x.width == 1440 and not b.startswith('30'):
                x = x.crop((290, 48, 1100, 815))
            x.save(os.path.join(DEV, 'img', f'step05f-{b}.jpg'), quality=82)
    return out


def main():
    n, cnt = audit()
    ba = before_after()
    R = {r['name']: r for r in J(W, 'bench', 'results.json')['results']}
    M = [('full', '첫 화면(전신)'), ('torso_section_all', '가슴, 9개 레이어'), ('all_systems', '모든 계통'), ('heart', '심장 격리'), ('nephron', '네프론')]
    L = ['# 그래픽 벤치마크 (STEP 05-F)', '', '환경: 개발 PC(Intel Arc 140V, Core Ultra 7 258V, 32 GB), 헤드리스 Edge 158, GPU 사용, 1440×900(픽셀 비율 1), 로컬 서버. **모바일 기기 성능이 아니다(NOT TESTED).** off = 개선 전 그래픽(`?visual=off`).', '',
         '| 장면 | 품질 | fps(60 상한) | 평균 프레임 | 95% 프레임 | 그리기 호출 | 삼각형 | 텍스처 | 준비 |', '|---|---|---|---|---|---|---|---|---|']
    for k, ko in M:
        for q in ('off', 'low', 'medium', 'high', 'ultra'):
            p = R[f'{q}-{k}']['perf']
            L.append(f"| {ko} | {q} | {p['fps']} | {p['frame_ms_avg']} ms | {p['frame_ms_p95']} ms | {p['draw_calls']:,} | {p['triangles']:,} | {p['textures']} | {R[f'{q}-{k}']['load_ms'] / 1000:.1f} s |")
    L += ['', '- 측정마다 흔들림이 있다(같은 장면에서 수 fps). 2,000개 넘는 그리기 호출이 있는 장면의 프레임 저하는 개선 전(off)에도 있었다.', '- High의 추가 비용: 합성 패스 2회(그리기 호출 +2). Ultra는 그림자 때문에 삼각형이 약 2배다.', '- 반복 Preset·품질·선택·시연 전환 뒤 GPU 자원 증가 없음(`tests/visual-scenarios.js`).', '- Auto는 Ultra로 올라가지 않는다. 휴대폰 크기에서는 medium(후처리 없음)으로 시작한다.']
    write('GRAPHICS_BENCHMARK_REPORT.md', L)
    write('VISUAL_BEFORE_AFTER_REPORT.md', ['# 개선 전후 화면 (STEP 05-F)', '', '같은 주소·해상도(1440×900)·카메라에서 찍었다. 왼쪽이 개선 전, 오른쪽이 개선 후다(`tools/validation/visual-jobs.py`).', '개선 전 화면은 `?visual=off`로 다시 볼 수 있다(모델 수정분 제외).', ''] + [f'## {ko}\n\n![{ko}](img/{fn})\n' for _, ko, fn in ba])
    lic = [['asset', 'type', 'source', 'license', 'files', 'note'],
           ['medical material shaders', 'shader', 'NURSE FLOW (직접 제작)', 'CC-BY-4.0 (프로젝트 제작)', 'js/visual/medical-material.js', '외부 텍스처 없음'],
           ['post processing', 'shader', 'NURSE FLOW (직접 제작)', 'CC-BY-4.0 (프로젝트 제작)', 'js/visual/post-processing.js', ''],
           ['RoomEnvironment', 'environment', 'three.js r160 examples', 'MIT', 'CDN', '실행 중 생성, HDRI 파일 없음'],
           ['BodyParts3D library', 'geometry', 'DBCLS', 'CC BY 4.0', 'assets/anatomy/library (bp3d-*)', '05-F 형상 변경 없음'],
           ['Z-Anatomy supplement', 'geometry', 'Z-Anatomy', 'CC BY-SA 4.0', 'assets/anatomy/library/za, regulation/za-nerves-thyroid.glb', '05-F: 뒤집힌 면 방향만 수정(파생물 동일 라이선스)'],
           ['fu.kidney_section', 'geometry', 'NURSE FLOW 절차 모델', 'CC-BY-4.0 (프로젝트 제작)', 'assets/anatomy/micro/functional-units/fu.kidney_section.glb', '강의 그림은 형태 참고만, 이미지·텍스처로 쓰지 않음']]
    with open(os.path.join(DEV, 'VISUAL_ASSET_LICENSE_REGISTRY.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f).writerows(lic)
    sc = J(ROOT, 'content', 'anatomy', 'atlas', 'scene.json')
    learn = J(ROOT, 'content', 'anatomy', 'atlas', 'learning.json')
    cam = {'version': 1, 'note': 'Atlas 카메라 프리셋 모음(원본: scene.json views·directions, learning.json focus_dir)', 'modes': ['free_orbit', 'organ_focus', 'anatomical_views', 'cross_section(현재 시점으로 자르기)', 'follow_actor(Play)', 'path_guided(경로 탐색 카메라 따라가기)', 'micro_scene', 'back(이전 위치)'],
           'views': [{'id': v['id'], 'name_ko': v['name_ko'], 'direction': v.get('direction'), 'box': v.get('box')} for v in sc['views']], 'directions': sc['directions'] + [{'id': 'bottom', 'name_ko': '아래쪽'}],
           'organs': [{'ids': o['ids'], 'title': o['title'], 'direction': o.get('focus_dir')} for o in learn['organs']]}
    for p in (os.path.join(DEV, 'CAMERA_PRESET_REGISTRY.json'), os.path.join(ROOT, 'content', 'visual', 'camera-presets.json')):
        json.dump(cam, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print(n, cnt, len(ba))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
