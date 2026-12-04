# CLAUDE.md — NURSE FLOW 3D 개발 원칙

## 프로젝트
**최종 목표 (2026-11-29 개정):** 범용 실시간 3D 인체 해부학·생리학 학습 플랫폼.
- 간호학·해부학·생리학·병태생리학·약리학의 어떤 문제든 같은 인체 모델과 공통 엔진으로 콘텐츠를 만든다.
- 11개 계통 전신 해부학 데이터베이스를 구축한다. 규모는 전신 → 장기 → 조직 → 세포 → 분자다.
- 로드맵은 `docs/development/ROADMAP.md`, 계통별 모델 현황은 `docs/development/ANATOMY_COVERAGE.md`에 있다.

지금 형태는 실시간 3D 인체 모델에서 기전을 타이핑과 시각적 이동으로 학습하는 웹게임이다.
GitHub Pages 정적 사이트(webgame-kr/anatomy-flow)로 운영하며, 백엔드·DB·유료 API는 쓰지 않는다.
현재 단계는 STEP 06-C(실제 해부학 통합·한글 용어 병합)와 07-A(디자인 통합), 07-B(Scientific Immersion 통합 디자인·사용성·평가 설정), STEP 07 FINAL(기전별 HUD·병렬 불러오기·이어하기·복습 이력·확장성 시험)까지 끝났다. STEP 08(약리학·미생물학 콘텐츠, 강의자료 기준)도 끝났다(`docs/development/STEP_08_PHARMACOLOGY_MICROBIOLOGY_REPORT.md`). STEP 08-R(기전 우선 FLOW, R1~R3)은 사용자 평가 대기다(`docs/development/step08r/STEP_08R_REPORT.md`). STEP 08 REBUILD(R1~R3: 항균제 FLOW 3개·기전 혼합 검사기·계층 탐색)도 사용자 검토 대기다(`docs/development/step08rebuild/STEP_08_REBUILD_REPORT.md`). UI·엔진은 안정적으로 유지한다. 보고서는 `docs/development/STEP_04A_REPORT.md`, `docs/development/STEP_04B_REPORT.md`, `docs/development/STEP_04B_ASSET_UPGRADE_REPORT.md`, `docs/development/STEP_04C_REPORT.md`, `docs/development/STEP_04D_REPORT.md`, `docs/development/STEP_05A_REPORT.md`, `docs/development/STEP_05B_REPORT.md`, `docs/development/STEP_05C_REPORT.md`, `docs/development/TEXTBOOK_BASED_MEDICAL_VALIDATION_REPORT.md`, `docs/development/STEP_05D_REPORT.md`, `docs/development/STEP_05E_REPORT.md`, `docs/development/STEP_05F_REPORT.md`, `docs/development/STEP_05G_REPORT.md`, `docs/development/STEP_06_REPORT.md`, `docs/development/STEP_06B_REPORT.md`, `docs/development/STEP_07_REPORT.md`, `docs/development/INTEGRATED_ANATOMY_UIUX_REPORT.md`다. 학습자 화면은 `play.html`이다. 엔진 구조는 `docs/ARCHITECTURE.md`, 사용법은 README의 "STEP 02 엔진", "STEP 03-B Anatomy Explorer", "STEP 03-C 이동 엔진"에 있다. 이동 데이터 형식은 `docs/development/MOTION_DATA_SPEC.md`에 있다.

## 아키텍처 원칙
- **실시간 3D 전용:** Three.js 0.160.0(WebGL)만 쓴다. 2D SVG 엔진은 쓰지 않는다(기록은 태그 `v0.1-svg`).
- **역할 분리**
  - Python(`py/`)은 게임 로직과 상태를 맡는다. Three.js와 DOM에 의존하지 않는다.
  - JavaScript(`js/`)는 렌더링, 입력, 저장을 맡는다. 게임 규칙을 JS에 복제하지 않는다.
- **Three.js 객체 (STEP 02):** 조작할 수 있는 모든 객체는 `object-registry.js`에 고유 ID로 등록한다.
  - 기본 도형과 그룹은 `object-manager.js`가 만든다. GLB는 `scene-manager.addModel` → `registry.registerModel`로 등록한다.
  - 객체를 지울 때는 `registry.unregister`를 쓴다. 이때 `resource-tracker`가 참조 수가 0인 리소스만 dispose한다.
  - 재질 변경은 반드시 `material-controller`로 한다. Mesh의 material을 직접 바꾸면 공유 재질이 오염된다.
  - 층(상태 색·투명도 / 강조 / 격리·고스트 / 단면)을 섞지 않는다.
- **상태의 기준:** 렌더링 상태의 기준은 JS 레지스트리다. Python에는 `registry.snapshot()`(id, type, visible, parent)만 보낸다. 예외는 STEP 01 `step01` 장면의 `sandbox3d.py`다.
- **같은 역할 모듈 확장:** 같은 역할의 모듈이 이미 있으면 새로 만들지 말고 확장한다. 요구서의 `renderer.js`는 `viewport.js`가, `python-bridge`는 `py-client` + `python-bridge.js`가 맡는다.
- **Python 호출:** Pyodide는 Web Worker에서 돈다. 호출은 메시지 + Promise(`py-client.js`)로 하고 이벤트 때만 부른다. 렌더링 프레임마다 부르지 않는다.
- **명령 형식:**
  - STEP 01(`sandbox3d`): `{id, op: clear|create|update|remove}`
  - STEP 02(`scene_commands`): `{action, target, value, duration}`. action은 set_position, set_rotation, set_scale, set_color, set_visibility, set_opacity, highlight, camera_focus, camera_overview, scene_change.
  - 반환값은 `{ok, commands, errors, message}`다.
  - Python과 JS가 각각 검증한다. 잘못된 명령은 로그만 남기고 다음 명령을 계속 실행한다.
  - 이동처럼 시간이 걸리는 변화는 목표값과 `duration`만 보내고, 프레임 보간은 JS가 한다.
- **좌표·단위:** 좌표는 `[x, y, z]`이고 Y가 위쪽이다. 회전은 도, 시간은 ms다.
- **콘텐츠 분리:** 그래픽 엔진에 의료 콘텐츠를 하드코딩하지 않는다. 콘텐츠는 `content/`(JSON), 모델은 `models/`(GLB)에 둔다.
- **미리 만들지 않기:** 지금 단계에 필요 없는 기능은 만들지 않는다. 다만 GLB, 3D 경로, 카메라 추적, 애니메이션, 단면 관찰을 붙일 자리는 남겨 둔다.

## Python 코딩 규칙 (학생 프로젝트 · 수업 범위)
- 사용하는 것:
  - 자료형과 제어문: 리스트, 딕셔너리, 튜플, 셋, if/elif/else, for/while
  - 함수와 모듈: def/return, 기본값 인자, import(sys, math, random), `global`
  - 문자열: `.format()`, `split`/`join`
- 사용하지 않는 것: class, try/except, 재귀, enumerate, zip, `sorted(key=)`, 딕셔너리 컴프리헨션, 타입 힌트, 데코레이터, 외부 라이브러리.
- 오류는 예외 대신 검사(`in`, `dict.get`, `type(x) == list`)로 처리하고 `fail(메시지)`를 돌려준다.
- 수업 자료(1~12장)에 없는 모듈·함수는 쓰지 않는다(`unicodedata`, `ord`/`chr` 포함). 유니코드 정규화(NFKC)는 `js/python/py-client.js`가 Python에 넘기기 전에 한다. `typing_engine.to_half`는 대응표로 전각 → 반각만 바꾼다.
- 상태를 밖으로 보낼 때는 복사본을 만든다. 리스트를 그대로 넘기지 않는다.
- 주석은 짧은 한국어로 쓴다.

## 라이브러리 버전
- Three.js: `sandbox.html`·`explorer.html`·`play.html` importmap → `three@0.160.0`
- Pyodide: `js/python/py-client.js` → `PYODIDE_VERSION = '0.26.4'`
- 버전을 올릴 때는 Sandbox 전체 검증(README의 확인 목록)을 다시 한다.
- Python 파일을 추가하면 `py-client.js`의 `PY_FILES`와 `py-worker.js`의 `ALLOWED`를 함께 고친다.

## 테스트
- Python을 바꾸면 `tests/test_sandbox3d.py`, `tests/test_scene_commands.py`, `tests/test_engine.py`가 모두 통과해야 한다.
- STEP 02 화면 검증은 README "STEP 02 엔진"의 장면 A~D로 한다. 장면을 오가며 Debug 오버레이와 Status Bar의 GPU geo/tex 수가 늘어나지 않는지 본다.
- 테스트 결과는 실제로 실행한 것만 PASS로 적는다. FPS와 로딩 시간은 측정값만 적는다.
- 화면을 바꾸면 로컬 서버에서 Sandbox를 확인한다. 확인할 것:
  - 회전과 확대
  - Python 명령 적용
  - 초기화
  - `?simulate=nopython`, `?simulate=nowebgl` 안내
  - 콘솔 오류

## 배포와 저작권
- 모든 경로는 상대 경로로 쓴다. Worker와 Python 경로는 `import.meta.url` 기준이다(GitHub Pages 하위 경로 대응).
- `main`에 푸시하면 Pages에 배포된다.
- 수업 강의자료와 전공 교재는 `references/`(gitignore)에만 둔다. 절대 커밋하지 않는다.
- 3D 모델은 라이선스를 확인한 것만 커밋한다.

## 자료·자산 관리 (2026-11-27 추가)
- **폴더 역할**
  - `assets/`: 배포용 최적화 자산
  - `raw-models/`: 원본 모델(Git 제외)
  - `references/`: 강의·교재(Git 제외)
  - `content/<계통>/`: 콘텐츠 JSON
  - `tools/blender/`: 모델 처리
  - 자세한 내용은 `docs/development/MATERIALS_INVENTORY.md`에 있다.
- **기존 경로 유지:** 엔진 경로(`py/`, `js/`, `css/`)는 바꾸지 않는다. (2026-11-30 사용자 결정) 첫 주소 `index.html`은 홈, Sandbox는 `sandbox.html`이다. 예전 `index.html?scene=`·`?simulate=`는 `sandbox.html`로 넘어가므로 이 전환을 없애지 않는다. `py/`가 목표 구조의 `python/` 역할을 한다.
- **원본 보존:** `raw-models/` 원본은 수정하지 않는다. 처리 결과는 `tools/out/`에서 검수한 뒤 `assets/anatomy/<계통>/`에 새 파일로 둔다.
- **자산 등록:** 외부 자산은 쓰기 전에 `docs/references/asset_registry.csv`에 등록한다. 모르는 값은 `UNKNOWN` 또는 `PENDING`으로 적고 추측하지 않는다.
- **공개 배포 조건:** 라이선스를 확인해 `verification_status`가 확인되었고, `assets/licenses/`에 출처 표기를 남긴 자산만 커밋하고 배포한다.
  - NC(비상업) 조건 자산(DamagedHelmet 등)은 공개 배포하지 않는다.
  - SA(Z-Anatomy) 조건 자산은 쓰기 전에 사용자와 상의한다.
- **Git 조작:** 커밋, 푸시, Git 기록 삭제는 사용자 확인 없이 하지 않는다.
- **배포 전 점검:** Pages 배포본에 `references/`, `raw-models/`, `assets/test-models/`가 들어가지 않았는지 `git ls-files`로 확인한다.
- **Blender:** 5.3.0이 `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`에 있다. 스크립트는 `--background --factory-startup --python`으로 실행한다.

## 범위 밖 (STEP 02까지)
실제 혈액순환·소화 과정, 3D 곡선 경로 이동, 타이핑 게임 진행, 심장 수축·판막, 대규모 의료 모델 변환, FLOW Studio 에디터, 학습 기록 분석, 로그인, 멀티플레이.
단면(clipping)은 표면 Mesh를 자를 뿐이다. 원본에 없는 내부 구조(판막, 심방, 심실 등)를 만들어 내지 않는다. 그런 구조가 필요하면 검증된 모델을 쓴다.

## 해부학 자산 파이프라인 (STEP 03-A, 2026-11-28)
- **도구 위치:** `tools/asset-processing/`(검색·조사·계획·추출·등록)과 `tools/blender/bp3d_to_glb.py`(변환). 문서는 `docs/development/bp3d/ANATOMY_PIPELINE.md`에 있다.
- **수업 범위 밖:** 이 도구들은 개발 도구라 zipfile, json, csv, argparse, pathlib, hashlib, bpy를 쓴다. 게임 로직 `py/`의 문법 제한(강의 범위)은 그대로 지킨다. 둘을 섞지 않는다.
- **OBJ 찾기:** OBJ 파일명은 element file ID(`FJ…`)다. FMA ID나 BP ID로 OBJ를 찾지 않는다. COMPOUND는 `*_element_parts.txt`로 풀고, IS-A와 PART-OF 트리는 병합하지 않는다.
  - (STEP 04-B+) 사양의 파트마다 트리를 고를 수 있다(`"tree": "isa"`). PART-OF 개념이 하위 가지 전체를 담으면(예: 팔머리동맥 93 element) IS-A 단일 element를 쓴다.
  - 검색은 `bp3d_catalog.py find`(동의어·FMA·FJ·OBJ 머리글). 이름 검색 0건이 모델 없음은 아니다(예: 힘줄끈은 방실판막 첨판 element 안에 있다). `matched_by`와 형상을 확인한다.
