# FLOW ENGINE v0.1 — 아키텍처와 데이터 명세

## 1. 전체 구조

```
브라우저
 ├─ JavaScript (화면 담당)            ── Pyodide ──  Python (규칙 담당)
 │   main.js        UI 연결·명령 실행                game.py            외부에 공개하는 API
 │   py-bridge.js   Pyodide 로딩·호출                content_loader.py  JSON 구조 검증
 │   render.js      SVG 노드·모델·경로                typing_engine.py   입력 정규화·정답 비교
 │   animation.js   곡선 이동·강조                     flow_engine.py     후보 계산·조건·이벤트·완료
 │   camera.js      확대·축소·드래그·추적              state_engine.py    게임 상태 dict
 │   typing-input.js IME 처리·제출                    record_engine.py   학습 기록·CSV 문자열
 │   records.js     LocalStorage·CSV 다운로드
```

- Python은 화면을 모른다. `submit(text)`, `arrive(edge_id)`를 받으면 **상태(view)**와 **명령(commands) 목록**만 돌려준다.
- JavaScript는 명령을 차례대로 화면에 반영한다. 이동 명령(`move`)은 애니메이션이 끝난 뒤 `arrive(edge_id)`를 호출해서 Python에 도착을 알린다.
- 이동 중에는 Python 상태가 `phase = "moving"`이 되고 그동안의 제출은 `busy`로 거절된다. JS에서도 입력창을 잠근다(이중 잠금).
- 명령마다 고유 번호 `id`가 있다. JS는 실행한 id를 기록해서 같은 명령을 두 번 실행하지 않는다.

## 2. 진행 규칙

1. 시작 직후 `current = None`이고 후보는 시작 노드 하나다. 시작 노드의 용어를 입력하면 이동 없이 바로 활성화된다.
2. 현재 노드에서 나가는 Edge 중 **활성화 조건**과 도착 노드의 **선행 조건(requires)**을 만족하는 것이 후보다.
3. 입력이 어떤 후보 도착 노드의 허용 정답과 같으면 그 Edge로 이동한다. 후보가 여러 개이면 입력한 용어가 분기를 고른다.
4. 도착하면 방문 횟수를 늘리고, 완료 노드 목록에 넣고, 노드의 실행 이벤트를 차례로 실행한 뒤 완료 조건을 검사한다.
5. 오답이면 오답 횟수만 늘고 나머지 상태는 그대로다.
6. 이동 횟수가 `max_steps`(기본 200)에 닿으면 강제로 끝낸다. 순환 구조의 무한 반복을 막는 안전장치다.

## 3. 콘텐츠 JSON

```json
{
  "id": "sequential",
  "title": "1. 순차적 노드 이동",
  "start": "s1",
  "max_steps": 50,
  "options": { "ignore_spaces": false },
  "variables": { "count": 0 },
  "models": [ ... ],
  "paths":  [ ... ],
  "nodes":  [ ... ],
  "edges":  [ ... ],
  "complete": { "node": "s4" }
}
```

| 키 | 필수 | 설명 |
|---|---|---|
| id, title | ○ | 콘텐츠 식별자, 제목 |
| start | ○ | 시작 노드 id |
| nodes, edges | ○ | 아래 표 |
| complete | ○ | 완료 조건 |
| max_steps |  | 최대 이동 횟수 (기본 200) |
| options.ignore_spaces |  | true이면 가운데 공백도 무시하고 비교 (기본 false) |
| variables |  | 게임 상태 변수 초기값 |
| models |  | 화면에 그릴 도형 |
| paths |  | SVG 경로 |

### Node

| 키 | 필수 | 예 | 설명 |
|---|---|---|---|
| id | ○ | `"s1"` | 고유 ID |
| ko | ○ | `"출발"` | 한글 용어 |
| en |  | `"start"` | 영어 용어 |
| answers | ○ | `["출발", "start"]` | 허용 정답 목록 (1개 이상) |
| desc |  | `"..."` | 설명 (입력 힌트로 표시) |
| x, y | ○ | `100, 300` | 좌표 |
| model |  | `"m_pump"` | 연결된 모델 id |
| requires |  | `["s2"]` | 먼저 완료해야 하는 노드 id 목록 |
| events |  | `[...]` | 도착할 때 실행할 이벤트 |

### Edge

| 키 | 필수 | 예 | 설명 |
|---|---|---|---|
| id | ○ | `"e1"` | 고유 ID |
| from, to | ○ | `"s1"`, `"s2"` | 출발·도착 노드 |
| path |  | `"p12"` | SVG 경로 id (없으면 두 노드를 직선으로 잇는다) |
| reverse |  | `true` | 경로를 거꾸로 따라간다 |
| duration |  | `1200` | 이동 시간(ms, 기본 1000) |
| mover |  | `{"shape": "circle", "color": "#e5484d", "size": 9}` | 이동 객체 |
| condition |  | `{"var": "p", "op": ">=", "value": 3}` | 활성화 조건 |

### Model

```json
{ "id": "m_tank", "shape": "rect", "x": 600, "y": 80, "w": 120, "h": 160,
  "color": "#9db4d8", "visible": true, "label": "탱크" }
```
shape: `circle`(x, y, r), `rect`(x, y, w, h), `ellipse`(x, y, rx, ry), `path`(d)

### Path

```json
{ "id": "p12", "d": "M 100 300 C 180 120, 270 120, 350 150" }
```

### 조건 (condition, when, complete.vars)

- 변수 비교: `{"var": "pressure", "op": ">=", "value": 3}` — op는 `== != > >= < <=`
- 방문 여부: `{"visited": "b2"}`
- 리스트로 쓰면 모두 만족해야 한다(AND): `[{...}, {...}]`

### 이벤트 (Node.events)

| type | 필드 | 설명 |
|---|---|---|
| set | var, value | 변수에 값 넣기 |
| add | var, value | 변수에 값 더하기 |
| color | model, color | 모델 색 바꾸기 |
| show / hide | model | 모델 보이기·숨기기 |
| pulse | model | 모델 강조 효과 |
| log | text | 이벤트 로그 남기기 |

모든 이벤트에 `when`(조건)을 붙일 수 있다. 조건을 만족할 때만 실행된다.

### 완료 조건 (complete)

| 키 | 설명 |
|---|---|
| node | 이 노드에 도착해야 한다 |
| visits | node를 이 횟수만큼 방문해야 한다 (순환형) |
| vars | 조건 목록을 모두 만족해야 한다 |

적은 키를 **모두** 만족하면 완료된다.

## 4. 검증 규칙 (content_loader.py)

**오류 (실행하지 않음)**
- 필수 키 누락, 자료형 오류
- 노드·Edge·모델·경로 id 중복
- 존재하지 않는 노드·모델·경로 참조 (start, from, to, path, model, requires, events, visited, complete.node)
- 허용 정답이 비어 있음
- 알 수 없는 이벤트 종류·비교 연산자
- 완료 조건이 비어 있음

**경고 (실행은 함)**
- 시작 노드에서 갈 수 없는 노드
- 나가는 Edge가 없는데 완료 노드도 아닌 노드 (막다른 노드)
- 순환 구조가 있음 → 완료 조건과 max_steps로 끝난다는 안내

