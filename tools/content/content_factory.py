# STEP 06 경량 콘텐츠 공장 명령줄 도구 (개발 도구, 수업 범위 밖). 화면 편집기가 아니다.
# python tools/content/content_factory.py template [파일]            새 콘텐츠 틀
#                                         resolve  [콘텐츠 id …]      필요한 모델·구조가 있는지 (Asset Resolver)
#                                         route    <시작> <목표> [대상]  전신 연결망 경로와 실패 까닭 (Route Resolver)
#                                         validate [콘텐츠 id …]      오류·경고 (오류가 있으면 종료 코드 1)
#                                         evidence [콘텐츠 id …]      문제마다 자료 근거
#                                         register [--results 결과.json …]  목록(index.json) 자동 등록. 브라우저 완주 결과가 없으면 공개하지 않는다
#                                         jobs <출력.json> [id …]     브라우저 완주 시험 작업 파일
import glob
import hashlib
import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'py'))
P = lambda *a: os.path.join(ROOT, *a)
jl = lambda p: json.load(open(p, encoding='utf-8'))
LES = P('content', 'lessons')
DATE = '2026-11-30'
FLOW_TYPES = ('ROUTE_FLOW', 'CAUSAL_FLOW', 'STATE_FLOW', 'MOLECULAR_FLOW', 'PARALLEL_FLOW', 'FEEDBACK_FLOW', 'PATHOLOGY_FLOW', 'CLINICAL_FLOW', 'INTERACTIVE_SIMULATION')
VISUAL = ('TEXT_ONLY', 'STRUCTURE_VIEW', 'CONCEPTUAL_3D', 'ANIMATED_3D', 'STATE_INTERACTIVE', 'MULTISCALE_INTERACTIVE')
CLINICAL = ('purpose', 'contraindications', 'cautions', 'supplies', 'anatomy', 'ordered_steps', 'flexible_steps', 'assessment', 'safety_checks', 'end_condition')
CODE = re.compile(r'(\beval\s*\(|new Function|<script|javascript:|__import__|\bexec\s*\()', re.I)
PRIVATE = re.compile(r'(references/nursing|[A-Za-z]:\\\\|[A-Za-z]:/Users|\.pdf\b|\.hwp\b|\.pptx\b)', re.I)


def jd(path, obj):
    """임시 파일에 다 쓴 뒤 바꾼다(중간에 멈춰도 이전 파일이 남는다 — 두 단계 저장)."""
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix='.tmp')
    with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    json.load(open(tmp, encoding='utf-8'))
    os.replace(tmp, path)


def lessons():
    out = {}
    for p in sorted(glob.glob(os.path.join(LES, '**', '*.json'), recursive=True)):
        d = jl(p)
        if d.get('version') == 2 and 'nodes' in d and 'edges' in d:
            url = os.path.relpath(p, ROOT).replace('\\', '/')
            if d['id'] in out:
                raise SystemExit(f'콘텐츠 ID 중복: {d["id"]} ({url}, {out[d["id"]][0]})')
            out[d['id']] = (url, d)
    return out


def files_of(url):
    d = os.path.dirname(P(url))
    return sorted(glob.glob(os.path.join(d, '*.json'))) if '/flow/' in url else [P(url)]


def digest(url):
    h = hashlib.sha256()
    for p in files_of(url):
        h.update(json.dumps(jl(p), ensure_ascii=False, sort_keys=True).encode('utf-8'))
    return h.hexdigest()[:16]


def ids_in(paths):
    """데이터 파일들에서 경로·Checkpoint·타임라인·애니메이션·구조·Anchor·장면·Actor ID를 모은다."""
    keys = {'path_id', 'checkpoint_id', 'timeline_id', 'animation_id', 'anatomical_id', 'anchor_id', 'scene_id', 'actor_id', 'id'}
    out = {k: set() for k in keys}

    def walk(o):
        stack = [o]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                for k, v in x.items():
                    if k in keys and isinstance(v, str):
                        out[k].add(v)
                    elif isinstance(v, (dict, list)):
                        stack.append(v)
            elif isinstance(x, list):
                stack.extend(x)
    for p in paths:
        walk(jl(p))
    return out


