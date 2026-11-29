# STEP 05-C 분자 모델 (Blender 내장 Python, 개발 도구)
# - 단백질: RCSB PDB mmCIF(CC0) 원자 좌표 → 주사슬 리본(Cα 관), 공간 채움(원소별 인스턴스 구), 근사 분자 표면, 리간드 공-막대
# - 작은 분자: PDB Chemical Component Dictionary 이상 좌표(ideal) + 결합 → 공-막대 / 공간 채움
# 좌표는 원본 그대로(Å)이며 장면 배율만 적용한다. 정적 구조이며 분자 동역학·결합 과정을 계산하지 않는다.
import gzip
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import lib

VDW = {'H': 1.10, 'C': 1.70, 'N': 1.55, 'O': 1.52, 'S': 1.80, 'P': 1.80, 'FE': 1.94, 'ZN': 1.39, 'MG': 1.73, 'CA': 2.31, 'NA': 2.27, 'K': 2.75,
       'CL': 1.75, 'MN': 1.97, 'CU': 1.40, 'SE': 1.90}
ELEM_MAT = {'C': ('#8f8f8f', 'el_c'), 'N': ('#3f62c8', 'el_n'), 'O': ('#d0403a', 'el_o'), 'S': ('#e0c030', 'el_s'), 'P': ('#e08a30', 'el_p'),
            'H': ('#f0f0f0', 'el_h'), 'FE': ('#c06020', 'el_fe'), 'NA': ('#a070e0', 'el_na'), 'K': ('#e0a030', 'el_k'), 'CA': ('#80c0a0', 'el_ca'),
            'CL': ('#60c060', 'el_cl'), 'X': ('#c080c0', 'el_x')}
CHAIN_COLORS = ['#6f9ccf', '#d9a05b', '#8cbf7a', '#c97b8e', '#9f8ccf', '#cfc06f', '#7fc4c4', '#c98a6a', '#a0a0c8', '#b8c870', '#d88a8a', '#7aa6a0']


def _tokens(line):
    out, cur, q = [], '', None
    for ch in line:
        if q:
            if ch == q:
                q = None
                out.append(cur)
                cur = ''
            else:
                cur += ch
        elif ch in ('"', "'") and not cur:
            q = ch
        elif ch.isspace():
            if cur:
                out.append(cur)
                cur = ''
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def read_loop(text, category):
    """mmCIF loop_ 하나를 읽는다(필요한 범주만). 반환: [dict]"""
    lines = text.splitlines()
    rows = []
    i = 0
    while i < len(lines):
        if lines[i].startswith('loop_') and i + 1 < len(lines) and lines[i + 1].startswith('_' + category + '.'):
            cols = []
            j = i + 1
            while j < len(lines) and lines[j].startswith('_' + category + '.'):
                cols.append(lines[j].split('.', 1)[1].strip())
                j += 1
            buf = []
            while j < len(lines) and not lines[j].startswith(('loop_', '#', '_')):
                buf += _tokens(lines[j])
                while len(buf) >= len(cols):
                    rows.append(dict(zip(cols, buf[:len(cols)])))
                    buf = buf[len(cols):]
                j += 1
            return rows
        i += 1
    return rows


def read_pairs(text, category):
    """loop 없이 '_cat.key value' 형태로 적힌 단일 레코드."""
    out = {}
    for line in text.splitlines():
        if line.startswith('_' + category + '.'):
            t = _tokens(line)
            if len(t) >= 2:
                out[t[0].split('.', 1)[1]] = t[1]
    return out


def load_entry(path):
    text = gzip.open(path, 'rt', encoding='utf-8', errors='replace').read()
    atoms = read_loop(text, 'atom_site')
    model1 = [a for a in atoms if a.get('pdbx_PDB_model_num', '1') == '1']
    refs = read_loop(text, 'struct_ref') or ([read_pairs(text, 'struct_ref')] if read_pairs(text, 'struct_ref') else [])
    entity = read_loop(text, 'entity') or [read_pairs(text, 'entity')]
    return model1, refs, entity


def mat_el(e):
    col, key = ELEM_MAT.get(e, ELEM_MAT['X'])
    if key not in lib.PALETTE:
        lib.PALETTE[key] = (col, 1.0)
    return key


def chain_mat(i):
    key = f'chain{i % len(CHAIN_COLORS)}'
    if key not in lib.PALETTE:
        lib.PALETTE[key] = (CHAIN_COLORS[i % len(CHAIN_COLORS)], 1.0)
    return key