- **좌표:** 장기별 중심 정렬과 크기 정규화를 하지 않는다.
  - OBJ는 `forward_axis=Y, up_axis=Z`로 축 변환 없이 불러온다(자체 검사 있음).
  - mm→m는 모든 메시에 같은 배율로 적용한다.
  - 축 변환은 glTF `export_yup`에서 한 번만 한다.
  - 결과: glTF (x, y, z) = (X, Z, −Y) × 0.001, +X = 환자 왼쪽, +Y = 위, +Z = 앞
- **변환 단위:** 한 element는 한 파트에만 넣는다(`bp3d_build.py plan`이 겹침을 검사). 원본 concept 이름이 내용과 다르면 element 이름 필터(`rest_of` + `keywords`)를 쓰고, 그 사실을 사양의 `note`에 남긴다.
- **원본에 없는 구조:** 도형으로 만들어 실제 해부학 모델처럼 표시하지 않는다(현재 없음: 심실중격 독립 메시, 전도계, 폐 실질, 목동맥 갈림 부위, 척수 전체). 통합 심실 벽은 IS-A FJ2428로 있다(`heart-v2.glb`).
- **결과물 관리:** 결과 GLB마다 `*.meta.json`을 두고 `asset_registry.csv` 행을 남긴다(`bp3d_build.py register`). `verification_status`에 의학적 검증 여부를 정직하게 적는다.
- **출처 표기:** BodyParts3D 파생 모델은 CC BY 4.0이다. 해당 장면의 `credits`로 화면에 출처를 표시하고, 수정 내역은 `assets/licenses/bodyparts3d.md`에 적는다.
- **Z-Anatomy (STEP 04-B+, 사용자 허용):** 객체마다 라이선스를 확인하고 CC BY-SA 4.0 파생물은 **별도 GLB**로 둔다(BodyParts3D 메시와 합치지 않음).
  - NC 모델(Inner Ear, Kidney by Lissie Cowley)과 출처 불명 모델("White matter" 계열, 척수 포함)은 쓰지 않는다.
  - BLEND는 항상 `--disable-autoexec`로 연다. 좌표는 BodyParts3D와 같지 않다: 측정한 평행 이동 T = (+0.0013, +0.0975, +0.0643) m(Blender Z-up)를 빼서 맞춘다.
  - 출처 표기는 `assets/licenses/z-anatomy.md`, 장면 `credits`에 CC-BY-SA를 적는다.

## 해부학 Explorer (STEP 03-B, 2026-11-28)
- **화면 분리:** `explorer.html`은 사용자용, `sandbox.html`은 개발자 Sandbox다. 공유 엔진 모듈(`js/engine/`)은 확장만 하고 Sandbox 동작을 깨지 않는다.
- **해부학 레지스트리**(`js/anatomy/anatomy-registry.js`)
  - 구조와 Mesh는 `"asset:node"` 이름으로 명시적으로 연결한다. Three.js UUID를 쓰지 않는다.
  - 렌더링 상태를 저장하지 않는다. 그 기준은 엔진 레지스트리와 material-controller다.
- **데이터 원본:** `structures.json`과 `anchors.json`은 직접 고치지 않는다. 원본은 `tools/asset-processing/anatomy/*.src.json`이고, `anatomy_data.py`로 다시 만든다.
- **레이어:** 레이어 숨김과 구조별 숨김은 따로 저장한다. 상위 레이어를 다시 켜도 개별 상태가 유지되어야 한다.
- **Anchor:**
  - 대상 Object의 로컬 좌표로 저장한다. 장면 좌표는 필요할 때 계산한다.
  - `verification_status`에 출처를 적는다(GEOMETRY_DERIVED, MANUAL, EDITED).
  - 해부학적으로 검증했다고 표시하지 않는다.
- **Python:** target에 anatomical_id를 쓸 수 있고, JS `resolve` 훅이 Mesh ID로 바꾼다. 스냅샷에는 구조와 Anchor의 id·상태만 보낸다.

## 이동 엔진 (STEP 03-C, 2026-11-28)
- **모듈 위치:** `js/motion/`. Sandbox와 Explorer는 `motion-kit.js`로 같은 방식으로 조립한다. 같은 역할 모듈을 새로 만들지 말고 여기서 확장한다.
- **좌표:**
  - 곡선은 장면 좌표로 계산한다.
  - 점은 `anchor_id`, `object_local`, `scene` 중 자기 좌표계를 적는다.
  - 참조 객체가 움직이면 다음 프레임에 캐시를 다시 만든다.
  - GLB의 축·단위 변환을 다시 적용하지 않는다.
- **이동:**
  - 진행은 거리(m) 단위로 한다. 위치·방향은 `getPointAt`/`getTangentAt`(호 길이)로 얻는다.
  - 기존 렌더링 루프의 `kit.tick(dt)`에서만 움직인다. 별도 루프를 만들지 않는다.
- **Checkpoint:**
  - 프레임 구간 교차로 감지한다(건너뛰지 않음).
  - 이벤트는 (Checkpoint, 바퀴, 방향)마다 한 번만 낸다.
  - 다시 활성화되는 조건(새 바퀴, reset, set_path, 경로 전환)을 바꾸면 `tests/motion-tests.js`도 고친다.
- **Actor:**
  - 레지스트리 type `actor`로 등록한다.
  - 모델별 Geometry와 상태별 Material을 공유한다.
  - 재질을 바꿀 때는 `materials.setBaseMaterial`을 쓴다.
- **명령과 결과:**
  - 이동 명령은 Python(`scene_commands.MOTION`)과 JS(`motion-commands.js`)가 각각 검사한다.
  - 결과는 arrived, completed, cancelled, failed 중 하나다.
  - 장면 전환·초기화 때 `motion.cancelAll()`이 session을 올린다. Python Bridge는 호출 뒤 session이 바뀌면 명령을 버린다.
- **해부학 경로:**
  - Anchor 정점 평균을 이은 경로는 `APPROXIMATE`로 적는다.
  - 기하 검사(ray parity)는 근거일 뿐 검증이 아니다.
  - 원본에 없는 구조를 임의 좌표로 이어 정확한 혈류 경로라고 표시하지 않는다.
- **노출 범위:** 해부학 이동 시험 데이터와 편집기는 Explorer 개발자 모드에서만 불러온다.
- **테스트:**
  - 이동 엔진을 바꾸면 `tests/motion-tests.html`(브라우저, 28개)과 `python tests/test_motion_commands.py`를 실행한다.
  - Worker 파일을 바꾸면 `py-client.js`의 `WORKER_VERSION`을 올린다.

## 학습 게임 (STEP 03-D, 2026-11-28)
- **규칙은 Python에만:** 정답 판정, 다음 노드, 분기 조건, 순환, 완료, 기록 계산은 `py/`(`lesson.py` → `game.py`, `flow_engine.py`, `record_engine.py`)가 한다. JS(`js/play/`)에 학습 규칙을 복제하지 않는다.
- **이동과 진행 분리:**
  - 정답이면 Python은 `moving` 상태가 되고 이동 명령만 돌려준다.
  - JS가 이동을 끝내고 `lesson.arrived(status)`를 불러야 진행한다.
  - 이동이 실패하거나 취소되면 진행하지 않는다. 재시도(`retry`)나 마지막 정상 위치 복구(`recover`)를 한다.
- **상태 머신:** `js/play/gameplay-state.js`의 표에 상태별 허용 입력과 전이가 있다. 새 동작을 추가하면 이 표를 먼저 고친다.
- **세션:**
  - 시작, 재시작, 콘텐츠 변경 때 `session.newSession()`을 부르고 `motion.cancelAll()`을 실행한다.
  - Python 응답과 이동 결과는 보낸 때의 세션 번호가 같을 때만 반영한다.
- **콘텐츠:**
  - `content/lessons/`는 version 2 형식이다(`docs/FLOW_SPEC_v0.1.md` 6장).
  - 좌표를 적지 않고 anatomical_id, anchor_id, checkpoint_id, path_id로 잇는다.
  - 3D 경로가 없는 구간은 `transition_type: "jump"`와 `verification_status: "PENDING"`으로 적는다.
  - 상대정맥과 하대정맥은 서로 다른 유입 경로(분기)로 두고, 순서대로 이어 붙이지 않는다.
- **정답:**
  - 비슷한 말을 자동으로 정답 처리하지 않는다. 동의어·약어는 `accepted_answers`에 적은 것만 허용한다.
  - 띄어쓰기 무시는 콘텐츠의 `options.ignore_spaces`로 정한다.
- **정답 노출:** 암기·추론 모드에서 이름을 보여 줄지는 `learning-mode.js`의 `canShowName`으로만 정한다(라벨, 진행 목록, Hover, 질문 모두).
- **산소화 색:** 교육용 구분이다. 혈액이 파란색이 된다고 설명하지 않는다.
- **Worker:** Python 파일이나 허용 함수를 추가하면 `py-client.js`의 `PY_FILES`·`WORKER_VERSION`과 `py-worker.js`의 `ALLOWED`를 함께 고친다.

## 간호학 자료 분석 (STEP 04-A 사전 분석, 2026-11-28)
- **콘텐츠 작성 전 확인할 문서:** 학습 콘텐츠나 기전을 새로 만들거나 고치기 전에 `references/nursing/analysis/`의 문서를 먼저 읽는다.
  - `NURSING_REFERENCE_INDEX.md`: 자료 목록과 주제별 근거 쪽
  - `CARDIOVASCULAR_CONTENT_AUDIT.md`: 혈액순환 콘텐츠 검증 결과와 수정 목록
  - `PHYSIOLOGY_MECHANISM_DATABASE.json`: 기전 데이터의 기준. 같은 내용의 `.md`도 있다.
  - `STEP_04_REQUIREMENTS.md`: STEP 04-A~D 요구사항
  - `MISSING_MATERIALS.md`: 확인하지 못한 자료와 내용
- **기준 자료의 우선순위:** 교재와 교수님 강의자료가 우선이다. 자료에서 확인되지 않는 내용은 "미확인"으로 적고, 단정해서 쓰지 않는다.
- **공개 금지:** `references/`(분석 문서와 `_text/` 추출본 포함)는 Git에서 제외된다. 강의 문장이나 상세 추출 내용을 공개 문서(`docs/`, `content/`, 커밋 메시지)에 옮기지 않는다. 공개 문서에는 쪽 번호와 일치 여부만 적는다.
- **검증 상태의 범위:** 강의자료와 대조한 것은 용어와 설명의 근거일 뿐이다. 3D 경로의 해부학적 검증(VERIFIED)으로 올리지 않는다.

## 해부학 정확도와 다중 스케일 (STEP 04-A, 2026-11-28)
- **경로 상태:** `PENDING`, `APPROXIMATE`, `GEOMETRY_CHECKED`, `ANATOMY_REVIEWED`, `CONCEPTUAL`(+ `TEST_PATH`). 정의는 `docs/development/MOTION_DATA_SPEC.md` 2장에 있다.
  - GEOMETRY_CHECKED는 기하 검사 결과로만 올린다.
  - ANATOMY_REVIEWED는 사람(전공자 검토)만 올린다. 기하 검사나 강의 대조로 올리지 않는다.
  - 점을 편집하면 path-engine이 자동으로 APPROXIMATE로 내린다. 이 동작을 없애지 않는다.
- **경로 만들기:** 혈관은 `js/motion/centerline-tracer.js`(단면 중심선), 판막은 중심 ±6~8 mm Waypoint로 만든다. 만든 뒤 `checkPathGeometryAsync`로 검사하고, 결과를 `geometry_check`에 저장한다. 메시 밖 표본이 있으면 잘라내거나 고치고, 이유를 `notes`에 적는다.
- **기하 검사:** `checkPathGeometryAsync`(삼각형 격자 색인, 8 ms 단위로 나눠 실행, 캐시)만 쓴다. 동기 `checkPathGeometry`는 없앴다. 화면을 멈추는 검사를 다시 만들지 않는다.
- **이전 경로:** `paths.v1-approx.json`은 비교용 기록이다. 게임에서 불러오지 않는다.
- **다중 스케일:** `js/scale/scale-manager.js`
  - 장면을 바꿀 때 Actor를 새로 만들지 않는다. 같은 Actor를 옮기고 표시 크기만 바꾼다.
  - 학습 상태는 Python에 있다. 스케일 관리자는 학습 규칙을 모른다.
  - 콘텐츠는 Edge `transition_type: "scene"`과 `scale`로 연결한다(FLOW_SPEC 6장).
- **개념 장면:** `content/micro/*.json`
  - 해부 모델이 없는 구조는 이렇게 만들고 `CONCEPTUAL`과 화면 배지로 표시한다. 실제 해부학 모델이라고 쓰지 않는다.
  - 암기·추론 모드에서 정답이 드러나지 않게 라벨에 다음 노드 이름을 쓰지 않는다.
