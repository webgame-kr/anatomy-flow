# 해부학 Registry 검사 (STEP 05-A, 개발 도구 — 수업 범위 밖)
# 검사만 하고 고치지 않는다. 결과: content/anatomy/registry/coverage/validation.json (기술 오류 / 검토 목록 분리)
# 종료 코드: 기술 오류(ERROR)가 있으면 1
# 실행: python tools/anatomy/validate_registry.py
import glob
import json
import os
import re
import sys
from collections import defaultdict
from common import ROOT, REG, SYSTEMS, LEVELS, LATERALITY, MODEL_STATUS, REL_TYPES, FMA_RE, UBERON_RE, CL_RE, GO_RE, jdump, jload, TODAY, load_concepts


def main():
    dup = []
    seen = set()
    for f in sorted(glob.glob(os.path.join(REG, 'concepts', '*.json'))):
        for c in jload(f)['concepts']:
            if c['anatomical_id'] in seen:
                dup.append(c['anatomical_id'])
            seen.add(c['anatomical_id'])
    concepts = load_concepts()
    edges = jload(os.path.join(REG, 'relationships', 'edges.json'))['edges']
    manifest = jload(os.path.join(ROOT, 'content', 'assets', 'manifest.json'))
    assets = {a['asset_id']: a for a in manifest['assets']}
    errors = []     # 기술 오류: 데이터가 틀림
    reviews = []    # 의학적·내용 검토 필요: 데이터는 형식상 맞음
    E = lambda code, aid, msg: errors.append({'code': code, 'id': aid, 'message': msg})
    R = lambda code, aid, msg: reviews.append({'code': code, 'id': aid, 'message': msg})

    for d in dup:
        E('DUPLICATE_ID', d, '같은 anatomical_id가 두 번 이상 있다')
    for aid, c in concepts.items():
        if not re.match(r'^[a-z][a-z0-9_.]+$', aid):
            E('BAD_ID_FORMAT', aid, 'anatomical_id 형식(소문자·숫자·_·.)이 아니다')
        if c['fma_id'] and not FMA_RE.match(c['fma_id']):
            E('BAD_FMA_ID', aid, c['fma_id'])
        if c['uberon_id'] and not UBERON_RE.match(c['uberon_id']):
            E('BAD_UBERON_ID', aid, c['uberon_id'])
        ex = c.get('external_ids') or {}
        if ex.get('cl') and not CL_RE.match(ex['cl']):
            E('BAD_CL_ID', aid, ex['cl'])
        if ex.get('go') and not GO_RE.match(ex['go']):
            E('BAD_GO_ID', aid, ex['go'])
        for p in c['parent_ids'] + c['is_a_ids']:
            if p not in concepts:
                E('MISSING_PARENT', aid, p)
            if p == aid:
                E('SELF_REFERENCE', aid, '자기 자신을 상위로 가리킴')
        for ch in c['child_ids']:
            if ch not in concepts:
                E('MISSING_CHILD', aid, ch)
            elif aid not in concepts[ch]['parent_ids']:
                E('CHILD_NOT_RECIPROCAL', aid, ch)
        for s in c['anatomical_systems']:
            if s not in SYSTEMS:
                E('BAD_SYSTEM', aid, s)
        if c['anatomical_level'] not in LEVELS:
            E('BAD_LEVEL', aid, c['anatomical_level'])
        if c['laterality'] not in LATERALITY:
            E('BAD_LATERALITY', aid, c['laterality'])
        if c['model_status'] not in MODEL_STATUS:
            E('BAD_MODEL_STATUS', aid, c['model_status'])
        for a in c['asset_ids']:
            if a not in assets:
                E('MISSING_ASSET', aid, a)
            elif not os.path.exists(os.path.join(ROOT, assets[a]['url'])):
                E('MISSING_MODEL_FILE', aid, assets[a]['url'])
        if c['model_status'] in ('INTEGRATED', 'CONVERTED') and not c['asset_ids'] and 'integrated_via' not in (c.get('model_sources') or {}):
            E('STATUS_WITHOUT_ASSET', aid, f'{c["model_status"]}인데 자산이 없다')
        if not c['source_ids']:
            E('MISSING_SOURCE', aid, '출처 없음')
        # 좌우 일관성: 이름에 left/right가 있는데 반대 표시
        nm = (c['name_en'] or '').lower()
        if (nm.startswith('left ') and c['laterality'] == 'RIGHT') or (nm.startswith('right ') and c['laterality'] == 'LEFT'):
            E('LATERALITY_MISMATCH', aid, nm)
        for p in c['is_a_ids']:
            pl = concepts.get(p, {}).get('laterality')
            if c['laterality'] in ('LEFT', 'RIGHT') and pl in ('LEFT', 'RIGHT') and pl != c['laterality']:
                R('LATERALITY_PARENT_CONFLICT', aid, f'{c["laterality"]} ← 상위 {p} {pl}')
        # 성별 일관성
        for p in c['parent_ids']:
            ps = concepts.get(p, {}).get('sex_specificity')
            if ps in ('MALE', 'FEMALE') and c['sex_specificity'] in ('MALE', 'FEMALE') and ps != c['sex_specificity']:
                E('SEX_MISMATCH', aid, f'{c["sex_specificity"]} 부분인데 상위 {p}는 {ps}')
        # 검토 목록
        if c['name_ko'] and c['terminology_status'] == 'AI_DRAFT':
            R('KO_TERM_DRAFT', aid, f'{c["name_ko"]} — 강의·교재 확인 전 초안')
        if c['region_source'] == 'NAME_RULE':
            pass
        if (c.get('model_sources') or {}).get('integrated_via'):
            R('INTEGRATED_BY_ELEMENT_COVERAGE', aid, '구성 element가 다른 자산에 변환되어 INTEGRATED로 셌다. 실제 형태(예: 폐엽 = 기관지만)인지 확인')
        if len(c['anatomical_systems']) >= 4:
            R('MANY_SYSTEMS', aid, ','.join(c['anatomical_systems']))
    # 관계
    ids = set(concepts)
    graph = defaultdict(set)
    for e in edges:
        s, t, o, src = e
        if t not in REL_TYPES:
            E('BAD_RELATION_TYPE', s, t)
        if s not in ids or o not in ids:
            E('BAD_RELATION_REF', s, f'{t} → {o}')
        if s == o:
            E('SELF_RELATION', s, t)
        if t in ('IS_A', 'PART_OF'):
            graph[(t, s)].add(o)
    # IS_A / PART_OF 순환 (같은 유형 안에서)
    for t in ('IS_A', 'PART_OF'):
        adj = defaultdict(list)
        for (tt, s), os_ in graph.items():
            if tt == t:
                adj[s].extend(os_)
        color = {}
        cycles = 0
        for start in list(adj):
            if color.get(start):
                continue
            stack = [(start, iter(adj[start]))]
            color[start] = 1
            while stack:
                node, it = stack[-1]
                nxt = next(it, None)
                if nxt is None:
                    color[node] = 2
                    stack.pop()
                    continue
                if color.get(nxt) == 1:
                    cycles += 1
                    if cycles <= 20:
                        E(f'{t}_CYCLE', node, f'→ {nxt}')
                elif not color.get(nxt):
                    color[nxt] = 1
                    stack.append((nxt, iter(adj.get(nxt, []))))
    # 모델 매핑 중복 (같은 자산 노드가 두 개념에 직접 연결)
    node_owner = defaultdict(list)
    for aid, c in concepts.items():
        for n in c.get('asset_nodes') or []:
            if n['node'] and n['how'] == 'BP3D_PART_CONCEPT':
                node_owner[(n['asset_id'], n['node'])].append(aid)
    for k, v in node_owner.items():
        if len(v) > 1:
            E('DUPLICATE_MODEL_MAPPING', v[0], f'{k} → {v}')
    # 라이선스 미확인 자산
    for a in manifest['assets']:
        if not a.get('license') or 'UNKNOWN' in a['license'].upper():
            E('LICENSE_UNCONFIRMED_ASSET', a['asset_id'], a.get('license'))
    # 기존 학습 콘텐츠 ID 손상
    lesson_ids = set()
    for f in glob.glob(os.path.join(ROOT, 'content', 'lessons', '*', '*.json')):
        d = jload(f)
        for n in d.get('nodes', []):
            if n.get('anatomical_id'):
                lesson_ids.add(n['anatomical_id'])
    for s in jload(os.path.join(ROOT, 'content', 'anatomy', 'cardiovascular', 'structures.json'))['structures']:
        lesson_ids.add(s['anatomical_id'])
    legacy = jload(os.path.join(REG, 'mappings', 'legacy.json'))['items']
    migrated = {x['legacy_id']: x['anatomical_id'] for x in legacy}
    for lid in sorted(lesson_ids):
        if lid not in concepts and migrated.get(lid) not in concepts:
            E('CONTENT_ID_BROKEN', lid, '학습 콘텐츠·기존 레지스트리 ID가 Registry에 없고 이전 표에도 없다')
    for x in legacy:
        if not x['same_id']:
            R('LEGACY_ID_MERGED', x['legacy_id'], f'같은 FMA 개념 {x["anatomical_id"]}에 합쳐짐(기존 파일은 그대로)')
    summary = {'checked': TODAY, 'concepts': len(concepts), 'edges': len(edges), 'errors': len(errors), 'reviews': len(reviews),
               'error_codes': {}, 'review_codes': {}}
    for e in errors:
        summary['error_codes'][e['code']] = summary['error_codes'].get(e['code'], 0) + 1
    for r in reviews:
        summary['review_codes'][r['code']] = summary['review_codes'].get(r['code'], 0) + 1
    jdump(os.path.join(REG, 'coverage', 'validation.json'), {'note': '자동 수정하지 않는다. errors = 데이터 형식·참조 오류, reviews = 사람(전공자) 검토 목록.',
                                                            'summary': summary, 'errors': errors[:2000], 'reviews': reviews[:3000]}, compact=True)
    print(json.dumps(summary, ensure_ascii=False))
    return 1 if errors else 0


sys.exit(main())
