# STEP 05-C 미세 구조 공장 — 조직·기능 단위·세포소기관·세포막·분자 장면 공통 (Blender 내장 Python, 개발 도구)
# 모든 장면은 µm(분자는 Å) 단위로 만든 뒤 장면 배율로 한 번에 줄인다. 같은 item(매개변수·seed) = 같은 모델.
# 반복 세포는 세포 라이브러리(cells.py) 템플릿 + 인스턴스 행렬(사이드카) → micro_instancer가 GPU 인스턴싱으로 만든다.
import json
import math
import os
import random

import bpy
from mathutils import Matrix, Quaternion, Vector

import cells
import lib

CELL_SPECS = None


def cell_spec(cid):
    global CELL_SPECS
    if CELL_SPECS is None:
        p = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'anatomy', 'micro', 'cell_specs.json')
        CELL_SPECS = {c['id']: c for c in json.load(open(p, encoding='utf-8'))['cells']}
    return CELL_SPECS[cid]


class Scene:
    """한 장면: 고유 구조(부품) + 세포 배열(템플릿·인스턴스) + 상호작용 지점(Anchor)."""

    def __init__(self, item):
        self.item = item
        self.id = item['id']
        self.rng = random.Random(item.get('seed', 1))
        self.unit = item.get('um_per_m', 50.0)      # 1 장면 m = unit µm (분자 장면은 Å 기준 따로)
        self.inst = lib.Instancer()
        self.parts = []                            # {part, nodes, layer, ko, go, instances}
        self.anchors = []
        self.root = lib.empty(self.id)
        self.templates = {}

    def add(self, key, obj, layer, ko, go=None, en=None):
        if obj is None:
            return None
        obj.parent = self.root
        self.parts.append({'part': key, 'nodes': [obj.name], 'layer': layer, 'ko': ko, 'go': go, 'en': en or key.replace('_', ' ')})
        return obj

    def cell_array(self, cid, mats, layer, ko, lite=True, key=None, size=1.0, go=None, keep=None):
        """세포 cid를 행렬 목록(µm)에 놓는다. lite: 세포소기관을 빼서 가볍게(핵·특수 구조만)."""
        spec = dict(cell_spec(cid))
        p = json.loads(json.dumps(spec['p']))
        if lite:
            orgs = p.get('organelles', {})
            p['organelles'] = {k: v for k, v in orgs.items() if keep and k in keep}
        spec['p'] = p
        tag = key or cid.split('.')[-1]
        parts = cells.build(f'arr.{self.id}.{tag}', spec, self.item.get('seed', 1) + len(self.templates))
        nodes = []
        for pk, o in parts.items():
            if o.type != 'MESH':
                continue
            if size != 1.0:
                o.data.transform(Matrix.Scale(size, 4))
            lib.bake(o)
            o.parent = self.root
            nodes.append(o.name)
        for m in mats:
            self.inst.add(nodes, m)
        self.templates[tag] = nodes
        if not ko:   # 05-C+: 이름 없는 배열(같은 세포를 여러 곳에 둔 경우)은 앞서 쓴 이름 또는 세포 이름을 쓴다
            prev = [p['ko'] for p in self.parts if p.get('cell_id') == cid and p.get('ko')]
            ko = (prev[0] if prev else spec['ko']) + f' ({len(prev) + 1})'
        self.parts.append({'part': 'cells_' + tag, 'nodes': nodes, 'layer': layer, 'ko': ko, 'go': go, 'cell_id': cid, 'instances': len(mats),
                           'en': spec['en'] + ' (array)'})
        return nodes

    def anchor(self, aid, ko, node, pos_um, kind, note=''):
        self.anchors.append({'anchor_id': f'{self.id}.{aid}', 'name_ko': ko, 'node': node, 'pos_um': list(pos_um), 'kind': kind, 'note': note})

    def finish(self, out_root, category):
        s = 1.0 / self.unit
        S = Matrix.Scale(s, 4)
        # 애니메이션 위치 키프레임도 같은 배율로(근절 수축 등). 메시만 줄이면 클립 이동량이 원래 단위로 남는다.
        for o in bpy.data.objects:
            ad = o.animation_data
            if ad and ad.action:
                fcs = getattr(ad.action, 'fcurves', None)
                if fcs is None:          # Blender 5: 슬롯·레이어 구조
                    fcs = [fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
                for fc in fcs:
                    if fc.data_path == 'location':
                        for kp in fc.keyframe_points:
                            kp.co.y *= s
                            kp.handle_left.y *= s
                            kp.handle_right.y *= s
                # 여러 객체에 걸친 클립 하나로 내보내려고 NLA 트랙(이름 = 클립 이름)에 넣는다 (STEP 04-B+ 규칙)
                clip = ad.action.name.split('.')[0]
                tr = ad.nla_tracks.new()
                tr.name = clip
                tr.strips.new(clip, int(ad.action.frame_range[0]), ad.action)
                ad.action = None
        for o in bpy.data.objects:
            if o.type == 'MESH':
                o.data.transform(S @ o.matrix_world)
                o.matrix_world = Matrix.Identity(4)
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.parent is None:
                o.parent = self.root
        lists = {}
        for n, ms in self.inst.lists.items():
            out = []
            for m in ms:
                M = Matrix(m)
                M.translation = M.translation * s
                out.append([list(r) for r in M])
            lists[n] = out
        path = os.path.join(out_root, category, self.id + '.glb')
        lib.export_glb(path, animations=self.item.get('animations', False))
        side = path[:-4] + '.instances.json'
        lib.write_json(side, lists)
        # Anchor: 장면 좌표(glTF 축: x, z, -y) — 노드 변환이 단위 행렬이라 노드 로컬 = 장면
        anchors = []
        for a in self.anchors:
            x, y, z = (v * s for v in a['pos_um'])
            anchors.append({**a, 'position': [round(x, 5), round(z, 5), round(-y, 5)]})
        tris = {}
        for o in bpy.data.objects:
            if o.type == 'MESH':
                tris[o.name] = sum(len(p.vertices) - 2 for p in o.data.polygons)
        for p in self.parts:
            p['triangles'] = sum(tris.get(n, 0) for n in p['nodes'])
            p['triangles_drawn'] = p['triangles'] * max(1, p.get('instances', 1))
        return {'id': self.id, 'file': f'{category}/{self.id}.glb', 'sidecar': f'{category}/{self.id}.instances.json', 'seed': self.item.get('seed', 1),
                'um_per_m': self.unit, 'parts': self.parts, 'anchors': anchors, 'triangles': sum(tris.values()),
                'triangles_drawn': sum(p['triangles_drawn'] for p in self.parts), 'file_size': os.path.getsize(path),
                'instances': self.inst.count(), 'params': {k: v for k, v in self.item.items() if k not in ('id',)}}


# ---------- 배치 규칙 ----------


def hex_grid(nx, ny, spacing, z=0.0, jitter=0.0, rng=None, rot_jitter=0.0):
    out = []
    for i in range(nx):
        for j in range(ny):
            x = (i - (nx - 1) / 2) * spacing + (spacing / 2 if j % 2 else 0)
            y = (j - (ny - 1) / 2) * spacing * 0.866
            if rng and jitter:
                x += rng.uniform(-jitter, jitter)
                y += rng.uniform(-jitter, jitter)
            q = Quaternion((0, 0, 1), rng.uniform(-rot_jitter, rot_jitter) if rng and rot_jitter else 0)
            out.append(lib.trs((x, y, z), q))
    return out


def on_cylinder(R, L, n_around, n_along, inward=True, axis='X', scale=1.0, rng=None, phase=0.0):
    """관 안쪽 벽에 세포를 둘러 놓는다(꼭대기 = 관 안쪽). 세포 좌표 +Z = 꼭대기."""
    out = []
    for i in range(n_along):
        x = (i - (n_along - 1) / 2) * (L / max(1, n_along))
        for k in range(n_around):
            a = 2 * math.pi * (k + (0.5 if i % 2 else 0) + phase) / n_around
            n = Vector((0, math.cos(a), math.sin(a)))
            pos = Vector((x, 0, 0)) + n * R
            up = -n if inward else n
            q = Vector((0, 0, 1)).rotation_difference(up)
            out.append(lib.trs(pos, q, scale))
    if axis == 'Z':
        Rm = Matrix.Rotation(math.pi / 2, 4, 'Y')
        out = [Rm @ m for m in out]
    return out


def on_sphere(R, n, inward=True, rng=None, cap=None, center=(0, 0, 0), scale=1.0):
    out = []
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        if cap is not None and z < cap:
            continue
        r = math.sqrt(1 - z * z)
        a = ga * i
        d = Vector((r * math.cos(a), r * math.sin(a), z))
        up = -d if inward else d
        q = Vector((0, 0, 1)).rotation_difference(up)
        out.append(lib.trs(Vector(center) + d * R, q, scale))
    return out


def scatter_box(rng, n, half, scale=1.0, flat=False, spin=True):
    out = []
    for _ in range(n):
        p = (rng.uniform(-half[0], half[0]), rng.uniform(-half[1], half[1]), rng.uniform(-half[2], half[2]))
        q = lib.rand_quat(rng) if spin and not flat else Quaternion((0, 0, 1), rng.uniform(0, math.tau))
        out.append(lib.trs(p, q, scale))
    return out


def along_path(pts, n, rng=None, scale=1.0, jitter=0.0):
    sp = [Vector(p) for p in pts]
    L = [0.0]
    for i in range(1, len(sp)):
        L.append(L[-1] + (sp[i] - sp[i - 1]).length)
    out = []
    for k in range(n):
        t = (k + 0.5) / n * L[-1]
        i = max(1, next((j for j in range(1, len(L)) if L[j] >= t), len(L) - 1))
        f = (t - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
        p = sp[i - 1].lerp(sp[i], f)
        d = (sp[i] - sp[i - 1]).normalized()
        if rng and jitter:
            p += Vector((rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter)))
        q = Vector((1, 0, 0)).rotation_difference(d)
        if rng:
            q = q @ Quaternion((1, 0, 0), rng.uniform(0, math.tau))
        out.append(lib.trs(p, q, scale))
    return out


def slab(name, w, d, h, z0, material, wave=0.0, seed=0, res=24):
    """조직층 판(위쪽 면 물결 선택). z0 = 아래 면 높이."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((w / 2, d / 2, 1)), verts=bm.verts)
    r = random.Random(seed)
    ph = r.uniform(0, 6)
    for v in bm.verts:
        v.co.z = z0 + h + (wave * math.sin(v.co.x * 0.9 / max(1, w / 20) + ph) * math.cos(v.co.y * 0.7 / max(1, d / 20)) if wave else 0)
    top = bm.faces[:]
    ret = bmesh.ops.extrude_face_region(bm, geom=top)
    for e in ret['geom']:
        if isinstance(e, bmesh.types.BMVert):
            e.co.z = z0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return lib.from_bm(name, bm, material, smooth=False)


def fibers(name, rng, n, half, radius, material, wavy=0.0, axis=None, seg=6):
    objs = []
    for i in range(n):
        if axis is None:
            d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.3))).normalized()
        else:
            d = Vector(axis).normalized() + Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), 0))
        c = Vector((rng.uniform(-half[0], half[0]), rng.uniform(-half[1], half[1]), rng.uniform(-half[2], half[2])))
        L = max(half) * rng.uniform(0.8, 1.6)
        pts = []
        side = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < 0.9 else Vector((1, 0, 0))
        for k in range(seg + 1):
            t = -0.5 + k / seg
            p = c + d * L * t + side * (wavy * math.sin(t * 12 + i))
            p.x = max(-half[0], min(half[0], p.x))
            p.y = max(-half[1], min(half[1], p.y))
            p.z = max(-half[2], min(half[2], p.z))
            pts.append(tuple(p))
        objs.append(lib.tube(f'{name}{i}', lib.smooth_path(pts, 3), radius, res=6))
    return lib.join(objs, name, material)


def build(kind, item, out_root):
    import builders_mol
    import builders_tissue
    lib.reset()
    if kind == 'molecules':
        return builders_tissue.molecule_scene(item, out_root)
    import builders_units
    import builders_cplus   # 05-C+ 교재 대조 후 다시 만든 빌더가 먼저
    import builders_cplus_b
    import builders_05f     # STEP 05-F 콩팥 단면
    import builders_05g     # STEP 05-G 누락 모델(HRA 변환·위·방광·자궁·코르티기관·성장판)
    import builders_05e     # STEP 05-E 병태(죽상경화) — 정상 모델과 별도
    fn = getattr(builders_05g, item['builder'], None) or getattr(builders_05f, item['builder'], None) or getattr(builders_05e, item['builder'], None) or getattr(builders_cplus, item['builder'], None) or getattr(builders_cplus_b, item['builder'], None) or getattr(builders_tissue, item['builder'], None) or getattr(builders_units, item['builder'])
    S = Scene(item)
    fn(S)
    r = S.finish(out_root, item.get('category', kind))
    return r
