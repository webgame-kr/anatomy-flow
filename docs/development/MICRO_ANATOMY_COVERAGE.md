# 미세 해부학 라이브러리 확보 현황 (STEP 05-C)

생성: `tools/anatomy/make_micro_catalog.py` (2026-11-29).
- 모든 미세 모델은 독립 확대 장면이다.
- 절차 생성 모델은 교육용 개념 모델이며, 분자는 PDB 실험 구조 또는 CCD 표준 좌표다.
- 전문가 검토 전이다.
- 기준 목록 일치는 이름 검사일 뿐이며 해부학 검증이 아니다.

## 1. 요약

| 항목 | 값 |
|---|---|
| 미세 모델(장면) | 152 |
| 수준 CELL | 56 |
| 수준 ORGANELLE | 8 |
| 수준 MEMBRANE | 2 |
| 수준 TISSUE | 19 |
| 수준 FUNCTIONAL_UNIT | 29 |
| 수준 MOLECULAR_COMPLEX | 20 |
| 수준 MOLECULE | 18 |
| 관찰·선택 가능한 구성 요소 | 1,039 |
| Registry 개념에 연결된 모델 | 108 |
| Registry 개념(GO·CL·Uberon)에 연결된 구성 요소 | 428 |
| 실험 구조(PDB) | 20 |
| 표준 좌표(CCD) | 18 |
| 절차 생성 개념 모델 | 114 |
| 예측 구조(AlphaFold) | 0 |
| 영상 기반 | 0 |
| 전문가 검토 완료 | 0 |
| JSON 조립 사양 장면 | 6 |
| 상호작용 지점(Anchor) | 98 |
| GLB 파일 | 152 |
| 파일 크기(byte) | 15,292,676 |
| 저장 삼각형 | 2,375,694 |
| 기준 목록 항목 | 139 |
|   └ 모델 있음 | 124 |

## 2. 기준 목록(요구서 6~23장)


### 기본 조직

| 구조 | 상태 | 모델 |
|---|---|---|
| 단층편평상피 | 있음 | tis.simple_squamous |
| 단층입방상피 | 있음 | tis.simple_cuboidal |
| 단층원주상피 | 있음 | tis.simple_columnar |
| 거짓중층섬모원주상피 | 있음 | tis.pseudostratified |
| 중층편평상피 | 있음 | tis.stratified_squamous |
| 이행상피 | 있음 | tis.transitional |
| 샘상피 | 있음 | tis.glandular |
| 성긴결합조직 | 있음 | tis.loose_ct |
| 치밀결합조직 | 있음 | tis.dense_regular_ct |
| 지방조직 | 있음 | tis.adipose |
| 연골 | 있음 | fu.articular_cartilage, tis.hyaline_cartilage |
| 뼈조직 | 있음 | fu.bone_tissue |
| 혈액 | 있음 | tis.blood |
| 골격근 | 있음 | tis.skeletal_muscle |
| 심장근 | 있음 | tis.cardiac_muscle |
| 평활근 | 있음 | tis.smooth_muscle |
| 신경조직 | 있음 | tis.nervous |
| 세포외기질 | 있음 | tis.extracellular_matrix |
| 탄력연골·섬유연골 | 없음 |  |

### 세포

