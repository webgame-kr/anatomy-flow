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
        for x in a:
            if x and x not in out:
                out.append(x)
        return out
    pool = []
    seen_names = {}
    for s in S:
        if s.get('name_ko_status') not in ('REGISTRY', 'DERIVED_SIDE_PREFIX'):
            continue                       # 한글 이름이 확정되지 않은 구조는 문제로 쓰지 않는다
        if not s['objects'] or s.get('default_hidden') or s['anatomical_group'] == 'alternates':
            continue
        seen_names.setdefault(s['name_ko'], []).append(s['anatomical_id'])
        pool.append(s)
    structures = []
    for s in pool:
        if len(seen_names[s['name_ko']]) > 1:
            continue                       # 같은 이름의 다른 구조가 있으면 정답이 모호 → 제외
        layers = [l['id'] for l in scene['layers'] if not l.get('kind') and set(l['groups']) & set(s.get('layer_groups') or [s['anatomical_group']])]
        structures.append({'id': s['anatomical_id'], 'name_ko': s['name_ko'], 'name_en': s['name_en'], 'answers': answers_of(s),
                           'system': s.get('anatomical_system'), 'group': s['anatomical_group'], 'region': s.get('region'),
                           'layers': layers, 'kind': s.get('kind'), 'parent': s.get('parent_id'),
                           'locatable': s.get('kind') != 'group' or len(s['objects']) <= 40})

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
    out = {
        'generated_by': 'tools/anatomy/make_atlas_learning.py', 'date': common.TODAY,
        'note': '설명은 교재·강의자료를 읽고 자체 작성한 요약이다(원문 아님). 전문가 검토 전. 근거 = 자료 별칭 + 쪽.',
        'refs': {k: {'label': v['label'], 'type': v['source_type'], 'subject': v['subject']} for k, v in ev.items()},
        'organs': organs, 'groups': groups, 'by_id': by_id, 'mechanisms': mechanisms, 'pathology_pairs': pairs, 'presets': presets, 'explode_sets': explode_sets,
        'quiz': {'structures': structures, 'relations': relations, 'sequences': seqs, 'functions': src['quiz_function'], 'pathology': src['quiz_pathology'],
                 'note': '식별·위치 문제는 한글 이름이 확정된(Registry) 구조만 쓴다. 같은 이름 구조·정답이 여럿인 관계 문제는 뺐다.'},
        'stats': {'skull_parts': len(skull), 'organs': len(organs), 'quiz_structures': len(structures), 'quiz_locatable': sum(1 for s in structures if s['locatable']),
                  'quiz_relations': len(relations), 'quiz_sequences': len(seqs), 'quiz_functions': len(src['quiz_function']), 'quiz_pathology': len(src['quiz_pathology']),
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
