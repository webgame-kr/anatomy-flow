# STEP 05-C+: 교재·강의 대조 결과 → 의학적 근거 DB·감사 표·보고 문서 (개발 도구, 수업 범위 밖)
# 입력: tools/references/evidence_src.json(직접 작성한 대조 원본), references/nursing/analysis/index/catalog.json(있으면, 비공개 색인)
#       content/anatomy/micro/index.json, content/anatomy/registry 개념
# 출력(공개, 원문 없음 — 별칭·과목·쪽·그림·짧은 항목명만):
#   docs/development/{NURSING_REFERENCE_CATALOG.json, ANATOMY_TEXTBOOK_MAPPING.csv, ANATOMY_STRUCTURE_AUDIT.csv, MEDICAL_EVIDENCE_REGISTRY.json,
#                     PHYSIOLOGY_MECHANISM_AUDIT.csv, QUANTITATIVE_REFERENCE_REGISTRY.csv, TEXTBOOK_MODEL_COMPARISON.md, MEDICAL_CONTENT_GAPS.md, SOURCE_CONFLICT_REPORT.md}
#   content/anatomy/micro/evidence.json  (모델별 검증 상태 — Explorer 배지·카탈로그가 읽음)
#   content/anatomy/registry/coverage/textbook-validation.json (coverage.html)
# 출력(비공개, references/ 안): NURSING_REFERENCE_CATALOG.json(파일 이름·색인 집계 포함), NURSING_REFERENCE_INDEX.md에 05-C+ 절 추가
import csv
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOCS = os.path.join(ROOT, 'docs', 'development')
AN = os.path.join(ROOT, 'references', 'nursing', 'analysis')
SRC = json.load(open(os.path.join(ROOT, 'tools', 'references', 'evidence_src.json'), encoding='utf-8'))
STATUS_OF_TYPE = {'TEXTBOOK': 'TEXTBOOK_CHECKED', 'LECTURE': 'LECTURE_CHECKED', 'LECTURE_TRANSCRIPT': 'LECTURE_TRANSCRIPT_CHECKED'}
ORDER = ['NOT_REVIEWED', 'SOURCE_FOUND', 'TEXTBOOK_CHECKED', 'LECTURE_CHECKED', 'LECTURE_TRANSCRIPT_CHECKED', 'FIGURE_CHECKED', 'MORPHOLOGY_CHECKED',
         'QUANTITATIVE_REFERENCE_CHECKED', 'PHYSIOLOGY_CHECKED', 'GEOMETRY_CHECKED', 'CONFLICT_FOUND', 'SOURCE_INSUFFICIENT', 'EXPERT_REVIEW_PENDING', 'EXPERT_REVIEWED']


def ref_hash(rel):
    return 'ref.' + hashlib.sha1(rel.encode('utf-8')).hexdigest()[:10]


