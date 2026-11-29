# STEP 05-A 보고서 — 전신 해부학 데이터베이스와 해부학 지식 그래프

- 작성일: 2026-11-29
- **범위**
  - BodyParts3D 전체 카탈로그 색인
  - Uberon(+ 공식 FMA 교차 참조) 통합, Human Reference Atlas(ASCT+B·3D 참조 장기 목록) 연결, Z-Anatomy 객체 목록 연결
  - 전신 Anatomy Registry, 관계 그래프, 한글 용어, 검사기
  - 검색 엔진, Coverage Dashboard, Requirement Resolver
  - 대표 장기 실제 연결(폐엽 포함)
- **구조(개념) 등록 ≠ 3D 모델 확보.** 모든 수치에서 둘을 나눠 센다.
- **검증 수준을 나눴다**
  - 기술 검증: 형식·참조·순환 검사(오류 0)
  - 강의 대조: 용어 출현만
  - 의학적 검토: 0건. 전문가가 검토하지 않았다.
- **외부 데이터:** 사용자 승인을 받고 내려받았다(Uberon, HRA). 원본은 Git에서 제외된 `raw-data/`에 둔다. 공개 저장소에는 허용된 ID·이름·관계·출처만 가공해 넣었다.
- 커밋·푸시·배포: 하지 않았다(사용자 승인 대기).

---

## 1. 실제 기존 프로젝트 구현 상태
- 시작 시점: `main` = `461253f`(STEP 04-D), 작업 트리는 깨끗했다.
- 다시 확인한 기존 구성(완료로 가정하지 않고 끝에 회귀 테스트로 확인, 20번)
  - Anatomy Registry: 심혈관 63개(`content/anatomy/cardiovascular/structures.json`)와 04-C 준비 21개(`prep-04c.json`)뿐이었다.
  - 자산 대장 34행, 매니페스트 24개(STEP 04-D)
  - `bp3d_catalog.py`는 키워드 검색 도구였다(전체 색인 없음).
  - Explorer는 심혈관 장면 하나만 고정 주소로 열었다.
- 다시 쓴 것
  - 기존 ID(`cv.*`, `reg.*`): 84개 중 82개를 그대로 anatomical_id로 썼다(14번).
  - Blender 변환 파이프라인(`bp3d_build.py`): 대표 장기 변환
  - 04-D Asset Streaming·Cache·LOD: Sandbox PS가 새 자산을 그대로 불러온다.
  - Explorer·Anatomy Manager: 새 전신 시범 장면

## 2. 실제 확보한 데이터 공급원
| 공급원 | 받은 것 | 위치(Git 제외) | 가공 결과(공개) |
|---|---|---|---|
| BodyParts3D 4.0 | IS-A·PART-OF OBJ ZIP, 이름·element·포함 관계 목록 (STEP 03-A에서 받음) | `raw-models/bodyparts3d/` | 개념 3,432개 색인 |
| Uberon human-view | `human-view.obo` 12,577,728 bytes | `raw-data/uberon/` | 용어 14,894개(UBERON 13,197 · CL 1,450 · GO 247) |
| FMA | 온톨로지 파일은 **받지 않았다** | — | BodyParts3D의 FMA ID와 Uberon의 공식 FMA xref만 사용 |
| Human Reference Atlas | `catalog.json` 15.5 MB, `reference-organs.json` 73 KB, ASCT+B CSV 12개 장기(합계 약 2.1 MB) | `raw-data/hra/` | 장기별 AS·CT 연결, 3D 참조 장기 81개 목록 |
| Z-Anatomy | `Z-Anatomy.zip`(STEP 04-B+에서 받음), 객체 목록 `za_inventory.json` | `raw-models/z-anatomy/` | 객체 3,903개(사용 가능 3,878) |
| OrganUI | STEP 04-B+ 조사 기록 재사용(모델 사용 안 함) | — | 대장 행만 |

- 승인 요청 때는 ASCT+B를 "약 1 MB"로 안내했다. 실제로는 약 2.1 MB였다(뇌 0.56 MB, 큰창자 0.64 MB).

## 3. 데이터별 버전 및 라이선스
| 공급원 | 버전 | 라이선스 | 확인 근거 |
|---|---|---|---|
| BodyParts3D | 4.0 obj_99. ZIP sha256: IS-A `ac7d9ab0…4793`, PART-OF `1fba9424…ee11` | CC BY 4.0 | 공식 라이선스 페이지(STEP 03-A 확인) |
| Uberon | `releases/2026-11-05` human-view, sha256 `002450b7…99fd` | CC BY 3.0 | 배포 정보 |
| HRA ASCT+B | heart v1.7, lung v1.6, kidney v1.8, liver v1.5, pancreas v1.4, allen-brain v1.9, skin v1.7, small-intestine v1.4, large-intestine v1.5, spleen v1.6, bone-marrow v1.6, lymph-node v1.4 | CC BY 4.0 | `catalog.json`의 `dct:license`(장기마다) |
| HRA 3D 참조 장기 | 81개 목록(파일마다 버전) | CC BY 4.0(카탈로그 표기 81/81) | GLB는 받지 않았다. 파일별 확인은 05-B에서 |
| Z-Anatomy | Startup.blend | CC BY-SA 4.0 | Readme. 예외 객체 25개 제외(23번) |
| FMA | — | **확인 전** | 원본을 쓰지 않았다 |

