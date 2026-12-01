# 혈압 조절 콘텐츠 검증 (STEP 07 FINAL)

생성: `tools/content/make_final_reports.py`. 의학 내용은 이전 단계의 교재·강의 대조를 그대로 쓰고, 이번에는 정답 용어 전체를 자료 쪽과 다시 대조했다. 전문가 검토 0.

## 혈압과 심박출량: 계산과 방향 예측 (생리 상태 엔진)

| 문제(노드) | 정답 | 용어 자료 | 해설 대조 | 근거 쪽 | 장면(실제 구조 → 확대) |
|---|---|---|---|---|---|
| n.hd.co | 심박출량 | PAIR | MATCH | 교재 p614 | cv.heart |
| n.hd.sv | 일회박출량 | PAIR | MATCH | 교재 p614 그림 15-7, 약리 10주 p9 | cv.left_ventricle, cv.left_ventricle.wall, cv.interventricular_septum |
| n.hd.calc_sv | SV 계산 70 mL | EN | MATCH | 교재 p614 그림 15-7 | cv.left_ventricle, cv.left_ventricle.wall, cv.interventricular_septum |
| n.hd.calc_co | CO 계산 5.25 L/분 | NUMBER | PARTIAL | 교재 p614 | cv.heart |
| n.hd.calc_hr | HR 100일 때 CO 7 L/분 | NUMBER | MATCH | 교재 p614 | cv.heart |
| n.hd.preload | 전부하 | PAIR | MATCH | 약리 10주 p9, 교재 p615 | cv.inferior_vena_cava, cv.superior_vena_cava, cv.heart 외 |
| n.hd.dir_preload | 전부하↑ → SV 증가 | PAIR | MATCH | 약리 10주 p9 | cv.left_ventricle, cv.left_ventricle.wall, cv.valve.mitral |
| n.hd.afterload | 후부하 | PAIR | MATCH | 교재 p615, 약리 10주 p9 | cv.aorta |
| n.hd.dir_afterload | 후부하↑ → SV 감소 | PAIR | MATCH | 약리 10주 p8, 교재 p615 | cv.aorta, cv.valve.aortic |
| n.hd.contr | 심근수축력 | PAIR | MATCH | 약리 10주 p8, 자율신경 수용체 표 | cv.left_ventricle.wall, cv.interventricular_septum |
| n.hd.dir_contr | 수축력↑ → SV 증가 | PAIR | MATCH | 약리 10주 p8 | cv.left_ventricle.wall, cv.interventricular_septum |
| n.hd.map_rel | 말초혈관저항 | PAIR | MATCH | 14주 p4, 기본간호학 활력징후 | cv.aorta, ctx.abdomen_arteries → fu.vessel_walls, detail.arteriole |
| n.hd.calc_map | MAP 추정 93.3 mmHg | EN | PARTIAL | 14주 p4, 기본간호학 활력징후 |  |

알아 둘 점: 장기·신경·혈관은 실제 전신 모형(BodyParts3D·Z-Anatomy)이며 위치를 옮기지 않았습니다. 상세 모형과 세동맥은 개념 모형입니다. 생리 값은 교육용 계산·단순화 모델입니다. 실제 환자의 생리 반응을 예측하지 않습니다. 계산 문제의 값(EDV 120·ESV 50 mL)은 교재 그림, 심박수 75회/분과 혈압 120/80 mmHg는 공개 참고자료(OpenStax) 예시값입니다. 방향 문제는 "다른 조건이 같다"는 가정입니다.

## 압력수용체 반사: 혈압 감소와 증가 (생리 상태 엔진)

| 문제(노드) | 정답 | 용어 자료 | 해설 대조 | 근거 쪽 | 장면(실제 구조 → 확대) |
|---|---|---|---|---|---|
| n.br.receptor | 압력수용체 | PAIR | MATCH | 14주 p7 | ana.internal_carotid_artery, cv.aorta |
| n.br.firing | 발화 감소 | PAIR | MATCH | 14주 p7–8 | ana.glossopharyngeal_nerve, ana.vagus_nerve |
| n.br.center | 숨뇌(연수) | PAIR | MATCH | 14주 p5 | reg.medulla_oblongata |
| n.br.symp | 교감 증가 | PAIR | MATCH | 14주 p8–9, OpenStax 20.4 | ana.sympathetic_trunk, za.ganglia_of_sympathetic_trunk |
| n.br.para | 부교감 감소 | PAIR | MATCH | 14주 p8–9 | ana.vagus_nerve |
| n.br.b1 | 심박수·수축력 증가 | PAIR | MATCH | 자율신경 수용체 표 | cv.heart |
| n.br.a1 | 혈관 수축 | PAIR | MATCH | 자율신경 수용체 표, 14주 p6 | cv.aorta, ctx.abdomen_arteries → fu.vessel_walls, detail.arteriole |
| n.br.map | 혈압 회복 방향 | PAIR | MATCH | 14주 p4, p9 | cv.aorta, cv.heart |
| n.br.negfb | 음성 되먹임 | PAIR | MATCH | 14주 p9, p15 | reg.medulla_oblongata, cv.heart, ana.vagus_nerve 외 |
| n.br.rise | 혈압 증가 → 심박수 감소 | PAIR | MATCH | 14주 p8, OpenStax 20.4 | cv.heart, ana.vagus_nerve |

알아 둘 점: 장기·신경·혈관은 실제 전신 모형(BodyParts3D·Z-Anatomy)이며 위치를 옮기지 않았습니다. 상세 모형과 세동맥은 개념 모형입니다. 생리 값은 교육용 계산·단순화 모델입니다. 실제 환자의 생리 반응을 예측하지 않습니다. 신경 신호는 실제 신경 모형 위의 빛으로 보입니다(속도·세기는 교육용). 목동맥팽대·척수·심장신경의 모형은 없습니다. 문제는 학습을 위해 순서대로 묻지만 실제 반응은 동시에(병렬로) 일어납니다.

