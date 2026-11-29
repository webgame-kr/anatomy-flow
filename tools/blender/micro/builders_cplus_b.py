# STEP 05-C+ 교재·강의 근거로 새로 만든 빌더 (감각·뇌하수체·손상 피부). 개발 도구.
# 모두 교육용 개념 모델(PROCEDURAL_CONCEPTUAL). 손상 피부는 정상 피부 모델(fu.skin)과 별도 파일이다.
import math

import bmesh
from mathutils import Vector

import builders as B
import lib
from builders_units import _tube_net


# =====================================================================================
# 감각 — 근거: 감각계통 강의 p26–29(평형·털세포), p46–49(망막 세포층·빛수용기세포)
# =====================================================================================
def retina(S):
    """망막 층(단위 µm, 교육용 축소). 근거: 감각계통 강의 p46–49.
    빛 → 신경절세포층 → 양극세포층 → 빛수용기세포(막대·원뿔) → 색소상피(가장 뒤). 수평세포·무축삭세포가 옆으로 연결. 신경절세포 축삭 → 시신경."""
    rng = S.rng
    W, D = 160, 60
    S.add('pigment_epithelium', B.slab('pigment_epithelium', W, D, 10, 78, 'melanin', res=6), 'layers', '색소상피(빛 흡수, 가장 뒤쪽)', 'retinal pigment epithelium')
    rods, cones = [], []
    for i in range(16):
        for j in range(5):
            x, y = -72 + i * 9.6, -22 + j * 11
            (cones if (i + j) % 4 == 0 else rods).append(lib.trs((x + rng.uniform(-1, 1), y, 26), scale=1.0))
    S.cell_array('cell.rod', rods, 'photoreceptors', '막대세포(로돕신, 야간·단색 시각)', key='rods', lite=False)
    S.cell_array('cell.cone', cones, 'photoreceptors', '원뿔세포(포톱신, 주간·색 시각)', key='cones', lite=False)
    bip = [lib.trs((-70 + i * 14, rng.uniform(-20, 20), 12), scale=0.5) for i in range(11)]
    S.cell_array('cell.bipolar_retinal', bip, 'neurons', '양극세포(1차 신경세포)', key='bipolar')
    gang = [lib.trs((-66 + i * 22, rng.uniform(-18, 18), 0), scale=0.8) for i in range(7)]
    S.cell_array('cell.ganglion_retinal', gang, 'neurons', '신경절세포(2차 신경세포, 가장 큰 세포)', key='ganglion')
    hz = [lib.tube(f'hz{i}', [(-70 + i * 50, -5, 20), (-30 + i * 50, 5, 20)], 0.7) for i in range(3)]
    am = [lib.tube(f'am{i}', [(-60 + i * 50, 10, 6), (-20 + i * 50, 0, 6)], 0.7) for i in range(3)]
    S.add('horizontal_cells', lib.join(hz, 'horizontal_cells', 'glia'), 'neurons', '수평세포(빛수용기·양극세포를 옆으로 연결)', 'retina horizontal cell')
    S.add('amacrine_cells', lib.join(am, 'amacrine_cells', 'astro'), 'neurons', '무축삭세포(양극·신경절세포를 옆으로 연결)', 'amacrine cell')
    ax = [lib.tube(f'gax{i}', [(-66 + i * 22, 0, -4), (-66 + i * 22 + 20, 0, -6), (90, 0, -6)], 0.9) for i in range(7)]
    S.add('optic_nerve_fibers', lib.join(ax, 'ganglion_axons_optic_nerve', 'axon'), 'neurons', '신경절세포 축삭(→ 시신경)', 'optic nerve fiber')
    S.add('vitreous', B.slab('vitreous_side', W, D, 6, -16, 'air', res=4), 'layers', '유리체 쪽(빛이 들어오는 쪽, 표시)', 'vitreous body')
    S.anchor('light_in', '빛이 들어옴(유리체 쪽)', 'vitreous_side', (0, 0, -14), 'flow')
    S.anchor('phototransduction', '빛 → 신경 신호 변환(바깥분절 원반)', 'pigment_epithelium', (0, 0, 70), 'transduction')


