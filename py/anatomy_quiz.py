# 해부학 퀴즈 (STEP 05-E): 문제 만들기, 정답 판정, 결과 정리
# - 정답 판정은 기존 typing_engine(허용 정답만 인정)을 그대로 쓴다.
# - 화면(JS)에는 정답을 빼고 문제만 보낸다. 정답과 해설은 제출한 뒤에 돌려준다.

import random
import typing_engine

BANK = {}
BY_ID = {}           # 구조 id -> 구조
QUIZ = []            # 지금 푸는 문제 목록 (정답 포함)
POS = 0
RESULTS = []
TYPES = ['identify', 'locate', 'choice', 'term', 'system', 'relation', 'sequence', 'function', 'pathology', 'mechanism']
SYSTEM_KO = {'skeletal': '골격계', 'muscular': '근육계', 'nervous': '신경계·감각', 'cardiovascular': '심혈관계', 'respiratory': '호흡기계',
             'digestive': '소화기계', 'urinary': '비뇨기계', 'endocrine': '내분비계', 'lymphatic_immune': '림프·면역계',
             'integumentary': '외피계', 'reproductive': '생식계'}


def fail(message):
    return {'ok': False, 'message': message}


def load(bank):
    global BANK, BY_ID, QUIZ, POS, RESULTS
    if type(bank) != dict or 'structures' not in bank:
        return fail('문제 은행 형식이 아닙니다')
    BANK = bank
    BY_ID = {}
    for s in bank['structures']:
        BY_ID[s['id']] = s
    QUIZ = []
    POS = 0
    RESULTS = []
    return {'ok': True, 'structures': len(bank['structures'])}


def in_scope(s, scope):
    # scope: kind = all | system | region | group | ids
    kind = scope.get('kind', 'all')
    if kind == 'all':
        return True
    value = scope.get('value', '')
    if kind == 'system':
        return s['system'] == value
    if kind == 'region':
        return s['region'] == value
    if kind == 'group':
        return s['group'] == value
    if kind == 'ids':
        return s['id'] in scope.get('ids', [])
    return False


def pool_of(scope):
    result = []
    for s in BANK['structures']:
        if in_scope(s, scope):
            result.append(s)
    return result


def id_in_scope(sid, scope):
    # 관계·기능 문제: 구조가 범위 안에 있는지
    if scope.get('kind', 'all') == 'all':
        return True
    if sid in scope.get('ids', []):
        return True
    if sid in BY_ID:
        return in_scope(BY_ID[sid], scope)
    return False


def pick_wrong(right, candidates, count):
    # 정답과 이름이 다른 선지를 겹치지 않게 고른다 (같은 구조의 다른 이름은 candidates에 없다)
    names = []
    for c in candidates:
        if c != right and c not in names:
            names.append(c)
    random.shuffle(names)
    return names[:count]


def mix(right, wrong):
    choices = [right]
    for w in wrong:
        choices.append(w)
    random.shuffle(choices)
    return choices


def make_structure_question(kind, s, pool):
    q = {'type': kind, 'target': s['id'], 'name': s['name_ko'], 'layers': s['layers'],
         'answers': s['answers'], 'evidence': [], 'explain': '{} ({})'.format(s['name_ko'], s['name_en']),
         'difficulty': s.get('difficulty', 1)}
    if kind == 'identify':
        q['text'] = '강조된 구조의 이름을 입력하세요.'
    if kind == 'locate':
        q['text'] = '3D 화면에서 [{}]을(를) 선택하세요.'.format(s['name_ko'])
    if kind == 'choice':
        near = []
        far = []
        for other in BANK['structures']:
            if other['id'] == s['id']:
                continue
            if other['group'] == s['group']:
                near.append(other['name_ko'])
            else:
                far.append(other['name_ko'])
        wrong = pick_wrong(s['name_ko'], near, 3)
        if len(wrong) < 3:
            more = pick_wrong(s['name_ko'], far, 3 - len(wrong))
            for m in more:
                if m not in wrong:
                    wrong.append(m)
        q['text'] = '강조된 구조의 이름은?'
        q['choices'] = mix(s['name_ko'], wrong)
        q['answers'] = [s['name_ko']]
    if kind == 'term':
        # 용어 문제: 영어 이름을 보고 한글 이름을 쓴다 (영어는 정답으로 인정하지 않음)
        q['text'] = '영어 이름 [{}]의 한글 이름을 입력하세요.'.format(s['name_en'])
        ko = []
        for a in s['answers']:
            if a != s['name_en'] and not a.isascii():
                ko.append(a)
        q['answers'] = ko
    if kind == 'system':
        names = []
        for k in SYSTEM_KO.keys():
            if k != s['system']:
                names.append(SYSTEM_KO[k])
        q['text'] = '[{}]은(는) 어느 계통에 속할까요?'.format(s['name_ko'])
        q['name'] = SYSTEM_KO[s['system']]
        q['answers'] = [SYSTEM_KO[s['system']]]
        q['choices'] = mix(SYSTEM_KO[s['system']], pick_wrong(SYSTEM_KO[s['system']], names, 3))
        q['difficulty'] = 1
    return q


