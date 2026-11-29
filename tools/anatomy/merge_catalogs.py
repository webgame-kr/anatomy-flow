# 전신 해부학 Registry 만들기 (STEP 05-A, 개발 도구 — 수업 범위 밖)
# 입력: tools/out/anatomy/{bp3d,uberon,hra,z_anatomy}.json (import_*.py 결과), tools/anatomy/terms_ko.json,
#       기존 레지스트리(content/anatomy/cardiovascular/structures.json, regulation/prep-04c.json), 학습 콘텐츠, content/assets/manifest.json,
#       (있으면) references/nursing/analysis/_text/*.txt — 한글 용어가 강의 텍스트에 나오는지만 센다(원문을 옮기지 않음)
#       (있으면) references/nursing/analysis/PHYSIOLOGY_MECHANISM_DATABASE.json — 기전별 구조 용어·상태 변수·쪽 번호만 쓴다
# 출력: content/anatomy/registry/ (공개) — concepts/<계통>.json, relationships/edges.json, terminology/ko.json, mappings/*.json,
#       assets/asset_links.json, mechanisms/requirements.json, manifest.json
# 원칙
#   - 해부학 개념 ID(anatomical_id) ≠ 3D 자산 ID. 모델이 없어도 등록한다. 기존 ID(cv.*, reg.*)는 유지한다.
#   - FMA ↔ Uberon은 Uberon 공식 xref만. 하나의 FMA가 여러 Uberon에 걸리면 합치지 않고 후보로 남긴다.
#   - 외부 ID를 만들지 않는다. 새 내부 ID는 ana.<영문 슬러그>이고 mappings/id_map.json으로 고정한다(다시 실행해도 같다).
#   - 계통·영역·규모·좌우·성별은 근거(온톨로지 계층, 원본 이름 규칙)를 함께 적는다. 의학적 검토 전이다.
# 실행: python tools/anatomy/merge_catalogs.py
import glob
import json
import os
import re
from collections import defaultdict, deque
from common import (ROOT, OUT, REG, SYSTEMS, SYSTEM_KO, REGIONS, jdump, jload, slug, fma, laterality_from_name, TODAY, CONCEPT_DEFAULTS, compact_concept)

PRIVATE = os.path.join(ROOT, 'references', 'nursing', 'analysis')

# 계통 뿌리 (Uberon 라벨로 확인한 ID) + BodyParts3D 뿌리 (FMA)
SYSTEM_ROOTS = {
    'skeletal': ['UBERON:0001434', 'FMA:23881', 'FMA:5018'],
    'muscular': ['UBERON:0000383', 'FMA:5022'],
    'nervous': ['UBERON:0001016', 'UBERON:0001032', 'UBERON:0000020', 'FMA:7157'],
    'cardiovascular': ['UBERON:0004535', 'UBERON:0000178', 'FMA:7161'],
    'respiratory': ['UBERON:0001004', 'FMA:7158'],
    'digestive': ['UBERON:0001007', 'FMA:7152'],
    'urinary': ['UBERON:0001008', 'FMA:7159'],
    'endocrine': ['UBERON:0000949', 'FMA:9668'],
    'lymphatic_immune': ['UBERON:0002405', 'UBERON:0002465', 'UBERON:0002390'],
    'integumentary': ['UBERON:0002416', 'FMA:72979'],
    'reproductive': ['UBERON:0000990', 'UBERON:0000079', 'UBERON:0000474', 'FMA:7160'],
}
REGION_ROOTS = {
    'whole_body': ['UBERON:0000468'], 'head': ['UBERON:0000033'], 'face': ['UBERON:0001456'], 'neck': ['UBERON:0000974'],
    'chest': ['UBERON:0000915', 'UBERON:0001443'], 'abdomen': ['UBERON:0000916'], 'pelvis': ['UBERON:0002355'], 'back': ['UBERON:0001137'],
    'vertebral_column': ['UBERON:0001130'], 'shoulder': ['UBERON:0001467'], 'upper_arm': ['UBERON:0003822'], 'forearm': ['UBERON:0002386'],
    'hand': ['UBERON:0002398'], 'hip': ['UBERON:0001464'], 'thigh': ['UBERON:0000376'], 'lower_leg': ['UBERON:0003823'], 'foot': ['UBERON:0002387'],
}
# 이름 규칙 (계층으로 정하지 못할 때만, region_source=NAME_RULE)
REGION_WORDS = [('head', r'\b(cranial|skull|scalp|intracranial|cerebr|brain|eye|ear|tongue|tooth|teeth|nose|pituitary|lacrimal|parotid)'),
                ('face', r'\b(facial|orbit|nasal|oral|buccal|mandib|maxill)'),
                ('neck', r'\b(cervical|neck|carotid|jugular|thyroid|laryn)'),
                ('chest', r'\b(thoracic|thorax|pectoral|intercostal|mediastin|pulmonary|lung|heart|esophag|oesophag|trache|bronch|pleura|thymus)'),
                ('abdomen', r'\b(abdominal|abdomen|gastric|hepatic|renal|mesenteric|splenic|lumbar|stomach|intestin|colon|duoden|jejun|ileum|cecum|caecum|appendix|liver|pancrea|spleen|kidney|adrenal|gallbladder)'),
                ('pelvis', r'\b(pelvic|pelvis|sacral|gluteal|iliac|pudendal|perineal|urinary bladder|uter|ovar|prostat|rectum|vagin)'),
                ('upper_arm', r'\b(brachial|humer)'), ('forearm', r'\b(antebrachial|radial|ulnar)'), ('hand', r'\b(hand|digital|palmar|metacarp|carpal|finger|thumb)'),
                ('thigh', r'\b(femoral|femur|thigh)'), ('lower_leg', r'\b(tibial|fibular|popliteal|crural|sural|calf)'), ('foot', r'\b(foot|plantar|pedal|tarsal|metatars|toe)')]
LEVEL_ROOTS = [('TISSUE', 'UBERON:0000479'), ('ORGAN', 'UBERON:0000062'), ('ORGAN_PART', 'UBERON:0000064'), ('REGION', 'UBERON:0011676'),
               ('REGION', 'UBERON:0000475'), ('BODY', 'UBERON:0000467'), ('BODY', 'UBERON:0000468')]