- 재현 방법: 원본 URL·해시·전처리 순서는 `content/anatomy/registry/manifest.json`의 `sources`와 아래 명령에 있다.

```powershell
python tools/anatomy/import_bp3d.py
```
```powershell
python tools/anatomy/import_uberon.py
```
```powershell
python tools/anatomy/import_hra.py
```
```powershell
python tools/anatomy/import_z_anatomy.py
```
```powershell
python tools/anatomy/merge_catalogs.py
```
```powershell
python tools/anatomy/validate_registry.py
```
```powershell
python tools/anatomy/build_search_index.py
```
```powershell
python tools/anatomy/generate_coverage.py
```
```powershell
python tools/anatomy/resolve_requirements.py
```
```powershell
python tools/anatomy/make_whole_body_scene.py
```

## 4. BodyParts3D 전체 카탈로그 분석 결과
- 도구: `tools/anatomy/import_bp3d.py` → `tools/out/anatomy/bp3d.json` (전체 1.8 MB)
- 결과
  - 개념(FMA) 3,432개: IS-A 2,905, PART-OF 1,368, 양쪽 모두 841
  - 모든 개념에 OBJ element가 있다. ZIP 안 OBJ 파일: IS-A 2,234, PART-OF 1,258
  - **누락 매핑 0건:** element_parts에 있는데 ZIP에 없는 OBJ 0, ZIP에 있는데 매핑 없는 OBJ 0
  - 이미 변환한 element를 포함한 개념 913개
- 원칙
  - IS-A와 PART-OF의 같은 FMA ID는 한 개념으로 묶었다. 트리별 element·상위·하위는 따로 보존했다.
  - 한 개념에 OBJ 여러 개가 대응한다(예: 오른허파 156개).
  - 전체 OBJ를 GLB로 일괄 변환하지 않았다.
- **폐 실질 확인:** BodyParts3D의 폐엽 개념(FMA7333 등)은 기관지 가지와 구역 혈관 element만 있고 폐엽 표면(실질)이 없다(19번).

## 5. FMA 및 Uberon 연동 결과
- 병합 방식
  - Uberon `xref: FMA:…`(공식 교차 참조)만 썼다. 이름이 비슷하다고 잇지 않았다.
  - BodyParts3D 개념 3,432개 중 공식 xref로 Uberon 개념에 합쳐진 것과 BodyParts3D 단독 개념의 수는 `mappings/fma_uberon.json`에 있다.
  - 여러 Uberon에 걸린 FMA(모호) 0건
  - Uberon에서 FMA xref가 있는 용어 6,504개(2개 이상 87개)
- 사람 해당 범위: human-view 부분집합을 썼다. `never_in_taxon 사람`과 사용 중지 용어는 뺐다.
- 발생학 구조: `embryo`·`embryonic structure`·`developing anatomical structure` 아래와 이름(embryonic·fetal)으로 1,749개를 `DEVELOPMENTAL`로 표시했다(삭제하지 않음).
- **가져오기에서 고친 결함**
  - OBO의 조건부 공리(GCI, 예: "위에 있는 내분비세포는 장내분비세포")를 처음에 무조건 IS_A로 읽어 순환이 생겼다.
  - 검사기가 순환을 잡았다. 조건부 줄 210개를 쓰지 않게 고쳤다.

## 6. Human Reference Atlas 연동 결과
| 장기 | 버전 | 해부 구조(AS, Uberon) | 세포 유형(CT, CL) | 유전자·단백질 표지 |
|---|---|---|---|---|
| 심장 | v1.7 | 42 | 32 | 57 · 0 |
| 허파 | v1.6 | 55 | 77 | 239 · 110 |
| 콩팥 | v1.8 | 59 | 67 | 187 · 26 |
| 간 | v1.5 | 18 | 28 | 36 · 55 |
| 이자 | v1.4 | 28 | 28 | 54 · 2 |
| 뇌(Allen) | v1.9 | 180 | 88 | 997 · 0 |
| 피부 | v1.7 | 30 | 37 | 0 · 71 |
| 작은창자 | v1.4 | 24 | 30 | 43 · 45 |
| 큰창자 | v1.5 | 59 | 55 | 85 · 87 |
| 지라 | v1.6 | 24 | 50 | 85 · 153 |
| 골수 | v1.6 | 1 | 59 | 247 · 133 |
| 림프절 | v1.4 | 34 | 44 | 105 · 158 |

- 장기·조직·세포 관계
  - 세포 유형을 CELL 개념으로 등록하고, 표에서 속한 구조와 `LOCATED_IN`(출처 `hra:<장기>`)으로 이었다.
  - **바이오마커는 개수만 적었다.** 분자 3D 모델이 있다는 뜻이 아니다.
- **누락·한계**
  - Allen 뇌 표는 584행이 Uberon·CL이 아닌 ID(Allen 고유 등)라 연결하지 못했다.
  - 심장 18행, 작은창자 9행, 이자 1행도 연결하지 못했다(`mappings/hra.json`).
  - 골수 표는 해부 구조가 1개뿐이다.
- **고친 결함**
  - ASCT+B 표의 상하 경로를 처음에 PART_OF로 넣었다. 그 결과 일반 개념이 장기 맥락에 묶여 계통이 번졌다(예: "vessel → 피부 진피 → 외피계", 대동맥이 소화·내분비·외피계로 분류됨).
  - 표의 경로는 그 장기 안의 위치 맥락이므로 `LOCATED_IN`으로만 기록하고 계통 추론에 쓰지 않게 고쳤다.
