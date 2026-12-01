# 경로·연결망 검증 보고서 (STEP 05-D)

생성: `tools/anatomy/connectivity_validator.py` (2026-12-01)

- 노드 1,911 · 관계 2,244 · **오류 0** · 검토 34
- 혈액순환 순환(좌심실 → … → 좌심실): 있음 — 생리적 순환이므로 오류로 처리하지 않음
- 실제 내강 검증 경로(LUMEN_VALIDATION_CHECKED): 0. 기존 경로의 GEOMETRY_CHECKED는 메시 안쪽 표본 검사이며 내강 데이터 검증이 아니다.

## 1. 오류 종류

| 코드 | 수 |
|---|---|

## 2. 검토 목록 종류

| 코드 | 수 |
|---|---|
| NODE_NOT_IN_REGISTRY | 23 |
| SOURCE_MISSING | 11 |

## 3. 3D 경로(기존 22개)

| path | 이름 | 상태 | 연결된 관계 수 | 다음 경로 |
|---|---|---|---|---|
| `cv.svc_to_ra` | 상대정맥 → 우심방 | GEOMETRY_CHECKED | 1 | cv.ra_to_rv (Anchor 일치) |
| `cv.ivc_to_ra` | 하대정맥 → 우심방 | GEOMETRY_CHECKED | 1 | cv.ra_to_rv (Anchor 일치) |
| `cv.ra_to_rv` | 우심방 → 삼첨판 → 우심실 | GEOMETRY_CHECKED | 2 | cv.rv_to_pt (Anchor 일치) |
| `cv.rv_to_pt` | 우심실 → 폐동맥판 → 폐동맥줄기 | GEOMETRY_CHECKED | 2 | cv.pt_to_lung (Anchor 일치) |
| `cv.pt_to_lung` | 폐동맥줄기 → 오른폐동맥 → 폐 안쪽 | GEOMETRY_CHECKED | 1 | - |
| `cv.pv_to_la` | 폐정맥(오른위폐정맥) → 좌심방 | GEOMETRY_CHECKED | 1 | cv.la_to_lv (Anchor 일치) |
| `cv.la_to_lv` | 좌심방 → 승모판 → 좌심실 | GEOMETRY_CHECKED | 2 | cv.lv_to_av (Anchor 일치) |
| `cv.lv_to_av` | 좌심실 → 대동맥판 | GEOMETRY_CHECKED | 1 | cv.aorta (Anchor 일치) |
| `cv.aorta` | 대동맥판 → 오름대동맥 → 대동맥활 → 내림대동맥 | GEOMETRY_CHECKED | 3 | - |
| `cv.pv_ri_to_la` | 폐정맥(오른아래폐정맥) → 좌심방 | APPROXIMATE | 0 | cv.la_to_lv (links만) |
| `cv.pv_ls_to_la` | 폐정맥(왼위폐정맥) → 좌심방 | APPROXIMATE | 0 | cv.la_to_lv (links만) |
| `cv.pv_li_to_la` | 폐정맥(왼아래폐정맥) → 좌심방 | APPROXIMATE | 0 | cv.la_to_lv (links만) |
| `cv.arch_to_r_carotid` | 대동맥활 → 팔머리동맥 → 오른온목동맥 | GEOMETRY_CHECKED | 2 | - |
| `cv.bca_to_r_arm` | 팔머리동맥 → 오른빗장밑동맥 → 겨드랑동맥 → 위팔동맥 | GEOMETRY_CHECKED | 3 | - |
| `cv.arch_to_l_carotid` | 대동맥활 → 왼온목동맥 | GEOMETRY_CHECKED | 1 | - |
| `cv.arch_to_l_subclavian` | 대동맥활 → 왼빗장밑동맥 | GEOMETRY_CHECKED | 1 | - |
| `cv.aorta_to_r_leg` | 배대동맥 끝 → 오른온엉덩동맥 → 바깥엉덩동맥 → 넙다리동맥 | GEOMETRY_CHECKED | 3 | - |
| `cv.r_arm_vein_to_svc` | 오른자쪽피부정맥 → 겨드랑정맥 → 빗장밑정맥 → 오른팔머리정맥 → 상대정맥 | GEOMETRY_CHECKED | 4 | cv.svc_to_ra (Anchor 일치) |
| `cv.r_ij_to_svc` | 오른속목정맥 → 오른팔머리정맥 → 상대정맥 | APPROXIMATE | 1 | cv.svc_to_ra (Anchor 일치) |
| `cv.l_bcv_to_svc` | 왼팔머리정맥 → 상대정맥 | GEOMETRY_CHECKED | 1 | cv.svc_to_ra (Anchor 일치) |
| `cv.r_leg_vein_to_ivc` | 오른넙다리정맥 → 바깥엉덩정맥 → 온엉덩정맥 → 하대정맥 | GEOMETRY_CHECKED | 3 | cv.ivc_to_ra (Anchor 일치) |
| `cv.l_iliac_vein_to_ivc` | 왼온엉덩정맥 → 하대정맥 | GEOMETRY_CHECKED | 1 | cv.ivc_to_ra (Anchor 일치) |
| `cx.aorta_to_right_renal_artery` | 배대동맥 → 오른콩팥동맥 | APPROXIMATE | 2 | - |
| `cx.aorta_to_left_renal_artery` | 배대동맥 → 왼콩팥동맥 | GEOMETRY_CHECKED | 0 | - |

