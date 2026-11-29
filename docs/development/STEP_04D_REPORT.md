# STEP 04-D 보고서 — 입자 엔진, 에셋 스트리밍, 성능 최적화

- 작성일: 2026-11-29
- **범위**
  - 범용 Particle Engine: Object Pool, Emitter 7종, InstancedMesh·Points, 이동 방식 9종, 명령, 생리 상태 연동
  - Hero Actor와 배경 입자 분리
  - 공통 에셋 매니페스트, Asset Cache, 지연 로딩(Streaming), LOD
  - Graphics Quality Manager, Performance Monitor
  - 시험 장면 5개(PA~PD, PS), 벤치마크
- **표시 원칙:** 입자 수·움직임은 교육용 연출이다.
  - 실제 세포 수·호르몬 농도·유속이 아니다.
  - 유체역학·화학 반응·분자 동역학을 계산하지 않는다.
  - 시험 장면은 엔진 검증용이며 해부학 완성품이 아니다.
- **검증 수준을 나눠 적는다:** 기술 테스트(PASS) / 강의자료 대조 / 해부학 검증 / 전문가 검토. 이번 단계는 기술 테스트만 했다. 전문가 검토는 받지 않았다.
- 측정 환경
  - 개발 PC: Intel Arc 140V, Chromium 156(Claude 데스크톱 앱 내장 브라우저), 로컬 서버
  - **실제 스마트폰 성능이 아니다.**
  - 앱 내장 브라우저 창은 화면 갱신을 약 30 FPS로 묶는다. 창이 숨겨지면 프레임이 멈춘다. 그래서 화면 FPS 대신 프레임 처리 시간과 GPU 완료 대기 시간을 기준으로 적었다.
- 커밋·푸시·배포: 하지 않았다(사용자 승인 대기). 유료 도구·서버·DB는 쓰지 않았다.

---

## 1. 기존 STEP 04-C 구현 상태
- 시작 시점
  - `main`은 `cdfd4f6`(로드맵 개정)이었다. STEP 04-C 커밋 `0005ffd`가 Pages에 배포된 상태였다.
  - 작업 트리는 깨끗했다.
- 다시 읽은 것
  - 보고서: 04A, 04B, 04B_ASSET_UPGRADE, 04C
  - 엔진 모듈: actor-manager, path-engine, motion-controller, animation-kit, physiology_commands, resource-tracker, model-loader, scene-manager, object-registry, anchor-manager, material-controller, gameplay-controller, play-engine, command-runner
  - 데이터: FLOW_SPEC, `asset_registry.csv`
- "완료되었다고 가정하지 않기": 이번 단계 끝에 기존 테스트를 모두 다시 실행했다(14번). 회귀는 없었다.
- 확인한 구조적 사실
  - Actor 하나가 Mesh 하나 = Draw Call 하나였다. Geometry·Material은 공유하고 있었다.
  - Resource Tracker는 참조 수로 해제한다.
  - Model Loader는 같은 URL의 동시 요청만 공유한다. 장면을 바꾸면 다시 내려받는다.
  - Draco·Meshopt 디코더는 이미 연결되어 있다. 압축된 자산은 없다.
  - 렌더러에 그림자·후처리가 없다.

## 2. 최적화 전 성능 (현재 코드로 다시 측정)
- 과거 값(STEP 03-D 보고서): Actor 8개 30 FPS, 208개 26 FPS, 1,008개 12 FPS, Draw Call 1,019
  - 창이 숨겨진 상태였다는 기록이 있어 성능 값으로 비교하지 않는다.
- **같은 조건에서 다시 측정한 "최적화 전" = 기존 Actor 방식(개별 Mesh)**
  - 벤치마크: `tests/perf-bench.html`, 원자료 `docs/development/perf/step04d-bench.json`
  - 조건: 혈소판 형태 224 삼각형, 원형 경로 이동, 960×600, pixel ratio 1
  - 프레임 = 이동 갱신 + 렌더링 + GPU 완료 대기(1픽셀 readPixels)

| 개수 | 프레임 평균 ms | p95 | p99 | Draw Call | 삼각형 | 생성 ms |
|---|---|---|---|---|---|---|
| 100 | 1.41 | 1.9 | 3.5 | 100 | 22,400 | 3.7 |
| 250 | 1.52 | 2.0 | 4.5 | 250 | 56,000 | 2.2 |
| 500 | 2.29 | 3.0 | 6.6 | 500 | 112,000 | 2.9 |
| 1,000 | 3.11 | 3.6 | 5.3 | 1,000 | 224,000 | 6.3 |
| 2,000 | 4.72 | 5.6 | 8.4 | 2,000 | 448,000 | 9.8 |
| 5,000 | 10.08 | 11.3 | 13.7 | 5,000 | 1,120,000 | 26.2 |

