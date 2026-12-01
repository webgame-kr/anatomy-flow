# 학습 방식(flow_type) 지원표 (STEP 06)

한 콘텐츠가 여러 방식을 함께 쓸 수 있다. 모두 실제 브라우저 완주 기록이 있는 콘텐츠만 세었다.

| 방식 | 쓰는 엔진 | 실행한 콘텐츠 | 상태 |
|---|---|---|---|
| ROUTE_FLOW 이동 경로 | 이동 엔진(path·checkpoint) · Edge path_id · Route Finder | cv.blood_circulation, mx.gas_exchange, mx.glucose_absorption, mx.urine_formation, mx.lymph, mx.hearing, mx.vision_balance, mx.endocytosis, mx.reproduction | PASS |
| CAUSAL_FLOW 원인·결과 | causal_engine · Edge physiology.ops · 질문 사슬 | cv.blood_circulation, cv.hemodynamics, cv.baroreflex, cv.raas, mx.micturition, mx.muscle_contraction, mx.hearing, mx.pituitary_axis, cl.urinary_catheter, rx.antihypertensive, mx.inflammation | PASS |
| STATE_FLOW 상태 변화 | set_variable · visual_state · 타임라인 · biological_state | cv.blood_circulation, cv.cardiac_cycle, mx.gas_exchange, mx.micturition, mx.wound_healing, mx.atherosclerosis, mx.growth_plate | PASS |
| MOLECULAR_FLOW 분자·수용체 | 분자·막 모델 + 이동선 + 수용체(receptor_activate) | mx.glucose_absorption, mx.insulin, mx.urine_formation, mx.muscle_contraction, mx.bbb, mx.endocytosis, rx.antihypertensive | PASS |
| PARALLEL_FLOW 병렬 | 갈래 par → condition + requires(합류), 타임라인 parallel | cv.cardiac_cycle, mx.inflammation | PASS |
| FEEDBACK_FLOW 되먹임 | feedback_engine(loop, 음성·양성 구분, 반복 제한) | cv.baroreflex, cv.raas, mx.insulin, mx.micturition, mx.pituitary_axis, rx.antihypertensive | PASS |
| PATHOLOGY_FLOW 병태 | 병태 전용 모델·상태 + 정상 비교 | mx.wound_healing, mx.atherosclerosis, mx.inflammation | PASS |
| CLINICAL_FLOW 임상 술기 | clinical 필드 + order·find_error·rationale 문제 | cl.urinary_catheter | PASS |
| INTERACTIVE_SIMULATION 상호작용 실험 | 생리 모니터 자유 실험·자동 관찰(별도 문맥) | cv.hemodynamics, rx.antihypertensive | PASS |

## 문제 종류

| kind | 문제 수 |
|---|---|
| typing | 233 |
| choice | 4 |
| structure | 3 |
| nursing_order | 3 |
| find_error | 3 |
| direction | 3 |
| compare | 3 |
| cause | 2 |
| rationale | 2 |
| result | 2 |
| type_en | 1 |
| order | 1 |

- `typing`은 종류를 따로 적지 않은 기존 타이핑 문제다. 계산(calculation) 문제는 cv.hemodynamics에 있으나 종류 표시가 없는 기존 형식이라 typing에 들어 있다.
- type_ko 표시를 단 문제는 없다. 한글·영문 입력은 허용 정답으로 함께 받는다.

## 공통 이벤트 17종

| 이벤트 | 쓰는 곳 | 기존 엔진 |
|---|---|---|
| LOAD_SCENE | lesson | lesson.scene (콘텐츠를 열 때) · transition_type scene |
| FOCUS_STRUCTURE | scene | camera_focus |
| HIGHLIGHT_STRUCTURE | scene | highlight |
| SHOW_STRUCTURE | scene | set_visibility true |
| HIDE_STRUCTURE | scene | set_visibility false |
| MOVE_ACTOR | edge | path_id·checkpoint_id → actor_move_to_checkpoint |
| PLAY_ANIMATION | edge | timeline_id → timeline_play (끝나야 진행) |
| CHANGE_STATE | edge | set_variable 이벤트 · physiology.ops causal_apply/state_set |
| EMIT_SIGNAL | edge | physiology.ops signal_emit |
| TRANSFER_SUBSTANCE | edge | 물질 Actor의 경로 이동 · 교환 경로 |
| SWITCH_SCALE | edge | transition_type scene → scale_change |
| ASK_QUESTION | node | prompt·accepted_answers·question |
| WAIT_FOR_CONDITION | edge | condition · requires |
| START_PARALLEL | timeline | 타임라인 parallel · 병렬 갈래(par) |
| END_PARALLEL | timeline | parallel 끝 · 합류 노드 requires |
| CHECKPOINT | edge | checkpoint_id + Python commit (실패하면 rollback) |
| COMPLETE_LESSON | lesson | complete |

실행 시험: `tests/event-scenarios.js` `run()` — 17종 모두 실행, 24개 확인 통과(이동 실패 → 진행 안 함 → 복구 포함).

## 시각 수준

| 콘텐츠 | 수준 |
|---|---|
| cv.blood_circulation | MULTISCALE_INTERACTIVE |
| cv.cardiac_cycle | CONCEPTUAL_3D |
| cv.hemodynamics | STATE_INTERACTIVE |
| cv.baroreflex | STATE_INTERACTIVE |
| cv.raas | STATE_INTERACTIVE |
| mx.gas_exchange | ANIMATED_3D |
| mx.glucose_absorption | ANIMATED_3D |
| mx.insulin | ANIMATED_3D |
| mx.urine_formation | ANIMATED_3D |
| mx.micturition | ANIMATED_3D |
| mx.lymph | ANIMATED_3D |
| mx.muscle_contraction | ANIMATED_3D |
| mx.wound_healing | ANIMATED_3D |
| mx.atherosclerosis | ANIMATED_3D |
| mx.hearing | ANIMATED_3D |
| mx.vision_balance | ANIMATED_3D |
| mx.bbb | ANIMATED_3D |
| mx.endocytosis | ANIMATED_3D |
| mx.growth_plate | ANIMATED_3D |
| mx.pituitary_axis | ANIMATED_3D |
| mx.reproduction | ANIMATED_3D |
| cl.urinary_catheter | ANIMATED_3D |
| rx.antihypertensive | STATE_INTERACTIVE |
| mx.inflammation | ANIMATED_3D |
