# Anatomy Requirement Resolver (STEP 05-A, 개발 도구 — 수업 범위 밖)
# 기전(또는 직접 준 구조 목록)이 필요로 하는 구조·모델·관계·경로·애니메이션·상태 변수를 지금 데이터에서 조회한다.
# 자동으로 콘텐츠를 만들지 않는다. "등록돼 있는지, 무엇이 있고 무엇이 없는지"만 알려 준다.
# 사용
#   python tools/anatomy/resolve_requirements.py                       → 모든 기전 → content/anatomy/registry/coverage/requirements-report.json
#   python tools/anatomy/resolve_requirements.py cv.raas               → 한 기전 요약 출력
#   python tools/anatomy/resolve_requirements.py --ids ana.kidney,ana.liver --level ORGAN,FUNCTIONAL_UNIT
import glob
import json
import os
import sys
from common import ROOT, REG, jdump, jload, TODAY, load_concepts

# 강의 기전 ID → 지금 있는 학습 콘텐츠 ID
# 기전 DB의 상태 변수 이름 → 생리 모델(content/physiology/cardiovascular-model.json) 변수 ID (같은 뜻인 것만)
VAR_ALIAS = {'map': 'mean_arterial_pressure', 'hr': 'heart_rate', 'co': 'cardiac_output', 'sv': 'stroke_volume', 'svr': 'systemic_vascular_resistance',
             'tpr': 'systemic_vascular_resistance', 'renin': 'renin_activity', 'preload': 'preload', 'afterload': 'afterload', 'edv': 'end_diastolic_volume',
             'esv': 'end_systolic_volume', 'sbp': 'systolic_bp', 'dbp': 'diastolic_bp', 'sympathetic': 'sympathetic_activity', 'parasympathetic': 'parasympathetic_activity'}
LESSON_OF = {'cv.circulation': 'cv.blood_circulation', 'cv.cardiac_cycle': 'cv.cardiac_cycle', 'cv.cardiac_output': 'cv.hemodynamics',
             'cv.baroreceptor': 'cv.baroreflex', 'cv.raas': 'cv.raas'}


def load():
    allc = load_concepts()
    edges = jload(os.path.join(REG, 'relationships', 'edges.json'))['edges']
    paths = set()
    for f in [os.path.join(ROOT, 'content', 'anatomy', 'cardiovascular', 'paths.json'), os.path.join(ROOT, 'content', 'anatomy', 'cardiovascular', 'paths-branches.json')]:
        paths.update(p['path_id'] for p in jload(f).get('paths', []))
    anims = set()
    for f in glob.glob(os.path.join(ROOT, 'content', 'animations', '*.json')):
        d = jload(f)
        anims.update(a.get('animation_id') for a in d.get('animations', []) if a.get('animation_id'))
        paths.update(p['path_id'] for p in (d.get('motion') or {}).get('paths', []))
    model = jload(os.path.join(ROOT, 'content', 'physiology', 'cardiovascular-model.json'))
    variables = {v['variable_id'] for v in model.get('variables', [])}
    lessons = {x['id']: x for x in jload(os.path.join(ROOT, 'content', 'lessons', 'index.json')).get('lessons', [])} if os.path.exists(os.path.join(ROOT, 'content', 'lessons', 'index.json')) else {}
    return allc, edges, paths, anims, variables, lessons


def resolve(ids, levels, allc, edges):
    out = []
    idset = set(ids)
    rel_among = [e for e in edges if e[0] in idset and e[2] in idset]
    for i in ids:
        c = allc.get(i)
        if not c:
            out.append({'anatomical_id': i, 'registered': False})
            continue
        fu = c['functional_unit_ids']
        out.append({'anatomical_id': i, 'registered': True, 'name_ko': c['name_ko'], 'name_en': c['name_en'], 'level': c['anatomical_level'],
                    'model_status': c['model_status'], 'assets': c['asset_ids'], 'parts_with_models': (c['model_sources'] or {}).get('parts_with_models', 0),
                    'subtypes_with_models': (c['model_sources'] or {}).get('subtypes_with_models', []),
                    'needs_model': c['model_status'] not in ('INTEGRATED', 'CONVERTED', 'CONCEPTUAL') and not (c['model_sources'] or {}).get('subtypes_with_models'),
                    'functional_units': fu, 'functional_units_with_model': [f for f in fu if allc[f]['model_status'] in ('INTEGRATED', 'CONVERTED', 'CONCEPTUAL')],
                    'level_requested_missing': [lv for lv in levels if lv == 'FUNCTIONAL_UNIT' and not fu]})
    return out, rel_among


