# STEP 05-C 기능 단위·장기 미세 구조 빌더 (Blender 내장 Python, 개발 도구)
# 교과서 일반 구조를 단순화한 교육용 개념 모델(PROCEDURAL_CONCEPTUAL). 개수·밀도·비율은 교육용 배열이며 정량 근거가 아니다.
# 단위 µm(시냅스·여과장벽·근절은 nm 또는 µm, item의 um_per_m로 장면 배율). 상호작용 지점은 Anchor로 남긴다.
import math

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

import builders as B
import lib


def _tube_net(name, rng, center, R, n, r, material, inward=False):
    """구 표면을 감싸는 모세혈관 그물(교육용): 위도·경도 선을 흔들어 만든다."""
    objs = []
    for k in range(n):
        a0 = rng.uniform(0, math.tau)
        pts = []
        for t in range(13):
            th = -1.2 + t * 0.2
            ph = a0 + 0.35 * math.sin(t * 0.9 + k)
            pts.append(tuple(Vector(center) + Vector((math.cos(th) * math.cos(ph), math.cos(th) * math.sin(ph), math.sin(th))) * R))
        objs.append(lib.tube(f'{name}{k}', lib.smooth_path(pts, 3), r, res=6))
    return lib.join(objs, name, material)


# =====================================================================================
# 호흡기
# =====================================================================================
def alveolar_acinus(S):
    """종말세기관지 → 호흡세기관지 → 폐포관 → 폐포낭·폐포 + 모세혈관망 + 폐포 세포. 단위 µm."""
    rng = S.rng
    tb = lib.tube('terminal_bronchiole', [(0, 0, 900), (0, 0, 600)], 120, res=12)
    rb = lib.tube('respiratory_bronchiole', lib.smooth_path([(0, 0, 600), (40, 0, 420), (0, 0, 260)], 5), 90, res=12)
    S.add('terminal_bronchiole', lib.join([tb], 'terminal_bronchiole', 'airway'), 'airway', '종말세기관지', 'terminal bronchiole')
    S.add('respiratory_bronchiole', lib.join([rb], 'respiratory_bronchiole', 'airway'), 'airway', '호흡세기관지', 'respiratory bronchiole')
    ducts, sacs, alv, caps = [], [], [], []
    ends = []
    for k, ang in enumerate((-0.7, 0.7)):
        d = Vector((math.sin(ang), 0.25 * k, -math.cos(ang)))
        p0 = Vector((0, 0, 260))
        p1 = p0 + d * 380
        ducts.append(lib.tube(f'duct{k}', [tuple(p0), tuple(p1)], 70, res=12))
        for j in range(6):
            t = 0.25 + j * 0.13
            c = p0.lerp(p1, t) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized() * 95
            alv.append(lib.sphere(f'ad{k}_{j}', 85, loc=tuple(c), seg=20, rings=10))
        for s in range(3):
            sd = (d + Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(-0.3, 0.3)))).normalized()
            sc = p1 + sd * 230
            sacs.append(lib.tube(f'sack{k}_{s}', [tuple(p1), tuple(sc)], 60, res=10))
            for j in range(5):
                c = sc + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized() * 110
                alv.append(lib.sphere(f'as{k}_{s}_{j}', 110, loc=tuple(c), seg=22, rings=12))
                ends.append(c)
    S.add('alveolar_ducts', lib.join(ducts, 'alveolar_ducts', 'airway'), 'airway', '폐포관', 'alveolar duct')
    S.add('alveolar_sacs', lib.join(sacs, 'alveolar_sacs', 'airway'), 'airway', '폐포낭(통로)', 'alveolar sac')
    S.add('alveoli', lib.join(alv, 'alveoli_walls', 'alveolar_wall'), 'alveoli', '폐포(벽, 반투명)', 'pulmonary alveolus')
    for i, c in enumerate(ends[::3]):
        caps.append(_tube_net(f'cap{i}', rng, tuple(c), 115, 4, 4.5, 'capillary'))
    S.add('capillary_network', lib.join(caps, 'pulmonary_capillary_network', 'capillary'), 'vessels', '폐 모세혈관망(교육용 그물)', 'capillary')
    art = lib.tube('pulmonary_arteriole', lib.smooth_path([(-60, -150, 900), (-40, -140, 400), (-200, -100, -100)], 5), 25)
    vein = lib.tube('pulmonary_venule', lib.smooth_path([(60, 150, 900), (60, 140, 400), (220, 100, -100)], 5), 30)
    S.add('pulmonary_arteriole', lib.join([art], 'pulmonary_arteriole', 'pulm_artery'), 'vessels', '폐동맥 가지(산소 적은 혈액, 교육용 색)', 'pulmonary artery')
    S.add('pulmonary_venule', lib.join([vein], 'pulmonary_venule', 'pulm_vein'), 'vessels', '폐정맥 가지(산소 많은 혈액, 교육용 색)', 'pulmonary vein')
    t1 = [lib.trs(c + Vector((0, 0, 108)), scale=1.2) for c in ends[:8]]
    S.cell_array('cell.type1_pneumocyte', t1, 'cells', '제1형 폐포세포(얇게 퍼짐)', key='type1')
    t2 = [lib.trs(c + Vector((105, 0, 20)), Vector((0, 0, 1)).rotation_difference(Vector((-1, 0, 0)))) for c in ends[::2]]
    S.cell_array('cell.type2_pneumocyte', t2, 'cells', '제2형 폐포세포(표면활성제)', key='type2', keep=('granules',))
    S.cell_array('cell.alveolar_macrophage', [lib.trs(c + Vector((0, 40, -60))) for c in ends[1::5]], 'cells', '폐포대식세포', key='macrophage')
    for i, c in enumerate(ends[:4]):
        S.anchor(f'alveolus{i}', f'폐포 공기 공간 {i + 1}', 'alveoli_walls', tuple(c), 'gas_space')
    S.anchor('airflow_in', '공기 들어오는 곳', 'terminal_bronchiole', (0, 0, 880), 'flow')


