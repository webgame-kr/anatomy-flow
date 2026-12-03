# STEP 08-R 보고서 — 기전 우선 약리 학습 재설계 (R1·R2·R3)

상태: R3에서 멈춤. 사용자 평가와 승인 전에는 R4(나머지 단원 확대)로 가지 않는다. 커밋·푸시하지 않았다.

## 무엇이 바뀌었나

기존 약리 단원은 "질문 → 정답 → 구조 강조"였다(감사표 `PHARMACOLOGY_MECHANISM_AUDIT.csv`). 이번에 같은 주제를 **기전 탐험(FLOW)** 으로 따로 열었다.
- 전신 → 장기 → (조직) → 세포 → 세포막 → 수용체·운반체 → 분자로 내려간다.
- 버튼 하나로 정상 ↔ 약물을 바꾸면 생리 상태 변수와 애니메이션(심장 박동 속도, 분자 무대의 결합·생성·흐름)이 실제로 바뀐다.

## R1 공통 시스템

- `py/mechanism.py`: 단계·조건별 상태를 기존 생리 엔진으로 다시 계산한다. 수업 문법만 쓴다.
- `flow.html` + `js/mechanism/flow-main.js`
  - Timeline 재생: 이전·다음·일시정지·다시 보기, 정상/약물 적용·제거, 약물 선택·비교, 정상 재생·약물 재생
  - 네 방식: 관찰·가이드·추론·실험
  - 패널은 한 번에 하나: 흐름·비교·변수·근거
  - 장면 준비 확인을 거친다
- `js/mechanism/molecular-stage.js`: 개념 무대 키트 4종. gpcr, transporter, wall, organs.
- 엔진 확장(일반 기능): `engine.tickers`, `director.load({config})`, `director.show(shot)`
- 명세는 `MECHANISM_FIRST_CONTENT_SPEC.md`, 동기화 설명은 `GAMEPLAY_SYNCHRONIZATION_REPORT.md`에 있다.

## R2 대표 콘텐츠

| 기전 | 단계 | 규모 | 약물 | 타이핑 | 예측 |
|---|---|---|---|---|---|
| β 차단제 | 15(레닌 갈래 포함) | 전신 → 분자 | 메토프롤롤, 프로프라놀롤 | 4 | 3 |
| 아트로핀 | 8(장기 6개 선택 비교) | 전신 → 분자 | 아트로핀 | 2 | 1 |
| 루프 이뇨제 | 9(직접·2차 효과 배지) | 전신 → 분자(혈액·내강 구분) | 푸로세미드 | 1 | 2 |
| β-락탐 | 9(그람음성 비교) | 세포 → 분자 | 페니실린 G, 아목시실린 | 2 | 1 |

생성기는 `tools/content/pharm/make_mechanism_flows.py`다. 추론 정답은 엔진으로 계산한다. 근거와 미확인 항목은 `DRUG_INTERACTION_VALIDATION.md`에 정리했다.

## R3 시험

결과는 `REPRESENTATIVE_FLOW_TEST_REPORT.md`에 있다. Python은 모두 통과했고, 앱 브라우저에서 단계별 화면을 확인했다. 브라우저 회귀는 실행하지 않았다(NOT TESTED).

## 실행 경로(로컬 서버 `python -m http.server 8771`)

- 비교 목록: `http://localhost:8771/mechanisms.html`
- β 차단제 관찰: `flow.html?m=beta_blocker` / 가이드 `&mode=guided` / 추론 `&mode=reason` / 실험 `&mode=lab`
- 아트로핀: `flow.html?m=atropine` · 루프 이뇨제: `flow.html?m=loop_diuretic` · β-락탐: `flow.html?m=beta_lactam`
- 기존 퀴즈 예: `play.html?lesson=rx.autonomic&mode=guide&autostart=1`

## 남은 모형·기전 목록

| 항목 | 지금 | 필요한 것 |
|---|---|---|
| β1·M2 수용체, Gs/Gi, AC, PKA, Ca²⁺ 통로 | 절차 생성 개념 모형 | 실험 구조(PDB) 기반 모형. 받기 전에 파일·출처·크기 승인 필요 |
| NKCC2, Na⁺/K⁺-ATPase | 개념 상자 | 운반체 모형(기존 `mol-na-k-atpase` 연결 검토) |
| PBP, 펩티도글리칸 | 개념 격자 | 분자 모형 |
| 눈·침샘·기관지·위장관·방광(아트로핀) | 개념 패널 | 전신 장면의 실제 장기 연결(눈 모형은 장면에 없음) |
| 심근세포 → 막 전환 | 세포 모형과 무대를 막(veil)으로 바꿈 | 같은 좌표에서 이어지는 확대 |
| 생리 모델 변수 | 기관지·칼륨·NKCC2 없음 | 변수·관계 추가(근거 필요) |
| 분자 단계 근거 | Gs·AC·cAMP·PKA, NKCC2·TAL, PBP는 **강의자료 미확인** | 교재·추가 자료 |
| FLOW 학습 기록 | 저장하지 않음 | 별도 저장 키 설계 |

## 지킨 것

- 공개 문서와 콘텐츠에는 자료 별칭과 쪽만 적었다. 원문, 부작용 목록, 상품명, 용량은 넣지 않았다(시험으로 확인).
- 교수님 강조는 0건이다. 전사본이 없기 때문이다.
- 배양, 실험 절차, 병원성, 내성 유도는 다루지 않았다.
- 기존 QUIZ 콘텐츠와 기록 저장소는 그대로 두었다.