def vestibular_macula(S):
    """안뜰 반(정적 평형, 단위 µm). 근거: 감각계통 강의 p26–29.
    털세포 고정섬모가 평형모래막(이석 포함)에 묻힘 → 머리를 기울이면 막이 쳐져 섬모가 굽음 → 바닥 연접소포 → 안뜰신경."""
    rng = S.rng
    hc = [lib.trs((-36 + i * 8, -12 + j * 8, 0), scale=1.0) for i in range(10) for j in range(4)]
    S.cell_array('cell.hair_cell', hc, 'cells', '털세포(고정섬모)', key='hair', lite=False)
    sup = [lib.trs((-32 + i * 8, -8 + j * 8, -2), scale=0.7) for i in range(9) for j in range(3)]
    S.cell_array('cell.cuboidal_epithelial', sup, 'cells', '지지세포', key='support', size=0.8)
    S.add('otolithic_membrane', B.slab('otolithic_membrane', 90, 40, 5, 18, 'zona', res=6), 'membrane', '평형모래막(젤리층)', 'otolithic membrane')
    oto = [lib.sphere(f'ot{i}', 1.2, loc=(rng.uniform(-42, 42), rng.uniform(-18, 18), 24.5), seg=6, rings=4, scale=(1.5, 1, 1)) for i in range(70)]
    S.add('otoliths', lib.join(oto, 'otoliths', 'bone'), 'membrane', '이석(탄산칼슘 과립)', 'otolith')
    nf = [lib.tube(f'vn{i}', lib.smooth_path([(-36 + i * 8, 0, -1), (-36 + i * 8, 0, -8), (0, 0, -16), (40, 0, -20)], 5), 0.6) for i in range(10)]
    S.add('vestibular_nerve', lib.join(nf, 'vestibular_nerve_fibers', 'axon'), 'nerve', '안뜰신경 섬유(→ 안뜰달팽이신경, 제8뇌신경)', 'vestibular nerve')
    S.anchor('tilt', '머리 기울임 → 평형모래막이 쳐짐 → 고정섬모 굽음', 'otolithic_membrane', (0, 0, 20), 'event')