def data_files(url, d):
    sc = d['scene']
    fs = []
    if sc['type'] == 'sandbox':
        return [P(sc['catalog'])] + glob.glob(P('content', 'sandbox', 'motion', '*.json'))
    fs.append(P(sc['url']))
    s = jl(P(sc['url']))
    for k in ('object_mapping', 'anchors'):
        if s.get(k):
            fs.append(P(s[k]))
    for v in (s.get('motion') or {}).values():
        if isinstance(v, str) and v.endswith('.json'):
            fs.append(P(v))
    if sc.get('animations'):
        fs.append(P(sc['animations']))
    if '/flow/' not in url:
        fs += glob.glob(P('content', 'micro', '*.json')) + glob.glob(P('content', 'animations', '*.json'))
    return fs


def evidence(d):
    tot = len(d['nodes'])
    src = sum(1 for n in d['nodes'] if (n.get('lecture_check') or {}).get('refs'))
    return src, tot


def ev_status(d):
    """근거가 있는 상태만. 전문가 검토는 사람만 올린다."""
    refs = {r.split(' ')[0] for n in d['nodes'] for r in (n.get('lecture_check') or {}).get('refs', [])}
    al = jl(P('tools', 'references', 'evidence_src.json'))['refs']
    kinds = {al[r]['source_type'] for r in refs if r in al}
    text = ' '.join(r for n in d['nodes'] for r in (n.get('lecture_check') or {}).get('refs', []))
    out = []
    if 'TEXTBOOK' in kinds or '교재' in text:
        out.append('TEXTBOOK_CHECKED')
    if 'LECTURE' in kinds or '주 ' in text or '강의' in text or '약리' in text:
        out.append('LECTURE_CHECKED')
    if '그림' in text:
        out.append('FIGURE_CHECKED')
    if d.get('physiology') and refs | ({'x'} if text else set()):
        out.append('PHYSIOLOGY_CHECKED')
    s, t = evidence(d)
    if s * 2 < t:
        out.append('SOURCE_INSUFFICIENT')
    return out + ['EXPERT_REVIEW_PENDING']


