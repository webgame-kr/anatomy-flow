# STEP 05-D 보고서 — 해부 연결망 · 의학 지식 그래프 · 교재 기반 기전 통합

작성: 2026-11-30 · 상태: 구현 완료, **커밋·푸시 전**(사용자 승인 대기)

- **결과 표기:** 실제로 실행한 테스트만 PASS로 적었다. 실행하지 않은 항목은 NOT TESTED다.
- **검토 상태:** 전문가 검토 기록은 0건이므로 EXPERT_REVIEWED는 하나도 붙이지 않았다.
- **내강 검증:** 실제 내강 데이터가 없어 LUMEN_VALIDATION_CHECKED도 0건이다.

---

## 1. 실제 STEP 05-C+ 완료 상태

요구서는 05-C+에서 아래 파일과 모델이 만들어졌다고 가정한다. 실제로 확인한 결과는 다음과 같다.

| 요구서가 가정한 것 | 실제 |
|---|---|
| `STEP_05C_PLUS_REPORT.md` | **없음**. 05-C+ 보고서는 `TEXTBOOK_BASED_MEDICAL_VALIDATION_REPORT.md`다. |
| `MICRO_ANATOMY_GAPS_UPDATED.md`, `MICRO_SCALE_LINKS.json`, `PATHOLOGY_ASSET_CATALOG.json`, `MEMBRANE_ORIENTATION_AUDIT.md` | **없음** |
| 탄력·섬유연골, 조혈모세포, 달팽이관 털세포, 엔도솜, 미오글로빈, 스테로이드, AlphaFold 구조, 판막 조직, 죽상경화반, 침샘, 가슴샘, 성장판, 가로다리 주기 | **만들지 않았음** |
| BBB, 망막, 안뜰기관, 뇌하수체, 손상 피부(욕창·상처치유 단계) | 05-C+에서 **실제로 만듦** |

- **처리 방식:** 없는 자산을 05-D에서 새로 만들지 않았다.
  - 기전 준비도 검사에서 `MISSING_ASSET`으로 판정했다(시험 K·N).
  - `CONNECTIVITY_GAPS.md`에 남겼다.
- **미세 장면 연결:** `MICRO_SCALE_LINKS.json` 대신 이번 단계에서 `content/anatomy/connectivity/scale-links/`(77개)를 만들었다.

## 2. 교재·강의 확인 결과

- **이번 단계에서 직접 연 쪽:**
  - 3주 강의 p18–24, 42, 44
  - 배뇨요구 강의 p4–7
  - 1주 강의 p49
  - 건강사정5 p5–6
- **05-C+에서 확인한 쪽:** 근거 별칭으로 재사용했다(`tools/references/evidence_src.json`).
- **새 근거 별칭:** R.N1, R.N3, R.HA5, R.HA6, R.AT, R.FU
  - 공개 파일에는 별칭·과목·쪽만 둔다.
  - 파일 경로는 비공개 `references/…/REF_ALIASES.json`에만 있다.
- **교재 대조 결과:** 관계별 근거와 상태는 `TEXTBOOK_CONNECTIVITY_AUDIT.csv`에 있다.
  - 교재·강의 연결망 관계: 239개
  - 근거가 확인되지 않은 관계: 11개. `SOURCE_INSUFFICIENT`로 두고 검토 목록에 올렸다.
- **원본을 열지 않은 쪽·시간대는 적지 않았다.** 녹음 전사본은 이번 단계에서 쓰지 않았다.

## 3. 만든 연결망 (11개 계통)

| 계통 | 교재·강의 연결망(원본 `curated_networks.json`) |
|---|---|
| 심혈관 | 폐순환, 체순환(심장), 정맥 환류, 미세순환, 콩팥 순환, 간문맥, 동맥 가지, 정맥 합류 |
| 호흡 | 기도(코안 → 호흡세기관지 → 폐포) |
| 소화 | 소화관, 담즙·이자액, 흡수(포도당·아미노산·지질) |
| 비뇨 | 소변 흐름(사구체 → 세관 → 집합관 → 요관 → 방광 → 요도) |
| 림프·면역 | 림프 흐름, 면역세포 발생 |
| 신경 | 시냅스, 신장반사, 굴곡(회피)반사, 동공빛반사, 배뇨반사, 안뜰, 시각 전달, 장신경 |
| BBB | 교환 인터페이스(뇌 모세혈관 ↔ 뇌 조직, 장벽 모델 = 05-C+ BBB) |
| 내분비 | 시상하부–뇌하수체–생식샘, –갑상샘·부신, 이자·위장관 호르몬, RAAS |
| 근골격 | 근방추 신장 예, 신경근육접합부 신호 |
| 피부 | 병태 상태(욕창·상처치유)와 미세 장면 연결 |
| 생식 | 남성 정자 경로(SPERM_FLOW_TO), 여성 난자 경로(OOCYTE_FLOW_TO) |

