# 약리 나머지 단원 기전 FLOW (2026-12-04, 사용자 요청 "6단원 FLOW 시작")
# - 단원마다 강의자료에서 기전 설명이 있는 대표 약물 하나를 고른다. 한 FLOW에는 한 기전만 넣는다.
#   심혈관 2: 디곡신(R.P10 p19·p20) · 중추신경: 국소마취제(R.P2 p26·p27) · 호흡기·위장관: 양성자펌프억제제(R.P6 p42·p46)
#   내분비: 설포닐유레아(R.P5 p54·p55) · 항암: 5-FU(R.P5 p16·p20·p21)
# - 문장은 직접 쓴 짧은 설명이다. 근거는 자료 별칭 + 쪽만 적는다(원문을 옮기지 않음).
# - 간호·부작용·용량은 FLOW에 넣지 않는다(QUIZ에 있음).
# - 강의자료가 개별 약 이름을 들지 않은 계열(국소마취제·PPI)은 계열 이름으로 보인다.

DIR3 = [{'id': 'INCREASED', 'text': '증가'}, {'id': 'DECREASED', 'text': '감소'}, {'id': 'BASELINE', 'text': '변화 없음'}]
UP = ['증가', '늘어난다', '늘어남', '늘어', '증가한다', 'increase', 'increased', '↑', '많아진다', '많아짐', '커진다', '커짐', '강해진다', '강해짐']
DOWN = ['감소', '줄어든다', '줄어듦', '줄어듬', '줄어', '감소한다', 'decrease', 'decreased', '↓', '멈춘다', '멈춤']


def st(kit, phase, focus, params=None):
    return {'stage': {'kit': kit, 'phase': phase, 'focus': focus, 'params': dict(params or {})}}


