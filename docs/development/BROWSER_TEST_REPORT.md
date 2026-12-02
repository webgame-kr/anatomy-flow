# 브라우저 시험 보고서 (STEP 08)

작성 2026-12-02. 개발 PC, 헤드리스 Edge(`tools/validation/cdp-shot.mjs`), 로컬 서버 `python -m http.server 8771`. 휴대전화 실기기 시험이 아니다. 결과 원본은 `tools/out/s08/`(로컬, Git 제외).

## 1. 완주 (tests/lesson-bot.js)

봇은 문제마다 오답을 한 번 넣은 뒤 정답을 넣어 끝까지 간다.

| 단원 | 단계 | 이동 | 오답 경로 확인 | 문제판 종류(선택·여러 개·순서·구조) | 콘솔 오류 | 결과 |
|---|---|---|---|---|---|---|
| rx.autonomic | 15/15 | 14 | 15 | 5·4·1·1 | 0 | PASS(같은 날 앞선 실행) |
| rx.pharmacokinetics | 16/16 | 14 | 16 | 9·1·2·0 | 0 | PASS |
| rx.cns | 15/15 | 14 | 15 | 10·2·1·0 | 0 | PASS |
| rx.cardiovascular | 16/16 | 15 | 16 | 10·1·0·0 | 0 | PASS |
| rx.respiratory_gi | 16/16 | 15 | 16 | 8·4·0·0 | 0 | PASS |
| rx.endocrine | 16/16 | 15 | 16 | 9·2·1·0 | 0 | PASS |
| rx.anticancer | 14/14 | 13 | 14 | 10·2·1·0 | 0 | PASS |
| mi.microbes | 16/16 | 15 | 16 | 6·2·1·1 | 0 | PASS |
| mi.host_defense | 15/15 | 14 | 15 | 9·2·1·0 | 0 | PASS |
| rx.antimicrobial | 15/15 | 12 | 15 | 7·2·1·1 | 0 | PASS |

결과는 `content/lessons/runs.json`에 등록했다(`content_factory.py register --results`).

## 2. 첫 화면 (가이드 모드, 눈으로 확인)

| 단원 | 1300×820 | 390×844 | 준비 시간(ms, 1300) |
|---|---|---|---|
| rx.pharmacokinetics | 확인 | — | 3,812 |
| rx.cns | 확인 | — | 2,638 |
| rx.cardiovascular | 확인 | — | 5,786 |
| rx.respiratory_gi | 확인 | — | 4,529 |
| rx.endocrine | 확인 | 확인 | 3,186 |
| rx.anticancer | 확인(아래 1) | — | 1,900 |
| mi.microbes | 확인 | 확인 | 3,667 |
| mi.host_defense | 확인 | 확인 | 2,159 |
| rx.antimicrobial | 확인(아래 2) | 확인 | 3,037 |

모든 화면에서 콘솔 오류 0. 기전 HUD 칸 이름, 질문 장면 단서 줄, 확대 모형 안내("장기 안의 실제 위치가 아님"), 개념 모델 출처 줄이 보였다.

발견한 문제(고치지 않음, 엔진 범위):
1. `rx.anticancer` 첫 문제는 핵 안의 염색질을 가리켜 카메라가 세포 안으로 들어간다. 세포소기관이 화면을 가득 채워 복잡하다.
2. `rx.antimicrobial` 첫 화면은 세균 모형이 커서 아래쪽이 질문판에 가린다(구조를 가리키는 이름표는 보인다).
3. 전신 장면(`rx.endocrine`)에서도 하단 출처 줄에 미세 모형 문구가 함께 나온다(기존 동작).

## 3. 하지 않은 것 (NOT TESTED)

- 사람이 직접 끝까지 푼 플레이(봇만).
- 암기·추론 모드 화면을 눈으로 본 것(정답 누출 자동 검사만, `REGRESSION_TEST_REPORT.md`).
- 휴대전화 실기기, 다른 브라우저(Chrome·Safari·Firefox).
- 어두운/밝은 테마 전환 화면.
