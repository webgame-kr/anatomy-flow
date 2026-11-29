# STEP 05-C 보고서 — 미세 해부학·세포·분자 모델 라이브러리

작성: 2026-11-29

## 이 보고서의 원칙
- 실제로 실행한 검증만 PASS로 적는다.
- 헤드리스 Edge(SwiftShader 소프트웨어 WebGL) 측정값은 이 개발 PC의 값이다. GPU·모바일 성능이 아니다.
- 모든 미세 장면은 **독립 확대 장면**이다. 장기 안의 실제 위치에 정합하지 않았다.
- 모델 출처 상태
  - 세포·조직·기능 단위·세포소기관·막 장면: **절차 생성 교육용 개념 모델**(`PROCEDURAL_CONCEPTUAL`)
  - 분자: **RCSB PDB 실험 구조**(`EXPERIMENTAL_STRUCTURE`) 20개, **CCD 표준 좌표**(`REFERENCE_COORDINATES`, 실험 구조 아님) 18개
- 예측 구조(AlphaFold)는 받지 않았다. 분자 동역학 시뮬레이션은 만들지 않았다.
- 전문가 검토를 받은 모델은 없다. 모든 절차 모델은 `EXPERT_REVIEW_PENDING`이다.
- 교재·강의자료 원문은 이 보고서에 옮기지 않았다.
- 세포 크기는 교과서 일반 수치이며, 강의자료와 대조하지 않았다.

## 0. 한눈에 보기

| 구분 | 수 | 비고 |
|---|---|---|
| 미세 모델(장면·GLB) | **152** | 조직 19 · 기능 단위 29 · 세포 56 · 세포소기관 8 · 막 2 · 분자 38 |
| 관찰·선택 가능한 구성 요소 | **1,039** | 장면 구조 트리에서 하나씩 선택·숨김 가능 |
| Registry에 연결된 모델 | 108 | `registry_id` |
| Registry에 연결된 구성 요소 | 428 | CL·GO·Uberon 개념 |
| Registry에서 미세 모델과 이어진 개념 | 225 | 220개는 `CONCEPTUAL`로 표시. 나머지 5개는 이미 장기 모델이 있어 `INTEGRATED` 그대로 |
| 실험 구조(PDB) / 표준 좌표(CCD) / 예측 구조 | 20 / 18 / **0** | |
| 전문가 검토 완료 | **0** | |
| GLB 합계 | 15.3 MB | Draco + GPU 인스턴싱 |
| 기준 목록(요구서 6~23장) | 139개 중 124개 있음 | 이름 일치 검사일 뿐 해부학 검증이 아니다 |
| 새 테스트 | `tests/test_micro_library.py` 44/44 | |

**세 가지 수를 따로 센다**
- 등록 구조 수: Registry 17,419개(변화 없음)
- 실제 모델 수: 152
- 엔진에서 관찰 가능한 구조 수: 1,039

![세포 내부(일반 동물세포)](img/step05c-org-cell-overview.png)

## 1. STEP 05-B의 실제 구현 상태
- 커밋 `00cde00`으로 main에 푸시했다. Pages 배포를 확인했다(05-B 보고서).
- 05-B 결과물
  - 전신 모델 라이브러리: BodyParts3D element 2,229개, Z-Anatomy 보완 9 패키지, GLB 74개
  - Explorer 전신 Atlas
- 05-C는 그 위에 붙였다.
  - Atlas 정보 패널의 "▼ 미세 구조로 확대" 링크가 미세 장면을 연다.
  - Atlas 장기 ID는 미세 모델 `parents`의 `atlas:<id>`로 잇는다.
- 05-B에서 남은 것(여성 생식기관·속귀 등 미확보, 전문가 검토 전)은 그대로다.

## 2. 활용한 공개 데이터베이스

| 데이터 | 쓴 방법 | 라이선스 | 받은 것 |
|---|---|---|---|
| RCSB PDB mmCIF | 단백질 실험 구조 원자 좌표·방법·해상도·생물종·UniProt 참조(struct_ref) | CC0 1.0 | 20 항목 |
| PDB Chemical Component Dictionary | 소분자 이상 좌표(ATP·포도당·물·이온·신경전달물질 등) | CC0 1.0 | 18 항목 |
| Cell Ontology (CL) · Gene Ontology (GO) · Uberon | 05-A Registry에 이미 있는 개념 ID만 연결 | CC BY 4.0 | 새로 받지 않음 |
| AlphaFold DB | 쓰지 않음(예측 구조 0개) | CC BY 4.0 | 받지 않음 |
| 현미경 영상·논문 그림·교육 일러스트 | 쓰지 않음(따라 그리지 않음) | — | — |

- **다운로드 승인:** 사용자 승인("모두 허용") 범위만 받았다. PDB 20개와 CCD 18개, 합계 38개 파일, 4.85 MB다.
- **원본 보관:** 원본은 `raw-data/pdb/{entries,ccd}`(Git 제외)에 있고 sha256은 `FILE_MAP.csv`에 있다.
- **받지 않은 것:** 전체 데이터베이스는 내려받지 않았다.
- **외부 ID**
  - PDB·CCD ID는 받은 파일 이름에서 썼다.
  - UniProt ID는 mmCIF `struct_ref`에서 읽은 값을 형식 검사한 뒤 썼다.
  - CL·GO ID는 Registry에 있는 값만 썼다. 새로 만든 외부 ID는 없다.

