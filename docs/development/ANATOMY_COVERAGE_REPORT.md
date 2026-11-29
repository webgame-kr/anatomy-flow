# 전신 해부학 구축 현황 (ANATOMY_COVERAGE_REPORT)

- 생성: 2026-11-29 · `tools/anatomy/generate_coverage.py` (원자료 `content/anatomy/registry/coverage/coverage.json`)
- **구조(개념) 수와 모델 파일 수는 다르다.** 확보율의 분모는 항목마다 적었다. 100%는 그 목록 안에서의 비율이며 인체 전체를 다 만들었다는 뜻이 아니다.
- 모든 수치는 구조 데이터 검증(형식·참조)까지다. 전문가 의학 검토는 0건이다.

## 전체

| 항목 | 수 |
|---|---|
| 등록 해부학 개념 | 17,419 |
| 성인·일반 개념 | 15,670 |
| 발생학적 개념(별도 표시) | 1,749 |
| 한글 이름 있음 | 355 |
| 한글 이름 확인(강의 텍스트·기존 콘텐츠) | 307 |
| 한글 이름 초안(AI, 검토 전) | 48 |
| 번역 필요 | 17,064 |
| 원본 모델 확인(SOURCE_AVAILABLE 이상) | 3,747 |
| 원본 다운로드됨(SOURCE_DOWNLOADED 이상) | 3,733 |
| GLB 변환됨(CONVERTED+INTEGRATED) | 2,199 |
| 엔진 연결(INTEGRATED) | 2,199 |
|   └ 그중 구성 element 변환으로 센 것(검토 필요) | 394 |
| 교육용 개념 모델 | 3 |
| 조사 후 모델 없음(MISSING) | 11,796 |
| 모델 조사 안 함(UNKNOWN: 세포·세포 소기관) | 1,873 |
| Z-Anatomy 이름 후보만 있는 구조(객체별 출처 확인 필요) | 187 |
| 관계 데이터 | 38,414 |
| 전문가 검토 완료 | 0 |
| 배포 중인 모델 파일(GLB) | 102 |

## 확보율 (분모 명시)

| 기준 | 분모 | 엔진 연결 | 확보율 | 원본 확인 | 원본 확인율 |
|---|---|---|---|---|---|
| tools/anatomy/terms_ko.json 핵심 목록(Claude 작성, 계통별 대표 구조)에 이름이 연결된 개념 | 280 | 95 | 33.9% | 165 | 58.9% |
| 한글 용어가 강의 텍스트에 나오거나(LECTURE_SEEN) 강의 기전 요구 구조로 연결된 개념(자동 연결, 검토 필요) | 237 | 69 | 29.1% | 139 | 58.6% |
| 성인·일반 개념 중 규모가 TISSUE·FUNCTIONAL_UNIT·CELL·ORGANELLE·MOLECULAR | 3,233 | 28 | 0.9% | 48 | 1.5% |

## 계통별 (계통 소속은 여러 개일 수 있다 → 합이 전체보다 크다)

| 계통 | 소속 개념 | 한글 이름 | 장기·장기 부분 분모 | 엔진 연결 | 확보율 | 원본 확인율 |
|---|---|---|---|---|---|---|
| 골격계 | 3,772 | 44 | 2,608 | 319 | 12.2% | 18.1% |
| 근육계 | 1,526 | 22 | 1,070 | 386 | 36.1% | 61.1% |
| 신경계·감각기관 | 4,037 | 58 | 1,242 | 167 | 13.4% | 20.5% |
| 심혈관계 | 2,549 | 82 | 1,898 | 753 | 39.7% | 61.1% |
| 호흡기계 | 811 | 29 | 385 | 174 | 45.2% | 52.2% |
| 소화기계 | 1,790 | 38 | 904 | 154 | 17.0% | 24.1% |
| 비뇨기계 | 618 | 24 | 177 | 13 | 7.3% | 11.3% |
| 내분비계 | 357 | 16 | 167 | 65 | 38.9% | 41.9% |
| 림프·면역계 | 708 | 16 | 295 | 12 | 4.1% | 5.4% |
| 외피계 | 517 | 10 | 255 | 6 | 2.4% | 3.9% |
| 생식계 | 598 | 19 | 309 | 20 | 6.5% | 10.7% |

## 규모별

| 규모 | 개념 |
|---|---|
| BODY | 82 |
| REGION | 248 |
| ORGAN | 3,315 |
| ORGAN_PART | 5,387 |
| TISSUE | 1,932 |
| FUNCTIONAL_UNIT | 52 |
| CELL | 1,626 |
| ORGANELLE | 215 |
| MOLECULAR | 32 |
| UNKNOWN | 4,530 |

## 관계 유형

| 유형 | 수 |
|---|---|
| IS_A | 22,193 |
| PART_OF | 10,854 |
| LOCATED_IN | 1,891 |
| CONNECTED_TO | 851 |
| HAS_PART | 677 |
| ATTACHES_TO | 548 |
| ADJACENT_TO | 352 |
| COMPOSED_OF | 243 |
| INNERVATED_BY | 233 |
| SUPPLIED_BY | 219 |
| DRAINED_BY | 143 |
| CONTINUOUS_WITH | 126 |
| CONTAINS | 84 |

