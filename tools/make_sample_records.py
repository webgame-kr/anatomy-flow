# 분석 연습용 "봇 예시 기록" 만들기 (개발용, 제출물 아님)
# 실제 게임 엔진(py/lesson.py)에 정답과 일부러 틀린 답을 넣어 회차 기록을 만들고,
# 게임의 [CSV 내보내기]와 같은 형식(record_engine.to_csv_v2)으로 저장한다.
# 실행: 프로젝트 폴더에서  python tools/make_sample_records.py
import sys
import json
import random
sys.path.insert(0, 'py')
import lesson

random.seed(7)                                    # 매번 같은 예시가 나오게
LESSONS = ['mi.host_defense', 'cv.blood_circulation', 'mx.gas_exchange', 'rx.autonomic', 'mi.microbes']
WEAK = {'mi.host_defense': 0.35, 'cv.blood_circulation': 0.15, 'mx.gas_exchange': 0.25, 'rx.autonomic': 0.45, 'mi.microbes': 0.3}   # 단원별 처음 오답 확률

f = open('content/lessons/index.json', encoding='utf-8')
index = json.load(f)
f.close()
urls = {}
for item in index['lessons']:
    urls[item['id']] = item['url']

records = []
day = 28
for rnd in range(4):                              # 4회차: 회차가 오를수록 덜 틀린다
    for lid in LESSONS:
        f = open(urls[lid], encoding='utf-8')
        data = json.load(f)
        f.close()
        r = lesson.load(data, data.get('actor_id', ''))
        if not r['ok']:
            print('불러오기 실패', lid)
            continue
        answers = {}
        for n in data['nodes']:
            answers[n['node_id']] = n.get('accepted_answers', [n.get('name_ko', '')])[0]
        p = WEAK[lid] * (1 - rnd * 0.22)
        seconds = 0
        for step in range(200):
            v = lesson.view()
            if v['phase'] == 'done' or len(v['candidates']) == 0:
                break
            node = v['candidates'][0]['node']
            if random.random() < p:
                lesson.submit(random.choice(['모름', '혈관', '심장', '간']))   # 일부러 틀림
                seconds = seconds + random.randint(8, 20)
            r = lesson.submit(answers[node])
            seconds = seconds + random.randint(4, 12)
            if r['result'] == 'correct' and r.get('edge') != None:
                lesson.arrived('arrived')
        if day > 30:
            date = '2026-12-{:02d}'.format(day - 30)
        else:
            date = '2026-11-{:02d}'.format(day)
        info = {'session_id': 'bot-{}-{}'.format(rnd + 1, lid), 'learning_mode': 'guide',
                'start_time': date + 'T20:00:00', 'end_time': date + 'T20:10:00',
                'active_seconds': seconds, 'completion_status': 'completed'}
        rec = lesson.record(info)
        if rec != None:
            records.append(rec)
    day = day + 2

text = lesson.records_csv(records)
f = open('analysis/sample_records_bot.csv', 'w', encoding='utf-8-sig', newline='')   # 게임 내보내기와 같은 utf-8(BOM)
f.write(text)
f.close()
print('기록 {}개 → analysis/sample_records_bot.csv'.format(len(records)))
