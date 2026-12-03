# STEP 05-G 경량 콘텐츠 공장: flow_lessons_src.py → 학습 콘텐츠·장면·경로·애니메이션 JSON (개발 도구, 수업 범위 밖)
# - 새 엔진 모듈 없이 기존 학습 엔진(lesson v2)·이동 엔진·애니메이션 엔진 데이터만 만든다.
# - Asset Resolver: 미세 장면 JSON의 자산·구조·Anchor에서 모델과 위치를 찾는다(좌표를 손으로 적지 않는다).
# - Content Validator: 없는 모델·구조·Anchor·빈 정답·자료 별칭 오류가 있으면 만들지 않는다.
# 실행: python tools/content/make_flow_lessons.py
import json
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flow_lessons_src as SRC  # noqa: E402
import flow_lessons_06 as SRC06  # noqa: E402
import flow_lessons_rx as SRCRX  # noqa: E402  (약리 단원: 기전 사슬, STEP 08-R4)
from event_map import compile_scene_event  # noqa: E402

MIC = os.path.join(ROOT, 'content', 'anatomy', 'micro', 'scenes')
OUT = os.path.join(ROOT, 'content', 'lessons', 'flow')
DATE = '2026-11-30'
jl = lambda p: json.load(open(p, encoding='utf-8'))
ACTOR = {'lymph': ('lymph_particle', '이동 입자(표시용)'), 'nutrient': ('nutrient', '영양소·물질(표시용)'), 'hormone': ('hormone', '호르몬(표시용)'), 'nerve_signal': ('nerve_signal', '신경 신호(표시용)'),
         'wbc': ('white_blood_cell', '백혈구(표시용)'), 'rbc': ('red_blood_cell', '적혈구(교육용 확대)'), 'marker': ('custom', '안내 표식')}
REF_LABEL = {'R.AT': '성인간호학 교재(스캔, 호흡·순환)', 'R.AS1': '성인간호학 교재(스캔, 신장·근골격)', 'R.AS2': '성인간호학 교재(스캔, 내분비)', 'R.F2': '기본간호학2 교재(스캔)', 'R.HK': '핵심건강사정 교재(스캔)', 'R.P5': '약리학 강의(내분비계 약물)',
             'R.HA11': '건강사정 강의: 생식기계', 'R.TM': '간호생리학 강의: 대사와 체온조절', 'R.AG': '성인간호학 상권 교재(스캔)', 'R.ER': '내분비·생식 생리 강의 기록'}
errors = []
# 엔진 레지스트리는 객체 ID를 소문자로 만든다
reg = lambda o: o['asset_id'] + '/' + o['node'].lower()


LESSONS = SRC.LESSONS + [L for L in SRC06.LESSONS if not L['id'].startswith('rx.')] + SRCRX.LESSONS


def question_answer(q):
    # py/content_loader.question_answer와 같은 규칙
    if q['input'] in ('choice', 'multi'):
        return ' | '.join(c['text'] for c in q['choices'] if c.get('correct'))
    return ' > '.join(q['items']) if q['input'] == 'order' else ''


def jd(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)