def respiratory_membrane(S):
    """호흡막 확대(단위 µm): 폐포 공기 – 표면활성제 – 제1형 폐포세포 – 융합 바닥막 – 내피세포 – 혈장 – 적혈구. 전체 두께 약 0.5 µm(교과서 일반 수치)."""
    w, d = 12, 8
    z = 0.0
    layers = [('surfactant', '표면활성제 층', 0.05, 'surfactant', 'pulmonary surfactant'), ('type1_cell', '제1형 폐포세포(세포질)', 0.15, 'type1', 'type I pneumocyte'),
              ('basement_membrane', '융합된 바닥막', 0.1, 'basement', 'basement membrane'), ('endothelium', '모세혈관 내피세포', 0.15, 'endothelium', 'endothelial cell')]
    tops = {}
    for key, ko, th, mat, go in layers:
        o = B.slab(key, w, d, th, z, mat, res=10)
        S.add(key, o, 'membrane_layers', ko, go)
        tops[key] = z + th
        z += th
    S.add('alveolar_air', B.slab('alveolar_air', w, d, 2.5, z, 'air', res=4), 'spaces', '폐포 공기', 'alveolar space')
    S.add('capillary_lumen', B.slab('capillary_lumen', w, d, 3.5, -3.5, 'lumen_blood', res=4), 'spaces', '모세혈관 내강(혈장)', 'capillary lumen')
    S.cell_array('cell.erythrocyte', [lib.trs((-2.5, 0, -2.0), Quaternion((1, 0, 0), 1.3)), lib.trs((3.5, 1.5, -2.2), Quaternion((0, 1, 0), 0.4))], 'rbc', '적혈구', key='rbc')
    S.anchor('air_side', '폐포 쪽(O₂ 출발)', 'alveolar_air', (0, 0, z + 1.0), 'gas_space')
    S.anchor('blood_side', '혈액 쪽(CO₂ 출발)', 'capillary_lumen', (0, 0, -1.5), 'gas_space')
    S.anchor('membrane', '호흡막 통과 지점(확산)', 'basement_membrane', (0, 0, tops['basement_membrane']), 'diffusion')


# =====================================================================================
# 비뇨기
# =====================================================================================


# =====================================================================================
# 심혈관
# =====================================================================================
def _vessel(S, key, ko, R, wall, loc, layers, L=None, cut=True, valve=False):
    objs = {}
    r_in = R - wall
    acc = r_in
    L = L or R * 3
    for name, frac, mat, lko in layers:
        th = wall * frac
        o = lib.cylinder(f'{key}.{name}', acc + th, L, loc=loc, seg=40, axis='X', cap=False)
        acc += th
        if cut:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < loc[1] and f.calc_center_median().z > loc[2]], context='FACES')
            bm.to_mesh(o.data)
            bm.free()
        o.data.materials.append(lib.mat(mat))
        for p in o.data.polygons:
            p.use_smooth = True
        S.add(f'{key}_{name}', o, key, f'{ko}: {lko}', {'intima': 'tunica intima', 'media': 'tunica media', 'adventitia': 'tunica adventitia', 'endothelium': 'endothelium'}.get(name))
        objs[name] = o
    if valve:
        cusps = []
        for s in (-1, 1):
            c = lib.sphere(f'{key}.cusp{s}', 1.0, loc=(loc[0], loc[1] + s * r_in * 0.45, loc[2]), seg=16, rings=8, scale=(r_in * 0.5, r_in * 0.55, r_in * 0.9))
            cusps.append(c)
        S.add(f'{key}_valve', lib.join(cusps, f'{key}.valve', 'endothelium'), key, f'{ko}: 정맥판막', 'venous valve')
    return objs


def vessel_walls(S):
    """동맥·정맥·세동맥·세정맥 벽 비교(단위 µm, 크기는 교육용 축소): 내막·중막·외막 두께 차이."""
    _vessel(S, 'artery', '근육형 동맥', 300, 120, (0, 0, 0), [('intima', 0.1, 'endothelium', '내막'), ('media', 0.6, 'smooth_muscle', '중막(평활근 두꺼움)'),
                                                            ('adventitia', 0.3, 'adventitia', '외막')])
    _vessel(S, 'vein', '정맥', 380, 60, (0, 900, 0), [('intima', 0.12, 'endothelium', '내막'), ('media', 0.3, 'smooth_muscle', '중막(얇음)'),
                                                      ('adventitia', 0.58, 'vein_wall', '외막(두꺼움)')], valve=True)
    _vessel(S, 'arteriole', '세동맥', 40, 18, (0, -500, 0), [('intima', 0.25, 'endothelium', '내막'), ('media', 0.6, 'smooth_muscle', '평활근 1~2층'),
                                                             ('adventitia', 0.15, 'adventitia', '얇은 외막')], L=300)
    _vessel(S, 'venule', '세정맥', 45, 8, (0, -700, 0), [('intima', 0.5, 'endothelium', '내피'), ('adventitia', 0.5, 'vein_wall', '얇은 벽')], L=300)
    S.anchor('artery_lumen', '동맥 내강', 'artery.intima', (0, 0, 0), 'lumen')
    S.anchor('vein_lumen', '정맥 내강', 'vein.intima', (0, 900, 0), 'lumen')


def capillary_types(S):
    """연속·창·굴모세혈관 비교(단위 µm)."""
    rng = S.rng
    for k, (key, ko, gaps) in enumerate((('continuous', '연속모세혈관(근육·뇌 등)', 0), ('fenestrated', '창모세혈관(콩팥·장·내분비샘)', 1), ('sinusoid', '굴모세혈관(간·비장·골수)', 2))):
        y = (k - 1) * 30
        R = 4.5 if k < 2 else 9
        wall = lib.cylinder(f'{key}_wall', R, 40, loc=(0, y, 0), seg=32, axis='X', cap=False)
        if gaps == 2:
            bm = bmesh.new()
            bm.from_mesh(wall.data)
            bmesh.ops.delete(bm, geom=[f for i, f in enumerate(bm.faces) if (i * 7) % 5 == 0], context='FACES')
            bm.to_mesh(wall.data)
            bm.free()
        wall.data.materials.append(lib.mat('endothelium'))
        S.add(key + '_endothelium', wall, key, f'{ko}: 내피', 'endothelium')
        if gaps == 1:
            fen = [lib.torus(f'{key}_f{i}', 0.35, 0.08, loc=(0, 0, 0), seg=12, sides=4) for i in range(30)]
            for i, f in enumerate(fen):
                a = rng.uniform(0, math.tau)
                f.data.transform(Matrix.LocRotScale((rng.uniform(-18, 18), y + R * math.cos(a), R * math.sin(a)), Vector((1, 0, 0)).rotation_difference(Vector((0, math.cos(a), math.sin(a)))) @ Quaternion((0, 1, 0), math.pi / 2), (1, 1, 1)))
            S.add(key + '_fenestrae', lib.join(fen, f'{key}_fenestrae', 'lumen_blood'), key, f'{ko}: 창(구멍)', 'endothelial fenestra')
        bm_ = lib.cylinder(f'{key}_bm', R + 0.3, 40, loc=(0, y, 0), seg=32, axis='X', cap=False)
        bm_.data.materials.append(lib.mat('basement'))
        S.add(key + '_basement', bm_, key, f'{ko}: 바닥막' + (' (끊김)' if gaps == 2 else ''), 'basement membrane')
    S.cell_array('cell.erythrocyte', [lib.trs((x, (k - 1) * 30, 0), Quaternion((0, 1, 0), 1.2)) for k in range(3) for x in (-10, 8)], 'blood', '적혈구', key='rbc')


