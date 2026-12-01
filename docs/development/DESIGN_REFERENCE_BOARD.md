# 디자인 레퍼런스 보드 (STEP 07-A)

2026-12-01에 공개 화면을 브라우저로 열었다. 열어 본 화면 35개, 열지 못한 화면 5개. 로그인이 필요한 앱 안쪽 화면은 보지 못했다. 이미지·로고·코드를 가져오지 않았다.

UIBowl MCP: 서버는 있으나 인증이 필요하다(401). 연결하려면 사용자가 `claude mcp add --transport http uibowl https://uibowl.io/api/mcp` 뒤 로그인해야 한다. 공개 웹 목록만 봤다(BLOCKED: 인증).

| 서비스 | 화면 | 본 패턴 | NURSE FLOW에 쓴 곳 |
|---|---|---|---|
| [Linear](https://linear.app/) | 홈(제품 화면 포함) | 어두운 바탕, 얇은 선, 왼쪽 메뉴 + 본문 + 오른쪽 속성 | A의 세 칸 배치, 얇은 구분선 |
| [Linear](https://linear.app/features) | 기능 소개 | 한 화면에 주제 하나 | 상세 화면의 단락 간격 |
| [Linear](https://linear.app/method) | 글 문서 | 세리프 제목 + 좁은 본문 | 상세 설명의 글 폭 |
| [Linear](https://linear.app/changelog) | 목록 + 검색 | 날짜 열 + 내용 열 | 학습 기록 목록 |
| [Raycast](https://www.raycast.com/) | 홈 | 검색창 하나가 시작점 | Ctrl+K 검색 |
| [Raycast](https://www.raycast.com/core-features/file-search) | 검색 목록 + 미리보기 | 왼쪽 결과, 오른쪽 세부 | 검색 결과에 종류·보조 이름 표시 |
| [Raycast Store](https://www.raycast.com/store) | 목록 | 아이콘 격자 | 쓰지 않음(격자 남용 피함) |
| [Brilliant](https://brilliant.org/) | 홈 | 크림색 바탕, 문제 그림 | C의 바탕색과 톤 |
| [Brilliant](https://brilliant.org/courses/) | 과목 목록 | 그림 + 제목 + 한 줄 설명의 세로 목록 | C의 단원 목록 |
| [BioDigital](https://www.biodigital.com/) | 홈 | 3D 인체 + 짧은 문구 | 의료 톤 참고 |
| [BioDigital Human](https://human.biodigital.com/) | 로그인 | 로그인 벽 | 앱 안쪽은 참고하지 못함 |
| [Complete Anatomy](https://3d4medical.com/) | 홈 | 청록 + 흰색 | A의 색 방향 |
| [Metro Typing](https://metrotyping.kr/) | 시작 화면 | 노선도가 배경, 왼쪽에 글자 메뉴 | B의 홈: 몸이 배경, 왼쪽 글자 메뉴 |
| [Apple Fitness+](https://www.apple.com/apple-fitness-plus/) | 홈 | 큰 사진 + 한 행동 | 이어하기 한 칸 |
| [Interface In Game](https://interfaceingame.com/) | 목록 | 게임별 화면 모음 | HUD 조사 출발점 |
| [Interface In Game — Death Stranding](https://interfaceingame.com/games/death-stranding/) | 게임 화면 목록 | 지도·화물·메뉴 화면, 요소별 거르기 | B의 얇은 위쪽 HUD와 위치 표시 |
| [Mobbin](https://mobbin.com/) | 홈 | 흰 바탕, 큰 글자 | 쓰지 않음 |
| [Refero](https://refero.design/) | 홈 | 왼쪽 분류 + 검색 | 검색 자리 |
| [SaaSFrame](https://www.saasframe.io/) | 홈 | 검색 + 분류 칩 | 필터를 칩 대신 선택 상자로 |
| [UI 용어집](https://tuiella.github.io/ui-glossary/) | 컴포넌트 목록 | 공통·게임·앱 컴포넌트 이름 | 컴포넌트 이름 |
| [Dribbble](https://dribbble.com/tags/medical-dashboard) | 태그 목록 | 의료 대시보드 시안 | 피해야 할 카드 남용 확인 |
| [Visible Body](https://www.visiblebody.com/) | 홈 | 과목별 안내 | 과목 입구 |
| [Innerbody](https://www.innerbody.com/image/cardov.html) | 인체 탐색 | 부위 목록 + 인체 그림 + 번호 | B의 부위 메뉴 |
| [Duolingo](https://www.duolingo.com/) | 홈 | 한 가지 행동 | 장식은 쓰지 않음 |
| [NASA Eyes](https://eyes.nasa.gov/apps/solar-system/#/home) | 3D 탐색 | 3D 전체 화면, 옆에 이야기 목록, 아래 시간 | B의 전체 화면 3D |
| [Sketchfab](https://sketchfab.com/search?q=heart&type=models) | 모형 목록 | 3D 그림 격자 + 필터 | 실제 장면으로 만든 썸네일 |
| [Notion](https://www.notion.com/) | 홈 | 흰 바탕 문서 | 상세 화면의 문서 느낌 |
| [UIBowl](https://uibowl.io/) | 앱 목록 | 앱 화면 모음 + 필터 | 한국 앱의 아래 메뉴 |
| [Zygote Body](https://www.zygotebody.com/) | 3D 인체(불러오는 중) | 왼쪽 레이어 세로 막대 | 계통 바꾸기 |
| [Human Reference Atlas](https://humanatlas.io/3d-reference-library) | 문서 | 왼쪽 목차 + 본문 + 오른쪽 이 쪽의 목차 | 근거 표시 |
| [Anatomy.TV](https://www.anatomy.tv/) | 입구 | 탭 + 검색 | 피할 예 |
| [Vercel Design](https://vercel.com/design) | 팀 소개 | 검은 바탕, 얇은 선 | B의 선 굵기 |
| [Radix Themes](https://www.radix-ui.com/themes/playground) | 컴포넌트 모음 | 색·모서리·밀도 조절 | 디자인 토큰 나누기 |
| [Stripe Docs](https://docs.stripe.com/) | 문서 홈 | 왼쪽 목차, 세 열 링크 | 과목 표 |
| [Apple HIG](https://developer.apple.com/design/human-interface-guidelines/layout) | Layout 문서 | 왼쪽 목차 + 글 | 여백·누르기 크기 |

## 열지 못한 화면

- Game UI Database (홈): 연결 실패(헤드리스 차단)
- Kenhub (본문): 연 주소의 쪽이 없음
- Quizlet (홈): 사람 확인 화면(우회하지 않음)
- Osmosis (홈): 사람 확인 화면(우회하지 않음)
- Khan Academy (과목): 빈 화면으로 열림

## 정한 원칙

1. 3D가 주인공이다. 학습에 들어가면 메뉴를 접는다(Metro Typing, NASA Eyes).
2. 목록은 표와 작은 그림으로 빠르게 훑게 한다(Linear, Brilliant 과목 목록).
3. 구조 이름 찾기는 검색 한 곳으로 모은다(Raycast 식 명령 검색).
4. 색은 한 가지 강조색만 쓴다. 빛 번짐·그라데이션을 쓰지 않는다.
5. 몸의 위치가 곧 메뉴가 될 수 있다(Innerbody의 부위 목록 + 인체).
