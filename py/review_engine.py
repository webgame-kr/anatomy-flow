# 오답 복습 엔진 (STEP 07): 틀린 노드의 문제를 하나씩 다시 푼다
# 학습 진행(game)과 따로 돈다. 맞힐 때까지 같은 문제를 묻고, 건너뛰면 남은 목록에 다시 넣는다.

import typing_engine

queue = []          # 남은 노드 ID
nodes = {}          # 노드 ID -> 노드
info = {'total': 0, 'done': 0, 'wrong': 0, 'spaces': False}


def start(index, node_ids, spaces):
    del queue[:]
    nodes.clear()
    if index != None and type(node_ids) == list:
        for node_id in node_ids:
            if node_id in index['nodes'] and node_id not in queue:
                queue.append(node_id)
                nodes[node_id] = index['nodes'][node_id]
    info['total'] = len(queue)
    info['done'] = 0
    info['wrong'] = 0
    info['spaces'] = spaces
    return view()


def view():
    out = {'total': info['total'], 'done': info['done'], 'wrong': info['wrong'], 'left': len(queue), 'item': None}
    if len(queue) > 0:
        node = nodes[queue[0]]
        out['item'] = {'node': queue[0], 'ko': node['ko'], 'en': node.get('en', ''), 'prompt': node.get('prompt', ''),
                       'hint': node.get('hint', ''), 'question': node.get('question'), 'answers': node['answers'],
                       'anatomical_id': node.get('anatomical_id', ''), 'explanation': node.get('explanation', '')}
    return out


def submit(text):
    if len(queue) == 0:
        return {'result': 'done', 'view': view()}
    if typing_engine.normalize(text) == '':
        return {'result': 'empty', 'view': view()}
    node_id = queue[0]
    if not typing_engine.is_correct(text, nodes[node_id]['answers'], info['spaces']):
        info['wrong'] += 1
        return {'result': 'wrong', 'view': view()}
    queue.pop(0)
    info['done'] += 1
    result = {'result': 'correct', 'node': node_id, 'explanation': nodes[node_id].get('explanation', '')}
    result['view'] = view()
    return result


def skip():
    # 지금 문제를 맨 뒤로
    if len(queue) > 1:
        queue.append(queue.pop(0))
    return view()
