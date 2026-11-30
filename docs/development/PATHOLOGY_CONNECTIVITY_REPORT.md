# 병태 연결 보고서 (STEP 05-D)

정상 연결망을 덮어쓰지 않고, 병태 상태가 켜졌을 때만 바뀌는 관계·인터페이스를 따로 둔다. 기본값은 모두 꺼짐이다.
실제 환자의 진행·예후·치료 효과를 예측하는 임상 시뮬레이터가 아니다.

| 상태 | 이름 | 모델 | 영향 | 근거 | 시험용 |
|---|---|---|---|---|---|
| `path.pressure_injury` | 욕창(압력손상) | fu.pressure_injury_stages | interface if.capillary_tissue_fluid → REDUCED | R.W p44–47 | - |
| `path.wound_healing` | 상처치유 과정 | fu.wound_healing_stages | node skin → STAGED | R.W p5 | - |
| `path.atherosclerosis` | 죽상경화 진행(단계 비교) | fu.atherosclerosis_stages | node artery → STAGED | R.P10 p5 | - |
| `path.urethral_obstruction_test` | (엔진 시험용) 요도 폐쇄 | - | edge urinary bladder>internal urethral sphincter → BLOCK (간선 e.00127) | - 엔진 시험용 상태 — 의학 콘텐츠 아님 | 예 |

## Route Finder 확인

- 병태 상태를 켜지 않으면(기본) 정상 경로를 쓴다. 켜면 막힌 관계를 지나지 않고 실패 이유를 돌려준다(`tests/test_route_finder.py`).
- 죽상경화·혈전·장벽 손상 같은 병태 모델은 05-C+에서 확보하지 못해 연결하지 않았다(CONNECTIVITY_GAPS).
- 상처치유·욕창은 단계별 정지 장면(05-C+ 모델)만 있다. 단계 전환 애니메이션·병렬 이벤트 타임라인은 없다.
