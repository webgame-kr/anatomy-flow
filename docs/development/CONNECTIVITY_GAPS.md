# 연결망 누락·미확인 목록 (STEP 05-D)

근거가 없어 연결을 만들지 않았거나, 근거 없이 논리로만 둔 관계다. 공간이 가깝다는 이유로 잇지 않았다.

## 1. 연결망을 만들지 않은 부분

| 항목 | 이유 |
|---|---|
| 관상순환·뇌순환·상지·하지 세부·골반 혈관 | 자료 쪽 미확인 — Uberon 관계만(SOURCE_FOUND) |
| 림프 영역별 배액(머리·목·팔·다리), 오른림프관 | 자료 없음 — Uberon 관계만 또는 미등록 |
| 유두관 | 강의 p65 순서에 없음 |
| 압력수용체 반사 해부 경로 | 04-C 콘텐츠의 개념 신호 경로만(실제 신경 주행 아님) |
| 청각 신호 전달(달팽이 털세포) | 05-C+에 청각털세포 모델 없음(안뜰 털세포만) |
| 통증 전달 경로 | 이번 자료에서 찾지 않음 |
| 혈전·죽상경화의 혈류 영향(경로 차단 규칙) | 05-E에서 단계 비교 모델(fu.atherosclerosis_stages)만 만듦 — 특정 혈관 관계에 병태를 연결할 근거·규칙 없음 |
| 세포내이입·엔도솜 | 엔도솜 모델 없음, 자료 근거 부족 |
| 성장판 골화 | 모델·자료 근거 없음 |
| 인슐린 표적세포·수용체 | 자료 미확인 |
| ACE 위치·안지오텐신 변환 | 이번 자료에서 미확인 |
| 관절 운동축·운동 범위 | 자료 없음 — 수치화하지 않음 |

## 2. 근거 자료가 확인되지 않은 관계(검토 목록)

- `e.00203` 혈액 → 부신겉질: 근거 자료 미확인(ACE 위치·안지오텐신 변환 단계는 이번 자료에서 미확인 — 04-C RAAS 콘텐츠의 기존 근거)
- `e.02234` 조직액 → 림프모세관: 근거 자료 미확인(교환 인터페이스 if.tissue_fluid_lymph — 장벽 fu.lymph_capillary)
- `e.02244` intervillous space → fetal capillary: 근거 자료 미확인(교환 인터페이스 if.placenta — 장벽 fu.placental_villus)
- `e.00132` 림프관 → 들림프관: 근거 자료 미확인(들·날림프관·림프절 순서: 05-C 림프절 모델 사양(교과서 일반) — 강의 쪽 미확인)
- `e.00133` 들림프관 → 림프절: 근거 자료 미확인(강의 쪽 미확인)
- `e.00134` 림프절 → 날림프관: 근거 자료 미확인(강의 쪽 미확인)
- `e.00135` 날림프관 → 가슴림프관: 근거 자료 미확인(강의 쪽 미확인)
- `e.00221` 가슴샘 → 림프절: 근거 자료 미확인(성숙 T세포의 이동 경로는 자료에 없음 — 논리 연결)
- `e.00075` 폐포관 → 폐포낭: 근거 자료 미확인(강의에 폐포낭 없음 — Uberon 관계로 보완)
- `if.tissue_fluid_lymph` 교환 인터페이스 근거 자료 미확인
- `if.placenta` 교환 인터페이스 근거 자료 미확인

## 3. Registry에 개념이 없는 논리 노드

