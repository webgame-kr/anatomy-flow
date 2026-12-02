# STEP 06 신규 콘텐츠 원본: 간호술기(여성 유치도뇨) · 약물 작용(항고혈압제) · 병렬 기전(염증 반응)
# - 형식은 flow_lessons_src.py와 같다. 추가 칸: question(문제 종류), par(병렬 갈래 이름), ops(생리 상태 변화), hide(숨길 변수), ev(공통 이벤트)
# - 문제와 설명은 자료를 읽고 직접 썼다(문장을 옮기지 않음). ref = 자료 별칭 + PDF 쪽.
VES, NEP, ACE, HRT = 'fu.vessel_walls', 'fu.nephron', 'mol.ace', 'tis.cardiac_muscle'
SAG, BLA = 'fu.female_sagittal', 'fu.bladder_section'
CAP, MAST, NEU, MAC = 'fu.capillary_types', 'cell.mast_cell', 'cell.neutrophil', 'cell.macrophage'
SYN, BRO, B2R, ACHE, NMJ, NACHR = 'fu.synapse', 'fu.bronchiole_wall', 'mol.beta2_adrenergic', 'mol.acetylcholinesterase', 'fu.nmj', 'mol.nachr'
INC = '증가|증가한다|늘어난다|상승|올라간다|높아진다|빨라진다|increase'
DEC = '감소|감소한다|줄어든다|하강|내려간다|낮아진다|느려진다|decrease'


def ch(*rows, kind='choice', multi=False):
    """rows = (글자, 맞음, 까닭)"""
    return {'input': 'multi' if multi else 'choice', 'kind': kind, 'choices': [{'text': t, 'correct': bool(c), 'why': w} for t, c, w in rows]}


def order(items, why=None, kind='order'):
    return {'input': 'order', 'kind': kind, 'items': items, 'why': why or []}


def typing(kind):
    return {'input': 'typing', 'kind': kind}


PICK = {'input': 'pick', 'kind': 'structure'}
base = {'op': 'scenario_start', 'scenario_id': 'sc.baseline'}


def causal(changes, *mech):
    return {'op': 'causal_apply', 'changes': [{'var': v, 'delta': d} for v, d in changes], 'mechanisms': list(mech)}