## 3. 실제 다운로드·변환한 모델
- **분자(38):** `assets/anatomy/micro/molecules/`
  - 단백질의 표현 4가지
    - 리본: 사슬별 Cα 관
    - 공간 채움: 원소별 구, GPU 인스턴싱, 기본 숨김
    - 근사 표면: 원자 부피 → 메시, 반투명
    - 리간드: 공-막대
  - 소분자는 공-막대와 공간 채움으로 만들었다.
  - 메타데이터는 `docs/development/MOLECULAR_ASSET_REGISTRY.csv`에 있다(방법·해상도·생물종·올리고머·UniProt·가공 방법).
- **분자 대장의 주의 표시**
  - `mol.beta2_adrenergic`(2RH1)은 T4 리소자임 융합 구조다(생물종 2개).
  - `mol.kv_chimera`(2R9R)는 Kv1.2–2.1 키메라다.
  - `mol.nachr`(2BG9)는 시끈가오리(Torpedo) 구조다. 사람 구조가 아니다.
- **절차 생성 모델(114):** Blender 공장으로 만들었다(10장).

| 종류 | 파일 | KB | 저장 삼각형 | 그리는 삼각형(인스턴스 포함) | 구성 요소 |
|---|---|---|---|---|---|
| 세포 | 56 | 1,093 | 268,060 | 268,060 | 310 |
| 세포소기관 | 9 | 267 | 57,164 | 119,128 | 55 |
| 막 수송 | 1 | 990 | 168,180 | 399,540 | 18 |
| 조직 | 19 | 1,005 | 240,372 | 3,604,104 | 85 |
| 기능 단위 | 29 | 1,991 | 353,558 | 10,918,586 | 263 |
| 분자 | 38 | 9,588 | 1,288,360 | 4,117,300 | 308 |

"그리는 삼각형"은 모든 레이어를 켰을 때의 값이다. 분자의 공간 채움 레이어는 기본으로 숨겨져 있다. 레이어는 장면마다 따로 불러오므로 합계를 한 화면에 그리지 않는다.

## 4. 조직 라이브러리 구현 결과
19개 조직 장면을 만들었다.
- **상피:** 단층편평, 단층입방, 단층원주(+술잔세포), 거짓중층섬모원주, 중층편평, 이행, 샘상피(샘꽈리)
- **결합:** 성긴결합조직, 치밀규칙결합조직(힘줄), 지방조직, 유리연골, 혈액, 세포외기질
- **근육:** 골격근, 심근(사이원판), 평활근
- **신경:** 신경조직(뉴런·신경교세포), 말초신경 단면, 말이집 신경섬유(랑비에 결절)

반복 세포는 세포 라이브러리 템플릿을 GPU 인스턴싱으로 그렸다. 탄력연골·섬유연골은 없다(21장).

![중층편평상피](img/step05c-tis-stratified-squamous.png)
![혈액](img/step05c-tis-blood.png)

## 5. 세포 라이브러리 구현 결과
- **세포 수:** 56종. 묶음별로 혈액·면역 13, 조직 15, 장기 특이 23, 신경 5다. 54종에 CL ID가 있다(Registry 값).
- **형태 원형 15종:** prism 20, round 17, branched 5, spindle 3과 특수 원형 11종(적혈구 양오목 원반, 혈소판, 술잔세포, 지방세포, 다핵 골격근섬유, 심근세포, 파골세포, 뉴런, 발세포, 정자, 난자)
- **세포소기관 구성은 세포마다 다르다(테스트로 확인)**
  - 성숙 적혈구: 핵·미토콘드리아 없음
  - 혈소판: 핵 없는 세포 조각
  - 호중구: 분엽핵
  - 형질세포: 바퀴살 핵
  - 골격근섬유: 가장자리 다핵
- **세포 특징(features):** 미세융모, 섬모, 점액, 멜라닌 과립, 말이집, 축삭 둔덕, 시냅스 말단 등
- **목록:** `docs/development/CELL_MODEL_LIBRARY.json`. 원형·크기(µm)·구성 부품·CL·사용처(어느 조직·기능 단위에 쓰였는지)를 적었다.

![적혈구](img/step05c-cell-erythrocyte.png)
![다극 뉴런](img/step05c-cell-neuron-multipolar.png)
![발세포](img/step05c-cell-podocyte.png)
![정자](img/step05c-cell-spermatozoon.png)

## 6. 세포소기관 구현 결과
- **세포소기관 장면 8개**
  - 세포 내부 단면
  - 핵(핵막·핵공·핵소체·염색질)
  - 미토콘드리아(능선·ATP 합성효소)
  - 소포체·골지체·수송소포
  - 세포골격
  - 중심체
  - 리보솜(개념)
  - 리소좀·과산화소체
- **막 장면 2개:** 소포 수송(세포내섭취·세포외배출), 세포막 수송
- **구성 요소의 GO ID:** Registry에 있는 개념만 붙였다(`go_id`).
- **기준 목록 16개 중 15개가 있다**
  - 없음: 엔도솜
  - 단독 모델 없음: 세포연접. 상피 장면의 구성 요소로만 있다(GAPS).
- **막 수송 장면** (`mem.plasma_membrane_transport`)
  - 인지질·콜레스테롤 인스턴스 이중층이 있다.
  - PDB 실험 구조 7개의 표면을 막에 꽂았다: Na⁺/K⁺-ATPase, Nav1.5, Kv, GLUT1, SGLT1, 아쿠아포린-1, nAChR.
  - 수송 방향은 화살표와 이온으로 보여 준다. 위가 세포 밖, 아래가 세포 안이다.
  - Anchor는 수송 지점마다 있다.
  - 막 안 방향(세포질 쪽)은 경험적 추정이다. OPM 데이터와 대조하지 않았다(20장).

