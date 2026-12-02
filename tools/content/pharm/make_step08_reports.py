# STEP 08-C4: 약리학·미생물학 보고서 묶음 (개발 도구, 수업 범위 밖)
# 실행: python tools/content/pharm/make_step08_reports.py [--leaks tools/out/s08/leaks9.json]
# 공개 Registry·콘텐츠 JSON·runs.json만 읽는다. 강의 원문은 읽지 않는다.
import argparse
import csv
import datetime
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DEV = os.path.join(ROOT, 'docs', 'development')
TODAY = datetime.date.today().isoformat()
S08 = ['rx.autonomic', 'rx.pharmacokinetics', 'rx.cns', 'rx.cardiovascular', 'rx.respiratory_gi', 'rx.endocrine',
       'rx.anticancer', 'mi.microbes', 'mi.host_defense', 'rx.antimicrobial']
MICRO_LESSONS = ['mi.microbes', 'mi.host_defense', 'rx.antimicrobial']


def P(*p):
    return os.path.join(ROOT, *p)


def jl(*p):
    return json.load(open(P(*p), encoding='utf-8'))


def wr(name, text):
    with open(os.path.join(DEV, name), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('wrote', name)


def load():
    ix = {l['id']: l for l in jl('content', 'lessons', 'index.json')['lessons']}
    les = {}
    for i in S08:
        if i in ix:
            les[i] = jl(*ix[i]['url'].split('/'))
    return ix, les


def q_nodes(l):
    return [n for n in l['nodes'] if n.get('prompt')]


def kind_of(n):
    q = n.get('question') or {}
    return q.get('input', 'typing') + ':' + q.get('kind', '')


def check_question(n):
    """문제 하나의 형식 검사. 문제 목록을 돌려준다."""
    bad = []
    q = n.get('question') or {}
    inp = q.get('input', 'typing')
    if not n.get('explanation'):
        bad.append('설명 없음')
    lc = n.get('lecture_check') or {}
    if not lc.get('refs'):
        bad.append('근거 쪽 없음')
    if inp == 'typing' and not n.get('accepted_answers'):
        bad.append('허용 정답 없음')
    if inp in ('choice', 'multi'):
        ch = q.get('choices') or []
        if not ch:
            bad.append('선택지 없음')
        if [c for c in ch if not c.get('why')]:
            bad.append('선택지 까닭 빠짐')
        right = len([c for c in ch if c.get('correct')])
        if inp == 'choice' and right != 1:
            bad.append('정답 수 {}'.format(right))
        if inp == 'multi' and right < 1:
            bad.append('정답 없음')
    if inp == 'order':
        if len(q.get('items') or []) < 3:
            bad.append('순서 항목 3개 미만')
        if len(q.get('why') or []) != len(q.get('items') or []):
            bad.append('순서 까닭 수 다름')
    if inp == 'pick':
        if not n.get('anatomical_id'):
            bad.append('고를 구조 없음')
        if not q.get('wrong'):
            bad.append('오답 구조 까닭 없음')
    return bad


def question_report(ix, les, runs, leaks):
    rows = []
    tot = {'q': 0, 'bad': 0}
    kinds = {}
    lines = ['# 문제 검증 보고서 (STEP 08)', '',
             '생성: `tools/content/pharm/make_step08_reports.py` · {}'.format(TODAY), '',
             '대상: STEP 08에서 만든 약리·미생물 10개 단원. 형식 검사는 이 스크립트, 판정 경로는 브라우저 봇(`tests/lesson-bot.js`), 정답 누출은 `tests/ux-scenarios.js` leaks 결과를 옮겨 적었다.', '',
             '| 단원 | 문제 | 종류 | 형식 문제 | 강의 대조(MATCH) | 봇 완주 | 정답 누출 |', '|---|---|---|---|---|---|---|']
    for i in S08:
        if i not in les:
            continue
        qs = q_nodes(les[i])
        kc = {}
        nb = 0
        match = 0
        for n in qs:
            k = kind_of(n)
            kc[k] = kc.get(k, 0) + 1
            kinds[k] = kinds.get(k, 0) + 1
            b = check_question(n)
            if b:
                nb += 1
                rows.append((i, n['node_id'], ', '.join(b)))
            if (n.get('lecture_check') or {}).get('status') == 'MATCH':
                match += 1
        tot['q'] += len(qs)
        tot['bad'] += nb
        r = runs.get(i)
        run = 'NOT TESTED'
        if r:
            run = '{} {}/{}'.format('PASS' if r.get('ok') else 'FAIL', r.get('steps'), r.get('total'))
            if r.get('hash') and ix[i].get('status') == 'NOT_RUN':
                run += ' (내용 바뀜, 다시 실행 필요)'
        lk = leaks.get(i)
        lk_s = 'NOT TESTED' if lk is None else ('0건' if lk == 0 else '{}건'.format(lk))
        kd = ' · '.join('{} {}'.format(k.rstrip(':'), v) for k, v in sorted(kc.items()))
        lines.append('| {} | {} | {} | {} | {}/{} | {} | {} |'.format(i, len(qs), kd, nb, match, len(qs), run, lk_s))
    lines += ['', '합계: 문제 {}개, 형식 문제 {}개.'.format(tot['q'], tot['bad']), '',
              '## 문제 종류 분포', '', '| 입력:종류 | 수 |', '|---|---|']
    for k, v in sorted(kinds.items(), key=lambda a: -a[1]):
        lines.append('| {} | {} |'.format(k, v))
    lines += ['', '## 형식 문제 목록', '']
    if rows:
        lines += ['| 단원 | 노드 | 문제 |', '|---|---|---|'] + ['| {} | {} | {} |'.format(*r) for r in rows]
    else:
        lines.append('없음.')
    lines += ['', '## 검사 기준', '',
              '- 모든 문제: 설명(`explanation`)과 강의 근거 쪽(`lecture_check.refs`)이 있어야 한다.',
              '- 타이핑: `accepted_answers`에 적은 것만 정답이다. 비슷한 말을 자동으로 인정하지 않는다.',
              '- 선택(choice): 정답이 정확히 하나, 선택지마다 까닭(`why`). 여러 개 고르기(multi)는 정답 1개 이상.',
              '- 순서(order): 항목 3개 이상, 항목마다 까닭. 순서가 자료에 정해진 단계만 냈다.',
              '- 구조 고르기(pick): 대상 구조와 오답 구조별 까닭. 반복(인스턴스) 구조는 대상으로 쓰지 않았다.',
              '- 강의 대조 MATCH는 Claude가 강의자료 쪽과 대조한 결과다. 전문가 검토가 아니다(EXPERT_REVIEW_PENDING).',
              '- 교수님 강조 여부는 판단하지 않았다(전사본 없음, `PROFESSOR_EMPHASIS_REGISTRY.json`).']
    wr('QUESTION_VALIDATION_REPORT.md', '\n'.join(lines) + '\n')
    return tot


def pharm_coverage(ix, les):
    reg = jl('docs', 'development', 'DRUG_REGISTRY.json')
    tg = jl('docs', 'development', 'DRUG_TARGET_REGISTRY.json')['targets']
    inv = list(csv.DictReader(open(P('docs', 'development', 'PHARMACOLOGY_CONTENT_INVENTORY.csv'), encoding='utf-8-sig')))
    st = {}
    for r in inv:
        if r['kind'] == 'drug':
            st[r['status']] = st.get(r['status'], 0) + 1
    refs_by_week = {}
    for d in reg['drugs']:
        for r in d.get('refs', []):
            w = r.split(' ')[0]
            refs_by_week.setdefault(w, set()).add(d['drug_id'])
    taught = set()
    for r in inv:
        if r['kind'] == 'drug' and r.get('lessons'):
            for w in r['refs'].split(';'):
                taught.add((w.strip().split(' ')[0], r['id']))
    ms = {}
    for t in tg:
        ms[t['model_status']] = ms.get(t['model_status'], 0) + 1
    lines = ['# 약리학 범위 보고서 (STEP 08)', '', '생성: `tools/content/pharm/make_step08_reports.py` · {}'.format(TODAY), '',
             '분모는 사용자가 준 약리학 강의자료 9개(1·2·3·5·6·7·9·10·13주차)와 자율신경 수용체 표다. 약리학 교재·녹음 전사본은 받지 못했다. 교재가 들어오면 범위를 다시 센다.', '',
             '## Registry', '',
             '- 약물 {}개(분류 {}개). 단원에 쓰인 약물과 등록만 된 약물을 나눠 센다.'.format(reg['count'], len(reg['classes'])),
             '- 상태: ' + ', '.join('{} {}'.format(k, v) for k, v in sorted(st.items())),
             '- 표적 {}개. 모형 상태: '.format(len(tg)) + ', '.join('{} {}'.format(k, v) for k, v in sorted(ms.items())), '',
             '## 강의자료 별 약물 수와 단원에서 다룬 수', '', '| 자료 | 등록 약물 | 단원에서 다룸 |', '|---|---|---|']
    for w in sorted(refs_by_week):
        if not w.startswith('R.P'):
            continue
        n_t = len([1 for (ww, i) in taught if ww == w])
        lines.append('| {} | {} | {} |'.format(w, len(refs_by_week[w]), n_t))
    lines += ['', '## 약리 단원', '', '| 단원 | 제목 | 문제 | 근거 | 상태 |', '|---|---|---|---|---|']
    for i in S08:
        if i.startswith('rx.') and i in ix:
            l = ix[i]
            ev = sorted({r.split(' ')[0] for r in les[i].get('evidence_refs', [])})
            lines.append('| {} | {} | {} | {} | {} |'.format(i, l['title'], l.get('questions'), ', '.join(ev), l.get('status')))
    lines += ['', '## 다루지 않은 것', '',
              '- 등록만 되고 단원에 쓰이지 않은 약물은 `PHARMACOLOGY_CONTENT_INVENTORY.csv`의 REGISTERED_NOT_TAUGHT다. 완료로 세지 않는다.',
              '- 용량·투여 간격·상품명·상호작용 목록은 공개 콘텐츠에 넣지 않았다(개수만 Registry에 있다).',
              '- 표적 모형이 MISSING인 수용체(α1·β1·무스카린 등)는 외부 구조 데이터를 받지 않았다. 받으려면 파일·출처·크기를 알리고 승인을 받는다.',
              '- 항결핵제는 자료에 약 이름 목록만 있어 문제로 내지 않았다.']
    wr('PHARMACOLOGY_COVERAGE_REPORT.md', '\n'.join(lines) + '\n')


def micro_reports(ix, les):
    mo = jl('docs', 'development', 'MICROORGANISM_REGISTRY.json')
    am = jl('docs', 'development', 'ANTIMICROBIAL_MECHANISM_REGISTRY.json')
    man = jl('docs', 'development', 'MICROORGANISM_ASSET_MANIFEST.json')
    tg = {t['target_id']: t for t in jl('docs', 'development', 'DRUG_TARGET_REGISTRY.json')['targets']}
    # 기전 그래프: 미생물 → 계열 모형, 미생물 → 약물, 항균제 계열 → 표적 → 모형, 단원 → 모형
    nodes, edges, seen = [], [], set()

    def node(i, t, label):
        if i not in seen:
            seen.add(i)
            nodes.append({'id': i, 'type': t, 'label': label})

    for m in man['models']:
        node(m['model_id'], 'concept_model', m['name_ko'])
    for o in mo['organisms']:
        node(o['organism_id'], o['type'], o.get('name_ko') or o['scientific_name'])
        if o.get('model'):
            edges.append({'from': o['organism_id'], 'to': o['model'], 'rel': 'REPRESENTED_BY_CLASS_MODEL'})
        for d in o.get('related_drugs', []):
            node('drug.' + d, 'drug', d)
            edges.append({'from': 'drug.' + d, 'to': o['organism_id'], 'rel': 'LISTED_AGAINST', 'refs': o.get('refs', [])[:3]})
    for c in am['classes']:
        node('amc.' + c['class_id'], 'antimicrobial_class', c['name_ko'])
        if c.get('parent_class_id'):
            edges.append({'from': 'amc.' + c['class_id'], 'to': 'amc.' + c['parent_class_id'], 'rel': 'IS_A'})
        if c.get('target_id'):
            t = tg.get(c['target_id'], {})
            node(c['target_id'], 'target', t.get('name_ko', c['target_id']))
            edges.append({'from': 'amc.' + c['class_id'], 'to': c['target_id'], 'rel': 'ACTS_ON', 'refs': c.get('refs', [])})
            if t.get('model'):
                edges.append({'from': c['target_id'], 'to': t['model'], 'rel': 'SHOWN_ON', 'status': t.get('model_status')})
    for i in MICRO_LESSONS:
        if i in ix:
            node(i, 'lesson', ix[i]['title'])
            for m in ix[i].get('models', []):
                if m.startswith('mic.'):
                    edges.append({'from': i, 'to': m, 'rel': 'USES_MODEL'})
    g = {'generated_by': 'tools/content/pharm/make_step08_reports.py', 'date': TODAY,
         'note': '강의자료(R.MI·R.M·R.P13)에서 등록한 미생물·항균제 계열·표적과 개념 모형의 연결. 약물–미생물 연결은 자료에 함께 적힌 것(LISTED_AGAINST)이며 감수성 판정이 아니다.',
         'biosecurity': mo.get('biosecurity'), 'counts': {'nodes': len(nodes), 'edges': len(edges)}, 'nodes': nodes, 'edges': edges}
    json.dump(g, open(os.path.join(DEV, 'MICROBIOLOGY_MECHANISM_GRAPH.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote MICROBIOLOGY_MECHANISM_GRAPH.json', g['counts'])

    by_ms = {}
    for o in mo['organisms']:
        k = (o['type'], o.get('model_status', 'MISSING'))
        by_ms[k] = by_ms.get(k, 0) + 1
    lines = ['# 미생물학 범위 보고서 (STEP 08)', '', '생성: `tools/content/pharm/make_step08_reports.py` · {}'.format(TODAY), '',
             '분모는 미생물학 강의자료 2개(11주차 R.MI, 12주차 R.M, 76쪽)와 약리 13주차(R.P13)의 미생물 언급이다. 미생물학 교재·다른 주차·전사본은 받지 못했다.', '',
             '## Registry', '', '- 미생물 {}개: '.format(mo['count']) + ', '.join('{} {}'.format(k, v) for k, v in mo['by_type'].items()),
             '', '| 종류 | 모형 상태 | 수 |', '|---|---|---|']
    for (t, s), v in sorted(by_ms.items()):
        lines.append('| {} | {} | {} |'.format(t, s, v))
    lines += ['', 'CLASS_CONCEPT_MODEL은 그 종의 모형이 아니라 형태·염색 계열(그람양성 알균, 그람음성 막대균, 효모)의 대표 개념 모형으로 이었다는 뜻이다.', '',
              '## 개념 모형', '', '| 모형 | 원형 | 부위 | 삼각형 | 연결 미생물 | 단원 |', '|---|---|---|---|---|---|']
    for m in man['models']:
        lines.append('| {} {} | {} | {} | {} | {} | {} |'.format(m['model_id'], m['name_ko'], m['archetype'], len(m['parts']), m.get('triangles'), len(m['linked_organisms']), ', '.join(m['lessons'])))
    lines += ['', '## 미생물 단원', '', '| 단원 | 제목 | 문제 | 근거 | 상태 |', '|---|---|---|---|---|']
    for i in MICRO_LESSONS:
        if i in ix:
            ev = sorted({r.split(' ')[0] for r in les[i].get('evidence_refs', [])})
            lines.append('| {} | {} | {} | {} | {} |'.format(i, ix[i]['title'], ix[i].get('questions'), ', '.join(ev), ix[i].get('status')))
    lines += ['', '## 만들지 않은 것', ''] + ['- ' + x for x in man['not_modeled']] + [
        '- 감염관리(손위생·격리 등)는 자료가 적어 별도 단원을 만들지 않았다. 관련 개념은 숙주 방어·항균제 단원에 나눠 넣었다.',
        '- 배양 조건·배지·실험 절차·병원성 강화·내성 유도·유전자 조작은 다루지 않는다(개념 학습 전용).']
    wr('MICROBIOLOGY_COVERAGE_REPORT.md', '\n'.join(lines) + '\n')

    # 항균제 콘텐츠 검증
    al = les.get('rx.antimicrobial')
    lines = ['# 항균제 콘텐츠 검증 (STEP 08-C)', '', '생성: `tools/content/pharm/make_step08_reports.py` · {}'.format(TODAY), '',
             '## 계열 → 표적 → 모형', '', '| 계열 | 표적 | 모형 | 모형 상태 | 근거 |', '|---|---|---|---|---|']
    for c in am['classes']:
        t = tg.get(c.get('target_id') or '', {})
        lines.append('| {} | {} | {} | {} | {} |'.format(c['name_ko'], t.get('name_ko', '—'), t.get('model') or '—', t.get('model_status', 'NO_TARGET'), ', '.join(c.get('refs', [])[:3])))
    lines += ['', '## 단원 rx.antimicrobial 문제', '']
    if al:
        lines += ['| 노드 | 묻는 것 | 종류 | 가리키는 구조 | 근거 |', '|---|---|---|---|---|']
        for n in q_nodes(al):
            lines.append('| {} | {} | {} | {} | {} |'.format(n['node_id'], n['name_ko'], kind_of(n).rstrip(':'), n.get('anatomical_id', ''), ', '.join((n.get('lecture_check') or {}).get('refs', []))))
        lines += ['', '- 한계(콘텐츠 `limits`): ' + al.get('limits', '')]
    lines += ['', '## 확인한 원칙', '',
              '- 내성은 미생물에 생긴다(환자에게 생기지 않는다)는 자료의 설명을 오답 까닭에 그대로 썼다.',
              '- 세균 50S/30S 리보솜 문제는 세균 모형의 70S 리보솜만 가리킨다. 진핵 리보솜 모형(`org.ribosome`)은 쓰지 않았다.',
              '- 결합 위치는 구조 단위(세포벽·리보솜)까지만 가리킨다. 분자 결합 부위라고 쓰지 않는다.',
              '- 감수성 검사·배양 방법, 용량·투여 간격은 다루지 않는다.',
              '- 항결핵제·항산성균 세포벽 성분은 자료에 설명이 없어 문제·모형을 만들지 않았다.']
    wr('ANTIMICROBIAL_CONTENT_VALIDATION.md', '\n'.join(lines) + '\n')


def model_inventory(ix, les):
    man = {}
    for a in jl('content', 'assets', 'manifest.json')['assets']:
        man[a['asset_id']] = a
        man[a['url'].rsplit('/', 1)[-1][:-4]] = a
    rows = []
    for i in S08:
        if i not in les:
            continue
        for m in les[i].get('required_models') or ix[i].get('models', []):
            a = man.get(m)
            path = (a or {}).get('url') or ''
            exists = bool(path) and os.path.exists(P(*path.split('/')))
            rows.append({'lesson': i, 'model_id': m, 'in_manifest': 'yes' if a else 'no', 'file_exists': 'yes' if exists else 'no',
                         'origin': (a or {}).get('source_category') or (a or {}).get('source') or '',
                         'status': 'AVAILABLE' if exists else 'MISSING'})
    tg = jl('docs', 'development', 'DRUG_TARGET_REGISTRY.json')['targets']
    for t in tg:
        if t['model_status'] == 'MISSING':
            rows.append({'lesson': '', 'model_id': t['target_id'], 'in_manifest': 'no', 'file_exists': 'no', 'origin': t['target_type'], 'status': 'MISSING_TARGET_MODEL'})
    with open(os.path.join(DEV, 'REQUIRED_MODEL_INVENTORY.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['lesson', 'model_id', 'in_manifest', 'file_exists', 'origin', 'status'])
        w.writeheader()
        w.writerows(rows)
    print('wrote REQUIRED_MODEL_INVENTORY.csv', len(rows))
    miss_l = [r for r in rows if r['lesson'] and r['status'] != 'AVAILABLE']
    miss_t = [r for r in rows if r['status'] == 'MISSING_TARGET_MODEL']
    man_m = jl('docs', 'development', 'MICROORGANISM_ASSET_MANIFEST.json')
    lines = ['# 남은 모형 부족 (STEP 08)', '', '생성: `tools/content/pharm/make_step08_reports.py` · {}'.format(TODAY), '',
             '## 단원이 쓰는 모형', '', '단원이 요구한 모형 {}건 가운데 없는 것 {}건.'.format(len([r for r in rows if r['lesson']]), len(miss_l))]
    lines += ['- {} → {}'.format(r['lesson'], r['model_id']) for r in miss_l]
    lines += ['', '## 표적 모형이 없는 것 ({}개)'.format(len(miss_t)), '',
              '약물 표적 가운데 3D 모형이 없는 것. 문제는 이 표적을 3D로 가리키지 않고 세포·조직 모형이나 글자로 물었다. 분자 구조를 받으려면 PDB 등 외부 파일을 받아야 하므로 승인이 필요하다.', '']
    lines += ['- {} ({})'.format(r['model_id'], r['origin']) for r in miss_t]
    lines += ['', '## 미생물 모형에 없는 것', ''] + ['- ' + x for x in man_m['not_modeled']]
    wr('REMAINING_MODEL_GAPS.md', '\n'.join(lines) + '\n')


def sync_report(ix, les, runs, leaks):
    hud = jl('content', 'hud', 'lessons.json')['lessons']
    cin = jl('content', 'cinema', 'lessons.json')
    cl = cin.get('lessons', cin)
    lines = ['# 게임 동기화 보고서 (STEP 08)', '', '생성: `tools/content/pharm/make_step08_reports.py` · {}'.format(TODAY), '',
             '단원마다 연출(`content/cinema/lessons.json`), 기전 HUD(`content/hud/lessons.json`), 질문 장면(asks), 봇 완주, 정답 누출을 맞춰 본다. 엔진 코드는 바꾸지 않았다.', '',
             '| 단원 | 문제 | 연출 모형 | 질문 장면 | HUD 칸 | HUD가 덮은 문제 | 완주 | 누출 |', '|---|---|---|---|---|---|---|---|']
    for i in S08:
        if i not in les:
            continue
        nq = len(q_nodes(les[i]))
        c = cl.get(i, {}) if isinstance(cl, dict) else {}
        shots = len(c.get('models', {}))
        asks = len(c.get('asks', {}))
        h = hud.get(i) if isinstance(hud, dict) else None
        groups = len((h or {}).get('groups', [])) if h else 0
        cover = set()
        for g in (h or {}).get('groups', []):
            for s in g.get('nodes', []):
                cover.add(s)
        r = runs.get(i)
        run = 'NOT TESTED' if not r else ('PASS' if r.get('ok') else 'FAIL')
        lk = leaks.get(i)
        lines.append('| {} | {} | {} | {} | {} | {}/{} | {} | {} |'.format(i, nq, shots, asks, groups, len(cover), nq, run, 'NOT TESTED' if lk is None else lk))
    lines += ['', '- HUD 칸 이름에 정답을 쓰지 않았다(`make_hud.py` 검사).',
              '- 질문 장면 종류는 미생물 구조 단원만 `here`(지금 구조를 보고 묻는다), 나머지는 `mechanism`이다.',
              '- 연출이 실패해도 학습은 진행한다(Camera Director 규칙). 완주 결과는 `content/lessons/runs.json`.']
    wr('GAMEPLAY_SYNCHRONIZATION_REPORT.md', '\n'.join(lines) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--leaks', help='{lesson_id: 누출 건수} JSON')
    a = ap.parse_args()
    leaks = json.load(open(a.leaks, encoding='utf-8')) if a.leaks and os.path.exists(a.leaks) else {}
    ix, les = load()
    runs = jl('content', 'lessons', 'runs.json')['runs']
    question_report(ix, les, runs, leaks)
    pharm_coverage(ix, les)
    micro_reports(ix, les)
    model_inventory(ix, les)
    sync_report(ix, les, runs, leaks)


if __name__ == '__main__':
    main()