class Model:
    """미세 모델 하나: 구조, Anchor, 노드별 로컬 중심(GLB accessor min/max)"""

    def __init__(self, mid):
        self.id = mid
        self.scene = jl(os.path.join(MIC, mid + '.json'))
        self.structs = jl(os.path.join(MIC, mid + '.structures.json'))['structures']
        self.by = {s['anatomical_id']: s for s in self.structs}
        self.anchors = {a['anchor_id']: a for a in jl(os.path.join(MIC, mid + '.anchors.json'))['anchors']}
        self.asset = self.scene['assets'][0]
        b = open(os.path.join(ROOT, self.asset['url']), 'rb').read()
        n = struct.unpack('<I', b[12:16])[0]
        g = json.loads(b[20:20 + n])
        self.center, self.inst, self.box = {}, set(), {}
        self.parent_of = {}
        for nd in g['nodes']:
            nm = re.sub(r'[\[\]\.:/]', '', re.sub(r'\s', '_', nd.get('name', '')))
            if nd.get('mesh') is None:
                continue
            lo, hi = [1e9] * 3, [-1e9] * 3
            for p in g['meshes'][nd['mesh']]['primitives']:
                a = g['accessors'][p['attributes']['POSITION']]
                lo = [min(x, y) for x, y in zip(lo, a['min'])]
                hi = [max(x, y) for x, y in zip(hi, a['max'])]
            self.center[nm] = [(x + y) / 2 for x, y in zip(lo, hi)]
            self.box[nm] = (lo, hi)
            if 'EXT_mesh_gpu_instancing' in (nd.get('extensions') or {}):
                self.inst.add(nm)

    def find(self, sid):
        if '.*' in sid:
            key = sid.split('.*')[1]
            for s in self.structs[1:]:
                if key in s['anatomical_id'].split('.')[-1] and s['objects'] and s['objects'][0]['node'] not in self.inst:
                    return s['anatomical_id']
            for s in self.structs[1:]:
                if key in s['anatomical_id'].split('.')[-1]:
                    return s['anatomical_id']
            return None
        return sid if sid in self.by else None


def name_of(st):
    a = st['a'].split('|')[0].strip()
    return a.upper() if a.isascii() and a.isalpha() else a


