# NURSE FLOW 학습 기록 분석기
# 게임에서 [CSV 내보내기]로 받은 기록 파일을 읽어 약한 단원을 찾는다.
# 수업 범위(1~12장) 문법만 쓴다: input/print, if/while/for, 리스트·딕셔너리, open/csv, numpy, pandas, matplotlib
# 실행: python record_analysis.py   (이 파일과 기록 CSV를 같은 폴더에 둔다)

import csv
import numpy as np
import pandas as pd

# 단원 id → 한글 이름 (딕셔너리, 7장)
names = {'cv.blood_circulation': '혈액순환', 'cv.raas': 'RAAS', 'mx.gas_exchange': '가스교환',
         'rx.autonomic': '자율신경약', 'mi.microbes': '미생물 구조', 'mi.host_defense': '숙주 방어'}

print('=' * 40)
print('  NURSE FLOW 학습 기록 분석기')
print('=' * 40)
file_name = input('기록 파일 이름 (그냥 Enter = sample_records_bot.csv): ')   # 3장 입력
if file_name == '':
    file_name = 'sample_records_bot.csv'

while True:                                  # 4장 반복문: 메뉴
    print()
    print('1. 전체 요약')
    print('2. 단원별 평균 정답률 (막대그래프)')
    print('3. 한 단원의 회차별 정답률 변화 (꺾은선그래프)')
    print('4. 자주 틀린 입력')
    print('5. 분석 결과를 파일로 저장')
    print('0. 끝내기')
    menu = input('번호를 고르세요: ')

    if menu == '0':
        print('분석기를 끝냅니다.')
        break

    elif menu == '1':
        # ---------- 10·12장: csv 모듈로 한 줄씩 읽기 ----------
        f = open(file_name, 'r', encoding='utf-8-sig')   # 게임이 내보낸 파일은 utf-8(BOM)
        data = csv.reader(f)
        header = next(data)                  # 첫 줄은 열 이름
        count = 0
        total_time = 0
        acc_list = []
        min_acc = 999                        # 가장 낮은 정답률 (강의의 max_temp = -999 방식을 반대로)
        min_date = '0-0-0'
        min_name = ''
        for row in data:
            if not row:                      # 빈 줄이면 끝
                break
            count += 1
            total_time = total_time + int(row[6])     # active_learning_time(s)
            acc = float(row[9])                        # accuracy(%)
            acc_list.append(acc)
            if min_acc > acc:
                min_acc = acc
                min_date = row[4].split('T')[0]        # 2026-11-28T20:00:00 → 날짜만
                min_name = names.get(row[1], row[1])
        f.close()

        # ---------- 11장: numpy 배열로 평균 ----------
        arr = np.array(acc_list)
        avg = np.sum(arr) / arr.size
        print('학습 회차: {}회'.format(count))
        print('총 학습 시간: {}분 {}초'.format(total_time // 60, total_time % 60))
        print('평균 정답률: {:.1f}%'.format(avg))
        print('80% 미만 회차: {}회'.format(arr[arr < 80].size))   # 불리언 인덱싱
        print('가장 낮았던 회차: {} {} ({}%)'.format(min_date, min_name, min_acc))

    elif menu == '2':
        # ---------- 11·12장: pandas로 단원별 평균 ----------
        df = pd.read_csv(file_name, encoding='utf-8-sig')
        df = df.rename(columns={'content_id': '단원', 'accuracy(%)': '정답률', 'first_attempt_accuracy(%)': '첫시도'})
        lesson_list = []                     # 단원 목록 (중복 없이)
        for k in df['단원']:
            if k not in lesson_list:
                lesson_list.append(k)
        result = []
        for k in lesson_list:
            part = df[df['단원'] == k]       # 그 단원의 회차만 걸러내기
            result.append([names.get(k, k), part['정답률'].mean(), part['첫시도'].mean(), len(part)])
        df2 = pd.DataFrame(result, columns=['단원', '평균정답률', '첫시도정답률', '회차'])
        df2 = df2.sort_values(by='평균정답률').reset_index(drop=True)   # 낮은 순 = 약한 단원부터
        print(df2)
        print('가장 약한 단원: {} ({:.1f}%)'.format(df2['단원'][0], df2['평균정답률'][0]))

        import matplotlib.pyplot as plt
        plt.rc('font', family='Malgun Gothic')   # 그래프에 한글 표시
        plt.bar(df2['단원'], df2['평균정답률'], color='skyblue', label='평균 정답률')
        plt.plot(df2['단원'], df2['첫시도정답률'], 'r.', label='첫 시도 정답률')
        plt.title('단원별 정답률 (낮은 순)')
        plt.legend()
        plt.show()

    elif menu == '3':
        # ---------- 12장: 이름 일부로 찾기 + 꺾은선 ----------
        df = pd.read_csv(file_name, encoding='utf-8-sig')
        print('단원 이름:', ', '.join(names.values()))
        word = input('볼 단원 이름(일부만 써도 됨): ')
        key = ''
        for k in names:                      # 한글 이름 → 단원 id
            if word != '' and word in names[k]:
                key = k
                break
        part = df[df['content_id'] == key].reset_index(drop=True)
        if len(part) == 0:
            print('그 단원의 기록이 없습니다.')
            continue
        dates = []
        for t in part['start_time']:
            dates.append(t.split('T')[0][5:])          # '11-28'처럼 월-일만
        print('{} 회차별 정답률:'.format(names[key]))
        for i in range(len(part)):
            print('  {}회차 {}  {}%  (오답 {}번)'.format(i + 1, dates[i], part['accuracy(%)'][i], part['wrong_count'][i]))

        import matplotlib.pyplot as plt
        plt.rc('font', family='Malgun Gothic')
        plt.plot(dates, part['accuracy(%)'], 'g^', ls='--', label='정답률')
        plt.title('{} 회차별 정답률'.format(names[key]))
        plt.legend()
        plt.show()

    elif menu == '4':
        # ---------- 5·7장: 문자열 나누기 + 딕셔너리로 세기 ----------
        f = open(file_name, 'r', encoding='utf-8-sig')
        data = csv.reader(f)
        header = next(data)
        wrong = {}                           # 틀린 입력 → 횟수
        for row in data:
            if not row:
                break
            if row[15] == '':                # 입력 기록이 빈 칸이면 건너뜀
                continue
            for item in row[15].split(';'):  # '간=wrong;레닌=correct' → ['간=wrong', '레닌=correct']
                pair = item.split('=')
                if pair[-1] == 'wrong':
                    text = pair[0]
                    wrong[text] = wrong.get(text, 0) + 1
        f.close()
        # 많이 틀린 순서로 5개 (강의 방식: 가장 큰 것을 찾아 꺼내기를 반복)
        print('자주 틀린 입력:')
        for n in range(5):
            max_cnt = -999
            max_text = ''
            for text in wrong:
                if max_cnt < wrong[text]:
                    max_cnt = wrong[text]
                    max_text = text
            if max_text == '':
                break
            print('  {}. "{}" {}번'.format(n + 1, max_text, max_cnt))
            del wrong[max_text]

    elif menu == '5':
        # ---------- 10장: 결과를 텍스트 파일로 쓰기 ----------
        df = pd.read_csv(file_name, encoding='utf-8-sig')
        out_name = input('저장할 파일 이름 (그냥 Enter = analysis_result.txt): ')
        if out_name == '':
            out_name = 'analysis_result.txt'
        with open(out_name, 'w', encoding='utf-8') as f_out:
            print('NURSE FLOW 학습 기록 분석 결과', file=f_out)
            print('기록 파일: {}'.format(file_name), file=f_out)
            print('전체 회차: {}회, 평균 정답률: {:.1f}%'.format(len(df), df['accuracy(%)'].mean()), file=f_out)
            done_list = []
            for k in df['content_id']:
                if k not in done_list:
                    done_list.append(k)
                    part = df[df['content_id'] == k]
                    f_out.write('{}: 평균 {:.1f}%, 최고 {}%, 최저 {}%\n'.format(names.get(k, k), part['accuracy(%)'].mean(), part['accuracy(%)'].max(), part['accuracy(%)'].min()))
        print('{}에 저장했습니다.'.format(out_name))

    else:
        print('0~5 중에서 고르세요.')