# ---------------- 1. 디곡신: Na⁺/K⁺-ATPase 억제 → 세포 안 Ca²⁺ ↑ → 수축력 ↑ ----------------
NAK = {'mode': 'nak', 'drugName': '디곡신'}
DIGOXIN = {
    'mechanism_id': 'digoxin', 'title': '디곡신', 'subtitle': '디곡신 · Na⁺/K⁺-ATPase 억제 → 세포 안 Ca²⁺ 증가 → 수축력 증가',
    'mechanism_class': 'membrane_pump.nak_atpase_inhibition', 'primary_target': 'tgt.nak_atpase',
    'forbid': ['β1', 'cAMP', 'PDE', '수용체'],
    'forbid_claims': ['칼슘 통로를 막', '심박수를 늘'],
    'quiz_lessons': ['rx.cardiovascular'],
    'scene': None, 'cinema': None, 'physiology': None, 'vars': [],
    'drugs': [
        {'id': 'digoxin', 'name': '디곡신', 'class': '디기탈리스 배당체(심근수축제)', 'ops': [], 'block': 0.85, 'stage_params': NAK,
         'note': 'Na⁺/K⁺-ATPase를 억제해 심근세포 안에 Ca²⁺가 쌓이게 하고, Ca²⁺가 액틴과 미오신이 붙어 당기도록 도와 수축력이 커진다(R.P10 p20).', 'evidence': ['R.P10 p19', 'R.P10 p20']},
    ],
    'steps': [
        {'id': 'cell', 'title': '정상 구조: 심근세포 막', 'scale': 'MEMBRANE', 'view': st('pump', 0, 'all', NAK),
         'normal': {'text': '심장 근육세포의 세포막(개념 모형). 위는 세포 밖, 아래는 세포 안이다. 막을 사이에 두고 이온 농도가 다르다.'}, 'drug': {'text': '아직 약물이 없다.'}, 'evidence': ['R.P10 p20']},
        {'id': 'pump', 'title': '나트륨-칼륨 펌프', 'scale': 'MOLECULE', 'view': st('pump', 1, 'pump', NAK),
         'normal': {'text': '막 효소가 ATP를 써서 세포 안 Na⁺(노랑)를 밖으로 내보내고 K⁺(보라)를 안으로 들인다. 그래서 세포 안 Na⁺는 늘 낮게 유지된다.'}, 'drug': {'text': '약물이 노리는 것이 이 펌프다.'},
         'evidence': ['R.P10 p20'], 'key': 'pump', 'live': [{'key': 'na', 'of': 10, 'label': '세포 안 Na⁺(상대값)'}],
         'checkpoint': {'prompt': '세포 안 Na⁺를 내보내고 K⁺를 들이는 막 효소는?', 'answers': ['Na+/K+-ATPase', 'Na/K-ATPase', 'Na+/K+ ATPase', 'NaK ATPase', 'Na-K ATPase', '나트륨칼륨펌프', '나트륨-칼륨 펌프', '나트륨 칼륨 펌프', '나트륨/칼륨 ATP 분해효소', '나트륨칼륨ATP분해효소', 'Na⁺/K⁺-ATPase', '소듐포타슘펌프'], 'hint': 'Na⁺/K⁺-…'}},
        {'id': 'exchange', 'title': '교환 장소: Na⁺ 들어옴 ↔ Ca²⁺ 나감', 'scale': 'MOLECULE', 'view': st('pump', 2, 'ncx', NAK),
         'normal': {'text': '옆의 교환 장소(하늘색)는 밖의 Na⁺가 안으로 들어오는 힘을 써서 세포 안 Ca²⁺(민트)를 밖으로 내보낸다. 박동 뒤 세포 안 Ca²⁺가 이렇게 줄어든다.'}, 'drug': {'text': '이 교환은 세포 안 Na⁺가 낮아야 잘 돌아간다.'},
         'evidence': ['R.P10 p20'], 'live': [{'key': 'ca', 'of': 10, 'label': '세포 안 Ca²⁺(상대값)'}]},
        {'id': 'apply', 'title': '약물 투여', 'scale': 'MOLECULE', 'default': 'drug', 'apply': True, 'view': st('pump', 3, 'pump', NAK),
         'normal': {'text': '(정상) 펌프가 돌며 Na⁺를 내보낸다.'}, 'drug': {'text': '디곡신 분자(보라)가 펌프에 붙는다. 펌프가 거의 돌지 않는다(회색).'}, 'evidence': ['R.P10 p20'], 'effect': 'direct',
         'reason': {'prompt': '디곡신이 붙은 펌프가 Na⁺를 내보내는 일은?', 'choices': DIR3, 'answer': 'DECREASED', 'why': '펌프가 억제되어 Na⁺를 내보내지 못한다.'}},
        {'id': 'na_up', 'title': '세포 안 Na⁺가 쌓임', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('pump', 4, 'ions', NAK),
         'normal': {'text': '(정상) 세포 안 Na⁺가 낮게 유지된다.'}, 'drug': {'text': '내보내지 못한 Na⁺가 세포 안에 쌓인다(노란 점이 늘어난다).'}, 'evidence': ['R.P10 p20'], 'effect': 'direct',
         'live': [{'key': 'na', 'of': 10, 'label': '세포 안 Na⁺(상대값)'}],
         'reason': {'prompt': '펌프가 막히면 세포 안 Na⁺는?', 'choices': DIR3, 'answer': 'INCREASED', 'why': '들어오는 Na⁺는 그대로인데 내보내는 길이 막혔다.'}},
        {'id': 'ca_up', 'title': '교환이 느려져 Ca²⁺가 쌓임', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('pump', 4, 'ions', NAK),
         'normal': {'text': '(정상) 교환 장소가 Ca²⁺를 내보낸다.'}, 'drug': {'text': '[2차 효과] 세포 안 Na⁺가 많아지면 Na⁺가 들어오려는 힘이 약해져 교환이 느려진다. 그만큼 Ca²⁺가 덜 나가 세포 안에 쌓인다.'},
         'evidence': ['R.P10 p20'], 'effect': 'secondary', 'key': 'calcium', 'live': [{'key': 'ca', 'of': 10, 'label': '세포 안 Ca²⁺(상대값)'}],
         'checkpoint': {'prompt': '교환이 느려져 심근세포 안에 쌓이는 이온은?', 'answers': ['칼슘', 'Ca', 'Ca2+', 'Ca²⁺', 'Ca++', '칼슘이온', '칼슘 이온', 'calcium'], 'hint': '근육 수축의 열쇠'}},
        {'id': 'force', 'title': '수축력 증가', 'scale': 'CELL', 'default': 'drug', 'view': st('pump', 5, 'force', NAK),
         'normal': {'text': '(정상) 박동마다 액틴·미오신이 일정하게 미끄러진다.'}, 'drug': {'text': '[2차 효과] 쌓인 Ca²⁺가 액틴과 미오신이 서로 붙어 당기도록 도와 한 번에 더 크게 줄어든다. 심근 수축력이 커진다.'},
         'evidence': ['R.P10 p20'], 'effect': 'secondary', 'key': 'direction', 'live': [{'key': 'ca', 'of': 10, 'label': '세포 안 Ca²⁺(상대값)'}],
         'checkpoint': {'prompt': '세포 안 Ca²⁺가 늘면 심근 수축력은? (증가/감소)', 'answers': UP, 'hint': '더 크게 줄어든다'},
         'reason': {'prompt': '세포 안 Ca²⁺가 늘면 박동마다 심근이 줄어드는 정도는?', 'choices': DIR3, 'answer': 'INCREASED', 'why': 'Ca²⁺가 액틴과 미오신이 붙어 당기도록 돕는다.'}},
        {'id': 'compare', 'title': '비교: 정상 ↔ 약물', 'scale': 'CELL', 'view': st('pump', 5, 'force', NAK), 'alternate': True,
         'normal': {'text': '정상: 펌프가 돌고, 교환 장소가 Ca²⁺를 내보낸다. 수축은 보통 크기.'}, 'drug': {'text': '약물: 펌프가 멈추고 Na⁺ → Ca²⁺가 차례로 쌓인다. 수축이 더 크다.'},
         'evidence': ['R.P10 p20'], 'live': [{'key': 'na', 'of': 10, 'label': '세포 안 Na⁺'}, {'key': 'ca', 'of': 10, 'label': '세포 안 Ca²⁺'}]},
        {'id': 'vs_other', 'title': '비교: 다른 심근수축제', 'scale': 'CELL', 'default': 'drug', 'view': st('pump', 5, 'all', NAK), 'contrast': True,
         'normal': {'text': '같은 무대.'},
         'drug': {'text': '수축력을 늘리는 길은 여럿이다. 도부타민은 주로 β1 수용체를 자극하고, 밀리논은 cAMP를 분해하는 PDE3를 막아 cAMP를 쌓는다(R.P10 p19). 디곡신은 수용체가 아니라 막 펌프를 막아 Ca²⁺를 쌓는다.'},
         'evidence': ['R.P10 p19']},
        {'id': 'summary', 'title': '정리', 'scale': 'CELL', 'default': 'drug', 'view': st('pump', 5, 'all', NAK),
         'normal': {'text': '정상: 펌프가 Na⁺를 내보냄 → 교환 장소가 Ca²⁺를 내보냄 → 보통 수축.'},
         'drug': {'text': '디곡신: Na⁺/K⁺-ATPase 억제(직접) → 세포 안 Na⁺ 증가 → 교환 감소로 Ca²⁺ 증가 → 액틴·미오신 → 수축력 증가(2차).'}},
    ],
    'limitations': [
        '막·펌프·이온 모양과 개수는 개념 표현이다. 0~10 숫자는 상대값이다.',
        '교환 장소의 이름(Na⁺/Ca²⁺ 교환체)은 강의자료 그림의 "교환 장소"를 따랐다.',
        '칼륨 농도 관리 같은 간호 내용은 FLOW에 없다. QUIZ에 있다.',
    ],
}