- **Uberon 공식 관계 2,005개를 더했다(SOURCE_FOUND):**
  - 혈관 분지·합류·공급·배액
  - 신경 지배
  - 근육 이는곳·닿는곳
  - 관 흐름
- **Uberon에서 제외한 것:**
  - 조건부 공리(GCI)는 읽지 않았다.
  - 신경·뼈의 "가지" 관계는 구조 관계(STRUCTURAL)로 두고 이동 그래프에서 뺐다.
- **SUPERSEDED:** 교재 연결망이 같은 구간을 더 자세히 정의하면, 해당 Uberon 흐름 관계를 `superseded_by_curated`로 표시하고 탐색에서 뺐다. 예: 방광 → 요도의 Gate를 우회하던 관계.

## 4. 연결망 수치

| 항목 | 수 |
|---|---|
| 노드 | 1,911 (Registry에 없는 논리 노드 `cx.*` 23) |
| 관계 | 2,244 (교재·강의 239 · Uberon 2,005) |
| Port | 756 (기존 경로 Checkpoint에 붙은 Port 60, 나머지 LOGICAL_PORT) |
| Junction | 109 |
| Gate | 11 |
| 교환 인터페이스 | 13 |
| 미세 장면 연결 | 77 |
| 병태 상태 | 3 (욕창, 상처치유, 요도 폐쇄 시험용 `test_only`) |
| 실제 3D 경로 | 24 (기존 22 + 05-D 새 중심선 2) — 기하 검사 19, **내강 검증 0** |
| 3D 경로가 붙은 관계 | 36 / 2,244 |

- **세 가지 수를 따로 센다:** 등록된 관계 수, 실제 3D 경로 수, 기하 검사를 마친 수는 서로 다르다.
- **3D 경로가 없는 관계가 대부분이다.** 이 관계들은 화면에서 회색 점선(논리)으로만 그린다.

## 5. 데이터 구조 (요구서 9·10장)

- **관계 필드:** `edge_id`, 출발·도착 ID, 관계 종류·분류, `network_type`, `direction`, 이동 대상, Port, path·gate, 조건, 장면 전환, 근거, 검증·기하 상태, 한계
  - 명세는 `docs/FLOW_SPEC_v0.1.md` 11장에 있다.
- **관계 종류:** 요구서 10장 이름을 쓴다. 생식 경로용으로 SPERM_FLOW_TO와 OOCYTE_FLOW_TO 두 개를 더했다.
- **생성된 파일:**
  - `content/anatomy/connectivity/`: networks, ports, junctions, gates, interfaces, paths, scale-links, pathology, manifests, verification, `runtime/graph.json`(138 KB), `runtime/relations.json`
  - 모두 생성기 결과물이므로 직접 고치지 않는다.

## 6. Route Finder (Python, 수업 범위 문법)

- **파일:** `py/anatomical_graph.py`, `py/route_finder.py`
  - class·try·재귀·enumerate·zip·`sorted(key=)`·딕셔너리 컴프리헨션을 쓰지 않았다.
  - Worker 허용 목록에 추가했고 `WORKER_VERSION`을 05d-1로 올렸다.
- **탐색 방식:** 반복문 BFS. 상태는 (노드, 운반 매체에 실렸는지)다.
  - 물질은 교환 인터페이스(흡수·여과·확산·분비)를 지난 뒤에만 혈액·림프·소변·여과액·조직액을 따라간다.
  - 역방향은 `allow_reverse`가 있을 때만 쓴다. 양방향 교환 인터페이스는 예외다.
- **탐색 옵션:** 닫힌 Gate, 병태 BLOCK, 최소 검증 수준(ANY·SOURCE·LECTURE·EXPERT), 연결망·관계 필터
- **캐시:** 모든 옵션을 키로 쓴다.
- **실패할 때:** `reasons`를 돌려주고 연결을 새로 만들지 않는다.
- **결과 필드:**
  - 노드·이름·관계(관계별 검증·기하 상태)
  - 3D 경로, 3D가 없는 구간, Gate, 장면 전환, 미검증 구간
  - 전체 검증 수준(가장 약한 구간을 따름)

