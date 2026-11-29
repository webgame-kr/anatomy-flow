# 미확보 모델 보고 (STEP 05-B Gap Report)

생성: `tools/anatomy/library_coverage.py` (2026-11-29). 기준은 요구서 8장 최소 목록. "없음·일부" 항목만 적는다.

- 조사한 자료: BodyParts3D 4.0 isa/partof 전체 OBJ 2,234개(머리글·IS-A 조상·이름).
- 조사한 자료: Z-Anatomy Startup.blend 객체 7,184개(STEP 04-B+ 목록, 컬렉션·라이선스).
- 조사한 자료: Registry(Uberon·FMA·HRA 참조 장기).
- 임의 형상을 실제 장기처럼 만들지 않았다. 개념 모델이 필요한 항목은 "개념 모델 제작 필요"로 적었다.

| 계통 | 구조 | 상태 | 분류 | 조사 결과·원인 | 대체·향후 방법 | 우선순위 |
|---|---|---|---|---|---|---|
| 골격계 | 관절연골 | 없음 | 원본 데이터에서 검색되지 않음 | BodyParts3D·Z-Anatomy에서 관절연골 독립 메시를 찾지 못함(이름 검색). | STEP 05-F/05-C에서 관절 단면 개념 모델 | 보통 |
| 근육계 | 표층·심층 구분 | 없음 | 원본 데이터에서 검색되지 않음 | BodyParts3D 이름·IS-A에 표층/심층 구분 정보가 거의 없다. 이름으로 임의 판정하지 않았다. | STEP 05-D 관계 데이터(층 정보)로 연결 | 보통 |
| 신경계·감각기관 | 대뇌엽 | 일부 | 개별 구조 분리 불가능 | BodyParts3D에는 뒤통수엽·섬엽만 독립 element가 있고 이마엽·마루엽·관자엽은 반구 표면에 합쳐져 있다. | Z-Anatomy 대뇌 이랑은 출처 불명(Brainder) 계열이라 제외 → 다른 공개 모델 조사 | 보통 |
| 신경계·감각기관 | 척수 | 없음 | 원본 데이터에서 검색되지 않음 | BodyParts3D에는 척수 중심관·뒤뿌리 등 일부만 있고 척수 전체 표면이 없다. Z-Anatomy 척수(White matter 계열)는 출처 불명이라 제외. | HRA 척수 모델(CC BY 4.0) 조사 또는 개념 모델 | 높음 |
| 신경계·감각기관 | 중이 | 없음 | 모델의 라이선스 미확인·비상업 조건 | 귓속뼈(망치뼈·모루뼈·등자뼈)는 BodyParts3D에 없다. Z-Anatomy 귓속뼈는 속귀 모델(CC-BY-NC-SA)과 같은 출처일 수 있어 제외. 귀관(Z-Anatomy)·고막만 있다. | 출처 확인 후 추가 또는 개념 모델 | 보통 |
| 신경계·감각기관 | 내이 | 없음 | 모델의 라이선스 미확인·비상업 조건 | Z-Anatomy 속귀는 'Anatomy of the Inner Ear - University of Dundee - CC-BY-NC-SA 4.0'(비상업) → 공개 배포 제외. 달팽이신경(뇌신경)만 있다. | 상업 이용 가능한 공개 모델 조사 또는 개념 모델 | 보통 |
| 신경계·감각기관 | 달팽이관 | 없음 | 모델의 라이선스 미확인·비상업 조건 | 위와 같음(비상업 조건). | 개념 모델 | 보통 |
| 신경계·감각기관 | 반고리관 | 없음 | 모델의 라이선스 미확인·비상업 조건 | 위와 같음(비상업 조건). | 개념 모델 | 보통 |
| 심혈관계 | 심실중격 | 없음 | 개별 구조 분리 불가능 | BodyParts3D에 심실중격 독립 메시가 없다(통합 심실 벽 FJ2428만). 임의로 자르지 않았다. | 05-F 교육용 영역 모델(heart-v2-ventricle-regions는 근사, 검증 전) | 높음 |
| 심혈관계 | 힘줄끈 | 없음 | 개별 구조 분리 불가능 | 힘줄끈은 방실판막 첨판 element 안에 합쳐져 있다(STEP 04-B+ 조사). | 판막 element로 표시 | 보통 |
| 심혈관계 | 심장 전도계 | 없음 | 원본 데이터에서 검색되지 않음 | BodyParts3D·Z-Anatomy에 전도계 메시가 없다. | 개념 모델(STEP 05-C) | 높음 |
| 심혈관계 | 미세혈관 | 없음 | 개념 모델 제작 필요 | 해부 모델에 미세혈관은 없다(정상). 기존 개념 장면(content/micro, STEP 04-A)이 있다. | STEP 05-C 미세 구조 모델 | 보통 |
| 호흡기계 | 기관연골 | 없음 | 개별 구조 분리 불가능 | 기관은 element 하나(연골 고리 분리 없음). | - | 보통 |
| 호흡기계 | 엽기관지 | 없음 | 원본 데이터에서 검색되지 않음 | 이름 기준 목록 일치 수가 부족(원본 이름이 다를 수 있음 → 검토 필요). | 이름 재검색 | 보통 |
| 호흡기계 | 폐열 | 없음 | 개별 구조 분리 불가능 | 폐열은 폐엽 사이 경계로만 보인다(독립 메시 없음). | - | 보통 |
| 호흡기계 | 기관지폐구역 | 없음 | 원본 데이터에서 검색되지 않음 | 구역 표면 메시가 없다(구역 기관지·혈관 element만). | 개념 모델(구역 색 구분) | 보통 |
| 비뇨기계 | 신피질 | 없음 | 실제 내부 구조 없음 | BodyParts3D 콩팥은 외부 표면뿐(내부 구조 없음). Z-Anatomy 콩팥은 NC 조건(Lissie Cowley)이라 제외. | STEP 05-C 콩팥 단면 개념 모델 | 높음 |
| 비뇨기계 | 신수질 | 없음 | 실제 내부 구조 없음 | 위와 같음. | STEP 05-C | 높음 |
| 비뇨기계 | 신장피라미드 | 없음 | 실제 내부 구조 없음 | 위와 같음. | STEP 05-C | 보통 |
| 비뇨기계 | 신배 | 없음 | 실제 내부 구조 없음 | 위와 같음. | STEP 05-C | 보통 |
| 비뇨기계 | 신우 | 없음 | 모델의 라이선스 미확인·비상업 조건 | Z-Anatomy 신우는 NC 콩팥 모델과 함께 제외. | STEP 05-C | 보통 |
| 비뇨기계 | 관련 조임근 | 없음 | 원본 데이터에서 검색되지 않음 | 요도 조임근 element를 찾지 못함(항문 조임근만 있음). | 조사 | 보통 |
| 내분비계 | 부갑상샘 | 없음 | 모델은 존재하나 품질 부족 | Z-Anatomy 부갑상샘은 4면짜리 표시점(형상 아님)이라 제외. | 개념 모델 | 보통 |
| 내분비계 | 난소 | 없음 | 원본 데이터에서 검색되지 않음 | BodyParts3D·Z-Anatomy 모두 남성 표본(여성 생식기관 없음). | HRA 여성 장기(CC BY 4.0, 다른 인체 → 독립 장면) — 다운로드 승인 필요 | 높음 |
| 림프·면역계 | 대표 림프관 | 없음 | 원본 데이터에서 검색되지 않음 | 림프관 메시를 찾지 못함(BodyParts3D·Z-Anatomy). | HRA·기타 공개 모델 조사, 임의 제작 금지 | 높음 |
| 림프·면역계 | 림프줄기 | 없음 | 원본 데이터에서 검색되지 않음 | 위와 같음. | 조사 | 보통 |
| 림프·면역계 | 가슴림프관 | 없음 | 원본 데이터에서 검색되지 않음 | 가슴림프관 메시를 찾지 못함. | 조사 | 높음 |
| 림프·면역계 | 오른림프관 | 없음 | 원본 데이터에서 검색되지 않음 | 위와 같음. | 조사 | 보통 |
| 림프·면역계 | 골수 | 없음 | 개념 모델 제작 필요 | 골수 메시는 없다(뼈 내부). | STEP 05-C 조직 개념 모델 | 보통 |
| 외피계 | 머리 피부 | 없음 | 개별 구조 분리 불가능 | BodyParts3D 피부는 전신 한 메시(부위 분리 없음). | - | 보통 |
| 외피계 | 몸통 피부 | 없음 | 개별 구조 분리 불가능 | 위와 같음. | - | 보통 |
| 외피계 | 상지 피부 | 없음 | 개별 구조 분리 불가능 | 위와 같음. | - | 보통 |
| 외피계 | 하지 피부 | 없음 | 개별 구조 분리 불가능 | 위와 같음. | - | 보통 |
| 생식계 | 정관 | 없음 | 원본 데이터에서 검색되지 않음 | 이름 기준 목록 일치 수가 부족(원본 이름이 다를 수 있음 → 검토 필요). | 이름 재검색 | 보통 |
| 생식계 | 난소 | 없음 | 원본 데이터에서 검색되지 않음 | BodyParts3D·Z-Anatomy 모두 남성 표본. | HRA 여성 생식기관(CC BY 4.0) — 다운로드 승인 필요, 다른 인체라 독립 장면 | 높음 |
| 생식계 | 자궁관 | 없음 | 원본 데이터에서 검색되지 않음 | 위와 같음. | HRA | 보통 |
| 생식계 | 자궁 | 없음 | 원본 데이터에서 검색되지 않음 | 위와 같음. | HRA | 높음 |
| 생식계 | 자궁내막 | 없음 | 원본 데이터에서 검색되지 않음 | 위와 같음. | STEP 05-C 조직 | 보통 |
| 생식계 | 자궁경부 | 없음 | 원본 데이터에서 검색되지 않음 | 위와 같음. | HRA | 보통 |
| 생식계 | 질 | 없음 | 원본 데이터에서 검색되지 않음 | 위와 같음. | HRA | 보통 |
| 생식계 | 외부 생식기관(여성) | 없음 | 원본 데이터에서 검색되지 않음 | 위와 같음. | 조사 | 보통 |
| 생식계 | 유방 | 없음 | 원본 데이터에서 검색되지 않음 | 유방 조직 메시 없음(Z-Anatomy는 영역 표시뿐). | HRA 조사 | 보통 |

