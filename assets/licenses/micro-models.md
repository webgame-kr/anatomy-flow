# micro-models — STEP 05-C 미세 구조 라이브러리 (조직·세포·세포소기관·막·분자)

- **파일:** `assets/anatomy/micro/{cells,organelles,membranes,tissues,functional-units,molecules}/*.glb`. 파일마다 `*.meta.json`(sha256·출처·생성 seed)을 둔다. 목록은 `docs/development/MICRO_ANATOMY_CATALOG.json`, 대장은 `docs/references/asset_registry.csv`(`micro-*` 행).
- **만든 방법:** `tools/blender/micro/` 절차 생성 공장(Blender 5.3, 헤드리스)이 매개변수·seed·공장 버전(`05c-1`)을 기록하며 만든다. 만들기: `python tools/anatomy/micro_build.py`.

## 1. 절차 생성 모델 (세포·조직·기능 단위·세포소기관·막 장면)
- **출처·라이선스:** 이 저장소에서 직접 만들었다. CC BY 4.0(출처 표기: "NURSE FLOW 3D procedural model").
- **모델 출처 상태:** `PROCEDURAL_CONCEPTUAL`(교육용 개념 모델). 형태·크기는 교과서 일반 수치를 단순화한 것이다.
- **만들지 않은 방식:** 현미경 영상, 논문 그림, 교육용 일러스트를 따라 그리거나 복제하지 않았다.
- **색:** 교육용 의사색이다. 염색 색이 아니다.
- **검증 상태:** `EXPERT_REVIEW_PENDING`. 전문가 검토를 받지 않았다.
- **수치:** 세포 수·밀도·층 두께에는 정량 근거가 없다.

## 2. 분자 모델 (RCSB PDB 파생)
- **원본:** RCSB PDB mmCIF 20개(실험 구조). 원본은 `raw-data/pdb/entries`(Git 제외)에 있고, sha256은 `FILE_MAP.csv`에 있다.
- **라이선스:** PDB 아카이브 자료는 CC0 1.0이다. 출처는 "RCSB PDB (rcsb.org)"로 표기하고, Berman et al. 2000(Nucleic Acids Res. 28:235)과 각 항목의 원저자 논문 인용을 권장한다.
- **가공 내용**
  - 모델 1만 썼다.
  - Cα 관(리본)과 원소별 원자 구(공간 채움, GPU 인스턴싱)를 만들었다.
  - 원자 부피를 메시로 바꿔 근사 표면을 만들었다. 필요하면 Decimate를 적용했다.
  - 리간드는 공-막대 모형으로 만들었다.
- **좌표:** 원자 좌표는 PDB 원본이고, 배율만 바꿨다.
- **표면의 한계:** 표면은 근사 표면이며 SES/SAS 계산이 아니다.
- **모델 출처 상태:** `EXPERIMENTAL_STRUCTURE`
- **검증 상태:** `SOURCE_CONFIRMED`. 받은 파일의 ID·방법·해상도·생물종을 확인했다는 뜻이다. 생물학적 해석을 검토했다는 뜻은 아니다.
- **동역학 아님:** 분자 동역학 시뮬레이션이 아니다. 움직임은 교육용 연출이다.

## 3. 소분자 (PDB Chemical Component Dictionary)
- **원본:** CCD 18개(`raw-data/pdb/ccd`). 라이선스는 CC0 1.0, 출처는 RCSB PDB다.
- **좌표:** 이상(ideal) 좌표다. 실험 구조가 아니다.
- **모델 출처 상태:** `REFERENCE_COORDINATES`

## 4. 예측 구조
- AlphaFold 등 예측 구조는 이번 단계에서 받지 않았다. 따라서 `PREDICTED_STRUCTURE` 모델은 0개다.