def all_relation_names(rel):
    names = []
    for r in BANK['relations']:
        if r['rel'] == rel and r['a'] not in names:
            names.append(r['a'])
    return names


def build_pool(kind, scope, pool):
    # 문제 유형마다 만들 수 있는 문제 목록
    result = []
    if kind == 'identify' or kind == 'choice':
        for s in pool:
            result.append(make_structure_question(kind, s, pool))
    if kind == 'term':
        for s in pool:
            q = make_structure_question(kind, s, pool)
            if len(q['answers']) > 0:
                result.append(q)
    if kind == 'system':
        for s in pool:
            # 대표 구조(난이도 1)만. 이자처럼 두 계통에 속하는 구조는 답이 모호해 뺀다
            if s.get('difficulty', 1) == 1 and s['system'] in SYSTEM_KO and len(s.get('layers', [])) == 1 and s['kind'] != 'composite':
                result.append(make_structure_question(kind, s, pool))
    if kind == 'locate':
        for s in pool:
            if s['locatable']:
                result.append(make_structure_question(kind, s, pool))
    if kind == 'relation':
        for r in BANK['relations']:
            if not id_in_scope(r['from_id'], scope) and not id_in_scope(r['a_id'], scope):
                continue
            # 선지: 같은 관계 종류의 다른 답. 모자라면 만들지 않는다 (답이 모호한 선지를 지어내지 않음)
            names = []
            for n in all_relation_names(r['rel']):
                if n not in r['q']:
                    names.append(n)
            wrong = pick_wrong(r['a'], names, 3)
            if len(wrong) < 3:
                continue
            result.append({'type': 'relation', 'target': r['from_id'], 'name': r['a'], 'text': r['q'], 'layers': [],
                           'answers': [r['a']], 'choices': mix(r['a'], wrong), 'evidence': r['evidence'], 'explain': '정답: ' + r['a'],
                           'difficulty': r.get('difficulty', 2)})
    if kind == 'sequence':
        for sq in BANK['sequences']:
            inside = False
            for sid in sq['ids']:
                if id_in_scope(sid, scope):
                    inside = True
            if not inside:
                continue
            i = random.choice(sq['ask'])     # 다음 구조가 하나뿐인 자리만 묻는다
            answers = [sq['names'][i]]
            if sq['ids'][i] in BY_ID:
                for a in BY_ID[sq['ids'][i]]['answers']:
                    if a not in answers:
                        answers.append(a)
            result.append({'type': 'sequence', 'target': sq['ids'][i], 'name': sq['names'][i], 'layers': [],
                           'text': '{} 다음에 오는 구조를 입력하세요. ({})'.format(' → '.join(sq['names'][:i]), sq['title']),
                           'answers': answers, 'evidence': sq['evidence'], 'explain': ' → '.join(sq['names']),
                           'difficulty': sq.get('difficulty', 2)})
    if kind == 'function':
        for f in BANK['functions']:
            if id_in_scope(f['target'], scope):
                result.append({'type': 'function', 'target': f['target'], 'name': f['a'], 'text': f['q'], 'layers': [], 'answers': [f['a']],
                               'choices': mix(f['a'], f['wrong']), 'evidence': [f['evidence']], 'explain': '정답: ' + f['a'],
                               'difficulty': f.get('difficulty', 2)})
    if kind == 'pathology':
        if scope.get('kind', 'all') == 'all' or scope.get('pathology', False):
            for p in BANK['pathology']:
                result.append({'type': 'pathology', 'target': p['pair'], 'name': p['a'], 'text': p['q'], 'layers': [], 'answers': [p['a']],
                               'choices': mix(p['a'], p['wrong']), 'evidence': [p['evidence']], 'explain': '정답: ' + p['a'],
                               'difficulty': p.get('difficulty', 3)})
    if kind == 'mechanism':
        # 기전 문제: 구조 범위와 무관하게 전체 범위에서만 낸다
        if scope.get('kind', 'all') == 'all':
            for m in BANK.get('mechanisms', []):
                result.append({'type': 'mechanism', 'target': m['id'], 'name': m['a'], 'text': m['q'], 'layers': [], 'answers': m['answers'],
                               'evidence': m['evidence'], 'explain': m['explain'] + ' (' + m['title'] + ')', 'difficulty': m['difficulty']})
    return result