![미토콘드리아](img/step05c-org-mitochondrion.png)
![세포막 수송](img/step05c-mem-plasma-membrane-transport.png)

## 7. 분자 라이브러리 구현 결과
- **단백질 20개**
  - 헤모글로빈 산소형·탈산소형
  - 수송 단백질: Na⁺/K⁺-ATPase, Nav1.5, Kv, Cav1.1, AQP1, GLUT1, SGLT1
  - 호르몬·항체: 인슐린, 글루카곤, IgG
  - 수용체: nAChR, β2 수용체
  - 효소: ACE, 레닌, 아세틸콜린에스터레이스
  - 근육 단백질: 액틴, 미오신 S1, 트로포닌
- **소분자 18개:** CCD 표준 좌표다.
- **표시**
  - 장면 배지와 장면 정보에 출처 상태(실험 구조 / 표준 좌표)를 적었다.
  - `credits`에 RCSB PDB를 표기했다.
  - 검증 상태 `SOURCE_CONFIRMED`는 받은 파일의 ID·방법·해상도·생물종을 확인했다는 뜻일 뿐이다.
- **표면:** 원자 부피에서 만든 근사 표면이다. SES/SAS 계산이 아니다.
- **움직임:** 분자 동역학이 아니다. 시험 장면의 움직임은 교육용 연출이다.

![헤모글로빈(산소형)](img/step05c-mol-hemoglobin-oxy.png)
![Na⁺/K⁺-ATPase](img/step05c-mol-na-k-atpase.png)
![ATP(CCD 표준 좌표)](img/step05c-mol-atp.png)

## 8. 인체 계통별 미세 구조 확보 현황
기준 목록 결과다. 자세한 표는 `MICRO_ANATOMY_COVERAGE.md`에 있다. 일치는 이름 검사일 뿐 해부학 검증이 아니다.

| 계통 | 있는 장면 | 없는 것 |
|---|---|---|
| 호흡 | 폐포·호흡세기관지, 호흡막, 세기관지 벽, 기관 점막, 제2형 폐포세포 | — |
| 비뇨 | 네프론(피질·수질옆), 콩팥소체·토리곁장치, 여과 장벽, 근위세뇨관 단면, 집합관 세포, 이행상피 | — |
| 심혈관 | 혈관벽 4종, 모세혈관 3형, 심근 조직, 혈액 | 판막 조직, 죽상경화반(병태) |
| 신경 | 뉴런, 시냅스, 신경근육접합부, 말이집 섬유, 말초신경 | 혈액뇌장벽 장면 |
| 근육 | 근절(수축 클립), 골격근·평활근 | 근형질세망·T세관 |
| 소화 | 융모, 소화관 벽 4층, 위샘, 간소엽, 이자섬·샘꽈리 | 침샘 |
| 내분비 | 갑상샘 소포, 부신 피질·수질, 이자섬 | 뇌하수체 |
| 림프·면역 | 림프절, 림프모세혈관, 지라 | 가슴샘 |
| 피부 | 피부 단면(정상): 표피 5층·진피·피하·털집·샘·수용체 | 손상 피부(정상과 분리해 다음 단계) |
| 뼈 | 골단위·해면골·골수, 관절연골 | 성장판 |
| 생식 | 남: 정세관 / 여: 난포 발달·자궁내막 / 임신: 태반 융모(따로) | — |

![폐포](img/step05c-fu-alveolar-acinus.png)
![네프론](img/step05c-fu-nephron.png)
![콩팥소체](img/step05c-fu-renal-corpuscle.png)
![시냅스](img/step05c-fu-synapse.png)
![장융모](img/step05c-fu-villus.png)
![피부](img/step05c-fu-skin.png)
![간소엽](img/step05c-fu-hepatic-lobule.png)
![골조직](img/step05c-fu-bone-tissue.png)
![림프절](img/step05c-fu-lymph-node.png)
![정세관](img/step05c-fu-seminiferous-tubule.png)
![태반 융모](img/step05c-fu-placental-villus.png)

## 9. Tissue Assembly System
- **사양:** `tools/anatomy/micro/assembly_specs.json`. 코드를 고치지 않고 JSON만으로 장면을 만든다(builder `assembly`).
- **구성:** 세포 라이브러리 템플릿 + 배치 규칙
  - 배치 규칙: `hex_grid`, `on_cylinder`, `on_sphere`, `scatter_box`, `along_path`, `explicit`
  - 옵션: offset, every / skip_every(섞기), scale_xyz, inward, keep(남길 세포소기관)
  - 층: slab, cylinder, sphere
  - 그 밖: 관(tubes), 섬유(fibers), Anchor
- **JSON 정의 장면 6개:** 단층입방상피, 단층원주상피, 지방조직, 혈액, 근위세뇨관 단면, 세기관지 벽
- **배열 근거:** 장면마다 `arrangement_basis`로 근거를 밝혔다. 세포 수·비율은 교육용 배열이다. 예를 들어 혈액 장면의 적혈구 : 백혈구 비율은 실제 비율이 아니다.
- **나머지 장면:** Python 빌더(`builders_tissue.py`, `builders_units.py`)로 만들었다. 같은 `Scene.cell_array` 배치 함수를 쓴다.
- **목록:** `TISSUE_ASSEMBLY_CATALOG.json`
  - 장면별 세포 배열(세포 ID·인스턴스 수·레이어)
  - 고유 구조
  - GPU 인스턴스 수: 전체 32,432