- Play 혈액순환(배경 입자 없음 = 04-C와 같은 화면)
  - 프레임 간격 33.3 ms(창의 30 FPS 제한)
  - 처리 시간 평균 1.38 ms, p95 1.9, 최대 2.3
  - Draw Call 45, 삼각형 346,302, Geometry 26, Texture 0
  - 50 ms 이상 정지 0회
- 모델 로딩·장면 전환(로컬 서버, 첫 로딩)
  - Play 페이지 열기 → 학습 준비: 약 1.57초. Pyodide는 브라우저 캐시에 있던 상태다.
  - Sandbox `scene_e`(GLB 5개) 전환 56 ms, `prep_04c`(GLB 9개) 79 ms
  - **GitHub Pages 네트워크 로딩 시간은 측정하지 않았다(NOT TESTED).**
- Python 왕복
  - 간단한 함수 10회: 중앙값 0.1 ms, 최대 1.7 ms
  - 학습 `submit`은 04-C 측정값 2.8~5.6 ms
- 메인 스레드 장시간 정지
  - 측정 구간에서 50 ms 이상 프레임은 0회였다.
  - Sandbox 장면을 불러오는 순간 처리 시간 최대 20.6 ms를 기록했다.

## 3. Particle Engine 구현 결과
- 모듈 `js/particles/`

| 파일 | 줄 | 역할 |
|---|---|---|
| `particle-pool.js` | 126 | TypedArray 슬롯 풀, Seed 난수(mulberry32) |
| `particle-emitter.js` | 108 | Emitter 정의 검사·상태·발생 개수 |
| `instanced-renderer.js` | 167 | 종류별 InstancedMesh / Points, 행렬 직접 기록, Bounding Sphere, 선택 |
| `particle-engine.js` | 690 | 입자 종류, 이동, 수명, 명령 처리기, 품질 |
| `particle-panel.js` | 115 | Sandbox 패널 |

- 입자 종류 16개: 적혈구, 백혈구, 혈소판, 림프액, 산소, 이산화탄소, 영양소, 수분, 전해질, 호르몬, 신경전달물질, 효소, 항원, 항체, 약물, 사용자 정의
  - 장면 데이터의 `particle_types`로 크기·색·상태 색을 바꿀 수 있다. 장면을 정리하면 기본값으로 돌아간다.
- 입자 정보: particle_id(이름 붙인 것만 Map), particle_type, emitter, position, rotation(쿼터니언), scale, velocity, path, progress(거리), lifetime·age, visual state(색), bound(결합), educational scale(표시 크기)
  - **biological_state는 입자에 두지 않는다.** 생리 값은 Python이 갖고, 입자는 Emitter 단위 배율과 색 상태만 받는다(10번).
- 이동 방식 9종

| 방식 | 내용 |
|---|---|
| 경로 이동 | 기존 Path Engine 곡선을 128점 표본표로 만들어 쓴다. 경로가 바뀌면 다시 만든다 |
| 분기 | 경로 끝에서 `next` 가중치로 다음 경로를 고른다 |
| 방향 이동 | 정해진 방향으로 직진 |
| 제한 영역 무작위 | 상자 안, 벽에서 반사 |
| 대상 접근 | `seek` |
| 표면 정지·집합 | 도착 후 `stop`, 목표 주변 흩어짐 |
| 유입·생성·소멸 | 경로 `die`, 수명 |
| 분산 | `disperse` |
| 개념적 확산·수용체 결합 | `diffuse`, `bind`(도착하면 결합 상태와 색) |

- 무작위 움직임은 Seed로 재현된다(테스트: 같은 Seed 두 엔진의 위치 차이 0).
- 갱신 비용(측정): 입자 2,481개일 때 0.5 ms, 5,000개일 때 0.6 ms (JS 갱신만)

## 4. Hero Actor와 Background Particle의 분리 구조
| | Hero Actor | 배경 입자 |
|---|---|---|
| 모듈 | `actor-manager` + `motion-controller` (기존 그대로) | `particle-engine` |
| Registry | 등록(type actor): 선택·스냅샷·Python 검사 | 등록하지 않음 |
| 학습 연결 | Checkpoint, 카메라 추적, `lesson.arrived` | 없음 |

- 확인(테스트·브라우저)
  - Registry 크기가 입자 수와 무관하다.
  - 배경 입자를 모두 지우거나 품질 0이어도 Hero 이동이 계속된다.
  - Play 혈액순환 15문제를 진행하는 중에 아래를 해도 정상 완료됐다(15/15, 오답 0).
    - 일시정지·재개
    - 품질 Low 전환
    - 배경 입자 전체 삭제(`particle_clear`)
