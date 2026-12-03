# STEP 08 REBUILD — 항균제 기전 FLOW 3개(β-lactam · vancomycin · tetracycline)
# - 한 FLOW에는 한 기전만 넣는다. 간호(알레르기·복용 교육)는 FLOW에 넣지 않고 QUIZ에 둔다.
# - 문장은 직접 쓴 짧은 설명이다. 근거는 자료 별칭 + 쪽만 적는다(원문을 옮기지 않음).
# - 강의자료에 없는 내용은 'supplementary'로 표시한다(D-Ala-D-Ala 등).
# - 배양·실험 절차·내성 유도는 다루지 않는다.

DIR3 = [{'id': 'INCREASED', 'text': '증가'}, {'id': 'DECREASED', 'text': '감소'}, {'id': 'BASELINE', 'text': '변화 없음'}]
DOWN = ['감소', '줄어든다', '줄어듦', '줄어듬', '줄어', '감소한다', 'decrease', 'decreased', '↓']
SUPP_DALA = '강의자료에 없음. 일반 약리학 지식으로 보충한 설명이며 출처 대조가 더 필요하다(SOURCE_REVIEW_NEEDED).'
SUPP_GRAMNEG = '"그람양성균에만 효과"는 강의자료(R.P13 p33)에 있다. 바깥막을 지나지 못한다는 까닭은 강의자료에 없는 보충 설명이다.'

WALL_L = {'gram': 'pos', 'mode': 'lactam'}
WALL_LH = {'gram': 'pos', 'mode': 'lactam', 'hl': 'pbp'}
WALL_V = {'gram': 'pos', 'mode': 'vanco'}
RIB = {}
COCCUS = 'assets/anatomy/micro/cells/mic.gram_positive_coccus.glb'
BACILLUS = 'assets/anatomy/micro/cells/mic.gram_negative_bacillus.glb'


TOP = [0.25, 0.8, 0.9]   # 자라는 구역을 위에서 비스듬히(교차결합이 보이게)


def st(kit, phase, focus, params=None):
    v = {'stage': {'kit': kit, 'phase': phase, 'focus': focus, 'params': dict(params or {})}}
    if kit == 'wall' and focus in ('grow', 'pbp', 'precursor'):
        v['stage']['dir'] = TOP
    return v


