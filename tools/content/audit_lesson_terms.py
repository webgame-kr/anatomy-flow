"""학습 콘텐츠의 정답 용어를 교재·강의 쪽과 대조한다 (STEP 07 FINAL, 개발 도구).

결과: docs/development/LESSON_TERM_AUDIT.csv (공개: 쪽 수와 상태만. 자료 파일 이름·문장은 넣지 않는다)
      tools/out/lesson-terms.json (비공개: 다시 볼 쪽)
상태: PAIR = 한글 정답과 영어가 같은 쪽에 있음 · KO = 한글 정답이 자료에 있음 · EN = 영어만 있음 · NONE = 자료에서 찾지 못함
      NUMBER = 계산·수치 정답(용어 아님) · DIRECTION = 증가·감소처럼 방향을 묻는 정답(용어 아님)
글자가 있다는 것은 용어가 쓰인다는 근거일 뿐이며 기전 설명이 맞다는 뜻이 아니다.
"""
import csv
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
AN = os.path.join(ROOT, 'references', 'nursing', 'analysis')
REP = ['cv.blood_circulation', 'cv.cardiac_cycle', 'cv.hemodynamics', 'cv.baroreflex', 'cv.raas', 'mx.gas_exchange', 'mx.urine_formation', 'mx.muscle_contraction', 'mx.wound_healing']
DIRECTION = re.compile(r'(증가|감소|수축|이완|확장|짧아진다|없다|느리다|상쇄|방향)$')
NUMBER = re.compile(r'\d')


def norm(t):
    return re.sub(r'[\s·ㆍ\-‐–()]+', '', t).lower()


def load_pages():
    out = []
    for line in open(os.path.join(AN, 'index', 'pages.jsonl'), encoding='utf-8'):
        r = json.loads(line)
        if r['text']:
            out.append((r['file'], r['page'], norm(r['text']), r['text'].lower()))
    for f in glob.glob(os.path.join(AN, '_ocr', '*.jsonl')):
        name = os.path.basename(f).rsplit('.', 2)[0]
        for line in open(f, encoding='utf-8'):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get('text'):
                out.append((name, r['page'], norm(r['text']), r['text'].lower()))
    return out


def main():
    pages = load_pages()
    with open(os.path.join(ROOT, 'content/lessons/index.json'), encoding='utf-8') as f:
        idx = json.load(f)['lessons']
    rows = []
    private = []
    for x in idx:
        if x['id'].startswith('test.'):
            continue
        with open(os.path.join(ROOT, x['url']), encoding='utf-8') as f:
            d = json.load(f)
        for n in d['nodes']:
            q = n.get('question') or {}
            kind = q.get('input', 'typing')
            ans = [a for a in [n.get('name_ko', '')] + n.get('accepted_answers', []) if a]
            ko = []
            for a in ans:
                b = re.sub(r'\s*[(（].*$', '', a).strip()
                if re.search('[가-힣]', b) and len(norm(b)) >= 2 and norm(b) not in [norm(k) for k in ko]:
                    ko.append(b)
            en = [a.lower() for a in [n.get('name_en', '')] + n.get('accepted_answers', []) if a and not re.search('[가-힣]', a) and len(a) >= 3]
            lecture = (n.get('lecture_check') or {}).get('status', '')
            src = n.get('source') or {}
            refs = (n.get('lecture_check') or {}).get('refs') or []
            if kind in ('choice', 'multi', 'order'):
                st, best = 'CHOICE', ''
                pk, pp = 0, 0
            else:
                found = []
                for k in ko:
                    nk = norm(k)
                    hit = [p for p in pages if nk in p[2]]
                    pair = [p for p in hit if any(e in p[3] for e in en)]
                    found.append((len(pair), len(hit), k, pair or hit))
                found.sort(key=lambda t: (-t[0], -t[1]))
                pp, pk = (found[0][0], found[0][1]) if found else (0, 0)
                eh = [p for p in pages if any(re.search(r'(?<![a-z])' + re.escape(e) + r'(?![a-z])', p[3]) for e in en)] if en and not pk else []
                base = n.get('name_ko', '')
                st = 'PAIR' if pp else 'KO' if pk else 'EN' if eh else 'NUMBER' if NUMBER.search(base) else 'DIRECTION' if DIRECTION.search(base) else 'NONE'
                if st in ('PAIR', 'KO') and DIRECTION.search(base) and len(norm(base)) <= 3:
                    st = 'DIRECTION'
                best = found[0][2] if found else ''
                private.append({'lesson': x['id'], 'node': n['node_id'], 'ko': base, 'status': st, 'pages': [[p[0], p[1]] for p in (found[0][3] if found else eh)[:6]]})
            rows.append([x['id'], 'Y' if x['id'] in REP else '', n['node_id'], n.get('name_ko', ''), n.get('name_en', ''), kind, st, best, pk, pp, lecture, len(refs), 'Y' if src else ''])
    with open(os.path.join(ROOT, 'docs/development/LESSON_TERM_AUDIT.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['콘텐츠', '대표', '노드', '한글', '영어', '문제', '자료 대조', '찾은 표기', '한글이 나온 쪽 수', '한영이 함께 나온 쪽 수', '해설 대조', '근거 쪽 수', '근거 있음'])
        w.writerows(rows)
    os.makedirs(os.path.join(ROOT, 'tools/out'), exist_ok=True)
    with open(os.path.join(ROOT, 'tools/out/lesson-terms.json'), 'w', encoding='utf-8') as f:
        json.dump(private, f, ensure_ascii=False, indent=1)
    for rep in (True, False):
        c = {}
        for r in rows:
            if (r[1] == 'Y') == rep:
                c[r[6]] = c.get(r[6], 0) + 1
        print('대표' if rep else '나머지', c)
    for r in rows:
        if r[6] in ('NONE', 'EN') or (r[1] == 'Y' and not r[11]):
            print(r[0], r[2], r[3], '/', r[4], r[6], 'refs', r[11])


sys.stdout.reconfigure(encoding='utf-8')
main()
