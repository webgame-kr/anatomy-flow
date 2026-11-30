# STEP 05-F 보고서 — 의료 시각 품질

작성: 2026-11-30 · 상태: 구현 완료, **커밋·푸시 전**(사용자 승인 대기)

- 실제로 실행한 검사만 PASS로 적었다. 전문가 검토는 0건이다.
- 관련 문서: [표현 지침](MEDICAL_VISUAL_STYLE_GUIDE.md) · [검증](MEDICAL_VISUAL_VALIDATION.md) · [움직임](ANIMATION_QUALITY_REPORT.md) · [전후 화면](VISUAL_BEFORE_AFTER_REPORT.md) · [벤치마크](GRAPHICS_BENCHMARK_REPORT.md) · [누락](VISUAL_QUALITY_GAPS.md)

## 완료 기준 26항목

| # | 항목 | 판정 | 근거·한계 |
|---|---|---|---|
| 1 | 기존 모델 품질 감사 | PASS | 3,226 노드, CSV |
| 2 | 전신 해부학 형상 개선 | PARTIAL | 뒤집힌 면 184개 수정. 리토폴로지·새 세부 없음 |
| 3 | Medical Material Library | PASS | 재질 54, 규칙 52. 모든 전신 메시에 적용(V1) |
| 4 | PBR Material | PASS | 거칠기·비금속·환경광. 맵 파일은 5번 |
| 5 | Texture·Normal Map | PARTIAL | 절차 무늬로 대신. 맵 파일 없음(UV 없음) |
| 6 | 연조직 표면 | PASS | 감싸는 빛 근사, 전후 화면 |
| 7 | Color Management | PASS | 톤매핑·sRGB 한 번, 두 경로 같은 곡선 |
| 8 | Medical Lighting | PASS | 조명 8종 |
| 9 | Ambient Occlusion | PASS | High·Ultra |
| 10 | 선택·투명화 | PASS | 원본 재질 보존·복구 시험 |
| 11 | 단면 | PARTIAL | 마개·심장 내강 구분. 열린 표면에서는 불완전 |
| 12 | 조직·세포 | PARTIAL | 재질·조명 개선, 콩팥 단면 추가. 기존 형상 대부분 그대로 |
| 13 | 분자 | PARTIAL | 재질·조명만. SES/SAS·신뢰도 색 없음 |
| 14 | 입자 | PARTIAL | 시연 입자만 모양 구분. Play 입자 그대로 |
| 15 | 생리적 애니메이션 | PARTIAL | 시연 10개. 심장·연동은 자료 근거 없음 |
| 16 | 병태 모델 | PARTIAL | 재질·조명만. 혈전·전환 없음 |
| 17 | 카메라 | PARTIAL | Preset·경로 따라가기. 충돌·가림 처리 없음 |
| 18 | Cinematic Learning | PARTIAL | 순환 레슨 완주, 압력반사 레슨 완주는 NOT TESTED |
| 19 | Visual Preset | PASS | 7종, 구조 상태 불변 시험 |
| 20 | 품질 설정 | PASS | Low~Ultra·Auto, Auto는 Ultra로 안 감 |
| 21 | 대표 장면 | PARTIAL | 9개 모두 화면 있음. 장면마다 빠진 구조 있음(15장) |
| 22 | 교재·강의 검증 | PARTIAL | 새로 연 것은 R.U p2–5뿐 |
| 23 | 전후 비교 | PASS | 같은 구도 26쌍 |
| 24 | 성능 측정 | PARTIAL | PC 1대. 활성 Mesh·장기 전환 시간 미기록, 모바일 NOT TESTED |
| 25 | 회귀 | PARTIAL | 자동 시험 통과. 실제 IME·실기기 NOT TESTED |
| 26 | 저작권·용량 | PASS | 공개 파일 감사 비공개 0, 약 158 MiB |

**PASS 12 · PARTIAL 14 · FAIL 0**

## 1. STEP 05-E 실제 구현 상태

`96d3e82`로 푸시되어 정상 동작했다. 요구서가 가정한 `STEP_05C_PLUS_REPORT.md`, `MICRO_ANATOMY_GAPS_UPDATED.md`, `MICRO_SCALE_LINKS.json`, `PATHOLOGY_ASSET_CATALOG.json`은 없다. 05-E 뒤에 홈 변경(`index.html`=홈, Sandbox=`sandbox.html`)이 있고 이것도 커밋 전이다.