- Play에서 바꾼 것
  - 혈액순환 장면에 배경 적혈구 Emitter 2개를 더했다. 정맥 쪽 탈산소 색, 동맥 쪽 산소화 색이며 교육용 구분이다.
  - 데이터: `content/anatomy/cardiovascular/particles.json`, `scene.json`의 `motion.particles`
  - Hero `rbc_01`과 그 경로·Checkpoint는 바꾸지 않았다.

## 5. InstancedMesh 구현 결과
- 입자 종류마다 InstancedMesh(형태 관찰) 또는 Points(분자·신호) 하나를 쓴다. 종류가 같으면 Geometry·Material이 같으므로 묶는다.
  - 재질·투명도가 다른 것은 종류가 달라 섞이지 않는다.
  - Morph·뼈대가 있는 모델은 입자로 쓰지 않는다.
- 인스턴스 기능
  - 위치·회전·크기: TRS 행렬을 배열에 직접 쓴다(객체 생성 없음).
  - 색: `instanceColor`
  - 활성·비활성: 앞에서부터 채우고 `count`만 바꾼다.
  - 재사용: 풀 슬롯
  - 그룹 제거: `dispose`
  - ID 매핑: `slotMap`
  - 개별 선택: Raycast `instanceId` → 슬롯 → particle_id
- 위치를 바꾼 뒤 Bounding Sphere를 입자 범위로 갱신한다. 테스트로 확인한 것:
  - 화면 밖 그룹은 Draw Call 0
  - 화면 안 그룹은 잘리지 않음
- 배경 적혈구 형태
  - Hero와 같은 Evans–Fung 단면 식을 쓰고 분할만 줄였다(약 4,000 → 약 260 삼각형).
  - 처음에는 Hero 형태 그대로 써서 PA 장면이 220만 삼각형이 되었다. 줄인 뒤 약 82만이 되었다.
- Points
  - 텍스처 없이 셰이더에서 원 밖 픽셀을 버린다. Texture 수가 늘지 않는다.
  - 투명 처리: `depthWrite: false`. 입자 사이 깊이 정렬은 하지 않는다(19번 제한).

## 6. Emitter 및 Object Pool
- Emitter 7종: point, area, volume, path, surface, burst, continuous
  - 모양과 방식은 조합할 수 있다(예: volume + burst).
  - 정의 필드: emitter_id, particle_type, source(좌표·Anchor·object_local), source_anchor, source_object, target·target_anchor·targets, path_id·paths(가중치), emission_rate, burst_count, max_particles, lifetime, speed, direction, spread, spawn_condition(start·manual), stop_condition(after_s·after_count), rate_scale, initial_state, density_scaled
- 검증
  - 정의 오류(종류·형태·발생률·최대 개수·없는 경로·Anchor·객체)는 불러오지 않는다.
  - 테스트: 7종 위치·개수, burst 25개 후 정지, continuous 초당 30개·1초 뒤 정지
- Object Pool
  - 활성 목록·빈 슬롯 스택이 모두 TypedArray다. 생성·반납은 O(1)이다.
  - 용량은 모자랄 때만 두 배로 늘린다(품질의 최대 입자 수까지). 줄이지 않는다.
  - 테스트: 2,000번 생성·반납 뒤에도 용량 16 그대로
  - 실제 장면: PA(Medium)에서 활성 1,311개일 때 풀 용량 2,048, 그때까지 슬롯 재사용 350회
  - 장면 정리(`clear`): 입자·Emitter·그룹·Geometry·Material 해제, 세션 번호 증가, 일시정지 해제
- 숨기기만 하며 메모리가 늘지 않는다는 확인
  - 벤치마크에서 생성·제거 뒤 Geometry 0, Tracker 자원 0(5,000개까지)
  - 장면 전환 4회 반복에서 GPU Geometry 수가 같았다(8번).

## 7. LOD 및 Asset Streaming
- **매니페스트** `content/assets/manifest.json` (생성기 `tools/content/make_asset_manifest.py`)
  - 배포 가능한 해부학·개념 GLB 24개(BodyParts3D 파생 20, Z-Anatomy 1, 직접 제작 3)
  - 필드: asset_id, url(상대), anatomical_system(11개 계통 ID), anatomical_ids, scale_level, lod_group·lod_level, file_size, triangles, dependencies, load_priority, source, license, license_file, coordinate_system, verification_status, sha256
  - 해부학 ID와 자산 ID를 나눴다. 한 자산이 구조 22개를 가리키는 경우도 있다(체순환 혈관).