## 7. 시범 기전 A–Q 결과

`mechanism_resolver.py`가 각 기전의 경로를 Route Finder로 실제로 탐색해 판정했다.

| 시험 | 기전 | 판정 | 주된 이유 |
|---|---|---|---|
| A | 혈액순환(심장 → 신장) | PARTIALLY_READY | 대동맥·콩팥동맥 3D 경로는 있음. 소동맥 이하는 논리·미세 장면 |
| B | 폐환기와 기체 교환 | PARTIALLY_READY | 기도 3D 경로 없음. 호흡막 교환은 미세 장면 |
| C | 포도당 소화·흡수 | PARTIALLY_READY | 장 내강 → 융모 모세혈관 → 간문맥 논리 경로 |
| D | 인슐린 작용 | MISSING_RULE | 표적세포·수용체·GLUT4 이동 자료 미확인, 혈당 변수 없음 |
| E | 소변 생성 | PARTIALLY_READY | 여과·세관 경로 있음. 3D는 없음 |
| F | RAAS | INSUFFICIENT_EVIDENCE | ACE(폐) 단계 강의 근거 미확인 |
| G | 배뇨 반사 | PARTIALLY_READY | 신경 경로 논리 4단계(강의 p4–7) |
| H | 림프순환 | INSUFFICIENT_EVIDENCE | 조직액 → 림프 인터페이스 근거 미확인 |
| I | 근수축 | MISSING_RULE | 근형질세망 Ca²⁺·가로다리 순환 자료·모델 없음 |
| J | 상처 치유 | MISSING_RULE | 단계 전환·병렬 이벤트 타임라인 없음 |
| K | 죽상경화 | MISSING_ASSET | 죽상경화반 모델·교재 근거 없음 |
| L | 감각 전달(시각·평형) | PARTIALLY_READY | 막대세포 → 양극세포 → 신경절세포 → 시신경 |
| M | 혈액뇌장벽 | PARTIALLY_READY | BBB 교환 인터페이스(05-C+ 모델), 3D 경로 없음 |
| N | 세포내이입 | MISSING_ASSET | 엔도솜 모델·교재 근거 없음 |
| O | 성장판 골화 | **BLOCKED** | `age_group: growing`이 필요한데 기본 상태는 성인, 성장판 모델 없음 |
| P | 뇌하수체 호르몬 조절 | PARTIALLY_READY | 되먹임은 앞엽 억제로만 등록 |
| Q | 생식세포 이동·태반 교환 | INSUFFICIENT_EVIDENCE | 태반 교환 인터페이스 근거 미확인 |

- **READY는 0개다.** 3D 경로가 끝까지 이어진 기전이 없기 때문이다.
- **전체 48개(시범 17 + Registry 기전 31):**

  | 판정 | 수 |
  |---|---|
  | PARTIALLY_READY | 8 |
  | MISSING_RULE | 3 |
  | INSUFFICIENT_EVIDENCE | 3 |
  | MISSING_ASSET | 2 |
  | BLOCKED | 1 |
  | MISSING_CONNECTION | 23 |

- **자세한 내용:** `MECHANISM_REQUIREMENTS_REPORT.md`, `MECHANISM_KNOWLEDGE_GRAPH.json`

## 8. 부정 테스트 (요구서 45장, 모두 PASS)

`python tests/test_route_finder.py` — **42/42 PASS**

| 부정 조건 | 결과 |
|---|---|
| 혈액이 폐포 공기 공간으로 흐르지 않음 | PASS (대조: CO₂는 양방향 교환으로 통과) |
| 혈액이 사구체를 지나 요관에 들어가지 않음 | PASS |
| 신경 신호가 혈관을 따라 이동하지 않음 | PASS |
| 소화물이 장벽을 지나지 않고 혈관에 들어가지 않음 | PASS |
| 호르몬이 표적이 아닌 곳(망막)으로 가지 않음 | PASS |
| 닫힌 Gate(대동맥판)를 지나지 않음 | PASS |
| 정상 혈류의 반대 방향을 조건 없이 쓰지 않음 | PASS (대조: `allow_reverse`이면 1단계 허용) |
| 병태(요도 폐쇄 시험)를 켜면 방광 → 요도가 막힘 | PASS (대조: 끄면 정상) |
| 속요도조임근이 닫히면 배뇨 경로 없음 | PASS |
| 없는 구조는 연결을 만들지 않고 실패 이유를 돌려줌 | PASS |
| LECTURE 수준을 요구하면 근거 부족 구간에서 멈춤 | PASS |
| 모델·경로가 없는 구간을 3D 경로 확보로 표시하지 않음 | PASS |
| 구조 관계(IS_A·PART_OF·인접)가 이동 그래프에 없음 | PASS |