## 5. Python → JS 명령 형식

```json
{ "id": 7, "type": "move", "edge": "e1", "from": "s1", "to": "s2",
  "path": "p12", "reverse": false, "duration": 1200, "mover": {...} }
{ "id": 8, "type": "arrive", "node": "s2" }
{ "id": 9, "type": "color", "model": "m_pump", "color": "#e5484d" }
{ "id": 10, "type": "show", "model": "m_alarm" }
{ "id": 11, "type": "var", "var": "pressure", "value": 2 }
{ "id": 12, "type": "log", "text": "..." }
{ "id": 13, "type": "complete", "reason": "goal" }
```

---

## 6. 3D 학습 콘텐츠 (version 2, STEP 03-D)

v0.1 형식은 그대로 쓸 수 있다(`version` 생략 = 1). `"version": 2`이면 3D 필드를 쓰고, 노드의 2D 좌표 `x`, `y`를 요구하지 않는다. 공간 위치는 콘텐츠에 좌표로 적지 않는다. Anchor Manager와 Path Engine이 ID로 찾는다.

파일 위치는 `content/lessons/<계통>/*.json`이고, 목록은 `content/lessons/index.json`에 있다.

### 최상위
| 키 | 설명 |
|---|---|
| version | `2` |
| id, title, content_version, system | 식별자, 제목, 콘텐츠 버전(기록에 남음), 계통 |
| scene | `{type: "anatomy", url}` 해부학 scene.json, 또는 `{type: "sandbox", catalog, scene_id}` 교육용 개념 장면 |
| actor_id | 기본으로 움직일 Actor |
| start, nodes, edges, complete, variables, max_steps, options | v0.1과 같음 |
| verification_note, source | 검증 상태와 출처 안내 (화면에 표시) |

### 별칭 (요구서 필드 이름)
`content_loader.upgrade()`가 아래 이름을 v0.1 이름으로 바꾼다. 원본 dict는 바꾸지 않는다.

| 3D 이름 | v0.1 이름 |
|---|---|
| node_id | id |
| name_ko, name_en | ko, en |
| accepted_answers | answers |
| prerequisites | requires |
| edge_id | id |
| source_node, target_node | from, to |
| conditions | condition |
| path_id | path |
| 이벤트 `set_variable` | `set` |

### Node (추가 필드)
| 키 | 설명 |
|---|---|
| prompt | 가이드·암기 모드 질문 |
| reason_prompt | 기전 추론 모드 질문 (없으면 prompt) |
| explanation | 도착 후 설명 |
| hint | 힌트 (힌트 횟수로 기록) |
| anatomical_id | 해부학 레지스트리 구조 (초점, 강조, 라벨 숨김에 씀) |
| anchor_id | 관련 Anchor |
| checkpoint_id | 이 노드에 도착했을 때 Actor가 있을 Checkpoint (복구 위치) |
| scene_id, source | 장면, 출처 |
| verification_status | 3D 표현 상태. `VERIFIED`, `APPROXIMATE`, `PENDING`, `CONCEPT`, `TEST`, (STEP 04-A) `GEOMETRY_CHECKED`, `ANATOMY_REVIEWED`, `CONCEPTUAL` 중 하나 |
| lecture_check | (STEP 04-A, 선택) 강의자료 대조 결과 `{status: MATCH\|PARTIAL, refs: [쪽 번호], unconfirmed: [...], date}`. 3D 상태와 별개다. 원문은 적지 않는다. |
| revisit | 순환으로 다시 온 노드 처리. `relearn`(기본)은 새 학습 시점으로 첫 시도 통계에 넣고, `review`는 복습으로 첫 시도 통계에서 뺀다. 어느 쪽이든 다시 입력해야 한다. |

### Edge (추가 필드)
| 키 | 설명 |
|---|---|
| path_id | 이동 경로 |
| checkpoint_id | 도착 Checkpoint. 없으면 도착 노드의 checkpoint_id를 쓴다. 같은 노드에 여러 경로로 들어올 때 쓴다(예: 하대정맥 → 우심방). |
| actor_id | 이 Edge에서 움직일 Actor (없으면 콘텐츠 actor_id) |
| transition_type | `move`(기본)는 경로를 따라 이동한다. `jump`는 이동 없이 바로 도착한다. jump는 Checkpoint가 있으면 그 위치에 놓고, 없으면 그대로 둔다. 3D 경로가 없는 PENDING 구간에 쓴다. `scene`(STEP 04-A)은 스케일 장면을 바꾼다(아래 표). |
| pre_checkpoint_id | (scene) 장면을 바꾸기 전에 지금 장면에서 이동할 Checkpoint |
| scale | (scene) `{level, scene_id, checkpoint_id}`. level은 `BODY`, `ORGAN`, `TISSUE`, `CELL`, `MOLECULAR` 중 하나. 같은 Actor를 새 장면의 checkpoint_id에 놓는다. Edge의 checkpoint_id가 있고 그것과 다르면 새 장면에서 거기까지 이동한다. |
| events | 도착할 때 노드 이벤트보다 먼저 실행 |

### 3D 이벤트
```json
{ "type": "scene", "command": { "action": "actor_set_state", "target": "rbc_01", "value": { "oxygenation": "oxygenated" } },
  "mode": "parallel", "required": false }
```
- `command`: STEP 02·03-C 명령(`set_color`, `highlight`, `camera_focus`, `actor_*` 등). Python이 이름을 검사한다.
- `mode`:
  - `sequential`: 끝날 때까지 기다린다. 최대 8초를 기다리고, 넘으면 기다리지 않고 진행한다.
  - `parallel`(기본): 기다리지 않는다.
- `required: true`: 실패하면 진행을 멈춘다. false면 장식용으로 보고 실패를 기록만 한다.
- 반복 박동이나 입자처럼 끝나지 않는 연출은 parallel로 둔다.

### 스케일 전환 (STEP 04-A)
- motion_link가 scene Edge를 다음 명령으로 바꾼다.
  1. `actor_move_to_checkpoint`(pre_checkpoint_id, 있을 때)
  2. `scale_change` `{target, level, scene_id, checkpoint_id, duration, wait: true}`
  3. `actor_move_to_checkpoint`(Edge checkpoint_id, 전환 위치와 다를 때)
- JS `js/scale/scale-manager.js`가 페이드 → 장면 교체 → 같은 Actor 배치(표시 크기만 장면 값으로) → 카메라 순으로 실행한다.
- 유지되는 것: 학습 세션, 노드, Actor ID, biological_state, 정답·오답 기록, 진행. 학습 상태는 Python에 있다.
- 기다린 명령이 취소되면 같은 묶음의 나머지 명령(예: 이동 뒤 전환)은 실행하지 않는다. 결과는 cancelled → 재시도·복구
- 복구할 Checkpoint가 다른 장면에 있으면 그 장면으로 먼저 즉시 전환한다.
- 일시정지 중에는 전환 단계 사이에서 기다리고, 일시정지 중에 시작된 이동은 멈춘 채로 시작한다.

### 진행과 이동 (lesson.py)
1. JS가 `lesson.submit(text)`를 부르면 Python이 판정한다.
   - 오답이면 현재 노드와 Actor 위치를 그대로 둔다.
   - 정답이면 이동 명령(`actor_move_to_checkpoint` 또는 `actor_place_at_checkpoint`, `wait: true`)을 돌려준다. 이때 규칙 엔진은 `moving` 상태다.
