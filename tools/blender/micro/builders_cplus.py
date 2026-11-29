# STEP 05-C+ 교재·강의 대조 후 다시 만든 빌더 (Blender 내장 Python, 개발 도구)
# 모든 모델은 여전히 교육용 개념 모델(PROCEDURAL_CONCEPTUAL)이다. 교재와 대조했다고 영상 기반 모델로 바꾸지 않는다.
# 각 함수 docstring의 "근거"는 docs/development/ANATOMY_STRUCTURE_AUDIT.csv의 reference_id·쪽·그림과 같다(원문은 비공개).
# 이름은 교재·강의 용어를 먼저 쓰고 괄호에 다른 이름을 둔다. 교재에 없는 수치는 "교육용"으로 적는다.
import math

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

import builders as B
import lib
from builders_units import _tube_net


# =====================================================================================
# 소화기 — 근거: 해부 Ch16 그림 16-2(소화관 벽), 16-8(위벽·위샘), 16-11(창자벽·창자융모), 16-13(이자), 16-15(간 조직)
# =====================================================================================
def gi_wall(S):
    """소화관 벽 4층(작은창자 예, 단위 µm 교육용 축소). 근거: 교재 그림 16-2·16-11b.
    점막(상피·고유판·점막근육판·창자융모·점막샘) – 점막밑층(점막밑샘·혈관·림프관·점막밑신경얼기) – 근육층(돌림·세로, 사이에 근육층신경얼기) – 장막."""
    rng = S.rng
    W, D = 1600, 500
    z = 0
    LAY = (('serosa', '장막(내장복막)', 60, 'serosa', 'serosa'),
           ('longitudinal_muscle', '근육층: 세로근육층', 220, 'muscularis', 'longitudinal muscle layer'),
           ('circular_muscle', '근육층: 돌림근육층', 300, 'smooth_muscle', 'circular muscle layer'),
           ('submucosa', '점막밑층', 300, 'submucosa', 'submucosa'),
           ('muscularis_mucosae', '점막: 점막근육판', 40, 'smooth_muscle', 'muscularis mucosae'),
           ('lamina_propria', '점막: 고유판', 110, 'ecm', 'lamina propria'),
           ('epithelium', '점막: 상피', 40, 'mucosa', 'epithelium'))
    zz = {}
    for key, ko, th, mat, go in LAY:
        zz[key] = (z, z + th)
        S.add(key, B.slab(key, W, D, th, z, mat, res=12), 'layers', ko, go)
        z += th
    # 돌림주름(circular fold): 점막·점막밑층이 함께 솟은 주름 하나(교재 16-2)
    fold = lib.cylinder('circular_fold', 160, D, loc=(0, 0, z + 60), seg=24, axis='Y')
    S.add('circular_fold', lib.join([fold], 'circular_fold', 'submucosa'), 'layers', '돌림주름(점막·점막밑층이 솟은 주름)', 'circular fold')
    vil = [lib.cylinder(f'v{i}', 45, 450, loc=(-W / 2 + 80 + i * 120, 0, z + 225), seg=16, r2=35) for i in range(13) if abs(-W / 2 + 80 + i * 120) > 200]
    vil += [lib.cylinder(f'vf{i}', 35, 300, loc=(-140 + i * 70, 0, z + 210 + 150), seg=12, r2=28) for i in range(5)]
    S.add('villi', lib.join(vil, 'intestinal_villi', 'villus'), 'layers', '창자융모', 'intestinal villus')
    lp0, lp1 = zz['lamina_propria']
    gl = [lib.cylinder(f'mg{i}', 18, 90, loc=(-700 + i * 150, 0, lp0 + 55), seg=10) for i in range(10)]
    S.add('mucosal_glands', lib.join(gl, 'mucosal_glands_intestinal_glands', 'gland'), 'glands', '점막샘(창자샘)', 'intestinal gland')
    sm0, sm1 = zz['submucosa']
    sg = [lib.sphere(f'sg{i}', 40, loc=(-500 + i * 330, 60, sm0 + 150), seg=12, rings=8, scale=(1.4, 1, 0.8)) for i in range(4)]
    S.add('submucosal_glands', lib.join(sg, 'submucosal_glands', 'gland'), 'glands', '점막밑샘', 'submucosal gland')
    art = [lib.cylinder(f'sa{i}', 22, D, loc=(-600 + i * 400, 0, sm0 + 210), seg=12, axis='Y') for i in range(4)]
    vei = [lib.cylinder(f'sv{i}', 30, D, loc=(-520 + i * 400, 0, sm0 + 200), seg=12, axis='Y') for i in range(4)]
    lym = [lib.cylinder(f'sl{i}', 16, D, loc=(-440 + i * 400, 0, sm0 + 190), seg=10, axis='Y') for i in range(4)]
    S.add('submucosal_arteries', lib.join(art, 'submucosal_arteries', 'artery_wall'), 'vessels', '점막밑층 동맥', 'artery')
    S.add('submucosal_veins', lib.join(vei, 'submucosal_veins', 'vein_wall'), 'vessels', '점막밑층 정맥', 'vein')
    S.add('lymphatic_vessels', lib.join(lym, 'lymphatic_vessels', 'lymph'), 'vessels', '림프관', 'lymphatic vessel')
    sp = [lib.sphere(f'smp{i}', 16, loc=(-650 + i * 200, 0, sm0 + 40), seg=8, rings=5, scale=(1.6, 1, 0.6)) for i in range(7)]
    S.add('submucosal_plexus', lib.join(sp, 'submucosal_plexus', 'axon'), 'nerves', '점막밑신경얼기', 'submucosal nerve plexus')
    c0, c1 = zz['circular_muscle']
    pl = [lib.sphere(f'mp{i}', 30, loc=(-650 + i * 260, 0, c0 - 5), seg=10, rings=6, scale=(1.5, 1, 0.6)) for i in range(6)]
    S.add('myenteric_plexus', lib.join(pl, 'myenteric_plexus', 'axon'), 'nerves', '근육층신경얼기(돌림·세로근육층 사이)', 'myenteric nerve plexus')
    S.anchor('peristalsis', '꿈틀운동: 돌림근육층·세로근육층 수축', 'circular_muscle', (0, 0, (c0 + c1) / 2), 'event')


