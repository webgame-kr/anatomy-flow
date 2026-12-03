# 콘텐츠 만드는 법 (STEP 06)

편집기는 없다. 원본(Python 자료)을 쓰고 명령 몇 개를 실행한다.

## 순서 17단계

1. 요청을 과목·단원·학습 목표로 정리한다.
2. 이미 있는 콘텐츠인지 `content/lessons/index.json`에서 확인한다.
3. 교재·강의자료를 찾아 원본 쪽을 연다(`search_refs.py`, 쪽 이미지). 색인만 보고 확인했다고 쓰지 않는다.
4. 사실과 순서를 적고 근거 별칭 + 쪽을 붙인다. 별칭이 없으면 `evidence_src.json`에 더한다(파일 이름은 비공개 파일에만).
5. 자료끼리, 또는 자료와 최신 지침이 다르면 충돌로 적고 정답에서 뺀다.
6. 학습 방식(flow_type)을 고른다. 여러 개를 함께 쓸 수 있다.
7. 필요한 구조·분자를 라이브러리에서 찾는다(`content_factory.py resolve`, 미세 모델 색인).
8. 이동이 필요하면 경로를 확인한다(`content_factory.py route 시작 목표 대상`). 없으면 만들지 말고 부족한 항목으로 적는다.
9. 상태 변수·인과 규칙이 있으면 다시 쓴다. 없으면 방향 표시만 쓴다.
10. `content_factory.py template`으로 틀을 만들고 `tools/content/flow_lessons_06.py`에 단계를 쓴다.
11. 문제 종류를 고른다. 선택지마다 까닭을 쓴다. 타이핑을 기본으로 둔다.
12. 애니메이션(fx)·이벤트(ev)·병렬(par)·생리(ops)를 붙인다. 불필요한 이동은 넣지 않는다.
13. `lesson_meta.json`에 분류를 쓰고 한계(limits)를 적는다.
14. `python tools/content/make_flow_lessons.py` — 만들기 + 검사 + 자동 등록. 오류가 있으면 고친다.
15. 규칙 시험(`tests/test_question_types.py`, `test_content_factory.py`)을 돌린다.
16. 브라우저 완주: `content_factory.py jobs 작업.json <id>` → `cdp-shot.mjs` → `content_factory.py register --results 결과.json`. 화면도 눈으로 본다(데스크톱·좁은 화면, 세 모드).
17. 보고서(`make_factory_reports.py`)를 다시 만들고 부족한 모델·근거를 적는다. 커밋·푸시는 사용자가 말할 때만 한다.

## 명령

| 명령 | 하는 일 |
|---|---|
| `content_factory.py template` | 빈 틀(`CONTENT_TEMPLATE.json`) |
| `content_factory.py resolve <id>` | 필요한 모델이 있는지 |
| `content_factory.py route <시작> <목표> [대상]` | 경로 또는 실패한 까닭 |
| `content_factory.py validate [id]` | 오류·경고 |
| `content_factory.py evidence [id]` | 문제마다 근거 |
| `content_factory.py register [--results f]` | 목록 자동 등록·공개 판정 |
| `content_factory.py jobs f [id]` | 브라우저 완주 작업 파일 |

## 하지 않는 것

- 쪽 번호·수치·금기를 지어내기, 교재 문장·그림 옮기기, 비공개 파일 이름을 공개 데이터에 적기
- 실행 코드 문자열, HTML·엔진 코드에 콘텐츠 넣기
- 브라우저에서 끝까지 해 보지 않고 PLAYABLE로 적기
- 술기에서 순서가 정해지지 않은 준비 단계를 순서 문제로 내기


## 완성도 기준 (STEP 07)

새 콘텐츠는 `FLAGSHIP_CONTENT_QUALITY_STANDARD.md`로 평가한다.

