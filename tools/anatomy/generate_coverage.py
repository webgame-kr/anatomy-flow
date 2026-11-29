# 해부학 구축 현황 만들기 (STEP 05-A, 개발 도구 — 수업 범위 밖)
# 출력: content/anatomy/registry/coverage/coverage.json (Dashboard가 읽음)
#       docs/development/ANATOMY_MASTER_CATALOG.csv, docs/development/ANATOMY_COVERAGE_REPORT.md
# 원칙: 구조 수와 OBJ·GLB 파일 수를 같게 세지 않는다. 확보율마다 분모(기준 구조 목록)를 적는다. 100%를 "인체 전체 완성"의 뜻으로 쓰지 않는다.
# 실행: python tools/anatomy/generate_coverage.py
import csv
import glob
import os
from collections import Counter, defaultdict
from common import ROOT, REG, SYSTEMS, SYSTEM_KO, LEVELS, jdump, jload, TODAY, load_concepts

HAVE = ('INTEGRATED', 'CONVERTED')
SRC = ('SOURCE_AVAILABLE', 'SOURCE_DOWNLOADED', 'CONVERSION_PENDING', 'CONVERTED', 'INTEGRATED')
DOWN = ('SOURCE_DOWNLOADED', 'CONVERSION_PENDING', 'CONVERTED', 'INTEGRATED')


def rate(rows):
    n = len(rows)
    have = sum(1 for r in rows if r['model_status'] in HAVE)
    concept = sum(1 for r in rows if r['model_status'] == 'CONCEPTUAL')
    src = sum(1 for r in rows if r['model_status'] in SRC)
    return {'denominator': n, 'model_integrated': have, 'conceptual': concept, 'source_confirmed': src,
            'integrated_pct': round(100 * have / n, 1) if n else None, 'source_pct': round(100 * src / n, 1) if n else None}