| 구조 | 상태 | 모델 |
|---|---|---|
| 적혈구 | 있음 | cell.erythrocyte |
| 혈소판 | 있음 | cell.platelet, tis.blood |
| 백혈구 5종 | 있음 | cell.neutrophil, tis.blood |
| 대식세포 | 있음 | cell.macrophage |
| 림프구 T·B·NK | 있음 | cell.nk_cell |
| 형질세포 | 있음 | cell.plasma_cell |
| 비만세포 | 있음 | cell.mast_cell |
| 가지세포 | 있음 | cell.dendritic_cell |
| 상피세포 | 있음 | cell.squamous_epithelial |
| 내피세포 | 있음 | cell.endothelial |
| 섬유아세포 | 있음 | cell.fibroblast, tis.loose_ct |
| 지방세포 | 있음 | cell.adipocyte, fu.skin, tis.adipose |
| 근육세포 3종 | 있음 | cell.cardiomyocyte, tis.cardiac_muscle |
| 뼈세포 3종 | 있음 | cell.osteoclast, fu.bone_tissue |
| 연골세포 | 있음 | cell.chondrocyte, fu.articular_cartilage, tis.hyaline_cartilage |
| 뉴런 | 있음 | cell.neuron_multipolar, tis.nervous |
| 신경아교세포 | 있음 | cell.astrocyte |
| 폐포세포 | 있음 | cell.type1_pneumocyte, cell.type2_pneumocyte |
| 간세포 | 있음 | cell.hepatocyte, fu.hepatic_lobule |
| 발세포 | 있음 | cell.podocyte, fu.renal_corpuscle |
| 이자섬세포 | 있음 | cell.pancreatic_beta |
| 위 벽세포·주세포 | 있음 | cell.parietal |
| 장상피세포 | 있음 | cell.enterocyte |
| 각질세포·멜라닌세포 | 있음 | cell.melanocyte, fu.skin |
| 갑상샘세포 | 있음 | cell.thyroid_follicular |
| 생식세포·지지세포 | 있음 | cell.sertoli, fu.seminiferous_tubule |
| 정자 | 있음 | cell.spermatozoon |
| 난자 | 있음 | cell.oocyte, fu.ovarian_follicles |
| 줄기세포(조혈 등) | 없음 |  |
| 감각수용세포(막대·원뿔·털세포) | 없음 |  |

### 세포소기관

| 구조 | 상태 | 모델 |
|---|---|---|
| 세포막 | 있음 | mem.plasma_membrane_transport, org.cell_overview, org.vesicle_traffic |
| 핵·핵막·핵공·핵소체 | 있음 | cell.alveolar_macrophage, cell.astrocyte, cell.b_lymphocyte |
| 미토콘드리아 | 있음 | cell.alveolar_macrophage, cell.b_lymphocyte, cell.basophil |
| 거친면·매끈면 소포체 | 있음 | cell.b_lymphocyte, cell.chief, cell.chondrocyte |
| 골지체 | 있음 | cell.chief, cell.chondrocyte, cell.columnar_epithelial |
| 리소좀 | 있음 | cell.alveolar_macrophage, cell.dendritic_cell, cell.hepatocyte |
| 퍼옥시좀 | 있음 | cell.hepatocyte, org.cell_overview, org.lysosome_peroxisome |
| 리보솜 | 있음 | cell.b_lymphocyte, cell.chief, cell.chondrocyte |
| 세포골격 | 있음 | cell.platelet, org.cytoskeleton |
| 중심체 | 있음 | org.cell_overview, org.centrosome |
| 섬모·편모 | 있음 | cell.ciliated_epithelial, cell.spermatozoon, fu.bronchiole_wall |
| 미세융모 | 있음 | cell.distal_tubule, cell.enterocyte, cell.proximal_tubule |
| 소포·세포내섭취·세포외배출 | 있음 | cell.alveolar_macrophage, cell.collecting_duct_principal, cell.dendritic_cell |
| 세포연접(밀착·부착·간극) | 있음 | fu.nmj |
| 엔도솜 | 없음 |  |
| 지방 방울 | 있음 | cell.adipocyte, cell.chondrocyte, cell.enterocyte |

### 막과 수송

| 구조 | 상태 | 모델 |
|---|---|---|
| 인지질 이중층 | 있음 | cell.adipocyte, cell.chondrocyte, cell.enterocyte |
| 콜레스테롤 | 있음 | mem.plasma_membrane_transport |
| 이온 통로 | 있음 | fu.synapse, mol.nav15 |
| 운반체 | 있음 | mem.plasma_membrane_transport, mol.glut1 |
| 펌프(Na⁺/K⁺-ATPase) | 있음 | mem.plasma_membrane_transport, mol.na_k_atpase, org.lysosome_peroxisome |
| 아쿠아포린 | 있음 | mem.plasma_membrane_transport, mol.aquaporin1 |
| 수용체 | 있음 | fu.synapse, mol.beta2_adrenergic, mol.nachr |

### 분자

