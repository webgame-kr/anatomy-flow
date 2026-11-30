# STEP 05-G: 글자를 뽑을 수 없는 스캔 교재를 모두 OCR한다(비공개, references/ 안에만). 개발 도구, 수업 범위 밖.
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NUR = os.path.join(ROOT, 'references', 'nursing')
OUT = os.path.join(NUR, 'analysis', '_ocr')
FILES = json.load(open(os.path.join(NUR, 'analysis', 'OCR_SOURCES.json'), encoding='utf-8'))['ocr_files']      # 파일 이름은 비공개 폴더에만 둔다
CHUNK = 60


def pages(f):
    from pypdf import PdfReader
    return len(PdfReader(f).pages)


def job(a):
    rel, lo, hi = a
    out = os.path.join(OUT, rel.replace('/', '__')[:-4] + f'.{lo:04d}.jsonl')
    if os.path.exists(out) and sum(1 for _ in open(out, encoding='utf-8')) >= hi - lo + 1:
        return
    if os.path.exists(out):
        os.remove(out)
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(ROOT, 'tools', 'references', 'ocr_pdf.ps1'),
                    '-Pdf', os.path.join(NUR, rel.replace('/', os.sep)), '-Out', out, '-From', str(lo), '-To', str(hi)], check=False)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    for rel in FILES:
        p = os.path.join(NUR, rel)
        if not os.path.exists(p):
            print('없음', rel)
            continue
        n = pages(p)
        print(rel, n, flush=True)
        jobs += [(rel, i, min(i + CHUNK - 1, n)) for i in range(1, n + 1, CHUNK)]
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(job, jobs))
    print('DONE')


if __name__ == '__main__':
    main()
