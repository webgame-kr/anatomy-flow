# Atlas 기능표 (STEP 05-E)

판정은 `tests/atlas-scenarios.js`와 화면 확인 기준이다.

| 요구서 | 기능 | 구현 | 판정 |
|---|---|---|---|
| 6 | 홈·Atlas·학습·개발자 화면 분리 | `home.html`, `explorer.html`, `play.html`, `index.html` | PARTIAL (첫 주소는 Sandbox) |
| 7 | 상단·왼쪽·3D·오른쪽·하단 도구 | `explorer.html`, `css/atlas.css`, `js/atlas/atlas-ui.js` | PASS |
| 8 | 전신·7개 부위·6방향 | 장면 views, 카메라 `bottom` 추가 | PASS (척주는 조합·검색으로) |
| 9 | 11개 계통 | 레이어 16개 | PASS |
| 10 | 계층 트리 | 펼칠 때 생성, 순환 차단 | PASS (부모 하나 기준) |
| 11 | 통합 검색 | `js/atlas/atlas-search.js` | PARTIAL (라틴어 없음) |
| 12 | 선택·강조 | 반투명 뒤 선택, 원본 재질 복구 | PARTIAL (다중 선택 없음) |
| 13 | 관찰 조합 12 + 사용자 저장 | `learning.json` presets, LocalStorage | PASS |
| 14 | 가상 해부 | `dissection-controller.js` | PASS |
| 15 | 단면 | `clipping-controller` 다중 평면 | PASS (마개 없음) |
| 16 | 분해 | `exploded-view.js` | PASS (관절 일부) |
| 17 | 장기 집중 | `organFocus` | PASS |
| 18 | 다중 규모 경로 | `renderCrumbs` | PASS (모델 있는 범위) |
| 19 | 연결망 보기 | `network-panel.js` + 3D 강조 | PASS (데이터 범위) |
| 20 | 경로 탐색·재생 | `route-explorer.js` | PASS |
| 21 | 기전 미리보기 | 준비 상태·학습 시작·경로 보기 | PARTIAL (Atlas 안 애니메이션 재생 없음) |
| 22 | 병태 비교 | `?compare=` | PARTIAL (자동 강조 없음) |
| 23 | 정보 패널 | `info-panel.js` | PARTIAL (요약 18개) |
| 24 | 라벨 | `anatomy-labels.js` | PASS |
| 25–26 | 퀴즈·범위 | `anatomy_quiz.py`, `anatomy-quiz.js` | PARTIAL (난이도·조직·교과목 범위 없음) |
| 27 | 기록 | `atlas-state.js` | PASS |
| 28 | 카메라 UX | 이전 위치·움직임 줄이기·방향 표시 | PASS |
| 30–31 | 반응형·접근성 | 시트, 키보드 | PARTIAL (실기기·스크린 리더 미확인) |
| 32–34 | 성능·오류·상태 | 지연 로딩, 다시 시도, `atlas-state` | PASS |
| 35 | Play 연결 | `from=atlas&return=` | PASS |
| 36–37 | 확보율·준비도 | `atlas_coverage.py`, `coverage.html` | PASS |
