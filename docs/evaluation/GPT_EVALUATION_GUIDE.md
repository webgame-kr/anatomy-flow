# GPT 평가·시험 안내 (NURSE FLOW 3D)

생성: `tools/evaluation/make_eval.py`. 기계가 읽는 같은 내용: `evaluation/manifest.json`.

## GPT에게 줄 말 (그대로 붙여 넣기)

> 너는 간호학 학습 앱 NURSE FLOW 3D의 독립 평가자다. `manifest.json`의 시나리오 A~J를 하나씩 실행하고 `areas` 13개를 0~5로 채점하라.
> 브라우저를 쓸 수 있으면 https://webgame-kr.github.io/anatomy-flow/evaluate.html 에서 시작하고, 링크의 `?eval=1` 화면을 직접 조작하라. 브라우저가 없으면 함께 준 화면 그림·영상 장면·시험 결과만 보고, 직접 하지 않은 항목은 NOT TESTED로 적어라.
> 실행하지 않은 것을 PASS로 적지 마라. 의학 내용은 근거(교재·지침)를 밝히고 근거가 없으면 UNVERIFIED로 적어라. `known_limitations`에 있는 것은 새 결함으로 세지 말되 심각하면 이유를 적어라.
> 결과는 `result_template` 형식의 JSON 하나와, 가장 먼저 고칠 세 가지를 한국어로 써라.

## 세 가지 방법

1. **직접 조작(권장):** 브라우저를 쓰는 GPT(에이전트)에게 `https://webgame-kr.github.io/anatomy-flow/evaluate.html`을 준다. WebGL이 필요하다. 느리면 `&quality=low`를 붙인다.
2. **파일로:** `python tools/evaluation/make_eval.py --pack`이 만든 ZIP(안내·목록·화면 그림·플레이 장면·시험 결과·핵심 코드)을 올린다.
3. **로컬:** `python -m http.server 8771` 뒤 `http://localhost:8771/evaluate.html`. GPT는 localhost에 들어올 수 없으므로 사람이 결과를 옮긴다.

## 주소 값

| 값 | 뜻 |
|---|---|
| eval=1 | 평가 모드. 기록이 실제 학습과 분리되고 오른쪽 위에 상태 상자와 window.nfEval이 생긴다. 이 탭에서 이어지며 eval=0으로 끈다 |
| panel=1 | 상태 상자를 펼친 채 |
| reset=1 | 평가 기록 비우기 |
| answers=1 | 상태에 정답 포함(노출 검사를 할 때는 쓰지 않는다) |
| quality=low | 3D 품질 낮음(느린 환경) |
| nowebgl=1 | WebGL이 없는 환경 흉내 |
| fail=models\|parse\|context\|python\|content | 모형 다운로드 실패 · 모형 해석 실패 · 그래픽 연결 끊김(restore=ms면 복구) · Python 실행 환경 · 콘텐츠 파일 실패 흉내 |
| slow=밀리초 | 모형 응답을 늦춘다(실패와 따로 본다) |
| mode=guide\|memory\|reasoning | 학습 모드 |
| pace=full\|simple\|free | 화면 방식 |
| autostart=1 | 바로 시작 |
| finish=1 | 정답으로 끝까지 자동 진행(결과 화면 확인용) |

## 콘솔 API (`?eval=1`)

| 부르기 | 하는 일 |
|---|---|
| `await nfEval.start(mode, pace)` | 학습 시작 |
| `nfEval.state()` | 지금 상태(JSON): 문제·진행률·위치·카메라·오류 |
| `await nfEval.answer("글자")` | 실제 입력창으로 제출하고 결과를 기다림 |
| `nfEval.answers()` | 지금 문제의 허용 정답 |
| `await nfEval.finish()` | 남은 문제를 정답으로 끝까지 |
| `nfEval.hint() / pause() / resume() / speed(1~6)` | 힌트·일시정지·배속 |
| `nfEval.leaks()` | 화면에 정답이 있는지 |
| `nfEval.find("콩팥") / await nfEval.open(id) / nfEval.back()` | Atlas 찾기·이동·이전 위치 |
| `nfEval.reset()` | 평가 기록 비우기 |

## 시나리오

### A. 학습 시작

`index.html?eval=1&reset=1#/home`

1. 홈에서 과목 하나를 고른다
2. 콘텐츠를 열고 모드·화면을 고른다
3. 학습 시작

기대: 선택 상자를 다시 거치지 않고 바로 시작 · 왼쪽 위 화살표로 상세로 나감 · 목록으로 돌아오면 고른 과목이 남음

### B. 해부학 탐색

`explorer.html?eval=1&panel=1`

1. 콩팥을 검색해 고른다
2. 확대와 주변 투명을 본다
3. 정보 칸의 하위 구조·미세 구조를 연다
4. ← 이전 위치

기대: 실제 콩팥 모형 선택 · 주변 구조가 투명해짐 · 처음 카메라로 복귀 · 오른쪽 클릭 메뉴

### C. 몰입형 기전

`play.html?eval=1&lesson=cv.raas&mode=guide&pace=full&autostart=1`

1. 시작 카메라를 본다
2. 정답을 입력한다
3. 오답을 입력한다

기대: 전신에서 콩팥의 실제 위치로 이동 · 구·원통으로 만든 장기가 없음 · 오답 글자가 사라지지 않음

### D. 혈액순환

`play.html?eval=1&lesson=cv.blood_circulation&mode=guide&pace=full&autostart=1`