![근위세뇨관 단면(JSON 조립)](img/step05c-fu-proximal-tubule-section.png)
![세기관지 벽(JSON 조립)](img/step05c-fu-bronchiole-wall.png)
![단층원주상피(JSON 조립)](img/step05c-tis-simple-columnar.png)

## 10. Blender 자동 모델 제작 도구
- **위치:** `tools/blender/micro/`
  - `lib.py`: 도형·의사색 팔레트·Instancer
  - `cells.py`: 세포 원형
  - `builders*.py`: 조직·기능 단위·분자
  - `factory.py`: 작업 실행
- **실행:** `tools/anatomy/micro_build.py`
  - Blender 5.3 헤드리스 4개를 병렬로 돌린다.
  - 작업은 cells / organelles / membrane / tissues(a·b) / units(a·b) / molecules다.
- **기록:** 모델마다 매개변수·seed·공장 버전(`05c-1`)·Blender 버전·부품별 삼각형·인스턴스 수를 `tools/out/b05c/*_report.json`과 `*.meta.json`에 남긴다. 같은 seed로 다시 만들면 같은 형상이 나온다.
- **인스턴싱**
  - `micro_instancer.py`가 사이드카 행렬을 glTF `EXT_mesh_gpu_instancing`으로 넣는다. Three.js에서는 InstancedMesh가 된다.
  - Z-up → Y-up 변환: G = C·M·C⁻¹
  - 인스턴싱 사용 모델: 20개 이상(테스트)
- **애니메이션:** 근절 `contract` 클립 1개. NLA 트랙으로 내보냈고 위치 키프레임에도 µm 배율을 적용했다.
- **실행 시간:** 모델별 Blender 시간 합계는 약 157초다(분자 132초 포함). 병렬로 돌렸으므로 실제 걸린 시간은 이보다 짧다.

## 11. 실제 모델과 개념 모델 구분
- **출처 상태**(`model_origin`)와 **검증 상태**(`verification`)를 따로 적었다. 적은 곳: index·catalog·장면 배지·meta.json·자산 대장·매니페스트.

| model_origin | 수 | 뜻 |
|---|---|---|
| EXPERIMENTAL_STRUCTURE | 20 | PDB 실험 구조(X선·cryo-EM·전자 결정학) |
| REFERENCE_COORDINATES | 18 | CCD 이상 좌표. 실험 구조 아님 |
| PROCEDURAL_CONCEPTUAL | 114 | 절차 생성 교육용 개념 모델 |
| PREDICTED_STRUCTURE / IMAGING_DERIVED / MANUAL_CONCEPTUAL | 0 | 없음 |

| verification | 수 |
|---|---|
| SOURCE_CONFIRMED | 38(분자) |
| EXPERT_REVIEW_PENDING | 114 |
| GEOMETRY_CHECKED · COURSE_MATERIAL_CHECKED · EXPERT_REVIEWED | 0 |

- **REFERENCE_COORDINATES:** 요구서 목록에 없는 상태다. CCD 소분자를 실험 구조로 잘못 표시하지 않으려고 더했다.
- **Registry:** 미세 모델이 연결된 개념은 `CONCEPTUAL`로 두었다. 실제 해부 모델(INTEGRATED)로 올리지 않았다.
  - 예: 네프론은 05-B까지 MISSING이었고, 이제 CONCEPTUAL이다.

## 12. 다중 규모 관찰 전환
- **수준 7개:** BODY · ORGAN · TISSUE · FUNCTIONAL_UNIT · CELL · ORGANELLE · MOLECULAR
  - `scale-manager.LEVELS`와 Python `scene_commands.LEVELS`·`content_loader.LEVELS`에 FUNCTIONAL_UNIT·ORGANELLE을 더했다.
  - 테스트로 둘이 같은지 확인한다.
- **전환 표:** `content/anatomy/micro/scale-transitions.json`. 연결 194개는 모델 parents/children에서 만들었다.
  - 예: 네프론 → 근위세뇨관 단면 → 근위세뇨관 세포 → 세포막 수송 → 아쿠아포린-1 → 물
- **Explorer**
  - Atlas 장기 정보 패널의 "▼ 미세 구조로 확대" 링크로 들어간다.
  - 배지에 상위·하위 수준 링크가 있다. `from` 매개변수로 돌아가기 링크를 만든다.
  - 장면마다 "독립 확대 장면 · 1 장면 m = 실제 X"를 표시한다.
- **Play 학습 전환(`scale_change`):** 같은 Actor와 Python 학습·생리 상태를 유지한다(04-A 기능). 미세 라이브러리 장면을 Play 장면으로 `register`하는 연결은 아직 하지 않았다 → **PARTIAL**

![Atlas 오른콩팥 → 미세 구조 링크(네프론)](img/step05c-atlas-micro-link.png)

- Atlas 정보 패널의 "▼ 미세 구조로 확대" 링크는 모델 구조(예: 오른콩팥 `reg.right_kidney`, 오른폐 `cv.right_lung`)에만 나온다.
- 상위 그룹 구조(예: "콩팥" 묶음)에는 아직 나오지 않는다. 05-D에서 그룹으로 넓힌다.
- 미세 장면 배지의 "▲ 상위 규모" 링크는 Atlas 장기로 돌아간다(`?scene=atlas&focus=`).