2. JS가 이동을 실행한다. 끝나면 `lesson.arrived(status)`를 부른다.
   - `arrived` 또는 `completed`: `game.arrive()` → Edge 이벤트 → 노드 이벤트 → 완료 검사
   - `failed` 또는 `cancelled`: 규칙 엔진은 `moving` 상태로 남는다.
     - `lesson.retry()`: 같은 이동을 다시 한다.
     - `lesson.recover()`: 마지막 정상 노드와 그 Checkpoint로 되돌린다.
   - 시각적 이동이 실패하면 학습을 진행 처리하지 않는다.
3. 순환
   - `laps`: 이미 지난 Edge를 다시 지난 횟수(순환 이동 횟수)
   - `visits`: 노드 방문 횟수
   - 둘을 따로 센다.
4. 진행률
   - 진행률 = 완료한 노드 수 / (완료한 노드 수 + 현재 노드에서 완료 노드까지 최소 Edge 수)
   - 고르지 않은 분기 경로는 분모에 들어가지 않는다.

### 기록 (record_engine.make_record_v2)
- 필드: session_id, content_id, content_version, learning_mode, start_time, end_time, active_learning_time, correct_count, wrong_count, first_attempt_correct_count, question_count, hint_count, completed_nodes, attempted_answers, completion_status, wrong_nodes
- 정답률 정의
  - **전체 시도 정답률** = 정답 제출 수 / (정답 제출 수 + 오답 제출 수). 빈 입력은 세지 않는다.
  - **첫 시도 정답률** = 오답 없이 맞힌 문제 수 / 맞힌 문제 수
    - `revisit: review` 노드를 다시 맞힌 것은 분모와 분자에서 뺀다.
    - 힌트를 봤어도 오답이 없으면 첫 시도로 센다. 힌트 사용은 따로 기록한다.
    - 이동 실패를 복구한 뒤 같은 문제를 다시 맞히면 새 문제로 센다.
- `active_learning_time`: 일시정지와 탭이 비활성인 시간을 뺀 학습 시간
- 저장
  - LocalStorage 키 `nurseflow.records.v2`, 최대 500개
  - v0.1 기록(`flowengine.records.v1`)은 읽기만 한다. CSV로 내보낼 때 `from_v1()`이 v2 열에 맞춘다.

### 3D 연결 검증 (JS, 불러올 때)
- 오류
  - Node ID·Edge ID 중복
  - 없는 해부학 구조, Anchor, Path, Checkpoint, Actor
  - `move` Edge인데 Path와 Checkpoint가 모두 없음
  - `scene` Edge의 없는 스케일 장면, 수준 불일치, 없는 Checkpoint(pre_checkpoint_id, scale.checkpoint_id)
  - scene 이벤트의 없는 Actor
- 경고
  - 모델이 없는(MISSING) 구조
  - 노드는 VERIFIED인데 경로는 검증되지 않음
- 규칙 검증(Python `content_loader`): 시작 노드, 정답, 완료 조건, 순환 경고, 지원하지 않는 이벤트·전환·검증 상태·버전
- 오류가 하나라도 있으면 그 콘텐츠는 시작하지 않는다. 엔진과 다른 콘텐츠는 계속 쓸 수 있다.

## 7. 애니메이션 데이터 (STEP 04-B)
파일은 `content/animations/*.json`이다. JS `js/animation/animation-kit.js`가 불러온다. 학습 콘텐츠는 `scene.animations`(파일 경로)와 `scene.start_scale`(시작 장면)로 연결한다.

### 단위
- 시간은 ms다. `keyframes[].time`은 재생시간에 대한 비율(0~1)이다.
- 위치는 m, 회전은 도(°), Morph 가중치는 0~1, 관 반지름은 배율(1 = 기준)이다.
- 개념 모델의 시간·크기·배율은 교육용 값이다. 실제 생리 수치가 아니며, 파일의 `notes`·`verification_status`에 그렇게 적는다.

### 최상위
| 키 | 설명 |
|---|---|
| groups | 개념·시험 모델 정의 (`concept-model-builder.js`): `{group_id, origin, backdrop, verification_status, objects: [{id, shape: ellipsoid\|sphere\|leaflets\|tube\|box, morphs, logical_id, …}]}` |
| animations | 애니메이션 정의 (아래) |
| structures | 구조 상태 정의 (판막·혈관 등) |
| timelines | 타임라인 정의 |
| transitions | 모델 전환 정의 `{logical_id, variants: {상태: 객체 ID}, initial}` |
| phases | (선택) 단계 표시 정보: 이름, 심방·심실 상태, 판막, 혈액 이동, 압력 관계, 심음, 강의 근거 쪽, `visual_state`, `end_state` |
| motion | (선택) 이 장면의 경로·Actor (MOTION_DATA_SPEC 형식) |
| scale_scene | (선택) 스케일 장면 등록 정보 (Play에서 `start_scale`로 전환) |

### animations[]
```json
{ "animation_id": "cc.lv.contract", "target_id": "cc.lv", "animation_type": "morph", "morph_target": "contract",
  "duration_ms": 700, "loop": false, "playback_rate": 1, "easing": "ease_in_out",
  "keyframes": [{ "time": 0, "value": 0 }, { "time": 1, "value": 1 }],
  "initial_state": null, "final_state": null, "restore_on_cancel": true,
  "verification_status": "CONCEPTUAL", "source": "", "notes": "" }
```
| animation_type | value 형식 | 대상 |
|---|---|---|
| transform | `{position:[m], rotation:[도], scale:배 또는 [x,y,z]}` | 레지스트리 객체 |
| morph | 숫자(`morph_target` 가중치) 또는 `{이름: 가중치}`(혼합) | Morph Target이 있는 Mesh |
| clip | (없음) `clip_name`의 GLB AnimationClip 시간을 직접 맞춘다 | GLB 모델 루트 ID |
| material | `{color:'#rrggbb', opacity, highlight}` | material-controller 상태 층 |
| visibility | `{opacity, visible}` | 등장·사라짐 |
| deform | 숫자(관 반지름 배율) | deformation-controller 관 |
| procedural | `procedure`: `pulse`(크기 맥동), `morph_cycle`, `deform_cycle`. `params.period_ms` 등 | 반복 장식 |

- `loop`: `false` 또는 0이면 한 번만, 숫자면 그만큼 더 반복, `true`면 끝없이 반복한다.
- 같은 animation_id를 다시 재생하면 이전 재생은 `cancelled(replaced)`로 끝난다. 그래서 반복이 쌓이지 않는다.
- `restore_on_cancel`(기본 true): 취소·정지하면 시작 전 상태(Transform, Morph, 재질 상태 층, 반지름)로 되돌린다.
- 대상 객체가 사라지면 그 재생은 `failed`가 된다.

