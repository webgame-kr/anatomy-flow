"""기전별 HUD 데이터 (STEP 07 FINAL): content/hud/lessons.json

type = ROUTE | CAUSAL | STATE | MOLECULAR | PARALLEL | FEEDBACK | PATHOLOGY | CLINICAL | INTERACTIVE_SIMULATION
groups = 화면에 보일 칸(순서), nodes = {칸 번호: [노드 번호]}. 적지 않은 콘텐츠는 flow_types의 첫 값으로 이름 없는 길만 보인다.
칸 이름은 학습 단계의 역할이며 정답 이름을 쓰지 않는다(암기·추론에서도 보인다). 새 콘텐츠는 여기에 한 줄 더한다.
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def R(a, b):
    return list(range(a, b + 1))


H = {
    'cv.blood_circulation': ('ROUTE', None, {}),
    'cv.cardiac_cycle': ('STATE', None, {}),
    'cv.hemodynamics': ('INTERACTIVE_SIMULATION', ['정의와 계산', '채워지는 쪽', '내보내는 쪽', '저항과 압력'], {0: R(1, 5), 1: [6, 7], 2: R(8, 11), 3: [12, 13]}),
    'cv.baroreflex': ('FEEDBACK', ['감지', '조절 중추', '자율신경', '효과기관', '되먹임'], {0: [1, 2], 1: [3], 2: [4, 5], 3: [6, 7], 4: R(8, 10)}),
    'cv.raas': ('FEEDBACK', ['자극과 분비', '혈액에서 바뀜', '효과기관', '되먹임'], {0: [1], 1: [2, 3], 2: R(4, 8), 3: [9, 10]}),
    'mx.gas_exchange': ('ROUTE', ['환기', '공기길', '호흡막', '혈액 운반'], {0: [1, 2], 1: [3, 4], 2: R(5, 7), 3: R(8, 10)}),
    'mx.glucose_absorption': ('ROUTE', ['위', '샘창자', '장 상피', '혈액과 간'], {0: [1, 2], 1: [3], 2: R(4, 6), 3: R(7, 9)}),
    'mx.insulin': ('MOLECULAR', ['만드는 곳', '만들고 내보냄', '표적세포', '되먹임'], {0: [1, 2], 1: R(3, 5), 2: [6, 7], 3: [8, 9]}),
    'mx.urine_formation': ('ROUTE', ['여과', '재흡수·분비', '호르몬 조절', '내보내는 길'], {0: R(1, 3), 1: [4, 5], 2: [6, 7], 3: R(8, 11)}),
    'mx.micturition': ('FEEDBACK', ['채움', '감지', '중추', '효과기관', '이상'], {0: [1], 1: [2], 2: [3, 4], 3: R(5, 8), 4: [9]}),
    'mx.lymph': ('ROUTE', ['들어오는 길', '림프절', '나가는 길'], {0: R(1, 4), 1: [5, 6], 2: R(7, 9)}),
    'mx.muscle_contraction': ('MOLECULAR', ['신경', '신경근접합부', '흥분-수축 연결', '십자다리', '끝남'], {0: [1], 1: R(2, 4), 2: [5, 6], 3: R(7, 9), 4: [10]}),
    'mx.wound_healing': ('STATE', ['지혈', '염증', '증식', '재형성'], {0: [1, 2], 1: [3, 4], 2: R(5, 7), 3: [8, 9]}, '단계는 실제로 겹쳐서 일어난다'),
    'mx.atherosclerosis': ('PATHOLOGY', ['정상에서 손상', '염증·지질', '판 형성', '합병증'], {0: [1], 1: R(2, 4), 2: [5, 6], 3: R(7, 9)}),
    'mx.hearing': ('ROUTE', ['바깥·가운데귀', '달팽이', '털세포', '신경'], {0: [1], 1: R(2, 4), 2: R(5, 8), 3: [9]}),
    'mx.vision_balance': ('ROUTE', ['시각: 그물막', '시각: 빛수용기', '시각: 신경', '평형'], {0: [1, 2], 1: R(3, 5), 2: [6, 7], 3: R(8, 11)}),
    'mx.bbb': ('MOLECULAR', ['혈관', '이음', '통과', '바깥층'], {0: [1, 2], 1: [3, 4], 2: [5], 3: R(6, 8)}),
    'mx.endocytosis': ('MOLECULAR', ['막', '들이기', '분해', '내보내기'], {0: [1], 1: R(2, 4), 2: [5, 6], 3: [7]}),
    'mx.growth_plate': ('STATE', ['자리', '세포 영역', '뼈로 바뀜', '끝'], {0: [1], 1: R(2, 5), 2: [6, 7], 3: [8]}),
    'mx.pituitary_axis': ('FEEDBACK', ['중추', '전달', '뇌하수체', '표적샘', '되먹임'], {0: [1, 2], 1: [3], 2: [4, 5], 3: [6, 7], 4: [8, 9]}),
    'mx.reproduction': ('ROUTE', ['남성', '난소 주기', '수정', '착상'], {0: R(1, 3), 1: R(4, 8), 2: [9, 10], 3: R(11, 15)}),
    'cl.urinary_catheter': ('CLINICAL', ['확인', '준비', '수행', '마무리', '평가'], {0: R(1, 3), 1: R(4, 6), 2: R(7, 12), 3: R(13, 15), 4: [16, 17]}),
    'rx.autonomic': ('CAUSAL', ['약 읽는 법', '교감 수용체', '부교감 약물', '신경근접합부', '안전'], {0: [1, 2, 3], 1: [4, 5, 6, 7], 2: [8, 9, 10, 11], 3: [12, 13], 4: [14, 15]}),
    'rx.antihypertensive': ('CAUSAL', ['기본변수', '레닌-안지오텐신', '이뇨', '혈관 확장', '안전'], {0: [1, 2], 1: R(3, 6), 2: [7, 8, 9], 3: [10, 11, 12], 4: [13, 14]}),
    'mx.inflammation': ('PARALLEL', ['화학매개물질', '혈관 반응', '세포 반응', '결과'], {0: [1], 1: [2, 3], 2: R(4, 6), 3: R(7, 9)}, '혈관 반응과 세포 반응은 함께 일어난다'),
}
KO = {'ROUTE': '이동 경로', 'CAUSAL': '원인과 결과', 'STATE': '단계', 'MOLECULAR': '분자 반응', 'PARALLEL': '함께 일어나는 반응', 'FEEDBACK': '되먹임 고리', 'PATHOLOGY': '정상에서 병태로', 'CLINICAL': '간호 과정', 'INTERACTIVE_SIMULATION': '변수와 변화'}


def main():
    with open(os.path.join(ROOT, 'content/lessons/index.json'), encoding='utf-8') as f:
        idx = json.load(f)['lessons']
    out = {}
    errors = []
    for x in idx:
        if x['id'].startswith('test.') or x['id'] not in H:
            continue
        h = H[x['id']]
        with open(os.path.join(ROOT, x['url']), encoding='utf-8') as f:
            nodes = [n['node_id'] for n in json.load(f)['nodes']]
        groups = []
        used = []
        for i, name in enumerate(h[1] or []):
            ids = []
            for n in h[2].get(i, []):
                if n < 1 or n > len(nodes):
                    errors.append('{}: 노드 번호 {}'.format(x['id'], n))
                else:
                    ids.append(nodes[n - 1])
            used += ids
            groups.append({'name': name, 'nodes': ids})
        if groups and sorted(used) != sorted(nodes):
            errors.append('{}: 빠지거나 겹친 노드 {}'.format(x['id'], sorted(set(nodes) ^ set(used))))
        out[x['id']] = {'type': h[0], 'title': KO[h[0]], 'groups': groups, 'note': h[3] if len(h) > 3 else ''}
    if errors:
        raise SystemExit('\n'.join(errors))
    p = os.path.join(ROOT, 'content', 'hud')
    os.makedirs(p, exist_ok=True)
    with open(os.path.join(p, 'lessons.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'version': 1, 'generated_by': 'tools/content/make_hud.py', 'type_ko': KO, 'lessons': out}, f, ensure_ascii=False, indent=1)
    print('hud', len(out), '/', len([x for x in idx if not x['id'].startswith('test.')]))


main()
