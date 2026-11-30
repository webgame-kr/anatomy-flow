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