## RAAS: 레닌 → 안지오텐신 → 알도스테론·ADH (생리 상태 엔진)

| 문제(노드) | 정답 | 용어 자료 | 해설 대조 | 근거 쪽 | 장면(실제 구조 → 확대) |
|---|---|---|---|---|---|
| n.ra.renin | 레닌 | PAIR | MATCH | 14주 p11, 자율신경 수용체 표 | ana.kidney, ana.renal_vein → fu.renal_corpuscle |
| n.ra.ang1 | 안지오텐신 I | PAIR | MATCH | 14주 p11 | ana.liver, cv.inferior_vena_cava, cv.aorta 외 |
| n.ra.ace | ACE | PAIR | MATCH | 14주 p11, 약리 9주 p9 | ana.upper_lobe_of_left_lung, ana.lower_lobe_of_left_lung, ana.upper_lobe_of_right_lung 외 |
| n.ra.vaso | 혈관 수축 | PAIR | MATCH | 14주 p11, 약리 9주 p9, p24 | cv.aorta, ctx.abdomen_arteries → fu.vessel_walls, detail.arteriole |
| n.ra.aldo | 알도스테론 | PAIR | MATCH | 14주 p11, 약리 9주 p9 | ana.adrenal_gland → fu.adrenal_cortex |
| n.ra.na | 나트륨 | PAIR | MATCH | 14주 p11, 내분비 생리 슬라이드 46 | ana.kidney → fu.nephron |
| n.ra.adh | ADH | PAIR | MATCH | 14주 p10–11, 신장 강의 슬라이드 50 | ana.pituitary_gland, ana.hypothalamus → fu.pituitary |
| n.ra.volume | 혈액량 증가 | PAIR | MATCH | 14주 p11, 약리 9주 p4 | cv.inferior_vena_cava, cv.superior_vena_cava, cv.heart |
| n.ra.bp | 혈압 회복 방향 | PAIR | MATCH | 14주 p11–14 | cv.heart, cv.aorta, ctx.abdomen_arteries |
| n.ra.speed | 느리다 | DIRECTION | MATCH | 약리 9주 p4 |  |

알아 둘 점: 장기·신경·혈관은 실제 전신 모형(BodyParts3D·Z-Anatomy)이며 위치를 옮기지 않았습니다. 상세 모형과 세동맥은 개념 모형입니다. 생리 값은 교육용 계산·단순화 모델입니다. 실제 환자의 생리 반응을 예측하지 않습니다. 호르몬 입자는 표시용이며 실제 농도·개수·속도가 아닙니다. 분기 a(혈관)와 b(알도스테론)·c(ADH)는 실제로 병렬로 일어납니다.

## 심장주기: 판막과 심실의 다섯 단계

| 문제(노드) | 정답 | 용어 자료 | 해설 대조 | 근거 쪽 | 장면(실제 구조 → 확대) |
|---|---|---|---|---|---|
| n.cc.start | 심장주기 | KO | MATCH | HA6 p5, 산소화요구 p7 | cv.heart |
| n.cc.filling | 심실 충만기 (후기 심실확장기) | KO | MATCH | HA6 p5 그림 ⑤, 교재 p614 | cv.valve.tricuspid, cv.valve.mitral |
| n.cc.atrial | 심방수축기 | KO | MATCH | HA6 p5 그림 ①, HA6 p19, 교재 p614 | cv.valve.tricuspid, cv.valve.mitral, cv.left_atrium 외 |
| n.cc.ivc | 등용적 수축기 (전기 심실수축기) | PAIR | PARTIAL | HA6 p5 그림 ②, HA6 p17, 산소화요구 p7 | cv.left_ventricle.wall, cv.right_ventricle.wall, cv.interventricular_septum |
| n.cc.eject | 심실 박출기 (후기 심실수축기) | KO | MATCH | HA6 p5 그림 ③, 교재 p614 | cv.valve.pulmonary, cv.valve.aortic |
| n.cc.ivr | 등용적 이완기 (전기 심실확장기) | KO | MATCH | HA6 p5 그림 ④, 교재 p614 | cv.left_ventricle.wall, cv.right_ventricle.wall, cv.interventricular_septum 외 |

알아 둘 점: 심장·혈관은 실제 전신 모형(BodyParts3D)이다. 판막 열림·닫힘은 첨판 경첩 회전, 심실 수축은 벽을 안쪽으로 당기는 교육용 근사다. 심방 수축과 등용적 단계는 모양을 바꾸지 않고 강조로만 보인다. 단계 구분과 판막 상태는 강의자료(HA6 p5 그림, 교재 p614)를 따랐지만 단계 시간은 교육용 값이며 실제 압력·용적·혈류역학 계산이 아니다.

## 확인한 것

- 혈압·혈액량을 공간의 물체로 두지 않는다. HUD 칩과 상태 표로만 보인다(`body-scenarios`).
- 레닌이 간으로 가는 이동을 만들지 않는다(장면 설명에 적음). ACE가 폐에만 있다고 하지 않는다(해설).
- 갈래는 "함께 일어난다"고 적고, 문제 순서는 학습 순서다.
- 중단했다가 이어 하면 생리 상태를 같은 순서로 다시 계산해 되살린다(Python 시험 9개, 화면 시험 H).
- 세동맥·혈관벽·콩팥소체·부신겉질·네프론 확대는 개념 모형이며 장기 안의 실제 위치가 아니라고 적는다. 목동맥팽대 모형은 없다.
- 정량: MAP·CO 계산은 교재 식과 예시 값만, 나머지는 방향(증가·감소)만 쓴다.
