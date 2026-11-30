# STEP 05-E Atlas 학습 데이터 생성 (개발 도구, 수업 범위 밖)
# 입력: tools/anatomy/atlas/atlas_learning_src.json(직접 작성) · Atlas 구조·장면 · Registry 정답 동의어 · 미세 목록 · 연결망 · 기전 준비도 · 수업 목록
# 출력: content/anatomy/atlas/learning.json (정보 패널·기전 미리보기·병태 비교·Preset·퀴즈 문제 은행)
# 원칙: 근거 별칭은 evidence_src.json에 있는 것만 쓴다(없으면 실패). 모델 없는 구조는 3D 선택 문제(locate)에 쓰지 않는다.
#      정답은 이름(name_ko·name_en)과 Registry answer_synonyms_ko만 허용한다(비슷한 말 자동 허용 없음).
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
J = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding='utf-8'))  # noqa: E731


def main():
    src = J('tools', 'anatomy', 'atlas', 'atlas_learning_src.json')
    ev = J('tools', 'references', 'evidence_src.json')['refs']
    scene = J('content', 'anatomy', 'atlas', 'scene.json')
    S = J('content', 'anatomy', 'atlas', 'structures.json')['structures']
    by = {s['anatomical_id']: s for s in S}
    micro = {m['id']: m for m in J('content', 'anatomy', 'micro', 'index.json')['models']}
    lessons = {l['id']: l for l in J('content', 'lessons', 'index.json')['lessons']}
    mk = {m['mechanism_id']: m for m in J('tools', 'anatomy', 'connectivity', 'mechanisms.json')['mechanisms']}
    ready = {m['mechanism_id']: m for m in J('content', 'physiology', 'requirements', 'mechanism-readiness.json')['mechanisms']}
    layer_ids = {l['id'] for l in scene['layers']}
    errors = []

    def refs(lst):
        out = []
        for a, page in lst:
            if a not in ev:
                errors.append(f'근거 별칭 없음: {a}')
                continue
            out.append({'alias': a, 'page': page, 'label': ev[a]['label'], 'type': ev[a]['source_type']})
        return out

    # 정답 동의어(Registry answer_synonyms_ko)
    ans = {}
    cdir = os.path.join(ROOT, 'content', 'anatomy', 'registry', 'concepts')
    for f in os.listdir(cdir):
        d = json.load(open(os.path.join(cdir, f), encoding='utf-8'))
        for c in d.get('concepts', []):
            if c.get('answer_synonyms_ko'):
                ans[c['anatomical_id']] = c['answer_synonyms_ko']

    organs = []
    by_id = {}
    for o in src['organs']:
        miss = [i for i in o['ids'] if i not in by]
        if miss:
            errors.append(f"{o['key']}: Atlas에 없는 구조 {miss}")
        o2 = {k: v for k, v in o.items() if k != 'evidence'}
        o2['evidence'] = refs(o['evidence'])
        o2['micro'] = sorted({m['id'] for m in micro.values() for i in o['ids'] if f'atlas:{i}' in (m.get('parents') or [])})
        organs.append(o2)
        for i in o['ids']:
            by_id[i] = o['key']
    groups = []
    for g in src['groups']:
        g2 = {k: v for k, v in g.items() if k != 'evidence'}
        g2['evidence'] = refs(g['evidence'])
        groups.append(g2)

    # 기전: 시범 기전(mx.*) + 수업 전용 기전(cv.*) — 재생 가능 = 실제 수업 콘텐츠가 있을 때만
    mechanisms = {}
    want = set(mk) | set(src['lessons']) | {m for o in src['organs'] for m in o['mechanisms']} | {m for g in src['groups'] for m in g['mechanisms']}
    for mid in sorted(want):
        m = mk.get(mid)
        lid = src['lessons'].get(mid)
        if lid and lid not in lessons:
            errors.append(f'수업 없음: {lid}')
            lid = None
        r = ready.get(mid, {})
        mechanisms[mid] = {
            'id': mid, 'name_ko': (m or {}).get('name_ko') or src['mechanism_names'].get(mid, mid),
            'lesson': lid, 'lesson_title': lessons[lid]['title'] if lid else None,
            'readiness': r.get('readiness') or ('LESSON_READY' if lid else 'NOT_REGISTERED'),
            'issues': r.get('issue_categories', []),
            'routes': (m or {}).get('routes', []), 'micro': [x for x in (m or {}).get('micro', []) if x in micro],
            'micro_missing': [x for x in (m or {}).get('micro', []) if x not in micro],
            'evidence': refs((m or {}).get('evidence', [])),
        }

    pairs = []
    for p in src['pathology_pairs']:
        for k in ('normal', 'pathology'):
            if p[k] not in micro:
                errors.append(f"병태 비교 모델 없음: {p[k]}")
        p2 = {k: v for k, v in p.items() if k != 'evidence'}
        p2['evidence'] = refs(p['evidence'])
        p2['normal_ko'] = micro[p['normal']]['ko']
        p2['pathology_ko'] = micro[p['pathology']]['ko']
        pairs.append(p2)

    presets = []
    for p in src['presets']:
        bad = [l for l in p['layers'] + list(p.get('opacity', {})) if l not in layer_ids]
        if bad:
            errors.append(f"Preset {p['id']}: 없는 레이어 {bad}")
        presets.append(p)

    # ---------- 퀴즈 문제 은행 ----------
    def answers_of(s):
        a = [s['name_ko'], s['name_en']] + ans.get(s['anatomical_id'], [])
        out = []
        en = s['name_en'].lower()
        side = '왼좌' if en.startswith('left ') else '오른우' if en.startswith('right ') else ''
        for x in a:
            # 좌우가 있는 구조: 쪽을 밝히지 않은 이름이나 반대쪽 이름은 정답으로 인정하지 않는다
            if side and any('가' <= ch <= '힣' for ch in x) and not (x.startswith('왼') or x.startswith('좌') if side[0] == '왼' else x.startswith('오른') or x.startswith('우')):
                continue
            if x and x not in out:
                out.append(x)
        return out
    pool = []
    seen_names = {}
    # STEP 05-G: 용어 파이프라인에서 근거가 확인된 이름(cf)도 문제로 쓴다. 후보 이름은 쓰지 않는다.
    tpath = os.path.join(ROOT, 'content', 'anatomy', 'terminology', 'atlas-terms.json')
    TERMS = json.load(open(tpath, encoding='utf-8')) if os.path.exists(tpath) else {'terms': {}, 'confirmed_statuses': []}
    ppath = os.path.join(ROOT, 'references', 'nursing', 'analysis', 'TERMINOLOGY_EVIDENCE_PRIVATE.json')
    PRIV = json.load(open(ppath, encoding='utf-8'))['evidence'] if os.path.exists(ppath) else {}
    def confirmed_name(s):
        t = TERMS['terms'].get(s['anatomical_id']) or {}
        if any(x in TERMS['confirmed_statuses'] for x in t.get('st', [])) and t.get('cf'):
            return (t['s'] if t['s'] in t['cf'] else t['cf'][0]), t['cf']
        return None, []
    def seen_pages(s):
        e = PRIV.get(s['anatomical_id']) or {}
        return len(e.get('pairs', [])) + sum(len(v) for v in (e.get('seen') or {}).values())
    for s in S:
        old = s.get('name_ko_status') in ('REGISTRY', 'DERIVED_SIDE_PREFIX')
        cname, cf = confirmed_name(s)
        if not old and not cname:
            continue                       # 한글 이름이 확정되지 않은 구조는 문제로 쓰지 않는다
        if not old:
            s = {**s, 'name_ko': cname}
            ans.setdefault(s['anatomical_id'], []).extend(cf)
        else:
            ans.setdefault(s['anatomical_id'], []).extend(cf)
        tt = (TERMS['terms'].get(s['anatomical_id']) or {}).get('t')
        if tt and cf:
            ans.setdefault(s['anatomical_id'], []).append(tt)      # 교재가 쓰는 이름도 정답
        if not s['objects'] or s.get('default_hidden') or s['anatomical_group'] == 'alternates':
            continue
        seen_names.setdefault(s['name_ko'], []).append(s['anatomical_id'])
        pool.append(s)
    parents = {s['anatomical_id']: s.get('parent_id') for s in S}
    def depth(i):
        d, seen = 0, set()
        while parents.get(i) and i not in seen:
            seen.add(i)
            i = parents[i]
            d += 1
        return d
    # 난이도: 1 = 장기 카드에 있거나 자료에 자주 나오는 대표 구조(8쪽 이상), 3 = 자료에 거의 안 나오고(1쪽 이하) 계층이 깊은 세부 구조, 2 = 나머지
    def struct_level(s):
        n = seen_pages(s)
        if s['anatomical_id'] in by_id or n >= 8:
            return 1
        if n <= 1 and (depth(s['anatomical_id']) >= 3 or s.get('laterality') in ('LEFT', 'RIGHT')):
            return 3
        return 2
    structures = []
    for s in pool:
        if len(seen_names[s['name_ko']]) > 1:
            continue                       # 같은 이름의 다른 구조가 있으면 정답이 모호 → 제외
        layers = [l['id'] for l in scene['layers'] if not l.get('kind') and set(l['groups']) & set(s.get('layer_groups') or [s['anatomical_group']])]
        structures.append({'id': s['anatomical_id'], 'name_ko': s['name_ko'], 'name_en': s['name_en'], 'answers': answers_of(s),
                           'system': s.get('anatomical_system'), 'group': s['anatomical_group'], 'region': s.get('region'),
                           'layers': layers, 'kind': s.get('kind'), 'parent': s.get('parent_id'), 'difficulty': struct_level(s),
                           # 양쪽에 떨어져 있는 가는 신경·혈관 묶음은 한 화면에서 집기 어려워 찾기 문제에서 뺀다
                           'locatable': s.get('kind') != 'group' or (len(s['objects']) <= 40 and s['anatomical_group'] not in ('nervous_pns', 'vessels', 'lymph_nodes', 'joints'))})

    # 관계 문제: 교재·강의 대조 관계(curated) 중 양쪽 이름이 한글로 있는 것
    edges = []
    outs = {}                              # 노드 → 흐름 관계의 서로 다른 다음 구조(교재 + Uberon 전체)
    FLOW = {'BLOOD_FLOW_TO', 'BRANCHES_INTO', 'MERGES_INTO', 'AIR_FLOW_TO', 'DIGESTIVE_FLOW_TO', 'URINE_FLOW_TO', 'LYMPH_FLOW_TO', 'SIGNAL_TO', 'SPERM_FLOW_TO', 'OOCYTE_FLOW_TO', 'SECRETES_INTO'}
    MULTI = set(src['quiz_multi_answer_nodes'])   # 연결망에 한쪽만 있지만 실제로 갈래가 여럿인 노드(직접 확인한 목록)
    cdir = os.path.join(ROOT, 'content', 'anatomy', 'connectivity', 'networks')
    names = {}
    for f in os.listdir(cdir):
        d = json.load(open(os.path.join(cdir, f), encoding='utf-8'))
        for n in d['nodes']:
            names[n['id']] = n.get('name_ko') or n.get('name_en')
        for e in d['edges']:
            if e['relationship_type'] in FLOW:
                outs.setdefault(e['source_anatomical_id'], set()).add(e['target_anatomical_id'])
            if e['verification_status'] in ('TEXTBOOK_CHECKED', 'LECTURE_CHECKED') and str(e.get('source') or '').startswith('curated:'):
                e['network_id'] = e['source'][8:]
                edges.append(e)
    REL_Q = {'SUPPLIES': '[{a}] — 혈액을 공급하는 구조는?', 'DRAINS': '[{a}] — 정맥혈을 받는 구조는?', 'INNERVATES': '[{a}] — 지배하는 신경은?',
             'BLOOD_FLOW_TO': '{a} 다음으로 혈액이 흐르는 곳은?', 'AIR_FLOW_TO': '{a} 다음으로 공기가 가는 곳은?', 'URINE_FLOW_TO': '{a} 다음으로 소변(여과액)이 가는 곳은?',
             'DIGESTIVE_FLOW_TO': '{a} 다음으로 음식물이 가는 곳은?', 'LYMPH_FLOW_TO': '{a} 다음으로 림프가 가는 곳은?', 'SIGNAL_TO': '{a} 다음으로 신호가 전달되는 곳은?',
             'SPERM_FLOW_TO': '{a} 다음으로 정자가 이동하는 곳은?'}   # SECRETES_INTO는 작용 대상·도관이 섞여 문제로 쓰지 않는다
    relations = []
    for e in edges:
        q = REL_Q.get(e['relationship_type'])
        if not q:
            continue
        a, b = names.get(e['source_anatomical_id']), names.get(e['target_anatomical_id'])
        if e['relationship_type'] in FLOW and (len(outs.get(e['source_anatomical_id'], ())) > 1 or e['source_anatomical_id'] in MULTI or names.get(e['source_anatomical_id']) in MULTI):
            continue                       # 다음 구조가 여럿 → 정답이 하나가 아니다
        if not a or not b or a == b or not any('가' <= ch <= '힣' for ch in a + b):
            continue
        if e['relationship_type'] in ('SUPPLIES', 'DRAINS', 'INNERVATES'):
            a, b = b, a                    # 공급자 → 받는 쪽: 질문은 받는 쪽 기준
            src_id, tgt_id = e['target_anatomical_id'], e['source_anatomical_id']
        else:
            src_id, tgt_id = e['source_anatomical_id'], e['target_anatomical_id']
        relations.append({'edge': e['edge_id'], 'rel': e['relationship_type'], 'network': e['network_id'], 'q': q.format(a=a), 'a': b, 'a_id': tgt_id, 'from_id': src_id,
                          'evidence': [{'alias': x[0], 'page': x[1]} for x in e.get('source_reference_ids', [])][:2]})
    for r in relations:
        r['difficulty'] = 2
    # 같은 질문에 정답이 여러 개(분지 등)면 모호 → 제외
    cnt = {}
    for r in relations:
        cnt[r['q']] = cnt.get(r['q'], 0) + 1
    relations = [r for r in relations if cnt[r['q']] == 1]

    # 순서 문제: 교재 연결망 중 한 줄로 이어진 흐름(분기 없음)
    cur_src = {n['id']: n for n in J('tools', 'anatomy', 'connectivity', 'curated_networks.json')['networks']}
    seqs = []
    by_net = {}
    for e in edges:
        if e['relationship_class'] in ('vascular_flow', 'flow', 'neural_signal'):
            by_net.setdefault(e['network_id'], []).append(e)
    for nid in sorted(by_net):
        es = by_net[nid]
        out_, inn = {}, {}
        for e in es:
            out_.setdefault(e['source_anatomical_id'], []).append(e['target_anatomical_id'])
            inn.setdefault(e['target_anatomical_id'], []).append(e['source_anatomical_id'])
        for st in [n for n in out_ if n not in inn]:
            chain = [st]
            cur = st
            while len(out_.get(cur, [])) == 1 and len(chain) < 12:
                cur = out_[cur][0]
                if cur in chain or len(inn.get(cur, [])) > 1:
                    break
                chain.append(cur)
            if len(chain) >= 4 and all(names.get(c) for c in chain):
                n = cur_src.get(nid, {})
                ask = [i for i in range(1, len(chain)) if len(outs.get(chain[i - 1], ())) == 1 and chain[i - 1] not in MULTI and names[chain[i - 1]] not in MULTI]
                if not ask:
                    continue
                seqs.append({'network': nid, 'title': src['sequence_titles'].get(nid, nid), 'ask': ask, 'ids': chain, 'names': [names[c] for c in chain],
                             'entity': (es[0].get('accepted_entity_types') or [''])[0],
                             'difficulty': 3 if len(chain) >= 6 else 2,
                             'evidence': [{'alias': a, 'page': p} for a, p in n.get('evidence', [])][:3]})
    # 분해 관찰 묶음: 머리뼈 — Atlas에 상위 묶음이 없어 Registry IS_A·PART_OF로 고른다(이름 추측 아님). 목뿔뼈·후두연골 제외
    up = {}
    for e in J('content', 'anatomy', 'registry', 'relationships', 'edges.json')['edges']:
        if e[1] in ('PART_OF', 'IS_A'):
            up.setdefault(e[0], set()).add(e[2])
    def anc(i):
        seen, st = set(), [i]
        while st:
            for o in up.get(st.pop(), ()):
                if o not in seen:
                    seen.add(o)
                    st.append(o)
        return seen
    skull = [s['anatomical_id'] for s in S if s['kind'] == 'model' and s['anatomical_group'] == 'skeletal' and not s.get('default_hidden')
             and anc(s.get('concept_id') or s['anatomical_id']) & {'ana.skull', 'ana.cranium', 'ana.cranial_bone', 'ana.dermatocranium'} and 'hyoid' not in s['name_en']]
    explode_sets = [{'id': 'set.skull', 'title': '머리뼈', 'ids': skull, 'basis': 'Registry IS_A·PART_OF (skull·cranium·dermatocranium)'}]
    # STEP 05-G 기전 문제: 학습 콘텐츠(flow)의 질문. 방향 예측·임상·판단·계산 = 3단계, 나머지 = 2단계
    mech_q = []
    fdir = os.path.join(ROOT, 'content', 'lessons', 'flow')
    for k in sorted(os.listdir(fdir)) if os.path.isdir(fdir) else []:
        le = json.load(open(os.path.join(fdir, k, 'lesson.json'), encoding='utf-8'))
        for n in le['nodes']:
            hard = any(x in n['reason_prompt'] for x in ('예측', '임상', '판단', '계산'))
            if not n['lecture_check']['refs']:
                continue                   # 자료 근거가 없는 질문은 퀴즈에 쓰지 않는다
            if (n.get('question') or {}).get('input', 'typing') != 'typing':
                continue                   # STEP 06 선택·순서·구조 찾기 문제는 타이핑 퀴즈로 옮기지 않는다
            mech_q.append({'id': n['node_id'], 'lesson': le['id'], 'title': le['title'], 'q': n['reason_prompt'] if not hard else n['prompt'], 'a': n['accepted_answers'][0], 'answers': n['accepted_answers'], 'explain': n['explanation'],
                           'difficulty': 3 if hard else 2, 'evidence': [{'alias': r.split(' ')[0], 'page': ' '.join(r.split(' ')[1:])} for r in n['lecture_check']['refs']][:2]})
    for f in src['quiz_function']:
        f['difficulty'] = 2
    for f in src['quiz_pathology']:
        f['difficulty'] = 3
    out = {
        'generated_by': 'tools/anatomy/make_atlas_learning.py', 'date': common.TODAY,
        'note': '설명은 교재·강의자료를 읽고 자체 작성한 요약이다(원문 아님). 전문가 검토 전. 근거 = 자료 별칭 + 쪽.',
        'refs': {k: {'label': v['label'], 'type': v['source_type'], 'subject': v['subject']} for k, v in ev.items()},
        'organs': organs, 'groups': groups, 'by_id': by_id, 'mechanisms': mechanisms, 'pathology_pairs': pairs, 'presets': presets, 'explode_sets': explode_sets,
        'quiz': {'structures': structures, 'relations': relations, 'sequences': seqs, 'functions': src['quiz_function'], 'pathology': src['quiz_pathology'], 'mechanisms': mech_q,
                 'note': '식별·위치 문제는 한글 이름이 확정된(Registry) 구조만 쓴다. 같은 이름 구조·정답이 여럿인 관계 문제는 뺐다.'},
        'stats': {'skull_parts': len(skull), 'organs': len(organs), 'quiz_structures': len(structures), 'quiz_locatable': sum(1 for s in structures if s['locatable']),
                  'quiz_relations': len(relations), 'quiz_sequences': len(seqs), 'quiz_functions': len(src['quiz_function']), 'quiz_pathology': len(src['quiz_pathology']),
                  'quiz_mechanisms': len(mech_q), 'quiz_by_level': {str(l): sum(1 for x in structures + relations + seqs + src['quiz_function'] + src['quiz_pathology'] + mech_q if x['difficulty'] == l) for l in (1, 2, 3)},
                  'atlas_structures': len(S), 'atlas_ko_named': sum(1 for s in S if s.get('name_ko_status') in ('REGISTRY', 'DERIVED_SIDE_PREFIX'))},
    }
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    path = os.path.join(ROOT, 'content', 'anatomy', 'atlas', 'learning.json')
    open(path, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    print(json.dumps(out['stats'], ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
