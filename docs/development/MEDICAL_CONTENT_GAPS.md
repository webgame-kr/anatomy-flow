# 의학 콘텐츠 누락·근거 부족 목록 (STEP 05-C+)

자료로 확인하지 못했거나, 자료에는 있는데 모델·콘텐츠가 없는 항목이다. 근거 없이 임의로 만들지 않았다.

## 1. 모델을 만들지 않은 항목

| 항목 | 상태 | 근거 위치 | 메모 |
|---|---|---|---|
| fu.gi_wall 위벽 빗근육층(3층 근육) | MISSING_IN_MODEL | 인체구조와기능 교재 16장 소화계통(그림·표 스캔) 그림 16-8c | 소화관 벽 모델은 작은창자 예라서 넣지 않음 — 위벽 모델 필요 |
| 탄력연골·섬유연골  | SOURCE_INSUFFICIENT | - | 근골격 강의·텍스트 자료에 없음 |
| 성장판  | SOURCE_INSUFFICIENT | 인체구조와기능 교재 19장 생식계통(그림·표 스캔) 연계학습(사춘기 뼈끝판 폐쇄 언급만) | 형태 근거 없음 |
| 가슴샘  | SOURCE_INSUFFICIENT | 미생물학 강의: 숙주의 방어 p22(T림프구 성숙 장소 언급만) |  |
| 조혈줄기세포  | SOURCE_INSUFFICIENT | 미생물학 강의: 숙주의 방어 p22(언급만) |  |
| 침샘 미세 구조  | SOURCE_INSUFFICIENT | 인체구조와기능 교재 16장 소화계통(그림·표 스캔) 그림 16-5(육안 위치만) | 육안 위치는 교재에 있음, 미세 구조 없음 |
| 미오글로빈·스테로이드 호르몬 분자  | DOWNLOAD_APPROVAL_NEEDED | 내분비생리 강의 p45(스테로이드 합성 경로) | PDB/CCD 파일을 새로 받아야 함 |
| 엔도솜  | SOURCE_INSUFFICIENT | - |  |
| 판막 조직·죽상경화반  | SOURCE_INSUFFICIENT | - | 심혈관 해부 강의 자료 없음(기존 MISSING_MATERIALS) |

## 2. 자료에 근거가 없어 외부 일반 지식으로 둔 부분(검토 필요)

- `fu.pancreas_islet` 델타세포·섬 안 배치: 자료에 없음 — 외부 일반 지식, 배치는 교육용
- `fu.ovarian_follicles` 난포막(속막·바깥막): 교재 그림에 없어 이번 모델에서 뺌
- `fu.endometrium` 기능층·바닥층·나선동맥: 자료에 없음 — '외부 보완' 표시
- `fu.filtration_barrier` 바닥막 두께 300 nm·층 비율: 강의에 없음 — 외부 일반 수치

## 3. 기전: 자료에는 있으나 엔진 콘텐츠가 없는 것 / 자료가 없는 것

| 기전 | 상태 | 근거 | 메모 |
|---|---|---|---|
| 가스 교환(호흡막) (`MTA`) | SOURCE_INSUFFICIENT | - - | 호흡 해부·생리 강의 자료 없음(기존 MISSING_MATERIALS) — 기존 STEP 04-A 근거(산소화요구)만 |
| 근수축(근절 미끄러짐) (`MTD`) | SOURCE_INSUFFICIENT | - - | 근육 생리 강의·교재 장 없음 — 가로다리 순환·Ca²⁺ 단계 미검증 |
| 피부 혈류 (`MTF`) | SOURCE_INSUFFICIENT | - - | 피부 조직학 그림 자료 없음(강의는 임상 위주) |
| RAAS (`lesson.raas`) | PARTIAL | R.U p30–37 | 토리곁세포 renin, 알도스테론 → 주세포 Na⁺ 재흡수, ADH → AQP2 일치. 안지오텐신 변환 단계는 이번에 대조하지 않음 |
| 세관토리되먹임 (`mech.tubuloglomerular_feedback`) | ENGINE_GAP | R.U p30 | 자료에 있으나 엔진 콘텐츠 없음 — 새 기전 데이터 필요 |
| 위액 분비 3단계(뇌·위·창자 조절기) (`mech.gastric_phases`) | ENGINE_GAP | R.A16 그림 16-9 | 자료에 있으나 콘텐츠 없음 |
| 남성생식기능 조절(GnRH–FSH/LH–testosterone·inhibin 음성되먹임) (`mech.male_reproductive_axis`) | ENGINE_GAP | R.A19 그림 19-7, 표 19-1 | 피드백 엔진으로 표현 가능, 콘텐츠 없음 |
| 난소주기·자궁주기 조절 (`mech.female_cycle`) | ENGINE_GAP | R.A19 / R.E 그림 19-14 / p59–61 | 콘텐츠 없음, 난포 단계 용어 충돌(C1) 정리 필요 |
| 시상하부–뇌하수체 문맥 호르몬 이동 (`mech.pituitary_portal`) | ENGINE_GAP | R.E p12 | 새 모델(fu.pituitary)에 Anchor만, 이동 경로 없음 |
| 상처치유 단계 (`mech.wound_healing`) | PARTIAL | R.W p5 | 새 모델(3단계 정지 장면) — 단계 전환 애니메이션 없음 |

## 4. 자료 자체의 문제

- 성인간호학 자료 ref.786ebd9040: SCANNED_IMAGE_ONLY, 422쪽
- 성인간호학 자료 ref.e0115f2c39: UNREADABLE, 0쪽 — TIMEOUT 150s (읽은 쪽까지만 색인)
- 성인간호학 자료 ref.8c0feeb7c3: SCANNED_IMAGE_ONLY, 422쪽
- 인체구조와기능(해부) 자료 ref.335239c08e: SCANNED_IMAGE_ONLY, 25쪽
- 인체구조와기능(해부) 자료 ref.f16575b64d: SCANNED_IMAGE_ONLY, 18쪽
- 기본간호학 자료 ref.4081633fa1: SCANNED_IMAGE_ONLY, 296쪽
- 건강사정 자료 ref.991e625525: SCANNED_IMAGE_ONLY, 484쪽
- 스캔(교재 추정) 자료 ref.cad541fcf4: SCANNED_IMAGE_ONLY, 289쪽
- 스캔(교재 추정) 자료 ref.33a9871d7a: SCANNED_IMAGE_ONLY, 411쪽
- 스캔(교재 추정) 자료 ref.2c3bbf82f8: SCANNED_IMAGE_ONLY, 412쪽
- 해부 교재 16장 PDF 18쪽: 검은 이미지(깨짐)
- 수업 녹음 전사본: 지정 폴더에서 찾지 못함. 시간 표시가 있는 정리본(내분비) 1개만 확인