### structures[] (구조 상태)
```json
{ "structure_id": "valve.mitral", "states": ["CLOSED", "OPENING", "OPEN", "CLOSING"], "initial": "CLOSED",
  "transitions": { "CLOSED->OPEN": { "via": "OPENING", "animation": "valve.mitral.open" } },
  "indicators": [{ "target": "cv.valve.mitral", "state_colors": { "OPEN": "#3cb371", "CLOSED": "#8a8f9c" } }] }
```
- 전환 중에는 `via` 상태(예: OPENING)를 보여 준다. 애니메이션이 끝나면 목표 상태가 된다.
- 전환이 취소되면 이전 상태로 돌아간다.
- `indicators`는 상태를 색으로 표시한다. 실제 모델(BodyParts3D 판막)은 움직일 수 없어 이 표시만 한다. 이 색을 판막이 실제로 움직이는 모습이라고 설명하지 않는다.

### timelines[]
| 단계 type | 필드 | 뜻 |
|---|---|---|
| animation | animation_id, wait(기본 true), speed, loop | 애니메이션 재생. `wait:false`면 기다리지 않는다(Non-blocking 장식) |
| state | set: {구조ID: 상태}, wait, instant | 구조 상태 바꾸기 |
| command | command, wait, through: [구조ID] | 명령 실행(Actor 이동 등). `through`의 구조가 하나라도 OPEN이 아니면 실행하지 않고 실패한다(닫힌 판막 통과 방지) |
| delay | ms | 지연 |
| parallel / sequence | steps | 동시에 / 순서대로 |
| repeat | count, steps | 반복 |
| if | when {structure, equals} 또는 {phase, equals}, then, else | 보이는 상태 조건. 학습 규칙 조건은 Python edge condition을 쓴다 |
| marker | name, phase, label | 중간 이벤트(화면 표시) |

- `blocking: true` 타임라인은 끝까지 기다린다. 실패·취소되면 결과가 그대로 돌아간다.
- `restore_on_cancel`(기본 true): 실패·취소되면 시작 전 구조 상태로 되돌린다.
- 일시정지(`pauseAll`) 중에는 지연과 애니메이션이 모두 멈춘다. `cancelAll` 뒤에는 남은 단계를 실행하지 않는다(session).

### 학습 콘텐츠와 연결
- **Edge `timeline_id`**
  - 정답이면 motion_link가 이동 명령 뒤에 `{action: 'timeline_play', target, wait: true}`를 붙인다.
  - JS는 타임라인이 끝나야 `lesson.arrived('completed')`를 부른다.
  - 실패하거나 취소되면 진행하지 않는다. 다음 단계는 재시도(`retry`)나 복구(`recover`)다.
- **Node `visual_state`**: `{구조ID: 상태}`. `lesson.recover`가 이 값을 돌려주고, JS는 그 단계의 모양(판막·형태·Actor 위치)으로 즉시 맞춘다.
- **최상위 `initial_visual_state`, `variable_labels`**: 시작·재시작 때의 구조 상태, 화면 변수 이름
- **Non-blocking 장식**
  - 노드 이벤트 `{type:'scene', mode:'parallel', command:{action:'animation_play', …}}`를 쓰거나, 타임라인 안에서 `wait:false`로 넣는다.
  - 끝나지 않아도 학습은 진행된다.

### 애니메이션 명령 (Python `scene_commands.ANIMATION`, JS `animation-commands.js`)
- 명령 목록: `animation_play|pause|resume|stop|seek|set_speed|set_loop|set_weight`, `morph_set_value`, `morph_transition`, `timeline_play|pause|resume|cancel`, `set_biological_visual_state`, `model_transition`
- Python은 `set_animations()`로 받은 ID 목록을 보고 검사한다. JS도 실행 전에 다시 검사한다.
- 잘못된 명령은 실패 결과만 남긴다. 다음 명령은 계속 실행한다.

### 변형과 경로·Anchor
- Object-local Anchor와 `object_local` 경로 점은 객체 Transform만 따라간다. Morph로 바뀐 Mesh 모양은 따라가지 않는다.
- 변형을 따라가야 하는 점은 `{space:'mesh_vertex', object_id, vertex_index}`로 적는다. Morph 가중치가 바뀌면 곡선을 다시 계산한다.
- 혈관 수축·확장(deform)은 중심선을 유지하고 반지름만 바꾼다. 같은 중심선 위의 경로와 Actor는 그대로다.

## 8. 생리 상태 모델 (STEP 04-C)
교육용 계산·단순화 모델이다. 실제 환자의 생리 반응을 예측하지 않는다. 기준 파일: `content/physiology/cardiovascular-model.json`(생성기 `tools/content/make_physiology_model.py`). 엔진: `py/biological_state.py`, `formula_engine.py`, `causal_engine.py`, `feedback_engine.py`, `scenario_engine.py`, `physiology_commands.py`.

### 8.1 변수 (`variables`)
| 필드 | 뜻 |
|---|---|
| `variable_id`, `name_ko`, `name_en` | ID와 이름 |
| `data_type` | `number`(수치), `computed`(계산 결과, 공식만 씀), `relative`(상대 단계 -2~2), `activation`(ACTIVE/INACTIVE), `boolean`, `category` |
| `unit`, `baseline`, `allowed_range` | 단위, 기준값, 입력 검사 범위(정상 범위가 아님) |
| `normal_range` | 참고 범위 (표시용) |
| `source`, `verification_status` | 근거(강의 쪽 번호·공개 자료)와 상태: `LECTURE_CHECKED`, `PUBLIC_REFERENCE`, `EDUCATIONAL_VALUE`, `CONCEPTUAL`, `PENDING_REVIEW`, `TECH_TESTED`, `NEEDS_*_REVIEW`, `EXPERT_REVIEWED`(사람만) |
| `value_kind` | `input`, `calculated`, `derived`(다른 기준값에서 유도), `relative`, `activation` |

- 상대 단계: -2 크게 감소, -1 감소, 0 기준, 1 증가, 2 크게 증가, `UNKNOWN`(판단 불가), `MIXED`(반대 원인).
- 수치 변수도 `trend`(방향 단계)를 가진다. 인과관계는 크기 근거가 없으면 숫자를 바꾸지 않고 `trend`만 바꾼다.

### 8.2 공식 (`formulas`)
`{formula_id, output, function, inputs: {매개변수: 변수}, input_units, output_unit, round, mode_group, mode, run, source}`
- `function`은 허용 목록만: `cardiac_output`(HR × SV ÷ 1000), `stroke_volume`, `ejection_fraction`, `pulse_pressure`, `map_estimate`(DBP + PP/3), `map_hemodynamic`(CO × SVR + CVP), `svr_from_map_co`. 문자열 수식은 없다.
- 같은 결과를 내는 공식은 `mode_group`으로 묶고 하나만 켠다(`formula_modes`). MAP: `pressure_estimate` / `hemodynamic`.
- `run: "baseline"`: 기준값 유도 전용(예: SVR = MAP ÷ CO).
- 오류: 입력 누락, 숫자 아님·NaN·무한대, 단위 불일치, 0으로 나누기, 음수 용적(ESV > EDV), 비정상 관계(SBP < DBP), 순환 의존성.

