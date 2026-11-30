# 기전 학습 콘텐츠 현황 (STEP 06)

기준 기전 21개: PLAYABLE 18 · PARTIALLY_PLAYABLE 3. 추가 콘텐츠 4개.

- 진행 = 실제 브라우저(play.html, 헤드리스 Edge)에서 `tests/lesson-bot.js`로 끝까지 간 단계다. 혈액순환은 갈림길 하나만 지나므로 15/16이 완주다.
- PARTIALLY_PLAYABLE = 끝까지 실행되지만 자료 근거가 절반 미만. 근거가 늘기 전에는 올리지 않는다.
- MISSING_ASSET·MISSING_PATH·MISSING_RULE·MISSING_ANIMATION·MISSING_QUESTION·BLOCKED = 0(검사기 기준). "전신 3D 통로 없음"은 실행을 막지 않는 한계다. 전신 연결망까지 요구하는 준비도 검사(`mechanism_resolver.py`)의 MISSING_RULE·INSUFFICIENT_EVIDENCE·BLOCKED 판정은 그대로 남아 있다(`MECHANISM_REQUIREMENTS_REPORT.md`).
- 모든 콘텐츠는 EXPERT_REVIEW_PENDING이다.

| 기전 | 콘텐츠 | 진행 | 자료 근거 | 상태 | 한계 |
|---|---|---|---|---|---|
| 압력수용체 반사 (cv.baroreflex) | cv.baroreflex | 10/10 | 10/10 | PLAYABLE | - |
| 심장주기 (cv.cardiac_cycle) | cv.cardiac_cycle | 6/6 | 6/6 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만) |
| 혈압과 심박출량 (cv.hemodynamics) | cv.hemodynamics | 13/13 | 13/13 | PLAYABLE | - |
| RAAS(생리 상태) (cv.raas) | cv.raas | 10/10 | 10/10 | PLAYABLE | - |
| 혈액순환(심장 → 신장 포함) (mx.A_circulation) | cv.blood_circulation | 15/16 | 16/16 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만) |
| 폐환기와 기체 교환 (mx.B_gas_exchange) | mx.gas_exchange | 10/10 | 10/10 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 포도당 소화·흡수 (mx.C_glucose_absorption) | mx.glucose_absorption | 9/9 | 9/9 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 인슐린 작용 (mx.D_insulin) | mx.insulin | 9/9 | 8/9 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 소변 생성 (mx.E_urine_formation) | mx.urine_formation | 11/11 | 11/11 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| RAAS (mx.F_raas) | cv.raas | 10/10 | 10/10 | PLAYABLE | - |
| 배뇨 반사 (mx.G_micturition) | mx.micturition | 9/9 | 9/9 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 림프순환 (mx.H_lymph) | mx.lymph | 9/9 | 4/9 | PARTIALLY_PLAYABLE | INSUFFICIENT_EVIDENCE; 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 근수축 (mx.I_muscle_contraction) | mx.muscle_contraction | 10/10 | 9/10 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 상처 치유 (mx.J_wound_healing) | mx.wound_healing | 9/9 | 9/9 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 죽상경화 (mx.K_atherosclerosis) | mx.atherosclerosis | 9/9 | 9/9 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 감각 전달(시각·평형) (mx.L_sensory) | mx.vision_balance | 11/11 | 11/11 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 혈액뇌장벽 (mx.M_bbb) | mx.bbb | 8/8 | 7/8 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 세포내이입 (mx.N_endocytosis) | mx.endocytosis | 7/7 | 3/7 | PARTIALLY_PLAYABLE | INSUFFICIENT_EVIDENCE; 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 성장판 골화 (mx.O_growth_plate) | mx.growth_plate | 8/8 | 0/8 | PARTIALLY_PLAYABLE | INSUFFICIENT_EVIDENCE; 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 뇌하수체 호르몬 조절 (mx.P_pituitary_axis) | mx.pituitary_axis | 9/9 | 8/9 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 생식세포 이동·태반 교환 (mx.Q_reproductive) | mx.reproduction | 15/15 | 14/15 | PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 3D 통로 없음(확대 모형 사이 교육용 이동선) |

## 기준 밖 콘텐츠

| 콘텐츠 | 진행 | 자료 근거 | 상태 | 학습 방식 |
|---|---|---|---|---|
| mx.hearing 청각 전달: 바닥막 진동에서 달팽이신경까지 | 9/9 | 9/9 | PLAYABLE | ROUTE_FLOW, CAUSAL_FLOW |
| cl.urinary_catheter 여성 유치도뇨: 해부에서 삽입·관리까지 | 17/17 | 17/17 | PLAYABLE | CLINICAL_FLOW, CAUSAL_FLOW |
| rx.antihypertensive 항고혈압제 작용: 심장·혈관·콩팥에서 | 14/14 | 14/14 | PLAYABLE | CAUSAL_FLOW, MOLECULAR_FLOW, FEEDBACK_FLOW, INTERACTIVE_SIMULATION |
| mx.inflammation 염증 반응: 혈관반응과 세포반응이 함께 | 9/9 | 9/9 | PLAYABLE | PARALLEL_FLOW, PATHOLOGY_FLOW, CAUSAL_FLOW |
