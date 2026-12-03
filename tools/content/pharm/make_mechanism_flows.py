# STEP 08-R 기전 탐험(FLOW) 대표 콘텐츠 생성기 (개발 도구, 수업 범위 밖: json 사용)
# - 결과: content/mechanisms/<id>.json, content/mechanisms/index.json
# - 문장은 직접 쓴 짧은 설명이다. 강의 원문을 옮기지 않는다. 근거는 자료 별칭 + 쪽만 적는다.
# - 생리 변화와 추론 문제의 정답은 생리 엔진(py/mechanism.py)으로 계산해 넣는다.
# - 실행: python tools/content/pharm/make_mechanism_flows.py
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'py'))
import mechanism  # noqa: E402

MODEL = 'content/physiology/cardiovascular-model.json'
SCENE = {'url': 'content/anatomy/regulation/scene-bp.json', 'animations': 'content/animations/physiology-body.json'}
BIND = ['b.hr_beat_lv', 'b.hr_beat_rv', 'b.svr_vessel', 'b.sig_symh', 'b.sig_symv', 'b.sig_symk', 'b.sig_vag', 'b.sig_renin', 'b.sig_ang1', 'b.sig_ang2v', 'b.sig_ang2a', 'b.sig_aldo', 'b.px_renin', 'b.px_ang2', 'b.px_aldo']
UNVERIFIED = '강의자료 미확인(받은 강의자료에 이 단계 설명이 없음)'


def ca(var, level, mechs):
    return {'op': 'causal_apply', 'changes': [{'var': var, 'level': level}], 'mechanisms': mechs}


def sig(signal_id):
    return {'op': 'signal_emit', 'signal_id': signal_id}


DIR3 = [{'id': 'INCREASED', 'text': '증가'}, {'id': 'DECREASED', 'text': '감소'}, {'id': 'BASELINE', 'text': '변화 없음'}]


def cinema(start_ids, place, summary):
    return {'kind': 'body', 'system': [], 'start': 'heart', 'stage_heart': False, 'start_ids': start_ids, 'start_place': place,
            'summary_ids': summary, 'start_shot': {'ids': start_ids, 'preset': 'organ', 'place': place, 'pad': 1.2, 'dir': 'front'}, 'nodes': {}, 'asks': {}}