- 3D 참조 장기
  - 81개 중 68개가 Registry 개념과 연결된다. 그중 38개 개념에 `SOURCE_AVAILABLE` 근거로 붙였다(자궁·태반·남성 생식계통 등).
  - GLB는 받지 않았다. HRA 좌표는 BodyParts3D와 같다고 가정하지 않는다(Visible Human 남·녀 별도 인체).

## 7. Z-Anatomy 모델 목록
- `tools/anatomy/import_z_anatomy.py`: 메시·곡선 객체 3,903개
  - 계통별: 근육 1,372, 심혈관 676, 골격 657, 신경 583, 림프 158, 소화 74, 호흡 35, 생식 14, 비뇨 8, 내분비 6, 미분류 320
  - 좌우 접미사(.l/.r)를 LEFT/RIGHT로 바꿨다.
  - 제외 25개: NC 가능성 22개(속귀 계열, 콩팥 — Readme의 NC 모델), 출처 불명 "White matter" 3개
- Registry 연결
  - 이름 일치 "후보" 1,362건(`mappings/z_anatomy.json`). 검증이 아니다.
  - Z-Anatomy 후보만 있는 구조 282개는 객체별 출처 확인이 필요하다.
- 이전 보고서 부족 구조의 최신 상태
| 구조 | 04-B+ 상태 | 05-A 확인 |
|---|---|---|
| 폐 실질·폐엽 | 미확보 | **Z-Anatomy 폐엽 5개를 별도 CC BY-SA GLB로 만들어 연결**(19번) |
| 심실 근육 벽 | BodyParts3D FJ2428 + 기하 분할 | 그대로(Z-Anatomy 좌·우 심실 벽 있음, 미사용) |
| 심실중격(독립 메시) | 없음 | 여전히 없음(Registry MISSING) |
| 힘줄끈 | 첨판 element 안 | Registry 개념은 MISSING(독립 모델 없음) |
| 심장 전도계 | 없음 | 동방결절·방실결절 MISSING |
| 미주신경·교감신경줄기·갑상샘 | Z-Anatomy 별도 GLB | INTEGRATED(왼·오른 미주신경, 교감신경줄기, 갑상샘) |
| 림프계 구조 | Z-Anatomy 림프절 있음 | 이름 후보로 연결(지라는 BodyParts3D로 변환) |

## 8. 전체 등록 해부학 개념 수
- **17,419개**
  - 성인·일반 15,670, 발생학 1,749
  - 출처별: Uberon 13,197 + CL 세포 + GO 세포 구성요소 + BodyParts3D 단독 + 프로젝트 고유 묶음
- 관계 38,414개
- 3D 모델 파일은 29개(배포 GLB)다. 개념 수와 같은 수가 아니다.

## 9. 11개 인체 계통별 구조 수
계통 소속은 여러 개일 수 있다(예: 간 = 소화·내분비). 파일은 첫 계통에만 넣었다(중복 없음).

| 계통 | 소속 개념 | 주 계통 파일 | 한글 이름 |
|---|---|---|---|
| 골격계 | 3,772 | 3,772 | 44 |
| 근육계 | 1,526 | 1,522 | 22 |
| 신경계·감각기관 | 4,037 | 3,792 | 58 |
| 심혈관계 | 2,549 | 2,291 | 82 |
| 호흡기계 | 811 | 497 | 29 |
| 소화기계 | 1,790 | 1,028 | 38 |
| 비뇨기계 | 618 | 474 | 24 |
| 내분비계 | 357 | 102 | 16 |
| 림프·면역계 | 708 | 443 | 16 |
| 외피계 | 517 | 443 | 10 |
| 생식계 | 598 | 454 | 19 |
| 계통 미지정 | — | 2,601 | — |

- 계통 근거: 온톨로지 계층(is_a·part_of 상위에 계통 뿌리), 세포는 HRA 장기 표

## 10. 계통별 실제 모델 확보율
- 분모 = 그 계통의 장기·장기 부분 개념(발생학 제외)
- 확보 = 엔진 연결(INTEGRATED)

| 계통 | 분모 | 엔진 연결 | 확보율 | 원본 확인율 |
|---|---|---|---|---|
| 골격계 | 2,608 | 74 | 2.8% | 18.1% |
| 근육계 | 1,070 | 6 | 0.6% | 61.1% |
| 신경계 | 1,242 | 32 | 2.6% | 20.2% |
| 심혈관계 | 1,898 | 271 | 14.3% | 61.1% |
| 호흡기계 | 385 | 139 | 36.1% | 52.2% |
| 소화기계 | 904 | 65 | 7.2% | 24.1% |
| 비뇨기계 | 177 | 3 | 1.7% | 11.3% |
| 내분비계 | 167 | 59 | 35.3% | 41.9% |
| 림프·면역계 | 295 | 1 | 0.3% | 4.1% |
| 외피계 | 255 | 1 | 0.4% | 3.9% |
| 생식계 | 309 | 0 | 0.0% | 10.7% |