LESSONS = [
 # ------------------------------------------------------------------ 간호술기
 dict(id='cl.urinary_catheter', mech='cl.urinary_catheter', title='여성 유치도뇨: 해부에서 삽입·관리까지', system='간호술기', subjects=['기본간호학', '해부학'], actor='marker', models=[SAG, BLA],
      goal='유치도뇨의 목적·금기·해부·순서·까닭·잘못했을 때의 결과·관리를 설명하고 순서를 정한다.',
      vars={'place': '바깥', 'sterile': '유지', 'balloon': '비어 있음'}, labels={'place': '도뇨관 끝', 'sterile': '무균 상태', 'balloon': '풍선'},
      limits='교재 절차의 학습용 요약이다. 실제 수행은 기관 지침과 최신 감염관리 지침을 따른다. 손·도구·환자 모델이 없어 구조와 위치만 보여 준다. 풍선 주입량과 도뇨관 굵기는 문제로 내지 않는다(자료 안에서 값이 다름).',
      clinical={'purpose': '소변을 계속 배출하고 관찰해야 할 때(교재의 목적 7가지)', 'contraindications': ['요도 손상이 의심될 때', '외요도구에 출혈이 있을 때'],
                'cautions': ['고무(라텍스) 알레르기 확인', '가능한 한 빨리 제거'], 'supplies': ['유치도뇨 세트', '멸균장갑', '멸균 공포', '소독솜', '윤활제', '증류수와 주사기', '소변주머니', '방수포', '고정 테이프'],
                'anatomy': ['외요도구', '질 입구', '요도', '방광목', '방광'], 'ordered_steps': ['무균 준비 → 소독 → 삽입 → 소변 확인 → 더 넣기 → 풍선 → 당겨 확인 → 고정', '소독은 대음순 → 소음순 → 요도, 위에서 아래로'],
                'flexible_steps': ['설명·사생활 보호·자세 준비의 세부 순서', '기록과 물품 정리'], 'assessment': ['소변 배출 여부·양·색', '요로감염 증상', '배액관 꼬임'],
                'safety_checks': ['대상자 확인', '풍선은 방광 안에서만 팽창', '소변주머니는 방광보다 낮게, 바닥에 닿지 않게'], 'end_condition': '소변 배출 확인, 고정·폐쇄식 배액 유지, 기록'},
      steps=[
       dict(a='소변 배출과 관찰', q='유치도뇨를 하는 까닭으로 맞는 것을 모두 고르세요.', r='계속 배뇨를 돕거나 소변을 관찰해야 하는 상황은?', e='소변을 계속 빼내거나 시간당 소변량을 봐야 할 때, 수술 때 방광을 비워 둘 때 유치도뇨를 한다. 편의를 위해 넣지 않는다.', h='계속·관찰', t='fu.bladder_section.lumen', ref=['R.F2 p86'],
            question=ch(('소변이 나오지 않는 대상자의 방광을 계속 비운다', 1, '요정체에서 방광을 비우는 것이 목적 중 하나다.'), ('중환자의 시간당 소변량을 정확히 잰다', 1, '소변량을 계속 재야 할 때 쓴다.'), ('간호사가 기저귀를 갈기 번거로울 때 쓴다', 0, '편의는 목적이 아니다. 오래 둘수록 감염 위험이 커진다.'), ('요도 손상이 의심될 때 먼저 넣어 확인한다', 0, '요도 손상이 의심되면 넣지 않는다(금기).'), multi=True)),
       dict(a='요도 손상 의심', q='도뇨관을 넣지 않고 먼저 보고해야 하는 상황은?', r='도뇨관이 손상을 더 키울 수 있는 상황은?', e='요도 손상이 의심되거나 외요도구에 피가 보이면 넣지 않고 의사에게 알린다.', h='피가 보인다', t='fu.female_sagittal.urethra', ref=['R.F2 p83'],
            question=ch(('골반을 다친 뒤 외요도구에 피가 보인다', 1, '요도 손상이 의심되므로 금기다.'), ('스스로 소변을 보지 못해 방광이 팽창했다', 0, '금기가 아니라 도뇨를 생각하는 상황이다.'), ('수술 중 소변량을 재야 한다', 0, '유치도뇨의 목적에 든다.'), kind='cause')),
       dict(a='고무 알레르기|라텍스 알레르기|고무알러지|라텍스알러지|latex allergy', q='삽입 전에 도뇨관 재질 때문에 꼭 물어봐야 할 것은?', r='고무 도뇨관이 위험할 수 있는 대상자의 특성은?', e='고무 제품에 알레르기가 있는지 확인하고 재질을 고른다.', h='재질', t='fu.female_sagittal.labium_majus', ref=['R.F2 p83']),
       dict(a='요도|urethra', q='[구조 찾기] 도뇨관이 지나가야 하는 관을 3D에서 누르세요.', r='[구조 찾기] 방광목에서 몸 밖으로 이어지는 관은?', e='여성 요도는 질 앞쪽에 있고 짧다.', h='질의 앞쪽', t='fu.female_sagittal.urethra', ref=['R.A19 p9', 'R.F2 p85'],
            question={**PICK, 'wrong': {'fu.female_sagittal.vagina': '질이다. 요도는 그 앞쪽에 있다.', 'fu.female_sagittal.rectum': '곧창자다. 가장 뒤쪽에 있다.'}}, ev=[dict(event='FOCUS_STRUCTURE', target='fu.female_sagittal.urethra')]),
       dict(a='무균 준비 순서', q='[술기 순서] 삽입 전 준비를 순서대로 누르세요.', r='[술기 순서] 세트를 연 뒤 무균 영역을 만드는 순서는?', e='손을 씻고 대상자를 확인해 설명한 다음 세트를 연다. 멸균장갑을 낀 뒤에 멸균 공포를 덮는다.', h='확인이 먼저, 멸균장갑은 세트를 연 뒤', t='fu.female_sagittal.labium_majus', v={'sterile': '준비됨'}, ref=['R.F2 p85', 'R.F2 p87'],
            question=order(['손을 씻고 대상자를 확인한다', '목적을 설명하고 사생활을 보호한다', '배횡와위로 눕히고 세트를 연다', '멸균장갑을 끼고 공포를 덮는다'], ['다른 사람에게 하는 실수와 교차감염을 막는다.', '협조를 얻고 불안을 줄인다.', '외요도구를 볼 수 있는 자세를 만든다.', '멸균 영역을 만든 뒤에는 멸균 물품만 닿게 한다.'], 'nursing_order')),
       dict(a='오염|오염된 손|오염되었다|오염됨|contaminated', q='음순을 벌린 손은 그때부터 어떤 상태로 봐야 할까요? (무균/오염)', r='음순을 벌린 손으로 멸균 물품을 만지면 안 되는 까닭은? 그 손의 상태는?', e='음순을 벌린 손은 오염된 것으로 보고, 놓지 않은 채 다른 손으로만 멸균 물품을 다룬다.', h='무균의 반대', t='fu.female_sagittal.labium_majus', v={'sterile': '한 손만 무균'}, ref=['R.F2 p85'], question=typing('rationale')),
       dict(a='외음부 소독 순서', q='[술기 순서] 외음부를 닦는 순서대로 누르세요.', r='[술기 순서] 세균을 요도 쪽으로 옮기지 않는 소독 순서는?', e='바깥에서 안쪽으로, 위에서 아래로 닦고 한 번 닦을 때마다 새 솜을 쓴다. 요도는 마지막에 깨끗한 솜으로 닦는다.', h='바깥 → 안쪽', t='fu.female_sagittal.labium_minus', ref=['R.F2 p85'],
            question=order(['양쪽 대음순', '양쪽 소음순', '요도'], ['바깥쪽부터 닦는다.', '안쪽으로 들어간다.', '도뇨관이 닿을 곳을 마지막에 닦는다.'], 'nursing_order')),
       dict(a='요도점막 자극 감소', q='도뇨관 끝에 윤활제를 바르는 까닭은?', r='윤활제가 막아 주는 문제는?', e='마찰을 줄여 요도 점막의 자극과 손상을 줄인다.', h='마찰', t='fu.female_sagittal.urethra', ref=['R.F2 p85'], u=['윤활제의 까닭은 교재 쪽에 짧게 나와 일반 간호 원리로 설명함'],
            question=ch(('마찰을 줄여 요도 점막 손상을 막는다', 1, '미끄럽게 해 점막이 덜 다친다.'), ('도뇨관을 소독한다', 0, '윤활제는 소독제가 아니다. 도뇨관은 이미 멸균되어 있다.'), ('풍선이 잘 부풀게 한다', 0, '풍선 팽창과는 관계없다.'), kind='rationale')),
       dict(a='심호흡|입으로 호흡|입으로 숨쉬기|호흡|깊은 호흡|deep breathing', q='삽입할 때 조임근이 이완되도록 대상자에게 시키는 것은?', r='힘을 빼고 긴장을 줄이려고 시키는 것은?', e='입으로 천천히 숨 쉬게 하면 긴장이 줄어 삽입이 쉬워진다.', h='숨', t='fu.bladder_section.external_sphincter_f', fx=[('scale', 'fu.bladder_section.external_sphincter_f', 1.15)], ref=['R.F2 p85']),
       dict(a='멸균 도뇨관으로 바꾼다', q='[잘못한 수행] 도뇨관이 질로 들어갔습니다. 어떻게 할까요?', r='[잘못한 수행] 질에 들어간 도뇨관을 다시 쓰면 생길 일을 생각해 고르세요.', e='질에 들어간 도뇨관은 오염되었다. 빼고 새 멸균 도뇨관으로 다시 한다. 그대로 요도에 넣으면 세균이 방광으로 들어갈 수 있다.', h='이미 오염되었다', t='fu.female_sagittal.vagina', v={'sterile': '다시 확보'}, fx=[('color', 'fu.female_sagittal.vagina', '#c45a5a')], ref=['R.F2 p87'],
            question=ch(('새 멸균 도뇨관으로 바꾸어 다시 삽입한다', 1, '오염된 도뇨관을 요도에 넣지 않는다.'), ('그 도뇨관을 빼서 바로 요도에 넣는다', 0, '질에 닿은 도뇨관은 오염되어 요로감염을 일으킬 수 있다.'), ('소변이 나올 때까지 더 밀어 넣는다', 0, '질에서는 소변이 나오지 않는다. 손상만 생길 수 있다.'), kind='find_error')),
       dict(a='소변이 나온다|소변|소변 배출|소변이 나옴|urine', q='도뇨관 끝이 방광에 닿았다는 것을 무엇으로 알까요?', r='도뇨관이 방광에 이른 것을 보여 주는 관찰은?', e='소변이 흘러나오면 끝이 방광에 이른 것이다.', h='흘러나온다', t='@fu.bladder_section.outlet', s='fu.bladder_section.neck', v={'place': '방광목 안쪽'}, ref=['R.F2 p85', 'R.F2 p87']),
       dict(a='더 넣은 뒤 풍선을 부풀린다', q='소변이 나왔습니다. 다음에 할 일은?', r='풍선이 요도에서 부풀지 않게 하려면 먼저 무엇을 해야 할까요?', e='소변이 나온 뒤 조금 더(2–4cm) 넣어 풍선이 방광 안에 놓이게 하고 증류수를 넣는다. 요도에서 부풀리면 요도가 다친다.', h='풍선의 위치', t='@fu.bladder_section.lumen', s='fu.bladder_section.lumen', v={'place': '방광 안', 'balloon': '방광 안에서 팽창'}, fx=[('pulse', 'fu.bladder_section.neck')], ref=['R.F2 p87'], ev=[dict(event='HIGHLIGHT_STRUCTURE', target='fu.bladder_section.internal_orifice', value=False)],
            question=ch(('2–4cm 더 넣은 뒤 풍선을 부풀린다', 1, '풍선이 방광 안에 완전히 들어간 뒤 부풀린다.'), ('그 자리에서 바로 풍선을 부풀린다', 0, '풍선이 요도에 걸려 요도가 다칠 수 있다.'), ('도뇨관을 조금 뺀 뒤 풍선을 부풀린다', 0, '풍선이 요도 안에서 부풀어 손상을 일으킨다.'), kind='result')),
       dict(a='삽입 뒤 순서', q='[술기 순서] 풍선을 부풀린 뒤의 순서를 누르세요.', r='[술기 순서] 빠지지 않는지 확인한 뒤 배액을 유지하는 순서는?', e='부드럽게 당겨 걸리는지 확인하고, 장갑을 벗고 손위생을 한 뒤 소변주머니와 이어 고정한다. 주머니는 방광보다 낮게 둔다.', h='확인 → 연결·고정 → 낮게', t='fu.bladder_section.neck', ref=['R.F2 p87'],
            question=order(['도뇨관을 부드럽게 당겨 걸리는지 확인한다', '장갑을 벗고 손위생을 한다', '소변주머니와 이어 넓적다리 안쪽에 고정한다', '소변주머니를 방광보다 낮게 건다'], ['풍선이 방광목에 걸려야 빠지지 않는다.', '오염된 장갑으로 다른 물품을 만지지 않는다.', '여성은 넓적다리 안쪽에 고정해 당김을 막는다.', '소변이 거꾸로 흐르지 않는다.'], 'nursing_order')),
       dict(a='소변 역류', q='소변주머니를 방광보다 높게 두면 생기는 일은?', r='주머니의 높이가 감염과 이어지는 까닭은?', e='주머니가 높으면 소변이 방광으로 거꾸로 흘러 세균이 들어갈 수 있다.', h='거꾸로', t='@fu.bladder_section.stretch', s='fu.bladder_section.mucosa', ref=['R.F2 p84', 'R.F2 p87'],
            question=ch(('소변이 방광으로 거꾸로 흘러 감염 위험이 커진다', 1, '중력 때문에 역류한다.'), ('소변이 더 빨리 나온다', 0, '높으면 흐르지 않거나 거꾸로 흐른다.'), ('풍선이 저절로 빠진다', 0, '주머니 높이와 풍선은 관계없다.'), kind='result')),
       dict(a='잘못된 관리 찾기', q='[잘못된 수행 찾기] 폐쇄식 배액을 유지하는 대상자에게 잘못한 것을 모두 고르세요.', r='[잘못된 수행 찾기] 감염 위험을 키우는 관리는?', e='배액관을 분리하면 폐쇄식 배액이 깨지고, 주머니가 바닥에 닿으면 오염된다. 관찰·수분 섭취·회음부 간호는 계속한다.', h='열림·오염', t='fu.bladder_section.external_orifice_f', ref=['R.F2 p84', 'R.F2 p89'],
            question=ch(('소변을 비울 때마다 도뇨관과 배액관을 분리한다', 1, '잘못이다. 이음새가 열려 세균이 들어간다.'), ('소변주머니를 바닥에 내려놓는다', 1, '잘못이다. 주머니와 배출구가 오염된다.'), ('배액관이 꼬이지 않았는지 살핀다', 0, '올바른 관리다. 막히면 방광이 팽창한다.'), ('회음부 간호를 한다', 0, '올바른 관리다. 교재는 하루 두 번을 제시한다.'), multi=True, kind='find_error')),
       dict(a='요로감염|요로 감염|uti|urinary tract infection', q='유치도뇨 중 열·혼탁한 소변·아랫배 불편감이 있을 때 먼저 의심할 합병증은?', r='도뇨관을 오래 둘수록 커지는 위험은?', e='요로감염 증상을 사정하고, 필요 없어지면 가능한 한 빨리 제거한다.', h='감염', t='fu.bladder_section.mucosa', fx=[('color', 'fu.bladder_section.mucosa', '#d06a5a')], ref=['R.F2 p89', 'R.F2 p84']),
       dict(a='자가배뇨 확인|자가배뇨|스스로 배뇨|자연배뇨|소변을 보는지|voiding', q='[종료 조건] 도뇨관을 뺀 뒤 8시간 안에 꼭 확인할 것은?', r='[종료 조건] 제거 뒤 요정체를 찾으려면 무엇을 확인할까요?', e='제거 뒤 8시간 안에 스스로 소변을 보지 못하면 의사에게 알린다.', h='스스로', t='@fu.bladder_section.outlet', s='fu.bladder_section.neck', v={'place': '제거됨', 'balloon': '뺌'}, ref=['R.F2 p91']),
      ]),
 # ------------------------------------------------------------------ 약물 작용
 dict(id='rx.antihypertensive', mech='rx.antihypertensive', title='항고혈압제 작용: 심장·혈관·콩팥에서', system='약리', subjects=['약리학', '생리학', '성인간호학'], actor='nutrient', models=[HRT, VES, NEP, ACE],
      goal='계열별 작용 부위와 혈압이 변하는 경로, 반사 반응과 부작용을 인과로 설명한다.',
      vars={'drug': '없음'}, labels={'drug': '지금 약물 계열'},
      limits='약물마다 기준 상태에서 다시 시작하는 교육용 방향 모델이다. 용량·농도·실제 혈압 수치를 계산하지 않는다. 혈관을 넓히는 약에서 모델이 평균동맥압을 "방향 혼합"으로 두는 것은 저항 감소와 박출량 증가가 함께 일어나기 때문이며, 자료의 최종 결과(혈압 하강)는 설명에 따로 적었다. 1차 선택약 순위는 자료와 최신 지침이 달라 문제로 내지 않는다.',
      physiology={'model': 'content/physiology/cardiovascular-model.json', 'visual_bindings': False, 'context': 'mechanism', 'scenario': 'sc.baseline',
                  'monitor': ['heart_rate', 'contractility', 'cardiac_output', 'systemic_vascular_resistance', 'mean_arterial_pressure', 'renin_activity', 'angiotensin_ii', 'aldosterone', 'sodium_reabsorption', 'blood_volume'],
                  'graph': ['mean_arterial_pressure', 'heart_rate', 'systemic_vascular_resistance', 'blood_volume'], 'observe': {'scenarios': ['sc.baseline', 'sc.bp_drop'], 'loops': ['fb.baroreflex', 'fb.raas']},
                  'mechanism_note': '약물마다 기준 상태로 되돌린 뒤 작용 부위 하나만 바꿉니다.'},
      steps=[
       dict(a='혈압의 기본변수', q='혈압을 정하는 기본변수를 모두 고르세요.', r='항고혈압제가 노릴 수 있는 세 가지 변수는?', e='심박출량·혈액량·혈류 저항이 혈압을 정한다. 항고혈압제는 이 중 하나 이상을 낮춘다.', h='셋', t='fu.vessel_walls.arteriole_media', ref=['R.P9 p4'],
            question=ch(('심박출량', 1, '많이 내보낼수록 혈압이 오른다.'), ('혈액량', 1, '차 있는 양이 많을수록 오른다.'), ('혈류에 대한 저항', 1, '세동맥이 좁을수록 오른다.'), ('체온', 0, '기본변수가 아니다.'), multi=True)),
       dict(a=DEC, q='[방향 예측] β₁ 수용체를 막으면 심박수는?', r='[방향 예측] 교감신경의 심장 자극을 막았을 때 심박수는?', e='β차단제는 심장 β₁ 수용체를 막아 심박수와 수축력을 낮춘다. 심박출량이 줄어 혈압이 내려가는 방향이다.', h='교감신경의 반대', t='tis.cardiac_muscle.capillaries', v={'drug': 'β차단제(심장)'}, fx=[('pulse', 'tis.cardiac_muscle.cells_cardiomyocyte')], ops=[base, causal([('beta1_heart', -1)], 'ans', 'core')], hide=['heart_rate', 'contractility', 'cardiac_output', 'mean_arterial_pressure'], ref=['R.P9 p18', 'R.PA p2'], question=typing('direction')),
       dict(a='레닌|renin', q='β차단제가 콩팥 β₁ 수용체도 막으면 분비가 줄어드는 효소는?', r='β차단제가 RAAS에도 영향을 주는 길의 첫 물질은?', e='콩팥의 β₁ 수용체는 레닌 분비를 일으킨다. 막으면 레닌이 줄어 이후 단계도 줄어든다.', h='RAAS의 시작', t='fu.nephron.afferent_0', v={'drug': 'β차단제(콩팥)'}, ops=[base, causal([('beta1_jg', -1)], 'ans_renal')], hide=['renin_activity'], ref=['R.PA p2'], question=typing('structure')),
       dict(a='안지오텐신 I이 II로 바뀌는 단계', q='ACE 억제제가 막는 단계는?', r='이 분자를 억제하면 멈추는 변환은?', e='ACE 억제제는 안지오텐신 I이 II로 바뀌는 것을 막아 안지오텐신 II를 낮춘다.', h='전환효소', t='mol.ace.ribbon_A', v={'drug': 'ACE 억제제'}, fx=[('pulse', 'mol.ace.ligands'), ('fade', 'mol.ace.surface', 0.35)], ops=[base, causal([('ace_activity', -1), ('angiotensin_ii', -1)], 'raas')], hide=['angiotensin_ii', 'aldosterone', 'systemic_vascular_resistance'], ref=['R.P9 p22', 'R.P9 p19'], ev=[dict(event='FOCUS_STRUCTURE', target='mol.ace.ribbon_A')],
            question=ch(('안지오텐신 I → 안지오텐신 II', 1, '전환효소(ACE)가 하는 일이다.'), ('안지오텐시노겐 → 안지오텐신 I', 0, '레닌이 하는 일이다.'), ('알도스테론의 수용체 결합', 0, '알도스테론 길항제가 막는다.'), ('안지오텐신 II의 AT₁ 결합', 0, 'ARB가 막는다.'))),
       dict(a='브라디키닌 증가', q='[원인 추론] ACE 억제제를 먹고 마른기침이 생기는 까닭은?', r='[원인 추론] ACE가 억제되면 함께 쌓이는 물질과 증상은?', e='같은 효소가 브라디키닌을 분해하므로, 억제하면 브라디키닌이 늘어 마른기침·혈관부종이 생길 수 있다.', h='분해가 안 된다', t='mol.ace.ligands', ref=['R.P9 p22'], u=['자료는 브라디키닌 증가와 기침을 같은 쪽에 적으며, 둘의 직접 인과는 일반 약리로 설명함'],
            question=ch(('브라디키닌이 분해되지 않고 늘어난다', 1, 'ACE(키나아제 II)가 억제되어 쌓인다.'), ('칼륨이 낮아진다', 0, 'ACE 억제제는 고칼륨혈증 쪽이다.'), ('기관지 β₂ 수용체가 막힌다', 0, '비선택 β차단제에서 생각할 일이다.'), kind='cause')),
       dict(a='at1 수용체|at1수용체|at1|안지오텐신 수용체|at1 receptor', q='ARB가 안지오텐신 II의 결합을 막는 수용체는? (영문·숫자)', r='마른기침 없이 안지오텐신 II의 작용을 막으려면 어느 수용체를 막을까요?', e='ARB는 AT₁ 수용체를 막아 혈관을 넓힌다. 브라디키닌을 늘리지 않아 마른기침이 나타나지 않는다.', h='angiotensin 1형', t='fu.vessel_walls.arteriole_media', v={'drug': 'ARB'}, fx=[('scale', 'fu.vessel_walls.arteriole_media', 1.12), ('scale', 'fu.vessel_walls.arteriole_intima', 1.12)], ops=[base, causal([('at1_vessel', -1)], 'raas')], hide=['systemic_vascular_resistance'], ref=['R.P9 p24'], question=typing('type_en')),
       dict(a=INC, q='[방향 예측] 알도스테론 길항제(spironolactone)를 쓰면 혈중 칼륨은?', r='[방향 예측] 나트륨은 나가고 칼륨은 남는다면 혈중 칼륨은?', e='알도스테론 수용체를 막으면 나트륨·물은 배설되고 칼륨은 남아 고칼륨혈증이 생길 수 있다.', h='칼륨이 남는다', t='fu.nephron.collecting_duct', v={'drug': '알도스테론 길항제'}, ops=[base, causal([('mr_tubule', -1)], 'raas', 'core')], hide=['sodium_reabsorption', 'blood_volume', 'mean_arterial_pressure'], ref=['R.P9 p26', 'R.P9 p16'], question=typing('direction')),
       dict(a='먼쪽세관|원위세뇨관|먼쪽곱슬세관|원위곡세뇨관|distal tubule|distal convoluted tubule', q='[구조 찾기] thiazide가 Na⁺ 재흡수를 막는 세관을 3D에서 누르거나 이름을 쓰세요.', r='[구조 찾기] thiazide의 작용 부위는?', e='thiazide는 먼쪽(원위)세관에서 Na⁺ 재흡수를 억제해 나트륨과 물의 배설을 늘린다.', h='헨레고리 다음', t='fu.nephron.dct_0', v={'drug': 'thiazide 이뇨제'}, ops=[base, causal([('sodium_reabsorption', -1)], 'raas', 'core')], hide=['sodium_reabsorption', 'blood_volume', 'mean_arterial_pressure'], ref=['R.P9 p15'],
            question={**PICK, 'wrong': {'fu.nephron.tal_0': '굵은오름다리다. 고리(loop) 이뇨제의 부위다.', 'fu.nephron.pct_0': '토리쪽세관이다.', 'fu.nephron.collecting_duct': '집합관이다. 칼륨보존 이뇨제의 부위에 든다.'}}),
       dict(a='헨레고리|헨레고리 오름다리|굵은오름다리|헨레고리상행각|상행각|loop of henle|thick ascending limb', q='furosemide 같은 고리(loop) 이뇨제가 작용하는 콩팥단위의 부위는?', r='thiazide보다 강하고 짧게 작용하는 이뇨제의 작용 부위는?', e='고리 이뇨제는 헨레고리 오름다리에서 나트륨·물의 재흡수를 억제한다.', h='이름에 있다', t='fu.nephron.tal_0', v={'drug': '고리 이뇨제'}, ops=[base, causal([('sodium_reabsorption', -1)], 'raas', 'core')], hide=['sodium_reabsorption', 'blood_volume'], ref=['R.AS1 p52', 'R.P9 p16']),
       dict(a='칼슘통로|칼슘 통로|칼슘이온통로|칼슘이온 통로|calcium channel', q='amlodipine·nifedipine이 혈관 민무늬근육에서 막는 통로는?', r='세동맥의 민무늬근육이 수축하지 못하게 하려면 어느 통로를 막을까요?', e='칼슘 통로를 막으면 세동맥 민무늬근육이 이완해 저항이 낮아진다.', h='Ca²⁺', t='fu.vessel_walls.arteriole_media', v={'drug': '칼슘통로차단제'}, fx=[('scale', 'fu.vessel_walls.arteriole_media', 1.2), ('scale', 'fu.vessel_walls.arteriole_intima', 1.2), ('scale', 'fu.vessel_walls.arteriole_adventitia', 1.15)], ops=[base, causal([('systemic_vascular_resistance', -1)], 'raas')], hide=['systemic_vascular_resistance'], ref=['R.P9 p28', 'R.AS1 p52']),
       dict(a=INC, q='[되먹임 예측] nifedipine으로 혈압이 떨어지면 심박수는?', r='[되먹임 예측] 혈압이 떨어져 압력수용체 반사가 켜지면 심박수는?', e='압력수용체 반사로 교감신경이 켜져 심박수가 오른다(반사성 빈맥). nifedipine은 심장을 거의 억제하지 않아 상쇄되지 않는다.', h='반사', t='tis.cardiac_muscle.capillaries', v={'drug': 'nifedipine + 압력수용체 반사'}, fx=[('pulse', 'tis.cardiac_muscle.cells_cardiomyocyte')], ops=[base, causal([('mean_arterial_pressure', -1)], 'baroreflex', 'ans')], hide=['heart_rate', 'contractility', 'systemic_vascular_resistance'], ref=['R.P9 p33'], question=typing('direction')),
       dict(a='심장 억제가 반사를 상쇄', q='[비교] verapamil에서는 nifedipine과 달리 심박수가 크게 달라지지 않는 까닭은?', r='[비교] 두 약은 모두 혈압을 낮춘다. 심박수가 다른 까닭은?', e='verapamil은 심장의 칼슘 통로도 막는다. 직접 억제와 반사성 자극이 서로 상쇄된다.', h='직접 작용과 반사 작용', t='tis.cardiac_muscle.capillaries', v={'drug': 'verapamil'}, ref=['R.P9 p31', 'R.P9 p33'],
            question=ch(('심장도 직접 억제해 반사성 자극과 상쇄된다', 1, '직접 작용과 간접 작용이 상쇄된다.'), ('압력수용체 반사가 일어나지 않는다', 0, '반사는 일어난다. 상쇄될 뿐이다.'), ('혈관을 넓히지 않는다', 0, '말초 세동맥도 넓힌다.'), kind='compare')),
       dict(a='고칼륨혈증 주의 약물', q='고칼륨혈증을 살펴야 하는 약을 모두 고르세요.', r='콩팥에서 칼륨이 남는 쪽으로 작용하는 약은?', e='ACE 억제제·ARB·알도스테론 길항제는 칼륨이 오르는 쪽, thiazide·고리 이뇨제는 내려가는 쪽이다.', h='알도스테론이 약해지면', t='fu.nephron.collecting_duct', ref=['R.P9 p22', 'R.P9 p26', 'R.AS1 p51'],
            question=ch(('ACE 억제제', 1, '알도스테론이 줄어 칼륨이 남는다.'), ('ARB', 1, '부작용에 고칼륨혈증이 있다.'), ('알도스테론 길항제', 1, '칼륨이 정체된다.'), ('thiazide 이뇨제', 0, '저칼륨혈증을 살핀다.'), ('고리 이뇨제', 0, '저칼륨혈증과 이독성을 살핀다.'), multi=True, kind='compare')),
       dict(a='잘못된 복약 설명', q='[잘못된 수행 찾기] 환자 교육에서 잘못된 것은?', r='[잘못된 수행 찾기] 반동을 일으킬 수 있는 설명은?', e='β차단제는 갑자기 끊지 않고 의료진과 상의해 서서히 줄인다(자료는 2–3주에 걸쳐 감량).', h='갑자기', t='tis.cardiac_muscle.capillaries', v={'drug': '복약 교육'}, ref=['R.P9 p18', 'R.P9 p22', 'R.AS1 p52'],
            question=ch(('혈압이 좋아지면 β차단제를 스스로 바로 끊어도 된다고 설명한다', 1, '잘못이다. 점차 줄여야 한다.'), ('ACE 억제제를 먹고 마른기침이 계속되면 알리라고 한다', 0, '맞는 설명이다.'), ('이뇨제를 먹는 동안 근육 무력감·불규칙한 맥박을 살피라고 한다', 0, '맞는 설명이다. 저칼륨혈증을 찾는다.'), kind='find_error')),
      ]),
 # ------------------------------------------------------------------ STEP 08-A1 약리: 자율신경계 약물
 # 근거: 약리학 7주차 자율신경계 약물(R.P7), 자율신경 기관별·수용체별 표(R.PA). 문장은 직접 씀.
 # 방광 배뇨근 이완 수용체(β2 vs β3)는 두 자료가 달라 문제로 내지 않는다(SOURCE_CONFLICT_REPORT C9).
 dict(id='rx.autonomic', mech='rx.autonomic', title='자율신경계 약물: 수용체를 알면 약이 보인다', system='약리', subjects=['약리학', '생리학'], actor='nerve_signal', models=[SYN, HRT, BRO, B2R, VES, BLA, ACHE, NMJ, NACHR],
      goal='약물이 붙는 수용체, 그 수용체의 평상시 반응, 약이 그 반응을 늘리는지 줄이는지로 자율신경계 약물의 효과와 부작용을 추론한다.',
      vars={'drug': '없음'}, labels={'drug': '지금 약물'},
      limits='수용체 위치와 반응 방향만 다루는 교육용 개념이다. 용량·농도·작용 시간을 계산하지 않는다. 시냅스·신경근접합부·세포 모형은 교육용 개념 모형이고, 수용체·효소 분자는 실험 구조이지만 약물이 붙은 상태를 보여 주지는 않는다. 눈 근육 모형이 없어 눈 반응은 문제 글로만 다룬다.',
      steps=[
       dict(a='약 이해 3요소', q='말초신경계 약물을 이해하려면 알아야 할 세 가지를 모두 고르세요.', r='어떤 자율신경 약물이든 효과를 추론하려면 필요한 정보는?', e='약이 붙는 수용체의 종류, 그 수용체가 평상시 켜질 때의 반응, 약이 그 반응을 늘리는지 줄이는지를 알면 효과와 부작용을 거의 추론할 수 있다.', h='수용체에서 시작', t='fu.synapse.psd', fx=[('pulse', 'fu.synapse.receptors')], ref=['R.P7 p4'],
            question=ch(('약이 작용하는 수용체의 종류', 1, '어디에 붙는지가 출발점이다.'), ('그 수용체가 평상시 활성화될 때의 반응', 1, '정상 반응을 알아야 약의 효과를 예측한다.'), ('약이 수용체 작용을 늘리는지 줄이는지', 1, '작용제인지 길항제인지다.'), ('약의 상품명', 0, '이름만으로는 작용을 알 수 없다.'), multi=True)),
       dict(a='시냅스 전달 순서', q='신경 약물이 끼어들 수 있는 시냅스 전달 단계를 순서대로 누르세요.', r='전달물질이 만들어져 작용이 끝나기까지의 순서는?', e='합성 → 저장 → 방출 → 수용체 결합 → 종료(재흡수·분해) 순서다. 약은 이 가운데 어느 단계든 바꿀 수 있다.', h='만들고, 담고, 내보낸다', t='fu.synapse.presynaptic_terminal', fx=[('pulse', 'fu.synapse.synaptic_vesicles')], ref=['R.P7 p3'],
            question=order(['전달물질 합성', '소포에 저장', '시냅스 틈으로 방출', '수용체 결합', '전달 종료'], ['신경 종말에서 전구물질로 만든다.', '소포에 담아 둔다.', '자극이 오면 내보낸다.', '시냅스 뒤 수용체에 붙어 반응을 일으킨다.', '재흡수되거나 분해되어 끝난다.'])),
       dict(a='콜린 수용체', q='아세틸콜린에 반응하는 수용체의 주요 하위유형을 모두 고르세요.', r='ACh가 전달물질인 이음부의 수용체는?', e='콜린 수용체에는 니코틴 N, 니코틴 M, 무스카린이 있다. 알파·베타는 에피네프린·노르에피네프린에 반응하는 아드레날린 수용체다.', h='셋', t='mol.nachr.ribbon_A', fx=[('fade', 'mol.nachr.surface', 0.35)], ref=['R.P7 p13'],
            question=ch(('니코틴 N', 1, '자율신경 신경절·부신속질에 있다.'), ('니코틴 M', 1, '신경근접합부(뼈대근육)에 있다.'), ('무스카린', 1, '부교감신경이 닿는 기관에 있다.'), ('베타1', 0, '노르에피네프린·에피네프린에 반응하는 아드레날린 수용체다.'), multi=True)),
       dict(a=INC, q='[방향 예측] 심장의 베타1 수용체를 활성화하면 심박수는?', r='[방향 예측] 교감신경이 심장을 자극할 때 심박수는?', e='베타1 활성화는 심박수·수축력·방실결절 전도를 높여 심박출량을 늘린다. 그래서 심장 기능을 되살리는 데 쓰이고, 지나치면 빈맥·부정맥·협심증이 생긴다.', h='싸움-도피', t='tis.cardiac_muscle.capillaries', v={'drug': '베타1 작용'}, fx=[('pulse', 'tis.cardiac_muscle.cells_cardiomyocyte')], ref=['R.PA p2', 'R.P7 p37'], question=typing('direction')),
       dict(a='β2|베타2|베타 2|beta2|beta 2|b2|β 2', q='천식 발작 때 기관지를 넓히려면 활성화할 아드레날린 수용체는? (하위유형까지)', r='기관지 민무늬근을 이완시키는 교감신경 수용체는?', e='베타2 수용체가 켜지면 기관지가 이완해 넓어진다. 같은 수용체가 뼈대근육에도 있어 가장 흔한 부작용은 떨림이다.', h='심장은 1번', t='fu.bronchiole_wall.smooth_muscle_layer', v={'drug': '베타2 작용'}, fx=[('scale', 'fu.bronchiole_wall.smooth_muscle_layer', 1.1)], ref=['R.PA p2', 'R.P7 p37'], question=typing('type_en')),
       dict(a='뼈대근육 떨림', q='[원인 추론] 이 분자에 작용하는 약을 흡입한 환자가 손 떨림을 호소합니다. 까닭은?', r='[원인 추론] 기관지 확장약의 흔한 부작용이 근육에서 나타나는 까닭은?', e='이 수용체는 기관지뿐 아니라 뼈대근육에도 있어, 켜지면 근육 수축이 강해져 떨림이 생긴다. 당뇨병 환자에게는 간의 글리코겐 분해로 혈당이 오를 수 있다.', h='같은 수용체가 다른 곳에도', t='mol.beta2_adrenergic.ligands', fx=[('pulse', 'mol.beta2_adrenergic.ligands'), ('fade', 'mol.beta2_adrenergic.surface', 0.35)], ref=['R.P7 p37', 'R.PA p2'],
            question=ch(('뼈대근육의 같은 수용체도 켜져 수축이 강해진다', 1, '떨림이 가장 흔한 부작용이다.'), ('심장 무스카린 수용체가 막힌다', 0, '이 약은 무스카린 수용체에 작용하지 않는다.'), ('신경근접합부의 니코틴 M 수용체가 막힌다', 0, '막히면 떨림이 아니라 이완마비가 된다.'), kind='cause')),
       dict(a=DEC, q='[되먹임 예측] 알파1 작용제로 세동맥이 수축해 혈압이 오르면 심박수는?', r='[되먹임 예측] 혈관 수축으로 혈압이 오를 때 압력수용기 반사가 심박수를 바꾸는 방향은?', e='알파1이 세동맥을 수축시켜 혈압이 오르면 압력수용기 반사가 심박수를 낮춘다(반사 서맥).', h='반사', t='fu.vessel_walls.arteriole_media', v={'drug': '알파1 작용'}, fx=[('scale', 'fu.vessel_walls.arteriole_media', 0.9), ('scale', 'fu.vessel_walls.arteriole_intima', 0.9)], ref=['R.P7 p36', 'R.PA p2'], question=typing('direction')),
       dict(a='배뇨근|방광배뇨근|방광 배뇨근|detrusor', q='[구조 찾기] 무스카린 작용제(bethanechol)가 소변 정체를 풀려고 수축시키는 근육을 3D에서 누르거나 이름을 쓰세요.', r='[구조 찾기] 부교감신경이 배뇨를 일으킬 때 수축하는 방광의 근육은?', e='무스카린 수용체가 켜지면 방광 배뇨근이 수축하고 속요도조임근이 이완해 소변이 나간다. bethanechol은 이 작용으로 소변 정체에 쓰인다.', h='방광 벽의 민무늬근육', t='fu.bladder_section.detrusor', v={'drug': 'bethanechol'}, fx=[('pulse', 'fu.bladder_section.detrusor')], ref=['R.P7 p21', 'R.PA p3'],
            question={**PICK, 'wrong': {'fu.bladder_section.internal_sphincter': '속요도조임근이다. 무스카린 자극에는 오히려 이완한다.', 'fu.bladder_section.trigone': '방광삼각이다. 알파1 수용체가 있는 곳이다.', 'fu.bladder_section.external_sphincter_f': '바깥요도조임근은 뼈대근육이다.'}}),
       dict(a='bethanechol 주의 대상', q='bethanechol을 주기 전에 특히 확인해야 할 환자를 모두 고르세요.', r='무스카린 수용체를 켜는 약이 위험할 수 있는 상태는?', e='기관지를 수축시켜 천식을 악화시키고, 배뇨근을 수축시켜 요로가 막힌 환자에게 해롭다. 위장관이 물리적으로 막혀 있으면 쓰지 않는다. 갑상샘 과다증 환자는 심박장애가 생길 수 있다.', h='수축시키면 안 되는 곳', t='fu.bladder_section.lumen', v={'drug': 'bethanechol'}, ref=['R.P7 p21', 'R.P7 p22'],
            question=ch(('천식', 1, '기관지 무스카린 수용체가 켜져 수축한다.'), ('요로가 막힌 환자', 1, '배뇨근 수축으로 요로 압력이 오른다.'), ('위장관이 물리적으로 막힌 환자', 1, '사용하지 않는다.'), ('수술 후 소변이 나오지 않지만 요로는 막히지 않은 환자', 0, '이 약을 쓰는 대상이다.'), multi=True, kind='compare')),
       dict(a=INC, q='[방향 예측] 무스카린 길항제 atropine을 주면 심박수는?', r='[방향 예측] 심장의 부교감 자극을 막았을 때 심박수는?', e='atropine은 무스카린 수용체를 경쟁적으로 막아 심박수를 높인다. 그래서 서맥 치료에 쓰이고, 부작용으로 빈맥이 나타난다.', h='브레이크를 뗀다', t='tis.cardiac_muscle.capillaries', v={'drug': 'atropine'}, fx=[('pulse', 'tis.cardiac_muscle.cells_cardiomyocyte')], ref=['R.P7 p23', 'R.P7 p24'], question=typing('direction')),
       dict(a='atropine 부작용', q='atropine의 부작용으로 맞는 것을 모두 고르세요.', r='무스카린 수용체가 막혔을 때 나타나는 증상은?', e='침·땀 분비가 줄어 입이 마르고 땀이 줄며, 동공이 커지고 초점이 흐려지고, 빈맥·소변 정체가 생긴다. 축동·설사·침 과다는 반대로 무스카린이 지나치게 켜졌을 때다.', h='마르고, 막히고, 빨라진다', t='tis.cardiac_muscle.capillaries', v={'drug': 'atropine'}, ref=['R.P7 p24'],
            question=ch(('구강건조', 1, '침샘 분비가 줄어든다.'), ('소변 정체', 1, '배뇨근 긴장이 줄어든다.'), ('빈맥', 1, '심장의 부교감 억제가 풀린다.'), ('축동(동공 수축)', 0, '무스카린 자극의 반응이다. atropine은 동공을 키운다.'), ('설사', 0, '무스카린 자극의 반응이다. atropine은 위장관 운동을 줄인다.'), multi=True)),
       dict(a='분해 효소가 묶여 ACh가 남는다', q='[원인 추론] 중증 근무력증 환자에게 neostigmine을 주면 근력이 좋아지는 까닭은?', r='[원인 추론] 이 효소가 억제되면 신경근접합부에서 일어나는 일은?', e='neostigmine은 이 효소(콜린에스터분해효소)에 붙어 천천히 분해되므로, 그동안 아세틸콜린을 분해할 효소가 줄어 아세틸콜린이 더 오래 남아 수용체를 활성화한다.', h='분해가 늦어진다', t='mol.acetylcholinesterase.ligands', v={'drug': 'neostigmine'}, fx=[('pulse', 'mol.acetylcholinesterase.ligands'), ('fade', 'mol.acetylcholinesterase.surface', 0.35)], ref=['R.P7 p26', 'R.P7 p27'],
            question=ch(('효소가 약에 묶여 아세틸콜린이 덜 분해된다', 1, '아세틸콜린이 쌓여 수용체를 더 활성화한다.'), ('니코틴 M 수용체를 직접 막는다', 0, '이는 신경근육 차단제의 작용이다.'), ('아세틸콜린 합성을 늘린다', 0, '합성이 아니라 분해 단계에 작용한다.'), kind='cause')),
       dict(a='의식과 통증은 그대로', q='[잘못된 수행 찾기] 경쟁(비탈분극) 신경근육 차단제를 쓰는 환자 간호에서 잘못된 생각은?', r='[잘못된 수행 찾기] 뇌로 들어가지 못하는 근이완제에 대한 오해는?', e='이 약은 운동종판의 니코틴 M 수용체를 막아 이완마비를 일으키지만 혈액뇌장벽을 건너지 못한다. 완전히 마비돼도 의식과 통증 지각은 그대로이므로 진정·진통을 따로 고려하고, 호흡정지를 대비해야 한다.', h='뇌에는 닿지 않는다', t='fu.nmj.junctional_folds', v={'drug': '신경근육 차단제'}, fx=[('pulse', 'fu.nmj.junctional_folds')], ref=['R.P7 p31'],
            question=ch(('마비되었으니 환자는 아픔을 느끼지 못한다고 여긴다', 1, '잘못이다. 의식·통증 지각은 약해지지 않는다.'), ('호흡이 멈출 수 있어 호흡 보조를 준비한다', 0, '맞는 생각이다. 유해효과에 호흡정지가 있다.'), ('혈압이 떨어질 수 있음을 살핀다', 0, '맞는 생각이다. 일부 약은 혈압을 낮춘다.'), kind='find_error')),
       dict(a='propranolol', q='[비교] 천식 환자에게 고혈압 약으로 베타 차단제를 써야 한다면 더 피해야 할 약은?', r='[비교] 베타1과 베타2를 모두 막는 1세대 베타 차단제는?', e='propranolol은 베타1·베타2를 모두 막아 기관지 수축을 일으킬 수 있다. metoprolol은 보통 용량에서 베타1을 선택적으로 막아 기관지 수축 가능성이 낮다.', h='1세대', t='fu.bronchiole_wall.smooth_muscle_layer', v={'drug': '베타 차단제 비교'}, ref=['R.P7 p48', 'R.P7 p49', 'R.P7 p50'], u=['자료 p50의 약물명 표기(Metaprolol)는 metoprolol의 오기로 보고 표준 표기를 씀'],
            question=ch(('propranolol', 1, '비선택적이라 기관지의 베타2도 막는다.'), ('metoprolol', 0, '심장 선택적이라 기관지 영향이 적다.'), kind='compare')),
       dict(a='첫 투여 실신', q='[잘못된 수행 찾기] prazosin을 처음 먹는 환자 교육에서 잘못된 것은?', r='[잘못된 수행 찾기] 알파1 차단제 첫 투여 때 위험한 설명은?', e='prazosin은 알파1을 막아 혈관을 넓히므로 첫 투여 뒤 기립 저혈압으로 의식을 잃을 수 있다. 첫 용량을 적게 해 서서히 늘리고, 잠자기 직전에 먹고, 먹은 뒤 한동안 운전 같은 위험한 일을 피한다.', h='처음 먹은 날', t='fu.vessel_walls.vein_media', v={'drug': 'prazosin'}, ref=['R.P7 p44', 'R.P7 p45'],
            question=ch(('첫 알을 먹고 바로 운전해도 된다고 설명한다', 1, '잘못이다. 먹은 뒤 한동안 위험한 활동을 피한다.'), ('잠자기 직전에 첫 알을 먹게 한다', 0, '맞는 설명이다.'), ('누웠다가 천천히 일어나라고 한다', 0, '맞는 설명이다. 기립 저혈압을 줄인다.'), kind='find_error')),
      ]),
 # ------------------------------------------------------------------ 병렬 기전
 dict(id='mx.inflammation', mech='mx.inflammation', title='염증 반응: 혈관반응과 세포반응이 함께', system='면역·병태', subjects=['성인간호학', '미생물학', '병태생리학'], actor='wbc', models=[MAST, CAP, NEU, MAC],
      goal='손상 뒤 혈관반응과 세포반응이 나란히 일어나 포식작용으로 모이는 과정을 설명한다.',
      vars={'vessel': '일시 수축', 'fluid': '혈관 안', 'cell': '혈관 안'}, labels={'vessel': '미세혈관', 'fluid': '장액·혈장단백', 'cell': '백혈구'},
      limits='세포 수·시간을 계산하지 않는다. 두 갈래는 실제로 함께 일어나며, 학습에서는 어느 쪽부터 풀어도 된다. 연속모세혈관 모형은 정상 구조이며 손상된 혈관을 따로 만든 것이 아니다.',
      steps=[
       dict(a='히스타민|histamine', q='조직이 손상되면 비만세포의 과립에서 나와 혈관을 넓히는 물질은?', r='혈관이 잠깐 수축한 뒤 넓어지게 하는 대표 화학매개물질은?', e='손상 뒤 히스타민·키닌·세로토닌·프로스타글랜딘이 방출되어 국소 혈관이 넓어진다.', h='비만세포 과립', t='cell.mast_cell.granules', fx=[('pulse', 'cell.mast_cell.granules')], ref=['R.AG p63']),
       dict(a='혈관확장|혈관 확장|확장|vasodilation', par='A', q='[갈래: 혈관] 발적과 열감을 만드는 미세혈관의 변화는?', r='[갈래: 혈관] 혈류가 늘어 붉고 뜨거워지는 까닭은?', e='세동맥에서 모세혈관·세정맥까지 넓어져 혈류량이 늘면 발적·열감이 나타난다.', h='넓어진다', t='fu.capillary_types.continuous_endothelium', v={'vessel': '확장'}, fx=[('scale', 'fu.capillary_types.continuous_endothelium', 1.15), ('scale', 'fu.capillary_types.continuous_basement', 1.15)], ref=['R.AG p63', 'R.AG p65']),
       dict(a='투과성 증가|모세혈관 투과성 증가|모세혈관투과성증가|투과성|투과성이 증가|permeability', par='A', q='[갈래: 혈관] 삼출액과 부종을 만드는 모세혈관의 변화는?', r='[갈래: 혈관] 혈장단백질이 조직으로 빠져나가게 하는 변화는?', e='모세혈관 투과성이 커져 장액과 혈장단백질이 빠져나가 삼출액·부종이 생긴다.', h='새어 나간다', t='fu.capillary_types.continuous_basement', v={'fluid': '조직으로 빠져나감'}, fx=[('fade', 'fu.capillary_types.continuous_endothelium', 0.35)], ref=['R.AG p63']),
       dict(a='중성구|호중구|neutrophil', par='A', q='[갈래: 세포] 염증 부위에 가장 빨리 모이는 백혈구는?', r='[갈래: 세포] 세균을 포식하고 수명이 짧은 백혈구는?', e='중성구가 화학쏠림으로 가장 먼저 모여 세균과 괴사물질을 포식한다.', h='가장 먼저', t='cell.neutrophil.nucleus', v={'cell': '조직으로 이동'}, fx=[('pulse', 'cell.neutrophil.granules')], ref=['R.AG p63']),
       dict(a='포식작용|식세포작용|식균작용|포식|phagocytosis', q='[합류] 두 갈래가 모여, 백혈구가 침입자를 삼켜 분해하는 과정은?', r='[합류] 혈류가 느려지고 투과성이 커져 나온 백혈구가 하는 일은?', e='혈관반응으로 길이 열리고 세포반응으로 모인 백혈구가 침입자를 삼켜 효소로 분해한다. 앞의 세 갈래가 모두 끝나야 열린다.', h='삼킨다', t='cell.macrophage.vesicles', fx=[('pulse', 'cell.macrophage.lysosomes'), ('pulse', 'cell.macrophage.vesicles')], ref=['R.AG p64']),
       dict(a='포식 순서', q='포식작용의 순서대로 누르세요.', r='포식세포가 표적을 분해하기까지의 순서는?', e='화학쏠림물질에 끌려와 옵소닌이 붙은 표적에 달라붙고, 둘러싸 공포를 만든 뒤 포식소체로 분해한다.', h='끌림 → 부착 → 섭취', t='cell.macrophage.lysosomes', ref=['R.AG p64'],
            question=order(['화학쏠림물질에 끌려온다', '옵소닌이 붙은 표적에 달라붙는다', '표적을 둘러싸 삼킨다', '포식소체에서 분해한다'], ['손상 조직과 혈관에서 나온 물질이 끌어당긴다.', '옵소닌이 부착을 돕는다.', '막으로 감싸 공포를 만든다.', '효소로 분해한다.'])),
       dict(a='염증의 국소반응', q='염증의 국소반응을 모두 고르세요.', r='다친 곳에서 바로 볼 수 있는 반응은?', e='발적·열감·통증·부기·기능상실이 국소반응이다. 발열은 사이토카인에 의한 전신반응이다.', h='그 자리에서', t='fu.capillary_types.continuous_endothelium', ref=['R.AG p65'],
            question=ch(('발적', 1, '혈관이 넓어져 생긴다.'), ('부기', 1, '삼출물이 사이질 공간으로 나와 생긴다.'), ('통증', 1, '화학물질과 압력이 신경을 자극한다.'), ('발열', 0, '인터루킨 등 사이토카인에 의한 전신반응이다.'), multi=True)),
       dict(a='고름|농|고름집|pus', q='죽은 중성구, 소화된 세균과 잔해가 섞여 쌓인 것은?', r='고름성 삼출물의 정체는?', e='죽은 중성구·세균·조직 잔해가 섞인 것이 고름이다.', h='pus', t='cell.neutrophil.granules', ref=['R.AG p63', 'R.AG p65']),
       dict(a='흉터를 남기는 회복', q='[비교] 심장근육처럼 재생하지 않는 조직이 다치면?', r='[비교] 재생과 회복 가운데 결합조직으로 바뀌는 것은?', e='재생은 같은 세포로, 회복은 결합조직으로 바뀌어 흉터를 남긴다. 심장근육·신경세포는 재생하지 않는다.', h='결합조직', t='cell.macrophage.nucleus', ref=['R.AG p65'],
            question=ch(('결합조직으로 바뀌어 흉터가 남는다(회복)', 1, '분열하지 않는 세포는 결합조직으로 대체된다.'), ('똑같은 세포로 다시 채워진다(재생)', 0, '상피처럼 분열하는 조직에서 일어난다.'), ('아무 변화가 없다', 0, '상실된 조직은 결합조직으로 채워진다.'), kind='compare')),
      ]),
]
