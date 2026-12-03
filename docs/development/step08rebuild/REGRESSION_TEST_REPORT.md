# 회귀 시험 (STEP 08 REBUILD, 2026-12-03)

| 시험 | 결과 |
|---|---|
| `python tests/test_mechanism.py` | 505 통과 / 0 실패 |
| `python tests/test_lesson.py` | 64 / 0 |
| `python tests/test_physiology_lesson.py` | 62 / 0 |
| `python tests/test_question_types.py` | 34 / 0 |
| `python tests/test_content_factory.py` | 67 / 0 |
| `make_flow_lessons.py` → `make_cinema.py` → `make_hud.py` | 콘텐츠 29 · 문제 339, HUD 34/34 |
| `content_factory.py register` | 약리 9 · 미생물 2 단원 PLAYABLE 유지, `index.json` 변화는 문제 종류 순서뿐 |
| `tools/anatomy/atlas_coverage.py` | 비공개 항목 0(bad_dir 0, 파일명 언급 0). 날짜만 바뀐 3개 파일은 되돌림 |
| 간호 판단 분리 뒤 Python 5묶음 다시 실행 | 505 · 64 · 62 · 34 · 67, 모두 통과 |
| 항균제 FLOW 4개 추가 뒤 | test_mechanism 873 · test_lesson 64 · test_physiology_lesson 62 · test_question_types 34 · test_content_factory 67, 모두 통과 |
| 약리 나머지 FLOW 5개 추가 뒤 | test_mechanism 1277 · test_lesson 64 · test_physiology_lesson 62 · test_question_types 34 · test_content_factory 67, 모두 통과 |
| 앱 브라우저 창 | `BROWSER_TEST_REPORT.md` |

## 바뀐 공용 코드와 영향

- `js/play/question-panel.js`: 객관식·여러 개·순서 문제에서 입력창·제출·지우기를 숨기고, 다른 문제·지우기 때 다시 보인다. 구조 찾기(pick)와 타이핑 문제는 그대로. 모든 Play 단원에 영향 → 약리 7단원(항균제 + 간호 분리 6단원) 완주로 확인했다. 약동학·항암·미생물·기타 단원은 다시 돌리지 않았다.
- `js/mechanism/molecular-stage.js`: wall 키트의 단계 번호가 바뀌었다(결손 4 · 돌출 5 · 용해 6). wall 키트를 쓰는 FLOW는 β-lactam·vancomycin뿐이라 둘 다 다시 확인했다.

- `js/mechanism/molecular-stage.js`(FLOW 4개 추가): ribosome 키트에 `mode: tetra|amino|macro`를 넣었다(기본 tetra라 tetracycline은 그대로). 새 키트 folate·dna는 새 FLOW만 쓴다. tetracycline FLOW는 이번에 다시 걷지 않았다.
- 새 키트 pump·axon·beta·nucleotide는 새 FLOW만 쓴다. `flow-main.js`는 실시간 값 분모 한 줄만 바뀌었다(기존 FLOW는 문자열 분모라 그대로).

## NOT TESTED

- 전체 lesson-bot(나머지 27개 단원), ux-scenarios run(37), cdp-journey(43×2): 헤드리스 Edge가 PC를 멈추게 해서 돌리지 않았다. 커밋 전 PC를 쓰지 않을 때 승인 후 실행 권장.
- 휴대전화 폭·밝은 테마.
