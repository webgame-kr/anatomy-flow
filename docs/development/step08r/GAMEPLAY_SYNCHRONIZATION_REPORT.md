# 게임 진행과 화면 동기화 — STEP 08-R

## 한 Timeline, 세 방식

관찰·가이드·추론·실험은 모두 같은 `steps` 배열과 같은 `go(i)` 함수를 쓴다. 방식이 바꾸는 것은 "단계 사이에서 기다리는 조건"뿐이다.

| 방식 | 다음 단계로 가는 조건 |
|---|---|
| 관찰 | 재생 중이면 장면 준비 뒤 약 7초 |
| 가이드 | `checkpoint` 단계는 Python `mechanism.check` 정답 뒤, 나머지는 관찰과 같음 |
| 추론 | `reason` 단계는 예측 선택 → 같은 단계를 약물 조건으로 다시 보여 줌 → 결과 비교 표시 뒤 |
| 실험 | 자동 진행 없음. 사용자가 단계·조건·약물을 고른다 |

## 순서 보장

1. `go(i)`는 번호표(`S.token`)를 올린다. 이전 단계의 늦은 응답(Python·카메라)은 번호표가 다르면 버린다.
2. Python `mechanism.at(i, 조건)` → 상태·시각 명령을 받는다.
3. 명령(박동 속도·신호)을 엔진 `runner`로 보낸다(장식, 기다리지 않음).
4. 장면을 바꾼다(전신 ↔ 기전 무대는 `veil` 뒤에서). 장면 준비 확인 결과를 `S.lastView`에 남긴다.
5. 설명·배지·변수 칩을 그린다.
6. 할 일(타이핑·예측)을 기다린다.

자동 재생 타이머는 할 일 창이 열려 있으면 넘어가지 않는다.

## 상태와 그림이 어긋나지 않게

- 상태는 매번 기준 상태에서 그 단계까지 다시 계산한다. 앞 단계로 돌아가도 뒤 단계 변화가 남지 않는다(Python 시험).
- 같은 조건이면 박동 애니메이션 속도는 Python 바인딩이 정한 값과 같다. 실제 확인: 심장 단계 정상 1.0 → 약물 0.8, 심박수 기준 → 감소(앱 브라우저, 2026-12-03).
- 기전 무대도 같은 조건 값(`drug`, `block`, Python의 박동 배율 `rate`)을 받는다. 무대가 따로 계산하지 않는다.
- 약물을 바꾸면 Python에 새 약물 연산으로 다시 불러온 뒤 같은 단계를 다시 그린다.

## 엔진에 더한 일반 기능(콘텐츠 하드코딩 없음)

| 파일 | 더한 것 |
|---|---|
| `js/play/play-engine.js` | `engine.tickers`: 같은 렌더링 루프에서 부를 추가 갱신 함수 목록 |
| `js/play/camera-director.js` | `load(content, {config})`: 연출 설정을 직접 넘김, `show(shot)`: 전신 연출 장면 하나를 그대로 보여 줌 |
| `js/play/body-shots.js` | `show(shot, t)` |
| `js/python/py-client.js`·`py-worker.js` | `mechanism.py` 등록, `mechanism.load/at/values/check` 허용, `WORKER_VERSION` 08r-1 |

기존 학습 화면(`play.html`)의 동작은 바꾸지 않았다. 관련 Python 회귀 시험은 통과했다(`test_lesson` 64, `test_physiology_lesson` 62, `test_question_types` 34). 브라우저 회귀(lesson-bot·cinema·ux 시나리오)는 **실행하지 않았다**(PC 부담 때문에 사용자 승인 후 진행).