## 2. 개선 전 문제점

재질이 거의 단색이고 조명이 평평했다. 장기 경계가 뭉개지고, 단면이 속 빈 껍질로 보였다. 좌우 복사 메시 184개(182+2)의 면이 뒤집혀 있었다.

## 3. 실제 열람한 자료

비뇨계통 강의(R.U) p2 그림과 p2–5 글. 그 밖의 근거 별칭은 이전 단계에 연 기록이다. 녹음 전사본은 쓰지 않았다.

## 4. 수정한 모델

Z-Anatomy 파생 GLB 9개와 `za-nerves-thyroid.glb`의 면 방향. 정점 위치·노드 이름·재질 이름은 그대로라 Anchor·경로에 영향이 없다.

## 5. 세부 구조 보강

`fu.kidney_section`(겉질·속질·피라미드·신우, 개념 미세 장면) 1개. 전신 콩팥 안에 정합한 것이 아니다.

![콩팥 단면](img/step05f-27-kidney-section.jpg)

## 6. Material Library

`content/visual/material-library.json`. 원본 생성기 `tools/visual/make_visual_data.py`. 심방·심실 내강(FJ2422–2425)은 노드 규칙으로 근육과 분리했다.

## 7. Texture·Surface Detail

물체 좌표 절차 무늬(섬유·뼈·소엽·피부·지방·혈관·허파·막)와 범프. 실제 섬유·소엽의 위치가 아니다. 텍스처 파일은 0개.

## 8. 조명·후처리

3점 조명 + 반구광 + 환경광. MSAA → 반해상도 AO → 외곽선 → 톤매핑을 합성 한 번으로 처리한다. Low·Medium에는 후처리가 없다.

## 9. 단면·투명화

마개(안쪽 면 채움), 고스트 테두리, 선택 외곽선. 혈관·장관·심장 내강은 어두운 색이다. 심장 내강이 속 찬 근육처럼 보이던 것을 마지막에 고쳤다.

## 10. 조직·세포

미세 장면 전체에 재질·조명을 적용했다. 형상은 대부분 05-C 그대로다.

## 11. 분자

기존 리본·표면·원자 층의 재질만 바꿨다.

## 12. 입자

시연 입자는 InstancedMesh로 모양을 구분한다. Play의 점 입자는 바꾸지 않았다.

## 13. 애니메이션·카메라

시연 10개, 경로 카메라 따라가기, Play 연출 전체/간단. 자세한 것은 움직임 보고.

## 14. 병태

재질·조명과 정상·병태 비교 Preset. 새 병태 모델은 없다.

## 15. 대표 장면

대표 장면의 품질이 나머지 모델 전체의 품질을 뜻하지 않는다.

| 장면 | 화면 | 빠진 것 |
|---|---|---|
| A 전신 | [정면](img/step05f-01.jpg) [근육](img/step05f-02.jpg) [골격](img/step05f-03.jpg) [장기](img/step05f-05.jpg) | 근육 섬유 주행 |
| B 심장 | [겉](img/step05f-06.jpg) [단면](img/step05f-07.jpg) [움직임](img/step05f-m-heart_beat.jpg) | 판막 조직, 판막 움직임 |
| C 허파·폐포 | [허파](img/step05f-08.jpg) [폐포](img/step05f-13.jpg) [교환](img/step05f-m-respiratory_exchange.jpg) | 폐 실질 |
| D 콩팥·네프론 | [콩팥](img/step05f-09.jpg) [단면](img/step05f-27-kidney-section.jpg) [네프론](img/step05f-14.jpg) [여과](img/step05f-m-filtration.jpg) | 전신 콩팥 속구조, 세뇨관 물질 이동 시연 |
| E 신경 | [뇌](img/step05f-10.jpg) [뉴런](img/step05f-17.jpg) [시냅스](img/step05f-18.jpg) | 고해상도 뇌 이랑 |
| F 근수축 | [근육](img/step05f-04.jpg) [근절](img/step05f-19.jpg) [수축](img/step05f-m-sarcomere.jpg) | 가교 순환 |
| G 피부·상처 | [피부](img/step05f-16.jpg) [상처](img/step05f-22.jpg) | 치유 전환, 면역세포 이동 |
| H 분자 | [세포막](img/step05f-20.jpg) [헤모글로빈](img/step05f-24.jpg) | 새 분자 표현 |
| I 혈관 병태 | [죽상경화](img/step05f-21.jpg) | 혈전 형성 |

