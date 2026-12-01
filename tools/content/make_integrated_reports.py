# STEP 06-C/07-A 통합 보고서용 집계 생성 (개발 도구): 콘텐츠-해부 연결 감사, 개념 모형 사용, 용어 통합, 디자인 레퍼런스 목록
# 실행: python tools/content/make_integrated_reports.py
import collections
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
D = P('docs', 'development')
jl = lambda *a: json.load(open(P(*a), encoding='utf-8'))
sys.stdout.reconfigure(encoding='utf-8')


def w(name, text):
    open(os.path.join(D, name), 'w', encoding='utf-8', newline='\n').write(text.strip() + '\n')


cin = jl('content', 'cinema', 'lessons.json')['lessons']
runs = {}
try:
    runs = jl('content', 'lessons', 'runs.json')
    runs = runs.get('runs', runs)
except Exception:
    pass
rows, concept = [], []
for l in jl('content', 'lessons', 'index.json')['lessons']:
    if l['id'].startswith('test.'):
        continue
    d = jl(*l['url'].split('/'))
    sc = d['scene']
    s = jl(*sc['url'].split('/'))
    c = cin.get(l['id'], {})
    assets = [a for a in s['assets'] if a.get('load') != 'lazy']
    real = [a['url'].split('/')[-1] for a in assets if '/micro/' not in a['url']]
    micro = [a['url'].split('/')[-1] for a in assets if '/micro/' in a['url']]
    an = jl(*sc['animations'].split('/')) if sc.get('animations') else {}
    prim = [o['id'] for g in an.get('groups', []) for o in g.get('objects', [])]
    mic = [x['scene_id'] for x in jl(*sc['micro'].split('/')).get('scenes', [])] if sc.get('micro') else []
    kind = c.get('kind', '')
    body = '처음부터 끝까지' if kind in ('body', 'anatomy') else '시작·장기 사이·끝'
    if prim or mic:
        concept.append((l['id'], prim, mic))
    gaps = []
    if kind == 'models':
        gaps.append('장기 안의 실제 위치와 이어지지 않은 확대 모형')
    if l['id'] in ('cv.baroreflex', 'cv.raas'):
        gaps.append('목동맥팽대·척수·심장신경·콩팥신경 모형 없음')
    if l['id'] in ('cv.raas', 'cv.baroreflex', 'cv.hemodynamics'):
        gaps.append('세동맥은 개념 관')
    if l['id'] == 'cv.cardiac_cycle':
        gaps.append('심방 수축 변형 없음')
    rows.append([l['id'], ' '.join(l.get('mechanism_ids', [])), l['status'], kind, body, len(real), ' '.join(real), len(micro), ' '.join(micro), ' '.join(prim), ' '.join(mic), 'BodyParts3D 전신 좌표' if real and kind in ('body', 'anatomy') else '독립 확대 모형(정합 아님)',
                 'Y' if kind in ('body', 'anatomy') and kind else 'Y(무대)', 'Y' if c else 'N', sum(1 for n in d['nodes'] if n.get('anatomical_id')), len(d['nodes']), ' / '.join(gaps)])
