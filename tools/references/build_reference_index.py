# STEP 05-C+: 교재·강의자료 쪽 단위 색인 (개발 도구, 수업 범위 밖)
# 입력: references/nursing/**/*.pdf (Git 제외 원본)
# 출력 (모두 references/ 안, 비공개):
#   references/nursing/analysis/index/pages.jsonl   한 줄 = {ref_id, file, subject, page, chars, images, text}
#   references/nursing/analysis/index/catalog.json  파일별 쪽 수·텍스트 있는 쪽·이미지 쪽·상태(TEXT/PARTIAL_TEXT/SCANNED_IMAGE_ONLY/UNREADABLE)·중복 후보
# 파일 하나는 별도 프로세스(_index_one.py)에서 MAX_SECONDS 안에 처리한다(큰 스캔 PDF에서 멈추지 않게). 시간이 넘으면 그때까지 읽은 쪽만 남긴다.
# 공개 저장소에는 파일별 집계만 옮긴다(make_evidence_registry.py). 본문은 옮기지 않는다.
import hashlib
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'references', 'nursing')
OUT = os.path.join(SRC, 'analysis', 'index')
WORKER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_index_one.py')
SUBJECT_KO = {'adult-health': '성인간호학', 'anatomy': '인체구조와기능(해부)', 'fundamentals': '기본간호학', 'health-assessment': '건강사정',
              'microbiology': '미생물학', 'pharmacology': '약리학', 'physiology': '간호생리학(기초간호과학)', 'unidentified-scans': '스캔(교재 추정)'}
MAX_SECONDS = 150


def ref_id(rel):
    return 'ref.' + hashlib.sha1(rel.encode('utf-8')).hexdigest()[:10]


def main():
    os.makedirs(OUT, exist_ok=True)
    files = []
    for dp, _, fs in os.walk(SRC):
        if os.sep + 'analysis' in dp:
            continue
        for f in fs:
            if f.lower().endswith('.pdf'):
                files.append(os.path.join(dp, f))
    files.sort()
    cat = []
    seen = {}
    tmp = os.path.join(OUT, '_one.jsonl')
    with open(os.path.join(OUT, 'pages.jsonl'), 'w', encoding='utf-8') as out:
        for path in files:
            rel = os.path.relpath(path, SRC).replace('\\', '/')
            subj = rel.split('/')[0]
            h = hashlib.sha256()
            with open(path, 'rb') as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b''):
                    h.update(chunk)
            dig = h.hexdigest()
            rec = {'ref_id': ref_id(rel), 'file': rel, 'subject': subj, 'subject_ko': SUBJECT_KO.get(subj, subj), 'size_mb': round(os.path.getsize(path) / 1e6, 1),
                   'sha256': dig, 'duplicate_of': seen.get(dig), 'pages': 0, 'text_pages': 0, 'image_pages': 0, 'chars': 0, 'status': None, 'error': None}
            seen.setdefault(dig, rel)
            t0 = time.time()
            agg = None
            try:
                r = subprocess.run([sys.executable, WORKER, path, tmp], capture_output=True, text=True, timeout=MAX_SECONDS, encoding='utf-8', errors='replace')
                lines = (r.stdout or '').strip().splitlines()
                agg = json.loads(lines[-1]) if lines else None
                if r.returncode != 0:
                    rec['error'] = (r.stderr or '').strip()[-200:]
            except subprocess.TimeoutExpired:
                rec['error'] = f'TIMEOUT {MAX_SECONDS}s (읽은 쪽까지만 색인)'
            if os.path.exists(tmp):
                for line in open(tmp, encoding='utf-8'):
                    try:
                        pr = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if agg is None:
                        rec['pages'] = max(rec['pages'], pr['page'])
                        rec['text_pages'] += pr['chars'] >= 40
                        rec['image_pages'] += pr['images'] > 0
                        rec['chars'] += pr['chars']
                    out.write(json.dumps({'ref_id': rec['ref_id'], 'file': rel, 'subject': subj, **pr}, ensure_ascii=False) + '\n')
                os.remove(tmp)
            if agg:
                rec.update(agg)
            if rec['pages'] == 0:
                rec['status'] = 'UNREADABLE'
            elif rec['text_pages'] == 0:
                rec['status'] = 'SCANNED_IMAGE_ONLY'
            elif rec['text_pages'] < 0.8 * rec['pages']:
                rec['status'] = 'PARTIAL_TEXT'
            else:
                rec['status'] = 'TEXT'
            rec['seconds'] = round(time.time() - t0, 1)
            cat.append(rec)
            print(rec['status'], rec['pages'], rec['text_pages'], rel, rec['error'] or '', flush=True)
    json.dump({'generated': time.strftime('%Y-%m-%d'), 'max_seconds_per_file': MAX_SECONDS, 'files': cat},
              open(os.path.join(OUT, 'catalog.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
