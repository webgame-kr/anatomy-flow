# STEP 08 진행 기록 — 약리학·미생물학 콘텐츠 확장

다음 세션이 이어서 할 수 있도록 지금까지 한 일, 다음 할 일, 막힌 것을 적는다. 강의 원문과 상세 추출은 `references/nursing/analysis/step08/`(비공개, Git 제외)에만 있다. 이 문서에는 쪽 번호와 개수만 적는다.

## 자료 현황 (2026-12-02 확인)

| 과목 | 있는 자료 | 쪽 | 없는 것 |
|---|---|---|---|
| 약리학 | 강의자료 9개(1·2·3·5·6·7·9·10·13주차) + 자율신경 기관별·수용체별 표 1개 | 약 500 | 약리학 교재, 4·8·11·12주차 자료(있다면), 녹음 전사본 |
| 미생물학 | 강의자료 2개(11주차 감염성 미생물과 감염병, 12주차 미생물과 숙주의 방어) | 76 | 미생물학 교재, 다른 주차 자료, 녹음 전사본 |

- 요구서는 "교재 전체"를 기준으로 삼지만, 지금 확인한 원본은 강의자료뿐이다. 이번 단계의 분모는 위 강의자료이며, 교재가 들어오면 범위를 다시 센다.
- 쪽 단위 색인: `references/nursing/analysis/index/`(텍스트 없는 쪽은 이미지로 열어 확인).
- 읽지 못한 쪽: 1주차 p45·p46, 3주차 p48, 6주차 p59·p60(빈 쪽으로 보임). 13주차·11·12주차에서 그림 이미지를 직접 열지 않고 글자로만 읽은 쪽이 31쪽 있다(비공개 추출본 notes에 쪽 목록).

## 단계

| Phase | 내용 | 상태 |
|---|---|---|
| 08-A0 | 자료·기존 시스템 감사, 학습 인벤토리 | 완료(강의자료 기준) |
| 08-A1 | Drug·Target·Receptor Registry, 첫 약리 콘텐츠 | 완료 — `rx.autonomic` PLAYABLE |
| 08-A2~A6 | 약동학·중추신경·심혈관·호흡기/위장관·내분비·항암 6단원 | 완료 — PLAYABLE(봇 완주·누출 0) |
| 08-B1 | Microorganism Registry, 세균·바이러스·진균 개념 모형 5종 | 완료(모형은 CONCEPTUAL) |
| 08-B2~B4 | 미생물학 2단원(감염성 미생물, 숙주 방어). 감염관리는 자료가 적어 두 단원과 항균제 단원에 나눠 넣음 | 완료 — PLAYABLE |
| 08-C1~C3 | 항균제 단원(세포벽·리보솜·엽산·DNA·내성). 항결핵제는 약 이름 목록뿐이라 문제로 내지 않음 | 완료 — PLAYABLE |
| 08-C4 | 최종 통합 검증·보고서 | 완료(축소 회귀). `STEP_08_PHARMACOLOGY_MICROBIOLOGY_REPORT.md`, `STEP_08_COMPLETION_MATRIX.md` |

## 08-A2~C3 새 단원 (2026-12-02)

| id | 제목 줄임 | 문제 | 근거 | 모형 |
|---|---|---|---|---|
| rx.pharmacokinetics | 약동학·약력학 | 16 | R.P1, R.P7 | 막 수송·간소엽·모세혈관·BBB·네프론·β2 |
| rx.cns | 중추신경 약물 | 15 | R.P2, R.P3 | 막 수송·혈관·시냅스·BBB·AChE |
| rx.cardiovascular | 심부전·협심증·지질·항혈전 | 16 | R.P9, R.P10 | 심근·혈관벽·막 수송·간소엽·죽상경화·혈소판 |
| rx.respiratory_gi | 천식·COPD·알레르기·위산·구토 | 16 | R.P6 | 비만세포·세기관지 벽·β2·호산구·벽세포·위 단면 |
| rx.endocrine | 인슐린·경구 혈당강하제·갑상샘 | 16 | R.P5, R.P1 | 베타세포·간세포·근위세관 세포·융모·갑상샘 여포 |
| rx.anticancer | 세포주기·세포독성·표적·면역 | 14 | R.P5 | 세포 개요·핵·세포골격·방광·심근·T세포 |
| mi.microbes | 세균·바이러스·진균 구조 | 16 | R.MI, R.M, R.P13 | 미생물 개념 모형 5종 |
| mi.host_defense | 선천·적응면역·과민반응 | 15 | R.M | 중성구·호산구·대식세포·수지상세포·NK·T세포·비만세포 |
| rx.antimicrobial | 항균제와 내성 | 15 | R.P13 | 그람양성 알균·그람음성 막대균 |

- 미생물 개념 모형: `tools/blender/micro/microbes.py`(세균·바이러스·효모 원형) + `cell_specs.json`의 `mic.*` 5종 → `micro_build.py --kinds cells --only "^mic\."`. 대장 `MICROORGANISM_ASSET_MANIFEST.json`(`tools/content/pharm/make_microbe_manifest.py`). 구조 종류만 강의와 맞췄고 크기·두께·개수는 근사다. 종 모형이 아니라 형태·염색 계열의 대표 개념이며, Registry 미생물 96개 가운데 30개(그람양성 알균·그람음성 막대균·효모)에 계열 모형으로 이었다.
- 만들지 않은 것: 나선균, 항산성균 세포벽 성분(자료에 성분 설명 없음), 아포, 사상균, 원충.
- 진핵 리보솜 모형(`org.ribosome`, 60S/40S 표시)은 세균 50S/30S 문제에 쓰지 않았다. 혼동을 막으려고 세균 모형의 70S 리보솜만 가리킨다.

