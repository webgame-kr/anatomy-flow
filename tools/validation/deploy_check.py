"""GitHub Pages 배포 환경 검사 (STEP 07 FINAL, 개발 도구): 경로·대소문자·절대 경로·CDN·크기. 실행: python tools/validation/deploy_check.py"""
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
files = [f for f in subprocess.run(['git', '-c', 'core.quotepath=off', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout.split('\n') if f and os.path.isfile(os.path.join(ROOT, f))]
have = set(files)
low = {}
for f in files:
    low.setdefault(f.lower(), []).append(f)
PAT = re.compile(r'(?<![\w./-])((?:assets|content|css|js|py|prototypes|docs)/[\w./-]+\.(?:glb|json|js|css|jpg|png|svg|py|html|md|webmanifest))(?![\w])')
LIVE = re.compile(r'^(index|explorer|play|sandbox|home|evaluate|term-review|coverage|network-editor)\.html$|^(js|css|content)/')
missing, case, absolute, cdn = {}, {}, [], {}
checked = 0
for f in files:
    if not LIVE.match(f) or not f.endswith(('.html', '.js', '.css', '.json')) or os.path.getsize(os.path.join(ROOT, f)) > 8_000_000:
        continue
    t = open(os.path.join(ROOT, f), encoding='utf-8', errors='replace').read()
    for m in PAT.finditer(t):
        p = m.group(1)
        checked += 1
        if p in have:
            continue
        (case if p.lower() in low else missing).setdefault(p, set()).add(f)
    if f.endswith(('.html', '.js')):
        for m in re.finditer(r'(?:fetch\(|src=|href=|import\()\s*[\'"`](/[^/\'"`][^\'"`]*)', t):
            absolute.append((f, m.group(1)))
        for m in re.finditer(r'https?://[\w.-]+', t):
            cdn.setdefault(m.group(0), set()).add(f)
dup = {k: v for k, v in low.items() if len(v) > 1}
rel_import = []
for f in files:
    if f.startswith('js/') and f.endswith('.js'):
        t = open(os.path.join(ROOT, f), encoding='utf-8').read()
        for m in re.finditer(r'(?:from|import\()\s*[\'"](\.{1,2}/[^\'"]+)[\'"]', t):
            p = os.path.normpath(os.path.join(os.path.dirname(f), m.group(1).split('?')[0])).replace('\\', '/')
            if p not in have:
                rel_import.append((f, m.group(1)))
size = sum(os.path.getsize(os.path.join(ROOT, f)) for f in files)
big = sorted(((os.path.getsize(os.path.join(ROOT, f)), f) for f in files), reverse=True)[:5]
out = {'files': len(files), 'total_mb': round(size / 1e6, 1), 'paths_checked': checked, 'missing': {k: sorted(v)[:3] for k, v in missing.items()}, 'case_mismatch': {k: sorted(v)[:3] for k, v in case.items()}, 'absolute_paths': absolute, 'module_imports_broken': rel_import, 'case_duplicates': list(dup), 'hosts': sorted(cdn), 'largest': [[round(a / 1e6, 1), b] for a, b in big]}
os.makedirs(os.path.join(ROOT, 'tools/out'), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, 'tools/out/deploy-check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