def villus(S):
    """작은창자 창자융모 3개 + 창자샘(단위 µm). 근거: 교재 그림 16-11c·d, 16-18(흡수 경로).
    상피세포(솔가장자리)·술잔세포, 고유판, 모세혈관그물(세동맥 → 세정맥), 암죽관(→ 림프관), 신경, 민무늬근육세포, 림프소절."""
    rng = S.rng
    H = 500
    entero, goblet, smc = [], [], []
    for v, x0 in enumerate((-140, 0, 140)):
        core = lib.cylinder(f'villus_core_{v}', 45, H, loc=(x0, 0, H / 2), seg=24, r2=38)
        S.add(f'lamina_{v}', lib.join([core], f'villus_lamina_propria_{v}', 'ecm'), 'core', f'창자융모 {v + 1}: 고유판', 'lamina propria')
        lac = lib.cylinder(f'lacteal_{v}', 9, H * 0.85, loc=(x0, 0, H * 0.45), seg=12)
        S.add(f'lacteal_{v}', lib.join([lac], f'lacteal_{v}', 'lacteal'), 'core', f'창자융모 {v + 1}: 암죽관(지질 → 암죽미립 → 림프)', 'lacteal')
        caps = []
        for k in range(6):
            a = k * math.pi / 3
            pts = [(x0 + 36 * math.cos(a + t * 0.3), 36 * math.sin(a + t * 0.3), t * 50) for t in range(10)]
            caps.append(lib.tube(f'vc{v}_{k}', pts, 3.5, res=6))
        S.add(f'capillaries_{v}', lib.join(caps, f'villus_capillary_network_{v}', 'capillary'), 'vessels', f'창자융모 {v + 1}: 모세혈관그물(단당류·아미노산 → 혈액)', 'capillary')
        S.add(f'arteriole_{v}', lib.tube(f'villus_arteriole_{v}', [(x0 - 30, 0, -40), (x0 - 30, 0, H * 0.6)], 5, material='artery_wall'), 'vessels', f'창자융모 {v + 1}: 세동맥', 'arteriole')
        S.add(f'venule_{v}', lib.tube(f'villus_venule_{v}', [(x0 + 30, 0, H * 0.6), (x0 + 30, 0, -40)], 6, material='vein_wall'), 'vessels', f'창자융모 {v + 1}: 세정맥', 'venule')
        nv = lib.tube(f'villus_nerve_{v}', lib.smooth_path([(x0 + 12, 14, -30), (x0 + 16, 10, H * 0.4), (x0 + 10, 16, H * 0.8)], 6), 2.0, material='axon')
        S.add(f'nerve_{v}', nv, 'nerves', f'창자융모 {v + 1}: 신경', 'nerve fiber')
        smc += [lib.trs((x0 + rng.uniform(-14, 14), rng.uniform(-14, 14), z), Quaternion((1, 0, 0), 0.0), 0.35) for z in range(60, int(H * 0.8), 70)]
        epi = B.on_cylinder(48, H * 0.9, 18, 16, inward=False, axis='Z', scale=0.55)
        epi = [Matrix.Translation((x0, 0, H * 0.48)) @ m for m in epi]
        entero += [m for i, m in enumerate(epi) if i % 7]
        goblet += [m for i, m in enumerate(epi) if i % 7 == 0]
        S.anchor(f'absorb_{v}', f'창자융모 {v + 1} 흡수 지점(솔가장자리)', f'villus_lamina_propria_{v}', (x0 + 60, 0, H * 0.6), 'absorption')
    S.cell_array('cell.enterocyte', entero, 'epithelium', '상피세포(흡수세포, 솔가장자리)', key='entero')
    S.cell_array('cell.goblet', goblet, 'epithelium', '술잔세포', key='goblet', size=0.55)
    S.cell_array('cell.smooth_muscle', smc, 'core', '민무늬근육세포(창자융모 속)', key='smc', size=0.6)
    for c, x0 in enumerate((-70, 70)):
        crypt = lib.cylinder(f'crypt_{c}', 30, 250, loc=(x0, 0, -125), seg=20)
        S.add(f'crypt_{c}', lib.join([crypt], f'intestinal_gland_{c}', 'gland'), 'core', '창자샘', 'intestinal gland')
    S.add('lymphoid_nodule', lib.sphere('lymphoid_nodule', 70, loc=(230, 0, -150), seg=18, rings=10, material='germinal'), 'core', '림프소절', 'lymphoid nodule')
    S.add('lymphatic_vessel', lib.tube('submucosal_lymphatic_vessel', [(-260, 30, -330), (260, 30, -330)], 14, material='lymph'), 'vessels', '림프관(암죽관에서 이어짐)', 'lymphatic vessel')
    S.add('muscularis_mucosae', B.slab('muscularis_mucosae', 480, 200, 30, -310, 'smooth_muscle', res=6), 'core', '점막근육판', 'muscularis mucosae')
    S.add('submucosa', B.slab('submucosa', 480, 200, 60, -370, 'submucosa', res=6), 'core', '점막밑층(일부)', 'submucosa')
    S.add('lumen', B.slab('intestinal_lumen', 480, 200, 120, 520, 'air', res=4), 'core', '창자 내강', 'intestinal lumen')


def gastric_gland(S):
    """위샘(단위 µm). 근거: 교재 그림 16-8c·d, 16-9.
    위오목(점액세포) → 목부분 → 위샘: 벽세포(HCl)·으뜸세포(pepsinogen)·G세포(gastrin), 고유판·민무늬근육세포."""
    rng = S.rng
    S.add('lamina_propria', lib.cylinder('lamina_propria', 90, 820, loc=(0, 0, 50), seg=28, material='ecm'), 'structure', '고유판', 'lamina propria')
    lumen = lib.tube('gland_lumen', [(0, 0, 400), (0, 0, -300)], 10, material='air')
    S.add('gland_lumen', lumen, 'structure', '위샘 내강', 'gastric gland lumen')
    S.add('gastric_pit', lib.cylinder('gastric_pit', 45, 120, loc=(0, 0, 360), seg=20, material='mucus'), 'structure', '위오목(위샘으로 이어짐)', 'gastric pit')
    pit = B.on_cylinder(46, 110, 12, 3, inward=True, axis='Z', scale=0.5)
    S.cell_array('cell.goblet', [Matrix.Translation((0, 0, 360)) @ m for m in pit], 'cells', '점액세포(위오목 표면)', key='surface_mucous', size=0.5)
    upper = B.on_cylinder(22, 260, 10, 9, inward=True, axis='Z', scale=0.5)
    upper = [Matrix.Translation((0, 0, 140)) @ m for m in upper]
    lower = B.on_cylinder(22, 280, 10, 10, inward=True, axis='Z', scale=0.5)
    lower = [Matrix.Translation((0, 0, -160)) @ m for m in lower]
    S.cell_array('cell.goblet', [m for i, m in enumerate(upper[:20]) if i % 2], 'cells', '점액세포(목부분)', key='mucous_neck', size=0.5)
    S.cell_array('cell.parietal', [m for i, m in enumerate(upper) if i % 2 == 0] + [m for i, m in enumerate(lower) if i % 5 == 0], 'cells', '벽세포(HCl)', key='parietal', size=0.6, keep=('mito',))
    S.cell_array('cell.chief', [m for i, m in enumerate(lower) if i % 5 not in (0, 3)], 'cells', '으뜸세포(pepsinogen)', key='chief', keep=('granules',))
    # G세포: 교재 16-8d에서 위샘 아래쪽에 표시. 라이브러리에 G세포 형태 모델이 없어 바닥 과립 세포(내분비) 개념 모양으로 둔다
    S.cell_array('cell.g_cell', [m for i, m in enumerate(lower) if i % 5 == 3], 'cells', 'G세포(gastrin → 혈액)', key='g_cell', size=0.6, keep=('granules',))
    smc = [lib.trs((70 * math.cos(a), 70 * math.sin(a), z), Quaternion((0, 0, 1), a), 0.4) for a in (0.4, 2.1, 3.7, 5.2) for z in (-250, -50, 150)]
    S.cell_array('cell.smooth_muscle', smc, 'cells', '민무늬근육세포(고유판)', key='smc', size=0.5)
    S.anchor('acid', 'HCl 분비(벽세포)', 'gland_lumen', (0, 0, 140), 'secretion')
    S.anchor('pepsinogen', 'pepsinogen 분비(으뜸세포)', 'gland_lumen', (0, 0, -160), 'secretion')
    S.anchor('gastrin', 'gastrin 분비(G세포 → 혈액)', 'lamina_propria', (60, 0, -200), 'secretion')