- **명령 묶음:** command-runner에서 `wait` 명령이 cancelled면 나머지를 실행하지 않는다. 이동 뒤 전환이 따로 실행되면 학습 상태와 화면이 어긋난다.
- **일시정지:** `motion.pauseAll()` 중에 시작된 이동은 멈춘 채로 시작한다(gameHold). `cancelAll()`이 이를 푼다.
- **단면:** clipping-controller는 기본으로 `actor` type을 자르지 않는다. Play 보기 모드(`engine.setViewMode`)는 바꿀 때마다 `clipping.reset()`으로 재질을 되돌린다.
- **테스트:** 이동·명령을 바꾸면 `tests/motion-tests.html`(33개), `python tests/test_motion_commands.py`(37개), `python tests/test_lesson.py`(63개)를 실행한다.

## 애니메이션 엔진 (STEP 04-B, 2026-11-28)
- **모듈 위치:** `js/animation/`. Sandbox(main.js)와 Play(play-engine.js)는 `animation-kit.js`로 같은 방식으로 조립한다. 같은 역할 모듈을 새로 만들지 말고 여기서 확장한다.
  - `animation-manager.js`: 재생 (transform, morph, clip, material, visibility, deform, procedural)
  - `animation-timeline.js`: 순차·병렬·지연·반복·조건·marker
  - `morph-controller.js`, `deformation-controller.js`, `visual-state.js`(판막·혈관 상태), `model-transition.js`, `concept-model-builder.js`, `animation-commands.js`, `animation-editor.js`
  - 재질 애니메이션은 material-controller 상태 층을 쓴다(`getState`/`setState`). 별도 재질 모듈을 만들지 않았다.
- **렌더링 루프:** `kit.tick(dt)`만 기존 루프에서 부른다(경로·이동보다 먼저). requestAnimationFrame을 따로 만들지 않는다. dt는 0.25초로 자른다.
- **GLB 클립:** scene-manager `model` 이벤트가 클립을 넘긴다. 모델마다 AnimationMixer는 하나이며, 시간은 직접 맞춘다(일시정지·구간 이동·역방향). 장면을 내릴 때 `kit.unload()`가 Mixer를 해제한다. 데이터만 다시 불러올 때(`apply`)는 Mixer를 남긴다.
- **역할:** Python이 언제 무엇을 재생할지 정한다(Edge `timeline_id`, 노드 `visual_state`). JS는 프레임 보간만 한다. Python을 프레임마다 부르지 않는다.
- **Blocking:** 학습 진행에 필요한 애니메이션은 Edge `timeline_id`로 이동 명령과 같은 묶음에 넣는다(motion_link). 끝나야 `lesson.arrived`가 불린다. 실패·취소면 진행하지 않는다. 노드 도착 이벤트(scene event)는 Python이 이미 진행한 뒤에 실행되므로, 필수 애니메이션을 거기에 넣지 않는다.
- **Non-blocking:** 끝나지 않는 장식은 타임라인 `wait:false`나 parallel 이벤트로 둔다. 같은 animation_id를 다시 재생하면 이전 재생이 끝나므로 쌓이지 않는다.
- **판막·실제 모델:**
  - 기존 `heart.glb`(Play·Explorer) 판막은 리깅이 없어 움직이지 않는다. 상태 색(`indicators`)으로만 표시하고, 실제 개폐 모습이라고 설명하지 않는다.
  - (STEP 04-B+) `heart-v2-valves-rig.glb`는 첨판별 경첩 회전 Shape Key(교육용 근사, Sandbox HV)다. 실제 첨판 변형이라고 설명하지 않는다.
  - 판막 개폐 형태와 심실 수축은 개념 모델(`content/animations/cardiac-concept.json`, CONCEPTUAL)에서만 보여 준다.
- **닫힌 판막 통과 금지:** 타임라인 command 단계의 `through`에 구조를 적으면, 그 구조가 OPEN이 아닐 때 실행하지 않고 실패한다. 판막을 지나는 이동에는 반드시 `through`를 적는다.
- **변형과 경로:**
  - object_local Anchor·경로 점은 Morph 변형을 따라가지 않는다. 따라가야 하면 `space: 'mesh_vertex'` 점을 쓴다.
  - 혈관 변형은 `deformation-controller`로 반지름만 바꾼다. 객체 전체 Scale로 수축을 표현하지 않는다.
- **자유 관찰 (Play `cycle-panel.js`):** Python을 부르지 않는다. 관찰 중에는 입력을 막는다. 끝내면 `engine.applyPhaseEnd`로 학습 단계 모양으로 되돌린다. 암기·추론 모드에서는 관찰 중 단계 이름(정답)을 숨긴다.
- **개념 모델 데이터:** `content/animations/*.json`과 심장주기 콘텐츠는 `tools/content/make_*.py`로 만든다. 직접 고치지 말고 생성기를 고친 뒤 다시 만든다.
- **리소스:** resource-tracker는 SkinnedMesh의 Skeleton(boneTexture)도 해제한다. 장면 전환 뒤 GPU geo/tex 수가 늘지 않는지 Sandbox AA↔A로 확인한다.
- **테스트:**
  - `tests/animation-tests.html` (26개)
  - `python tests/test_cardiac_cycle.py` (27개)
  - 이동·Play를 건드렸으면 motion-tests(32), test_lesson(63)도 실행한다.
  - Worker 파일을 바꾸면 `WORKER_VERSION`을 올린다(현재 04d-1).

## STEP 04 방향
1. (완료: STEP 03-A~D) 해부학 모델, 레지스트리, Anchor, 이동 엔진, 학습 게임
2. (진행: STEP 04-A) 내강 중심선 경로(GEOMETRY_CHECKED 9개), 폐·조직 모세혈관 개념 장면을 만들었다. STEP 04-B+에서 나머지 폐정맥·대동맥 가지·팔다리 혈관 경로 13개(GEOMETRY_CHECKED 9, APPROXIMATE 4)를 더했다. 남은 것은 전공자 경로 검토다. 세부 요구사항은 `references/nursing/analysis/STEP_04_REQUIREMENTS.md`에 있다(로컬 전용).
3. (진행: STEP 04-B) 범용 애니메이션 엔진과 심장주기 개념 모델을 만들었다. STEP 04-B+에서 BodyParts3D 파생 판막 리깅·심실 벽 영역 모델(교육용 근사)을 Sandbox HV에 만들었다. Play 학습 화면 연결은 아직이다.
   - (완료: STEP 04-C) 생리 상태·계산·인과·되먹임 엔진과 콘텐츠 3개(혈역학, 압력수용체 반사, RAAS).
   - (완료: STEP 04-D) 입자 엔진(InstancedMesh·Points, Emitter, Object Pool), 에셋 매니페스트·캐시·스트리밍·LOD, 그래픽 품질, 성능 모니터.
   - (완료: STEP 05-A) 전신 해부학 Registry(17,419 개념, 관계 38,414), 검색, Coverage Dashboard, Requirement Resolver, 대표 장기·Z-Anatomy 폐엽 연결.
   - (완료: STEP 05-B) 전신 모델 라이브러리(BodyParts3D element 2,229개 + Z-Anatomy 보완 9 패키지, GLB 74개), Explorer 전신 Atlas(11개 계통 레이어·계층 트리·영역 보기).
   - (완료: STEP 05-C) 미세 구조 라이브러리(GLB 152개: 조직·기능 단위·세포 56·세포소기관·막·분자 38), Tissue Assembly System, Explorer 미세 장면, 시험 장면 MTA~MTG.
   - (완료: STEP 05-C+) 교재·강의 기반 검증(근거 DB, 모델 대조·수정).
   - (완료: STEP 05-D) 해부 연결망(관계 2,244, Port·Gate·교환 인터페이스), Python Route Finder, Path Composer, 기전 준비도 검사, 연결망 편집기.
   - (완료: STEP 05-E) 통합 Atlas(검색·정보 패널·가상 해부·단면·분해·경로 재생·병태 비교·퀴즈·홈).
   - (완료: STEP 05-F) 조직 재질·조명·AO·외곽선·단면 마개·시각 Preset·품질 연결, Z-Anatomy 뒤집힌 면 수정, 콩팥 단면 모델, 움직임 시연. 다음은 06(경량 콘텐츠 공장, FLOW Studio는 취소)이다.
4. (개정 2026-11-29) 이후 순서: 04-D 입자·성능 → 05-A 전신 해부학 DB → 05-B 11개 계통 3D 모델 → 05-C 조직·세포·분자 → 05-D 관계·연결 데이터 → 05-E 통합 Atlas → 05-F 그래픽 품질 → 06 FLOW Studio → 07 첫 완성형 콘텐츠 → 08 간호학 확장 → 09 UI/UX → 10 정식 배포. 자세한 내용은 `docs/development/ROADMAP.md`.

## 전신 플랫폼 원칙 (2026-11-29)
- **기존 엔진 보존:** 규칙 엔진, 렌더링, Path·Actor·Animation, Biological State Engine을 다시 쓰지 않고 확장한다. 새 기전은 데이터(JSON)로 더하고 핵심 엔진을 고치지 않는다.
- **등록과 확보 구분:** 모델이 없는 구조도 해부학 DB에 등록한다(`model_status: NONE`). 등록 구조 수와 3D 모델 확보 수를 따로 센다. 모델·콘텐츠가 없는 항목을 완료로 표시하지 않는다.
- **레지스트리 확장:** 기존 Anatomy Registry를 확장한다(Uberon ID, 계통, 관계, 규모, 출처별 모델, 변이). 같은 역할의 레지스트리를 새로 만들지 않는다.
- **모델 출처:** 이미 확보한 것을 먼저 다시 쓴다(BodyParts3D, Z-Anatomy). 다음 후보는 Human Reference Atlas(CC BY 4.0, 남녀 장기)다. NIH 3D 등은 항목마다 라이선스를 확인한다. 조직·세포·분자는 직접 만든 교육용 모델(CONCEPTUAL)로 만들 수 있다.
- **합치지 않기:** 출처마다 좌표계를 따로 등록한다. 다른 인체(남/녀, 다른 출처)나 다른 라이선스의 메시를 한 파일로 합치지 않는다.
- **한꺼번에 하지 않기:** 모든 모델을 한 번에 변환하지 않는다. 계통별로 사양 → 변환 → 검수 → 대장 등록 순서를 지킨다.

## 해부학 자산 확장 (STEP 04-B+, 2026-11-29)
- **버전 관리:** 기존 모델은 바꾸지 않고 새 파일로 만든다(`heart.glb` 그대로, `heart-v2*.glb` 추가). 학습 화면(Play)은 아직 v1을 쓴다.
- **자산 대장:** `bp3d_build.py register` 뒤 `python tools/asset-processing/registry_extend.py`를 실행한다(파이프라인 밖 자산 meta·행, 확장 열). 모르는 값은 UNKNOWN, 검토 전은 NOT_REVIEWED.
- **Blender 내보내기 주의**
  - Blender 5.3은 새 Shape Key 값을 1로 둔다 → `value = 0`. NLA 클립을 내보내면 기본 가중치가 1이 될 수 있어 GLB를 고친다(`zero_weights`).
  - 여러 메시에 걸친 클립은 `export_animation_mode='NLA_TRACKS'`(트랙 이름 = 클립 이름).
  - 작은 메시 수백 개에 Morph를 달면 파일이 커진다 → 한 메시로 합치고 `export_morph_normal=False`.
- **GLB 클립과 상태:** 클립이 끝나면 Mixer가 원래 값으로 되돌린다. 유지해야 하는 상태(판막, 혈관 긴장도)는 `morph` 애니메이션으로 만든다. 클립은 반복 장식에 쓴다.
- **가지 혈관 경로:** `content/anatomy/cardiovascular/paths-branches.json`(지연 로딩 자산을 가리킴). Play가 읽는 `paths.json`에 넣지 않는다. Explorer 개발자 모드가 `requires_assets`를 불러온 뒤 더한다. 만들기: `tools/validation/trace-branch-paths.mjs` → `receive_json.py` → `tools/content/merge_branch_paths.py`.
- **지연 로딩:** `anatomy-manager.ensureAsset`은 불러온 뒤 레이어 표시 상태를 다시 적용한다(꺼진 레이어 자산이 보이지 않게).
- **04-C 준비 데이터:** `content/anatomy/regulation/prep-04c.json`(구조·Anchor·교육용 신호 경로). 게임 로직은 넣지 않는다.
- **테스트:** 자산·데이터를 바꾸면 `python tools/asset-processing/test_asset_upgrade.py`(42개)를 실행한다.