- **스트리밍** `js/engine/asset-streaming.js`
  - 질의: 계통별, 구조별, 규모별, LOD 그룹
  - 우선순위 큐, 동시 로딩 수(품질), 미리 불러오기(장면에 넣지 않음), 해제
  - 세션: 장면을 바꾸면 대기 요청을 버리고 늦은 결과를 넣지 않는다.
  - 시험 장면 PS는 처음에 모델이 없다. 버튼으로 계통·구조별로 불러온다.
  - 측정(로컬): 내분비계 3개 27 ms, 심혈관계 14개 첫 221 ms → 캐시에서 4 ms
- **LOD** `js/engine/lod-manager.js`
  - 실제로 있는 수준만 쓴다. 자동으로 만들어 쓰지 않는다.
  - 이번에 만든 LOD는 맥락용 외형 `body-skin`(LOD0 203,382 삼각형) 하나다.
    - 도구: `tools/blender/make_lod.py`, Decimate Collapse

| 수준 | 비율 | 삼각형 | 파일 | LOD→원본 거리 평균 / p95 / 최대 (mm) | 원본→LOD 최대 (mm) | 경계 상자 차이 |
|---|---|---|---|---|---|---|
| LOD1 | 0.40 | 81,351 | 1.48 MB | 0.054 / 0.123 / 0.214 | 0.230 | 0.10 mm |
| LOD2 | 0.12 | 24,405 | 0.45 MB | 0.169 / 0.359 / 0.956 | 0.841 | 0.35 mm |
| LOD3 | 0.03 | 6,100 | 0.11 MB | 0.573 / 1.161 / 2.203 | 3.198 | 1.18 mm |

  - 노드 이름(skin)·원점·축은 LOD0과 같다(왕복 검사).
  - 혈관·판막·신경·학습 대상 모델에는 자동 감소를 쓰지 않았다.
  - 판단: 0.25초마다 화면 크기 비율(반지름÷거리)로 정한다. 고해상도 쪽으로 갈 때 15% 여유(왕복 방지)를 둔다.
  - 브라우저 확인: 12 m에서 L2, 4.5 m에서 L2, 2.2 m에서 L1, 1 m에서 L0
    - 캐시된 수준으로 바꾸는 데 1.2~1.5 ms, 처음 바꿀 때 14~25 ms
  - 고해상도 유지 조건: 선택된 구조, 카메라 추적 대상, 단면 관찰 중, 학습 대상 고정(pin)
    - 브라우저 확인: 12 m에서 선택하면 L0으로, 선택을 풀면 L2로 돌아갔다.
    - 처음에는 교체할 때 선택이 풀려 고정이 사라졌다. 교체 뒤 선택을 다시 잡게 고쳤다.
  - 교체 뒤에도 유지되는 것
    - 같은 레지스트리 ID·노드 ID(`bp3d-body-skin/skin`)
    - 상태 색(브라우저 확인: 초록 색 유지), 변환
    - object_local 경로는 다시 계산한다.
- 기존 모델 경로·콘텐츠는 바뀌지 않았다. Play·Explorer는 기존 로더를 그대로 쓴다.

## 8. 캐시와 자원 관리
- `js/engine/asset-cache.js`
  - 원본(template)을 보관하고 복제본을 넘긴다. Geometry·Material은 공유하고, 뼈대가 있으면 SkeletonUtils로 복제한다.
  - 진행 중인 요청을 공유하고 중복 로딩을 막는다.
  - 참조 수(캐시 1 + 장면 복제본마다 Tracker +1)
  - 예산: 파일 크기 합 96 MB, 48개. 넘으면 참조 0 → 낮은 우선순위 → 오래 안 쓴 것 순서로 내보낸다.
  - 로딩 취소: 네트워크 요청은 멈추지 못한다. 결과가 오면 쓰지 않고 해제한다.
  - 장면이 바뀐 뒤 온 결과는 무시한다.
- Scene Manager(Sandbox)는 캐시를 쓴다. 장면을 내릴 때 참조를 돌려준다.
- 테스트로 확인한 것
  - 동시 요청 1회 다운로드, 복제본 Geometry 공유
  - 한 장면이 빼도 다른 장면이 쓰는 Geometry는 남음
  - 예산 0이면 내보내고 해제
  - 늦은 결과 무시
- 브라우저 반복 측정
  - Sandbox PA → RP → A 전환 4회: GPU Geometry 74 / 66 / 70, Tracker Geometry 68 / 64 / 68이 매번 같았다(Texture 0).
  - PS 심혈관 14개 불러오기 3회: Tracker 192 고정. GPU Geometry는 2회차부터 171로 고정
