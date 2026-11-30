# STEP 05-E 교재·강의 근거로 새로 만든 병태 빌더 (개발 도구). 교육용 개념 모델(PROCEDURAL_CONCEPTUAL).
# 정상 혈관벽 모델(fu.vessel_walls)과 다른 파일이다. 정상 모델을 바꾸지 않는다.
import math

import bmesh
from mathutils import Matrix, Vector

import lib
from builders_units import _vessel

THETA = math.radians(62)      # 병변을 바닥에서 뒤쪽 벽으로 돌려 놓는 각도(앞·위를 잘라 낸 쪽에서 보이게)


def _wall(z0):
    """바닥(−Z) 기준으로 만든 것을 뒤쪽 벽 자리로 옮기는 행렬(혈관 축 X 둘레 회전)."""
    c = Matrix.Translation((0, 0, z0))
    return c @ Matrix.Rotation(THETA, 4, 'X') @ c.inverted()


def _blob(S, M, key, name, x, floor, w, t, h, material, ko, go=None, lift=0.0, cut=None):
    """벽에 붙은 납작한 타원체. w = 축 방향 길이, t = 둘레 방향 너비, h = 두께. cut(f): True인 면을 지운다."""
    o = lib.sphere(name, 1.0, loc=(x, 0, floor + h * 0.25 + lift), seg=32, rings=16, scale=(w / 2, t / 2, h))
    if cut:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        lib_center = Vector((x, 0, floor + h * 0.25 + lift))
        mw = o.matrix_world.copy()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if cut((mw @ f.calc_center_median()) - lib_center)], context='FACES')
        bm.to_mesh(o.data)
        bm.free()
    o.data.materials.append(lib.mat(material))
    for p in o.data.polygons:
        p.use_smooth = True
    lib.bake(o)
    o.data.transform(M)
    return S.add(name, o, key, ko, go)