## 생리 상태·인과·되먹임 엔진 (STEP 04-C, 2026-11-29)
- **교육용 단순화 모델:** 실제 환자 반응을 예측하는 임상 시뮬레이터가 아니다. 화면(모니터·그래프·콘텐츠 `verification_note`)에 항상 표시한다. 전문가 검토 전에는 `EXPERT_REVIEWED`로 올리지 않는다.
- **모듈 (`py/`):** `biological_state`(변수·기록) → `formula_engine`(계산) → `causal_engine`(방향 전파) → `feedback_engine`(고리 한 단계씩) → `scenario_engine` → `physiology_commands`(문맥·바인딩·begin/commit/rollback). 명세는 `docs/FLOW_SPEC_v0.1.md` 8장.
- **계산:** 허용 함수만 쓰고 문자열을 실행(eval)하지 않는다. 단위는 자동 변환하지 않는다. MAP는 모드(`pressure_estimate` / `hemodynamic`) 중 하나만 켠다. 계산 오류가 나는 입력은 되돌리고 실패를 돌려준다.
- **인과:** 크기 근거가 없으면 방향(단계)만 전한다. 관계 그래프는 순환 금지(되먹임은 loop로 따로). 같은 방향은 최대 단계, 반대 방향은 `dominant`가 없으면 MIXED. `core` 기전은 자동 포함되지 않으니 명시한다.
- **되먹임:** 무조건 정상화하지 않는다(`limits`). 재귀 없이 물리 시간 순서로 실행하고 총 반복 수를 제한한다.
- **학습 연결:** Edge `physiology.ops`는 `lesson.submit`에서 begin, `arrived`에서 commit, 실패·복구에서 rollback한다. 학습(mechanism) 문맥은 `lesson.physiology`로 바꾸지 못한다. 자유 실험·자동 관찰은 별도 문맥이고 암기·추론 모드에서는 완료 뒤에만 연다. 모니터는 정답 변수(기준값 포함)를 숨긴다.
- **시각 바인딩:** 상태 → 시각 한 방향만(`bindings`). 신호는 `js/physiology/signal-manager.js`(command-runner `signal_emit`)가 기존 Actor·Path로 보여 준다. 신경 경로는 개념 경로이며 실제 주행이라고 쓰지 않는다.
- **데이터:** `content/physiology/cardiovascular-model.json`, `content/animations/physiology-concept.json`, 세 콘텐츠는 `tools/content/make_physiology_*.py`로 만든다. 직접 고치지 말고 생성기를 고친다. 계산 문제의 정답은 엔진으로 만든다.
- **테스트:** `python tests/test_biological_state.py`(34), `test_formula_engine.py`(25), `test_causal_engine.py`(26), `test_feedback_engine.py`(30), `test_physiology_lesson.py`(53), 브라우저 `tests/physiology-tests.html`(21, STEP 04-D에서 입자 바인딩 4개 추가). Play를 건드렸으면 test_lesson(63)·motion-tests(32)·animation-tests(26)도 실행한다.

## 입자·스트리밍·성능 (STEP 04-D, 2026-11-29)
- **Hero와 배경 분리:** 학습·카메라·Checkpoint와 연결된 객체는 Actor(`actor-manager`)로 만든다. 장식용 대량 입자는 `js/particles/`(Registry에 등록하지 않음)로 만든다. 배경 입자를 지우거나 품질을 낮춰도 학습 판정·진행이 바뀌면 안 된다.
- **입자 표현:** 형태 관찰이 필요한 것(적혈구 등)은 InstancedMesh, 멀리서 보는 분자·신호는 Points. 재질·투명도·Morph·뼈대가 다르면 같은 그룹에 넣지 않는다(입자 종류 = 그룹). 배경 적혈구는 Hero와 같은 단면 식으로 분할 수만 줄인다.
- **프레임 규칙:** 입자 상태는 TypedArray 풀에 둔다. 프레임마다 Vector3·배열을 만들지 않는다. 입자 위치를 바꾸면 Bounding Sphere를 갱신한다(Frustum Culling).
- **연출 표시:** 입자 수·움직임은 교육용 연출이다. 실제 세포 수·농도·유체역학·분자 동역학이라고 쓰지 않는다. 내강 모델이 없는 혈관 경로를 검증된 혈류 경로로 올리지 않는다.
- **생리 연결:** 생리 상태는 바인딩 `kind: particles`로 Emitter 발생 배율(`scale`)만 정한다. 입자 수·그래픽 품질은 Python 상태에 넣지 않는다.
- **명령:** `particle_*`, `emitter_*`는 Python `scene_commands.check_particle`과 JS `particle-engine.validate`가 각각 검사한다. Worker 허용 목록에 `scene_commands.set_particles`가 있다.
- **에셋:** 해부학 모델 목록은 `content/assets/manifest.json`(생성기 `tools/content/make_asset_manifest.py`, 대장을 바꾼 뒤 다시 실행). 해부학 ID와 자산 ID를 나눈다. 처음에 모든 모델을 불러오지 않는다(`asset-streaming`). 캐시(`asset-cache`)는 복제본에 Geometry·Material을 공유하고 참조 수로 해제한다.
- **LOD:** 실제로 있는 수준만 쓴다. 자동 감소는 형상에 덜 민감한 맥락 모델에만, 측정(`tools/blender/make_lod.py`: LOD0 표면까지 거리, 노드 이름·원점·경계 상자)한 뒤 쓴다. 혈관·판막·신경·학습 대상에는 쓰지 않는다. 선택·추적·단면·고정(pin) 대상은 고해상도를 유지한다.
- **품질·측정:** 그래픽 품질은 `quality-manager`로만 바꾼다. 측정값은 `performance-monitor`(Sandbox, Play `?perf=1`)와 `tests/perf-bench.html`. 창이 숨겨진 상태의 FPS, 개발 PC의 결과를 모바일 성능으로 보고하지 않는다. GPU 메모리 용량은 측정했다고 쓰지 않는다.
- **장면 데이터:** 입자 시험 장면(PA~PD, PS)은 `tools/content/make_particle_scenes.py`가 만든다(`scenes.json`에는 끝에 덧붙이기만 한다).
- **테스트:** `tests/particle-tests.html`(41), `python tests/test_particle_commands.py`(12), 생리 시각 연결 `tests/physiology-tests.html`(21). Play를 건드렸으면 motion-tests(32)·animation-tests(26)·test_lesson(63)도 실행한다.

## 전신 해부학 DB (STEP 05-A, 2026-11-29)
- **개념 ≠ 모델:** `content/anatomy/registry/`는 해부학 개념 DB다. 3D 모델은 `content/assets/manifest.json`과 `asset_nodes`로만 잇는다. 모델이 없는 구조도 등록하고 삭제하지 않는다. 등록 수와 모델 수를 같게 세지 않는다.
- **만들기 순서 (개발 도구, 수업 범위 밖, `tools/anatomy/`):** `import_bp3d.py` → `import_uberon.py` → `import_hra.py` → `import_z_anatomy.py` → `merge_catalogs.py` → `validate_registry.py` → `build_search_index.py` → `generate_coverage.py` → `resolve_requirements.py` → `make_whole_body_scene.py`. Registry 파일을 직접 고치지 말고 도구·`terms_ko.json`을 고친 뒤 다시 만든다.
- **원본:** `raw-data/`(Uberon human-view, HRA 카탈로그·ASCT+B), `raw-models/`(BodyParts3D, Z-Anatomy)는 Git 제외. 새 외부 데이터를 받기 전에 사용자 승인을 받는다(파일·출처·크기).
- **ID:** 기존 `cv.*`·`reg.*` 유지, 새 ID는 `ana.<영문 슬러그>`, `mappings/id_map.json`이 고정한다. 외부 ID(FMA/UBERON/CL/GO)는 원본에 있는 것만 쓰고 만들지 않는다. ID를 바꾸면 `mappings/legacy.json`(Migration Map)에 남긴다.
- **매핑:** FMA ↔ Uberon은 Uberon 공식 xref만. 이름 유사도로 잇지 않는다. Z-Anatomy 이름 일치는 "후보"다. OBO 조건부 공리(GCI)는 IS_A로 읽지 않는다. HRA ASCT+B 표 경로는 LOCATED_IN(장기 맥락)이며 PART_OF가 아니다.
- **관계:** IS_A(분류)와 PART_OF(부분)를 섞지 않는다. 위치 관계(CONTAINS·LOCATED_IN)를 혈류·신경 이동 경로로 바꾸지 않는다. 경로 완성은 05-D.
- **용어:** `terms_ko.json`은 Claude 초안(AI_DRAFT). 강의 텍스트 출현은 과목별 횟수만 공개 파일에 둔다(원문 금지). 학습 정답 허용은 콘텐츠 `accepted_answers`(`answer_synonyms_ko`)뿐이며 검색 동의어와 다르다.
- **표시:** 확보율에는 분모를 적는다. 100%를 인체 전체 완성의 뜻으로 쓰지 않는다. 전문가 검토 전 상태를 표시한다. 모델이 없는 구조에 임의 형상을 만들지 않는다.
- **브라우저:** 검색은 `search-index/meta.json`을 먼저 읽고 계통 조각을 필요할 때만 불러온다(`js/anatomy/registry-search.js`). Explorer `?scene=whole-body`는 전신 시범 장면(허용 목록), `?focus=<anatomical_id>`로 초점. 개발자 현황은 `coverage.html`.
- **테스트:** `python tests/test_anatomy_registry.py`(27), 검사기 `python tools/anatomy/validate_registry.py`(오류 0이어야 함, 검토 목록은 따로).

## 전신 모델 라이브러리·Atlas (STEP 05-B, 2026-11-29)
- **만들기 (개발 도구, 수업 범위 밖):** `python tools/anatomy/library_pipeline.py [--with-blender]`
  - 순서: `library_plan` → `library_build`(Blender `bp3d_library_glb.py`, 바뀐 패키지만) → `za_candidates_dump`·`za_supplement`·`za_library_extract` → `make_atlas` → `library_register` → `make_asset_manifest` → Registry 도구들 → `library_coverage`
  - 결과 GLB·`content/anatomy/atlas/*`·대장 행을 직접 고치지 않는다. 도구나 사양(`tools/asset-processing/specs/za-library.json`, `tools/anatomy/b05_checklist.json`)을 고친다.
- **노드 = element:** BodyParts3D element 하나 = glTF 노드 하나(이름 = FJ ID). 합치지 않는다. 형태(정점·면)를 바꾸지 않고 Draco(위치 14bit·법선 10bit)로만 압축한다.
- **분류:** 계통·조직(재질)·영역은 `library_plan.py` 규칙이다. IS-A 조상 → Registry → 이름 순이다.
  - 영역은 경계 상자 중심으로 정한 패키지용 구분(GEOMETRY_DERIVED)이다.
  - 이름에 'venous'가 있어도 간 구역(hepatovenous segment)은 간이다. 규칙을 바꾸면 Atlas 화면으로 확인한다.
- **겹침:**
  - 같은 형상 element는 하나만 쓴다(`DUPLICATE_GEOMETRY`).
  - 부분 element들이 표면의 80% 이상을 덮는 복합 element(이자 전체·복강동맥 등)는 '대체 표면' 레이어에 두고 기본으로 숨긴다. 삭제하지 않는다.
  - 다른 장기를 덮는 막(가슴막·그물막·창자간막·척수경막·근막)은 `default_hidden`이다.
- **Z-Anatomy 보완:**
  - 고르는 조건: BodyParts3D에 같은 이름이 없을 것. 같은 조직 종류의 BodyParts3D 표면과 겹치는 비율이 0.5 미만일 것. 뼈·내장은 허용 목록만이다.
  - NC 조건(속귀·콩팥)과 출처 불명(White matter·Brainder), 귓속뼈는 제외한다.
  - 패키지마다 별도 CC BY-SA 파일로 둔다.
  - 매핑되지 않은 객체는 내부 ID `za.<이름>`이다(외부 ID 아님, Gap 보고서에 목록).
- **Atlas (`explorer.html`, 기본 장면 `?scene=atlas`):**
  - 레이어 = 계통(일부는 나눔: 심장/혈관, 뇌·척수/말초신경, 골격/관절, 림프 기관/림프절). 구조는 `layer_groups`로 여러 레이어에 속할 수 있다.
  - 자산은 레이어를 켤 때 4개씩 지연 로딩한다.
  - 상위 구조(그룹)는 Registry PART_OF(영역·전신 개념 제외)와 좌우 짝 IS_A로만 만든다. objects = 하위 구조 노드의 합집합이다.
  - URL: `?layers=a,b` `?view=thorax` `?dir=back` `?focus=<id>&mode=isolate|ghost|near`. 준비가 끝나면 `body[data-ready="1"]`이다.
- **기존 장면 보존:** 심혈관·Play·전신 시범 장면과 기존 GLB·Anchor·Path는 그대로다. Atlas는 새 파일만 쓴다(같은 BodyParts3D 좌표).
- **화면 검증·성능:** `node tools/validation/cdp-shot.mjs <jobs.json> <out>`(헤드리스 Edge, `NF_GPU=1`이면 GPU). 헤드리스 결과를 모바일 성능으로 보고하지 않는다.
- **테스트:** `python tests/test_anatomy_library.py`(37, 라이브러리·Atlas 데이터 일관성), `python tests/test_anatomy_registry.py`(27)

## 미세 구조 라이브러리 (STEP 05-C, 2026-11-29)
- **만들기 (개발 도구, 수업 범위 밖):** 순서는 다음과 같다.
  - `python tools/anatomy/micro_build.py [--kinds cells,organelles,membrane,tissues,units,molecules] [--only 정규식]`
  - `make_micro_scenes.py`
  - `make_micro_catalog.py`
  - `tools/content/make_asset_manifest.py`
  - Registry 도구들(`merge_catalogs` …)
  - 시험 장면은 `tools/content/make_micro_test_scenes.py`
  - GLB·`content/anatomy/micro/*`·`docs/development/MICRO_*`는 직접 고치지 않는다. 사양(`tools/anatomy/micro/*.json`)이나 빌더를 고친 뒤 다시 만든다.
