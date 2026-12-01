# 질문 단서 · 3D 복구 · 좁은 화면 수정 (2026-12-02)

개발 PC 헤드리스 Edge(실제 GPU). 커밋·푸시하지 않았다. 홈의 시작 카드와 과목 구조는 그대로다.

## 1. 재현과 원인

`tests/cue-trace.js`로 질문·카메라·장면이 바뀌는 때를 기록했다(수정 전).

| 질문(답) | 질문이 보일 때 장면 |
|---|---|
| RAAS 2: 안지오텐신 I | 콩팥소체(레닌의 장면) |
| RAAS 3: ACE | 혈액(안지오텐신 I의 장면, 간 설명) |
| RAAS 4: 혈관 수축 | 허파 혈관(ACE의 장면) |
| 혈액순환 좌심방 | 폐정맥 |

- 장면 데이터(`content/cinema/lessons.json`)가 **도착한 노드**에만 있었다. 질문에는 장면이 없었다.
- `gameplay-controller.afterArrival`이 도착 즉시 `waiting_input`으로 바꾸고 다음 문항을 그렸다. `camera-director.arrived`는 그 뒤에도 앞 노드의 장면을 이어서 보였다.
- 질문이 현재 구조·다음 목적지·기전 가운데 무엇을 묻는지 구분하는 값이 없었다.

## 2. 고친 것

**문항 단서:** 노드마다 `asks`(next 다음 이동 대상 · here 지금 보는 구조 · mechanism 기전)를 `make_cinema.py`가 만든다. 모드별 문항이 까닭을 물으면 그 모드에서는 mechanism이다. `camera-director.ask()`가 질문 장면을 잡는다.
- next: 지금 자리와 다음 구조가 함께 보이게 + 경로가 있는 이동은 방향 화살촉(`direction-cue.js`, 없는 경로는 그리지 않음). 추론에서는 다음 위치를 가리키지 않는다.
- mechanism: 작용 위치(RAAS: 콩팥 → 간 → 허파 혈관 → 세동맥). 도착 설명은 정답 뒤에만 보인다.
- 입력판의 단서 줄(`#q-cue`): 현재 위치 · 다음 방향 / 작용 위치 / 지금 보는 곳. 정답 가리기를 거친다.
- 흐름: 정답 → 도착 장면·해설(“도착 ○○ · 다음 문제 ▸”) → 질문 장면. 바로 입력하면 건너뛴다. 상태 기계는 바꾸지 않았고 표시 단계 `game.phase`만 더했다.

**3D 시작·전환:** `js/engine/scene-status.js` — 장면 ID마다 request·parse·webgl·mesh·frame과 실패 코드(DOWNLOAD·PARSE·WEBGL_INIT·WEBGL_LOST·MESH_HIDDEN·FRAMING)를 남긴다(`window.__scenes`, 평가 상태의 `scenes`).
- 로더가 받기와 해석을 나눈다(전에는 실패 문구로 추측해 `fail=models`를 “파일 손상”으로 표시했다). 45초 동안 아무것도 안 오면 실패.
- 장면을 바꿀 때 검은 막 대신 직전 그림을 유지하고, 새 장면이 그려지면 걷는다. Atlas에서 다른 장면(새 페이지)으로 갈 때도 직전 그림을 이어 보인다. 첫 로드는 단계 글자.
- 바뀐 뒤 대상이 화면에 있는지 확인하고, 벗어났으면 한 번 다시 맞춘다(사용자가 돌리는 중이면 기록만).
- 8초 넘게 걸리면 “연결이 느립니다(실제 받은 수)”와 다시 시도·계속 기다리기·나가기. 입력·뒤로 가기를 막지 않는다. Atlas의 다시 시도는 실패한 모형만 다시 받는다. 그래픽 끊김은 안내하고 복구되면 사라진다.

**좁은 화면:** 학습은 기전·해설·상태를 탭으로 모아 하나만 열고(탭·✕·Esc·입력 시작으로 닫힘), 순서·정보·설정·종료는 ⋯에 넣었다. Atlas는 보기·숨기기·초기화만 먼저 보이고 나머지는 “고급”, 정보 시트는 42%에서 손잡이로 키운다. 중복 “장기 집중”은 고정 단추 하나로 합쳤다.