FTU_LABELS = ['nephron', 'renal corpuscle', 'alveolus of lung', 'liver lobule', 'intestinal villus', 'islet of Langerhans', 'pancreatic islet',
              'renal glomerulus', 'glomerulus', 'intestinal crypt', 'thymus lobule', 'lymph node follicle', 'dermal papilla', 'crypt of Lieberkuhn of large intestine',
              'crypt of Lieberkuhn of small intestine', 'pancreatic acinus', 'bronchiole']
DEVELOPMENTAL_ROOTS = ['UBERON:0000922', 'UBERON:0002050', 'UBERON:0005423']
HRA_ORGAN_SYSTEM = {'heart': ['cardiovascular'], 'lung': ['respiratory'], 'kidney': ['urinary'], 'liver': ['digestive'], 'pancreas': ['digestive', 'endocrine'],
                    'allen-brain': ['nervous'], 'skin': ['integumentary'], 'small-intestine': ['digestive'], 'large-intestine': ['digestive'],
                    'spleen': ['lymphatic_immune'], 'bone-marrow': ['lymphatic_immune'], 'lymph-node': ['lymphatic_immune']}
CONCEPT_MODELS = {'nf-micro-alveolus': ['alveolus of lung'], 'nf-micro-tissue-capillary': ['capillary'], 'nf-micro-vessel-wall': ['blood vessel wall', 'wall of blood vessel']}