# ---------------- 2. 국소마취제: 축삭 막의 나트륨 통로 차단 → 전도 멈춤 ----------------
AX = {'drugName': '국소마취제'}
LOCAL = {
    'mechanism_id': 'local_anesthetic', 'title': '국소마취제', 'subtitle': '국소마취제 · 축삭 막의 나트륨 통로 차단 → 신경 전도 멈춤',
    'mechanism_class': 'ion_channel.nav_block', 'primary_target': 'tgt.nav',
    'forbid': ['수용체', 'GABA', '세로토닌', '도파민', '혈관 수축'],
    'forbid_claims': ['대뇌피질에 작용', '칼륨 통로를 막'],
    'quiz_lessons': ['rx.cns'],
    'scene': None, 'cinema': None, 'physiology': None, 'vars': [],
    'drugs': [
        {'id': 'local_anesthetic', 'name': '국소마취제', 'class': '국소마취제(에스테르계·아미드계)', 'ops': [], 'block': 0.95, 'stage_params': AX,
         'note': '축삭 막의 나트륨 통로를 막아 Na⁺ 유입을 막고 전도를 멈춘다. 강의자료가 개별 약 이름을 들지 않아 계열 이름으로 보인다(R.P2 p26·p27).', 'evidence': ['R.P2 p26', 'R.P2 p27']},
    ],
    'steps': [
        {'id': 'axon', 'title': '정상 구조: 감각 신경 축삭', 'scale': 'CELL', 'view': st('axon', 0, 'all', AX),
         'normal': {'text': '말초의 감각 신경(개념 모형). 왼쪽 끝에서 생긴 감각 신호가 축삭을 따라 오른쪽(중추, 뇌 쪽)으로 간다.'}, 'drug': {'text': '아직 약물이 없다.'}, 'evidence': ['R.P2 p26']},
        {'id': 'channel', 'title': '나트륨 통로', 'scale': 'MOLECULE', 'view': st('axon', 1, 'channel', AX),
         'normal': {'text': '축삭 막에 나트륨 통로(파랑)가 줄지어 있다. 신호가 올 때 열려 Na⁺를 안으로 들인다.'}, 'drug': {'text': '약물이 노리는 것이 이 통로다.'},
         'evidence': ['R.P2 p27'], 'key': 'channel',
         'checkpoint': {'prompt': '국소마취제가 축삭 막에서 막는 통로는?', 'answers': ['나트륨 통로', '나트륨통로', 'Na 통로', 'Na+ 통로', 'Na⁺ 통로', 'Na통로', '소듐 통로', '소듐통로', 'sodium channel', '나트륨 채널', 'Na 채널'], 'hint': 'Na⁺가 지나는 길'}},
        {'id': 'conduct', 'title': '정상: 신호가 끝까지 간다', 'scale': 'CELL', 'view': st('axon', 2, 'wave', AX),
         'normal': {'text': '신호(노란 고리)가 지나는 자리마다 통로가 열리고 Na⁺가 들어온다. 이것이 이어져 신호가 끝까지 간다(전도). 숫자는 보낸 신호(최근 5번까지) 가운데 끝에 닿은 수다.'}, 'drug': {'text': '약물을 넣으면 이 숫자가 어떻게 되는지 뒤에서 본다.'},
         'evidence': ['R.P2 p27'], 'key': 'sodium', 'live': [{'key': 'arrived', 'of': 'tried', 'label': '끝에 닿은 신호(최근 5번까지)'}],
         'checkpoint': {'prompt': '통로가 열릴 때 축삭 안으로 들어오는 이온은?', 'answers': ['나트륨', 'Na', 'Na+', 'Na⁺', '나트륨이온', '나트륨 이온', '소듐', 'sodium'], 'hint': '통로 이름과 같다'}},
        {'id': 'apply', 'title': '약물 투여(한 구간)', 'scale': 'MOLECULE', 'default': 'drug', 'apply': True, 'view': st('axon', 3, 'block', AX),
         'normal': {'text': '(정상) 모든 통로가 신호에 맞춰 열린다.'}, 'drug': {'text': '약물을 놓은 구간(보라)의 나트륨 통로에 약물이 붙는다. 이 구간의 통로는 열리지 않는다(회색). 대뇌가 아니라 말초 신경에 국소로 작용한다.'},
         'evidence': ['R.P2 p26', 'R.P2 p27'], 'effect': 'direct',
         'reason': {'prompt': '약물이 붙은 구간에서 Na⁺ 유입은?', 'choices': DIR3, 'answer': 'DECREASED', 'why': '통로가 막혀 Na⁺가 들어오지 못한다.'}},
        {'id': 'stop', 'title': '전도가 멈춤', 'scale': 'CELL', 'default': 'drug', 'view': st('axon', 4, 'wave', AX),
         'normal': {'text': '(정상) 신호가 끝까지 간다.'}, 'drug': {'text': '신호가 막힌 구간에 이르면 다음 통로가 열리지 않아 더 나아가지 못한다. 끝에 닿는 신호가 0이 된다.'},
         'evidence': ['R.P2 p27'], 'effect': 'direct', 'key': 'direction', 'live': [{'key': 'arrived', 'of': 'tried', 'label': '끝에 닿은 신호(최근 5번까지)'}],
         'checkpoint': {'prompt': '약물이 있을 때 끝(중추)에 닿는 신호의 수는? (증가/감소)', 'answers': DOWN + ['0', '없음', '없어진다'], 'hint': '막힌 구간을 넘지 못한다'},
         'reason': {'prompt': '약물이 있을 때 끝에 닿는 신호 수는?', 'choices': DIR3, 'answer': 'DECREASED', 'why': '막힌 구간에서 신호가 멈춘다.'}},
        {'id': 'numb', 'title': '감각이 사라짐', 'scale': 'CELL', 'default': 'drug', 'view': st('axon', 5, 'all', AX),
         'normal': {'text': '(정상) 감각 신호가 중추로 전해진다.'}, 'drug': {'text': '[2차 효과] 신호가 중추에 닿지 않아 그 신경이 맡은 부위의 감각이 없어진다. 운동신경의 전도도 같은 방식으로 막힌다. 약물이 혈액으로 빠져나가면 다시 돌아온다(가역적).'},
         'evidence': ['R.P2 p26', 'R.P2 p27'], 'effect': 'secondary', 'live': [{'key': 'arrived', 'of': 'tried', 'label': '끝에 닿은 신호(최근 5번까지)'}]},
        {'id': 'order', 'title': '먼저 막히는 감각', 'scale': 'CELL', 'default': 'drug', 'view': st('axon', 5, 'block', AX),
         'normal': {'text': '같은 무대.'}, 'drug': {'text': '신경마다 약물에 대한 민감성이 달라 통증이 가장 먼저 없어지고, 그다음 냉기·온기·접촉·압각 순이다. 수초가 없는 신경이 있는 신경보다 빨리 막힌다(R.P2 p27).'},
         'evidence': ['R.P2 p27'],
         'reason': {'prompt': '국소마취에서 가장 먼저 없어지는 감각은?', 'choices': [{'id': 'pain', 'text': '통증'}, {'id': 'touch', 'text': '접촉'}, {'id': 'pressure', 'text': '압각'}], 'answer': 'pain', 'why': '민감성 차이 때문에 통증이 가장 먼저 상실된다.'}},
        {'id': 'compare', 'title': '비교: 정상 ↔ 약물', 'scale': 'CELL', 'view': st('axon', 4, 'wave', AX), 'alternate': True,
         'normal': {'text': '정상: 통로가 차례로 열리며 신호가 끝까지 간다.'}, 'drug': {'text': '약물: 막힌 구간에서 신호가 멈춘다. 그 앞뒤의 신경은 그대로다.'},
         'evidence': ['R.P2 p27'], 'live': [{'key': 'arrived', 'of': 'tried', 'label': '끝에 닿은 신호(최근 5번까지)'}]},
        {'id': 'vs_epi', 'title': '비교: 혈관 수축제를 함께 쓰는 까닭', 'scale': 'CELL', 'default': 'drug', 'view': st('axon', 5, 'all', AX), 'contrast': True,
         'normal': {'text': '같은 무대.'},
         'drug': {'text': '국소 혈류가 많으면 약물이 빨리 혈액으로 빠져나가 마취가 짧다. 혈관 수축제(대개 에피네프린)를 함께 주면 그 자리의 혈류가 줄어 약물이 오래 머문다(R.P2 p27·p29). 통로를 막는 것은 여전히 국소마취제다.'},
         'evidence': ['R.P2 p27', 'R.P2 p29']},
        {'id': 'summary', 'title': '정리', 'scale': 'CELL', 'default': 'drug', 'view': st('axon', 5, 'all', AX),
         'normal': {'text': '정상: 신호 → 나트륨 통로가 차례로 열림(Na⁺ 유입) → 신호가 중추까지 전도.'},
         'drug': {'text': '국소마취제: 나트륨 통로 차단(직접) → Na⁺ 유입 없음 → 그 구간에서 전도 멈춤 → 감각(통증부터)·운동 소실(2차, 가역적).'}},
    ],
    'limitations': [
        '축삭·통로·신호 모양은 개념 표현이다. 수초와 신호 속도는 그리지 않았다.',
        '강의자료가 개별 약 이름을 들지 않아 "국소마취제"로 보인다.',
        '중추신경 흥분 등 전신 영향과 간호 내용은 FLOW에 없다. QUIZ에 있다.',
    ],
}