def validate_one(lid, url, d, every, meta):
    import content_loader
    E, W = [], []
    raw = json.dumps(d, ensure_ascii=False)
    for rx, name in ((CODE, '실행 코드 문자열'), (PRIVATE, '비공개 자료 경로')):
        m = rx.search(raw)
        if m:
            E.append(f'{name}: {m.group(0)}')
    if 'EXPERT_REVIEWED' in raw:
        E.append('전문가 검토 기록 없이 EXPERT_REVIEWED')
    r = content_loader.validate(content_loader.upgrade(d))
    E += r['errors']
    W += r['warnings']
    if r['errors']:
        return E, W      # 규칙이 깨진 데이터는 더 들여다보지 않는다
    # 장면·자산
    try:
        fs = data_files(url, d)
    except FileNotFoundError as x:
        return E + [f'장면 파일 없음: {x.filename}'], W
    miss = [f for f in fs if not os.path.exists(f)]
    if miss:
        return E + [f'데이터 파일 없음: {os.path.relpath(m, ROOT)}' for m in miss], W
    I = ids_in(fs)
    if d['scene']['type'] == 'anatomy':
        for a in jl(P(d['scene']['url'])).get('assets', []):
            if not os.path.exists(P(a['url'])):
                E.append(f'모델 파일 없음: {a["url"]}')
        for n in d['nodes']:
            if n.get('anatomical_id') and n['anatomical_id'] not in I['anatomical_id']:
                E.append(f'{n["node_id"]}: 없는 구조 {n["anatomical_id"]}')
            if n.get('anchor_id') and n['anchor_id'] not in I['anchor_id']:
                E.append(f'{n["node_id"]}: 없는 Anchor {n["anchor_id"]}')
    for e in d['edges']:
        eid = e['edge_id']
        for k, where in (('path_id', 'path_id'), ('checkpoint_id', 'checkpoint_id'), ('timeline_id', 'timeline_id')):
            if e.get(k) and e[k] not in I[where]:
                E.append(f'{eid}: 없는 {k} {e[k]}')
        if e.get('transition_type') == 'scene' and e['scale'].get('scene_id') not in I['scene_id'] | I['id']:
            E.append(f'{eid}: 없는 스케일 장면 {e["scale"].get("scene_id")}')
    # 동시에 열리는 후보의 정답이 겹치면 어느 쪽인지 정할 수 없다
    norm = lambda s: re.sub(r'\s+', '', s).lower()
    nm = {n['node_id']: n for n in d['nodes']}
    by = {}
    for e in d['edges']:
        by.setdefault(e['source_node'], []).append(e)
    for s, es in by.items():
        seen = {}
        for e in es:
            if e.get('condition'):
                continue
            for a in nm[e['target_node']]['accepted_answers']:
                o = seen.setdefault(norm(a), e['target_node'])
                if o != e['target_node'] and not (nm[o].get('requires') or nm[e['target_node']].get('requires')):
                    E.append(f'{s}: 갈림길의 정답이 겹침 "{a}" ({o}, {e["target_node"]})')
    # 자료
    al = jl(P('tools', 'references', 'evidence_src.json'))['refs']
    for n in d['nodes']:
        lc = n.get('lecture_check') or {}
        for x in lc.get('refs', []):
            a = x.split(' ')[0]
            if a.startswith('R.'):
                if a not in al:
                    E.append(f'{n["node_id"]}: 없는 자료 별칭 {a}')
                if not re.search(r' p\d', x):
                    E.append(f'{n["node_id"]}: 쪽 번호 없는 근거 {x}')
        if not lid.startswith('test.') and not lc.get('refs'):
            W.append(f'{n["node_id"]}: 자료 근거 없음({", ".join(lc.get("unconfirmed") or []) or "사유 없음"})')
        if not n.get('hint') or not n.get('explanation'):
            W.append(f'{n["node_id"]}: 힌트·설명 없음')
        q = n.get('question') or {}
        if q.get('kind') == 'calculation' and not any(c.isdigit() for c in ''.join(n['accepted_answers'])):
            E.append(f'{n["node_id"]}: 계산 문제의 정답에 숫자가 없음')
    # 생리
    ph = d.get('physiology')
    if ph:
        if not os.path.exists(P(ph['model'])):
            E.append(f'생리 모델 없음 {ph["model"]}')
        else:
            m = jl(P(ph['model']))
            vs = {v['variable_id'] for v in m['variables']}
            for e in d['edges']:
                for op in (e.get('physiology') or {}).get('ops', []):
                    for c in op.get('changes', []):
                        if c['var'] not in vs:
                            E.append(f'{e["edge_id"]}: 없는 상태 변수 {c["var"]}')
                for v in e.get('physiology_hide', []):
                    if v not in vs:
                        E.append(f'{e["edge_id"]}: 없는 숨김 변수 {v}')
            for v in ph.get('monitor', []):
                if v not in vs:
                    E.append(f'없는 모니터 변수 {v}')
    elif any(e.get('physiology') for e in d['edges']):
        E.append('생리 모델 없이 physiology.ops를 씀')
    # 분류
    if lid.startswith('test.'):
        return E, W
    mt = meta.get(lid)
    if not mt:
        return E + ['lesson_meta.json에 분류 정보가 없음'], W
    for f in mt['flow_types']:
        if f not in FLOW_TYPES:
            E.append(f'모르는 flow_type {f}')
    if mt['visual'] not in VISUAL:
        E.append(f'모르는 visual {mt["visual"]}')
    for x in mt.get('prerequisites', []):
        if x not in every:
            E.append(f'없는 선행 콘텐츠 {x}')
    if 'CLINICAL_FLOW' in mt['flow_types']:
        for f in CLINICAL:
            if not (d.get('clinical') or {}).get(f):
                E.append(f'CLINICAL_FLOW: clinical.{f} 없음')
    if 'PARALLEL_FLOW' in mt['flow_types'] and not any(n.get('requires') for n in d['nodes']) and not any(len([1 for s in (t.get('steps') or []) if s.get('type') == 'parallel']) for t in timelines(d)):
        W.append('PARALLEL_FLOW인데 병렬 갈래·병렬 타임라인이 없음')
    if not d.get('limits') and not d.get('verification_note'):
        E.append('한계 설명 없음')
    return E, W


def timelines(d):
    p = d['scene'].get('animations')
    return jl(P(p)).get('timelines', []) if p else []


def status_of(lid, url, d, E, run):
    if E:
        return 'BLOCKED', False
    if not run or not run.get('ok') or run.get('hash') != digest(url):
        return 'NOT_RUN', False
    s, t = evidence(d)
    return ('PLAYABLE' if s * 2 >= t else 'PARTIALLY_PLAYABLE'), True


def models_of(d):
    if d.get('required_models'):
        return d['required_models']
    return [a['asset_id'] for a in jl(P(d['scene']['url'])).get('assets', []) if a.get('load') == 'initial'] if d['scene']['type'] == 'anatomy' else []