## 13. Micro Anatomy Explorer 화면
- **주소:** `explorer.html?scene=micro&id=<ID>`. id는 index의 허용 목록으로 검사한다.
- **화면 구성**
  - 왼쪽: 수준별 모델 목록
  - 위: 배지(배율·출처 상태·검증 상태·상위/하위 링크)
  - 구조 트리: 레이어별
  - 오른쪽 정보 패널: 구성 요소 선택·격리·투명·숨김
  - 처음 열 때 모델에 맞춰 카메라를 맞춘다(`fit_on_start`).
- **장면 설정:** 레이어 기본 숨김·투명도가 있다. 예: 분자 공간 채움 숨김, 표면 0.5, 근절 막 숨김, 피부 진피·피하 0.3.
- **화면:** 이 보고서의 그림 27장이 Explorer 미세 장면 화면이다. 헤드리스 Edge, 1440×900으로 찍었다.

## 14. 테스트 콘텐츠 실행 화면 (Sandbox MTA~MTG)
- **만든 도구:** `tools/content/make_micro_test_scenes.py`
- **데이터:** `content/sandbox/micro/test-*.json`(motion·particles·anim). 장면은 `scenes.json` 끝에 덧붙였다.
- **표시:** 입자 수·속도·움직임은 교육용 연출이며 실제 확산·여과·분자 동역학이 아니라고 장면 설명에 적었다.

| 장면 | 기전 | 실행 결과(헤드리스, Python ready) | 콘솔 오류 |
|---|---|---|---|
| MTA | 가스 교환(호흡막) | 버튼 "적혈구 추적 + 이동" → O₂·CO₂·적혈구 Emitter running, Hero 적혈구가 경로 `ma.cap` 이동 | 0 |
| MTB | 사구체 여과 | 여과액·단백질(막힘)·혈구 Emitter running, 적혈구 들세동맥 → 날세동맥 이동 | 0 |
| MTC | 신경 전달(시냅스) | 활동전위 신호 Actor 이동 → 신경전달물질·Ca²⁺ Emitter running | 0 |
| MTD | 근수축(근절) | 클립 `contract` 재생. 표본 측정에서 얇은 필라멘트가 같은 Z선과 함께 움직이고 Z선 간격이 줄어듦(이전 검증 jobs-d) | 0 |
| MTE | 융모 흡수 | 내강 포도당 → 문맥, 지방 → 유미관(림프) Emitter running | 0 |
| MTF | 피부 | 진피 혈관 혈류 Emitter running. 손상 상태는 Anchor 자리만(별도 모델 예정) | 0 |
| MTG | 막 수송 | 펌프 Na⁺·K⁺, SGLT1, GLUT1, 아쿠아포린, Nav, Kv Emitter 8개 running | 0 |

![MTA 가스 교환](img/step05c-sb-mt-a.png)
![MTB 사구체 여과](img/step05c-sb-mt-b.png)
![MTC 신경 전달](img/step05c-sb-mt-c.png)
![MTD 근수축](img/step05c-sb-mt-d.png)
![MTE 융모 흡수](img/step05c-sb-mt-e.png)
![MTF 피부](img/step05c-sb-mt-f.png)
![MTG 막 수송](img/step05c-sb-mt-g.png)

- MTG 화면에서 위아래로 길게 뻗은 단백질은 Cav1.1 복합체(5GJV)다. 세포 밖 α2δ와 세포 안 β 단위를 포함한 실험 구조라서 그렇다.
- 막 방향(세포질 쪽)은 추정이라 검토가 필요하다(20장).

## 15. 기존 엔진 연동 결과
- **Asset**
  - 매니페스트(`content/assets/manifest.json`)에 미세 자산 152개가 있다.
    - `micro_level`
    - `scale_level`: tissue / cell / molecule
    - `coordinate_system: micro-independent`
    - `anatomical_ids`: 모델 개념 + 구성 요소 개념
  - 자산 대장에 `micro-*` 152행과 sha256이 있다.
- **Registry:** merge_catalogs에 `MICRO_MODEL` / `MICRO_EXPERIMENTAL` 연결을 더했다. 검사기 오류는 0이다.
- **Explorer:** anatomy-manager·레이어·구조 선택·격리·Anchor를 그대로 다시 썼다. 새로 더한 것은 micro-panel 하나다.
- **Sandbox**
  - 이동: Actor·경로
  - 입자: Emitter와 Python `particles` 명령
  - 애니메이션: GLB 클립 `md.contract`
- **생리 상태 엔진(Biological State)**
  - 미세 시험 장면에 생리 상태 바인딩(`kind: particles` 배율)은 아직 연결하지 않았다.
  - 입자·이동은 Python이 명령으로 켜고 끈다. 기존 생리 시각 연결 테스트(physiology-tests 21/21)는 통과했다.
  - → 16번 기준은 **PARTIAL**

## 16. 실제 파일 크기와 삼각형 수
3장 표 참고. 큰 파일은 다음과 같다.

| 모델 | KB | 저장 삼각형 | 그리는 삼각형 |
|---|---|---|---|
| Cav1.1 (5GJV) | 1,284 | 145,364 | 583,324 |
| Na⁺/K⁺-ATPase (3KDP) | 1,143 | 120,396 | 532,856 |
| 세포막 수송 장면 | 990 | 168,180 | 399,540 |
| nAChR (2BG9) | 854 | 97,520 | 395,920 |
| Kv (2R9R) | 664 | 70,912 | 300,692 |
| IgG (1HZH) | 635 | 73,060 | 284,500 |

미세 모델 전체는 15.3 MB다. 장면마다 GLB 1개만 지연 로딩한다.