# ---------------- 3. 양성자펌프억제제(PPI): H⁺/K⁺-ATPase 억제 → 위산 분비 감소 ----------------
HK = {'mode': 'hk', 'drugName': 'PPI'}
PPI = {
    'mechanism_id': 'ppi', 'title': '양성자펌프억제제(PPI)', 'subtitle': 'PPI · 벽세포 H⁺/K⁺-ATPase 억제 → 위산 분비 감소',
    'mechanism_class': 'membrane_pump.hk_atpase_inhibition', 'primary_target': 'tgt.hk_atpase',
    'forbid': ['H2 차단', 'H2 수용체 차단', '중화'],
    'forbid_claims': ['수용체를 막아', '위산을 중화'],
    'quiz_lessons': ['rx.respiratory_gi'],
    'scene': None, 'cinema': None, 'physiology': None, 'vars': [],
    'drugs': [
        {'id': 'ppi', 'name': 'PPI', 'class': '양성자펌프억제제', 'ops': [], 'block': 0.92, 'stage_params': HK,
         'note': '위산 분비의 마지막 단계인 벽세포의 H⁺/K⁺-ATPase를 비가역적으로 억제한다. 강의자료가 개별 약 이름을 들지 않아 계열 이름으로 보인다(R.P6 p46).', 'evidence': ['R.P6 p42', 'R.P6 p46']},
    ],
    'steps': [
        {'id': 'cell', 'title': '정상 구조: 위 벽세포', 'scale': 'MEMBRANE', 'view': st('pump', 0, 'all', HK),
         'normal': {'text': '위샘의 벽세포(개념 모형). 위는 위 속공간, 아래는 벽세포 안이다. 이 세포가 위산을 내보낸다.'}, 'drug': {'text': '아직 약물이 없다.'}, 'evidence': ['R.P6 p42']},
        {'id': 'pump', 'title': '양성자 펌프', 'scale': 'MOLECULE', 'view': st('pump', 1, 'pump', HK),
         'normal': {'text': '막의 펌프가 ATP를 써서 H⁺(빨강)를 위 속으로 내보내고 K⁺(보라)를 들인다. 위 속에 H⁺가 쌓여 산이 된다.'}, 'drug': {'text': '약물이 노리는 것이 이 펌프다.'},
         'evidence': ['R.P6 p42', 'R.P6 p46'], 'key': 'pump', 'live': [{'key': 'acid', 'of': 10, 'label': '위 속 H⁺(상대값)'}],
         'checkpoint': {'prompt': 'H⁺를 위 속으로 내보내는 벽세포의 펌프 효소는?', 'answers': ['H+/K+-ATPase', 'H/K-ATPase', 'H+/K+ ATPase', 'HK ATPase', 'H-K ATPase', '양성자펌프', '양성자 펌프', '프로톤펌프', '프로톤 펌프', 'proton pump', 'H⁺/K⁺-ATPase', '수소칼륨펌프'], 'hint': '양성자(H⁺)를 내보내는 펌프'}},
        {'id': 'last', 'title': '여러 신호의 마지막 단계', 'scale': 'MOLECULE', 'view': st('pump', 2, 'lumen', HK),
         'normal': {'text': '히스타민(H2 수용체)·가스트린 같은 자극 신호(파랑)가 벽세포를 깨우지만, 어떤 신호든 마지막에는 이 펌프가 H⁺를 내보내야 위산이 나온다.'}, 'drug': {'text': '마지막 단계를 막으면 어느 신호로 시작했든 위산이 줄어든다.'},
         'evidence': ['R.P6 p42', 'R.P6 p46'], 'key': 'final', 'live': [{'key': 'acid', 'of': 10, 'label': '위 속 H⁺(상대값)'}],
         'reason': {'prompt': '양성자 펌프는 위산 분비 과정의 어느 단계인가?', 'choices': [{'id': 'last', 'text': '마지막 단계'}, {'id': 'first', 'text': '첫 단계(신호 받기)'}], 'answer': 'last', 'why': '여러 자극이 모인 뒤 펌프가 H⁺를 내보내는 것이 최종 단계다.'}},
        {'id': 'apply', 'title': '약물 투여', 'scale': 'MOLECULE', 'default': 'drug', 'apply': True, 'view': st('pump', 3, 'drug', HK),
         'normal': {'text': '(정상) 펌프가 돌며 H⁺를 내보낸다.'}, 'drug': {'text': 'PPI 분자(보라)가 펌프에 붙는다. 한 번 붙으면 떨어지지 않아(비가역적) 그 펌프는 다시 일하지 못한다.'},
         'evidence': ['R.P6 p46'], 'effect': 'direct',
         'reason': {'prompt': 'PPI가 붙은 펌프는 약물이 몸에서 빠져나간 뒤에도?', 'choices': [{'id': 'stay', 'text': '계속 멈춰 있다(비가역)'}, {'id': 'back', 'text': '바로 다시 일한다'}], 'answer': 'stay', 'why': '비가역적으로 억제한다.'}},
        {'id': 'less', 'title': '위 속 H⁺ 감소', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('pump', 4, 'lumen', HK),
         'normal': {'text': '(정상) 위 속에 H⁺가 차 있다.'}, 'drug': {'text': '내보내는 H⁺가 줄어 위 속 H⁺가 빠르게 줄어든다(빨간 점이 줄어든다).'},
         'evidence': ['R.P6 p46'], 'effect': 'direct', 'key': 'direction', 'live': [{'key': 'acid', 'of': 10, 'label': '위 속 H⁺(상대값)'}],
         'checkpoint': {'prompt': '약물이 있을 때 위 속으로 나가는 H⁺는? (증가/감소)', 'answers': DOWN, 'hint': '펌프가 멈췄다'},
         'reason': {'prompt': '펌프가 막히면 위 속 H⁺(산)는?', 'choices': DIR3, 'answer': 'DECREASED', 'why': 'H⁺를 내보내는 마지막 단계가 멈췄다.'}},
        {'id': 'compare', 'title': '비교: 정상 ↔ 약물', 'scale': 'MOLECULE', 'view': st('pump', 4, 'lumen', HK), 'alternate': True,
         'normal': {'text': '정상: 신호 → 펌프 → 위 속 H⁺가 차오른다.'}, 'drug': {'text': '약물: 신호는 와도 펌프가 멈춰 위 속 H⁺가 줄어든다.'},
         'evidence': ['R.P6 p46'], 'live': [{'key': 'acid', 'of': 10, 'label': '위 속 H⁺(상대값)'}]},
        {'id': 'vs_h2', 'title': '비교: H2 수용체 차단제', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('pump', 4, 'all', HK), 'contrast': True,
         'normal': {'text': '같은 무대.'},
         'drug': {'text': 'H2 수용체 차단제는 앞 단계인 히스타민의 H2 수용체 결합을 경쟁적으로 막는다(R.P6 p45). PPI는 마지막 단계인 펌프를 막아 더 빠르고 강하게 위산 분비를 줄인다(R.P6 p46). 제산제는 이미 나온 위산을 중화할 뿐 분비를 막지 않는다(R.P6 p44).'},
         'evidence': ['R.P6 p44', 'R.P6 p45', 'R.P6 p46']},
        {'id': 'summary', 'title': '정리', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('pump', 4, 'all', HK),
         'normal': {'text': '정상: 자극 신호 → 벽세포 H⁺/K⁺-ATPase(마지막 단계) → 위 속 H⁺ → 위산.'},
         'drug': {'text': 'PPI: H⁺/K⁺-ATPase 비가역 억제(직접) → 위 속으로 나가는 H⁺ 감소 → 위산 분비 감소.'}},
    ],
    'limitations': [
        '벽세포·펌프·이온 모양과 개수는 개념 표현이다. 0~10 숫자는 상대값이다.',
        '강의자료가 개별 약 이름을 들지 않아 "PPI"로 보인다.',
        'H. pylori 병용 치료와 간호 내용은 FLOW에 없다. QUIZ에 있다.',
    ],
}