- 다른 분모의 확보율
  - 핵심 구조: Claude가 만든 `terms_ko.json` 목록에 연결된 280개 중 엔진 연결 62(22.1%), 원본 확인 58.6%
  - 강의 관련 구조 237개: 15.6%
  - 미세 구조(조직·기능 단위·세포·세포 소기관·분자) 3,233개: 0.1%
- **엔진 연결 750개 중 641개는 "구성 element가 다른 자산에 변환됨"으로 센 것이다.**
  - 예: 시상하부는 뇌 GLB 안에 있다.
  - 따로 선택할 수 없을 수 있어 검토 목록에 넣었다.
  - 그래서 확보율이 실제 "선택 가능한 모델"보다 높게 보일 수 있다.

## 11. 한글 및 영문 용어 등록 현황
- 영문: 모든 개념에 대표 이름이 있다. 동의어는 Uberon exact·related, BodyParts3D 이름이다.
- 약어: Uberon 동의어에서 대문자 약어만 골랐다.
- 라틴어: 핵심 목록 일부만 있다.
- 한글: 355개 개념

| 상태 | 수 | 뜻 |
|---|---|---|
| LECTURE_SEEN | 225 | 한글 용어(표준·한자어 중 하나)가 강의 텍스트에 나온다. 과목별 횟수만 기록하고 원문은 옮기지 않았다 |
| PROJECT_CONTENT | 82 | 기존 Registry·콘텐츠의 이름 |
| AI_DRAFT | 48 | Claude 초안, 검토 전 |
| TRANSLATION_NEEDED | 17,064 | 한글 이름 없음 |

- 표준어와 한자어 예: 위팔뼈/상완골, 넙다리뼈/대퇴골, 숨뇌/연수, 가로막/횡격막, 콩팥/신장, 이자/췌장
  - 검색에서는 둘 다 찾는다(신장 검색 → 콩팥).
- **학습 정답 허용은 따로다.** 콘텐츠의 `accepted_answers`만 `answer_synonyms_ko`에 넣었다. 검색용 동의어를 정답으로 쓰지 않는다.
- 외부 의학용어 사전을 복제하지 않았다. 한글 초안은 Claude가 직접 작성했다(`tools/anatomy/terms_ko.json`).
- 고친 결함: "콩팥"이 kidney와 adult mammalian kidney(BodyParts3D 이름 일치) 두 개념에 붙었다. 대표 라벨 우선으로 바꿨다.

## 12. 좌우 및 성별 구조 관리 현황
- 좌우: LEFT 965, RIGHT 1,007, BILATERAL 778, NOT_APPLICABLE 1,702, UNKNOWN 12,720
  - 근거: 이름(left/right), 좌우 하위 유형이 있으면 BILATERAL. MIDLINE은 자동으로 정하지 않았다(0).
  - 고친 결함: "right anterior branch … of left coronary artery"가 LEFT로 표시됐다(검사기가 잡음). 이름 맨 앞을 우선하게 고쳤다.
- 성별: FEMALE 361, MALE 200, UNSPECIFIED 16,858
  - 근거: 남성·여성 생식계통 아래, 이름(male/female)
- 모델 측면
  - BodyParts3D와 Z-Anatomy는 모두 남성 인체다.
  - 여성 생식기관 모델은 없다(MISSING). 자궁·태반만 HRA 참조 장기로 SOURCE_AVAILABLE이다.
  - 남·녀 모델을 합치지 않았다.
  - 좌우 비대칭 구조를 반전 복사로 만들지 않았다.
- 확장 자리: `developmental_stage`, `sex_specificity` 필드. 소아·노인·임신·변이·질환·수술 후 상태는 값만 추가하면 된다.

## 13. 조직·세포·분자 구조 등록 현황
| 규모 | 개념 |
|---|---|
| BODY(전신·계통) | 82 |
| REGION | 248 |
| ORGAN | 3,315 |
| ORGAN_PART | 5,387 |
| TISSUE | 1,932 |
| FUNCTIONAL_UNIT | 52 |
| CELL | 1,626 |
| ORGANELLE | 215 |
| MOLECULAR | 32 |
| UNKNOWN | 4,530 |

- 규모 근거
  - Uberon is_a(organ·organ part·tissue·organism subdivision·anatomical system)
  - CL(세포), GO 세포 구성요소(세포 소기관)
  - 기능 단위는 Claude가 고른 라벨 목록(네프론·콩팥소체·허파꽈리·간소엽·창자융모·이자섬 등)
  - 분자 수준은 GO 이름 규칙(필라멘트·미세관·염색질·리보솜)이다(검토 필요).
- 연결 예: 콩팥 → 콩팥단위(FUNCTIONAL_UNIT, `functional_unit_ids`) → 세포(HRA 콩팥 표의 CL, LOCATED_IN) → 세포막(GO)
  - 모두 하나의 좌표계에 놓지 않는다. 미세 구조 모델은 별도 장면(04-A 개념 장면)을 쓴다.
- 미세 구조 모델 확보율은 0.1%다(개념 모델: 허파꽈리, 모세혈관, 혈관 벽).