**함께 고친 것:** 이전 위치가 앞 선택이 아니라 새 선택을 기억하던 것, 왼콩팥처럼 하위 구조로 갈 때 이전 위치가 남지 않던 것, 고른 뒤 늦게 온 검색 결과가 목록을 다시 열던 것, 아래 메뉴에 가린 단추.

## 3. 수정 파일

새 파일: `js/play/direction-cue.js`, `js/play/panel-dock.js`, `js/engine/scene-status.js`, `js/app/load-notice.js`, `tests/cue-trace.js`, `tools/validation/cdp-journey.mjs`.
고침: `camera-director.js`, `body-shots.js`, `gameplay-controller.js`, `gameplay-ui.js`, `play-engine.js`, `play-main.js`, `mechanism-hud.js`, `scale-manager.js`, `model-loader.js`, `viewport.js`, `anatomy-manager.js`, `anatomy-explorer.js`, `atlas-ui.js`, `atlas-shell.js`, `atlas-search.js`, `info-panel.js`, `demo-storage.js`, `eval-mode.js`, `play.html`, `explorer.html`, `play-skin.css`, `atlas-skin.css`, `app.css`, `make_cinema.py`(→ `content/cinema/lessons.json`), `make_eval.py`, 시험 2개. `gameplay-state.js`는 바꾸지 않았다.

## 4. 검증

실제 입력(`cdp-journey.mjs`: 화면 좌표 클릭·터치, 글자 입력, Enter):

| 경로 | 390px | 1280px |
|---|---|---|
| 홈 → 상세 → 시작, 불러오는 상태 | PASS | PASS |
| RAAS 첫 네 문항의 장면·단서 · 도착 표시 | PASS | PASS |
| 오답 글자 유지 · 같은 장면 · 재입력 | PASS | PASS |
| 혈액순환 완주(폐·조직 모세혈관 거침, 모든 문항 단서, 화살표) | PASS | PASS |
| Atlas 콩팥 → 왼콩팥 → 이전 위치 → 네프론 | PASS | PASS |
| fail=models 다운로드 실패 · 목록으로 | PASS | PASS |
| 느린 응답 안내(실패 아님) · 뒤로 가기 | PASS | PASS |
| 그래픽 끊김 → 복구 → 입력 | PASS | PASS |
| 합계 | 43 / 43 | 43 / 43 |

자동 시험: Python 881, 사용성 91/91, 앱 화면 37/37, 완주 24/24, Atlas·시각 367/368(1건은 문구를 "다운로드 실패"로 바꿔 시험이 맞지 않은 것. 고친 뒤 그 묶음 19/19 → 368), body 47, flagship 58, cinema 36, event 24, 이동·애니메이션·입자·생리·연결망 33·26·41·21·14, 정답 노출 510문제 × 도착·질문 두 때 0건, 누수 증가 0.

전체 83개 묶음은 큰 수정 뒤 한 번 돌렸다. 그 뒤의 작은 수정(도착 보기 시간, 검색 목록, 안내 위치, 추론 모드 단서 종류)은 닿는 묶음만 다시 돌렸다: 실제 입력 43×2, 혈액순환 완주, body 47, flagship 58, cinema 36, 누출(심혈관 4개와 소변 생성) 122문제 0건. 마지막 수정 뒤 사용성·앱·Atlas 전체는 다시 돌리지 않았다.

도중 실패와 처리: body "세동맥" 1건(도착 장면이 끝나기 전에 질문으로 넘어감 → 시간을 늘림), 실제 입력 첫 실행의 실패(질문 글이 장면보다 먼저 나옴, 하위 구조의 이전 위치, 가려진 단추 → 고침).

캡처: `docs/development/cue/`(두 크기, 정상 시작·전환·강제 실패).

## 5. 미확인

- 실제 휴대전화·터치 기기, 실제 한글 입력기, 다른 브라우저(사파리·파이어폭스). 390px는 크기와 터치 이벤트를 흉내 냈다.
- 실제 느린 통신망(응답을 늦추는 흉내만). 45초 무응답 중단은 시험하지 않았다.
- MESH_HIDDEN·FRAMING 복구는 실제로 일어난 적이 없어 복구 동작 자체는 확인하지 못했다(정상 기록만 확인).
- 24개 콘텐츠의 문항 종류는 규칙과 목록으로 정했다. RAAS·혈액순환·소변 생성 밖의 문항 장면은 한 장씩 눈으로 보지 않았다.
- 배포본.