def synapse(S):
    """화학적 시냅스(단위 nm): 시냅스전 말단(소포·미토콘드리아·활성대) – 시냅스 틈(약 20 nm) – 시냅스후막(수용체)."""
    rng = S.rng
    pre = lib.sphere('presynaptic_terminal', 500, loc=(0, 0, 520), seg=40, rings=20, scale=(1, 1, 0.9))
    bm = bmesh.new()
    bm.from_mesh(pre.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -80 and f.calc_center_median().z > 300], context='FACES')
    bm.to_mesh(pre.data)
    bm.free()
    S.add('presynaptic_terminal', lib.join([pre], 'presynaptic_terminal', 'axon'), 'pre', '축삭말단(시냅스전, 앞쪽 잘라냄)', 'presynaptic membrane')
    sv = lib.ico('synaptic_vesicle', 20, sub=2, material='synaptic_vesicle')
    lib.bake(sv)
    sv.parent = S.root
    n = 0
    for p in lib.sample_in_ellipsoid(rng, 140, (380, 380, 300), center=(0, 0, 560)):
        S.inst.add([sv.name], lib.trs(p))
        n += 1
    for i in range(12):
        S.inst.add([sv.name], lib.trs((rng.uniform(-150, 150), rng.uniform(-150, 150), 70)))
        n += 1
    S.parts.append({'part': 'synaptic_vesicles', 'nodes': [sv.name], 'layer': 'pre', 'ko': '시냅스 소포(신경전달물질 저장, 일부는 활성대에 대기)', 'go': 'synaptic vesicle', 'instances': n})
    mito = [lib.capsule(f'm{i}', 70, 400, loc=(rng.uniform(-250, 250), rng.uniform(-150, 250), rng.uniform(600, 800)), direction=(1, rng.uniform(-0.5, 0.5), 0.2)) for i in range(3)]
    S.add('mitochondria', lib.join(mito, 'presynaptic_mitochondria', 'mito'), 'pre', '미토콘드리아', 'mitochondrion')
    S.add('active_zone', B.slab('active_zone', 360, 360, 12, 30, 'nucleolus', res=6), 'pre', '활성대(소포 융합 자리)', 'presynaptic active zone')
    cach = lib.cylinder('ca_channel', 8, 30, seg=8, material='ion_ca')
    lib.bake(cach)
    cach.parent = S.root
    for i in range(14):
        S.inst.add([cach.name], lib.trs((rng.uniform(-170, 170), rng.uniform(-170, 170), 32)))
    S.parts.append({'part': 'ca_channels', 'nodes': [cach.name], 'layer': 'pre', 'ko': '전압개폐 Ca²⁺ 통로(위치 표시)', 'go': 'voltage-gated calcium channel complex', 'instances': 14})
    S.add('synaptic_cleft', B.slab('synaptic_cleft', 900, 900, 20, 0, 'air', res=4), 'cleft', '시냅스 틈(약 20 nm)', 'synaptic cleft')
    post = B.slab('postsynaptic_membrane', 1100, 1100, 300, -300, 'neuron', res=10)
    S.add('postsynaptic', post, 'post', '시냅스후 세포(가지돌기)', 'postsynaptic membrane')
    S.add('psd', B.slab('postsynaptic_density', 380, 380, 30, -30, 'chromatin', res=6), 'post', '시냅스후 치밀질', 'postsynaptic density')
    rc = lib.cylinder('nt_receptor', 6, 16, seg=8, material='receptor')
    lib.bake(rc)
    rc.parent = S.root
    for i in range(36):
        S.inst.add([rc.name], lib.trs((rng.uniform(-180, 180), rng.uniform(-180, 180), 4)))
    S.parts.append({'part': 'receptors', 'nodes': [rc.name], 'layer': 'post', 'ko': '신경전달물질 수용체(위치 표시)', 'go': 'neurotransmitter receptor complex', 'instances': 36})
    nt = lib.ico('neurotransmitter', 3, sub=1, material='synaptic_vesicle')
    lib.bake(nt)
    nt.parent = S.root
    for i in range(60):
        S.inst.add([nt.name], lib.trs((rng.uniform(-120, 120), rng.uniform(-120, 120), rng.uniform(2, 18))))
    S.parts.append({'part': 'neurotransmitter', 'nodes': [nt.name], 'layer': 'cleft', 'ko': '신경전달물질(표시용 점: 실제 분자 크기·수 아님)', 'instances': 60})
    S.anchor('release', '소포 융합·분비 지점', 'active_zone', (0, 0, 40), 'release')
    S.anchor('cleft', '시냅스 틈', 'synaptic_cleft', (0, 0, 10), 'diffusion')
    S.anchor('binding', '수용체 결합 지점', 'postsynaptic_density', (0, 0, -5), 'binding')
    S.anchor('action_potential', '활동전위 도착(전기 신호)', 'presynaptic_terminal', (0, 0, 1000), 'signal')


def nmj(S):
    """신경근접합부(단위 µm): 운동신경 말단 → 접합 주름이 있는 운동종판(근섬유)."""
    rng = S.rng
    fib = lib.cylinder('muscle_fiber', 25, 160, seg=40, axis='X', material='muscle')
    S.add('muscle_fiber', fib, 'muscle', '골격근섬유', 'skeletal muscle fiber')
    ax = lib.tube('motor_axon', lib.smooth_path([(-20, 0, 120), (-10, 0, 70), (0, 0, 40)], 5), 3, material='axon')
    my = lib.tube('axon_myelin', [(-20, 0, 120), (-14, 0, 85)], 5.5, material='myelin')
    S.add('motor_axon', ax, 'nerve', '운동신경 축삭', 'axon')
    S.add('myelin', my, 'nerve', '수초(말단 앞에서 끝남)', 'myelin sheath')
    terms = []
    for k in range(6):
        a = k * math.pi / 3
        pts = [(0, 0, 40), (12 * math.cos(a), 12 * math.sin(a), 30), (20 * math.cos(a), 20 * math.sin(a), 27)]
        terms.append(lib.tube(f'bt{k}', lib.smooth_path(pts, 4), 2.2))
        terms.append(lib.sphere(f'bb{k}', 4, loc=(20 * math.cos(a), 20 * math.sin(a), 27), seg=12, rings=8, scale=(1, 1, 0.6)))
    S.add('terminal_boutons', lib.join(terms, 'axon_terminal_boutons', 'axon'), 'nerve', '축삭말단(아세틸콜린 소포)', 'axon terminus')
    folds = [lib.cylinder(f'jf{i}', 0.5, 40, loc=(-20 + i * 3, 0, 24), seg=6, axis='Y') for i in range(14)]
    S.add('junctional_folds', lib.join(folds, 'junctional_folds', 'receptor'), 'endplate', '접합 주름(운동종판, ACh 수용체 밀집)', 'motor end-plate')
    S.anchor('ach_release', 'ACh 분비', 'axon_terminal_boutons', (0, 0, 27), 'release')
    S.anchor('endplate', '운동종판(종판 전위)', 'junctional_folds', (0, 0, 25), 'binding')


