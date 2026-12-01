# 기전 재사용 (STEP 07 FINAL)

생성: `tools/content/make_final_reports.py`

| HUD 유형 | 콘텐츠 |
|---|---|
| CAUSAL | rx.antihypertensive |
| CLINICAL | cl.urinary_catheter |
| FEEDBACK | cv.baroreflex, cv.raas, mx.micturition, mx.pituitary_axis |
| INTERACTIVE_SIMULATION | cv.hemodynamics |
| MOLECULAR | mx.insulin, mx.muscle_contraction, mx.bbb, mx.endocytosis |
| PARALLEL | mx.inflammation |
| PATHOLOGY | mx.atherosclerosis |
| ROUTE | cv.blood_circulation, mx.gas_exchange, mx.glucose_absorption, mx.urine_formation, mx.lymph, mx.hearing, mx.vision_balance, mx.reproduction |
| STATE | cv.cardiac_cycle, mx.wound_healing, mx.growth_plate |

| 연출 종류 | 콘텐츠 수 |
|---|---|
| anatomy | 1 |
| body | 4 |
| models | 19 |

같은 모형을 함께 쓰는 예(장면 GLB):

- fu.nephron.glb: 5개 콘텐츠
- vena-cava.glb: 5개 콘텐츠
- systemic-vessels.glb: 5개 콘텐츠
- pulmonary-vessels.glb: 5개 콘텐츠
- heart.glb: 5개 콘텐츠
- heart-v2-ventricle-regions.glb: 5개 콘텐츠
- heart-v2-valves-rig.glb: 5개 콘텐츠
- aorta.glb: 5개 콘텐츠
- fu.vessel_walls.glb: 4개 콘텐츠
- fu.renal_corpuscle.glb: 4개 콘텐츠
- fu.pituitary.glb: 4개 콘텐츠
- za-lung-lobes.glb: 3개 콘텐츠

## 대표 기전

| 기전 | 연출 | HUD | 문제 입력 | 정답 용어 자료 확인 | 해설 자료 일치 | 이어하기 |
|---|---|---|---|---|---|---|
| 혈액순환 | anatomy | ROUTE | typing | 29/29 | 21/29 | 예 |
| 심장주기 | body | STATE | typing | 6/6 | 5/6 | 예 |
| 혈역학 | body | INTERACTIVE_SIMULATION | typing | 9/13 | 11/13 | 예 |
| 압력수용체 반사 | body | FEEDBACK | typing | 10/10 | 10/10 | 예 |
| RAAS | body | FEEDBACK | typing | 9/10 | 10/10 | 예 |
| 기체 교환 | models | ROUTE | typing | 8/10 | 8/10 | 예 |
| 소변 생성 | models | ROUTE | typing | 10/11 | 11/11 | 예 |
| 근수축 | models | MOLECULAR | typing | 9/10 | 8/10 | 예 |
| 상처 치유 | models | STATE | typing | 8/9 | 9/9 | 예 |