# ---------------- 1. β-lactam: PBP 억제 → 교차결합 감소 → 벽 약화 ----------------
LACTAM = {
    'mechanism_id': 'beta_lactam', 'title': 'β-lactam 항생제', 'subtitle': '페니실린 G · PBP 억제 → 교차결합 감소',
    'mechanism_class': 'cell_wall.pbp_inhibition', 'primary_target': 'tgt.pbp',
    'forbid': ['30S', '50S', '리보솜', '전구체', 'D-Ala', '반코마이신', 'tRNA'],
    'quiz_lessons': ['rx.antimicrobial', 'mi.microbes'],
    'scene': None, 'cinema': None, 'physiology': None, 'vars': [],
    'drugs': [
        {'id': 'penicillin_g', 'name': '페니실린 G', 'class': '페니실린(β-lactam)', 'ops': [], 'block': 0.95, 'stage_params': {'drugName': '페니실린 G', 'mode': 'lactam'},
         'note': 'PBP에 붙어 교차결합을 막는다. 자라고 분열하는 세균에 살균 작용(R.P13 p16·p20).', 'evidence': ['R.P13 p16', 'R.P13 p20']},
    ],
    'steps': [
        {'id': 'cell', 'title': '정상 구조: 세균', 'scale': 'CELL', 'view': {'model': COCCUS},
         'normal': {'text': '그람양성 알균의 계열 대표 모형(특정 종이 아님). 세포막 바깥을 세포벽이 감싼다.'}, 'drug': {'text': '아직 약물이 없다. 같은 세균이다.'}, 'evidence': ['R.MI p10']},
        {'id': 'wall', 'title': '세포벽', 'scale': 'MEMBRANE', 'view': st('wall', 0, 'envelope', WALL_L),
         'normal': {'text': '세포벽은 세균의 모양을 정하고 안쪽 삼투압에서 세균을 보호한다. 사람 세포에는 세포벽이 없다.'}, 'drug': {'text': '같은 벽이다.'}, 'evidence': ['R.MI p10', 'R.P13 p17']},
        {'id': 'pg', 'title': '펩티도글리칸', 'scale': 'MOLECULE', 'view': st('wall', 1, 'pg', WALL_L),
         'normal': {'text': '세포벽의 기본 구조는 펩티도글리칸이다. 긴 글리칸 사슬(초록)을 짧은 펩타이드 다리(노랑)가 그물처럼 엮는다. 그람양성균은 이 층이 두껍다.'}, 'drug': {'text': '이미 만들어진 그물은 그대로다.'},
         'evidence': ['R.MI p10', 'R.MI p11'], 'key': 'peptidoglycan',
         'checkpoint': {'prompt': '세포벽 그물의 기본 구조를 이루는 물질은?', 'answers': ['펩티도글리칸', 'peptidoglycan', '펩티도글리칸층', '펩티도글라이칸'], 'hint': '펩티도…'}},
        {'id': 'crosslink', 'title': '정상: 교차결합이 생긴다', 'scale': 'MOLECULE', 'view': st('wall', 2, 'grow', WALL_L),
         'normal': {'text': '세균이 자랄 때 새로 깔린 사슬 사이에 펩타이드 다리가 하나씩 놓인다(교차결합). 숫자가 차례로 늘어난다.'}, 'drug': {'text': '약물을 넣으면 이 숫자가 어떻게 되는지 뒤에서 본다.'},
         'evidence': ['R.P13 p16'], 'key': 'crosslink', 'live': [{'key': 'made', 'of': 'total', 'label': '새 교차결합'}],
         'checkpoint': {'prompt': '사슬과 사슬 사이에 다리를 놓아 그물을 단단하게 하는 반응은?', 'answers': ['교차결합', '가교', '가교결합', '교차연결', 'crosslink', 'crosslinking', 'cross-link', '교차 결합'], 'hint': '사슬을 가로질러 묶는다'}},
        {'id': 'pbp', 'title': 'PBP: 다리를 놓는 효소', 'scale': 'MOLECULE', 'view': st('wall', 2, 'pbp', WALL_LH),
         'normal': {'text': '다리를 놓는 효소(트랜스펩티다아제 등)를 모아 PBP라 부른다. 주황 공이 자라는 구역을 돌며 다리를 하나씩 만든다. 세균이 자랄 때 일한다.'}, 'drug': {'text': '약물이 노리는 것이 바로 이 효소다.'},
         'evidence': ['R.P13 p16', 'R.P13 p17'], 'key': 'pbp',
         'checkpoint': {'prompt': '교차결합을 만드는 효소들을 모아 부르는 이름은? (영문 약자)', 'answers': ['PBP', 'pbp', 'PBPs', '페니실린결합단백질', '페니실린 결합 단백질', 'penicillinbindingprotein'], 'hint': '페니실린이 붙는 단백질'}},
        {'id': 'apply', 'title': '약물 투여', 'scale': 'MOLECULE', 'default': 'drug', 'apply': True, 'view': st('wall', 3, 'drug', WALL_L),
         'normal': {'text': '(정상) PBP가 자유롭게 움직이며 다리를 놓는다.'}, 'drug': {'text': '페니실린 G 분자(보라)가 세포벽 쪽으로 퍼져 PBP에 닿는다.'}, 'evidence': ['R.P13 p16'], 'effect': 'direct'},
        {'id': 'pbp_off', 'title': 'PBP가 묶임', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('wall', 3, 'pbp', WALL_L),
         'normal': {'text': '(정상) PBP가 밝게 일한다.'}, 'drug': {'text': '약물이 PBP에 붙자 효소가 멈춘다(회색). 다리를 놓지 못한다.'}, 'evidence': ['R.P13 p16'], 'effect': 'direct',
         'reason': {'prompt': '약물이 붙은 PBP가 다리를 놓는 활동은?', 'choices': DIR3, 'answer': 'DECREASED', 'why': '효소에 약물이 붙어 일하지 못한다.'}},
        {'id': 'fewer', 'title': '교차결합 감소', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('wall', 4, 'grow', WALL_L),
         'normal': {'text': '(정상) 새 구역의 다리가 차례로 채워진다.'}, 'drug': {'text': '새 구역의 다리가 채워지지 않고 빈자리(빨강)가 남는다. 숫자가 거의 늘지 않는다.'},
         'evidence': ['R.P13 p16'], 'effect': 'direct', 'key': 'direction', 'live': [{'key': 'made', 'of': 'total', 'label': '새 교차결합'}],
         'checkpoint': {'prompt': '약물이 있을 때 새 교차결합의 수는? (증가/감소)', 'answers': DOWN, 'hint': '빈자리가 남는다'},
         'reason': {'prompt': '약물이 있을 때 새로 자라는 벽의 교차결합 수는?', 'choices': DIR3, 'answer': 'DECREASED', 'why': '다리를 놓는 효소가 묶였으므로 새 다리가 생기지 않는다.'}},
        {'id': 'compare', 'title': '비교: 정상 ↔ 약물', 'scale': 'MOLECULE', 'view': st('wall', 4, 'grow', WALL_L), 'alternate': True,
         'normal': {'text': '정상: 같은 구역에서 다리가 차례로 이어진다.'}, 'drug': {'text': '약물: 같은 구역에 빈자리가 남는다. 이미 있던 벽은 그대로이고, 새로 자라는 부분만 약해진다.'},
         'evidence': ['R.P13 p16'], 'live': [{'key': 'made', 'of': 'total', 'label': '새 교차결합'}]},
        {'id': 'weaken', 'title': '벽 약화 → 터질 수 있음', 'scale': 'CELL', 'default': 'drug', 'view': st('wall', 6, 'bulge', WALL_L),
         'normal': {'text': '(정상) 세균이 벽을 넓히며 자란다.'},
         'drug': {'text': '[2차 효과] 자라고 분열하는 감수성 세균에서만: 다리가 빠진 벽은 약해지고, 안쪽 삼투압이 높아 물이 들어와 세균이 터질 수 있다(살균). 자가용해효소도 함께 활성화된다. 자라지 않는 세균에는 효과가 약하다.'},
         'evidence': ['R.P13 p16', 'R.P13 p4', 'R.P13 p20'], 'effect': 'secondary'},
        {'id': 'summary', 'title': '정리', 'scale': 'CELL', 'default': 'drug', 'view': st('wall', 6, 'all', WALL_L),
         'normal': {'text': '정상: PBP → 교차결합 → 단단한 펩티도글리칸 벽 → 세균 성장.'},
         'drug': {'text': '페니실린 G: PBP 결합(직접) → 교차결합 감소 → 자라는 세균의 벽 약화 → 삼투압으로 터질 수 있음(2차).'}},
    ],
    'limitations': [
        '분자·벽 그림은 개념 모형이다. 다리 수·속도는 교육용 표현이다.',
        '세균 모형은 형태·염색 계열 대표(PROCEDURAL_CONCEPTUAL)다. 특정 종이 아니다.',
        '그람음성균의 바깥막 통과(아목시실린 비교)는 이번 FLOW에서 뺐다. 나중에 갈래로 만든다.',
        '내성(β-락탐분해효소)과 페니실린 과민반응은 이 FLOW에 없다. 내성은 QUIZ, 과민반응은 다음 단계의 별도 FLOW로 계획했다.',
    ],
}