- **GPU 메모리 사용량(바이트)은 브라우저에서 정확히 알 수 없어 측정했다고 쓰지 않는다.** 캐시 예산은 GLB 파일 크기 기준이다.
- 압축(Draco·Meshopt·KTX2)
  - 이번 단계에서 압축 자산을 만들지 않았다. 디코딩 시간 비교도 **NOT TESTED**다.
  - 이유: 현재 자산은 텍스처가 0개여서 KTX2는 해당이 없다. 기하 압축은 05-B에서 큰 모델을 늘릴 때 파일 크기와 디코딩 시간을 같이 재고 정한다.
  - 로더에는 Draco·Meshopt 디코더가 이미 있다(three r160 호환).

## 9. 그래픽 품질 설정
- `js/engine/quality-manager.js`: Low, Medium, High, Ultra, Auto

| 항목 | Low | Medium | High | Ultra |
|---|---|---|---|---|
| 픽셀 비율 상한 | 1 | 1.25 | 1.5 | 2 |
| 배경 입자 배율 / 최대 | 0.25 / 800 | 0.5 / 2,000 | 1 / 5,000 | 1.5 / 10,000 |
| LOD 거리 배율 | 0.6 | 0.8 | 1 | 1.4 |
| 동시 로딩 | 1 | 2 | 3 | 4 |
| 장식 애니메이션 / 라벨 밀도 | 끔 / 0.5 | 켬 / 0.75 | 켬 / 1 | 켬 / 1 |

- 그림자·후처리: 엔진에 없어 항상 꺼짐이다(설정값만 둠).
- Auto
  - 2초 단위 판단, 내릴 때 2구간·올릴 때 5구간 연속
  - 바꾼 뒤 4초 유지, 올렸다 곧 내려가면 60초 동안 올리지 않음, Ultra는 직접 선택만
  - 창이 숨겨지면 판단하지 않는다.
  - **고친 결함:** 창이 30 FPS로 묶여 있으면(처리 시간 1 ms) 처음 규칙은 Low까지 내렸다. 간격이 고르고 처리 시간이 짧으면 외부 제한으로 보고 내리지 않게 바꿨다. 이후 같은 화면에서 High를 유지했다.
- 화면 확인
  - Play: Low 200개, High 402개(시작 직후)
  - 학습 구조·Hero·설명은 그대로였다.
  - 설정의 "애니메이션 줄이기"는 배경 입자를 0으로 만든다.
  - 모바일 크기(375 px 흉내): Auto가 Medium을 골랐다. 픽셀 비율 1.25(기기 2), 입자 배율 0.5
- 생리 배율과 분리(테스트): 품질 0.25 → 0.5로 바꾸면 화면 개수만 100 → 200이 된다. Python이 정한 Emitter 배율 2는 그대로다.

## 10. 의료 교육용 테스트 장면
모두 엔진 검증용이다. 실제 해부학 완성품이 아니다. 데이터는 `tools/content/make_particle_scenes.py`로 만든다.

| 장면 | 내용 | 브라우저 확인 |
|---|---|---|
| PA Blood Flow (`px_blood`) | 기존 대동맥·대정맥·폐혈관 모델, Play 내강 경로 사본 4개 | 배경 적혈구·백혈구·혈소판 약 2,500개, Hero 추적 |
| PB Gas Exchange (`px_gas`) | 폐포 개념 모델 위 개념 모세혈관 경로 5개(분기 3) | 적혈구 분기 이동·유출 경로에서 산소화 색, O₂(폐포 → 모세혈관)·CO₂(모세혈관 → 폐포) 확산 연출 |
| PC Neural Signal (`px_neural`) | 기본 도형 축삭·시냅스·수용체 5개 | Hero 신호 이동 + 활동전위 효과 → 이동 끝(`wait`) 뒤 신경전달물질 분비 → 4초 안에 100개 결합(초록) |
| PD Immune Response (`px_immune`) | 조직 모세혈관 개념 모델 | 혈소판 120개 손상 부위 집합, 백혈구 24개 이동·집합, 항원 40개 영역 안 움직임, 항체 결합(46개 이상) |
| PS Asset Streaming (`px_stream`) | 처음에 모델 없음 | 9번·7번 측정 |

- PA 경로: Play 경로(`cv.aorta`, `cv.svc_to_ra`, `cv.ivc_to_ra`, `cv.pt_to_lung`) 사본이다.
  - Sandbox에는 Anchor가 없어 Anchor 점을 뺐다. 그래서 `cv.pt_to_lung` 사본만 GEOMETRY_CHECKED를 유지하고, 나머지 셋은 **APPROXIMATE**로 내렸다(편집 규칙과 같음).
