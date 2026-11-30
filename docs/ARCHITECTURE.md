# NURSE FLOW 3D — 아키텍처 (STEP 01)

```
메인 스레드 (화면)                                   Web Worker (게임 로직)
┌─────────────────────────────────────────┐      ┌──────────────────────────────┐
│ main.js            Sandbox UI 연결        │      │ py-worker.js                 │
│  ├ engine/viewport.js                    │      │  └ Pyodide 0.26.4            │
│  │   Scene·Renderer·Camera·Light·Helper   │ msg  │      └ py/sandbox3d.py        │
│  │   OrbitControls·반응형·렌더링 루프·선택   │◀────▶│         (dict·list 상태,      │
│  ├ engine/object-manager.js              │      │          명령 리스트 생성)      │
│  │   ID로 생성·변경·제거, 보간(tween)         │      └──────────────────────────────┘
│  ├ engine/command-runner.js              │
│  │   Python 명령 → 객체 관리 모듈 호출       │
│  └ python/py-client.js                   │
│      Worker 시작·Promise 호출·시간 초과      │
└─────────────────────────────────────────┘
```

## 원칙
1. **Python은 Three.js를 모른다.** `sandbox3d.py`는 객체 상태(dict)를 관리하고 명령 리스트를 돌려줄 뿐이다.
2. **Three.js Mesh는 `object-manager.js`만 만진다.** 다른 모듈은 ID로 요청한다.
3. **Python은 이벤트 때만 호출한다.** 버튼, 입력 같은 이벤트 때만 부르고 렌더링 프레임마다 부르지 않는다. 프레임별 보간은 JS가 맡는다(`duration`).
4. **좌표는 `[x, y, z]` 리스트, 회전은 도(degree) 단위다.** Y축이 위쪽이다.
5. **명령에는 고유 `id`가 있다.** `command-runner`는 같은 명령을 두 번 실행하지 않는다.
6. **Python 상태와 3D 장면은 매 호출 후 대조한다.** 객체 ID 목록이 다르면 로그에 오류를 남긴다.

## Worker 메시지

| 방향 | type | 내용 |
|---|---|---|
| main → worker | `init` | pyodideBase, pyBase, files |
| main → worker | `call` | id, fn, args |
| worker → main | `status` | 로딩 문구 |
| worker → main | `ready` | python, pyodide 버전, ping 결과 |
| worker → main | `init-error` | kind(cdn, engine, python), detail |
| worker → main | `result` | id, ok, value 또는 error |

Worker는 허용 목록(`ALLOWED`)에 있는 함수만 실행한다.

## Python → JS 명령

```json
{ "id": 1, "op": "clear",  "target": null }
{ "id": 2, "op": "create", "target": "box-1",
  "object": { "id": "box-1", "kind": "box", "name": "정육면체",
              "position": [-2.5, 0.5, 0], "rotation": [0, 0, 0],
              "scale": 1.0, "color": "#e5484d", "visible": true } }
{ "id": 5, "op": "update", "target": "box-1", "position": [-1.5, 0.5, 0], "duration": 400 }
{ "id": 6, "op": "update", "target": "box-1", "color": "#46a758", "duration": 0 }
{ "id": 7, "op": "remove", "target": "box-1" }
```

Python 함수의 반환값은 항상 `{ ok, commands, objects, message }` 형식이다.

## 다음 단계에서 붙일 자리
- **GLB 모델:** `object-manager`에 `kind: 'model'`을 추가하고 GLTFLoader를 쓴다.
- **3차원 경로:** `engine/path3d.js`(CatmullRomCurve3)를 만들고 Python은 경로 ID와 시간만 보낸다.
- **카메라 추적:** `viewport.controls.target`을 보간한다.
- **단면 관찰:** `renderer.localClippingEnabled`를 켜고 재질에 clippingPlanes를 준다.
- **타이핑·진행 규칙:** 보존한 `py/flow_engine.py` 등을 Worker에 함께 싣는다.

---

# STEP 02 — 3D Object Management & Camera System