# =====================================================================================
# 근육
# =====================================================================================
def sarcomere(S):
    """근원섬유 마디(근절) 3개(단위 nm): Z선·M선·가는(액틴)·굵은(미오신) 필라멘트·티틴 + 근형질세망·T세관(삼조체).
    클립 'contract': 가는 필라멘트가 M선 쪽으로 미끄러지고 Z선이 가까워진다. 필라멘트 자체 길이는 바뀌지 않는다."""
    SL = 2400           # 이완 근절 길이(nm, 교과서 일반 수치 약 2.2~2.5 µm)
    thick_len, thin_len = 1600, 1000
    shorten = S.item.get('shorten', 300)       # 반근절당 미끄러짐(nm)
    n = 3
    frames = (1, 40, 80)
    rng = S.rng
    grid_thick = [(y, z) for y in (-60, 0, 60) for z in (-52, 0, 52)]
    for s in range(n):
        x0 = (s - (n - 1) / 2) * SL
        thick = [lib.cylinder(f'thick{s}_{i}', 7.5, thick_len, loc=(x0, y, z), seg=8, axis='X') for i, (y, z) in enumerate(grid_thick)]
        heads = []
        for i, (y, z) in enumerate(grid_thick):
            for k in range(28):
                xx = x0 + (-thick_len / 2 + 80 + k * (thick_len - 160) / 27)
                if abs(xx - x0) < 80:
                    continue
                a = k * 2.1
                heads.append(lib.ico(f'h{s}_{i}_{k}', 5, loc=(xx, y + 11 * math.cos(a), z + 11 * math.sin(a)), sub=0))
        thick_o = S.add(f'thick_{s}', lib.join(thick + heads, f'thick_filaments_{s}', 'myosin'), 'filaments', f'근절 {s + 1}: 굵은 필라멘트(미오신, 머리 돌기)', 'myosin filament')
        mline_o = S.add(f'mline_{s}', lib.cylinder(f'm_line_{s}', 110, 20, loc=(x0, 0, 0), seg=24, axis='X', material='chromatin'), 'bands', f'근절 {s + 1}: M선', 'M band')
        # 근절마다 2×shorten 짧아지고 전체가 가운데로 모인다: 근절 s 중심(M선·굵은 필라멘트) 이동 = −(s − (n−1)/2)·2·shorten
        dm = -(s - (n - 1) / 2) * 2 * shorten
        for o in (thick_o, mline_o):
            for f, v in ((frames[0], 0), (frames[1], dm), (frames[2], 0)):
                o.location = (v, 0, 0)
                o.keyframe_insert('location', frame=f)
        for side in (-1, 1):
            zx = x0 + side * SL / 2
            thin = []
            for y in range(-90, 91, 30):
                for z in range(-78, 79, 26):
                    if (y, z) in [(gy, gz) for gy, gz in grid_thick]:
                        continue
                    thin.append(lib.cylinder(f'thin{s}_{side}_{y}_{z}', 3.5, thin_len, loc=(zx - side * thin_len / 2, y, z), seg=6, axis='X'))
            ob = lib.join(thin, f'thin_filaments_{s}_{"L" if side < 0 else "R"}', 'actin')
            S.add(f'thin_{s}_{side}', ob, 'filaments', f'근절 {s + 1}: 가는 필라멘트(액틴·트로포미오신·트로포닌)', 'actin filament')
            # 가는 필라멘트는 붙어 있는 Z선과 함께 움직인다(Z선 k 이동 = −(k − n/2)·2·shorten). 필라멘트 길이는 그대로.
            k = s if side < 0 else s + 1
            dz = -(k - n / 2) * 2 * shorten
            for f, v in ((frames[0], 0), (frames[1], dz), (frames[2], 0)):
                ob.location = (v, 0, 0)
                ob.keyframe_insert('location', frame=f)
    zl = []
    for s in range(n + 1):
        x = (s - n / 2) * SL
        z = lib.cylinder(f'z_line_{s}', 120, 30, loc=(x, 0, 0), seg=24, axis='X', material='zline')
        S.add(f'zline_{s}', z, 'bands', f'Z선 {s + 1}', 'Z disc')
        mid = s - n / 2
        z.location = (0, 0, 0)
        z.keyframe_insert('location', frame=frames[0])
        z.location = (-mid * 2 * shorten, 0, 0)       # 근절마다 2×shorten 짧아짐 → 가운데 기준으로 모인다
        z.keyframe_insert('location', frame=frames[1])
        z.location = (0, 0, 0)
        z.keyframe_insert('location', frame=frames[2])
    sr = lib.cylinder('sarcoplasmic_reticulum', 175, n * SL, seg=36, axis='X', cap=False)
    sr.data.materials.append(lib.mat('sr'))
    S.add('sarcoplasmic_reticulum', sr, 'membranes', '근형질세망(Ca²⁺ 저장, 반투명 원통으로 단순화)', 'sarcoplasmic reticulum')
    tt = [lib.torus(f'tt{s}', 185, 12, loc=(0, 0, 0), seg=32, sides=8) for s in range(n * 2)]
    for i, t in enumerate(tt):
        s = i // 2
        x = (s - (n - 1) / 2) * SL + (-1 if i % 2 else 1) * thick_len / 2
        t.data.transform(Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    S.add('t_tubules', lib.join(tt, 't_tubules', 'ttubule'), 'membranes', 'T세관(A대·I대 경계, 포유류 골격근)', 'T-tubule')
    S.item['animations'] = True
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = frames[0], frames[2]
    for o in bpy.data.objects:
        if o.animation_data and o.animation_data.action:
            o.animation_data.action.name = 'contract'
    S.anchor('ca_release', 'Ca²⁺ 방출(근형질세망)', 'sarcoplasmic_reticulum', (0, 0, 175), 'release')
    S.anchor('cross_bridge', '가로다리(미오신 머리-액틴 결합)', 'thick_filaments_1', (500, 30, 0), 'binding')


# =====================================================================================
# 소화기
# =====================================================================================








def thyroid_follicles(S):
    rng = S.rng
    for k, c in enumerate([(0, 0, 0), (130, 20, 0), (-120, 40, 20), (20, 130, -10), (10, -125, 10)]):
        R = rng.uniform(45, 60)
        S.cell_array('cell.thyroid_follicular', [lib.trs(Vector(c) + m.translation, m.to_quaternion(), 0.8) for m in B.on_sphere(R, 70, inward=True)], 'follicles', '갑상샘소포세포' if k == 0 else '', key=f'fc{k}', keep=('vesicle',))
        S.add(f'colloid_{k}', lib.sphere(f'colloid_{k}', R - 8, loc=c, seg=22, rings=12, material='colloid'), 'follicles', '콜로이드(티로글로불린 저장)' if k == 0 else f'콜로이드 {k + 1}', 'thyroid follicle colloid')
    S.cell_array('cell.parafollicular', [lib.trs((70, 10, 40)), lib.trs((-60, 90, 0)), lib.trs((60, -70, 20))], 'cells', '소포곁세포(C세포, 칼시토닌)', key='parafollicular')
    S.add('capillaries', _tube_net('thyroid_capillaries', rng, (0, 0, 0), 140, 10, 4, 'capillary'), 'vessels', '모세혈관', 'capillary')


def adrenal_cortex(S):
    """부신 단면(단위 µm, 교육용 축소): 피막 – 사구대(알도스테론) – 다발대(코르티솔) – 그물대(안드로겐) – 수질(에피네프린)."""
    W, D = 900, 400
    z = 0
    for key, ko, th, mat, go in (('medulla', '수질(크롬친화세포: 아드레날린·노르아드레날린)', 300, 'medulla_adrenal', 'adrenal medulla'),
                                 ('zona_reticularis', '그물대(안드로겐)', 120, 'cortex_zr', 'zona reticularis'),
                                 ('zona_fasciculata', '다발대(코르티솔, 가장 두꺼움)', 360, 'cortex_zf', 'zona fasciculata'),
                                 ('zona_glomerulosa', '사구대(알도스테론)', 90, 'cortex_zg', 'zona glomerulosa'), ('capsule', '피막', 30, 'capsule', 'capsule of adrenal gland')):
        S.add(key, B.slab(key, W, D, th, z, mat, res=10), 'zones', ko, go)
        z += th
    cords = [lib.cylinder(f'cord{i}', 12, 340, loc=(-400 + i * 50, 0, 600), seg=8) for i in range(17)]
    S.add('fasciculata_cords', lib.join(cords, 'fasciculata_cell_cords', 'cortex_zr'), 'zones', '다발대 세포줄(곧게 늘어섬)', 'zona fasciculata')
    S.add('sinusoids', lib.join([lib.cylinder(f'sn{i}', 5, 860, loc=(-375 + i * 50, 30, 450), seg=6) for i in range(16)], 'cortical_sinusoids', 'sinusoid'), 'vessels', '굴모세혈관(피질 → 수질)', 'sinusoid')
    S.anchor('aldosterone', '알도스테론 분비(사구대)', 'zona_glomerulosa', (0, 0, 825), 'secretion')
    S.anchor('cortisol', '코르티솔 분비(다발대)', 'zona_fasciculata', (0, 0, 600), 'secretion')
    S.anchor('epinephrine', '아드레날린 분비(수질)', 'medulla', (0, 0, 150), 'secretion')


def lymph_node(S):
    rng = S.rng
    node = lib.sphere('capsule', 600, seg=40, rings=20, scale=(1.4, 1, 0.8))
    bm = bmesh.new()
    bm.from_mesh(node.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -100], context='FACES')
    bm.to_mesh(node.data)
    bm.free()
    S.add('capsule', lib.join([node], 'lymph_node_capsule', 'capsule'), 'structure', '피막(앞쪽 잘라냄)', 'capsule of lymph node')
    fol, gc = [], []
    for k in range(7):
        a = -0.2 + k * 0.55
        c = Vector((700 * math.cos(a), 0, 380 * math.sin(a) + 80))
        fol.append(lib.sphere(f'fol{k}', 140, loc=tuple(c), seg=18, rings=10))
        gc.append(lib.sphere(f'gc{k}', 70, loc=tuple(c + Vector((0, 0, -20))), seg=14, rings=8))
    S.add('follicles', lib.join(fol, 'lymphoid_follicles_cortex', 'lymphocyte_zone'), 'cortex', '겉질 림프소절(B세포)', 'lymphoid follicle')
    S.add('germinal_centers', lib.join(gc, 'germinal_centers', 'germinal'), 'cortex', '배중심(B세포 증식)', 'germinal center')
    S.add('paracortex', lib.sphere('paracortex', 420, loc=(0, 0, 50), seg=24, rings=12, scale=(1.3, 0.8, 0.6), material='white_pulp'), 'cortex', '속겉질(T세포 영역)', 'paracortex')
    cords = [lib.tube(f'mc{k}', lib.smooth_path([(rng.uniform(-300, 300), rng.uniform(-60, 60), -150), (rng.uniform(-150, 150), 0, -300), (0, 0, -440)], 4), 40) for k in range(6)]
    S.add('medulla', lib.join(cords, 'medullary_cords', 'medulla_lymph'), 'medulla', '수질 끈·굴', 'medulla of lymph node')
    aff = [lib.tube(f'aff{k}', [(800 * math.cos(a), 0, 450 * math.sin(a) + 100), (1100 * math.cos(a), 0, 650 * math.sin(a) + 150)], 22, material='lymph') for k, a in enumerate((0.3, 1.3, 2.4))]
    S.add('afferent_lymphatics', lib.join(aff, 'afferent_lymphatic_vessels', 'lymph'), 'vessels', '들림프관(여러 개)', 'afferent lymphatic vessel')
    S.add('efferent_lymphatic', lib.tube('efferent_lymphatic_vessel', [(0, 0, -470), (0, 0, -850)], 35, material='lymph'), 'vessels', '날림프관(문에서 나감)', 'efferent lymphatic vessel')
    valves = [lib.cylinder(f'lv{k}', 22, 6, loc=(0, 0, -600 - k * 100), seg=12) for k in range(3)]
    S.add('lymph_valves', lib.join(valves, 'lymphatic_valves', 'endothelium'), 'vessels', '림프관 판막(한 방향 흐름)', 'lymphatic vessel valve')
    S.anchor('lymph_in', '림프 유입', 'afferent_lymphatic_vessels', (1100 * math.cos(0.3), 0, 650 * math.sin(0.3) + 150), 'flow')
    S.anchor('lymph_out', '림프 유출', 'efferent_lymphatic_vessel', (0, 0, -850), 'flow')
    S.anchor('antigen', '항원 인식(배중심)', 'germinal_centers', (700, 0, 80), 'immune')


