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
def nephron(S):
    """피질네프론·수질옆네프론 비교(단위 µm, 길이는 교육용 축소): 신소체 → 근위세뇨관 → 헨레고리 → 원위세뇨관 → 집합관 + 혈관."""
    rng = S.rng
    for k, (x0, loop_depth, label) in enumerate(((-600, 1400, '피질네프론'), (600, 3200, '수질옆네프론'))):
        top = 3600 if k == 0 else 2600
        S.add(f'corpuscle_{k}', lib.sphere(f'renal_corpuscle_{k}', 110, loc=(x0, 0, top), seg=24, rings=12, material='bowman'), f'nephron{k}', f'{label}: 신소체', 'renal corpuscle')
        pct = lib.smooth_path([(x0 + 100, 0, top), (x0 + 350, 150, top + 150), (x0 + 200, 300, top - 150), (x0 + 450, 150, top - 300), (x0 + 300, 0, top - 500)], 6)
        S.add(f'pct_{k}', lib.tube(f'proximal_tubule_{k}', pct, 30, material='tubule'), f'nephron{k}', f'{label}: 근위세뇨관', 'proximal convoluted tubule')
        bottom = top - 500 - loop_depth
        des = [(x0 + 300, 0, top - 500), (x0 + 300, 0, bottom + 80)]
        turn = lib.smooth_path([(x0 + 300, 0, bottom + 80), (x0 + 340, 0, bottom), (x0 + 380, 0, bottom + 80)], 5)
        asc = [(x0 + 380, 0, bottom + 80), (x0 + 380, 0, top - 300)]
        S.add(f'loop_{k}', lib.join([lib.tube(f'ldes{k}', des, 12), lib.tube(f'lturn{k}', turn, 12), lib.tube(f'lasc{k}', asc, 18)], f'loop_of_henle_{k}', 'urinary'),
              f'nephron{k}', f'{label}: 헨레고리(내림·오름)', 'loop of Henle')
        dct = lib.smooth_path([(x0 + 380, 0, top - 300), (x0 + 200, -100, top - 100), (x0 + 120, -60, top - 40), (x0 + 500, -150, top - 200), (x0 + 900, -100, top - 300)], 6)
        S.add(f'dct_{k}', lib.tube(f'distal_tubule_{k}', dct, 22, material='tubule'), f'nephron{k}', f'{label}: 원위세뇨관(치밀반 지점이 신소체에 닿음)', 'distal convoluted tubule')
        S.anchor(f'macula_densa_{k}', f'{label}: 치밀반', f'distal_tubule_{k}', (x0 + 120, -60, top - 40), 'sensor')
        S.anchor(f'filtration_{k}', f'{label}: 여과 지점', f'renal_corpuscle_{k}', (x0, 0, top), 'filtration')
        S.anchor(f'reabsorption_{k}', f'{label}: 근위세뇨관 재흡수 지점', f'proximal_tubule_{k}', pct[len(pct) // 2], 'reabsorption')
        S.anchor(f'loop_tip_{k}', f'{label}: 헨레고리 끝', f'loop_of_henle_{k}', (x0 + 340, 0, bottom), 'gradient')
        if k == 0:
            ptc = [_tube_net(f'ptc{i}', rng, (x0 + 300, 100, top - 200 - i * 150), 260, 3, 6, 'capillary') for i in range(3)]
            S.add('peritubular_capillaries', lib.join(ptc, 'peritubular_capillaries', 'capillary'), 'vessels', '세뇨관주위 모세혈관', 'peritubular capillary')
        else:
            vr = [lib.tube('vr_d', [(x0 + 250, 120, top), (x0 + 250, 120, bottom + 40)], 10), lib.tube('vr_a', [(x0 + 430, 120, bottom + 40), (x0 + 430, 120, top)], 12),
                  lib.tube('vr_t', lib.smooth_path([(x0 + 250, 120, bottom + 40), (x0 + 340, 120, bottom - 40), (x0 + 430, 120, bottom + 40)], 4), 10)]
            S.add('vasa_recta', lib.join(vr, 'vasa_recta', 'capillary'), 'vessels', '곧은혈관(수질옆네프론을 따라 내려감)', 'vasa recta')
        S.add(f'afferent_{k}', lib.tube(f'afferent_arteriole_{k}', [(x0 - 400, 0, top + 100), (x0 - 90, 0, top + 20)], 16, material='artery_wall'), 'vessels', f'{label}: 들세동맥', 'afferent arteriole')
        S.add(f'efferent_{k}', lib.tube(f'efferent_arteriole_{k}', [(x0 - 90, 30, top - 20), (x0 - 350, 120, top - 150)], 12, material='artery_wall'), 'vessels', f'{label}: 날세동맥', 'efferent arteriole')
    cd = lib.tube('collecting_duct', [(1500, -100, 3700), (1500, -100, -900)], 40, material='urinary')
    S.add('collecting_duct', cd, 'collecting', '집합관(여러 네프론이 모임)', 'collecting duct')
    S.anchor('cd_adh', '집합관 물 재흡수 지점(ADH·아쿠아포린)', 'collecting_duct', (1500, -100, 600), 'reabsorption')
    cortex = B.slab('cortex_medulla_boundary', 4200, 1200, 10, 2050, 'capsule', res=4)
    S.add('corticomedullary_boundary', cortex, 'reference', '겉질·속질 경계(표시면)', 'corticomedullary boundary')


def renal_corpuscle(S):
    """신소체 확대(단위 µm): 사구체 모세혈관 뭉치, 보우만주머니(벽쪽층 잘라냄), 족세포, 들·날세동맥, 치밀반·사구체옆세포."""
    rng = S.rng
    loops = []
    for k in range(14):
        a = rng.uniform(0, math.tau)
        b = rng.uniform(-0.8, 0.8)
        d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
        side = d.cross(Vector((0, 0, 1))).normalized()
        pts = [(0, 0, 0), tuple(d * 40 + side * 15), tuple(d * 65), tuple(d * 40 - side * 15), (0, 5, 0)]
        loops.append(lib.tube(f'gl{k}', lib.smooth_path(pts, 5), 5, res=8))
    S.add('glomerulus', lib.join(loops, 'glomerular_capillaries', 'glomerulus'), 'glomerulus', '사구체(모세혈관 뭉치)', 'glomerulus')
    caps = lib.sphere('bowman_capsule', 95, seg=36, rings=18)
    bm = bmesh.new()
    bm.from_mesh(caps.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -20], context='FACES')
    bm.to_mesh(caps.data)
    bm.free()
    S.add('bowman_capsule', lib.join([caps], 'bowman_capsule_parietal', 'bowman'), 'capsule', '보우만주머니(벽쪽층, 앞쪽 잘라냄)', 'Bowman capsule')
    S.add('bowman_space', lib.sphere('bowman_space', 88, seg=24, rings=12, material='filtrate'), 'capsule', '보우만주머니 공간(여과액)', 'Bowman space')
    S.add('afferent', lib.tube('afferent_arteriole', [(0, 0, 0), (-90, 0, 120), (-160, 0, 220)], 12, material='artery_wall'), 'vessels', '들세동맥(굵음)', 'afferent arteriole')
    S.add('efferent', lib.tube('efferent_arteriole', [(0, 5, 0), (60, 30, 130), (110, 60, 230)], 8, material='artery_wall'), 'vessels', '날세동맥(가늚)', 'efferent arteriole')
    S.add('pct_start', lib.tube('proximal_tubule_start', lib.smooth_path([(0, 0, -95), (20, 0, -160), (80, 20, -220)], 5), 28, material='tubule'), 'tubules', '근위세뇨관 시작', 'proximal convoluted tubule')
    dct = lib.tube('distal_tubule_macula', lib.smooth_path([(-200, -80, 160), (-60, 0, 160), (60, 60, 190)], 5), 22, material='tubule')
    S.add('distal_tubule', dct, 'tubules', '원위세뇨관(치밀반 부분이 사구체 문에 닿음)', 'distal convoluted tubule')
    md = lib.sphere('macula_densa', 1.0, loc=(-40, 0, 158), seg=16, rings=8, material='nucleus', scale=(26, 18, 8))
    S.add('macula_densa', md, 'jga', '치밀반(나트륨 농도 감지)', 'macula densa')
    jg = [lib.sphere(f'jg{i}', 6, loc=(-80 + i * 6, 0, 100 + i * 12), seg=10, rings=6) for i in range(6)]
    S.add('jg_cells', lib.join(jg, 'juxtaglomerular_cells', 'granule_purple'), 'jga', '사구체옆세포(레닌 분비)', 'juxtaglomerular cell')
    pods = [lib.trs(Vector(m.translation) * 0.82, m.to_quaternion(), 0.6) for m in B.on_sphere(55, 22, inward=False)]
    S.cell_array('cell.podocyte', pods, 'podocytes', '족세포(사구체 모세혈관을 감쌈)', key='podocyte')
    S.anchor('filtration', '여과(혈액 → 보우만주머니 공간)', 'glomerular_capillaries', (40, 0, 0), 'filtration')
    S.anchor('jga', '사구체옆장치(레닌·RAAS 시작점)', 'juxtaglomerular_cells', (-70, 0, 120), 'signal')
    S.anchor('urine_out', '여과액이 근위세뇨관으로', 'proximal_tubule_start', (80, 20, -220), 'flow')


def filtration_barrier(S):
    """사구체 여과장벽(단위 nm): 창이 뚫린 내피 – 사구체 바닥막 – 족세포 발돌기·여과틈막. 교과서 일반 수치 단순화."""
    w, d = 1200, 600
    endo = B.slab('fenestrated_endothelium', w, d, 50, 0, 'endothelium', res=8)
    bm = bmesh.new()
    bm.from_mesh(endo.data)
    bm.to_mesh(endo.data)
    bm.free()
    S.add('endothelium', endo, 'barrier', '창이 뚫린 내피세포(창 약 70~100 nm — 위치 표시)', 'fenestrated endothelial cell')
    fen = [lib.cylinder(f'fe{i}', 40, 60, loc=(-450 + (i % 7) * 150, -200 + (i // 7) * 200, 25), seg=12) for i in range(21)]
    S.add('fenestrae', lib.join(fen, 'fenestrae_markers', 'lumen_blood'), 'barrier', '내피 창(표시)', 'endothelial fenestra')
    S.add('gbm', B.slab('glomerular_basement_membrane', w, d, 300, 50, 'basement', res=8), 'barrier', '사구체 바닥막(약 300 nm)', 'glomerular basement membrane')
    tpl = lib.cylinder('foot_process', 70, d, seg=12, axis='Y', material='podocyte')
    lib.bake(tpl)
    tpl.parent = S.root
    n = 0
    for i in range(int(w / 180)):
        S.inst.add([tpl.name], lib.trs((-w / 2 + 90 + i * 180, 0, 420)))
        n += 1
    S.parts.append({'part': 'foot_processes', 'nodes': [tpl.name], 'layer': 'barrier', 'ko': '족세포 발돌기', 'go': 'podocyte foot', 'instances': n})
    sd = lib.cylinder('slit_diaphragm', 8, d, seg=6, axis='Y', material='receptor')
    lib.bake(sd)
    sd.parent = S.root
    for i in range(int(w / 180) - 1):
        S.inst.add([sd.name], lib.trs((-w / 2 + 180 + i * 180, 0, 370)))
    S.parts.append({'part': 'slit_diaphragms', 'nodes': [sd.name], 'layer': 'barrier', 'ko': '여과틈막', 'go': 'slit diaphragm', 'instances': int(w / 180) - 1})
    S.add('capillary_lumen', B.slab('capillary_lumen', w, d, 400, -400, 'lumen_blood', res=4), 'spaces', '모세혈관 내강(혈액)', 'capillary lumen')
    S.add('urinary_space', B.slab('urinary_space', w, d, 300, 500, 'filtrate', res=4), 'spaces', '보우만주머니 공간(여과액)', 'Bowman space')
    S.anchor('blood', '혈액 쪽', 'capillary_lumen', (0, 0, -200), 'compartment')
    S.anchor('filtrate', '여과액 쪽', 'urinary_space', (0, 0, 650), 'compartment')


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
def villus(S):
    """작은창자 장융모 1~3개 + 장샘(움, 단위 µm): 장상피(흡수세포·술잔세포), 모세혈관 그물, 중심 유미관."""
    rng = S.rng
    for v, x0 in enumerate((-140, 0, 140)):
        H = 500
        core = lib.cylinder(f'villus_core_{v}', 45, H, loc=(x0, 0, H / 2), seg=24, r2=38)
        S.add(f'lamina_{v}', lib.join([core], f'villus_lamina_propria_{v}', 'ecm'), 'core', f'융모 {v + 1}: 고유판(결합조직)', 'lamina propria')
        lac = lib.cylinder(f'lacteal_{v}', 9, H * 0.85, loc=(x0, 0, H * 0.45), seg=12)
        S.add(f'lacteal_{v}', lib.join([lac], f'lacteal_{v}', 'lacteal'), 'core', f'융모 {v + 1}: 중심 유미관(지방 흡수 → 림프)', 'lacteal')
        caps = []
        for k in range(6):
            a = k * math.pi / 3
            pts = [(x0 + 36 * math.cos(a + t * 0.3), 36 * math.sin(a + t * 0.3), t * 50) for t in range(10)]
            caps.append(lib.tube(f'vc{v}_{k}', pts, 3.5, res=6))
        S.add(f'capillaries_{v}', lib.join(caps, f'villus_capillaries_{v}', 'capillary'), 'vessels', f'융모 {v + 1}: 모세혈관 그물(당·아미노산 흡수 → 문맥)', 'capillary')
        epi = B.on_cylinder(48, H * 0.9, 18, 16, inward=False, axis='Z', scale=0.55)
        epi = [Matrix.Translation((x0, 0, H * 0.48)) @ m for m in epi]
        S.cell_array('cell.enterocyte', [m for i, m in enumerate(epi) if i % 7], 'epithelium', '흡수세포(솔가장자리)' if v == 0 else '', key=f'entero{v}')
        S.cell_array('cell.goblet', [m for i, m in enumerate(epi) if i % 7 == 0], 'epithelium', '술잔세포' if v == 0 else '', key=f'goblet{v}', size=0.55)
        S.anchor(f'absorb_{v}', f'융모 {v + 1} 흡수 지점(장 내강 쪽)', f'villus_lamina_propria_{v}', (x0 + 60, 0, H * 0.6), 'absorption')
    for c, x0 in enumerate((-70, 70)):
        crypt = lib.cylinder(f'crypt_{c}', 30, 250, loc=(x0, 0, -125), seg=20)
        S.add(f'crypt_{c}', lib.join([crypt], f'intestinal_gland_crypt_{c}', 'gland'), 'core', '장샘(움)', 'intestinal crypt')
    S.add('submucosa', B.slab('muscularis_mucosae_submucosa', 480, 200, 60, -310, 'submucosa', res=6), 'core', '점막근층·점막하층(일부)', 'submucosa')
    S.add('lumen', B.slab('intestinal_lumen', 480, 200, 120, 520, 'air', res=4), 'core', '장 내강', 'intestinal lumen')


def gi_wall(S):
    """소화관 벽 4층(작은창자 예, 단위 µm 교육용 축소): 점막 – 점막하층 – 근육층(돌림·세로) – 장막."""
    W, D = 1600, 500
    z = 0
    for key, ko, th, mat, go in (('serosa', '장막', 60, 'serosa', 'serosa'), ('longitudinal_muscle', '근육층: 세로근', 220, 'muscularis', 'longitudinal muscle layer'),
                                 ('circular_muscle', '근육층: 돌림근', 300, 'smooth_muscle', 'circular muscle layer'), ('submucosa', '점막하층(혈관·신경얼기)', 300, 'submucosa', 'submucosa'),
                                 ('muscularis_mucosae', '점막근층', 40, 'smooth_muscle', 'muscularis mucosae'), ('mucosa', '점막(상피·고유판)', 150, 'mucosa', 'mucosa')):
        S.add(key, B.slab(key, W, D, th, z, mat, res=12), 'layers', ko, go)
        z += th
    vil = [lib.cylinder(f'v{i}', 45, 450, loc=(-W / 2 + 80 + i * 120, 0, z + 225), seg=16, r2=35) for i in range(13)]
    S.add('villi', lib.join(vil, 'villi', 'villus'), 'layers', '융모', 'intestinal villus')
    vs = [lib.cylinder(f'sv{i}', 25, D, loc=(-600 + i * 400, 0, 750), seg=12, axis='Y') for i in range(4)]
    S.add('submucosal_vessels', lib.join(vs, 'submucosal_vessels', 'capillary'), 'vessels', '점막하 혈관', 'blood vessel')
    pl = [lib.sphere(f'mp{i}', 30, loc=(-650 + i * 260, 0, 280), seg=10, rings=6, scale=(1.5, 1, 0.6)) for i in range(6)]
    S.add('myenteric_plexus', lib.join(pl, 'myenteric_plexus_ganglia', 'axon'), 'nerves', '근육층사이 신경얼기(신경절)', 'myenteric nerve plexus')


def gastric_gland(S):
    """위샘(단위 µm): 위오목 → 목 → 몸통·바닥. 표면점액세포·목점액세포·벽세포·주세포."""
    rng = S.rng
    lumen = lib.tube('gland_lumen', [(0, 0, 400), (0, 0, -300)], 10, material='air')
    S.add('gland_lumen', lumen, 'structure', '위샘 내강', 'gastric gland lumen')
    S.add('gastric_pit', lib.cylinder('gastric_pit', 45, 120, loc=(0, 0, 360), seg=20, material='mucus'), 'structure', '위오목(표면점액세포)', 'gastric pit')
    upper = B.on_cylinder(22, 260, 10, 9, inward=True, axis='Z', scale=0.5)
    upper = [Matrix.Translation((0, 0, 140)) @ m for m in upper]
    lower = B.on_cylinder(22, 280, 10, 10, inward=True, axis='Z', scale=0.5)
    lower = [Matrix.Translation((0, 0, -160)) @ m for m in lower]
    S.cell_array('cell.parietal', [m for i, m in enumerate(upper) if i % 2 == 0] + [m for i, m in enumerate(lower) if i % 4 == 0], 'cells', '벽세포(위산·내인자)', key='parietal', size=0.6, keep=('mito',))
    S.cell_array('cell.chief', [m for i, m in enumerate(lower) if i % 4] , 'cells', '주세포(펩시노젠)', key='chief', keep=('granules',))
    S.cell_array('cell.goblet', [m for i, m in enumerate(upper) if i % 2], 'cells', '목점액세포(점액)', key='mucous_neck', size=0.5)
    S.anchor('acid', '위산 분비(벽세포)', 'gland_lumen', (0, 0, 140), 'secretion')
    S.anchor('pepsinogen', '펩시노젠 분비(주세포)', 'gland_lumen', (0, 0, -160), 'secretion')


def hepatic_lobule(S):
    """간소엽(단위 µm): 육각형 소엽, 중심정맥, 모서리 문맥역(문맥·간동맥·담관), 간세포판, 굴모세혈관, 쿠퍼세포, 담세관."""
    rng = S.rng
    R, H = 500, 300
    S.add('central_vein', lib.cylinder('central_vein', 35, H, seg=20, material='central_vein'), 'vessels', '중심정맥', 'central vein of liver')
    triads = []
    for k in range(6):
        a = k * math.pi / 3
        c = Vector((R * math.cos(a), R * math.sin(a), 0))
        pv = lib.cylinder(f'pv{k}', 26, H, loc=tuple(c), seg=14)
        ha = lib.cylinder(f'ha{k}', 10, H, loc=tuple(c + Vector((30, 20, 0))), seg=10)
        bd = lib.cylinder(f'bd{k}', 9, H, loc=tuple(c + Vector((-25, 28, 0))), seg=10)
        triads.append((pv, ha, bd))
        S.anchor(f'portal_triad_{k}', f'문맥역 {k + 1}', 'portal_vein_branches', tuple(c), 'inflow')
    S.add('portal_vein', lib.join([t[0] for t in triads], 'portal_vein_branches', 'portal_vein'), 'vessels', '간문맥 가지(문맥역)', 'portal vein')
    S.add('hepatic_artery', lib.join([t[1] for t in triads], 'hepatic_artery_branches', 'hepatic_artery'), 'vessels', '간동맥 가지(문맥역)', 'hepatic artery')
    S.add('bile_ductules', lib.join([t[2] for t in triads], 'bile_ducts_interlobular', 'bile'), 'bile', '소엽사이 담관(문맥역)', 'bile duct')
    sin, plates, canal = [], [], []
    for k in range(24):
        a = k * math.pi / 12
        d = Vector((math.cos(a), math.sin(a), 0))
        sin.append(lib.tube(f'sn{k}', [tuple(d * 45), tuple(d * (R - 30))], 7, res=6))
        canal.append(lib.tube(f'bc{k}', [tuple(d * (R - 40) + Vector((0, 0, 8))), tuple(d * 50 + Vector((0, 0, 8)))], 1.2, res=4))
    S.add('sinusoids', lib.join(sin, 'hepatic_sinusoids', 'sinusoid'), 'vessels', '간굴모세혈관(문맥역 → 중심정맥)', 'hepatic sinusoid')
    S.add('bile_canaliculi', lib.join(canal, 'bile_canaliculi', 'bile'), 'bile', '담세관(중심 → 문맥역, 혈류와 반대)', 'bile canaliculus')
    mats = []
    for k in range(24):
        a = (k + 0.5) * math.pi / 12
        for j in range(1, 9):
            r = 45 + j * 52
            for zz in (-60, 0, 60):
                mats.append(lib.trs((r * math.cos(a), r * math.sin(a), zz), Quaternion((0, 0, 1), a), 0.75))
    S.cell_array('cell.hepatocyte', mats, 'cells', '간세포판(간세포)', key='hepatocyte', keep=())
    S.cell_array('cell.kupffer', [lib.trs((r * math.cos(k * math.pi / 12), r * math.sin(k * math.pi / 12), 20), Quaternion((0, 0, 1), k * math.pi / 12)) for k in range(0, 24, 3) for r in (180, 330)],
                 'cells', '쿠퍼세포(굴 안 대식세포)', key='kupffer')
    S.anchor('outflow', '중심정맥으로 나감', 'central_vein', (0, 0, 0), 'outflow')


def pancreas_islet(S):
    rng = S.rng
    S.add('islet_capsule', lib.sphere('islet_boundary', 110, seg=24, rings=12, material='islet'), 'islet', '췌장섬 경계(반투명)', 'islet of Langerhans')
    bpy.data.objects['islet_boundary'].data.materials[0] = lib.mat('ecm')
    pts = lib.sample_in_ellipsoid(rng, 120, (95, 95, 95))
    beta = [lib.trs(p, lib.rand_quat(rng), 0.9) for p in pts if p.length < 60]
    alpha = [lib.trs(p, lib.rand_quat(rng), 0.9) for p in pts if 60 <= p.length < 85]
    delta = [lib.trs(p, lib.rand_quat(rng), 0.9) for p in pts if p.length >= 85]
    S.cell_array('cell.pancreatic_beta', beta, 'cells', '베타세포(인슐린, 사람 섬에서는 고르게 섞여 있음 — 여기서는 구분 쉽게 가운데에)', key='beta', keep=('granules',))
    S.cell_array('cell.pancreatic_alpha', alpha, 'cells', '알파세포(글루카곤)', key='alpha', keep=('granules',))
    S.cell_array('cell.pancreatic_delta', delta, 'cells', '델타세포(소마토스타틴)', key='delta', keep=('granules',))
    S.add('islet_capillaries', _tube_net('islet_capillaries', rng, (0, 0, 0), 70, 8, 4, 'capillary'), 'vessels', '섬 모세혈관(호르몬 → 혈액)', 'capillary')
    acini = [lib.trs(Vector(c) + m.translation, m.to_quaternion()) for c in ((220, 0, 0), (-200, 80, 0), (0, -220, 40)) for m in B.on_sphere(30, 16, inward=True)]
    S.cell_array('cell.chief', acini, 'exocrine', '샘꽈리세포(외분비 — 소화효소)', key='acinar', keep=('granules',))
    S.anchor('insulin_release', '인슐린 분비 → 모세혈관', 'islet_capillaries', (0, 0, 0), 'secretion')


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
def seminiferous_tubule(S):
    rng = S.rng
    L = 300
    S.add('basement', lib.cylinder('tubule_wall_basement', 110, L, seg=40, axis='X', cap=False, material='basement'), 'tubule', '정세관 벽(바닥막·근양세포)', 'seminiferous tubule')
    S.cell_array('cell.sertoli', [m for m in B.on_cylinder(100, L, 12, 4, inward=True, scale=0.7)], 'cells', '세르톨리세포(바닥 → 내강)', key='sertoli', keep=())
    sg = [m for m in B.on_cylinder(95, L, 30, 6, inward=True, scale=0.5, phase=0.5)]
    S.cell_array('cell.t_lymphocyte', sg, 'cells', '정원세포·정모세포(둥근 세포로 단순화 — 발달 단계별 모양 차이는 표시하지 않음)', key='spermatogonia')
    spz = []
    for i in range(30):
        a = rng.uniform(0, math.tau)
        p = Vector((rng.uniform(-L / 2, L / 2), 40 * math.cos(a), 40 * math.sin(a)))
        spz.append(lib.trs(p, Vector((1, 0, 0)).rotation_difference(-Vector((0, math.cos(a), math.sin(a)))), 0.9))
    S.cell_array('cell.spermatozoon', spz, 'cells', '정자(내강 쪽)', key='sperm')
    S.cell_array('cell.leydig', [lib.trs((rng.uniform(-120, 120), 130 * math.cos(a), 130 * math.sin(a)), scale=1.0) for a in (0.3, 1.2, 2.6, 3.9, 5.1)], 'interstitium', '레이디히세포(간질, 테스토스테론)', key='leydig')
    S.anchor('lumen', '정세관 내강', 'tubule_wall_basement', (0, 0, 0), 'lumen')


def ovarian_follicles(S):
    """난포 발달 단계(단위 µm, 크기 교육용 축소 배치): 원시 → 일차 → 이차 → 성숙(그라프) 난포."""
    rng = S.rng
    stages = (('primordial', '원시난포', 25, 0, 1), ('primary', '일차난포', 50, 1, 1), ('secondary', '이차난포(난포강 생김)', 120, 3, 2), ('graafian', '성숙난포(그라프)', 260, 6, 3))
    x = -500
    for key, ko, R, layers, theca in stages:
        x += R + 60
        S.cell_array('cell.oocyte', [lib.trs((x - (R * 0.4 if key == 'graafian' else 0), 0, 0), scale=min(0.6, 0.15 + R / 600))], key, f'{ko}: 난모세포', key=f'oocyte_{key}', keep=())
        gm = []
        for l in range(layers):
            rr = 30 + l * 18 if key != 'graafian' else 90 + l * 25
            gm += [lib.trs(Vector((x, 0, 0)) + m.translation, m.to_quaternion(), 0.35) for m in B.on_sphere(rr if key != 'graafian' else R * 0.85, 40 + l * 10, inward=True)]
        if gm:
            S.cell_array('cell.cuboidal_epithelial', gm, key, f'{ko}: 과립막세포', key=f'granulosa_{key}')
        if key in ('secondary', 'graafian'):
            S.add(f'antrum_{key}', lib.sphere(f'antrum_{key}', R * 0.6, loc=(x + R * 0.15, 0, 0), seg=20, rings=10, material='antrum'), key, f'{ko}: 난포강(난포액)', 'antrum')
        if theca > 1:
            S.add(f'theca_{key}', lib.sphere(f'theca_{key}', R, loc=(x, 0, 0), seg=24, rings=12, material='theca'), key, f'{ko}: 난포막(속막·바깥막)', 'theca')
            bpy.data.objects[f'theca_{key}'].data.materials[0] = lib.mat('ecm')
        x += R
    S.anchor('ovulation', '배란 지점(성숙난포)', 'theca_graafian', (x - 260, 0, 260), 'event')


def endometrium(S):
    rng = S.rng
    S.add('myometrium', B.slab('myometrium', 800, 400, 300, 0, 'smooth_muscle', res=8), 'layers', '자궁근육층', 'myometrium')
    S.add('basal_layer', B.slab('endometrium_basal_layer', 800, 400, 120, 300, 'endometrium', res=8), 'layers', '자궁내막 바닥층(월경 때 남음)', 'stratum basalis of endometrium')
    S.add('functional_layer', B.slab('endometrium_functional_layer', 800, 400, 400, 420, 'mucosa', res=8), 'layers', '자궁내막 기능층(월경 때 떨어짐)', 'stratum functionalis of endometrium')
    glands = [lib.tube(f'ug{i}', lib.smooth_path([(-350 + i * 70, 0, 820), (-345 + i * 70 + 15 * math.sin(i), 20, 600), (-350 + i * 70, 0, 360)], 6), 14) for i in range(11)]
    S.add('uterine_glands', lib.join(glands, 'uterine_glands', 'gland'), 'layers', '자궁샘', 'uterine gland')
    spir = []
    for i in range(4):
        pts = [(-300 + i * 200 + 25 * math.cos(t * 0.8), 25 * math.sin(t * 0.8) + 80, 300 + t * 18) for t in range(28)]
        spir.append(lib.tube(f'sa{i}', pts, 6))
    S.add('spiral_arteries', lib.join(spir, 'spiral_arteries', 'artery_wall'), 'vessels', '나선동맥', 'spiral artery')
    S.anchor('implantation', '착상 지점(기능층 표면)', 'endometrium_functional_layer', (0, 0, 820), 'event')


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