# ---------------- 4. 설포닐유레아: ATP 민감 K⁺ 통로 차단 → 탈분극 → Ca²⁺ → 인슐린 분비 ----------------
BL = {'drugName': '글리메피리드', 'glucose': 'low'}
BH = {'drugName': '글리메피리드', 'glucose': 'high'}
SU = {
    'mechanism_id': 'sulfonylurea', 'title': '설포닐유레아', 'subtitle': '글리메피리드 · ATP 민감 K⁺ 통로 차단 → 인슐린 분비',
    'mechanism_class': 'ion_channel.katp_block', 'primary_target': 'tgt.katp',
    'forbid': ['인크레틴', 'DPP-4', 'SGLT2', '간에서 포도당', '저항을 낮'],
    'forbid_claims': ['인슐린 감수성을 높', '포도당 흡수를 늘'],
    'quiz_lessons': ['rx.endocrine'],
    'scene': None, 'cinema': None, 'physiology': None, 'vars': [],
    'drugs': [
        {'id': 'glimepiride', 'name': '글리메피리드', 'class': '설포닐유레아계', 'ops': [], 'block': 0.9, 'stage_params': {'drugName': '글리메피리드'},
         'note': '췌장 β세포의 ATP 민감 칼륨 통로에 결합해 통로를 막는다 → 탈분극 → 칼슘 유입 → 인슐린 분비(R.P5 p54).', 'evidence': ['R.P5 p54']},
    ],
    'steps': [
        {'id': 'cell', 'title': '정상 구조: 췌장 β세포', 'scale': 'CELL', 'view': st('beta', 0, 'all', BL),
         'normal': {'text': '인슐린을 만들어 내보내는 췌장 β세포(개념 모형). 오른쪽 아래가 혈액 쪽이다.'}, 'drug': {'text': '아직 약물이 없다.'}, 'evidence': ['R.P5 p54']},
        {'id': 'open', 'title': '공복: K⁺ 통로가 열려 있음', 'scale': 'MOLECULE', 'view': st('beta', 1, 'katp', BL),
         'normal': {'text': '포도당이 적을 때는 ATP가 적어 오른쪽 위의 K⁺ 통로(주황)가 열려 있다. K⁺(보라)가 밖으로 나가 막전위가 유지되고, 인슐린 알갱이(분홍)는 세포 안에 머문다.'}, 'drug': {'text': '약물이 노리는 것이 이 통로다.'},
         'evidence': ['R.P5 p54'], 'key': 'katp', 'live': [{'key': 'released', 'of': 10, 'label': '최근 분비된 인슐린 알갱이'}],
         'checkpoint': {'prompt': 'ATP가 늘면 닫히는, β세포 막의 K⁺ 통로 이름은?', 'answers': ['ATP 민감 칼륨 통로', 'ATP민감칼륨통로', 'ATP 민감 K 통로', 'ATP 민감 K+ 통로', 'ATP민감K+통로', 'ATP 민감 K⁺ 통로', 'KATP', 'K-ATP', 'KATP 통로', 'ATP 의존 칼륨 통로', 'ATP 감수성 칼륨 통로', 'ATP-sensitive K channel'], 'hint': 'ATP에 민감한 K⁺ 통로'}},
        {'id': 'glucose', 'title': '정상: 포도당이 오르면', 'scale': 'MOLECULE', 'view': st('beta', 2, 'all', BH),
         'normal': {'text': '식후 포도당(흰 공)이 들어와 대사되면 ATP(노랑)가 늘고, ATP가 K⁺ 통로를 닫는다 → 막이 탈분극한다(막 색 변화) → Ca²⁺ 통로가 열려 Ca²⁺(민트)가 들어온다 → 인슐린 알갱이가 막으로 가 혈액으로 나간다.'}, 'drug': {'text': '이 경로의 한 칸을 약물이 직접 건드린다.'},
         'evidence': ['R.P5 p54'], 'live': [{'key': 'released', 'of': 10, 'label': '최근 분비된 인슐린 알갱이'}]},
        {'id': 'apply', 'title': '약물 투여(공복 상태)', 'scale': 'MOLECULE', 'default': 'drug', 'apply': True, 'view': st('beta', 3, 'drug', BL),
         'normal': {'text': '(정상, 공복) K⁺ 통로가 열려 있다.'}, 'drug': {'text': '글리메피리드 분자(보라)가 K⁺ 통로에 붙어 통로를 닫는다. 포도당이 적은데도 닫힌다.'},
         'evidence': ['R.P5 p54'], 'effect': 'direct',
         'reason': {'prompt': '약물이 붙은 K⁺ 통로는?', 'choices': [{'id': 'closed', 'text': '닫힌다'}, {'id': 'open', 'text': '더 열린다'}, {'id': 'same', 'text': '변화 없다'}], 'answer': 'closed', 'why': '약물이 통로에 결합해 차단한다.'}},
        {'id': 'depol', 'title': '탈분극', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('beta', 4, 'channel', BL),
         'normal': {'text': '(정상, 공복) K⁺가 나가 막전위가 유지된다.'}, 'drug': {'text': 'K⁺가 나가지 못해 세포막이 탈분극한다(막 색이 바뀐다). 그러자 아래의 전압 의존 Ca²⁺ 통로가 열린다.'},
         'evidence': ['R.P5 p54'], 'effect': 'direct', 'key': 'depolarization',
         'checkpoint': {'prompt': 'K⁺ 통로가 닫혀 세포막 전위가 바뀌는 것을 무엇이라 하나?', 'answers': ['탈분극', 'depolarization', '탈분극화', '세포막 탈분극', '막 탈분극'], 'hint': '분극이 풀린다'}},
        {'id': 'calcium', 'title': 'Ca²⁺ 유입', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('beta', 4, 'insulin', BL),
         'normal': {'text': '(정상, 공복) Ca²⁺ 통로가 닫혀 있다.'}, 'drug': {'text': '[2차 효과] 열린 Ca²⁺ 통로로 Ca²⁺가 들어오고, Ca²⁺가 인슐린 알갱이를 막 쪽으로 움직인다.'},
         'evidence': ['R.P5 p54'], 'effect': 'secondary',
         'reason': {'prompt': '탈분극된 β세포 안으로 들어오는 이온은?', 'choices': [{'id': 'ca', 'text': 'Ca²⁺'}, {'id': 'k', 'text': 'K⁺'}, {'id': 'cl', 'text': 'Cl⁻'}], 'answer': 'ca', 'why': '전압 의존 Ca²⁺ 통로가 열린다.'}},
        {'id': 'release', 'title': '인슐린 분비 증가', 'scale': 'CELL', 'default': 'drug', 'view': st('beta', 5, 'all', BL),
         'normal': {'text': '(정상, 공복) 인슐린 알갱이가 거의 나가지 않는다.'}, 'drug': {'text': '[2차 효과] 인슐린 알갱이가 막과 합쳐져 혈액으로 나간다. 혈당 수준과 관계없이 분비가 일어난다(R.P5 p54).'},
         'evidence': ['R.P5 p54'], 'effect': 'secondary', 'key': 'direction', 'live': [{'key': 'released', 'of': 10, 'label': '최근 분비된 인슐린 알갱이'}],
         'checkpoint': {'prompt': '약물이 있을 때 β세포의 인슐린 분비는? (증가/감소)', 'answers': UP, 'hint': '알갱이가 혈액으로 나간다'},
         'reason': {'prompt': '공복인데 약물이 있으면 인슐린 분비는?', 'choices': DIR3, 'answer': 'INCREASED', 'why': '약물이 포도당 대신 K⁺ 통로를 닫았다.'}},
        {'id': 'type2', 'title': '내보낼 β세포가 있어야 한다', 'scale': 'CELL', 'default': 'drug', 'view': st('beta', 5, 'cell', BL),
         'normal': {'text': '같은 세포.'}, 'drug': {'text': '이 약은 β세포가 인슐린을 내보내게 하는 약이다. 그래서 인슐린을 만들 β세포가 남아 있는 2형 당뇨병에만 쓰고, 1형에는 효과가 없다(R.P5 p54).'},
         'evidence': ['R.P5 p54'],
         'reason': {'prompt': '이 약이 효과를 내지 못하는 당뇨병은?', 'choices': [{'id': 't1', 'text': '1형'}, {'id': 't2', 'text': '2형'}], 'answer': 't1', 'why': '1형은 인슐린을 내보낼 β세포 기능이 거의 없다.'}},
        {'id': 'compare', 'title': '비교: 정상(공복) ↔ 약물', 'scale': 'CELL', 'view': st('beta', 5, 'all', BL), 'alternate': True,
         'normal': {'text': '정상(공복): K⁺ 통로 열림 → 분비 거의 없음.'}, 'drug': {'text': '약물: K⁺ 통로 닫힘 → 탈분극 → Ca²⁺ → 분비.'},
         'evidence': ['R.P5 p54'], 'live': [{'key': 'released', 'of': 10, 'label': '최근 분비된 인슐린 알갱이'}]},
        {'id': 'vs_other', 'title': '비교: 다른 혈당강하제', 'scale': 'CELL', 'default': 'drug', 'view': st('beta', 5, 'all', BL), 'contrast': True,
         'normal': {'text': '같은 무대.'},
         'drug': {'text': '메글리티나이드 계열은 같은 기전으로 분비를 일으키지만 더 짧게 작용한다(R.P5 p55). 피오글리타존은 분비가 아니라 인슐린 저항을 낮춰 근육·지방세포의 포도당 흡수를 늘린다(R.P5 p55). DPP-4 억제제는 인크레틴을 분해하는 효소를 막는다(R.P5 p53).'},
         'evidence': ['R.P5 p53', 'R.P5 p55']},
        {'id': 'summary', 'title': '정리', 'scale': 'CELL', 'default': 'drug', 'view': st('beta', 5, 'all', BL),
         'normal': {'text': '정상: 포도당 → ATP ↑ → K⁺ 통로 닫힘 → 탈분극 → Ca²⁺ 유입 → 인슐린 분비.'},
         'drug': {'text': '글리메피리드: ATP 민감 K⁺ 통로 차단(직접, 포도당과 무관) → 탈분극 → Ca²⁺ 유입 → 인슐린 분비 증가(2차).'}},
    ],
    'limitations': [
        '세포·통로·알갱이 모양과 개수는 개념 표현이다. 분비 수는 최근 약 8초 동안 센 교육용 값이다.',
        '정상 경로(포도당 → ATP → 통로 닫힘)는 강의자료 그림(R.P5 p54)을 따랐다.',
        '저혈당 같은 간호 내용은 FLOW에 없다. QUIZ에 있다.',
    ],
}