def protein(item, out_root, inst):
    """반환: parts(dict part→obj), meta"""
    atoms, refs, entity = load_entry(item['path'])
    s = 1.0 / item.get('a_per_m', 10.0)          # Å → 장면 m (기본 1 m = 10 Å = 1 nm)
    pts = [(float(a['Cartn_x']), float(a['Cartn_y']), float(a['Cartn_z'])) for a in atoms]
    cen = Vector((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts), sum(p[2] for p in pts) / len(pts)))
    if item.get('orient'):
        R = Matrix(item['orient']).to_3x3()
    else:
        R = Matrix.Identity(3)

    def tr(p):
        return R @ ((Vector(p) - cen) * s)
    parts = {}
    # 리본: 사슬별 Cα 관
    chains = {}
    for a in atoms:
        if a.get('group_PDB') == 'ATOM' and a.get('label_atom_id') == 'CA':
            chains.setdefault(a.get('auth_asym_id') or a.get('label_asym_id'), []).append(tr((float(a['Cartn_x']), float(a['Cartn_y']), float(a['Cartn_z']))))
    tubes = []
    for ci, (cid, cas) in enumerate(sorted(chains.items())):
        segs, cur = [], [cas[0]]
        for k in range(1, len(cas)):
            if (cas[k] - cas[k - 1]).length > 4.3 * s:      # 사슬이 끊긴 곳(구조에 없는 잔기)
                segs.append(cur)
                cur = []
            cur.append(cas[k])
        segs.append(cur)
        objs = []
        for j, sg in enumerate(segs):
            if len(sg) >= 2:
                objs.append(lib.tube(f"{item['id']}.ribbon.{cid}.{j}", lib.smooth_path([tuple(v) for v in sg], 3), 0.9 * s, res=6))
        if objs:
            tubes.append(lib.join(objs, f"{item['id']}.ribbon.{cid}", chain_mat(ci)))
    for t in tubes:
        parts['ribbon_' + t.name.split('.')[-1]] = t
    # 공간 채움: 원소별 인스턴스 구 (Draco 메시 1개 + 행렬 N개)
    by_el = {}
    for a in atoms:
        if a.get('group_PDB') == 'HETATM' and a.get('label_comp_id') == 'HOH':
            continue
        e = (a.get('type_symbol') or 'X').upper()
        if e == 'H':
            continue
        by_el.setdefault(e, []).append(tr((float(a['Cartn_x']), float(a['Cartn_y']), float(a['Cartn_z']))))
    for e, ps in by_el.items():
        r = VDW.get(e, 1.8) * s
        tpl = lib.ico(f"{item['id']}.atoms.{e}", r, sub=1, material=mat_el(e))
        tpl['template'] = True
        for p in ps:
            inst.add([tpl.name], lib.trs(p))
        parts['atoms_' + e] = tpl
    # 리간드(물 제외 HETATM): 공-막대
    het = [a for a in atoms if a.get('group_PDB') == 'HETATM' and a.get('label_comp_id') not in ('HOH',)]
    if het:
        hp = [(tr((float(a['Cartn_x']), float(a['Cartn_y']), float(a['Cartn_z']))), (a.get('type_symbol') or 'X').upper(), a.get('label_comp_id')) for a in het]
        objs = [lib.ico(f"{item['id']}.lig.a{i}", 0.35 * s, loc=tuple(p), sub=1) for i, (p, e, c) in enumerate(hp)]
        for i in range(len(hp)):
            for j in range(i + 1, len(hp)):
                if (hp[i][0] - hp[j][0]).length < 1.95 * s and hp[i][2] == hp[j][2]:
                    objs.append(lib.tube(f"{item['id']}.lig.b{i}_{j}", [tuple(hp[i][0]), tuple(hp[j][0])], 0.15 * s, res=4))
        parts['ligands'] = lib.join(objs, f"{item['id']}.ligands", 'granule_red')
    # 근사 분자 표면: 원자 점 → 부피(Points to Volume) → 메시
    if item.get('surface', True):
        heavy = [tr((float(a['Cartn_x']), float(a['Cartn_y']), float(a['Cartn_z']))) for a in atoms
                 if a.get('label_comp_id') != 'HOH' and (a.get('type_symbol') or '').upper() != 'H']
        me = bpy.data.meshes.new(item['id'] + '.surface')
        me.from_pydata([tuple(v) for v in heavy], [], [])
        ob = lib.link(bpy.data.objects.new(item['id'] + '.surface', me))
        tree = bpy.data.node_groups.new('surf', 'GeometryNodeTree')
        tree.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
        tree.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        gi, go = tree.nodes.new('NodeGroupInput'), tree.nodes.new('NodeGroupOutput')
        m2p = tree.nodes.new('GeometryNodeMeshToPoints')
        p2v = tree.nodes.new('GeometryNodePointsToVolume')
        v2m = tree.nodes.new('GeometryNodeVolumeToMesh')
        p2v.inputs['Radius'].default_value = 2.1 * s
        try:
            p2v.resolution_mode = 'VOXEL_SIZE'
            p2v.inputs['Voxel Size'].default_value = item.get('voxel', 1.4) * s
        except Exception:   # noqa: BLE001
            pass
        tree.links.new(gi.outputs[0], m2p.inputs[0])
        tree.links.new(m2p.outputs[0], p2v.inputs['Points'])
        tree.links.new(p2v.outputs[0], v2m.inputs['Volume'])
        tree.links.new(v2m.outputs[0], go.inputs[0])
        md = ob.modifiers.new('surf', 'NODES')
        md.node_group = tree
        lib.apply_mods(ob)
        n = len(ob.data.polygons)
        if n > item.get('surface_max', 60000):
            dm = ob.modifiers.new('dec', 'DECIMATE')
            dm.ratio = item.get('surface_max', 60000) / n
            lib.apply_mods(ob)
        lib.outward_normals(ob)
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.data.materials.clear()          # GN이 만든 빈 재질 칸(0번)을 비운다 — 안 비우면 재질 없이 내보내진다
        ob.data.materials.append(lib.mat(item.get('surface_mat', 'receptor')))
        parts['surface'] = ob
    unp = sorted({r.get('pdbx_db_accession') for r in refs if r.get('db_name') == 'UNP' and r.get('pdbx_db_accession')})
    meta = {'atoms_model1': len(atoms), 'chains': sorted(chains), 'elements': {e: len(v) for e, v in by_el.items()}, 'uniprot_from_mmcif': unp,
            'hetero_groups': sorted({a.get('label_comp_id') for a in het}), 'a_per_m': item.get('a_per_m', 10.0),
            'size_nm': [round(x, 1) for x in _extent([tr(p) for p in pts], 1 / s / 10)]}
    return parts, meta