## 17. 성능 테스트
측정 방법은 다음과 같다.
- 도구: `node tools/validation/cdp-shot.mjs`, `measure_ms: 2000`
- 측정값: requestAnimationFrame 간격 2초
- 환경: **헤드리스 Edge SwiftShader(소프트웨어 WebGL), 1440×900, 이 개발 PC**

이 값은 GPU 성능도 모바일 성능도 아니다. 실제 기기 측정은 **NOT TESTED**다. GPU 메모리 용량은 측정하지 않았다.

| 장면 | 로드(ms) | SW FPS | SW p95(ms) | draw | 그린 삼각형 | GPU 요청 FPS |
|---|---|---|---|---|---|---|
| `org-cell-overview` | 1,041 | 16 | 83.4 | 19 | 46,496 | 60 |
| `cell-erythrocyte` | 1,484 | 24.7 | 50.1 | 1 | 2,560 | 60 |
| `cell-neuron-multipolar` | 1,369 | 23.2 | 50.1 | 13 | 10,716 | 60 |
| `cell-podocyte` | 328 | 23.6 | 50.1 | 5 | 5,964 | 60 |
| `cell-spermatozoon` | 1,236 | 25.8 | 50 | 5 | 3,936 | 60 |
| `org-mitochondrion` | 1,058 | 22.2 | 50.1 | 7 | 5,936 | 60 |
| `mem-plasma-membrane-transport` | 1,167 | 4.5 | 366.6 | 20 | 399,540 | 60 |
| `mol-hemoglobin-oxy` | 1,847 | 13.7 | 83.4 | 5 | 77,348 | 60 |
| `mol-na-k-atpase` | 1,791 | 10.3 | 150 | 9 | 143,408 | 60 |
| `mol-atp` | 1,179 | 24.9 | 50.1 | 6 | 4,740 | 60 |
| `tis-stratified-squamous` | 524 | 2.9 | 666.6 | 18 | 891,304 | 60 |
| `tis-blood` | 2,028 | 6 | 166.7 | 25 | 372,300 | 60 |
| `tis-simple-columnar` | 1,228 | 6 | 283.3 | 16 | 254,864 | 60 |
| `fu-alveolar-acinus` | 1,328 | 10.4 | 116.6 | 28 | 171,072 | 60 |
| `fu-nephron` | 1,619 | 22.8 | 50.1 | 20 | 12,700 | 60 |
| `fu-renal-corpuscle` | 942 | 11.9 | 133.2 | 17 | 144,400 | 60 |
| `fu-synapse` | 1,388 | 20 | 66.7 | 11 | 17,440 | 60 |
| `fu-sarcomere` | 1,393 | 20.2 | 66.7 | 16 | 20,240 | 60 |
| `fu-villus` | 1,162 | 1 | 1000 | 62 | 3,247,616 | 60 |
| `fu-skin` | 2,945 | 7 | 250 | 37 | 313,928 | 60 |
| `fu-hepatic-lobule` | 1,621 | 1.7 | 850 | 15 | 1,431,636 | 60 |
| `fu-bone-tissue` | 2,470 | 2.7 | 700 | 22 | 1,127,984 | 60 |
| `fu-lymph-node` | 2,167 | 22.8 | 50.1 | 10 | 6,300 | 60 |
| `fu-seminiferous-tubule` | 1,376 | 3.4 | 400 | 20 | 789,560 | 60 |
| `fu-placental-villus` | 2,083 | 22.8 | 50.1 | 5 | 4,228 | 60 |
| `fu-bronchiole-wall` | 1,308 | 2.7 | 683.3 | 16 | 1,787,472 | 60 |
| `fu-proximal-tubule-section` | 1,917 | 3.9 | 416.6 | 14 | 459,824 | 60 |

- **SW(SwiftShader, CPU로 그림)**
  - 세포·분자·작은 기능 단위는 20~26 fps다.
  - 인스턴스가 많은 장면은 1~7 fps다: 장융모 3.2M, 세기관지 1.8M, 간소엽 1.4M, 골조직 1.1M 삼각형.
- **GPU 요청(`NF_GPU=1` 헤드리스)**
  - 27개 장면 모두 60 fps였다(수직 동기화 상한, p95 16.9 ms).
  - 헤드리스 창의 값이므로 실제 화면 성능으로 일반화하지 않는다.
- **모바일:** NOT TESTED. 무거운 장면(삼각형 100만 이상 5개)은 모바일에서 품질 단계별로 인스턴스 수를 줄일 수 있어야 한다. 아직 품질 관리자(quality-manager)와 연결하지 않았다 → 05-F
- **로드 시간:** 장면 GLB 1개 지연 로딩 + Draco 디코딩 기준 0.3~3 초(SW)다.
- **자원 해제:** 장면 전환은 페이지 이동이다. 같은 페이지 안 장면 전환의 GPU geo/tex 누수 검사는 하지 않았다(NOT TESTED).

## 18. 기존 기능 회귀 테스트