def hepatic_lobule(S):
    """간소엽(단위 µm, 지름 약 1 mm — 교재 그림 16-15a 축척 1 mm). 근거: 교재 그림 16-15.
    중심정맥, 모서리 간세동이(소엽사이정맥·소엽사이동맥·소엽사이쓸개관), 소엽사이막, 간세포, 굴모세혈관, 별큰포식세포, 쓸개모세관."""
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
        S.anchor(f'portal_triad_{k}', f'간세동이 {k + 1}', 'interlobular_veins', tuple(c), 'inflow')
    S.add('portal_vein', lib.join([t[0] for t in triads], 'interlobular_veins', 'portal_vein'), 'vessels', '소엽사이정맥(간문맥의 가지)', 'interlobular vein')
    S.add('hepatic_artery', lib.join([t[1] for t in triads], 'interlobular_arteries', 'hepatic_artery'), 'vessels', '소엽사이동맥(고유간동맥의 가지)', 'interlobular artery')
    S.add('bile_ductules', lib.join([t[2] for t in triads], 'interlobular_bile_ducts', 'bile'), 'bile', '소엽사이쓸개관', 'interlobular bile duct')
    sep = []
    for k in range(6):
        a0, a1 = k * math.pi / 3, (k + 1) * math.pi / 3
        p0 = Vector((R * math.cos(a0), R * math.sin(a0), 0))
        p1 = Vector((R * math.cos(a1), R * math.sin(a1), 0))
        mid = (p0 + p1) / 2
        L = (p1 - p0).length
        o = lib.cylinder(f'sep{k}', 1, H, seg=4)
        o.scale = (L / 2, 4, 1)
        o.location = mid
        o.rotation_euler = (0, 0, math.atan2((p1 - p0).y, (p1 - p0).x))
        lib.bake(o)
        sep.append(o)
    S.add('interlobular_septum', lib.join(sep, 'interlobular_septum', 'capsule'), 'structure', '소엽사이막', 'interlobular septum')
    sin, canal = [], []
    for k in range(24):
        a = k * math.pi / 12
        d = Vector((math.cos(a), math.sin(a), 0))
        sin.append(lib.tube(f'sn{k}', [tuple(d * 45), tuple(d * (R - 30))], 7, res=6))
        canal.append(lib.tube(f'bc{k}', [tuple(d * (R - 40) + Vector((0, 0, 8))), tuple(d * 50 + Vector((0, 0, 8)))], 1.2, res=4))
    S.add('sinusoids', lib.join(sin, 'hepatic_sinusoids', 'sinusoid'), 'vessels', '굴모세혈관(간세동이 → 중심정맥)', 'hepatic sinusoid')
    S.add('bile_canaliculi', lib.join(canal, 'bile_canaliculi', 'bile'), 'bile', '쓸개모세관(중심 → 간세동이, 혈류와 반대 방향)', 'bile canaliculus')
    mats = []
    for k in range(24):
        a = (k + 0.5) * math.pi / 12
        for j in range(1, 9):
            r = 45 + j * 52
            for zz in (-60, 0, 60):
                mats.append(lib.trs((r * math.cos(a), r * math.sin(a), zz), Quaternion((0, 0, 1), a), 0.75))
    S.cell_array('cell.hepatocyte', mats, 'cells', '간세포', key='hepatocyte', keep=())
    S.cell_array('cell.kupffer', [lib.trs((r * math.cos(k * math.pi / 12), r * math.sin(k * math.pi / 12), 20), Quaternion((0, 0, 1), k * math.pi / 12)) for k in range(0, 24, 3) for r in (180, 330)],
                 'cells', '별큰포식세포(쿠퍼세포, 굴모세혈관 안)', key='kupffer')
    S.anchor('outflow', '중심정맥으로 나감', 'central_vein', (0, 0, 0), 'outflow')


