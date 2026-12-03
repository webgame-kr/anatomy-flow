# 제출·발표 범위 (데이터프로그래밍 A2 8조)

과제 조건: Python, 수업에서 배운 문법(1~12장), 직접 이해하고 설명할 수 있어야 함.
그래서 **설명하는 코드는 아래 표의 범위로 제한**한다. 3D 화면(JavaScript·Three.js)과 콘텐츠 제작 도구(`tools/`)는 "수업 밖 공개 라이브러리로 만든 보여 주는 틀"로만 소개하고, 코드 설명 대상에 넣지 않는다.

## 설명하는 코드

| 파일 | 줄 | 하는 일 | 주로 쓰인 수업 내용 |
|---|---|---|---|
| `analysis/record_analysis.py` | 171 | 학습 기록 CSV 분석 메뉴 프로그램 | 3장 input/print, 4장 while·if, 5장 split·join, 7장 딕셔너리, 10장 open·csv·with, 11장 numpy·pandas, 12장 csv 실무·matplotlib |
| `py/typing_engine.py` | 51 | 입력 다듬기(공백·소문자·전각), 정답 비교 | 5장 문자열, 4장 for, 8장 함수 |
| `py/state_engine.py` | 76 | 점수·오답·기록 상태 | 7장 딕셔너리, 6장 리스트 |
| `py/flow_engine.py` | 137 | 지금 칸에서 갈 수 있는 다음 칸 찾기 | 6·7장, 4장 |
| `py/record_engine.py` | 145 | 정답률 계산, 기록 CSV 만들기(게임 → 분석기로 넘어가는 파일) | 5장 join·replace, 8장 함수 |
| `py/game.py`의 `submit()` | 약 40 | 입력 하나 처리 흐름(빈 입력·이동 중 거르기 → 비교 → 정답/오답 기록) | 4장 if, 7장 dict.get |

## 프로그램 흐름 (발표용 한 장)

1. 게임에서 답을 친다 → Python `submit()`이 판정한다(맞으면 다음 칸으로 이동 명령).
2. 한 회차가 끝나면 기록이 쌓인다 → [CSV 내보내기]로 파일을 받는다(`record_engine.to_csv_v2`).
3. `record_analysis.py`가 그 파일을 읽어 약한 단원, 회차별 변화, 자주 틀린 입력을 보여 준다.

## 메뉴별 설명 포인트 (`record_analysis.py`)

| 메뉴 | 하는 일 | 설명할 문법 |
|---|---|---|
| 1 전체 요약 | 회차 수, 총 학습 시간, 평균 정답률, 가장 낮았던 회차 | `csv.reader`, `next(data)`, `if not row: break`, 최솟값 찾기(`min_acc = 999`), `np.array`·`np.sum / size`, 불리언 인덱싱 `arr[arr < 80]` |
| 2 단원별 평균 | 단원별 평균·첫 시도 정답률, 낮은 순 정렬, 막대그래프 | `pd.read_csv`, `rename`, 조건 걸러내기 `df[df['단원'] == k]`, `mean()`, `sort_values`, `plt.bar`·`plt.plot`·`legend` |
| 3 회차별 변화 | 단원 이름 일부로 찾아 꺾은선그래프 | `in`으로 글자 찾기, 슬라이싱 `[5:]`, `range(len(...))`, `plt.plot(x, y, 'g^', ls='--')` |
| 4 자주 틀린 입력 | 틀린 입력 횟수 TOP 5 | `split(';')`·`split('=')`, `dict.get(k, 0) + 1`, 최댓값 찾기를 5번 반복(`max_cnt = -999`), `del` |
| 5 파일로 저장 | 분석 결과를 txt로 저장 | `with open(..., 'w')`, `print(..., file=f_out)`, `write()` |

## 데이터 파일
- `sample_records_bot.csv`: **봇이 만든 예시 기록**이다(실제 게임 엔진에 정답과 일부러 틀린 답을 넣어 만듦, `tools/make_sample_records.py`). 발표 전에 직접 플레이하고 [CSV 내보내기]로 받은 기록으로 바꾸는 것이 좋다.
  - 생성기는 게임 내용(JSON)을 읽으려고 수업 밖 `json` 모듈을 쓴다. 개발용이라 제출·설명 대상이 아니다(사용자 확인, 2026-12-03).
- 게임이 내보낸 CSV는 utf-8(BOM)이라 `encoding='utf-8-sig'`로 읽는다. 수업 예제는 `cp949`를 썼다(같은 `encoding` 인자, 값만 다름).

## 실행
```
pip install pandas matplotlib
cd analysis
python record_analysis.py
```
