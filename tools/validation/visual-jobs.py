# STEP 05-F 개선 전후 비교용 화면 작업 목록 (개발 도구). 같은 URL·해상도·라벨 끔 → 전후를 같은 구도로 찍는다.
# 사용: python tools/validation/visual-jobs.py <out.json> [추가 쿼리(예: &visual=off)] [measure]
import json
import sys

B = 'http://localhost:8771/explorer.html?'
OFF = "(async()=>{const e=window.__nfx;e.labels.setScope('off');e.manager.select(null);document.querySelectorAll('#mode-banner').forEach(x=>x.hidden=true);await new Promise(r=>setTimeout(r,900));return true})()"
SCENES = [
    ('01-body-front', 'layers=skin,skeletal,nervous_cns,heart,respiratory,digestive,urinary,endocrine,lymphatic&view=whole', None),
    ('02-body-back', 'layers=muscular,skeletal,joints&view=whole&dir=back', None),
    ('03-skeleton', 'layers=skeletal,joints&view=whole', None),
    ('04-muscle', 'layers=muscular,skeletal,joints&view=thorax', None),
    ('05-organs', 'layers=heart,respiratory,digestive,urinary,endocrine,lymphatic&view=abdomen', None),
    ('06-heart', 'layers=heart&focus=cv.heart&mode=isolate', None),
    ('07-heart-section', 'layers=heart&focus=cv.heart&mode=isolate', "e.clipping.set({enabled:true,scope:'all',multi:[{axis:'z',t:.5,flip:false}],showHelper:false});"),
    ('08-lungs', 'layers=respiratory&focus=ana.lung', None),
    ('09-kidney', 'layers=urinary,vessels&focus=reg.right_kidney&mode=near', None),
    ('10-brain', 'layers=nervous_cns&focus=ana.brain&mode=isolate&dir=left', None),
    ('11-liver', 'layers=digestive&focus=ana.liver&mode=isolate', None),
    ('12-torso-section', 'layers=skin,muscular,skeletal,heart,respiratory,digestive,urinary,vessels,nervous_cns&view=thorax', "e.clipping.set({enabled:true,scope:'all',multi:[{axis:'x',t:.5,flip:false}],showHelper:false});const v=e.manager.scene.views.find(v=>v.id==='thorax'),T=e.THREE;e.camera.focusBox(new T.Box3(new T.Vector3(...v.box[0]),new T.Vector3(...v.box[1])),{direction:e.camera.directionOf('left')});"),
    ('13-alveoli', 'scene=micro&id=fu.alveolar_acinus', None),
    ('14-nephron', 'scene=micro&id=fu.nephron', None),
    ('15-corpuscle', 'scene=micro&id=fu.renal_corpuscle', None),
    ('16-skin', 'scene=micro&id=fu.skin', None),
    ('17-neuron', 'scene=micro&id=cell.neuron_multipolar', None),
    ('18-synapse', 'scene=micro&id=fu.synapse', None),
    ('19-sarcomere', 'scene=micro&id=fu.sarcomere', None),
    ('20-membrane', 'scene=micro&id=mem.plasma_membrane_transport', None),
    ('21-atherosclerosis', 'scene=micro&id=fu.vessel_walls&compare=fu.atherosclerosis_stages', None),
    ('22-wound', 'scene=micro&id=fu.skin&compare=fu.wound_healing_stages', None),
    ('23-hepatocyte', 'scene=micro&id=cell.hepatocyte', None),
    ('24-hemoglobin', 'scene=micro&id=mol.hemoglobin_oxy', None),
    ('25-ghost', 'layers=skin,skeletal,heart,respiratory,digestive,vessels&focus=cv.heart&mode=ghost', None),
]


def main():
    out, extra = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else '')
    measure = len(sys.argv) > 3
    ids = {m['id'] for m in json.load(open('content/anatomy/micro/index.json', encoding='utf-8'))['models']}
    jobs = []
    for name, q, js in SCENES:
        if 'id=' in q and q.split('id=')[1].split('&')[0] not in ids:
            print('미확보:', name, q)
            continue
        ev = OFF if not js else OFF.replace("await new Promise(r=>setTimeout(r,900))", js + "await new Promise(r=>setTimeout(r,900))")
        j = {'name': name, 'url': B + q + extra, 'wait_ms': 2200, 'eval': ev, 'after_eval_ms': 900}
        if measure:
            j['measure_ms'] = 2500
        jobs.append(j)
    jobs.append({'name': '26-play', 'url': 'http://localhost:8771/play.html?lesson=cv.blood_circulation&autostart=1' + extra, 'ready_expr': "!!(window.__play&&window.__play.game&&window.__play.game.state!=='loading'&&document.getElementById('answer')&&!document.getElementById('answer').disabled)", 'wait_ms': 3500})
    json.dump(jobs, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(jobs))


main()