# ---------------- A. β 차단제 ----------------
BETA = {
    'mechanism_id': 'beta_blocker', 'title': 'β 차단제', 'subtitle': '메토프롤롤 · β1 수용체 차단',
    'quiz_lessons': ['rx.autonomic', 'rx.antihypertensive'],
    'scene': SCENE, 'cinema': cinema(['cv.heart'], '가슴', ['cv.heart', 'ana.sympathetic_trunk', 'reg.left_kidney']),
    'physiology': {'model': MODEL, 'scenario': 'sc.baseline', 'visual_bindings': BIND},
    'vars': ['heart_rate', 'contractility', 'stroke_volume', 'cardiac_output', 'mean_arterial_pressure', 'renin_activity', 'angiotensin_ii'],
    'drugs': [
        {'id': 'metoprolol', 'name': '메토프롤롤', 'class': 'β1 선택 차단(2세대)', 'ops': [ca('beta1_heart', -1, ['ans', 'core'])], 'block': 0.9,
         'note': '보통 용량에서 β1을 고르게 막고 β2 영향은 작다(R.P7 p48·p50).', 'evidence': ['R.P7 p48', 'R.P7 p50']},
        {'id': 'propranolol', 'name': '프로프라놀롤', 'class': 'β1·β2 비선택 차단(1세대)', 'ops': [ca('beta1_heart', -1, ['ans', 'core']), ca('beta2_vessel', -1, ['ans_beta2', 'core'])], 'block': 0.9,
         'note': 'β2도 막는다. β2는 기관지를 넓히는 수용체이므로(R.P7 p16) 기관지 쪽 영향이 메토프롤롤과 다르다. 이 생리 모델에는 기관지 변수가 없어 화면 값은 심장 쪽만 비교한다.', 'evidence': ['R.P7 p16', 'R.P7 p48']},
    ],
    'steps': [
        {'id': 'body', 'title': '전신에서 시작', 'scale': 'BODY', 'view': {'intro': True},
         'normal': {'text': '혈압은 심장이 내보내는 피의 양과 혈관 저항으로 정해진다. 먼저 심장을 찾아간다.'},
         'drug': {'text': '약물이 들어간 몸이다. 무엇이 달라지는지 심장부터 본다.'}},
        {'id': 'heart', 'title': '심장 박동', 'scale': 'ORGAN', 'view': {'shot': {'ids': ['cv.heart'], 'with': ['cv.aorta'], 'preset': 'organ', 'place': '심장', 'pad': 1.3, 'dir': 'front'}},
         'normal': {'text': '평소 박동 속도. 교감신경 자극이 박동 속도와 수축력을 받쳐 준다.'},
         'drug': {'text': '같은 심장이 더 느리게 뛴다(모형 박동 속도 낮춤).'}, 'vars': ['heart_rate', 'contractility'], 'evidence': ['R.P7 p16']},
        {'id': 'symp', 'title': '교감신경 신호', 'scale': 'ORGAN', 'view': {'shot': {'ids': ['ana.sympathetic_trunk', 'cv.heart'], 'preset': 'organ', 'place': '교감신경줄기 → 심장', 'pad': 1.2, 'dir': 'left'}},
         'ops': {'normal': [sig('sig.symp_heart')], 'drug': [sig('sig.symp_heart')]},
         'normal': {'text': '교감신경 끝에서 노르에피네프린(NE)이 나와 심장으로 간다.'},
         'drug': {'text': '신호는 똑같이 온다. 약물은 신경이 아니라 심장의 수용체에서 작용한다.'}, 'evidence': ['R.P7 p18']},
        {'id': 'cell', 'title': '심근세포', 'scale': 'CELL', 'view': {'model': 'assets/anatomy/micro/cells/cell.cardiomyocyte.glb'},
         'normal': {'text': '심장 벽을 이루는 심근세포. 이 세포의 막에 수용체가 박혀 있다.'},
         'drug': {'text': '세포 모양은 같다. 차이는 세포막의 수용체에서 생긴다.'}},
        {'id': 'membrane', 'title': '세포막과 β1 수용체', 'scale': 'MEMBRANE', 'view': {'stage': {'kit': 'gpcr', 'phase': 1, 'focus': 'receptor'}},
         'normal': {'text': '세포막을 일곱 번 지나는 β1 수용체(개념 모형). 바깥쪽에 전달물질이 붙는 자리가 있다.'},
         'drug': {'text': '같은 수용체. 약물이 붙을 자리도 바로 여기다.'}, 'evidence': ['R.P7 p16'],
         'checkpoint': {'prompt': '심장 박동 속도를 높이는 아드레날린 수용체는?', 'answers': ['β1', '베타1', 'β1수용체', '베타1수용체', 'b1', 'beta1'], 'hint': '그리스 문자 + 숫자'}},
        {'id': 'bind', 'title': 'NE 결합', 'scale': 'RECEPTOR', 'view': {'stage': {'kit': 'gpcr', 'phase': 2, 'focus': 'receptor'}},
         'normal': {'text': 'NE가 결합 자리에 들어가면 수용체가 켜진다.'},
         'drug': {'text': '메토프롤롤이 자리를 차지하고 있어 NE가 붙지 못하고 떠난다(경쟁적 차단).'}, 'evidence': ['R.P7 p48'],
         'checkpoint': {'prompt': '교감신경 끝에서 나와 β1 수용체에 붙는 전달물질은?', 'answers': ['노르에피네프린', 'NE', '노르에피', 'norepinephrine', '노르아드레날린'], 'hint': '노르…'}},
        {'id': 'gs', 'title': 'G단백질(Gs)', 'scale': 'MOLECULE', 'view': {'stage': {'kit': 'gpcr', 'phase': 3, 'focus': 'gprotein'}},
         'normal': {'text': '켜진 수용체가 세포 안쪽의 Gs 단백질을 움직인다. α 부분이 떨어져 효소 쪽으로 간다.'},
         'drug': {'text': '수용체가 꺼져 있어 Gs가 거의 움직이지 않는다.'}, 'unverified': UNVERIFIED},
        {'id': 'camp', 'title': 'AC → cAMP', 'scale': 'MOLECULE', 'view': {'stage': {'kit': 'gpcr', 'phase': 4, 'focus': 'ac'}},
         'normal': {'text': '아데닐산 고리화효소(AC)가 cAMP를 만든다. cAMP는 신호를 세포 안으로 전하는 2차 전령이다.'},
         'drug': {'text': 'AC가 덜 켜져 cAMP 알갱이가 훨씬 적게 나온다.'}, 'unverified': UNVERIFIED,
         'checkpoint': {'prompt': 'AC가 만드는 2차 전령은?', 'answers': ['cAMP', '캠프', '고리형AMP', '고리AMP', 'cyclicAMP'], 'hint': 'c로 시작하는 네 글자'}},
        {'id': 'pka', 'title': 'PKA와 Ca²⁺', 'scale': 'MOLECULE', 'view': {'stage': {'kit': 'gpcr', 'phase': 6, 'focus': 'channel'}},
         'normal': {'text': 'cAMP가 PKA를 켜고, Ca²⁺ 통로로 칼슘이 더 들어와 수축이 세진다.'},
         'drug': {'text': 'PKA가 약하게 켜지고 Ca²⁺ 유입이 줄어든다.'}, 'unverified': UNVERIFIED},
        {'id': 'apply', 'title': '약물 투여: β1 차단', 'scale': 'RECEPTOR', 'default': 'drug', 'apply': True, 'view': {'stage': {'kit': 'gpcr', 'phase': 7, 'focus': 'receptor'}},
         'normal': {'text': '(정상) NE가 β1에 붙어 신호가 이어진다.'},
         'drug': {'text': '메토프롤롤이 β1 결합 자리를 막는다. NE가 있어도 수용체가 켜지지 않는다.'}, 'evidence': ['R.P7 p48', 'R.P7 p50'],
         'reason': {'prompt': 'β1 수용체가 막히면 세포 안 cAMP 생성은?', 'choices': DIR3, 'answer': 'DECREASED', 'why': '수용체 → Gs → AC 사슬의 첫 고리가 끊기므로 AC가 덜 켜진다.'}},
        {'id': 'contract', 'title': '세포의 반응', 'scale': 'CELL', 'default': 'drug', 'view': {'stage': {'kit': 'gpcr', 'phase': 7, 'focus': 'effect'}},
         'normal': {'text': '(정상) Ca²⁺가 충분해 수축 단위가 크게, 빠르게 움직인다.'},
         'drug': {'text': '수축 단위의 움직임이 작고 느려진다.'}, 'unverified': UNVERIFIED},
        {'id': 'hr', 'title': '심장: 박동 수·수축력', 'scale': 'ORGAN', 'default': 'drug', 'view': {'shot': {'ids': ['cv.heart'], 'with': ['cv.aorta'], 'preset': 'organ', 'place': '심장', 'pad': 1.3, 'dir': 'front'}},
         'normal': {'text': '(정상) 박동 수와 수축력이 기준값.'},
         'drug': {'text': '박동이 느려지고 수축력이 약해진다. 서맥은 이 약의 대표적인 유해효과이기도 하다.'}, 'vars': ['heart_rate', 'contractility'], 'evidence': ['R.P7 p16', 'R.P7 p50'],
         'reason': {'prompt': '메토프롤롤을 준 뒤 심박수는?', 'var': 'heart_rate', 'choices': DIR3, 'why': '심장의 β1 자극이 빠지므로 박동 속도가 내려간다.'}},
        {'id': 'co', 'title': '심박출량과 혈압', 'scale': 'ORGAN', 'default': 'drug', 'view': {'shot': {'ids': ['cv.heart', 'cv.aorta'], 'preset': 'vascular', 'place': '심장·대동맥', 'pad': 1.1, 'dir': 'front'}},
         'normal': {'text': '(정상) 심박출량 = 심박수 × 일회박출량.'},
         'drug': {'text': '심박수와 수축력이 줄어 심박출량이 줄고, 혈압이 내려간다.'}, 'vars': ['stroke_volume', 'cardiac_output', 'mean_arterial_pressure'], 'evidence': ['R.P9 p13', 'R.P7 p50'],
         'checkpoint': {'prompt': '심박출량 = 심박수 × ( ? )', 'answers': ['일회박출량', '1회박출량', '박출량', 'SV', 'strokevolume'], 'hint': '한 번 수축에 나가는 양'},
         'reason': {'prompt': '그 결과 평균 동맥압은?', 'var': 'mean_arterial_pressure', 'choices': DIR3, 'why': '심박출량이 줄면(혈관 저항이 그대로일 때) 압력이 내려간다.'}},
        {'id': 'renin', 'title': '갈래: 콩팥의 레닌', 'scale': 'ORGAN', 'default': 'drug', 'branch': True,
         'view': {'shot': {'ids': ['reg.left_kidney', 'reg.right_kidney'], 'with': ['reg.left_adrenal_gland'], 'preset': 'organ', 'place': '콩팥', 'pad': 1.3, 'dir': 'back'}},
         'ops': {'normal': [sig('sig.symp_kidney')], 'drug': [sig('sig.symp_kidney'), ca('beta1_jg', -1, ['ans_renal', 'raas', 'core'])]},
         'normal': {'text': '(정상) 콩팥의 β1 수용체 자극이 레닌 분비를 돕는다.'},
         'drug': {'text': '콩팥 β1도 막혀 레닌 → 안지오텐신 II가 줄어든다. 생리 모델은 이 갈래를 더하면 일회박출량 방향을 "혼합"으로 낸다(모델 결과 그대로 표시).'},
         'vars': ['renin_activity', 'angiotensin_ii', 'mean_arterial_pressure'], 'evidence': ['R.P7 p16']},
        {'id': 'outro', 'title': '정리: 전신으로', 'scale': 'BODY', 'default': 'drug', 'view': {'shot': {'ids': ['cv.heart', 'reg.left_kidney', 'reg.right_kidney'], 'preset': 'vascular', 'place': '전신', 'pad': 1.4, 'dir': 'front'}},
         'normal': {'text': '정상: 교감신경 → NE → β1 → Gs → AC → cAMP → PKA → 박동·수축 유지.'},
         'drug': {'text': '약물: β1 차단 → 사슬이 첫 고리에서 끊김 → 박동 수·수축력 ↓ → 심박출량 ↓ → 혈압 ↓ (+ 레닌 ↓).'}},
    ],
    'limitations': ['분자 단계(Gs·AC·cAMP·PKA·Ca²⁺ 통로)는 받은 강의자료에서 확인하지 못했다(미확인 표시).', '수용체·효소·이온은 절차 생성 개념 모형이며 실제 분자 구조가 아니다.', '생리 값은 방향(증가·감소)만 보이는 교육용 단순화 모델이다. 실제 용량·환자 반응을 예측하지 않는다.'],
}