# ---------------- 2. vancomycin: 전구체 결합 → 벽 합성 차단(PBP 억제 아님) ----------------
VANCO = {
    'mechanism_id': 'vancomycin', 'title': '반코마이신', 'subtitle': '세포벽 전구체 결합 · PBP를 막지 않는다',
    'mechanism_class': 'cell_wall.precursor_binding', 'primary_target': 'tgt.wall_precursor',
    'forbid': ['30S', '50S', '리보솜', 'tRNA', '페니실린 G'],
    'forbid_claims': ['PBP에 붙', 'PBP에 결합', 'PBP를 억제', 'PBP가 묶', 'PBP 억제'],
    'compare_with': 'beta_lactam',
    'quiz_lessons': ['rx.antimicrobial'],
    'scene': None, 'cinema': None, 'physiology': None, 'vars': [],
    'drugs': [
        {'id': 'vancomycin', 'name': '반코마이신', 'class': '글리코펩타이드', 'ops': [], 'block': 0.95, 'stage_params': {'drugName': '반코마이신', 'mode': 'vanco'},
         'note': '세포벽 합성 전구체에 결합해 합성을 막는다. PBP와는 상호작용하지 않는다. 그람양성균에만 효과(R.P13 p33).', 'evidence': ['R.P13 p33']},
    ],
    'steps': [
        {'id': 'wall', 'title': '정상: 세포벽 그물', 'scale': 'MOLECULE', 'view': st('wall', 1, 'pg', WALL_V),
         'normal': {'text': '그람양성균의 두꺼운 펩티도글리칸 벽. 세균이 자라려면 이 그물을 계속 넓혀야 한다.'}, 'drug': {'text': '아직 약물이 없다.'}, 'evidence': ['R.MI p10', 'R.MI p11']},
        {'id': 'synth', 'title': '정상: 벽 재료가 올라온다', 'scale': 'MOLECULE', 'view': st('wall', 2, 'precursor', WALL_V),
         'normal': {'text': '세포 안에서 만든 벽 재료 한 단위(전구체)가 막을 지나 자라는 구역으로 옮겨지고, 효소(PBP)가 이를 그물에 이어 붙인다.'}, 'drug': {'text': '약물이 노리는 것은 효소가 아니라 이 재료다.'},
         'evidence': ['R.P13 p33', 'R.P13 p16'], 'key': 'precursor', 'live': [{'key': 'made', 'of': 'total', 'label': '새 교차결합'}],
         'checkpoint': {'prompt': '세포 안에서 만들어져 벽에 이어 붙는 재료 단위를 무엇이라 하나?', 'answers': ['전구체', '세포벽전구체', '세포벽 전구체', 'precursor', '전구물질'], 'hint': '앞서(전) 갖춘 몸(구체)'}},
        {'id': 'terminus', 'title': '재료의 끝부분', 'scale': 'MOLECULE', 'view': st('wall', 3, 'precursor', WALL_V),
         'normal': {'text': '재료의 펩타이드 끝(하늘색 두 알)은 D-Ala-D-Ala로 끝난다. 이 끝이 이어 붙는 자리다.'}, 'drug': {'text': '반코마이신은 바로 이 끝에 붙는다.'},
         'supplementary': SUPP_DALA},
        {'id': 'apply', 'title': '약물 투여: 재료 끝에 붙음', 'scale': 'MOLECULE', 'default': 'drug', 'apply': True, 'view': st('wall', 4, 'precursor', WALL_V),
         'normal': {'text': '(정상) 재료가 막에서 자라는 구역으로 올라간다.'}, 'drug': {'text': '반코마이신 분자(보라)가 재료의 끝에 붙는다. 붙은 재료는 막 위에 머문다.'},
         'evidence': ['R.P13 p33'], 'effect': 'direct',
         'reason': {'prompt': '반코마이신이 붙는 곳은?', 'choices': [{'id': 'precursor', 'text': '벽 재료(전구체)'}, {'id': 'pbp', 'text': 'PBP(효소)'}, {'id': 'r30s', 'text': '리보솜 30S'}], 'answer': 'precursor', 'why': '재료의 끝에 붙어 효소가 재료를 쓰지 못하게 한다. 효소 자체에는 붙지 않는다.'}},
        {'id': 'blocked', 'title': '벽 합성 차단', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('wall', 5, 'grow', WALL_V),
         'normal': {'text': '(정상) 재료가 올라와 다리가 차례로 생긴다.'}, 'drug': {'text': 'PBP는 여전히 주황색으로 움직인다(묶이지 않음). 그러나 이어 붙일 재료가 오지 않아 새 다리가 생기지 않는다.'},
         'evidence': ['R.P13 p33'], 'effect': 'direct', 'key': 'direction', 'contrast': True, 'live': [{'key': 'made', 'of': 'total', 'label': '새 교차결합'}],
         'checkpoint': {'prompt': '반코마이신이 있을 때 새 세포벽 합성은? (증가/감소)', 'answers': DOWN, 'hint': '재료가 오지 않는다'},
         'reason': {'prompt': '반코마이신이 있을 때 새 세포벽 합성은?', 'choices': DIR3, 'answer': 'DECREASED', 'why': '재료가 묶여 이어 붙일 것이 없다.'}},
        {'id': 'vs_lactam', 'title': '비교: β-lactam과 무엇이 다른가', 'scale': 'MOLECULE', 'view': st('wall', 5, 'grow', WALL_V), 'alternate': True, 'contrast': True,
         'normal': {'text': '정상: 재료가 올라오고 효소가 이어 붙인다.'},
         'drug': {'text': 'β-lactam은 효소(PBP)를 묶고, 반코마이신은 재료(전구체)를 묶는다. 결과(새 벽 합성 감소)는 비슷하지만 막는 자리가 다르다. β-lactam FLOW에서 PBP가 회색이 되는 장면과 비교해 보자.'},
         'evidence': ['R.P13 p33', 'R.P13 p16'], 'live': [{'key': 'made', 'of': 'total', 'label': '새 교차결합'}]},
        {'id': 'lysis', 'title': '결과: 용해·사멸', 'scale': 'CELL', 'default': 'drug', 'view': st('wall', 6, 'bulge', WALL_V),
         'normal': {'text': '(정상) 세균이 벽을 넓히며 자란다.'}, 'drug': {'text': '[2차 효과] 벽 합성이 막혀 세균이 용해되어 죽는다(개념 표현).'}, 'evidence': ['R.P13 p33'], 'effect': 'secondary'},
        {'id': 'gram', 'title': '그람양성균에만', 'scale': 'MEMBRANE', 'default': 'drug', 'view': st('wall', 2, 'envelope', {'gram': 'neg', 'mode': 'vanco'}),
         'normal': {'text': '그람음성균은 얇은 벽 바깥에 바깥막이 하나 더 있다.'}, 'drug': {'text': '반코마이신은 그람양성균에만 효과가 있다. 큰 분자라 그람음성균의 바깥막을 지나지 못한다고 설명한다(보충).'},
         'evidence': ['R.P13 p33', 'R.MI p11'], 'supplementary': SUPP_GRAMNEG},
        {'id': 'summary', 'title': '정리', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('wall', 6, 'all', WALL_V),
         'normal': {'text': '정상: 전구체가 올라옴 → PBP가 이어 붙임 → 벽이 넓어짐.'},
         'drug': {'text': '반코마이신: 전구체 끝에 결합(직접) → 이어 붙일 재료 없음 → 새 벽 합성 감소 → 용해(2차). PBP는 묶지 않는다.'}},
    ],
    'limitations': [
        'D-Ala-D-Ala 끝부분은 강의자료에 없는 보충 설명이다(SOURCE_REVIEW_NEEDED).',
        '재료가 막을 건너는 과정과 효소 단계는 크게 줄였다. 개념 모형이다.',
        '내성(VRE 등)은 다루지 않는다. 투여·감시 같은 간호 내용은 QUIZ에 있다.',
    ],
}

