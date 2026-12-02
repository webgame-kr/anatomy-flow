# STEP 08 보고서 — 약리학·미생물학 콘텐츠 확장

작성 2026-12-02. 근거는 사용자가 준 강의자료이고, 공개 문서에는 자료 별칭과 쪽 번호만 적었다. 강의 원문과 상세 추출은 `references/nursing/analysis/step08/`(비공개, Git 제외)에만 있다. 단계별 상태는 `STEP_08_COMPLETION_MATRIX.md`에 있다.

## 1. 범위와 자료

| 과목 | 받은 자료(별칭) | 없는 자료 |
|---|---|---|
| 약리학 | 강의자료 9개 R.P1·P2·P3·P5·P6·P7·P9·P10·P13, 수용체 표 R.PA | 교재, 녹음 전사본, 4·8·11·12주차 자료 |
| 미생물학 | 강의자료 2개 R.MI(11주차), R.M(12주차) | 교재, 다른 주차 자료, 녹음 전사본 |

- 요구서는 교재 전체를 기준으로 하지만, 이번 분모는 위 강의자료다. 교재가 들어오면 범위를 다시 센다.
- 교수님 강조는 0건으로 기록했다(전사본 없음). 슬라이드 별표·반복 등장은 따로 셌고 강조로 적지 않았다.

## 2. Registry (08-A1·B1)

생성기 `tools/content/pharm/make_step08_registries.py`.

| 파일 | 내용 |
|---|---|
| `DRUG_REGISTRY.json` | 약물 858(단일 796·복합제 58·계열명 4), 분류 300. 단원에 쓰인 약물 65 |
| `DRUG_TARGET_REGISTRY.json` | 표적 87. 모형 있음 14(실험 구조 10, 개념 모형 4), 없음 73 |
| `RECEPTOR_REGISTRY.json` | 수용체–기관 반응 51행 가운데 50행 연결 |
| `MICROORGANISM_REGISTRY.json` | 미생물 96(세균 50·바이러스 24·진균 20·기타 2). 계열 개념 모형 연결 30 |
| `ANTIMICROBIAL_MECHANISM_REGISTRY.json` | 항균제 계열 33, 내성 개념 14 |
| `PHARMACOLOGY_MECHANISM_GRAPH.json`, `MICROBIOLOGY_MECHANISM_GRAPH.json` | 약물–표적–기관, 미생물–약물–계열–모형 연결 |
| `PROFESSOR_EMPHASIS_REGISTRY.json` | 교수님 강조 0건, 수업계획의 평가 범위 언급 1건 |

공개본에는 부작용·금기·상호작용·간호 목록과 상품명을 개수만 두었다.

## 3. 학습 단원 (08-A1~C3)

| id | 주제 | 문제 | 근거 | 브라우저 완주 |
|---|---|---|---|---|
| rx.autonomic | 자율신경 약물 | 15 | R.P7, R.PA | 15/15 |
| rx.pharmacokinetics | 약동학·약력학 | 16 | R.P1, R.P7 | 16/16 |
| rx.cns | 중추신경 약물 | 15 | R.P2, R.P3 | 15/15 |
| rx.cardiovascular | 심부전·협심증·지질·항혈전 | 16 | R.P9, R.P10 | 16/16 |
| rx.respiratory_gi | 천식·COPD·알레르기·위산·구토 | 16 | R.P6 | 16/16 |
| rx.endocrine | 인슐린·경구 혈당강하제·갑상샘 | 16 | R.P5, R.P1 | 16/16 |
| rx.anticancer | 세포주기·세포독성·표적·면역 | 14 | R.P5 | 14/14 |
| mi.microbes | 세균·바이러스·진균 구조 | 16 | R.MI, R.M, R.P13 | 16/16 |
| mi.host_defense | 선천·적응면역·과민반응 | 15 | R.M | 15/15 |
| rx.antimicrobial | 항균제와 내성 | 15 | R.P13 | 15/15 |

- 합계 10단원 154문제. 형식 검사 오류 0, 모든 문제에 강의 근거 쪽이 있다(`QUESTION_VALIDATION_REPORT.md`).
- 문제 종류: 타이핑(구조·방향·영문), 선택, 여러 개 고르기, 순서, 3D 구조 고르기. 선택지마다 까닭이 있다.
- 브라우저 봇은 모든 문제에서 오답을 한 번 넣어 오답 경로도 확인했다. 콘솔 오류 0.
- 10단원 모두 PLAYABLE로 등록했고 썸네일을 만들었다.
- 엔진(HTML·CSS·JS·Python) 코드는 고치지 않았다. 바꾼 것은 생성기 데이터(`flow_lessons_06.py`, `lesson_meta.json`, `make_cinema.py`, `make_hud.py`)와 시험 1곳이다.