- **출처 상태와 검증 상태를 따로 적는다**
  - 출처 상태(`model_origin`):
    - EXPERIMENTAL_STRUCTURE: PDB mmCIF
    - REFERENCE_COORDINATES: CCD 이상 좌표, 실험 구조 아님
    - PROCEDURAL_CONCEPTUAL: 절차 생성
    - PREDICTED_STRUCTURE·IMAGING_DERIVED·MANUAL_CONCEPTUAL: 현재 없음
  - 검증 상태(`verification`):
    - SOURCE_CONFIRMED·GEOMETRY_CHECKED·COURSE_MATERIAL_CHECKED·EXPERT_REVIEW_PENDING·EXPERT_REVIEWED
    - EXPERT_REVIEWED는 사람만 올린다.
  - 예측 구조를 실험 구조로 적지 않는다.
  - 렌더링을 분자 동역학이라고 쓰지 않는다.
- **외부 ID:** 받은 파일에서 읽은 것만 쓴다(PDB·CCD ID, mmCIF struct_ref의 UniProt, Registry의 CL·GO). 새 PDB·AlphaFold 파일을 받기 전에는 사용자 승인(파일·출처·크기)을 받는다. 전체 DB를 내려받지 않는다.
- **세포 구성:** 세포 원형(`cells.py`)과 `features`로 정한다.
  - 성숙 적혈구는 핵·미토콘드리아가 없다.
  - 혈소판은 핵 없는 세포 조각이다.
  - 세포 크기는 교과서 일반 수치이며 강의자료와 대조하지 않았다.
- **조립:** 반복 세포는 세포 라이브러리 템플릿 + GPU 인스턴싱(EXT_mesh_gpu_instancing)으로 그린다. 독립 Mesh 수천 개로 만들지 않는다.
  - JSON만으로 만드는 장면은 `assembly_specs.json`(builder `assembly`)이다. 규칙은 hex_grid·on_cylinder·on_sphere·scatter_box·along_path·explicit이고, `arrangement_basis`가 필수다.
- **분리:** 정상 피부에 손상 상태를 섞지 않는다(손상은 별도 모델). 남녀 생식 구조와 임신(태반)은 따로 둔다. 미세 장면은 독립 확대 장면으로 표시한다.
- **Blender 주의**
  - Geometry Nodes Volume→Mesh는 빈 재질 슬롯을 남기므로 `materials.clear()` 뒤 재질을 넣는다.
  - 위치 키프레임도 µm 배율(s)로 바꾼다.
  - 여러 객체 클립은 NLA 트랙(이름 = 클립)으로 내보낸다.
- **Registry:** 미세 모델에 연결된 개념은 `CONCEPTUAL`이다(`model_sources.micro_model`). 실제 해부 모델(INTEGRATED)로 올리지 않는다.
- **테스트:** `python tests/test_micro_library.py`(44), Registry를 다시 만들었으면 `test_anatomy_registry.py`(27)·`test_anatomy_library.py`(37). 화면은 `node tools/validation/cdp-shot.mjs`(작업별 콘솔 오류 `errors` 기록).

## 교재·강의 기반 의학 검증 (STEP 05-C+, 2026-11-30, 이후 모든 단계에 적용)
- **필수 순서:** 교재·강의자료 확인 → 구조·기전 분석 → 기존 모델 대조 → 실제 구현(모델·데이터 수정, GLB 재생성) → 근거 기록 → 화면 검증. 근거를 찾았는데 모델을 고치지 않았다면 개선 완료로 쓰지 않는다.
- **자료 우선순위:**
  1. 사용자가 준 전공 교재
  2. 교수님 강의자료
  3. 수업 녹음·전사본
  4. 추가 참고자료
  5. 공식 DB
  6. 공개 교재·아틀라스
  7. 논문
  - 인터넷·AI 일반 지식만으로 콘텐츠를 만들지 않는다.
  - 자료끼리 다르면 덮어쓰지 않고 `docs/development/SOURCE_CONFLICT_REPORT.md`에 적는다.
- **자료 찾기 (개발 도구, 비공개 결과):**
  - 쪽 단위 색인: `python tools/references/build_reference_index.py` → `references/nursing/analysis/index/`
  - 검색: `python tools/references/search_refs.py "정규식" [--subject anatomy]`
  - 스캔 PDF 쪽 이미지: `python tools/references/extract_page_images.py <nursing/...pdf> <쪽 범위>` → `references/nursing/analysis/pageimg/`. 이미지를 직접 열어 그림·라벨을 확인한다. 색인·요약만 보고 원본을 확인했다고 쓰지 않는다.
- **근거 기록:**
  - 원본 데이터: `tools/references/evidence_src.json`(직접 작성, 실제로 열어 본 쪽·그림만)
  - 생성: `python tools/references/make_evidence_registry.py` → `docs/development/`(감사표·근거 레지스트리·용어표·정량표·기전 감사·충돌·누락)과 `content/anatomy/micro/evidence.json`
  - 그다음 `make_micro_scenes.py` → `make_micro_catalog.py` 순서로 실행한다.
  - 쪽·그림 번호를 만들어 내지 않는다.
- **검증 상태:** NOT_REVIEWED · SOURCE_FOUND · TEXTBOOK_CHECKED · LECTURE_CHECKED · LECTURE_TRANSCRIPT_CHECKED · FIGURE_CHECKED · MORPHOLOGY_CHECKED · QUANTITATIVE_REFERENCE_CHECKED · PHYSIOLOGY_CHECKED · GEOMETRY_CHECKED · CONFLICT_FOUND · SOURCE_INSUFFICIENT · EXPERT_REVIEW_PENDING · EXPERT_REVIEWED
  - 근거가 있는 상태만 붙인다.
  - 2D 그림 대조는 FIGURE_CHECKED다. 3D 형태 확인(MORPHOLOGY_CHECKED)으로 올리지 않는다.
  - AI 대조를 전문가 검토로 표시하지 않는다.
  - 교재와 맞아도 출처 분류(PROCEDURAL_CONCEPTUAL)는 바꾸지 않는다.
- **세부 구조:** 상위 모델이 있다고 하위 구조가 다 있다고 보지 않는다. 교재 그림의 라벨을 하나씩 모델 구성 요소와 대조해 `ANATOMY_STRUCTURE_AUDIT.csv`에 적는다.
- **용어:**
  - 교재·강의 용어를 기본 이름으로 하고, 이전 이름은 괄호나 검색 동의어(`terms_ko.json` `source: TEXTBOOK_TERM`)로 둔다.
  - 학습 정답 허용은 콘텐츠 `accepted_answers`에서만 정한다. 비슷한 이름을 같은 정답으로 묶지 않는다.
- **정량:** 단위·조건·쪽을 함께 적는다(`QUANTITATIVE_REFERENCE_REGISTRY.csv`). 교재에 없는 수치는 실제 값처럼 등록하지 않는다. 교육용 배율·배열은 실제 수치와 따로 둔다.
- **병태 모델:** 손상·병태(욕창·화상·상처치유 등)는 정상 모델과 다른 파일로 만들고 `condition: PATHOLOGY`로 표시한다.
- **비공개:** 교재·강의 PDF, 추출 텍스트, 쪽 이미지, 상세 근거(`references/nursing/analysis/`)는 Git·Pages에 넣지 않는다. 공개 문서에는 자료 별칭·과목·쪽·그림 번호와 직접 쓴 짧은 항목명만 둔다.
- **새 콘텐츠 전 자동 검사:** Requirement Resolver(`resolve_requirements.py`) 결과에 더해 `MEDICAL_CONTENT_GAPS.md`와 `PHYSIOLOGY_MECHANISM_AUDIT.csv`를 확인한다. 근거·모델이 없으면 누락 항목을 구체적으로 알리고 임의로 완성하지 않는다.
- **보고서:** `docs/development/TEXTBOOK_BASED_MEDICAL_VALIDATION_REPORT.md`


## 해부 연결망·Route Finder (STEP 05-D, 2026-11-30)
- **만드는 순서 (개발 도구, 수업 범위 밖):**
  1. `tools/references/make_evidence_registry.py`
  2. `tools/anatomy/make_connectivity.py`
  3. `connectivity_validator.py` — 오류 0이어야 한다.
  4. `mechanism_resolver.py`
  5. `make_connectivity_reports.py`
  - `content/anatomy/connectivity/*`는 직접 고치지 않는다. 원본(`tools/anatomy/connectivity/curated_networks.json`, `mechanisms.json`)을 고친다.
- **관계를 만드는 근거:** 교재·강의 쪽·그림(별칭 + 쪽) 또는 Uberon 공식 관계(SOURCE_FOUND)만 쓴다.
  - 공간이 가깝다고, 모델이 닿아 있다고 잇지 않는다.
  - Uberon GCI(조건부 공리)는 읽지 않는다.
  - 근거가 없는 연결은 `SOURCE_INSUFFICIENT`로 두고 검토 목록에 남긴다.
- **관계 종류를 섞지 않는다:**
  - 구조 관계(IS_A·PART_OF·인접·신경·뼈의 가지)는 이동 그래프에 넣지 않는다.
  - SUPPLIES·DRAINS·INNERVATES는 기능 관계이며 이동 경로가 아니다.
  - 신호(action potential)는 혈액 관계로 이동하지 않는다.
  - 동맥·정맥은 산소량이 아니라 흐름 방향으로 정한다.
- **이동 대상:**
  - 물질은 교환 인터페이스(흡수·여과·확산)를 지나야 혈액·림프·소변 운반 매체를 따라간다.
  - 혈액은 폐포·요관으로 가지 않는다. 소화물은 혈관으로 바로 가지 않는다.
  - 이 규칙을 바꾸면 `tests/test_route_finder.py`의 부정 테스트를 함께 고친다.
- **Python:** `py/anatomical_graph.py`, `py/route_finder.py`
  - 수업 범위 문법으로 쓴다(반복문 BFS, 재귀·class 없음).
  - Worker 허용 목록에 추가했다. 파일을 바꾸면 `WORKER_VERSION`을 올린다.
  - 렌더링 프레임마다 부르지 않는다.
- **3D:**
  - 실제 3D 경로는 기존 STEP 04 경로 22개와 05-D 새 중심선(`paths/traced-atlas.json`, Atlas 좌표)이다.
  - 새 중심선은 `tools/validation/trace-branch-paths.mjs run(e, {chains})`로 만든다.
  - 외부 표면 메시 기준이므로 LUMEN_VALIDATION_CHECKED를 붙이지 않는다.
  - 경로 사이 간격을 직선으로 잇지 않는다(Path Composer는 links로 이어진 경로만 합친다).
  - 복합 경로의 수준은 가장 약한 조각을 따른다.
- **화면:**
  - Explorer 정보 패널 "연결 관계"는 선택한 구조와 직접 이어진 관계만 보여 준다. 경로는 찾은 것만 그린다.
  - 선 모양: 주황 실선 = 3D 경로, 회색 점선 = 논리, 보라 ◆ = 미세 장면 전환.
  - URL: `?route=시작~목표~대상[&play=1]`. `play=1`은 심혈관 장면에서 조립한 3D 경로를 따라 Actor를 이동시킨다.
  - 편집기는 `network-editor.html`(개발자용, JSON 내보내기, 원본을 직접 덮어쓰지 않음)이다.
- **병태:** `pathology/states.json`. 기본값은 꺼짐이다. `test_only` 상태는 의학 콘텐츠가 아니다.
- **테스트:** `python tests/test_route_finder.py`(42, 부정 테스트 포함), 브라우저 `tests/network-tests.html`(14). Registry·미세 데이터를 바꿨으면 test_micro_library(66)·test_anatomy_registry(27)도 실행한다.

## 통합 Anatomy Atlas (STEP 05-E, 2026-11-30)
- **화면:** `explorer.html`이 학습자용 Atlas, `index.html`이 홈, `sandbox.html`이 개발자 Sandbox다(`home.html`은 예전 링크 전환용). 색·여백은 `css/atlas.css` 토큰으로만 바꾼다.
- **모듈:** `js/atlas/` — `atlas-state`(기록·Undo·이력), `atlas-ui`(탭·도구·단면·비교·관찰 경로), `dissection-controller`, `exploded-view`, `info-panel`, `atlas-search`, `route-explorer`, `anatomy-quiz`. 조립은 `anatomy-explorer.js`의 `buildAtlas`다. 3D·목록 선택은 `pickStructure`(퀴즈 → 가상 해부 → 선택)로만 한다.
- **시각 상태만:** 가상 해부·분해·단면은 보이기 상태다. 생리 상태·Registry·Anchor·Path를 바꾸지 않는다. 분해 중에는 경로를 재생하지 않는다.
- **자동 해부 순서를 만들지 않는다**(층 관계 미확인). 단면에 없는 내부를 만들지 않는다.
- **학습 데이터:** 원본 `tools/anatomy/atlas/atlas_learning_src.json` → `python tools/anatomy/make_atlas_learning.py` → `content/anatomy/atlas/learning.json`. 요약은 실제로 연 쪽만 근거로 쓰고, 라벨 글자만 보고 위치를 쓰지 않는다(그림을 연다).
- **퀴즈:** 판정은 `py/anatomy_quiz.py`. 문제를 자동으로 늘릴 때는 만든 문제를 모두 읽고 정답이 하나인지 확인한다(갈래·되먹임 주의). 제출 전 이름이 나오는 자리를 새로 만들면 `quiz.active`일 때 숨긴다.
- **경로 그리기:** 이 화면에 경로 점이 있는 구간만 실선이다. 나머지는 점선이며 표식을 움직이지 않는다.
- **병태 비교:** `?scene=micro&id=<정상>&compare=<병태>`. 비교 쪽 레이어는 `cmp.` 접두어, 배율은 `scale_note`로 맞춘다.
- **기록:** LocalStorage `nurseflow.atlas.v1`. Play 기록 키(`nurseflow.records.v2`)는 읽기만 한다.
- **Python:** `WORKER_VERSION` 05e-1.
- **확보율·공개 검사:** `python tools/anatomy/atlas_coverage.py`(`coverage/atlas.json`, `ATLAS_MODEL_GAPS.md`, `PUBLIC_ASSET_AUDIT.md`). 커밋 전에 실행해 비공개 항목이 0인지 본다.
- **테스트:** `python tests/test_anatomy_quiz.py`(55), 화면 시나리오 `tests/atlas-scenarios.js`(explorer.html 안에서 `run('A'…'K','ERR','J')`, 합계 166). 화면을 바꾸면 자동 시험과 함께 모바일 화면을 눈으로 본다.