## 9. 연결망 검사기

`connectivity_validator.py` → **오류 0**, 검토 34건

- **오류 검사 항목:**
  - 없는 노드·Port·Gate·path
  - 자기 참조, 매체 불일치, 좌우 불일치
  - 통과할 수 없는 Gate, 근거 없는 상태
  - 계층 관계를 경로로 쓴 것, 중복 관계, 잘못된 장면 전환, 병태 참조
- **검토 34건:**
  - Registry에 없는 논리 노드 23
  - 근거 자료 미확인 11
- **정상 순환 고리:** 혈액 순환 고리는 정상 생리이므로 오류로 치지 않고 기록만 한다.
- **경로 연속성:** path `links` 연속성 결과는 `PATH_VALIDATION_REPORT.md`에 있다.

## 10. 3D Path Composer와 새 중심선

- **Path Composer**(`js/anatomy/path-composer.js`)는 경로 결과를 세 가지 조각으로 나눈다.
  - 3D 경로(path)
  - 논리(logical)
  - 장면 전환(scene)
- **조각을 잇는 규칙:**
  - 기존 경로의 `links`로 이어진 경우만 합친다. **간격을 직선으로 잇지 않는다.**
  - 복합 경로의 수준은 가장 약한 조각을 따른다.
- **새 중심선 2개**(`paths/traced-atlas.json`, Atlas 좌표):
  - 대동맥 → 오른콩팥동맥: APPROXIMATE, 5.7 cm, 메시 밖 비율 0.012
  - 대동맥 → 왼콩팥동맥: GEOMETRY_CHECKED, 3.7 cm
  - 외부 표면 메시 기준이므로 내강 검증이 아니다.

## 11. Gate · 교환 인터페이스 · 병태

- **Gate 11개:** 판막 4개, 조임근, 유문 등
  - 열림·닫힘 조건, 허용 방향, 이동 대상, 생리 상태 의존을 갖는다.
  - 개폐 **상태** 모델일 뿐이다. 실제 변형이 아니다.
  - 생리 상태 이름만 적었고, Biological State Engine에 실제로 연결하지는 않았다(**미연결**).
- **교환 인터페이스 13개:** 호흡막, 사구체 여과막, 장 융모, 신경근육접합부, BBB 등
  - 장벽 미세 모델 ID, 운반 방식, 허용·차단 물질, 변환을 갖는다.
- **병태 3개:** 기본값은 모두 꺼짐이고 정상 연결망을 덮어쓰지 않는다.
  - 죽상경화는 05-C+에 모델이 없어 연결하지 않았다(`PATHOLOGY_CONNECTIVITY_REPORT.md`).
  - 상처치유·욕창은 단계별 정지 장면만 있다. 단계 전환 애니메이션은 없다.

## 12. 다중 스케일 연결

- **미세 장면 연결 77개**(`scale-links/`): 관계의 `scale_transition`은 `{micro_scenes, kind: INDEPENDENT_MICRO_SCENE}`다.
  - 미세 장면은 독립 확대 장면이며 공간 정합이 아니다.
- **Explorer:** 화면에서는 보라 ◆로 표시하고, 미세 장면 링크로 이동한다.
- **Play `scale_change` 명령은 아직 연결하지 않았다.**

## 13. Explorer · 게임 화면 연결

![Atlas 경로 찾기](img/step05d-route-atlas.png)
*Atlas 장면에서 경로를 찾은 화면: 좌심실 → 콩팥 쪽. 주황 = 새 중심선 3D 경로, 회색 점선 = 논리 구간.*

![구조의 연결 관계](img/step05d-relations-kidney.png)
*오른콩팥을 선택했을 때 정보 패널의 "연결 관계": 혈액 공급(콩팥동맥)·정맥 배액(콩팥정맥), Uberon 출처 배지.*

![배뇨 반사 경로](img/step05d-route-micturition.png)
*배뇨 반사 경로를 찾은 화면: 4단계, 모두 논리 구간.*

![경로를 따라 Actor 이동](img/step05d-route-play.png)
*`?route=…&play=1`: 조립한 3D 경로를 따라 Actor가 대동맥 끝까지 이동했다.*