| 구조 | 상태 | 모델 |
|---|---|---|
| 헤모글로빈 | 있음 | mol.hemoglobin_deoxy, mol.hemoglobin_oxy |
| 미오글로빈 | 없음 |  |
| 액틴·미오신 | 있음 | mol.actin, mol.myosin_s1, org.cell_overview |
| 콜라겐 | 있음 | tis.dense_regular_ct, tis.extracellular_matrix, tis.loose_ct |
| 인슐린 | 있음 | mol.insulin |
| ATP | 있음 | mol.atp |
| 포도당 | 있음 | mem.plasma_membrane_transport, mol.glucose_alpha, mol.glucose_beta |
| DNA | 있음 | org.mitochondrion |
| 항체 | 있음 | mol.igg_antibody |
| 효소 | 있음 | mol.ace, org.mitochondrion |
| 신경전달물질 | 있음 | mol.acetylcholine, mol.acetylcholinesterase, mol.nachr |
| 호르몬(스테로이드) | 없음 |  |
| 예측 구조(AlphaFold) | 없음 |  |

### 호흡계

| 구조 | 상태 | 모델 |
|---|---|---|
| 폐포·호흡세기관지 | 있음 | fu.alveolar_acinus |
| 호흡막 | 있음 | fu.respiratory_membrane |
| 세기관지 벽 | 있음 | fu.bronchiole_wall |
| 기관 점막(섬모상피) | 있음 | tis.pseudostratified |
| 계면활성제 | 있음 | cell.type2_pneumocyte, fu.alveolar_acinus, fu.respiratory_membrane |

### 비뇨계

| 구조 | 상태 | 모델 |
|---|---|---|
| 네프론 | 있음 | fu.nephron |
| 콩팥소체 | 있음 | fu.renal_corpuscle |
| 여과 장벽 | 있음 | fu.filtration_barrier |
| 근위세뇨관 단면 | 있음 | fu.proximal_tubule_section |
| 집합관 | 있음 | cell.collecting_duct_principal, fu.nephron |
| 방광 이행상피 | 있음 | tis.transitional |
| 토리곁장치 | 있음 | fu.renal_corpuscle |

### 심혈관계

| 구조 | 상태 | 모델 |
|---|---|---|
| 혈관벽 층 | 있음 | fu.vessel_walls |
| 모세혈관 3종 | 있음 | fu.capillary_types |
| 심장근 조직(사이원판) | 있음 | tis.cardiac_muscle |
| 혈액 | 있음 | tis.blood |
| 판막 조직 | 없음 |  |
| 죽상경화반(병태) | 없음 |  |

### 신경계

| 구조 | 상태 | 모델 |
|---|---|---|
| 뉴런 | 있음 | cell.neuron_multipolar, tis.nervous |
| 시냅스 | 있음 | fu.synapse |
| 신경근육접합부 | 있음 | fu.nmj |
| 말이집 신경섬유·랑비에 결절 | 있음 | tis.myelinated_fiber |
| 말초신경 단면 | 있음 | tis.peripheral_nerve |
| 혈액뇌장벽 | 없음 |  |

### 근육

| 구조 | 상태 | 모델 |
|---|---|---|
| 근육원섬유마디 미끄러짐 | 있음 | fu.sarcomere |
| 골격근 조직 | 있음 | tis.skeletal_muscle |
| 평활근 | 있음 | tis.smooth_muscle |
| 근형질세망·T세관 | 있음 | fu.sarcomere |

### 소화계

| 구조 | 상태 | 모델 |
|---|---|---|
| 융모 | 있음 | fu.placental_villus, fu.villus |
| 소화관 벽 4층 | 있음 | fu.gi_wall |
| 위샘 | 있음 | fu.gastric_gland |
| 간소엽 | 있음 | fu.hepatic_lobule |
| 이자섬·샘꽈리 | 있음 | fu.pancreas_islet |
| 침샘 | 없음 |  |

### 내분비계

| 구조 | 상태 | 모델 |
|---|---|---|
| 갑상샘 소포 | 있음 | fu.thyroid_follicles |
| 부신 피질 띠 | 있음 | fu.adrenal_cortex |
| 이자섬 | 있음 | fu.pancreas_islet |
| 뇌하수체 | 없음 |  |

### 림프·면역계

| 구조 | 상태 | 모델 |
|---|---|---|
| 림프절 | 있음 | fu.lymph_node |
| 림프모세혈관 | 있음 | fu.lymph_capillary |
| 지라 | 있음 | fu.spleen |
| 가슴샘 | 없음 |  |

### 피부

