# 누락 모델 완성 보고 (STEP 05-G)

영상 기반 = HRA 참조 장기(CC BY 4.0, 사용자 승인 뒤 내려받음). 개념 = 교재 그림을 보고 만든 교육용 모델. 모두 독립 장면이며 전신 Atlas와 좌표를 맞추지 않았다. 전문가 검토 0.

| 범주 | 결과 | 모델 | 확보한 것 | 남은 것 |
|---|---|---|---|---|
| 콩팥 내부 | RESOLVED | fu.kidney_hra (영상 기반, 구조 30)<br>fu.kidney_section (개념, 구조 43)<br>fu.nephron (개념, 구조 25) | 피막·겉질·기둥·피라미드 11·유두 11·작은/큰콩팥잔·깔때기·요관·문(HRA, 실제 영상 기반). 콩팥동맥·정맥은 콩팥 세로 단면(개념)과 전신 Atlas에 있음. 네프론으로 확대 | 전신 Atlas 콩팥과 좌표 정합 없음(다른 사람). HRA 모델에 혈관 없음 |
| 위 내부 | RESOLVED | fu.stomach_section (개념, 구조 19)<br>fu.gi_wall (개념, 구조 16)<br>fu.gastric_gland (개념, 구조 9) | 들문·위바닥·위몸통·날문방·날문관·날문·조임근·위주름·내강·점막·점막밑층·빗/돌림/세로근육·장막·위샘 입구(개념). 위샘·소화관 벽으로 확대 | 개념 모델(실제 영상 아님). 벽 두께 과장 |
| 방광 내부 | RESOLVED | fu.bladder_female_hra (영상 기반, 구조 6)<br>fu.bladder_male_hra (영상 기반, 구조 6)<br>fu.bladder_section (개념, 구조 19) | 방광삼각·좌우 요관구멍·방광목(HRA 남녀) + 배뇨근·점막·속요도구멍·내강·속/바깥조임근·여성/남성 요도·전립샘(개념) | 벽 층·조임근은 개념. 충만·배뇨 상태는 학습 장면의 움직임으로만 구분 |
| 코르티기관 | RESOLVED | fu.organ_of_corti (개념, 구조 28) | 바닥막·덮개막·속털세포 1줄·바깥털세포 3줄·고정섬모·지지세포·터널·계단·신경(개념) | 달팽이관 전체 나선 모델은 없음(단면 조각) |
| 성장판 | PARTIALLY_RESOLVED | fu.growth_plate (개념, 구조 16) | 다섯 영역·연골세포 변화·골단·골간단·혈관 침입·뼈모/뼈파괴세포·닫힌 성장판 비교(개념) | 사용자 자료에 성장판 영역 근거가 없어 교재 대조를 못 함 |
| 여성 생식기관 | RESOLVED | fu.female_pelvis_hra (영상 기반, 구조 37)<br>fu.uterus_section (개념, 구조 49)<br>fu.female_sagittal (개념, 구조 19)<br>fu.ovarian_follicles (개념, 구조 15) | 자궁·자궁관 4부분·난소·방광·요관·골반뼈(HRA) + 자궁벽 세 층·질·인대·혈관·난포 단계(개념) + 시상단면·바깥생식기관(개념) | 질·바깥생식기관·곧창자는 HRA 참조 장기에 없어 개념 모델 |

## 검사

- 새 장면 10개: 구조 노드 연결·개별 선택·재질·단면 시험 통과(`tests/g-scenarios.js` T5).
- 원본·라이선스: `assets/licenses/hra.md`, `docs/references/asset_registry.csv`.
- BodyParts3D·Z-Anatomy 재조사: 콩팥 피라미드·위 내부·방광 내부·여성 생식기관·코르티기관·성장판 노드가 없거나(BodyParts3D 남성) NC·출처 불명(Z-Anatomy 속귀·콩팥)이라 쓰지 않았다.

## 화면

![콩팥 내부](img/step05g-kidney_hra.jpg)

![위 내부](img/step05g-stomach_section.jpg)

![방광 내부](img/step05g-bladder_section.jpg)

![코르티기관](img/step05g-organ_of_corti.jpg)

![성장판](img/step05g-growth_plate.jpg)

![여성 골반 장기](img/step05g-female_pelvis_hra.jpg)

![자궁·난소 단면](img/step05g-uterus_section.jpg)

![여성 골반 시상단면](img/step05g-female_sagittal.jpg)
