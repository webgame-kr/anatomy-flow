# STEP 05-E Atlas 확보율 측정 + 공개 파일 검사 + ATLAS_MODEL_GAPS.md · PUBLIC_ASSET_AUDIT.md (개발 도구)
# 수치마다 분모와 기준 범위를 적는다. 검색 결과에 있다는 것과 3D로 볼 수 있다는 것을 구분한다.
import csv
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
DEV = os.path.join(ROOT, 'docs', 'development')


def J(*p):
    return json.load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def audit_public():
    # 배포 대상 = git이 추적하는 파일 + 추적 예정 파일(.gitignore에 걸리지 않는 새 파일)
    out = subprocess.run(['git', '-c', 'core.quotepath=false', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout.split('\n')
    files = [f for f in out if f]
    bad_dir = [f for f in files if re.match(r'(references|raw-data|raw-models|tools/out|assets/test-models)/', f) and not f.endswith('.gitkeep')]
    bad_ext = [f for f in files if re.search(r'\.(pdf|pptx?|hwpx?|docx?|m4a|mp3|wav|mp4|blend|zip|7z|obj)$', f, re.I)]
    leak = []
    aliases = {}
    p = os.path.join(ROOT, 'references', 'nursing', 'analysis', 'REF_ALIASES.json')
    names = []
    if os.path.exists(p):
        aliases = json.load(open(p, encoding='utf-8'))['aliases']
        names = [os.path.basename(a['file']) for a in aliases.values()]
    for f in files:
        if not re.search(r'\.(json|md|csv|js|html|py|css|txt)$', f):
            continue
        try:
            t = open(os.path.join(ROOT, f), encoding='utf-8').read()
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        for n in names:
            if n in t:
                leak.append((f, n))
    html = [f for f in files if f.endswith('.html')]
    return {'files': len(files), 'bad_dir': bad_dir, 'bad_ext': bad_ext, 'filename_mentions': leak, 'html': html, 'aliases_checked': len(names)}


def main():
    S = J('content', 'anatomy', 'atlas', 'structures.json')['structures']
    scene = J('content', 'anatomy', 'atlas', 'scene.json')
    L = J('content', 'anatomy', 'atlas', 'learning.json')
    micro = J('content', 'anatomy', 'micro', 'index.json')['models']
    graph = J('content', 'anatomy', 'connectivity', 'runtime', 'graph.json')
    rel = J('content', 'anatomy', 'connectivity', 'runtime', 'relations.json')['relations']
    reg = J('content', 'anatomy', 'registry', 'manifest.json')
    total_reg = J('content', 'anatomy', 'registry', 'search-index', 'meta.json')['total_rows']
    asset_files = {a['asset_id']: a['url'] for a in scene['assets']}
    exists = {k: os.path.exists(os.path.join(ROOT, u)) for k, u in asset_files.items()}
    model = [s for s in S if s['objects']]
    observable = [s for s in model if all(exists.get(a) for a in s['asset_ids'])]
    leaf = [s for s in S if s['kind'] == 'model' and s['objects']]
    selectable = [s for s in leaf if s.get('selectable', True)]
    ko = [s for s in S if s.get('name_ko_status') != 'TRANSLATION_NEEDED']
    ids = {s['anatomical_id'] for s in S}
    in_graph = [i for i in ids if i in graph['nodes']]
    has_rel = [i for i in ids if any(not r[9] for r in rel.get(i, []))]
    micro_parents = {p[6:] for m in micro for p in (m.get('parents') or []) if p.startswith('atlas:')}
    organs = L['organs']
    lesson_organs = [o for o in organs if any(L['mechanisms'][m]['lesson'] for m in o['mechanisms'])]
    # 내부 구조를 하위로 나눠 볼 수 있는 주요 장기(교재 카드 장기 기준): Atlas 하위 구조가 2개 이상
    by = {s['anatomical_id']: s for s in S}

    def leaves(i, seen=None):
        seen = seen or set()
        n = 0
        for c in by.get(i, {}).get('children', []):
            if c in seen:
                continue
            seen.add(c)
            s = by.get(c)
            if s:
                n += 1 if s['kind'] == 'model' else leaves(c, seen)
        return n
    internal = []
    for o in organs:
        # 좌우 쌍은 한쪽의 하위 구조만 센다(좌·우 콩팥 2개를 내부 구조로 세지 않음)
        side = [i for i in o['ids'] if by[i].get('laterality') in ('LEFT', 'RIGHT')]
        n = max([leaves(i) for i in (side or o['ids'])] + [0])
        o_micro = len(o['micro'])
        internal.append((o['title'], n, o_micro))
    with open(os.path.join(DEV, 'ANATOMY_STRUCTURE_AUDIT.csv'), encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    col = {k: next((c for c in rows[0] if re.search(p, c, re.I)), None) for k, p in {'res': 'result|결과', 'act': 'action|조치', 'struct': 'structure|구조', 'model': 'model|모델', 'note': 'note|비고'}.items()}
    missing = [r for r in rows if any('NOT_MADE' in str(v) or 'NOT_FIXED' in str(v) for v in r.values())]
    checked = [r for r in rows if not any('SOURCE_INSUFFICIENT' in str(v) for v in r.values())]
    metrics = [
        ('registered_structures', '등록된 전체 해부학 구조', total_reg, None, '전신 해부학 Registry(모델 없는 개념 포함)'),
        ('model_structures', '실제 3D 모델이 있는 Atlas 구조', len(model), total_reg, '등록된 전체 구조(Atlas 구조는 모델이 있는 것 위주로 만든 목록)'),
        ('observable_in_browser', '브라우저에서 불러와 볼 수 있는 구조(모델 파일 존재 확인)', len(observable), len(S), 'Atlas 구조 목록'),
        ('selectable_leaf', '독립 선택 가능한 개별 구조', len(selectable), len(leaf), 'Atlas 개별 모델 구조'),
        ('korean_named', '한글 이름이 확정된 구조', len(ko), len(S), 'Atlas 구조 목록'),
        ('organs_with_internal', '하위 구조 2개 이상으로 나눠 볼 수 있는 주요 장기', sum(1 for _, n, _m in internal if n >= 2), len(organs), '교재 요약 카드가 있는 주요 장기'),
        ('connectivity_structures', '연결 관계가 있는 Atlas 구조', len(has_rel), len(S), 'Atlas 구조 목록'),
        ('route_structures', '경로 탐색 그래프에 있는 Atlas 구조', len(in_graph), len(S), 'Atlas 구조 목록'),
        ('micro_zoom', '미세 구조로 이어지는 Atlas 구조', len(micro_parents & ids), len(S), 'Atlas 구조 목록'),
        ('micro_zoom_organs', '미세 구조로 이어지는 주요 장기', sum(1 for _, _n, m in internal if m), len(organs), '교재 요약 카드가 있는 주요 장기'),
        ('organs_with_lesson', '실행 가능한 기전 학습이 있는 주요 장기', len(lesson_organs), len(organs), '교재 요약 카드가 있는 주요 장기'),
        ('mechanisms_playable', '타이핑 학습을 실행할 수 있는 기전', sum(1 for m in L['mechanisms'].values() if m['lesson']), len(L['mechanisms']), 'Atlas에 연결한 기전'),
        ('textbook_cards', '교재·강의 쪽을 근거로 요약한 장기·공통 카드', len(organs) + len(L['groups']), None, '자체 작성 요약 카드 수'),
        ('textbook_checked_items', '교재·강의와 대조한 구조 항목', len(checked), len(rows), 'ANATOMY_STRUCTURE_AUDIT.csv 행'),
        ('textbook_missing', '교재에 있으나 만들지 못한 항목', len(missing), len(rows), 'ANATOMY_STRUCTURE_AUDIT.csv 행'),
        ('expert_reviewed', '전문가 검토 완료', 0, len(S), 'Atlas 구조 목록'),
    ]
    out = {'generated_by': 'tools/anatomy/atlas_coverage.py', 'date': common.TODAY, 'metrics': [{'id': a, 'name_ko': b, 'value': c, 'denominator': d, 'scope': e} for a, b, c, d, e in metrics],
           'organs': [{'title': t, 'leaf_structures': n, 'micro_models': m} for t, n, m in internal]}
    json.dump(out, open(os.path.join(ROOT, 'content', 'anatomy', 'registry', 'coverage', 'atlas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    G = ['# Atlas 모델·내용 누락 목록 (STEP 05-E)', '', f'생성: `tools/anatomy/atlas_coverage.py` ({common.TODAY})', '', '## 1. 확보율 (분모 포함)', '', '| 항목 | 값 | 분모 | 기준 |', '|---|---|---|---|']
    for _, b, c, d, e in metrics:
        G.append(f"| {b} | {c:,} | {f'{d:,} ({c / d * 100:.1f}%)' if d else '-'} | {e} |")
    G += ['', '- 검색 결과에 나온다는 것은 개념이 등록되어 있다는 뜻이며 3D 모델이 있다는 뜻이 아니다.', '- 100%는 인체 전체 완성의 뜻이 아니다. 전문가 검토는 0이다.', '', '## 2. 주요 장기별 내부 관찰', '', '| 장기 | Atlas 하위 구조 | 연결된 미세 장면 |', '|---|---|---|']
    G += [f'| {t} | {n if n else "없음(표면 하나)"} | {m if m else "없음"} |' for t, n, m in internal]
    ko_by = {}
    for s in S:
        k = s.get('anatomical_system') or '-'
        a = ko_by.setdefault(k, [0, 0])
        a[1] += 1
        a[0] += 0 if s.get('name_ko_status') == 'TRANSLATION_NEEDED' else 1
    G += ['', '## 3. 한글 이름 (계통별)', '', '| 계통 | 한글 이름 확정 / 구조 |', '|---|---|'] + [f'| {k} | {a[0]} / {a[1]} |' for k, a in sorted(ko_by.items())]
    G += ['', '한글 이름이 없는 구조는 영문으로 표시하고 퀴즈 문제에서 뺀다. 이름을 추측해 번역하지 않았다.', '', '## 4. 교재에 있으나 만들지 못한 항목(Backlog)', '']
    G += [f"- {' · '.join(str(v) for v in r.values() if v)}" for r in missing] or ['- 없음']
    G += ['', '## 5. 요구서가 요구했으나 모델이 없는 것', '',
          '| 요구 | 상태 |', '|---|---|',
          '| 콩팥 겉질·속질·콩팥잔의 실제 내부 모델 | 없음. 표면 하나뿐이다. 콩팥단위는 개념 모델(미세 장면)로 본다 |',
          '| 허파 실질 | 폐엽 표면 5개(Z-Anatomy)와 기관지만 있다. 허파꽈리는 개념 모델 |',
          '| 코르티기관·청각털세포 | 안뜰기관 모델의 털세포만 있다(`cell.hair_cell`). 달팽이관 구조 모델 없음 |',
          '| 골원(뼈단위)·성장판 | 성장판 모델 없음 |',
          '| 심장판막 조직 | 판막 모양은 있으나 조직(미세) 모델 없음 |',
          '| 가교 순환 애니메이션 | 없음(근절 수축 애니메이션만) |',
          '| 여성 생식기관 전신 모델 | 없음(남성 모델만). HRA 내려받기는 승인 대기 |',
          '| 피부·지방·근막의 층 관계 | 확인하지 못함 → 자동 해부 순서를 만들지 않음 |']
    open(os.path.join(DEV, 'ATLAS_MODEL_GAPS.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(G) + '\n')

    a = audit_public()
    P = ['# 공개 파일 검사 (STEP 05-E)', '', f'생성: `tools/anatomy/atlas_coverage.py` ({common.TODAY}). 대상: Git이 추적하거나 다음 커밋에 들어갈 파일(.gitignore 제외).', '',
         '| 검사 | 결과 |', '|---|---|', f"| 검사한 파일 | {a['files']:,} |", f"| 비공개 폴더(references·raw-data·raw-models·tools/out·test-models) | {len(a['bad_dir'])}건 |",
         f"| 교재·강의·녹음·원본 모델 형식(pdf·ppt·hwp·doc·음성·blend·zip·obj) | {len(a['bad_ext'])}건 |",
         f"| 비공개 원본 파일 이름이 적힌 공개 문서(별칭 {a['aliases_checked']}개 원본 이름으로 검색) | {len(a['filename_mentions'])}건 |", '']
    for title, lst in (('비공개 폴더', a['bad_dir']), ('형식', a['bad_ext']), ('파일 이름', sorted({f for f, n in a['filename_mentions']}))):
        if lst:
            P += [f'## {title}', ''] + [f'- {x}' for x in lst[:60]] + ['']
    P += ['## 확인한 원칙', '', '- 정적 사이트의 파일은 주소를 알면 누구나 열 수 있다. 화면에서 숨기는 것은 보호가 아니므로 파일 자체를 Git에 넣지 않는다.',
          '- 정보 패널 문장은 자체 작성한 요약이다. 근거는 자료 별칭·쪽 번호만 적는다.', '- 공개 HTML: ' + ', '.join(a['html'])]
    open(os.path.join(DEV, 'PUBLIC_ASSET_AUDIT.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(P) + '\n')
    print(json.dumps({m['id']: [m['value'], m['denominator']] for m in out['metrics']}, ensure_ascii=False))
    print({k: (len(v) if isinstance(v, list) else v) for k, v in a.items()}, a['bad_dir'][:3], a['bad_ext'][:3], a['filename_mentions'][:5])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