def lymph_capillary(S):
    """림프모세혈관(단위 µm): 막힌 끝, 겹친 내피 틈(입구판), 고정 미세섬유, 집합 림프관 판막."""
    rng = S.rng
    tube = lib.tube('lymph_capillary', lib.smooth_path([(-200, 0, 0), (-40, 0, 0), (60, 0, 15), (200, 0, 0)], 6), 18, cap=True, material='lymph')
    S.add('lymph_capillary', tube, 'lymph', '림프모세혈관(한쪽 끝이 막힘)', 'lymphatic capillary')
    flaps = [lib.sphere(f'fl{i}', 1.0, loc=(-160 + i * 25, 0, 17), seg=10, rings=6, scale=(10, 7, 1.2)) for i in range(10)]
    S.add('flap_valves', lib.join(flaps, 'endothelial_flap_valves', 'endothelium'), 'lymph', '겹친 내피 틈(조직액 입구)', 'lymphatic capillary')
    anc = [lib.tube(f'af{i}', [(-160 + i * 35, 0, 18), (-160 + i * 35 + rng.uniform(-20, 20), rng.uniform(-40, 40), 70)], 0.8) for i in range(9)]
    S.add('anchoring_filaments', lib.join(anc, 'anchoring_filaments', 'collagen'), 'lymph', '고정 미세섬유', 'anchoring filament')
    S.add('valve', lib.cylinder('collecting_vessel_valve', 17, 5, loc=(140, 0, 3), seg=16, axis='X', material='endothelium'), 'lymph', '판막(집합 림프관)', 'lymphatic vessel valve')
    S.anchor('fluid_in', '조직액 → 림프', 'lymph_capillary', (-120, 0, 30), 'absorption')


