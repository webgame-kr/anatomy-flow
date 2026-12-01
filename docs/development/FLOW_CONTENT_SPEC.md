# 공통 콘텐츠 규격 (STEP 06)

기존 lesson v2 형식(`docs/FLOW_SPEC_v0.1.md` 6·8장)을 그대로 쓴다. 이 문서는 STEP 06에서 더한 칸과, 요구서 이름이 실제 어느 칸인지 적는다. 문자열로 된 실행 코드는 쓰지 않는다(검사기가 막는다).

## 1. 요구서 이름 ↔ 실제 칸

| 요구서 | 실제 칸 | 파일 |
|---|---|---|
| lesson_id · lesson_version | `id` · `content_version` | lesson.json |
| title_ko | `title` | lesson.json |
| title_en | 없음(화면에서 쓰지 않음) | - |
| subject · chapter · difficulty · flow_types · prerequisite_lessons | `subjects` · `chapter` · `difficulty` · `flow_types` · `prerequisites` | tools/content/lesson_meta.json → index.json |
| learning_objectives · mechanism_ids | `objectives` · `mechanism_id` | lesson.json |
| required_asset_ids | `required_models` | lesson.json |
| required_anatomical_ids | 노드 `anatomical_id`(검사기가 장면에서 확인) | lesson.json |
| required_relationships · paths · interfaces | Edge `path_id` · `checkpoint_id`, 기전의 `routes`·`interfaces` | lesson.json, mechanisms.json |
| required_molecules · state_variables | `required_models`의 `mol.*` · `variables`와 `physiology.monitor` | lesson.json |
| initial_state | `variables` · `physiology.scenario` · `initial_visual_state` | lesson.json |
| scenes · learning_nodes · transitions · events | `scene` · `nodes` · `edges` · 노드·Edge의 `events` | lesson.json |
| questions | 노드 `prompt`·`reason_prompt`·`accepted_answers`·`question` | lesson.json |
| completion_conditions | `complete` | lesson.json |
| source_reference_ids | 노드 `lecture_check.refs`(별칭 + 쪽) | lesson.json |
| verification_status | index.json에 자동 계산 | index.json |
| limitations | `limits` · `verification_note` | lesson.json |

## 2. 문제(question)

`question`이 없으면 기존 타이핑 문제다. 판정은 모두 Python의 허용 정답 비교다.

| input | 칸 | 허용 정답에 들어가는 글자 |
|---|---|---|
| typing | kind만 | accepted_answers 그대로 |
| choice | choices[{text, correct, why}] 정답 1개 | 맞는 text |
| multi | choices, 정답 1개 이상 | 맞는 text를 적힌 순서대로 ` \| `로 이음 |
| order | items[순서대로], why[항목마다] | items를 ` > `로 이음 |
| pick | wrong{구조 ID: 틀린 까닭}(선택) | anatomical_id + 이름 |

kind: type_ko · type_en · structure · choice · multi · order · cause · result · direction · compare · nursing_order · find_error · rationale · calculation.

- 선택지마다 `why`(맞거나 틀린 까닭)가 없으면 콘텐츠를 불러오지 않는다.
- 화면은 선택지를 섞고, 번호(1·2·3)나 문장 타이핑으로도 답할 수 있다.
- 구조 찾기 중에는 암기·추론 모드에서 이름표·Hover 이름·위치 강조를 숨긴다.

## 3. 병렬 갈래(par)

생성기 원본에서 이어진 단계에 같은 `par` 이름을 적는다. 앞 단계에서 모든 갈래가 함께 열리고, 어느 쪽부터 풀어도 된다. 모두 끝나야 다음 노드가 열린다(`requires`). 새 엔진 없이 Edge `condition`과 `requires`로 만든다.

## 4. 생리 모델 다시 쓰기

`physiology.visual_bindings: false`이면 생리 모델의 계산·모니터만 쓰고 개념 장면용 시각 바인딩은 뺀다. 그래서 같은 모델을 미세 장면에서도 쓸 수 있다.

## 5. 이벤트 17종

이름과 기존 명령의 대응은 `tools/content/event_map.py`와 `FLOW_TYPE_SUPPORT_MATRIX.md`에 있다. 노드 도착 이벤트로 바꾼 것은 event_id · target_id · command(매개변수) · when(조건) · blocking · completion_condition · failure · source_reference_ids를 갖는다. 다음 단계는 Edge가 정한다(이벤트가 정하지 않음).

## 6. 임상 술기(clinical)

CLINICAL_FLOW이면 purpose · contraindications · cautions · supplies · anatomy · ordered_steps · flexible_steps · assessment · safety_checks · end_condition이 모두 있어야 한다. 단계별 까닭은 문제의 `why`, 잘못했을 때의 결과는 find_error·result 문제로 쓴다. 순서를 지켜야 하는 단계만 order 문제로 낸다. 자료와 최신 지침이 다를 수 있으면 `SOURCE_CONFLICT_REPORT.md`에 적고 정답으로 쓰지 않는다.

## 7. 상태와 공개

| 상태 | 뜻 | 목록에 보임 |
|---|---|---|
| BLOCKED | 검사 오류 | 아니오 |
| NOT_RUN | 완주 기록이 없거나 내용이 바뀜 | 아니오 |
| PARTIALLY_PLAYABLE | 완주 + 자료 근거 절반 미만 | 예(표시) |
| PLAYABLE | 완주 + 근거 절반 이상 | 예 |

어느 상태도 전문가 검토를 뜻하지 않는다.

## 8. 연출 설정 (STEP 06-B, `content/cinema/lessons.json`)

| 요구서 이름 | 실제 칸 |
|---|---|
| focus_anatomical_ids | `focus`(장기·부위 키), 노드의 `anatomical_id` |
| context_anatomical_ids | `context` |
| occluding_anatomical_ids | 자동(카메라와 대상 사이 광선 검사) |
| visibility_preset | body · region · organ · inside · vascular |
| camera_mode | 9종(BODY_OVERVIEW … RETURN_TO_BODY) |
| camera_target · follow_actor_id | 노드 구조 · 콘텐츠 `actor_id` |
| camera_distance · follow_style | 같은 이름(없으면 크기에 맞춰 자동) |
| camera_transition_duration | 화면 방식(몰입·학습)과 카메라 속도 설정으로 정함(노드별 칸 없음) |
| transition_type · path_id · animation_ids | 기존 Edge 칸 |
| scale_transition_id | 기존 Edge `scale` |
| restore_previous_view | `insert`(장기를 보여 준 뒤 항상 되돌아옴) |

확대 모형 콘텐츠는 `models`(모형 → 장기)만 있으면 전신 시작·장기 사이 이동·복귀가 자동으로 만들어진다.


## 9. 대표 콘텐츠 칸 (STEP 07)

| 칸 | 뜻 |
|---|---|
| 노드 `variants.memory`·`variants.reasoning` | 모드별 문제. `prompt`, `reason_prompt`, `accepted_answers`, `hint`, `question`, `explanation`, `lecture_check`. 적지 않은 칸은 기본 노드 값 |
| Edge `pre_timeline_id` | 이동 앞에 끝나야 하는 타임라인(판막 열림). 실패하면 이동하지 않음 |
| `sections[{id, title, node}]` | 구간 표시줄 |
| `scenes[{title, node}]` | 끝난 뒤 다시 볼 장면 |
| `hud` | 화면에 보일 상태(판막 등). 가이드 모드에서만 |