def _extent(vs, k):
    mn = [min(v[i] for v in vs) for i in range(3)]
    mx = [max(v[i] for v in vs) for i in range(3)]
    return [(mx[i] - mn[i]) * k for i in range(3)]


def small_molecule(item, out_root, inst):
    text = open(item['path'], encoding='utf-8', errors='replace').read()
    at = read_loop(text, 'chem_comp_atom') or [read_pairs(text, 'chem_comp_atom')]
    bonds = read_loop(text, 'chem_comp_bond') or ([read_pairs(text, 'chem_comp_bond')] if read_pairs(text, 'chem_comp_bond') else [])
    s = 1.0 / item.get('a_per_m', 1.0)

    def xyz(a):
        for k in ('pdbx_model_Cartn_x_ideal', 'model_Cartn_x'):
            v = a.get(k)
            if v not in (None, '?', '.'):
                return Vector((float(v), float(a[k.replace('_x', '_y')]), float(a[k.replace('_x', '_z')])))
        return Vector((0, 0, 0))
    P = {a['atom_id']: (xyz(a), (a.get('type_symbol') or 'X').upper()) for a in at}
    cen = sum((p for p, e in P.values()), Vector()) / max(1, len(P))
    parts = {}
    balls, sf = {}, {}
    for aid, (p, e) in P.items():
        q = (p - cen) * s
        r = 0.32 if e != 'H' else 0.2
        balls.setdefault(e, []).append(lib.ico(f"{item['id']}.b.{aid}", r * s, loc=tuple(q), sub=2))
        sf.setdefault(e, []).append(lib.ico(f"{item['id']}.s.{aid}", VDW.get(e, 1.8) * s * (item.get('ion_r', 1.0) if len(P) == 1 else 1.0), loc=tuple(q), sub=2))
    for e, objs in balls.items():
        parts['ball_' + e] = lib.join(objs, f"{item['id']}.ball.{e}", mat_el(e))
    st = []
    for b in bonds:
        a1, a2 = b.get('atom_id_1'), b.get('atom_id_2')
        if a1 in P and a2 in P:
            st.append(lib.tube(f"{item['id']}.bond.{a1}.{a2}", [tuple((P[a1][0] - cen) * s), tuple((P[a2][0] - cen) * s)], 0.12 * s, res=6))
    if st:
        parts['bonds'] = lib.join(st, f"{item['id']}.bonds", 'plain')
    for e, objs in sf.items():
        parts['spacefill_' + e] = lib.join(objs, f"{item['id']}.spacefill.{e}", mat_el(e))
    return parts, {'atoms': len(P), 'bonds': len(bonds), 'formula': read_pairs(text, 'chem_comp').get('formula'),
                   'name': read_pairs(text, 'chem_comp').get('name'), 'a_per_m': item.get('a_per_m', 1.0)}