def qtypes(d):
    out = {}
    for n in d['nodes']:
        q = n.get('question')
        k = q['kind'] if q else 'typing'
        out[k] = out.get(k, 0) + 1
    return out


def register(results=()):
    every = lessons()
    meta = jl(os.path.join(HERE, 'lesson_meta.json'))['lessons']
    rp = os.path.join(LES, 'runs.json')
    runs = jl(rp)['runs'] if os.path.exists(rp) else {}
    for f in results:
        for r in jl(f)['results']:
            v = r.get('eval')
            if isinstance(v, dict) and v.get('id') in every:
                runs[v['id']] = {'date': DATE, 'ok': bool(v.get('ok')) and not r['errors'], 'steps': v['steps'], 'total': v['total'], 'console_errors': len(r['errors']), 'hash': digest(every[v['id']][0])}
    old = [x['id'] for x in jl(os.path.join(LES, 'index.json'))['lessons']]
    order = [i for i in old if i in every and not i.startswith('test.')] + [i for i in every if i not in old and not i.startswith('test.')] + [i for i in every if i.startswith('test.')]
    rows, rep = [], []
    for lid in order:
        url, d = every[lid]
        E, W = validate_one(lid, url, d, every, meta)
        base = {'id': lid, 'url': url, 'system': d['system'] if d['system'] != 'cardiovascular' else '심혈관계', 'title': d['title'], 'kind': 'concept' if d['scene']['type'] == 'sandbox' else 'anatomy'}
        if lid.startswith('test.'):
            base['system'] = '테스트'
            base['status'] = 'TEST'
            base['playable'] = not E
        else:
            m = meta.get(lid, {})
            st, play = status_of(lid, url, d, E, runs.get(lid))
            if m.get('private'):
                st, play = 'PRIVATE', False   # 사용자가 비공개로 정한 콘텐츠: 목록·준비 중·직접 주소 모두에서 숨긴다
            s, t = evidence(d)
            base.update({'version': d.get('content_version', '0.1.0'), 'subjects': m.get('subjects') or d.get('subjects') or [], 'chapter': m.get('chapter', ''), 'mechanism_ids': m.get('mechanisms') or [d.get('mechanism_id', lid)],
                         'difficulty': m.get('difficulty', 2), 'flow_types': m.get('flow_types', []), 'visual_level': m.get('visual', ''), 'models': models_of(d), 'question_types': qtypes(d),
                         'questions': t, 'evidence': {'sourced': s, 'total': t}, 'verification_status': ev_status(d), 'prerequisites': m.get('prerequisites', []), 'status': st, 'playable': play})
        rows.append(base)
        rep.append((lid, E, W, base))
    jd(rp, {'note': 'tests/lesson-bot.js 완주 기록. hash가 지금 콘텐츠와 다르면 다시 실행해야 공개된다.', 'runs': {k: runs[k] for k in sorted(runs) if k in every}})
    jd(os.path.join(LES, 'index.json'), {'version': 2, 'generated_by': 'tools/content/content_factory.py register', 'lessons': rows})
    return rep