def main(argv):
    allc, edges, paths, anims, variables, lessons = load()
    if '--ids' in argv:
        ids = argv[argv.index('--ids') + 1].split(',')
        levels = argv[argv.index('--level') + 1].split(',') if '--level' in argv else []
        res, rel = resolve(ids, levels, allc, edges)
        print(json.dumps({'structures': res, 'relations_among_requested': rel}, ensure_ascii=False, indent=1))
        return 0
    reqs = jload(os.path.join(REG, 'mechanisms', 'requirements.json'))['mechanisms']
    report = []
    for m in reqs:
        ids = sorted({a for s in m['required_structures'] for a in s['anatomical_ids']})
        res, rel = resolve(ids, ['ORGAN', 'FUNCTIONAL_UNIT'], allc, edges)
        lesson_id = LESSON_OF.get(m['mechanism_id'])
        sv = [VAR_ALIAS.get(v, v) for v in m.get('state_variables', [])]
        report.append({
            'mechanism_id': m['mechanism_id'], 'name_ko': m['name_ko'], 'system': m['system'], 'types': m['types'],
            'lesson_content': lesson_id if lesson_id in lessons else None,
            'structures': res,
            'unresolved_terms': [s['term'] for s in m['required_structures'] if not s['anatomical_ids']],
            'models_available': sorted({a for r in res if r.get('registered') for a in r['assets']}),
            'models_needed': [r['anatomical_id'] for r in res if r.get('needs_model')],
            'relations_among_structures': len(rel),
            'relations_needed_note': '구조 사이 혈관 공급·신경 분포·연결 관계와 이동 경로는 STEP 05-D에서 만든다' if len(rel) < max(1, len(ids) - 1) else '',
            'state_variables': {'required': sv, 'in_physiology_model': [v for v in sv if v in variables], 'missing': [v for v in sv if v not in variables]},
            'paths_available': lesson_id is not None and lesson_id in lessons,
            'animations_note': '콘텐츠가 있는 기전은 기존 경로·애니메이션을 쓴다' if lesson_id in lessons else '경로·애니메이션 없음(새로 만들어야 함)',
            'unreviewed': ['구조 용어 자동 연결 ' + str(sum(1 for s in m['required_structures'] if s['anatomical_ids'])) + '건(검토 필요)'] + (['콘텐츠 없음: 의학적 기전 검토 필요'] if lesson_id not in lessons else []),
            'references_pages': m.get('references_pages', []),
        })
    jdump(os.path.join(REG, 'coverage', 'requirements-report.json'), {'generated': TODAY, 'note': '등록·모델·관계·상태 변수 조회 결과. 자동으로 콘텐츠를 만들지 않는다. 의학적 검토 전.',
                                                                     'path_count': len(paths), 'animation_count': len(anims), 'mechanisms': report})
    if len(argv) > 1 and not argv[1].startswith('--'):
        r = next((x for x in report if x['mechanism_id'] == argv[1]), None)
        print(json.dumps(r, ensure_ascii=False, indent=1) if r else f'없는 기전: {argv[1]}')
    else:
        for r in report:
            print(f'{r["mechanism_id"]:24s} 구조 {len(r["structures"]):2d} · 모델 필요 {len(r["models_needed"]):2d} · 미연결 용어 {len(r["unresolved_terms"])} · 상태변수 {len(r["state_variables"]["in_physiology_model"])}/{len(r["state_variables"]["required"])} · 콘텐츠 {r["lesson_content"] or "-"}')
    return 0


sys.exit(main(sys.argv))