def pancreas_islet(S):
    """이자섬(내분비부)과 이자꽈리(외분비부), 단위 µm. 근거: 교재 그림 16-13b·c(이자섬·이자꽈리·이자관·결합조직), 내분비 강의(섬 세포 종류).
    알파·베타·델타세포의 섬 안 배치는 교재 그림에 없다 — 구분을 쉽게 하려는 교육용 배치."""
    rng = S.rng
    S.add('islet_capsule', lib.sphere('islet_boundary', 110, seg=24, rings=12, material='ecm'), 'islet', '이자섬 경계(반투명)', 'islet of Langerhans')
    pts = lib.sample_in_ellipsoid(rng, 120, (95, 95, 95))
    beta = [lib.trs(p, lib.rand_quat(rng), 0.9) for p in pts if p.length < 60]
    alpha = [lib.trs(p, lib.rand_quat(rng), 0.9) for p in pts if 60 <= p.length < 85]
    delta = [lib.trs(p, lib.rand_quat(rng), 0.9) for p in pts if p.length >= 85]
    S.cell_array('cell.pancreatic_beta', beta, 'cells', '베타세포(insulin) — 배치는 교육용', key='beta', keep=('granules',))
    S.cell_array('cell.pancreatic_alpha', alpha, 'cells', '알파세포(glucagon)', key='alpha', keep=('granules',))
    S.cell_array('cell.pancreatic_delta', delta, 'cells', '델타세포(somatostatin)', key='delta', keep=('granules',))
    S.add('islet_capillaries', _tube_net('islet_capillaries', rng, (0, 0, 0), 70, 8, 4, 'capillary'), 'vessels', '섬 모세혈관(호르몬 → 혈액)', 'capillary')
    centers = ((230, 0, 0), (-210, 90, 0), (0, -230, 40), (150, 200, -40))
    acini = [lib.trs(Vector(c) + m.translation, m.to_quaternion()) for c in centers for m in B.on_sphere(30, 16, inward=True)]
    S.cell_array('cell.pancreatic_acinar', acini, 'exocrine', '이자꽈리 외분비세포(소화효소)', key='acinar', keep=('granules',))
    duct = lib.tube('pancreatic_duct', lib.smooth_path([(330, -120, 0), (230, -60, 0), (120, -250, 30), (-120, -300, 20)], 6), 16, material='tubule')
    S.add('pancreatic_duct', duct, 'exocrine', '이자관(작은 분비관)', 'pancreatic duct')
    S.add('connective_tissue', B.slab('connective_tissue', 800, 700, 10, -130, 'ecm', res=6), 'exocrine', '결합조직(표시면)', 'connective tissue')
    S.anchor('insulin_release', 'insulin 분비 → 모세혈관', 'islet_capillaries', (0, 0, 0), 'secretion')
    S.anchor('enzyme_release', '소화효소 → 이자관 → 샘창자', 'pancreatic_duct', (230, -60, 0), 'secretion')


# =====================================================================================
# 생식 — 근거: 해부 Ch19 그림 19-2c(정세관), 19-3(정자발생), 19-10(난포 발달), 19-11(자궁벽 층)
# =====================================================================================
def seminiferous_tubule(S):
    """정세관 가로단면(단위 µm). 근거: 교재 그림 19-2c, 19-3.
    바닥막 쪽 정조세포 → 일차정모세포(분열 중) → 정자세포 → 내강의 정자, 사이에 영양세포. 관 밖에 사이질세포·모세혈관."""
    rng = S.rng
    L = 300
    S.add('basement', lib.cylinder('tubule_wall_basement', 110, L, seg=40, axis='X', cap=False, material='basement'), 'tubule', '정세관 벽(바닥막)', 'seminiferous tubule')
    S.cell_array('cell.sertoli', [m for m in B.on_cylinder(100, L, 12, 4, inward=True, scale=0.7)], 'cells', '영양세포(세르톨리세포, 바닥막 → 내강)', key='sertoli', keep=())
    S.cell_array('cell.spermatogonium', [m for m in B.on_cylinder(100, L, 30, 6, inward=True, scale=1.0, phase=0.5)], 'germ', '정조세포(바닥막 쪽)', key='spermatogonia')
    S.cell_array('cell.primary_spermatocyte', [m for m in B.on_cylinder(80, L, 24, 5, inward=True, scale=1.0, phase=0.25)], 'germ', '일차정모세포(분열 중, 중간층)', key='spermatocytes')
    S.cell_array('cell.spermatid', [m for m in B.on_cylinder(58, L, 26, 6, inward=True, scale=1.0, phase=0.7)], 'germ', '정자세포(내강 쪽)', key='spermatids')
    spz = []
    for i in range(30):
        a = rng.uniform(0, math.tau)
        p = Vector((rng.uniform(-L / 2, L / 2), 40 * math.cos(a), 40 * math.sin(a)))
        spz.append(lib.trs(p, Vector((1, 0, 0)).rotation_difference(-Vector((0, math.cos(a), math.sin(a)))), 0.9))
    S.cell_array('cell.spermatozoon', spz, 'germ', '정자(내강)', key='sperm')
    S.cell_array('cell.leydig', [lib.trs((rng.uniform(-120, 120), 132 * math.cos(a), 132 * math.sin(a)), scale=1.0) for a in (0.3, 1.2, 2.6, 3.9, 5.1)], 'interstitium', '사이질세포(레이디히세포, testosterone)', key='leydig')
    caps = [lib.tube(f'tc{i}', [(-L / 2, 135 * math.cos(a), 135 * math.sin(a)), (L / 2, 135 * math.cos(a), 135 * math.sin(a))], 4) for i, a in enumerate((0.8, 2.3, 4.5))]
    S.add('capillaries', lib.join(caps, 'interstitial_capillaries', 'capillary'), 'interstitium', '모세혈관(관 밖)', 'capillary')
    S.anchor('lumen', '정세관 내강', 'tubule_wall_basement', (0, 0, 0), 'lumen')


def ovarian_follicles(S):
    """난포 발달 단계(단위 µm, 크기는 교육용 축소 배치). 근거: 교재 그림 19-10.
    원시난포(일차난모세포 + 납작한 난포세포) → 일차난포(투명층) → 이차난포(난포세포 여러 층, 난포방 없음)
    → 삼차난포(난포액이 찬 난포방, 부챗살관, 이차난모세포) → 배란 → 황체 → 백체."""
    rng = S.rng
    x = -700
    st = (('primordial', '원시난포', 25, 1, False), ('primary', '일차난포', 50, 1, False), ('secondary', '이차난포', 100, 3, False), ('tertiary', '삼차난포', 250, 5, True))
    for key, ko, R, layers, antrum in st:
        x += R + 60
        ocx = x - (R * 0.35 if antrum else 0)
        lab = '이차난모세포' if antrum else '일차난모세포'
        S.cell_array('cell.oocyte', [lib.trs((ocx, 0, 0), scale=min(0.55, 0.15 + R / 600))], key, f'{ko}: {lab}', key=f'oocyte_{key}', keep=())
        fc = []
        for l in range(layers):
            if antrum:
                rr = R * 0.86 - l * 14
            else:
                rr = (14 if key == 'primordial' else 30) + l * 18
            fc += [lib.trs(Vector((x, 0, 0)) + m.translation, m.to_quaternion(), 0.5 if key != 'primordial' else 0.35) for m in B.on_sphere(rr, 30 + l * 12, inward=True)]
        S.cell_array('cell.squamous_epithelial' if key == 'primordial' else 'cell.cuboidal_epithelial', fc, key,
                     f'{ko}: 난포세포' + ('(납작)' if key == 'primordial' else ''), key=f'follicle_cells_{key}')
        if key != 'primordial':
            zr = (min(0.55, 0.15 + R / 600)) * 55 + 4
            S.add(f'zona_{key}', lib.sphere(f'zona_pellucida_{key}', zr, loc=(ocx, 0, 0), seg=20, rings=10, material='zona'), key, f'{ko}: 투명층', 'zona pellucida')
        if antrum:
            S.add(f'antrum_{key}', lib.sphere(f'antrum_{key}', R * 0.55, loc=(x + R * 0.2, 0, 0), seg=20, rings=10, material='antrum'), key, f'{ko}: 난포방(난포액)', 'antrum')
            cr = [lib.trs(Vector((ocx, 0, 0)) + m.translation, m.to_quaternion(), 0.3) for m in B.on_sphere(40, 26, inward=False)]
            S.cell_array('cell.cuboidal_epithelial', cr, key, f'{ko}: 부챗살관(난자를 둘러싼 난포세포)', key='corona_radiata')
        x += R
    # 배란 뒤: 황체 → 백체 (교재 19-10 그림 6·모식도)
    x += 200
    cl = lib.sphere('corpus_luteum', 150, loc=(x, 0, 0), seg=24, rings=12, material='cortex_zf')
    lib.displace(cl, 22, 60, 3)
    S.add('corpus_luteum', cl, 'after_ovulation', '황체(progesterone)', 'corpus luteum')
    x += 330
    ca = lib.sphere('corpus_albicans', 80, loc=(x, 0, 0), seg=20, rings=10, material='capsule')
    lib.displace(ca, 15, 50, 5)
    S.add('corpus_albicans', ca, 'after_ovulation', '백체(황체가 퇴화한 흉터)', 'corpus albicans')
    S.anchor('ovulation', '배란(삼차난포 벽 파열 → 이차난모세포 방출)', 'antrum_tertiary', (x - 900, 0, 250), 'event')