### 8.3 인과관계 (`causal`)
`{causal_id, source_variable, target_variable, direction: increase|decrease, relationship_type, conditions, threshold, delay, priority, dominant, mechanism, timescale, out_of_range, magnitude, source, verification_status, notes}`
- `relationship_type`: positive, negative, activation, inhibition, conditional, threshold, multi_condition, parallel, formula_direction.
- `conditions`: `[{var, op, level}]`(상대 단계) 또는 `[{var, op, value}]`(값). 맞지 않으면 적용하지 않고, `out_of_range: "unknown"`이면 결과를 `UNKNOWN`으로.
- `threshold`: `{var, op, value}` — 값이 역치를 넘을 때만.
- `delay`: 물리 시간 단위(정수). 같은 시간에 바뀌는 변수는 병렬 반응이다.
- 결합 정책: 같은 방향 원인은 가장 큰 단계 하나(더하지 않음). 반대 방향은 `dominant`인 최고 우선 관계가 있을 때만 그쪽, 아니면 `MIXED`(더 전하지 않음).
- 일반 인과관계 그래프는 순환이 없어야 한다. 되먹임은 8.4로 정의한다.
- `mechanism`: 실행 때 넘기는 기전 목록에 있는 관계만 적용한다(`core`도 명시). 학습 단계를 하나씩 보여 줄 때 쓴다.

### 8.4 되먹임 (`feedback`)
`{loop_id, loop_type: negative|positive, sensed_variable, setpoint: {level}|{range}, sensor_variable, sensor_direction, mechanism, also_mechanisms, delay, timescale, max_iterations(1~50), limits: [{when, cap_level, reason}], stop: [조건]}`
- 한 번 부를 때 한 단계: 설정점에서 벗어난 정도 → 수용체 → 인과 전파 → 감지 변수의 회복(또는 강화) 방향 기록.
- 끝: `within_setpoint`, `plateau`(변화 없음·제한), `max_iterations`, `stop_condition`, `undetermined`. 여러 고리는 물리 시간 순서로 번갈아(결정적) 실행하고 총 반복 수를 제한한다.
- `limits`: 원인이 남아 있으면 감지 변수가 기준까지 가지 못한다(무조건 정상화하지 않음).

### 8.5 수용체·신호·시각 바인딩·시나리오
- `receptors`: `{receptor_id, variable(activation), ligand, anatomical_location, target_variables, downstream_effects, mechanisms, source}`.
- `signals`: `{signal_id, signal_type(neural_afferent|neural_efferent|hormone|enzyme|neurotransmitter|paracrine|electrical), source_structure, target_structure, path_id, from_checkpoint, to_checkpoint, signal_direction, actor_id, receptor_id, visual_style, educational_scale, duration_ms}`.
- `visual_bindings`(상태 → 시각, 한 방향): `animation_speed`(mode ratio|level|auto, map, weight_variable, weight_map), `morph`, `structure_state`, `material`, `signal`(when: change|increase|decrease). 명령은 Python이 만들고 JS command-runner가 실행한다.
- `scenarios`: `{scenario_id, initial_state, trigger, available_mechanisms, expected_response, learning_objectives, completion_condition, source, limitations}`.

### 8.6 학습 콘텐츠 연결 (version 2 확장)
- 콘텐츠 최상위 `physiology`: `{model, context, scenario, monitor, graph, experiment: {inputs, outputs, note}, observe: {scenarios, loops}, mechanism_note}`.
- Edge `physiology`: `{"ops": [...]}` — 정답 뒤 생리 변화. op: `causal_apply{changes, mechanisms}`, `feedback_step{loop_id}`, `feedback_run{loop_ids}`, `signal_emit`, `receptor_activate`, `state_set`, `state_update`, `scenario_start`, `set_formula_mode`.
  - 실행 흐름: 정답 → `begin`(확정 전 계산, 시각 명령을 이동 묶음에 넣음) → 필수 명령 완료 → `lesson.arrived` → `commit`. 실패·취소·복구 → `rollback`(이전 정상 상태). 같은 Edge 방문은 한 번만 확정한다.
- Edge `physiology_hide`: 암기·추론 모드에서 제출 전 상태 모니터가 숨길 변수.
- 물질 이동 Actor 없이 상태만 바뀌는 단계는 `transition_type: "jump"`로 쓴다.
- 문맥: `mechanism`(학습, 정답으로만 바뀜) · `experiment`(자유 실험) · `observe`(자동 관찰). 상태·기록을 따로 둔다.


## 9. 입자·에셋 스트리밍·품질 (STEP 04-D)
입자는 화면 표현이다. 입자 수·크기·속도는 실제 세포 수·농도·유속이 아니다. 움직임은 교육용 연출이며 유체역학·화학 반응·분자 동역학을 계산하지 않는다.

### 9.1 Hero Actor와 배경 입자
| | Hero Actor (`js/motion/actor-manager.js`) | 배경 입자 (`js/particles/`) |
|---|---|---|
| 역할 | 학습자가 따라가는 핵심 객체 | 주변 혈액·세포·분자 |
| 등록 | Object Registry `type: actor` (선택·스냅샷·Python) | 등록하지 않음 (슬롯 번호만) |
| 학습 연결 | Checkpoint, 카메라 추적, `lesson.arrived` | 없음. 지우거나 품질 0이어도 학습 결과 같음 |
| 렌더링 | Mesh 하나씩 | InstancedMesh(형태 관찰) 또는 Points(분자·신호), 종류마다 Draw Call 1 |

### 9.2 입자 데이터 (`*.particles.json`, 개념 장면의 `particles` 블록)
```json
{ "particle_types": { "<이름>": { "render": "mesh|points", "model": "rbc|wbc|platelet|...", "size": 0.004, "color": "#rrggbb",
                                  "states": { "<시각 상태>": "#rrggbb" }, "orient": "tangent", "selectable": false } },
  "emitters": [ { "emitter_id": "em.x", "particle_type": "red_blood_cell",
                  "emitter_type": "point|area|volume|path|surface|burst|continuous", "mode": "burst|continuous",
                  "path_id": "..." , "paths": [{ "path_id": "...", "weight": 1 }],
                  "source": [x,y,z] | {"anchor_id"} | {"space":"object_local", ...}, "source_anchor": "...", "source_object": "<객체 ID>",
                  "target": [x,y,z], "target_anchor": "...", "size": [w,h,d], "radius": 0.01,
                  "emission_rate": 10, "burst_count": 25, "max_particles": 200, "lifetime": [min, max], "speed": [min, max],
                  "direction": [x,y,z], "spread": 0.3, "scale": 1, "rate_scale": 1, "initial_state": "oxygenated", "density_scaled": true,
                  "spawn_condition": "start|manual", "stop_condition": { "after_s": 1 } | { "after_count": 120 },
                  "motion": { "mode": "path|directional|wander|seek|diffuse|disperse|still", "end": "die|stop|loop|branch|bind",
                              "next": { "<경로>": [{ "path_id": "...", "weight": 1 }] }, "state_on_path": { "<경로>": "<상태>" },
                              "offset_radius": 0.004, "start_progress": 0, "spread_along": true, "target": [x,y,z], "targets": [[x,y,z], ...],
                              "target_radius": 0.05, "bounds": { "min": [..], "max": [..] }, "wander_radius": 0.03, "center": [x,y,z], "jitter": 0.02 } } ] }
```
- 기본 입자 종류(16): red_blood_cell, white_blood_cell, platelet, lymph, oxygen, carbon_dioxide, nutrient, water, electrolyte, hormone, neurotransmitter, enzyme, antigen, antibody, drug, custom. 장면 데이터가 크기·색을 바꿀 수 있고, 장면을 정리하면 기본값으로 돌아간다.
- `emitter_type`의 point·area·volume·path·surface는 생성 위치(모양), burst·continuous는 생성 방식이다. 둘을 함께 쓰려면 모양 + `mode`.
- 경로는 기존 Path Engine을 쓴다(128점 표본표). 검증 상태는 경로 데이터의 것을 그대로 따른다. 내강 모델이 없는 혈관 경로를 검증된 혈류 경로로 표시하지 않는다.
- 무작위 움직임은 Seed(`createParticleEngine({seed})`)로 재현할 수 있다.

