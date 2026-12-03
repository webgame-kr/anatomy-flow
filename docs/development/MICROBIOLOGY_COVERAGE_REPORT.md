# 미생물학 범위 보고서 (STEP 08)

생성: `tools/content/pharm/make_step08_reports.py` · 2026-12-03

분모는 미생물학 강의자료 2개(11주차 R.MI, 12주차 R.M, 76쪽)와 약리 13주차(R.P13)의 미생물 언급이다. 미생물학 교재·다른 주차·전사본은 받지 못했다.

## Registry

- 미생물 96개: bacterium 50, fungus 20, virus 24, other 1, protozoan 1

| 종류 | 모형 상태 | 수 |
|---|---|---|
| bacterium | CLASS_CONCEPT_MODEL | 27 |
| bacterium | MISSING | 23 |
| fungus | CLASS_CONCEPT_MODEL | 3 |
| fungus | MISSING | 17 |
| other | MISSING | 1 |
| protozoan | MISSING | 1 |
| virus | MISSING | 24 |

CLASS_CONCEPT_MODEL은 그 종의 모형이 아니라 형태·염색 계열(그람양성 알균, 그람음성 막대균, 효모)의 대표 개념 모형으로 이었다는 뜻이다.

## 개념 모형

| 모형 | 원형 | 부위 | 삼각형 | 연결 미생물 | 단원 |
|---|---|---|---|---|---|
| mic.gram_positive_coccus 그람양성 알균(개념) | bacterium | 6 | 5704 | 14 | mi.microbes, rx.antimicrobial |
| mic.gram_negative_bacillus 그람음성 막대균(개념) | bacterium | 8 | 8592 | 13 | mi.microbes, rx.antimicrobial |
| mic.enveloped_virus 외피 바이러스(개념) | virus | 4 | 4312 | 0 | mi.microbes |
| mic.nonenveloped_virus 외피 없는 바이러스(개념) | virus | 2 | 1792 | 0 | mi.microbes |
| mic.yeast 효모형 진균(개념) | yeast | 7 | 4920 | 3 | mi.microbes |

## 미생물 단원

| 단원 | 제목 | 문제 | 근거 | 상태 |
|---|---|---|---|---|
| mi.microbes | 감염성 미생물: 세균·바이러스·진균의 구조 | 16 | R.M, R.MI, R.P13 | PLAYABLE |
| mi.host_defense | 숙주의 방어: 선천면역·적응면역·과민반응 | 15 | R.M | PLAYABLE |
| rx.antimicrobial | 세균만 겨누는 약: 세포벽·리보솜·엽산·DNA와 내성 | 13 | R.P13 | PLAYABLE |

## 만들지 않은 것

- 나선균
- 항산성 막대균(결핵균) 세포벽 성분
- 세균 아포
- 사상균(균사)
- 원충·기생충
- 바이러스별 실제 캡시드 대칭·크기
- 감염관리(손위생·격리 등)는 자료가 적어 별도 단원을 만들지 않았다. 관련 개념은 숙주 방어·항균제 단원에 나눠 넣었다.
- 배양 조건·배지·실험 절차·병원성 강화·내성 유도·유전자 조작은 다루지 않는다(개념 학습 전용).
