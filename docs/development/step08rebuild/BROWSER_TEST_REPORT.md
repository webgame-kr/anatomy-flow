# 브라우저 시험 (STEP 08 REBUILD, 2026-12-03)

도구: Claude 앱의 브라우저 창(미리보기 `flow-engine`, 포트 8771). 헤드리스 Edge는 PC 부담 때문에 쓰지 않았다.

| 화면 | 확인 | 결과 |
|---|---|---|
| `mechanisms.html` | 약리학/미생물학 탭, 단원 9개, 항균제 모듈 7개(FLOW 3), 자율 2, 이뇨 1, QUIZ 링크 분리 | 정상 |
| `flow.html?m=beta_lactam` | 11단계 장면 준비, 숫자, 가이드·추론 분리 | 11/11 |
| `flow.html?m=vancomycin` | 9단계 장면 준비, PBP 주황 유지 | 9/9 |
| `flow.html?m=tetracycline` | 11단계 장면 준비, tRNA 튕김·사슬 멈춤 | 11/11 |
| `play.html?lesson=rx.antimicrobial` 첫 문제(여러 개 고르기) | 입력창·제출·지우기 숨김, 선택 버튼 4개, 힌트 유지, HUD에 새 묶음(… vancomycin … 간호 판단) | 정상 |
| 같은 단원 `tests/lesson-bot.js` 완주 | 13/13 단계, 오답 경로 13 확인, 기록 저장, 실패 0 | 통과 |
| 콘솔 오류(완주 뒤) | 0 | 통과 |
| 정답 누출 `ux-scenarios.js leaks({steps:20, ids:['rx.antimicrobial']})` | 암기·추론 2방식 26문항, 누출 0, 실패 0 | 통과 |
| 간호 판단 분리 뒤 6단원 lesson-bot(자율 17 · 항고혈압 16 · 중추 12 · 심혈관 16 · 호흡기·위장관 13 · 내분비 14) | 88/88, 실패 0, 콘솔 오류 0 | 통과 |
| 같은 6단원 누출 검사(암기·추론) | 176문항, 누출 0, 실패 0 | 통과 |

완주 결과를 `content_factory.py register`로 등록: rx.antimicrobial과 간호 분리 6단원 모두 PLAYABLE.

## 참고

- 브라우저가 예전 `question-panel.js`를 캐시에서 읽어 처음에는 입력창이 보였다. 파일을 다시 받게 한 뒤 확인했다. 공개 사이트에서도 사용자가 새로 고침해야 바뀔 수 있다.

## NOT TESTED

- 390px 휴대전화 폭, 밝은 테마(FLOW 화면).
- 다른 FLOW(β 차단제·아트로핀·루프 이뇨제)는 문장 2개만 바뀌어 다시 걷지 않았다.
