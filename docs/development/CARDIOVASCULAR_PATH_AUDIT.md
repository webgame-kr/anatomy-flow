# 혈액순환 경로 감사 (STEP 07)

- 좌표계는 BodyParts3D 하나다. 새 점을 손으로 찍지 않았다. 이어 붙인 경로(cv.fl.*)는 STEP 04의 중심선 점만 쓴다.
- 기하 검사: 실제 play.html에서 `checkPathGeometryAsync`로 경로마다 121점을 검사했다(14개 경로 모두 메시 밖 0, 둘러싸임 1.0). 외부 표면 메시 기준이며 **내강 검증이 아니다**.
- 이음매: 대동맥 → 엉덩동맥 6.1 mm, 대동맥 → 팔머리동맥 7.1 mm, 팔머리 → 빗장밑 4.4 mm, 엉덩정맥 → 하대정맥 6.2 mm, 팔머리정맥 → 상대정맥 4.3 mm. 이어진 혈관 안쪽의 점 사이 거리이며 혈관 밖을 지나는 직선은 없다.
- 확인되지 않아 잇지 않은 곳: 넙다리동맥 끝 ↔ 넙다리정맥 시작(약 19 mm), 위팔동맥 끝 ↔ 자쪽피부정맥(약 39 mm) — 실제 모세혈관이 없어 개념 장면으로 건너간다. 허파 안 동맥 끝 ↔ 폐정맥 시작도 같다.
- 혈류 방향: 동맥은 심장에서 멀어지고 정맥은 심장으로 들어온다(경로 시작·끝 구조로 확인).
- 폐동맥은 오른쪽만, 폐정맥은 오른위폐정맥만 따라간다. 혈액은 기관지로 들어가지 않는다.

## 구간

| Edge | 노드 | 이동 | 상태 | 이동 앞 판막 |
|---|---|---|---|---|
| e.vr_svc | n.venous_return → n.svc | 개념(제자리, 이동 없음) | CONCEPT | - |
| e.vr_ivc | n.venous_return → n.ivc | 개념(제자리, 이동 없음) | CONCEPT | - |
| e.svc_ra | n.svc → n.ra | 3D 경로 cv.svc_to_ra | GEOMETRY_CHECKED | - |
| e.ivc_ra | n.ivc → n.ra | 3D 경로 cv.ivc_to_ra | GEOMETRY_CHECKED | - |
| e.ra_tv | n.ra → n.tricuspid | 3D 경로 cv.ra_to_rv | GEOMETRY_CHECKED | fl.fill |
| e.tv_rv | n.tricuspid → n.rv | 3D 경로 cv.ra_to_rv | GEOMETRY_CHECKED | fl.fill |
| e.rv_pv | n.rv → n.pulm_valve | 3D 경로 cv.rv_to_pt | GEOMETRY_CHECKED | fl.eject |
| e.pv_pt | n.pulm_valve → n.pt | 3D 경로 cv.rv_to_pt | GEOMETRY_CHECKED | - |
| e.pt_rpa | n.pt → n.rpa | 3D 경로 cv.pt_to_lung | GEOMETRY_CHECKED | - |
| e.rpa_cap | n.rpa → n.pulm_cap | 장면 전환 → micro.pulmonary | CONCEPTUAL | - |
| e.cap_gas | n.pulm_cap → n.gas | 장면 전환 → micro.membrane | CONCEPTUAL | - |
| e.gas_pvn | n.gas → n.pulm_veins | 장면 전환 → anatomy_cardiovascular | CONCEPTUAL | - |
| e.pvn_la | n.pulm_veins → n.la | 3D 경로 cv.pv_to_la | GEOMETRY_CHECKED | - |
| e.la_mv | n.la → n.mitral | 3D 경로 cv.la_to_lv | GEOMETRY_CHECKED | fl.fill |
| e.mv_lv | n.mitral → n.lv | 3D 경로 cv.la_to_lv | GEOMETRY_CHECKED | fl.fill |
| e.lv_av | n.lv → n.aortic_valve | 3D 경로 cv.lv_to_av | GEOMETRY_CHECKED | fl.eject |
| e.av_ao | n.aortic_valve → n.aorta | 3D 경로 cv.fl.av_arch | GEOMETRY_CHECKED | - |
| e.ao_desc | n.aorta → n.desc_aorta | 3D 경로 cv.fl.leg_artery | GEOMETRY_CHECKED | - |
| e.desc_leg | n.desc_aorta → n.leg_artery | 3D 경로 cv.fl.leg_artery | GEOMETRY_CHECKED | - |
| e.ao_bca | n.aorta → n.bca | 3D 경로 cv.fl.arm_artery | GEOMETRY_CHECKED | - |
| e.bca_arm | n.bca → n.arm_artery | 3D 경로 cv.fl.arm_artery | GEOMETRY_CHECKED | - |
| e.leg_art | n.leg_artery → n.arteriole | 장면 전환 → micro.systemic | CONCEPTUAL | - |
| e.arm_art | n.arm_artery → n.arteriole | 장면 전환 → micro.systemic | CONCEPTUAL | - |
| e.art_cap | n.arteriole → n.systemic | 개념 장면 안 이동 | CONCEPTUAL | - |
| e.cap_ven | n.systemic → n.venule | 개념 장면 안 이동 | CONCEPTUAL | - |
| e.ven_leg | n.venule → n.leg_vein | 장면 전환 → anatomy_cardiovascular | CONCEPTUAL | - |
| e.ven_arm | n.venule → n.arm_vein | 장면 전환 → anatomy_cardiovascular | CONCEPTUAL | - |
| e.leg_ivc | n.leg_vein → n.ivc_return | 3D 경로 cv.fl.leg_vein | GEOMETRY_CHECKED | - |
| e.ivc_ra2 | n.ivc_return → n.ra_return | 3D 경로 cv.fl.leg_vein | GEOMETRY_CHECKED | - |
| e.arm_svc | n.arm_vein → n.svc_return | 3D 경로 cv.fl.arm_vein | GEOMETRY_CHECKED | - |
| e.svc_ra2 | n.svc_return → n.ra_return | 3D 경로 cv.fl.arm_vein | GEOMETRY_CHECKED | - |

