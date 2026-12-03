# 기전 우선 콘텐츠 명세 (STEP 08 REBUILD, 2026-12-03)

08-R 명세(`../step08r/MECHANISM_FIRST_CONTENT_SPEC.md`)를 잇는다. 아래가 새로 정한 것이다.

## 1. 계층

과목 → 단원 → 분류 → 기전 모듈 → FLOW. 원본 `tools/content/pharm/mechanism_registry.py`의 `PHARM_HIERARCHY`·`MICRO_HIERARCHY`. 생성 파일 `content/mechanisms/hierarchy.json`.

- 모듈 = 기전 하나(예: "PBP 억제 → 교차결합 감소"). 한 모듈에 FLOW가 0개 이상.
- 상태: NOT_STARTED, SOURCE_REVIEWED, MECHANISM_DEFINED, ASSET_READY, ANIMATION_READY, FLOW_PLAYABLE, SOURCE_VALIDATED, BROWSER_VALIDATED, USER_REVIEWED.
- QUIZ 단원은 단원 칸(`quiz_lessons`)에 따로 단다.

## 2. 약물 기전 프로필

필수 칸: drug_id, generic_name_en, name_ko, drug_class_ids, primary_target_ids, secondary_target_ids, receptor_subtypes, action_types, selectivity_profile, mechanism_ids, affected_anatomical_ids, affected_cell_types, direct_effects, downstream_effects, drug_specific_branches, evidence_refs, validation_status.
부작용·금기·상호작용 목록, 상품명, 용량은 넣지 않는다.

## 3. FLOW 문서(content/mechanisms/<id>.json) 추가 칸

| 칸 | 뜻 |
|---|---|
| `mechanism_class` | 기전 하나(예: `cell_wall.precursor_binding`) |
| `primary_target` | 표적 ID(프로필의 주 표적과 같아야 함) |
| `forbid` | 비교 단계가 아니면 나오면 안 되는 다른 기전 용어 |
| `forbid_claims` | 틀린 주장 문구(예: "PBP에 결합") |
| 단계 `key` | 타이핑이 있는 단계의 핵심 연결 이름 |
| 단계 `contrast` | 다른 기전과 비교하는 단계(forbid 예외) |
| 단계 `alternate` | 같은 무대에서 정상 ↔ 약물을 번갈아 보임 |
| 단계 `live` | 무대에서 센 값을 숫자로 보임 `[{key, of?, label}]` |
| 단계 `supplementary` | 강의자료에 없는 보충 설명(화면에 "보충 설명(강의 외)") |
| 무대 `dir` | 카메라 방향(자라는 구역을 위에서 보기 등) |

## 4. 단계 순서 원칙

정상 구조 → 정상 기능(움직임) → 표적 강조 → 약물 투여 → 표적 변화(직접) → 결과 변화(직접) → 정상↔약물 비교 → 2차 결과 → 정리. 다른 기전과의 비교는 끝 쪽에 한 단계로.

## 5. 질문

- 타이핑: 핵심 연결에서만, FLOW당 4개까지. 용어·방향(증가/감소).
- 예측(추론 방식): 선택지만. 정상 상태를 먼저 보이고, 고른 뒤 같은 장면을 약물 조건으로 다시 보인다.
- 한 문제에 타이핑과 선택지를 함께 보이지 않는다. 간호(알레르기·투여·교육) 문제는 FLOW에 두지 않는다 → QUIZ "간호 판단" 묶음.

## 6. 무대 키트

| 키트 | 모드·단계 |
|---|---|
| wall(`mode: lactam`) | 0 외피 · 1 펩티도글리칸 · 2 자라는 구역+PBP · 3 약물→PBP · 4 교차결합 빈자리(빨강) · 5 막 돌출 · 6 용해(개념) |
| wall(`mode: vanco`) | 0·1 같음 · 2 전구체가 올라옴 · 3 끝부분 이름 · 4 약물이 전구체에 붙음(PBP는 계속 주황) · 5 합성 차단 · 6 돌출·용해 |
| ribosome | 0 70S(30S·50S) · 1 mRNA · 2 tRNA 들어옴 · 3 사슬이 길어짐 · 4 약물 30S 결합 · 5 tRNA 튕겨 나감 · 6 합성 멈춤 |

## 7. 검사

`tools/content/pharm/make_mechanism_flows.py`가 `REG.validate()`를 통과해야 파일을 쓴다. 시험 `tests/test_mechanism.py` 8장이 일부러 섞은 문서 5종을 검사기가 잡는지 확인한다.