| 구조 | 상태 | 모델 |
|---|---|---|
| 피부 단면(표피·진피·피하) | 있음 | fu.skin |
| 털집·땀샘·피지샘 | 있음 | fu.skin |
| 손상 피부·상처 치유(정상과 분리) | 없음 |  |

### 뼈·관절

| 구조 | 상태 | 모델 |
|---|---|---|
| 골단위(하버스계) | 있음 | fu.bone_tissue |
| 관절연골 | 있음 | fu.articular_cartilage |
| 뼈세포 3종 | 있음 | cell.osteocyte, fu.bone_tissue |
| 성장판 | 없음 |  |

### 생식계

| 구조 | 상태 | 모델 |
|---|---|---|
| 정세관(남) | 있음 | fu.seminiferous_tubule |
| 정자 | 있음 | cell.spermatozoon |
| 난포 발달(여) | 있음 | fu.ovarian_follicles |
| 자궁내막 | 있음 | fu.endometrium |
| 태반 융모(임신, 분리) | 있음 | fu.placental_villus |

## 3. 모델 목록

| ID | 이름 | 수준 | 출처 | 구성 요소 | 삼각형 | 크기(KB) |
|---|---|---|---|---|---|---|
| `cell.erythrocyte` | 적혈구 | CELL | PROCEDURAL_CONCEPTUAL | 1 | 2,560 | 7 |
| `cell.platelet` | 혈소판 | CELL | PROCEDURAL_CONCEPTUAL | 4 | 1,344 | 9 |
| `cell.neutrophil` | 호중구 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 3,876 | 17 |
| `cell.eosinophil` | 호산구 | CELL | PROCEDURAL_CONCEPTUAL | 4 | 2,824 | 13 |
| `cell.basophil` | 호염기구 | CELL | PROCEDURAL_CONCEPTUAL | 4 | 2,504 | 13 |
| `cell.monocyte` | 단핵구 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 2,740 | 14 |
| `cell.macrophage` | 대식세포 | CELL | PROCEDURAL_CONCEPTUAL | 6 | 5,468 | 23 |
| `cell.t_lymphocyte` | T림프구 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 2,664 | 14 |
| `cell.b_lymphocyte` | B림프구 | CELL | PROCEDURAL_CONCEPTUAL | 7 | 3,236 | 18 |
| `cell.nk_cell` | 자연살해세포 | CELL | PROCEDURAL_CONCEPTUAL | 6 | 3,064 | 16 |
| `cell.plasma_cell` | 형질세포 | CELL | PROCEDURAL_CONCEPTUAL | 9 | 7,448 | 28 |
| `cell.mast_cell` | 비만세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 4,184 | 18 |
| `cell.dendritic_cell` | 수지상세포 | CELL | PROCEDURAL_CONCEPTUAL | 6 | 4,860 | 22 |
| `cell.squamous_epithelial` | 편평상피세포 | CELL | PROCEDURAL_CONCEPTUAL | 3 | 1,992 | 9 |
| `cell.cuboidal_epithelial` | 입방상피세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 3,452 | 16 |
| `cell.columnar_epithelial` | 원주상피세포 | CELL | PROCEDURAL_CONCEPTUAL | 7 | 5,888 | 24 |
| `cell.ciliated_epithelial` | 섬모상피세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 8,272 | 28 |
| `cell.goblet` | 술잔세포 | CELL | PROCEDURAL_CONCEPTUAL | 6 | 2,888 | 15 |
| `cell.endothelial` | 혈관내피세포 | CELL | PROCEDURAL_CONCEPTUAL | 3 | 1,672 | 8 |
| `cell.fibroblast` | 섬유아세포 | CELL | PROCEDURAL_CONCEPTUAL | 7 | 4,904 | 21 |
| `cell.adipocyte` | 지방세포 | CELL | PROCEDURAL_CONCEPTUAL | 3 | 2,464 | 11 |
| `cell.smooth_muscle` | 평활근세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 3,656 | 15 |
| `cell.skeletal_muscle_fiber` | 골격근섬유 | CELL | PROCEDURAL_CONCEPTUAL | 4 | 6,084 | 17 |
| `cell.cardiomyocyte` | 심근세포 | CELL | PROCEDURAL_CONCEPTUAL | 6 | 9,264 | 28 |
| `cell.osteoblast` | 조골세포 | CELL | PROCEDURAL_CONCEPTUAL | 7 | 4,600 | 19 |
| `cell.osteoclast` | 파골세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 6,684 | 22 |
| `cell.osteocyte` | 골세포 | CELL | PROCEDURAL_CONCEPTUAL | 3 | 5,032 | 18 |
| `cell.chondrocyte` | 연골세포 | CELL | PROCEDURAL_CONCEPTUAL | 8 | 4,148 | 21 |
| `cell.neuron_multipolar` | 뉴런(다극) | CELL | PROCEDURAL_CONCEPTUAL | 13 | 10,716 | 43 |
| `cell.schwann` | 슈반세포 | CELL | PROCEDURAL_CONCEPTUAL | 4 | 2,408 | 12 |
| `cell.oligodendrocyte` | 희소돌기아교세포 | CELL | PROCEDURAL_CONCEPTUAL | 4 | 3,268 | 14 |
| `cell.astrocyte` | 별아교세포 | CELL | PROCEDURAL_CONCEPTUAL | 4 | 6,208 | 22 |
| `cell.microglia` | 미세아교세포 | CELL | PROCEDURAL_CONCEPTUAL | 4 | 3,388 | 15 |
| `cell.type1_pneumocyte` | 제1형 폐포세포 | CELL | PROCEDURAL_CONCEPTUAL | 3 | 1,472 | 8 |
| `cell.type2_pneumocyte` | 제2형 폐포세포 | CELL | PROCEDURAL_CONCEPTUAL | 8 | 4,696 | 22 |
| `cell.alveolar_macrophage` | 폐포대식세포 | CELL | PROCEDURAL_CONCEPTUAL | 6 | 4,904 | 22 |
| `cell.hepatocyte` | 간세포 | CELL | PROCEDURAL_CONCEPTUAL | 10 | 10,508 | 40 |
| `cell.proximal_tubule` | 근위세뇨관 상피세포 | CELL | PROCEDURAL_CONCEPTUAL | 7 | 9,512 | 34 |
| `cell.distal_tubule` | 원위세뇨관 상피세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 6,152 | 24 |
| `cell.collecting_duct_principal` | 집합관 주세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 3,172 | 16 |
| `cell.podocyte` | 족세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 5,964 | 20 |
| `cell.pancreatic_alpha` | 췌장 알파세포 | CELL | PROCEDURAL_CONCEPTUAL | 6 | 3,632 | 18 |
| `cell.pancreatic_beta` | 췌장 베타세포 | CELL | PROCEDURAL_CONCEPTUAL | 8 | 5,316 | 24 |
| `cell.pancreatic_delta` | 췌장 델타세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 2,912 | 14 |
| `cell.parietal` | 벽세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 11,104 | 37 |
| `cell.chief` | 주세포(위) | CELL | PROCEDURAL_CONCEPTUAL | 7 | 5,472 | 22 |
| `cell.enterocyte` | 장상피세포(흡수세포) | CELL | PROCEDURAL_CONCEPTUAL | 7 | 5,872 | 23 |
| `cell.kupffer` | 쿠퍼세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 3,800 | 17 |
| `cell.keratinocyte` | 각질형성세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 2,632 | 14 |
| `cell.melanocyte` | 멜라닌세포 | CELL | PROCEDURAL_CONCEPTUAL | 4 | 3,816 | 16 |
| `cell.thyroid_follicular` | 갑상샘소포세포 | CELL | PROCEDURAL_CONCEPTUAL | 9 | 3,876 | 21 |
| `cell.parafollicular` | 소포곁세포(C세포) | CELL | PROCEDURAL_CONCEPTUAL | 5 | 3,304 | 16 |
| `cell.sertoli` | 세르톨리세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 3,632 | 15 |
| `cell.leydig` | 레이디히세포 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 3,624 | 17 |
| `cell.spermatozoon` | 정자 | CELL | PROCEDURAL_CONCEPTUAL | 5 | 3,936 | 14 |
| `cell.oocyte` | 난자(이차 난모세포) | CELL | PROCEDURAL_CONCEPTUAL | 7 | 14,992 | 47 |
| `org.cell_overview` | 세포 내부(일반 동물세포, 잘라 본 모습) | ORGANELLE | PROCEDURAL_CONCEPTUAL | 17 | 19,388 | 91 |
| `org.nucleus` | 핵(핵막·핵공·핵소체·염색질) | ORGANELLE | PROCEDURAL_CONCEPTUAL | 7 | 7,052 | 31 |
| `org.mitochondrion` | 미토콘드리아(능선·ATP 합성효소) | ORGANELLE | PROCEDURAL_CONCEPTUAL | 6 | 2,420 | 20 |
| `org.er_golgi` | 소포체·골지체·수송소포 | ORGANELLE | PROCEDURAL_CONCEPTUAL | 6 | 7,796 | 35 |
| `org.cytoskeleton` | 세포골격(미세관·액틴·중간섬유) | ORGANELLE | PROCEDURAL_CONCEPTUAL | 3 | 5,768 | 43 |
| `org.centrosome` | 중심체(중심소체) | ORGANELLE | PROCEDURAL_CONCEPTUAL | 2 | 2,472 | 7 |
| `org.ribosome` | 리보솜(개념 모델) | ORGANELLE | PROCEDURAL_CONCEPTUAL | 4 | 2,232 | 11 |
| `org.lysosome_peroxisome` | 리소좀·과산화소체 | ORGANELLE | PROCEDURAL_CONCEPTUAL | 5 | 2,780 | 13 |
| `org.vesicle_traffic` | 세포내이입·세포외배출(소포 수송) | MEMBRANE | PROCEDURAL_CONCEPTUAL | 5 | 7,256 | 15 |
| `mem.plasma_membrane_transport` | 세포막과 물질 수송(인지질 이중층·통로·운반체·펌프) | MEMBRANE | PROCEDURAL_CONCEPTUAL | 18 | 168,180 | 990 |
| `tis.simple_squamous` | 단층편평상피 | TISSUE | PROCEDURAL_CONCEPTUAL | 4 | 12,984 | 30 |
| `tis.simple_cuboidal` | 단층입방상피 | TISSUE | PROCEDURAL_CONCEPTUAL | 4 | 11,216 | 52 |
| `tis.simple_columnar` | 단층원주상피 | TISSUE | PROCEDURAL_CONCEPTUAL | 4 | 5,944 | 44 |
| `tis.pseudostratified` | 거짓중층섬모원주상피 | TISSUE | PROCEDURAL_CONCEPTUAL | 6 | 23,268 | 86 |
| `tis.stratified_squamous` | 중층편평상피 | TISSUE | PROCEDURAL_CONCEPTUAL | 6 | 17,728 | 98 |
| `tis.transitional` | 이행상피 | TISSUE | PROCEDURAL_CONCEPTUAL | 6 | 16,848 | 70 |
| `tis.glandular` | 샘상피(샘꽈리) | TISSUE | PROCEDURAL_CONCEPTUAL | 4 | 7,196 | 64 |
| `tis.loose_ct` | 성긴결합조직 | TISSUE | PROCEDURAL_CONCEPTUAL | 9 | 34,348 | 111 |
| `tis.dense_regular_ct` | 치밀규칙결합조직(힘줄) | TISSUE | PROCEDURAL_CONCEPTUAL | 2 | 12,776 | 39 |
| `tis.adipose` | 지방조직 | TISSUE | PROCEDURAL_CONCEPTUAL | 4 | 5,272 | 30 |
| `tis.hyaline_cartilage` | 유리연골 | TISSUE | PROCEDURAL_CONCEPTUAL | 4 | 13,364 | 33 |
| `tis.blood` | 혈액(혈구·혈장) | TISSUE | PROCEDURAL_CONCEPTUAL | 8 | 12,820 | 75 |
| `tis.extracellular_matrix` | 세포외기질 | TISSUE | PROCEDURAL_CONCEPTUAL | 4 | 11,928 | 40 |
| `tis.skeletal_muscle` | 골격근 조직 | TISSUE | PROCEDURAL_CONCEPTUAL | 3 | 8,720 | 25 |
| `tis.cardiac_muscle` | 심근 조직 | TISSUE | PROCEDURAL_CONCEPTUAL | 2 | 9,348 | 39 |
| `tis.smooth_muscle` | 평활근 조직 | TISSUE | PROCEDURAL_CONCEPTUAL | 1 | 3,656 | 33 |
| `tis.nervous` | 신경조직(뉴런·신경교세포) | TISSUE | PROCEDURAL_CONCEPTUAL | 5 | 23,728 | 107 |
| `tis.peripheral_nerve` | 말초신경 단면 | TISSUE | PROCEDURAL_CONCEPTUAL | 5 | 6,592 | 20 |
| `tis.myelinated_fiber` | 수초 신경섬유(랑비에결절) | TISSUE | PROCEDURAL_CONCEPTUAL | 4 | 2,636 | 11 |
| `fu.alveolar_acinus` | 폐포·폐포관(호흡세기관지 → 폐포) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 11 | 44,064 | 134 |
| `fu.respiratory_membrane` | 호흡막(기체 교환면) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 7 | 4,672 | 15 |
| `fu.nephron` | 네프론(피질·수질옆 비교) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 16 | 7,488 | 34 |
| `fu.renal_corpuscle` | 신소체·사구체옆장치 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 10 | 13,188 | 57 |
| `fu.filtration_barrier` | 사구체 여과장벽 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 7 | 1,820 | 11 |
| `fu.vessel_walls` | 혈관벽(동맥·정맥·세동맥·세정맥) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 12 | 1,108 | 13 |
| `fu.capillary_types` | 모세혈관 3형(연속·창·굴) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 8 | 5,810 | 22 |
| `fu.synapse` | 화학적 시냅스 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 10 | 2,740 | 28 |
| `fu.nmj` | 신경근접합부 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 5 | 2,484 | 12 |
| `fu.sarcomere` | 근절(근원섬유 마디, 수축 애니메이션) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 18 | 23,384 | 64 |
| `fu.villus` | 장융모·장샘 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 19 | 20,936 | 255 |
| `fu.gi_wall` | 소화관 벽 4층 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 9 | 5,588 | 15 |
| `fu.gastric_gland` | 위샘(벽세포·주세포) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 5 | 15,608 | 102 |
| `fu.hepatic_lobule` | 간소엽 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 8 | 6,212 | 105 |
| `fu.pancreas_islet` | 췌장섬(랑게르한스섬)·샘꽈리 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 6 | 14,196 | 96 |
| `fu.thyroid_follicles` | 갑상샘소포 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 12 | 20,284 | 176 |
| `fu.adrenal_cortex` | 부신 피질·수질 층 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 7 | 3,196 | 10 |
| `fu.lymph_node` | 림프절 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 8 | 6,188 | 26 |
| `fu.lymph_capillary` | 림프모세혈관·판막 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 4 | 1,612 | 9 |
| `fu.spleen` | 비장 백색속질·적색속질 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 10 | 3,160 | 18 |
| `fu.bone_tissue` | 골조직(골원·해면골·골수) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 9 | 23,996 | 99 |
| `fu.articular_cartilage` | 관절연골 층 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 7 | 3,600 | 25 |
| `fu.skin` | 피부 단면(정상) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 21 | 18,576 | 95 |
| `fu.seminiferous_tubule` | 정세관·간질 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 5 | 9,816 | 92 |
| `fu.ovarian_follicles` | 난포 발달 단계 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 11 | 66,880 | 306 |
| `fu.endometrium` | 자궁내막·자궁샘 | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 5 | 4,980 | 17 |
| `fu.placental_villus` | 태반 융모(임신 상태 모델) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 4 | 3,700 | 14 |
| `fu.proximal_tubule_section` | 근위세뇨관 단면(재흡수·분비 지점) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 5 | 9,384 | 46 |
| `fu.bronchiole_wall` | 세기관지 벽(섬모상피·평활근) | FUNCTIONAL_UNIT | PROCEDURAL_CONCEPTUAL | 4 | 8,888 | 94 |
| `mol.hemoglobin_deoxy` | 헤모글로빈(탈산소형) | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 11 | 67,532 | 401 |
| `mol.hemoglobin_oxy` | 헤모글로빈(산소형) | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 9 | 45,996 | 243 |
| `mol.na_k_atpase` | Na⁺/K⁺-ATPase | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 15 | 120,396 | 1143 |
| `mol.nav15` | 나트륨통로 Nav1.5 | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 7 | 70,656 | 576 |
| `mol.kv_chimera` | 칼륨통로 Kv1.2/2.1 키메라 | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 12 | 70,912 | 664 |
| `mol.cav11` | 칼슘통로 Cav1.1 복합체 | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 13 | 145,364 | 1284 |
| `mol.aquaporin1` | 아쿠아포린-1 | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 6 | 38,372 | 186 |
| `mol.glut1` | 포도당 운반체 GLUT1 | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 7 | 46,636 | 285 |
| `mol.sglt1` | Na⁺-포도당 공동수송체 SGLT1(+MAP17) | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 8 | 53,608 | 359 |
| `mol.insulin` | 인슐린 | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 7 | 24,008 | 96 |
| `mol.glucagon` | 글루카곤 | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 6 | 10,764 | 49 |
| `mol.igg_antibody` | 항체(IgG1) | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 10 | 73,060 | 635 |
| `mol.nachr` | 니코틴성 아세틸콜린 수용체 | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 10 | 97,520 | 854 |
| `mol.beta2_adrenergic` | β2 아드레날린 수용체 | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 7 | 47,292 | 300 |
| `mol.ace` | 안지오텐신 전환효소(ACE) | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 9 | 54,104 | 359 |
| `mol.renin` | 레닌 | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 7 | 39,588 | 224 |
| `mol.acetylcholinesterase` | 아세틸콜린에스터레이스 | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 8 | 67,828 | 538 |
| `mol.actin` | 액틴(단량체) | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 9 | 42,260 | 254 |
| `mol.myosin_s1` | 미오신 머리(S1) | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 10 | 72,308 | 489 |
| `mol.troponin` | 트로포닌 복합체(심장형) | MOLECULAR_COMPLEX | EXPERIMENTAL_STRUCTURE | 13 | 38,256 | 354 |
| `mol.oxygen` | 산소 O₂ | MOLECULE | REFERENCE_COORDINATES | 3 | 340 | 4 |
| `mol.carbon_dioxide` | 이산화탄소 CO₂ | MOLECULE | REFERENCE_COORDINATES | 5 | 520 | 6 |
| `mol.water` | 물 H₂O | MOLECULE | REFERENCE_COORDINATES | 5 | 520 | 6 |
| `mol.sodium_ion` | 나트륨 이온 Na⁺ | MOLECULE | REFERENCE_COORDINATES | 2 | 160 | 3 |
| `mol.potassium_ion` | 칼륨 이온 K⁺ | MOLECULE | REFERENCE_COORDINATES | 2 | 160 | 3 |
| `mol.calcium_ion` | 칼슘 이온 Ca²⁺ | MOLECULE | REFERENCE_COORDINATES | 2 | 160 | 3 |
| `mol.chloride_ion` | 염화 이온 Cl⁻ | MOLECULE | REFERENCE_COORDINATES | 2 | 160 | 3 |
| `mol.glucose_alpha` | 포도당(α-D-포도피라노스) | MOLECULE | REFERENCE_COORDINATES | 7 | 4,320 | 20 |
| `mol.glucose_beta` | 포도당(β-D-포도피라노스) | MOLECULE | REFERENCE_COORDINATES | 7 | 4,320 | 20 |
| `mol.atp` | ATP | MOLECULE | REFERENCE_COORDINATES | 11 | 8,500 | 33 |
| `mol.adp` | ADP | MOLECULE | REFERENCE_COORDINATES | 11 | 7,600 | 31 |
| `mol.epinephrine` | 아드레날린(에피네프린) | MOLECULE | REFERENCE_COORDINATES | 9 | 4,680 | 22 |
| `mol.norepinephrine` | 노르아드레날린 | MOLECULE | REFERENCE_COORDINATES | 9 | 4,140 | 21 |
| `mol.acetylcholine` | 아세틸콜린 | MOLECULE | REFERENCE_COORDINATES | 9 | 4,660 | 22 |
| `mol.aspirin` | 아스피린(약물) | MOLECULE | REFERENCE_COORDINATES | 7 | 3,780 | 18 |
| `mol.furosemide` | 푸로세미드(이뇨제) | MOLECULE | REFERENCE_COORDINATES | 13 | 5,780 | 29 |
| `mol.caffeine` | 카페인 | MOLECULE | REFERENCE_COORDINATES | 9 | 4,340 | 22 |
| `mol.penicillin_g` | 페니실린 G(열린 형태) | MOLECULE | REFERENCE_COORDINATES | 11 | 7,760 | 31 |