## 의료 시각 품질 (STEP 05-F, 2026-11-30)
- **모듈:** `js/visual/` — `medical-material`(PBR + 절차 질감·부드러운 빛 근사·고스트·단면 마개·움직임 변형), `visual-kit`(재질 라이브러리·조명·Preset·품질), `post-processing`(AO·외곽선·톤매핑을 한 패스로), `motion-demos`. Atlas와 Play가 함께 쓰고 Sandbox는 쓰지 않는다.
- **데이터:** `content/visual/*.json`은 `python tools/visual/make_visual_data.py`로 만든다(직접 고치지 않음). 예외: `motion-demos.json`은 직접 쓴다.
- **재질:** GLB 재질 이름(심방·심실 내강처럼 이름이 같으면 노드 이름, scope `node`) → 조직 규칙으로 불러올 때 바꾼다(`model-loader` `prepare`). 원본 재질을 직접 칠하지 않고 `material-controller` 복제본만 바꾼다. 색·거칠기는 시각 설정이며 조직 광학 물성이 아니다. 절차 무늬는 실제 섬유·소엽 위치가 아니고 구조로 등록하지 않는다.
- **색 변환:** 톤매핑·sRGB는 마지막 한 번만(후처리가 켜지면 합성 패스, 꺼지면 렌더러). 두 경로는 같은 곡선을 쓴다.
- **단면 마개:** 잘린 안쪽 면을 칠한 시각 보조다. 실제 절단면이라고 쓰지 않는다. 혈관·장관은 hollow(어두운 색)다.
- **움직임 시연:** 객체 전체 Scale을 쓰지 않는다. 생리 상태와 무관하다. 근거 별칭은 움직임을 실제로 설명한 자료에만 적는다.
  - 예외(사용자 요구서 05-F 25장): Atlas의 심장 시연은 실제 모델 표면의 근사 변형이다. 판막은 움직이지 않으며 "근사·자료 근거 없음"을 표시한다. 학습(Play)의 심실 수축·판막은 계속 개념 모델만 쓴다.
- **품질:** `quality-manager` 단계 → `quality-profiles.json`. 구조·정답·기전을 바꾸지 않는다. Auto는 Ultra로 올리지 않는다.
- **전후 비교:** `?visual=off`(개선 전 그래픽), `tools/validation/visual-jobs.py`. 같은 구도로만 비교한다. 모델 감사는 `tools/blender/geometry_audit.py` → `tools/visual/make_visual_reports.py`.
- **좌우 대칭 복사 객체:** 음수 배율을 적용하면 면이 뒤집힌다 → 추출 때 `determinant() < 0`이면 `flip_normals`.
- **테스트:** `tests/visual-scenarios.js`(V1·V2·V3, explorer.html 안에서), `tests/atlas-scenarios.js`(166), Play는 `cv.blood_circulation`을 끝까지 진행해 본다.

## 한글 용어·경량 콘텐츠 (STEP 05-G, 2026-11-30)
- **FLOW Studio 취소(사용자 결정):** 시각적 콘텐츠 편집기·노드 그래프·타임라인 편집기를 만들지 않는다. 콘텐츠는 `tools/content/flow_lessons_src.py`에 쓰고 생성기로 만든다. `content/lessons/flow/`를 직접 고치지 않는다.
- **용어:** 원본은 `tools/anatomy/terms/lexicon_*.txt`(AI 초안). `make_terminology.py`가 근거를 붙인다.
  - 확정 = TEXTBOOK·LECTURE(영어·한글 짝) · EXTERNAL(같은 FMA·Uberon ID의 Wikidata) · STANDARD(공식 용어집, 현재 0). 나머지는 후보이며 화면에 †. 후보를 확정으로 세지 않는다.
  - 대한의사협회 용어집·KMLE는 재배포 불가, FIPAT TA2는 CC BY-ND → 대량 조회·가공 배포하지 않는다.
  - 교재 글자 인식 결과(`references/nursing/analysis/_ocr`)와 자료 파일 이름은 비공개. 공개 도구에 자료 파일 이름을 적지 않는다(`OCR_SOURCES.json`).
  - 화면은 `s.name_ko`(표시 이름)를 쓴다. 원래 이름은 `s.name_ko0`·`s.name_en0`.
- **퀴즈:** 근거가 확인된 이름만 문제로 쓴다. 좌우 구조의 정답은 쪽을 밝힌 이름만 인정한다. 난이도는 자료 빈도·구조 깊이·관계 수로 정한다(제한 시간으로 정하지 않음).
- **HRA 모델:** CC BY 4.0, 독립 장면 전용(`fu.*_hra`, IMAGING_DERIVED). 남성 전신 Atlas에 넣지 않는다. 출처 `assets/licenses/hra.md`.
- **단면 마개:** `section-caps.js`(실제 교차선). 열린 윤곽은 채우지 않고, 속 빈 구조(hollow)는 어두운 색이다. 레지스트리에 등록하지 않는다.
- **PLAYABLE 판정:** `tests/lesson-bot.js` 완주 + 문제 절반 이상에 자료 근거. 실행 결과가 없으면 올리지 않는다(`make_g_reports.py`).
- **다시 만들기 순서:** micro_build → make_micro_scenes → make_micro_catalog → make_asset_manifest → make_flow_lessons → make_terminology → make_connectivity → … → make_atlas_learning → atlas_coverage → make_g_reports.

## 경량 콘텐츠 공장 (STEP 06, 2026-11-30)
- **새 콘텐츠 절차 17단계 (항상 지킨다):**
  1. 요청을 과목·단원·목표로 정리
  2. 이미 있는 콘텐츠인지 확인
  3. 교재·강의 원본 쪽 열기
  4. 사실·순서에 별칭 + 쪽 붙이기
  5. 자료 충돌 기록(정답에서 제외)
  6. flow_type 선택
  7. 모델 찾기(`resolve`)
  8. 경로 확인(`route`, 없으면 부족 항목으로 기록)
  9. 상태 변수·규칙 다시 쓰기
  10. 틀(`template`) → `tools/content/flow_lessons_06.py`
  11. 문제 종류와 선택지 까닭
  12. fx·ev·par·ops
  13. `lesson_meta.json` 분류와 한계
  14. `make_flow_lessons.py`(만들기 + 검사 + 등록)
  15. Python 시험
  16. 브라우저 완주 + 화면 눈으로 확인 → `register --results`
  17. 보고서·부족 항목 기록(커밋·푸시는 사용자가 말할 때만)
- **도구:** `tools/content/content_factory.py`(template·resolve·route·validate·evidence·register·jobs). 화면 편집기를 만들지 않는다.
- **목록:** `content/lessons/index.json`·`runs.json`은 `register`가 만든다. 직접 고치지 않는다. 검사 오류·미실행·내용이 바뀐 콘텐츠는 자동으로 비공개다. 새 콘텐츠 때문에 HTML을 고치지 않는다.
- **문제 종류:** 노드 `question{input, kind}`. 판정은 Python 허용 정답 비교 하나뿐이다. `js/play/question-panel.js`는 고른 것을 글자로 바꾸기만 한다. 선택지마다 `why`가 있어야 한다. 구조 찾기 중에는 이름표·Hover·강조로 정답이 새지 않게 한다.
- **병렬:** 생성기 `par` → Edge `condition` + 합류 노드 `requires`. 새 엔진을 만들지 않는다.
- **생리 모델 재사용:** 미세 장면에서는 `physiology.visual_bindings: false`. 약물마다 `scenario_start`로 기준 상태에서 다시 시작한다. 모델이 낸 "방향 혼합"을 임의로 고치지 않는다.
- **임상 술기:** `clinical` 10개 칸이 모두 있어야 한다. 순서가 정해진 단계만 순서 문제로 낸다. 자료와 최신 지침이 다르면 `evidence_src.json` conflicts에 적고 정답으로 쓰지 않는다.
- **Python Worker:** `py-client.start()`는 준비된 Worker를 다시 쓴다. 콘텐츠를 열 때마다 새로 만들지 않는다.
- **보고서:** `tools/content/make_factory_reports.py`(MECHANISM_CONTENT_COVERAGE·CONTENT_VALIDATION·CONTENT_REUSE·FLOW_TYPE_SUPPORT_MATRIX).
- **테스트:** `python tests/test_question_types.py`(34), `python tests/test_content_factory.py`(57), `tests/lesson-bot.js` 전체, `tests/event-scenarios.js` run(24)·chain(3).

## 전신 연출 카메라 (STEP 06-B, 2026-12-01)
- **모든 학습은 전신에서 시작한다:** 전신 → 부위 → 장기 → (확대 모형·개념 장면) → 끝나면 전신. 개별 장면을 갑자기 바꾸지 않는다.
- **모듈:** `js/play/body-stage.js`(전신 무대), `js/play/camera-director.js`(Camera Director). 카메라 이동은 `camera-controller`의 `flyTo`·`flyToBox`(로그 거리·구면 보간)와 `startFollow({style: 'side'})`만 쓴다. 콘텐츠마다 카메라 코드를 쓰지 않는다.
- **데이터:** `content/cinema/*.json`은 `python tools/content/make_cinema.py`로 만든다(직접 고치지 않음). 새 콘텐츠를 만들면 모형 → 장기(`MODEL_AT`)를 더하고 다시 실행한다. 대응은 안내일 뿐 장기 안의 실제 위치가 아니다.
- **전신 무대:** 기존 BodyParts3D·Z-Anatomy 모형(같은 좌표)만 쓴다. 장식용이라 Object Registry에 등록하지 않고 선택·정답·상태와 무관하다. 좌표가 맞지 않는 모형(확대 모형·HRA)은 무대에 놓지 않고 막(fade) 뒤에서 바꾼다.
- **가시성:** 등록된 구조의 연출 세기는 `materials.setCinematic`(따로 곱하는 층)만 쓴다. 생리 상태·사용자 투명도와 섞지 않는다.
- **학습과 분리:** 컨트롤러는 `direct()`로만 연출을 부른다(시간 상한·예외 무시). 시작·도착 연출은 기다리지 않고, 이동 앞 연출만 잠깐 기다린다. 연출이 실패해도 학습은 진행한다.
- **정답 노출:** 암기·추론 모드 시작 길 안내에는 장기 이름을 쓰지 않는다(`setNamePolicy`). 이름표는 지금·다음 구조만, 기존 `canShowName` 정책을 거친다.
- **멀미:** 움직임 줄이기에서는 이동·추적을 하지 않는다. 사용자가 돌리면 자동 카메라를 쉬고 "▶ 자동 카메라"나 다음 정답에서 다시 잡는다.
- **입력:** `typing-input`은 실제 입력 시각으로 중복 제출을 막는다.
- **비교·녹화:** `play.html?director=off`(개선 전), `node tools/validation/cdp-record.mjs <url> <out.mp4> "<식>"` + `tests/play-demo.js`.
- **테스트:** `tests/cinema-scenarios.js` run(34)·leak·perf. Play를 건드렸으면 lesson-bot 24개와 event-scenarios(24)도 실행한다. 헤드리스 첫 작업은 서버 접속이 거절될 수 있으니 준비 작업을 하나 앞에 둔다.