## 14. 관계 데이터 등록 결과
| 유형 | 수 | 출처 |
|---|---|---|
| IS_A | 22,193 | Uberon·BodyParts3D IS-A |
| PART_OF | 10,854 | Uberon·BodyParts3D PART-OF |
| LOCATED_IN | 1,891 | Uberon, HRA(장기 맥락) |
| CONNECTED_TO | 851 | Uberon(connected_to·connects·tributary_of) |
| HAS_PART | 677 | Uberon |
| ATTACHES_TO | 548 | Uberon(근육 이는곳·닿는곳 포함) |
| ADJACENT_TO | 352 | Uberon |
| COMPOSED_OF | 243 | Uberon composed_primarily_of |
| INNERVATED_BY | 233 | Uberon(innervates 반대 방향 포함) |
| SUPPLIED_BY | 219 | Uberon vessel_supplies_blood_to(반대 방향) |
| DRAINED_BY | 143 | Uberon vessel_drains_blood_from(반대 방향) |
| CONTINUOUS_WITH | 126 | Uberon |
| CONTAINS | 84 | Uberon surrounds(공간 포함) |

- IS_A와 PART_OF를 구분했다. 테스트: 좌심실은 PART_OF 경로로 심장에 닿고, IS_A만으로는 닿지 않는다.
- CONTAINS·LOCATED_IN은 위치 관계다. 혈류·신경 이동 경로로 바꾸지 않았다. 해부학 연결과 생리 인과도 분리했다(인과는 04-C 생리 모델).
- ARTICULATES_WITH는 원본에 해당 관계가 없어 0이다(규격만 있음).
- 모든 혈관·신경 경로 완성은 05-D에서 한다.

## 15. Anatomy Registry 규격
- 위치: `content/anatomy/registry/`
  - `manifest.json`: 출처·버전·해시·통계·ID 정책
  - `concepts/<계통>.json`: 11개 + 미지정. 기본값과 같은 필드는 생략하고 `defaults`로 채운다.
  - `relationships/edges.json`: [출발, 유형, 도착, 출처]
  - `terminology/ko.json`
  - `mappings/`: id_map·fma_uberon·hra·z_anatomy·legacy
  - `assets/asset_links.json`, `mechanisms/requirements.json`
  - `coverage/`: coverage·validation·requirements-report
  - `search-index/`
- 개념 필드
  - 요구서 필드 전부: anatomical_id, name_ko, name_en, name_latin, synonyms_ko·en, abbreviations, fma_id, uberon_id, external_ids, anatomical_systems, anatomical_region, anatomical_level, laterality, sex_specificity, developmental_stage, parent_ids, child_ids, relationship_ids, asset_ids, functional_unit_ids, related_mechanisms, source_ids, terminology_status, model_status, verification_status, notes
  - 추가 필드: is_a_ids, 근거 필드(system_source·region_source·level_source·laterality_source), model_sources, asset_nodes, answer_synonyms_ko, definition_en
- ID 정책
  - 기존 콘텐츠 ID 유지. 새 ID는 `ana.<영문 슬러그>`이고 `mappings/id_map.json`으로 고정한다(다시 만들어도 같다).
  - 외부 ID는 원본에 있는 것만 쓴다. 폐기된 외부 키는 `deprecated`에 남긴다.
  - Migration Map(`mappings/legacy.json`): 84개 중 82개가 같은 ID다. 2개는 같은 FMA 개념에 합쳐졌다(24번).
- 개념·인스턴스·자산 구분
  - 일반 개념(kidney, BILATERAL)과 좌우 구조(left/right kidney)가 별도 개념이다.
  - 자산은 `asset_nodes`로 연결한다. 한 자산이 여러 구조를(소화기 GLB 9개 구조), 한 구조가 여러 자산을 가진다.
- 모델 상태: MISSING / UNKNOWN / SOURCE_AVAILABLE / SOURCE_DOWNLOADED / CONVERSION_PENDING / CONVERTED / INTEGRATED / CONCEPTUAL
  - 의학적 검증 상태(`verification_status`)와 따로 관리한다.
  - 모델이 없어도 삭제하지 않는다.
- 자산 매니페스트(04-D)에 새 자산 5개를 더했다(대표 장기 4, Z-Anatomy 폐엽 1). 자산 필드는 04-D 규격 + 대장의 출처·라이선스·좌표계를 쓴다.
- 검사기(`tools/anatomy/validate_registry.py`)
  - 결과: **기술 오류 0**, 검토 목록 708(element 변환으로 센 INTEGRATED 641, AI 초안 48, 4개 이상 계통 13, 좌우 상위 충돌 4, ID 병합 2)
  - 검사 항목: 중복 ID, 외부 ID 형식, 없는 parent/child, 관계 참조, IS_A·PART_OF 순환, 자기 참조, 모델 매핑 중복, 좌우·성별 불일치, 모델 파일 존재, 출처 누락, 라이선스 미확인 자산, 학습 콘텐츠 ID 손상
  - 자동으로 고치지 않는다.

## 16. Anatomy Search Engine
- `js/anatomy/registry-search.js`
  - `meta.json`(2 KB)을 먼저 읽고, 계통별 조각(12개, 합계 4.3 MB)은 필요할 때 불러온다.
  - 약 8 ms마다 양보해 메인 스레드를 오래 멈추지 않는다.
- 검색 대상: 한글, 한글 동의어(한자어·학습 정답), 영문, 영문 동의어·약어, anatomical_id, FMA, UBERON, CL
- 필터: 계통, 영역, 좌우, 규모, 모델 상태, 상위 구조
- 모델이 없는 구조도 결과에 나온다(모델 상태 배지).
- 측정(로컬, 앱 내장 브라우저)

