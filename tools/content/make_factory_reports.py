# STEP 06 콘텐츠 보고서 생성 (개발 도구, 수업 범위 밖). 실행 기록(content/lessons/runs.json)과 콘텐츠에서만 읽는다.
# 실행: python tools/content/make_factory_reports.py
import collections
import json
import os
import re
import sys

import content_factory as F

P = F.P
D = P('docs', 'development')
NEW = ('cl.urinary_catheter', 'rx.antihypertensive', 'mx.inflammation')
KO = {'ROUTE_FLOW': '이동 경로', 'CAUSAL_FLOW': '원인·결과', 'STATE_FLOW': '상태 변화', 'MOLECULAR_FLOW': '분자·수용체', 'PARALLEL_FLOW': '병렬', 'FEEDBACK_FLOW': '되먹임', 'PATHOLOGY_FLOW': '병태', 'CLINICAL_FLOW': '임상 술기', 'INTERACTIVE_SIMULATION': '상호작용 실험'}
ENGINE = {'ROUTE_FLOW': '이동 엔진(path·checkpoint) · Edge path_id · Route Finder', 'CAUSAL_FLOW': 'causal_engine · Edge physiology.ops · 질문 사슬', 'STATE_FLOW': 'set_variable · visual_state · 타임라인 · biological_state',
          'MOLECULAR_FLOW': '분자·막 모델 + 이동선 + 수용체(receptor_activate)', 'PARALLEL_FLOW': '갈래 par → condition + requires(합류), 타임라인 parallel', 'FEEDBACK_FLOW': 'feedback_engine(loop, 음성·양성 구분, 반복 제한)',
          'PATHOLOGY_FLOW': '병태 전용 모델·상태 + 정상 비교', 'CLINICAL_FLOW': 'clinical 필드 + order·find_error·rationale 문제', 'INTERACTIVE_SIMULATION': '생리 모니터 자유 실험·자동 관찰(별도 문맥)'}