- 버튼 명령은 장면 데이터(`particle_actions`)에 있다. Python `scene_commands.build`가 검사한 뒤 실행한다.
  - 잘못된 명령 시험 버튼: 3개 모두 거부
- 생리 상태 연동(Play RAAS, 실제 진행)
  - 레닌·안지오텐신 II·알도스테론·ADH Emitter는 기준 상태에서 배율 0(입자 없음)이다.
  - 학습 단계에서 Python 상태가 증가하면 배율 1이 되어 입자가 생긴다.
  - 10문제 모두 정상 완료됐다.

## 11. 입자 수별 벤치마크
`tests/perf-bench.html`. 같은 Geometry(224 삼각형)·같은 Material 종류·같은 경로 이동이다.

| 개수 | 개별 Mesh 평균 ms (p95 / p99) | InstancedMesh 평균 ms (p95 / p99) | Draw Call (Mesh → Instanced) | 생성 ms (Mesh → Instanced) | 정리 뒤 Geometry |
|---|---|---|---|---|---|
| 100 | 1.41 (1.9 / 3.5) | 1.06 (1.5 / 2.1) | 100 → 1 | 3.7 → 0.9 | 0 / 0 |
| 250 | 1.52 (2.0 / 4.5) | 1.13 (1.8 / 2.1) | 250 → 1 | 2.2 → 0.5 | 0 / 0 |
| 500 | 2.29 (3.0 / 6.6) | 1.21 (1.6 / 1.8) | 500 → 1 | 2.9 → 0.6 | 0 / 0 |
| 1,000 | 3.11 (3.6 / 5.3) | 1.27 (1.7 / 2.1) | 1,000 → 1 | 6.3 → 1.3 | 0 / 0 |
| 2,000 | 4.72 (5.6 / 8.4) | 1.51 (2.0 / 2.5) | 2,000 → 1 | 9.8 → 1.9 | 0 / 0 |
| 5,000 | 10.08 (11.3 / 13.7) | 2.12 (2.5 / 3.3) | 5,000 → 1 | 26.2 → 3.0 | 0 / 0 |

- 삼각형 수는 두 방식이 같다(5,000개: 1,120,000).
- 환산 FPS(1000 ÷ 평균, 주사율 제한 없음): 5,000개에서 개별 Mesh 99, InstancedMesh 472
  - 실제 화면 FPS가 아니다.
- **목표 대비**
  - "동일 모델 1,000개에서 Draw Call 크게 감소": 달성. 1,000 → 1
  - "일반 PC 60 FPS에 가까운 안정"
    - 프레임 처리 시간은 5,000개에서도 2.1 ms(60 FPS 예산 16.7 ms의 13%)다.
    - 실제 화면 60 FPS는 측정 창이 30 FPS로 묶여 있어 **NOT TESTED**다.
  - "모바일 30 FPS 이상": 실제 기기 **NOT TESTED**

## 12. 최적화 전후 Draw Call 비교
| 장면 | 최적화 전 방식이었다면 | 측정(이번 구현) |
|---|---|---|
| 벤치마크 1,000개 | 1,000 | 1 |
| 벤치마크 5,000개 | 5,000 | 1 |
| Play 혈액순환 + 배경 적혈구 800개 | 45 + 800 = 845 (Actor로 만들 경우 계산값) | 46 (45 → +1) |
| Sandbox PA 배경 입자 약 2,500개(3종) | 약 2,500 + 모델 | 18~28 (모델·Hero 포함) |
| Play RAAS 호르몬 4개 Emitter | — | 종류 2개 = +2 |

## 13. 최적화 전후 프레임 시간 비교
- 벤치마크(11번): 5,000개 10.08 → 2.12 ms(−79%), 1,000개 3.11 → 1.27 ms(−59%), 100개 1.41 → 1.06 ms
- Play 혈액순환(창 30 FPS, CPU 처리 시간)

| 조건 | 평균 ms | p95 | p99 | 최대 | Draw | 삼각형 |
|---|---|---|---|---|---|---|
| 배경 입자 없음(04-C와 같은 화면) | 1.377 | 1.9 | 2.0 | 2.3 | 45 | 346,302 |
| High, 배경 적혈구 800개 | 1.382 | 1.8 | 1.9 | 2.2 | 46 | 557,502 |
| Low, 200개 | 1.383 | 1.8 | 2.0 | 2.0 | 46 | 399,102 |