TEMPLATE = {
    'note': 'tools/content/flow_lessons_06.py에 옮겨 쓰는 틀이다. 실행 코드·비공개 경로·지어낸 쪽 번호를 넣지 않는다.',
    'lesson': {'id': 'mx.example', 'mech': 'mx.example', 'title': '제목', 'system': '계통', 'subjects': ['과목'], 'actor': 'marker', 'models': ['fu.nephron'], 'goal': '학습 목표', 'vars': {'state': '처음'}, 'labels': {'state': '상태'}, 'limits': '한계', 'physiology': None, 'clinical': None,
               'steps': [{'a': '정답|동의어|english', 'q': '질문', 'r': '추론 질문', 'e': '설명', 'h': '힌트', 't': 'fu.nephron.pct_0', 'ref': ['R.K p1'], 'u': [], 'v': {'state': '다음'}, 'fx': [['pulse', 'fu.nephron.pct_0']], 'par': None, 'ops': None, 'hide': None,
                          'ev': [{'event': 'FOCUS_STRUCTURE', 'target': 'fu.nephron.pct_0'}],
                          'question': {'input': 'choice', 'kind': 'cause', 'choices': [{'text': '맞는 답', 'correct': True, 'why': '맞는 까닭'}, {'text': '틀린 답', 'correct': False, 'why': '틀린 까닭'}]}}]},
    'meta': {'chapter': '단원', 'flow_types': ['CAUSAL_FLOW'], 'difficulty': 2, 'prerequisites': [], 'visual': 'ANIMATED_3D'},
    'allowed': {'flow_types': FLOW_TYPES, 'visual': VISUAL, 'question.input': ['typing', 'choice', 'multi', 'order', 'pick'],
                'question.kind': ['type_ko', 'type_en', 'structure', 'choice', 'multi', 'order', 'cause', 'result', 'direction', 'compare', 'nursing_order', 'find_error', 'rationale', 'calculation'], 'clinical': CLINICAL},
}


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = argv[0] if argv else ''
    rest = argv[1:]
    if cmd == 'template':
        out = rest[0] if rest else P('docs', 'development', 'CONTENT_TEMPLATE.json')
        jd(os.path.abspath(out), TEMPLATE)
        print('틀', out)
        return 0
    if cmd == 'route':
        import anatomical_graph as G
        import route_finder as R
        G.load(jl(P('content', 'anatomy', 'connectivity', 'runtime', 'graph.json')))
        name = {G.NODES[n][0]: n for n in G.NODES}
        a, b = (name.get(x, x) for x in rest[:2])
        r = R.find_route(a, b, {'entity': rest[2]} if len(rest) > 2 else {})
        if r['ok']:
            print('경로:', ' → '.join(r['names']), '| 3D 구간', len(r['paths_3d']), '| 3D 없음', len(r['edges_without_3d_path']))
        else:
            why = r['message']
            if a not in G.NODES:
                why = f'시작 구조가 연결망에 없음: {a}'
            elif b not in G.NODES:
                why = f'목표 구조가 연결망에 없음: {b}'
            elif len(rest) > 2 and R.find_route(a, b, {})['ok']:
                why = f'연결은 있으나 {rest[2]}은(는) 이 길로 갈 수 없음(이동 대상 규칙). 교환 인터페이스나 다른 대상을 확인'
            else:
                why += ' — 근거 있는 이동 관계가 없음(연결망 원본 curated_networks.json 확인)'
            print('실패:', why)
        return 0 if r['ok'] else 1
    if cmd == 'register':
        res = [x for x in rest if x != '--results']
        rep = register(res)
        for lid, E, W, b in rep:
            print(f"{b['status']:18} {'공개' if b['playable'] else '비공개'} {lid} 오류 {len(E)} 경고 {len(W)}")
        return 1 if any(E for _, E, _, _ in rep) else 0
    every = lessons()
    meta = jl(os.path.join(HERE, 'lesson_meta.json'))['lessons']
    pick = [i for i in every if not rest or i in rest]
    if cmd == 'validate':
        bad = 0
        for i in pick:
            E, W = validate_one(i, *every[i], every, meta)
            bad += bool(E)
            print(f'{"오류" if E else "정상"} {i} 오류 {len(E)} 경고 {len(W)}')
            for x in E:
                print('   [오류]', x)
            for x in (W if rest else []):
                print('   [경고]', x)
        return 1 if bad else 0
    if cmd == 'evidence':
        for i in pick:
            if i.startswith('test.'):
                continue
            s, t = evidence(every[i][1])
            print(f'{i} {s}/{t} {ev_status(every[i][1])}')
            for n in every[i][1]['nodes'] if rest else []:
                print('   ', n['name_ko'], (n.get('lecture_check') or {}).get('refs'), (n.get('lecture_check') or {}).get('unconfirmed'))
        return 0
    if cmd == 'resolve':
        mic = {m['id'] for m in jl(P('content', 'anatomy', 'micro', 'index.json'))['models']}
        for i in pick:
            url, d = every[i]
            for m in models_of(d):
                ok = m in mic or os.path.exists(P('content', 'anatomy', 'micro', 'scenes', m + '.json'))
                print(i, m, '있음(미세 모델)' if ok else '장면 자산(해부 모델)')
        return 0
    if cmd == 'jobs':
        ids = rest[1:] or [i for i in every if not i.startswith('test.')]
        jd(os.path.abspath(rest[0]), [{'name': i.replace('.', '_'), 'url': f'http://localhost:8771/play.html?lesson={i}', 'ready_expr': '!!window.__play', 'wait_ms': 300, 'eval': "import('/tests/lesson-bot.js').then(m=>m.run())", 'after_eval_ms': 200, 'width': 1300, 'height': 820} for i in ids])
        print('작업', len(ids))
        return 0
    print(open(__file__, encoding='utf-8').read().split('import glob')[0])
    return 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
