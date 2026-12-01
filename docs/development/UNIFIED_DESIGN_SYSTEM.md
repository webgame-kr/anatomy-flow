# 통합 디자인 시스템 — Scientific Immersion (STEP 07-B)

원본은 `css/tokens.css` 하나다. `DESIGN_SYSTEM.md`의 파일 역할은 그대로다.

| 토큰 | 밝게 | 어둡게 | 학습 화면 |
|---|---|---|---|
| Background | #f5f5f1 | #10151b | #10151b |
| Side | #ecede7 | #151b22 | #171e26 |
| Surface / Elevated | #ffffff | #1b232b / #232d36 | #1b232b |
| Border | #d8dad2 | #33404a | #35424b |
| Accent | #356e60 | #a4ccbb | #a4ccbb |
| Text / Text-2 / Muted | #26332f / #43514c / #5b6964 | #e7edef / #c4cfd3 / #97a6ae | #e7edef / – / #97a6ae |
| Success / Warning / Error | #2f6b4a / #85560f / #a83f38 | #8fd3b1 / #e6c27a / #f0a090 | 어둡게와 같음 |
| Focus | #b06a1e | #f0b44c | #f0b44c |

- **강조색은 조작에만.** 동맥 빨강·정맥 파랑·신경 노랑 같은 조직 색과 섞지 않는다.
- 모서리 3·5px. 그림자는 떠 있는 것(메뉴·검색)에만 한 종류. 그라데이션은 HUD 뒤 어두운 띠뿐.
- 글자: Pretendard(설치된 경우) → Inter → 맑은 고딕. 12.5 / 15 / 17 / 23px, 굵기 400·600.
- 움직임 120·180·220 ms. 움직임 줄이기에서 0. 3D 카메라는 따로(`INTERACTION_SPEC.md`).
- z: 패널 10 · HUD 20 · 메뉴 30 · 문맥 메뉴 40 · 대화 50 · 알림 60.
- 이전 C 시안의 파란 강조(#476f91)와 따뜻한 바탕(#f8f6f1)은 요구서의 권장 색에 맞춰 바꾸었다.