```
main.js (조립)
 ├ viewport.js ─────────── renderer · scene · camera · OrbitControls · 루프(onFrame) · 컨텍스트 손실
 ├ resource-tracker.js ─── Geometry/Material/Texture 참조 수 (0일 때만 dispose)
 ├ object-registry.js ──── ID ↔ Object3D, 부모/자식, info(), snapshot(), resolvePick()
 │   ├ object-manager.js ─ 기본 도형·그룹 생성, 변환 보간, whenSettled()
 │   └ model-loader.js ─── GLTFLoader(+Draco/Meshopt), 진행률, 구조 분석, 로컬 파일 세트
 ├ material-controller.js  상태 색·투명도 | 강조 | 격리·고스트 | 단면  (Mesh별 복제 재질)
 ├ selection-controller.js Hover · 클릭(드래그 구분) · 선택 상자
 ├ camera-controller.js ── focus · overview · preset · animateTo · setFollowTarget
 ├ clipping-controller.js  X/Y/Z 평면, 전체/선택 범위, 반전
 ├ scene-manager.js ────── scenes.json → 생성/전환/초기화/이전 장면 (토큰으로 늦은 로딩 무시)
 ├ command-runner.js ───── op(STEP 01) + action(STEP 02) 검증·실행
 └ python-bridge.js ────── py-client(Worker) 호출 → command-runner
```

## 프레임 루프 (렌더링마다)
`objects.tick(dt)` 보간 → `camera.tick(dt)` 카메라 이동·추적 → `selection.tick()` 선택 상자 → `controls.update()` → `render`
Python은 루프에서 부르지 않는다.

## Worker 호출 이름
`"모듈.함수"` 형식이다(예: `scene_commands.demo`). 모듈 없이 부르면 STEP 01의 `sandbox3d`로 본다.
배열과 객체 인자는 Worker에서 `py.toPy`로 Python list/dict로 바꾼다.

## 장면 정의 (content/sandbox/scenes.json)
`scene_id, scene_name, coordinate_system{up, front, unit}, camera_defaults{position, target, fov}, lighting(studio|soft), background, materials{공유 재질}, groups[], objects[], assets[{asset_id, position, fit{size}, optional}], default_visible_objects, python(step01|commands)`
자산 URL과 공개 여부는 상위 `assets{}`에 둔다. 공개하지 않는 자산(`public: false`)은 배포본에 없으므로 `optional: true`로 둔다.

---

# STEP 03-C — 3D Path, Actor & Motion Engine

```
motion-kit.js (조립: Sandbox·Explorer 공용)
 ├ path-engine.js ───────── 경로 데이터 · CatmullRom/직선 곡선 · 호 길이 캐시 · Waypoint/Checkpoint 편집 · 기술 검증 · 표시(레지스트리 밖 overlay)
 ├ actor-manager.js ─────── Actor 기록 + 3D 객체(레지스트리 type 'actor') · 모델별 공유 Geometry/상태별 공유 Material
 ├ motion-controller.js ─── 거리 기반 이동 · Checkpoint 구간 교차 감지 · 분기/순환/전환 · 결과 Promise · session
 ├ motion-commands.js ───── actor_* / path_* / camera_follow 명령 검증·실행 (command-runner의 ctx.motion)
 ├ path-editor.js ───────── 개발자 경로 편집기 + 미리보기 패널 (TransformControls, 핸들 클릭은 capture 단계)
 └ path-geometry-check.js ─ 표본점 ray parity 기하 검사 (버튼으로만, 해부학 검증 아님)
camera-controller.js ────── + startFollow/stopFollow/resumeFollow (follow · first_person), setExtraBounds
command-runner.js ───────── + ctx.motion 위임, wait, results
python-bridge.js ────────── + guard(session): 호출 뒤 장면이 바뀌면 명령을 실행하지 않음
py/scene_commands.py ────── + MOTION 명령 검사, set_paths, route_demo, move_to
py/motion_link.py ───────── 규칙 엔진(game.py) move ↔ 3D 이동 명령 (STEP 03-D용)
```