| 질의 | 결과 | 시간 |
|---|---|---|
| 콩팥 (첫 검색: 12개 조각 모두 불러옴) | 16 | 221 ms |
| 신장 / kidney / FMA7203 / UBERON:0002113 | 4 / 185 / 1 / 1 | 8 / 13 / 11 / 10 ms |
| 위팔뼈 · 상완골 | 둘 다 위팔뼈·오른·왼위팔뼈 | 4 · 6 ms |
| 머리 영역 + artery | 139 | — |
| 가슴 영역 + nerve | 15 | — |
| 근육계 + 오른쪽 + 넓적다리 | 11 (right gracilis, sartorius …) | — |
| 복부 영역 + lymph node | 88 | — |
| 골반 + 장기 | 154 (ovary, ureter, prostate …) | — |

  - 조각 불러오기는 5~46 ms였다.
- Explorer 연결
  - 왼쪽 "전신 해부학 DB" 패널에서 결과를 누르면 상세가 열린다.
  - 지금 장면에 있으면 초점, 전신 시범 장면에 있으면 링크, 모델이 없으면 "임의 형상을 만들지 않습니다"를 보인다.
  - 기존 심혈관 검색(장면 구조)은 그대로다.

## 17. Coverage Dashboard 실행 화면
- `coverage.html`(개발자 화면). 원자료는 `content/anatomy/registry/coverage/*.json`이다.
- 화면 구성
  - 전체 지표 카드 12개, 확보율(분모 명시), 계통별 표, 모델 상태·규모·관계·좌우
  - 검사기 결과, 기전별 요구사항(클릭하면 상세), 05-B 후보, DB 검색
- 화면: `docs/development/img/step05a-coverage.png`
- 표시 원칙
  - 구조 수와 파일 수를 따로 센다. 분모를 적는다.
  - "100%"를 인체 전체 완성의 뜻으로 쓰지 않는다. 전문가 검토 0을 표시한다.
- 데이터 읽기: 41 ms(로컬), 129 ms(Pages 하위 경로 흉내)

## 18. 대표 장기 Explorer 실행 화면
- `explorer.html?scene=whole-body`(새 전신 시범 장면, 상단 선택 상자로 전환)
  - 자산 19개(처음 11, 나머지는 레이어를 켤 때)
  - 선택 가능한 구조 97개, 레이어 10개
  - 생성기: `tools/anatomy/make_whole_body_scene.py`
- 새로 변환한 BodyParts3D 대표 장기(파이프라인 그대로, 형태 변경 없음, 왕복 차이 0)
  - 뇌(8.2 MB), 식도·위·간·쓸개·막창자·오름·가로·내림잘록창자·곧창자(5.3 MB), 지라, 오른·왼넙다리뼈·오른위팔뼈·왼위팔두갈래근
- 기존 자산 재사용: 심장, 대동맥, 대정맥, 폐혈관, 체순환 혈관, 숨뇌·척수 조각, 콩팥·부신, 가로막, 이자, 갈비뼈, 피부, Z-Anatomy 신경·갑상샘
- 요구 대표 구조 연결 결과
| 구조 | 결과 |
|---|---|
| 심장 | 연결 |
| 좌·우폐 | 폐엽 5개 연결(19번) |
| 뇌 | 연결(뇌 compound, 하위 구조는 따로 선택 불가) |
| 척수 | 3.5 cm 조각만 연결(전체 없음) |
| 콩팥 | 연결 |
| 간 | 연결 |
| 위 | 연결 |
| 큰창자 | 연결(막창자·잘록창자·곧창자; 구불잘록창자는 원본에 없음) |
| 부신 | 연결 |
| 가로막 | 연결 |
| 동·정맥 | 대동맥·대정맥·체순환 혈관 |
| 근육·뼈 | 넙다리뼈·위팔뼈·위팔두갈래근 |

- 화면
  - `docs/development/img/step05a-explorer-whole.png`: 전체
  - `step05a-explorer-lung.png`: 오른허파 위엽 초점, 출처 Z-Anatomy CC BY-SA 표시
  - `step05a-explorer-liver.png`: `?focus=ana.liver`로 간 초점. DB 패널 검색 → 상세 → "이 장면에서 보기"는 앱 내장 브라우저에서 따로 확인했다(간 선택됨).
- 고친 결함
  - 전신 장면 구조에 `element_file_ids`가 없어 정보 패널이 멈췄다.
  - 정보 패널이 모든 출처를 "BodyParts3D (CC BY 4.0)"로 표시했다. 구조 데이터의 출처·라이선스를 쓰게 고쳤다.

## 19. 좌폐 및 우폐 모델 확보 결과
- 구조 ID
  - 왼허파 `cv.left_lung`(FMA7310, UBERON:0002168), 오른허파 `cv.right_lung`(FMA7309, UBERON:0002167)
  - 폐엽 5개: `ana.upper_lobe_of_right_lung`(FMA7333), `ana.middle_lobe_of_right_lung`(FMA7383), `ana.lower_lobe_of_right_lung`(FMA7337), `ana.upper_lobe_of_left_lung`(FMA7370), `ana.lower_lobe_of_left_lung`(FMA7371)