### 9.3 입자 명령 (command-runner, Python `scene_commands.PARTICLE`이 먼저 검사)
| action | 필드 | 뜻 |
|---|---|---|
| `particle_spawn` | `particle_type`, `count`(1~5000), `path_id` 또는 `position`, `motion`, `particle_id`(1개일 때), `lifetime`, `speed`, `state` | 입자 만들기 |
| `particle_remove` | `target`(입자 ID 또는 Emitter ID) | 지우기 (Emitter면 Emitter째) |
| `emitter_start` / `emitter_stop` / `emitter_pause` | `target`, (`clear`) | Emitter 상태 |
| `emitter_set_rate` | `target`, `value`(초당 개수) 또는 `scale`(배율) | 발생량. 생리 바인딩은 `scale`만 쓴다 |
| `particle_set_state` | `target`(Emitter 또는 종류), `value`(시각 상태) | 색 상태 (예: oxygenated) |
| `particle_set_path` | `target`, `path_id` | Emitter 경로 바꾸기 |
| `particle_clear` | (`target`) | 전체·Emitter·종류별 정리 |
| `particle_quality` | `value`: low, medium, high, ultra, auto | 그래픽 품질 |

### 9.4 생리 상태 → 입자 (`visual_bindings`의 `kind: "particles"`)
`{binding_id, variable, kind: "particles", target: <emitter_id>, map: {"-2": 0, ..., "2": 2}}` → `emitter_set_rate {target, scale}`.
- Python은 단계에 따른 배율만 정한다. 입자 개수·그래픽 품질 배율(density)은 JS가 곱하며 Python 상태에 들어가지 않는다.

### 9.5 에셋 매니페스트 (`content/assets/manifest.json`, 생성기 `tools/content/make_asset_manifest.py`)
`{asset_id, url(상대 경로), anatomical_system[](11개 계통 ID), anatomical_ids[], scale_level(body|organ|tissue|cell|molecule), lod_group, lod_level, file_size, triangles, dependencies[], load_priority(1 높음~5 낮음, 미리 불러오기 9), source, source_category, license, license_file, attribution, coordinate_system(bp3d|z-anatomy-aligned|concept), verification_status, anatomy_review_status, sha256}`
- 해부학 개념 ID와 자산 ID를 나눈다. 한 구조 → 여러 자산, 한 자산 → 여러 구조.
- `lod_groups`에는 실제 파일이 있는 수준만 적는다. LOD 파일은 그룹 ID로 레지스트리에 등록되어 노드 ID가 같다.
- 배포할 수 없는 자산(NC, 원본, 라이선스 미확인)은 넣지 않는다.

### 9.6 그래픽 품질
| 항목 | Low | Medium | High | Ultra |
|---|---|---|---|---|
| 픽셀 비율 상한 | 1 | 1.25 | 1.5 | 2 |
| 배경 입자 배율 / 최대 | 0.25 / 800 | 0.5 / 2,000 | 1 / 5,000 | 1.5 / 10,000 |
| LOD 거리 배율 | 0.6 | 0.8 | 1 | 1.4 |
| 모델 동시 로딩 | 1 | 2 | 3 | 4 |
| 그림자·후처리 | 없음(엔진에 없음) | 〃 | 〃 | 〃 |
- Auto: 2초 단위 평균 프레임 간격과 처리 시간으로 판단한다. 내릴 때 2구간, 올릴 때 5구간 연속 조건. 바꾼 뒤 4초 유지, 올렸다 곧 내려가면 60초 동안 올리지 않는다. 창이 숨겨졌거나 간격이 고르게 묶여 있고(외부 제한) 처리 시간이 짧으면 내리지 않는다. Ultra는 직접 고를 때만.
- 품질은 화면 표현만 바꾼다. 학습 구조·Hero Actor·핵심 설명·Python 상태는 그대로다.


## 10. 전신 해부학 Registry (STEP 05-A)
기준 위치: `content/anatomy/registry/`. 만드는 도구: `tools/anatomy/`(개발 도구). 3D 모델 목록(`content/assets/manifest.json`)과 다르다.

### 10.1 개념 (`concepts/<계통>.json`)
파일마다 `defaults`(생략된 필드의 기본값)와 `concepts`가 있다. 읽을 때 defaults를 먼저 채운다.

| 필드 | 뜻 |
|---|---|
| `anatomical_id` | 내부 ID. 기존 `cv.*`·`reg.*` 유지, 새 ID `ana.<슬러그>` |
| `name_ko`, `name_en`, `name_latin`, `synonyms_ko`, `synonyms_en`, `synonyms_en_related`, `abbreviations` | 이름·동의어 |
| `answer_synonyms_ko` | 학습 정답 허용(콘텐츠 accepted_answers). 검색 동의어와 다르다 |
| `fma_id`, `fma_ids_all`, `uberon_id`, `external_ids{cl, go}` | 외부 ID(원본에 있는 것만) |
| `definition_en` | Uberon 정의(앞부분) |
| `anatomical_systems`, `system_source` | 11개 계통 ID(여러 개 가능), 근거 |
| `anatomical_region`, `region_source` | 영역(whole_body, head, face, neck, chest, abdomen, pelvis, back, vertebral_column, shoulder, upper_arm, forearm, hand, hip, thigh, lower_leg, foot), 근거(ONTOLOGY_HIERARCHY/NAME_RULE) |
| `anatomical_level`, `level_source` | BODY, REGION, ORGAN, ORGAN_PART, TISSUE, FUNCTIONAL_UNIT, CELL, ORGANELLE, MOLECULAR, UNKNOWN |
| `laterality`, `laterality_source` | LEFT, RIGHT, BILATERAL, MIDLINE, NOT_APPLICABLE, UNKNOWN |
| `sex_specificity`, `developmental_stage` | MALE/FEMALE/UNSPECIFIED, DEVELOPMENTAL/ADULT_OR_UNSPECIFIED |
| `is_a_ids`, `parent_ids`(PART_OF), `child_ids`, `relationship_ids` | 계층·관계 |
| `asset_ids`, `asset_nodes[{asset_id, node, how}]` | 모델 연결(how: BP3D_PART_CONCEPT, Z_ANATOMY_NODE_NAME, LEGACY_REGISTRY, CONCEPT_MODEL, CONTAINED_IN_ASSET) |
| `functional_unit_ids`, `related_mechanisms`, `source_ids` | 기능 단위, 기전, 출처 |
| `terminology_status` | LECTURE_SEEN, PROJECT_CONTENT, AI_DRAFT, TRANSLATION_NEEDED |
| `model_status`, `model_sources` | MISSING, UNKNOWN, SOURCE_AVAILABLE, SOURCE_DOWNLOADED, CONVERSION_PENDING, CONVERTED, INTEGRATED, CONCEPTUAL / 근거(bp3d element 수, z_anatomy 후보, hra_reference_organ, parts_with_models, subtypes_with_models, integrated_via) |
| `verification_status`, `notes` | 의학적 검증과 따로 |