- 전신에서 시작해 관련 장기를 강조하고, 주변을 서서히 투명하게 하며, 확대·추적한 뒤 전신으로 돌아온다(`make_cinema.py` 설정).
- 조직·세포·분자 장면은 기전에 필요할 때만 넣고 개념 장면임을 화면에 적는다.
- 가이드·암기·추론의 문제를 따로 쓴다(`variants`). 암기는 순서·이름 회상, 추론은 원인·결과·방향을 묻는다. 선택지마다 까닭을 쓴다.
- 닫힌 구조(판막 등)를 지나는 이동에는 `pre_timeline_id`(먼저 열기)와 `through`를 함께 쓴다.
- 이동이 없는 기전은 억지로 이동시키지 않는다. 구조와 반응 위치를 보여 준다.
- 끝나면 전체 기전을 전신에서 정리하고, 틀린 문제만 다시 풀 수 있어야 한다.
- 자동 완주 뒤 `cdp-record.mjs`로 녹화해 단계마다 물질·카메라·이름표를 눈으로 본다.

## STEP 08용 순서 (STEP 07 FINAL)

1. 교재·강의 원본을 열어 기전을 뽑고 쪽을 적는다(없는 쪽을 만들지 않는다).
2. 구조를 anatomical_id로 잇고 `content_factory.py resolve`로 모형을 확인한다. 없으면 MISSING으로 남긴다.
3. `tools/content/flow_lessons_06.py`에 문제·해설·상태·근거(`ref`, 확인 못 한 것은 `u`)를 쓴다. 선택지마다 까닭을 쓴다.
4. `lesson_meta.json`에 분류 한 줄.
5. `make_flow_lessons.py` → `make_cinema.py`(새 모형이면 `MODEL_AT`, 실제 전신 연출이면 `shots`) → `make_hud.py`(칸 이름. 정답 이름을 쓰지 않는다).
6. `content_factory.py validate` → `jobs` → 완주 → `register --results`.
7. `make_thumbs.py`, `audit_lesson_terms.py`(정답 용어), `tests/ux-scenarios.js` leaks({ids:['…'], steps:40}) 0건.
8. 화면을 눈으로 보고 `make_final_reports.py`.

HTML·CSS·JS·Python 엔진을 고치지 않는다. 고쳐야 한다면 콘텐츠가 아니라 공통 기능의 문제로 따로 다룬다.

## 기전 우선 원칙 (STEP 08 REBUILD, 2026-12-03)

약리·미생물 콘텐츠는 아래를 지킨다. 자세한 명세는 `docs/development/step08rebuild/MECHANISM_FIRST_CONTENT_SPEC.md`.

1. **FLOW와 QUIZ를 나눈다.** FLOW(`content/mechanisms/`)는 기전 하나를 따라가는 3D 탐험, QUIZ(`content/lessons/`)는 문제 풀이다.
2. **한 FLOW에는 한 기전만.** 다른 기전·내성·간호·부작용을 섞지 않는다. 비교는 끝의 `contrast` 단계 하나.
3. **QUIZ 사슬도 한 묶음에 한 기전.** 간호 판단(알레르기·투여·복용 교육) 문제는 단원 끝 "간호 판단(기전과 별개)" 묶음으로. 문제·정답·ID는 지우지 않고 옮긴다.
4. **계층에 먼저 단다:** 과목 → 단원 → 분류 → 기전 모듈 → FLOW(`mechanism_registry.py`). 약물은 프로필(필수 칸 17개)을 먼저 만든다.
5. **순서:** 정상 구조 → 정상 기능 → 표적 → 약물 → 표적 변화 → 결과 → 정상↔약물 비교 → 2차 결과 → 정리.
6. **질문:** 타이핑은 핵심 연결에서만(FLOW당 4개까지), 선택지와 입력창을 한 문제에 함께 두지 않는다.
7. **근거:** 실제로 읽은 강의 쪽만(별칭 + 쪽). 강의에 없으면 `supplementary`, 강의끼리 다르면 SOURCE_CONFLICT. 교수님 강조는 전사본 없이는 0건.
8. **검사:** `python tools/content/pharm/make_mechanism_flows.py`가 기전 혼합 검사기를 통과해야 한다. 그다음 `python tests/test_mechanism.py`, 앱 브라우저 창에서 단계별 장면 준비 확인.
9. **안전:** 배양·병원성·내성 유도·유전자 조작·실험 절차 없음. 내성은 개념 시각화만.
10. **승인:** 다른 단원으로 넓히기, 대량 재생성, 커밋·푸시는 사용자 승인 뒤.
