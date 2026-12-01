# STEP 08 준비 상태

## 조건

| 조건 | 상태 |
|---|---|
| 최종 앱 디자인 승인·적용 | PASS(사용자 A·B·C 선택 → D 적용, 직전 단계까지 배포) |
| 실제 전신 모형 · 실제 장기 위치로 카메라 · 주변 자동 투명 | PASS |
| 정답에 따라 기전 진행 · 반응을 따라가는 카메라 | PASS |
| 조직·세포로 확대 | PASS(개념 모형, 화면에 적음) |
| 대표 콘텐츠 필수 용어 검증 | PASS(108개 중 자료에 없는 용어 0. 운동종판 설명 1개는 PARTIAL) |
| 혈액순환·혈압 조절 처음부터 끝까지 | PASS |
| 새 콘텐츠에서 공통 엔진·UI 재사용 | PASS(아래) |
| 심각한 회귀 없음 | PASS |
| 사용자에게 실행 결과 제공 | 이번 보고와 함께 제공. 실제 플레이 의견은 아직 |

**판정: 시작 가능.** 휴대전화·실제 입력기·전문가 검토는 STEP 08과 함께 이어 간다.

## 확장성 시험 (사본에서 실행, 저장소에는 넣지 않음)

기존 네프론 모형과 이미 근거가 있는 소변 생성 문제의 변형 4문제(타이핑 3, 선택 1)를 만들었다.

| 확인 | 결과 |
|---|---|
| 손으로 고친 파일 | `flow_lessons_06.py`(콘텐츠), `lesson_meta.json`(분류) 둘뿐 |
| 바뀐 HTML·CSS·JS·Python 엔진 | 0 |
| 검사(오류·경고) | 0 · 0 |
| 완주 전 | 목록의 "준비 중"에만 보임(시작할 수 없음) |
| 자동 완주 → `register --results` | PLAYABLE, 목록 25개에 자동 등록 |
| 카메라·전신 시작 | `make_cinema.py` 실행만으로 콩팥에서 시작 |
| 정답 노출 · 기록 · 오답 노트 · 상세 | 0 · 자동 · 자동 · 자동 |
| 아쉬운 점 | 썸네일이 없으면 빈 그림(→ `make_thumbs.py` 추가), HUD 칸 이름은 `make_hud.py`에 한 줄 |

## 새 콘텐츠 하나를 만들 때

교재 확인 → `flow_lessons_06.py` → `lesson_meta.json` → `make_flow_lessons.py` → `make_cinema.py` → `make_hud.py` → 자동 완주 → `register --results` → `make_thumbs.py` → `audit_lesson_terms.py` → leaks() → `make_final_reports.py`. 자세한 순서는 `CONTENT_AUTHORING_GUIDE.md`, 틀은 `CONTENT_TEMPLATE.json`, 연출은 `CINEMATIC_PRESET_REGISTRY.json`.