## 프레임 루프 (STEP 03-C 이후)
`objects.tick` → `kit.tick`(경로 갱신 검사 → Actor 이동) → `camera.tick`(이동 뒤 위치를 추적) → … → `controls.update()` → `render`
- 별도 requestAnimationFrame 루프를 만들지 않는다.
- dt는 viewport가 0.1초로 제한한다.
- Python은 이벤트(버튼, 도착 결과) 때만 부른다.

## 데이터 명세
`docs/development/MOTION_DATA_SPEC.md`

---

# STEP 03-D — Gameplay Integration

```
play.html → js/play/play-main.js (화면 연결)
 ├ play-engine.js ─────── STEP 02 엔진 + 해부학(03-B) + 이동(03-C) 조립. anatomy / sandbox 장면
 ├ gameplay-controller.js 입력 → Python 판정 → 이동 명령 실행·대기 → Python 도착 처리 → 다음 문제
 ├ gameplay-state.js ──── 상태 머신 (loading, ready, waiting_input, checking, transitioning, waiting_choice, paused, completed, error)
 ├ session-manager.js ─── 세션 ID, 학습 시간(일시정지·탭 비활성 제외), 기록 저장(LocalStorage v2)
 ├ learning-mode.js ───── guide / memory / reasoning 노출 정책 (canShowName)
 ├ gameplay-ui.js ─────── 진행 패널, 학습 정보, 문제·피드백, 완료·복습 화면
 └ shared/typing-input.js IME 조합 처리 (STEP v0.1 재사용)
py/lesson.py ─────────── game.py(규칙) + motion_link.py(3D 이동 명령 변환) 묶음 API
py/game.py ───────────── + 힌트, 첫 시도, 이동 취소(cancel_move), 진행률, 기록 v2
py/content_loader.py ─── + version 2 별칭 변환(upgrade), 3D 필드 검사
```

## 정답 한 번의 흐름
1. `submit(text)`: 상태가 checking이 된다.
2. Python `lesson.submit`: 오답이면 waiting 상태로 돌아간다.
3. 정답이면 상태가 transitioning이 된다. command-runner가 이동 명령(wait)을 실행하고, 카메라가 추적한다.
4. 이동 결과를 Python `lesson.arrived`에 보낸다: 이벤트(var, scene) → 도착 초점 → 다음 문제
5. 실패하면 상태가 error가 된다. 재시도나 복구 중에서 고른다.


## 생리 상태 엔진 (STEP 04-C)
- Python(`py/`): `biological_state`(변수·단계·스냅샷·기록) → `formula_engine`(허용 공식, 의존성 순서) → `causal_engine`(방향 전파, 조건·역치·지연·결합 정책) → `feedback_engine`(단계별 되먹임) · `scenario_engine` → `physiology_commands`(JS용 명령, 문맥, begin/commit/rollback, 시각 바인딩 명령 생성).
- `lesson.py`가 학습 흐름에 붙인다: 정답 → begin → 이동 묶음(필수 시각 명령) → arrived → commit / 실패 → rollback.
- JS(`js/physiology/`): `signal-manager`(command-runner의 `signal_emit` 처리, Actor·Path 재사용), `physiology-monitor`(Play 상태·그래프·자유 실험·자동 관찰), `physiology-editor`(Sandbox 편집기). 생리 값은 Python 스냅샷으로만 표시한다.
- Python은 상태가 바뀔 때만 부른다(정답·실험 입력·관찰 시작). 프레임마다 부르지 않는다. 그래프도 상태가 바뀔 때만 다시 그린다.
- 명세: `docs/FLOW_SPEC_v0.1.md` 8장.