- Sandbox PA(입자 약 2,500개, 모델 3개): 처리 시간 평균 1.1 ms, p95 1.5
- 모든 측정에서 50 ms 이상 프레임은 0회였다.

## 14. 기존 기능 회귀 테스트 (실제 실행)
| 테스트 | 결과 |
|---|---|
| tests/test_particle_commands.py (새) | 12/12 |
| tests/particle-tests.html (새, 브라우저) | 41/41 |
| tests/physiology-tests.html (입자 바인딩 4개 추가) | 21/21 |
| tests/test_biological_state.py | 34/34 |
| tests/test_formula_engine.py | 25/25 |
| tests/test_causal_engine.py | 26/26 |
| tests/test_feedback_engine.py | 30/30 |
| tests/test_physiology_lesson.py | 53/53 |
| tests/test_sandbox3d.py | 38/38 |
| tests/test_scene_commands.py | 30/30 |
| tests/test_engine.py | 70/70 |
| tests/test_motion_commands.py | 37/37 |
| tests/test_lesson.py | 63/63 |
| tests/test_cardiac_cycle.py | 27/27 |
| tools/asset-processing/test_bp3d_tools.py | 13/13 |
| tools/asset-processing/test_asset_upgrade.py | 42/42 |
| tests/animation-tests.html | 26/26 |
| tests/motion-tests.html | 32/32 |

- Play 콘텐츠 5개를 끝까지 진행했다(가이드 모드, 정답).
  - 혈액순환 15/15, 심장주기 6/6, 혈역학 13/13, 압력수용체 반사 10/10, RAAS 10/10
  - 오답 0, 콘솔 오류 0
- Play 비동기 안전성(19번 요구)
  - 이동 중 일시정지: Hero·배경 입자 모두 0 m 이동, 재개하면 둘 다 다시 이동
  - 이동 중 재시작: 처음 문제로 돌아가고 입자를 다시 불러옴, 일시정지 상태 풀림
  - 학습 중 품질 변경·배경 입자 삭제: 진행 계속
  - 장면 전환 중 로딩(PS에서 요청 직후 장면 전환): 결과를 버리고 장면에 넣지 않음
- 대조표 요구 18항목: 1~16 확인. 17·18은 아래와 같다.
  - 17 모바일: 375 px 크기 흉내에서 가로 넘침 없음. 실제 기기 **NOT TESTED**
  - 18 GitHub Pages 호환: 배포 대상 파일만 `/anatomy-flow/` 하위 경로로 복사해 확인했다. 매니페스트·스트리밍·입자 데이터를 불러올 때 404가 0이었다. 실제 Pages 배포는 커밋 전이라 **NOT TESTED**다.
- Python 코드(`py/`) 변경분에 class·try·재귀·enumerate·zip·람다·컴프리헨션·삼항식이 없는 것을 검사했다.

## 15. 실제 실행 화면
앱 내장 브라우저에서 렌더러 캔버스를 그대로 저장했다. 창 폭이 좁아 세로가 긴 화면이다.

| 파일 | 내용 |
|---|---|
| `docs/development/img/step04d-px-blood.jpg` | PA: 반투명 대동맥 안 Hero 추적, 배경 적혈구(양면 오목 원반)·혈소판·백혈구 |
| `docs/development/img/step04d-px-gas.jpg` | PB: 폐포 개념 모델, O₂(파랑)·CO₂(회색) 점, 모세혈관 분기의 적혈구 |
| `docs/development/img/step04d-px-neural.jpg` | PC: 신경전달물질(노랑)이 시냅스 뒤 막의 수용체(초록)에 모임 |
| `docs/development/img/step04d-px-immune.jpg` | PD: 손상 부위의 혈소판 집합·백혈구·항원·항체 |
| `docs/development/img/step04d-px-stream.jpg` | PS: 스트리밍으로 불러온 모델 12개(심혈관·비뇨·내분비·호흡·신경 일부) + 피부 LOD2(반투명) |

## 16. 미해결 오류 및 제한 사항
- **입자와 판막**
  - 배경 입자는 판막 상태(`through` 검사)를 따르지 않는다. Play 혈액순환의 배경 적혈구는 각 경로 안에서 반복한다.
  - Play는 판막이 움직이지 않는 v1 심장을 쓴다. 판막 개폐 장면(심장주기 개념 모델)에는 배경 입자를 넣지 않았다.