## 대표 콘텐츠와 품질 기준 (STEP 07, 2026-12-01)
- **기준 콘텐츠:** `cv.blood_circulation` 1.0.0. 새 콘텐츠는 `docs/development/FLAGSHIP_CONTENT_QUALITY_STANDARD.md`의 다섯 영역(해부학·시각·학습·게임·기술)을 따로 평가한다. 한 영역의 좋은 점으로 다른 영역의 문제를 가리지 않는다.
- **기본 흐름:** 전신 시작 → 관련 장기 강조 → 주변 서서히 투명 → 확대·추적 → (필요하면) 조직·세포·분자 → 전신 복귀 → 결과·오답 복습. 이동이 없는 기전은 구조와 반응 위치를 중심으로 본다. 같은 구도를 강제하지 않는다.
- **생성기:** `tools/content/make_flagship.py` → `make_cinema.py` → `make_flagship_reports.py`. 결과(`*-flagship.json`, 콘텐츠 JSON)를 직접 고치지 않는다. 옛 콘텐츠는 `tests/fixtures/blood-circulation-v02.json`(시험용)이다.
- **모드별 문제:** 노드 `variants.{memory, reasoning}`. 없는 칸은 기본 노드 값을 쓴다. `lesson.reset(mode)`이 고른다. 세 모드의 문제가 실제로 달라야 한다.
- **판막:** 이동 앞 타임라인은 Edge `pre_timeline_id`다(판막이 열린 뒤 지나간다). 이동 앞 타임라인이 실패하면 이동하지 않는다. 판막은 압력 차로 움직인다고 설명하며 정답 입력이 원인인 것처럼 쓰지 않는다. 판막·벽의 움직임은 교육용 근사다.
- **이동 엔진:** 목표 Checkpoint를 지나 다음 경로로 넘어가면 안 된다. 경로 끝 판정의 오차(1e-12)는 한 변수(`atPathEnd`)로만 쓴다. 목표를 놓치면 실패로 알린다(`tests/motion-tests.js` 14번).
- **완주만 보지 않는다:** 자동 완주가 통과해도 녹화를 단계별로 본다. STEP 07에서 물질이 다음 경로로 넘어간 결함을 자동 시험은 놓쳤고 녹화에서 찾았다.
- **대표 경로:** 체순환은 다리·팔 가운데 한 길이다. 장기를 한 줄로 잇지 않는다. 실제 모세혈관이 없는 곳은 개념 장면으로 건너가고 직선으로 잇지 않는다.
- **진행 저장:** LocalStorage `nurseflow.progress.v1`(이어서 학습). 깨진 값은 무시한다. 복습·이어하기의 판정은 Python(`review_engine`, `lesson.restore`·`jump`)이 한다.
- **화면:** `js/play/journey-ui.js`(구간 표시·미니맵·심장주기 HUD·장면 다시 보기·오답 복습). 3D가 화면 대부분을 차지하고 양옆 칸은 접는다. 좁은 화면에서는 설명을 접어 둔다. 암기·추론 모드에서는 HUD와 이름표로 정답이 새지 않게 한다.
- **성능 측정:** 화면 주사율이 제한된 상태(절전 등)에서는 빈 페이지의 프레임 시간을 먼저 잰다. 비교는 같은 조건에서 `tests/play-perf.js` render(GPU까지 기다린 렌더 시간)로 한다.
- **테스트:** `python tests/test_flagship.py`(60), `tests/flagship-scenarios.js` run(58), `tests/cinema-scenarios.js` run(35), motion-tests(33), lesson-bot 24개, event-scenarios(24).

## 실제 해부학 통합·용어 병합·시안 (STEP 06-C + 07-A, 2026-12-01)
- **장기를 도형으로 만들지 않는다:** 실제 모형이 있는 장기를 구·타원체·원통으로 놓지 않는다. 혈압·혈액량 같은 값은 공간에 놓지 않고 HUD 칩으로만 보인다. 모형을 못 불러오면 알리고 멈춘다(대체 금지).
- **혈압 조절 장면:** `tools/content/make_body_scene.py` → `make_physiology_lessons.py`·`make_cardiac_lesson.py` → `make_cinema.py`. 결과(`content/anatomy/regulation/*-bp.json`, `content/animations/{physiology,cardiac}-body.json`)를 직접 고치지 않는다. `physiology-concept.json`·`cardiac-concept.json`은 Sandbox·명령 시험 전용이다.
- **전신 연출(kind: body):** 이동 경로가 없는 기전은 `make_cinema.py`의 `shots`(ids·with·preset·place·detail·y)로만 만든다. 코드는 `js/play/body-shots.js` 하나다. 상세 모형은 장기 안의 실제 위치가 아니라고 화면에 적는다.
- **신호:** 신경은 실제 신경 모형 위의 빛, 호르몬은 실제 혈관 위의 빛 + 중심선 입자(`body-pulse.js`, 장면의 `body_signals`). 장식이므로 취소돼도 학습을 실패시키지 않는다. 레닌이 간으로 가는 길을 만들지 않는다.
- **장면 정보:** `engine.sceneInfo`는 loadAnatomy가 넣는다. `Object.assign`에 getter를 두지 않는다(한 번 복사되어 비어 있던 결함).
- **일시정지:** 연출·신호가 끝나는 사이에도 `unpaused`를 거쳐 도착 처리를 미룬다.
- **용어:** 매핑 후보는 `raw-data/terminology-mapping/`(비공개, REVIEW_ONLY)에만 둔다. `merge_korean_mapping.py`가 짝·같은 ID로 확인된 것만 `content/anatomy/terminology/registry-terms.json`에 낸다. 기존 확정 이름·정답 별칭을 바꾸지 않는다. 후보 검토는 `term-review.html`(로컬 전용). Play와 Atlas는 `terminology.js` 하나를 쓴다.
- **시안:** `prototypes/`는 실제 play·explorer를 끼워 넣고 CSS만 입힌다. 학습 저장은 `?demo=1`(`demo-storage.js`)로 분리한다.
- **긴 명령:** Bash 명령이 길면 잘린다. 긴 파일은 Write로 쓴다.
- **테스트:** `tests/body-scenarios.js` run(47), `python tests/test_terminology_merge.py`(15), cinema-scenarios(36). 보고서 집계 `make_integrated_reports.py`.

## 운영 화면 디자인 (STEP 07-A 통합, 2026-12-01)
- **사용자 결정:** 홈·탐색·상세·오답·기록·설정·결과 = C, Atlas = A, 기전 학습 = B. 바꾸려면 먼저 묻는다.
- **토큰:** 색·간격은 `css/tokens.css`에서만 정한다. `atlas-skin.css`·`play-skin.css`는 모양만 덮고, 배치 규칙·id·기능은 기존 파일에 둔다.
- **메뉴:** `js/app/shell.js` 하나. 학습 화면에는 넣지 않는다. iframe·`?demo=1`에서는 만들지 않는다(시안이 끼워 쓴다).
- **실제 데이터만:** 앱 화면은 저장된 기록·진행·콘텐츠 목록만 보여 준다. 없는 값은 비운다. 가짜 점수·시간을 만들지 않는다.
- **주소:** `play.html`은 `autostart=1`·`resume=1`·`review=`를 받는다. 옛 주소(`play.html?lesson=`, `explorer.html?…`, `index.html?scene=`)를 깨지 않는다.
- **오답 노트:** 복습에서 맞힌 시각만 `nurseflow.review.v1`에 적는다. 학습 기록은 고치지 않는다. 이어하기는 나가기 전 오답(`wrong_log`)까지 되살린다(Python `set_stats`).
- **테스트:** `tests/app-scenarios.js` run(37). 화면을 바꾸면 밝게·어둡게·휴대전화 폭을 눈으로 본다.

