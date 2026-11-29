# 기전 요구사항 검사 보고서 (STEP 05-D)

생성: `tools/anatomy/mechanism_resolver.py` (2026-11-30) · 상태 {'age_group': 'adult'}

- 시범 기전 A~Q 17개는 연결망에서 경로를 **실제로 탐색**해 판정했다. 나머지 Registry 기전은 경로를 정의하지 않아 MISSING_CONNECTION이다.
- READY는 데이터가 갖춰졌다는 뜻이다. 의학적 검증·완성형 게임이라는 뜻이 아니다.

| 시험 | 기전 | 판정 | 경로(탐색 결과) | 개발 작업 |
|---|---|---|---|---|
| A | 혈액순환(심장 → 신장 포함) | **PARTIALLY_READY** | 좌심실→사구체 모세혈관(blood): OK 9단계, 3D 3, 장면전환 2, 교재·강의<br>우심실→좌심방(blood): OK 6단계, 3D 3, 장면전환 0, 교재·강의<br>사구체 모세혈관→우심방(blood): OK 6단계, 3D 1, 장면전환 3, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요) |
| B | 폐환기와 기체 교환 | **PARTIALLY_READY** | ana.nasal_cavity→ana.respiratory_bronchiole(air): OK 9단계, 3D 0, 장면전환 5, 교재·강의<br>폐 모세혈관→좌심방(blood): OK 2단계, 3D 1, 장면전환 0, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요) |
| C | 포도당 소화·흡수 | **PARTIALLY_READY** | ana.oral_cavity→ana.jejunum(bolus): OK 7단계, 3D 0, 장면전환 6, 교재·강의<br>창자 내강→간문맥(monosaccharide): OK 2단계, 3D 0, 장면전환 1, 교재·강의<br>창자 내강→왼빗장밑정맥(chylomicron): OK 3단계, 3D 0, 장면전환 1, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요) |
| D | 인슐린 작용 | **MISSING_RULE** | 베타세포→혈액(hormone): OK 1단계, 3D 0, 장면전환 1, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>규칙·데이터 필요: 표적세포·인슐린 수용체·GLUT4 이동 — 자료 미확인, 혈당 변수 없음<br>애니메이션·입자 연출 없음 |
| E | 소변 생성 | **PARTIALLY_READY** | 사구체 모세혈관→ana.ureter(water): OK 14단계, 3D 0, 장면전환 4, 교재·강의<br>ana.ureter→요도(urine): OK 3단계, 3D 0, 장면전환 2, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요) |
| F | RAAS | **INSUFFICIENT_EVIDENCE** | 치밀반점→집합관 주세포(hormone): OK 4단계, 3D 0, 장면전환 0, 근거 부족<br>간→혈액(hormone): OK 1단계, 3D 0, 장면전환 0, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요) |
| G | 배뇨 반사 | **PARTIALLY_READY** | 배뇨근 신전수용체→배뇨근(action potential): OK 4단계, 3D 0, 장면전환 0, 교재·강의<br>방광→요도(urine): OK 2단계, 3D 0, 장면전환 1, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>애니메이션·입자 연출 없음 |
| H | 림프순환 | **INSUFFICIENT_EVIDENCE** | 조직액→왼빗장밑정맥(lymph): OK 7단계, 3D 0, 장면전환 4, 근거 부족 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>교환 인터페이스 근거 미확인: if.tissue_fluid_lymph<br>애니메이션·입자 연출 없음 |
| I | 근수축 | **MISSING_RULE** | ana.motor_neuron→ana.skeletal_muscle_fiber(action potential): OK 2단계, 3D 0, 장면전환 2, 교재·강의<br>ana.motor_neuron→ana.skeletal_muscle_fiber(acetylcholine): OK 1단계, 3D 0, 장면전환 0, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>규칙·데이터 필요: 근형질세망 Ca²⁺·가로다리 순환 — 자료·모델 없음(05-C+ 미확보) |
| J | 상처 치유 | **MISSING_RULE** | - | 규칙·데이터 필요: 단계 전환·병렬 이벤트 타임라인 없음<br>애니메이션·입자 연출 없음 |
| K | 죽상경화 | **MISSING_ASSET** | - | 모델 없음: fu.atherosclerotic_plaque<br>애니메이션·입자 연출 없음<br>교재·강의 근거 없음 — 자료 확인 필요 |
| L | 감각 전달(시각·평형) | **PARTIALLY_READY** | ana.retinal_rod_cell→ana.cranial_nerve_ii(action potential): OK 3단계, 3D 0, 장면전환 3, 교재·강의<br>평형모래막→다리뇌(mechanical stimulus): OK 4단계, 3D 0, 장면전환 2, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>애니메이션·입자 연출 없음 |
| M | 혈액뇌장벽 | **PARTIALLY_READY** | brain capillary lumen→brain interstitial space(transcellular only): OK 1단계, 3D 0, 장면전환 0, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>애니메이션·입자 연출 없음 |
| N | 세포내이입 | **MISSING_ASSET** | - | 모델 없음: fu.endosome<br>애니메이션·입자 연출 없음<br>교재·강의 근거 없음 — 자료 확인 필요 |
| O | 성장판 골화 | **BLOCKED** | - | 상태 조건 불일치: age_group=adult (필요: growing) — 실행하지 않음<br>모델 없음: fu.growth_plate<br>애니메이션·입자 연출 없음 |
| P | 뇌하수체 호르몬 조절 | **PARTIALLY_READY** | 시상하부→갑상샘(hormone): OK 2단계, 3D 0, 장면전환 2, 교재·강의<br>시상하부→ana.adrenal_cortex(hormone): OK 2단계, 3D 0, 장면전환 2, 교재·강의<br>시상하부→집합관(hormone): OK 2단계, 3D 0, 장면전환 2, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>애니메이션·입자 연출 없음 |
| Q | 생식세포 이동·태반 교환 | **INSUFFICIENT_EVIDENCE** | 정세관→요도(sperm): OK 7단계, 3D 0, 장면전환 1, 교재·강의<br>ana.ovarian_follicle→ana.uterine_lumen(oocyte): OK 5단계, 3D 0, 장면전환 2, 교재·강의 | 3D 경로 없음 구간: 경로가 없는 장기·미세 장면은 장면 전환 또는 개념 경로로 표시(새 3D 경로 제작 필요)<br>교환 인터페이스 근거 미확인: if.placenta<br>애니메이션·입자 연출 없음 |

## 판정 분포(전체 기전)

| 판정 | 수 |
|---|---|
| BLOCKED | 1 |
| INSUFFICIENT_EVIDENCE | 3 |
| MISSING_ASSET | 2 |
| MISSING_CONNECTION | 23 |
| MISSING_RULE | 3 |
| PARTIALLY_READY | 8 |