## 3D 경로

| 경로 | 이름 | 점 | 상태 | 기하 검사 | 비고 |
|---|---|---|---|---|---|
| cv.svc_to_ra | 상대정맥 → 우심방 | 8 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 상대정맥 메시 단면 중심선(3 mm 간격 추적, 6 mm로 줄임) 뒤 우심방 정점 평균으로 들어간다. 상대정맥과 우심방 메시가 겹치는 구간이 있다. |
| cv.ivc_to_ra | 하대정맥 → 우심방 | 22 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 하대정맥 메시 아래 끝(모델 경계)부터 위 끝까지 단면 중심선. 실제 하대정맥은 모델보다 아래에서 시작한다. |
| cv.ra_to_rv | 우심방 → 삼첨판 → 우심실 | 5 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 판막 점: 삼첨판 첨판 정점 평균에서 RA→RV 내강 중심 방향으로 -6 mm, +8 mm. 첨판 모양으로 판막면 법선을 구하지 못해(얇은 축이 흐름과 87°) 내강 중심 방향을 썼다. 판막 개폐는 표현하지 않는다. |
| cv.rv_to_pt | 우심실 → 폐동맥판 → 폐동맥줄기 | 12 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 폐동맥판 얇은 축(흐름과 7°) 방향 -6 mm 점, 판막 중심, 폐동맥줄기 단면 중심선. 끝은 폐동맥 갈림 부위다. |
| cv.pt_to_lung | 폐동맥줄기 → 오른폐동맥 → 폐 안쪽 | 9 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 오른폐동맥 메시 단면 중심선. x=-3.2 cm(오른폐동맥 첫 큰 가지 앞)에서 멈춘다. 그 뒤는 가지가 갈라져 단면 중심이 내강 밖으로 나가(기하 검사 메시 밖 4~14%) 쓰지 않았다. 폐 실질·모세혈관 모델이 없어 여기서 개념 확대 장면(CONCEPTUAL)으로  |
| cv.pv_to_la | 폐정맥(오른위폐정맥) → 좌심방 | 9 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 오른위폐정맥 메시를 좌심방 쪽 끝에서 폐 쪽으로 추적한 뒤 뒤집었다. 폐 쪽 끝 가지 합류부(단면 반지름 4.5~7.7 mm로 커지는 곳)는 메시 밖으로 나가 잘라냈다. 오른가운데엽 정맥 가지일 수 있다(미확인). 폐정맥 4개 중 1개만 경로로 만들었다. |
| cv.la_to_lv | 좌심방 → 승모판 → 좌심실 | 5 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 판막 점: 승모판 첨판 정점 평균에서 LA→LV 내강 중심 방향 -6 mm, +8 mm. 승모판 메시에는 03-A에서 분리한 첨판만 있다. |
| cv.lv_to_av | 좌심실 → 대동맥판 | 3 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 대동맥판 얇은 축(흐름과 6°) 방향 -6 mm 점과 판막 중심. 좌심실 정점 평균 근처에서 승모판 메시와 겹치는 표본이 있다. |
| cv.fl.av_arch | 대동맥판 → 오름대동맥 → 대동맥활 시작 | 6 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 대동맥 중심선의 앞부분. 이음매 거리 [] mm(같은 혈관·가지 입구 안의 겹침). 길이 6.5 cm. 내강 검증이 아니라 외부 표면 기준 검사다. |
| cv.fl.leg_artery | 대동맥활 → 내림·배대동맥 → 오른온엉덩·바깥엉덩·넙다리동맥 | 123 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 대동맥 + 다리 동맥 가지. 이음매 거리 [6.1] mm(같은 혈관·가지 입구 안의 겹침). 길이 96.8 cm. 내강 검증이 아니라 외부 표면 기준 검사다. |
| cv.fl.arm_artery | 대동맥활 → 팔머리동맥 → 빗장밑·겨드랑·위팔동맥 | 85 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 대동맥활 + 오른팔 동맥 가지. 이음매 거리 [7.1, 4.4] mm(같은 혈관·가지 입구 안의 겹침). 길이 50.0 cm. 내강 검증이 아니라 외부 표면 기준 검사다. |
| cv.fl.leg_vein | 넙다리정맥 → 엉덩정맥 → 하대정맥 → 우심방 | 112 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 다리 정맥 + 하대정맥. 이음매 거리 [6.2] mm(같은 혈관·가지 입구 안의 겹침). 길이 82.0 cm. 내강 검증이 아니라 외부 표면 기준 검사다. |
| cv.fl.arm_vein | 자쪽피부정맥(팔꿈치 부근) → 겨드랑·빗장밑·팔머리정맥 → 상대정맥 → 우심방 | 89 | GEOMETRY_CHECKED | 밖 0 · 둘러싸임 1 | 팔 정맥 + 상대정맥. 이음매 거리 [4.3] mm(같은 혈관·가지 입구 안의 겹침). 길이 54.9 cm. 내강 검증이 아니라 외부 표면 기준 검사다. |