# ---------------- 5. 5-FU: 티미딜산 합성효소 억제 → DNA 합성 차단(S기) ----------------
NU = {'drugName': '5-FU'}
FU = {
    'mechanism_id': 'fluorouracil', 'title': '5-FU(플루오로우라실)', 'subtitle': '5-FU · 티미딜산 합성효소 억제 → DNA 합성 차단',
    'mechanism_class': 'antimetabolite.ts_inhibition', 'primary_target': 'tgt.thymidylate_synthase',
    'forbid': ['알킬', '유사분열', '미세소관', '교차결합', 'PD-1', '항체'],
    'forbid_claims': ['DNA 가닥을 잇', '세포주기와 상관없이'],
    'quiz_lessons': ['rx.anticancer'],
    'scene': None, 'cinema': None, 'physiology': None, 'vars': [],
    'drugs': [
        {'id': 'fluorouracil', 'name': '5-FU', 'class': '항대사제(pyrimidine 유사체)', 'ops': [], 'block': 0.95, 'stage_params': NU,
         'note': '몸 안에서 활성형(FdUMP)으로 바뀐 뒤 티미딜산 합성효소를 억제해 thymidylate 생성을 막는다. 세포주기를 거치는 세포에 작용하고 S기 특정성을 보인다(R.P5 p20·p21).', 'evidence': ['R.P5 p20', 'R.P5 p21']},
    ],
    'steps': [
        {'id': 'cycle', 'title': '세포주기와 S기', 'scale': 'MOLECULE', 'view': st('nucleotide', 0, 'dna', NU),
         'normal': {'text': '세포는 G1 → S → G2 → M 순으로 돌며 나뉜다. S기에 DNA를 복제한다. 쉬는 세포(G0)는 이 주기 밖에 있다(R.P5 p16). 화면은 암세포 DNA다(개념 모형).'}, 'drug': {'text': '아직 약물이 없다.'},
         'evidence': ['R.P5 p16'], 'key': 'sphase',
         'checkpoint': {'prompt': '세포주기에서 DNA를 복제하는 단계는?', 'answers': ['S기', 'S', 'S phase', 'S 단계', 'S단계', '에스기', '합성기', 'S期'], 'hint': 'G1 다음'}},
        {'id': 'copy', 'title': '정상: DNA 합성', 'scale': 'MOLECULE', 'view': st('nucleotide', 1, 'fork', NU),
         'normal': {'text': '복제 효소(주황)가 가닥을 벌리며 새 가닥(초록)을 만든다. 숫자는 복제된 길이다.'}, 'drug': {'text': '약물을 넣으면 이 숫자가 어떻게 되는지 뒤에서 본다.'},
         'evidence': ['R.P5 p16'], 'live': [{'key': 'copied', 'label': '복제된 길이(%)'}]},
        {'id': 'ts', 'title': '재료 공장: 티미딜산 합성효소', 'scale': 'MOLECULE', 'view': st('nucleotide', 2, 'ts', NU),
         'normal': {'text': '아래의 효소(초록)가 dUMP(회색)에 메틸기를 붙여 dTMP(thymidylate, 초록 알갱이)를 만든다. dTMP는 DNA를 만드는 재료라 옆에 쌓였다가 복제에 쓰인다.'}, 'drug': {'text': '약물이 노리는 것이 이 효소다.'},
         'evidence': ['R.P5 p20'], 'key': 'ts', 'live': [{'key': 'stock', 'of': 10, 'label': '쌓아 둔 재료(dTMP)'}],
         'checkpoint': {'prompt': 'dUMP를 dTMP로 바꾸는 효소는?', 'answers': ['티미딜산 합성효소', '티미딜산합성효소', '티미딜레이트 합성효소', 'thymidylate synthase', 'TS', 'Thymidylate 합성 효소', 'thymidylate 합성효소', '티미딜산 합성 효소'], 'hint': 'thymidylate를 만든다'}},
        {'id': 'prodrug', 'title': '약물 투여: 활성형으로 바뀜', 'scale': 'MOLECULE', 'default': 'drug', 'apply': True, 'view': st('nucleotide', 3, 'drug', NU),
         'normal': {'text': '(정상) 효소가 재료를 만든다.'}, 'drug': {'text': '5-FU는 uracil을 닮은 pyrimidine 유사체다. 그대로는 작용하지 않고 몸 안에서 활성형(FdUMP)으로 바뀐 뒤 효소에 붙는다(보라). 효소가 멈춘다(회색).'},
         'evidence': ['R.P5 p20', 'R.P5 p21'], 'effect': 'direct',
         'reason': {'prompt': '5-FU가 효소를 막으려면 먼저 무엇이 일어나야 하나?', 'choices': [{'id': 'active', 'text': '몸 안에서 활성형으로 바뀐다'}, {'id': 'none', 'text': '아무 변화 없이 바로 붙는다'}], 'answer': 'active', 'why': 'pyrimidine 유사체는 모두 활성 형태로 바뀌어야 하는 전구물질이다.'}},
        {'id': 'less', 'title': '재료(dTMP) 감소', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('nucleotide', 3, 'ts', NU),
         'normal': {'text': '(정상) 재료가 계속 채워진다.'}, 'drug': {'text': '효소가 멈춰 새 dTMP가 만들어지지 않는다. 쌓아 둔 재료가 복제에 쓰이며 바닥난다.'},
         'evidence': ['R.P5 p20'], 'effect': 'direct', 'live': [{'key': 'stock', 'of': 10, 'label': '쌓아 둔 재료(dTMP)'}],
         'reason': {'prompt': '효소가 막히면 dTMP 생산은?', 'choices': DIR3, 'answer': 'DECREASED', 'why': 'dUMP → dTMP를 만드는 효소가 억제되었다.'}},
        {'id': 'stall', 'title': 'DNA 합성이 멈춤', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('nucleotide', 4, 'fork', NU),
         'normal': {'text': '(정상) 복제가 끝까지 간다.'}, 'drug': {'text': '[2차 효과] 재료가 떨어지자 복제 효소가 멈춘다(회색). 복제된 길이가 더 늘지 않는다. S기에 있는 세포가 가장 크게 영향을 받는다.'},
         'evidence': ['R.P5 p20', 'R.P5 p21'], 'effect': 'secondary', 'key': 'direction', 'live': [{'key': 'copied', 'label': '복제된 길이(%)'}, {'key': 'stock', 'of': 10, 'label': '재료'}],
         'checkpoint': {'prompt': '약물이 있을 때 암세포의 DNA 합성은? (증가/감소)', 'answers': DOWN, 'hint': '재료가 떨어졌다'},
         'reason': {'prompt': '재료가 떨어지면 DNA 합성은?', 'choices': DIR3, 'answer': 'DECREASED', 'why': 'dTMP 없이는 새 가닥을 잇지 못한다.'}},
        {'id': 'cycling', 'title': '주기를 도는 세포에만', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('nucleotide', 4, 'all', NU),
         'normal': {'text': '같은 무대.'}, 'drug': {'text': 'DNA를 복제하지 않는 세포에는 막을 과정이 없다. 그래서 세포주기를 거치며 활발히 나뉘는 세포에만 유효하고, 쉬는 세포(G0)는 비교적 피해 간다(R.P5 p16·p20). 빨리 나뉘는 정상 세포도 영향을 받는 까닭이다.'},
         'evidence': ['R.P5 p16', 'R.P5 p20'],
         'reason': {'prompt': '이 약이 비교적 잘 듣지 않는 세포는?', 'choices': [{'id': 'g0', 'text': '쉬는 세포(G0)'}, {'id': 's', 'text': 'S기의 세포'}], 'answer': 'g0', 'why': 'DNA를 복제하지 않아 막을 과정이 없다.'}},
        {'id': 'compare', 'title': '비교: 정상 ↔ 약물', 'scale': 'MOLECULE', 'view': st('nucleotide', 4, 'all', NU), 'alternate': True,
         'normal': {'text': '정상: 효소가 재료를 만들고 복제가 끝까지 간다.'}, 'drug': {'text': '약물: 효소가 멈춰 재료가 떨어지고 복제가 멈춘다.'},
         'evidence': ['R.P5 p20'], 'live': [{'key': 'copied', 'label': '복제된 길이(%)'}, {'key': 'stock', 'of': 10, 'label': '재료'}]},
        {'id': 'vs_other', 'title': '비교: 다른 세포독성 항암제', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('nucleotide', 4, 'all', NU), 'contrast': True,
         'normal': {'text': '같은 무대.'},
         'drug': {'text': '알킬화제는 DNA 자체를 건드려 세포주기 단계를 가리지 않는다(비특정). 파클리탁셀 같은 유사분열 억제제는 M기의 세포 분열을 막는다(R.P5 p15·p16). 5-FU는 재료를 끊어 S기의 DNA 합성을 막는다.'},
         'evidence': ['R.P5 p15', 'R.P5 p16']},
        {'id': 'summary', 'title': '정리', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('nucleotide', 4, 'all', NU),
         'normal': {'text': '정상: 티미딜산 합성효소(dUMP → dTMP) → DNA 재료 → S기 DNA 복제 → 세포 분열.'},
         'drug': {'text': '5-FU: 활성형(FdUMP)으로 바뀜 → 티미딜산 합성효소 억제(직접) → dTMP 감소 → DNA 합성 멈춤(2차, 주기를 도는 세포).'}},
    ],
    'limitations': [
        'DNA·효소·재료 모양은 개념 표현이다. 재료 수와 속도는 교육용 표현이다.',
        '5-FU가 RNA에 끼어드는 작용 등은 다루지 않았다.',
        '골수 억압 같은 간호 내용은 FLOW에 없다. QUIZ에 있다.',
    ],
}

DOCS = [DIGOXIN, LOCAL, PPI, SU, FU]
