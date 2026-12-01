# 혈액순환 콘텐츠 검증 (STEP 07)

- 노드 29개(한 번에 지나는 단계 24), Edge 31개. 모드별 문제: 암기 4개, 추론 20개를 따로 둔다. 자료 대조 행 95개는 `CARDIOVASCULAR_TEXTBOOK_MAPPING.csv`.
- 모든 문제에 자료 별칭과 PDF 쪽이 있다. 다리·팔 혈관의 이름 순서처럼 자료에서 확인하지 못한 것은 노드마다 적었다(원본 모델 연결과 일반 해부학).
- 이미지로 연 그림: R.AT p183 그림 15-2 판막의 모양, 그림 15-3; R.HA6 p5 심장주기 그림 ①–⑤; R.AT p74 폐순환·기체교환 본문(그림 14-5는 환기). 나머지 쪽은 글자(스캔은 글자 인식)로 읽었다.
- 수업 녹음 전사본에는 이 주제의 내용을 찾지 못했다(시간대 기록 없음).
- 교재 612–613쪽은 스캔 자료에 없다(수축기 자세한 설명 미확인).

## 자료끼리 다른 곳 (`SOURCE_CONFLICT_REPORT.md`)

- C7 폐 모세혈관 이산화탄소 분압: 성인간호 교재 45, 기본간호 교재 46 mmHg → 숫자를 문제로 내지 않는다.
- C8 심실 이완 초기: 성인간호 교재는 방실판막도 닫힘(등용적), 건강사정 강의 그림 ④의 표는 열림으로 적고 그림은 닫혀 있다 → 교재를 따른다.

## 심장 구조(실제 모델 확인)

| 구조 | ID | 메시 수 | 자산 | 상태 |
|---|---|---|---|---|
| 우심방 | cv.right_atrium | 2 | bp3d-cv-heart | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 우심실 | cv.right_ventricle | 2 | bp3d-cv-heart, bp3d-cv-heart-v2-regions | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 좌심방 | cv.left_atrium | 2 | bp3d-cv-heart | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 좌심실 | cv.left_ventricle | 2 | bp3d-cv-heart, bp3d-cv-heart-v2-regions | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 삼첨판 | cv.valve.tricuspid | 3 | bp3d-cv-heart-v2-valves-rig | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 폐동맥판 | cv.valve.pulmonary | 3 | bp3d-cv-heart-v2-valves-rig | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 승모판 | cv.valve.mitral | 2 | bp3d-cv-heart-v2-valves-rig | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 대동맥판 | cv.valve.aortic | 3 | bp3d-cv-heart-v2-valves-rig | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 심실사이막 | cv.interventricular_septum | 1 | bp3d-cv-heart-v2-regions | GEOMETRY_DERIVED 영역 분할 (FJ2428), 의학적 검토 전 |
| 우심실 벽 | cv.right_ventricle.wall | 1 | bp3d-cv-heart-v2-regions | GEOMETRY_DERIVED 영역 분할 (FJ2428), 의학적 검토 전 |
| 좌심실 벽 | cv.left_ventricle.wall | 1 | bp3d-cv-heart-v2-regions | GEOMETRY_DERIVED 영역 분할 (FJ2428), 의학적 검토 전 |
| 우심방 벽 | cv.right_atrium.wall | 1 | bp3d-cv-heart | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 좌심방 벽 | cv.left_atrium.wall | 1 | bp3d-cv-heart | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 유두근 | cv.papillary_muscles | 5 | bp3d-cv-heart-v2-valves-rig | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 상대정맥 | cv.superior_vena_cava | 1 | bp3d-cv-vena-cava | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 하대정맥 | cv.inferior_vena_cava | 1 | bp3d-cv-vena-cava | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 폐동맥줄기 | cv.pulmonary_trunk | 1 | bp3d-cv-pulmonary-vessels | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 폐동맥 | cv.pulmonary_arteries | 3 | bp3d-cv-pulmonary-vessels | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 폐정맥 | cv.pulmonary_veins | 4 | bp3d-cv-pulmonary-vessels | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |
| 대동맥 | cv.aorta | 1 | bp3d-cv-aorta | SOURCE_TRACED (FMA/element ids from BodyParts3D metadata); N |

- 힘줄끈은 방실판막 첨판 element 안에 들어 있다(독립 메시 아님). 심실사이막·자유벽은 심실 벽 한 덩어리(FJ2428)를 기하로 나눈 영역이다.
- 판막 개폐는 첨판의 경첩 회전, 심실 수축은 내강 중심 쪽으로 당기는 근사다. 실제 첨판 변형·심근 수축 모양이 아니다.
- 방실판막(힘줄끈·유두근 있음)과 반달판막(없음)의 모양 차이는 교재 그림 15-2와 대조했다(2D 그림 대조).
- 전도계, 관상순환 경로, 심방 수축 변형은 없다.

## 검증 수준

| 구분 | 상태 |
|---|---|
| 기하 검사 | 경로 14개 통과(표면 기준) |
| 교재·강의 대조 | 문제 전부(미확인 항목 따로 표시) |
| 그림 대조 | 2쪽 |
| 전문가 검토 | 없음(EXPERT_REVIEW_PENDING) |

## STEP 07 FINAL

29개 정답 용어가 모두 자료 쪽에 있다(`LESSON_TERM_AUDIT.csv`). 완주·판막·미세 장면·이어하기·복습 58/58. 내용은 바꾸지 않았다.
