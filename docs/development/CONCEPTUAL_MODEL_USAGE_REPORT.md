# 개념 모형 사용 보고 (STEP 06-C)

## 원인

| 가능한 원인 | 결과 |
|---|---|
| 1 콘텐츠가 개념 모형을 직접 참조 | **맞음.** `cv.hemodynamics`·`cv.baroreflex`·`cv.raas`의 `scene.animations`가 `physiology-concept.json`(구·타원체·관)이고 `start_scale`이 `concept.physiology`였다. `cv.cardiac_cycle`은 `cardiac-concept.json`이었다 |
| 2 Asset ID가 갱신되지 않음 | 아님 |
| 3 로딩 실패 뒤 개념 모형 생성 | 아님(대체 코드가 없음) |
| 4 Atlas에서만 실제 모형을 쓸 수 있음 | 아님. 같은 로더·같은 GLB를 쓸 수 있다 |
| 5 Play에서 전신 장면이 초기화되지 않음 | 일부. 전신 무대는 시작과 끼워 넣기(insert)에서만 보이고 곧 개념 장면으로 돌아갔다 |
| 6 카메라 이동 때 전신이 사라짐 | 맞음. `camera-director.enterDetail`이 개념 종류에서 무대를 껐다 |
| 7 06-B 기능이 일부 콘텐츠에만 적용 | 맞음. `make_cinema.py`에서 네 콘텐츠가 `kind: concept`이었다 |
| 8·9 버전·캐시 문제 | 아님. 배포본도 같은 데이터를 쓴다 |

함께 찾은 것: `play-engine.js`가 `sceneInfo`를 한 번만 복사해 늘 비어 있었다. 이 때문에 학습 화면에 모형 출처가 나오지 않았고 `flow_view` 설정이 쓰이지 않았다. 고쳤다.

## 지금 쓰는 개념 모형

| 콘텐츠 | 생성 도형 | 세포 수준 개념 장면 |
|---|---|---|
| cv.blood_circulation | - | micro.pulmonary, micro.membrane, micro.systemic |
| cv.hemodynamics | phy.arteriole | - |
| cv.baroreflex | phy.arteriole | - |
| cv.raas | phy.arteriole | - |

- 장기를 구·타원체·원통으로 만든 것은 0개다. 남은 생성 도형은 세동맥 관 하나다(전신 모형에 세동맥이 없다).
- 혈액량·혈압은 공간에 놓지 않고 화면 칩으로만 보인다.
- 확대 모형(fu.*)은 절차 생성 개념 모형이다. 장기 안의 실제 위치가 아니며 화면에 적는다.
- `physiology-concept.json`·`cardiac-concept.json`은 Sandbox 시험과 명령 시험에만 남겼다.

연출 종류: {'anatomy': 1, 'body': 4, 'models': 19} (body = 실제 전신에서 관찰, anatomy = 실제 경로 이동, models = 전신 → 확대 모형)