![부정 경로](img/step05d-route-negative.png)
*혈액 → 요관 탐색은 실패하고 이유를 보여 준다. 연결을 새로 만들지 않는다.*

- **Explorer 정보 패널 "연결 관계":**
  - 선택한 구조와 직접 이어진 관계만 관계 종류별로 묶어 보여 준다.
  - 검증 상태 배지를 단다.
  - 경로 찾기 입력란이 있다.
- **URL 파라미터:**
  - `?route=시작~목표~대상`
  - `&play=1`: 심혈관 장면에서 Actor를 이동시킨다.
  - `?relations=1`
- **오래된 응답:** 늦게 온 이전 탐색 응답은 세션 번호로 버린다.
- **게임(Play) 연결:** Path Composer의 `actor_set_path`·`actor_move` 명령을 기존 command-runner로 실행한다.
  - 학습 콘텐츠(lesson)에서 Route Finder를 부르는 연결은 아직 없다. **PARTIAL**

## 14. 연결망 편집기

![연결망 편집기](img/step05d-editor.png)

- **위치:** `network-editor.html`(개발자용)
- **기능:**
  - 교재 연결망을 층 배치 SVG로 보여 준다. 3D 경로가 없는 관계는 점선, 근거가 약한 관계는 빨강이다.
  - 관계 필드를 편집하고, 노드·관계를 추가하거나 지운다.
  - 되돌리기·다시하기, 검사 목록, JSON 내보내기·가져오기를 지원한다.
  - 편집한 그래프로 Python 경로 시험을 할 수 있다.
- **한계:** 가벼운 편집기다.
  - 원본 파일을 직접 덮어쓰지 않는다.
  - 3D 화면 안에서 편집하지는 않는다.
  - 대규모 Uberon 관계 편집은 지원하지 않는다.

## 15. Coverage Dashboard

![Coverage](img/step05d-coverage.png)

- `coverage.html`에 "해부 연결망·기전 준비도 (STEP 05-D)" 지표 16개를 더했다. 모든 지표에 분모를 함께 적었다.
- 원본 데이터는 `content/anatomy/registry/coverage/connectivity.json`이다.

## 16. 성능 (측정값)

| 항목 | 값 | 환경 |
|---|---|---|
| graph.json 파싱 / 불러오기 | 1.3 ms / 2.4 ms | 개발 PC CPython |
| 경로 탐색 중앙값 | 0.05–0.07 ms (캐시 ≤ 0.005 ms) | 개발 PC CPython |
| 10배 합성 그래프(5,940 노드) | 불러오기 4.7 ms, 긴 경로 0.7 ms | 개발 PC CPython |
| 브라우저 경로 탐색 | 2–9 ms | 개발 PC 헤드리스 Edge, Pyodide Worker |
| 브라우저 graph fetch / Python load | 247 ms / 15 ms | 같은 환경, 캐시된 페이지 |
| **모바일** | **NOT TESTED** | — |

- 헤드리스 결과를 모바일 성능으로 보고하지 않는다.
- 첫 방문에는 Pyodide CDN 로딩 시간이 더해진다. Atlas 로딩과 겹치면 Python 시작을 한 번 다시 시도한다.

## 17. 회귀 테스트

| 테스트 | 결과 |
|---|---|
| `python tests/test_route_finder.py` | 42/42 PASS |
| `python tests/test_micro_library.py` | 66/66 PASS |
| 기존 Python 테스트 전체(sandbox3d, scene_commands, engine, motion_commands, lesson, cardiac_cycle, biological_state, formula·causal·feedback, physiology_lesson, particle_commands, anatomy_registry, anatomy_library) | PASS |
| `validate_registry.py` | 오류 0 |
| 브라우저 `network-tests.html` | 14/14 PASS |
| 브라우저 motion 32 · animation 26 · particle 41 · physiology 21 | PASS |
| 화면 51개(cdp-shot) | 콘솔 오류 0. Play 15단계 완료 |

- **실패 1건과 수정:** 첫 실행에서 `d-route-A` 화면이 실패했다.
  - 원인: Atlas 로딩 중 Python 시작이 시간 초과됐다.
  - 수정: `waitPython`에 재시도를 넣었다.
  - 결과: 다시 찍은 화면은 통과했다.

## 18. 문서