## 4. 오류 목록


## 5. 검토 목록(앞 60개)

- SOURCE_MISSING `e.00203`: 혈액 → 부신겉질: 근거 자료 미확인(ACE 위치·안지오텐신 변환 단계는 이번 자료에서 미확인 — 04-C RAAS 콘텐츠의 기존 근거)
- SOURCE_MISSING `e.02234`: 조직액 → 림프모세관: 근거 자료 미확인(교환 인터페이스 if.tissue_fluid_lymph — 장벽 fu.lymph_capillary)
- SOURCE_MISSING `e.02244`: intervillous space → fetal capillary: 근거 자료 미확인(교환 인터페이스 if.placenta — 장벽 fu.placental_villus)
- SOURCE_MISSING `e.00132`: 림프관 → 들림프관: 근거 자료 미확인(들·날림프관·림프절 순서: 05-C 림프절 모델 사양(교과서 일반) — 강의 쪽 미확인)
- SOURCE_MISSING `e.00133`: 들림프관 → 림프절: 근거 자료 미확인(강의 쪽 미확인)
- SOURCE_MISSING `e.00134`: 림프절 → 날림프관: 근거 자료 미확인(강의 쪽 미확인)
- SOURCE_MISSING `e.00135`: 날림프관 → 가슴림프관: 근거 자료 미확인(강의 쪽 미확인)
- SOURCE_MISSING `e.00221`: 가슴샘 → 림프절: 근거 자료 미확인(성숙 T세포의 이동 경로는 자료에 없음 — 논리 연결)
- SOURCE_MISSING `e.00075`: 폐포관 → 폐포낭: 근거 자료 미확인(강의에 폐포낭 없음 — Uberon 관계로 보완)
- SOURCE_MISSING `if.tissue_fluid_lymph`: 교환 인터페이스 근거 자료 미확인
- SOURCE_MISSING `if.placenta`: 교환 인터페이스 근거 자료 미확인
- NODE_NOT_IN_REGISTRY `cx.arcuate_vein`: arcuate vein — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.hepatopancreatic_sphincter`: hepatopancreatic sphincter — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.lower_esophageal_sphincter`: lower esophageal sphincter — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.parotid_duct`: parotid duct — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.villus_capillary`: villus capillary — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.collecting_duct_principal_cell`: collecting duct principal cell — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.juxtaglomerular_cell`: juxtaglomerular cell — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.posterior_lobe_of_pituitary_gland`: posterior lobe of pituitary gland — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.axon_terminal`: axon terminal — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.brain_capillary_lumen`: brain capillary lumen — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.brain_interstitial_space`: brain interstitial space — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.extracellular_fluid`: extracellular fluid — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.fetal_capillary`: fetal capillary — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.contralateral_extensor_muscle`: contralateral extensor muscle — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.muscularis_externa`: muscularis externa — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.otolithic_membrane`: otolithic membrane — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.parasympathetic_efferent`: parasympathetic efferent — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.pelvic_splanchnic_afferent`: pelvic splanchnic afferent — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.sacral_micturition_center`: sacral micturition center — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.stretch_receptor_of_bladder`: stretch receptor of bladder — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.synaptic_vesicle`: synaptic vesicle — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.ampulla_of_ductus_deferens`: ampulla of ductus deferens — Registry 개념 추가 검토
- NODE_NOT_IN_REGISTRY `cx.isthmus_of_uterine_tube`: isthmus of uterine tube — Registry 개념 추가 검토
