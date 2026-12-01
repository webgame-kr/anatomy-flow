# 재사용 보고 (STEP 06)

새 콘텐츠 3개는 새 3D 모델·새 생리 변수·새 엔진 모듈 없이 만들었다. 새로 더한 화면 코드는 문제판(`js/play/question-panel.js`) 하나이며 모든 콘텐츠가 함께 쓴다.

| 새 콘텐츠 | 모델 | 다른 콘텐츠와 함께 쓰는 모델 | 새 모델 | 다시 쓴 생리 모델 | 새 생리 변수 | 모델 목록 |
|---|---|---|---|---|---|---|
| cl.urinary_catheter | 2 | 1 | 0 | - | 0 | fu.female_sagittal, fu.bladder_section |
| rx.antihypertensive | 4 | 1 | 0 | cardiovascular-model.json | 0 | tis.cardiac_muscle, fu.vessel_walls, fu.nephron, mol.ace |
| mx.inflammation | 4 | 0 | 0 | - | 0 | cell.mast_cell, fu.capillary_types, cell.neutrophil, cell.macrophage |

"다른 콘텐츠와 함께 쓰는 모델"이 아닌 것도 STEP 05에서 만든 라이브러리 모델이며 이번에 처음 학습에 연결했다.

## 여러 콘텐츠가 함께 쓰는 모델

| 모델 | 콘텐츠 수 | 콘텐츠 |
|---|---|---|
| bp3d-cv-heart | 5 | cv.blood_circulation, cv.cardiac_cycle, cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-cv-aorta | 5 | cv.blood_circulation, cv.cardiac_cycle, cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-cv-vena-cava | 5 | cv.blood_circulation, cv.cardiac_cycle, cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-cv-pulmonary-vessels | 5 | cv.blood_circulation, cv.cardiac_cycle, cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-cv-systemic-vessels | 5 | cv.blood_circulation, cv.cardiac_cycle, cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-cv-heart-v2-regions | 5 | cv.blood_circulation, cv.cardiac_cycle, cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-cv-heart-v2-valves-rig | 5 | cv.blood_circulation, cv.cardiac_cycle, cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-urinary-whole | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-endocrine-whole | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-digestive-abdomen | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| za-resp-lung-lobes | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-nervous-head-neck-brain-left | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-nervous-head-neck-brain-right1 | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-nervous-head-neck-brain-mid | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| za-nervous-peripheral | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-cardiovascular-abdomen-arteries | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-cardiovascular-abdomen-arteries-composite | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-cardiovascular-abdomen-veins | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| bp3d-cardiovascular-head-neck-arteries | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| micro-fu-renal-corpuscle | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| micro-fu-adrenal-cortex | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| micro-fu-nephron | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| micro-fu-pituitary | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| micro-fu-vessel-walls | 3 | cv.hemodynamics, cv.baroreflex, cv.raas |
| mem.plasma_membrane_transport | 2 | mx.glucose_absorption, mx.insulin |
| fu.nephron | 2 | mx.urine_formation, rx.antihypertensive |
| fu.bladder_section | 2 | mx.micturition, cl.urinary_catheter |

## 다시 쓴 엔진 기능

| 기능 | 유치도뇨 | 항고혈압제 | 염증 |
|---|---|---|---|
| 흐름 엔진·판정·기록(Python) | 사용 | 사용 | 사용 |
| 이동선·Checkpoint·Actor | 사용 | 사용 | 사용 |
| 타임라인·재질 애니메이션 | 사용 | 사용 | 사용 |
| 생리 상태(begin → commit → rollback) | - | 사용 | - |
| 인과·되먹임 계산 | - | 사용 | - |
| 병렬 갈래 + 합류 | - | - | 사용 |
| 3D 구조 찾기 | 사용 | 사용 | - |
| 선택·여러 개·순서 문제 | 사용 | 사용(순서 제외) | 사용 |

생성기 확장 뒤 기존 생성 콘텐츠 16개의 JSON은 바이트 단위로 같았다(회귀 없음).
