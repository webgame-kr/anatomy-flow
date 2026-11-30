# 의료 시각 검증 (STEP 05-F)

일곱 가지 검증을 따로 관리한다. 하나가 PASS여도 다른 것이 올라가지 않는다. **전문가 검토는 0건**이며 `EXPERT_REVIEWED`로 등록한 모델은 없다. AI가 자료와 맞춰 본 것은 전문가 검토가 아니다.

| 검증 | 방법 | 결과 |
|---|---|---|
| 기술적 렌더링 | `tests/visual-scenarios.js` 66항목, 화면 캡처를 눈으로 확인 | PASS |
| 기하학적 | `tools/blender/geometry_audit.py` 3,226개 노드 | PARTIAL(아래 표) |
| 교재·강의 대조 | 이번 단계에 새로 연 쪽만 | PARTIAL |
| 조직 형태 | 05-C·05-C+ 판정을 그대로 유지(올리지 않음) | PARTIAL |
| 생리적 움직임 | [ANIMATION_QUALITY_REPORT.md](ANIMATION_QUALITY_REPORT.md) | PARTIAL |
| 정량적 근거 | 움직임 폭·시간·입자 수·색의 정량 근거 없음 | NOT TESTED |
| 실제 전문가 검토 | 없음 | NOT TESTED |

## 기하 감사

| 판정 | 노드 수 |
|---|---|
| OK | 2,430 |
| OPEN_SURFACE | 736 |
| LOW_DENSITY | 157 |
| NONMANIFOLD | 97 |
| DEGENERATE | 19 |
| INCONSISTENT_WINDING | 10 |
| 뒤집힌 면(수정함) | 184 → 0 |

한 노드에 여러 문제가 있을 수 있어 합이 전체와 다르다. 낱개는 [ANATOMICAL_MODEL_QUALITY_AUDIT.csv](ANATOMICAL_MODEL_QUALITY_AUDIT.csv). 열린 표면은 원래 얇은 막인 모델도 포함하며 모두 오류라는 뜻이 아니다.

## 이번 단계에 연 자료

| 자료 | 쪽 | 쓰임 | 결과 |
|---|---|---|---|
| R.U 비뇨계통 강의 | p2 그림, p2–5 글 | 콩팥 단면 `fu.kidney_section` | 겉질·속질·피라미드·신우의 배열만 대조. 크기·개수는 개념 |
| R.HA5 흉곽과 폐 | p7(이전 단계 기록) | 호흡 시연 | 호흡근 수축까지만 |
| R.N2, R.U p6·p8–11(이전 단계 기록) | — | 시냅스·여과 시연 | 이동 방향까지만 |

심장 수축과 연동운동의 움직임 **형태**는 확인한 자료가 없다. 근거 별칭을 지우고 화면에도 "자료 근거 없음"이라고 적었다. 교재 전체를 검토한 것이 아니다.

## 대표 장면별

T 렌더링 · G 기하 · R 자료 대조 · M 움직임 · E 전문가

| 장면 | T | G | R | M | E |
|---|---|---|---|---|---|
| A 전신 | PASS | PARTIAL | 기존 유지 | 해당 없음 | 없음 |
| B 심장 | PASS | PARTIAL | 기존 유지 | PARTIAL(자료 없음, 판막 없음) | 없음 |
| C 허파·폐포 | PASS | PARTIAL(폐 실질 없음) | 기존 유지 | PARTIAL | 없음 |
| D 콩팥·네프론 | PASS | PARTIAL | p2–5 대조 | PARTIAL | 없음 |
| E 신경 | PASS | PARTIAL(뇌 이랑 저해상도) | 기존 유지 | PARTIAL | 없음 |
| F 근수축 | PASS | PARTIAL | 기존 유지 | PARTIAL(가교 순환 없음) | 없음 |
| G 피부·상처 | PASS | PARTIAL | 기존 유지 | 없음 | 없음 |
| H 분자 | PASS | PDB·CCD 좌표 | 기존 유지 | 없음 | 없음 |
| I 혈관 병태 | PASS | PARTIAL(개념) | 기존 유지 | 없음(혈전 형성 없음) | 없음 |

## 모델별 정보가 있는 곳(요구서 35장)

| 항목 | 위치 |
|---|---|
| anatomical_id, asset_id, 원래·수정 기하 상태 | ANATOMICAL_MODEL_QUALITY_AUDIT.csv(`problems`, `fixed_in_05f`) |
| material_id, 시각 출처, 근사 여부 | `content/visual/material-library.json` |
| texture_id, texture_source | 텍스처 파일 없음(절차 무늬) |
| textbook_reference_ids, 형태 검토 | MEDICAL_EVIDENCE_REGISTRY.json, ANATOMY_STRUCTURE_AUDIT.csv |
| lighting_profile | `visual-presets.json` |
| animation_review_status | ANIMATION_QUALITY_REPORT.md |
| performance_status | GRAPHICS_BENCHMARK_REPORT.md |
| known_limitations | [VISUAL_QUALITY_GAPS.md](VISUAL_QUALITY_GAPS.md) |

모델마다 이 15개 항목을 한 줄로 모은 파일은 만들지 않았다(PARTIAL).