- 원본 확인
  - **BodyParts3D:** 폐엽 개념은 기관지 가지·구역 동맥·정맥 element뿐이다(예: FMA7333 = 62 element, 모두 기관지·혈관). 폐 실질 표면이 없다.
  - **Z-Anatomy:** `Superior/Middle/Inferior lobe of right lung`, `Superior/Inferior lobe of left lung` 메시가 있다(Subsurf 수정자). NC·출처 불명 객체가 아니다.
- 결과: `assets/anatomy/respiratory/za-lung-lobes.glb`(765 KB, 메시 5, 삼각형 42,144)
  - 도구: `tools/blender/za_extract_lungs.py`(`--disable-autoexec`)
  - 별도 CC BY-SA 4.0 파일이다. 출처 표기는 `assets/licenses/z-anatomy.md`에 있다.
  - 좌표: 같은 평행 이동 T를 빼서 BodyParts3D 원점에 맞췄다.
  - 정렬 확인: BodyParts3D 기관지 가지 정점이 폐엽 안에 들어오는 비율. 오른 위엽 88.8%, 오른 아래엽 94.5%, 왼 위엽 87.5%(같은 엽 기준 78.8% / 14.3% / 72.2%). 기하 근거일 뿐 해부학 검증이 아니다.
- 상태
  - 폐엽 5개 INTEGRATED(Explorer 전신 시범 장면에서 선택 가능)
  - 허파꽈리는 CONCEPTUAL(개념 모델)
  - 가슴막은 Z-Anatomy 후보(미변환)
  - 일반 개념 "허파(lung)"는 자체 모델이 없고 하위 유형(왼·오른허파)에 모델이 있다.

## 20. 기존 기능 회귀 테스트 (실제 실행)
| 테스트 | 결과 |
|---|---|
| tests/test_anatomy_registry.py (새) | 27/27 |
| Python 기존 14개 묶음 (biological_state 34, formula 25, causal 26, feedback 30, physiology_lesson 53, particle_commands 12, sandbox3d 38, scene_commands 30, engine 70, motion_commands 37, lesson 63, cardiac_cycle 27, bp3d_tools 13, asset_upgrade 42) | 모두 통과 |
| tests/animation-tests.html | 26/26 |
| tests/motion-tests.html | 32/32 |
| tests/physiology-tests.html | 21/21 |
| tests/particle-tests.html | 41/41 |

- Play 5개 콘텐츠 완료: 혈액순환 15/15, 심장주기 6/6, 혈역학 13/13, 압력수용체 반사 10/10, RAAS 10/10
- 다른 화면
  - Explorer 기본(심혈관) 장면: 구조 63개, 기존 검색 정상. 새 DB 패널의 뇌 → 전신 장면 링크
  - Sandbox PS 스트리밍: 새 호흡 자산 4개(Z-Anatomy 폐엽 포함) 95 ms
- GitHub Pages 호환
  - 배포 대상 파일만(`git ls-files`, `raw-data/`·`raw-models/`·`references/` 제외 확인) `/anatomy-flow/` 하위 경로로 복사했다.
  - Dashboard·검색·Explorer 전신 장면을 열어 404 0건이었다.
  - 실제 Pages는 커밋 전이라 **NOT TESTED**다.
- Python 게임 코드(`py/`)는 이번 단계에서 바꾸지 않았다(Worker 버전 그대로).
- Blender 파이프라인 수정
  - `bp3d_to_glb.py`: 첫 파트가 PART-OF일 때 축 검사 파일 경로 오류
  - asset 테스트 42/42

## 21. 데이터베이스 크기 및 검색 성능
| 항목 | 크기 |
|---|---|
| Registry 전체(공개) | 약 20 MB |
| 개념 12개 파일 | 12 MB (기본값 생략 전 21 MB) |
| 관계 | 2.9 MB |
| 검색 색인 12개 조각 | 4.3 MB (처음엔 meta 2 KB만) |
| 매핑 | 1.1 MB |
| ANATOMY_MASTER_CATALOG.csv | 3.4 MB |
| 새 GLB | 대표 장기 14 MB(뇌 8.2 MB), 폐엽 0.75 MB |

- 생성 시간(로컬): 가져오기 4개 약 5초, 병합 약 4초, 검사·색인·현황 각 1~3초
- 브라우저는 Registry 전체를 읽지 않는다(검색 색인 조각만, 필요할 때).
- 검색: 첫 질의 221 ms(조각 모두 불러오기 포함), 이후 4~13 ms
- 3D 객체는 검색 결과가 아니라 장면 자산에서만 만든다(지연 로딩).
- GitHub Pages는 JSON을 압축해 보낸다. 실제 전송량은 측정하지 않았다(NOT TESTED).

## 22. 미확보 모델 목록
- 핵심 목록 280개 중 모델 없음 114개(`coverage.json`, `ANATOMY_COVERAGE_REPORT.md`). 계통별 주요 항목:
  - **심혈관:** 심장 전도계(동방결절·방실결절), 심실사이막, 힘줄끈, 유두근(독립), 심장막, 세동맥·세정맥, 목동맥팽대
  - **림프:** 림프관·림프모세관·가슴림프관·오른림프관(Z-Anatomy 림프절 후보만)
  - **소화:** 입안·인두·항문, 온쓸개관, 창자벽·창자융모·간소엽·이자섬
  - **내분비:** 부갑상샘, 부신겉질·속질(부신 전체만 있음)
  - **외피:** 피부 층(진피·피부밑조직), 털집·땀샘·피지샘·손발톱
  - **근육:** 어깨세모근·큰가슴근·넙다리네갈래근·장딴지근 등(BodyParts3D 원본은 있음, 미변환), 근육 조직
  - **신경·감각:** 눈·귀(속귀·가운데귀), 코안, 맛봉오리, 신경얼기, 척수신경, 교감·부교감·장신경계(계통 개념), 척수 전체
  - **생식:** 여성 생식기관 전체(난소·자궁관·자궁 목·질·자궁속막), 유방. 자궁·태반은 HRA 참조 장기(미다운로드)
  - **미세:** 세포·세포 소기관·분자 모델(UNKNOWN 1,873, 개념 모델 3개만)

