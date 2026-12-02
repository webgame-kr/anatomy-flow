# STEP 08-B1: 미생물 개념 모형 대장 (개발 도구, 수업 범위 밖)
# 실행: python tools/content/pharm/make_microbe_manifest.py  → docs/development/MICROORGANISM_ASSET_MANIFEST.json
# 원본: tools/anatomy/micro/cell_specs.json(mic.*), tools/out/b05c/cells_report.json, docs/development/MICROORGANISM_REGISTRY.json
import datetime
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def jl(*p):
    return json.load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def main():
    specs = [c for c in jl('tools', 'anatomy', 'micro', 'cell_specs.json')['cells'] if c['id'].startswith('mic.')]
    rep = {r['id']: r for r in jl('tools', 'out', 'b05c', 'cells_report.json')['models'] if r['id'].startswith('mic.')}
    reg = jl('docs', 'development', 'MICROORGANISM_REGISTRY.json')['organisms']
    lessons = jl('content', 'lessons', 'index.json')
    les = lessons.get('lessons', lessons) if isinstance(lessons, dict) else lessons
    out = []
    for c in specs:
        r = rep.get(c['id'], {})
        used = sorted({l['id'] for l in les if isinstance(l, dict) and c['id'] in (l.get('models') or [])})
        out.append({
            'model_id': c['id'], 'name_ko': c['ko'], 'name_en': c['en'], 'archetype': c['arch'], 'parameters': c['p'],
            'asset': 'assets/anatomy/micro/cells/' + c['id'] + '.glb', 'file_size': r.get('file_size'), 'triangles': r.get('triangles'),
            'parts': [p['part'] for p in r.get('parts', [])], 'real_size_um': c['size_um'], 'scene_um_per_m': c.get('um_per_m'),
            'model_origin': 'PROCEDURAL_CONCEPTUAL', 'verification': 'COURSE_MATERIAL_CHECKED(구조 종류만) · EXPERT_REVIEW_PENDING',
            'basis': c.get('source_note'), 'features': c.get('features', []),
            'represents': 'CLASS(형태·염색 계열의 대표 개념). 특정 종을 재현하지 않는다.',
            'linked_organisms': sorted(o['organism_id'] for o in reg if o.get('model') == c['id']),
            'lessons': used,
            'license': 'CC-BY-4.0 (프로젝트 제작, 출처 표기)',
        })
    doc = {'generated_by': 'tools/content/pharm/make_microbe_manifest.py', 'date': datetime.date.today().isoformat(),
           'note': '세균·바이러스·진균 개념 모형. 형태·구조 종류만 강의자료(R.MI)와 맞췄다. 크기·두께·개수는 교육용 근사이며 실제 종의 비율이 아니다. 배양·실험 절차·병원성 강화·내성 유도와 무관하다.',
           'biosecurity': '구조 개념 학습용. 배양 조건·배지·실험 절차·유전자 조작 정보를 담지 않는다.',
           'not_modeled': ['나선균', '항산성 막대균(결핵균) 세포벽 성분', '세균 아포', '사상균(균사)', '원충·기생충', '바이러스별 실제 캡시드 대칭·크기'],
           'count': len(out), 'models': out}
    path = os.path.join(ROOT, 'docs', 'development', 'MICROORGANISM_ASSET_MANIFEST.json')
    json.dump(doc, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('microbe models', len(out), [(m['model_id'], len(m['linked_organisms']), m['lessons']) for m in out])


if __name__ == '__main__':
    main()