| 테스트 | 결과 |
|---|---|
| `python tests/test_micro_library.py` (새로 작성) | 44/44 |
| `test_anatomy_library.py` | 37/37 |
| `test_anatomy_registry.py` | 27/27 (네프론 기대값을 MISSING → CONCEPTUAL로 고침: 미세 개념 모델이 생겼기 때문) |
| `test_engine` 70 · `test_sandbox3d` 38 · `test_scene_commands` 30 | 모두 통과 |
| `test_lesson` 63 · `test_motion_commands` 37 · `test_cardiac_cycle` 27 | 모두 통과 |
| `test_biological_state` 34 · `test_formula_engine` 25 · `test_causal_engine` 26 · `test_feedback_engine` 30 · `test_physiology_lesson` 53 · `test_particle_commands` 12 | 모두 통과 |
| `tools/asset-processing/test_asset_upgrade.py` | 42/42 (처음에 1개 실패: 미세 자산의 라이선스 파일 `assets/licenses/micro-models.md`가 없었음 → 작성 후 통과) |
| `validate_registry.py` | 오류 0 (검토 목록 461은 기존과 같은 종류) |
| 브라우저 `motion-tests` · `animation-tests` · `particle-tests` · `physiology-tests` | 32/32 · 26/26 · 41/41 · 21/21 |
| Play `play.html?autostart=1` 혈액순환 학습 | 15단계 끝까지 진행, state `completed`, 콘솔 오류 0 |
| Explorer `?scene=cardiovascular` · `?scene=whole-body` · `?scene=atlas` | 준비 완료, 콘솔 오류 0 |
| Sandbox 기존 장면 `scene_a` · `anim_a` · `px_blood` · `heart_valves` | Python ready, 로그 오류 0, 콘솔 오류 0 |
| `coverage.html` | 미세 구조 카드 10개·기준 목록 표 표시, 오류 0 |

- **콘솔 오류 수집:** 이번 단계에서 cdp-shot에 `Runtime.exceptionThrown`·`console.error`·`Log` 수집을 더했다. 검증 작업 45개에서 콘솔 오류는 0건이었다.
- **Worker:** Python 파일(`scene_commands.py`·`content_loader.py`)을 바꿨으므로 `WORKER_VERSION`을 05c-1로 올렸다.

![coverage.html 미세 구조 구역](img/step05c-coverage.png)

## 19. 라이선스 및 출처
- **절차 생성 모델:** 이 저장소에서 직접 만들었다. CC BY 4.0("NURSE FLOW 3D procedural model").
  - 현미경 영상·논문 그림·교육 일러스트를 복제하지 않았다.
  - 색은 의사색이다.
- **PDB·CCD 파생 모델:** CC0 1.0. "RCSB PDB (rcsb.org)"로 출처를 표기했다. 원저자 인용을 권장한다.
  - PDB 원본 아카이브 자료(CC0)만 썼다. 외부 연동 데이터(주석 DB 등)는 쓰지 않았다.
- **AlphaFold DB:** 쓰지 않았다. CC BY 4.0이라 쓸 때는 출처 표기 의무가 있다.
- **SA(동일조건) 자산:** 미세 라이브러리에는 없다.
- **문서:** `assets/licenses/micro-models.md`. 장면 `credits`와 대장 `attribution`에도 출처를 적었다.
- **원본 보관:** 원본(`raw-data/`)과 중간 산출물(`tools/out/`)은 Git 제외이며, 웹용 자산과 분리했다.

## 20. 의학적 검토 필요 항목
전문가 검토 전이다. 다음은 검토가 필요하다.
1. 세포 56종의 크기·모양·세포소기관 구성(교과서 일반 수치, 강의자료 대조 전)
2. 조직 층 두께·세포 배열·비율(교육용 배열)
3. 네프론 구간 길이·피질/수질 경계, 여과 장벽 3층 두께
4. 근절 수축 연출(미끄러짐 근사, 가교 순환 없음), A대 길이 일정 여부
5. 막 수송 장면의 단백질 막 방향(세포질 쪽 추정)과 화학량(3Na⁺:2K⁺ 등 표시)
6. 피부 층·부속기 위치, 태반 융모 구조
7. 분자 선택: 비인간 구조(돼지 Na⁺/K⁺-ATPase, 토끼 Cav1.1·액틴, 닭 미오신, Torpedo nAChR)를 사람 구조처럼 쓰지 않았는지
8. 시험 장면 A~G의 이동 방향·순서(교육용 연출)

## 21. 미확보 모델
`docs/development/MICRO_ANATOMY_GAPS.md`에 전체 목록이 있다. 기준 목록에서 15개가 없다.
- **조직:** 탄력연골·섬유연골
- **세포:** 조혈줄기세포, 감각수용세포(막대·원뿔·털세포)
- **세포소기관:** 엔도솜(세포연접은 단독 모델 없음)
- **분자:** 미오글로빈, 스테로이드 호르몬, 예측 구조(AlphaFold, 받지 않음)
- **심혈관:** 판막 조직, 죽상경화반(병태)
- **신경:** 혈액뇌장벽 장면
- **기관:** 침샘, 뇌하수체, 가슴샘, 성장판
- **피부:** 손상 피부(욕창·화상·상처 치유). 정상과 분리한 별도 모델로 만들 예정이다.

임의 형상을 실제 모델처럼 만들어 채우지 않았다.

## 22. STEP 05-D 진행 준비 상태
- **바로 쓸 수 있는 것**
  - 미세 모델 parents/children
  - scale-transitions(194 연결)
  - Registry CONCEPTUAL 연결 225개
  - Atlas 장기 → 미세 장면 링크
- **05-D에서 할 것**
  - 관계 데이터(연결·위치·혈관 공급·신경 분포)로 미세 장면과 장기 위치 사이의 근거를 더한다(지금은 독립 확대 장면).
  - Play `scale_change`에 미세 라이브러리 장면 등록
  - 생리 상태 → 미세 장면 입자 바인딩
  - 미확보 목록 제작
  - 전문가 검토 요청 목록 정리

## 부록 A. 35장 완료 기준 상태