def spleen(S):
    rng = S.rng
    S.add('red_pulp', B.slab('red_pulp', 900, 600, 500, -250, 'red_pulp', res=8), 'pulp', '적색속질(적혈구 걸러냄, 굴)', 'red pulp of spleen')
    for k in range(4):
        c = (-300 + k * 200, rng.uniform(-150, 150), 0)
        S.add(f'white_pulp_{k}', lib.sphere(f'white_pulp_{k}', 90, loc=c, seg=18, rings=10, material='white_pulp'), 'pulp', '백색속질(림프 조직)' if k == 0 else f'백색속질 {k + 1}', 'white pulp of spleen')
        S.add(f'central_artery_{k}', lib.cylinder(f'central_artery_{k}', 10, 300, loc=c, seg=10, material='artery_wall'), 'vessels', '중심동맥' if k == 0 else f'중심동맥 {k + 1}', 'central arteriole')
    sinus = [lib.tube(f'vs{i}', lib.smooth_path([(rng.uniform(-420, 420), -280, rng.uniform(-200, 200)), (rng.uniform(-420, 420), 0, rng.uniform(-200, 200)), (rng.uniform(-420, 420), 280, rng.uniform(-200, 200))], 4), 12) for i in range(10)]
    S.add('venous_sinuses', lib.join(sinus, 'splenic_venous_sinuses', 'sinusoid'), 'vessels', '정맥굴(굴모세혈관)', 'splenic sinusoid')


def bone_tissue(S):
    """치밀골(골원)과 해면골(단위 µm): 골층판·중심관·관통관·골소강·골세관·골세포 + 해면골 잔기둥·골수·조골·파골세포."""
    rng = S.rng
    L = 600
    lam, canals, lac = [], [], []
    oc = []
    for k, (y, z) in enumerate([(0, 0), (230, 40), (-220, 60), (20, 240), (10, -230)]):
        for r in (35, 60, 85, 110):
            t = lib.cylinder(f'lam{k}_{r}', r, L, loc=(0, y, z), seg=32, axis='X', cap=False)
            lam.append(t)
        canals.append(lib.cylinder(f'hc{k}', 25, L * 1.01, loc=(0, y, z), seg=16, axis='X'))
        for i in range(24):
            a = rng.uniform(0, math.tau)
            r = rng.choice((48, 72, 98))
            p = (rng.uniform(-L / 2 + 20, L / 2 - 20), y + r * math.cos(a), z + r * math.sin(a))
            lac.append(lib.sphere(f'la{k}_{i}', 1.0, loc=p, seg=8, rings=5, scale=(10, 4, 6)))
            oc.append(lib.trs(p, Quaternion((1, 0, 0), a), 0.7))
    S.add('lamellae', lib.join(lam, 'concentric_lamellae', 'osteon_lamella'), 'compact', '골층판(동심원)', 'bone lamella')
    S.add('central_canals', lib.join(canals, 'central_haversian_canals', 'canal'), 'compact', '중심관(하버스관: 혈관·신경)', 'Haversian canal')
    S.add('perforating_canals', lib.join([lib.cylinder(f'vk{i}', 15, 300, loc=(-150 + i * 150, 115, 20), seg=10) for i in range(3)], 'perforating_canals', 'canal'),
          'compact', '관통관(폴크만관)', 'Volkmann canal')
    S.add('lacunae', lib.join(lac, 'lacunae', 'air'), 'compact', '골소강', 'bone lacuna')
    S.cell_array('cell.osteocyte', oc, 'cells', '골세포(골세관으로 연결된 돌기)', key='osteocyte', size=0.9)
    trab = []
    for i in range(24):
        a = Vector((rng.uniform(-280, 280), rng.uniform(-200, 200), rng.uniform(-620, -380)))
        b = a + Vector((rng.uniform(-150, 150), rng.uniform(-150, 150), rng.uniform(-150, 150)))
        trab.append(lib.tube(f'tr{i}', [tuple(a), tuple(b)], rng.uniform(18, 30), res=8))
    S.add('trabeculae', lib.join(trab, 'spongy_bone_trabeculae', 'bone_matrix'), 'spongy', '해면골 잔기둥', 'trabecula')
    S.add('marrow', lib.sphere('red_bone_marrow', 300, loc=(0, 0, -500), seg=24, rings=12, scale=(1, 0.8, 0.45), material='marrow'), 'spongy', '적색골수(조혈, 반투명)', 'red bone marrow')
    bpy.data.objects['red_bone_marrow'].data.materials[0] = lib.mat('lumen_blood')
    S.cell_array('cell.osteoblast', [lib.trs((rng.uniform(-200, 200), rng.uniform(-150, 150), -400)) for _ in range(6)], 'cells', '조골세포(골형성)', key='osteoblast', size=0.8)
    S.cell_array('cell.osteoclast', [lib.trs((rng.uniform(-200, 200), rng.uniform(-150, 150), -600)) for _ in range(2)], 'cells', '파골세포(골흡수)', key='osteoclast', size=0.6)
    S.anchor('remodeling', '골 재형성 지점(형성·흡수)', 'spongy_bone_trabeculae', (0, 0, -500), 'remodeling')


def articular_cartilage(S):
    rng = S.rng
    z = 0
    zones = (('subchondral_bone', '연골밑뼈', 300, 'bone_matrix', 'subchondral bone'), ('calcified', '석회화 연골층(조수선 아래)', 80, 'osteon_lamella', 'calcified cartilage'),
             ('deep', '깊은층(세포 세로 줄)', 300, 'cartilage_matrix', 'articular cartilage'), ('middle', '중간층(둥근 세포 흩어짐)', 250, 'cartilage_matrix', 'articular cartilage'),
             ('superficial', '표면층(납작한 세포)', 80, 'cartilage_matrix', 'articular cartilage'))
    tops = {}
    for key, ko, th, mat, go in zones:
        S.add(key, B.slab(key, 500, 300, th, z, mat, res=8), 'zones', ko, go)
        tops[key] = (z, z + th)
        z += th
    m = []
    for i in range(6):
        for k in range(4):
            m.append(lib.trs((-200 + i * 80, rng.uniform(-100, 100), tops['deep'][0] + 40 + k * 60), scale=0.6))
    for _ in range(18):
        m.append(lib.trs((rng.uniform(-220, 220), rng.uniform(-120, 120), rng.uniform(*tops['middle'])), scale=0.7))
    for _ in range(14):
        m.append(lib.trs((rng.uniform(-220, 220), rng.uniform(-120, 120), tops['superficial'][0] + 40), scale=(1.0, 1.0, 0.35)))
    S.cell_array('cell.chondrocyte', m, 'cells', '연골세포(층마다 모양·배열 다름)', key='chondrocyte')
    S.add('synovial_space', B.slab('joint_space_synovial_fluid', 500, 300, 60, z, 'air', res=4), 'zones', '관절안(윤활액)', 'synovial fluid')


