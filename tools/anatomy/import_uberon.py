# Uberon human-view 가져오기 (STEP 05-A, 개발 도구 — 수업 범위 밖)
# 입력(Git 제외): raw-data/uberon/human-view.obo — http://purl.obolibrary.org/obo/uberon/subsets/human-view.obo (CC BY 3.0)
# 출력: tools/out/anatomy/uberon.json — 용어(UBERON·CL·GO)마다 이름, 정의, 동의어(종류별), is_a, 관계, FMA 교차 참조, 사용 중지 여부
# 원칙: FMA ↔ Uberon은 Uberon의 공식 xref(FMA:…)만 쓴다. 이름이 비슷하다고 자동으로 잇지 않는다.
#       human-view는 인체에 해당하는 부분집합이다. 비인체 분류군 표시(never_in_taxon 사람)는 따로 적는다.
# 실행: python tools/anatomy/import_uberon.py
import os
import re
from common import ROOT, OUT, jdump, sha256, TODAY

SRC = os.path.join(ROOT, 'raw-data', 'uberon', 'human-view.obo')
URL = 'http://purl.obolibrary.org/obo/uberon/subsets/human-view.obo'
# OBO 관계 이름 → 프로젝트 관계 유형 (없는 것은 저장만 하고 쓰지 않음)
REL_MAP = {
    'part_of': 'PART_OF', 'has_part': 'HAS_PART', 'connected_to': 'CONNECTED_TO', 'connects': 'CONNECTED_TO', 'continuous_with': 'CONTINUOUS_WITH',
    'adjacent_to': 'ADJACENT_TO', 'located_in': 'LOCATED_IN', 'innervated_by': 'INNERVATED_BY', 'attaches_to': 'ATTACHES_TO',
    'has_muscle_insertion': 'ATTACHES_TO', 'has_muscle_origin': 'ATTACHES_TO', 'composed_primarily_of': 'COMPOSED_OF',
    'vessel_supplies_blood_to': 'SUPPLIES_INVERSE', 'vessel_drains_blood_from': 'DRAINS_INVERSE', 'innervates': 'INNERVATES_INVERSE',
    'surrounds': 'CONTAINS_INVERSE', 'tributary_of': 'CONNECTED_TO', 'branching_part_of': 'PART_OF',
}


def main():
    terms = []
    cur = None
    version = None
    gci_skipped = [0]
    for line in open(SRC, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('data-version:'):
            version = line.split(':', 1)[1].strip()
        if line.startswith('['):
            cur = {'syn': [], 'is_a': [], 'rel': [], 'xref': [], 'subset': []} if line == '[Term]' else None
            if cur is not None:
                terms.append(cur)
            continue
        if cur is None or not line:
            continue
        k, _, v = line.partition(': ')
        if k == 'id':
            cur['id'] = v
        elif k == 'name':
            cur['name'] = v
        elif k == 'def':
            m = re.match(r'"((?:[^"\\]|\\.)*)"', v)
            cur['def'] = m.group(1).replace('\\"', '"') if m else v
        elif k == 'synonym':
            m = re.match(r'"((?:[^"\\]|\\.)*)" (\w+)', v)
            if m:
                cur['syn'].append([m.group(1), m.group(2)])
        elif k == 'is_a':
            # 조건부 공리(GCI: {gci_relation=…, gci_filler=…})는 무조건 IS_A가 아니다 → 쓰지 않는다
            if 'gci_' in v:
                gci_skipped[0] += 1
                continue
            cur['is_a'].append(v.split(' ')[0])
        elif k == 'relationship':
            if 'gci_' in v:
                gci_skipped[0] += 1
                continue
            parts = v.split(' ')
            if len(parts) >= 2:
                cur['rel'].append([parts[0], parts[1]])
        elif k == 'xref':
            cur['xref'].append(v.split(' ')[0])
        elif k == 'subset':
            cur['subset'].append(v)
        elif k == 'is_obsolete' and v == 'true':
            cur['obsolete'] = True
        elif k == 'namespace':
            cur['namespace'] = v
    out = []
    for t in terms:
        if 'id' not in t:
            continue
        prefix = t['id'].split(':')[0]
        if prefix not in ('UBERON', 'CL', 'GO'):
            continue
        rels = [[REL_MAP[r], o] for r, o in t['rel'] if r in REL_MAP and o.split(':')[0] in ('UBERON', 'CL', 'GO')]
        never_human = any(r == 'never_in_taxon' and o == 'NCBITaxon:9606' for r, o in t['rel'])
        out.append({
            'id': t['id'], 'name': t.get('name', ''), 'def': t.get('def', ''), 'namespace': t.get('namespace', ''),
            'synonyms': t['syn'], 'is_a': [x for x in t['is_a'] if x.split(':')[0] in ('UBERON', 'CL', 'GO')], 'relations': rels,
            'fma_xrefs': sorted({x for x in t['xref'] if re.match(r'^FMA:\d+$', x)}), 'subsets': t['subset'],
            'obsolete': bool(t.get('obsolete')), 'never_in_human': never_human,
        })
    doc = {'source': 'Uberon human-view', 'url': URL, 'version': version, 'license': 'CC BY 3.0', 'license_url': 'https://creativecommons.org/licenses/by/3.0/',
           'file_sha256': sha256(SRC), 'file_bytes': os.path.getsize(SRC), 'downloaded': TODAY, 'term_count': len(out),
           'gci_axioms_skipped': gci_skipped[0], 'terms': out}
    size = jdump(os.path.join(OUT, 'uberon.json'), doc, compact=True)
    by = {}
    for t in out:
        by[t['id'].split(':')[0]] = by.get(t['id'].split(':')[0], 0) + 1
    fx = sum(1 for t in out if t['fma_xrefs'])
    multi = sum(1 for t in out if len(t['fma_xrefs']) > 1)
    print(f'Uberon {version}: 용어 {len(out)} {by}, FMA xref 있는 용어 {fx} (2개 이상 {multi}), 관계 {sum(len(t["relations"]) for t in out)} · {size} bytes')


main()
