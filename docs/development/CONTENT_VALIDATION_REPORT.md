# 콘텐츠 검증 (STEP 06)

- 데이터 검사: `python tools/content/content_factory.py validate` — 오류 0이어야 등록·공개된다. 경고 23건은 자료 근거가 없는 문제다(삭제하지 않고 화면에 근거 수를 표시).
- 실행 검사: `tests/lesson-bot.js` — 오답이면 상태 유지, 동의어, 일시정지, 문제판 버튼(선택·여러 개·순서)과 3D 선택, 틀린 선택지의 까닭, 세 학습 모드 시작, 재시작, 기록 저장.
- 기록은 `content/lessons/runs.json`이며 콘텐츠 내용의 해시를 함께 둔다. 내용이 바뀌면 다시 실행하기 전까지 비공개가 된다.
- 검사기 자체 시험: `python tests/test_content_factory.py`(일부러 망가뜨린 콘텐츠 21종을 오류로 잡음).

| 콘텐츠 | 오류 | 경고 | 브라우저 완주 | 콘솔 오류 | 자료 상태 |
|---|---|---|---|---|---|
| cv.blood_circulation | 0 | 0 | PASS 24/29 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| cv.cardiac_cycle | 0 | 0 | PASS 6/6 | 0 | TEXTBOOK_CHECKED FIGURE_CHECKED EXPERT_REVIEW_PENDING |
| cv.hemodynamics | 0 | 0 | PASS 13/13 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED FIGURE_CHECKED PHYSIOLOGY_CHECKED EXPERT_REVIEW_PENDING |
| cv.baroreflex | 0 | 0 | PASS 10/10 | 0 | LECTURE_CHECKED PHYSIOLOGY_CHECKED EXPERT_REVIEW_PENDING |
| cv.raas | 0 | 0 | PASS 10/10 | 0 | LECTURE_CHECKED PHYSIOLOGY_CHECKED EXPERT_REVIEW_PENDING |
| mx.gas_exchange | 0 | 0 | PASS 10/10 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.glucose_absorption | 0 | 0 | PASS 9/9 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.insulin | 0 | 1 | PASS 9/9 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.urine_formation | 0 | 0 | PASS 11/11 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.micturition | 0 | 0 | PASS 9/9 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.lymph | 0 | 5 | PASS 9/9 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED SOURCE_INSUFFICIENT EXPERT_REVIEW_PENDING |
| mx.muscle_contraction | 0 | 1 | PASS 10/10 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.wound_healing | 0 | 0 | PASS 9/9 | 0 | LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.atherosclerosis | 0 | 0 | PASS 9/9 | 0 | LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.hearing | 0 | 0 | PASS 9/9 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.vision_balance | 0 | 0 | PASS 11/11 | 0 | LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.bbb | 0 | 1 | PASS 8/8 | 0 | LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.endocytosis | 0 | 4 | PASS 7/7 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED SOURCE_INSUFFICIENT EXPERT_REVIEW_PENDING |
| mx.growth_plate | 0 | 8 | PASS 8/8 | 0 | SOURCE_INSUFFICIENT EXPERT_REVIEW_PENDING |
| mx.pituitary_axis | 0 | 1 | PASS 9/9 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| mx.reproduction | 0 | 1 | PASS 15/15 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED EXPERT_REVIEW_PENDING |
| cl.urinary_catheter | 0 | 0 | PASS 17/17 | 0 | TEXTBOOK_CHECKED EXPERT_REVIEW_PENDING |
| rx.antihypertensive | 0 | 0 | PASS 14/14 | 0 | TEXTBOOK_CHECKED LECTURE_CHECKED PHYSIOLOGY_CHECKED EXPERT_REVIEW_PENDING |
| mx.inflammation | 0 | 1 | PASS 9/9 | 0 | TEXTBOOK_CHECKED EXPERT_REVIEW_PENDING |

- 실제 휴대폰, 실제 한글 자판 입력(IME), 전문가 검토: NOT TESTED.
- EXPERT_REVIEWED 0.