- **경로 오프셋:** 경로 주변 오프셋은 세계 좌표에 고정된 근사(반지름 4~7 mm)다. 굽은 혈관에서는 일부 입자가 벽 밖으로 보일 수 있다. 내강 메시 충돌은 계산하지 않는다.
- **투명 Points:** 입자 사이 깊이 정렬을 하지 않는다. 개별 선택은 InstancedMesh 종류(`selectable`)만 된다.
- **Hero와 배경 겹침:** 배경 입자와 Hero가 같은 공간에서 겹칠 수 있다(충돌 없음).
- **캐시 범위**
  - Sandbox Scene Manager·스트리밍만 캐시를 쓴다. Play·Explorer의 Anatomy Manager는 기존 로더 그대로다(05-A에서 통합 검토).
  - 로딩 취소는 결과를 버리는 방식이다. 네트워크는 끝까지 내려받는다.
  - 캐시 예산은 파일 크기 기준이다. GPU 메모리 사용량은 측정하지 않았다.
- **LOD:** 실제 LOD 파일은 body-skin 1종뿐이다. 다른 모델은 LOD0만 있다.
- **Auto 품질의 한계:** GPU가 느리고 간격이 고르면 외부 제한과 구별하지 못할 수 있다. 사용자가 직접 품질을 고를 수 있다.
- **화면 밖 갱신:** 개념 장면(호르몬) 입자는 화면에 없을 때도 갱신된다. 갱신 비용은 측정값 1 ms 미만이다.
- **재현되지 않은 관찰 1건:** iframe 안에서 혈역학을 연속 진행한 시험에서 완료 시 배경 입자가 0개로 기록됐다. 같은 진행을 직접 다시 하면 584개로 정상이었다. 원인은 확인하지 못했다.
- **측정 한계**
  - 화면 FPS: 앱 창이 30 FPS로 묶이고 숨겨지면 멈춘다.
  - 실제 모바일 기기, Pages 네트워크 로딩, Draco·Meshopt·KTX2 비교는 **NOT TESTED**다.
- **실제 Pages 확인:** 커밋 전이라 하위 경로 복사본으로만 확인했다.

## 17. 전신 해부학 구축을 위한 기술적 준비 상태
- 11개 계통으로 확장할 수 있는지 확인한 것
  - 매니페스트가 계통 ID 11개를 쓴다. 지금 배포 가능한 자산은 계통별로 0~14개다.
    - 심혈관 14, 외피 4(LOD 포함), 내분비 3, 호흡 3, 신경 2, 골격·근육·소화·비뇨 각 1, 림프·생식 0
  - 스트리밍은 계통·구조·규모·LOD 그룹으로 고를 수 있다.
  - 모델이 없는 구조도 질의 결과가 빈 목록일 뿐 오류가 나지 않는다.
- 해부학 개념 ID와 3D 자산 ID 분리
  - 매니페스트 `anatomical_ids` ↔ `asset_id`, 다대다
  - LOD는 같은 논리 ID로 등록된다.
- 규모 구분(body / organ / tissue / cell / molecule)
  - 매니페스트 `scale_level`에 있다. 현재 자산은 body 4, organ 17, tissue 3이다.
  - 세포·분자 수준은 입자 종류(적혈구·백혈구·분자)로 표현할 수 있다. 모델 파일은 아직 없다.
- 좌표계: 출처별(`bp3d`, `z-anatomy-aligned`, `concept`)로 매니페스트에 적는다. 서로 다른 인체를 합치지 않는다.
- 자원: 지연 로딩·캐시 예산·LOD·인스턴싱으로 전신 모델을 한 번에 불러오지 않는 구조가 준비되었다.
- 아직 없는 것(05-A 이후)
  - 전신 해부학 DB(구조 등록 ≠ 모델 확보), Uberon ID, 관계 데이터
  - Play·Explorer의 캐시·스트리밍 통합
  - 다른 모델의 LOD
  - 계통별 로딩 UI(Atlas)

## 18. STEP 05-A 진행 가능 여부
**진행 가능하다.**
- 05-A(전신 해부학 데이터베이스)가 쓸 기반이 준비됐다.
  - 매니페스트 형식(계통·구조·규모·LOD·라이선스·좌표계)
  - 해부학 ID와 자산 ID 분리
  - 지연 로딩·캐시·LOD 엔진
  - 대량 객체를 위한 입자층
- 05-A 전에 정할 것
  1. 해부학 DB를 매니페스트와 어떻게 이을지: 구조 레지스트리 확장(`structures.json` 원본 `*.src.json`) ↔ `manifest.json`
  2. Play·Explorer도 캐시·스트리밍을 쓰게 할지(Anatomy Manager 통합)
  3. HRA 모델을 받을 때 압축(Draco/Meshopt)을 쓸지: 파일 크기와 디코딩 시간을 실제로 재고 정한다.
  4. 실제 모바일 기기에서 FPS 측정 일정
