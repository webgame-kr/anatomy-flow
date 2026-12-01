"""콘텐츠 썸네일(assets/thumbs/<id>.jpg): 실제 시작 장면을 찍는다. 없는 것만 만든다(--all이면 모두).

준비: python -m http.server 8771 (프로젝트 폴더), ffmpeg, Edge. 실행: NF_GPU=1 python tools/content/make_thumbs.py [--all] [id …]
그림을 만들어 내지 않는다. 장면이 정답을 보이지 않게 글자·패널을 숨기고 찍는다.
"""
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.chdir(ROOT)
ids = [a for a in sys.argv[1:] if not a.startswith('-')]
EVAL = "(async()=>{const s=m=>new Promise(r=>setTimeout(r,m));const p=window.__play;while(p.game.state!=='ready')await s(50);const c=document.createElement('style');c.textContent='.pl-top,.pl-typing,.vp-right,.journey,.minimap,.cine-bar,.scale-ind,.credits,.cc-panel,.label-layer,.micro-labels,.pl-status,#ov-start{display:none!important}';document.head.append(c);await p.engine.director.ready();await p.game.start('guide');await s(11000);return p.engine.director.mode})()"
with open('content/lessons/index.json', encoding='utf-8') as f:
    lessons = [x['id'] for x in json.load(f)['lessons'] if not x['id'].startswith('test.')]
todo = [x for x in lessons if (x in ids if ids else '--all' in sys.argv or not os.path.isfile('assets/thumbs/' + x.replace('.', '_') + '.jpg'))]
if not todo:
    print('모두 있음', len(lessons))
    raise SystemExit
jobs = [{'name': 'warm', 'url': 'http://localhost:8771/play.html?lesson=mx.lymph', 'ready_expr': '!!window.__play', 'wait_ms': 2500}]
jobs += [{'name': x.replace('.', '_'), 'url': 'http://localhost:8771/play.html?lesson=' + x, 'ready_expr': '!!window.__play', 'wait_ms': 300, 'eval': EVAL, 'after_eval_ms': 300, 'width': 1280, 'height': 720} for x in todo]
os.makedirs('tools/out/thumbs', exist_ok=True)
with open('tools/out/thumbs/jobs.json', 'w', encoding='utf-8') as f:
    json.dump(jobs, f)
subprocess.run(['node', 'tools/validation/cdp-shot.mjs', 'tools/out/thumbs/jobs.json', 'tools/out/thumbs'], check=True)
for x in todo:
    n = x.replace('.', '_')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'tools/out/thumbs/%s.png' % n, '-vf', 'crop=ih*1.6:ih,scale=640:-2', '-q:v', '5', 'assets/thumbs/%s.jpg' % n], check=True)
print('만든 썸네일', todo)