def atherosclerosis_stages(S):
    """죽상경화증 진행 4단계 — 근육형 동맥 단면(단위 µm, 교육용 축소·배열). 근거: 약리학 강의(심혈관계 약물2) p5 그림 40.2(교재 그림), p24(지단백질).
    혈관벽 층 비율은 정상 모델(fu.vessel_walls)의 동맥과 같게 두었다. 위에서 아래로 A → D.
    A 내피 손상(단핵구·혈소판 부착, 지질 유입) → B 지방줄무늬(지질 축적·거품세포·민무늬근육세포 이동) → C 섬유판(지질 고임·콜라겐 덮개)
    → D 복합 병변(얇아진 덮개 파열·혈전). 세포는 보이게 키웠고 수·배열은 교육용이다(실제 비율 아님). 덮개 일부는 속이 보이게 잘라 냈다."""
    rng = S.rng
    R, WALL = 300, 120
    layers = [('intima', 0.1, 'endothelium', '내피·속막'), ('media', 0.6, 'smooth_muscle', '중간막(민무늬근육)'), ('adventitia', 0.3, 'adventitia', '바깥막')]
    lumen = R - WALL + WALL * 0.1          # 속막 안쪽에서 보이는 면의 반지름
    stages = (('a_injury', 'A 내피 손상'), ('b_fatty_streak', 'B 지방줄무늬'), ('c_fibrous_plaque', 'C 섬유판'), ('d_complicated', 'D 복합 병변'))
    for i, (key, ko) in enumerate(stages):
        z0 = (1.5 - i) * 760
        _vessel(S, key, ko, R, WALL, (0, 0, z0), layers, L=760)
        M = _wall(z0)
        floor = z0 - lumen

        def put(x, y, up, scale=1.0, quat=None):
            """바닥 기준 (축 x, 둘레 y, 벽에서 안쪽으로 up) → 뒤쪽 벽 자리의 행렬."""
            return M @ lib.trs(Vector((x, y, floor + up + (y * y) / (2 * lumen))), quat, scale)

        if key == 'a_injury':
            _blob(S, M, key, 'a_endothelium_damage', 0, floor, 190, 110, 7, 'erythema', 'A: 손상된 내피(고혈압·흡연·고지혈증 등 만성 손상)', 'endothelium')
            S.cell_array('cell.monocyte', [put(x, y, 24) for x, y in ((-120, 10), (-60, -35), (85, 30), (135, -20))], key, 'A: 내피에 붙는 단핵구(확대)', key='a_monocytes', size=2.6)
            S.cell_array('cell.platelet', [put(rng.uniform(-80, 80), rng.uniform(-45, 45), 12, quat=lib.rand_quat(rng)) for _ in range(16)], key, 'A: 손상 부위 혈소판(확대)', key='a_platelets', size=7.0)
            lip = []
            for k in range(22):
                o = lib.sphere(f'a_lip{k}', 6, loc=(rng.uniform(-95, 95), rng.uniform(-45, 45), floor + rng.uniform(4, 10)), seg=10, rings=6)
                lib.bake(o)
                o.data.transform(M)
                lip.append(o)
            S.add('a_lipid_entry', lib.join(lip, 'a_lipid_entry', 'lipid'), key, 'A: 속막으로 들어가는 지질(표시)', 'lipid')
        if key == 'b_fatty_streak':
            _blob(S, M, key, 'b_lipid_streak', 0, floor, 420, 190, 26, 'lipid', 'B: 지질 축적(지방줄무늬)', 'lipid')
            S.cell_array('cell.macrophage', [put(-140 + k * 56, rng.uniform(-40, 40), 34) for k in range(6)], key, 'B: 지질을 포식한 거품세포(대식세포, 확대)', key='b_foam_cells', size=2.4)
            S.cell_array('cell.smooth_muscle', [put(x, y, 22, 0.8) for x, y in ((-150, 70), (-20, -75), (110, 72))], key, 'B: 속막으로 이동하는 민무늬근육세포(확대)', key='b_smc', size=1.4)
        if key == 'c_fibrous_plaque':
            _blob(S, M, key, 'c_lipid_core', 0, floor, 400, 190, 70, 'lipid', 'C: 지질 고임(판의 중심)', 'lipid')
            _blob(S, M, key, 'c_fibrous_cap', 0, floor, 500, 240, 104, 'collagen', 'C: 콜라겐 덮개(섬유 조직) — 내강이 좁아짐(오른쪽 절반은 속이 보이게 잘라 냄)', 'collagen', cut=lambda c: c.x > 10)
            S.cell_array('cell.fibroblast', [put(x, y, 92) for x, y in ((-140, 0), (-70, 40), (-50, -45))], key, 'C: 섬유모세포(확대)', key='c_fibroblasts', size=2.2)
        if key == 'd_complicated':
            _blob(S, M, key, 'd_lipid_core', 0, floor, 470, 220, 92, 'lipid', 'D: 커진 지질 고임', 'lipid')
            _blob(S, M, key, 'd_thin_cap', 0, floor, 520, 250, 108, 'collagen', 'D: 얇아진 콜라겐 덮개(파열 — 오른쪽이 열려 있음)', 'collagen', cut=lambda c: c.x > 30)
            th = lib.sphere('d_thrombus', 1.0, loc=(95, 0, floor + 150), seg=26, rings=14, scale=(105, 85, 78))
            lib.displace(th, 14, 40, seed=7)
            th.data.materials.append(lib.mat('rbc'))
            for p in th.data.polygons:
                p.use_smooth = True
            lib.bake(th)
            th.data.transform(M)
            S.add('d_thrombus', th, key, 'D: 혈전(파열 부위, 내강을 더 좁힘)', 'thrombus')
            S.cell_array('cell.platelet', [put(95 + 112 * math.cos(a), 92 * math.sin(a), 150, quat=lib.rand_quat(rng)) for a in [k * math.tau / 12 for k in range(12)]], key, 'D: 혈소판 응집(확대)', key='d_platelets', size=8.0)
        S.anchor(f'{key}_label', ko, f'{key}.intima', (0, 0, z0 + R + 40), 'label')
        S.anchor(f'{key}_lumen', f'{ko}: 내강', f'{key}.intima', (0, 0, z0), 'lumen')
