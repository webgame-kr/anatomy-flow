# STEP 07-B 보고서 — 통합 디자인 · 사용성 · 평가 설정

작성 2026-12-01. 개발 PC(내장 GPU) 브라우저에서 실제로 실행한 것만 PASS로 적는다. 커밋·푸시·구매·외부 내려받기는 하지 않았다.

## 이전 단계 확인 (B0)

| 항목 | 결과 |
|---|---|
| 혈압 조절 콘텐츠의 실제 전신 모형 | PASS — `body-scenarios` 47/47, 개념 장기 0 |
| 실제 간·심장·폐·콩팥·부신 | PASS — 같은 시험과 영상 |
| 관련 없는 장기 반투명 · 실제 위치로 카메라 | PASS |
| 한글 용어 통합 | PASS(자료 범위) — 입력 17,952행, 새 확인 463, 미확정 후보는 비공개. 기존 확정 841개 바뀐 것 0 |
| UIBowl MCP | BLOCKED(로그인 필요). 공개 화면 35개 조사를 다시 썼고 새 조사는 하지 않음 |
| 시안 A·B·C 실행 | PASS — `prototypes/index.html` |
| 사용자 선택 | A·B·C 조합(2026-12-01). 그 결정을 이어 D(Unified Scientific Immersion)로 다듬어 운영 화면에 적용 |

19개 콘텐츠는 전신에서 시작해 확대 개념 모형으로 들어간다. 실제 전신 모형으로 끝까지 가는 것은 5개다. 화면에 그 차이를 적었다.

## 바꾼 것

- **브랜드:** 흐름이 이어지는 N 모양 표식, 앱 아이콘·파비콘·매니페스트(`BRAND_IDENTITY_GUIDE.md`)
- **색·간격:** 세 화면을 한 바탕·한 강조색으로(`UNIFIED_DESIGN_SYSTEM.md`)
- **홈:** 첫 방문은 시작점 세 가지, 다시 오면 이어하기. 큰 배너를 줄임
- **탐색:** 단원·장면 종류 거르기, 목록·그림 보기, 준비 중 칸, 조건과 스크롤 기억
- **전역 검색:** Atlas에서도 Ctrl+K. 화면 이동·즐겨찾기·구조·기전 구분
- **Atlas:** 정보 칸은 고를 때 열림, 칸 접기·너비 조절, 오른쪽 클릭(길게 누르기) 메뉴, 검색하면 확대 + 주변 투명, ← 이전 위치, 가까이에서 뿌옇던 고스트 정리
- **학습:** 위 HUD에 현재 위치, 서랍은 한 번에 하나, Esc, 끝내기 확인 창, 설정 중 초점을 빼앗지 않음, 카메라 설정 기억, 휴대전화 가로 배치, 키보드 자리 보정
- **정답 가리기:** 암기·추론에서 해설·제목·이름표·경로·상태 글자에 섞인 정답을 ○○로(`js/play/answer-mask.js`)
- **오류:** 모형을 못 받으면 한 번 더 받고 멈춤, WebGL 안내에 다음 행동, 바로 시작할 때 준비 안 된 장면을 보이지 않음
- **평가 설정:** `evaluate.html`, `?eval=1`, `evaluation/manifest.json`, `llms.txt`, `docs/evaluation/GPT_EVALUATION_GUIDE.md`, 올리기용 ZIP

## 이번에 찾은 결함과 처리

| 결함 | 처리 |
|---|---|
| 암기·추론에서 정답이 보임(해설·제목·이름표 등 100건, 48개 조합 192문제 검사) | 0건으로. 전부터 있던 결함이다 |
| 모형을 모두 못 받아도 학습이 시작됨 | 멈추고 알림 |
| WebGL 안내가 시작 창에 가림(학습), 글자가 안 보임(Atlas) | 고침 |
| 휴대전화 HUD에서 진행률과 단추가 겹침 | 고침 |
| 저장된 자리가 없는 이어하기 주소에서 멈춤 | 시작 창을 보임 |
| 실패한 모형 기록이 다음 장면까지 남음 | 장면을 열 때 지움 |

## 완료 기준

| 항목 | 상태 | 근거 |
|---|---|---|
| 기존 실제 해부학 모델 유지 | PASS | body 47, Atlas·시각 368 |
| 전신 기반 학습 · 주변 투명화 · 자동 확대 · 카메라 추적 | PASS | cinema 36, flagship 58, 영상 |
| 한글 용어 통합 | PARTIAL | 확인된 것만 공개. 전문가 검토 0 |
| 브랜드 · 공통 디자인 시스템 · App Shell · 홈 · 콘텐츠 탐색 | PASS | `app-scenarios` 37, `ux-scenarios` A |
| Anatomy Atlas | PASS | `ux-scenarios` B, Atlas 시나리오 |
| FLOW · 타이핑 UX | PASS | `ux-scenarios` C·D, 완주 24 |
| 실제 한글 입력기 | NOT TESTED | 조합 흉내만 PASS |
| 학습 결과 · 오답 복습 · 통합 설정 | PASS | `ux-scenarios` E·G |
| 모바일 | PARTIAL | 크기만 바꾼 시험 PASS, 실제 기기 NOT TESTED |
| 접근성 | PARTIAL | 대비·키보드·초점·이름 PASS, 화면 읽기 프로그램 NOT TESTED |
| 성능 | PARTIAL | 개발 PC 16.7 ms, 휴대전화 NOT TESTED |
| 기존 기능 회귀 | PASS | `UI_REGRESSION_TEST_REPORT.md` |
| 사용자 검토 | 기다림 | 실제 플레이 의견 |

실행: `python -m http.server 8771` → `index.html`(D), `prototypes/index.html`(A·B·C·D 비교), `evaluate.html`(평가).
