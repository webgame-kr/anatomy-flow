# STEP 05-B: Z-Anatomy 보완 후보 객체의 정점 표본 내보내기 (개발 도구, 수업 범위 밖)
#   blender --background --factory-startup --disable-autoexec <Startup.blend> --python tools/blender/za_candidates_dump.py -- <out.json>
# 주 컬렉션 1(뼈)·3(관절)·4(근육)·8(내장)의 메시 객체(면 20개 이상, 라벨·부착점 객체 제외, 라이선스 제외 규칙 적용)를
# 수정자 적용 뒤 −T 이동해 BodyParts3D 좌표(mm)로 정점 표본(최대 1,500개)을 남긴다. 겹침 판정은 tools/anatomy/za_supplement.py.
import json
import re
import sys

import bpy
from mathutils import Vector

OUT = sys.argv[sys.argv.index('--') + 1]
T = Vector((0.0013, 0.0975, 0.0643))
MAINS = {'1: Skeletal system': 'skeletal', '3: Joints': 'joints', '4: Muscular system': 'muscular', '8: Visceral systems': 'visceral'}
LABEL = re.compile(r'\.(el|er|ol|or|g|t|s|j|i)$')
LIC_COLL = ('Internal ear', 'White matter', 'Brain/Cerebrum')
LIC_NAME = re.compile(r'^(Kidney|Renal pelvis)|^(Malleus|Incus|Stapes)')


def paths():
    out = {}

    def walk(c, prefix):
        p = prefix + [c.name]
        for o in c.objects:
            out.setdefault(o.name, []).append('/'.join(p))
        for ch in c.children:
            walk(ch, p)
    walk(bpy.context.scene.collection, [])
    return out


CP = paths()
dg = bpy.context.evaluated_depsgraph_get()
rows = []
for o in bpy.data.objects:
    if o.type != 'MESH' or len(o.data.polygons) < 20 or LABEL.search(o.name):
        continue
    cps = CP.get(o.name, [])
    main = next((MAINS[p.split('/')[1]] for p in cps if len(p.split('/')) > 1 and p.split('/')[1] in MAINS), None)
    if not main:
        continue
    lic = None
    if any(x in p for p in cps for x in LIC_COLL):
        lic = 'collection'
    if LIC_NAME.search(o.name):
        lic = 'name (NC 콩팥 또는 속귀 출처 가능 귓속뼈)'
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
    mw = o.matrix_world
    vs = [(mw @ v.co - T) * 1000.0 for v in me.vertices]
    step = max(1, len(vs) // 1500)
    me.calc_loop_triangles()
    rows.append({'name': o.name, 'main': main, 'triangles': len(me.loop_triangles), 'modifiers': [m.type for m in o.modifiers],
                 'license_excluded': lic, 'collections': cps,
                 'sample_mm': [[round(v.x, 2), round(v.y, 2), round(v.z, 2)] for v in vs[::step]]})
    bpy.data.meshes.remove(me)
json.dump({'translation_removed_m': list(T), 'objects': rows}, open(OUT, 'w', encoding='utf-8'))
print('[za-cand]', len(rows), 'objects')
