# STEP 08 완료 매트릭스

작성 2026-12-02. PASS = 실제로 실행·확인함. PARTIAL = 일부만 됨(까닭을 적음). FAIL = 실행했는데 실패. BLOCKED = 자료·승인이 없어 못 함. NOT TESTED = 실행하지 않음.

## 08-A 약리학

| 항목 | 상태 | 근거 |
|---|---|---|
| 자료 감사·학습 인벤토리 | PARTIAL | 강의자료 9개 + 수용체 표 전수. 교재·전사본 없음. 5쪽 미판독, 31쪽은 그림 대신 글자로만 읽음 |
| Drug Registry | PASS | 858 약물, 300 분류 |
| Drug Target·Receptor Registry | PASS | 표적 87(정규화 못 한 표기 0), 수용체–기관 반응 51행 중 50 연결 |
| 약리 기전 그래프 | PASS | `PHARMACOLOGY_MECHANISM_GRAPH.json` |
| 교수님 강조 기록 | BLOCKED | 전사본 없음 → 0건으로 기록 |
| 단원 7개(자율신경·약동학·중추·심혈관·호흡기/위장관·내분비·항암) | PASS | 108문제, 검사 오류 0, 봇 완주 7/7, 누출 0 |
| 표적 3D 모형 | PARTIAL | 87개 중 14개 있음. 73개는 외부 구조 파일이 필요해 승인 대기(BLOCKED) |

## 08-B 미생물학

| 항목 | 상태 | 근거 |
|---|---|---|
| Microorganism Registry | PASS | 96(세균 50·바이러스 24·진균 20·기타 2) |
| 미생물 개념 모형 | PARTIAL | 5종(그람양성 알균·그람음성 막대균·외피 유무 바이러스·효모). 나선균·항산성균·아포·사상균·원충 없음 |
| 모형 대장 | PASS | `MICROORGANISM_ASSET_MANIFEST.json` |
| 미생물 기전 그래프 | PASS | `MICROBIOLOGY_MECHANISM_GRAPH.json`(노드 183, 연결 198) |
| 단원 2개(구조·숙주 방어) | PASS | 31문제, 봇 완주 2/2, 누출 0 |
| 감염관리 단원 | PARTIAL | 자료가 적어 독립 단원 없음. 숙주 방어·항균제 단원에 일부 |

## 08-C 항균제

| 항목 | 상태 | 근거 |
|---|---|---|
| Antimicrobial Mechanism Registry | PASS | 계열 33, 내성 개념 14 |
| 항균제 단원(세포벽·리보솜·엽산·DNA·내성) | PASS | 15문제, 봇 완주, 누출 0 |
| 항결핵제 | BLOCKED | 자료에 약 이름 목록만 있음 |
| 계열 → 표적 → 모형 연결 | PARTIAL | 세포벽·리보솜만 3D. DNA gyrase·엽산·세포막은 글자 문제 |

## C4 통합 검증

| 항목 | 상태 | 근거 |
|---|---|---|
| 콘텐츠 검사 | PASS | 10단원 오류 0 |
| 문제 형식 검사 | PASS | 154문제 형식 문제 0 |
| Python 시험 | PASS | 258/258 |
| 브라우저 완주 | PASS | 10/10, 오답 경로 포함, 콘솔 오류 0 |
| 첫 화면 눈으로 확인 | PARTIAL | 1300 9장·390 4장 확인. 항암·항균제 카메라 거리 문제 발견(엔진 범위, 고치지 않음) |
| 정답 누출 | PASS | 10단원 × 2모드, 308문제 화면, 0 |
| 대표 콘텐츠 회귀 | PASS | 실패 0(GPU 옵션) |
| ux 과목 목록 | PASS | 10항목 |
| 전체 회귀(app·journey·기존 단원 누출) | NOT TESTED | 사용자 요청으로 줄임 |
| 성능(FPS·프레임 시간) | NOT TESTED | 준비 시간만 잼(1.9–5.8 s, 헤드리스) |
| 실기기·다른 브라우저 | NOT TESTED | |
| 사람 플레이 | NOT TESTED | |
| 전문가 검토 | NOT TESTED | EXPERT_REVIEW_PENDING |
| 공개 검사(`atlas_coverage.py`) | PASS | 비공개 항목 0 |
| 썸네일·등록 | PASS | 10단원 PLAYABLE |
| 커밋·푸시 | NOT TESTED | 사용자가 말할 때만 |
