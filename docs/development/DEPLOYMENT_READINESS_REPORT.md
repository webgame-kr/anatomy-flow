# 배포 준비 (STEP 07 FINAL)

실행: `python tools/validation/deploy_check.py`, `python tools/anatomy/atlas_coverage.py`

| 검사 | 결과 |
|---|---|
| 실행 경로(assets·content·css·js·py) 2,083곳 | 깨진 경로 0(남은 2개: 쓰지 않는 선택 시험 모형, 설명 글 속 이름) |
| 대소문자 불일치 · 대소문자만 다른 파일 | 0 · 0 |
| 절대 경로(/로 시작) | 0 |
| 모듈 import 깨짐 | 0 |
| 바깥 서버 | cdn.jsdelivr.net(Three.js·Pyodide)만 |
| 크기 | 약 184 MB, 가장 큰 파일 8.2 MB |
| 비공개 파일 | 0 |
| 새로고침·깊은 링크 | 로컬 PASS(`#/lesson/…`, `?lesson=`, `?focus=`, `?find=`, `?scene=` 전환) |
| 캐시 | Pages는 10분 캐시. Python 파일은 `WORKER_VERSION`(07-3)으로 새로 받는다 |
| 이번 변경의 실제 배포본 | NOT TESTED(푸시 전). 직전 배포본(ccf8d98)에서는 사용성 64/64, 첫 시작 28초를 쟀다 |

Pages가 잠깐 파일을 못 주면(직전 배포에서 한 번 봄) 학습 화면은 한 번 더 받고, 안 되면 멈추고 알린다.
