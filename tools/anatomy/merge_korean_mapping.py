# 한글 용어 매핑 결과 병합 (STEP 06-C, 개발 도구 — 수업 범위 밖)
# 입력: 매핑 ZIP을 푼 폴더(기본 tools/out/b08/map, 비공개), Registry·Atlas 용어 데이터, 교재·강의 쪽 본문(비공개)
# 출력(비공개, Git 제외): raw-data/terminology-mapping/ko_candidates.json(후보), backup/, pair_evidence.json
# 출력(공개): content/anatomy/terminology/registry-terms.json(새로 확인된 이름만), docs/development/*(집계)
# 원칙: anatomical_id로만 잇는다. 기존 이름·상태·정답 별칭을 바꾸지 않는다. 후보는 REVIEW_ONLY다.
#       확정은 (1) 같은 쪽 안의 영어-한글 짝(영어 이름·정확 동의어 완전 일치 + 한글 완전 일치) 또는 (2) 같은 FMA·Uberon ID의 Wikidata 이름 일치뿐이다.
# 실행: python tools/anatomy/merge_korean_mapping.py [매핑 폴더]
import collections
import csv
import glob
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_terminology as mt  # noqa: E402

ROOT = mt.ROOT
P = mt.P
OUT = P('raw-data', 'terminology-mapping')
DOCS = mt.DOCS
PROTECT = ['anatomical_id', 'name_en', 'name_ko', 'ko_confirmed', 'name_latin', 'terminology_status', 'evidence_refs', 'ko_status_group']
ORDER = {'CONFIRMED_IN_INPUT': 0, 'ALIAS_CONFIRMED_IN_INPUT': 1, 'CANDIDATE_EXISTING': 2, 'CANDIDATE_CATALOG_MATCH': 3, 'CANDIDATE_NEW': 4, 'CONFLICT_HOLD': 5, 'UNRESOLVED': 6}
# 짝이 맞아도 확정하지 않는 것(직접 보고 뺀 까닭): 이름이 다른 개념까지 가리키거나 사람 어른의 구조 이름이 아니다
HOLD = {'ana.right_anterior_vena_cava': '동물 해부 이름(앞대정맥)', 'ana.lateral_commissure': '눈꺼풀 가쪽 맞교차로 나온 강의 용어라 개념 범위가 다를 수 있음', 'ana.pes_joint': '발목 관절 글과 짝지어짐', 'ana.calcareous_tooth': '비교해부 개념',
        'ana.musculature_of_body': '계통 이름과 근육 전체가 섞임', 'ana.outer_epithelium': '표피와 범위가 다름', 'ana.chordate_pharynx': '비교해부 개념', 'ana.hip': '부위 이름(엉덩이)과 관절이 섞임', 'ana.left_hip': '부위 이름과 관절이 섞임', 'ana.right_hip': '부위 이름과 관절이 섞임',
        'ana.caudal_pontine_reticular_nucleus': '직역 이름만 일치', 'ana.sac': '일반 낱말', 'ana.duct': '일반 낱말', 'ana.lobule': '일반 낱말', 'ana.cortex': '일반 낱말', 'ana.face': '', 'ana.nucleus': '세포핵·신경핵이 섞임'}
HOLD.pop('ana.face')
NONADULT = re.compile(r'\b(embryo|embryonic|fetal|primordium|blastema|anlage|arch \d|\dst arch|presumptive|future|mammalian|chordate|vertebrate|zebrafish|avian|rhombomere|somite|neural fold|bud|placode|mesenchyme)\b', re.I)


def jl(*a):
    return mt.jload(P(*a))


def rows_of(path):
    return list(csv.DictReader(open(path, encoding='utf-8-sig')))