# =====================================================================================
# 외피
# =====================================================================================
def skin(S):
    """피부 단면(정상, 두꺼운 피부 예 — 단위 µm, 교육용 축소): 표피 5층 – 진피 유두층·그물층 – 피하조직 + 털·피지샘·땀샘·혈관·감각수용체.
    손상 상태(욕창·화상)는 별도 장면으로 확장(이 모델을 바꾸지 않는다)."""
    rng = S.rng
    W, D = 1200, 500
    z = 0
    S.add('hypodermis', B.slab('hypodermis', W, D, 600, z, 'hypodermis', res=10), 'hypodermis', '피하조직(지방)', 'hypodermis')
    S.cell_array('cell.adipocyte', [lib.trs((rng.uniform(-550, 550), rng.uniform(-220, 220), rng.uniform(60, 540)), scale=1.1) for _ in range(40)], 'hypodermis', '지방세포', key='adipocyte')
    z = 600
    S.add('reticular_dermis', B.slab('reticular_dermis', W, D, 700, z, 'dermis', res=12), 'dermis', '진피 그물층(치밀 불규칙 결합조직)', 'reticular layer of dermis')
    z += 700
    S.add('papillary_dermis', B.slab('papillary_dermis', W, D, 120, z, 'dermis', wave=30, res=24), 'dermis', '진피 유두층(성긴 결합조직, 진피유두)', 'papillary layer of dermis')
    z += 120
    epi_layers = (('stratum_basale', '바닥층(분열·멜라닌세포)', 15, 'stratum_basale'), ('stratum_spinosum', '가시층', 60, 'epithelium'),
                  ('stratum_granulosum', '과립층', 15, 'granule_purple'), ('stratum_lucidum', '투명층(두꺼운 피부만)', 10, 'tail'),
                  ('stratum_corneum', '각질층', 120, 'keratin'))
    for key, ko, th, mat in epi_layers:
        S.add(key, B.slab(key, W, D, th, z, mat, wave=30 if key == 'stratum_basale' else 0, res=24 if key == 'stratum_basale' else 8), 'epidermis', '표피: ' + ko, key.replace('_', ' '))
        S.anchor(key, ko, key, (W / 2 - 40, 0, z + th / 2), 'layer')
        z += th
    S.cell_array('cell.keratinocyte', [lib.trs((-500 + i * 40, rng.uniform(-200, 200), 1428 + rng.uniform(0, 50)), scale=1.0) for i in range(26)], 'epidermis', '각질형성세포(가시층 일부)', key='keratinocyte')
    S.cell_array('cell.melanocyte', [lib.trs((-450 + i * 150, rng.uniform(-150, 150), 1428)) for i in range(7)], 'epidermis', '멜라닌세포(바닥층)', key='melanocyte')
    hf = lib.cylinder('hair_follicle', 45, 1100, loc=(-300, 0, 900), seg=20)
    hf.data.transform(Matrix.Translation((-300, 0, 900)) @ Matrix.Rotation(0.5, 4, 'Y') @ Matrix.Translation((300, 0, -900)))
    S.add('hair_follicle', lib.join([hf], 'hair_follicle', 'stratum_basale'), 'appendages', '모낭', 'hair follicle')
    hair = lib.tube('hair_shaft', [(-480, 0, 500), (-120, 0, 1300), (60, 0, 1800)], 14)
    S.add('hair', lib.join([hair], 'hair_shaft', 'hair'), 'appendages', '털', 'hair shaft')
    S.add('hair_bulb', lib.sphere('hair_bulb', 70, loc=(-520, 0, 450), seg=16, rings=8, material='stratum_basale'), 'appendages', '털망울(모유두)', 'hair bulb')
    S.add('sebaceous', lib.sphere('sebaceous_gland', 1.0, loc=(-200, 70, 1050), seg=16, rings=10, scale=(110, 70, 90), material='sebaceous'), 'appendages', '피지샘', 'sebaceous gland')
    S.add('arrector_pili', lib.tube('arrector_pili', [(-360, 0, 700), (-80, 0, 1300)], 12, material='smooth_muscle'), 'appendages', '털세움근', 'arrector pili muscle')
    coil = [(300 + 50 * math.cos(t * 0.8), 50 * math.sin(t * 0.8), 500 + t * 6) for t in range(30)]
    duct = [(300, 0, 680), (330, 0, 1100), (300, 0, 1420), (320, 0, 1660)]
    S.add('sweat_gland', lib.join([lib.tube('sweat_coil', coil, 14), lib.tube('sweat_duct', lib.smooth_path(duct, 5), 8)], 'eccrine_sweat_gland', 'sweat'), 'appendages', '땀샘(에크린, 분비부·도관)', 'eccrine sweat gland')
    caps = [lib.tube(f'dv{i}', lib.smooth_path([(-W / 2, -100 + i * 100, 1350 - i * 30), (0, -80 + i * 90, 1380), (W / 2, -60 + i * 80, 1340)], 6), 9) for i in range(3)]
    caps += [lib.tube('deep_plexus', [(-W / 2, 0, 640), (W / 2, 20, 640)], 20)]
    S.add('dermal_vessels', lib.join(caps, 'dermal_blood_vessels', 'capillary'), 'vessels', '진피 혈관(유두층 얕은 그물·깊은 그물)', 'blood vessel')
    S.add('meissner', lib.sphere('meissner_corpuscle', 1.0, loc=(120, 50, 1395), seg=12, rings=8, scale=(25, 25, 45), material='receptor_capsule'), 'receptors', '마이스너소체(가벼운 촉각, 진피유두)', 'Meissner corpuscle')
    pac = lib.sphere('pacinian_corpuscle', 1.0, loc=(450, -100, 300), seg=24, rings=12, scale=(150, 90, 90))
    lam = [lib.sphere(f'pl{i}', 1.0, loc=(450, -100, 300), seg=16, rings=8, scale=(150 - i * 25, 90 - i * 15, 90 - i * 15)) for i in range(1, 5)]
    S.add('pacinian', lib.join([pac] + lam, 'pacinian_corpuscle', 'receptor_capsule'), 'receptors', '파치니소체(진동·압력, 피하)', 'Pacinian corpuscle')
    S.add('free_nerve_endings', lib.join([lib.tube(f'fne{i}', [(-100 + i * 60, 0, 1300), (-100 + i * 60 + 10, 0, 1440)], 1.5) for i in range(5)], 'free_nerve_endings', 'axon'),
          'receptors', '자유신경종말(통증·온도)', 'free nerve ending')
    S.anchor('pressure_ulcer_site', '욕창·화상 손상 상태 연결 지점(별도 상태 모델)', 'stratum_corneum', (0, 0, z), 'state')