## 입자·스트리밍·성능 (STEP 04-D)
```
js/particles/
 ├ particle-pool.js ──── TypedArray 슬롯 풀(생성·반납·재사용, 용량은 늘 때만), Seed 난수
 ├ particle-emitter.js ─ Emitter 정의 검사·상태·발생 개수(품질 배율과 생리 배율 분리)
 ├ instanced-renderer.js 종류별 InstancedMesh / Points, 행렬 직접 기록, Bounding Sphere 갱신, instanceId 선택
 ├ particle-engine.js ── 이동(경로 LUT·분기·무작위·접근·결합·확산·분산), 수명, 명령 처리기(particle_*, emitter_*)
 └ particle-panel.js ─── Sandbox 패널 (장면 데이터의 particle_actions, 스트리밍·LOD·캐시 표시)
js/engine/
 ├ asset-cache.js ────── 원본 보관 + 복제본(Geometry·Material 공유), 참조 수, 예산 정리, 늦은 결과 무시
 ├ asset-streaming.js ── 매니페스트 질의(계통·구조·규모·LOD), 우선순위 큐, 세션, 미리 불러오기, 해제
 ├ lod-manager.js ────── 화면 크기 기준 LOD 교체(있는 수준만), 고해상도 고정 조건, 상태·선택 이어 받기
 ├ quality-manager.js ── Low·Medium·High·Ultra·Auto (왕복 방지)
 └ performance-monitor.js 프레임 간격·처리 시간 분포, Draw Call·삼각형·자원 수, CSV/JSON 내보내기
```
- 프레임 루프: `anim.tick` → `kit.tick`(경로·Hero 이동) → `particles.update`(배경 입자) → `lod.tick`(0.25초마다 판단) → `camera.tick` → render. viewport가 `onFrameTime(간격, 처리 시간)`을 성능 모니터·Auto 품질에 넘긴다.
- Scene Manager는 `cache`가 있으면 모델을 캐시 복제본으로 받고, 장면을 내릴 때 참조를 돌려준다(Sandbox). Play·Explorer의 Anatomy Manager는 기존 로더를 그대로 쓴다.
- Python은 입자를 프레임마다 다루지 않는다. 명령 검사(`scene_commands.check_particle`)와 생리 바인딩(`physiology_commands`, `kind: particles`)만 한다.
- 명세: `docs/FLOW_SPEC_v0.1.md` 9장.


## 전신 해부학 DB (STEP 05-A)
```
raw-data/ · raw-models/ (Git 제외 원본)
  └ tools/anatomy/import_{bp3d,uberon,hra,z_anatomy}.py → tools/out/anatomy/*.json
      └ merge_catalogs.py → content/anatomy/registry/ (개념·관계·용어·매핑·기전)
          ├ validate_registry.py → coverage/validation.json (오류 / 검토 목록)
          ├ build_search_index.py → search-index/ (계통별 조각)
          ├ generate_coverage.py → coverage/coverage.json, docs/development/ANATOMY_*.{md,csv}
          ├ resolve_requirements.py → coverage/requirements-report.json
          └ make_whole_body_scene.py → content/anatomy/whole-body/ (Explorer 전신 시범 장면)
브라우저
  js/anatomy/registry-search.js ─ meta → 필요한 조각만, 8 ms마다 양보
  js/anatomy/registry-panel.js ─ Explorer·Dashboard 공용 검색·상세
  js/anatomy/coverage-dashboard.js ─ coverage.html
```
- 검색 결과는 3D 객체가 아니다. 모델은 장면 자산(지연 로딩)에서만 만든다.
- Python 게임 코드(`py/`)에는 Registry 메타데이터를 보내지 않는다.
- 명세: `docs/FLOW_SPEC_v0.1.md` 10장.

## 전신 모델 라이브러리·Atlas (STEP 05-B)

```
raw-models/ (Git 제외)
  BodyParts3D isa ZIP ──library_plan──▶ 분류·패키지 계획 ──library_build──▶ Blender(bp3d_library_glb) ──▶ assets/anatomy/library/<계통>/bp3d-*.glb (+meta)
  Z-Anatomy Startup.blend ──za_candidates_dump·za_supplement·za_library_extract──▶ assets/anatomy/library/za/za-*.glb (+meta, CC BY-SA)
                                   │
                         make_atlas ▼
content/anatomy/atlas/{scene,structures,library}.json ──library_register──▶ 대장·manifest·docs/ANATOMY_*
                                   │                     merge_catalogs ──▶ Registry model_status(ATLAS_NODE)
explorer.html (?scene=atlas) ◀─────┘
  anatomy-manager: 레이어 = 장면 자산의 layers, 구조 layer_groups(여러 레이어), 4개씩 지연 로딩,
                   영역 상자 보기, soloLayers, neighbors(주변만), default_hidden, presetLayers(?layers=)
  anatomy-explorer: 지연 생성 트리(영역 폴더), 공유 링크(?layers ?view ?dir ?focus&mode), data-ready
```