총 42개 항목.

## Registry 밖 Z-Anatomy 객체 (매핑 필요)

Z-Anatomy 객체 623개는 Registry(Uberon·BodyParts3D FMA)에 같은 이름의 개념이 없어 내부 ID `za.<이름>`으로 표시했다.
대부분 신경 가지와 림프절 이름이다. 외부 ID를 만들지 않았다. STEP 05-D에서 FMA 전체 목록과 대조한다.

| 자산:노드 | Z-Anatomy 객체 | 내부 ID |
|---|---|---|
| `za-nervous-peripheral:za_communicating_branch_of_median_nerve_with_ulnar_nerve_l` | (Communicating branch of median nerve with ulnar nerve).l | `za.communicating_branch_of_median_nerve_with_ulnar_nerve` |
| `za-nervous-peripheral:za_communicating_branch_of_median_nerve_with_ulnar_nerve_r` | (Communicating branch of median nerve with ulnar nerve).r | `za.communicating_branch_of_median_nerve_with_ulnar_nerve` |
| `za-nervous-peripheral:za_anterior_branch_of_medial_antebrachial_cutaneous_nerve_l` | Anterior branch of medial antebrachial cutaneous nerve.l | `za.anterior_branch_of_medial_antebrachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_anterior_branch_of_medial_antebrachial_cutaneous_nerve_r` | Anterior branch of medial antebrachial cutaneous nerve.r | `za.anterior_branch_of_medial_antebrachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_anterior_branch_of_obturator_nerve_l` | Anterior branch of obturator nerve.l | `za.anterior_branch_of_obturator_nerve` |
| `za-nervous-peripheral:za_anterior_branch_of_obturator_nerve_r` | Anterior branch of obturator nerve.r | `za.anterior_branch_of_obturator_nerve` |
| `za-nervous-peripheral:za_anterior_cutaneous_branches_of_femoral_nerve_l` | Anterior cutaneous branches of femoral nerve.l | `za.anterior_cutaneous_branches_of_femoral_nerve` |
| `za-nervous-peripheral:za_anterior_cutaneous_branches_of_femoral_nerve_r` | Anterior cutaneous branches of femoral nerve.r | `za.anterior_cutaneous_branches_of_femoral_nerve` |
| `za-nervous-peripheral:za_anterior_division_of_inferior_trunk_of_brachial_plexus_l` | Anterior division of inferior trunk of brachial plexus.l | `za.anterior_division_of_inferior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_anterior_division_of_inferior_trunk_of_brachial_plexus_r` | Anterior division of inferior trunk of brachial plexus.r | `za.anterior_division_of_inferior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_anterior_division_of_mandibular_nerve_l` | Anterior division of mandibular nerve.l | `za.anterior_division_of_mandibular_nerve` |
| `za-nervous-peripheral:za_anterior_division_of_mandibular_nerve_r` | Anterior division of mandibular nerve.r | `za.anterior_division_of_mandibular_nerve` |
| `za-nervous-peripheral:za_anterior_division_of_middle_trunk_of_brachial_plexus_l` | Anterior division of middle trunk of brachial plexus.l | `za.anterior_division_of_middle_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_anterior_division_of_middle_trunk_of_brachial_plexus_r` | Anterior division of middle trunk of brachial plexus.r | `za.anterior_division_of_middle_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_anterior_division_of_superior_trunk_of_brachial_plexus_l` | Anterior division of superior trunk of brachial plexus.l | `za.anterior_division_of_superior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_anterior_division_of_superior_trunk_of_brachial_plexus_r` | Anterior division of superior trunk of brachial plexus.r | `za.anterior_division_of_superior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_anterior_interosseous_nerve_of_forearm_l` | Anterior interosseous nerve of forearm.l | `za.anterior_interosseous_nerve_of_forearm` |
| `za-nervous-peripheral:za_anterior_interosseous_nerve_of_forearm_r` | Anterior interosseous nerve of forearm.r | `za.anterior_interosseous_nerve_of_forearm` |
| `za-nervous-peripheral:za_anterior_root_of_posterior_femoral_cutaneous_nerve_l` | Anterior root of posterior femoral cutaneous nerve.l | `za.anterior_root_of_posterior_femoral_cutaneous_nerve` |
| `za-nervous-peripheral:za_anterior_root_of_posterior_femoral_cutaneous_nerve_r` | Anterior root of posterior femoral cutaneous nerve.r | `za.anterior_root_of_posterior_femoral_cutaneous_nerve` |
| `za-nervous-peripheral:za_anterior_root_of_spinal_nerve_l` | Anterior root of spinal nerve.l | `za.anterior_root_of_spinal_nerve` |
| `za-nervous-peripheral:za_anterior_root_of_spinal_nerve_r` | Anterior root of spinal nerve.r | `za.anterior_root_of_spinal_nerve` |
| `za-nervous-peripheral:za_common_palmar_digital_branches_of_median_nerve_l` | Common palmar digital branches of median nerve.l | `za.common_palmar_digital_branches_of_median_nerve` |
| `za-nervous-peripheral:za_common_palmar_digital_branches_of_median_nerve_r` | Common palmar digital branches of median nerve.r | `za.common_palmar_digital_branches_of_median_nerve` |
| `za-nervous-peripheral:za_common_palmar_digital_branches_of_ulnar_nerve_l` | Common palmar digital branches of ulnar nerve.l | `za.common_palmar_digital_branches_of_ulnar_nerve` |
| `za-nervous-peripheral:za_common_palmar_digital_branches_of_ulnar_nerve_r` | Common palmar digital branches of ulnar nerve.r | `za.common_palmar_digital_branches_of_ulnar_nerve` |
| `za-nervous-peripheral:za_common_plantar_digital_branches_of_lateral_plantar_nerve_l` | Common plantar digital branches of lateral plantar nerve.l | `za.common_plantar_digital_branches_of_lateral_plantar_nerve` |
| `za-nervous-peripheral:za_common_plantar_digital_branches_of_lateral_plantar_nerve_r` | Common plantar digital branches of lateral plantar nerve.r | `za.common_plantar_digital_branches_of_lateral_plantar_nerve` |
| `za-nervous-peripheral:za_common_plantar_digital_branches_of_medial_plantar_nerve` | Common plantar digital branches of medial plantar nerve | `za.common_plantar_digital_branches_of_medial_plantar_nerve` |
| `za-nervous-peripheral:za_common_plantar_digital_branches_of_medial_plantar_nerve_l` | Common plantar digital branches of medial plantar nerve.l | `za.common_plantar_digital_branches_of_medial_plantar_nerve` |
| `za-nervous-peripheral:za_deep_branch_of_radial_nerve_l` | Deep branch of radial nerve.l | `za.deep_branch_of_radial_nerve` |
| `za-nervous-peripheral:za_deep_branch_of_radial_nerve_r` | Deep branch of radial nerve.r | `za.deep_branch_of_radial_nerve` |
| `za-nervous-peripheral:za_deep_branch_of_ulnar_nerve_l` | Deep branch of ulnar nerve.l | `za.deep_branch_of_ulnar_nerve` |
| `za-nervous-peripheral:za_deep_branch_of_ulnar_nerve_r` | Deep branch of ulnar nerve.r | `za.deep_branch_of_ulnar_nerve` |
| `za-nervous-peripheral:za_dorsal_branch_of_ulnar_nerve_l` | Dorsal branch of ulnar nerve.l | `za.dorsal_branch_of_ulnar_nerve` |
| `za-nervous-peripheral:za_dorsal_branch_of_ulnar_nerve_r` | Dorsal branch of ulnar nerve.r | `za.dorsal_branch_of_ulnar_nerve` |
| `za-nervous-peripheral:za_dorsal_digital_branches_of_deep_fibular_nerve_l` | Dorsal digital branches of deep fibular nerve.l | `za.dorsal_digital_branches_of_deep_fibular_nerve` |
| `za-nervous-peripheral:za_dorsal_digital_branches_of_deep_fibular_nerve_r` | Dorsal digital branches of deep fibular nerve.r | `za.dorsal_digital_branches_of_deep_fibular_nerve` |
| `za-nervous-peripheral:za_dorsal_digital_branches_of_radial_nerve_l` | Dorsal digital branches of radial nerve.l | `za.dorsal_digital_branches_of_radial_nerve` |
| `za-nervous-peripheral:za_dorsal_digital_branches_of_radial_nerve_r` | Dorsal digital branches of radial nerve.r | `za.dorsal_digital_branches_of_radial_nerve` |
| `za-nervous-peripheral:za_dorsal_digital_branches_of_superficial_fibular_nerve_l` | Dorsal digital branches of superficial fibular nerve.l | `za.dorsal_digital_branches_of_superficial_fibular_nerve` |
| `za-nervous-peripheral:za_dorsal_digital_branches_of_superficial_fibular_nerve_r` | Dorsal digital branches of superficial fibular nerve.r | `za.dorsal_digital_branches_of_superficial_fibular_nerve` |
| `za-nervous-peripheral:za_dorsal_digital_branches_of_ulnar_nerve_l` | Dorsal digital branches of ulnar nerve.l | `za.dorsal_digital_branches_of_ulnar_nerve` |
| `za-nervous-peripheral:za_dorsal_digital_branches_of_ulnar_nerve_r` | Dorsal digital branches of ulnar nerve.r | `za.dorsal_digital_branches_of_ulnar_nerve` |
| `za-nervous-peripheral:za_dorsal_scapular_nerve_l` | Dorsal scapular nerve.l | `za.dorsal_scapular_nerve` |
| `za-nervous-peripheral:za_dorsal_scapular_nerve_r` | Dorsal scapular nerve.r | `za.dorsal_scapular_nerve` |
| `za-nervous-peripheral:za_femoral_branch_of_genitofemoral_nerve_l` | Femoral branch of genitofemoral nerve.l | `za.femoral_branch_of_genitofemoral_nerve` |
| `za-nervous-peripheral:za_femoral_branch_of_genitofemoral_nerve_r` | Femoral branch of genitofemoral nerve.r | `za.femoral_branch_of_genitofemoral_nerve` |
| `za-nervous-peripheral:za_ganglia_of_sympathetic_trunk_l` | Ganglia of sympathetic trunk.l | `za.ganglia_of_sympathetic_trunk` |
| `za-nervous-peripheral:za_ganglia_of_sympathetic_trunk_r` | Ganglia of sympathetic trunk.r | `za.ganglia_of_sympathetic_trunk` |
| `za-nervous-peripheral:za_genital_branch_of_genitofemoral_nerve_l` | Genital branch of genitofemoral nerve.l | `za.genital_branch_of_genitofemoral_nerve` |
| `za-nervous-peripheral:za_genital_branch_of_genitofemoral_nerve_r` | Genital branch of genitofemoral nerve.r | `za.genital_branch_of_genitofemoral_nerve` |
| `za-nervous-peripheral:za_genitofemoral_nerve_l` | Genitofemoral nerve.l | `za.genitofemoral_nerve` |
| `za-nervous-peripheral:za_genitofemoral_nerve_r` | Genitofemoral nerve.r | `za.genitofemoral_nerve` |
| `za-nervous-peripheral:za_ilio_inguinal_nerve_l` | Ilio-inguinal nerve.l | `za.ilio_inguinal_nerve` |
| `za-nervous-peripheral:za_ilio_inguinal_nerve_r` | Ilio-inguinal nerve.r | `za.ilio_inguinal_nerve` |
| `za-nervous-peripheral:za_iliohypogastric_nerve_l` | Iliohypogastric nerve.l | `za.iliohypogastric_nerve` |
| `za-nervous-peripheral:za_iliohypogastric_nerve_r` | Iliohypogastric nerve.r | `za.iliohypogastric_nerve` |
| `za-nervous-peripheral:za_inferior_lateral_brachial_cutaneous_nerve_l` | Inferior lateral brachial cutaneous nerve.l | `za.inferior_lateral_brachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_inferior_lateral_brachial_cutaneous_nerve_r` | Inferior lateral brachial cutaneous nerve.r | `za.inferior_lateral_brachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_inferior_subscapular_nerve_l` | Inferior subscapular nerve.l | `za.inferior_subscapular_nerve` |
| `za-nervous-peripheral:za_inferior_subscapular_nerve_r` | Inferior subscapular nerve.r | `za.inferior_subscapular_nerve` |
| `za-nervous-peripheral:za_inferior_trunk_of_brachial_plexus_l` | Inferior trunk of brachial plexus.l | `za.inferior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_inferior_trunk_of_brachial_plexus_r` | Inferior trunk of brachial plexus.r | `za.inferior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_infrapatellar_branch_of_saphenous_nerve_l` | Infrapatellar branch of saphenous nerve.l | `za.infrapatellar_branch_of_saphenous_nerve` |
| `za-nervous-peripheral:za_infrapatellar_branch_of_saphenous_nerve_r` | Infrapatellar branch of saphenous nerve.r | `za.infrapatellar_branch_of_saphenous_nerve` |
| `za-nervous-peripheral:za_intercostal_nerves_l` | Intercostal nerves.l | `za.intercostal_nerves` |
| `za-nervous-peripheral:za_intercostal_nerves_r` | Intercostal nerves.r | `za.intercostal_nerves` |
| `za-nervous-peripheral:za_intermediate_dorsal_cutaneous_nerve_of_foot_l` | Intermediate dorsal cutaneous nerve of foot.l | `za.intermediate_dorsal_cutaneous_nerve_of_foot` |
| `za-nervous-peripheral:za_intermediate_dorsal_cutaneous_nerve_of_foot_r` | Intermediate dorsal cutaneous nerve of foot.r | `za.intermediate_dorsal_cutaneous_nerve_of_foot` |
| `za-nervous-peripheral:za_lateral_antebrachial_cutaneous_nerve_l` | Lateral antebrachial cutaneous nerve.l | `za.lateral_antebrachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_lateral_antebrachial_cutaneous_nerve_r` | Lateral antebrachial cutaneous nerve.r | `za.lateral_antebrachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_lateral_femoral_cutaneous_nerve_l` | Lateral femoral cutaneous nerve.l | `za.lateral_femoral_cutaneous_nerve` |
| `za-nervous-peripheral:za_lateral_femoral_cutaneous_nerve_r` | Lateral femoral cutaneous nerve.r | `za.lateral_femoral_cutaneous_nerve` |
| `za-nervous-peripheral:za_lateral_pectoral_nerve_l` | Lateral pectoral nerve.l | `za.lateral_pectoral_nerve` |
| `za-nervous-peripheral:za_lateral_pectoral_nerve_r` | Lateral pectoral nerve.r | `za.lateral_pectoral_nerve` |
| `za-nervous-peripheral:za_long_thoracic_nerve_l` | Long thoracic nerve.l | `za.long_thoracic_nerve` |
| `za-nervous-peripheral:za_long_thoracic_nerve_r` | Long thoracic nerve.r | `za.long_thoracic_nerve` |
| `za-nervous-peripheral:za_medial_antebrachial_cutaneous_nerve_l` | Medial antebrachial cutaneous nerve.l | `za.medial_antebrachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_medial_antebrachial_cutaneous_nerve_r` | Medial antebrachial cutaneous nerve.r | `za.medial_antebrachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_medial_brachial_cutaneous_nerve_l` | Medial brachial cutaneous nerve.l | `za.medial_brachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_medial_brachial_cutaneous_nerve_r` | Medial brachial cutaneous nerve.r | `za.medial_brachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_medial_crural_cutaneous_branches_of_saphenous_nerve_l` | Medial crural cutaneous branches of saphenous nerve.l | `za.medial_crural_cutaneous_branches_of_saphenous_nerve` |
| `za-nervous-peripheral:za_medial_crural_cutaneous_branches_of_saphenous_nerve_r` | Medial crural cutaneous branches of saphenous nerve.r | `za.medial_crural_cutaneous_branches_of_saphenous_nerve` |
| `za-nervous-peripheral:za_medial_dorsal_cutaneous_nerve_of_foot_l` | Medial dorsal cutaneous nerve of foot.l | `za.medial_dorsal_cutaneous_nerve_of_foot` |
| `za-nervous-peripheral:za_medial_dorsal_cutaneous_nerve_of_foot_r` | Medial dorsal cutaneous nerve of foot.r | `za.medial_dorsal_cutaneous_nerve_of_foot` |
| `za-nervous-peripheral:za_medial_pectoral_nerve_l` | Medial pectoral nerve.l | `za.medial_pectoral_nerve` |
| `za-nervous-peripheral:za_medial_pectoral_nerve_r` | Medial pectoral nerve.r | `za.medial_pectoral_nerve` |
| `za-nervous-peripheral:za_medial_sural_cutaneous_nerve_l` | Medial sural cutaneous nerve.l | `za.medial_sural_cutaneous_nerve` |
| `za-nervous-peripheral:za_medial_sural_cutaneous_nerve_r` | Medial sural cutaneous nerve.r | `za.medial_sural_cutaneous_nerve` |
| `za-nervous-peripheral:za_meningeal_branch_of_maxillary_nerve_l` | Meningeal branch of maxillary nerve.l | `za.meningeal_branch_of_maxillary_nerve` |
| `za-nervous-peripheral:za_meningeal_branch_of_maxillary_nerve_r` | Meningeal branch of maxillary nerve.r | `za.meningeal_branch_of_maxillary_nerve` |
| `za-nervous-peripheral:za_middle_trunk_of_brachial_plexus_l` | Middle trunk of brachial plexus.l | `za.middle_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_middle_trunk_of_brachial_plexus_r` | Middle trunk of brachial plexus.r | `za.middle_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_muscular_branches_of_axillary_nerve_l` | Muscular branches of axillary nerve.l | `za.muscular_branches_of_axillary_nerve` |
| `za-nervous-peripheral:za_muscular_branches_of_axillary_nerve_r` | Muscular branches of axillary nerve.r | `za.muscular_branches_of_axillary_nerve` |
| `za-nervous-peripheral:za_muscular_branches_of_deep_fibular_nerve_l` | Muscular branches of deep fibular nerve.l | `za.muscular_branches_of_deep_fibular_nerve` |
| `za-nervous-peripheral:za_muscular_branches_of_deep_fibular_nerve_r` | Muscular branches of deep fibular nerve.r | `za.muscular_branches_of_deep_fibular_nerve` |
| `za-nervous-peripheral:za_muscular_branches_of_median_nerve_l` | Muscular branches of median nerve.l | `za.muscular_branches_of_median_nerve` |
| `za-nervous-peripheral:za_muscular_branches_of_median_nerve_r` | Muscular branches of median nerve.r | `za.muscular_branches_of_median_nerve` |
| `za-nervous-peripheral:za_muscular_branches_of_radial_nerve_l` | Muscular branches of radial nerve.l | `za.muscular_branches_of_radial_nerve` |
| `za-nervous-peripheral:za_muscular_branches_of_radial_nerve_r` | Muscular branches of radial nerve.r | `za.muscular_branches_of_radial_nerve` |
| `za-nervous-peripheral:za_muscular_branches_of_ulnar_nerve_l` | Muscular branches of ulnar nerve.l | `za.muscular_branches_of_ulnar_nerve` |
| `za-nervous-peripheral:za_muscular_branches_of_ulnar_nerve_r` | Muscular branches of ulnar nerve.r | `za.muscular_branches_of_ulnar_nerve` |
| `za-nervous-peripheral:za_nerve_to_mylohyoid_muscle_l` | Nerve to mylohyoid muscle.l | `za.nerve_to_mylohyoid_muscle` |
| `za-nervous-peripheral:za_nerve_to_mylohyoid_muscle_r` | Nerve to mylohyoid muscle.r | `za.nerve_to_mylohyoid_muscle` |
| `za-nervous-peripheral:za_nerve_to_piriformis_muscle_l` | Nerve to piriformis muscle.l | `za.nerve_to_piriformis_muscle` |
| `za-nervous-peripheral:za_nerve_to_piriformis_muscle_r` | Nerve to piriformis muscle.r | `za.nerve_to_piriformis_muscle` |
| `za-nervous-peripheral:za_nerve_to_quadratus_femoris_muscle_l` | Nerve to quadratus femoris muscle.l | `za.nerve_to_quadratus_femoris_muscle` |
| `za-nervous-peripheral:za_nerve_to_quadratus_femoris_muscle_r` | Nerve to quadratus femoris muscle.r | `za.nerve_to_quadratus_femoris_muscle` |
| `za-nervous-peripheral:za_palmar_branch_of_ulnar_nerve_l` | Palmar branch of ulnar nerve.l | `za.palmar_branch_of_ulnar_nerve` |
| `za-nervous-peripheral:za_palmar_branch_of_ulnar_nerve_r` | Palmar branch of ulnar nerve.r | `za.palmar_branch_of_ulnar_nerve` |
| `za-nervous-peripheral:za_posterior_antebrachial_cutaneous_nerve_l` | Posterior antebrachial cutaneous nerve.l | `za.posterior_antebrachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_posterior_antebrachial_cutaneous_nerve_r` | Posterior antebrachial cutaneous nerve.r | `za.posterior_antebrachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_posterior_branch_of_medial_antebrachial_cutaneous_nerve_l` | Posterior branch of medial antebrachial cutaneous nerve.l | `za.posterior_branch_of_medial_antebrachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_posterior_branch_of_medial_antebrachial_cutaneous_nerve_r` | Posterior branch of medial antebrachial cutaneous nerve.r | `za.posterior_branch_of_medial_antebrachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_posterior_branch_of_obturator_nerve_l` | Posterior branch of obturator nerve.l | `za.posterior_branch_of_obturator_nerve` |
| `za-nervous-peripheral:za_posterior_branch_of_obturator_nerve_r` | Posterior branch of obturator nerve.r | `za.posterior_branch_of_obturator_nerve` |
| `za-nervous-peripheral:za_posterior_cord_of_brachial_plexus_l` | Posterior cord of brachial plexus.l | `za.posterior_cord_of_brachial_plexus` |
| `za-nervous-peripheral:za_posterior_cord_of_brachial_plexus_r` | Posterior cord of brachial plexus.r | `za.posterior_cord_of_brachial_plexus` |
| `za-nervous-peripheral:za_posterior_division_of_inferior_trunk_of_brachial_plexus_l` | Posterior division of inferior trunk of brachial plexus.l | `za.posterior_division_of_inferior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_posterior_division_of_inferior_trunk_of_brachial_plexus_r` | Posterior division of inferior trunk of brachial plexus.r | `za.posterior_division_of_inferior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_posterior_division_of_mandibular_nerve_l` | Posterior division of mandibular nerve.l | `za.posterior_division_of_mandibular_nerve` |
| `za-nervous-peripheral:za_posterior_division_of_mandibular_nerve_r` | Posterior division of mandibular nerve.r | `za.posterior_division_of_mandibular_nerve` |
| `za-nervous-peripheral:za_posterior_division_of_middle_trunk_of_brachial_plexus_l` | Posterior division of middle trunk of brachial plexus.l | `za.posterior_division_of_middle_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_posterior_division_of_middle_trunk_of_brachial_plexus_r` | Posterior division of middle trunk of brachial plexus.r | `za.posterior_division_of_middle_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_posterior_division_of_superior_trunk_of_brachial_plexus_l` | Posterior division of superior trunk of brachial plexus.l | `za.posterior_division_of_superior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_posterior_division_of_superior_trunk_of_brachial_plexus_r` | Posterior division of superior trunk of brachial plexus.r | `za.posterior_division_of_superior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_posterior_femoral_cutaneous_nerve_l` | Posterior femoral cutaneous nerve.l | `za.posterior_femoral_cutaneous_nerve` |
| `za-nervous-peripheral:za_posterior_femoral_cutaneous_nerve_r` | Posterior femoral cutaneous nerve.r | `za.posterior_femoral_cutaneous_nerve` |
| `za-nervous-peripheral:za_posterior_interosseous_nerve_of_forearm_l` | Posterior interosseous nerve of forearm.l | `za.posterior_interosseous_nerve_of_forearm` |
| `za-nervous-peripheral:za_posterior_interosseous_nerve_of_forearm_r` | Posterior interosseous nerve of forearm.r | `za.posterior_interosseous_nerve_of_forearm` |
| `za-nervous-peripheral:za_posterior_root_of_posterior_femoral_cutaneous_nerve_l` | Posterior root of posterior femoral cutaneous nerve.l | `za.posterior_root_of_posterior_femoral_cutaneous_nerve` |
| `za-nervous-peripheral:za_posterior_root_of_posterior_femoral_cutaneous_nerve_r` | Posterior root of posterior femoral cutaneous nerve.r | `za.posterior_root_of_posterior_femoral_cutaneous_nerve` |
| `za-nervous-peripheral:za_proper_palmar_digital_branches_of_median_nerve_l` | Proper palmar digital branches of median nerve.l | `za.proper_palmar_digital_branches_of_median_nerve` |
| `za-nervous-peripheral:za_proper_palmar_digital_branches_of_median_nerve_r` | Proper palmar digital branches of median nerve.r | `za.proper_palmar_digital_branches_of_median_nerve` |
| `za-nervous-peripheral:za_proper_palmar_digital_branches_of_ulnar_nerve_l` | Proper palmar digital branches of ulnar nerve.l | `za.proper_palmar_digital_branches_of_ulnar_nerve` |
| `za-nervous-peripheral:za_proper_palmar_digital_branches_of_ulnar_nerve_r` | Proper palmar digital branches of ulnar nerve.r | `za.proper_palmar_digital_branches_of_ulnar_nerve` |
| `za-nervous-peripheral:za_proper_plantar_digital_branches_of_lateral_plantar_nerve_l` | Proper plantar digital branches of lateral plantar nerve.l | `za.proper_plantar_digital_branches_of_lateral_plantar_nerve` |
| `za-nervous-peripheral:za_proper_plantar_digital_branches_of_lateral_plantar_nerve_r` | Proper plantar digital branches of lateral plantar nerve.r | `za.proper_plantar_digital_branches_of_lateral_plantar_nerve` |
| `za-nervous-peripheral:za_proper_plantar_digital_branches_of_medial_plantar_nerve_l` | Proper plantar digital branches of medial plantar nerve.l | `za.proper_plantar_digital_branches_of_medial_plantar_nerve` |
| `za-nervous-peripheral:za_proper_plantar_digital_branches_of_medial_plantar_nerve_r` | Proper plantar digital branches of medial plantar nerve.r | `za.proper_plantar_digital_branches_of_medial_plantar_nerve` |
| `za-nervous-peripheral:za_roots_of_brachial_plexus_l` | Roots of brachial plexus.l | `za.roots_of_brachial_plexus` |
| `za-nervous-peripheral:za_roots_of_brachial_plexus_r` | Roots of brachial plexus.r | `za.roots_of_brachial_plexus` |
| `za-nervous-peripheral:za_subclavian_nerve_l` | Subclavian nerve.l | `za.subclavian_nerve` |
| `za-nervous-peripheral:za_subclavian_nerve_r` | Subclavian nerve.r | `za.subclavian_nerve` |
| `za-nervous-peripheral:za_superficial_branch_of_radial_nerve_l` | Superficial branch of radial nerve.l | `za.superficial_branch_of_radial_nerve` |
| `za-nervous-peripheral:za_superficial_branch_of_radial_nerve_r` | Superficial branch of radial nerve.r | `za.superficial_branch_of_radial_nerve` |
| `za-nervous-peripheral:za_superficial_branch_of_ulnar_nerve_l` | Superficial branch of ulnar nerve.l | `za.superficial_branch_of_ulnar_nerve` |
| `za-nervous-peripheral:za_superficial_branch_of_ulnar_nerve_r` | Superficial branch of ulnar nerve.r | `za.superficial_branch_of_ulnar_nerve` |
| `za-nervous-peripheral:za_superior_gluteal_nerve_l` | Superior gluteal nerve.l | `za.superior_gluteal_nerve` |
| `za-nervous-peripheral:za_superior_gluteal_nerve_r` | Superior gluteal nerve.r | `za.superior_gluteal_nerve` |
| `za-nervous-peripheral:za_superior_lateral_brachial_cutaneous_nerve_l` | Superior lateral brachial cutaneous nerve.l | `za.superior_lateral_brachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_superior_lateral_brachial_cutaneous_nerve_r` | Superior lateral brachial cutaneous nerve.r | `za.superior_lateral_brachial_cutaneous_nerve` |
| `za-nervous-peripheral:za_superior_subscapular_nerve_l` | Superior subscapular nerve.l | `za.superior_subscapular_nerve` |
| `za-nervous-peripheral:za_superior_subscapular_nerve_r` | Superior subscapular nerve.r | `za.superior_subscapular_nerve` |
| `za-nervous-peripheral:za_superior_trunk_of_brachial_plexus_l` | Superior trunk of brachial plexus.l | `za.superior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_superior_trunk_of_brachial_plexus_r` | Superior trunk of brachial plexus.r | `za.superior_trunk_of_brachial_plexus` |
| `za-nervous-peripheral:za_suprascapular_nerve_l` | Suprascapular nerve.l | `za.suprascapular_nerve` |
| `za-nervous-peripheral:za_suprascapular_nerve_r` | Suprascapular nerve.r | `za.suprascapular_nerve` |
| `za-nervous-peripheral:za_sural_communicating_branch_of_common_fibular_nerve_l` | Sural communicating branch of common fibular nerve.l | `za.sural_communicating_branch_of_common_fibular_nerve` |
| `za-nervous-peripheral:za_sural_communicating_branch_of_common_fibular_nerve_r` | Sural communicating branch of common fibular nerve.r | `za.sural_communicating_branch_of_common_fibular_nerve` |
| `za-nervous-peripheral:za_sympathetic_nerves_l` | Sympathetic nerves.l | `za.sympathetic_nerves` |
| `za-nervous-peripheral:za_sympathetic_nerves_r` | Sympathetic nerves.r | `za.sympathetic_nerves` |
| `za-nervous-peripheral:za_thoracodorsal_nerve_l` | Thoracodorsal nerve.l | `za.thoracodorsal_nerve` |
| `za-nervous-peripheral:za_thoracodorsal_nerve_r` | Thoracodorsal nerve.r | `za.thoracodorsal_nerve` |
| `za-lymphoid:za_anterior_tibial_node_l` | (Anterior tibial node).l | `za.anterior_tibial_node` |
| `za-lymphoid:za_anterior_tibial_node_r` | (Anterior tibial node).r | `za.anterior_tibial_node` |
| `za-lymphoid:za_lateral_lacunar_node_l` | (Lateral lacunar node).l | `za.lateral_lacunar_node` |
| `za-lymphoid:za_lateral_lacunar_node_r` | (Lateral lacunar node).r | `za.lateral_lacunar_node` |
| `za-lymphoid:za_posterior_tibial_node_l` | (Posterior tibial node).l | `za.posterior_tibial_node` |
| `za-lymphoid:za_posterior_tibial_node_r` | (Posterior tibial node).r | `za.posterior_tibial_node` |
| `za-lymphoid:za_retropyloric_nodes` | (Retropyloric nodes) | `za.retropyloric_nodes` |
| `za-lymphoid:za_subpyloric_nodes` | (Subpyloric nodes) | `za.subpyloric_nodes` |
| `za-lymphoid:za_anterior_axillary_nodes_l` | Anterior axillary nodes.l | `za.anterior_axillary_nodes` |
| `za-lymphoid:za_anterior_axillary_nodes_r` | Anterior axillary nodes.r | `za.anterior_axillary_nodes` |
| `za-lymphoid:za_anterior_inferior_jugular_nodes_l` | Anterior inferior jugular nodes.l | `za.anterior_inferior_jugular_nodes` |
| `za-lymphoid:za_anterior_inferior_jugular_nodes_r` | Anterior inferior jugular nodes.r | `za.anterior_inferior_jugular_nodes` |
| `za-lymphoid:za_apical_axillary_nodes_l` | Apical axillary nodes.l | `za.apical_axillary_nodes` |
| `za-lymphoid:za_apical_axillary_nodes_r` | Apical axillary nodes.r | `za.apical_axillary_nodes` |
| `za-lymphoid:za_appendicular_nodes` | Appendicular nodes | `za.appendicular_nodes` |
| `za-lymphoid:za_brachial_nodes_l` | Brachial nodes.l | `za.brachial_nodes` |
| `za-lymphoid:za_brachial_nodes_r` | Brachial nodes.r | `za.brachial_nodes` |
| `za-lymphoid:za_brachiocephalic_nodes` | Brachiocephalic nodes | `za.brachiocephalic_nodes` |
| `za-lymphoid:za_bucinator_node_l` | Bucinator node.l | `za.bucinator_node` |
| `za-lymphoid:za_bucinator_node_r` | Bucinator node.r | `za.bucinator_node` |
| `za-lymphoid:za_central_axillary_nodes_l` | Central axillary nodes.l | `za.central_axillary_nodes` |
| `za-lymphoid:za_central_axillary_nodes_r` | Central axillary nodes.r | `za.central_axillary_nodes` |
| `za-lymphoid:za_central_superior_mesenteric_nodes` | Central superior mesenteric nodes | `za.central_superior_mesenteric_nodes` |
| `za-lymphoid:za_coeliac_nodes` | Coeliac nodes | `za.coeliac_nodes` |
| `za-lymphoid:za_cubital_nodes_l` | Cubital nodes.l | `za.cubital_nodes` |
| `za-lymphoid:za_cubital_nodes_r` | Cubital nodes.r | `za.cubital_nodes` |
| `za-lymphoid:za_deep_popliteal_nodes_l` | Deep popliteal nodes.l | `za.deep_popliteal_nodes` |
| `za-lymphoid:za_deep_popliteal_nodes_r` | Deep popliteal nodes.r | `za.deep_popliteal_nodes` |
| `za-lymphoid:za_ileocolic_nodes` | Ileocolic nodes | `za.ileocolic_nodes` |
| `za-lymphoid:za_inferior_deep_lateral_cervical_nodes_l` | Inferior deep lateral cervical nodes.l | `za.inferior_deep_lateral_cervical_nodes` |
| `za-lymphoid:za_inferior_deep_lateral_cervical_nodes_r` | Inferior deep lateral cervical nodes.r | `za.inferior_deep_lateral_cervical_nodes` |
| `za-lymphoid:za_inferior_diaphragmatic_nodes` | Inferior diaphragmatic nodes | `za.inferior_diaphragmatic_nodes` |
| `za-lymphoid:za_inferior_epigastric_nodes_l` | Inferior epigastric nodes.l | `za.inferior_epigastric_nodes` |
| `za-lymphoid:za_inferior_epigastric_nodes_r` | Inferior epigastric nodes.r | `za.inferior_epigastric_nodes` |
| `za-lymphoid:za_inferior_gluteal_nodes_l` | Inferior gluteal nodes.l | `za.inferior_gluteal_nodes` |
| `za-lymphoid:za_inferior_gluteal_nodes_r` | Inferior gluteal nodes.r | `za.inferior_gluteal_nodes` |
| `za-lymphoid:za_inferior_pancreatic_nodes` | Inferior pancreatic nodes | `za.inferior_pancreatic_nodes` |
| `za-lymphoid:za_inferior_superficial_inguinal_nodes_l` | Inferior superficial inguinal nodes.l | `za.inferior_superficial_inguinal_nodes` |
| `za-lymphoid:za_inferior_superficial_inguinal_nodes_r` | Inferior superficial inguinal nodes.r | `za.inferior_superficial_inguinal_nodes` |
| `za-lymphoid:za_inferior_tracheobronchial_nodes` | Inferior tracheobronchial nodes | `za.inferior_tracheobronchial_nodes` |
| `za-lymphoid:za_infra_auricular_nodes_l` | Infra-auricular nodes.l | `za.infra_auricular_nodes` |
| `za-lymphoid:za_infra_auricular_nodes_r` | Infra-auricular nodes.r | `za.infra_auricular_nodes` |
| `za-lymphoid:za_infraclavicular_nodes_l` | Infraclavicular nodes.l | `za.infraclavicular_nodes` |
| `za-lymphoid:za_infraclavicular_nodes_r` | Infraclavicular nodes.r | `za.infraclavicular_nodes` |
| `za-lymphoid:za_intercostal_nodes_l` | Intercostal nodes.l | `za.intercostal_nodes` |
| `za-lymphoid:za_intercostal_nodes_r` | Intercostal nodes.r | `za.intercostal_nodes` |
| `za-lymphoid:za_intermediate_common_iliac_nodes` | Intermediate common iliac nodes | `za.intermediate_common_iliac_nodes` |
| `za-lymphoid:za_intermediate_external_iliac_nodes_l` | Intermediate external iliac nodes.l | `za.intermediate_external_iliac_nodes` |
| `za-lymphoid:za_intermediate_external_iliac_nodes_r` | Intermediate external iliac nodes.r | `za.intermediate_external_iliac_nodes` |
| `za-lymphoid:za_intermediate_lumbar_nodes` | Intermediate lumbar nodes | `za.intermediate_lumbar_nodes` |
| `za-lymphoid:za_interpectoral_nodes_l` | Interpectoral nodes.l | `za.interpectoral_nodes` |
| `za-lymphoid:za_interpectoral_nodes_r` | Interpectoral nodes.r | `za.interpectoral_nodes` |
| `za-lymphoid:za_intraglandular_parotid_nodes_l` | Intraglandular parotid nodes.l | `za.intraglandular_parotid_nodes` |
| `za-lymphoid:za_intraglandular_parotid_nodes_r` | Intraglandular parotid nodes.r | `za.intraglandular_parotid_nodes` |
| `za-lymphoid:za_intrapulmonary_nodes` | Intrapulmonary nodes | `za.intrapulmonary_nodes` |
| `za-lymphoid:za_juxta_intestinal_mesenteric_nodes` | Juxta-intestinal mesenteric nodes | `za.juxta_intestinal_mesenteric_nodes` |
| `za-lymphoid:za_juxta_oesophageal_nodes` | Juxta-oesophageal nodes | `za.juxta_oesophageal_nodes` |
| `za-lymphoid:za_lateral_aortic_nodes` | Lateral aortic nodes | `za.lateral_aortic_nodes` |
| `za-lymphoid:za_lateral_axillary_nodes_l` | Lateral axillary nodes.l | `za.lateral_axillary_nodes` |
| `za-lymphoid:za_lateral_axillary_nodes_r` | Lateral axillary nodes.r | `za.lateral_axillary_nodes` |
| `za-lymphoid:za_lateral_caval_nodes` | Lateral caval nodes | `za.lateral_caval_nodes` |
| `za-lymphoid:za_lateral_common_iliac_nodes` | Lateral common iliac nodes | `za.lateral_common_iliac_nodes` |
| `za-lymphoid:za_lateral_pericardial_nodes` | Lateral pericardial nodes | `za.lateral_pericardial_nodes` |
| `za-lymphoid:za_lateral_sacral_nodes_l` | Lateral sacral nodes.l | `za.lateral_sacral_nodes` |
| `za-lymphoid:za_lateral_sacral_nodes_r` | Lateral sacral nodes.r | `za.lateral_sacral_nodes` |
| `za-lymphoid:za_lateral_superior_jugular_node_l` | Lateral superior jugular node.l | `za.lateral_superior_jugular_node` |
| `za-lymphoid:za_lateral_superior_jugular_node_r` | Lateral superior jugular node.r | `za.lateral_superior_jugular_node` |
| `za-lymphoid:za_lateral_vesical_nodes_l` | Lateral vesical nodes.l | `za.lateral_vesical_nodes` |
| `za-lymphoid:za_lateral_vesical_nodes_r` | Lateral vesical nodes.r | `za.lateral_vesical_nodes` |
| `za-lymphoid:za_left_colic_nodes` | Left colic nodes | `za.left_colic_nodes` |
| `za-lymphoid:za_mastoid_nodes_l` | Mastoid nodes.l | `za.mastoid_nodes` |
| `za-lymphoid:za_mastoid_nodes_r` | Mastoid nodes.r | `za.mastoid_nodes` |
| `za-lymphoid:za_medial_common_iliac_nodes` | Medial common iliac nodes | `za.medial_common_iliac_nodes` |
| `za-lymphoid:za_medial_external_iliac_nodes_l` | Medial external iliac nodes.l | `za.medial_external_iliac_nodes` |
| `za-lymphoid:za_medial_external_iliac_nodes_r` | Medial external iliac nodes.r | `za.medial_external_iliac_nodes` |
| `za-lymphoid:za_middle_colic_nodes` | Middle colic nodes | `za.middle_colic_nodes` |
| `za-lymphoid:za_node_of_arch_of_azygos_vein` | Node of arch of azygos vein | `za.node_of_arch_of_azygos_vein` |
| `za-lymphoid:za_obturator_nodes_l` | Obturator nodes.l | `za.obturator_nodes` |
| `za-lymphoid:za_obturator_nodes_r` | Obturator nodes.r | `za.obturator_nodes` |
| `za-lymphoid:za_occipital_nodes_l` | Occipital nodes.l | `za.occipital_nodes` |
| `za-lymphoid:za_occipital_nodes_r` | Occipital nodes.r | `za.occipital_nodes` |
| `za-lymphoid:za_paracolic_superior_mesenteric_nodes` | Paracolic superior mesenteric nodes | `za.paracolic_superior_mesenteric_nodes` |
| `za-lymphoid:za_pararectal_nodes` | Pararectal nodes | `za.pararectal_nodes` |
| `za-lymphoid:za_parasternal_nodes_l` | Parasternal nodes.l | `za.parasternal_nodes` |
| `za-lymphoid:za_parasternal_nodes_r` | Parasternal nodes.r | `za.parasternal_nodes` |
| `za-lymphoid:za_paratracheal_cervical_nodes` | Paratracheal cervical nodes | `za.paratracheal_cervical_nodes` |
| `za-lymphoid:za_paratracheal_thoracic_nodes` | Paratracheal thoracic nodes | `za.paratracheal_thoracic_nodes` |
| `za-lymphoid:za_posterior_axillary_nodes_l` | Posterior axillary nodes.l | `za.posterior_axillary_nodes` |
| `za-lymphoid:za_posterior_axillary_nodes_r` | Posterior axillary nodes.r | `za.posterior_axillary_nodes` |
| `za-lymphoid:za_postvesical_nodes` | Postvesical nodes | `za.postvesical_nodes` |
| `za-lymphoid:za_pre_aortic_nodes` | Pre-aortic nodes | `za.pre_aortic_nodes` |
| `za-lymphoid:za_pre_auricular_nodes_l` | Pre-auricular nodes.l | `za.pre_auricular_nodes` |
| `za-lymphoid:za_pre_auricular_nodes_r` | Pre-auricular nodes.r | `za.pre_auricular_nodes` |
| `za-lymphoid:za_precaecal_nodes` | Precaecal nodes | `za.precaecal_nodes` |
| `za-lymphoid:za_precaval_nodes` | Precaval nodes | `za.precaval_nodes` |
| `za-lymphoid:za_prepericardial_nodes` | Prepericardial nodes | `za.prepericardial_nodes` |
| `za-lymphoid:za_pretracheal_nodes_l` | Pretracheal nodes.l | `za.pretracheal_nodes` |
| `za-lymphoid:za_pretracheal_nodes_r` | Pretracheal nodes.r | `za.pretracheal_nodes` |
| `za-lymphoid:za_prevertebral_nodes` | Prevertebral nodes | `za.prevertebral_nodes` |
| `za-lymphoid:za_prevesical_nodes` | Prevesical nodes | `za.prevesical_nodes` |
| `za-lymphoid:za_retro_aortic_nodes` | Retro-aortic nodes | `za.retro_aortic_nodes` |
| `za-lymphoid:za_retrocaecal_nodes` | Retrocaecal nodes | `za.retrocaecal_nodes` |
| `za-lymphoid:za_retrocaval_nodes` | Retrocaval nodes | `za.retrocaval_nodes` |
| `za-lymphoid:za_retropharyngeal_nodes_l` | Retropharyngeal nodes.l | `za.retropharyngeal_nodes` |
| `za-lymphoid:za_retropharyngeal_nodes_r` | Retropharyngeal nodes.r | `za.retropharyngeal_nodes` |
| `za-lymphoid:za_right_colic_nodes` | Right colic nodes | `za.right_colic_nodes` |
| `za-lymphoid:za_right_gastric_nodes` | Right gastric nodes | `za.right_gastric_nodes` |
| `za-lymphoid:za_right_gastro_omental_nodes` | Right gastro-omental nodes | `za.right_gastro_omental_nodes` |
| `za-lymphoid:za_sigmoid_nodes` | Sigmoid nodes | `za.sigmoid_nodes` |
| `za-lymphoid:za_splenic_nodes` | Splenic nodes | `za.splenic_nodes` |
| `za-lymphoid:za_subaortic_nodes` | Subaortic nodes | `za.subaortic_nodes` |
| `za-lymphoid:za_submandibular_nodes_l` | Submandibular nodes.l | `za.submandibular_nodes` |
| `za-lymphoid:za_submandibular_nodes_r` | Submandibular nodes.r | `za.submandibular_nodes` |
| `za-lymphoid:za_submental_nodes_l` | Submental nodes.l | `za.submental_nodes` |
| `za-lymphoid:za_submental_nodes_r` | Submental nodes.r | `za.submental_nodes` |
| `za-lymphoid:za_superficial_anterior_cervical_nodes` | Superficial anterior cervical nodes | `za.superficial_anterior_cervical_nodes` |
| `za-lymphoid:za_superficial_lateral_cervical_nodes_l` | Superficial lateral cervical nodes.l | `za.superficial_lateral_cervical_nodes` |
| `za-lymphoid:za_superficial_lateral_cervical_nodes_r` | Superficial lateral cervical nodes.r | `za.superficial_lateral_cervical_nodes` |
| `za-lymphoid:za_superficial_parotid_nodes_l` | Superficial parotid nodes.l | `za.superficial_parotid_nodes` |
| `za-lymphoid:za_superficial_parotid_nodes_r` | Superficial parotid nodes.r | `za.superficial_parotid_nodes` |
| `za-lymphoid:za_superficial_popliteal_nodes_l` | Superficial popliteal nodes.l | `za.superficial_popliteal_nodes` |
| `za-lymphoid:za_superficial_popliteal_nodes_r` | Superficial popliteal nodes.r | `za.superficial_popliteal_nodes` |
| `za-lymphoid:za_superior_diaphragmatic_nodes` | Superior diaphragmatic nodes | `za.superior_diaphragmatic_nodes` |
| `za-lymphoid:za_superior_gluteal_nodes_l` | Superior gluteal nodes.l | `za.superior_gluteal_nodes` |
| `za-lymphoid:za_superior_gluteal_nodes_r` | Superior gluteal nodes.r | `za.superior_gluteal_nodes` |
| `za-lymphoid:za_superior_pancreatic_nodes` | Superior pancreatic nodes | `za.superior_pancreatic_nodes` |
| `za-lymphoid:za_superior_pancreaticoduodenal_nodes` | Superior pancreaticoduodenal nodes | `za.superior_pancreaticoduodenal_nodes` |
| `za-lymphoid:za_superior_tracheobronchial_nodes` | Superior tracheobronchial nodes | `za.superior_tracheobronchial_nodes` |
| `za-lymphoid:za_superolateral_superficial_inguinal_nodes_l` | Superolateral superficial inguinal nodes.l | `za.superolateral_superficial_inguinal_nodes` |
| `za-lymphoid:za_superolateral_superficial_inguinal_nodes_r` | Superolateral superficial inguinal nodes.r | `za.superolateral_superficial_inguinal_nodes` |
| `za-lymphoid:za_superomedial_superficial_inguinal_nodes_l` | Superomedial superficial inguinal nodes.l | `za.superomedial_superficial_inguinal_nodes` |
| `za-lymphoid:za_superomedial_superficial_inguinal_nodes_r` | Superomedial superficial inguinal nodes.r | `za.superomedial_superficial_inguinal_nodes` |
| `za-lymphoid:za_supraclavicular_nodes_l` | Supraclavicular nodes.l | `za.supraclavicular_nodes` |
| `za-lymphoid:za_supraclavicular_nodes_r` | Supraclavicular nodes.r | `za.supraclavicular_nodes` |
| `za-lymphoid:za_supratrochlear_nodes_l` | Supratrochlear nodes.l | `za.supratrochlear_nodes` |
| `za-lymphoid:za_supratrochlear_nodes_r` | Supratrochlear nodes.r | `za.supratrochlear_nodes` |
| `za-lymphoid:za_thyroid_nodes_l` | Thyroid nodes.l | `za.thyroid_nodes` |
| `za-lymphoid:za_thyroid_nodes_r` | Thyroid nodes.r | `za.thyroid_nodes` |
| `za-sense-organs:za_ampulla_of_lacrimal_canaliculus_l` | Ampulla of lacrimal canaliculus.l | `za.ampulla_of_lacrimal_canaliculus` |
| `za-sense-organs:za_ampulla_of_lacrimal_canaliculus_r` | Ampulla of lacrimal canaliculus.r | `za.ampulla_of_lacrimal_canaliculus` |
| `za-sense-organs:za_suspensory_ligament_of_eyeball_l` | Suspensory ligament of eyeball.l | `za.suspensory_ligament_of_eyeball` |
| `za-sense-organs:za_suspensory_ligament_of_eyeball_r` | Suspensory ligament of eyeball.r | `za.suspensory_ligament_of_eyeball` |
| `za-viscera-extra:za_mucosa_of_nasal_cavity` | Mucosa of nasal cavity | `za.mucosa_of_nasal_cavity` |
| `za-meninges:za_spinal_dura` | Spinal dura | `za.spinal_dura` |
| `za-muscular-extra:za_iliopectineal_bursa_l` | (Iliopectineal bursa).l | `za.iliopectineal_bursa` |
| `za-muscular-extra:za_iliopectineal_bursa_r` | (Iliopectineal bursa).r | `za.iliopectineal_bursa` |
| `za-muscular-extra:za_antebrachial_fascia_l` | Antebrachial fascia.l | `za.antebrachial_fascia` |
| `za-muscular-extra:za_antebrachial_fascia_r` | Antebrachial fascia.r | `za.antebrachial_fascia` |
| `za-muscular-extra:za_anterior_layer_of_thoracolumbar_fascia_l` | Anterior layer of thoracolumbar fascia.l | `za.anterior_layer_of_thoracolumbar_fascia` |
| `za-muscular-extra:za_anterior_layer_of_thoracolumbar_fascia_r` | Anterior layer of thoracolumbar fascia.r | `za.anterior_layer_of_thoracolumbar_fascia` |
| `za-muscular-extra:za_brachial_fascia_l` | Brachial fascia.l | `za.brachial_fascia` |
| `za-muscular-extra:za_brachial_fascia_r` | Brachial fascia.r | `za.brachial_fascia` |
| `za-muscular-extra:za_bucinator_l` | Bucinator.l | `za.bucinator` |
| `za-muscular-extra:za_bucinator_r` | Bucinator.r | `za.bucinator` |
| `za-muscular-extra:za_bursa_of_piriformis_muscle_l` | Bursa of piriformis muscle.l | `za.bursa_of_piriformis_muscle` |
| `za-muscular-extra:za_bursa_of_piriformis_muscle_r` | Bursa of piriformis muscle.r | `za.bursa_of_piriformis_muscle` |
| `za-muscular-extra:za_clavicular_head_of_pectoralis_major_muscle_r` | Clavicular head of pectoralis major muscle.r | `za.clavicular_head_of_pectoralis_major_muscle` |
| `za-muscular-extra:za_common_tendon_sheath_of_fibularis_muscles_l` | Common tendon sheath of fibularis muscles.l | `za.common_tendon_sheath_of_fibularis_muscles` |
| `za-muscular-extra:za_common_tendon_sheath_of_fibularis_muscles_r` | Common tendon sheath of fibularis muscles.r | `za.common_tendon_sheath_of_fibularis_muscles` |
| `za-muscular-extra:za_corrugator_supercilii_l` | Corrugator supercilii.l | `za.corrugator_supercilii` |
| `za-muscular-extra:za_corrugator_supercilii_r` | Corrugator supercilii.r | `za.corrugator_supercilii` |
| `za-muscular-extra:za_cruciform_part_of_fibrous_sheath_of_digit_of_hand_l` | Cruciform part of fibrous sheath of digit of hand.l | `za.cruciform_part_of_fibrous_sheath_of_digit_of_hand` |
| `za-muscular-extra:za_cruciform_part_of_fibrous_sheath_of_digit_of_hand_r` | Cruciform part of fibrous sheath of digit of hand.r | `za.cruciform_part_of_fibrous_sheath_of_digit_of_hand` |
| `za-muscular-extra:za_crural_fascia_l` | Crural fascia.l | `za.crural_fascia` |
| `za-muscular-extra:za_crural_fascia_r` | Crural fascia.r | `za.crural_fascia` |
| `za-muscular-extra:za_deep_infrapatellar_bursa_l` | Deep infrapatellar bursa.l | `za.deep_infrapatellar_bursa` |
| `za-muscular-extra:za_deep_infrapatellar_bursa_r` | Deep infrapatellar bursa.r | `za.deep_infrapatellar_bursa` |
| `za-muscular-extra:za_deltoid_fascia_l` | Deltoid fascia.l | `za.deltoid_fascia` |
| `za-muscular-extra:za_deltoid_fascia_r` | Deltoid fascia.r | `za.deltoid_fascia` |
| `za-muscular-extra:za_depressor_anguli_oris_l` | Depressor anguli oris.l | `za.depressor_anguli_oris` |
| `za-muscular-extra:za_depressor_anguli_oris_r` | Depressor anguli oris.r | `za.depressor_anguli_oris` |
| `za-muscular-extra:za_dorsal_fascia_of_hand_l` | Dorsal fascia of hand.l | `za.dorsal_fascia_of_hand` |
| `za-muscular-extra:za_dorsal_fascia_of_hand_r` | Dorsal fascia of hand.r | `za.dorsal_fascia_of_hand` |
| `za-muscular-extra:za_dorsal_interossei_muscles_of_foot_l` | Dorsal interossei muscles of foot.l | `za.dorsal_interossei_muscles_of_foot` |
| `za-muscular-extra:za_dorsal_interossei_muscles_of_foot_r` | Dorsal interossei muscles of foot.r | `za.dorsal_interossei_muscles_of_foot` |
| `za-muscular-extra:za_dorsal_interossei_muscles_of_hand_l` | Dorsal interossei muscles of hand.l | `za.dorsal_interossei_muscles_of_hand` |
| `za-muscular-extra:za_dorsal_interossei_muscles_of_hand_r` | Dorsal interossei muscles of hand.r | `za.dorsal_interossei_muscles_of_hand` |
| `za-muscular-extra:za_extensor_retinaculum_of_wrist_l` | Extensor retinaculum of wrist.l | `za.extensor_retinaculum_of_wrist` |
| `za-muscular-extra:za_extensor_retinaculum_of_wrist_r` | Extensor retinaculum of wrist.r | `za.extensor_retinaculum_of_wrist` |
| `za-muscular-extra:za_flexor_digiti_minimi_of_foot_l` | Flexor digiti minimi of foot.l | `za.flexor_digiti_minimi_of_foot` |
| `za-muscular-extra:za_flexor_digiti_minimi_of_foot_r` | Flexor digiti minimi of foot.r | `za.flexor_digiti_minimi_of_foot` |
| `za-muscular-extra:za_flexor_retinaculum_of_ankle_l` | Flexor retinaculum of ankle.l | `za.flexor_retinaculum_of_ankle` |
| `za-muscular-extra:za_flexor_retinaculum_of_ankle_r` | Flexor retinaculum of ankle.r | `za.flexor_retinaculum_of_ankle` |
| `za-muscular-extra:za_frontalis_muscle_l` | Frontalis muscle.l | `za.frontalis_muscle` |
| `za-muscular-extra:za_frontalis_muscle_r` | Frontalis muscle.r | `za.frontalis_muscle` |
| `za-muscular-extra:za_humeral_head_of_extensor_carpi_ulnaris_l` | Humeral head of extensor carpi ulnaris.l | `za.humeral_head_of_extensor_carpi_ulnaris` |
| `za-muscular-extra:za_humeral_head_of_extensor_carpi_ulnaris_r` | Humeral head of extensor carpi ulnaris.r | `za.humeral_head_of_extensor_carpi_ulnaris` |
| `za-muscular-extra:za_iliopsoas_fascia_l` | Iliopsoas fascia.l | `za.iliopsoas_fascia` |
| `za-muscular-extra:za_iliopsoas_fascia_r` | Iliopsoas fascia.r | `za.iliopsoas_fascia` |
| `za-muscular-extra:za_inferior_extensor_retinaculum_of_ankle_l` | Inferior extensor retinaculum of ankle.l | `za.inferior_extensor_retinaculum_of_ankle` |
| `za-muscular-extra:za_inferior_extensor_retinaculum_of_ankle_r` | Inferior extensor retinaculum of ankle.r | `za.inferior_extensor_retinaculum_of_ankle` |
| `za-muscular-extra:za_inferior_fibular_retinaculum_l` | Inferior fibular retinaculum.l | `za.inferior_fibular_retinaculum` |
| `za-muscular-extra:za_inferior_fibular_retinaculum_r` | Inferior fibular retinaculum.r | `za.inferior_fibular_retinaculum` |
| `za-muscular-extra:za_inferior_head_of_lateral_pterygoid_muscle_l` | Inferior head of lateral pterygoid muscle.l | `za.inferior_head_of_lateral_pterygoid_muscle` |
| `za-muscular-extra:za_inferior_head_of_lateral_pterygoid_muscle_r` | Inferior head of lateral pterygoid muscle.r | `za.inferior_head_of_lateral_pterygoid_muscle` |
| `za-muscular-extra:za_inferior_subtendinous_bursa_of_biceps_femoris_muscle_l` | Inferior subtendinous bursa of biceps femoris muscle.l | `za.inferior_subtendinous_bursa_of_biceps_femoris_muscle` |
| `za-muscular-extra:za_inferior_subtendinous_bursa_of_biceps_femoris_muscle_r` | Inferior subtendinous bursa of biceps femoris muscle.r | `za.inferior_subtendinous_bursa_of_biceps_femoris_muscle` |
| `za-muscular-extra:za_intermuscular_gluteal_bursae_l` | Intermuscular gluteal bursae.l | `za.intermuscular_gluteal_bursae` |
| `za-muscular-extra:za_intermuscular_gluteal_bursae_r` | Intermuscular gluteal bursae.r | `za.intermuscular_gluteal_bursae` |
| `za-muscular-extra:za_internal_abdominal_oblique_muscle_l` | Internal abdominal oblique muscle.l | `za.internal_abdominal_oblique_muscle` |
| `za-muscular-extra:za_internal_abdominal_oblique_muscle_r` | Internal abdominal oblique muscle.r | `za.internal_abdominal_oblique_muscle` |
| `za-muscular-extra:za_investing_abdominal_fascia_l` | Investing abdominal fascia.l | `za.investing_abdominal_fascia` |
| `za-muscular-extra:za_investing_abdominal_fascia_r` | Investing abdominal fascia.r | `za.investing_abdominal_fascia` |
| `za-muscular-extra:za_lateral_intermuscular_septum_of_arm_l` | Lateral intermuscular septum of arm.l | `za.lateral_intermuscular_septum_of_arm` |
| `za-muscular-extra:za_lateral_intermuscular_septum_of_arm_r` | Lateral intermuscular septum of arm.r | `za.lateral_intermuscular_septum_of_arm` |
| `za-muscular-extra:za_masseteric_fascia_l` | Masseteric fascia.l | `za.masseteric_fascia` |
| `za-muscular-extra:za_masseteric_fascia_r` | Masseteric fascia.r | `za.masseteric_fascia` |
| `za-muscular-extra:za_medial_femoral_intermuscular_septum_l` | Medial femoral intermuscular septum.l | `za.medial_femoral_intermuscular_septum` |
| `za-muscular-extra:za_medial_femoral_intermuscular_septum_r` | Medial femoral intermuscular septum.r | `za.medial_femoral_intermuscular_septum` |
| `za-muscular-extra:za_medial_intermuscular_septum_of_arm_l` | Medial intermuscular septum of arm.l | `za.medial_intermuscular_septum_of_arm` |
| `za-muscular-extra:za_medial_intermuscular_septum_of_arm_r` | Medial intermuscular septum of arm.r | `za.medial_intermuscular_septum_of_arm` |
| `za-muscular-extra:za_medial_subtendinous_bursa_of_gastrocnemius_muscle_r` | Medial subtendinous bursa of gastrocnemius muscle.r | `za.medial_subtendinous_bursa_of_gastrocnemius_muscle` |
| `za-muscular-extra:za_middle_layer_of_thoracolumbar_fascia_l` | Middle layer of thoracolumbar fascia.l | `za.middle_layer_of_thoracolumbar_fascia` |
| `za-muscular-extra:za_middle_layer_of_thoracolumbar_fascia_r` | Middle layer of thoracolumbar fascia.r | `za.middle_layer_of_thoracolumbar_fascia` |
| `za-muscular-extra:za_obliquus_inferior_capitis_muscle_l` | Obliquus inferior capitis muscle.l | `za.obliquus_inferior_capitis_muscle` |
| `za-muscular-extra:za_obliquus_superior_capitis_muscle_l` | Obliquus superior capitis muscle.l | `za.obliquus_superior_capitis_muscle` |
| `za-muscular-extra:za_obliquus_superior_capitis_muscle_r` | Obliquus superior capitis muscle.r | `za.obliquus_superior_capitis_muscle` |
| `za-muscular-extra:za_occipitalis_muscle_l` | Occipitalis muscle.l | `za.occipitalis_muscle` |
| `za-muscular-extra:za_occipitalis_muscle_r` | Occipitalis muscle.r | `za.occipitalis_muscle` |
| `za-muscular-extra:za_orbital_part_of_orbicularis_oculi_l` | Orbital part of orbicularis oculi.l | `za.orbital_part_of_orbicularis_oculi` |
| `za-muscular-extra:za_orbital_part_of_orbicularis_oculi_r` | Orbital part of orbicularis oculi.r | `za.orbital_part_of_orbicularis_oculi` |
| `za-muscular-extra:za_palmar_aponeurosis_l` | Palmar aponeurosis.l | `za.palmar_aponeurosis` |
| `za-muscular-extra:za_palmar_aponeurosis_r` | Palmar aponeurosis.r | `za.palmar_aponeurosis` |
| `za-muscular-extra:za_palpebral_part_of_orbicularis_oculi_l` | Palpebral part of orbicularis oculi.l | `za.palpebral_part_of_orbicularis_oculi` |
| `za-muscular-extra:za_palpebral_part_of_orbicularis_oculi_r` | Palpebral part of orbicularis oculi.r | `za.palpebral_part_of_orbicularis_oculi` |
| `za-muscular-extra:za_pectoral_fascia_l` | Pectoral fascia.l | `za.pectoral_fascia` |
| `za-muscular-extra:za_pectoral_fascia_r` | Pectoral fascia.r | `za.pectoral_fascia` |
| `za-muscular-extra:za_piriformis_fascia_l` | Piriformis fascia.l | `za.piriformis_fascia` |
| `za-muscular-extra:za_piriformis_fascia_r` | Piriformis fascia.r | `za.piriformis_fascia` |
| `za-muscular-extra:za_plantar_interossei_muscles_l` | Plantar interossei muscles.l | `za.plantar_interossei_muscles` |
| `za-muscular-extra:za_plantar_interossei_muscles_r` | Plantar interossei muscles.r | `za.plantar_interossei_muscles` |
| `za-muscular-extra:za_plantar_tendon_sheath_of_fibularis_longus_muscle_l` | Plantar tendon sheath of fibularis longus muscle.l | `za.plantar_tendon_sheath_of_fibularis_longus_muscle` |
| `za-muscular-extra:za_plantar_tendon_sheath_of_fibularis_longus_muscle_r` | Plantar tendon sheath of fibularis longus muscle.r | `za.plantar_tendon_sheath_of_fibularis_longus_muscle` |
| `za-muscular-extra:za_popliteal_fascia_l` | Popliteal fascia.l | `za.popliteal_fascia` |

## 원본에 있지만 기본으로 숨긴 것

- 복합 대체 표면: 부분 element들과 표면이 80% 이상 겹친다. 대체 표면 레이어에 둔다(삭제하지 않음).
  - 이자 전체, 복강동맥, 위창자간막동맥, 좌·우 문맥, 콩팥동맥, 이자관 가지 등
- 다른 장기를 덮는 막: 가슴막, 큰·작은그물막, 창자간막, 척수경막. 목록에서 켤 수 있다.
