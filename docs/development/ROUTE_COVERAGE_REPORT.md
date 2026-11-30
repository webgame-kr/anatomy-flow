# 경로 확보 현황 (STEP 05-D)

생성: `tools/anatomy/make_connectivity_reports.py` (2026-11-30)

- **세 가지 수를 구분한다:** 등록된 관계 수 ≠ 실제 3D 경로 수 ≠ 기하 검사 완료 수. 의학적 검토 완료는 0이다.
- 노드 1,911 (Registry에 없는 논리 노드 23) · 관계 2,244 (교재·강의 239, Uberon 2,005)
- 실제 3D 경로 24개(기하 검사 19, 내강 검증 0) · 3D 경로가 붙은 관계 36
- Port 756 (기존 경로 Checkpoint에 연결된 Port 60) · Junction 109 · Gate 11 · 교환 인터페이스 13 · 미세 장면 연결 77

## 1. 연결망별

| 연결망 | 관계 | 교재 대조 | 강의 대조 | DB 출처(Uberon) | 근거 부족 | 3D 경로(기하) | 3D 경로(근사) | 모델만 | 미세 장면(개념) | 논리만 | 이동 경로 아님 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CARDIOVASCULAR | 724 | 30 | 34 | 660 | 0 | 33 | 3 | 53 | 18 | 272 | 345 |
| DIGESTIVE | 44 | 35 | 0 | 9 | 0 | 0 | 0 | 6 | 16 | 22 | 0 |
| ENDOCRINE | 28 | 19 | 8 | 0 | 1 | 0 | 0 | 0 | 26 | 2 | 0 |
| EXCHANGE | 13 | 3 | 8 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| IMMUNE | 3 | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 2 | 1 | 0 |
| LYMPHATIC | 7 | 3 | 0 | 0 | 4 | 0 | 0 | 0 | 4 | 3 | 0 |
| MUSCULOSKELETAL | 422 | 0 | 2 | 420 | 0 | 0 | 0 | 0 | 0 | 2 | 420 |
| NEURAL | 292 | 3 | 39 | 250 | 0 | 0 | 0 | 3 | 11 | 25 | 253 |
| REPRODUCTIVE | 15 | 15 | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 11 | 0 |
| RESPIRATORY | 13 | 0 | 11 | 1 | 1 | 0 | 0 | 0 | 8 | 5 | 0 |
| STRUCTURAL | 662 | 0 | 0 | 662 | 0 | 0 | 0 | 0 | 0 | 0 | 662 |
| URINARY | 21 | 0 | 18 | 3 | 0 | 0 | 0 | 0 | 7 | 14 | 0 |

## 2. 실제 3D 경로

