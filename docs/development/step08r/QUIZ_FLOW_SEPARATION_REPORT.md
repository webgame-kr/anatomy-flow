# QUIZ와 FLOW 분리 — STEP 08-R

## 결정

- 기존 약리·미생물 문제 은행 11개 단원은 **그대로 QUIZ 모드로 보존**한다. 콘텐츠·정답·기록 저장소를 고치지 않았다.
- 새 기전 탐험은 별도 콘텐츠(`content/mechanisms/`)와 별도 화면(`flow.html`)으로 만든다. 학습 기록 저장소(`nurseflow.records.v2`)에 쓰지 않는다.
- 두 화면은 링크로만 잇는다.
  - 홈의 단원 상세(약리 단원)에 "기전 탐험(FLOW)" 링크를 더했다(`js/app/app.js`, `quiz_lessons` 기준). 홈 디자인은 그대로다.
  - 비교 목록 `mechanisms.html`: 기전마다 왼쪽 기존 QUIZ, 오른쪽 FLOW 네 방식.

## 연결표

| FLOW | 기존 QUIZ 단원 |
|---|---|
| beta_blocker | rx.autonomic, rx.antihypertensive |
| atropine | rx.autonomic |
| loop_diuretic | rx.antihypertensive, rx.cardiovascular |
| beta_lactam | rx.antimicrobial, mi.microbes |

## 감사 결과 요약(`PHARMACOLOGY_MECHANISM_AUDIT.csv`)

- 기존 11개 단원: 모두 질문 → 정답 → 구조 강조 형태. 약물 적용·제거, 정상·약물 비교, 다중 규모 이동이 없다.
  - STATIC_VISUAL 10(일부 ANIMATED 2), QUIZ_ONLY 성격 1(rx.anticancer, 선택형 9/14).
  - rx.antihypertensive만 생리 연산이 있으나 `visual_bindings: false`라 화면에 반영되지 않는다.
- 새 FLOW 4개: MULTISCALE_INTERACTIVE 3, INTERACTIVE_MECHANISM 1(β-락탐: 사람 전신 장면 없음).

## 아직 하지 않은 것

- 나머지 단원(약동학·중추신경·호흡기/위장관·항암·내분비)의 FLOW는 R4이며 사용자 승인 전에는 만들지 않는다.
- FLOW 학습 기록(어떤 단계를 봤는지·예측 정답률)은 저장하지 않는다. 필요하면 별도 키로 설계한다.