- `cx.arcuate_vein` arcuate vein — Registry 개념 추가 검토
- `cx.hepatopancreatic_sphincter` hepatopancreatic sphincter — Registry 개념 추가 검토
- `cx.lower_esophageal_sphincter` lower esophageal sphincter — Registry 개념 추가 검토
- `cx.parotid_duct` parotid duct — Registry 개념 추가 검토
- `cx.villus_capillary` villus capillary — Registry 개념 추가 검토
- `cx.collecting_duct_principal_cell` collecting duct principal cell — Registry 개념 추가 검토
- `cx.juxtaglomerular_cell` juxtaglomerular cell — Registry 개념 추가 검토
- `cx.posterior_lobe_of_pituitary_gland` posterior lobe of pituitary gland — Registry 개념 추가 검토
- `cx.axon_terminal` axon terminal — Registry 개념 추가 검토
- `cx.brain_capillary_lumen` brain capillary lumen — Registry 개념 추가 검토
- `cx.brain_interstitial_space` brain interstitial space — Registry 개념 추가 검토
- `cx.extracellular_fluid` extracellular fluid — Registry 개념 추가 검토
- `cx.fetal_capillary` fetal capillary — Registry 개념 추가 검토
- `cx.contralateral_extensor_muscle` contralateral extensor muscle — Registry 개념 추가 검토
- `cx.muscularis_externa` muscularis externa — Registry 개념 추가 검토
- `cx.otolithic_membrane` otolithic membrane — Registry 개념 추가 검토
- `cx.parasympathetic_efferent` parasympathetic efferent — Registry 개념 추가 검토
- `cx.pelvic_splanchnic_afferent` pelvic splanchnic afferent — Registry 개념 추가 검토
- `cx.sacral_micturition_center` sacral micturition center — Registry 개념 추가 검토
- `cx.stretch_receptor_of_bladder` stretch receptor of bladder — Registry 개념 추가 검토
- `cx.synaptic_vesicle` synaptic vesicle — Registry 개념 추가 검토
- `cx.ampulla_of_ductus_deferens` ampulla of ductus deferens — Registry 개념 추가 검토
- `cx.isthmus_of_uterine_tube` isthmus of uterine tube — Registry 개념 추가 검토

## 4. 기전별 부족한 것

| 기전 | 판정 | 필요한 개발 작업 |
|---|---|---|
| A 혈액순환(심장 → 신장 포함) | PARTIALLY_READY | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요) |
| B 폐환기와 기체 교환 | PARTIALLY_READY | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요) |
| C 포도당 소화·흡수 | PARTIALLY_READY | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요) |
| D 인슐린 작용 | MISSING_RULE | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>규칙·데이터 필요: 표적세포·인슐린 수용체·GLUT4 이동 — 자료 미확인, 혈당 변수 없음<br>애니메이션·입자 연출 없음 |
| E 소변 생성 | PARTIALLY_READY | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요) |
| F RAAS | INSUFFICIENT_EVIDENCE | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요) |
| G 배뇨 반사 | PARTIALLY_READY | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>애니메이션·입자 연출 없음 |
| H 림프순환 | INSUFFICIENT_EVIDENCE | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>교환 인터페이스 근거 미확인: if.tissue_fluid_lymph<br>애니메이션·입자 연출 없음 |
| I 근수축 | MISSING_RULE | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>규칙·데이터 필요: 근형질세망 Ca²⁺·가로다리 순환 — 자료·모델 없음(05-C+ 미확보) |
| J 상처 치유 | MISSING_RULE | 규칙·데이터 필요: 단계 전환·병렬 이벤트 타임라인 없음<br>애니메이션·입자 연출 없음 |
| K 죽상경화 | PARTIALLY_READY | 애니메이션·입자 연출 없음 |
| L 감각 전달(시각·평형) | PARTIALLY_READY | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>애니메이션·입자 연출 없음 |
| M 혈액뇌장벽 | PARTIALLY_READY | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>애니메이션·입자 연출 없음 |
| N 세포내이입 | MISSING_ASSET | 모델 없음: fu.endosome<br>애니메이션·입자 연출 없음<br>교재·강의 근거 없음 — 자료 확인 필요 |
| O 성장판 골화 | BLOCKED | 상태 조건 불일치: age_group=adult (필요: growing) — 실행하지 않음<br>모델 없음: fu.growth_plate<br>애니메이션·입자 연출 없음 |
| P 뇌하수체 호르몬 조절 | PARTIALLY_READY | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>애니메이션·입자 연출 없음 |
| Q 생식세포 이동·태반 교환 | INSUFFICIENT_EVIDENCE | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>교환 인터페이스 근거 미확인: if.placenta<br>애니메이션·입자 연출 없음 |