def endometrium(S):
    """자궁벽 층(단위 µm, 교육용 축소). 근거: 교재 그림 19-11(자궁바깥막·자궁근육층·자궁속막), 표 19-1(progesterone → 자궁속막·자궁샘).
    자궁속막의 기능층·바닥층과 나선동맥은 이 교재 그림에는 없다 — 일반 조직학 지식(SOURCE: 외부 보완, 검토 필요)."""
    S.add('perimetrium', B.slab('perimetrium', 800, 400, 40, -40, 'serosa', res=8), 'layers', '자궁바깥막', 'perimetrium')
    S.add('myometrium', B.slab('myometrium', 800, 400, 300, 0, 'smooth_muscle', res=8), 'layers', '자궁근육층', 'myometrium')
    S.add('basal_layer', B.slab('endometrium_basal_layer', 800, 400, 120, 300, 'endometrium', res=8), 'layers', '자궁속막: 바닥층(월경 때 남음 — 외부 보완)', 'stratum basalis of endometrium')
    S.add('functional_layer', B.slab('endometrium_functional_layer', 800, 400, 400, 420, 'mucosa', res=8), 'layers', '자궁속막: 기능층(월경 때 떨어짐 — 외부 보완)', 'stratum functionalis of endometrium')
    glands = [lib.tube(f'ug{i}', lib.smooth_path([(-350 + i * 70, 0, 820), (-345 + i * 70 + 15 * math.sin(i), 20, 600), (-350 + i * 70, 0, 360)], 6), 14) for i in range(11)]
    S.add('uterine_glands', lib.join(glands, 'uterine_glands', 'gland'), 'layers', '자궁샘', 'uterine gland')
    spir = []
    for i in range(4):
        pts = [(-300 + i * 200 + 25 * math.cos(t * 0.8), 25 * math.sin(t * 0.8) + 80, 300 + t * 18) for t in range(28)]
        spir.append(lib.tube(f'sa{i}', pts, 6))
    S.add('spiral_arteries', lib.join(spir, 'spiral_arteries', 'artery_wall'), 'vessels', '나선동맥(외부 보완)', 'spiral artery')
    S.anchor('implantation', '착상 지점(자궁속막 표면)', 'endometrium_functional_layer', (0, 0, 820), 'event')


# =====================================================================================
# 비뇨 — 근거: 비뇨계통 강의 p7–11(콩팥소체·여과장벽), p19–27(세관 구간), p30–39(사구체곁장치·집합관), p52(혈관)
# =====================================================================================
def renal_corpuscle(S):
    """콩팥소체(단위 µm). 근거: 비뇨계통 강의 p7(보우만주머니 벽층·사구체 모세혈관 고리·혈관사이세포·발세포), p30–33(사구체곁장치 3종 세포)."""
    rng = S.rng
    loops = []
    for k in range(14):
        a = rng.uniform(0, math.tau)
        b = rng.uniform(-0.8, 0.8)
        d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
        side = d.cross(Vector((0, 0, 1))).normalized()
        pts = [(0, 0, 0), tuple(d * 40 + side * 15), tuple(d * 65), tuple(d * 40 - side * 15), (0, 5, 0)]
        loops.append(lib.tube(f'gl{k}', lib.smooth_path(pts, 5), 5, res=8))
    S.add('glomerulus', lib.join(loops, 'glomerular_capillaries', 'glomerulus'), 'glomerulus', '사구체(토리): 모세혈관 고리', 'glomerulus')
    mes = [lib.sphere(f'ms{k}', 4.5, loc=tuple(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized() * rng.uniform(8, 28)), seg=8, rings=5) for k in range(14)]
    S.add('mesangial_cells', lib.join(mes, 'mesangial_cells', 'nucleus'), 'glomerulus', '혈관사이세포(사구체 안, 모세혈관 고리 사이)', 'mesangial cell')
    caps = lib.sphere('bowman_capsule', 95, seg=36, rings=18)
    bm = bmesh.new()
    bm.from_mesh(caps.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -20], context='FACES')
    bm.to_mesh(caps.data)
    bm.free()
    S.add('bowman_capsule', lib.join([caps], 'bowman_capsule_parietal', 'bowman'), 'capsule', '보우만주머니 벽층(앞쪽 잘라냄)', 'Bowman capsule')
    S.add('bowman_space', lib.sphere('bowman_space', 88, seg=24, rings=12, material='filtrate'), 'capsule', '보우만공간(주머니공간, 여과액)', 'Bowman space')
    S.add('afferent', lib.tube('afferent_arteriole', [(0, 0, 0), (-90, 0, 120), (-160, 0, 220)], 12, material='artery_wall'), 'vessels', '수입소동맥(들세동맥)', 'afferent arteriole')
    S.add('efferent', lib.tube('efferent_arteriole', [(0, 5, 0), (60, 30, 130), (110, 60, 230)], 8, material='artery_wall'), 'vessels', '수출소동맥(날세동맥)', 'efferent arteriole')
    S.add('pct_start', lib.tube('proximal_tubule_start', lib.smooth_path([(0, 0, -95), (20, 0, -160), (80, 20, -220)], 5), 28, material='tubule'), 'tubules', '토리쪽세관(근위세관) 시작', 'proximal convoluted tubule')
    dct = lib.tube('distal_tubule_macula', lib.smooth_path([(-200, -80, 160), (-60, 0, 160), (60, 60, 190)], 5), 22, material='tubule')
    S.add('distal_tubule', dct, 'tubules', '먼쪽세관(원위세관, 혈관극에 닿음)', 'distal convoluted tubule')
    md = lib.sphere('macula_densa', 1.0, loc=(-40, 0, 158), seg=16, rings=8, material='nucleus', scale=(26, 18, 8))
    S.add('macula_densa', md, 'jga', '치밀반점(Na⁺ 농도 감지)', 'macula densa')
    jg = [lib.sphere(f'jg{i}', 6, loc=(-80 + i * 6, 0, 100 + i * 12), seg=10, rings=6) for i in range(6)]
    S.add('jg_cells', lib.join(jg, 'juxtaglomerular_cells', 'granule_purple'), 'jga', '토리곁세포(사구체곁세포, renin 분비)', 'juxtaglomerular cell')
    em = [lib.sphere(f'em{i}', 4.5, loc=(-30 + i * 7, 4, 120 + (i % 2) * 8), seg=8, rings=5) for i in range(6)]
    S.add('extraglomerular_mesangial', lib.join(em, 'extraglomerular_mesangial_cells', 'nucleus'), 'jga', '토리밖혈관사이세포(치밀반점 신호 전달)', 'extraglomerular mesangial cell')
    pods = [lib.trs(Vector(m.translation) * 0.82, m.to_quaternion(), 0.6) for m in B.on_sphere(55, 22, inward=False)]
    S.cell_array('cell.podocyte', pods, 'podocytes', '발세포(장층 상피, 모세혈관을 감쌈)', key='podocyte')
    S.anchor('filtration', '여과(혈액 → 보우만공간)', 'glomerular_capillaries', (40, 0, 0), 'filtration')
    S.anchor('jga', '사구체곁장치(renin → RAAS, 세관토리되먹임)', 'juxtaglomerular_cells', (-70, 0, 120), 'signal')
    S.anchor('urine_out', '여과액이 토리쪽세관으로', 'proximal_tubule_start', (80, 20, -220), 'flow')