- **요구서 산출물:**
  - `ANATOMICAL_NETWORK_MANIFEST.json`, `ANATOMICAL_RELATIONSHIP_CATALOG.csv`, `ANATOMICAL_PORT_REGISTRY.json`
  - `ANATOMICAL_INTERFACE_REGISTRY.json`, `ANATOMICAL_GATE_REGISTRY.json`
  - `MECHANISM_KNOWLEDGE_GRAPH.json`, `MECHANISM_REQUIREMENTS_REPORT.md`
  - `TEXTBOOK_CONNECTIVITY_AUDIT.csv`, `ROUTE_COVERAGE_REPORT.md`, `CONNECTIVITY_GAPS.md`, `PATH_VALIDATION_REPORT.md`
  - `PATHOLOGY_CONNECTIVITY_REPORT.md`
  - `MEDICAL_EVIDENCE_REGISTRY.json`(연결망 항목 287개 추가)
  - `SOURCE_CONFLICT_REPORT.md`(기존 C1–C3. Uberon과 교재 연결망의 SUPERSEDED는 충돌이 아니라 세분화라서 추가하지 않음)
- **갱신한 문서:**
  - `CLAUDE.md`: 만드는 순서와 검증 순서를 고정 규칙으로 적었다.
  - `docs/FLOW_SPEC_v0.1.md` 11장, `docs/ARCHITECTURE.md`, `README.md`, `ROADMAP.md`

## 19. 완료 기준 대조

| # | 기준 | 판정 |
|---|---|---|
| 1 | 11개 계통 연결망 | PASS (피부는 병태·미세 연결 중심) |
| 2 | 관계 필드(9장)·관계 종류(10장) | PASS |
| 3 | Port·Junction | PASS (Anchor가 있는 Port는 60/756) |
| 4 | Gate | PARTIAL (생리 상태 엔진 미연결) |
| 5 | 교환 인터페이스 | PASS |
| 6 | 분자·세포 연결 | PARTIAL (분자는 이동 대상 이름 수준) |
| 7 | 병태 연결 | PARTIAL (죽상경화 자산 없음) |
| 8 | Route Finder(Python, 수업 문법, BFS) | PASS |
| 9 | 부정 테스트 | PASS |
| 10 | 3D Path Composer | PASS (직선 연결 없음) |
| 11 | 새 3D 경로 | PARTIAL (2개) |
| 12 | 내강 검증 | BLOCKED (내강 데이터 없음) |
| 13 | 다중 스케일 연결 | PARTIAL (Play `scale_change` 미연결) |
| 14 | 기전 지식 그래프·준비도 검사 | PASS |
| 15 | 교재 기반 기전 추출 | PARTIAL (근거 미확인 11) |
| 16 | 연결망 편집기 | PARTIAL (가벼운 편집기) |
| 17 | Explorer 연결 | PASS |
| 18 | 게임 연결 | PARTIAL (lesson 미연결) |
| 19 | Coverage 지표 | PASS |
| 20 | 성능 측정(데스크톱) | PASS |
| 21 | 모바일 성능 | NOT TESTED |
| 22 | 전문가 검토 | NOT TESTED (0건) |
| 23 | 회귀 테스트 | PASS |
| 24 | 비공개 자료 보호 | PASS (공개 파일에는 별칭·쪽만) |
| 25 | 문서·CLAUDE.md | PASS |

## 20. 남은 한계

- **3D 경로:** 실제 3D 경로가 붙은 관계는 36/2,244뿐이다. 나머지는 논리 연결이다.
- **내강·전문가 검토:** 내강 검증 0, 전문가 검토 0이다.
- **미연결 기능:**
  - Gate와 Biological State Engine 연결
  - Play `scale_change`
  - lesson에서 Route Finder 호출
- **근거 미확인 관계 11개:** 교재 쪽을 더 찾아야 한다.
- **Registry에 없는 논리 노드 23개:** Registry 개념으로 추가할지 검토해야 한다.
- **05-C+에 없는 자산:** 1장 표의 자산 때문에 일부 기전이 MISSING_ASSET 또는 BLOCKED다.

## 21. STEP 05-E 진행 가능 여부

**진행 가능하다.** 연결망·Route Finder·Composer가 데이터 중심으로 동작하고, 회귀 테스트가 모두 통과한다.

05-E(통합 Atlas)에서 먼저 할 일은 다음과 같다.
1. Atlas 좌표로 주요 혈관 중심선을 더 추적한다. 지금 2개뿐이다.
2. Gate를 생리 상태 엔진에 연결한다.
3. Play `scale_change`를 연결한다.
4. 근거 미확인 관계 11개를 교재로 확인한다.