## 4. 미생물 개념 모형 (08-B1)

| 모형 | 원형 | 삼각형 | 크기 | 연결 미생물 |
|---|---|---|---|---|
| mic.gram_positive_coccus 그람양성 알균 | bacterium | 5,704 | 24 KB | 14 |
| mic.gram_negative_bacillus 그람음성 막대균 | bacterium | 8,592 | 34 KB | 13 |
| mic.enveloped_virus 외피 있는 바이러스 | virus | 4,312 | 20 KB | 0 |
| mic.nonenveloped_virus 외피 없는 바이러스 | virus | 1,792 | 8 KB | 0 |
| mic.yeast 효모 | yeast | 4,920 | 23 KB | 3 |

- 절차 생성(PROCEDURAL_CONCEPTUAL)이다. 강의자료(R.MI)와 맞춘 것은 구조 종류뿐이다. 크기·두께·개수는 근사다.
- 특정 종 모형이 아니라 형태·염색 계열의 대표다. 대장은 `MICROORGANISM_ASSET_MANIFEST.json`이다.
- 만들지 않은 것: 나선균, 항산성균 세포벽(자료에 성분 설명 없음), 아포, 사상균, 원충.
- 배양·배지·실험 절차·병원성 강화·내성 유도·유전자 조작 정보는 담지 않았다.

## 5. 항균제 통합 (08-C)

- 계열 → 표적 → 모형: 세포벽 합성 억제제·β-lactamase는 그람양성 알균 모형의 세포벽, 30S·50S 억제제는 그람음성 막대균 모형의 70S 리보솜을 가리킨다. 진핵 리보솜 모형은 쓰지 않았다.
- 엽산 합성 억제는 순서 문제로 냈다. DNA gyrase·세포막 표적은 글자로만 묻는다(분자 모형 없음).
- 내성은 미생물에 생긴다는 설명, 좁은 범위 약으로 바꾸는 원칙을 원인 문제로 냈다.
- 항결핵제는 자료에 약 이름 목록만 있어 문제로 내지 않았다. 자세한 표는 `ANTIMICROBIAL_CONTENT_VALIDATION.md`.

## 6. 검증

| 항목 | 결과 |
|---|---|
| 콘텐츠 검사(`content_factory validate`) | 10단원 오류 0 |
| Python 시험 | 콘텐츠 공장 67, 문제 종류 34, 학습 63, 미세 라이브러리 67, Registry 27. 모두 통과 |
| 브라우저 완주(lesson-bot) | 10/10, 오답 경로 포함, 콘솔 오류 0 |
| 첫 화면(1300·390) | 13장, 콘솔 오류 0. 눈으로 본 결과는 `BROWSER_TEST_REPORT.md` |
| 정답 누출(암기·추론) | `REGRESSION_TEST_REPORT.md` |
| 공개 검사(`atlas_coverage.py`) | 비공개 항목 0 |
| 배포 검사(`deploy_check.py`) | 이번에 생긴 깨진 경로 없음. 예전부터 있던 2건(DamagedHelmet·asset_links)은 그대로 |

## 7. 보고서 목록

`STEP_08_COMPLETION_MATRIX.md`, `PHARMACOLOGY_COVERAGE_REPORT.md`, `MICROBIOLOGY_COVERAGE_REPORT.md`, `MICROBIOLOGY_MECHANISM_GRAPH.json`, `ANTIMICROBIAL_CONTENT_VALIDATION.md`, `QUESTION_VALIDATION_REPORT.md`, `REQUIRED_MODEL_INVENTORY.csv`, `REMAINING_MODEL_GAPS.md`, `GAMEPLAY_SYNCHRONIZATION_REPORT.md`, `BROWSER_TEST_REPORT.md`, `PERFORMANCE_REPORT.md`(STEP 08 절), `REGRESSION_TEST_REPORT.md`, `REMAINING_LIMITATIONS.md`(STEP 08 절). 다시 만들기: `python tools/content/pharm/make_step08_reports.py`.

## 8. 다음에 필요한 것

- 약리학·미생물학 교재와 수업 녹음 전사본. 들어오면 범위를 다시 세고 교수님 강조를 기록한다.
- 수용체 분자 모형(β1·α1·무스카린 등): PDB 파일을 받으려면 파일·출처·크기를 알리고 승인을 받는다.
- 전문가 검토(현재 EXPERT_REVIEW_PENDING).
- 항암·항균제 첫 화면 카메라 거리. 엔진을 고치는 일이라 STEP 08 범위 밖이다.
- 커밋·푸시는 사용자가 말할 때 한다.