# ---------------- B. 아트로핀 ----------------
ATRO = {
    'mechanism_id': 'atropine', 'title': '무스카린 차단제', 'subtitle': '아트로핀 · 무스카린 수용체 경쟁적 차단',
    'quiz_lessons': ['rx.autonomic'],
    'scene': SCENE, 'cinema': cinema(['cv.heart'], '가슴', ['cv.heart', 'ana.vagus_nerve']),
    'physiology': {'model': MODEL, 'scenario': 'sc.baseline', 'visual_bindings': BIND},
    'vars': ['heart_rate', 'cardiac_output', 'mean_arterial_pressure'],
    'drugs': [{'id': 'atropine', 'name': '아트로핀', 'class': '무스카린 길항제', 'ops': [ca('m2_heart', -1, ['ans', 'core'])], 'block': 0.9,
               'note': '아세틸콜린과 경쟁해 무스카린 수용체를 막는다(R.P7 p23).', 'evidence': ['R.P7 p23']}],
    'steps': [
        {'id': 'body', 'title': '전신에서 시작', 'scale': 'BODY', 'view': {'intro': True},
         'normal': {'text': '부교감신경은 쉬는 상태의 장기(심장·눈·분비샘·장·방광)를 조절한다.'}, 'drug': {'text': '아트로핀이 들어간 몸. 부교감 신호가 닿는 곳마다 반응이 바뀐다.'}},
        {'id': 'vagus', 'title': '미주신경 → 심장', 'scale': 'ORGAN', 'view': {'shot': {'ids': ['ana.vagus_nerve', 'cv.heart'], 'preset': 'organ', 'place': '미주신경 → 심장', 'pad': 1.2, 'dir': 'left'}},
         'ops': {'normal': [sig('sig.vagal_heart')], 'drug': [sig('sig.vagal_heart')]},
         'normal': {'text': '미주신경(부교감) 끝에서 아세틸콜린(ACh)이 나와 심장 박동을 늦춘다.'},
         'drug': {'text': '신호는 그대로 온다. 약물은 심장 쪽 수용체를 막는다.'}, 'evidence': ['R.P7 p17']},
        {'id': 'membrane', 'title': '무스카린 수용체', 'scale': 'MEMBRANE',
         'view': {'stage': {'kit': 'gpcr', 'phase': 2, 'focus': 'receptor', 'params': {'receptor': 'M2 무스카린 수용체', 'ligand': '아세틸콜린(ACh)', 'ligandColor': '#5aa572', 'receptorColor': '#6c8fd0', 'drugName': '아트로핀', 'effector': 'gi', 'g': 'Gi', 'effectLabel': '굴심방결절 박동 속도'}}},
         'normal': {'text': 'ACh가 무스카린 수용체에 붙는다(심장에는 M2, 개념 모형).'},
         'drug': {'text': '아트로핀이 결합 자리를 먼저 차지해 ACh가 붙지 못한다.'}, 'evidence': ['R.P7 p20', 'R.P7 p23'],
         'checkpoint': {'prompt': '부교감신경 끝에서 나와 무스카린 수용체에 붙는 전달물질은?', 'answers': ['아세틸콜린', 'ACh', 'acetylcholine'], 'hint': '아세틸…'}},
        {'id': 'gi', 'title': 'Gi → cAMP 감소', 'scale': 'MOLECULE',
         'view': {'stage': {'kit': 'gpcr', 'phase': 7, 'focus': 'ac', 'params': {'receptor': 'M2 무스카린 수용체', 'ligand': '아세틸콜린(ACh)', 'ligandColor': '#5aa572', 'receptorColor': '#6c8fd0', 'drugName': '아트로핀', 'effector': 'gi', 'g': 'Gi', 'effectLabel': '굴심방결절 박동 속도'}}},
         'normal': {'text': 'M2가 켜지면 Gi가 AC를 눌러 cAMP가 줄고 박동이 느려진다.'},
         'drug': {'text': '수용체가 막혀 Gi의 억제가 빠진다. cAMP가 다시 늘고 박동이 빨라진다.'}, 'unverified': UNVERIFIED},
        {'id': 'apply', 'title': '약물 투여: 무스카린 차단', 'scale': 'RECEPTOR', 'default': 'drug', 'apply': True,
         'view': {'stage': {'kit': 'gpcr', 'phase': 2, 'focus': 'receptor', 'params': {'receptor': 'M2 무스카린 수용체', 'ligand': '아세틸콜린(ACh)', 'ligandColor': '#5aa572', 'receptorColor': '#6c8fd0', 'drugName': '아트로핀', 'effector': 'gi', 'g': 'Gi', 'effectLabel': '굴심방결절 박동 속도'}}},
         'normal': {'text': '(정상) ACh가 수용체를 켠다.'}, 'drug': {'text': '아트로핀: ACh와 경쟁해 수용체를 막는다. 수용체를 켜지는 않는다.'}, 'evidence': ['R.P7 p23'],
         'reason': {'prompt': '심장의 부교감 브레이크가 빠지면 심박수는?', 'var': 'heart_rate', 'choices': DIR3, 'why': '박동을 늦추던 ACh 작용이 막히므로 박동이 빨라진다.'}},
        {'id': 'heart', 'title': '심장: 박동 수 증가', 'scale': 'ORGAN', 'default': 'drug', 'view': {'shot': {'ids': ['cv.heart'], 'with': ['cv.aorta'], 'preset': 'organ', 'place': '심장', 'pad': 1.3, 'dir': 'front'}},
         'normal': {'text': '(정상) 미주신경이 박동을 늦춘 상태.'}, 'drug': {'text': '박동이 빨라진다(빈맥은 유해효과로도 나타난다).'}, 'vars': ['heart_rate', 'cardiac_output'], 'evidence': ['R.P7 p23', 'R.P7 p24']},
        {'id': 'organs', 'title': '장기별 반응 비교', 'scale': 'ORGAN', 'default': 'drug', 'view': {'stage': {'kit': 'organs', 'phase': 0, 'focus': 'all'}},
         'focus_choices': [{'id': 'all', 'text': '전체'}, {'id': 'heart', 'text': '심장'}, {'id': 'eye', 'text': '눈'}, {'id': 'gland', 'text': '분비샘'}, {'id': 'bronchus', 'text': '기관지'}, {'id': 'gut', 'text': '위장관'}, {'id': 'bladder', 'text': '방광'}],
         'normal': {'text': '(정상) 부교감 작용: 박동 느림, 동공 작음, 분비 많음, 장 운동 활발, 방광 배뇨근 수축.'},
         'drug': {'text': '아트로핀: 박동 ↑ · 동공 확대 · 침·기관지·땀 분비 ↓ · 기관지 이완 · 장 긴장·운동 ↓ · 배뇨근 긴장 ↓. 장기를 골라 확대해 본다.'},
         'facts': {'heart': '심박수 ↑', 'eye': '동공 확대·섬모체근 마비', 'gland': '침·기관지·땀·위산 분비 ↓', 'bronchus': '기관지 이완', 'gut': '긴장·운동성 ↓', 'bladder': '배뇨근 긴장 ↓'},
         'evidence': ['R.P7 p23', 'R.P7 p24'],
         'checkpoint': {'prompt': '아트로핀을 점안하면 동공은? (확대/축소)', 'answers': ['확대', '산동', '커진다', '커짐'], 'hint': '부교감 작용의 반대'}},
        {'id': 'outro', 'title': '정리', 'scale': 'BODY', 'default': 'drug', 'view': {'shot': {'ids': ['cv.heart', 'ana.vagus_nerve'], 'preset': 'vascular', 'place': '전신', 'pad': 1.4, 'dir': 'front'}},
         'normal': {'text': '정상: 부교감 → ACh → 무스카린 수용체 → 장기별 "쉬는" 반응.'},
         'drug': {'text': '약물: 무스카린 차단 → 부교감 반응이 빠짐 → 박동 ↑, 동공 ↑, 분비 ↓, 장·방광 긴장 ↓.'}},
    ],
    'limitations': ['Gi → AC 억제 단계는 받은 강의자료에서 확인하지 못했다.', '장기별 움직임은 개념 표현이다. 눈·분비샘·장·방광은 이 전신 장면에 학습용 모형이 없어 개념 모형으로 비교한다.', '생리 모델에는 심장 쪽 변수만 있다. 다른 장기는 강의자료 문장 근거의 방향만 표시한다.'],
}