1. 끝까지 진행한다(콘솔에서 await nfEval.finish())

기대: 심장·폐·온몸으로 물질이 이동 · 모세혈관은 개념 장면이라고 표시 · 끝나면 전신

### E. 복습

`play.html?eval=1&reset=1&lesson=mx.lymph&mode=guide&pace=simple&autostart=1`

1. 한 번 틀리고 끝까지 푼다
2. 오답만 다시 풀기
3. 오답 노트

기대: 결과 숫자가 실제 풀이와 같음 · 맞힌 문제는 오답 노트에서 빠짐

### F. 휴대전화

`index.html?eval=1#/library`

1. 화면 폭을 390으로 줄인다
2. 콘텐츠를 열어 학습을 끝낸다

기대: 아래 메뉴 · 위 HUD가 겹치지 않음 · 입력판이 키보드에 가리지 않음(실기기에서만 확인 가능)

### G. 설정

`index.html?eval=1&reset=1#/settings`

1. 어둡게·품질·움직임 줄이기를 바꾼다
2. Atlas와 학습 화면을 연다

기대: 값이 유지됨

### H. 정답 노출

`play.html?eval=1&lesson=cv.raas&mode=memory&pace=simple&autostart=1`

1. 문제마다 화면 글자를 살핀다(콘솔에서 nfEval.leaks())

기대: 빈 목록

### I. 오류: 3D 없음

`play.html?eval=1&nowebgl=1&lesson=cv.raas`

1. 화면을 본다

기대: 이유와 다시 하는 방법 · 가짜 모형으로 대체하지 않음

### J. 오류: 모형 내려받기 실패

`explorer.html?eval=1&fail=models`

1. 화면을 본다

기대: 불러오지 못한 수와 다시 시도

## 채점

| id | 영역 | 묻는 것 |
|---|---|---|
| anatomy | 해부학 모형 | 실제 전신·장기 모형을 쓰는가. 위치 관계가 맞는가. 개념 모형을 실제처럼 보이지 않는가 |
| immersion | 전신 기반 연출 | 전신 → 장기 강조 → 주변 투명 → 확대 → 반응 → 전신 복귀가 자연스러운가 |
| camera | 카메라 | 갑작스러운 방향 전환, 가림, 너무 긴 이동이 없는가. 직접 돌리면 자동 추적이 쉬는가 |
| typing | 타이핑 | 입력 → 판정 → 이동 → 다음 문제가 끊기지 않는가. 오답 뒤 바로 다시 쓸 수 있는가 |
| learning | 학습 설계 | 세 모드의 문제·정보량이 실제로 다른가. 해설이 원인과 결과를 설명하는가 |
| leak | 정답 노출 | 암기·추론 모드에서 제목·이름표·경로·미니맵·접근성 글자에 정답이 없는가 |
| terms | 한글 용어 | 확정 이름과 검토 대기(†)를 구분하는가. 검색에서 한글·영어·라틴어가 되는가 |
| visual | 디자인 | 정보 위계, 여백, 글자, 색이 한 앱처럼 일관되는가. 장식이 학습을 방해하지 않는가 |
| nav | 탐색 | 홈·탐색·상세·학습·결과·오답이 이어지고 돌아올 자리를 잃지 않는가 |
| responsive | 반응형 | 390·768·1280·1440·1920에서 겹침·넘침이 없는가 |
| a11y | 접근성 | 키보드만으로 되는가. 초점이 보이는가. 이름·대비·움직임 줄이기 |
| error | 오류·빈 상태 | 모형 실패·WebGL 없음·검색 없음에서 이유와 다음 행동을 알려 주는가 |
| honesty | 정직성 | 가짜 기록·점수가 없는가. 교육용 근사·전문가 검토 전을 알리는가 |

0 = 안 됨, 3 = 쓸 수 있음, 5 = 대표 작품 수준. 판정: PASS(직접 해 보고 기대대로 됨), PARTIAL(일부만 됨 또는 불편), FAIL(안 되거나 잘못됨), BLOCKED(환경 때문에 시험할 수 없음), NOT TESTED(해 보지 않음)

## 자동 시험

`evaluate.html`의 단추 또는 콘솔에서:

```js
(await import('./tests/app-scenarios.js')).run()   // 앱 화면
(await import('./tests/ux-scenarios.js')).run()    // 사용성 A~G
(await import('./tests/ux-scenarios.js')).leaks()  // 정답 노출(약 3분)
```

## 알고 있는 한계

- 의학 내용·3D 경로는 전문가 검토를 받지 않았다(EXPERT_REVIEWED 0).
- 24개 가운데 5개만 처음부터 끝까지 실제 전신 모형이다. 나머지 19개는 전신에서 시작해 확대 개념 모형(절차 생성)으로 들어간다.
- 판막·심근 움직임은 교육용 근사다. 혈압·호르몬은 방향과 단순 계산이며 임상 시뮬레이터가 아니다.
- 한글 이름에 †가 있으면 검토 대기 후보다.
- 실제 휴대전화, 실제 한글 입력기, 화면 읽기 프로그램은 시험하지 않았다.
- RAAS 장면은 그리기 호출이 약 530회라 휴대전화에서 느릴 수 있다.

## 비공개

교재·강의·녹음 전사본·미확정 용어 후보는 평가 자료에 넣지 않는다. 의학 근거의 쪽 번호만 공개한다(`docs/development/CARDIOVASCULAR_TEXTBOOK_MAPPING.csv` 등).