| # | 기준 | 상태 | 근거 |
|---|---|---|---|
| 1 | 기본 조직 라이브러리 | PASS | 조직 19개(4대 조직 모두), 화면 확인. 탄력·섬유연골 없음(GAPS) |
| 2 | 공통 세포 라이브러리 | PASS | 세포 56종·원형 15종, 적혈구·혈소판 구성 테스트 통과 |
| 3 | 세포소기관 모델 | PASS | 장면 8개, 기준 16개 중 15개(엔도솜 없음) |
| 4 | 세포막 모델 | PASS | 이중층 + PDB 막단백질 7개 + 방향 화살표·Anchor, MTG 실행 |
| 5 | 분자 데이터 변환 | PASS | PDB 20·CCD 18 → 4가지 표현, 메타데이터 대장. 예측 구조는 받지 않음(0) |
| 6 | 조직 조립 시스템 | PASS | JSON 사양만으로 장면 6개, 배치 규칙 6종, 근거 필수 |
| 7 | 폐포·호흡막 | PASS | 폐포·호흡막·세기관지 벽 장면, MTA 가스 교환 실행 |
| 8 | 네프론·사구체 | PASS | 네프론·콩팥소체·여과 장벽·근위세뇨관 단면, MTB 여과 실행 |
| 9 | 혈관벽·모세혈관 | PASS | 혈관벽 4종·모세혈관 3형 장면 |
| 10 | 뉴런·시냅스 | PASS | 뉴런 세포·시냅스·NMJ·말이집 섬유, MTC 신경 전달 실행 |
| 11 | 근절 | PASS | 수축 클립(Z선·얇은 필라멘트 연동 측정 확인), MTD 재생 |
| 12 | 장융모 | PASS | 융모·장샘 장면, MTE 흡수 실행 |
| 13 | 피부 단면 | PASS | 정상 피부(층·부속기), MTF 실행. 손상 상태는 별도 모델로 남김(미제작) |
| 14 | 나머지 계통별 미세 구조 | PARTIAL | 11개 계통 모두 장면 있음. 침샘·뇌하수체·가슴샘·판막·혈액뇌장벽·성장판 없음 |
| 15 | 다중 규모 전환 | PARTIAL | 수준 7개·전환 표·Explorer 상하 이동 링크 확인. Play scale_change에 미세 장면 등록은 아직 |
| 16 | 기존 생리적 엔진 연동 | PARTIAL | 이동·입자·애니메이션·Python 명령 연동 확인. 생리 상태 바인딩은 미세 장면에 아직 없음 |
| 17 | Micro Anatomy Explorer | PASS | `?scene=micro` 27개 장면 화면·패널·배지 확인, 콘솔 오류 0 |
| 18 | 출처·검증 상태 관리 | PASS | origin/verification 분리, 예측 0·전문가 검토 0, 테스트로 확인 |
| 19 | 성능 측정 | PARTIAL | 헤드리스 SwiftShader 측정만. GPU·모바일 실기기 NOT TESTED |
| 20 | 기존 기능 회귀 테스트 | PASS | 18장 |

## 부록 B. 만든·바꾼 파일
- **새로 만든 파일**
  - `tools/blender/micro/*` (lib, cells, builders, builders_tissue, builders_units, builders_mol, factory)
  - `tools/anatomy/micro/{cell_specs,model_specs,assembly_specs,micro_checklist}.json`
  - `tools/anatomy/{micro_build,micro_instancer,make_micro_scenes,micro_scenes_extra,make_micro_catalog}.py`
  - `tools/content/make_micro_test_scenes.py`
  - `assets/anatomy/micro/**`(GLB 152 + meta 152)
  - `assets/licenses/micro-models.md`
  - `content/anatomy/micro/**`(index·catalog·scale-transitions·scenes)
  - `content/sandbox/micro/*`
  - `content/anatomy/registry/coverage/micro-library.json`
  - `js/anatomy/micro-panel.js`
  - `tests/test_micro_library.py`
  - `docs/development/{MICRO_ANATOMY_CATALOG.json, CELL_MODEL_LIBRARY.json, TISSUE_ASSEMBLY_CATALOG.json, MOLECULAR_ASSET_REGISTRY.csv, MICRO_ANATOMY_COVERAGE.md, MICRO_ANATOMY_GAPS.md, STEP_05C_REPORT.md}`
  - `docs/development/img/step05c-*.png`
- **바꾼 파일**
  - `js/anatomy/anatomy-explorer.js`(micro 장면·패널·배지·미세 링크)
  - `explorer.html`, `css/explorer.css`
  - `js/anatomy/coverage-dashboard.js`, `coverage.html`(미세 구조 구역)
  - `js/scale/scale-manager.js`, `py/scene_commands.py`, `py/content_loader.py`(수준 2개 추가)
  - `js/python/py-client.js`(WORKER_VERSION 05c-1)
  - `tools/anatomy/merge_catalogs.py`(MICRO 연결), `tools/content/make_asset_manifest.py`(미세 자산)
  - `tools/validation/cdp-shot.mjs`(`ready_expr`, 콘솔 오류 수집)
  - `content/sandbox/scenes.json`(MTA~MTG 덧붙임), `content/assets/manifest.json`, `docs/references/asset_registry.csv`, Registry 생성 파일
  - `tests/test_anatomy_registry.py`: 네프론 기대값을 MISSING에서 CONCEPTUAL로 바꿨다. 미세 개념 모델이 생겼기 때문이다.
  - README, CLAUDE.md, ROADMAP, ARCHITECTURE
- **커밋·푸시하지 않았다.**
