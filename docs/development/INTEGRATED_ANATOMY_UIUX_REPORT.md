# 통합 보고서 — 실제 해부학 · 한글 용어 · 디자인 시안 (STEP 06-C + 07-A)

작성 2026-12-01. 실제로 실행한 것만 PASS로 적는다. 커밋·푸시·배포·구매·외부 내려받기는 하지 않았다. 아래 1–22는 Phase 6까지의 기록이고, 통합(Phase 7)과 최종 검증(Phase 8)은 끝의 표를 본다.

1. **개념 모형의 원인:** 네 콘텐츠가 개념 장면 JSON을 시작 장면으로 직접 지정했고, 연출 설정이 `concept`이라 전신 무대를 껐다. 로딩 실패·대체가 아니다(`CONCEPTUAL_MODEL_USAGE_REPORT.md`).
2. **바꾼 파일:** 새 `js/play/body-shots.js`(전신 연출), `js/play/body-pulse.js`(신호 빛), `js/demo-storage.js`, `tools/content/make_body_scene.py`, `tools/anatomy/merge_korean_mapping.py`, `term-review.html`, `prototypes/`. 고침 `camera-director.js`(kind: body), `play-engine.js`(loadAnatomy·sceneInfo), `signal-manager.js`(setBody), `gameplay-controller.js`(바인딩 고르기·일시정지), `physiology-monitor.js`·`cycle-panel.js`(접기·칩), `terminology.js`·`registry-search.js`(새 이름), `make_physiology_lessons.py`·`make_cardiac_lesson.py`·`make_cinema.py`.
3. **Atlas와 Play:** 같은 GLB·로더·레지스트리·용어 데이터. 상태(선택·투명도·생리)는 화면마다 따로 — PASS
4. **GLB 연결:** 장면 자산 24개 모두 로딩 — PASS
5. **전신 카메라:** PASS
6. **혈압 조절:** RAAS·압력수용체 반사·혈역학·심장주기에서 구체 장기 0 — PASS
7. **전체 콘텐츠:** 24개 완주. 실제 전신 5개(anatomy 1 + body 4), 전신 무대 + 확대 모형 19개 — PASS(19개의 확대 모형은 개념 모형)
8. **용어 입력:** 17,952행, ID 일치 100%
9. **병합:** 후보 17,111개 비공개 병합, 공개 반영 463개
10. **기존 확정 841개:** 바뀐 것 0 — PASS
11. **새로 확인:** 463(ChatGPT 후보에서 318). 전문가 검토 0
12. **한글 후보:** 이름이 있는 후보 10,921개(비공개, REVIEW_ONLY)
13. **남은 미확정·충돌:** 후보 없음 6,166, 충돌 24, 교재가 다른 이름 391
14. **활용한 자료:** 쪽 5,506(교재 2,296)의 영한 짝 자동 대조, 직접 다시 본 쪽 11곳. 콘텐츠의 생리 내용은 이전 단계에서 대조한 것을 그대로 썼다(새 생리 내용 없음)
15. **UIBowl:** MCP BLOCKED(401, 로그인 필요). 공개 웹만 봄
16. **레퍼런스:** 연 화면 35, 못 연 화면 5 — PASS(목표 30)
17. **시안:** A·B·C 모두 동작 — PASS
18. **실행 경로:** 로컬 서버에서 `prototypes/index.html`
19. **회귀:** PASS(`UI_REGRESSION_TEST_REPORT.md`)
20. **성능:** 개발 PC 16.7 ms, 휴대전화 NOT TESTED
21. **못 한 것:** `REMAINING_LIMITATIONS.md`, `REMAINING_MODEL_GAPS.md`
22. **사용자 검토:** `DESIGN_COMPARISON.md`의 다섯 가지 + 실제 플레이 의견

| 단계 | 상태 |
|---|---|
| Phase 0 감사 | PASS |
| Phase 1 실제 해부학 | PASS |
| Phase 2 용어 | PASS(자료 범위. 전체 확정은 아님) |
| Phase 3 연출 | PASS(자동 시험) |
| Phase 4 레퍼런스 | PARTIAL(UIBowl MCP 인증 필요) |
| Phase 5 시안 | PASS |
| Phase 6 사용자 검토 | 완료: A·B·C 조합 |
| Phase 7 운영 화면 통합 | PASS(`DESIGN_SYSTEM.md`·`APP_INFORMATION_ARCHITECTURE.md`) |
| Phase 8 최종 검증 | PASS(개발 PC, `UI_REGRESSION_TEST_REPORT.md`). 실제 휴대전화 NOT TESTED |
