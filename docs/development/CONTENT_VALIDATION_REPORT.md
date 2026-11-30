# 콘텐츠 검증 (STEP 05-G)

시험: `tests/lesson-bot.js`(실제 play.html, 헤드리스 Edge + GPU). 문제마다 오답 1회 → 상태 유지 확인, 동의어를 번갈아 입력, 3번째 문제에서 일시정지·계속, 끝까지 진행, 기록 저장, 암기·추론 모드 시작, 재시작. 자료 교재 대조는 AI가 했고 전문가 검토가 아니다.

| 수업 | 결과 | 진행 | 물질 이동이 있던 단계 | 오답 때 상태 유지 | 콘솔 오류 | 비고 |
|---|---|---|---|---|---|---|
| cv.blood_circulation 혈액순환: 정맥 환류에서 체순환까지 | PASS | 15/16 | 14 | 15 | 0 |  |
| cv.cardiac_cycle 심장주기: 판막과 심실의 다섯 단계 (개념 모델) | PASS | 6/6 | 3 | 6 | 0 |  |
| cv.hemodynamics 혈압과 심박출량: 계산과 방향 예측 (생리 상태) | PASS | 13/13 | 0 | 13 | 0 |  |
| cv.baroreflex 압력수용체 반사 (생리 상태) | PASS | 10/10 | 1 | 10 | 0 |  |
| cv.raas RAAS: 레닌-안지오텐신-알도스테론 (생리 상태) | PASS | 10/10 | 0 | 10 | 0 |  |
| mx.gas_exchange 폐환기와 기체 교환: 공기에서 혈액까지 | PASS | 10/10 | 9 | 10 | 0 |  |
| mx.glucose_absorption 포도당의 소화·흡수: 위에서 간까지 | PASS | 9/9 | 8 | 9 | 0 |  |
| mx.insulin 인슐린 작용: 베타세포에서 표적세포까지 | PASS | 9/9 | 8 | 9 | 0 |  |
| mx.urine_formation 소변 생성: 여과·재흡수·분비에서 요관까지 | PASS | 11/11 | 10 | 11 | 0 |  |
| mx.micturition 배뇨 반사: 저장에서 배출까지 | PASS | 9/9 | 8 | 9 | 0 |  |
| mx.lymph 림프순환: 조직액에서 정맥까지 | PASS | 9/9 | 8 | 9 | 0 |  |
| mx.muscle_contraction 골격근 수축: 신경 신호에서 필라멘트 미끄러짐까지 | PASS | 10/10 | 9 | 10 | 0 |  |
| mx.wound_healing 상처 치유: 응고·염증에서 성숙까지 | PASS | 9/9 | 8 | 9 | 0 |  |
| mx.atherosclerosis 죽상경화: 정상 동맥에서 복합 병변까지 | PASS | 9/9 | 8 | 9 | 0 |  |
| mx.hearing 청각 전달: 바닥막 진동에서 달팽이신경까지 | PASS | 9/9 | 8 | 9 | 0 |  |
| mx.vision_balance 감각 전달: 망막의 시각과 안뜰의 평형 | PASS | 11/11 | 10 | 11 | 0 |  |
| mx.bbb 혈액뇌장벽: 막히는 길과 지나는 길 | PASS | 8/8 | 6 | 8 | 0 |  |
| mx.endocytosis 세포내이입과 분해: 막에서 리소좀까지 | PASS | 7/7 | 6 | 7 | 0 |  |
| mx.growth_plate 성장판: 연골내 골화의 다섯 영역 | PASS | 8/8 | 7 | 8 | 0 |  |
| mx.pituitary_axis 뇌하수체 축: 시상하부에서 갑상샘까지의 되먹임 | PASS | 9/9 | 8 | 9 | 0 |  |
| mx.reproduction 생식세포의 이동과 태반 교환 | PASS | 15/15 | 14 | 15 | 0 |  |

- cv.blood_circulation의 문제 16개 가운데 한 갈래(상대정맥 또는 하대정맥)만 지나므로 15단계가 완주다.
- 실제 한글 자판 입력(IME)과 실제 휴대폰은 NOT TESTED.
- 생성 때 검사: 없는 모델·구조·Anchor·노드, 빈 정답·설명, 선언하지 않은 변수는 생성을 막는다(`tools/content/make_flow_lessons.py`).