# =====================================================================================
# 생식
# =====================================================================================






def placental_villus(S):
    """태반 융모(단위 µm): 태아 쪽 융모(영양막·태아 모세혈관) + 융모사이공간(모체 혈액). 임신 상태 전용 모델."""
    rng = S.rng
    S.add('intervillous_space', lib.sphere('intervillous_maternal_blood', 450, seg=24, rings=12, scale=(1.2, 0.8, 0.9), material='maternal_blood'), 'maternal', '융모사이공간(모체 혈액)', 'intervillous space')
    vil, caps = [], []
    for k in range(6):
        a = k * math.pi / 3
        base = Vector((0, 0, 400))
        tip = Vector((300 * math.cos(a), 220 * math.sin(a), -150))
        vil.append(lib.tube(f'vl{k}', lib.smooth_path([tuple(base), tuple(base.lerp(tip, 0.5) + Vector((0, 0, 60))), tuple(tip)], 6), 45, res=10))
        for s in (-1, 1):
            caps.append(lib.tube(f'fc{k}_{s}', lib.smooth_path([tuple(base + Vector((s * 18, 0, 0))), tuple(base.lerp(tip, 0.5) + Vector((s * 18, 0, 60))), tuple(tip + Vector((s * 12, 0, 20)))], 6), 8, res=6))
    S.add('villi_trophoblast', lib.join(vil, 'chorionic_villi_trophoblast', 'trophoblast'), 'fetal', '융모(합포영양막 덮개)', 'chorionic villus')
    S.add('fetal_capillaries', lib.join(caps, 'fetal_capillaries', 'fetal_capillary'), 'fetal', '태아 모세혈관', 'fetal capillary')
    S.add('chorionic_plate', lib.cylinder('chorionic_plate', 520, 60, loc=(0, 0, 430), seg=32, material='trophoblast'), 'fetal', '융모막판(태아 쪽)', 'chorionic plate')
    S.anchor('exchange', '모체 혈액 ↔ 태아 혈액 물질 교환 지점(혈액이 섞이지 않음)', 'chorionic_villi_trophoblast', (150, 110, 120), 'exchange')


# =====================================================================================
# Tissue Assembly System — JSON 조립 사양(item['assembly'])만으로 장면을 만든다
# 규칙: hex_grid · on_cylinder · on_sphere · scatter_box · along_path · explicit. 세포는 세포 라이브러리 템플릿을 재사용(GPU 인스턴싱).
# =====================================================================================
def assembly(S):
    A = S.item['assembly']
    rng = S.rng
    for L in A.get('layers', []):
        if L['shape'] == 'slab':
            o = B.slab(L['id'], L['w'], L['d'], L['h'], L.get('z', 0), L['material'], wave=L.get('wave', 0), seed=S.item.get('seed', 1), res=L.get('res', 12))
        elif L['shape'] == 'cylinder':
            o = lib.cylinder(L['id'], L['r'], L['L'], loc=tuple(L.get('loc', (0, 0, 0))), seg=L.get('seg', 32), axis=L.get('axis', 'X'), cap=L.get('cap', True), material=L['material'])
        elif L['shape'] == 'sphere':
            o = lib.sphere(L['id'], L['r'], loc=tuple(L.get('loc', (0, 0, 0))), seg=L.get('seg', 24), rings=L.get('rings', 12), material=L['material'], scale=tuple(L.get('scale', (1, 1, 1))))
        else:
            raise ValueError('알 수 없는 층 모양: ' + L['shape'])
        S.add(L['id'], o, L.get('layer', 'structure'), L['ko'], L.get('go'))
    for T in A.get('tubes', []):
        o = lib.tube(T['id'], lib.smooth_path([tuple(p) for p in T['points']], T.get('smooth', 5)), T['r'], material=T['material'])
        S.add(T['id'], o, T.get('layer', 'vessels'), T['ko'], T.get('go'))
    for F in A.get('fibers', []):
        o = B.fibers(F['id'], rng, F['n'], tuple(F['half']), F['r'], F['material'], F.get('wavy', 0.5))
        if F.get('offset'):
            o.data.transform(Matrix.Translation(tuple(F['offset'])))
        S.add(F['id'], o, F.get('layer', 'fibers'), F['ko'], F.get('go'))
    for C in A.get('cells', []):
        r = C['rule']
        if r == 'hex_grid':
            ms = B.hex_grid(C['nx'], C['ny'], C['spacing'], z=C.get('z', 0), jitter=C.get('jitter', 0), rng=rng, rot_jitter=C.get('rot_jitter', 0))
        elif r == 'on_cylinder':
            ms = B.on_cylinder(C['R'], C['L'], C['n_around'], C['n_along'], inward=C.get('inward', True), axis=C.get('axis', 'X'), scale=C.get('scale', 1.0), phase=C.get('phase', 0))
        elif r == 'on_sphere':
            ms = B.on_sphere(C['R'], C['n'], inward=C.get('inward', True), center=tuple(C.get('center', (0, 0, 0))), scale=C.get('scale', 1.0))
        elif r == 'scatter_box':
            ms = B.scatter_box(rng, C['n'], tuple(C['half']), C.get('scale', 1.0))
        elif r == 'along_path':
            ms = B.along_path([tuple(p) for p in C['points']], C['n'], rng=rng, scale=C.get('scale', 1.0), jitter=C.get('jitter', 0))
        elif r == 'explicit':
            ms = [lib.trs(tuple(e[0]), Euler(tuple(e[1])).to_quaternion() if len(e) > 1 else None, e[2] if len(e) > 2 else 1.0) for e in C['items']]
        else:
            raise ValueError('알 수 없는 배치 규칙: ' + r)
        if C.get('offset'):
            ms = [Matrix.Translation(tuple(C['offset'])) @ m for m in ms]
        if C.get('scale_xyz'):
            ms = [m @ Matrix.Diagonal((*C['scale_xyz'], 1.0)) for m in ms]
        if C.get('every'):
            ms = [m for i, m in enumerate(ms) if i % C['every'] == C.get('phase_i', 0)]
        if C.get('skip_every'):
            ms = [m for i, m in enumerate(ms) if i % C['skip_every'] != C.get('phase_i', 0)]
        S.cell_array(C['cell'], ms, C.get('layer', 'cells'), C['ko'], key=C.get('key'), lite=C.get('lite', True), size=C.get('size', 1.0), keep=tuple(C.get('keep', ())))
    for a in A.get('anchors', []):
        S.anchor(a['id'], a['ko'], a['node'], tuple(a['pos']), a['kind'])