def jdump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def wcsv(path, header, rows):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    refs = SRC['refs']
    # 별칭 ↔ 파일 경로는 비공개 파일에만 있다(공개 원본에는 reference_id만)
    alias_path = os.path.join(AN, 'REF_ALIASES.json')
    private_alias = json.load(open(alias_path, encoding='utf-8'))['aliases'] if os.path.exists(alias_path) else {}
    for k, r in refs.items():
        r['file'] = (private_alias.get(k) or {}).get('file')
    idx_cat = None
    p = os.path.join(AN, 'index', 'catalog.json')
    if os.path.exists(p):
        idx_cat = json.load(open(p, encoding='utf-8'))
    micro = {m['id']: m for m in json.load(open(os.path.join(ROOT, 'content', 'anatomy', 'micro', 'index.json'), encoding='utf-8'))['models']}

    # 1) 자료 목록 — 공개본은 별칭·과목·상태만, 비공개본은 파일 이름·색인 집계까지
    pub_files, priv_files = [], []
    if idx_cat:
        used = {r['file']: k for k, r in refs.items()}
        seen_label = {}
        for f in idx_cat['files']:
            title = os.path.splitext(os.path.basename(f['file']))[0]
            alias = used.get(f['file'])
            pub = {'reference_id': f['ref_id'], 'alias': alias, 'subject': f['subject_ko'], 'source_type': (refs[alias]['source_type'] if alias else
                   ('TEXTBOOK_SCAN' if f['status'] == 'SCANNED_IMAGE_ONLY' else 'LECTURE_OR_MATERIAL')),
                   'label': refs[alias]['label'] if alias else None, 'pages': f['pages'], 'text_pages': f['text_pages'], 'image_pages': f['image_pages'],
                   'text_status': f['status'], 'duplicate': bool(f['duplicate_of']), 'read_in_05c_plus': bool(alias), 'issue': f['error']}
            pub_files.append(pub)
            priv_files.append({**pub, 'file': f['file'], 'size_mb': f['size_mb'], 'sha256': f['sha256'], 'duplicate_of': f['duplicate_of'], 'how_read': refs[alias]['how'] if alias else None})
    summary = {'files': len(pub_files), 'pages': sum(f['pages'] for f in pub_files), 'text_pages': sum(f['text_pages'] for f in pub_files),
               'scanned_image_only_files': sum(1 for f in pub_files if f['text_status'] == 'SCANNED_IMAGE_ONLY'),
               'unreadable_files': sum(1 for f in pub_files if f['text_status'] == 'UNREADABLE'), 'duplicate_files': sum(1 for f in pub_files if f['duplicate']),
               'read_in_detail': len(refs), 'transcripts_found': sum(1 for r in refs.values() if r['source_type'] == 'LECTURE_TRANSCRIPT')}
    jdump(os.path.join(DOCS, 'NURSING_REFERENCE_CATALOG.json'), {
        'note': '교재·강의자료 목록(공개본). 파일 이름·본문은 비공개 저장소(references/)에만 있다. 쪽 수와 텍스트 추출 상태만 적는다.',
        'summary': summary, 'aliases': {k: {'reference_id': r['reference_id'], 'label': r['label'], 'source_type': r['source_type'], 'subject': r['subject']} for k, r in refs.items()},
        'files': pub_files})
    if os.path.isdir(AN):
        jdump(os.path.join(AN, 'NURSING_REFERENCE_CATALOG.json'), {'note': '비공개 — 파일 이름·해시·읽은 방법 포함', 'summary': summary, 'files': priv_files})

    # 2) 용어 대응표
    wcsv(os.path.join(DOCS, 'ANATOMY_TEXTBOOK_MAPPING.csv'),
         ['textbook_or_lecture_term_ko', 'previous_model_term_ko', 'english', 'source_alias', 'reference_id', 'location', 'answer_synonym_policy'],
         [[t[0], t[1], t[2], t[3], refs[t[3]]['reference_id'], t[4], '검색 동의어로만 연결. 학습 정답 허용은 콘텐츠 accepted_answers에서 따로 정함'] for t in SRC['terms']])

    # 3) 구조 감사표
    rows = []
    for a in SRC['audit']:
        mid, item, alias, loc, finding, action, note = a
        r = refs.get(alias)
        rows.append([mid, item, finding, action, alias, r['reference_id'] if r else '', r['source_type'] if r else '', loc, note])
    wcsv(os.path.join(DOCS, 'ANATOMY_STRUCTURE_AUDIT.csv'),
         ['model_or_gap', 'checked_item', 'finding', 'action', 'source_alias', 'reference_id', 'source_type', 'page_or_figure', 'note'], rows)

    # 4) 정량 근거
    wcsv(os.path.join(DOCS, 'QUANTITATIVE_REFERENCE_REGISTRY.csv'),
         ['model_id', 'quantity', 'value', 'unit', 'condition', 'source_alias', 'reference_id', 'page_or_figure', 'use_in_model', 'visual_parameter_separate'],
         [[q[0], q[1], q[2], q[3], q[4], q[5], refs[q[5]]['reference_id'], q[6], q[7], '예 — 장면 배율(display_scale)은 실제 수치와 따로 관리'] for q in SRC['quant']])

    # 5) 기전 감사
    wcsv(os.path.join(DOCS, 'PHYSIOLOGY_MECHANISM_AUDIT.csv'),
         ['mechanism_or_scene', 'name_ko', 'source_alias', 'page_or_figure', 'status', 'finding'],
         [list(m) for m in SRC['mechanisms']])

    # 6) 모델별 검증 상태(근거가 있는 것만)
    per = {}
    for a in SRC['audit']:
        mid, item, alias, loc, finding, action, note = a
        if mid.startswith('(gap)'):
            continue
        e = per.setdefault(mid, {'checks': set(), 'evidence': [], 'unresolved': []})
        r = refs.get(alias)
        if r:
            e['checks'].add(STATUS_OF_TYPE[r['source_type']])
            if '그림' in loc:
                e['checks'].add('FIGURE_CHECKED')
            e['evidence'].append({'reference_id': r['reference_id'], 'alias': alias, 'source_type': r['source_type'], 'location': loc, 'checked_claim': item,
                                  'finding': finding, 'action': action})
        if finding == 'SOURCE_INSUFFICIENT':
            e['checks'].add('SOURCE_INSUFFICIENT')
            e['unresolved'].append(item + ' — 자료에 근거 없음')
        if action == 'NOT_FIXED':
            e['unresolved'].append(item + ' — 고치지 않음: ' + note)
    for q in SRC['quant']:
        if q[0] in per:
            per[q[0]]['checks'].add('QUANTITATIVE_REFERENCE_CHECKED')
    for c in SRC['conflicts']:
        if c[0] == 'C1':
            per.setdefault('fu.ovarian_follicles', {'checks': set(), 'evidence': [], 'unresolved': []})['checks'].add('CONFLICT_FOUND')
            per['fu.ovarian_follicles']['unresolved'].append('C1 난포 단계 용어 충돌 — 교수님 확인 필요')
    phys_map = {'MTB': 'fu.renal_corpuscle', 'MTC': 'fu.synapse', 'MTE': 'fu.villus', 'MTG': 'mem.plasma_membrane_transport'}
    for m in SRC['mechanisms']:
        if m[4] == 'PHYSIOLOGY_CHECKED' and m[0] in phys_map:
            per.setdefault(phys_map[m[0]], {'checks': set(), 'evidence': [], 'unresolved': []})['checks'].add('PHYSIOLOGY_CHECKED')
    evid = {}
    for mid, e in per.items():
        checks = sorted(e['checks'] | {'EXPERT_REVIEW_PENDING'}, key=ORDER.index)
        evid[mid] = {'verification_checks': checks, 'evidence': e['evidence'], 'unresolved_issues': e['unresolved'], 'last_reviewed': SRC['date'], 'reviewer': SRC['reviewer']}
    jdump(os.path.join(ROOT, 'content', 'anatomy', 'micro', 'evidence.json'), {
        'note': 'STEP 05-C+ 교재·강의 대조 결과(모델별). AI 자료 대조이며 전문가 검토가 아니다. 교재와 맞춰도 출처 분류(PROCEDURAL_CONCEPTUAL)는 바꾸지 않는다. MORPHOLOGY_CHECKED는 쓰지 않았다(2D 그림만으로 3D 형태를 확인하지 않음).',
        'states': ORDER, 'models': evid})

    # 7) 근거 레지스트리(요구서 11장 필드)
    entries = []
    n = 0
    for a in SRC['audit']:
        mid, item, alias, loc, finding, action, note = a
        r = refs.get(alias)
        n += 1
        reg_id = (micro.get(mid) or {}).get('registry_id')
        st = ('SOURCE_INSUFFICIENT' if finding == 'SOURCE_INSUFFICIENT' else STATUS_OF_TYPE[r['source_type']] if r else 'NOT_REVIEWED')
        entries.append({'evidence_id': f'ev.{n:04d}', 'reference_id': r['reference_id'] if r else None, 'anatomical_id': reg_id, 'model_id': mid,
                        'asset_id': ('micro-' + mid.replace('.', '-').replace('_', '-')) if mid in micro else None, 'mechanism_id': None,
                        'source_type': r['source_type'] if r else None, 'source_file': r['label'] if r else None, 'subject': r['subject'] if r else None,
                        'chapter': ('16장 소화계통' if alias == 'R.A16' else '19장 생식계통' if alias == 'R.A19' else None),
                        'page': loc if loc.startswith('p') else None, 'figure_number': loc if '그림' in loc else None,
                        'lecture_timestamp': ('80:51' if alias == 'R.ET' else None), 'checked_claim': item, 'finding': finding, 'action': action,
                        'quantitative_value': None, 'unit': None, 'verification_status': st, 'unresolved_issue': note if action in ('NOT_FIXED', 'NOT_MADE') or finding == 'SOURCE_INSUFFICIENT' else None,
                        'last_reviewed': SRC['date']})
    for q in SRC['quant']:
        n += 1
        r = refs[q[5]]
        entries.append({'evidence_id': f'ev.{n:04d}', 'reference_id': r['reference_id'], 'anatomical_id': (micro.get(q[0]) or {}).get('registry_id'), 'model_id': q[0],
                        'asset_id': None, 'mechanism_id': None, 'source_type': r['source_type'], 'source_file': r['label'], 'subject': r['subject'], 'chapter': None,
                        'page': q[6] if q[6].startswith('p') else None, 'figure_number': q[6] if '그림' in q[6] else None, 'lecture_timestamp': None,
                        'checked_claim': q[1], 'quantitative_value': q[2], 'unit': q[3], 'verification_status': 'QUANTITATIVE_REFERENCE_CHECKED', 'unresolved_issue': None,
                        'last_reviewed': SRC['date']})
    for m in SRC['mechanisms']:
        n += 1
        r = refs.get(m[2].split(' ')[0])
        entries.append({'evidence_id': f'ev.{n:04d}', 'reference_id': r['reference_id'] if r else None, 'anatomical_id': None, 'model_id': None, 'asset_id': None,
                        'mechanism_id': m[0], 'source_type': r['source_type'] if r else None, 'source_file': r['label'] if r else None, 'subject': r['subject'] if r else None,
                        'chapter': None, 'page': m[3], 'figure_number': m[3] if '그림' in m[3] else None, 'lecture_timestamp': None, 'checked_claim': m[1],
                        'quantitative_value': None, 'unit': None, 'verification_status': m[4], 'unresolved_issue': m[5] if m[4] != 'PHYSIOLOGY_CHECKED' else None,
                        'last_reviewed': SRC['date']})
    jdump(os.path.join(DOCS, 'MEDICAL_EVIDENCE_REGISTRY.json'), {
        'note': '의학적 근거 추적(공개본). checked_claim은 직접 쓴 짧은 항목명이다. 교재·강의 문장은 옮기지 않았다. 쪽은 PDF 쪽 번호. 실제로 열어 본 자료만 적었다. AI 대조이며 전문가 검토가 아니다.',
        'reviewer': SRC['reviewer'], 'states': ORDER, 'entries': entries})

    # 8) 충돌 보고서
    L = ['# 자료 간 충돌 보고서 (STEP 05-C+)', '', '서로 다른 자료가 다르게 설명하는 부분이다. 임의로 덮어쓰지 않고, 모델이 어느 쪽을 따랐는지 적는다. 원문은 옮기지 않는다.', '',
         '| ID | 주제 | 자료 A | 자료 A 위치·요지 | 자료 B | 자료 B 위치·요지 | 처리 |', '|---|---|---|---|---|---|---|']
    for c in SRC['conflicts']:
        la = refs.get(c[2], {}).get('label', c[2])
        lb = refs.get(c[4], {}).get('label', c[4])
        L.append(f'| {c[0]} | {c[1]} | {la} | {c[3]} | {lb} | {c[5]} | {c[6]} |')
    open(os.path.join(DOCS, 'SOURCE_CONFLICT_REPORT.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')

    # 9) 비교 문서·누락 문서
    by_model = {}
    for a in SRC['audit']:
        by_model.setdefault(a[0], []).append(a)
    C = ['# 교재·강의와 3D 모델 비교 (STEP 05-C+)', '', f'대조: {SRC["reviewer"]} · {SRC["date"]}', '',
         '- 각 줄은 교재·강의의 한 구조(또는 사실)를 모델과 비교한 결과다.',
         '- 결과 종류: MATCH(일치) · MISSING_IN_MODEL(모델에 없음) · WRONG_IN_MODEL(모델이 다름) · TERM_MISMATCH(용어 다름) · SOURCE_INSUFFICIENT(자료 근거 없음) · NEW_MODEL(자료 근거로 새로 만듦)',
         '- 조치: ADDED·FIXED는 실제로 GLB를 다시 만들어 Explorer에서 확인했다. NOT_FIXED·NOT_MADE는 고치지 않은 것이다.', '']
    for mid, rs in by_model.items():
        name = (micro.get(mid) or {}).get('ko', mid)
        C += [f'## {name} (`{mid}`)', '', '| 확인 항목 | 결과 | 조치 | 근거 | 메모 |', '|---|---|---|---|---|']
        for a in rs:
            r = refs.get(a[2])
            C.append(f"| {a[1]} | {a[4]} | {a[5]} | {(r['label'] if r else '-') + ' ' + a[3] if r else '-'} | {a[6]} |")
        C.append('')
    open(os.path.join(DOCS, 'TEXTBOOK_MODEL_COMPARISON.md'), 'w', encoding='utf-8').write('\n'.join(C) + '\n')
    G = ['# 의학 콘텐츠 누락·근거 부족 목록 (STEP 05-C+)', '', '자료로 확인하지 못했거나, 자료에는 있는데 모델·콘텐츠가 없는 항목이다. 근거 없이 임의로 만들지 않았다.', '',
         '## 1. 모델을 만들지 않은 항목', '', '| 항목 | 상태 | 근거 위치 | 메모 |', '|---|---|---|---|']
    for a in SRC['audit']:
        if a[5] in ('NOT_MADE', 'NOT_FIXED'):
            r = refs.get(a[2])
            G.append(f"| {a[0].replace('(gap) ', '')} {a[1] if not a[0].startswith('(gap)') else ''} | {a[4]} | {(r['label'] + ' ' + a[3]) if r else '-'} | {a[6]} |")
    G += ['', '## 2. 자료에 근거가 없어 외부 일반 지식으로 둔 부분(검토 필요)', '']
    G += [f"- `{a[0]}` {a[1]}: {a[6]}" for a in SRC['audit'] if a[4] == 'SOURCE_INSUFFICIENT' and not a[0].startswith('(gap)')]
    G += ['', '## 3. 기전: 자료에는 있으나 엔진 콘텐츠가 없는 것 / 자료가 없는 것', '', '| 기전 | 상태 | 근거 | 메모 |', '|---|---|---|---|']
    for m in SRC['mechanisms']:
        if m[4] != 'PHYSIOLOGY_CHECKED':
            G.append(f'| {m[1]} (`{m[0]}`) | {m[4]} | {m[2]} {m[3]} | {m[5]} |')
    G += ['', '## 4. 자료 자체의 문제', '']
    for f in pub_files:
        if f['text_status'] in ('SCANNED_IMAGE_ONLY', 'UNREADABLE') or f['issue']:
            G.append(f"- {f['subject']} 자료 {f['reference_id']}: {f['text_status']}, {f['pages']}쪽" + (f" — {f['issue']}" if f['issue'] else ''))
    G += ['- 해부 교재 16장 PDF 18쪽: 검은 이미지(깨짐)', '- 수업 녹음 전사본: 지정 폴더에서 찾지 못함. 시간 표시가 있는 정리본(내분비) 1개만 확인']
    open(os.path.join(DOCS, 'MEDICAL_CONTENT_GAPS.md'), 'w', encoding='utf-8').write('\n'.join(G) + '\n')

    # 10) 구현률(분모 명시) — coverage.html
    audited = {a[0] for a in SRC['audit'] if not a[0].startswith('(gap)')}
    textbook_terms = len({t[0] for t in SRC['terms'] if refs[t[3]]['source_type'] == 'TEXTBOOK'})
    lecture_terms = len({t[0] for t in SRC['terms'] if refs[t[3]]['source_type'] != 'TEXTBOOK'})
    items = [a for a in SRC['audit']]
    metrics = {
        'textbook_structures_identified': {'value': len({a[1] for a in items if a[2] in ('R.A16', 'R.A19')}), 'denominator_note': '이번에 대조한 교재 2개 장(16·19장)에서 모델과 비교한 구조 항목 수 — 교재 전체 구조 수가 아님'},
        'lecture_structures_identified': {'value': len({a[1] for a in items if refs.get(a[2], {}).get('source_type', '').startswith('LECTURE')}), 'denominator_note': '대조한 강의 9개에서 비교한 구조 항목 수'},
        'textbook_terms_mapped': {'value': textbook_terms + lecture_terms, 'denominator_note': '용어 대응표 행 수'},
        'registry_concepts': {'value': None, 'denominator_note': 'coverage 상단 Registry 수를 그대로 씀'},
        'micro_models': {'value': len(micro), 'denominator_note': '미세 모델 전체'},
        'models_compared_with_sources': {'value': len([m for m in audited if m in micro]), 'denominator': len(micro)},
        'models_figure_checked': {'value': sum(1 for e in evid.values() if 'FIGURE_CHECKED' in e['verification_checks']), 'denominator': len(micro)},
        'models_quantitative_checked': {'value': sum(1 for e in evid.values() if 'QUANTITATIVE_REFERENCE_CHECKED' in e['verification_checks']), 'denominator': len(micro)},
        'models_with_detail_structures_from_sources': {'value': len({a[0] for a in items if a[5] in ('ADDED', 'FIXED') and a[0] in micro}), 'denominator': len(micro)},
        'mechanisms_checked': {'value': sum(1 for m in SRC['mechanisms'] if m[4] == 'PHYSIOLOGY_CHECKED'), 'denominator': len(SRC['mechanisms'])},
        'mechanisms_engine_gap': {'value': sum(1 for m in SRC['mechanisms'] if m[4] == 'ENGINE_GAP'), 'denominator': len(SRC['mechanisms'])},
        'mechanisms_source_insufficient': {'value': sum(1 for m in SRC['mechanisms'] if m[4] == 'SOURCE_INSUFFICIENT'), 'denominator': len(SRC['mechanisms'])},
        'structures_source_insufficient': {'value': sum(1 for a in items if a[4] == 'SOURCE_INSUFFICIENT'), 'denominator': len(items)},
        'conflicts_found': {'value': len([c for c in SRC['conflicts'] if c[0] == 'C1']), 'denominator_note': '용어 차이(C2·C3)는 충돌에서 뺌'},
        'expert_reviewed': {'value': 0, 'denominator': len(micro)},
        'reference_files': summary,
    }
    jdump(os.path.join(ROOT, 'content', 'anatomy', 'registry', 'coverage', 'textbook-validation.json'), {'generated': SRC['date'], 'reviewer': SRC['reviewer'], 'metrics': metrics})
    print(json.dumps({k: (v['value'] if isinstance(v, dict) and 'value' in v else v) for k, v in metrics.items() if k != 'reference_files'}, ensure_ascii=False))
    print('files', summary)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