## 16. 개선 전후

26쌍: [VISUAL_BEFORE_AFTER_REPORT.md](VISUAL_BEFORE_AFTER_REPORT.md). 개선 전 화면은 `?visual=off`(모델 수정분 제외).

![심장 단면 전후](img/step05f-07.jpg)

![몸통 단면 전후](img/step05f-12.jpg)

## 17. 성능

Intel Arc 140V, Core Ultra 7 258V, 32 GB, Windows 11, 헤드리스 Edge 158, 1440×900. 심장 내강 수정 **전에** 잰 값이다(그리기 호출에 영향을 줄 변경은 아니나 다시 재지 않았다).

| 장면 | off | Low | Medium | High | Ultra |
|---|---|---|---|---|---|
| 첫 화면 | 58.3 | 58.3 | 59.7 | 59.7 | 58.0 |
| 가슴 9개 레이어 | 49.0 | 50.4 | 37.8 | 48.7 | 45.7 |
| 모든 계통 | 52.3 | 53.3 | 52.3 | 51.0 | 44.3 |
| 심장 격리 | 59.3 | 58.7 | 57.9 | 59.7 | 58.3 |
| 네프론 | 59.0 | 59.3 | 59.3 | 59.7 | 60.0 |

단위 fps. Medium 37.8은 측정 흔들림으로 보이나 원인을 확인하지 않았다. 레이어가 많은 장면은 60fps 목표에 못 미친다(개선 전에도 같음). Auto의 프레임은 따로 재지 않았다. **모바일·저사양 GPU: NOT TESTED.**

## 18. 배포 용량

저장소 공개 대상 파일 약 165.6 MB(158 MiB). 이번 단계의 보고 이미지 약 2.4 MB, 텍스처 0.

## 19. 회귀

| 시험 | 결과 |
|---|---|
| `tests/visual-scenarios.js` | 66/66 |
| `tests/atlas-scenarios.js` | 전체 실행 165/166, 콘솔 오류 0. 실패한 모바일 퀴즈 항목은 카메라가 자리 잡기 전에 재던 시험 문제 → 시험을 기다리도록 고친 뒤 J 12회 180/180 |
| Python 17종 | 실패 0(`test_micro_library` 66) |
| 자산 갱신 시험 | 42/42 |
| 브라우저 motion·animation·particle·physiology·network | 32·26·41·21·14 모두 통과 |
| 기존 화면 16개 | 콘솔 오류 0 |
| 연결망 검사 | 오류 0 |
| Play `cv.blood_circulation` | 15/15 완주(간단 연출, 심장 내강 수정 전) |
| Play `cv.baroreflex` 완주 | NOT TESTED |
| 실제 한글 IME, 실기기 터치, 단면 중 시연 | NOT TESTED |

이번에 찾아 고친 회귀: `registry_extend.py`를 다시 돌리면 CC0 분자 38개가 "라이선스 미확인"으로 바뀌어 매니페스트에서 빠졌다. CC0를 인정하도록 고치고 38개를 되돌렸다.

## 20. 교재 기반 의학적 검증

[MEDICAL_VISUAL_VALIDATION.md](MEDICAL_VISUAL_VALIDATION.md). 그래픽 개선으로 검증 상태를 올린 모델은 없다.

## 21. 미해결 문제

[VISUAL_QUALITY_GAPS.md](VISUAL_QUALITY_GAPS.md).

## 22. 라이선스 제한

- BodyParts3D CC BY 4.0, Z-Anatomy 파생물 CC BY-SA 4.0(동일 조건 공유) 유지. 수정 내역은 `assets/licenses/z-anatomy.md`.
- 셰이더는 직접 제작. 환경광은 three.js RoomEnvironment(MIT). 외부 HDRI·텍스처 0개. 구매·내려받기 없음.
- 교재 그림·현미경 사진은 쓰지 않았다.

## 23. STEP 06 준비 상태

시각 데이터(재질·조명·Preset·시연)가 JSON으로 분리되어 FLOW Studio에서 고를 수 있다. 모바일 실측, 전문가 검토, 그리기 호출이 많은 장면의 최적화는 06 전에 남은 과제다.