## 08-A0·A1 결과

- 전수 추출(비공개): 약리 1·2·3·7주차+수용체 표(pharm_A), 5·6·9·10주차(pharm_B), 13주차+미생물 11·12주차(micro_C).
- 생성기: `python tools/content/pharm/make_step08_registries.py` (비공개 추출본이 있어야 돈다). 만드는 공개 파일:
  - `DRUG_REGISTRY.json` 약물 858(단일 796·복합제 58·계열명 항목 4), 분류 300
  - `DRUG_TARGET_REGISTRY.json` 정규화 표적 87(원문 표기 174종 모두 정규화), 모형 있는 표적은 β2 수용체·니코틴 수용체·AChE·Nav·Cav·Kv·Na⁺/K⁺-ATPase·ACE·레닌·IgG(대용)·리보솜(개념)
  - `RECEPTOR_REGISTRY.json` 수용체–기관 반응 51행 중 50행 연결(1행은 자료가 "미분류")
  - `PHARMACOLOGY_MECHANISM_GRAPH.json`, `MICROORGANISM_REGISTRY.json`(96: 세균 50·바이러스 24·진균 20·기타 2, 모형 0), `ANTIMICROBIAL_MECHANISM_REGISTRY.json`(33 계열)
  - `PROFESSOR_EMPHASIS_REGISTRY.json`: 교수님이 밝힌 강조 0건(전사본 없음). 수업계획의 평가 범위 언급 1건(7주차 자율신경계 약물). 슬라이드 별표·대표 약물 표기·반복 등장은 따로 세고 강조로 치지 않음.
  - `PHARMACOLOGY_CONTENT_INVENTORY.csv`, `MICROBIOLOGY_CONTENT_INVENTORY.csv`, `DRUG_MICROORGANISM_TARGET_MATRIX.csv`, `TEXTBOOK_COVERAGE_MATRIX.csv`
  - `SOURCE_CONFLICT_REPORT.md`에 C9–C35(27건) 추가.
- 공개본에 없는 것: 부작용·금기·상호작용·간호 목록(개수만), 상품명(개수만), 원문 문장, 파일 경로.
- 첫 콘텐츠 `rx.autonomic`(15문제, R.P7·R.PA 근거): 콘텐츠 검사 오류 0, 브라우저 완주 15/15(오답 경로 15 확인), 누출 검사 0건(30문항, 두 모드), 1300·390 첫 화면 눈으로 확인. 썸네일 생성. 방광 배뇨근 이완 수용체(β2 vs β3, C9)는 묻지 않음.

## STEP 08 REBUILD (2026-12-03) — 사용자 검토 대기

- 보고서: `docs/development/step08rebuild/STEP_08_REBUILD_REPORT.md` (R1 감사 · R2 공통 시스템 · R3 FLOW 3개).
- 항균제 FLOW: β-lactam(11단계, 다시 만듦) · vancomycin(9, 새로) · tetracycline(11, 새로). 모두 BROWSER_VALIDATED(앱 브라우저 창).
- 항균제 QUIZ: 알레르기·복용 교육 → "간호 판단" 묶음, vancomycin 별도 묶음, β-락탐분해효소 → 내성 묶음. 완주 13/13, 누출 0, PLAYABLE.
- 기전 혼합 검사기·계층 탐색(`mechanisms.html`)·약물 기전 프로필 10개.
- 다른 약리 6단원: 사용자 승인 뒤 간호 판단 11건을 단원 끝 묶음으로 분리(10건은 기전 질문이라 남김). 완주 88/88, 누출 0, PLAYABLE.
- FLOW가 있는 단원(항균제·자율신경·항고혈압)은 약리학 목록에서 퀴즈 대신 FLOW 카드를 보인다(사용자 결정, 푸시함).
- R4: 항균제 FLOW 4개 추가 — 아미노글리코사이드(13) · 마크로라이드(13) · 설폰아마이드(12) · 플루오로퀴놀론(12). 새 무대 키트 folate·dna, ribosome 키트에 amino·macro 모드. 장면 준비 50/50, Python 5묶음 통과. 커밋·푸시하지 않음.
- R5(2026-12-04): 약리 나머지 단원 FLOW 5개 — 디곡신(10) · 국소마취제(10) · PPI(8) · 설포닐유레아(11) · 5-FU(10). 새 키트 pump·axon·beta·nucleotide. 장면 준비 49/49, Python 5묶음 통과. 약동학 단원은 형식 문제로 보류. 5개 단원은 사용자 결정으로 목록에서 퀴즈 대신 FLOW 카드. 커밋·푸시하지 않음.

## 검증하지 않은 것 (NOT TESTED)

- 전체 회귀 중 app-scenarios(37), cdp-journey(43×2), 기존 단원 누출: 사용자 요청으로 줄여 돌리지 않음. 커밋 전 PC를 쓰지 않을 때 `tools/out/reg/run.sh`.
- 성능(FPS·프레임 시간), 실기기, 사람 플레이, 전문가 검토.

## 다음 할 일

1. 전체 회귀 한 번(약 1시간, CPU를 거의 다 씀).
2. 커밋·푸시는 사용자가 말할 때.
3. 교재·전사본이 들어오면 범위를 다시 세고 교수님 강조를 기록.
4. 수용체 분자 모형(PDB): 파일·출처·크기를 알리고 승인받은 뒤.
5. 항암·항균제 첫 화면 카메라 거리(엔진 범위라 따로 정함).

## 승인이 필요한 것

- 외부 구조 데이터(PDB·PubChem 등) 내려받기: 파일·출처·크기를 알리고 승인받은 뒤에만 받는다(β1·α1·무스카린 수용체 등).
- 커밋·푸시: 사용자 요청이 있을 때만.