# ---------------- C. 루프 이뇨제 ----------------
LOOP = {
    'mechanism_id': 'loop_diuretic', 'title': '루프 이뇨제', 'subtitle': '푸로세미드 · 굵은오름다리 재흡수 억제',
    'quiz_lessons': ['rx.antihypertensive', 'rx.cardiovascular'],
    'scene': SCENE, 'cinema': cinema(['reg.left_kidney', 'reg.right_kidney'], '콩팥', ['reg.left_kidney', 'cv.heart']),
    'physiology': {'model': MODEL, 'scenario': 'sc.baseline', 'visual_bindings': BIND},
    'vars': ['sodium_reabsorption', 'blood_volume', 'stroke_volume', 'cardiac_output', 'mean_arterial_pressure'],
    'drugs': [{'id': 'furosemide', 'name': '푸로세미드', 'class': '루프 이뇨제', 'ops': [ca('sodium_reabsorption', -1, ['raas', 'core'])], 'block': 0.9,
               'note': '작용이 빠르고 전부하를 낮춘다(R.P9 p16). NKCC2 표적은 받은 강의자료에서 확인하지 못했다.', 'evidence': ['R.P9 p14', 'R.P9 p16']}],
    'steps': [
        {'id': 'body', 'title': '전신에서 시작', 'scale': 'BODY', 'view': {'intro': True},
         'normal': {'text': '혈액량은 콩팥이 소금과 물을 얼마나 다시 거둬들이느냐에 달려 있다.'}, 'drug': {'text': '이뇨제가 들어간 몸. 콩팥부터 본다.'}},
        {'id': 'kidney', 'title': '콩팥', 'scale': 'ORGAN', 'view': {'shot': {'ids': ['reg.left_kidney', 'reg.right_kidney'], 'preset': 'organ', 'place': '콩팥', 'pad': 1.3, 'dir': 'back'}},
         'normal': {'text': '콩팥은 걸러 낸 액체의 대부분을 다시 흡수한다.'}, 'drug': {'text': '같은 콩팥이지만 소변으로 나가는 소금과 물이 늘어난다.'}},
        {'id': 'nephron', 'title': '네프론과 헨레고리', 'scale': 'TISSUE', 'view': {'shot': {'detail': 'fu.nephron', 'detail_focus': 'fu.nephron.tal_0', 'place': ['콩팥', '네프론'], 'preset': 'organ', 'note': '네프론 상세 모형은 콩팥 안의 실제 위치에 놓인 것이 아니다.'}},
         'normal': {'text': '네프론의 헨레고리 굵은오름다리(빛나는 부분)를 찾는다.'}, 'drug': {'text': '약물이 작용하는 곳도 이 굵은오름다리다.'}, 'unverified': '굵은오름다리 위치·이름은 받은 약리 강의자료에서 확인하지 못했다(해부 모형 이름 기준).',
         'checkpoint': {'prompt': '루프 이뇨제의 "루프"는 네프론의 어느 부분을 말하나?', 'answers': ['헨레고리', '헨레', '헨레루프', '헨레고리굵은오름다리', '굵은오름다리'], 'hint': '헨…'}},
        {'id': 'cells', 'title': '굵은오름다리 상피', 'scale': 'CELL', 'view': {'stage': {'kit': 'transporter', 'phase': 0, 'focus': 'all'}},
         'normal': {'text': '왼쪽은 세뇨관 안(소변이 될 액체), 오른쪽은 혈액 쪽. 가운데 상피세포가 둘을 가른다.'}, 'drug': {'text': '같은 두 공간. 내강 쪽 막에서 차이가 생긴다.'}},
        {'id': 'nkcc2', 'title': 'NKCC2 공동수송체', 'scale': 'MEMBRANE', 'view': {'stage': {'kit': 'transporter', 'phase': 3, 'focus': 'nkcc2'}},
         'normal': {'text': 'NKCC2가 Na⁺ 1·K⁺ 1·Cl⁻ 2를 한꺼번에 세포 안으로 옮긴다. Na⁺는 기저측 펌프로 혈액 쪽에 나간다.'},
         'drug': {'text': '푸로세미드가 내강 쪽에서 NKCC2를 막아 이온이 들어가지 못한다.'}, 'unverified': UNVERIFIED},
        {'id': 'apply', 'title': '약물 투여: 재흡수 억제', 'scale': 'MOLECULE', 'default': 'drug', 'apply': True, 'view': {'stage': {'kit': 'transporter', 'phase': 3, 'focus': 'ions'}},
         'normal': {'text': '(정상) 이온 묶음이 세포 안으로 들어간다.'}, 'drug': {'text': '[직접 효과] 이온이 세포로 들어가지 못하고 내강에 남아 아래로 흘러간다.'}, 'effect': 'direct', 'evidence': ['R.P9 p16'],
         'reason': {'prompt': '이 부분의 Na⁺ 재흡수는?', 'var': 'sodium_reabsorption', 'choices': DIR3, 'why': '운반체가 막히면 Na⁺가 세포 쪽으로 옮겨지지 않는다.'}},
        {'id': 'water', 'title': '물 배설 증가', 'scale': 'TISSUE', 'default': 'drug', 'view': {'stage': {'kit': 'transporter', 'phase': 5, 'focus': 'lumen'}},
         'normal': {'text': '(정상) 남는 용질이 적어 하류에서 물이 다시 흡수된다.'},
         'drug': {'text': '[2차 효과] 내강에 남은 용질이 물을 붙잡아 소변량이 늘어난다(굵은오름다리 자체는 물을 통과시키지 않는다).'}, 'effect': 'secondary', 'unverified': UNVERIFIED},
        {'id': 'volume', 'title': '혈액량·혈압', 'scale': 'BODY', 'default': 'drug', 'view': {'shot': {'ids': ['cv.heart', 'reg.left_kidney', 'reg.right_kidney'], 'preset': 'vascular', 'place': '심장·콩팥', 'pad': 1.3, 'dir': 'front'}},
         'normal': {'text': '(정상) 혈액량 기준값.'}, 'drug': {'text': '[2차 효과] 혈액량이 줄어 심장으로 돌아오는 양(전부하)이 줄고 일회박출량·혈압이 내려간다.'}, 'effect': 'secondary',
         'vars': ['blood_volume', 'stroke_volume', 'cardiac_output', 'mean_arterial_pressure'], 'evidence': ['R.P9 p16'],
         'reason': {'prompt': '재흡수가 줄면 혈액량은?', 'var': 'blood_volume', 'choices': DIR3, 'why': '다시 거둬들이는 소금·물이 줄어 몸에 남는 액체가 줄어든다.'}},
        {'id': 'outro', 'title': '정리', 'scale': 'BODY', 'default': 'drug', 'view': {'shot': {'ids': ['reg.left_kidney', 'reg.right_kidney', 'cv.heart'], 'preset': 'vascular', 'place': '전신', 'pad': 1.4, 'dir': 'front'}},
         'normal': {'text': '정상: 굵은오름다리 NKCC2 → Na⁺·K⁺·Cl⁻ 재흡수 → 혈액량 유지.'},
         'drug': {'text': '약물: NKCC2 억제(직접) → 소금·물 배설 ↑ → 혈액량 ↓ → 전부하·혈압 ↓(2차). K⁺도 더 빠져나가 저칼륨혈증이 생길 수 있다(R.P9 p16).'}},
    ],
    'limitations': ['NKCC2 표적과 굵은오름다리 위치는 받은 약리 강의자료에서 확인하지 못했다(미확인 표시).', '생리 모델에는 NKCC2·칼륨 변수가 없다. "Na⁺ 재흡수" 변수를 낮춰 근사한다.', '이온·물 알갱이 수와 속도는 개념 표현이다.'],
}

