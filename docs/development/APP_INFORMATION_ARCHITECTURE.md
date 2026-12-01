# 앱 정보 구조 (STEP 07-A 통합)

| 화면 | 주소 | 데이터 |
|---|---|---|
| 홈 | `index.html#/home` | 이어하기(`nurseflow.progress.v1`)·최근 학습·오답 수(`records.v2`)·과목별 실제 콘텐츠 수 |
| 기전 학습(탐색) | `index.html#/library` | `content/lessons/index.json`(공개 24개), 과목·계통·방식·난이도·완료 거르기 |
| 상세 | `index.html#/lesson/<id>` | 먼저 볼 콘텐츠, 나오는 구조(→ Atlas), 한계, 모드·화면 고르기 |
| 학습 | `play.html?lesson=<id>` | 기존 주소 그대로. 더한 값: `mode` `pace` `autostart=1` `resume=1` `review=노드,노드` |
| Atlas | `explorer.html?...` | 기존 주소 그대로. `?quiz=1` = 문제 풀이 |
| 오답 노트 | `index.html#/wrong` | 기록의 오답. 복습에서 맞히면 `nurseflow.review.v1`에 시각을 적고 목록에서 뺀다(기록은 바꾸지 않음) |
| 학습 기록 | `index.html#/records` | `records.v2`만. 없는 값은 만들지 않는다 |
| 설정 | `index.html#/settings` | 밝기·3D 품질·화면 방식·움직임 줄이기·모드·용어·기록 내보내기 |
| 예전 Sandbox 주소 | `index.html?scene=`·`?simulate=` | `sandbox.html`로 넘김(유지) |
| 개발자 | `sandbox.html`·`network-editor.html`·`coverage.html`·`term-review.html` | 일반 메뉴에 없음 |

PC는 왼쪽 메뉴(접기·펴기), 휴대전화 폭은 아래 메뉴 다섯 개. 학습 화면에는 메뉴가 없고 왼쪽 위 화살표로 상세로 나간다. `js/home.js`·`css/home.css`(옛 홈)는 쓰이지 않아 지웠다.
