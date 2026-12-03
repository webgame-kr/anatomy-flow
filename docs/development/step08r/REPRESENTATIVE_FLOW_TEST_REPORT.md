# 대표 FLOW 시험 결과 — STEP 08-R (2026-12-03)

실제로 실행한 것만 PASS로 적는다. 실행하지 않은 것은 NOT TESTED다.

## 1. Python (CPU 부담 거의 없음)

| 시험 | 결과 |
|---|---|
| `python tests/test_mechanism.py` | PASS 287 / FAIL 0 |
| `python tests/test_lesson.py` | 64 통과 |
| `python tests/test_physiology_lesson.py` | 62 통과 |
| `python tests/test_question_types.py` | 34 통과 |
| `py/mechanism.py` 수업 문법 검사(class·try·del·yield·dict comp·lambda·enumerate·zip·sorted·타입 힌트) | 위반 0 |

## 2. 앱 브라우저(GPU, 1280×800 흉내, 단계마다 한 번 열어 봄)

창이 가려져 있으면 프레임이 초당 약 1회로 느려지므로 움직임 속도·FPS는 재지 않았다. 상태 값과 화면 모습만 확인했다.

| 기전 · 단계 | 확인한 것 | 결과 |
|---|---|---|
| β-락탐 5단계(약물 투여) | 무대 키트 wall, 약물 분자 → PBP, 교차결합 격자, 이름표 | PASS(이름표 위치 어긋남 발견 → 캔버스 표시 크기 기준으로 고친 뒤 다시 확인) |
| β 차단제 7단계(실험) | 기전 무대 gpcr, 비교 패널(정상 vs 메토프롤롤: 심박수·수축력·일회박출량·심박출량·평균동맥압 감소) | PASS. Gs가 막 아래에 가려짐 → 카메라 각도·막 투명도 조정(조정 뒤 **NOT TESTED**) |
| β 차단제 2단계(심장) | 정상: 박동 속도 1.0·심박수 기준 / 약물: 0.8·감소, 무대 → 전신 전환 | PASS |
| 아트로핀 7단계(장기 비교) | 장기 패널 6개, 비교 패널 심박수·심박출량·혈압 증가 | PASS |
| 루프 이뇨제 3단계(네프론) | 실제 네프론 상세 모형(`fu.nephron`) 표시 | PASS |
| 루프 이뇨제 5단계(NKCC2, 약물) | 이온이 세포로 못 들어가고 내강 아래로 흐름 | PASS. NKCC2가 잘 안 보임 → 초점·투명도 조정(조정 뒤 **NOT TESTED**) |
| `mechanisms.html` | 4개 기전, 기존 QUIZ 링크와 FLOW 네 방식 링크 | PASS |
| 홈 단원 상세 `#/lesson/rx.autonomic` | "기전 탐험(FLOW)" 링크 2개 | PASS |

## 3. 헤드리스 Edge(중단)

- 15개 작업을 돌리다 PC가 멈춰 사용자가 중단을 요청했다. 앞으로는 사용자 승인 후 1~2개로 줄여서만 돌린다.
- 남은 결과 2개: β-락탐 첫 화면 열림 / β 차단제는 Python 준비 실패로 시작하지 못함(오류 문구가 `[object Object]`). 같은 화면은 앱 브라우저에서 정상으로 열렸다. 부하 때문에 Python 준비가 시간 초과된 것으로 보이지만 확인하지 못했다. 오류 문구를 원인이 보이도록 고쳤다.

## 4. NOT TESTED

- 관찰 방식 자동 재생으로 처음부터 끝까지
- 가이드 방식 타이핑 전 과정(정답·오답·힌트)
- 추론 방식 예측 → 결과 비교 전 과정
- 정상 재생·약물 재생 버튼, 약물 바꾸기(프로프라놀롤, 아목시실린 그람음성 비교)
- 휴대전화 폭(390px), 어두운/밝은 테마
- 기존 Play 브라우저 회귀(lesson-bot 24, cinema-scenarios, ux-scenarios, cdp-journey)
- 성능 측정