### 10.2 관계 (`relationships/edges.json`)
`[출발 ID, 유형, 도착 ID, 출처]`. 유형: IS_A, PART_OF, HAS_PART, CONNECTED_TO, CONTINUOUS_WITH, ADJACENT_TO, LOCATED_IN, SUPPLIED_BY, DRAINED_BY, INNERVATED_BY, ARTICULATES_WITH, ATTACHES_TO, CONTAINS, COMPOSED_OF.
- IS_A와 PART_OF를 섞지 않는다. 위치 관계는 이동 경로가 아니다. 해부학 연결과 생리 인과(8장)는 다르다.

### 10.3 기타
- `mappings/id_map.json`: 외부 키 → anatomical_id(고정), `deprecated`
- `mappings/legacy.json`: 기존 ID 이전 표
- `mappings/fma_uberon.json`, `hra.json`, `z_anatomy.json`: 공급원별 연결
- `terminology/ko.json`: 한글 용어와 근거
- `mechanisms/requirements.json`: 기전별 필요 구조(용어 자동 연결)·상태 변수·쪽 번호
- `coverage/coverage.json`, `validation.json`, `requirements-report.json`: 현황·검사·Resolver 결과
- `search-index/meta.json` + `index-<계통>.json`: 필드 `id, ko, ko_alt, en, en_alt, fma, uberon, cl, systems, regions, level, lat, sex, model, parent, parent_en, assets`


## 11. 해부 연결망 (STEP 05-D)

해부 연결망은 Registry(개념)와 별개인 **관계 그래프**다. 원본은 두 가지다.
- **교재·강의 연결망:** `tools/anatomy/connectivity/curated_networks.json`. 직접 작성했고, 쪽·그림 근거가 있다.
- **Uberon 공식 관계:** 혈관 분지·합류·공급·배액, 신경 지배, 근육 부착, 관 흐름.

`tools/anatomy/make_connectivity.py`가 `content/anatomy/connectivity/`를 만든다. 이 파일들은 직접 고치지 않는다.

### 11.1 관계(Edge)

| 필드 | 뜻 |
|---|---|
| `edge_id` | `e.00001` 형식 |
| `source_anatomical_id`, `target_anatomical_id` | Registry ID. 없으면 `cx.<이름>` 논리 노드 |
| `relationship_type` | 요구서 10장의 관계 이름(BLOOD_FLOW_TO, BRANCHES_INTO, SUPPLIES, INNERVATES, SIGNAL_TO, DIFFUSES_ACROSS, ORIGIN_ATTACHMENT …)과 SPERM_FLOW_TO·OOCYTE_FLOW_TO(확장) |
| `relationship_class` | structural · vascular_flow · vascular_function · neural_signal · neural_function · flow · exchange · cellular · molecular · functional · musculoskeletal |
| `network_type` | CARDIOVASCULAR · RESPIRATORY · DIGESTIVE · URINARY · LYMPHATIC · IMMUNE · NEURAL · ENDOCRINE · MUSCULOSKELETAL · REPRODUCTIVE · EXCHANGE · STRUCTURAL |
| `direction` | FORWARD · BIDIRECTIONAL(교환 인터페이스) · UNDIRECTED(연속·연결) |
| `accepted_entity_types` | 이동 대상. 예: blood, air, urine, lymph, action potential, hormone, monosaccharide |
| `source_port_id`, `target_port_id` | Port |
| `path_id` | 실제 3D 경로가 있을 때 |
| `gate_id`, `required_conditions`, `blocking_conditions` | 통과 조건 |
| `scale_transition` | `{micro_scenes, kind: INDEPENDENT_MICRO_SCENE}` |
| `source`, `source_reference_ids` | 출처와 근거. 근거는 `[별칭, 쪽·그림]`, 별칭은 `tools/references/evidence_src.json` |
| `verification_status` | TEXTBOOK_CHECKED · LECTURE_CHECKED · SOURCE_FOUND(Uberon) · SOURCE_INSUFFICIENT |
| `geometry_status` | GEOMETRY_CHECKED · APPROXIMATE_PATH · MODEL_AVAILABLE · CONCEPTUAL_PATH · LOGICAL_ONLY · NOT_A_PATH |
| `limitations` | 한계 설명 |

- **구조 관계는 이동 경로가 아니다:** IS_A·PART_OF·LOCATED_IN·ADJACENT_TO와 신경·뼈의 "가지" 관계(structural)는 Route Finder 그래프에 넣지 않는다.
- **기능 관계도 이동 경로가 아니다:** SUPPLIES·DRAINS·INNERVATES는 기능 관계이며 이동 경로와 따로 둔다.
- **SUPERSEDED:** 교재 연결망이 같은 구간을 더 자세히 정의하면, Uberon 흐름 관계는 `superseded_by_curated`로 표시하고 탐색에서 뺀다.

### 11.2 Port · Junction · Gate · Interface · 병태

- **Port**(`ports/ports.json`): `port_id = <anatomical_id>.<in|out>.<매체>`
  - `port_type`: BLOOD · AIRWAY · DIGESTIVE · URINE · LYMPH · DUCT · SECRETION_DUCT · EXCHANGE
  - `anchor_id`: 기존 경로 Checkpoint. 없으면 `verification_status: LOGICAL_PORT`
- **Junction**(`junctions/junctions.json`): 들어오거나 나가는 흐름이 둘 이상인 노드. BRANCH · MERGE · BRANCH_AND_MERGE
- **Gate**(`gates/gates.json`): `open_condition`, `close_condition`, `allowed_direction`, `accepted_entity_types`, `biological_state_dependencies`, `animation_ids`
  - 개폐 **상태** 모델이다. 실제 판막·조임근의 변형이 아니다.
- **Interface**(`interfaces/interfaces.json`): 교환 경계
  - 필드: `source/target_compartment`, `barrier_structure`(미세 모델 ID), `transport_type`, `accepted_entities`, `blocked_entities`, `direction`, `required_conditions`, `transforms`
  - 같은 정보가 EXCHANGE 관계로도 들어간다.
- **병태**(`pathology/states.json`): `affects: [{kind: edge|interface|node, edge_ids, effect: BLOCK|REDUCED|STAGED}]`
  - 기본값은 꺼짐이다. 정상 그래프를 덮어쓰지 않는다.

### 11.3 실행용 그래프와 Route Finder

- **실행용 그래프:** `runtime/graph.json`
  - 노드: `{id: [이름, 계통, 모델 상태, 좌우, 미세 장면]}`
  - 간선: `[id, 출발, 도착, 관계, 연결망, 매체, path, gate, 검증, 기하, 장면전환, 양방향]`
  - 이동·신호·교환·기능 관계만 넣는다.