- **구조 종류:**
  - 모델 구조(`kind: model`): Registry 개념 하나 = 노드 여러 개
  - 상위 구조(`kind: group`): Registry PART_OF·좌우 IS_A. objects는 하위 노드의 합집합
- **기존 장면과의 관계:** 기존 장면은 그대로다. Atlas만 라이브러리를 쓴다(같은 BodyParts3D 좌표, 모델 파일은 따로).

## 미세 구조 라이브러리 (STEP 05-C)

```
tools/anatomy/micro/{cell_specs,model_specs,assembly_specs}.json   (사양: 세포 56·세포소기관·막·분자·조직·기능 단위, JSON 조립)
raw-data/pdb/{entries,ccd} (Git 제외, FILE_MAP.csv sha256)
        │ micro_build.py (Blender 4 병렬, seed·매개변수·공장 버전 05c-1 기록)
        ▼
tools/blender/micro/  lib(도형·재질·Instancer) · cells(형태 원형) · builders(Scene·배치 규칙) · builders_tissue · builders_units · builders_mol(mmCIF 파서)
        │ GLB(Draco) + 인스턴스 사이드카 ──micro_instancer──▶ EXT_mesh_gpu_instancing(Three.js InstancedMesh)
        ▼
assets/anatomy/micro/<종류>/*.glb ──make_micro_scenes·micro_scenes_extra──▶ content/anatomy/micro/{index.json, scenes/<id>.{json,structures,anchors}}
        │ make_micro_catalog ──▶ catalog.json·scale-transitions.json·meta.json·대장 행·docs/MICRO_*·coverage/micro-library.json
        │ make_asset_manifest ──▶ manifest(micro_level, coordinate_system: micro-independent)
        │ merge_catalogs ──▶ Registry: MICRO_MODEL 연결 개념 = CONCEPTUAL (INTEGRATED로 올리지 않음)
        ▼
explorer.html?scene=micro&id=…  (micro-panel: 수준별 목록·배지·상위/하위 링크, fit_on_start)
sandbox.html?scene=mt_a…mt_g     (motion·particles·animation 데이터, make_micro_test_scenes.py)
```

- **좌표:** 미세 장면은 독립 확대 장면이다. 단위는 m이고, `scale_note`에 실제 크기 × 배율을 적는다(예: 1 장면 m = 10 µm). Blender Z-up을 glTF Y-up으로 바꾸는 것은 내보내기와 인스턴스 행렬(G = C·M·C⁻¹)에서 한 번만 한다.
- **노드 이름:** 구조 ↔ 노드 연결에는 Three.js `sanitizeNodeName` 규칙(`[ ] . : /` 제거, 공백 → `_`)을 적용한 이름을 쓴다.
- **스케일 수준:** BODY · ORGAN · TISSUE · FUNCTIONAL_UNIT · CELL · ORGANELLE · MOLECULAR(JS `scale-manager.LEVELS` = Python `scene_commands.LEVELS`).
  - Explorer에서는 URL로 수준을 옮긴다(`from` = 돌아가기).
  - Play `scale_change`에 미세 라이브러리 장면을 쓰려면 장면을 `register`해야 한다(아직 연결하지 않음).


## 해부 연결망·Route Finder (STEP 05-D)

