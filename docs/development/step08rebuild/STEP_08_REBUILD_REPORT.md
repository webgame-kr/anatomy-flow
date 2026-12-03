# STEP 08 REBUILD — 기전 우선 약리·미생물 (R1 · R2 · R3)

상태: **R3에서 멈춤, 사용자 검토 대기.** 커밋·푸시·배포하지 않았다. 승인 전에는 다른 단원을 대량으로 다시 만들지 않는다.
날짜: 2026-12-03. 이 프롬프트가 STEP 08·08-R의 콘텐츠 규칙보다 앞선다.

## 한 줄 요약

항균제 퀴즈의 β-lactam 사슬에 **다른 기전(vancomycin)·내성·간호(알레르기)·복용 교육**이 섞여 있었다. 이를 나누고, β-lactam · vancomycin · tetracycline을 **한 FLOW에 한 기전만** 담은 3D 기전 탐험으로 새로 만들었다. 섞임은 생성기 안의 **기전 혼합 검사기**가 막는다.

## R1 감사

| 항목 | 결과 | 파일 |
|---|---|---|
| 강의자료 목록 | 12개 PDF, 582쪽(약리 10 · 미생물 2). 공개 번들에 넣지 않음 | `TEXTBOOK_COVERAGE_MATRIX.csv` |
| 이번에 실제로 읽은 쪽 | R.P13 p4·6·16·17·20·22·23·33·36·41·43·46 / R.MI p10–13 / R.M p34–39 | 같은 파일 |
| 문제 분류(QUIZ ↔ FLOW) | 약리 QUIZ 9단원 문제 + FLOW 6개 = 138행 | `MECHANISM_SEPARATION_AUDIT.csv` |
| 기전 혼합(INVALID_MECHANISM_BINDING) | 자동 탐지 25건 → 사람이 읽고 **15건 고침**(항균제 4, 승인 뒤 다른 6단원 11). 10건은 '환자'라는 말만 들어간 기전 질문이라 남김(KEPT_MECHANISM). 남은 후보 0 | 같은 파일, `FLOW_QUIZ_SEPARATION_REPORT.md` |
| 모형 | 세균 계열 대표 모형 2개(그람양성 알균·그람음성 막대균, 개념), 기전 무대 키트 5개(gpcr·transporter·wall·organs·ribosome) | `MICROORGANISM_REGISTRY.json`, `REMAINING_MODEL_GAPS.md` |
| 이전 기록 정정 | 08-R β-락탐 FLOW가 PBP·교차결합·용해를 "강의자료 미확인"이라 적었지만, R.P13 p16·p17에 있었다. 미확인 표시를 지우고 근거를 고쳤다 | `SOURCE_CONFLICT_REPORT.md` |

항균제 퀴즈에서 고친 4건:

| 원래 묶음 | 문제 | 옮긴 곳 |
|---|---|---|
| β-lactam | β-락탐분해효소(내성) | 내성 |
| β-lactam | vancomycin과의 차이 | vancomycin(별도 묶음) |
| β-lactam | 페니실린 알레르기 환자 간호 | 간호 판단(기전과 별개) |
| 단백질 합성 억제제 | 테트라사이클린 복용 교육 | 간호 판단(기전과 별개) |

문제·정답·ID는 그대로다(순서만 바뀜). 기록 저장소는 건드리지 않았다.

## R2 공통 시스템

- **계층 탐색:** 과목 → 단원 → 분류 → 기전 모듈 → FLOW. `content/mechanisms/hierarchy.json` → `mechanisms.html`(약리학/미생물학 탭, 단원 펼치기, 모듈 상태 배지, FLOW 4방식 링크와 QUIZ 링크를 나눠 표시).
- **약물 기전 프로필:** 필수 칸 17개(drug_id … validation_status) 10개 약물. 표적 8개. `tools/content/pharm/mechanism_registry.py`.
- **기전 혼합 검사기** `REG.validate()` — 생성기가 실패하면 파일을 쓰지 않는다:
  1. FLOW의 약물은 프로필의 기전·주 표적이 이 FLOW와 같아야 한다.
  2. FLOW에 간호·부작용 용어(알레르기·과민반응·부작용·용량·복용 등)를 넣지 않는다.
  3. 다른 기전의 표적 용어(예: tetracycline에 PBP, β-lactam에 30S)와 잘못된 주장(예: "vancomycin이 PBP에 결합")은 비교 단계(`contrast`)에서만 허용한다.
  4. 타이핑은 핵심 연결(`key`)에서만, FLOW당 4개까지. 같은 문제에 타이핑과 선택지를 함께 두지 않는다.
  5. 강의자료에 없는 내용(D-Ala-D-Ala 등)은 `supplementary` 표시가 있어야 한다.
  6. 세포벽 무대 모드가 기전과 맞아야 한다(vancomycin = vanco 모드).
  - 이 검사기는 기존 FLOW에서 "유해효과" 문장 2개(β 차단제·아트로핀)를 잡았다. 기전 설명만 남기고 지웠다.