# =====================================================================================
# 내분비 — 근거: 내분비생리 강의 p10–13(뇌하수체 구조·시상하부 영향·앞엽 세포), p19(뒤엽 호르몬)
# =====================================================================================
def pituitary(S):
    """시상하부–뇌하수체(단위 µm, 교육용 축소 — 실제 뇌하수체 크기와 다름). 근거: 내분비생리 강의 p10–13, p19.
    앞엽(선하수체) — 시상하부 방출호르몬: 1차 모세혈관 → 문맥 → 2차 모세혈관 → 앞엽 세포.
    뒤엽(신경하수체) — 시상하부 신경세포 축삭이 누두를 지나 내려와 ADH·옥시토신 분비. 중간엽."""
    rng = S.rng
    S.add('anterior_lobe', lib.sphere('anterior_lobe', 300, loc=(-170, 0, 0), seg=28, rings=16, scale=(1.0, 0.9, 0.8), material='gland'), 'lobes', '앞엽(전엽, 선하수체)', 'adenohypophysis')
    S.add('posterior_lobe', lib.sphere('posterior_lobe', 220, loc=(250, 0, 10), seg=24, rings=14, scale=(1.0, 0.9, 0.85), material='neuron'), 'lobes', '뒤엽(후엽, 신경하수체)', 'neurohypophysis')
    S.add('intermediate_lobe', lib.sphere('intermediate_lobe', 1, loc=(80, 0, 0), seg=16, rings=8, scale=(30, 200, 170), material='capsule'), 'lobes', '중간엽', 'pars intermedia')
    S.add('infundibulum', lib.cylinder('infundibulum', 60, 380, loc=(150, 0, 380), seg=20, r2=90, material='neuron'), 'lobes', '누두(뇌하수체줄기)', 'infundibulum')
    S.add('hypothalamus', lib.sphere('hypothalamus_floor', 1, loc=(80, 0, 640), seg=24, rings=10, scale=(520, 260, 90), material='neuron'), 'hypothalamus', '시상하부(바닥 일부)', 'hypothalamus')
    nuc = [lib.sphere(f'pvn{i}', 9, loc=(230 + rng.uniform(-40, 40), rng.uniform(-40, 40), 640 + rng.uniform(-20, 20)), seg=8, rings=5) for i in range(10)]
    S.add('neurosecretory_cells', lib.join(nuc, 'neurosecretory_cell_bodies', 'nucleus'), 'hypothalamus', '실방핵·시삭상핵 신경세포체(ADH·옥시토신 생산)', 'neurosecretory cell')
    axo = [lib.tube(f'hax{i}', lib.smooth_path([(230 + (i - 3) * 10, (i - 3) * 6, 630), (170 + (i - 3) * 6, (i - 3) * 4, 380), (250 + (i - 3) * 20, (i - 3) * 15, 60)], 6), 3) for i in range(7)]
    S.add('hypothalamo_hypophyseal_tract', lib.join(axo, 'hypothalamo_hypophyseal_tract', 'axon'), 'hypothalamus', '시상하부–뇌하수체 신경로(축삭 → 뒤엽)', 'hypothalamo-hypophyseal tract')
    S.add('primary_capillaries', _tube_net('primary_capillaries', rng, (110, 0, 560), 70, 6, 5, 'capillary'), 'portal', '1차 모세혈관(방출호르몬이 들어감)', 'primary capillary plexus')
    pv = [lib.tube(f'hpv{i}', lib.smooth_path([(90 + i * 20, -30 + i * 20, 520), (80 + i * 10, -20 + i * 10, 300), (-120 + i * 20, -40 + i * 20, 120)], 6), 6) for i in range(3)]
    S.add('portal_veins', lib.join(pv, 'hypophyseal_portal_veins', 'vein_wall'), 'portal', '시상하부–하수체 문맥(세정맥)', 'hypophyseal portal vein')
    S.add('secondary_capillaries', _tube_net('secondary_capillaries', rng, (-170, 0, 0), 230, 10, 5, 'capillary'), 'portal', '2차 모세혈관(앞엽 호르몬이 혈액으로)', 'secondary capillary plexus')
    pts = lib.sample_in_ellipsoid(rng, 140, (240, 220, 190), center=(-170, 0, 0))
    acid = [lib.trs(p, lib.rand_quat(rng), 0.9) for i, p in enumerate(pts) if i % 2 == 0]
    baso = [lib.trs(p, lib.rand_quat(rng), 0.9) for i, p in enumerate(pts) if i % 2 == 1]
    S.cell_array('cell.pituitary_acidophil', acid, 'cells', '앞엽 호산성세포(알파·엡실론: GH·PRL)', key='acidophil', keep=('granules',))
    S.cell_array('cell.pituitary_basophil', baso, 'cells', '앞엽 호염기성세포(베타·감마·델타: TSH·ACTH·FSH·LH)', key='basophil', keep=('granules',))
    S.anchor('releasing_hormone', '방출호르몬 → 1차 모세혈관', 'primary_capillaries', (110, 0, 560), 'secretion')
    S.anchor('anterior_release', '앞엽 호르몬(TSH·ACTH·GH·FSH·LH·PRL) → 혈액', 'secondary_capillaries', (-170, 0, 0), 'secretion')
    S.anchor('posterior_release', 'ADH·옥시토신 → 뒤엽 모세혈관', 'posterior_lobe', (250, 0, 10), 'secretion')


# =====================================================================================
# 손상 피부(정상 피부 모델과 별도) — 근거: 기본간호 상처간호 강의 p5(상처치유과정), p44–47(욕창 단계), 성인간호 피부 강의 p18–19, p24(화상 깊이)
# =====================================================================================
SKIN_LAYERS = (('epidermis', 60, 'epidermis'), ('dermis', 260, 'dermis'), ('hypodermis', 300, 'adipose'), ('fascia_muscle', 220, 'muscularis'), ('bone', 160, 'bone'))


def _skin_block(S, key, ko, x0, depth=0, layers=5, W=380, D=300, crater=None):
    """피부 층 덩어리 하나(위 = 표피, 교육용 두께). 앞쪽 절반만 만들어 잘린 면에 층이 보이게 한다(y 0 → D/2).
    depth: 손상 깊이(µm, 0 = 손상 없음). crater: 패인 반지름(잘린 면에서 반원으로 보임)."""
    total = sum(t for _, t, _ in SKIN_LAYERS[:layers])
    z = 0
    LKO = {'epidermis': '표피', 'dermis': '진피', 'hypodermis': '피하조직(지방)', 'fascia_muscle': '근막·근육', 'bone': '뼈(돌출 부위)'}
    for lk, th, mat in SKIN_LAYERS[:layers]:
        zt = total - z
        o = B.slab(f'{key}_{lk}', W, D / 2, th, zt - th, mat, res=14)
        o.location = (x0, D / 4, 0)
        lib.bake(o)
        if crater and depth > z:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            rr = crater * (1 - 0.35 * min(1.0, z / max(depth, 1)))
            kill = [f for f in bm.faces if Vector((f.calc_center_median().x - x0, f.calc_center_median().y, 0)).length < rr]
            bmesh.ops.delete(bm, geom=kill, context='FACES')
            bm.to_mesh(o.data)
            bm.free()
        S.add(f'{key}_{lk}', o, key, f'{ko}: {LKO[lk]}', lk)
        z += th
    return total