def main():
    bp = jload(os.path.join(OUT, 'bp3d.json'))
    ub = jload(os.path.join(OUT, 'uberon.json'))
    hra = jload(os.path.join(OUT, 'hra.json'))
    za = jload(os.path.join(OUT, 'z_anatomy.json'))
    terms = jload(os.path.join(ROOT, 'tools', 'anatomy', 'terms_ko.json'))['terms']
    idmap_path = os.path.join(REG, 'mappings', 'id_map.json')
    old_map = jload(idmap_path)['map'] if os.path.exists(idmap_path) else {}

    concepts = {}      # key(외부 키) → 레코드
    def new(key, name, source):
        c = concepts.get(key)
        if c:
            return c
        c = {'key': key, 'name_en': name, 'names': set([name]) if name else set(), 'synonyms_exact': set(), 'synonyms_other': set(), 'abbreviations': set(),
             'definition': '', 'fma_ids': set(), 'uberon_id': None, 'external_ids': {}, 'sources': set([source]), 'is_a': set(), 'part_of': set(),
             'rels': [], 'bp3d': None, 'notes': []}
        concepts[key] = c
        return c

    # ---------- Uberon (+ CL, GO) ----------
    fma_to_ub = defaultdict(set)
    for t in ub['terms']:
        if t['obsolete'] or t['never_in_human']:
            continue
        if t['id'].startswith('GO:') and t['namespace'] not in ('', 'cellular_component'):   # human-view의 GO는 namespace 줄이 없다(모두 세포 구성요소)
            continue
        c = new(t['id'], t['name'], 'uberon')
        if t['id'].startswith('UBERON:'):
            c['uberon_id'] = t['id']
        elif t['id'].startswith('CL:'):
            c['external_ids']['cl'] = t['id']
        else:
            c['external_ids']['go'] = t['id']
        c['definition'] = (t['def'] or '')[:220]
        for s, kind in t['synonyms']:
            (c['synonyms_exact'] if kind == 'EXACT' else c['synonyms_other']).add(s)
            if re.fullmatch(r'[A-Z][A-Z0-9]{1,5}', s):
                c['abbreviations'].add(s)
        c['is_a'].update(t['is_a'])
        for typ, o in t['relations']:
            if typ == 'PART_OF':
                c['part_of'].add(o)
            else:
                c['rels'].append([typ, o, 'uberon'])
        for f in t['fma_xrefs']:
            fma_to_ub[f].add(t['id'])
    # ---------- BodyParts3D (FMA) ----------
    ambiguous = []
    fma_key = {}
    for r in bp['concepts']:
        f = r['fma_id']
        ubs = sorted(fma_to_ub.get(f, []))
        if len(ubs) == 1 and ubs[0] in concepts:
            key = ubs[0]
        else:
            key = f
            if len(ubs) > 1:
                ambiguous.append({'fma': f, 'uberon_candidates': ubs, 'name': r['name']})
        c = new(key, r['name'], 'bp3d')
        c['sources'].add('bp3d')
        c['fma_ids'].add(f)
        c['names'].update(r['names'])
        c['bp3d'] = (c['bp3d'] or []) + [r]
        fma_key[f] = key
    for r in bp['concepts']:
        c = concepts[fma_key[r['fma_id']]]
        for tree, rel in (('isa', 'is_a'), ('partof', 'part_of')):
            for p in (r['trees'].get(tree) or {}).get('parents', []):
                if p in fma_key and fma_key[p] != c['key']:
                    c[rel].add(fma_key[p])
    # Uberon 쪽 FMA xref를 BodyParts3D에 없는 개념에도 기록 (공식 교차 참조)
    for f, ubs in fma_to_ub.items():
        if len(ubs) == 1:
            u = next(iter(ubs))
            if u in concepts:
                concepts[u]['fma_ids'].add(f)
    # ---------- HRA: Uberon에 없는 AS·CT 추가 ----------
    hra_links = {}
    hra_unmapped = {}
    for organ, d in hra['organs'].items():
        links = {'version': (d.get('lod_id') or '').rsplit('/', 1)[-1], 'license': d.get('license'), 'structures': [], 'cells': [],
                 'biomarker_genes': d['biomarker_genes'], 'biomarker_proteins': d['biomarker_proteins']}
        for s in d['structures']:
            if s['id'].startswith('UBERON:'):
                c = new(s['id'], s['label'], 'hra')
                c['sources'].add('hra')
                c['uberon_id'] = s['id']
                for p in s['parents']:
                    # ASCT+B 표의 상하 경로는 그 장기 안에서의 위치 맥락이다(예: 피부 표의 vessel → dermis).
                    # 일반 개념의 PART_OF로 쓰면 계통이 번진다 → LOCATED_IN(출처 hra)으로만 기록하고 추론에 쓰지 않는다
                    if p.startswith('UBERON:') and p != s['id']:
                        c['rels'].append(['LOCATED_IN', p, 'hra:' + organ])
                c.setdefault('hra_organs', set()).add(organ)
                links['structures'].append(s['id'])
            else:
                hra_unmapped[organ] = hra_unmapped.get(organ, 0) + 1
        for ce in d['cells']:
            if ce['id'].startswith('CL:'):
                c = new(ce['id'], ce['label'], 'hra')
                c['sources'].add('hra')
                c['external_ids']['cl'] = ce['id']
                c.setdefault('hra_organs', set()).add(organ)
                for s in ce['in_structures']:
                    if s.startswith('UBERON:'):
                        c['rels'].append(['LOCATED_IN', s, 'hra'])
                links['cells'].append(ce['id'])
            else:
                hra_unmapped[organ] = hra_unmapped.get(organ, 0) + 1
        hra_links[organ] = links
    hra_ref = defaultdict(list)
    for r in hra['reference_organs']:
        if r['uberon']:
            hra_ref[r['uberon']].append({'label': r['label'], 'sex': r['sex'], 'file': r['file'], 'license': r['license']})

    # ---------- 기존 프로젝트 레지스트리 (ID 유지) ----------
    legacy = []
    cv = jload(os.path.join(ROOT, 'content', 'anatomy', 'cardiovascular', 'structures.json'))['structures']
    for s in cv:
        f = fma(s['fma_id']) if s.get('fma_id') else None
        key = fma_key.get(f) or (next(iter(fma_to_ub[f])) if f and len(fma_to_ub.get(f, [])) == 1 else None)
        legacy.append({'legacy_id': s['anatomical_id'], 'fma_id': f, 'key': key, 'name_ko': s.get('name_ko'), 'aliases': s.get('aliases') or [],
                       'objects': s.get('objects') or [], 'asset_ids': s.get('asset_ids') or [], 'registry': 'content/anatomy/cardiovascular/structures.json'})
    prep = jload(os.path.join(ROOT, 'content', 'anatomy', 'regulation', 'prep-04c.json'))['structures']
    part_concept = {}
    for mp in glob.glob(os.path.join(ROOT, 'assets', '**', '*.meta.json'), recursive=True):
        m = jload(mp)
        for p in m.get('parts') or []:
            if p.get('concept_id'):
                part_concept[(m.get('asset_id'), p.get('id'))] = fma(p['concept_id'])
    for s in prep:
        aid, _, node = (s.get('model') or '').partition(':')
        f = part_concept.get((aid, node))
        key = fma_key.get(f) if f else None
        legacy.append({'legacy_id': s['id'], 'fma_id': f, 'key': key, 'name_ko': s.get('ko'), 'aliases': [], 'objects': [{'asset_id': aid, 'node': node}] if aid else [],
                       'asset_ids': [aid] if aid else [], 'registry': 'content/anatomy/regulation/prep-04c.json'})
    legacy_by_key = defaultdict(list)
    for L in legacy:
        if L['key']:
            legacy_by_key[L['key']].append(L)
        else:
            c = new('PROJECT:' + L['legacy_id'], L['legacy_id'], 'project')
            c['name_en'] = L['legacy_id']
            c['notes'].append('프로젝트 고유 묶음(외부 개념 ID 없음)')
            legacy_by_key['PROJECT:' + L['legacy_id']].append(L)
            L['key'] = 'PROJECT:' + L['legacy_id']

    # ---------- ID 부여 (고정) ----------
    used = set()
    idmap = {}
    for key, Ls in legacy_by_key.items():
        lid = sorted(Ls, key=lambda x: (x['registry'].endswith('prep-04c.json'), len(x['legacy_id'])))[0]['legacy_id']
        idmap[key] = lid
        used.add(lid)
    for key, aid in old_map.items():
        if key in concepts and key not in idmap and aid not in used:
            idmap[key] = aid
            used.add(aid)
    for key in sorted(concepts):
        if key in idmap:
            continue
        base = 'ana.' + slug(concepts[key]['name_en'] or key)
        aid = base if base not in used else base + '_' + re.sub(r'\D', '', key)
        while aid in used:
            aid += '_x'
        idmap[key] = aid
        used.add(aid)
    deprecated = {k: v for k, v in old_map.items() if k not in concepts}
    A = lambda key: idmap.get(key)

    # ---------- 그래프 (계통·영역·규모·발생 추론) ----------
    up = defaultdict(set)
    isa_up = defaultdict(set)
    for key, c in concepts.items():
        for p in c['is_a'] | c['part_of']:
            if p in concepts:
                up[key].add(p)
        for p in c['is_a']:
            if p in concepts:
                isa_up[key].add(p)
    memo = {}

    def ancestors(key, graph=up, cache=memo):
        if key in cache:
            return cache[key]
        seen = set()
        dq = deque(graph.get(key, ()))
        while dq:
            x = dq.popleft()
            if x in seen:
                continue
            seen.add(x)
            dq.extend(graph.get(x, ()))
        cache[key] = seen
        return seen
    isa_memo = {}
    label_key = {}
    for key, c in concepts.items():
        label_key.setdefault((c['name_en'] or '').lower(), key)
    ftu_keys = {label_key[l.lower()] for l in FTU_LABELS if l.lower() in label_key}
    label_key_all = defaultdict(list)
    for key, c in concepts.items():
        label_key_all[(c['name_en'] or '').lower()].append(key)

    # ---------- 이름 색인 (Z-Anatomy·용어 연결용, 정확히 같은 이름만) ----------
    name_index = defaultdict(set)
    for key, c in concepts.items():
        for n in c['names'] | c['synonyms_exact']:
            name_index[n.lower()].add(key)

    # ---------- 자산 연결 ----------
    manifest = jload(os.path.join(ROOT, 'content', 'assets', 'manifest.json'))
    deployed = {a['asset_id']: a for a in manifest['assets']}
    asset_links = defaultdict(list)       # asset_id → [{node, key}]
    concept_assets = defaultdict(list)    # key → [{asset_id, node, how}]
    for mp in glob.glob(os.path.join(ROOT, 'assets', '**', '*.meta.json'), recursive=True):
        m = jload(mp)
        aid = m.get('asset_id')
        if aid not in deployed:
            continue
        for p in m.get('parts') or []:
            f = fma(p.get('concept_id') or '')
            key = fma_key.get(f) if f else None
            if key:
                concept_assets[key].append({'asset_id': aid, 'node': p.get('id'), 'how': 'BP3D_PART_CONCEPT'})
                asset_links[aid].append({'node': p.get('id'), 'key': key})
        if aid and aid.startswith('za-'):
            for node in (m.get('glb') or {}).get('mesh_nodes', []):
                nm = node.replace('_', ' ')
                keys = sorted(name_index.get(nm.lower(), []))
                if keys:
                    concept_assets[keys[0]].append({'asset_id': aid, 'node': node, 'how': 'Z_ANATOMY_NODE_NAME'})
                    asset_links[aid].append({'node': node, 'key': keys[0]})
    for aid, labels in CONCEPT_MODELS.items():
        if aid in deployed:
            for l in labels:
                if l in label_key:
                    concept_assets[label_key[l]].append({'asset_id': aid, 'node': None, 'how': 'CONCEPT_MODEL'})
                    asset_links[aid].append({'node': None, 'key': label_key[l]})
                    break
    for key, Ls in legacy_by_key.items():
        for L in Ls:
            for o in L['objects']:
                if o.get('asset_id') in deployed and not any(x['asset_id'] == o['asset_id'] and x['node'] == o.get('node') for x in concept_assets[key]):
                    concept_assets[key].append({'asset_id': o['asset_id'], 'node': o.get('node'), 'how': 'LEGACY_REGISTRY'})
    # STEP 05-B: 전신 Atlas — 구조별로 선택 가능한 모델 노드(라이브러리 패키지)를 직접 연결한다
    atlas_path = os.path.join(ROOT, 'content', 'anatomy', 'atlas', 'structures.json')
    if os.path.exists(atlas_path):
        key_of = {v: k for k, v in idmap.items()}
        for st in jload(atlas_path)['structures']:
            if st.get('kind') != 'model':
                continue
            key = key_of.get(st.get('side_of') or st['anatomical_id'])
            if not key:
                continue
            for o in st['objects']:
                if o['asset_id'] in deployed and not any(x['asset_id'] == o['asset_id'] and x['node'] == o['node'] for x in concept_assets[key]):
                    concept_assets[key].append({'asset_id': o['asset_id'], 'node': o['node'], 'how': 'ATLAS_NODE'})
                    asset_links[o['asset_id']].append({'node': o['node'], 'key': key})
    # STEP 05-C: 미세 구조 라이브러리 — 모델 개념과 구성 요소 개념(CL·GO·Uberon)을 미세 자산 노드에 잇는다(절차 생성 개념 모델)
    micro_path = os.path.join(ROOT, 'content', 'anatomy', 'micro', 'catalog.json')
    if os.path.exists(micro_path):
        key_of = {v: k for k, v in idmap.items()}
        for e in jload(micro_path)['entries']:
            aid = e['asset_ids'][0]
            if aid not in deployed:
                continue
            how = 'MICRO_EXPERIMENTAL' if e['model_origin'] == 'EXPERIMENTAL_STRUCTURE' else 'MICRO_MODEL'
            pairs = [(e['registry_concept_id'], None)] + [(c['registry_concept_id'], (c['nodes'] or [None])[0]) for c in e['components']]
            for rid, node in pairs:
                key = key_of.get(rid) if rid else None
                if key and not any(x['asset_id'] == aid and x['node'] == node for x in concept_assets[key]):
                    concept_assets[key].append({'asset_id': aid, 'node': node, 'how': how})
                    asset_links[aid].append({'node': node, 'key': key})
    converted_elements = defaultdict(set)
    for r in bp['concepts']:
        for aid, node in r['converted_in']:
            if aid in deployed:
                for t in r['trees'].values():
                    pass
    for mp in glob.glob(os.path.join(ROOT, 'assets', '**', '*.meta.json'), recursive=True):
        m = jload(mp)
        if m.get('asset_id') in deployed and isinstance(m.get('element_file_ids'), dict):
            for fjs in m['element_file_ids'].values():
                for fj in fjs:
                    converted_elements[fj].add(m['asset_id'])

    # ---------- Z-Anatomy 이름 일치 후보 ----------
    za_links = []
    za_by_key = defaultdict(list)
    for o in za['objects']:
        if o['license_status'] != 'CC-BY-SA-4.0':
            continue
        b = o['base_name'].lower()
        cands = []
        if o['laterality']:
            w = 'left' if o['laterality'] == 'LEFT' else 'right'
            cands = sorted(name_index.get(f'{w} {b}', []))
        if not cands:
            cands = sorted(name_index.get(b, []))
        if cands:
            za_links.append({'object': o['name'], 'keys': cands[:3], 'how': 'NAME_MATCH_CANDIDATE'})
            for k in cands[:1]:
                za_by_key[k].append(o['name'])

    # ---------- 한글 용어 ----------
    ko = {}
    # 1차: 대표 라벨(name_en)이 정확히 같은 개념. 2차: 1차가 없을 때만 동의어·BodyParts3D 이름이 같은 개념 하나
    for t in terms:
        rec = lambda: {'ko': t['ko'], 'ko_alt': list(t.get('ko_alt', [])), 'latin': t.get('latin'),
                       'status': 'TEXTBOOK_TERM' if str(t.get('source', '')).startswith('TEXTBOOK_TERM') else 'AI_DRAFT', 'evidence': [t['source']] if t.get('source') else []}   # 05-C+ 교재·강의 그림에서 확인한 용어
        exact = [k for en in t['en'] for k in sorted(label_key_all.get(en.lower(), []))]
        if exact:
            for k in exact:
                ko.setdefault(k, rec())
            continue
        for en in t['en']:
            cand = sorted(name_index.get(en.lower(), []))
            if cand:
                ko.setdefault(cand[0], rec())
                break
    lesson_answers = defaultdict(set)
    for f in glob.glob(os.path.join(ROOT, 'content', 'lessons', '*', '*.json')):
        d = jload(f)
        for n in d.get('nodes', []):
            aid = n.get('anatomical_id')
            if aid:
                for a in n.get('accepted_answers', []):
                    lesson_answers[aid].add(a)
    for key, Ls in legacy_by_key.items():
        for L in Ls:
            if L['name_ko']:
                e = ko.setdefault(key, {'ko': L['name_ko'], 'ko_alt': [], 'latin': None, 'status': 'PROJECT_CONTENT', 'evidence': []})
                if e['status'] == 'AI_DRAFT':
                    if L['name_ko'] != e['ko'] and L['name_ko'] not in e['ko_alt']:
                        e['ko_alt'].append(L['name_ko'])
                    e['status'] = 'PROJECT_CONTENT'
                e['evidence'].append('기존 레지스트리 ' + L['legacy_id'])
                for a in L['aliases']:
                    if re.search(r'[가-힣]', a) and a != e['ko'] and a not in e['ko_alt']:
                        e['ko_alt'].append(a)
    # 강의 텍스트에 용어가 나오는지 (공개 파일에는 과목 분류와 횟수만)
    lecture_files = sorted(glob.glob(os.path.join(PRIVATE, '_text', '*.txt')))
    lecture_text = {}
    for p in lecture_files:
        try:
            lecture_text[os.path.basename(p).split('__')[0]] = lecture_text.get(os.path.basename(p).split('__')[0], '') + open(p, encoding='utf-8', errors='replace').read()
        except Exception:
            pass
    private_hits = []
    for key, e in ko.items():
        seen = {}
        for word in [e['ko']] + e['ko_alt']:
            if len(word) < 2:
                continue
            for subj, txt in lecture_text.items():
                n = txt.count(word)
                if n:
                    seen[subj] = seen.get(subj, 0) + n
                    private_hits.append({'concept': A(key), 'term': word, 'subject': subj, 'count': n})
        if seen:
            e['lecture_subjects'] = seen
            if e['status'] == 'AI_DRAFT':
                e['status'] = 'LECTURE_SEEN'
    # ---------- 기전 요구사항 (비공개 DB에서 용어·변수·쪽 번호만) ----------
    mech_path = os.path.join(PRIVATE, 'PHYSIOLOGY_MECHANISM_DATABASE.json')
    ko_index = []
    for key, e in ko.items():
        for w in [e['ko']] + e['ko_alt']:
            if len(w) >= 2:
                ko_index.append((w, key))
    ko_index.sort(key=lambda x: -len(x[0]))
    mechanisms = []
    related_mech = defaultdict(set)
    if os.path.exists(mech_path):
        for m in jload(mech_path)['mechanisms']:
            req = []
            for organ in m.get('organs', []):
                hits = []
                rest = organ
                for w, key in ko_index:
                    if w in rest:
                        hits.append(key)
                        rest = rest.replace(w, ' ')
                req.append({'term': organ, 'anatomical_ids': sorted({A(k) for k in hits}), 'resolution': 'AUTO_TERM_MATCH (검토 필요)' if hits else 'UNRESOLVED'})
                for k in hits:
                    related_mech[k].add(m['mechanism_id'])
            mechanisms.append({'mechanism_id': m['mechanism_id'], 'name_ko': m.get('name_ko'), 'system': m.get('system'), 'types': m.get('types', []),
                               'required_structures': req, 'state_variables': m.get('state_variables', []), 'references_pages': m.get('references', []),
                               'source': '강의자료 분석(references/, 비공개)에서 구조 용어·상태 변수·쪽 번호만 옮김. 원문 없음.'})

    # ---------- 개념 레코드 ----------
    sys_roots = {s: {r if not r.startswith('FMA:') else fma_key.get(r) for r in roots} - {None} for s, roots in SYSTEM_ROOTS.items()}
    reg_roots = {r: set(v) for r, v in REGION_ROOTS.items()}
    out = []
    for key, c in concepts.items():
        anc = ancestors(key)
        anc_isa = ancestors(key, isa_up, isa_memo)
        systems = [s for s in SYSTEMS if key in sys_roots[s] or anc & sys_roots[s]]
        system_source = 'ONTOLOGY_HIERARCHY' if systems else None
        if not systems and c.get('hra_organs') and key.startswith('CL:'):   # 세포 유형만 HRA 장기 표로 계통을 정한다
            systems = sorted({s for o in c['hra_organs'] for s in HRA_ORGAN_SYSTEM.get(o, [])}, key=SYSTEMS.index)
            system_source = 'HRA_ORGAN_TABLE' if systems else None
        # 전신(multicellular organism)은 모든 개념의 조상이라 영역 추론에서 뺀다 (전신 개념 자신만 whole_body)
        regions = [r for r in REGIONS if r != 'whole_body' and (key in reg_roots[r] or anc & reg_roots[r])]
        if key in reg_roots['whole_body']:
            regions = ['whole_body']
        region_source = 'ONTOLOGY_HIERARCHY' if regions else None
        if not regions:
            nm = (c['name_en'] or '').lower()
            regions = [r for r, pat in REGION_WORDS if re.search(pat, nm)]
            region_source = 'NAME_RULE' if regions else None
        # 규모
        if key.startswith('CL:'):
            level, level_source = 'CELL', 'CELL_ONTOLOGY'
        elif key.startswith('GO:'):
            molecular = re.search(r'(filament|microtubule|chromatin|ribosom|complex|chromosome)', (c['name_en'] or '').lower())
            level, level_source = ('MOLECULAR', 'GO + NAME_RULE (거대분자 집합체)') if molecular else ('ORGANELLE', 'GO_CELLULAR_COMPONENT')
        elif key in ftu_keys or anc_isa & ftu_keys:
            level, level_source = 'FUNCTIONAL_UNIT', 'FTU_LIST'
        else:
            level, level_source = 'UNKNOWN', None
            for lv, root in LEVEL_ROOTS:
                if key == root or root in anc_isa:
                    level, level_source = lv, 'UBERON_IS_A'
                    break
            if level == 'UNKNOWN' and c['bp3d']:
                isa_names = ' '.join(n for r in c['bp3d'] for p in (r['trees'].get('isa') or {}).get('parents', []) for n in [p])
                if fma_key.get('FMA:5018') in anc or fma_key.get('FMA:5022') in anc:
                    level, level_source = 'ORGAN', 'BP3D_IS_A (bone/muscle organ)'
        # 좌우
        lat = laterality_from_name(c['name_en'] or '')
        lat_source = 'NAME' if lat else None
        if not lat:
            if level in ('CELL', 'ORGANELLE', 'MOLECULAR', 'BODY'):
                lat, lat_source = 'NOT_APPLICABLE', 'LEVEL'
            else:
                lat, lat_source = 'UNKNOWN', None
        # 성별
        nm = (c['name_en'] or '').lower()
        if 'UBERON:0000079' in anc or key == 'UBERON:0000079' or nm.startswith('male '):
            sex = 'MALE'
        elif 'UBERON:0000474' in anc or key == 'UBERON:0000474' or nm.startswith('female '):
            sex = 'FEMALE'
        else:
            sex = 'UNSPECIFIED'
        dev = 'DEVELOPMENTAL' if (anc & set(DEVELOPMENTAL_ROOTS) or re.search(r'\b(embryonic|fetal|foetal|primordium|anlage)\b', nm)) else 'ADULT_OR_UNSPECIFIED'
        # 모델 상태
        assets = concept_assets.get(key, [])
        msrc = {}
        status = None
        els = sorted({e for r in (c['bp3d'] or []) for t in r['trees'].values() for e in t['elements']})
        if els:
            conv = sum(1 for e in els if converted_elements.get(e))
            msrc['bp3d'] = {'elements': len(els), 'converted_elements': conv}
        direct = [a for a in assets if a['how'] in ('BP3D_PART_CONCEPT', 'Z_ANATOMY_NODE_NAME', 'LEGACY_REGISTRY', 'ATLAS_NODE')]
        if direct:
            status = 'INTEGRATED'
        elif els and msrc['bp3d']['converted_elements'] >= 0.95 * len(els):
            status = 'INTEGRATED'
            msrc['integrated_via'] = 'ELEMENT_COVERAGE (구성 element의 95% 이상이 다른 자산에 변환됨)'
            # 그 element가 들어 있는 자산 (구조만 따로 선택할 수는 없음: 상위 구조 메시에 합쳐져 있을 수 있다)
            inside = sorted({a for e in els for a in converted_elements.get(e, ())})
            for a in inside:
                assets = assets + [{'asset_id': a, 'node': None, 'how': 'CONTAINED_IN_ASSET (따로 선택 불가일 수 있음)'}]
        elif any(a['how'] in ('CONCEPT_MODEL', 'MICRO_MODEL', 'MICRO_EXPERIMENTAL') for a in assets):
            status = 'CONCEPTUAL'
            if any(a['how'] in ('MICRO_MODEL', 'MICRO_EXPERIMENTAL') for a in assets):
                msrc['micro_model'] = sorted({a['asset_id'] for a in assets if a['how'].startswith('MICRO')})[:6]
        elif els:
            status = 'SOURCE_DOWNLOADED'
        elif za_by_key.get(key):
            status = 'SOURCE_DOWNLOADED'
        elif c.get('uberon_id') and hra_ref.get(c['uberon_id']):
            status = 'SOURCE_AVAILABLE'
        elif key.startswith(('UBERON:', 'FMA:')) or key.startswith('PROJECT:'):
            status = 'MISSING'
        else:
            status = 'UNKNOWN'
        if za_by_key.get(key):
            msrc['z_anatomy'] = za_by_key[key][:6]
        if c.get('uberon_id') and hra_ref.get(c['uberon_id']):
            msrc['hra_reference_organ'] = hra_ref[c['uberon_id']]
        if any(a['how'] == 'CONCEPT_MODEL' for a in assets) and status == 'INTEGRATED':
            msrc['concept_model'] = True
        k = ko.get(key)
        rec = {
            'anatomical_id': A(key),
            'name_ko': k['ko'] if k else None,
            'name_en': c['name_en'],
            'name_latin': k.get('latin') if k else None,
            'synonyms_ko': k['ko_alt'] if k else [],
            'synonyms_en': sorted((c['synonyms_exact'] | c['names']) - {c['name_en']})[:10],
            'synonyms_en_related': sorted(c['synonyms_other'])[:4],
            'answer_synonyms_ko': sorted(lesson_answers.get(A(key), [])),
            'abbreviations': sorted(c['abbreviations'])[:6],
            'fma_id': sorted(c['fma_ids'], key=lambda x: int(x.split(':')[1]))[0] if c['fma_ids'] else None,
            'fma_ids_all': sorted(c['fma_ids'], key=lambda x: int(x.split(':')[1])) if len(c['fma_ids']) > 1 else [],
            'uberon_id': c['uberon_id'],
            'external_ids': c['external_ids'],
            'definition_en': c['definition'] or None,
            'anatomical_systems': systems,
            'system_source': system_source,
            'anatomical_region': regions,
            'region_source': region_source,
            'anatomical_level': level,
            'level_source': level_source,
            'laterality': lat,
            'laterality_source': lat_source,
            'sex_specificity': sex,
            'developmental_stage': dev,
            'is_a_ids': sorted(filter(None, (A(p) for p in c['is_a'] if p in concepts))),
            'parent_ids': sorted(filter(None, (A(p) for p in c['part_of'] if p in concepts))),
            'child_ids': [],
            'asset_ids': sorted({a['asset_id'] for a in assets}),
            'asset_nodes': [{'asset_id': a['asset_id'], 'node': a['node'], 'how': a['how']} for a in assets][:12],
            'functional_unit_ids': [],
            'related_mechanisms': sorted(related_mech.get(key, [])),
            'source_ids': sorted(c['sources']) + ([f'hra:{o}' for o in sorted(c.get('hra_organs', []))]),
            'terminology_status': k['status'] if k else 'TRANSLATION_NEEDED',
            'model_status': status,
            'model_sources': msrc,
            'verification_status': 'STRUCTURE_IMPORTED (온톨로지·원본 목록 기반, 전문가 검토 전)',
            'notes': c['notes'],
            '_key': key,
        }
        out.append(rec)
    by_id = {r['anatomical_id']: r for r in out}
    for r in out:
        for p in r['parent_ids']:
            by_id[p]['child_ids'].append(r['anatomical_id'])
    # 자신은 모델이 없지만 하위 부분(PART_OF 자식)에 모델이 있는 구조 (상태는 바꾸지 않고 기록만)
    for r in out:
        if r['model_status'] not in ('INTEGRATED', 'CONVERTED', 'CONCEPTUAL'):
            n = sum(1 for c in r['child_ids'] if by_id[c]['model_status'] in ('INTEGRATED', 'CONVERTED'))
            if n:
                r['model_sources']['parts_with_models'] = n
    isa_kids = defaultdict(list)
    for r in out:
        for p in r['is_a_ids']:
            isa_kids[p].append(r)
    for r in out:
        if r['model_status'] not in ('INTEGRATED', 'CONVERTED', 'CONCEPTUAL'):
            sub = [k['anatomical_id'] for k in isa_kids.get(r['anatomical_id'], []) if k['model_status'] in ('INTEGRATED', 'CONVERTED')]
            if sub:   # 예: kidney(일반 개념) ← left kidney / right kidney 모델
                r['model_sources']['subtypes_with_models'] = sub[:8]
    for r in out:
        r['child_ids'].sort()
        if r['anatomical_level'] not in ('FUNCTIONAL_UNIT', 'CELL', 'ORGANELLE'):
            r['functional_unit_ids'] = sorted(c for c in r['child_ids'] if by_id[c]['anatomical_level'] == 'FUNCTIONAL_UNIT')
        # 좌우가 있는 하위 유형을 가진 일반 개념 → BILATERAL
    kids_isa = defaultdict(list)
    for r in out:
        for p in r['is_a_ids']:
            kids_isa[p].append(r)
    for r in out:
        if r['laterality'] == 'UNKNOWN':
            sides = {k['laterality'] for k in kids_isa.get(r['anatomical_id'], [])}
            if {'LEFT', 'RIGHT'} <= sides:
                r['laterality'], r['laterality_source'] = 'BILATERAL', 'HAS_LEFT_RIGHT_SUBTYPES'

    # ---------- 관계 ----------
    edges = []
    for r in out:
        key = r['_key']
        c = concepts[key]
        src = 'bp3d+uberon' if 'bp3d' in c['sources'] and 'uberon' in c['sources'] else ('bp3d' if 'bp3d' in c['sources'] else 'uberon')
        for p in c['is_a']:
            if A(p):
                edges.append([r['anatomical_id'], 'IS_A', A(p), src])
        for p in c['part_of']:
            if A(p):
                edges.append([r['anatomical_id'], 'PART_OF', A(p), src])
        for typ, o, s in c['rels']:
            if not A(o):
                continue
            if typ == 'SUPPLIES_INVERSE':          # A vessel_supplies_blood_to B  →  B SUPPLIED_BY A
                edges.append([A(o), 'SUPPLIED_BY', r['anatomical_id'], s])
            elif typ == 'DRAINS_INVERSE':
                edges.append([A(o), 'DRAINED_BY', r['anatomical_id'], s])
            elif typ == 'INNERVATES_INVERSE':
                edges.append([A(o), 'INNERVATED_BY', r['anatomical_id'], s])
            elif typ == 'CONTAINS_INVERSE':         # A surrounds B → A CONTAINS B (공간 포함, 혈류 방향 아님)
                edges.append([r['anatomical_id'], 'CONTAINS', A(o), s])
            else:
                edges.append([r['anatomical_id'], typ, A(o), s])
    seen = set()
    uniq = []
    for e in edges:
        t = tuple(e[:3])
        if t in seen:
            continue
        seen.add(t)
        uniq.append(e)
    edges = uniq
    rel_ids = defaultdict(list)
    for i, e in enumerate(edges):
        if e[1] not in ('IS_A', 'PART_OF'):
            rel_ids[e[0]].append(f'r{i}')
            rel_ids[e[2]].append(f'r{i}')
    for r in out:
        r['relationship_ids'] = rel_ids.get(r['anatomical_id'], [])[:12]

    # ---------- 쓰기 ----------
    for old in glob.glob(os.path.join(REG, 'concepts', '*.json')):
        os.remove(old)
    files = {}
    groups = defaultdict(list)
    for r in out:
        primary = r['anatomical_systems'][0] if r['anatomical_systems'] else 'unassigned'
        r['primary_system'] = primary
        groups[primary].append(r)
    for g, rows in groups.items():
        rows.sort(key=lambda x: x['anatomical_id'])
        clean = [compact_concept({k: v for k, v in x.items() if k != '_key'}) for x in rows]
        files[f'concepts/{g}.json'] = jdump(os.path.join(REG, 'concepts', f'{g}.json'), {
            'system': g, 'name_ko': SYSTEM_KO.get(g, '계통 미지정'), 'count': len(clean),
            'note': '기본값과 같은 필드는 생략했다. defaults를 먼저 채운 뒤 각 개념 필드를 덮어쓴다(tools/anatomy/common.py load_concepts).',
            'defaults': CONCEPT_DEFAULTS, 'concepts': clean}, compact=True)
    files['relationships/edges.json'] = jdump(os.path.join(REG, 'relationships', 'edges.json'),
                                              {'note': '[source, type, target, 출처]. IS_A(분류)와 PART_OF(부분)는 다르다. CONTAINS는 공간 포함이며 혈류·신경 이동 방향이 아니다. 위치 관계를 이동 경로로 바꾸지 않는다.',
                                               'types': sorted({e[1] for e in edges}), 'count': len(edges), 'edges': edges}, compact=True)
    files['terminology/ko.json'] = jdump(os.path.join(REG, 'terminology', 'ko.json'), {
        'note': '한글 용어. AI_DRAFT = Claude 초안(검토 전), LECTURE_SEEN = 강의 텍스트에 용어가 나옴(과목별 횟수만, 원문 없음), PROJECT_CONTENT = 기존 콘텐츠 사용. 학습 정답 허용은 answer_synonyms_ko(콘텐츠의 accepted_answers)만이다. 검색용 동의어를 정답으로 쓰지 않는다.',
        'terms': {A(k): v for k, v in ko.items()}}, compact=True)
    files['mappings/id_map.json'] = jdump(idmap_path, {'note': '외부 키(UBERON/FMA/CL/GO/PROJECT) → anatomical_id. 다시 만들 때 이 표를 먼저 쓴다(ID 고정).', 'map': idmap, 'deprecated': deprecated}, compact=True)
    files['mappings/fma_uberon.json'] = jdump(os.path.join(REG, 'mappings', 'fma_uberon.json'), {
        'note': 'Uberon 공식 xref(FMA:…)만 썼다. 이름 유사도로 잇지 않았다. 여러 Uberon에 걸린 FMA는 합치지 않고 후보로 남겼다.',
        'merged_bp3d_into_uberon': sum(1 for f, k in fma_key.items() if not k.startswith('FMA:')), 'bp3d_only': sum(1 for f, k in fma_key.items() if k.startswith('FMA:')),
        'ambiguous_candidates': ambiguous}, compact=True)
    files['mappings/hra.json'] = jdump(os.path.join(REG, 'mappings', 'hra.json'), {
        'note': 'HRA ASCT+B(CC BY 4.0). 바이오마커는 개수만 적는다(분자 모델이 있다는 뜻이 아님). 3D 참조 장기는 목록만 확인했고 GLB는 받지 않았다. HRA 좌표는 BodyParts3D와 다르다.',
        'organs': {o: {**v, 'structures': sorted(filter(None, map(A, v['structures']))), 'cells': sorted(filter(None, map(A, v['cells'])))} for o, v in hra_links.items()},
        'unmapped_rows_by_organ': hra_unmapped,
        'reference_organs': [{**r, 'anatomical_id': A(r['uberon']) if r['uberon'] in concepts else None} for r in hra['reference_organs']]}, compact=True)
    files['mappings/z_anatomy.json'] = jdump(os.path.join(REG, 'mappings', 'z_anatomy.json'), {
        'note': 'Z-Anatomy 객체 이름 → 개념 "후보"(이름 일치, 검증 아님). NC·출처 불명 객체는 제외. 좌표는 평행 이동 T 보정 필요.',
        'links': [{**x, 'anatomical_ids': [A(k) for k in x['keys']]} for x in za_links]}, compact=True)
    files['mappings/legacy.json'] = jdump(os.path.join(REG, 'mappings', 'legacy.json'), {
        'note': '기존 콘텐츠 ID 이전 표(Migration Map). 기존 ID는 그대로 anatomical_id로 유지된다.',
        'items': [{'legacy_id': L['legacy_id'], 'anatomical_id': A(L['key']), 'same_id': L['legacy_id'] == A(L['key']), 'fma_id': L['fma_id'], 'registry': L['registry']} for L in legacy]})
    files['assets/asset_links.json'] = jdump(os.path.join(REG, 'assets', 'asset_links.json'), {
        'note': '자산(GLB) 노드 → 해부학 개념. 한 자산이 여러 구조를, 한 구조가 여러 자산을 가질 수 있다. 자산 상세는 content/assets/manifest.json.',
        'links': {aid: [{'node': x['node'], 'anatomical_id': A(x['key'])} for x in v] for aid, v in asset_links.items()}})
    if mechanisms:
        files['mechanisms/requirements.json'] = jdump(os.path.join(REG, 'mechanisms', 'requirements.json'), {
            'note': '기전별 필요 구조(용어 자동 연결, 검토 필요)·상태 변수·강의 쪽 번호. 원문 문장은 옮기지 않았다.', 'mechanisms': mechanisms})
    if private_hits:
        jdump(os.path.join(PRIVATE, 'ANATOMY_LECTURE_TERM_HITS.json'), {'note': '비공개(references/). 강의 텍스트의 해부 용어 출현 횟수.', 'hits': private_hits})
    sources = {
        'bodyparts3d': {'version': bp['source'], 'license': bp['license'], 'license_url': bp['license_url'], 'download_url': bp['download_url'], 'zips': bp['zips'], 'concepts': bp['concept_count']},
        'uberon': {'version': ub['version'], 'url': ub['url'], 'license': ub['license'], 'license_url': ub['license_url'], 'sha256': ub['file_sha256'], 'bytes': ub['file_bytes'], 'downloaded': ub['downloaded'], 'terms': ub['term_count']},
        'fma': {'used': 'BodyParts3D의 FMA ID + Uberon 공식 FMA xref만. FMA 온톨로지 파일은 받지 않았다(BioPortal API 키 필요, 재배포 범위 확인 전).', 'url': 'https://bioportal.bioontology.org/ontologies/FMA/'},
        'hra': {'downloaded': hra['downloaded'], 'urls': hra['urls'], 'files_sha256': hra['files'], 'asctb': {o: {'version': v['version'], 'license': v['license']} for o, v in hra_links.items()},
                'reference_organs': len(hra['reference_organs'])},
        'z_anatomy': {'license': za['license'], 'zip_sha256': za['zip_sha256'], 'objects': len(za['objects'])},
        'terms_ko': {'file': 'tools/anatomy/terms_ko.json', 'status': 'Claude 초안(검토 전)'},
    }
    stats = {'concepts': len(out), 'by_primary_system': {g: len(v) for g, v in sorted(groups.items())}, 'edges': len(edges)}
    jdump(os.path.join(REG, 'manifest.json'), {
        'schema_version': 1, 'generated': TODAY, 'generated_by': 'tools/anatomy/merge_catalogs.py',
        'note': '전신 해부학 Registry. 등록 개념 수는 3D 모델 수와 다르다(model_status 참조). 의학적 검토 전.',
        'id_policy': 'anatomical_id는 내부 ID. 기존 콘텐츠 ID(cv.*, reg.*) 유지, 새 ID는 ana.<영문 슬러그>, mappings/id_map.json으로 고정. 외부 ID(FMA/UBERON/CL/GO)는 원본에 있는 것만.',
        'systems': [{'id': s, 'name_ko': SYSTEM_KO[s], 'file': f'concepts/{s}.json' if s in groups else None} for s in SYSTEMS] + [{'id': 'unassigned', 'name_ko': '계통 미지정', 'file': 'concepts/unassigned.json'}],
        'files': files, 'sources': sources, 'stats': stats})
    print(json.dumps(stats, ensure_ascii=False))
    print('legacy kept', sum(1 for L in legacy if L['legacy_id'] == A(L['key'])), '/', len(legacy), '· ambiguous FMA', len(ambiguous), '· ZA links', len(za_links), '· ko terms', len(ko), '· mechanisms', len(mechanisms))
    print('files', {k: v for k, v in files.items()})


main()
