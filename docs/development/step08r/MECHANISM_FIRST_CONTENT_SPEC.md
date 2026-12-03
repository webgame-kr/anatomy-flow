# 기전 우선(Mechanism-first) 콘텐츠 규격 — STEP 08-R

약리 학습의 중심을 "문제 → 정답"에서 "기전을 보고 → 조작하고 → 예측한다"로 옮긴다. 기존 문제(QUIZ)는 그대로 두고, 같은 주제를 기전 탐험(FLOW)으로 따로 연다.

## 1. 세 가지 학습 모드

| 모드 | 화면 | 하는 일 |
|---|---|---|
| FLOW | `flow.html?m=<id>` | 기전 Timeline 재생·조작. 핵심 경로 |
| LAB | `flow.html?m=<id>&mode=lab` | 약물 선택·적용·제거, 단계 선택, 약물 비교 패널 |
| QUIZ | `play.html?lesson=<lesson_id>` | 기존 문제 은행(바꾸지 않음) |

FLOW 안의 세 가지 방식은 **같은 Timeline**을 쓴다.
- 관찰(observe): 질문 없이 처음부터 끝까지 재생한다(단계마다 약 7초, 일시정지 가능).
- 가이드(guided): `checkpoint`가 있는 단계에서만 타이핑한다. 맞히면 다음으로 간다. 두 번 틀리면 힌트가 나온다.
- 추론(reason): `reason`이 있는 단계에서 먼저 정상 상태를 보여 주고 결과를 예측하게 한다. 예측한 뒤 같은 단계를 약물 조건으로 다시 보여 주고 결과와 비교한다.

## 2. 파일

- 콘텐츠: `content/mechanisms/<mechanism_id>.json`, 목록 `content/mechanisms/index.json`
- 생성기: `python tools/content/pharm/make_mechanism_flows.py` (직접 고치지 않는다. 생성기를 고친다)
- 계산: `py/mechanism.py` (수업 범위 문법). 기존 생리 엔진(`physiology_commands.run_ops`)만 쓴다
- 화면: `flow.html`, `js/mechanism/flow-main.js`, `js/mechanism/molecular-stage.js`, `css/flow.css`
- 비교 목록: `mechanisms.html`
- 시험: `python tests/test_mechanism.py`

## 3. 콘텐츠 형식

```
{
  mechanism_id, title, subtitle, quiz_lessons: [기존 lesson id],
  scene: {url, animations} | null,          # 전신 장면(없으면 기전 무대만)
  cinema: {kind: 'body', ...} | null,       # Camera Director 설정(body-shots)
  physiology: {model, scenario, visual_bindings} | null,
  vars: [변수 id],                          # 비교·변수 패널
  drugs: [{id, name, class, ops, block, stage_params?, note, evidence}],
  steps: [{
    id, title, scale: BODY|ORGAN|TISSUE|CELL|MEMBRANE|RECEPTOR|MOLECULE,
    view: {intro} | {shot: {ids, with, preset, place, pad, dir, detail, detail_focus, note}} | {stage: {kit, phase, focus, params}} | {model: glb},
    default?: 'drug', apply?: true, branch?: true, effect?: direct|secondary,
    ops?: {normal: [...], drug: [...]},       # 생리 엔진 연산(signal_emit·causal_apply)
    normal: {text}, drug: {text}, vars?, facts?, focus_choices?,
    checkpoint?: {prompt, answers, hint},     # 가이드
    reason?: {prompt, choices, var?|answer, why},   # 추론(var면 정답은 엔진이 계산)
    evidence?: ['R.P7 p16'], unverified?: '강의자료 미확인 …',
    expect: {약물: {normal: {...}, drug: {...}}}     # 생성기가 엔진으로 채움
  }],
  limitations: [...]
}
```

## 4. 상태 계산 규칙

- 약물 조건은 "약물이 몸에 있는 상태"다. 약물의 기본 연산(`drugs[].ops`)은 0단계의 drug 쪽에 들어간다.
- 단계 k의 상태 = 기준 상태로 되돌림 → 0..k단계의 같은 조건 연산을 차례로 적용(`mechanism.at`). 앞뒤로 오가도 상태가 어긋나지 않는다.
- 갈래(branch) 단계의 연산은 그 단계부터 쌓인다(예: 콩팥 β1 → 레닌).
- 화면 명령 = 최종 상태의 시각 바인딩 전체 + 그 단계의 신호(signal_emit)만.
- 생리 모델이 낸 "방향 혼합(MIXED)·알 수 없음"은 고치지 않고 그대로 보인다.

## 5. 기전 무대 키트(`molecular-stage.js`)

모두 PROCEDURAL_CONCEPTUAL이며 실제 분자 구조가 아니다. `phase`가 커질수록 원소가 차례로 나타나고, `drug`·`block`이 움직임을 바꾼다.

| kit | 원소(phase) | 약물이 바꾸는 것 |
|---|---|---|
| gpcr | 막0 · 수용체1 · 리간드2 · G단백질3 · AC·cAMP4 · PKA5 · Ca²⁺ 통로6 · 수축 단위7 | 리간드가 결합 못 함 · Gs 이동·cAMP 생성·PKA·Ca²⁺ 유입·수축 크기(Gs) / 억제 해제(Gi) |
| transporter | 내강·세포·혈액0 · NKCC2 1 · 이온2 · Na⁺/K⁺-ATPase 3 · 물5 | 이온 묶음이 세포로 못 들어가고 내강 아래로 흐름, 물 증가 |
| wall | 막·(바깥막)0 · 펩티도글리칸1 · PBP·새 구역2 · 약물3 · 결손4 · 용해5 | PBP 결합 → 새 교차결합 없음 → 막 돌출 → 터짐(개념). 그람음성은 포린 통과 비율(`reach`) |
| organs | 장기 패널 6개 | 심박 ↑, 동공 확대, 분비 ↓, 기관지 이완, 장 운동 ↓, 배뇨근 긴장 ↓ |

## 6. 장면 준비 확인(Scene Readiness Gate)

- 장면 사이에는 `engine.veil`(직전 그림 유지)을 쓴다. 검은 화면을 띄우지 않는다.
- 전신 장면: Camera Director가 성공하고 보이는 모형이 있어야 준비 완료.
- 기전 무대: 키트가 만들어지고 초점 상자가 비어 있지 않아야 막을 걷는다.
- 실패하면 `engine.status.warn(step, 'SCENE_NOT_READY', 이유)`로 남긴다(개발자 기록, 화면에는 내보내지 않음).

## 7. 화면 구성

- 위: 약물·단계·진행·규모(전신 → 분자)·방식 선택
- 가운데: 3D
- 아래: 이전·재생/일시정지·다음·다시 보기, 정상/약물 적용, 약물 선택, 정상 재생·약물 재생, 패널
- 패널(한 번에 하나): 흐름 목록, 정상·약물 비교(+약물 비교), 상태 변수, 근거와 한계
- 개발자 기록은 화면에 보이지 않는다(`window.__flow`로만 읽기)

## 8. 공개 범위

- 근거는 자료 별칭 + 쪽만. 강의 원문·부작용 목록·상품명·용량은 넣지 않는다(시험이 확인).
- 받은 강의자료에 없는 단계는 `unverified`로 표시하고 화면에 "강의자료 미확인" 배지를 단다.
- 미생물: 배양·실험 절차·병원성·내성 유도를 다루지 않는다.