## 23. 라이선스 미확인 데이터
| 항목 | 상태 | 조치 |
|---|---|---|
| FMA 온톨로지 원본 | 재배포 범위 확인 전 | 원본을 쓰지 않고 ID만 사용 |
| Z-Anatomy 이름 후보 282개 구조 | 파일 라이선스는 CC BY-SA. 객체별 원출처는 확인 전 | 변환 전에 객체마다 확인(05-B) |
| Z-Anatomy NC 가능성 22개·출처 불명 3개 | 제외 | 쓰지 않음 |
| HRA 3D 참조 장기 GLB 81개 | 카탈로그는 CC BY 4.0. 파일별 확인·다운로드 전 | 05-B에서 파일별 확인 |
| HRA Allen 뇌 표의 비 Uberon ID 584행 | 표는 CC BY 4.0, ID 체계 매핑 전 | 연결하지 않음 |
| 한글 용어 초안 48개 | 라이선스 문제는 아님(Claude 작성). 출처 검토 전 | AI_DRAFT 표시 |
| OrganUI | 사용 안 함 | — |

## 24. 의학적 검토 필요 항목
1. 한글 용어 355개: 표준어·한자어 대응과 강의 표현. LECTURE_SEEN은 용어가 나온다는 뜻일 뿐 같은 개념인지는 확인 전이다.
2. 계통 배정: 4개 이상 계통 13개. 예: 뇌하수체가 생식계에 속함(Uberon 계층 결과). 계통 미지정 2,601개.
3. 영역: 이름 규칙(NAME_RULE)으로 정한 것(예: 뇌 → 머리). 영역 미지정이 많다.
4. 규모: 기능 단위 목록(Claude 선택), 분자 수준 이름 규칙, UNKNOWN 4,530개
5. 원본 element 변환으로 엔진 연결이라 센 641개(예: 폐엽이 기관지만으로 INTEGRATED가 되던 문제를 Z-Anatomy로 보완)
6. 좌우: 상위와 다른 좌우 4건. MIDLINE을 정하지 않았다.
7. 기존 ID 병합 2건
   - `reg.aortic_arch` → `cv.aorta`: 04-C 준비 데이터의 "대동맥활" 표시가 대동맥 전체 모델 노드를 가리키고 있었다.
   - `reg.right_common_carotid` → `cv.right_common_carotid_artery`
8. 기전별 필요 구조: 강의 용어 자동 연결(AUTO_TERM_MATCH) 전부, 미연결 용어(예: 신경·감염 기전)
9. Z-Anatomy 폐엽 정렬(87~95%)과 폐엽 경계
10. HRA 표 경로를 LOCATED_IN으로만 쓴 결정

## 25. STEP 05-B에서 변환할 모델 목록
- 실제 데이터로 점수를 매겼다: 강의 기전 3 + 강의 용어 2 + 핵심 목록 2 + 장기 수준 1 + 확보율 낮은 계통 1
- 결과: 후보 110개. 상위 40개는 `ANATOMY_COVERAGE_REPORT.md`에 있다.
| 순위 | 구조 | 원본 |
|---|---|---|
| 1 | 큰창자(전체) | BodyParts3D |
| 2 | 뇌하수체 뒤엽 | Z-Anatomy 후보 |
| 3 | 뇌하수체 | BodyParts3D |
| 4 | 작은창자 | BodyParts3D |
| 5 | 교감신경줄기(일반) | Z-Anatomy 후보 |
| 6 | 요도 | BodyParts3D |
| 7 | 방광 | BodyParts3D |
| 8 | 미주신경(일반) | Z-Anatomy 후보 |
| 9 | 뇌하수체 앞엽 | Z-Anatomy 후보 |
| 10 | 입안 | BodyParts3D |
| 11~13 | 동맥·가슴막·정맥 | BodyParts3D / Z-Anatomy |
| 14~ | 갓돌림신경, 손목뼈, 목뼈, 빗장뼈, 꼬리뼈 … | |

- 05-B 전에 정할 것
  1. 여성 생식기관 등 BodyParts3D·Z-Anatomy에 없는 구조를 HRA(Visible Human 여성) 모델로 받을지. 다른 인체라 좌표·크기 정렬 방법이 필요하다.
  2. 큰 GLB(뇌 8.2 MB) 압축(Draco·Meshopt) 여부: 파일 크기와 디코딩 시간을 실제로 재고 정한다.
  3. 한글 용어 검토 방식(강의 대조 우선)
  4. Play·Explorer 공통 캐시·스트리밍 통합
- **STEP 05-B 진행 가능:** Registry·후보 목록·변환 파이프라인·스트리밍이 준비됐다.