# ---------------- D. β-락탐 ----------------
WALL_P = {'gram': 'pos'}
LACTAM = {
    'mechanism_id': 'beta_lactam', 'title': 'β-락탐 항생제', 'subtitle': '페니실린 · 세포벽 합성 억제',
    'quiz_lessons': ['rx.antimicrobial', 'mi.microbes'],
    'scene': None, 'cinema': None, 'physiology': None, 'vars': [],
    'drugs': [
        {'id': 'penicillin_g', 'name': '페니실린 G', 'class': '페니실린', 'ops': [], 'block': 0.95, 'stage_params': {'drugName': '페니실린 G', 'reach': 0.3},
         'note': '많은 그람양성균에 살균 작용(R.P13 p20). 그람음성균 바깥막은 잘 지나가지 못하는 것으로 표현했다(아미노페니실린과 비교, R.P13 p23).', 'evidence': ['R.P13 p6', 'R.P13 p20']},
        {'id': 'amoxicillin', 'name': '아목시실린', 'class': '광범위 페니실린(아미노페니실린)', 'ops': [], 'block': 0.95, 'stage_params': {'drugName': '아목시실린', 'reach': 0.8},
         'note': '그람음성 세포외피를 더 잘 통과해 범위가 넓다. β-락탐분해효소에 쉽게 비활성화된다(R.P13 p23).', 'evidence': ['R.P13 p23']},
    ],
    'steps': [
        {'id': 'cell', 'title': '세균(그람양성 알균)', 'scale': 'CELL', 'view': {'model': 'assets/anatomy/micro/cells/mic.gram_positive_coccus.glb'},
         'normal': {'text': '그람양성 알균의 계열 대표 모형(특정 종이 아님). 세포 밖을 두꺼운 벽이 감싼다.'}, 'drug': {'text': '약물은 사람 세포에는 없는 이 벽을 만드는 과정을 노린다.'}},
        {'id': 'envelope', 'title': '세포외피', 'scale': 'MEMBRANE', 'view': {'stage': {'kit': 'wall', 'phase': 0, 'focus': 'envelope', 'params': WALL_P}},
         'normal': {'text': '세포막 바깥에 펩티도글리칸 벽이 겹겹이 있다.'}, 'drug': {'text': '같은 외피. 새로 자라는 부분에서 차이가 생긴다.'}},
        {'id': 'pg', 'title': '펩티도글리칸', 'scale': 'MOLECULE', 'view': {'stage': {'kit': 'wall', 'phase': 1, 'focus': 'pg', 'params': WALL_P}},
         'normal': {'text': '긴 글리칸 사슬(초록)을 짧은 펩타이드 다리(노랑)가 그물처럼 엮는다.'}, 'drug': {'text': '이미 만들어진 그물은 그대로다.'}, 'unverified': UNVERIFIED},
        {'id': 'pbp', 'title': '교차결합(PBP)', 'scale': 'MOLECULE', 'view': {'stage': {'kit': 'wall', 'phase': 2, 'focus': 'pbp', 'params': WALL_P}},
         'normal': {'text': '세균이 자랄 때 PBP 효소가 새 사슬 사이에 다리를 하나씩 놓는다.'}, 'drug': {'text': 'PBP가 약물에 묶여 다리를 놓지 못한다.'}, 'unverified': UNVERIFIED,
         'checkpoint': {'prompt': '페니실린 계열이 억제하는 것은 세균의 무엇의 합성인가?', 'answers': ['세포벽', '세포벽합성', '벽', 'cellwall', '펩티도글리칸'], 'hint': '사람 세포에는 없다'}},
        {'id': 'apply', 'title': '약물 투여: PBP 결합', 'scale': 'MOLECULE', 'default': 'drug', 'apply': True, 'view': {'stage': {'kit': 'wall', 'phase': 3, 'focus': 'drug', 'params': WALL_P}},
         'normal': {'text': '(정상) PBP가 자유롭게 움직인다.'}, 'drug': {'text': '약물 분자가 PBP에 붙어 효소가 멈춘다.'}, 'evidence': ['R.P13 p6'],
         'reason': {'prompt': '새로 자라는 벽의 교차결합 수는?', 'choices': DIR3, 'answer': 'DECREASED', 'why': '다리를 놓는 효소가 묶였으므로 새 다리가 생기지 않는다.'}},
        {'id': 'defect', 'title': '벽의 결손', 'scale': 'MOLECULE', 'default': 'drug', 'view': {'stage': {'kit': 'wall', 'phase': 4, 'focus': 'bulge', 'params': WALL_P}},
         'normal': {'text': '(정상) 새 벽도 촘촘하다.'}, 'drug': {'text': '다리가 빠진 자리(빨강)로 벽이 약해지고 막이 밀려 나온다.'}, 'unverified': UNVERIFIED},
        {'id': 'lysis', 'title': '결과: 살균', 'scale': 'CELL', 'default': 'drug', 'view': {'stage': {'kit': 'wall', 'phase': 5, 'focus': 'bulge', 'params': WALL_P}},
         'normal': {'text': '(정상) 세균이 벽을 넓히며 자란다.'}, 'drug': {'text': '약한 벽이 안쪽 압력을 버티지 못해 세균이 터진다(개념 표현). 페니실린 G는 살균 작용을 한다.'}, 'evidence': ['R.P13 p20'],
         'checkpoint': {'prompt': '세균을 직접 죽이는 작용을 무엇이라 하나? (살균/정균)', 'answers': ['살균', '살균작용', 'bactericidal'], 'hint': '죽일 살'}},
        {'id': 'gramneg', 'title': '비교: 그람음성균', 'scale': 'MEMBRANE', 'default': 'drug', 'view': {'stage': {'kit': 'wall', 'phase': 3, 'focus': 'drug', 'params': {'gram': 'neg'}}},
         'normal': {'text': '(정상) 그람음성균은 얇은 벽 바깥에 바깥막이 하나 더 있다. 통로(포린)로만 물질이 들어간다.'},
         'drug': {'text': '약물이 바깥막을 지나야 PBP에 닿는다. 약물 선택에서 페니실린 G와 아목시실린을 바꿔 도착하는 양을 비교한다.'}, 'evidence': ['R.P13 p23']},
        {'id': 'outro', 'title': '정리', 'scale': 'CELL', 'default': 'drug', 'view': {'model': 'assets/anatomy/micro/cells/mic.gram_negative_bacillus.glb'},
         'normal': {'text': '정상: PBP가 교차결합 → 단단한 벽 → 세균 성장.'},
         'drug': {'text': '약물: β-락탐이 PBP에 결합 → 교차결합 결손 → 벽 약화 → 세균 파괴. 그람음성균은 바깥막 통과가 관건.'}},
    ],
    'limitations': ['PBP·교차결합·용해 과정은 받은 강의자료에서 확인하지 못했다(작용기전 분류 "세포벽 합성 억제"만 확인, R.P13 p6).', '세균 모형은 형태·염색 계열 대표(PROCEDURAL_CONCEPTUAL)다. 특정 종이 아니다.', '내성(β-락탐분해효소)의 작용 모습은 만들지 않았다. 배양·실험 절차는 다루지 않는다.', '"도착 비율"은 비교를 위한 교육용 값이다.'],
}