with open(os.path.join(D, 'CONTENT_ANATOMY_BINDING_AUDIT.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    x = csv.writer(f)
    x.writerow(['lesson_id', 'mechanism_id', '상태', '연출 종류', '전신 장면', '실제 해부 GLB 수', '실제 해부 GLB', '미세·확대 GLB 수', '미세·확대 GLB', '개념 도형(생성)', '개념 장면(세포 수준)', '좌표', 'Ghost Body', '카메라 연출', '구조가 연결된 노드', '전체 노드', '남은 것'])
    x.writerows(rows)
kinds = collections.Counter(r[3] for r in rows)
w('CONCEPTUAL_MODEL_USAGE_REPORT.md', f'''
# 개념 모형 사용 보고 (STEP 06-C)

## 원인

| 가능한 원인 | 결과 |
|---|---|
| 1 콘텐츠가 개념 모형을 직접 참조 | **맞음.** `cv.hemodynamics`·`cv.baroreflex`·`cv.raas`의 `scene.animations`가 `physiology-concept.json`(구·타원체·관)이고 `start_scale`이 `concept.physiology`였다. `cv.cardiac_cycle`은 `cardiac-concept.json`이었다 |
| 2 Asset ID가 갱신되지 않음 | 아님 |
| 3 로딩 실패 뒤 개념 모형 생성 | 아님(대체 코드가 없음) |
| 4 Atlas에서만 실제 모형을 쓸 수 있음 | 아님. 같은 로더·같은 GLB를 쓸 수 있다 |
| 5 Play에서 전신 장면이 초기화되지 않음 | 일부. 전신 무대는 시작과 끼워 넣기(insert)에서만 보이고 곧 개념 장면으로 돌아갔다 |
| 6 카메라 이동 때 전신이 사라짐 | 맞음. `camera-director.enterDetail`이 개념 종류에서 무대를 껐다 |
| 7 06-B 기능이 일부 콘텐츠에만 적용 | 맞음. `make_cinema.py`에서 네 콘텐츠가 `kind: concept`이었다 |
| 8·9 버전·캐시 문제 | 아님. 배포본도 같은 데이터를 쓴다 |

함께 찾은 것: `play-engine.js`가 `sceneInfo`를 한 번만 복사해 늘 비어 있었다. 이 때문에 학습 화면에 모형 출처가 나오지 않았고 `flow_view` 설정이 쓰이지 않았다. 고쳤다.

## 지금 쓰는 개념 모형

| 콘텐츠 | 생성 도형 | 세포 수준 개념 장면 |
|---|---|---|
''' + '\n'.join(f"| {i} | {', '.join(p) or '-'} | {', '.join(m) or '-'} |" for i, p, m in concept) + f'''

- 장기를 구·타원체·원통으로 만든 것은 0개다. 남은 생성 도형은 세동맥 관 하나다(전신 모형에 세동맥이 없다).
- 혈액량·혈압은 공간에 놓지 않고 화면 칩으로만 보인다.
- 확대 모형(fu.*)은 절차 생성 개념 모형이다. 장기 안의 실제 위치가 아니며 화면에 적는다.
- `physiology-concept.json`·`cardiac-concept.json`은 Sandbox 시험과 명령 시험에만 남겼다.

연출 종류: {dict(kinds)} (body = 실제 전신에서 관찰, anatomy = 실제 경로 이동, models = 전신 → 확대 모형)
''')
R = jl('content', 'anatomy', 'terminology', 'registry-terms.json')
st = R['stats']
A = jl('content', 'anatomy', 'terminology', 'atlas-terms.json')['stats']
conf_total = A['confirmed'] + st['newly_verified']
disp_total = st['confirmed_before'] + st['newly_verified_display_name']
by = collections.Counter(tuple(t['st']) for t in R['terms'].values())
w('ANATOMY_TERMINOLOGY_INTEGRATION_REPORT.md', f'''
# 한글 용어 매핑 통합 보고 (STEP 06-C)

입력: 사용자가 준 매핑 ZIP(ChatGPT 1차 결과). README의 규칙을 따랐다.

## 병합 절차

| 순서 | 결과 |
|---|---|
| 원본 백업 | `raw-data/terminology-mapping/backup`(비공개) |
| 입력 행·ID 고유성 | 17,952행 모두 고유 |
| Registry·Atlas와 ID 대조 | 빠진 ID 0, 모르는 ID 0, 영문명 바뀜 0 |
| 원본 열 바뀜 | 0(입력 CSV의 원본 열이 우리가 내보낸 값과 모두 같음) |
| 기존 확정 841개 | 그대로. 다른 값 0 |
| 후보 분리 | 17,111개를 비공개 파일에 REVIEW_ONLY로 저장(이름이 있는 후보 10,921개) |
| 충돌 24개 | 자동 적용하지 않음 |
| 정답 별칭 | 추가 0. 퀴즈·콘텐츠의 허용 정답을 바꾸지 않음 |
| 회귀 | `tests/test_terminology_merge.py` 15개 통과 |

보호한 칸: anatomical_id, name_ko, ko_confirmed, name_en, name_latin, terminology_status, evidence_refs, answer_aliases, Asset·Anchor·Port·Path.

## 검증 결과

| 항목 | 수 |
|---|---|
| 검사한 자료 쪽 | {st['pages_scanned']:,} |
| 새로 확인된 구조 | **{st['newly_verified']}** |
| 그중 ChatGPT 신규 후보에서 | {st['newly_verified_from_chatgpt_new']} |
| 그중 3D 모형이 있는 구조 | {st['newly_verified_with_3d']} |
| 표시 이름 자체가 확인된 것 | {st['newly_verified_display_name']} (나머지는 다른 이름만) |
| 짝이 맞지만 사람이 보고 뺀 것 | {st['held_by_review']} (비교해부·일반 낱말·범위가 다른 이름) |
| 교재가 후보와 다른 이름을 쓰는 것 | {st['textbook_other_name']} (검토 목록, 비공개) |
| 확인된 구조(이전 {A['confirmed']} + 이번) | {conf_total:,} / 17,952 ({conf_total / 17952:.2%}) |
| 표시 이름 확정(이전 841 + 이번) | {disp_total:,} / 17,952 ({disp_total / 17952:.2%}) |
| 새 라틴어 | 0 (원본 EXTERNAL_REFERENCE 373개 재사용만) |
| 전문가 검토 | 0 |

확정 기준은 두 가지다. (1) 같은 쪽 안에 영어 이름(또는 정확 동의어)과 한글이 짝으로 있음. (2) 같은 FMA·Uberon ID의 Wikidata 한글 이름과 일치. 영어 이름이 비슷하다는 이유로 잇지 않았다. 좌우는 이름에 좌우가 있을 때만 인정했고 좌우 규칙으로 만든 것은 `side_by_rule`로 표시했다.

근거 종류: {', '.join(f"{'+'.join(k)} {v}" for k, v in by.most_common())}

교재 짝은 글자 인식(스캔)과 추출 본문에서 자동으로 찾았다. 그 가운데 쪽 글자를 직접 다시 본 것은 11곳이다(R.N4 p34, R.HK p103·185·202·203, R.F2 p31, R.AT p42·73·184, R.AS1 p145, R.U p65). 나머지는 자동 대조다. 대한해부학회·대한의사협회·KMLE·FIPAT 용어집은 재배포 제한 때문에 대조하지 않았다.

## 혈압·혈액순환에서 쓰는 구조 51개

39개는 교재·강의 짝 또는 같은 ID의 외부 이름으로 확인돼 있었다. 확인되지 않은 것: 허파엽 5개(자료에 낱말만 나옴), 부신정맥, 폐동맥줄기, 오른폐동맥, 교감신경줄기신경절, 그리고 프로젝트 이름만 있는 폐동맥·폐정맥·심실사이막(Registry 표시 이름 기준). 화면에서는 †를 붙인다.

## 화면 연결

- 공통 용어 데이터: `atlas-terms.json` + `registry-terms.json`(`js/anatomy/terminology.js`). Atlas와 학습 화면(Play)이 함께 쓴다.
- 학습 설정에 용어 고르기(교재·표준·임상·한영·영어)를 넣었고 Atlas와 같은 설정 값을 쓴다.
- 전신 DB 검색은 새로 확인된 한글 이름도 찾는다.
- 후보는 `term-review.html`(개발자용)에서만 보인다. 후보 파일은 Git·배포에 없다.
''')
w('LOCALIZATION_COVERAGE_REPORT.md', open(os.path.join(D, 'LOCALIZATION_COVERAGE_REPORT.md'), encoding='utf-8').read().split('\n## STEP 06-C')[0] + f'''

## STEP 06-C 매핑 통합 뒤

| 구분 | 수 | 비율(17,952 기준) |
|---|---|---|
| 표시 이름 확정 | {disp_total:,} | {disp_total / 17952:.2%} |
| 다른 이름이라도 확인된 구조 | {conf_total:,} | {conf_total / 17952:.2%} |
| 한글 후보 또는 이름이 있는 구조(확정 포함, 비공개 후보 포함) | 11,762 | 65.52% |
| 후보 없음 | 6,166 | 34.35% |
| 충돌 보류 | 24 | 0.13% |

후보 확보율은 정확도가 아니다. 전문가 검토 0.
''')
ev = jl('docs', 'development', 'TERMINOLOGY_EVIDENCE_REGISTRY.json')
ev['registry_items'] = {i: t['src'] for i, t in R['terms'].items()}
json.dump(ev, open(os.path.join(D, 'TERMINOLOGY_EVIDENCE_REGISTRY.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)

# ---------------------------------------------------------------- 디자인 레퍼런스(화면을 실제로 연 것만 viewed)
U = jl('tools', 'content', 'design_refs.json')
out = []
for k, (svc, url, screen, viewed, pattern, good, bad, use) in U.items():
    out.append({'reference_id': k, 'service': svc, 'url': url, 'screen': screen, 'viewed': viewed, 'pattern': pattern, 'strength': good, 'weakness': bad, 'nurse_flow_use': use})
json.dump({'note': '공개 화면을 브라우저로 열어 본 것만 viewed=true. 외부 이미지·로고·코드를 저장소에 넣지 않았다.', 'viewed': sum(x['viewed'] is True for x in out), 'items': out}, open(os.path.join(D, 'DESIGN_REFERENCE_REGISTRY.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
v = [x for x in out if x['viewed'] is True]
w('DESIGN_REFERENCE_BOARD.md', f'''
# 디자인 레퍼런스 보드 (STEP 07-A)

2026-12-01에 공개 화면을 브라우저로 열었다. 열어 본 화면 {len(v)}개, 열지 못한 화면 {len(out) - len(v)}개. 로그인이 필요한 앱 안쪽 화면은 보지 못했다. 이미지·로고·코드를 가져오지 않았다.

UIBowl MCP: 서버는 있으나 인증이 필요하다(401). 연결하려면 사용자가 `claude mcp add --transport http uibowl https://uibowl.io/api/mcp` 뒤 로그인해야 한다. 공개 웹 목록만 봤다(BLOCKED: 인증).

| 서비스 | 화면 | 본 패턴 | NURSE FLOW에 쓴 곳 |
|---|---|---|---|
''' + '\n'.join(f"| [{x['service']}]({x['url']}) | {x['screen']} | {x['pattern']} | {x['nurse_flow_use']} |" for x in v) + '''

## 열지 못한 화면

''' + '\n'.join(f"- {x['service']} ({x['screen']}): {x['weakness']}" for x in out if x['viewed'] is not True) + '''

## 정한 원칙

1. 3D가 주인공이다. 학습에 들어가면 메뉴를 접는다(Metro Typing, NASA Eyes).
2. 목록은 표와 작은 그림으로 빠르게 훑게 한다(Linear, Brilliant 과목 목록).
3. 구조 이름 찾기는 검색 한 곳으로 모은다(Raycast 식 명령 검색).
4. 색은 한 가지 강조색만 쓴다. 빛 번짐·그라데이션을 쓰지 않는다.
5. 몸의 위치가 곧 메뉴가 될 수 있다(Innerbody의 부위 목록 + 인체).
''')
print('콘텐츠', len(rows), dict(kinds), '레퍼런스', len(v), '/', len(out), '확정', disp_total, conf_total)