| path | 이름 | 장면 | 상태 | 05-D 새 경로 | 연결된 관계 |
|---|---|---|---|---|---|
| `cv.svc_to_ra` | 상대정맥 → 우심방 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 1 |
| `cv.ivc_to_ra` | 하대정맥 → 우심방 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 1 |
| `cv.ra_to_rv` | 우심방 → 삼첨판 → 우심실 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 2 |
| `cv.rv_to_pt` | 우심실 → 폐동맥판 → 폐동맥줄기 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 2 |
| `cv.pt_to_lung` | 폐동맥줄기 → 오른폐동맥 → 폐 안쪽 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 1 |
| `cv.pv_to_la` | 폐정맥(오른위폐정맥) → 좌심방 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 1 |
| `cv.la_to_lv` | 좌심방 → 승모판 → 좌심실 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 2 |
| `cv.lv_to_av` | 좌심실 → 대동맥판 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 1 |
| `cv.aorta` | 대동맥판 → 오름대동맥 → 대동맥활 → 내림대동맥 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 3 |
| `cv.pv_ri_to_la` | 폐정맥(오른아래폐정맥) → 좌심방 | anatomy_cardiovascular | APPROXIMATE | - | 0 |
| `cv.pv_ls_to_la` | 폐정맥(왼위폐정맥) → 좌심방 | anatomy_cardiovascular | APPROXIMATE | - | 0 |
| `cv.pv_li_to_la` | 폐정맥(왼아래폐정맥) → 좌심방 | anatomy_cardiovascular | APPROXIMATE | - | 0 |
| `cv.arch_to_r_carotid` | 대동맥활 → 팔머리동맥 → 오른온목동맥 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 2 |
| `cv.bca_to_r_arm` | 팔머리동맥 → 오른빗장밑동맥 → 겨드랑동맥 → 위팔동맥 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 3 |
| `cv.arch_to_l_carotid` | 대동맥활 → 왼온목동맥 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 1 |
| `cv.arch_to_l_subclavian` | 대동맥활 → 왼빗장밑동맥 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 1 |
| `cv.aorta_to_r_leg` | 배대동맥 끝 → 오른온엉덩동맥 → 바깥엉덩동맥 → 넙다리동맥 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 3 |
| `cv.r_arm_vein_to_svc` | 오른자쪽피부정맥 → 겨드랑정맥 → 빗장밑정맥 → 오른팔머리정맥 → 상대정맥 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 4 |
| `cv.r_ij_to_svc` | 오른속목정맥 → 오른팔머리정맥 → 상대정맥 | anatomy_cardiovascular | APPROXIMATE | - | 1 |
| `cv.l_bcv_to_svc` | 왼팔머리정맥 → 상대정맥 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 1 |
| `cv.r_leg_vein_to_ivc` | 오른넙다리정맥 → 바깥엉덩정맥 → 온엉덩정맥 → 하대정맥 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 3 |
| `cv.l_iliac_vein_to_ivc` | 왼온엉덩정맥 → 하대정맥 | anatomy_cardiovascular | GEOMETRY_CHECKED | - | 1 |
| `cx.aorta_to_right_renal_artery` | 배대동맥 → 오른콩팥동맥 | atlas | APPROXIMATE | 예 | 2 |
| `cx.aorta_to_left_renal_artery` | 배대동맥 → 왼콩팥동맥 | atlas | GEOMETRY_CHECKED | 예 | 0 |

## 3. 교재·강의 연결망별

| 연결망 | 관계 수 | 근거 |
|---|---|---|
| `cv.pulmonary_circulation` | 6 | R.AT p485, R.HA6 p5 |
| `cv.systemic_heart` | 7 | R.AT p485, p610–615, R.HA6 p3, p5, p16 |
| `cv.venous_return` | 5 | R.HA6 p5, R.AT p611 |
| `cv.microcirculation` | 2 | R.HA6 p23, p26 |
| `cv.renal_circulation` | 11 | R.U p52, p6 |
| `cv.hepatic_portal` | 10 | R.A16 그림 16-17, 16-15, 16-14 |
| `cv.arterial_branches` | 13 | R.HA6 그림 9-1·9-2(04-A 대조) |
| `cv.venous_tributaries` | 10 | R.HA6 그림 9-1·9-2(04-A 대조) |
| `resp.airway` | 12 | R.HA5 p5–6 |
| `dig.tract` | 17 | R.A16 그림 16-1, 16-7, 16-8, 16-10, 16-17 |
| `dig.biliary_pancreatic` | 12 | R.A16 그림 16-13, 16-15, 16-16 |
| `dig.absorption` | 6 | R.A16 그림 16-18, 16-11c |
| `uri.urine_flow` | 18 | R.U p2, p21, p26, p65, R.FU p4, p6 |
| `lym.lymph_flow` | 7 | R.A16 그림 16-11b·c, 16-18 |
| `neu.synapse` | 3 | R.N2 p24–25 |
| `neu.stretch_reflex` | 5 | R.N3 p18, p21 |
| `neu.withdrawal_reflex` | 5 | R.N3 p18, p24 |
| `neu.pupillary_light_reflex` | 7 | R.N1 p49 |
| `neu.micturition_reflex` | 8 | R.FU p4, p6, R.N3 p42 |
| `neu.vestibular` | 5 | R.N4 p26–29 |
| `neu.visual_transduction` | 4 | R.N4 p46–49 |
| `neu.enteric` | 3 | R.N3 p44, R.A16 그림 16-2, 16-9 |
| `endo.hp_gonadal` | 10 | R.A19 그림 19-7, 19-14, 표 19-1 |
| `endo.hp_thyroid_adrenal` | 7 | R.E p12, p14–15 |
| `endo.pancreas_gi` | 6 | R.ET p4 [80:51], R.A16 그림 16-12, 표 16-1 |
| `endo.raas` | 5 | R.U p30, p33, p37, R.A16 표 16-2 |
| `rep.male_ducts` | 10 | R.A19 그림 19-1, 19-2a, 19-5 |
| `rep.female_tract` | 5 | R.A19 그림 19-8b, 19-10, 19-11 |
| `imm.cell_development` | 3 | R.M p22, p14 |
| `msk.stretch_example` | 2 | R.N3 p21 |
| `nmj.signal` | 2 | R.N2 p24–25 |

