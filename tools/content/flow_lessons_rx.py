# STEP 08-R4: 약리 단원 9개를 "기전 사슬"로 다시 묶은 원본 (2026-12-03)
# - 예전 원본(flow_lessons_06.py의 rx.* 단원)은 사실을 하나씩 묻는 목록이었다. 여기서는 약물마다
#   붙는 곳 → 세포·장기 변화 → 전신 결과 → 간호 판단 순서로 이어 묻는다. 앞 답이 다음 질문의 출발점이다.
# - 사실·근거 쪽은 예전 원본(강의자료 대조 끝)을 그대로 쓴다. 새로 넣은 연결 단계는 강의자료 쪽을 다시 열어 확인한 것만 넣었다.
# - 사슬 이름은 HUD 칸과 질문 머리말에 보이므로 정답을 쓰지 않는다(암기·추론 모드에서도 보인다).
# - make_flow_lessons.py가 읽는다. 결과 JSON을 직접 고치지 않는다.
import copy
import re

import flow_lessons_06 as O
from flow_lessons_06 import ch, typing, base, causal, INC, DEC

OLD = {L['id']: L for L in O.LESSONS if L['id'].startswith('rx.')}
TAG = re.compile(r'^\[([^\]]+)\]\s*')


def old(lid, i, **kw):
    """예전 단계를 복사하고 칸을 바꾼다."""
    s = copy.deepcopy(OLD[lid]['steps'][i])
    s.update(kw)
    return s


def head(name, k, n, text):
    m = TAG.match(text)
    tag = m.group(1) if m else ''
    body = text[m.end():] if m else text
    return '[{} {}/{}{}] {}'.format(name, k, n, ' · ' + tag if tag else '', body)


HUD = {}


def lesson(lid, groups, **kw):
    """groups = [(사슬 이름, [단계 ...])] → 단계 목록과 HUD 칸"""
    steps, names, nodes = [], [], {}
    for gi, (name, ss) in enumerate(groups):
        names.append(name)
        nodes[gi] = []
        for k, s in enumerate(ss):
            s = dict(s)
            s['q'] = head(name, k + 1, len(ss), s['q'])
            s['r'] = head(name, k + 1, len(ss), s['r'])
            steps.append(s)
            nodes[gi].append(len(steps))
    L = copy.deepcopy({k: v for k, v in OLD[lid].items() if k != 'steps'})
    L.update(kw)
    L['steps'] = steps
    HUD[lid] = ('CAUSAL', names, nodes)
    return L


CV_MONITOR = ['heart_rate', 'contractility', 'cardiac_output', 'mean_arterial_pressure', 'systemic_vascular_resistance']
AUTO_PHYS = dict(OLD['rx.antihypertensive']['physiology'], monitor=CV_MONITOR, graph=['heart_rate', 'mean_arterial_pressure'],
                 mechanism_note='약물마다 기준 상태로 되돌린 뒤 수용체 하나만 바꿉니다.')
A, H = 'rx.autonomic', 'rx.antihypertensive'
HRT_T = 'tis.cardiac_muscle.capillaries'
PULSE = [('pulse', 'tis.cardiac_muscle.cells_cardiomyocyte')]