def make(options):
    # options: scope, types, count, seed(테스트용), level(0~3)
    global QUIZ, POS, RESULTS
    if BANK == {}:
        return fail('문제 은행을 먼저 불러와야 합니다')
    if type(options) != dict:
        return fail('설정 형식이 아닙니다')
    if options.get('seed') != None:
        random.seed(options['seed'])
    scope = options.get('scope', {'kind': 'all'})
    types = []
    for t in options.get('types', TYPES):
        if t in TYPES and t not in types:
            types.append(t)
    level = options.get('level', 0)          # 0 = 전체, 1 기초, 2 중급, 3 고급
    if level not in [0, 1, 2, 3]:
        return fail('난이도는 0~3이어야 합니다')
    count = options.get('count', 10)
    if type(count) != int or count < 1:
        return fail('문제 수는 1 이상이어야 합니다')
    pool = pool_of(scope)
    lists = []
    for t in types:
        made = []
        for q in build_pool(t, scope, pool):
            if level == 0 or q.get('difficulty', 1) == level:
                made.append(q)
        random.shuffle(made)
        if len(made) > 0:
            lists.append(made)
    # 유형을 번갈아 뽑는다. 같은 구조의 같은 유형은 한 번만
    chosen = []
    while len(chosen) < count and len(lists) > 0:
        rest = []
        for made in lists:
            if len(chosen) < count:
                chosen.append(made.pop())
            if len(made) > 0:
                rest.append(made)
        lists = rest
    if len(chosen) == 0:
        return fail('이 범위와 유형으로 만들 수 있는 문제가 없습니다')
    random.shuffle(chosen)
    QUIZ = chosen
    POS = 0
    RESULTS = []
    return {'ok': True, 'count': len(QUIZ), 'question': view()}


def view():
    # 화면에 보낼 문제: 정답·해설·정답 이름은 빼고 보낸다
    if POS >= len(QUIZ):
        return None
    q = QUIZ[POS]
    show = {'index': POS + 1, 'total': len(QUIZ), 'type': q['type'], 'text': q['text'], 'layers': list(q['layers']),
            'difficulty': q.get('difficulty', 1)}
    if q['type'] == 'identify' or q['type'] == 'choice':
        show['target'] = q['target']          # 화면에서 강조할 구조
    if 'choices' in q:
        show['choices'] = list(q['choices'])
    return show


def answer(value):
    # value: 입력한 글자, 고른 선지, 또는 3D에서 고른 구조 id와 상위 구조 id 목록
    global POS
    if POS >= len(QUIZ):
        return fail('풀 문제가 없습니다')
    q = QUIZ[POS]
    if q['type'] == 'locate':
        picked = value
        if type(value) != list:
            picked = [value]
        correct = q['target'] in picked
    else:
        correct = typing_engine.is_correct(value, q['answers'], True)
    item = {'type': q['type'], 'target': q['target'], 'name': q['name'], 'correct': correct, 'difficulty': q.get('difficulty', 1)}
    RESULTS.append(item)
    POS = POS + 1
    result = {'ok': True, 'correct': correct, 'right': q['name'], 'target': q['target'], 'explain': q['explain'],
              'evidence': list(q['evidence']), 'next': view(), 'done': POS >= len(QUIZ)}
    return result


def summary():
    right = 0
    by_type = {}
    wrong = []
    for r in RESULTS:
        if r['type'] not in by_type:
            by_type[r['type']] = {'right': 0, 'total': 0}
        by_type[r['type']]['total'] = by_type[r['type']]['total'] + 1
        if r['correct']:
            right = right + 1
            by_type[r['type']]['right'] = by_type[r['type']]['right'] + 1
        else:
            wrong.append({'target': r['target'], 'name': r['name'], 'type': r['type']})
    rate = 0
    if len(RESULTS) > 0:
        rate = round(right / len(RESULTS) * 100, 1)
    items = []
    for r in RESULTS:
        items.append({'type': r['type'], 'target': r['target'], 'name': r['name'], 'correct': r['correct'], 'difficulty': r['difficulty']})
    by_level = {}
    for r in RESULTS:
        k = str(r['difficulty'])
        if k not in by_level:
            by_level[k] = {'right': 0, 'total': 0}
        by_level[k]['total'] = by_level[k]['total'] + 1
        if r['correct']:
            by_level[k]['right'] = by_level[k]['right'] + 1
    return {'ok': True, 'total': len(RESULTS), 'right': right, 'rate': rate, 'by_type': by_type, 'wrong': wrong, 'items': items, 'by_level': by_level}