## STEP 05-B 변환 후보 (상위 40, 점수 = 강의 기전 3 + 강의 용어 2 + 핵심 목록 2 + 장기 1 + 확보율 낮은 계통 1)

| 순위 | 구조 | 영문 | 계통 | 원본 | 점수 | 이유 |
|---|---|---|---|---|---|---|
| 1 | 큰창자 | large intestine | 소화기계 | BodyParts3D | 8 | 강의 기전 필요 구조, 강의 용어, 핵심 목록, 장기 수준 |
| 2 | 작은창자 | small intestine | 소화기계 | BodyParts3D | 8 | 강의 기전 필요 구조, 강의 용어, 핵심 목록, 장기 수준 |
| 3 | 동맥 | artery | 심혈관계 | BodyParts3D | 7 | 강의 기전 필요 구조, 강의 용어, 핵심 목록 |
| 4 | 입안 | mouth | 소화기계 | BodyParts3D | 7 | 강의 기전 필요 구조, 강의 용어, 핵심 목록 |
| 5 | 정맥 | vein | 심혈관계 | BodyParts3D | 7 | 강의 기전 필요 구조, 강의 용어, 핵심 목록 |
| 6 | 림프절 | lymph node | 림프·면역계 | Z-Anatomy (이름 후보, CC BY-SA) | 6 | 강의 용어, 핵심 목록, 장기 수준, 확보율 낮은 계통 |
| 7 | 태반 | placenta | 생식계 | HRA 3D 참조 장기 (미다운로드) | 6 | 강의 용어, 핵심 목록, 장기 수준, 확보율 낮은 계통 |
| 8 | 정낭 | seminal vesicle | 생식계 | BodyParts3D | 6 | 강의 용어, 핵심 목록, 장기 수준, 확보율 낮은 계통 |
| 9 | 고환 | testis | 생식계 | BodyParts3D | 6 | 강의 용어, 핵심 목록, 장기 수준, 확보율 낮은 계통 |
| 10 | 가슴샘 | thymus | 내분비계, 림프·면역계 | BodyParts3D | 6 | 강의 용어, 핵심 목록, 장기 수준, 확보율 낮은 계통 |
| 11 | 요관 | ureter | 비뇨기계 | BodyParts3D | 6 | 강의 용어, 핵심 목록, 장기 수준, 확보율 낮은 계통 |
| 12 | 손목뼈 | carpal bone | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 13 | 목뼈 | cervical vertebra | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 14 | 빗장뼈 | clavicle bone | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 15 | 뇌신경 | cranial nerve | 신경계·감각기관 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 16 | 부고환 | epididymis | 생식계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 확보율 낮은 계통 |
| 17 | 종아리뼈 | fibula | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 18 | 큰볼기근 | gluteus maximus | 근육계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 19 | 위팔뼈 | humerus | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 20 | 인대 | ligament |  | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 21 | 허리뼈 | lumbar vertebra | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 22 | 남성생식계통 | male reproductive system | 생식계 | HRA 3D 참조 장기 (미다운로드) | 5 | 강의 용어, 핵심 목록, 확보율 낮은 계통 |
| 23 | 무릎뼈 | patella | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 24 | 노뼈 | radius bone | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 25 | 비뇨계통 | renal system | 비뇨기계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 확보율 낮은 계통 |
| 26 | 생식계통 | reproductive system | 생식계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 확보율 낮은 계통 |
| 27 | 어깨뼈 | scapula | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 28 | 목빗근 | sternocleidomastoid | 근육계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 29 | 등뼈 | thoracic vertebra | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 30 | 정강뼈 | tibia | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 31 | 도르래신경 | trochlear nerve | 신경계·감각기관 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 32 | 자뼈 | ulna | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 33 | 자궁 | uterus | 생식계 | HRA 3D 참조 장기 (미다운로드) | 5 | 강의 용어, 핵심 목록, 확보율 낮은 계통 |
| 34 | 정관 | vas deferens | 생식계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 확보율 낮은 계통 |
| 35 | 척추뼈 | vertebra | 골격계 | BodyParts3D | 5 | 강의 용어, 핵심 목록, 장기 수준 |
| 36 | 배 | abdomen |  | BodyParts3D | 4 | 강의 용어, 핵심 목록 |
| 37 | 쓸개관 | bile duct | 소화기계 | BodyParts3D | 4 | 강의 용어, 핵심 목록 |
| 38 | 골반 | bony pelvis | 골격계 | BodyParts3D | 4 | 강의 용어, 핵심 목록 |
| 39 | 유방 | breast |  | Z-Anatomy (이름 후보, CC BY-SA) | 4 | 강의 용어, 핵심 목록 |
| 40 | 기관지 | bronchus | 호흡기계 | BodyParts3D | 4 | 강의 용어, 핵심 목록 |
