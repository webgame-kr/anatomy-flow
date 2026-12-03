# STEP 08 REBUILD — 약물 기전 프로필 · 표적 · 계층 · 기전 혼합 검사기 (개발 도구)
# - 공개 가능한 것만: 이름·분류·표적·작용 종류·근거(자료 별칭+쪽). 강의 원문·부작용 목록·상품명·용량은 넣지 않는다.
# - validation_status: NOT_STARTED, SOURCE_REVIEWED, MECHANISM_DEFINED, ASSET_READY, ANIMATION_READY,
#   FLOW_PLAYABLE, SOURCE_VALIDATED, BROWSER_VALIDATED, USER_REVIEWED

STATUSES = ['NOT_STARTED', 'SOURCE_REVIEWED', 'MECHANISM_DEFINED', 'ASSET_READY', 'ANIMATION_READY', 'FLOW_PLAYABLE', 'SOURCE_VALIDATED', 'BROWSER_VALIDATED', 'USER_REVIEWED']

# ---------------- 표적 ----------------
TARGETS = [
    {'target_id': 'tgt.pbp', 'name_ko': 'PBP(페니실린 결합 단백질)', 'name_en': 'penicillin-binding proteins', 'kind': 'enzyme', 'organism': 'bacteria',
     'location': '세포막 바깥·세포벽 자라는 구역', 'normal_role': '펩티도글리칸 사슬 사이 교차결합(트랜스펩티다아제), 자가용해효소 포함', 'evidence_refs': ['R.P13 p16', 'R.P13 p17'], 'supplementary': False},
    {'target_id': 'tgt.wall_precursor', 'name_ko': '세포벽 합성 전구체', 'name_en': 'cell-wall precursor', 'kind': 'substrate', 'organism': 'bacteria',
     'location': '세포막 → 세포벽', 'normal_role': '벽 그물에 이어 붙는 재료 단위', 'evidence_refs': ['R.P13 p33'], 'supplementary': False,
     'detail_supplementary': 'D-Ala-D-Ala 끝부분(강의자료 없음, SOURCE_REVIEW_NEEDED)'},
    {'target_id': 'tgt.ribosome_30s', 'name_ko': '세균 리보솜 30S 소단위', 'name_en': 'bacterial 30S subunit', 'kind': 'ribonucleoprotein', 'organism': 'bacteria',
     'location': '세포질', 'normal_role': 'mRNA와 tRNA를 맞춰 번역 시작·진행', 'evidence_refs': ['R.MI p12', 'R.P13 p36', 'R.P13 p46'], 'supplementary': False},
    {'target_id': 'tgt.ribosome_50s', 'name_ko': '세균 리보솜 50S 소단위', 'name_en': 'bacterial 50S subunit', 'kind': 'ribonucleoprotein', 'organism': 'bacteria',
     'location': '세포질', 'normal_role': '펩타이드 사슬 잇기', 'evidence_refs': ['R.MI p12', 'R.P13 p41'], 'supplementary': False},
    {'target_id': 'tgt.dhps', 'name_ko': '디히드로프테로산 합성효소', 'name_en': 'dihydropteroate synthase', 'kind': 'enzyme', 'organism': 'bacteria',
     'location': '세포질', 'normal_role': 'PABA + 프테리딘 → 디히드로프테로산(엽산 합성 첫 단계)', 'evidence_refs': ['R.P13 p51'], 'supplementary': False},
    {'target_id': 'tgt.dhfr', 'name_ko': '디히드로엽산 환원효소(세균)', 'name_en': 'dihydrofolate reductase', 'kind': 'enzyme', 'organism': 'bacteria',
     'location': '세포질', 'normal_role': '디히드로엽산 → 테트라히드로엽산', 'evidence_refs': ['R.P13 p51', 'R.P13 p52'], 'supplementary': False},
    {'target_id': 'tgt.dna_gyrase', 'name_ko': 'DNA 선회효소', 'name_en': 'DNA gyrase', 'kind': 'enzyme', 'organism': 'bacteria',
     'location': '세포질(DNA)', 'normal_role': 'DNA 복제·세포분열에 필요', 'evidence_refs': ['R.P13 p57'], 'supplementary': False,
     'detail_supplementary': '복제 앞쪽의 꼬임을 푼다(강의자료 없음, SOURCE_REVIEW_NEEDED)'},
    {'target_id': 'tgt.topo4', 'name_ko': '국소이성화효소 IV', 'name_en': 'topoisomerase IV', 'kind': 'enzyme', 'organism': 'bacteria',
     'location': '세포질(DNA)', 'normal_role': 'DNA 복제·세포분열에 필요', 'evidence_refs': ['R.P13 p57'], 'supplementary': False},
    {'target_id': 'tgt.nak_atpase', 'name_ko': 'Na⁺/K⁺-ATPase(나트륨-칼륨 펌프)', 'name_en': 'Na+/K+-ATPase', 'kind': 'pump', 'organism': 'human',
     'location': '심근세포 막', 'normal_role': '세포 안 Na⁺를 내보내고 K⁺를 들임', 'evidence_refs': ['R.P10 p20'], 'supplementary': False},
    {'target_id': 'tgt.nav', 'name_ko': '축삭 막의 나트륨 통로', 'name_en': 'voltage-gated sodium channel', 'kind': 'ion_channel', 'organism': 'human',
     'location': '말초 신경 축삭 막', 'normal_role': 'Na⁺ 유입으로 신경 전도', 'evidence_refs': ['R.P2 p27'], 'supplementary': False},
    {'target_id': 'tgt.hk_atpase', 'name_ko': 'H⁺/K⁺-ATPase(양성자 펌프)', 'name_en': 'H+/K+-ATPase', 'kind': 'pump', 'organism': 'human',
     'location': '위 벽세포', 'normal_role': '위산 분비의 마지막 단계(H⁺를 위 속으로)', 'evidence_refs': ['R.P6 p42', 'R.P6 p46'], 'supplementary': False},
    {'target_id': 'tgt.katp', 'name_ko': 'ATP 민감 K⁺ 통로', 'name_en': 'ATP-sensitive K+ channel', 'kind': 'ion_channel', 'organism': 'human',
     'location': '췌장 β세포 막', 'normal_role': 'ATP가 늘면 닫혀 탈분극 → 인슐린 분비', 'evidence_refs': ['R.P5 p54'], 'supplementary': False},
    {'target_id': 'tgt.thymidylate_synthase', 'name_ko': '티미딜산 합성효소', 'name_en': 'thymidylate synthase', 'kind': 'enzyme', 'organism': 'human',
     'location': '세포질(분열하는 세포)', 'normal_role': 'dUMP → dTMP(DNA 재료)', 'evidence_refs': ['R.P5 p20'], 'supplementary': False},
    {'target_id': 'tgt.beta1', 'name_ko': 'β1 아드레날린 수용체', 'name_en': 'beta-1 adrenergic receptor', 'kind': 'GPCR', 'organism': 'human',
     'location': '심근세포·콩팥 사구체옆세포', 'normal_role': '심박수·수축력 증가, 레닌 분비', 'evidence_refs': ['R.PA p2', 'R.P7 p13'], 'supplementary': False},
    {'target_id': 'tgt.beta2', 'name_ko': 'β2 아드레날린 수용체', 'name_en': 'beta-2 adrenergic receptor', 'kind': 'GPCR', 'organism': 'human',
     'location': '기관지 평활근 등', 'normal_role': '기관지 확장', 'evidence_refs': ['R.PA p2'], 'supplementary': False},
    {'target_id': 'tgt.muscarinic', 'name_ko': '무스카린 수용체', 'name_en': 'muscarinic receptors', 'kind': 'GPCR', 'organism': 'human',
     'location': '부교감 효과기 장기', 'normal_role': '부교감 반응', 'evidence_refs': ['R.P7'], 'supplementary': False},
    {'target_id': 'tgt.nkcc2', 'name_ko': 'NKCC2(Na⁺-K⁺-2Cl⁻ 공동운반체)', 'name_en': 'NKCC2', 'kind': 'transporter', 'organism': 'human',
     'location': '헨레고리 굵은오름다리', 'normal_role': 'Na⁺·K⁺·Cl⁻ 재흡수', 'evidence_refs': [], 'supplementary': True, 'note': '강의자료 미확인(R.P9 p16은 고리 이뇨제 분류만)'},
]