def filtration_barrier(S):
    """콩팥여과장벽(단위 nm). 근거: 비뇨계통 강의 p8–11.
    ① 유창내피세포(창 70~90 nm) ② 토리바닥막 3층(속투명층·치밀층·바깥투명층) ③ 발세포 발돌기(여과틈새 약 40 nm, 틈새가로막).
    바닥막 전체 두께(약 300 nm)와 3층 두께 비율은 강의에 없다 — 외부 일반 수치·교육용."""
    w, d = 1200, 600
    endo = B.slab('fenestrated_endothelium', w, d, 50, 0, 'endothelium', res=8)
    S.add('endothelium', endo, 'barrier', '① 유창내피세포(창 70~90 nm)', 'fenestrated endothelial cell')
    fen = [lib.cylinder(f'fe{i}', 40, 60, loc=(-450 + (i % 7) * 150, -200 + (i // 7) * 200, 25), seg=12) for i in range(21)]
    S.add('fenestrae', lib.join(fen, 'fenestrae_markers', 'lumen_blood'), 'barrier', '내피 창(지름 약 80 nm로 표시)', 'endothelial fenestra')
    S.add('gbm_lri', B.slab('gbm_lamina_rara_interna', w, d, 60, 50, 'basement', res=8), 'barrier', '② 토리바닥막: 속투명층(음전하)', 'lamina rara interna')
    S.add('gbm_ld', B.slab('gbm_lamina_densa', w, d, 180, 110, 'capsule', res=8), 'barrier', '② 토리바닥막: 치밀층(크기 선택)', 'lamina densa')
    S.add('gbm_lre', B.slab('gbm_lamina_rara_externa', w, d, 60, 290, 'basement', res=8), 'barrier', '② 토리바닥막: 바깥투명층(음전하)', 'lamina rara externa')
    tpl = lib.cylinder('foot_process', 70, d, seg=12, axis='Y', material='podocyte')
    lib.bake(tpl)
    tpl.parent = S.root
    n = int(w / 180)
    for i in range(n):
        S.inst.add([tpl.name], lib.trs((-w / 2 + 90 + i * 180, 0, 420)))
    S.parts.append({'part': 'foot_processes', 'nodes': [tpl.name], 'layer': 'barrier', 'ko': '③ 발세포 발돌기(간격 = 여과틈새 약 40 nm)', 'go': 'podocyte foot', 'instances': n})
    sd = lib.cylinder('slit_diaphragm', 8, d, seg=6, axis='Y', material='receptor')
    lib.bake(sd)
    sd.parent = S.root
    for i in range(n - 1):
        S.inst.add([sd.name], lib.trs((-w / 2 + 180 + i * 180, 0, 370)))
    S.parts.append({'part': 'slit_diaphragms', 'nodes': [sd.name], 'layer': 'barrier', 'ko': '틈새가로막(nephrin)', 'go': 'slit diaphragm', 'instances': n - 1})
    S.add('capillary_lumen', B.slab('capillary_lumen', w, d, 400, -400, 'lumen_blood', res=4), 'spaces', '모세혈관 내강(혈액)', 'capillary lumen')
    S.add('urinary_space', B.slab('urinary_space', w, d, 300, 500, 'filtrate', res=4), 'spaces', '보우만공간(여과액)', 'Bowman space')
    S.anchor('blood', '혈액 쪽', 'capillary_lumen', (0, 0, -200), 'compartment')
    S.anchor('filtrate', '여과액 쪽', 'urinary_space', (0, 0, 650), 'compartment')


def nephron(S):
    """피질네프론·수질옆네프론 비교(단위 µm, 길이는 교육용 축소). 근거: 비뇨계통 강의 p19–27, p52, p65.
    콩팥소체 → 토리쪽곱슬세관 → 토리쪽곧은세관 → 내림가는다리 → (긴고리만) 오름가는다리 → 굵은오름다리 → 치밀반점 → 먼쪽곱슬세관 → 연결세관 → 집합관.
    짧은 고리(피질네프론)에는 오름가는다리가 없다(강의 p26)."""
    rng = S.rng
    for k, (x0, loop_depth, label) in enumerate(((-600, 1400, '피질네프론'), (600, 3200, '수질옆네프론'))):
        top = 3600 if k == 0 else 2600
        S.add(f'corpuscle_{k}', lib.sphere(f'renal_corpuscle_{k}', 110, loc=(x0, 0, top), seg=24, rings=12, material='bowman'), f'nephron{k}', f'{label}: 콩팥소체', 'renal corpuscle')
        pct = lib.smooth_path([(x0 + 100, 0, top), (x0 + 350, 150, top + 150), (x0 + 200, 300, top - 150), (x0 + 450, 150, top - 300), (x0 + 300, 0, top - 420)], 6)
        S.add(f'pct_{k}', lib.tube(f'proximal_convoluted_tubule_{k}', pct, 30, material='tubule'), f'nephron{k}', f'{label}: 토리쪽곱슬세관', 'proximal convoluted tubule')
        S.add(f'pst_{k}', lib.tube(f'proximal_straight_tubule_{k}', [(x0 + 300, 0, top - 420), (x0 + 300, 0, top - 640)], 26, material='tubule'), f'nephron{k}', f'{label}: 토리쪽곧은세관', 'proximal straight tubule')
        bottom = top - 640 - loop_depth
        thin_d = lib.tube(f'descending_thin_limb_{k}', [(x0 + 300, 0, top - 640), (x0 + 300, 0, bottom + 80)], 10, material='urinary')
        S.add(f'dtl_{k}', thin_d, f'nephron{k}', f'{label}: 내림가는다리(물 투과)', 'descending thin limb')
        turn = lib.tube(f'loop_turn_{k}', lib.smooth_path([(x0 + 300, 0, bottom + 80), (x0 + 340, 0, bottom), (x0 + 380, 0, bottom + 80)], 5), 10, material='urinary')
        S.add(f'turn_{k}', turn, f'nephron{k}', f'{label}: 헨레고리 굽이', 'loop of Henle')
        if k == 1:   # 긴 고리: 속수질에 오름가는다리가 있다
            mid = bottom + 80 + loop_depth * 0.45
            S.add('atl_1', lib.tube('ascending_thin_limb_1', [(x0 + 380, 0, bottom + 80), (x0 + 380, 0, mid)], 10, material='urinary'), 'nephron1', f'{label}: 오름가는다리(긴 고리만)', 'ascending thin limb')
            tal_from = mid
        else:
            tal_from = bottom + 80
        S.add(f'tal_{k}', lib.tube(f'thick_ascending_limb_{k}', [(x0 + 380, 0, tal_from), (x0 + 380, 0, top - 300)], 18, material='tubule'), f'nephron{k}', f'{label}: 굵은오름다리(Na⁺·Cl⁻ 투과, 물 불투과)', 'thick ascending limb')
        dct = lib.smooth_path([(x0 + 380, 0, top - 300), (x0 + 200, -100, top - 100), (x0 + 120, -60, top - 40), (x0 + 500, -150, top - 200), (x0 + 800, -110, top - 280)], 6)
        S.add(f'dct_{k}', lib.tube(f'distal_convoluted_tubule_{k}', dct, 22, material='tubule'), f'nephron{k}', f'{label}: 먼쪽곱슬세관(치밀반점이 콩팥소체에 닿음)', 'distal convoluted tubule')
        S.add(f'cnt_{k}', lib.tube(f'connecting_tubule_{k}', lib.smooth_path([(x0 + 800, -110, top - 280), ((x0 + 800 + 1500) / 2, -105, top - 300), (1460, -100, top - 320)], 5), 20, material='urinary'), f'nephron{k}', f'{label}: 연결세관', 'connecting tubule')
        S.anchor(f'macula_densa_{k}', f'{label}: 치밀반점', f'distal_convoluted_tubule_{k}', (x0 + 120, -60, top - 40), 'sensor')
        S.anchor(f'filtration_{k}', f'{label}: 여과 지점', f'renal_corpuscle_{k}', (x0, 0, top), 'filtration')
        S.anchor(f'reabsorption_{k}', f'{label}: 토리쪽세관 재흡수(물 약 70%, 포도당 거의 전부)', f'proximal_convoluted_tubule_{k}', pct[len(pct) // 2], 'reabsorption')
        S.anchor(f'loop_tip_{k}', f'{label}: 헨레고리 굽이(대항류증폭)', f'loop_turn_{k}', (x0 + 340, 0, bottom), 'gradient')
        if k == 0:
            ptc = [_tube_net(f'ptc{i}', rng, (x0 + 300, 100, top - 200 - i * 150), 260, 3, 6, 'capillary') for i in range(3)]
            S.add('peritubular_capillaries', lib.join(ptc, 'peritubular_capillaries', 'capillary'), 'vessels', '세관주위모세혈관그물(재흡수·분비)', 'peritubular capillary')
        else:
            vr = [lib.tube('vr_d', [(x0 + 250, 120, top), (x0 + 250, 120, bottom + 40)], 10), lib.tube('vr_a', [(x0 + 430, 120, bottom + 40), (x0 + 430, 120, top)], 12),
                  lib.tube('vr_t', lib.smooth_path([(x0 + 250, 120, bottom + 40), (x0 + 340, 120, bottom - 40), (x0 + 430, 120, bottom + 40)], 4), 10)]
            S.add('vasa_recta', lib.join(vr, 'vasa_recta', 'capillary'), 'vessels', '곧은혈관(대항류교환계)', 'vasa recta')
        S.add(f'afferent_{k}', lib.tube(f'afferent_arteriole_{k}', [(x0 - 400, 0, top + 100), (x0 - 90, 0, top + 20)], 16, material='artery_wall'), 'vessels', f'{label}: 수입소동맥', 'afferent arteriole')
        S.add(f'efferent_{k}', lib.tube(f'efferent_arteriole_{k}', [(x0 - 90, 30, top - 20), (x0 - 350, 120, top - 150)], 12, material='artery_wall'), 'vessels', f'{label}: 수출소동맥', 'efferent arteriole')
    cd = lib.tube('collecting_duct', [(1500, -100, 3700), (1500, -100, -900)], 40, material='urinary')
    S.add('collecting_duct', cd, 'collecting', '집합관(피질 → 바깥수질 → 속수질)', 'collecting duct')
    S.anchor('cd_adh', '집합관 물 재흡수(ADH → AQP2), Na⁺ 재흡수(aldosterone)', 'collecting_duct', (1500, -100, 600), 'reabsorption')
    S.add('corticomedullary_boundary', B.slab('cortex_medulla_boundary', 4200, 1200, 10, 2050, 'capsule', res=4), 'reference', '피질·수질 경계(표시면)', 'corticomedullary boundary')


# =====================================================================================
# 신경 — 근거: 신경조직 강의 p5–6(신경세포), p9 그림 10.6(신경아교), p11–12(별아교세포·혈액뇌장벽), p15(말이집)
# =====================================================================================
def nervous_tissue(S):
    """중추신경계 신경조직(단위 µm). 근거: 신경조직 강의 그림 10.6.
    신경세포, 별아교세포(혈관돌기 → 모세혈관), 희소돌기아교세포(여러 축삭의 말이집), 미세아교세포, 뇌실막세포(뇌척수액 쪽)."""
    rng = S.rng
    S.cell_array('cell.neuron_multipolar', [lib.trs((0, 0, 60), scale=0.45), lib.trs((60, 30, 40), Quaternion((0, 0, 1), 1.2), 0.4)], 'neurons', '신경세포(뉴런)', key='neuron')
    S.cell_array('cell.astrocyte', B.scatter_box(rng, 6, (70, 50, 30)), 'glia', '별아교세포(성상세포)', key='astro')
    S.cell_array('cell.oligodendrocyte', B.scatter_box(rng, 4, (70, 50, 30)), 'glia', '희소돌기아교세포', key='oligo')
    S.cell_array('cell.microglia', B.scatter_box(rng, 3, (70, 50, 30)), 'glia', '미세아교세포(소교세포)', key='microglia')
    cap = lib.tube('capillary', lib.smooth_path([(-80, -40, -10), (0, -10, 10), (80, 30, -10)], 8), 4)
    S.add('capillary', lib.join([cap], 'capillary', 'capillary'), 'vessels', '모세혈관(별아교세포 혈관돌기가 닿음)', 'capillary')
    ax, my = [], []
    for i in range(4):
        y = -35 + i * 22
        pts = lib.smooth_path([(-90, y, -35), (0, y + 6, -30), (90, y, -36)], 8)
        ax.append(lib.tube(f'ax{i}', pts, 0.8, res=6))
        for s0 in range(0, len(pts) - 6, 9):
            my.append(lib.tube(f'my{i}_{s0}', pts[s0:s0 + 7], 2.0, res=8))
    S.add('myelinated_axons', lib.join(ax, 'myelinated_axons', 'axon'), 'axons', '말이집 축삭', 'axon')
    S.add('myelin', lib.join(my, 'myelin_oligodendrocyte', 'myelin'), 'axons', '말이집(희소돌기아교세포 하나가 여러 축삭을 감쌈)', 'myelin sheath')
    epi = [lib.trs((x, 75, z), Quaternion((1, 0, 0), -math.pi / 2), 0.9) for x in range(-80, 81, 10) for z in (-25, -12, 0, 12, 25)]
    S.cell_array('cell.ependymal', epi, 'glia', '뇌실막세포(상의세포, 뇌척수액 쪽 섬모)', key='ependymal')
    csf = B.slab('cerebrospinal_fluid_space', 180, 70, 30, -30, 'filtrate', res=4)
    csf.rotation_euler = (math.pi / 2, 0, 0)
    csf.location = (0, 100, 0)
    lib.bake(csf)
    S.add('csf_space', csf, 'spaces', '뇌척수액 공간(표시)', 'cerebrospinal fluid')


def blood_brain_barrier(S):
    """혈액뇌장벽(단위 µm). 근거: 신경조직 강의 p11–12(내피세포 치밀결합 + 별아교세포 혈관주위발이 치밀결합 형성을 자극), 그림 10.6.
    물질은 세포 사이 틈이 아니라 세포를 통과해야 한다. 혈관주위세포(pericyte)는 이 강의에 없어 넣지 않았다."""
    rng = S.rng
    L = 60
    S.add('lumen', lib.cylinder('capillary_lumen_blood', 3.2, L, seg=24, axis='X', material='lumen_blood'), 'vessel', '모세혈관 내강(혈액)', 'capillary lumen')
    endo = []
    for i in range(3):
        a0 = i * math.tau / 3
        # 단순하게: 원통을 세 조각으로 자른 내피세포
        o = lib.cylinder(f'endo{i}', 4.3, L, seg=36, axis='X', cap=False)
        bm2 = bmesh.new()
        bm2.from_mesh(o.data)
        kill = []
        for f in bm2.faces:
            c = f.calc_center_median()
            ang = (math.atan2(c.z, c.y) - a0) % math.tau
            if ang > math.tau / 3 - 0.08:
                kill.append(f)
        bmesh.ops.delete(bm2, geom=kill, context='FACES')
        bm2.to_mesh(o.data)
        bm2.free()
        endo.append(o)
    S.add('endothelial_cells', lib.join(endo, 'endothelial_cells', 'endothelium'), 'vessel', '내피세포(3개, 이음부 = 치밀결합)', 'endothelial cell')
    tj = [lib.cylinder(f'tj{i}', 0.35, L, loc=(0, 4.0 * math.cos(i * math.tau / 3 - 0.04), 4.0 * math.sin(i * math.tau / 3 - 0.04)), seg=6, axis='X', material='receptor') for i in range(3)]
    S.add('tight_junctions', lib.join(tj, 'tight_junctions', 'receptor'), 'vessel', '치밀결합(세포 사이 틈을 막음)', 'tight junction')
    S.add('basement_membrane', lib.cylinder('basement_membrane', 4.7, L, seg=36, axis='X', cap=False, material='basement'), 'vessel', '바닥막', 'basement membrane')
    feet = []
    for i in range(10):
        x = -L / 2 + 4 + i * 5.8
        a = rng.uniform(0, math.tau)
        feet.append(lib.sphere(f'ft{i}', 1.0, loc=(x, 5.2 * math.cos(a), 5.2 * math.sin(a)), seg=12, rings=6, scale=(2.6, 2.2, 0.7)))
    S.add('perivascular_feet', lib.join(feet, 'perivascular_feet', 'astro'), 'glia', '별아교세포 혈관주위발(혈관돌기)', 'perivascular end foot')
    S.cell_array('cell.astrocyte', [lib.trs((-10, 0, 13), scale=0.3), lib.trs((14, 0, -13), Quaternion((1, 0, 0), math.pi), 0.3)], 'glia', '별아교세포(성상세포)', key='astro')
    S.cell_array('cell.neuron_multipolar', [lib.trs((22, 0, 24), Quaternion((0, 1, 0), 0.6), 0.08)], 'neurons', '신경세포(뇌 조직 쪽, 축소)', key='neuron')
    S.anchor('paracellular_block', '세포 사이 경로 차단(치밀결합)', 'tight_junctions', (0, 4.0, 0), 'barrier')
    S.anchor('transcellular', '세포를 통과하는 경로(운반체·확산)', 'endothelial_cells', (10, 0, 4.3), 'transport')
    S.anchor('astro_signal', '별아교세포가 치밀결합 형성을 자극', 'perivascular_feet', (5, 5.2, 0), 'signal')
