# 회귀 시험 보고서 (STEP 08)

작성 2026-12-02. 개발 PC, 헤드리스 Edge, 로컬 서버 8771. 결과 원본은 `tools/out/reg/`(로컬, Git 제외).

## 범위를 줄인 까닭

STEP 08은 엔진(HTML·CSS·JS·Python) 코드를 바꾸지 않았다. 다시 만든 공용 파일은 `content/lessons/index.json`, `content/cinema/lessons.json`, `content/hud/lessons.json`, `content/assets/manifest.json`, 미세 모형 목록이다. 기존 항목은 그대로이고 새 항목만 더해졌다(`git diff`: 세 파일 모두 추가만, `cv.blood_circulation` 연출은 바이트 단위로 같음).

전체 회귀(ux 91·누출 전 단원·app·대표 콘텐츠·여정)는 개발 PC의 CPU를 1시간 넘게 거의 다 써서 사용자 요청으로 줄였다. 변경과 직접 닿는 것만 돌렸다.

## 결과

| 시험 | 범위 | 결과 |
|---|---|---|
| Python | test_content_factory 67, test_question_types 34, test_lesson 63, test_micro_library 67, test_anatomy_registry 27 | PASS(258/258) |
| ux-scenarios A | 홈 → 과목 목록 → 상세 → 학습 시작(과목 목록 수는 `index.json`에서 셈) | PASS(10항목, 실패 0) |
| ux-scenarios leaks({steps:40}) | 약리·미생물 10단원 × 암기·추론 | PASS(20회, 308문제 화면, 누출 0) |
| flagship-scenarios | `cv.blood_circulation` 전 시나리오 | PASS(실패 0, GPU 옵션) |
| ux-scenarios 전체(91) | 오늘 앞선 실행(새 단원 추가 뒤) | 90/91. 실패 1은 과목 목록 수를 18로 고정한 시험 → 시험을 고쳐 위 A에서 통과 |
| 누출 — 기존 단원 | 약리·미생물 외 단원 | NOT TESTED(이번 변경과 무관한 단원) |
| app-scenarios(37) | 기록·오답·이어하기 | NOT TESTED |
| cdp-journey(43×2) | 질문 단서·장면 복구 | NOT TESTED |

## 시험 환경에서 생긴 문제

- 대표 콘텐츠 시험을 GPU 옵션 없이(소프트웨어 렌더링) 돌리면 단계 대기 30초를 넘겨 예외가 난다. 우선순위를 낮췄을 때와 보통일 때 모두 같았다. 같은 흐름을 브라우저 창(GPU)에서 돌리면 24단계를 단계당 0.04–4초로 끝냈고, 헤드리스도 `NF_GPU=1`이면 실패 0이었다. 대표 콘텐츠 시험은 `NF_GPU=1`로 돌린다.
- 시험용 Edge를 유휴(Idle) 우선순위로 내리자 누출 검사 도중 Edge 연결이 끊겼다. 낮은(BelowNormal) 우선순위에서는 끊기지 않았다.
- 전체 회귀를 중간에 멈출 때 바깥 셸만 끄면 안쪽 시험(node·Edge)이 남아 계속 돈다. 멈출 때는 `cdp-*` node와 `nf-cdp-*` Edge를 함께 끈다.

## 커밋 전에 할 것

- PC를 쓰지 않을 때 전체 회귀(`tools/out/reg/run.sh`, 약 1시간)를 한 번 돌려 NOT TESTED 칸을 채운다.
