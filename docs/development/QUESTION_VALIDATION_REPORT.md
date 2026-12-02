# 문제 검증 보고서 (STEP 08)

생성: `tools/content/pharm/make_step08_reports.py` · 2026-12-02

대상: STEP 08에서 만든 약리·미생물 10개 단원. 형식 검사는 이 스크립트, 판정 경로는 브라우저 봇(`tests/lesson-bot.js`), 정답 누출은 `tests/ux-scenarios.js` leaks 결과를 옮겨 적었다.

| 단원 | 문제 | 종류 | 형식 문제 | 강의 대조(MATCH) | 봇 완주 | 정답 누출 |
|---|---|---|---|---|---|---|
| rx.autonomic | 15 | choice:cause 2 · choice:compare 1 · choice:find_error 2 · multi:choice 3 · multi:compare 1 · order:order 1 · pick:structure 1 · typing:direction 3 · typing:type_en 1 | 0 | 14/15 | PASS 15/15 | 0건 |
| rx.pharmacokinetics | 16 | choice:cause 4 · choice:choice 1 · choice:compare 2 · choice:direction 1 · choice:find_error 1 · multi:choice 1 · order:order 2 · typing:structure 2 · typing:type_en 2 | 0 | 16/16 | PASS 16/16 | 0건 |
| rx.cns | 15 | choice:cause 3 · choice:choice 3 · choice:compare 2 · choice:find_error 2 · multi:choice 2 · order:order 1 · typing:structure 1 · typing:type_en 1 | 0 | 15/15 | PASS 15/15 | 0건 |
| rx.cardiovascular | 16 | choice:cause 3 · choice:choice 2 · choice:compare 2 · choice:find_error 3 · multi:choice 1 · typing:direction 2 · typing:structure 1 · typing:type_en 2 | 0 | 16/16 | PASS 16/16 | 0건 |
| rx.respiratory_gi | 16 | choice:cause 1 · choice:choice 2 · choice:compare 3 · choice:find_error 2 · multi:choice 4 · typing 1 · typing:direction 1 · typing:structure 1 · typing:type_en 1 | 0 | 16/16 | PASS 16/16 | 0건 |
| rx.endocrine | 16 | choice:cause 4 · choice:choice 2 · choice:compare 1 · choice:find_error 2 · multi:choice 2 · order:order 1 · typing:direction 3 · typing:type_en 1 | 0 | 16/16 | PASS 16/16 | 0건 |
| rx.anticancer | 14 | choice:choice 7 · choice:compare 3 · multi:choice 2 · order:order 1 · typing 1 | 0 | 14/14 | PASS 14/14 | 0건 |
| mi.microbes | 16 | choice:cause 2 · choice:choice 1 · choice:compare 3 · multi:choice 2 · order:order 1 · pick:structure 1 · typing 2 · typing:structure 2 · typing:type_en 2 | 0 | 16/16 | PASS 16/16 | 0건 |
| mi.host_defense | 15 | choice:cause 2 · choice:choice 2 · choice:compare 5 · multi:choice 2 · order:order 1 · typing 3 | 0 | 15/15 | PASS 15/15 | 0건 |
| rx.antimicrobial | 15 | choice:cause 2 · choice:compare 2 · choice:find_error 3 · multi:choice 2 · order:order 1 · pick:structure 1 · typing 2 · typing:type_en 2 | 0 | 15/15 | PASS 15/15 | 0건 |

합계: 문제 154개, 형식 문제 0개.

## 문제 종류 분포

| 입력:종류 | 수 |
|---|---|
| choice:compare | 24 |
| choice:cause | 23 |
| multi:choice | 21 |
| choice:choice | 20 |
| choice:find_error | 15 |
| typing:type_en | 12 |
| order:order | 9 |
| typing:direction | 9 |
| typing: | 9 |
| typing:structure | 7 |
| pick:structure | 3 |
| multi:compare | 1 |
| choice:direction | 1 |

## 형식 문제 목록

없음.

## 검사 기준

- 모든 문제: 설명(`explanation`)과 강의 근거 쪽(`lecture_check.refs`)이 있어야 한다.
- 타이핑: `accepted_answers`에 적은 것만 정답이다. 비슷한 말을 자동으로 인정하지 않는다.
- 선택(choice): 정답이 정확히 하나, 선택지마다 까닭(`why`). 여러 개 고르기(multi)는 정답 1개 이상.
- 순서(order): 항목 3개 이상, 항목마다 까닭. 순서가 자료에 정해진 단계만 냈다.
- 구조 고르기(pick): 대상 구조와 오답 구조별 까닭. 반복(인스턴스) 구조는 대상으로 쓰지 않았다.
- 강의 대조 MATCH는 Claude가 강의자료 쪽과 대조한 결과다. 전문가 검토가 아니다(EXPERT_REVIEW_PENDING).
- 교수님 강조 여부는 판단하지 않았다(전사본 없음, `PROFESSOR_EMPHASIS_REGISTRY.json`).
