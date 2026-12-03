# 약리학 범위 보고서 (STEP 08)

생성: `tools/content/pharm/make_step08_reports.py` · 2026-12-03

분모는 사용자가 준 약리학 강의자료 9개(1·2·3·5·6·7·9·10·13주차)와 자율신경 수용체 표다. 약리학 교재·녹음 전사본은 받지 못했다. 교재가 들어오면 범위를 다시 센다.

## Registry

- 약물 858개(분류 300개). 단원에 쓰인 약물과 등록만 된 약물을 나눠 센다.
- 상태: IN_PLAYABLE_LESSON 57, REGISTERED_NOT_TAUGHT 689
- 표적 87개. 모형 상태: CONCEPTUAL_MODEL 4, EXPERIMENTAL_STRUCTURE 10, MISSING 73

## 강의자료 별 약물 수와 단원에서 다룬 수

| 자료 | 등록 약물 | 단원에서 다룸 |
|---|---|---|
| R.P1 | 46 | 13 |
| R.P10 | 98 | 6 |
| R.P13 | 120 | 6 |
| R.P2 | 104 | 7 |
| R.P3 | 74 | 6 |
| R.P5 | 197 | 20 |
| R.P6 | 140 | 11 |
| R.P7 | 67 | 9 |
| R.P9 | 149 | 10 |

## 약리 단원

| 단원 | 제목 | 문제 | 근거 | 상태 |
|---|---|---|---|---|
| rx.autonomic | 자율신경계 약물: 수용체를 알면 약이 보인다 | 17 | R.P7, R.P9, R.PA | PLAYABLE |
| rx.pharmacokinetics | 약이 몸을 지나는 길: 흡수·분포·대사·배설과 수용체 | 16 | R.P1, R.P7 | PLAYABLE |
| rx.cns | 중추신경계 약물: 통로·수용체·효소로 보는 마취·정신약물·진통 | 12 | R.P2, R.P3, R.P7 | PLAYABLE |
| rx.cardiovascular | 심장을 돕는 약: 심부전·협심증·지질·항혈전 | 16 | R.P10, R.P9 | PLAYABLE |
| rx.respiratory_gi | 숨길과 위를 돕는 약: 천식·COPD·알레르기·위산·구토 | 13 | R.P6 | PLAYABLE |
| rx.endocrine | 혈당과 갑상샘을 맞추는 약: 인슐린·경구 혈당강하제·갑상샘 약물 | 14 | R.P1, R.P5 | PLAYABLE |
| rx.anticancer | 암세포를 겨누는 약: 세포주기·세포독성·표적·면역 | 13 | R.P5 | PLAYABLE |
| rx.antimicrobial | 세균만 겨누는 약: 세포벽·리보솜·엽산·DNA와 내성 | 13 | R.P13 | PLAYABLE |

## 다루지 않은 것

- 등록만 되고 단원에 쓰이지 않은 약물은 `PHARMACOLOGY_CONTENT_INVENTORY.csv`의 REGISTERED_NOT_TAUGHT다. 완료로 세지 않는다.
- 용량·투여 간격·상품명·상호작용 목록은 공개 콘텐츠에 넣지 않았다(개수만 Registry에 있다).
- 표적 모형이 MISSING인 수용체(α1·β1·무스카린 등)는 외부 구조 데이터를 받지 않았다. 받으려면 파일·출처·크기를 알리고 승인을 받는다.
- 항결핵제는 자료에 약 이름 목록만 있어 문제로 내지 않았다.
