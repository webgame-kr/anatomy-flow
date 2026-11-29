# build_reference_index.py가 파일 하나를 처리할 때 부르는 작업자(별도 프로세스, 멈추면 부모가 끊는다)
# 사용: python _index_one.py <pdf> <out.jsonl>   마지막 줄에 집계 JSON을 출력한다
import json
import re
import sys

from pypdf import PdfReader


def main():
    rd = PdfReader(sys.argv[1])
    n = len(rd.pages)
    tp = ip = ch = 0
    with open(sys.argv[2], 'w', encoding='utf-8') as f:
        for i in range(n):
            pg = rd.pages[i]
            try:
                t = pg.extract_text() or ''
            except Exception:
                t = ''
            try:
                xo = pg.get('/Resources', {}).get('/XObject', {})
                im = len(xo)
            except Exception:
                im = 0
            t = re.sub(r'[ \t]+', ' ', t).strip()
            tp += len(t) >= 40
            ip += im > 0
            ch += len(t)
            f.write(json.dumps({'page': i + 1, 'chars': len(t), 'images': im, 'text': t}, ensure_ascii=False) + '\n')
            f.flush()
    print(json.dumps({'pages': n, 'text_pages': tp, 'image_pages': ip, 'chars': ch}))


if __name__ == '__main__':
    main()