def pressure_injury_stages(S):
    """욕창(압력손상) 단계 비교 — 정상 피부 모델과 별도. 근거: 상처간호 강의 p44–47. 손상 모양·크기는 교육용 개념(임상 사진 아님).
    1단계(손상 없는 비창백성 홍반) · 2단계(진피 부분 손상·수포) · 3단계(피하지방·육아조직) · 4단계(근막·근육·뼈 노출) · 미분류(부육·가피가 덮음) · 심부조직 손상."""
    st = (('stage1', '1단계', 0), ('stage2', '2단계', 120), ('stage3', '3단계', 480), ('stage4', '4단계', 900), ('unstageable', '미분류', 600), ('dti', '심부조직 손상', 0))
    for i, (key, ko, depth) in enumerate(st):
        x0 = -1050 + i * 420
        top = _skin_block(S, key, ko, x0, depth, crater=(150 if depth else None))
        if key == 'stage1':
            S.add('stage1_erythema', lib.cylinder('stage1_nonblanchable_erythema', 130, 6, loc=(x0, 0, top + 2), seg=28, material='erythema'), key, '1단계: 눌러도 하얗게 되지 않는 홍반(피부 손상 없음)', 'erythema')
        if key == 'stage2':
            S.add('stage2_blister', lib.sphere('stage2_serous_blister', 70, loc=(x0, 0, top - 40), seg=18, rings=10, scale=(1, 1, 0.5), material='filtrate'), key, '2단계: 진피 부분 손상·장액 수포', 'blister')
        if key == 'stage3':
            S.add('stage3_granulation', lib.sphere('stage3_granulation_tissue', 110, loc=(x0, 0, top - 420), seg=18, rings=10, scale=(1, 1, 0.3), material='erythema'), key, '3단계: 피하지방 노출·육아조직', 'granulation tissue')
        if key == 'stage4':
            S.add('stage4_exposed', lib.sphere('stage4_exposed_bone_muscle', 90, loc=(x0, 0, top - 860), seg=18, rings=10, scale=(1, 1, 0.3), material='bone'), key, '4단계: 근막·근육·뼈 노출', 'exposed bone')
        if key == 'unstageable':
            S.add('unstageable_eschar', lib.cylinder('unstageable_slough_eschar', 140, 60, loc=(x0, 0, top - 30), seg=24, material='eschar'), key, '미분류: 부육·가피가 덮어 깊이 확인 불가', 'eschar')
        if key == 'dti':
            S.add('dti_discoloration', lib.sphere('dti_deep_purple_area', 150, loc=(x0, 0, top - 500), seg=18, rings=10, scale=(1, 1, 0.6), material='bruise'), key, '심부조직 손상: 온전한 피부 밑 적갈색·자주색 변색', 'deep tissue injury')
        S.anchor(f'{key}_label', f'욕창 {ko}', f'{key}_epidermis', (x0, 0, top + 20), 'label')


def burn_depth(S):
    """화상 깊이 비교 — 정상 피부와 별도. 근거: 성인간호 피부 강의 p18–19, p24. 손상 모양은 교육용 개념.
    1도(표피만, 발적) · 2도(표피 + 진피 부분, 수포) · 3도(피부 전층 → 신경 말단 손상으로 통증 감소)."""
    st = (('first', '1도 화상', 60), ('second', '2도 화상', 200), ('third', '3도 화상(전층)', 700))
    for i, (key, ko, depth) in enumerate(st):
        x0 = -450 + i * 450
        top = _skin_block(S, key, ko, x0, depth, layers=4, crater=(150 if key != 'first' else None))
        if key == 'first':
            S.add('first_redness', lib.cylinder('first_degree_redness', 140, 8, loc=(x0, 0, top + 2), seg=28, material='erythema'), key, '1도: 표피 손상·발적', 'erythema')
        if key == 'second':
            S.add('second_blister', lib.sphere('second_degree_blister', 80, loc=(x0, 0, top - 60), seg=18, rings=10, scale=(1, 1, 0.5), material='filtrate'), key, '2도: 표피·진피 부분 손상, 수포', 'blister')
        if key == 'third':
            S.add('third_eschar', lib.cylinder('third_degree_eschar', 140, 40, loc=(x0, 0, top - 650), seg=24, material='eschar'), key, '3도: 피부 전층 파괴(신경 말단 손상 → 통증 감소)', 'full-thickness burn')
        S.anchor(f'{key}_label', ko, f'{key}_epidermis', (x0, 0, top + 20), 'label')