```
tools/anatomy/connectivity/curated_networks.json (교재·강의 근거)   raw-data/uberon/human-view.obo (Uberon 관계, Git 제외)
        └──────────────── make_connectivity.py ────────────────┘
content/anatomy/connectivity/{networks/*, ports, junctions, gates, interfaces, paths(+traced-atlas), scale-links, pathology, manifests, runtime/graph.json·relations.json}
        │ connectivity_validator.py → verification/validation.json, PATH_VALIDATION_REPORT
        │ mechanism_resolver.py(Route Finder로 실제 탐색) → MECHANISM_KNOWLEDGE_GRAPH·REQUIREMENTS, coverage/connectivity.json
        ▼
py/anatomical_graph.py (load·neighbors) + py/route_finder.py (반복 BFS: 매체·운반·Gate·병태·검증 수준·역방향 조건, 캐시)
        ▲ Worker 호출(이벤트 때만)
js/anatomy/anatomy-network.js (불러오기·세션·그리기) ── network-panel.js (Explorer 정보 패널 "연결 관계"·경로 찾기, ?route=)
js/anatomy/path-composer.js (links로 이어진 3D 경로만 합침 → actor_set_path + actor_move route) ── 심혈관 장면 Actor 이동(&play=1)
network-editor.html + js/anatomy/network-editor.js (노드 그래프 편집·검증·되돌리기·JSON·Python 경로 시험)
```

- **좌표:** 연결망 그래프에는 좌표가 없다. 3D는 경로(Path)가 맡는다.
  - 심혈관 장면: 기존 STEP 04 경로
  - Atlas: 05-D 새 중심선 `scene_points`
  - 그 밖의 구간은 구조 경계 상자 중심을 잇는 표시선(점선)이다. 실제 내강 경로가 아니다.
- **미세 장면:** 독립 장면이다(공간 정합 아님). 연결은 `scale_transition`과 Explorer 링크로 한다. Play `scale_change` 등록은 아직 하지 않았다.

## 통합 Atlas (STEP 05-E)

```
explorer.html ─ anatomy-explorer.js(조립) ─ 기존 엔진(js/engine, js/anatomy)
                     └ js/atlas/*  ← content/anatomy/atlas/learning.json ← make_atlas_learning.py
anatomy-quiz.js ─ Worker ─ py/anatomy_quiz.py ─ py/typing_engine.py
atlas-state.js ─ LocalStorage nurseflow.atlas.v1        index.html(홈, 읽기)   play.html(return 링크)
```

엔진 확장: `clipping-controller`(multi 평면), `selection-controller`(반투명 양보), `material-controller`(강조·고스트 세기), `camera-controller`(하단·움직임 줄이기), `anatomy-manager`(스냅샷·비교 장면·실패 재시도·초점 토큰), `anatomy-labels`(계통·사용자·퀴즈 숨김·가림). 기본값은 기존 화면과 같다.

## 의료 시각 시스템 (STEP 05-F)

```
GLB → model-loader(prepare) → visual-kit.upgrade(재질 이름 → 조직) → MedicalMaterial ─ registry ─ material-controller(복제본: 선택·고스트·단면)
viewport.setRenderOverride(post.render): 장면(MSAA·깊이) → AO(반해상도) → [선택 마스크] → 합성(AO·외곽선·톤매핑·sRGB)
quality-manager → quality-profiles → SHARED(질감·부드러운 빛) · 후처리 · 그림자
motion-demos → MedicalMaterial.medMotion(정점 변형·신호 색) · InstancedMesh 입자 · GLB 클립
```

## 용어·다중 선택·단면 마개·경량 콘텐츠 (STEP 05-G)

```
lexicon_*.txt(AI 초안) + Registry + Wikidata(ID 같은 것) + 자료 쪽 색인(비공개) → make_terminology.py → content/anatomy/terminology/atlas-terms.json
  → js/anatomy/terminology.js: 구조의 name_ko를 표시 모드에 맞춰 바꿈(원래 이름 name_ko0) → 라벨·트리·검색·정보·경로가 같은 이름을 씀
selection-controller(modifiers) → anatomy-explorer.pickStructure → anatomy-manager(multi: 목록 · 강조 층 공유) → atlas-ui 다중 선택 상자
clipping-controller 변경 → engine/section-caps.js: 삼각형-평면 교차선 → 닫힌 윤곽(짝홀) → 평면 마개(레지스트리에 등록하지 않음)
flow_lessons_src.py → make_flow_lessons.py(모델·Anchor 찾기, 검사) → content/lessons/flow/<id>/{lesson,scene,structures,paths,actors,animations}.json → 기존 Play 엔진
```
