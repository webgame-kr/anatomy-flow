# Z-Anatomy 객체 목록 가져오기 (STEP 05-A, 개발 도구 — 수업 범위 밖)
# 입력: tools/out/za_inventory.json (tools/blender/za_inventory.py가 Startup.blend에서 만든 목록, --disable-autoexec)
#       원본 raw-models/z-anatomy/Z-Anatomy.zip (Git 제외, CC BY-SA 4.0)
# 출력: tools/out/anatomy/z_anatomy.json — 메시·곡선 객체마다 이름, 기본 이름(좌우 표시 제거), 좌우, 계통(최상위 컬렉션), 정점·면 수, 수정자,
#       라이선스 판단(사용 가능 / NC 제외 / 출처 불명 제외)
# 원칙: Z-Anatomy 이름과 해부학 개념의 연결은 이름 일치 "후보"로만 적는다(검증 아님). 좌표는 BodyParts3D와 다르다(평행 이동 T).
# 실행: python tools/anatomy/import_z_anatomy.py
import os
import re
from common import ROOT, OUT, jdump, jload, TODAY

INV = os.path.join(ROOT, 'tools', 'out', 'za_inventory.json')
TOP = {'1: Skeletal system': 'skeletal', '2: Muscular insertions': 'muscular', '3: Joints': 'skeletal', '4: Muscular system': 'muscular',
       '5: Cardiovascular system': 'cardiovascular', '6: Lymphoid organs': 'lymphatic_immune', '7: Nervous system & Sense organs': 'nervous',
       '8: Visceral systems': None, '9: Regions of human body': None}
VISCERAL = {'Digestive system': 'digestive', 'Respiratory system': 'respiratory', 'Urinary system': 'urinary', 'Endocrine glands': 'endocrine',
            "Genital systems'": 'reproductive', 'Genital systems': 'reproductive', 'Lymphoid system': 'lymphatic_immune'}
# Readme에 적힌 조건: Inner Ear(University of Dundee, CC BY-NC-SA), Kidney(Lissie Cowley, CC BY-NC), "White matter"(출처·조건 불명)
NC_PATTERNS = [r'cochlea', r'vestibul', r'semicircular', r'utricle', r'saccule', r'^kidney\b', r'renal pelvis']
UNKNOWN_SRC = [r'white matter']


def base_name(n):
    n = n.strip()
    side = None
    m = re.match(r'^(.*)\.(l|r)$', n)
    if m:
        n, side = m.group(1), {'l': 'LEFT', 'r': 'RIGHT'}[m.group(2)]
    n = re.sub(r'\.(g|j|t|s|e|i|o)$', '', n)          # Z-Anatomy 보조 접미사(그룹·라벨 등)
    n = re.sub(r'\s*\([^)]*\)$', '', n).strip()      # "(X)" 같은 뒤 괄호
    return n, side


def main():
    inv = jload(INV)
    out = []
    for o in inv['objects']:
        if o['type'] not in ('MESH', 'CURVE'):
            continue
        name = o['name'].strip()
        if re.search(r'\.(j|g|t)$', name) or (o['type'] == 'MESH' and not o.get('faces')):
            continue                                   # 라벨 연결선·그룹 표시용 빈 메시
        cols = o.get('collections') or []
        system = None
        for c in cols:
            parts = c.split('/')
            if len(parts) >= 2 and parts[1] in TOP and TOP[parts[1]]:
                system = TOP[parts[1]]
            if len(parts) >= 4 and parts[1] == 'Bonus collection' and parts[2] == 'Visceral systems' and parts[3] in VISCERAL:
                system = VISCERAL[parts[3]]
            if 'Sense organs' in c and system is None:
                system = 'nervous'
        bn, side = base_name(name)
        low = name.lower()
        if any(re.search(p, low) for p in UNKNOWN_SRC):
            lic = 'EXCLUDED_UNKNOWN_SOURCE'
        elif any(re.search(p, low) for p in NC_PATTERNS):
            lic = 'EXCLUDED_NC_POSSIBLE'
        else:
            lic = 'CC-BY-SA-4.0'
        out.append({'name': name, 'base_name': bn, 'laterality': side, 'type': o['type'], 'system': system,
                    'verts': o.get('verts'), 'faces': o.get('faces'), 'modifiers': o.get('modifiers') or [], 'license_status': lic})
    doc = {'source': 'Z-Anatomy Startup.blend (Z-Anatomy.zip)', 'license': 'CC BY-SA 4.0 (object-level exceptions in Readme)',
           'zip_sha256': 'e029688545627bd0214b269e1063143abb580aad72b2c2445d6d8a9a0d9da736', 'indexed': TODAY,
           'coordinate_note': 'Z-Anatomy 좌표 = BodyParts3D + T(+0.0013, +0.0975, +0.0643) m (STEP 04-B+ 측정, Blender Z-up)', 'objects': out}
    size = jdump(os.path.join(OUT, 'z_anatomy.json'), doc, compact=True)
    by = {}
    for x in out:
        by[x['system']] = by.get(x['system'], 0) + 1
    lic = {}
    for x in out:
        lic[x['license_status']] = lic.get(x['license_status'], 0) + 1
    print(f'Z-Anatomy 객체 {len(out)} · 계통 {by} · 라이선스 {lic} · {size} bytes')


main()