def wound_healing_stages(S):
    """상처치유과정 3단계 — 정상 피부와 별도. 근거: 상처간호 강의 p5. 세포 수·크기는 교육용 배열(세포는 보이게 확대).
    ① 응고·염증기 ② 조직 형성기(섬유아세포·교원섬유·새 모세혈관 → 육아조직, 상피세포 이동) ③ 조직 성숙기(교원섬유 재배열, 상처 수축)."""
    rng = S.rng
    for i, (key, ko) in enumerate((('inflammation', '① 응고·염증기'), ('formation', '② 조직 형성기'), ('remodeling', '③ 조직 성숙기'))):
        x0 = -450 + i * 450
        top = _skin_block(S, key, ko, x0, 300, layers=3, crater=(150 if key != 'remodeling' else 70))
        if key == 'inflammation':
            S.add('clot', lib.sphere('fibrin_clot', 120, loc=(x0, 0, top - 120), seg=18, rings=10, scale=(1, 1, 0.8), material='fibrin'), key, '섬유소 응괴(출혈을 막음)', 'fibrin clot')
            S.cell_array('cell.platelet', [lib.trs(Vector((x0, 0, top - 120)) + Vector((rng.uniform(-90, 90), rng.uniform(-90, 90), rng.uniform(-60, 60)))) for _ in range(40)], key, '혈소판(응집, 보이게 확대)', key='platelets', size=4.0)
            S.cell_array('cell.neutrophil', [lib.trs(Vector((x0, 0, top - 200)) + Vector((rng.uniform(-110, 110), rng.uniform(-110, 110), rng.uniform(-40, 40)))) for _ in range(10)], key, '호중구(염증세포, 확대)', key='neutrophils', size=2.0)
            S.cell_array('cell.macrophage', [lib.trs(Vector((x0, 0, top - 220)) + Vector((rng.uniform(-110, 110), rng.uniform(-110, 110), rng.uniform(-40, 40)))) for _ in range(6)], key, '대식세포(손상조직·세균 제거, 확대)', key='macrophages', size=1.6)
        if key == 'formation':
            S.add('granulation', lib.sphere('granulation_tissue', 130, loc=(x0, 0, top - 140), seg=18, rings=10, scale=(1, 1, 0.8), material='erythema'), key, '육아조직', 'granulation tissue')
            S.cell_array('cell.fibroblast', [lib.trs(Vector((x0, 0, top - 140)) + Vector((rng.uniform(-100, 100), rng.uniform(-100, 100), rng.uniform(-70, 70))), lib.rand_quat(rng)) for _ in range(16)], key, '섬유아세포(교원섬유 생성, 확대)', key='fibroblasts', size=2.0)
            caps = [lib.tube(f'nc{k}', lib.smooth_path([(x0 - 120, -60 + k * 40, top - 260), (x0 + rng.uniform(-40, 40), -60 + k * 40, top - 120), (x0 + 120, -60 + k * 40, top - 40)], 6), 5) for k in range(4)]
            S.add('new_capillaries', lib.join(caps, 'new_capillaries', 'capillary'), key, '새 모세혈관', 'capillary')
            S.add('epithelial_migration', lib.cylinder('migrating_epithelium', 150, 14, loc=(x0, 0, top - 6), seg=24, material='epidermis'), key, '상피세포 이동(상처 표면 덮음)', 'epithelium')
        if key == 'remodeling':
            fib = [lib.tube(f'cf{k}', [(x0 - 70, -60 + k * 20, top - 150), (x0 + 70, -60 + k * 20, top - 150)], 3) for k in range(7)]
            S.add('collagen_realigned', lib.join(fib, 'collagen_realigned', 'collagen'), key, '재배열된 교원섬유(흉터)', 'collagen fibril')
            S.add('scar_contracted', lib.cylinder('contracted_scar', 70, 10, loc=(x0, 0, top - 4), seg=24, material='scar'), key, '수축한 흉터(인장강도 증가)', 'scar')
        S.anchor(f'{key}_label', ko, f'{key}_epidermis', (x0, 0, top + 20), 'label')