def P(**kw):
    base = {'receptor_subtypes': [], 'secondary_target_ids': [], 'affected_cell_types': [], 'affected_anatomical_ids': [], 'drug_specific_branches': [], 'downstream_effects': []}
    base.update(kw)
    return base


# ---------------- 약물 기전 프로필 ----------------
PROFILES = [
    P(drug_id='drug.penicillin_g', generic_name_en='penicillin G', name_ko='페니실린 G', drug_class_ids=['beta_lactams', 'penicillins'],
      primary_target_ids=['tgt.pbp'], action_types=['enzyme_inhibition'], selectivity_profile='세균 세포벽(사람 세포에는 없음). 자라고 분열하는 세균에 작용.',
      mechanism_ids=['beta_lactam'], affected_cell_types=['bacteria.gram_positive'], direct_effects=['PBP 결합 → 교차결합 감소'],
      downstream_effects=['자라는 세균의 벽 약화', '삼투압에 의한 용해(살균)'], evidence_refs=['R.P13 p16', 'R.P13 p17', 'R.P13 p20'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.amoxicillin', generic_name_en='amoxicillin', name_ko='아목시실린', drug_class_ids=['beta_lactams', 'aminopenicillins'],
      primary_target_ids=['tgt.pbp'], action_types=['enzyme_inhibition'], selectivity_profile='그람음성 세포외피를 더 잘 통과(광범위).',
      mechanism_ids=['beta_lactam'], affected_cell_types=['bacteria.gram_positive', 'bacteria.gram_negative'], direct_effects=['PBP 결합 → 교차결합 감소'],
      drug_specific_branches=['그람음성 바깥막 통과 비교(다음 단계 갈래)'], evidence_refs=['R.P13 p23'], validation_status='MECHANISM_DEFINED'),
    P(drug_id='drug.vancomycin', generic_name_en='vancomycin', name_ko='반코마이신', drug_class_ids=['glycopeptides'],
      primary_target_ids=['tgt.wall_precursor'], action_types=['substrate_binding'], selectivity_profile='그람양성균에만 효과. PBP와 상호작용하지 않음.',
      mechanism_ids=['vancomycin'], affected_cell_types=['bacteria.gram_positive'], direct_effects=['전구체 결합 → 벽 합성 차단'],
      downstream_effects=['용해·사멸'], evidence_refs=['R.P13 p33'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.tetracycline', generic_name_en='tetracycline', name_ko='테트라사이클린', drug_class_ids=['tetracyclines', 'protein_synthesis_inhibitors'],
      primary_target_ids=['tgt.ribosome_30s'], action_types=['binding_blocks_trna'], selectivity_profile='에너지 의존 운반계로 세균 안에 축적(사람 세포에는 없음). 세균 70S ≠ 사람 80S.',
      mechanism_ids=['tetracycline'], affected_cell_types=['bacteria'], direct_effects=['30S 결합 → tRNA 결합 차단'],
      downstream_effects=['단백질 합성 감소', '증식 억제(정균)'], evidence_refs=['R.P13 p36', 'R.MI p12'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.gentamicin', generic_name_en='gentamicin', name_ko='젠타마이신', drug_class_ids=['aminoglycosides', 'protein_synthesis_inhibitors'],
      primary_target_ids=['tgt.ribosome_30s'], action_types=['binding_misreading', 'premature_termination'], selectivity_profile='세균 30S. 주로 호기성 그람음성 막대균.',
      mechanism_ids=['aminoglycoside'], affected_cell_types=['bacteria.gram_negative'], direct_effects=['30S 결합 → 잘못 읽기·조기 종결'],
      downstream_effects=['비정상 단백질이 세포막에 끼어 내용물 누출', '살균'], evidence_refs=['R.P13 p45', 'R.P13 p46'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.erythromycin', generic_name_en='erythromycin', name_ko='에리트로마이신', drug_class_ids=['macrolides', 'protein_synthesis_inhibitors'],
      primary_target_ids=['tgt.ribosome_50s'], action_types=['binding_blocks_elongation'], selectivity_profile='세균 50S(사람 60S). 미토콘드리아 막을 건너지 못함.',
      mechanism_ids=['macrolide'], affected_cell_types=['bacteria.gram_positive'], direct_effects=['50S 결합 → 사슬 연장 차단'],
      downstream_effects=['단백질 합성 감소', '대개 정균'], evidence_refs=['R.P13 p41'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.sulfamethoxazole', generic_name_en='sulfamethoxazole', name_ko='설파메톡사졸', drug_class_ids=['sulfonamides'],
      primary_target_ids=['tgt.dhps'], action_types=['competitive_inhibition'], selectivity_profile='PABA 유사체. 사람은 엽산을 음식에서 흡수(합성 안 함).',
      mechanism_ids=['sulfonamide'], affected_cell_types=['bacteria'], direct_effects=['PABA + 프테리딘 결합 단계 차단'],
      downstream_effects=['테트라히드로엽산 감소', 'DNA·RNA·단백질 합성 감소', '대개 정균'], evidence_refs=['R.P13 p51', 'R.P13 p53'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.trimethoprim', generic_name_en='trimethoprim', name_ko='트리메토프림', drug_class_ids=['dhfr_inhibitors'],
      primary_target_ids=['tgt.dhfr'], action_types=['enzyme_inhibition'], selectivity_profile='세균과 사람의 효소 구조가 다름.',
      mechanism_ids=['trimethoprim'], affected_cell_types=['bacteria'], direct_effects=['디히드로엽산 환원효소 억제'],
      drug_specific_branches=['설폰아마이드와 순차 차단(설폰아마이드 FLOW의 비교 단계)'], evidence_refs=['R.P13 p52', 'R.P13 p53'], validation_status='SOURCE_REVIEWED'),
    P(drug_id='drug.ciprofloxacin', generic_name_en='ciprofloxacin', name_ko='시프로플록사신', drug_class_ids=['fluoroquinolones'],
      primary_target_ids=['tgt.dna_gyrase'], secondary_target_ids=['tgt.topo4'], action_types=['enzyme_inhibition'], selectivity_profile='포유류 효소는 대체로 둔감.',
      mechanism_ids=['fluoroquinolone'], affected_cell_types=['bacteria'], direct_effects=['DNA 선회효소·국소이성화효소 IV 억제'],
      downstream_effects=['DNA 복제·세포분열 억제', '빠른 살균'], evidence_refs=['R.P13 p56', 'R.P13 p57'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.digoxin', generic_name_en='digoxin', name_ko='디곡신', drug_class_ids=['cardiac_glycosides', 'inotropes'],
      primary_target_ids=['tgt.nak_atpase'], action_types=['enzyme_inhibition'], selectivity_profile='심근세포 막 펌프',
      mechanism_ids=['digoxin'], affected_cell_types=['cardiomyocyte'], affected_anatomical_ids=['cv.heart'], direct_effects=['Na⁺/K⁺-ATPase 억제'],
      downstream_effects=['세포 안 Na⁺ 증가', '교환 감소로 Ca²⁺ 증가', '심근 수축력 증가'], evidence_refs=['R.P10 p19', 'R.P10 p20'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.local_anesthetic', generic_name_en='local anesthetics (class)', name_ko='국소마취제', drug_class_ids=['local_anesthetics'],
      primary_target_ids=['tgt.nav'], action_types=['channel_block'], selectivity_profile='말초 신경(대뇌피질에 작용하지 않음). 무수신경이 먼저 차단.',
      mechanism_ids=['local_anesthetic'], affected_cell_types=['sensory_neuron', 'motor_neuron'], direct_effects=['나트륨 통로 차단'],
      downstream_effects=['전도 멈춤', '감각(통증부터)·운동 소실(가역적)'], evidence_refs=['R.P2 p26', 'R.P2 p27'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.ppi', generic_name_en='proton pump inhibitors (class)', name_ko='양성자펌프억제제', drug_class_ids=['proton_pump_inhibitors'],
      primary_target_ids=['tgt.hk_atpase'], action_types=['irreversible_enzyme_inhibition'], selectivity_profile='위 벽세포',
      mechanism_ids=['ppi'], affected_cell_types=['parietal_cell'], direct_effects=['H⁺/K⁺-ATPase 비가역 억제'],
      downstream_effects=['위산 분비 감소'], evidence_refs=['R.P6 p46'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.glimepiride', generic_name_en='glimepiride', name_ko='글리메피리드', drug_class_ids=['sulfonylureas'],
      primary_target_ids=['tgt.katp'], action_types=['channel_block'], selectivity_profile='췌장 β세포. 포도당 농도와 무관하게 분비. 2형에만.',
      mechanism_ids=['sulfonylurea'], affected_cell_types=['pancreatic_beta_cell'], direct_effects=['ATP 민감 K⁺ 통로 차단'],
      downstream_effects=['탈분극', 'Ca²⁺ 유입', '인슐린 분비 증가'], evidence_refs=['R.P5 p54'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.fluorouracil', generic_name_en='fluorouracil', name_ko='5-FU', drug_class_ids=['antimetabolites', 'pyrimidine_analogs'],
      primary_target_ids=['tgt.thymidylate_synthase'], action_types=['enzyme_inhibition_after_activation'], selectivity_profile='세포주기를 거치는 세포, S기 특정성.',
      mechanism_ids=['fluorouracil'], affected_cell_types=['dividing_cell'], direct_effects=['활성형(FdUMP) → 티미딜산 합성효소 억제'],
      downstream_effects=['dTMP 감소', 'DNA 합성 차단'], evidence_refs=['R.P5 p20', 'R.P5 p21'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.metoprolol', generic_name_en='metoprolol', name_ko='메토프롤롤', drug_class_ids=['beta_blockers'], primary_target_ids=['tgt.beta1'], receptor_subtypes=['β1'],
      action_types=['antagonist'], selectivity_profile='β1 선택', mechanism_ids=['beta_blocker'], affected_cell_types=['cardiomyocyte', 'juxtaglomerular_cell'],
      affected_anatomical_ids=['cv.heart', 'reg.left_kidney'], direct_effects=['β1 차단'], downstream_effects=['심박수·수축력 감소', '레닌 감소'], evidence_refs=['R.P7', 'R.P9'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.propranolol', generic_name_en='propranolol', name_ko='프로프라놀롤', drug_class_ids=['beta_blockers'], primary_target_ids=['tgt.beta1'], secondary_target_ids=['tgt.beta2'],
      receptor_subtypes=['β1', 'β2'], action_types=['antagonist'], selectivity_profile='비선택(β1·β2)', mechanism_ids=['beta_blocker'], affected_cell_types=['cardiomyocyte', 'bronchial_smooth_muscle'],
      affected_anatomical_ids=['cv.heart'], direct_effects=['β1·β2 차단'], drug_specific_branches=['기관지 β2 차단'], evidence_refs=['R.P7'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.atropine', generic_name_en='atropine', name_ko='아트로핀', drug_class_ids=['antimuscarinics'], primary_target_ids=['tgt.muscarinic'],
      action_types=['antagonist'], selectivity_profile='무스카린 수용체', mechanism_ids=['atropine'], affected_cell_types=['pacemaker_cell', 'smooth_muscle', 'gland_cell'],
      direct_effects=['무스카린 차단'], downstream_effects=['장기별 부교감 반응 감소'], evidence_refs=['R.P7'], validation_status='FLOW_PLAYABLE'),
    P(drug_id='drug.furosemide', generic_name_en='furosemide', name_ko='푸로세미드', drug_class_ids=['loop_diuretics'], primary_target_ids=['tgt.nkcc2'],
      action_types=['transporter_inhibition'], selectivity_profile='헨레고리 굵은오름다리', mechanism_ids=['loop_diuretic'], affected_cell_types=['tal_epithelium'],
      affected_anatomical_ids=['reg.left_kidney', 'reg.right_kidney'], direct_effects=['NKCC2 억제'], downstream_effects=['소금·물 배설 증가', '혈액량·혈압 감소'],
      evidence_refs=['R.P9 p16'], validation_status='FLOW_PLAYABLE'),
]
FLOW_DRUG = {'penicillin_g': 'drug.penicillin_g', 'amoxicillin': 'drug.amoxicillin', 'vancomycin': 'drug.vancomycin', 'tetracycline': 'drug.tetracycline',
             'metoprolol': 'drug.metoprolol', 'propranolol': 'drug.propranolol', 'atropine': 'drug.atropine', 'furosemide': 'drug.furosemide',
             'gentamicin': 'drug.gentamicin', 'erythromycin': 'drug.erythromycin', 'sulfamethoxazole': 'drug.sulfamethoxazole', 'ciprofloxacin': 'drug.ciprofloxacin',
             'digoxin': 'drug.digoxin', 'local_anesthetic': 'drug.local_anesthetic', 'ppi': 'drug.ppi', 'glimepiride': 'drug.glimepiride', 'fluorouracil': 'drug.fluorouracil'}

# ---------------- 계층: 과목 → 단원 → 분류 → 기전 모듈 → FLOW ----------------
def M(mid, name, flows, status, quiz=None, evidence=None, note=''):
    return {'module_id': mid, 'name_ko': name, 'flows': flows, 'status': status, 'quiz_lessons': quiz or [], 'evidence_refs': evidence or [], 'note': note}


PHARM_HIERARCHY = {
    'subject': 'pharmacology', 'name_ko': '약리학',
    'chapters': [
        {'chapter_id': 'ch.antimicrobial', 'name_ko': '항균제', 'source': 'R.P13', 'quiz_lessons': ['rx.antimicrobial'], 'categories': [
            {'category_id': 'cat.cell_wall', 'name_ko': '세포벽 합성 억제', 'modules': [
                M('pbp_inhibition', 'PBP 억제 → 교차결합 감소', ['beta_lactam'], 'FLOW_PLAYABLE', ['rx.antimicrobial'], ['R.P13 p16', 'R.P13 p17']),
                M('precursor_binding', '전구체 결합 → 벽 합성 차단', ['vancomycin'], 'FLOW_PLAYABLE', ['rx.antimicrobial'], ['R.P13 p33'])]},
            {'category_id': 'cat.protein_synthesis', 'name_ko': '단백질 합성 억제', 'modules': [
                M('ribosome_30s_trna_block', '30S 결합 → tRNA 결합 차단(정균)', ['tetracycline'], 'FLOW_PLAYABLE', ['rx.antimicrobial'], ['R.P13 p36']),
                M('ribosome_30s_misreading', '30S 결합 → 잘못 읽기·조기 종결(살균)', ['aminoglycoside'], 'FLOW_PLAYABLE', ['rx.antimicrobial'], ['R.P13 p46']),
                M('ribosome_50s', '50S 결합 → 사슬 연장 차단(대개 정균)', ['macrolide'], 'FLOW_PLAYABLE', ['rx.antimicrobial'], ['R.P13 p41'])]},
            {'category_id': 'cat.folate', 'name_ko': '엽산 합성 억제', 'modules': [M('folate_synthesis', 'PABA 유사체 → 엽산 합성 첫 단계 차단(정균)', ['sulfonamide'], 'FLOW_PLAYABLE', ['rx.antimicrobial'], ['R.P13 p51', 'R.P13 p52', 'R.P13 p53'], '트리메토프림(뒤 단계)은 비교 단계')]},
            {'category_id': 'cat.dna', 'name_ko': 'DNA 복제 억제', 'modules': [M('dna_gyrase', 'DNA 선회효소·국소이성화효소 IV 억제(살균)', ['fluoroquinolone'], 'FLOW_PLAYABLE', ['rx.antimicrobial'], ['R.P13 p56', 'R.P13 p57'])]},
        ]},
        {'chapter_id': 'ch.autonomic', 'name_ko': '자율신경계 약물', 'source': 'R.P7', 'quiz_lessons': ['rx.autonomic'], 'categories': [
            {'category_id': 'cat.adrenergic_block', 'name_ko': '아드레날린 수용체 차단', 'modules': [M('beta_blockade', 'β1 차단', ['beta_blocker'], 'FLOW_PLAYABLE', ['rx.autonomic', 'rx.antihypertensive'])]},
            {'category_id': 'cat.cholinergic_block', 'name_ko': '콜린성 수용체 차단', 'modules': [M('muscarinic_blockade', '무스카린 차단', ['atropine'], 'FLOW_PLAYABLE', ['rx.autonomic'])]},
        ]},
        {'chapter_id': 'ch.cardiovascular1', 'name_ko': '심혈관계 약물 1(항고혈압·이뇨)', 'source': 'R.P9', 'quiz_lessons': ['rx.antihypertensive'], 'categories': [
            {'category_id': 'cat.diuretics', 'name_ko': '이뇨제', 'modules': [M('loop_inhibition', '굵은오름다리 운반체 억제', ['loop_diuretic'], 'FLOW_PLAYABLE', ['rx.antihypertensive'])]},
        ]},
        {'chapter_id': 'ch.pkpd', 'name_ko': '약동학·약력학', 'source': 'R.P1', 'quiz_lessons': ['rx.pharmacokinetics'], 'categories': []},
        {'chapter_id': 'ch.cns', 'name_ko': '중추신경계 약물', 'source': 'R.P2, R.P3', 'quiz_lessons': ['rx.cns'], 'categories': [
            {'category_id': 'cat.local_anesthetic', 'name_ko': '국소마취제', 'modules': [M('nav_block', '나트륨 통로 차단 → 전도 멈춤', ['local_anesthetic'], 'FLOW_PLAYABLE', ['rx.cns'], ['R.P2 p27'])]},
        ]},
        {'chapter_id': 'ch.cardiovascular2', 'name_ko': '심혈관계 약물 2', 'source': 'R.P10', 'quiz_lessons': ['rx.cardiovascular'], 'categories': [
            {'category_id': 'cat.inotropes', 'name_ko': '심근수축제', 'modules': [M('nak_atpase_inhibition', 'Na⁺/K⁺-ATPase 억제 → Ca²⁺ 증가 → 수축력 증가', ['digoxin'], 'FLOW_PLAYABLE', ['rx.cardiovascular'], ['R.P10 p20'])]},
        ]},
        {'chapter_id': 'ch.resp_gi', 'name_ko': '호흡기·위장관 약물', 'source': 'R.P6', 'quiz_lessons': ['rx.respiratory_gi'], 'categories': [
            {'category_id': 'cat.acid', 'name_ko': '위산 분비 억제', 'modules': [M('hk_atpase_inhibition', '양성자 펌프 비가역 억제 → 위산 감소', ['ppi'], 'FLOW_PLAYABLE', ['rx.respiratory_gi'], ['R.P6 p46'])]},
        ]},
        {'chapter_id': 'ch.endocrine', 'name_ko': '내분비 약물', 'source': 'R.P5', 'quiz_lessons': ['rx.endocrine'], 'categories': [
            {'category_id': 'cat.insulin_secretagogue', 'name_ko': '인슐린 분비 촉진', 'modules': [M('katp_block', 'ATP 민감 K⁺ 통로 차단 → 인슐린 분비', ['sulfonylurea'], 'FLOW_PLAYABLE', ['rx.endocrine'], ['R.P5 p54'])]},
        ]},
        {'chapter_id': 'ch.anticancer', 'name_ko': '항암제', 'source': 'R.P5', 'quiz_lessons': ['rx.anticancer'], 'categories': [
            {'category_id': 'cat.antimetabolite', 'name_ko': '항대사제', 'modules': [M('ts_inhibition', '티미딜산 합성효소 억제 → DNA 합성 차단(S기)', ['fluorouracil'], 'FLOW_PLAYABLE', ['rx.anticancer'], ['R.P5 p20'])]},
        ]},
    ],
}
MICRO_HIERARCHY = {
    'subject': 'microbiology', 'name_ko': '미생물학',
    'chapters': [
        {'chapter_id': 'ch.bacteria_structure', 'name_ko': '감염성 미생물과 감염병: 세균의 구조', 'source': 'R.MI', 'quiz_lessons': ['mi.microbes'], 'categories': [
            {'category_id': 'cat.envelope', 'name_ko': '세포벽·외막', 'modules': [M('peptidoglycan_wall', '펩티도글리칸 벽(그람양성·음성 차이)', ['beta_lactam', 'vancomycin'], 'FLOW_PLAYABLE', ['mi.microbes'], ['R.MI p10', 'R.MI p11'], '약리 FLOW의 정상 구조 단계로 재사용')]},
            {'category_id': 'cat.cytoplasm', 'name_ko': '세포질', 'modules': [M('ribosome_70s', '70S 리보솜(30S+50S)', ['tetracycline'], 'FLOW_PLAYABLE', ['mi.microbes'], ['R.MI p12'], '약리 FLOW의 정상 구조 단계로 재사용')]},
        ]},
        {'chapter_id': 'ch.host_defense', 'name_ko': '미생물과 숙주의 방어', 'source': 'R.M', 'quiz_lessons': [], 'categories': [
            {'category_id': 'cat.hypersensitivity', 'name_ko': '과민반응', 'modules': [M('type1_hypersensitivity', '페니실린 과민반응(면역 FLOW, 계획)', [], 'NOT_STARTED', [], [], '세포벽 FLOW와 분리. 다음 단계에서 근거 확인 후 제작')]},
        ]},
    ],
}

# ---------------- 기전 혼합 검사기 ----------------
GLOBAL_FORBID = ['알레르기', '과민반응', '아나필락시스', '부작용', '유해효과', '용량', '복용', '투여 간호', '금기', '상호작용']


def _texts(step):
    out = [step.get('title', ''), step.get('normal', {}).get('text', ''), step.get('drug', {}).get('text', '')]
    if step.get('checkpoint'):
        out.append(step['checkpoint']['prompt'])
        out.extend(step['checkpoint']['answers'])
    if step.get('reason'):
        out.append(step['reason']['prompt'])
        out.append(step['reason'].get('why', ''))
    return out


def validate(docs):
    """FLOW 문서 목록을 검사해 오류 문장 목록을 돌려준다(빈 목록 = 통과)."""
    errs = []
    prof = {p['drug_id']: p for p in PROFILES}
    tg = {t['target_id'] for t in TARGETS}
    for doc in docs:
        mid = doc['mechanism_id']
        # 1) 약물 프로필: 이 FLOW의 기전과 표적이 맞는가
        for d in doc['drugs']:
            pid = FLOW_DRUG.get(d['id'])
            if not pid or pid not in prof:
                errs.append('{}: 약물 {} 프로필 없음'.format(mid, d['id']))
                continue
            p = prof[pid]
            if mid not in p['mechanism_ids']:
                errs.append('{}: 약물 {}의 기전 목록에 이 FLOW가 없음 → 다른 기전 섞임'.format(mid, d['id']))
            if doc.get('primary_target') and doc['primary_target'] not in p['primary_target_ids']:
                errs.append('{}: 약물 {}의 주 표적이 FLOW 표적({})과 다름'.format(mid, d['id'], doc['primary_target']))
            for t in p['primary_target_ids'] + p['secondary_target_ids']:
                if t not in tg:
                    errs.append('{}: 표적 {} 등록 안 됨'.format(pid, t))
        typing = 0
        for s in doc['steps']:
            txt = ' '.join(_texts(s))
            # 2) FLOW에는 간호·부작용 문제를 넣지 않는다
            for w in GLOBAL_FORBID:
                if w in txt:
                    errs.append('{} {}: FLOW에 간호·부작용 용어 "{}"'.format(mid, s['id'], w))
            # 3) 다른 기전의 표적·주장(비교 단계 contrast만 예외)
            if not s.get('contrast'):
                for w in doc.get('forbid', []):
                    if w in txt:
                        errs.append('{} {}: 다른 기전 용어 "{}"(비교 단계가 아님)'.format(mid, s['id'], w))
                for w in doc.get('forbid_claims', []):
                    if w in txt:
                        errs.append('{} {}: 잘못된 기전 주장 "{}"'.format(mid, s['id'], w))
            # 4) 타이핑은 핵심 연결(key)에서만, 선택형과 문구가 같으면 안 됨
            if s.get('checkpoint'):
                typing += 1
                if doc.get('mechanism_class') and not s.get('key'):
                    errs.append('{} {}: 핵심 연결(key) 표시 없는 타이핑'.format(mid, s['id']))
                if s.get('reason') and s['reason']['prompt'] == s['checkpoint']['prompt']:
                    errs.append('{} {}: 같은 문제에 타이핑과 선택지가 함께 있음'.format(mid, s['id']))
            if s.get('reason') and s['reason'].get('answer') and s['reason']['answer'] not in [c['id'] for c in s['reason']['choices']]:
                errs.append('{} {}: 추론 정답이 선택지에 없음'.format(mid, s['id']))
            # 5) 강의 외 내용은 근거 대신 보충 표시
            if 'D-Ala' in txt and not s.get('supplementary') and not s.get('contrast'):
                errs.append('{} {}: 강의 외 내용(D-Ala-D-Ala)에 보충 표시 없음'.format(mid, s['id']))
            # 6) 무대 키트 모드가 기전과 맞는가
            v = (s.get('view') or {}).get('stage')
            if v and v['kit'] == 'wall':
                want = 'vanco' if mid == 'vancomycin' else 'lactam'
                got = v.get('params', {}).get('mode', 'lactam')
                if got != want:
                    errs.append('{} {}: 세포벽 무대 모드 {} (기대 {})'.format(mid, s['id'], got, want))
            # 7) 리보솜 무대 모드가 기전과 맞는가
            if v and v['kit'] == 'ribosome':
                want = {'aminoglycoside': 'amino', 'macrolide': 'macro'}.get(mid, 'tetra')
                got = v.get('params', {}).get('mode', 'tetra')
                if got != want:
                    errs.append('{} {}: 리보솜 무대 모드 {} (기대 {})'.format(mid, s['id'], got, want))
            # 8) 강의 외 보충(꼬임·끊긴 DNA)은 보충 표시
            if v and v['kit'] == 'dna' and v.get('phase') == 2 and not s.get('supplementary'):
                errs.append('{} {}: 꼬임 설명(강의 외)에 보충 표시 없음'.format(mid, s['id']))
            # 9) 막 펌프 무대 모드가 기전과 맞는가(디곡신 = nak, PPI = hk)
            if v and v['kit'] == 'pump':
                want = {'ppi': 'hk'}.get(mid, 'nak')
                got = v.get('params', {}).get('mode', 'nak')
                if got != want:
                    errs.append('{} {}: 펌프 무대 모드 {} (기대 {})'.format(mid, s['id'], got, want))
        if doc.get('mechanism_class') and typing > 4:
            errs.append('{}: 타이핑 {}개(핵심 연결 4개까지)'.format(mid, typing))
    return errs