ALL = [BETA, ATRO, LOOP, LACTAM]


def step_ops(doc, drug):
    out = []
    for i in range(len(doc['steps'])):
        s = doc['steps'][i]
        ops = s.get('ops', {})
        n = list(ops.get('normal', []))
        d = list(ops.get('drug', []))
        if i == 0:
            d = list(drug['ops']) + d
        out.append({'normal': n, 'drug': d})
    return out


def compute(doc, model):
    # 단계·조건·약물마다 생리 값을 계산해 추론 정답과 기대값을 적는다
    if not doc['physiology']:
        for s in doc['steps']:
            if s.get('reason') and not s['reason'].get('answer'):
                raise SystemExit('정답 없는 추론 문제: ' + doc['mechanism_id'] + ' ' + s['id'])
        return
    want = doc['vars']
    for drug in doc['drugs']:
        r = mechanism.load(model, doc['physiology']['scenario'], step_ops(doc, drug))
        if not r['ok']:
            raise SystemExit('생리 모델 불러오기 실패: ' + str(r['errors']))
        for i in range(len(doc['steps'])):
            s = doc['steps'][i]
            for cond in ['normal', 'drug']:
                x = mechanism.at(i, cond)
                if not x['ok']:
                    raise SystemExit('{} {} {}: {}'.format(doc['mechanism_id'], s['id'], cond, x['errors']))
                v = mechanism.values(want)
                s.setdefault('expect', {}).setdefault(drug['id'], {})[cond] = {k: v[k]['label'] for k in v}
            rs = s.get('reason')
            if rs and rs.get('var'):
                ans = s['expect'][drug['id']]['drug'][rs['var']]
                if drug is doc['drugs'][0]:
                    rs['answer'] = ans
                elif rs.get('answer') != ans:
                    rs.setdefault('answer_by_drug', {})[drug['id']] = ans