def main():
    allc = load_concepts()
    rows = list(allc.values())
    edges = jload(os.path.join(REG, 'relationships', 'edges.json'))['edges']
    reqs = jload(os.path.join(REG, 'mechanisms', 'requirements.json'))['mechanisms'] if os.path.exists(os.path.join(REG, 'mechanisms', 'requirements.json')) else []
    terms = jload(os.path.join(ROOT, 'tools', 'anatomy', 'terms_ko.json'))['terms']
    core_names = {e.lower() for t in terms for e in t['en']}
    core = [r for r in rows if r['name_en'].lower() in core_names]
    mech_ids = {a for m in reqs for s in m['required_structures'] for a in s['anatomical_ids']}
    lecture = [r for r in rows if r['terminology_status'] == 'LECTURE_SEEN' or r['anatomical_id'] in mech_ids]
    adult = [r for r in rows if r['developmental_stage'] != 'DEVELOPMENTAL']
    micro = [r for r in adult if r['anatomical_level'] in ('TISSUE', 'FUNCTIONAL_UNIT', 'CELL', 'ORGANELLE', 'MOLECULAR')]
    ms = Counter(r['model_status'] for r in rows)
    per_sys = {}
    for s in SYSTEMS:
        members = [r for r in rows if s in r['anatomical_systems']]
        detail = [r for r in members if r['anatomical_level'] in ('ORGAN', 'ORGAN_PART') and r['developmental_stage'] != 'DEVELOPMENTAL']
        per_sys[s] = {'name_ko': SYSTEM_KO[s], 'members': len(members), 'primary': sum(1 for r in rows if r['primary_system'] == s),
                      'ko_named': sum(1 for r in members if r['name_ko']), 'model_status': dict(Counter(r['model_status'] for r in members)),
                      'organ_level_rate': rate(detail)}
    rel = Counter(e[1] for e in edges)
    term = Counter(r['terminology_status'] for r in rows)
    za_only = [r for r in rows if r['model_status'] == 'SOURCE_DOWNLOADED' and 'bp3d' not in r['model_sources'] and r['model_sources'].get('z_anatomy')]
    # STEP 05-B 변환 후보: 원본이 있고(BodyParts3D element 또는 Z-Anatomy 후보) 아직 엔진에 없는 구조
    cand = []
    for r in rows:
        if r['model_status'] not in ('SOURCE_DOWNLOADED', 'SOURCE_AVAILABLE'):
            continue
        if r['developmental_stage'] == 'DEVELOPMENTAL':
            continue
        score = 0
        why = []
        if r['anatomical_id'] in mech_ids:
            score += 3; why.append('강의 기전 필요 구조')
        if r['terminology_status'] == 'LECTURE_SEEN':
            score += 2; why.append('강의 용어')
        if r in core:
            score += 2; why.append('핵심 목록')
        if r['anatomical_level'] == 'ORGAN':
            score += 1; why.append('장기 수준')
        low = [s for s in r['anatomical_systems'] if (per_sys[s]['organ_level_rate']['integrated_pct'] or 0) < 10]
        if low:
            score += 1; why.append('확보율 낮은 계통')
        if score < 3:
            continue
        src = 'BodyParts3D' if 'bp3d' in r['model_sources'] else ('Z-Anatomy (이름 후보, CC BY-SA)' if r['model_sources'].get('z_anatomy') else ('HRA 3D 참조 장기 (미다운로드)' if r['model_sources'].get('hra_reference_organ') else '?'))
        cand.append({'anatomical_id': r['anatomical_id'], 'name_ko': r['name_ko'], 'name_en': r['name_en'], 'systems': r['anatomical_systems'],
                     'level': r['anatomical_level'], 'source': src, 'fma_id': r['fma_id'], 'score': score, 'why': why,
                     'bp3d_elements': (r['model_sources'].get('bp3d') or {}).get('elements')})
    cand.sort(key=lambda x: (-x['score'], x['name_en']))
    cov = {
        'generated': TODAY,
        'note': '구조(개념) 수와 모델 파일 수는 다르다. 확보율 = model_status가 INTEGRATED/CONVERTED인 개념 ÷ 분모. 분모는 항목마다 적었다. 100%는 그 목록 안에서의 비율이며 인체 전체 완성을 뜻하지 않는다.',
        'totals': {'concepts': len(rows), 'adult_or_unspecified': len(adult), 'developmental': len(rows) - len(adult),
                   'ko_named': sum(1 for r in rows if r['name_ko']), 'ko_confirmed': term.get('LECTURE_SEEN', 0) + term.get('PROJECT_CONTENT', 0),
                   'ko_draft': term.get('AI_DRAFT', 0), 'translation_needed': term.get('TRANSLATION_NEEDED', 0),
                   'source_confirmed': sum(ms.get(s, 0) for s in SRC), 'downloaded': sum(ms.get(s, 0) for s in DOWN),
                   'glb_converted': ms.get('CONVERTED', 0) + ms.get('INTEGRATED', 0), 'integrated': ms.get('INTEGRATED', 0),
                   'integrated_by_element_coverage': sum(1 for r in rows if (r.get('model_sources') or {}).get('integrated_via')),
                   'conceptual': ms.get('CONCEPTUAL', 0), 'missing': ms.get('MISSING', 0), 'unknown': ms.get('UNKNOWN', 0),
                   'source_license_needs_object_check': len(za_only), 'relationships': len(edges), 'expert_reviewed': 0,
                   'model_files_deployed': len(jload(os.path.join(ROOT, 'content', 'assets', 'manifest.json'))['assets'])},
        'model_status': dict(ms), 'terminology_status': dict(term), 'levels': dict(Counter(r['anatomical_level'] for r in rows)),
        'laterality': dict(Counter(r['laterality'] for r in rows)), 'sex': dict(Counter(r['sex_specificity'] for r in rows)),
        'relationships': dict(rel), 'systems': per_sys,
        'rates': {
            'core': {'definition': 'tools/anatomy/terms_ko.json 핵심 목록(Claude 작성, 계통별 대표 구조)에 이름이 연결된 개념', **rate(core)},
            'lecture': {'definition': '한글 용어가 강의 텍스트에 나오거나(LECTURE_SEEN) 강의 기전 요구 구조로 연결된 개념(자동 연결, 검토 필요)', **rate(lecture)},
            'micro': {'definition': '성인·일반 개념 중 규모가 TISSUE·FUNCTIONAL_UNIT·CELL·ORGANELLE·MOLECULAR', **rate(micro)},
            'organ_level_by_system': {s: per_sys[s]['organ_level_rate'] for s in SYSTEMS},
        },
        'step05b_candidates': cand[:150],
    }
    jdump(os.path.join(REG, 'coverage', 'coverage.json'), cov)
    # 마스터 카탈로그 CSV
    cols = ['anatomical_id', 'name_ko', 'name_en', 'synonyms_ko', 'fma_id', 'uberon_id', 'cl_id', 'systems', 'regions', 'level', 'laterality', 'sex',
            'developmental_stage', 'parent_ids', 'model_status', 'asset_ids', 'bp3d_elements', 'za_candidates', 'hra_reference', 'terminology_status', 'sources']
    path = os.path.join(ROOT, 'docs', 'development', 'ANATOMY_MASTER_CATALOG.csv')
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in sorted(rows, key=lambda x: (x['primary_system'], x['anatomical_id'])):
            m = r['model_sources'] or {}
            w.writerow([r['anatomical_id'], r['name_ko'] or '', r['name_en'], '|'.join(r['synonyms_ko']), r['fma_id'] or '', r['uberon_id'] or '',
                        (r['external_ids'] or {}).get('cl', ''), '|'.join(r['anatomical_systems']), '|'.join(r['anatomical_region']), r['anatomical_level'],
                        r['laterality'], r['sex_specificity'], r['developmental_stage'], '|'.join(r['parent_ids'][:5]), r['model_status'], '|'.join(r['asset_ids']),
                        (m.get('bp3d') or {}).get('elements', ''), len(m.get('z_anatomy') or []), len(m.get('hra_reference_organ') or []), r['terminology_status'],
                        '|'.join(r['source_ids'])])
    # 보고서
    t = cov['totals']
    L = ['# 전신 해부학 구축 현황 (ANATOMY_COVERAGE_REPORT)', '', f'- 생성: {TODAY} · `tools/anatomy/generate_coverage.py` (원자료 `content/anatomy/registry/coverage/coverage.json`)',
         '- **구조(개념) 수와 모델 파일 수는 다르다.** 확보율의 분모는 항목마다 적었다. 100%는 그 목록 안에서의 비율이며 인체 전체를 다 만들었다는 뜻이 아니다.',
         '- 모든 수치는 구조 데이터 검증(형식·참조)까지다. 전문가 의학 검토는 0건이다.', '',
         '## 전체', '', '| 항목 | 수 |', '|---|---|']
    labels = [('concepts', '등록 해부학 개념'), ('adult_or_unspecified', '성인·일반 개념'), ('developmental', '발생학적 개념(별도 표시)'), ('ko_named', '한글 이름 있음'),
              ('ko_confirmed', '한글 이름 확인(강의 텍스트·기존 콘텐츠)'), ('ko_draft', '한글 이름 초안(AI, 검토 전)'), ('translation_needed', '번역 필요'),
              ('source_confirmed', '원본 모델 확인(SOURCE_AVAILABLE 이상)'), ('downloaded', '원본 다운로드됨(SOURCE_DOWNLOADED 이상)'), ('glb_converted', 'GLB 변환됨(CONVERTED+INTEGRATED)'),
              ('integrated', '엔진 연결(INTEGRATED)'), ('integrated_by_element_coverage', '  └ 그중 구성 element 변환으로 센 것(검토 필요)'), ('conceptual', '교육용 개념 모델'),
              ('missing', '조사 후 모델 없음(MISSING)'), ('unknown', '모델 조사 안 함(UNKNOWN: 세포·세포 소기관)'), ('source_license_needs_object_check', 'Z-Anatomy 이름 후보만 있는 구조(객체별 출처 확인 필요)'),
              ('relationships', '관계 데이터'), ('expert_reviewed', '전문가 검토 완료'), ('model_files_deployed', '배포 중인 모델 파일(GLB)')]
    for k, lab in labels:
        L.append(f'| {lab} | {t[k]:,} |')
    L += ['', '## 확보율 (분모 명시)', '', '| 기준 | 분모 | 엔진 연결 | 확보율 | 원본 확인 | 원본 확인율 |', '|---|---|---|---|---|---|']
    for k in ('core', 'lecture', 'micro'):
        x = cov['rates'][k]
        L.append(f'| {x["definition"]} | {x["denominator"]:,} | {x["model_integrated"]:,} | {x["integrated_pct"]}% | {x["source_confirmed"]:,} | {x["source_pct"]}% |')
    L += ['', '## 계통별 (계통 소속은 여러 개일 수 있다 → 합이 전체보다 크다)', '',
          '| 계통 | 소속 개념 | 한글 이름 | 장기·장기 부분 분모 | 엔진 연결 | 확보율 | 원본 확인율 |', '|---|---|---|---|---|---|---|']
    for s in SYSTEMS:
        x = per_sys[s]
        o = x['organ_level_rate']
        L.append(f'| {x["name_ko"]} | {x["members"]:,} | {x["ko_named"]:,} | {o["denominator"]:,} | {o["model_integrated"]:,} | {o["integrated_pct"]}% | {o["source_pct"]}% |')
    L += ['', '## 규모별', '', '| 규모 | 개념 |', '|---|---|'] + [f'| {lv} | {cov["levels"].get(lv, 0):,} |' for lv in LEVELS]
    L += ['', '## 관계 유형', '', '| 유형 | 수 |', '|---|---|'] + [f'| {k} | {v:,} |' for k, v in sorted(rel.items(), key=lambda x: -x[1])]
    L += ['', '## STEP 05-B 변환 후보 (상위 40, 점수 = 강의 기전 3 + 강의 용어 2 + 핵심 목록 2 + 장기 1 + 확보율 낮은 계통 1)', '',
          '| 순위 | 구조 | 영문 | 계통 | 원본 | 점수 | 이유 |', '|---|---|---|---|---|---|---|']
    for i, x in enumerate(cand[:40], 1):
        L.append(f'| {i} | {x["name_ko"] or "-"} | {x["name_en"]} | {", ".join(SYSTEM_KO[s] for s in x["systems"])} | {x["source"]} | {x["score"]} | {", ".join(x["why"])} |')
    open(os.path.join(ROOT, 'docs', 'development', 'ANATOMY_COVERAGE_REPORT.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print({k: t[k] for k in ('concepts', 'integrated', 'downloaded', 'missing', 'ko_named')}, 'core', cov['rates']['core']['integrated_pct'], 'candidates', len(cand))


main()
