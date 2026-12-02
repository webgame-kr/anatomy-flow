# 게임 동기화 보고서 (STEP 08)

생성: `tools/content/pharm/make_step08_reports.py` · 2026-12-02

단원마다 연출(`content/cinema/lessons.json`), 기전 HUD(`content/hud/lessons.json`), 질문 장면(asks), 봇 완주, 정답 누출을 맞춰 본다. 엔진 코드는 바꾸지 않았다.

| 단원 | 문제 | 연출 모형 | 질문 장면 | HUD 칸 | HUD가 덮은 문제 | 완주 | 누출 |
|---|---|---|---|---|---|---|---|
| rx.autonomic | 15 | 9 | 15 | 5 | 15/15 | PASS | 0 |
| rx.pharmacokinetics | 16 | 6 | 16 | 5 | 16/16 | PASS | 0 |
| rx.cns | 15 | 5 | 15 | 4 | 15/15 | PASS | 0 |
| rx.cardiovascular | 16 | 6 | 16 | 5 | 16/16 | PASS | 0 |
| rx.respiratory_gi | 16 | 6 | 16 | 6 | 16/16 | PASS | 0 |
| rx.endocrine | 16 | 5 | 16 | 5 | 16/16 | PASS | 0 |
| rx.anticancer | 14 | 6 | 14 | 5 | 14/14 | PASS | 0 |
| mi.microbes | 16 | 5 | 16 | 6 | 16/16 | PASS | 0 |
| mi.host_defense | 15 | 7 | 15 | 6 | 15/15 | PASS | 0 |
| rx.antimicrobial | 15 | 2 | 15 | 5 | 15/15 | PASS | 0 |

- HUD 칸 이름에 정답을 쓰지 않았다(`make_hud.py` 검사).
- 질문 장면 종류는 미생물 구조 단원만 `here`(지금 구조를 보고 묻는다), 나머지는 `mechanism`이다.
- 연출이 실패해도 학습은 진행한다(Camera Director 규칙). 완주 결과는 `content/lessons/runs.json`.