- **불러오기:** JS가 `anatomical_graph.load(data)`로 넘긴다.
- **탐색:** `route_finder.find_route(source, target, options)`
  - options: `entity`, `networks`, `relationships`, `closed_gates`, `pathology`, `min_verification`(ANY|SOURCE|LECTURE|EXPERT), `allow_reverse`(조건 설명)
- **규칙:**
  - 반복문 BFS로 찾는다(상태 = 노드 + 운반 매체에 실렸는지).
  - 물질은 교환 인터페이스를 지난 뒤에만 혈액·림프·소변 같은 운반 매체를 따라간다.
  - 역방향은 `allow_reverse`가 있을 때만 쓴다. 양방향 교환 인터페이스는 예외다.
  - 닫힌 Gate와 켜진 병태 BLOCK은 지나지 않는다.
  - 실패하면 `reasons`를 돌려주고 연결을 만들지 않는다.
- **결과:** `nodes`, `names`, `edges`(관계별 검증·기하), `paths_3d`, `edges_without_3d_path`, `gates`, `scale_transitions`, `unverified_edges`, `overall_verification`(가장 약한 구간), `cached`
- **같은 조건이면 캐시 결과를 돌려준다.** 렌더링 프레임마다 부르지 않는다.

### 11.4 Path Composer · 기전 그래프

- **Path Composer**(`js/anatomy/path-composer.js`): 경로 결과를 3D 경로 조각(path) · 논리 조각(logical) · 장면 전환 조각(scene)으로 나눈다.
  - 기존 경로의 `links`로 이어진 경우만 한 조각으로 만든다. 간격을 직선으로 잇지 않는다.
  - 첫 3D 조각은 `actor_set_path` + `actor_move(route, pass_stops)` 명령으로 바꾼다.
- **기전 지식 그래프**(`docs/development/MECHANISM_KNOWLEDGE_GRAPH.json`):
  - 원본: `tools/anatomy/connectivity/mechanisms.json`
  - 검사기: `tools/anatomy/mechanism_resolver.py`. Route Finder로 경로를 실제로 탐색해 판정한다.
  - 판정 종류: READY · PARTIALLY_READY · MISSING_ASSET · MISSING_CONNECTION · MISSING_PATH · MISSING_ANIMATION · MISSING_RULE · INSUFFICIENT_EVIDENCE · BLOCKED

## 12. Atlas 학습 데이터 (STEP 05-E)

`content/anatomy/atlas/learning.json`(생성물, `make_atlas_learning.py`).

| 필드 | 내용 |
|---|---|
| `organs[]` | `ids`(anatomical_id), `location`·`structure`·`function`·`clinical`(자체 작성), `evidence[{alias,page,label}]`, `mechanisms[]`, `micro[]` |
| `groups[]` | 계통 공통 설명(`groups` = anatomical_group) |
| `mechanisms{id}` | `lesson`(있을 때만 학습 가능), `readiness`, `routes`, `micro`, `micro_missing` |
| `pathology_pairs[]` | `normal`·`pathology`(미세 id), `summary`, `changes`, `variables`, `hide_layers`, `evidence` |
| `presets[]` | `layers`, `opacity`, `view`, `direction` |
| `explode_sets[]` | 상위 구조가 없는 분해 묶음(`ids`, `basis`) |
| `quiz` | `structures`(answers), `relations`, `sequences`(`ask` = 물어볼 자리), `functions`, `pathology` |

Atlas URL: `?layers=` `?view=` `?dir=` `?focus=` `?mode=` `?tool=section|dissect|explode|compare|route|view` `?quiz=1` `?route=` `?compare=`.
Play URL 추가: `from=atlas`, `anatomical_id`, `mechanism_id`, `return`(explorer.html 상대 주소만).
퀴즈 API: `anatomy_quiz.load(bank)`, `make({scope,types,count})`, `answer(value)`, `summary()`.

## 13. 시각 데이터 (STEP 05-F)

`content/visual/`: `material-library.json`(rules: scope·match·tissue, materials), `lighting-presets.json`(key·fill·rim·hemi·exposure·ao), `visual-presets.json`(color_mode·lighting·background·ghost·section_cap), `quality-profiles.json`(detail·soft·post·ao·outline·samples·shadows), `camera-presets.json`, `motion-demos.json`(scene, effects: particles·signal·breathe·peristalsis·squeeze·clip).
URL: `?preset=realistic|educational|section|flow|microscopic|molecular|pathology`, `?quality=low|medium|high|ultra|auto`, `?visual=off`.
시각 데이터는 해부 ID·모델·생리 상태·학습 판정을 바꾸지 않는다.

## 14. 용어·경량 콘텐츠 데이터 (STEP 05-G)

- `content/anatomy/terminology/atlas-terms.json` `terms[id]`: `s` 표준 한글 · `t` 교재 용어 · `c` 임상·옛 용어 · `l` 옛 용어들 · `x` 외부 이름 · `cf` 근거가 확인된 이름 · `la` 라틴어 · `las` 라틴어 출처 · `ta98` · `se` 영어 동의어 · `st` 상태들 · `src` 근거 별칭. 검색용이며 학습 정답 허용과 다르다.
- 학습 장면(`content/lessons/flow/*/scene.json`): `assets[].fit.size`·`position`으로 여러 확대 모형을 나란히 놓는다. 경로 점은 `object_local`만 쓴다(좌표를 손으로 적지 않음). 객체 ID는 `자산/노드`(소문자).
- 수업 추가 필드: `mechanism_id, objectives, subjects, limits, required_models, evidence_refs`. 기존 수업에는 없어도 된다.
- 퀴즈 문제: `difficulty` 1~3, 유형 `term`·`system`·`mechanism` 추가, `make({level})`.
- URL: `?term=both|textbook|standard|clinical|english`.

## 15. 문제 종류·병렬·등록 (STEP 06)
- 노드 `question`: `input`(typing·choice·multi·order·pick), `kind`, `choices[{text, correct, why}]`, `items`, `why`, `wrong`. 허용 정답은 choice = 맞는 글자, multi = ` | `, order = ` > `로 이은 글자, pick = anatomical_id. 어긋나면 콘텐츠를 불러오지 않는다.
- 병렬: 갈래끼리 잇는 Edge의 `condition`(아직 안 한 갈래) + 합류 노드 `requires`.
- `physiology.visual_bindings: false`: 생리 계산만 쓰고 시각 바인딩은 뺀다.
- 목록 `content/lessons/index.json`(version 2)은 `content_factory.py register`가 만든다. `playable: false`는 목록에 나오지 않는다.
- 자세한 규격은 `docs/development/FLOW_CONTENT_SPEC.md`.


## 16. 모드별 문제·이어하기·복습 (STEP 07)
- `lesson.reset(mode)`: `guide`·`memory`·`reasoning`. 노드 `variants[mode]`의 칸이 기본 노드 값을 덮는다.
- Edge `pre_timeline_id`: 이동 명령 앞에 기다리는 `timeline_play`를 넣는다.
- `lesson.restore(상태)`·`lesson.jump(노드)`: 저장한 자리·장면으로 간다. 그 자리까지의 길은 Python이 다시 계산한다.
- 오답 복습: `py/review_engine.py`(틀린 문제만, 판정은 같은 허용 정답 비교).
- 진행 저장: LocalStorage `nurseflow.progress.v1`.