def main():
    model = json.load(open(os.path.join(ROOT, MODEL), encoding='utf-8'))
    out_dir = os.path.join(ROOT, 'content', 'mechanisms')
    os.makedirs(out_dir, exist_ok=True)
    index = []
    for doc in ALL:
        doc = json.loads(json.dumps(doc))
        compute(doc, model)
        doc['version'] = 1
        doc['verification'] = 'COURSE_MATERIAL_PARTIAL'
        doc['generator'] = 'tools/content/pharm/make_mechanism_flows.py'
        doc['note'] = '교육용 단순화 모델이다. 실제 환자의 투여량·반응을 예측하지 않는다. 분자·세포 그림은 개념 모형이다.'
        path = os.path.join(out_dir, doc['mechanism_id'] + '.json')
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
            f.write('\n')
        cps = len([s for s in doc['steps'] if s.get('checkpoint')])
        rss = len([s for s in doc['steps'] if s.get('reason')])
        index.append({'mechanism_id': doc['mechanism_id'], 'title': doc['title'], 'subtitle': doc['subtitle'], 'steps': len(doc['steps']), 'checkpoints': cps, 'reasoning': rss,
                      'drugs': [d['id'] for d in doc['drugs']], 'quiz_lessons': doc['quiz_lessons'], 'scales': sorted(set(s['scale'] for s in doc['steps']))})
        print(doc['mechanism_id'], len(doc['steps']), '단계', cps, '타이핑', rss, '추론')
    with open(os.path.join(out_dir, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump({'version': 1, 'mechanisms': index}, f, ensure_ascii=False, indent=1)
        f.write('\n')


main()