## 4. Uberon에서 가져온 관계

| 관계 | 수 |
|---|---|
| ATTACHES_TO | 156 |
| BLOOD_FLOW_TO | 13 |
| BRANCHES_INTO | 246 |
| CONNECTED_TO | 287 |
| CONTINUOUS_WITH | 126 |
| DIGESTIVE_FLOW_TO | 9 |
| DRAINS | 143 |
| INNERVATES | 233 |
| INSERTION_ATTACHMENT | 213 |
| MERGES_INTO | 150 |
| ORIGIN_ATTACHMENT | 207 |
| SUPPLIES | 219 |
| URINE_FLOW_TO | 3 |

- Uberon 관계는 공식 DB 출처(SOURCE_FOUND)다. 교재·강의 대조가 아니다. 조건부 공리(GCI)는 읽지 않았다.
- 교재 연결망이 같은 구간을 더 자세히 정의한 Uberon 흐름 관계 0개는 탐색에서 뺐다(SUPERSEDED, 카탈로그에는 남김).

## 5. 시범 기전 경로 탐색 결과(요약)

| 시험 | 기전 | 판정 | 3D 경로 수(합) | 3D 없는 구간 | 장면 전환 |
|---|---|---|---|---|---|
| A | 혈액순환(심장 → 신장 포함) | PARTIALLY_READY | 7 | 11 | 5 |
| B | 폐환기와 기체 교환 | PARTIALLY_READY | 1 | 10 | 5 |
| C | 포도당 소화·흡수 | PARTIALLY_READY | 0 | 12 | 8 |
| D | 인슐린 작용 | MISSING_RULE | 0 | 1 | 1 |
| E | 소변 생성 | PARTIALLY_READY | 0 | 17 | 6 |
| F | RAAS | INSUFFICIENT_EVIDENCE | 0 | 5 | 0 |
| G | 배뇨 반사 | PARTIALLY_READY | 0 | 6 | 1 |
| H | 림프순환 | INSUFFICIENT_EVIDENCE | 0 | 7 | 4 |
| I | 근수축 | MISSING_RULE | 0 | 3 | 2 |
| J | 상처 치유 | MISSING_RULE | 0 | 0 | 0 |
| K | 죽상경화 | PARTIALLY_READY | 0 | 0 | 0 |
| L | 감각 전달(시각·평형) | PARTIALLY_READY | 0 | 7 | 5 |
| M | 혈액뇌장벽 | PARTIALLY_READY | 0 | 1 | 0 |
| N | 세포내이입 | MISSING_ASSET | 0 | 0 | 0 |
| O | 성장판 골화 | BLOCKED | 0 | 0 | 0 |
| P | 뇌하수체 호르몬 조절 | PARTIALLY_READY | 0 | 6 | 6 |
| Q | 생식세포 이동·태반 교환 | INSUFFICIENT_EVIDENCE | 0 | 12 | 3 |
