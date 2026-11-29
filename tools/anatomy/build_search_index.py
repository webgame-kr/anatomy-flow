# 해부학 검색 색인 만들기 (STEP 05-A, 개발 도구 — 수업 범위 밖)
# 출력: content/anatomy/registry/search-index/
#   meta.json             필드 이름, 계통별 조각 파일·크기·개수 (브라우저가 처음에 이것만 읽는다)
#   index-<계통>.json     [id, 한글, 한글 동의어, 영문, 영문 동의어·약어, FMA, UBERON, CL, 계통, 영역, 규모, 좌우, 성별, 모델 상태, 상위 id, 상위 영문]
# 계통별로 나눠 필요한 조각만 불러온다(전체를 처음에 한꺼번에 읽지 않음). 개념이 여러 계통이면 첫 계통 조각에만 넣는다(중복 없음).
# 실행: python tools/anatomy/build_search_index.py
import glob
import os
from common import REG, SYSTEMS, SYSTEM_KO, jdump, jload, load_concepts

FIELDS = ['id', 'ko', 'ko_alt', 'en', 'en_alt', 'fma', 'uberon', 'cl', 'systems', 'regions', 'level', 'lat', 'sex', 'model', 'parent', 'parent_en', 'assets']


def main():
    allc = load_concepts()
    shards = {}
    for c in allc.values():
        p = (c['parent_ids'] or c['is_a_ids'] or [None])[0]
        row = [c['anatomical_id'], c['name_ko'] or '', '|'.join(c['synonyms_ko'] + c['answer_synonyms_ko']), c['name_en'],
               '|'.join((c['synonyms_en'] + c['abbreviations'])[:12]), c['fma_id'] or '', c['uberon_id'] or '', (c['external_ids'] or {}).get('cl', ''),
               '|'.join(c['anatomical_systems']), '|'.join(c['anatomical_region']), c['anatomical_level'], c['laterality'], c['sex_specificity'],
               c['model_status'], p or '', allc[p]['name_en'] if p in allc else '', '|'.join(c['asset_ids'])]
        shards.setdefault(c['primary_system'], []).append(row)
    out_dir = os.path.join(REG, 'search-index')
    for old in glob.glob(os.path.join(out_dir, 'index-*.json')):
        os.remove(old)
    meta = {'fields': FIELDS, 'note': '계통별 조각. 검색 화면은 meta.json을 먼저 읽고, 고른 계통 조각만 불러온다.', 'shards': []}
    total = 0
    for s in SYSTEMS + ['unassigned']:
        rows = sorted(shards.get(s, []), key=lambda r: r[0])
        if not rows:
            continue
        size = jdump(os.path.join(out_dir, f'index-{s}.json'), {'system': s, 'rows': rows}, compact=True)
        meta['shards'].append({'system': s, 'name_ko': SYSTEM_KO.get(s, '계통 미지정'), 'file': f'index-{s}.json', 'count': len(rows), 'bytes': size})
        total += size
    meta['total_rows'] = sum(x['count'] for x in meta['shards'])
    meta['total_bytes'] = total
    jdump(os.path.join(out_dir, 'meta.json'), meta)
    print(f'검색 색인: {meta["total_rows"]}개 · 조각 {len(meta["shards"])}개 · {total} bytes')


main()