sq = lambda x: re.sub(r'[\s·\-]', '', x or '')
strip_ko = lambda x: re.sub(r'^(왼쪽 |오른쪽 |왼|오른|좌측 |우측 )', '', x or '')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    src = sys.argv[1] if len(sys.argv) > 1 else P('tools', 'out', 'b08', 'map')
    master = rows_of(os.path.join(src, 'ANATOMY_MASTER_CATALOG_MAPPED.csv'))
    patch = json.load(open(os.path.join(src, 'ANATOMY_KO_MAPPING_PATCH.json'), encoding='utf-8'))
    # ---------- 1. ID 대조 ----------
    concepts = {}
    for f in glob.glob(P('content', 'anatomy', 'registry', 'concepts', '*.json')):
        d = mt.jload(f)
        for c in d['concepts']:
            concepts[c['anatomical_id']] = {**d['defaults'], **c}
    atlas = {s['anatomical_id']: s for s in jl('content', 'anatomy', 'atlas', 'structures.json')['structures']}
    TD = jl('content', 'anatomy', 'terminology', 'atlas-terms.json')
    terms = TD['terms']
    CF = set(TD['confirmed_statuses'])
    ids = [r['anatomical_id'] for r in master]
    reg = set(concepts) | set(atlas)
    rep = {'input_rows': len(ids), 'unique': len(set(ids)), 'missing_in_input': sorted(reg - set(ids)), 'unknown_in_input': sorted(set(ids) - reg)}
    by = {r['anatomical_id']: r for r in master}
    pbad = [p['anatomical_id'] for p in patch if p['anatomical_id'] not in by]
    guard = [p['anatomical_id'] for p in patch if p.get('apply_policy') != 'REVIEW_ONLY' or p.get('allow_auto_confirm') or p.get('allow_auto_answer_alias')]
    name_diff = [i for i in ids if i in reg and by[i]['name_en'] != (concepts[i]['name_en'] if i in concepts else atlas[i]['name_en'])]
    # 입력의 확정 표시명이 지금 데이터와 같은가(덮어쓰지 않고 대조만)
    conf_diff = [i for i in ids if by[i]['ko_confirmed'] == 'Y' and (terms.get(i) or {}).get('s') != by[i]['name_ko']]
    rep.update({'patch_unknown': pbad, 'guard_missing': guard, 'name_en_changed': name_diff, 'confirmed_name_changed': conf_diff})
    print('ID 대조', {k: (len(v) if isinstance(v, list) else v) for k, v in rep.items()})
    if rep['missing_in_input'] or rep['unknown_in_input'] or rep['unique'] != rep['input_rows'] or pbad or guard or name_diff:
        raise SystemExit('ID가 맞지 않아 병합하지 않음')
    # ---------- 2. 백업 ----------
    bk = os.path.join(OUT, 'backup')
    os.makedirs(bk, exist_ok=True)
    for p in (('content', 'anatomy', 'terminology', 'atlas-terms.json'), ('content', 'anatomy', 'registry', 'terminology', 'ko.json'), ('content', 'anatomy', 'registry', 'manifest.json')):
        dst = os.path.join(bk, p[-1])
        if not os.path.exists(dst):
            shutil.copy2(P(*p), dst)
    # ---------- 3. 후보 병합(비공개) ----------
    cand = {}
    for p in patch:
        cand[p['anatomical_id']] = {'name_ko_candidate': p['mapped_name_ko'] or '', 'synonyms_ko_candidate': [x.strip() for x in (p['mapped_synonyms_ko'] or '').split('|') if x.strip()],
                                    'mapping_confidence': p['mapping_confidence'], 'mapping_source': p['mapping_source'], 'mapping_note': p['mapping_note'], 'latin_reused': p['mapped_name_latin'] or '', 'apply_policy': 'REVIEW_ONLY'}
    # ---------- 4. 교재·강의 짝 ----------
    alias = {}
    ap = os.path.join(mt.PRIV, 'REF_ALIASES.json')
    if os.path.exists(ap):
        for a, v in mt.jload(ap)['aliases'].items():
            alias[v['file'].replace('/', '__')[:-4]] = a
    pages = mt.load_pages(alias)
    pair = collections.defaultdict(lambda: collections.defaultdict(list))
    for a, k, pg, t in pages:
        flat = re.sub(r'[ \t\r\n]+', ' ', t)
        for m in re.finditer(r"([A-Za-z][A-Za-z '\-]{2,50}?)\s*[\(（]\s*([가-힣][가-힣 ]{0,18}[가-힣]|[가-힣])\s*[\)）]", flat):
            pair[re.sub(r'\s+', ' ', m.group(1)).strip().lower()][m.group(2).replace(' ', '')].append((a, k, pg))
        for m in re.finditer(r"([가-힣]{1,14}(?: [가-힣]{1,8})?)\s*[\(（]\s*([A-Za-z][A-Za-z '\-]{2,50}?)\s*[\)）,]", flat):
            pair[re.sub(r'\s+', ' ', m.group(2)).strip().lower()][m.group(1).replace(' ', '')].append((a, k, pg))
    print('쪽', len(pages), '영한 짝(영어)', len(pair))
    W = jl('raw-data', 'wikidata', 'anatomy_terms.json')['rows']
    wx = collections.defaultdict(set)
    for q, r in W.items():
        for f in r.get('fma', []):
            wx['FMA:' + re.sub(r'\D', '', f)].add(q)
        for u in r.get('uberon', []):
            wx['UBERON:' + re.sub(r'\D', '', u).zfill(7)].add(q)
    result, evidence, other_names = {}, {}, {}
    for i in ids:
        r = by[i]
        if r['ko_confirmed'] == 'Y':
            continue
        c = concepts.get(i, {})
        conf = r['mapping_confidence']
        base = r['mapped_name_ko'] or r['name_ko']
        names = [x for x in [base, r['name_ko']] + [x.strip() for x in (r['mapped_synonyms_ko'] or '').split('|')] + [x.strip() for x in (r['synonyms_ko'] or '').split('|')] if x]
        mine = {}
        for n in names:
            mine.setdefault(sq(strip_ko(n)), n)
        en = [mt.strip_sides(x.lower()) for x in [r['name_en']] + (c.get('synonyms_en') or [])]
        ev = []
        books = collections.Counter()
        for e in dict.fromkeys(en):
            for k, hits in pair.get(e, {}).items():
                for h in hits:
                    books[(k, h[1])] += 1
                if k in mine:
                    ev += [(h, mine[k], e) for h in hits]
        own = [x for x in (r['fma_id'], r['uberon_id']) if x]
        wd = {n for x in own for q in wx.get(x, ()) for n in [W[q].get('ko')] + (W[q].get('ko_alt') or []) if n}
        ext = [n for k, n in mine.items() if k in {sq(strip_ko(x)) for x in wd}]
        st = []
        if any(h[1] == 'TEXTBOOK' for h, _, _ in ev):
            st.append('TEXTBOOK_CONFIRMED')
        if any(h[1] != 'TEXTBOOK' for h, _, _ in ev):
            st.append('LECTURE_CONFIRMED')
        if ext:
            st.append('EXTERNAL_REFERENCE_CONFIRMED')
        hold = conf == 'CONFLICT_HOLD' or i in HOLD or bool(NONADULT.search(r['name_en']))
        if st and not hold:
            seen = collections.Counter(n for _, n, _ in ev) or collections.Counter(ext)
            top = seen.most_common(1)[0][0]
            s_en = re.search(r'(left|right)', r['name_en'])
            if s_en:      # 좌우가 빠진 이름은 쓰지 않는다
                want = {'left': '왼', 'right': '오른'}[s_en.group(1)]
                same = [n for n in names if sq(strip_ko(n)) == sq(strip_ko(top)) and n.startswith(want)]
                if not same:
                    continue
                top = same[0]
            result[i] = {'name': top, 'status': st, 'refs': sorted({f'{h[0]} p{h[2]}' for h, _, _ in ev if str(h[0]).startswith('R.')})[:4], 'display_name_confirmed': sq(strip_ko(top)) == sq(strip_ko(base)), 'had': conf, 'has_3d': r['has_3d_model'] == 'Y'}
            evidence[i] = {'pairs': [f'{h[0]} p{h[2]} {e}={n}' for h, n, e in ev][:8], 'wikidata': ext}
        # 교재가 다른 한글을 쓰는 경우(후보와 다름): 검토 목록
        diff = [(k, n) for (k, kind), n in books.items() if kind == 'TEXTBOOK' and k not in mine]
        if diff and not ev:
            other_names[i] = sorted({k for k, _ in diff})[:4]
    # 이미 용어 DB에서 '다른 이름만 확인'된 것(86)은 새 확정으로 세지 않는다
    already = {i for i, t in terms.items() if set(t['st']) & CF}
    new = {i: v for i, v in result.items() if i not in already}
    cand_kind = collections.Counter(by[i]['mapping_confidence'] for i in new)
    for i, v in cand.items():
        v['verification'] = result.get(i, {}).get('status', [])
        if i in other_names:
            v['textbook_uses_other_name'] = True
    json.dump({'note': '비공개 후보(REVIEW_ONLY). 정답·공식 이름으로 자동 사용하지 않는다.', 'source': 'ANATOMY_KOREAN_MAPPING_RESULT 1차', 'count': len(cand), 'items': cand}, open(os.path.join(OUT, 'ko_candidates.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'note': '비공개 근거(쪽만, 문장 없음)', 'evidence': evidence, 'textbook_other_names': other_names}, open(os.path.join(OUT, 'pair_evidence.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    # ---------- 5. 공개: 새로 확인된 이름만 ----------
    pub = {}
    for i, v in sorted(new.items()):
        c = concepts.get(i) or atlas[i]
        pub[i] = {'en': c['name_en'], 'cf': [v['name']], 'st': v['status'], 'src': v['refs'] or (['Wikidata OWN_ID'] if 'EXTERNAL_REFERENCE_CONFIRMED' in v['status'] else ['수업 자료(공개 별칭 없음)']), 'side_by_rule': bool(re.search(r'\b(left|right)\b', c['name_en'])), 'expert_reviewed': False}
    stats = {'input': len(ids), 'registry': sum(r['record_scope'] == 'REGISTRY' for r in master), 'atlas_only': sum(r['record_scope'] == 'ATLAS_ONLY' for r in master), 'by_confidence': dict(collections.Counter(r['mapping_confidence'] for r in master)),
             'confirmed_before': sum(r['ko_confirmed'] == 'Y' for r in master), 'protected_changed': 0, 'candidates_merged_private': len(cand), 'candidate_names': sum(bool(v['name_ko_candidate']) for v in cand.values()),
             'newly_verified': len(new), 'newly_verified_by_input_kind': dict(cand_kind), 'newly_verified_from_chatgpt_new': cand_kind.get('CANDIDATE_NEW', 0), 'newly_verified_with_3d': sum(v['has_3d'] for v in new.values()),
             'newly_verified_display_name': sum(v['display_name_confirmed'] for v in new.values()), 'alias_rows_with_pair': sum(1 for i in result if i in already), 'conflict_hold': 24, 'held_by_review': sum(1 for x in HOLD if x in by), 'textbook_other_name': len(other_names),
             'expert_reviewed': 0, 'pages_scanned': len(pages), 'latin_new': 0, 'latin_reused_external': sum(bool(v['latin_reused']) for v in cand.values())}
    json.dump({'version': 1, 'generated_by': 'tools/anatomy/merge_korean_mapping.py', 'note': '교재·강의의 영한 짝 또는 같은 ID의 Wikidata 이름으로 새로 확인된 한글 이름. 검색·표시용이며 학습 정답 허용과 다르다. 전문가 검토 0.', 'stats': stats, 'terms': pub},
              open(P('content', 'anatomy', 'terminology', 'registry-terms.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
    json.dump({**rep, 'stats': stats}, open(os.path.join(OUT, 'merge_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(stats, ensure_ascii=False, indent=1))
    show = [(concepts.get(i, atlas.get(i, {})).get('name_en'), v['name'], v['status'], v['refs'][:2], v['had']) for i, v in sorted(new.items())]
    for x in show[:400]:
        print(x)
    print('교재가 다른 이름', len(other_names), [(by[i]['name_en'], by[i]['mapped_name_ko'] or by[i]['name_ko'], o) for i, o in list(other_names.items())[:40]])


if __name__ == '__main__':
    main()
