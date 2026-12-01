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

## STEP 07 FINAL

- 과목 9개(조직학·기초간호과학은 아직 콘텐츠가 없어 준비 중). 단원·계통·방식·장면·난이도·완료·즐겨찾기로 거른다. 목록은 매니페스트에서 자동으로 만든다.
- 전역 검색: 이어하기 · 과목 · 오답 · 화면 · ★ 기전 · 기전 · ★ 구조 · 구조 · 개념 모형 · 모형 없음(→ `explorer.html?find=`).
- 오답 노트: 기전·과목·많이 틀림·최근으로 묶고, 복습 이력과 맞힌 문제를 따로 보인다(`nurseflow.review.v1` = `{t, log:[{t, ok}]}`, 예전 숫자 값도 읽는다).
- 기록: 시간·완료·정답률·횟수·맞힘/틀림, CSV·JSON 내려받기. 로그인·클라우드 동기화는 없다(이 브라우저에만 저장).
- 설정: 밝기·품질·화면 방식·자동 카메라·카메라/이동 속도·움직임 줄이기·기본 모드·용어.