LESSONS = [
 # ------------------------------------------------------------------ 자율신경계 약물 (R.P7, R.PA)
 lesson(A, [
  ('신호가 건너는 자리', [old(A, 1, q='[출발] 약이 끼어들 수 있는 시냅스 전달 단계를 순서대로 누르세요.')]),
  ('교감 → 심장', [
   dict(a='β1|베타1|베타 1|beta1|beta 1|b1|β 1', q='노르에피네프린이 심장에 붙어 반응을 일으키는 아드레날린 수용체는? (하위유형까지)', r='교감신경이 심장을 빠르게 할 때 신호를 받는 수용체는?',
        e='심장의 교감 수용체는 베타1이다. 노르에피네프린·에피네프린이 붙으면 심장이 빨리, 세게 뛴다.', h='심장은 1번', t=HRT_T, v={'drug': '노르에피네프린(교감)'}, fx=PULSE, ref=['R.PA p2', 'R.P7 p13'], question=typing('type_en')),
   old(A, 3, q='[방향 예측] 이 수용체가 켜지면 심박수는?', r='[방향 예측] 교감 신호를 받은 심장의 박동 횟수는?', ops=[base, causal([('beta1_heart', 1)], 'ans', 'core')], hide=['heart_rate', 'contractility', 'cardiac_output', 'mean_arterial_pressure']),
   dict(a=INC, q='[방향 예측] 심박수와 수축력이 함께 늘면 심박출량은?', r='[방향 예측] 더 빨리, 더 세게 뛰는 심장이 1분에 내보내는 혈액량은?', e='심박출량은 심박수와 일회박출량으로 정해진다. 베타1이 켜지면 둘 다 늘어 심박출량이 커진다. 지나치면 빈맥·부정맥·협심증이 생긴다.',
        h='곱하기', t=HRT_T, fx=PULSE, hide=['cardiac_output', 'mean_arterial_pressure'], ref=['R.P7 p37', 'R.P9 p4'], question=typing('direction')),
  ]),
  ('기관지 확장', [
   old(A, 4, v={'drug': 'β2 작용제'}),
   old(A, 5, q='[원인 추론] 이 수용체를 켜는 흡입약을 쓴 환자가 손 떨림을 호소합니다. 까닭은?'),
   old(A, 13, q='[비교] 반대로 이 수용체까지 막아 천식 환자에게 더 피해야 할 베타 차단제는?', r='[비교] 심장뿐 아니라 기관지의 수용체도 막는 1세대 베타 차단제는?'),
  ]),
  ('교감 → 혈관', [
   dict(a=INC, q='[방향 예측] 알파1 작용제가 세동맥 민무늬근을 수축시키면 혈류 저항은?', r='[방향 예측] 세동맥이 좁아질 때 혈액이 받는 저항은?', e='알파1이 켜지면 세동맥이 수축해 혈류 저항이 커지고, 자료는 그래서 혈압이 오른다고 설명한다. 이 교육용 모델은 저항 증가와 함께 심박출량 감소도 계산해 평균동맥압을 "방향 혼합"으로 보인다.', h='좁아진다',
        t='fu.vessel_walls.arteriole_media', v={'drug': '알파1 작용제'}, fx=[('scale', 'fu.vessel_walls.arteriole_media', 0.9), ('scale', 'fu.vessel_walls.arteriole_intima', 0.9)],
        ops=[base, causal([('alpha1_vessel', 1)], 'ans', 'core')], hide=['systemic_vascular_resistance', 'mean_arterial_pressure'], ref=['R.P7 p36', 'R.PA p2'], question=typing('direction')),
   old(A, 6, q='[되먹임 예측] 이렇게 혈압이 오르면 압력수용기 반사로 심박수는?', r='[되먹임 예측] 높아진 혈압을 감지한 반사가 심박수를 바꾸는 방향은?', t=HRT_T, fx=PULSE,
       ops=[{'op': 'scenario_start', 'scenario_id': 'sc.bp_rise'}, {'op': 'feedback_step', 'loop_id': 'fb.baroreflex'}], hide=['heart_rate']),
  ]),
  ('부교감 → 방광·기도', [
   old(A, 7, q='[구조 찾기] 무스카린 작용제 bethanechol이 수축시켜 소변 정체를 푸는 방광 근육을 3D에서 누르거나 이름을 쓰세요.'),
   dict(a='천식', q='[원인 추론] 같은 무스카린 자극이 기관지에도 닿습니다. 그래서 bethanechol을 특히 조심해야 하는 환자는?', r='[원인 추론] 무스카린 수용체를 켜는 약이 숨길에 일으키는 일과 위험한 환자는?',
        e='기관지의 무스카린 수용체가 켜지면 기관지가 수축해 천식이 나빠질 수 있다. 같은 약이 방광과 기도에 함께 작용하기 때문이다.', h='숨길이 좁아진다', t='fu.bladder_section.lumen', v={'drug': 'bethanechol'}, ref=['R.P7 p21', 'R.P7 p22'],
        question=ch(('천식 환자', 1, '기관지 무스카린 수용체가 켜져 기관지가 수축한다.'), ('수술 뒤 소변이 나오지 않지만 요로는 막히지 않은 환자', 0, '이 약을 쓰는 대상이다.'), ('입이 마르는 환자', 0, '무스카린 자극은 오히려 침 분비를 늘리는 쪽이다.'), kind='cause')),
  ]),
  ('부교감 차단', [
   old(A, 9, q='[방향 예측] 무스카린 길항제 atropine이 심장의 무스카린 수용체를 막으면 심박수는?', ops=[base, causal([('m2_heart', -1)], 'ans', 'core')], hide=['heart_rate', 'cardiac_output']),
   dict(a='소변 정체', q='[다른 장기] atropine은 방광 배뇨근의 같은 수용체도 막습니다. 생길 수 있는 변화는?', r='[다른 장기] 배뇨근에 닿는 부교감 신호가 막히면?',
        e='배뇨근의 무스카린 수용체가 막혀 수축이 약해지고 소변이 남는다. 같은 원리로 침이 줄어 입이 마르고, 동공이 커지고, 심박수가 빨라진다.', h='짜는 힘이 약해진다', t='fu.bladder_section.detrusor', v={'drug': 'atropine'},
        fx=[('pulse', 'fu.bladder_section.detrusor')], ref=['R.P7 p24', 'R.P7 p21'],
        question=ch(('소변 정체', 1, '배뇨근 수축이 약해져 소변이 남는다.'), ('소변이 자주 마렵다', 0, '무스카린 자극 쪽의 반응이다.'), ('방광이 더 세게 수축한다', 0, 'bethanechol 같은 작용제의 반응이다.'), kind='cause')),
  ]),
  ('신경근접합부', [
   dict(a='아세틸콜린에스터분해효소|콜린에스터분해효소|아세틸콜린에스테라아제|콜린에스테라아제|아세틸콜린 분해효소|acetylcholinesterase|ache', q='신경근접합부에서 아세틸콜린을 분해해 신호를 끝내는 효소는?',
        r='수용체에 붙었던 아세틸콜린이 치워지는 단계에서 일하는 효소는?', e='아세틸콜린에스터분해효소(콜린에스터분해효소)가 아세틸콜린을 분해해 전달을 끝낸다. 이 효소를 막는 약은 아세틸콜린을 오래 남긴다.', h='콜린 + 분해',
        t='mol.acetylcholinesterase.surface', v={'drug': '없음'}, fx=[('fade', 'mol.acetylcholinesterase.surface', 0.35)], ref=['R.P7 p26'], question=typing('structure')),
   old(A, 11, q='[원인 추론] neostigmine이 이 효소를 붙잡아 두면 중증 근무력증 환자의 근력이 좋아지는 까닭은?'),
  ]),
  ('간호 판단(기전과 별개)', [old(A, 14, q='[잘못된 수행 찾기] 알파1을 막는 prazosin을 처음 먹는 환자 교육에서 잘못된 것은?'), old(A, 12)]),
 ], physiology=AUTO_PHYS, vars={'drug': '없음'}, labels={'drug': '지금 약물'},
    goal='약이 붙는 수용체에서 출발해 세포·장기·전신 반응까지 한 줄로 따라가며, 같은 수용체가 다른 장기에 있을 때 생기는 일을 추론한다.',
    limits=OLD[A]['limits'] + ' 생리 모델은 약물마다 기준 상태에서 다시 시작하는 교육용 방향 모델이며 용량·수치를 계산하지 않는다.'),

 # ------------------------------------------------------------------ 항고혈압제 (R.P9, R.PA, R.AS1)
 lesson(H, [
  ('혈압을 정하는 것', [old(H, 0)]),
  ('β 차단제', [
   old(H, 1, q='[방향 예측] β 차단제가 심장의 β₁ 수용체를 막으면 심박수는?'),
   dict(a=DEC, q='[방향 예측] 심박수·수축력이 줄어 심박출량이 줄면 평균동맥압은?', r='[방향 예측] 심장이 내보내는 양이 줄 때 혈압은?', e='심박출량이 줄면 혈압이 내려간다. β 차단제가 혈압을 낮추는 첫 번째 길이다.', h='기본변수 하나가 줄었다',
        t=HRT_T, v={'drug': 'β차단제(심장)'}, fx=PULSE, ops=[base, causal([('beta1_heart', -1)], 'ans', 'core')], hide=['cardiac_output', 'mean_arterial_pressure'], ref=['R.P9 p4', 'R.P9 p18'], question=typing('direction')),
   old(H, 2, q='[다른 길] β 차단제가 콩팥의 β₁ 수용체도 막으면 분비가 줄어드는 효소는?'),
  ]),
  ('ACE 억제제·ARB', [
   old(H, 3),
   dict(a=DEC, q='[방향 예측] 안지오텐신 II가 줄면 알도스테론은?', r='[방향 예측] RAAS의 다음 단계 호르몬은 어떻게 변할까?', e='안지오텐신 II가 줄면 알도스테론도 줄어 나트륨·물 재흡수가 줄고, 칼륨은 남는 쪽이 된다.', h='다음 단계',
        t='fu.nephron.collecting_duct', v={'drug': 'ACE 억제제'}, ops=[base, causal([('ace_activity', -1), ('angiotensin_ii', -1)], 'raas')], hide=['aldosterone', 'sodium_reabsorption'], ref=['R.P9 p19', 'R.P9 p22'], question=typing('direction')),
   old(H, 4, q='[원인 추론] 같은 효소를 막아서 생기는 일: ACE 억제제를 먹고 마른기침이 생기는 까닭은?'),
   old(H, 5, q='[다른 자리] 마른기침 없이 안지오텐신 II의 작용을 막으려면 ARB가 막는 수용체는? (영문·숫자)'),
  ]),
  ('이뇨제', [
   old(H, 8, q='[붙는 곳] furosemide 같은 고리(loop) 이뇨제가 작용하는 콩팥단위의 부위는?'),
   dict(a=DEC, q='[방향 예측] 나트륨 재흡수가 막혀 물도 함께 빠져나가면 혈액량은?', r='[방향 예측] 나트륨·물 배설이 늘면 혈관 안의 혈액량은?', e='나트륨과 물이 소변으로 더 나가 혈액량이 줄고, 혈압을 정하는 기본변수 하나가 낮아진다.', h='물은 나트륨을 따라간다',
        t='fu.nephron.collecting_duct', v={'drug': '고리 이뇨제'}, ops=[base, causal([('sodium_reabsorption', -1)], 'raas', 'core')], hide=['blood_volume', 'mean_arterial_pressure'], ref=['R.P9 p15', 'R.P9 p16'], question=typing('direction')),
   old(H, 7, q='[구조 찾기] 다음 세관으로: thiazide가 Na⁺ 재흡수를 막는 세관을 3D에서 누르거나 이름을 쓰세요.'),
   old(H, 6, q='[방향 예측] 마지막 자리 집합관: 알도스테론 길항제(spironolactone)를 쓰면 혈중 칼륨은?'),
  ]),
  ('칼슘통로차단제', [old(H, 9), old(H, 10, ops=[{'op': 'scenario_start', 'scenario_id': 'sc.bp_drop'}, {'op': 'feedback_step', 'loop_id': 'fb.baroreflex'}], hide=['heart_rate']), old(H, 11)]),
  ('간호 판단(기전과 별개)', [old(H, 13, q='[잘못된 수행 찾기] β 차단제를 먹는 환자 교육에서 잘못된 것은?')]),
 ], goal='약물마다 작용 부위에서 출발해 심박출량·혈액량·저항 가운데 무엇이 바뀌어 혈압이 내려가는지, 그 뒤 반사와 간호 판단까지 따라간다.'),

 # ------------------------------------------------------------------ 약동학·약력학 (R.P1)
 lesson('rx.pharmacokinetics', [
  ('흡수', [old('rx.pharmacokinetics', 0), old('rx.pharmacokinetics', 1), old('rx.pharmacokinetics', 2, v={'drug': '아스피린(약산성)'})]),
  ('간 첫 통과', [old('rx.pharmacokinetics', 3, q='[다음 자리] 작은창자에서 흡수된 약이 전신순환에 이르기 전에 반드시 지나는 장기는?')]),
  ('혈액에서 분포', [old('rx.pharmacokinetics', 4, q='[다음 자리] 혈액에 들어온 산성 약물이 주로 결합하는 혈장단백질은?'), old('rx.pharmacokinetics', 5),
                old('rx.pharmacokinetics', 6, v={'drug': 'neostigmine(늘 양전하)'})]),
  ('간 대사', [old('rx.pharmacokinetics', 7, q='[다음 자리] 다시 간에서: 대부분의 약물을 대사하는 미세소체 효소 체계의 이름은? (영문 약자 가능)'), old('rx.pharmacokinetics', 8)]),
  ('콩팥 배설', [old('rx.pharmacokinetics', 9), old('rx.pharmacokinetics', 10, v={'drug': 'secobarbital(약산성)'}), old('rx.pharmacokinetics', 11)]),
  ('수용체에서 효과', [old('rx.pharmacokinetics', 13), old('rx.pharmacokinetics', 14), old('rx.pharmacokinetics', 12)]),
  ('간호 판단', [old('rx.pharmacokinetics', 15)]),
 ], goal='약 하나가 흡수 → 간 첫 통과 → 혈액 분포 → 간 대사 → 콩팥 배설 → 수용체 효과 순서로 몸을 지나는 길을 따라가며 각 자리에서 일어나는 일을 설명한다.'),

 # ------------------------------------------------------------------ 중추신경계 약물 (R.P2, R.P3)
 lesson('rx.cns', [
  ('국소마취제', [old('rx.cns', 0), old('rx.cns', 1, q='[다음 결과] 이 통로가 막혀 감각이 없어지는 순서대로 누르세요.'), old('rx.cns', 2)]),
  ('항우울제', [old('rx.cns', 6), old('rx.cns', 5, q='[원인 추론] 재흡수 대신 분해 효소(MAO)를 막는 약을 먹는 환자가 숙성 치즈 같은 티라민 많은 음식을 먹으면 고혈압 위기가 오는 까닭은?')]),
  ('항정신병약', [old('rx.cns', 7), old('rx.cns', 8, q='[비교] 이 수용체가 오래 막혀 생기는 추체외로 증상 가운데 되돌릴 수 없는 것은?')]),
  ('파킨슨병 약', [old('rx.cns', 11)]),
  ('항뇌전증약', [old('rx.cns', 10)]),
  ('진통제', [old('rx.cns', 13)]),
  ('간호 판단(기전과 별개)', [old('rx.cns', 12), old('rx.cns', 14)]),
 ], goal='약이 막거나 늘리는 자리(통로·수용체·재흡수·분해·혈액뇌장벽)에서 출발해 신경 신호가 어떻게 바뀌고 어떤 효과와 위험이 생기는지 따라간다.'),

 # ------------------------------------------------------------------ 심혈관계 약물 (R.P9, R.P10)
 lesson('rx.cardiovascular', [
  ('심부전에서 몸의 반응', [old('rx.cardiovascular', 0)]),
  ('디곡신', [
   old('rx.cardiovascular', 4, v={'drug': 'digoxin'}),
   dict(a=INC, q='[방향 예측] 이 효소가 억제되어 심근세포 안에 칼슘이 쌓이면 심근 수축력은?', r='[방향 예측] 수축에 쓸 칼슘이 늘면 심장이 짜는 힘은?', e='Na⁺/K⁺-ATPase가 억제되면 세포 안 칼슘이 늘어 심근 수축력이 커진다. 다만 독성 위험이 있고 수명을 늘리지는 못한다.',
        h='칼슘은 수축의 신호', t='tis.cardiac_muscle.capillaries', v={'drug': 'digoxin'}, fx=PULSE, ref=['R.P10 p19', 'R.P10 p20'], question=typing('direction')),
   old('rx.cardiovascular', 5, q='[방향 예측] 같은 효소 자리에서 칼륨과 경쟁합니다. 혈중 칼륨이 낮아지면 digoxin 독성 위험은?'),
  ]),
  ('심부전 약', [old('rx.cardiovascular', 7)]),
  ('질산염', [old('rx.cardiovascular', 1, v={'drug': 'nitroglycerin'}), old('rx.cardiovascular', 2)]),
  ('스타틴', [old('rx.cardiovascular', 8), old('rx.cardiovascular', 9, q='[원인 추론] 간에서 이 효소가 막히면 혈중 LDL이 내려가는 까닭은?')]),
  ('항혈소판제', [old('rx.cardiovascular', 11), old('rx.cardiovascular', 12), old('rx.cardiovascular', 13)]),
  ('항응고제', [old('rx.cardiovascular', 14)]),
  ('간호 판단(기전과 별개)', [old('rx.cardiovascular', 6), old('rx.cardiovascular', 3), old('rx.cardiovascular', 15)]),
 ], goal='약이 작용하는 효소·통로·혈관에서 출발해 심근 수축력·전부하·콜레스테롤·혈전이 어떻게 바뀌는지, 그 결과 살필 것까지 따라간다.'),

 # ------------------------------------------------------------------ 호흡기·위장관 약물 (R.P6)
 lesson('rx.respiratory_gi', [
  ('알레르기', [old('rx.respiratory_gi', 0), old('rx.respiratory_gi', 1)]),
  ('천식: 기관지 수축', [old('rx.respiratory_gi', 2), old('rx.respiratory_gi', 3), old('rx.respiratory_gi', 4), old('rx.respiratory_gi', 6)]),
  ('천식: 기도 염증', [old('rx.respiratory_gi', 7), old('rx.respiratory_gi', 9)]),
  ('위산', [old('rx.respiratory_gi', 11), old('rx.respiratory_gi', 12, q='[다음 단계] 같은 세포 안에서 위산 분비의 마지막 단계를 PPI가 비가역적으로 막는 효소는?'), old('rx.respiratory_gi', 13)]),
  ('구토', [old('rx.respiratory_gi', 15)]),
  ('간호 판단(기전과 별개)', [old('rx.respiratory_gi', 5)]),
 ], goal='매개물질·수용체·효소에서 출발해 기관지 평활근·기도 염증·위산 분비가 어떻게 바뀌는지 따라가고, 언제 어떤 약을 쓰는지 판단한다.'),

 # ------------------------------------------------------------------ 내분비 약물 (R.P5)
 lesson('rx.endocrine', [
  ('인슐린 분비', [old('rx.endocrine', 0), old('rx.endocrine', 1), old('rx.endocrine', 8), old('rx.endocrine', 2)]),
  ('인슐린 작용', [old('rx.endocrine', 3)]),
  ('간에서 작용하는 약', [old('rx.endocrine', 5)]),
  ('콩팥에서 작용하는 약', [old('rx.endocrine', 7)]),
  ('장에서 작용하는 약', [old('rx.endocrine', 9), old('rx.endocrine', 11)]),
  ('갑상샘 호르몬 보충', [old('rx.endocrine', 13)]),
  ('갑상샘 항진 치료', [old('rx.endocrine', 14), old('rx.endocrine', 15)]),
  ('간호 판단(기전과 별개)', [old('rx.endocrine', 6), old('rx.endocrine', 12)]),
 ], goal='혈당 약을 췌장 → 표적세포 → 간 → 콩팥 → 장의 작용 자리 순서로, 갑상샘 약을 호르몬 보충과 생성 억제로 따라가며 효과와 살필 것을 설명한다.'),

 # ------------------------------------------------------------------ 항암제 (R.P5)
 lesson('rx.anticancer', [
  ('세포주기', [old('rx.anticancer', 0), old('rx.anticancer', 1), old('rx.anticancer', 2)]),
  ('대사길항제', [old('rx.anticancer', 3), old('rx.anticancer', 7)]),
  ('알킬화제', [old('rx.anticancer', 4), old('rx.anticancer', 5)]),
  ('M기 약물', [old('rx.anticancer', 9)]),
  ('세포독성의 대가', [old('rx.anticancer', 8)]),
  ('병용', [old('rx.anticancer', 10)]),
  ('세포 밖 신호', [old('rx.anticancer', 11), old('rx.anticancer', 12)]),
  ('면역', [old('rx.anticancer', 13)]),
 ], goal='세포주기의 어느 단계·어느 분자를 겨누는지에서 출발해 암세포가 멈추는 길과 정상세포가 함께 다치는 까닭을 따라간다.'),

 # ------------------------------------------------------------------ 항균제 (R.P13)
 lesson('rx.antimicrobial', [
  ('왜 세균만', [old('rx.antimicrobial', 0)]),
  # STEP 08 REBUILD: 한 사슬에 한 기전만. 알레르기·복용 교육 같은 간호 문제는 기전 사슬에서 빼 마지막 '간호 판단' 묶음으로 옮겼다(문제·정답은 그대로).
  ('β-lactam', [old('rx.antimicrobial', 1)]),
  ('vancomycin', [old('rx.antimicrobial', 5)]),
  ('단백질 합성 억제제', [old('rx.antimicrobial', 6), old('rx.antimicrobial', 8)]),
  ('엽산 합성 억제제', [old('rx.antimicrobial', 10)]),
  ('DNA 복제 억제제', [old('rx.antimicrobial', 11)]),
  ('혐기균', [old('rx.antimicrobial', 12)]),
  ('내성', [old('rx.antimicrobial', 2), old('rx.antimicrobial', 13), old('rx.antimicrobial', 14)]),
  ('간호 판단(기전과 별개)', [old('rx.antimicrobial', 3), old('rx.antimicrobial', 7)]),
 ], goal='세균에만 있는 표적(세포벽·70S 리보솜·엽산 합성·DNA 복제 효소)에서 출발해 약이 세균을 멈추는 길과 내성이 생기는 까닭을 따라간다.'),
]