def sources(steps, k):
    """k번째 단계로 들어오는 앞 단계 목록 [(번호, 조건)]. 병렬 갈래(par)는 어느 쪽부터 해도 되고, 합류 노드는 모두 끝나야 열린다."""
    me = steps[k].get('par')
    if not me:
        prev = steps[k - 1].get('par')
        if not prev:
            return [(k - 1, None)]
        return [(i, None) for i, s in enumerate(steps[:k]) if s.get('par') == prev]
    mine = [i for i, s in enumerate(steps) if s.get('par') == me]
    before = mine[0] - 1
    todo = {'var': f'_done{k + 1}', 'op': '==', 'value': '전'}
    return [(before, None)] + [(i, todo) for i in mine if i != k]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    built = []
    for L in LESSONS:
        lid = L['id']
        key = lid.split('.')[1]
        D = os.path.join(OUT, key)
        base = f'content/lessons/flow/{key}'
        models = {}
        for m in L['models']:
            if not os.path.exists(os.path.join(MIC, m + '.json')):
                errors.append(f'{lid}: 없는 모델 {m}')
                continue
            models[m] = Model(m)
        order = list(L['models'])

        def owner(sid):
            return next((m for m in sorted(order, key=len, reverse=True) if sid.startswith(m + '.')), None)

        def resolve(t, s=None):
            """→ (object_id, local position, 구조 ID)"""
            a = t.startswith('@')
            q = t[1:] if a else t
            m = owner(q)
            if not m:
                errors.append(f'{lid}: 모델을 찾지 못함 {t}')
                return None
            M = models[m]
            if a:
                an = M.anchors.get(q)
                if not an:
                    errors.append(f'{lid}: 없는 Anchor {q} (있는 것: {list(M.anchors)[:12]})')
                    return None
                sid = M.find(s) if s else None
                if s and not sid:
                    errors.append(f'{lid}: 없는 구조 {s}')
                if an['object']['node'] not in M.center:
                    errors.append(f'{lid}: Anchor 노드가 GLB에 없음 {q} → {an["object"]["node"]}')
                    return None
                return reg(an['object']), an['position'], sid or m
            sid = M.find(q)
            if not sid:
                errors.append(f'{lid}: 없는 구조 {q}')
                return None
            for o in M.by[sid]['objects']:
                if o['node'] in M.center:
                    if o['node'] in M.inst:
                        errors.append(f'{lid}: 반복 구조라 위치를 정할 수 없음 {sid}')
                        return None
                    lo, hi = M.box[o['node']]
                    c = M.center[o['node']]
                    # 가운데가 빈 구조도 앞쪽 면 가까이에 놓아 보이게 한다
                    return reg(o), [round(c[0], 4), round(c[1], 4), round(c[2] + (hi[2] - lo[2]) * 0.35, 4)], sid
            errors.append(f'{lid}: GLB에서 노드를 찾지 못함 {sid}')
            return None

        def nodes_of(sid):
            m = owner(sid)
            x = models[m].find(sid) if m else None
            if not x:
                errors.append(f'{lid}: fx 구조 없음 {sid}')
                return []
            return [reg(o) for o in models[m].by[x]['objects']]

        # 장면: 모델을 왼쪽에서 오른쪽으로
        gap = 1.45
        x0 = -(len(order) - 1) * gap / 2
        assets, structs, layers = [], [], []
        shown = {l for st in L['steps'] for l in st.get('show', [])}
        for i, m in enumerate(order):
            M = models[m]
            assets.append({'asset_id': M.asset['asset_id'], 'url': M.asset['url'], 'load': 'initial', 'layers': [f'{m}:{x["id"]}' for x in M.scene['layers']], 'fit': {'size': 1.1}, 'position': [round(x0 + gap * i, 3), 0, 0]})
            for s in M.structs:
                s = dict(s)
                s['anatomical_group'] = f'{m}:{s["anatomical_group"]}'
                s['layer_groups'] = [f'{m}:{g}' for g in s.get('layer_groups') or []]
                structs.append(s)
            for x in M.scene['layers']:
                layers.append({'id': f'{m}:{x["id"]}', 'name_ko': x['name_ko'], 'groups': [f'{m}:{x["id"]}'], 'visible': x['visible'] or x['id'] in shown, 'opacity': x['opacity']})
        steps = [(st, resolve(st['t'], st.get('s'))) for st in L['steps']]
        if any(r is None for _, r in steps):
            continue
        scene = {'scene_id': f'flow:{lid}', 'scene_name': L['title'], 'title_ko': L['title'], 'anatomical_system': 'multiple', 'description': L['goal'], 'coordinate_system': {'up': '+Y', 'front': '+Z', 'unit': 'm (장면 배율, 실제 크기 아님)'},
                 'unit': 'm', 'object_mapping': f'{base}/structures.json', 'anchors': f'{base}/anchors.json', 'motion': {'paths': f'{base}/paths.json', 'actors': f'{base}/actors.json'}, 'flow': True, 'flow_view': L.get('view', [0.22, 0.18, 1]),
                 'unit_note': '여러 확대 모형을 나란히 놓은 학습 장면입니다. 모형끼리 크기·위치가 이어져 있지 않습니다(공간 정합 아님).', 'magnification_note': '이동 입자는 표시용이며 실제 크기·속도·개수가 아닙니다.',
                 'source': ' + '.join(dict.fromkeys(models[m].scene['source'] for m in order)), 'license': ' + '.join(dict.fromkeys(models[m].scene['license'] for m in order)),
                 'credits': ' · '.join(dict.fromkeys(models[m].scene['credits'] for m in order)), 'lighting': 'soft', 'background': '#20262e', 'assets': assets, 'layers': layers,
                 'default_camera': {'position': [0, 0.5, 2.0 + 1.1 * len(order)], 'target': [0, 0, 0], 'fov': 40},
                 'views': [{'id': 'whole', 'name_ko': '전체', 'targets': 'loaded', 'direction': 'front'}, {'id': 'heart', 'name_ko': '전체', 'targets': 'loaded', 'direction': 'front'}],
                 'directions': [{'id': 'front', 'name_ko': '앞'}, {'id': 'back', 'name_ko': '뒤'}, {'id': 'left', 'name_ko': '왼쪽'}, {'id': 'right', 'name_ko': '오른쪽'}, {'id': 'top', 'name_ko': '위'}, {'id': 'iso', 'name_ko': '사선'}],
                 'labels': {'default_mode': 'ko', 'default_scope': 'major', 'major': []}}
        pt = lambda r: {'space': 'object_local', 'object_id': r[0], 'position': r[1]}
        paths, anims, tls, nodes, edges = [], [], [], [], []
        actor = f'act.{key}'
        for k, (st, r) in enumerate(steps):
            ans = [x.strip() for x in st['a'].split('|') if x.strip()]
            if not ans or not st['q'] or not st['e']:
                errors.append(f'{lid} {k}: 빈 항목')
            nid = f'n.{key}.{k + 1}'
            ev = [{'type': 'set_variable', 'var': a, 'value': b} for a, b in (st.get('v') or {}).items()]
            for a in st.get('v') or {}:
                if a not in L['vars']:
                    errors.append(f'{lid} {k}: 선언 안 한 변수 {a}')
            node = {'node_id': nid, 'name_ko': ans[0].upper() if ans[0].isascii() and ans[0].isalpha() else ans[0], 'name_en': next((x for x in reversed(ans) if re.match(r'^[a-z0-9 \-+]+$', x)), ans[0]), 'accepted_answers': ans, 'prompt': st['q'], 'reason_prompt': st.get('r') or st['q'], 'explanation': st['e'], 'hint': st['h'],
                    'anatomical_id': r[2], 'checkpoint_id': f'cp.{key}.{k + 1}', 'verification_status': 'CONCEPTUAL', 'revisit': 'review',
                    'lecture_check': {'status': 'PARTIAL' if st.get('u') else 'MATCH', 'refs': st['ref'], 'unconfirmed': st.get('u') or [], 'date': DATE}, 'events': ev}
            qd = st.get('question')
            if qd:
                node['question'] = qd
                qa = question_answer(qd)
                if qa and qa not in ans:
                    node['accepted_answers'] = [qa] + ans
                if qd['input'] == 'pick':
                    node['accepted_answers'] = ans + [r[2]]
            for j, one in enumerate(st.get('ev') or []):
                for q in ([one['target']] if one['target'] in models else nodes_of(one['target'])[:6]):
                    ce, bad = compile_scene_event({**one, 'target': q}, f'ev.{key}.{k + 1}.{j + 1}', st['ref'])
                    if bad:
                        errors.append(f'{lid} {k}: {bad}')
                    else:
                        ev.append(ce)
            if st.get('par'):
                ev.append({'type': 'set_variable', 'var': f'_done{k + 1}', 'value': '끝'})
            nodes.append(node)
            # 애니메이션(도착 때): 실제 모델 노드에 적용
            ids = []
            fx = list(st.get('fx') or []) or [('pulse', r[2])]
            for j, f in enumerate(fx):
                kind = f[0]
                if kind == 'clip':
                    aid = f'an.{key}.{k + 1}.{j}'
                    anims.append({'animation_id': aid, 'target_id': models[f[1]].asset['asset_id'], 'animation_type': 'clip', 'clip_name': f[2], 'duration_ms': 1600, 'loop': False, 'restore_on_cancel': True, 'verification_status': 'CONCEPTUAL'})
                    ids.append(aid)
                    continue
                for q, oid in enumerate(nodes_of(f[1])[:10]):
                    aid = f'an.{key}.{k + 1}.{j}.{q}'
                    d = {'animation_id': aid, 'target_id': oid, 'duration_ms': 1100, 'loop': False, 'easing': 'ease_in_out', 'restore_on_cancel': True, 'verification_status': 'CONCEPTUAL', 'notes': '교육용 표시. 실제 크기 변화·시간이 아니다.'}
                    if kind == 'pulse':
                        d.update({'animation_type': 'material', 'keyframes': [{'time': 0, 'value': {'highlight': True}}, {'time': 0.8, 'value': {'highlight': True}}, {'time': 1, 'value': {'highlight': False}}]})
                    elif kind == 'scale':
                        d.update({'animation_type': 'transform', 'keyframes': [{'time': 0, 'value': {'scale': 1}}, {'time': 1, 'value': {'scale': f[2]}}]})
                    elif kind in ('shake', 'tilt'):
                        a = f[2]
                        d.update({'animation_type': 'transform', 'keyframes': [{'time': 0, 'value': {'position': [0, 0, 0]}}, {'time': 0.25, 'value': {'position': [0, a, 0]}}, {'time': 0.5, 'value': {'position': [0, -a, 0]}}, {'time': 0.75, 'value': {'position': [0, a, 0]}}, {'time': 1, 'value': {'position': [0, 0, 0]}}]}
                                 if kind == 'shake' else {'animation_type': 'transform', 'keyframes': [{'time': 0, 'value': {'position': [0, 0, 0]}}, {'time': 0.5, 'value': {'position': [a * 0.4, 0, 0]}}, {'time': 1, 'value': {'position': [0, 0, 0]}}]})
                    elif kind == 'color':
                        d.update({'animation_type': 'material', 'keyframes': [{'time': 0, 'value': {'color': f[2]}}, {'time': 1, 'value': {'color': f[2]}}]})
                    elif kind == 'fade':
                        d.update({'animation_type': 'visibility', 'keyframes': [{'time': 0, 'value': {'opacity': 1}}, {'time': 1, 'value': {'opacity': f[2]}}]})
                    else:
                        errors.append(f'{lid}: 모르는 fx {kind}')
                    anims.append(d)
                    ids.append(aid)
            tls.append({'timeline_id': f'tl.{key}.{k + 1}', 'blocking': True, 'name_ko': node['name_ko'], 'steps': [{'type': 'parallel', 'steps': [{'type': 'animation', 'animation_id': a, 'wait': True} for a in ids]}]})
            if k == 0:
                node['events'].append({'type': 'scene', 'mode': 'parallel', 'command': {'action': 'timeline_play', 'target': f'tl.{key}.1'}})
            else:
                p0 = steps[k - 1][1]
                for a, cond in sources(L['steps'], k):
                    pa = steps[a][1]
                    main = a == k - 1
                    pid = f'p.{key}.{k}' if main else f'p.{key}.{a + 1}to{k + 1}'
                    cid = f'cp.{key}.{k + 1}' if main else f'cp.{key}.{k + 1}.{a + 1}'
                    path = {'path_id': pid, 'name_ko': f'{name_of(steps[a][0])} → {node["name_ko"]}', 'curve_type': 'catmull_rom', 'points': [pt(pa)] + [pt(x) for x in [resolve(v) for v in st.get('via', [])] if x] + [pt(r)], 'default_speed': 0.5,
                            'checkpoints': ([{'checkpoint_id': f'cp.{key}.1', 'path_progress': 0, 'stop_on_arrival': False, 'label': '시작', 'event_ids': [], 'verification_status': 'CONCEPTUAL'}] if k == 1 else []) + [{'checkpoint_id': cid, 'path_progress': 1, 'stop_on_arrival': True, 'label': node['name_ko'], 'event_ids': [], 'verification_status': 'CONCEPTUAL'}],
                            'verification_status': 'CONCEPTUAL', 'method': 'anchors (교육용 순서선)', 'notes': '모형 사이를 잇는 교육용 이동선. 해부학적 통로의 중심선이 아니다.'}
                    if pa[0] == r[0] and pa[1] == r[1]:      # 같은 자리: 길이가 0이 되지 않게 조금 옮긴다
                        path['points'][-1] = {**path['points'][-1], 'position': [r[1][0] + 0.02, r[1][1] + 0.02, r[1][2]]}
                    if main and k < len(steps) - 1 and not st.get('par') and not L['steps'][k + 1].get('par'):
                        path['links'] = [{'to': f'p.{key}.{k + 1}'}]
                    paths.append(path)
                    edge = {'edge_id': f'e.{key}.{k}' if main else f'e.{key}.{a + 1}to{k + 1}', 'source_node': f'n.{key}.{a + 1}', 'target_node': nid, 'path_id': pid, 'checkpoint_id': cid, 'duration': 1500, 'timeline_id': f'tl.{key}.{k + 1}'}
                    if cond:
                        edge['condition'] = cond
                    if st.get('ops'):
                        edge['physiology'] = {'ops': st['ops']}
                    if st.get('hide'):
                        edge['physiology_hide'] = st['hide']
                    edges.append(edge)
                need = [x for x, o in enumerate(L['steps'][:k]) if o.get('par') and not (st.get('par') == o['par'])]
                if need and not st.get('par') and L['steps'][k - 1].get('par'):
                    node['requires'] = [f'n.{key}.{x + 1}' for x in need if L['steps'][x]['par'] == L['steps'][k - 1]['par']]
        L = {**L, 'vars': dict(L['vars']), 'labels': dict(L['labels'])}
        for k, st in enumerate(L['steps']):
            if st.get('par'):
                L['vars'][f'_done{k + 1}'] = '전'
                L['labels'][f'_done{k + 1}'] = f'병렬 갈래 {sum(1 for x in L["steps"][:k + 1] if x.get("par"))}'
        refs = sorted({x for st in L['steps'] for x in st['ref']})
        lesson = {'version': 2, 'id': lid, 'content_version': '1.0.0', 'title': L['title'], 'system': L['system'], 'scene': {'type': 'anatomy', 'url': f'{base}/scene.json', 'animations': f'{base}/animations.json'}, 'actor_id': actor, 'start': nodes[0]['node_id'],
                  'max_steps': 60, 'options': {'ignore_spaces': True}, 'variables': L['vars'], 'variable_labels': L['labels'], 'mechanism_id': L['mech'], 'objectives': [L['goal']], 'subjects': L['subjects'], 'limits': L['limits'],
                  'required_models': order, 'evidence_refs': refs, 'verification_note': f'학습 목표: {L["goal"]} 제한: {L["limits"]} 여러 확대 모형을 나란히 놓은 교육용 장면이며 전문가 검토 전입니다.',
                  'lecture_check_note': 'lecture_check: 자료 별칭·쪽과 일치 여부만 적는다(내용 미전재).', 'source': '직접 작성. 대조 자료: ' + (', '.join(refs) or '교재 근거 없음(일반 조직학)'),
                  'nodes': nodes, 'edges': edges, 'complete': {'node': nodes[-1]['node_id']}, 'generator': 'tools/content/make_flow_lessons.py'}
        for f in ('physiology', 'clinical'):
            if L.get(f):
                lesson[f] = L[f]
        jd(os.path.join(D, 'scene.json'), scene)
        jd(os.path.join(D, 'structures.json'), {'system': 'flow', 'generated_by': 'tools/content/make_flow_lessons.py', 'structures': structs})
        jd(os.path.join(D, 'anchors.json'), {'note': '학습 장면 Anchor 없음(경로 점은 object_local)', 'anchors': []})
        jd(os.path.join(D, 'paths.json'), {'version': 1, 'scene_id': f'flow:{lid}', 'description': '교육용 이동선', 'marker_size': 0.012, 'follow': {'distance': 1.0, 'height': 0.25, 'side': 0.1, 'smooth': 4}, 'paths': paths})
        at, an = ACTOR[L['actor']]
        jd(os.path.join(D, 'actors.json'), {'version': 1, 'scene_id': f'flow:{lid}', 'actors': [{'actor_id': actor, 'actor_type': at, 'model_id': L['actor'], 'name': an, 'display_size': 0.06, 'path_id': paths[0]['path_id'], 'speed': 0.5, 'rotation_mode': 'tangent', 'biological_state': {}}]})
        jd(os.path.join(D, 'animations.json'), {'version': 1, 'scene_id': f'flow:{lid}', 'verification_status': 'CONCEPTUAL', 'description': '학습 단계 표시용 애니메이션', 'units': {'time': 'ms'}, 'groups': [], 'animations': anims, 'structures': [], 'timelines': tls})
        jd(os.path.join(D, 'lesson.json'), lesson)
        built.append((lid, len(nodes), len(order)))
    if errors:
        print('오류', len(errors))
        for e in dict.fromkeys(errors):
            print('  ', e)
        raise SystemExit(1)
    import content_factory
    rep = content_factory.register()      # 목록 자동 등록(검사 오류·미실행 콘텐츠는 공개하지 않음)
    bad = [(i, E) for i, E, _, _ in rep if E]
    for i, E in bad:
        print('검사 오류', i, E[:5])
    print('만든 콘텐츠', len(built), '문제', sum(b[1] for b in built), built)


if __name__ == '__main__':
    main()