# ---------------- 3. tetracycline: 30S 결합 → tRNA 결합 차단 → 단백질 합성 감소(정균) ----------------
TETRA = {
    'mechanism_id': 'tetracycline', 'title': '테트라사이클린', 'subtitle': '30S 결합 · tRNA가 붙지 못함 · 정균',
    'mechanism_class': 'ribosome.30s_trna_block', 'primary_target': 'tgt.ribosome_30s',
    'forbid': ['PBP', '펩티도글리칸', '세포벽', '전구체', 'D-Ala'],
    'forbid_claims': ['50S에 붙', '50S에 결합', '잘못 읽', '살균 작용을 한다'],
    'quiz_lessons': ['rx.antimicrobial'],
    'scene': None, 'cinema': None, 'physiology': None, 'vars': [],
    'drugs': [
        {'id': 'tetracycline', 'name': '테트라사이클린', 'class': '테트라사이클린계', 'ops': [], 'block': 0.95, 'stage_params': {'drugName': '테트라사이클린'},
         'note': '에너지가 드는 운반계로 세균 안에 들어가 30S에 결합, tRNA가 mRNA-리보솜 복합체에 붙지 못하게 한다. 정균(R.P13 p36).', 'evidence': ['R.P13 p36']},
    ],
    'steps': [
        {'id': 'cell', 'title': '정상 구조: 세균', 'scale': 'CELL', 'view': {'model': BACILLUS},
         'normal': {'text': '막대균의 계열 대표 모형(특정 종이 아님). 세포질에는 단백질을 만드는 리보솜이 많다.'}, 'drug': {'text': '아직 약물이 없다.'}, 'evidence': ['R.MI p12']},
        {'id': 'ribosome', 'title': '세균 리보솜 70S', 'scale': 'MOLECULE', 'view': st('ribosome', 0, 'ribosome', RIB),
         'normal': {'text': '세균 리보솜은 70S로, 작은 소단위 30S(주황)와 큰 소단위 50S(파랑)로 이루어진다. 사람 리보솜은 80S(40S+60S)라 다르다.'}, 'drug': {'text': '이 차이가 약물이 세균을 고르는 근거 가운데 하나다.'},
         'evidence': ['R.MI p12', 'R.P13 p36'], 'key': '30s',
         'checkpoint': {'prompt': '세균 리보솜의 작은 소단위는? (숫자+S)', 'answers': ['30S', '30s', '30 S', '30에스', '30S소단위', '30S 소단위'], 'hint': '70 = ? + 50'}},
        {'id': 'mrna', 'title': 'mRNA', 'scale': 'MOLECULE', 'view': st('ribosome', 1, 'mrna', RIB),
         'normal': {'text': 'mRNA(색 구슬 줄)가 30S 위를 지난다. 구슬 세 개마다 아미노산 하나의 정보다.'}, 'drug': {'text': '아직 약물이 없다.'}},
        {'id': 'trna', 'title': 'tRNA가 아미노산을 싣고 온다', 'scale': 'MOLECULE', 'view': st('ribosome', 2, 'trna', RIB),
         'normal': {'text': '아미노산(주황 공)을 실은 tRNA가 리보솜의 들어오는 자리(A 자리)로 들어와 mRNA에 맞춰 자리 잡는다.'}, 'drug': {'text': '약물이 막는 것이 바로 이 들어오기다.'},
         'evidence': ['R.P13 p36'], 'key': 'trna',
         'checkpoint': {'prompt': '아미노산을 리보솜으로 실어 오는 RNA는?', 'answers': ['tRNA', 'trna', '운반RNA', '운반 RNA', '전달RNA', 'transferrna', 't-rna'], 'hint': '영문 소문자 한 글자 + RNA'}},
        {'id': 'translate', 'title': '정상: 단백질 사슬이 길어진다', 'scale': 'MOLECULE', 'view': st('ribosome', 3, 'pep', RIB),
         'normal': {'text': 'tRNA가 들어올 때마다 아미노산이 하나씩 이어져 단백질 사슬이 길어진다. 숫자가 늘어난다.'}, 'drug': {'text': '약물을 넣으면 이 숫자가 어떻게 되는지 뒤에서 본다.'},
         'evidence': ['R.P13 p36'], 'live': [{'key': 'length', 'label': '사슬 길이(아미노산 수)'}]},
        {'id': 'apply', 'title': '약물 투여: 30S에 붙음', 'scale': 'MOLECULE', 'default': 'drug', 'apply': True, 'view': st('ribosome', 4, 'drug', RIB),
         'normal': {'text': '(정상) 30S의 A 자리가 비어 tRNA를 받는다.'}, 'drug': {'text': '테트라사이클린(보라)은 에너지가 드는 운반계로 세균 안에 들어온다(사람 세포에는 이 운반계가 없다). 그리고 30S에 붙는다.'},
         'evidence': ['R.P13 p36'], 'effect': 'direct'},
        {'id': 'block', 'title': 'tRNA가 붙지 못함', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('ribosome', 5, 'trna', RIB),
         'normal': {'text': '(정상) tRNA가 A 자리에 들어와 자리 잡는다.'}, 'drug': {'text': '약물이 붙은 30S에는 tRNA가 가까이 왔다가 붙지 못하고 튕겨 나간다. 새 아미노산이 사슬에 더해지지 않는다.'},
         'evidence': ['R.P13 p36'], 'effect': 'direct',
         'reason': {'prompt': '테트라사이클린이 막는 단계는?', 'choices': [{'id': 'trna', 'text': 'tRNA가 리보솜(A 자리)에 붙기'}, {'id': 'mrna', 'text': 'mRNA가 리보솜에 붙기'}, {'id': 'wall', 'text': '세포벽 다리 놓기'}], 'answer': 'trna', 'why': '30S에 붙어 아미노산을 실은 tRNA가 mRNA-리보솜 복합체에 붙지 못하게 한다.'}},
        {'id': 'less', 'title': '단백질 합성 감소', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('ribosome', 6, 'pep', RIB),
         'normal': {'text': '(정상) 사슬이 계속 길어진다.'}, 'drug': {'text': '사슬 길이 숫자가 멈춘다. 세균이 단백질을 만들지 못한다.'},
         'evidence': ['R.P13 p36'], 'effect': 'direct', 'key': 'direction', 'live': [{'key': 'length', 'label': '사슬 길이(아미노산 수)'}],
         'checkpoint': {'prompt': '약물이 있을 때 세균의 단백질 합성은? (증가/감소)', 'answers': DOWN, 'hint': '숫자가 멈췄다'},
         'reason': {'prompt': '약물이 있을 때 세균의 단백질 합성은?', 'choices': DIR3, 'answer': 'DECREASED', 'why': '새 아미노산을 실은 tRNA가 붙지 못해 사슬이 길어지지 않는다.'}},
        {'id': 'static', 'title': '결과: 정균', 'scale': 'CELL', 'default': 'drug', 'view': {'model': BACILLUS},
         'normal': {'text': '(정상) 세균이 단백질을 만들며 늘어난다.'}, 'drug': {'text': '[2차 효과] 세균이 늘어나지 못하게 멈춘다(정균). 벽을 터뜨려 직접 죽이는 것과 다르다.'},
         'evidence': ['R.P13 p36'], 'effect': 'secondary',
         'reason': {'prompt': '이 약물의 결과는?', 'choices': [{'id': 'static', 'text': '정균(증식 억제)'}, {'id': 'cidal', 'text': '살균(직접 죽임)'}], 'answer': 'static', 'why': '단백질 합성을 멈춰 증식을 막는다. 강의자료는 정균제로 분류한다.'}},
        {'id': 'vs_ag', 'title': '비교: 같은 30S, 다른 결과', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('ribosome', 6, 'ribosome', RIB), 'contrast': True,
         'normal': {'text': '같은 리보솜.'},
         'drug': {'text': '아미노글리코사이드도 30S에 붙지만 번역을 일찍 끝내거나 mRNA를 잘못 읽게 해 살균 작용을 한다(R.P13 p46). 테트라사이클린은 tRNA가 붙는 것을 막아 정균이다. 50S에 붙는 마크로라이드(R.P13 p41)와는 붙는 소단위가 다르다.'},
         'evidence': ['R.P13 p36', 'R.P13 p46', 'R.P13 p41']},
        {'id': 'summary', 'title': '정리', 'scale': 'MOLECULE', 'default': 'drug', 'view': st('ribosome', 6, 'all', RIB),
         'normal': {'text': '정상: mRNA + 30S·50S → tRNA가 아미노산을 싣고 들어옴 → 단백질 사슬이 길어짐.'},
         'drug': {'text': '테트라사이클린: 세균 안으로 운반 → 30S 결합(직접) → tRNA 결합 차단 → 단백질 합성 감소 → 증식 억제(정균, 2차).'}},
    ],
    'limitations': [
        '리보솜·tRNA 모양은 개념 표현이다(실제 구조 아님). 아미노산 하나 = 구슬 하나로 줄였다.',
        '아미노글리코사이드·마크로라이드는 글로만 비교했다. 각자 따로 FLOW를 만든다.',
        '복용 교육(유제품 등)은 FLOW에 없다. QUIZ "간호 판단" 묶음에 있다.',
    ],
}

DOCS = [LACTAM, VANCO, TETRA]
