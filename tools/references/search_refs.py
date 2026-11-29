# STEP 05-C+: 교재·강의 텍스트 쪽 단위 검색 (개발 도구). 결과는 화면 출력만 한다(원문은 저장소에 옮기지 않는다).
# 사용: python tools/references/search_refs.py "정규식" [--ctx 60] [--max 40] [--subject anatomy]
# 원본: references/nursing/analysis/index/pages.jsonl(있으면) 없으면 _text/*.txt(\f = 쪽 구분)
import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AN = os.path.join(ROOT, 'references', 'nursing', 'analysis')


def pages():
    idx = os.path.join(AN, 'index', 'pages.jsonl')
    if os.path.exists(idx) and os.path.exists(os.path.join(AN, 'index', 'catalog.json')):
        for line in open(idx, encoding='utf-8'):
            r = json.loads(line)
            if r['text']:
                yield r['file'], r['page'], r['text']
        return
    for f in sorted(glob.glob(os.path.join(AN, '_text', '*.txt'))):
        name = os.path.basename(f)[:-4].replace('__', '/', 1) + '.pdf'
        for i, t in enumerate(open(f, encoding='utf-8', errors='replace').read().split('\f')):
            if t.strip():
                yield name, i + 1, t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pattern')
    ap.add_argument('--ctx', type=int, default=60)
    ap.add_argument('--max', type=int, default=40)
    ap.add_argument('--subject')
    ap.add_argument('--files', action='store_true', help='파일·쪽 목록만')
    a = ap.parse_args()
    rx = re.compile(a.pattern, re.I)
    n = 0
    hits = {}
    for f, p, t in pages():
        if a.subject and not f.startswith(a.subject):
            continue
        t1 = re.sub(r'\s+', ' ', t)
        for m in rx.finditer(t1):
            hits.setdefault(f, []).append(p)
            if not a.files and n < a.max:
                s = max(0, m.start() - a.ctx)
                print(f'{f} p{p}: …{t1[s:m.end() + a.ctx]}…')
            n += 1
            break
    print(f'== {n} 쪽')
    for f, ps in hits.items():
        print(f'  {f}: {sorted(set(ps))[:30]}')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
