# STEP 05-G 집계·보고 생성 (개발 도구, 수업 범위 밖). 실행 결과(tools/out/b05g)가 없으면 PLAYABLE로 올리지 않는다.
# 출력: content/anatomy/registry/coverage/step05g.json(coverage.html), docs/development/{LOCALIZATION_COVERAGE_REPORT,ANATOMY_MODEL_COMPLETION_REPORT,MECHANISM_CONTENT_COVERAGE,CONTENT_VALIDATION_REPORT}.md, QUIZ_DIFFICULTY_REGISTRY.json
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
D = P('docs', 'development')
jl = lambda p: json.load(open(p, encoding='utf-8'))


def w(name, text):
    if name in ('MECHANISM_CONTENT_COVERAGE.md', 'CONTENT_VALIDATION_REPORT.md'):
        return      # STEP 06부터 tools/content/make_factory_reports.py가 만든다
    open(os.path.join(D, name), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


MODELS = [('콩팥 내부', ['fu.kidney_hra', 'fu.kidney_section', 'fu.nephron'], 'RESOLVED', '피막·겉질·기둥·피라미드 11·유두 11·작은/큰콩팥잔·깔때기·요관·문(HRA, 실제 영상 기반). 콩팥동맥·정맥은 콩팥 세로 단면(개념)과 전신 Atlas에 있음. 네프론으로 확대', '전신 Atlas 콩팥과 좌표 정합 없음(다른 사람). HRA 모델에 혈관 없음'),
          ('위 내부', ['fu.stomach_section', 'fu.gi_wall', 'fu.gastric_gland'], 'RESOLVED', '들문·위바닥·위몸통·날문방·날문관·날문·조임근·위주름·내강·점막·점막밑층·빗/돌림/세로근육·장막·위샘 입구(개념). 위샘·소화관 벽으로 확대', '개념 모델(실제 영상 아님). 벽 두께 과장'),
          ('방광 내부', ['fu.bladder_female_hra', 'fu.bladder_male_hra', 'fu.bladder_section'], 'RESOLVED', '방광삼각·좌우 요관구멍·방광목(HRA 남녀) + 배뇨근·점막·속요도구멍·내강·속/바깥조임근·여성/남성 요도·전립샘(개념)', '벽 층·조임근은 개념. 충만·배뇨 상태는 학습 장면의 움직임으로만 구분'),
          ('코르티기관', ['fu.organ_of_corti'], 'RESOLVED', '바닥막·덮개막·속털세포 1줄·바깥털세포 3줄·고정섬모·지지세포·터널·계단·신경(개념)', '달팽이관 전체 나선 모델은 없음(단면 조각)'),
          ('성장판', ['fu.growth_plate'], 'PARTIALLY_RESOLVED', '다섯 영역·연골세포 변화·골단·골간단·혈관 침입·뼈모/뼈파괴세포·닫힌 성장판 비교(개념)', '사용자 자료에 성장판 영역 근거가 없어 교재 대조를 못 함'),
          ('여성 생식기관', ['fu.female_pelvis_hra', 'fu.uterus_section', 'fu.female_sagittal', 'fu.ovarian_follicles'], 'RESOLVED', '자궁·자궁관 4부분·난소·방광·요관·골반뼈(HRA) + 자궁벽 세 층·질·인대·혈관·난포 단계(개념) + 시상단면·바깥생식기관(개념)', '질·바깥생식기관·곧창자는 HRA 참조 장기에 없어 개념 모델')]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    T = jl(P('content', 'anatomy', 'terminology', 'atlas-terms.json'))
    st = T['stats']
    idx = {m['id']: m for m in jl(P('content', 'anatomy', 'micro', 'index.json'))['models']}
    learn = jl(P('content', 'anatomy', 'atlas', 'learning.json'))
    lessons = {x['id']: x for x in jl(P('content', 'lessons', 'index.json'))['lessons'] if not x['id'].startswith('test.')}
    res = {}
    rp = P('tools', 'out', 'b05g', 'final', 'results.json')
    if os.path.exists(rp):
        for r in jl(rp)['results']:
            v = r['eval']
            if isinstance(v, dict) and v.get('id'):
                res[v['id']] = {**v, 'console': len(r['errors'])}
    # ---------- 용어
    by_sys = collections.defaultdict(collections.Counter)
    for s in jl(P('content', 'anatomy', 'atlas', 'structures.json'))['structures']:
        t = T['terms'][s['anatomical_id']]
        c = by_sys[s.get('anatomical_group') or '-']
        c['n'] += 1
        c['ok'] += any(x in T['confirmed_statuses'] for x in t['st'])
        c['la'] += bool(t.get('la'))
    pc = lambda a, b: f'{a / b * 100:.1f}%'
    n = st['structures']
    w('LOCALIZATION_COVERAGE_REPORT.md', f"""# 한글화 현황 (STEP 05-G)

| 지표 | 이전 | 지금 |
|---|---|---|
| 전체 구조(고정 분모) | 2,940 | {n:,} |
| 조사·분류한 구조 | 241 | {st['surveyed']:,} (100%) |
| 한글 표시 가능(후보 포함) | 241 (8.2%) | {st['displayable']:,} ({pc(st['displayable'], n)}) |
| 이름 근거 확인(아래 네 상태 중 하나) | 241로 적었으나 실제 근거 확인은 {st['old_with_evidence']} | {st['confirmed']:,} ({pc(st['confirmed'], n)}) |
| 그중 표준 이름 자체가 확인됨 | - | {st['standard_name_itself_confirmed']:,} |
| 새로 확인 | - | {st['newly_confirmed']:,} |
| 용어만 자료에 나옴(짝 미확인, 확정 아님) | - | {st['term_seen_only']:,} |
| 후보만 있음(검토 대기 †) | - | {st['candidate_only']:,} |
| 자료끼리 이름이 다름 | - | {st['conflict_pending']} |
| 이름 없음 | 2,699 | {st['unresolved']} |
| 라틴어 등록 | 0 | {st['latin']:,} ({pc(st['latin'], n)}) |
| 전문가 검토 | 0 | 0 |

- **표시 가능과 확정은 다르다.** 후보는 사전 초안(AI 작성)과 구성 규칙으로 만든 이름이며 화면에 †로 표시한다. 확정으로 세지 않는다.
- 확정 = 교재·강의에서 영어·한글 짝 확인, 또는 FMA·Uberon ID가 같은 Wikidata(CC0) 이름과 초안이 일치. 공식 용어집(대한의사협회·대한해부학회) 대조는 0건이다.
- 이전 241개 가운데 근거가 확인된 것 {st['old_with_evidence']}, 자료에 낱말만 나오는 것 {st['old_seen_only']}, 나머지 {st['old_registered'] - st['old_with_evidence'] - st['old_seen_only']}는 후보로 내렸다(이름은 그대로 표시).
- 살펴본 자료 {st['pages_scanned']:,}쪽(교재 {st['pages_textbook']:,}쪽). 스캔 교재 2,753쪽은 이번에 글자 인식(Windows 한국어 OCR, 오프라인)을 했다. 인식 오류 때문에 놓친 용어가 있을 수 있다.

## 상태별 (한 구조가 여러 상태를 가질 수 있음)

| 상태 | 구조 |
|---|---|
""" + '\n'.join(f'| {k} | {v:,} |' for k, v in sorted(st['by_status'].items(), key=lambda x: -x[1])) + '\n\n## 묶음별\n\n| 묶음 | 구조 | 이름 확인 | 라틴어 |\n|---|---|---|---|\n' + '\n'.join(f"| {k} | {c['n']} | {c['ok']} ({pc(c['ok'], c['n'])}) | {c['la']} |" for k, c in sorted(by_sys.items(), key=lambda x: -x[1]['n'])))
    # ---------- 모델
    rows = []
    for ko, ids, status, got, lack in MODELS:
        ok = all(i in idx for i in ids)
        comp = {i: len(jl(P('content', 'anatomy', 'micro', 'scenes', i + '.structures.json'))['structures']) - 1 for i in ids if i in idx}
        rows.append({'category': ko, 'status': status if ok else 'BLOCKED', 'models': [{'id': i, 'origin': idx[i]['model_origin'], 'structures': comp[i], 'bytes': idx[i]['bytes']} for i in ids if i in idx], 'got': got, 'lack': lack})
    w('ANATOMY_MODEL_COMPLETION_REPORT.md', '# 누락 모델 완성 보고 (STEP 05-G)\n\n영상 기반 = HRA 참조 장기(CC BY 4.0, 사용자 승인 뒤 내려받음). 개념 = 교재 그림을 보고 만든 교육용 모델. 모두 독립 장면이며 전신 Atlas와 좌표를 맞추지 않았다. 전문가 검토 0.\n\n| 범주 | 결과 | 모델 | 확보한 것 | 남은 것 |\n|---|---|---|---|---|\n'
      + '\n'.join(f"| {r['category']} | {r['status']} | {'<br>'.join(m['id'] + ' (' + ('영상 기반' if m['origin'] == 'IMAGING_DERIVED' else '개념') + ', 구조 ' + str(m['structures']) + ')' for m in r['models'])} | {r['got']} | {r['lack']} |" for r in rows)
      + '\n\n## 검사\n\n- 새 장면 10개: 구조 노드 연결·개별 선택·재질·단면 시험 통과(`tests/g-scenarios.js` T5).\n- 원본·라이선스: `assets/licenses/hra.md`, `docs/references/asset_registry.csv`.\n- BodyParts3D·Z-Anatomy 재조사: 콩팥 피라미드·위 내부·방광 내부·여성 생식기관·코르티기관·성장판 노드가 없거나(BodyParts3D 남성) NC·출처 불명(Z-Anatomy 속귀·콩팥)이라 쓰지 않았다.\n\n## 화면\n\n' + '\n\n'.join(f'![{k}](img/step05g-{f}.jpg)' for k, f in (('콩팥 내부', 'kidney_hra'), ('위 내부', 'stomach_section'), ('방광 내부', 'bladder_section'), ('코르티기관', 'organ_of_corti'), ('성장판', 'growth_plate'), ('여성 골반 장기', 'female_pelvis_hra'), ('자궁·난소 단면', 'uterus_section'), ('여성 골반 시상단면', 'female_sagittal'))))
    # ---------- 기전
    mech = []
    base21 = [m for m in learn['mechanisms'] if m != 'mx.R_hearing']
    for mid in sorted(learn['mechanisms']):
        m = learn['mechanisms'][mid]
        lid = m['lesson']
        r = res.get(lid)
        flow = P('content', 'lessons', 'flow', (lid or '').split('.')[-1], 'lesson.json')
        le = jl(flow) if lid and os.path.exists(flow) else (jl(P(*lessons[lid]['url'].split('/'))) if lid else None)
        flags = ['MECHANISM_REGISTERED']
        if le:
            nodes = le['nodes']
            refs = [n for n in nodes if (n.get('lecture_check') or {}).get('refs')]
            ratio = len(refs) / len(nodes)
            if not m['micro_missing'] and (le.get('required_models') or mid.startswith('cv.') or mid in ('mx.A_circulation', 'mx.F_raas')):
                flags.append('ASSETS_READY')
            if 'MISSING_PATH' not in m['issues'] and 'MISSING_CONNECTION' not in m['issues']:
                flags.append('CONNECTIVITY_READY')
            if le.get('physiology'):
                flags.append('RULES_READY')
            if any(e.get('timeline_id') or e.get('path_id') or e.get('physiology') for e in le['edges']):
                flags.append('ANIMATION_READY')
            flags.append('QUESTIONS_READY')
            played = bool(r and r.get('ok'))
            if played and ratio >= 0.5:
                flags.append('PLAYABLE')
            elif played:
                flags.append('PARTIALLY_PLAYABLE')
            else:
                flags.append('NOT_TESTED')
            flags.append('MEDICAL_REVIEW_PENDING')
            lack = []
            if ratio < 1:
                lack.append(f'자료 근거 있는 문제 {len(refs)}/{len(nodes)}')
            if not le.get('physiology'):
                lack.append('정량 생리 규칙 없음(방향 표시만)')
            if 'MISSING_PATH' in m['issues']:
                lack.append('전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선)')
            mech.append({'id': mid, 'name': m['name_ko'], 'lesson': lid, 'flags': flags, 'nodes': len(nodes), 'ref_nodes': len(refs), 'steps': r['steps'] if r else 0, 'lack': lack, 'models': le.get('required_models') or []})
        else:
            mech.append({'id': mid, 'name': m['name_ko'], 'lesson': None, 'flags': flags + ['BLOCKED'], 'nodes': 0, 'ref_nodes': 0, 'steps': 0, 'lack': ['학습 콘텐츠 없음'], 'models': []})
    b = [x for x in mech if x['id'] in base21]
    cnt = {k: sum(k in x['flags'] for x in b) for k in ('PLAYABLE', 'PARTIALLY_PLAYABLE', 'NOT_TESTED', 'BLOCKED')}
    old6 = {'cv.baroreflex', 'cv.cardiac_cycle', 'cv.hemodynamics', 'cv.raas', 'mx.A_circulation', 'mx.F_raas'}
    w('MECHANISM_CONTENT_COVERAGE.md', f"""# 기전 학습 콘텐츠 현황 (STEP 05-G)

| 지표 | 이전 | 지금 |
|---|---|---|
| 기준 기전 | 21 | {len(b)} |
| 학습 콘텐츠가 있는 기전 | 6 | {sum(bool(x['lesson']) for x in b)} |
| PLAYABLE(12개 조건, 문제 절반 이상에 자료 근거) | 6(당시 기준) | {cnt['PLAYABLE']} |
| PARTIALLY_PLAYABLE(끝까지 실행되지만 자료 근거가 절반 미만) | 0 | {cnt['PARTIALLY_PLAYABLE']} |
| 미구현 | 15 | {cnt['BLOCKED']} |
| 추가 기전(21개 밖) | - | 청각 전달 1 |

- 실행 = 실제 브라우저에서 `tests/lesson-bot.js`로 처음부터 끝까지 진행한 결과다. 오답 때 상태 유지, 일시정지, 재시작, 세 학습 모드 시작, 기록 저장을 함께 본다.
- RULES_READY는 생리 상태 엔진(수치 규칙)을 쓰는 기전에만 준다. 새 콘텐츠는 방향 변수만 표시하며 수치를 계산하지 않는다.
- CONNECTIVITY_READY는 전신 연결망의 3D 경로까지 있을 때만 준다. 새 콘텐츠의 이동선은 확대 모형 사이의 교육용 순서선이다.
- 전문가 검토 0(모두 MEDICAL_REVIEW_PENDING).

| 기전 | 수업 | 문제 | 자료 근거 | 상태 | 부족한 것 |
|---|---|---|---|---|---|
""" + '\n'.join(f"| {x['name']} ({x['id']}){' — 기존' if x['id'] in old6 else ''} | {x['lesson'] or '-'} | {x['nodes']} | {x['ref_nodes']} | {' '.join(f for f in x['flags'] if f not in ('MECHANISM_REGISTERED', 'MEDICAL_REVIEW_PENDING'))} | {'; '.join(x['lack']) or '-'} |" for x in mech))
    w('CONTENT_VALIDATION_REPORT.md', '# 콘텐츠 검증 (STEP 05-G)\n\n시험: `tests/lesson-bot.js`(실제 play.html, 헤드리스 Edge + GPU). 문제마다 오답 1회 → 상태 유지 확인, 동의어를 번갈아 입력, 3번째 문제에서 일시정지·계속, 끝까지 진행, 기록 저장, 암기·추론 모드 시작, 재시작. 자료 교재 대조는 AI가 했고 전문가 검토가 아니다.\n\n| 수업 | 결과 | 진행 | 물질 이동이 있던 단계 | 오답 때 상태 유지 | 콘솔 오류 | 비고 |\n|---|---|---|---|---|---|---|\n'
      + '\n'.join(f"| {i} {lessons[i]['title']} | {('PASS' if res[i].get('ok') else 'FAIL') if i in res else 'NOT TESTED'} | {str(res[i]['steps']) + '/' + str(res[i]['total']) if i in res else '-'} | {res[i]['moved'] if i in res else '-'} | {res[i]['wrongOk'] if i in res else '-'} | {res[i]['console'] if i in res else '-'} | {'; '.join(res[i]['fails']) if i in res else ''} |" for i in lessons)
      + '\n\n- cv.blood_circulation의 문제 16개 가운데 한 갈래(상대정맥 또는 하대정맥)만 지나므로 15단계가 완주다.\n- 실제 한글 자판 입력(IME)과 실제 휴대폰은 NOT TESTED.\n- 생성 때 검사: 없는 모델·구조·Anchor·노드, 빈 정답·설명, 선언하지 않은 변수는 생성을 막는다(`tools/content/make_flow_lessons.py`).')
    q = learn['quiz']
    json.dump({'note': '퀴즈 난이도 등록부. 기준: 1 = 장기 카드에 있거나 자료에 8쪽 이상 나오는 대표 구조·계통·용어, 2 = 그 밖의 구조·혈관·신경·흐름·기능·기전 순서, 3 = 자료에 거의 안 나오는 깊은 세부 구조·긴 경로(6단계 이상)·병태·기전 방향 예측·임상·계산. 제한 시간·글자 수로 난이도를 바꾸지 않는다.',
               'by_level': learn['stats']['quiz_by_level'], 'by_type_level': {k: dict(collections.Counter(str(x['difficulty']) for x in q[k])) for k in ('structures', 'relations', 'sequences', 'functions', 'pathology', 'mechanisms')},
               'items': {'structures': {x['id']: x['difficulty'] for x in q['structures']}, 'mechanisms': {x['id']: x['difficulty'] for x in q['mechanisms']}, 'relations': {x['edge']: x['difficulty'] for x in q['relations']}}},
              open(os.path.join(D, 'QUIZ_DIFFICULTY_REGISTRY.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
    json.dump({'date': '2026-11-30', 'localization': st, 'models': rows, 'mechanisms': mech, 'mechanism_counts': {'base': len(b), **cnt, 'with_lesson': sum(bool(x['lesson']) for x in b), 'textbook_all': sum(x['nodes'] and x['nodes'] == x['ref_nodes'] for x in b)},
               'selectable': {'atlas_model_structures': 2221, 'micro_components': sum(len(jl(P('content', 'anatomy', 'micro', 'scenes', i + '.structures.json'))['structures']) - 1 for i in idx)}, 'imaging_models': sum(m['model_origin'] == 'IMAGING_DERIVED' for m in idx.values()), 'concept_models': sum(m['model_origin'] == 'PROCEDURAL_CONCEPTUAL' for m in idx.values())},
              open(P('content', 'anatomy', 'registry', 'coverage', 'step05g.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print(cnt, 'lessons tested', len(res), 'ok', sum(bool(r.get('ok')) for r in res.values()))


if __name__ == '__main__':
    main()
