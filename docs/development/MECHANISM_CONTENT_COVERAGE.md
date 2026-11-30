# 기전 학습 콘텐츠 현황 (STEP 05-G)

| 지표 | 이전 | 지금 |
|---|---|---|
| 기준 기전 | 21 | 21 |
| 학습 콘텐츠가 있는 기전 | 6 | 21 |
| PLAYABLE(12개 조건, 문제 절반 이상에 자료 근거) | 6(당시 기준) | 18 |
| PARTIALLY_PLAYABLE(끝까지 실행되지만 자료 근거가 절반 미만) | 0 | 3 |
| 미구현 | 15 | 0 |
| 추가 기전(21개 밖) | - | 청각 전달 1 |

- 실행 = 실제 브라우저에서 `tests/lesson-bot.js`로 처음부터 끝까지 진행한 결과다. 오답 때 상태 유지, 일시정지, 재시작, 세 학습 모드 시작, 기록 저장을 함께 본다.
- RULES_READY는 생리 상태 엔진(수치 규칙)을 쓰는 기전에만 준다. 새 콘텐츠는 방향 변수만 표시하며 수치를 계산하지 않는다.
- CONNECTIVITY_READY는 전신 연결망의 3D 경로까지 있을 때만 준다. 새 콘텐츠의 이동선은 확대 모형 사이의 교육용 순서선이다.
- 전문가 검토 0(모두 MEDICAL_REVIEW_PENDING).

| 기전 | 수업 | 문제 | 자료 근거 | 상태 | 부족한 것 |
|---|---|---|---|---|---|
| 압력수용체 반사 (cv.baroreflex) — 기존 | cv.baroreflex | 10 | 10 | ASSETS_READY CONNECTIVITY_READY RULES_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | - |
| 심장주기(판막·심실 개념 모델) (cv.cardiac_cycle) — 기존 | cv.cardiac_cycle | 6 | 6 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 정량 생리 규칙 없음(방향 표시만) |
| 혈압과 심박출량 (cv.hemodynamics) — 기존 | cv.hemodynamics | 13 | 13 | ASSETS_READY CONNECTIVITY_READY RULES_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | - |
| RAAS (cv.raas) — 기존 | cv.raas | 10 | 10 | ASSETS_READY CONNECTIVITY_READY RULES_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | - |
| 혈액순환(심장 → 신장 포함) (mx.A_circulation) — 기존 | cv.blood_circulation | 16 | 16 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 폐환기와 기체 교환 (mx.B_gas_exchange) | mx.gas_exchange | 10 | 10 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 포도당 소화·흡수 (mx.C_glucose_absorption) | mx.glucose_absorption | 9 | 9 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 인슐린 작용 (mx.D_insulin) | mx.insulin | 9 | 8 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 자료 근거 있는 문제 8/9; 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 소변 생성 (mx.E_urine_formation) | mx.urine_formation | 11 | 11 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| RAAS (mx.F_raas) — 기존 | cv.raas | 10 | 10 | ASSETS_READY RULES_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 배뇨 반사 (mx.G_micturition) | mx.micturition | 9 | 9 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 림프순환 (mx.H_lymph) | mx.lymph | 9 | 4 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PARTIALLY_PLAYABLE | 자료 근거 있는 문제 4/9; 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 근수축 (mx.I_muscle_contraction) | mx.muscle_contraction | 10 | 9 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 자료 근거 있는 문제 9/10; 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 상처 치유 (mx.J_wound_healing) | mx.wound_healing | 9 | 9 | ASSETS_READY CONNECTIVITY_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 정량 생리 규칙 없음(방향 표시만) |
| 죽상경화 (mx.K_atherosclerosis) | mx.atherosclerosis | 9 | 9 | ASSETS_READY CONNECTIVITY_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 정량 생리 규칙 없음(방향 표시만) |
| 감각 전달(시각·평형) (mx.L_sensory) | mx.vision_balance | 11 | 11 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 혈액뇌장벽 (mx.M_bbb) | mx.bbb | 8 | 7 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 자료 근거 있는 문제 7/8; 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 세포내이입 (mx.N_endocytosis) | mx.endocytosis | 7 | 3 | CONNECTIVITY_READY ANIMATION_READY QUESTIONS_READY PARTIALLY_PLAYABLE | 자료 근거 있는 문제 3/7; 정량 생리 규칙 없음(방향 표시만) |
| 성장판 골화 (mx.O_growth_plate) | mx.growth_plate | 8 | 0 | ASSETS_READY CONNECTIVITY_READY ANIMATION_READY QUESTIONS_READY PARTIALLY_PLAYABLE | 자료 근거 있는 문제 0/8; 정량 생리 규칙 없음(방향 표시만) |
| 뇌하수체 호르몬 조절 (mx.P_pituitary_axis) | mx.pituitary_axis | 9 | 8 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 자료 근거 있는 문제 8/9; 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 생식세포 이동·태반 교환 (mx.Q_reproductive) | mx.reproduction | 15 | 14 | ASSETS_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 자료 근거 있는 문제 14/15; 정량 생리 규칙 없음(방향 표시만); 전신 Atlas의 3D 통로 없음(확대 모형 사이 교육용 이동선) |
| 청각 전달(05-G 추가) (mx.R_hearing) | mx.hearing | 9 | 9 | ASSETS_READY CONNECTIVITY_READY ANIMATION_READY QUESTIONS_READY PLAYABLE | 정량 생리 규칙 없음(방향 표시만) |