- **같은 데이터, 세 방식:** 관찰(질문 없이 재생) · 가이드(핵심 연결에서만 타이핑) · 추론(다음 변화를 고르고, 정상 상태를 먼저 보인 뒤 약물 결과와 비교). 실험 방식도 유지.
- **정상 ↔ 약물:** 같은 무대·같은 카메라에서 조건만 바꾼다. 비교 단계(`alternate`)는 3.2초마다 정상/약물을 번갈아 보인다. 무대에서 센 값(새 교차결합 수, 펩타이드 길이)을 숫자로 보인다(판정에는 쓰지 않음).
- **선택지와 입력창을 함께 보이지 않음:** FLOW는 방식으로 나뉜다(가이드 = 입력창만, 추론 = 버튼만). Play QUIZ는 객관식·여러 개·순서 문제에서 입력창·제출·지우기 버튼을 숨긴다(구조 찾기는 3D 클릭 + 이름 입력이 둘 다 답이라 유지). `js/play/question-panel.js`.
- **장면 준비 확인(Readiness Gate):** 기존 그대로. 세 FLOW의 31단계 모두 통과(아래 시험).
- **최소 UI:** 패널은 기본 접힘, 하나만 연다(기존).

## R3 완성 FLOW 3개

| FLOW | 단계 | 타이핑(핵심 연결) | 예측 | 근거 |
|---|---|---|---|---|
| β-lactam(페니실린 G) | 11: 세균 → 세포벽 → 펩티도글리칸 → 정상 교차결합 → PBP → 약물 → PBP 묶임 → 교차결합 감소 → 정상↔약물 비교 → 자라는 세균만 약화·터질 수 있음 → 정리 | 펩티도글리칸 · 교차결합 · PBP · 방향(감소) | 2 | R.MI p10·11, R.P13 p4·16·17·20 |
| vancomycin | 9: 벽 → 전구체가 올라옴 → 끝부분(보충) → 약물이 전구체에 붙음 → 합성 차단(PBP는 주황, 묶이지 않음) → β-lactam과 비교 → 용해 → 그람양성만(보충 이유) → 정리 | 전구체 · 방향 | 2 | R.P13 p33·16, R.MI p10·11 |
| tetracycline | 11: 세균 → 70S(30S+50S) → mRNA → tRNA → 사슬이 길어짐 → 약물(에너지 의존 운반 후 30S 결합) → tRNA가 붙지 못함 → 합성 감소 → 정균 → 아미노글리코사이드·마크로라이드와 비교(글) → 정리 | 30S · tRNA · 방향 | 3 | R.MI p12, R.P13 p36·41·46 |

- 페니실린 알레르기는 FLOW에 없다. (A) 세포벽 FLOW, (B) 과민반응 FLOW(계획, 근거 R.M p34–36 · R.P13 p22 확인, `IMMUNOLOGY_MECHANISM_REGISTRY.json`), (C) QUIZ의 "간호 판단" 묶음으로 나눴다.
- 그람음성 바깥막 통과(아목시실린 비교)는 β-lactam FLOW에서 뺐다. 다음에 갈래로 만든다.

## 시험(실제로 실행한 것만)

`REPRESENTATIVE_FLOW_TEST_REPORT.md`, `BROWSER_TEST_REPORT.md`, `REGRESSION_TEST_REPORT.md`에 자세히 적었다.

- Python: test_mechanism 505 · test_lesson 64 · test_physiology_lesson 62 · test_question_types 34 · test_content_factory 67, 모두 통과.
- 앱 브라우저 창(헤드리스 Edge 아님): 세 FLOW 31단계 장면 준비 31/31, 가이드·추론 입력 분리, Play 객관식에서 입력창 숨김, 항균제 QUIZ 완주 13/13 · 콘솔 오류 0 · 정답 누출 0(26문항).
- 간호 판단 분리 뒤: 약리 QUIZ 6단원(자율·항고혈압·중추·심혈관·호흡기·위장관·내분비) 완주 88/88단계, 콘솔 오류 0, 정답 누출 0(176문항). 모두 PLAYABLE.

## 실행 경로(로컬 `flow-engine` 미리보기, 포트 8771)

- 계층 목록: `http://localhost:8771/mechanisms.html`
- β-lactam: `flow.html?m=beta_lactam` (`&mode=guided` · `&mode=reason` · `&mode=lab`)
- vancomycin: `flow.html?m=vancomycin` · tetracycline: `flow.html?m=tetracycline`
- 항균제 QUIZ: `play.html?lesson=rx.antimicrobial&mode=guide&autostart=1`

## NOT TESTED

- 휴대전화 폭(390px)·밝은 테마의 FLOW 화면, 다른 단원 전체 회귀(lesson-bot 전체·ux-scenarios run·cdp-journey). 헤드리스 Edge는 PC 부담 때문에 돌리지 않았다.
- 사용자 플레이 평가, 전문가 검토.

## 승인이 필요한 다음 단계

1. (끝남, 2026-12-03 승인) 다른 약리 단원의 간호 판단 11건 분리.
2. 과민반응 FLOW(IgE → 비만세포 → 매개물질), 아미노글리코사이드·마크로라이드 FLOW, 그람음성 갈래.
3. 커밋·푸시.