## 통합 디자인과 사용 경험 기준 (STEP 07-B, 2026-12-01)
- **콘셉트 Scientific Immersion:** 전문적·과학적·차분함. 카드 반복, 큰 구호, 네온·유리·그라데이션, 의미 없는 통계·배지를 넣지 않는다. 모든 UI에 쓰임이 있어야 한다.
- **토큰:** 강조색 하나(밝게 #356e60, 어둡게 #a4ccbb). 조직 색과 섞지 않는다. 값은 `css/tokens.css`, 규칙은 `UNIFIED_DESIGN_SYSTEM.md`·`INTERACTION_SPEC.md`·`BRAND_IDENTITY_GUIDE.md`.
- **핵심 경험은 바꾸지 않는다:** 전신 → 장기 강조 → 주변 투명 → 확대 → 입력 → 반응 → 전신 복귀. 실제 장기를 도형으로 되돌리지 않는다.
- **학습 화면:** HUD(나가기·제목·위치·진행·일시정지·설정)와 입력판만 늘 보인다. 나머지는 서랍이며 한 번에 하나. 오답 글자를 지우거나 화면을 흔들지 않는다. 설정·서랍을 쓰는 동안 입력창 초점을 빼앗지 않는다.
- **정답 노출:** 암기·추론에서 글자를 새로 보이면 `js/play/answer-mask.js`의 roots 안에 있는지 확인하고 `ux-scenarios.js` leaks()를 돌린다(누출 0이어야 함).
- **모형 실패:** Play는 다시 받아 보고 그래도 안 되면 멈춘다. 빈 장면이나 다른 모형으로 시작하지 않는다.
- **Atlas:** 검색·메뉴로 구조에 갈 때는 `atlas.visit(id)`, 되돌아가기는 `atlas.back()`. 화면 조작은 `js/atlas/atlas-shell.js`.
- **평가 모드:** `?eval=1`은 `eval.` 저장소를 쓴다(`js/demo-storage.js`). 상태·조작 API는 `js/eval/eval-mode.js`. 판정·정답을 따로 만들지 않는다. 안내·목록·`evaluate.html`·`llms.txt`는 `python tools/evaluation/make_eval.py`로 만든다(직접 고치지 않음). ZIP은 `--pack`(비공개 자료 제외).
- **외부 평가 결과:** GPT 등의 의견은 근거를 확인한 뒤 반영한다. 전문가 검토로 표시하지 않는다.
- **테스트:** `tests/ux-scenarios.js` run(64)·leaks, `tests/app-scenarios.js` run(37).

## STEP 07 마무리와 STEP 08 규칙 (STEP 07 FINAL, 2026-12-01)
- **STEP 08에서는 콘텐츠만 만든다.** 새 콘텐츠 때문에 HTML·CSS·JS·Python 엔진을 고치지 않는다(확장성 시험: 고친 파일 2개 + 생성기). 공통 기능이 모자라면 따로 묻는다.
- **순서:** `CONTENT_AUTHORING_GUIDE.md`의 STEP 08용 순서. 새 콘텐츠마다 `make_cinema` → `make_hud` → 완주 → `register` → `make_thumbs` → `audit_lesson_terms` → leaks 0 → `make_final_reports`.
- **기전 HUD:** 데이터는 `tools/content/make_hud.py`. 칸 이름에 정답을 쓰지 않는다. 코드는 `js/play/mechanism-hud.js` 하나다.
- **불러오기:** `js/boot-prefetch.js`는 HTTP 캐시만 데운다(실패해도 영향 없음). Python은 콘텐츠를 받자마자 시작한다. 다시 한 줄로 늘어세우지 않는다.
- **이어하기:** 생리 콘텐츠도 저장한다. `lesson.restore`가 지나온 Edge의 ops를 같은 순서로 다시 확정한다. ops가 순서에 기대면 시험(`test_physiology_lesson.py`)에 더한다.
- **복습 이력:** `nurseflow.review.v1[lesson|node] = {t, log}`. 기록을 지우지 않는다. 예전 숫자 값을 읽을 수 있게 둔다.
- **작은 대상 장면:** 카메라 앞을 가리는 구조는 `body-shots.js`가 크기로 자동 판단한다. 콘텐츠에 따로 적지 않는다.
- **오류 흉내:** `?eval=1&fail=models|python|content`, `nowebgl=1`. 오류 화면을 바꾸면 `ux-scenarios` I를 돌린다.
- **배포 전:** `deploy_check.py`(깨진 경로·대소문자 0), `atlas_coverage.py`(비공개 0).
- **테스트:** `ux-scenarios` run(91)·leaks({steps:40}) 510문제 0, `app-scenarios` 37, Python 881.

## 질문 단서와 장면 복구 (2026-12-02)
- **질문과 도착을 나눈다:** 도착 장면은 `nodes.*.shots`, 질문 장면은 `asks`(next·here·mechanism, 모드별 값 가능). 원본은 `make_cinema.py`의 ASK·ASK_DEFAULT·ASK_SHOT이다. 새 콘텐츠는 종류를 확인한다. 질문 장면에 정답이나 도착 설명을 넣지 않는다.
- **단계:** `game.phase`(intro·arrival·question)는 표시 상태다. 판정·상태 기계와 섞지 않는다. 입력은 언제나 받고, 입력을 시작하면 질문으로 넘어간다.
- **정답 설명은 사용자가 넘길 때까지 둔다 (2026-12-03):** 도착(arrival)에서 자동으로 질문으로 넘어가지 않는다. [다음 문제]·빈 입력 Enter·입력 시작으로 넘어간다. 자동 넘김은 설정 `opt-autonext`(`options.autoNext`, `nurseflow.play.autonext`)를 켰을 때만. 다음 문항 연출은 도착 연출이 끝난 뒤(최대 1.5초 기다림)에 시작해 두 카메라가 겹치지 않게 한다. 시험은 `showQuestion(false)`로 넘긴다.
- **방향 화살:** Edge의 `path_id`가 있을 때만 그린다. 추론 모드에서는 다음 위치를 가리키지 않는다.
- **장면 기록:** 장면을 불러오거나 바꾸는 코드를 더하면 `scene-status`에 시작·완료·실패를 남긴다. 실패는 원인 코드로 나누고 느림과 섞지 않는다. 화면을 검게 덮지 말고 `engine.veil`(직전 그림 유지)을 쓴다.
- **좁은 화면:** 상세 패널은 `panel-dock.js`의 탭에 넣고 하나만 연다. Atlas 도구는 기본과 고급(adv)으로 나눈다. 같은 동작을 두 곳에 두지 않는다.
- **테스트:** `node tools/validation/cdp-journey.mjs http://localhost:8771/ <out> 390,1280`(43×2), `tests/cue-trace.js`, leaks(도착·질문 두 때). 시험이 오래 걸리므로 작은 수정마다 전체를 돌리지 말고 닿는 묶음만 돌린 뒤 끝에 한 번 전체를 돌린다.

## UI 개편 V3 (2026-12-02 진행 중)
- **기준:** `docs/ui-redesign.md`(기획서)와 디자인 캔버스 V3 시안. 단계마다 사용자 확인을 받고 다음 단계로 간다. 커밋은 사용자가 말할 때만.
- **토큰:** 기획서 이름(`--accent`, `--d-hud`, `--fs-21`, `--font-mono` …)은 `css/tokens.css`에 있다. 기존 이름(`--c-*`, `--b-*`)은 남겨 두고, 새 CSS는 기획서 이름만 쓴다. 경로는 기획서의 `src/styles/`가 아니라 기존 `css/`를 쓴다.
- **글꼴:** `assets/fonts/`(Pretendard 한글 서브셋, IBM Plex Mono 400·500·600, OFL, `assets/licenses/fonts.md`). 외부 CDN에서 불러오지 않는다.
- **결정(사용자):** 질문 글자 21px(`--fs-21`), 왼쪽 메뉴 72px(`--rail`, 펼침 208px).
- **학습 질문판(갈림길, 2026-12-02):** 갈래가 둘 이상이면 갈래 탭 한 줄 + 고른 갈래 질문 하나만(`gameplay-ui.js` `renderBranch`). 답 줄·입력 일치 강조·자동 탭 선택은 가이드 모드에서만. 도움말은 [힌트]를 눌렀을 때만. 질문판 높이는 데스크톱 화면의 25%, 모바일 240px 이하.

## 약리학·미생물학 콘텐츠 (STEP 08, 2026-12-02)
- **분모는 받은 강의자료다:** 약리 강의자료 9개(R.P1·P2·P3·P5·P6·P7·P9·P10·P13)와 수용체 표(R.PA), 미생물 강의자료 2개(R.MI 11주차, R.M 12주차). 교재·전사본은 없다. 교재가 들어오면 범위를 다시 센다. 기록은 `docs/development/STEP_08_PROGRESS.md`.
- **Registry 생성기:** `python tools/content/pharm/make_step08_registries.py`(비공개 추출본이 있어야 돈다) → `DRUG_REGISTRY`·`DRUG_TARGET_REGISTRY`·`RECEPTOR_REGISTRY`·`MICROORGANISM_REGISTRY`·`ANTIMICROBIAL_MECHANISM_REGISTRY`·`PHARMACOLOGY_MECHANISM_GRAPH`·인벤토리 CSV. 직접 고치지 않는다. 단원에 쓴 약물은 `IN_LESSON`, 미생물 → 계열 모형은 `CLASS_MODEL`에 적는다.
- **공개하지 않는 것:** 부작용·금기·상호작용·간호 목록, 상품명, 원문 문장(개수만 공개). 용량·투여 간격은 콘텐츠에 넣지 않는다.
- **교수님 강조:** 전사본이 없으므로 0건이다. 슬라이드 별표·반복 등장은 따로 세고 강조로 적지 않는다.
- **미생물 모형:** `tools/blender/micro/microbes.py`(bacterium·virus·yeast 원형) + `cell_specs.json`의 `mic.*` → `python tools/anatomy/micro_build.py --kinds cells --only "^mic\."` → `make_micro_scenes` → `make_micro_catalog` → `make_asset_manifest` → `tools/content/pharm/make_microbe_manifest.py`.
  - PROCEDURAL_CONCEPTUAL이고 형태·염색 계열의 대표다. 특정 종 모형이라고 쓰지 않는다. 크기·두께·개수는 근사다.
  - 자료에 성분 설명이 없는 구조(항산성균 세포벽 등)는 만들지 않는다.
  - 배양·배지·실험 절차·병원성 강화·내성 유도·유전자 조작은 다루지 않는다.
- **리보솜:** 세균 50S/30S 문제는 세균 모형의 70S 리보솜만 가리킨다. 진핵 `org.ribosome`을 쓰지 않는다.
- **구조 고르기 대상:** 반복(인스턴스) 노드는 대상이 될 수 없다(`org.cytoskeleton.microtubule`, `org.nucleus.nuclear_pores`, 단위 장면의 `cells_*`). 검사 오류 "반복 구조라 위치를 정할 수 없음"이 나면 대상을 바꾼다.
- **보고서:** `python tools/content/pharm/make_step08_reports.py --leaks <건수 JSON>`(문제 검증·약리/미생물 범위·항균제 검증·필요 모형·게임 동기화). 브라우저·성능·회귀 보고서는 실제 실행 결과만 손으로 적는다.
- **시험:** `ux-scenarios` A의 과목 목록 수는 `index.json`에서 센다(콘텐츠가 늘어도 시험을 고치지 않는다).

## 기전 우선 약리 학습 FLOW (STEP 08-R, 2026-12-03)
- **QUIZ와 FLOW를 나눈다:** 기존 단원(`play.html`, 질문 → 정답)은 그대로 두고, 기전 탐험은 `flow.html?m=<id>&mode=observe|guided|reason|lab&drug=&step=`로 따로 연다. FLOW는 기전 학습 목록의 **약리학 과목 칸**에 약리 단원별로 들어간다(사용자 결정 2026-12-04: FLOW만 모으는 칸·목록을 따로 만들지 않는다. `mechanisms.html`은 약리학 목록으로 넘기기만 한다). 단원 이름은 `index.json`의 `chapter`(약리 계층 단원)다.
- **같은 타임라인, 다섯 방식:** 관찰·가이드·암기·추론(예측 → 결과)·실험(비교 패널, 자동 재생 없음). 가이드·암기는 QUIZ와 같은 뜻이다: 가이드 = 정답 줄을 보며 입력(입력과 맞는 글자 강조), 암기 = 정답을 숨기고 입력(사용자 지적 2026-12-04). 정상 ↔ 약물은 표시 전환이 아니라 Python 모델을 다시 계산하고 애니메이션(박동 속도, 분자 무대)까지 바꿔야 한다.
- **데이터:** `content/mechanisms/*.json`은 `python tools/content/pharm/make_mechanism_flows.py`로 만든다(직접 고치지 않음). 추론 정답은 생리 엔진으로 계산하고 손으로 적지 않는다. 직접 효과와 2차 효과를 배지로 나눈다. 모델이 MIXED·UNKNOWN을 내면 고치지 않는다.
- **Python:** `py/mechanism.py`(load·at·values·check, 수업 문법). Worker `WORKER_VERSION` 08r-1.
- **분자 무대:** `js/mechanism/molecular-stage.js`(gpcr·transporter·wall·organs). PROCEDURAL_CONCEPTUAL이며 실험 구조가 아니다. 이름표는 캔버스 표시 크기로 투영한다. 장면을 바꿀 때는 veil + 준비 확인(`SCENE_NOT_READY` 경고)을 거친다.
- **엔진 확장(일반 기능만):** `engine.tickers`, `director.load({config})`, `director.show(shot)`. 콘텐츠별 코드를 엔진에 넣지 않는다.
- **근거:** 강의자료에서 확인하지 못한 분자 단계(Gs·AC·cAMP·PKA, NKCC2·TAL, PBP)는 `unverified` 배지를 단다. 부작용·금기·상호작용·상품명·용량은 넣지 않는다.
- **헤드리스 Edge 시험은 사용자 승인 뒤에만** 1~2개 작업으로 돌린다(PC가 멈춤). 멈출 때는 node·Edge 프로세스를 모두 끈다. 평소 확인은 앱 브라우저에서 한다.
- **R4(나머지 단원 확대)는 사용자의 명시적 평가·승인 뒤에만** 한다. 문서는 `docs/development/step08r/`.
- **약리 퀴즈 = 기전 사슬 (R4, 2026-12-03 사용자 요청):** 약리 단원 9개(rx.*)의 원본은 `tools/content/flow_lessons_rx.py`다(`flow_lessons_06.py`의 rx.*는 예전 기록, 빌드에서 쓰지 않음). 약물마다 붙는 곳 → 세포·장기 → 전신 순서로 묻고, 앞 답이 다음 질문의 출발점이어야 한다. 간호 판단(알레르기·투여·복용 교육) 문제는 기전 사슬 안에 두지 않고 단원 끝 "간호 판단(기전과 별개)" 묶음에 둔다(STEP 08 REBUILD). 사실을 따로 늘어놓는 목록 문제(부작용 모두 고르기 등)를 다시 넣지 않는다. 사슬 이름은 질문 머리말과 HUD 칸에 보이므로 정답을 쓰지 않는다. 생리 단계는 모니터 결과가 정답 방향과 같은지 확인하고, 반사는 `scenario_start` + `feedback_step`으로 만든다(`causal_apply`만으로는 심박수가 바뀌지 않음).
- **기전 우선 재구성 원칙 (STEP 08 REBUILD, 2026-12-03, 이전 08·08-R 콘텐츠 규칙보다 앞섬):**
  - **한 FLOW = 한 기전.** 다른 약물·다른 기전·내성·간호(알레르기·투여·복용 교육)·부작용을 같은 FLOW에 넣지 않는다. 다른 기전과의 비교는 끝 쪽 `contrast` 단계 하나에서만.
  - **계층:** 과목 → 단원 → 분류 → 기전 모듈 → FLOW. 원본 `tools/content/pharm/mechanism_registry.py`(PHARM_/MICRO_HIERARCHY, PROFILES, TARGETS) → `content/mechanisms/hierarchy.json` → `mechanisms.html`.
  - **약물 기전 프로필 필수 칸 17개**(drug_id … validation_status). FLOW의 약물은 프로필의 기전·주 표적과 같아야 한다.
  - **기전 혼합 검사기 `REG.validate()`를 통과해야 생성기가 파일을 쓴다.** 검사기를 끄거나 규칙을 약하게 바꾸지 않는다. 걸리면 콘텐츠를 고친다.
  - **단계 순서:** 정상 구조 → 정상 기능 → 표적 → 약물 → 표적 변화 → 결과 변화 → 정상↔약물 비교(`alternate`) → 2차 결과 → 정리. 관찰·가이드·추론은 같은 데이터를 쓴다.
  - **질문:** 타이핑은 핵심 연결(`key`)에서만, FLOW당 4개까지. 한 문제에 선택지와 타이핑 입력창을 함께 보이지 않는다(Play도 객관식이면 입력창을 숨김, `js/play/question-panel.js`).
  - **근거:** 강의자료에서 실제로 읽은 쪽만 적는다. 강의에 없는 내용은 `supplementary`(화면 "보충 설명(강의 외)"). 강의끼리 다르면 SOURCE_CONFLICT로 기록. 교수님 강조는 근거 없이 만들지 않는다.
  - **안전:** 배양·병원성 강화·내성 획득·유전자 조작·실험 절차는 만들지 않는다. 내성은 개념 시각화만.
  - **상태 값:** NOT_STARTED, SOURCE_REVIEWED, MECHANISM_DEFINED, ASSET_READY, ANIMATION_READY, FLOW_PLAYABLE, SOURCE_VALIDATED, BROWSER_VALIDATED, USER_REVIEWED.
  - **원본:** 항균제 FLOW `tools/content/pharm/antimicrobial_flows.py`, 보고서 생성 `tools/content/pharm/make_rebuild_reports.py`, 문서 `docs/development/step08rebuild/`. 무대 키트에 `ribosome`(`mode: tetra|amino|macro`) · `folate`(엽산 경로, `tmp`로 트리메토프림 비교) · `dna`(복제·선회효소) 추가, wall 키트는 `mode: lactam|vanco`(단계: 결손 4 · 돌출 5 · 용해 6). `pump`(mode nak|hk) · `axon` · `beta`(β세포, `glucose: low|high`) · `nucleotide`(5-FU)도 있다. 약물 `stage_params`는 단계 무대 값을 덮어쓰므로 약 이름만 둔다. FLOW는 15개(항균제 7 · 자율 2 · 이뇨 1 · 디곡신 · 국소마취제 · PPI · 설포닐유레아 · 5-FU, 원본 `tools/content/pharm/unit_flows.py`). FLOW가 있는 단원은 약리학 목록에서 퀴즈 대신 FLOW 카드(`index.json`의 `replaces_quizzes`, `js/app/data.js` `swapFlows`). **기존 약리 QUIZ 9단원(rx.*)은 전부 비공개다(사용자 결정 2026-12-04):** `tools/content/lesson_meta.json`의 `private` → `register`가 status `PRIVATE`·playable false로 적고, 앱 목록·준비 중·`play.html?lesson=` 직접 주소 모두에서 숨긴다. 파일은 지우지 않는다.
  - **승인 전 대량 재생성 금지.** 약리 QUIZ 9단원의 간호 판단 분리는 끝났다(2026-12-03 승인). 자동 탐지는 '환자'라는 말만으로도 걸리므로 사람이 읽고 기전 질문은 사슬에 남긴다(`MECHANISM_SEPARATION_AUDIT.csv`의 KEPT_MECHANISM).
- **테스트:** `python tests/test_mechanism.py`(505, 8장 = REBUILD 규칙과 섞은 문서 검출), test_lesson·test_physiology_lesson·test_question_types. 화면 작업 목록은 `tests/flow-scenarios.mjs`(승인 필요).