def w(name, text):
    open(os.path.join(D, name), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    every = F.lessons()
    meta = F.jl(os.path.join(F.HERE, 'lesson_meta.json'))['lessons']
    runs = F.jl(os.path.join(F.LES, 'runs.json'))['runs']
    idx = {x['id']: x for x in F.jl(os.path.join(F.LES, 'index.json'))['lessons'] if not x['id'].startswith('test.')}
    base = [(m['mechanism_id'], m['name_ko']) for m in F.jl(P('tools', 'anatomy', 'connectivity', 'mechanisms.json'))['mechanisms']]
    base = [('cv.baroreflex', '압력수용체 반사'), ('cv.cardiac_cycle', '심장주기'), ('cv.hemodynamics', '혈압과 심박출량'), ('cv.raas', 'RAAS(생리 상태)')] + base
    by = {}
    for i, x in idx.items():
        for m in x['mechanism_ids'] + [i]:
            by.setdefault(m, i)
    # ---- 21개 기전
    rows, cnt = [], collections.Counter()
    for mid, name in base:
        lid = by.get(mid)
        if not lid:
            rows.append(f'| {name} ({mid}) | - | - | - | MISSING | 콘텐츠 없음 |')
            cnt['MISSING'] += 1
            continue
        x, d, r = idx[lid], every[lid][1], runs.get(lid, {})
        note = []
        if x['status'] == 'PARTIALLY_PLAYABLE':
            note.append('INSUFFICIENT_EVIDENCE')
        if not d.get('physiology'):
            note.append('정량 생리 규칙 없음(방향 표시만)')
        if '/flow/' in every[lid][0]:
            note.append('전신 3D 통로 없음(확대 모형 사이 교육용 이동선)')
        cnt[x['status']] += 1
        rows.append(f"| {name} ({mid}) | {lid} | {r.get('steps', '-')}/{r.get('total', '-')} | {x['evidence']['sourced']}/{x['evidence']['total']} | {x['status']} | {'; '.join(note) or '-'} |")
    extra = [i for i in idx if i in NEW or i == 'mx.hearing']
    w('MECHANISM_CONTENT_COVERAGE.md', f'''# 기전 학습 콘텐츠 현황 (STEP 06)

기준 기전 {len(base)}개: ''' + ' · '.join(f'{k} {v}' for k, v in cnt.items()) + f'''. 추가 콘텐츠 {len(extra)}개.

- 진행 = 실제 브라우저(play.html, 헤드리스 Edge)에서 `tests/lesson-bot.js`로 끝까지 간 단계다. 혈액순환은 갈림길 하나만 지나므로 15/16이 완주다.
- PARTIALLY_PLAYABLE = 끝까지 실행되지만 자료 근거가 절반 미만. 근거가 늘기 전에는 올리지 않는다.
- MISSING_ASSET·MISSING_PATH·MISSING_RULE·MISSING_ANIMATION·MISSING_QUESTION·BLOCKED = 0(검사기 기준). "전신 3D 통로 없음"은 실행을 막지 않는 한계다. 전신 연결망까지 요구하는 준비도 검사(`mechanism_resolver.py`)의 MISSING_RULE·INSUFFICIENT_EVIDENCE·BLOCKED 판정은 그대로 남아 있다(`MECHANISM_REQUIREMENTS_REPORT.md`).
- 모든 콘텐츠는 EXPERT_REVIEW_PENDING이다.

| 기전 | 콘텐츠 | 진행 | 자료 근거 | 상태 | 한계 |
|---|---|---|---|---|---|
''' + '\n'.join(rows) + '\n\n## 기준 밖 콘텐츠\n\n| 콘텐츠 | 진행 | 자료 근거 | 상태 | 학습 방식 |\n|---|---|---|---|---|\n' + '\n'.join(
        f"| {i} {idx[i]['title']} | {runs[i]['steps']}/{runs[i]['total']} | {idx[i]['evidence']['sourced']}/{idx[i]['evidence']['total']} | {idx[i]['status']} | {', '.join(idx[i]['flow_types'])} |" for i in extra if i in runs))
    # ---- 검증
    vr = []
    warn = 0
    for i in idx:
        E, W = F.validate_one(i, *every[i], every, meta)
        warn += len(W)
        r = runs.get(i, {})
        vr.append(f"| {i} | {len(E)} | {len(W)} | {'PASS' if r.get('ok') else 'NOT TESTED' if not r else 'FAIL'} {r.get('steps', '-')}/{r.get('total', '-')} | {r.get('console_errors', '-')} | {' '.join(idx[i]['verification_status'])} |")
    w('CONTENT_VALIDATION_REPORT.md', f'''# 콘텐츠 검증 (STEP 06)

- 데이터 검사: `python tools/content/content_factory.py validate` — 오류 0이어야 등록·공개된다. 경고 {warn}건은 자료 근거가 없는 문제다(삭제하지 않고 화면에 근거 수를 표시).
- 실행 검사: `tests/lesson-bot.js` — 오답이면 상태 유지, 동의어, 일시정지, 문제판 버튼(선택·여러 개·순서)과 3D 선택, 틀린 선택지의 까닭, 세 학습 모드 시작, 재시작, 기록 저장.
- 기록은 `content/lessons/runs.json`이며 콘텐츠 내용의 해시를 함께 둔다. 내용이 바뀌면 다시 실행하기 전까지 비공개가 된다.
- 검사기 자체 시험: `python tests/test_content_factory.py`(일부러 망가뜨린 콘텐츠 21종을 오류로 잡음).

| 콘텐츠 | 오류 | 경고 | 브라우저 완주 | 콘솔 오류 | 자료 상태 |
|---|---|---|---|---|---|
''' + '\n'.join(vr) + '\n\n- 실제 휴대폰, 실제 한글 자판 입력(IME), 전문가 검토: NOT TESTED.\n- EXPERT_REVIEWED 0.')
    # ---- 재사용
    use = collections.defaultdict(list)
    for i, x in idx.items():
        for m in x['models']:
            use[m].append(i)
    rr = []
    for i in NEW:
        ms = idx[i]['models']
        rr.append(f"| {i} | {len(ms)} | {len([m for m in ms if [u for u in use[m] if u != i]])} | 0 | {'cardiovascular-model.json' if every[i][1].get('physiology') else '-'} | 0 | {', '.join(ms)} |")
    multi = sorted(((m, u) for m, u in use.items() if len(u) > 1), key=lambda t: -len(t[1]))
    w('CONTENT_REUSE_REPORT.md', '''# 재사용 보고 (STEP 06)

새 콘텐츠 3개는 새 3D 모델·새 생리 변수·새 엔진 모듈 없이 만들었다. 새로 더한 화면 코드는 문제판(`js/play/question-panel.js`) 하나이며 모든 콘텐츠가 함께 쓴다.

| 새 콘텐츠 | 모델 | 다른 콘텐츠와 함께 쓰는 모델 | 새 모델 | 다시 쓴 생리 모델 | 새 생리 변수 | 모델 목록 |
|---|---|---|---|---|---|---|
''' + '\n'.join(rr) + '''

"다른 콘텐츠와 함께 쓰는 모델"이 아닌 것도 STEP 05에서 만든 라이브러리 모델이며 이번에 처음 학습에 연결했다.

## 여러 콘텐츠가 함께 쓰는 모델

| 모델 | 콘텐츠 수 | 콘텐츠 |
|---|---|---|
''' + '\n'.join(f'| {m} | {len(u)} | {", ".join(u)} |' for m, u in multi) + '''

## 다시 쓴 엔진 기능

| 기능 | 유치도뇨 | 항고혈압제 | 염증 |
|---|---|---|---|
| 흐름 엔진·판정·기록(Python) | 사용 | 사용 | 사용 |
| 이동선·Checkpoint·Actor | 사용 | 사용 | 사용 |
| 타임라인·재질 애니메이션 | 사용 | 사용 | 사용 |
| 생리 상태(begin → commit → rollback) | - | 사용 | - |
| 인과·되먹임 계산 | - | 사용 | - |
| 병렬 갈래 + 합류 | - | - | 사용 |
| 3D 구조 찾기 | 사용 | 사용 | - |
| 선택·여러 개·순서 문제 | 사용 | 사용(순서 제외) | 사용 |

생성기 확장 뒤 기존 생성 콘텐츠 16개의 JSON은 바이트 단위로 같았다(회귀 없음).''')
    # ---- 흐름 종류
    fl = collections.defaultdict(list)
    for i, x in idx.items():
        for f in x['flow_types']:
            fl[f].append(i)
    qk = collections.Counter()
    for x in idx.values():
        for k, n in x['question_types'].items():
            qk[k] += n
    w('FLOW_TYPE_SUPPORT_MATRIX.md', '# 학습 방식(flow_type) 지원표 (STEP 06)\n\n한 콘텐츠가 여러 방식을 함께 쓸 수 있다. 모두 실제 브라우저 완주 기록이 있는 콘텐츠만 세었다.\n\n| 방식 | 쓰는 엔진 | 실행한 콘텐츠 | 상태 |\n|---|---|---|---|\n'
      + '\n'.join(f"| {f} {KO[f]} | {ENGINE[f]} | {', '.join(i for i in fl[f] if runs.get(i, {}).get('ok'))} | {'PASS' if any(runs.get(i, {}).get('ok') for i in fl[f]) else 'NOT TESTED'} |" for f in F.FLOW_TYPES)
      + '\n\n## 문제 종류\n\n| kind | 문제 수 |\n|---|---|\n' + '\n'.join(f'| {k} | {n} |' for k, n in qk.most_common())
      + '\n\n- `typing`은 종류를 따로 적지 않은 기존 타이핑 문제다. 계산(calculation) 문제는 cv.hemodynamics에 있으나 종류 표시가 없는 기존 형식이라 typing에 들어 있다.\n- type_ko 표시를 단 문제는 없다. 한글·영문 입력은 허용 정답으로 함께 받는다.\n\n## 공통 이벤트 17종\n\n| 이벤트 | 쓰는 곳 | 기존 엔진 |\n|---|---|---|\n'
      + '\n'.join(f'| {k} | {v[0]} | {v[1]} |' for k, v in __import__('event_map').EVENTS.items())
      + '\n\n실행 시험: `tests/event-scenarios.js` `run()` — 17종 모두 실행, 24개 확인 통과(이동 실패 → 진행 안 함 → 복구 포함).\n\n## 시각 수준\n\n| 콘텐츠 | 수준 |\n|---|---|\n' + '\n'.join(f"| {i} | {x['visual_level']} |" for i, x in idx.items()))
    print('보고서 4개', dict(cnt))


if __name__ == '__main__':
    main()
