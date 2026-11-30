# STEP 05-G: 해부학 용어 파이프라인 (개발 도구, 수업 범위 밖)
# 입력: content/anatomy/atlas/structures.json, Registry concepts·ko.json, tools/anatomy/terms/lexicon_*.txt(AI 초안),
#       raw-data/wikidata/anatomy_terms.json(CC0, FMA·Uberon ID로만 연결), raw-data/uberon/human-view.obo,
#       references/nursing/analysis/{_text,_ocr}(비공개: 쪽·횟수만 쓰고 문장은 옮기지 않는다)
# 출력: content/anatomy/terminology/atlas-terms.json, docs/development/*(집계), references/nursing/analysis/TERMINOLOGY_EVIDENCE_PRIVATE.json
# 원칙: 자동 생성 이름은 후보(COMPOSITIONAL/TRANSLATION_CANDIDATE)이고 확정으로 세지 않는다. 영어 문자열 유사도로 다른 개념을 잇지 않는다.
import collections
import csv
import glob
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
PRIV = P('references', 'nursing', 'analysis')
DOCS = P('docs', 'development')
jload = lambda p: json.load(open(p, encoding='utf-8'))

CONFIRMED = ['TEXTBOOK_CONFIRMED', 'LECTURE_CONFIRMED', 'STANDARD_TERM_CONFIRMED', 'EXTERNAL_REFERENCE_CONFIRMED']
_SRC = jload(os.path.join(PRIV, 'OCR_SOURCES.json')) if os.path.exists(os.path.join(PRIV, 'OCR_SOURCES.json')) else {'textbook_stems': [], 'duplicate_stems': []}
TEXTBOOK_FILES = tuple(_SRC['textbook_stems'])      # 파일 이름은 비공개 폴더에만 둔다
DUP = tuple(_SRC['duplicate_stems'])
ORD = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth']
NTH = ['첫', '둘', '셋', '넷', '다섯', '여섯', '일곱', '여덟', '아홉', '열', '열한', '열두']
SIDE = {'left': '왼', 'right': '오른'}


def read_lex(name, cols):
    out = collections.OrderedDict()
    for line in open(P('tools', 'anatomy', 'terms', name), encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.startswith('# en') or line.startswith('# "'):
            continue
        f = line.split('|')
        if len(f) < cols:
            raise SystemExit(f'{name}: {line}')
        out[f[0].strip()] = [f[1].strip()] + ([x.strip() for x in f[2].split(',') if x.strip()] if cols > 2 else [])
    return out


def strip_sides(n):
    return re.sub(r'\s+', ' ', re.sub(r'\b(left|right)\b ?', '', n)).strip()


def abstract(n):
    """번호·척추 높이를 기호로 바꾼다 → (기호 이름, 번호들, 높이)"""
    nums = []

    def num(m):
        nums.append(ORD.index(m.group(1)) + 1)
        return '#'
    n2 = re.sub(r'\b(' + '|'.join(ORD) + r')\b', num, n)
    n2 = re.sub(r'\bsecondary\b', '#ary', n2) if '#' in n2 or 'tooth' in n2 else n2
    lv = re.search(r'\b([ctls]\d+(-[ctls]?\d+)?)\b', n2)
    if lv:
        n2 = n2.replace(lv.group(1), '@')
    return n2, nums, lv.group(1).upper() if lv else None


class Namer:
    def __init__(self, whole, parts, known):
        self.whole, self.parts, self.known = whole, parts, known

    def _side(self, s, ko):
        if not s:
            return ko
        return SIDE[s] + ('쪽 ' if ' ' in ko or '(' in ko[:-1] and ko.index('(') < len(ko) - 1 and ' ' in ko else '') + ko if ' ' in ko else SIDE[s] + ko

    def _fmt(self, ko, side, nums, lv):
        used = '{s}' in ko
        ko = ko.replace('{s}', SIDE[side] if side else '')
        if '{n2}' in ko:
            ko = ko.replace('{n2}', NTH[nums[0] - 1] if nums else '')
        if '{n}' in ko:
            ko = ko.replace('{n}', str(nums[0]) if nums else '')
        if '{v}' in ko:
            ko = ko.replace('{v}', lv or '')
        return ko.strip(), used

    def resolve(self, name):
        """→ (표시 후보, 옛 용어 후보 목록, 방식 LEX|PART|KNOWN) 또는 None"""
        n = re.sub(r'\s+', ' ', name.lower()).strip()
        if n in self.known:
            return self.known[n][0], list(self.known[n][1:]), 'KNOWN'
        sides = re.findall(r'\b(left|right)\b', n)
        uniq = list(dict.fromkeys(sides))
        base = strip_sides(n)
        # 전체 이름(좌우 하나)
        if len(uniq) <= 1:
            side = uniq[0] if uniq else None
            ab, nums, lv = abstract(base)
            for key in (base, ab):
                hit = self.known.get(key) or self.whole.get(key)
                if hit:
                    ko, used = self._fmt(hit[0], side, nums, lv)
                    alts = []
                    for a in hit[1:]:
                        a2, u2 = self._fmt(a, side, nums, lv)
                        alts.append(a2 if u2 or not side else ('좌측 ' if side == 'left' else '우측 ') + a2)
                    out = ko if used or not side else self._side(side, ko)
                    return out, alts, 'KNOWN' if key in self.known else 'LEX'
            m = re.match(r'^(?:lumbar|thoracic|mammalian cervical) vertebra (\d+)$', base)
            if m:
                k = '허리뼈' if base.startswith('l') else '등뼈' if base.startswith('t') else '목뼈'
                o = '요추' if base.startswith('l') else '흉추' if base.startswith('t') else '경추'
                return f'제{m.group(1)}{k}', [f'제{m.group(1)}{o}'], 'LEX'
        # 번호가 붙은 구조(사전에는 번호 없는 이름): 제N + 이름
        ab, nums, lv = abstract(base)
        if ab.startswith('# ') and len(nums) == 1 and len(uniq) <= 1:
            r = self.resolve(ab[2:])
            if r and r[2] != 'PART':
                ko = f'제{nums[0]}{r[0]}'
                return (self._side(uniq[0], ko) if uniq else ko), [f'제{nums[0]}{a}' for a in r[1]], r[2]
        # 좌우가 서로 다른 말이 섞인 이름: 사전에 좌우를 뺀 전체 이름이 있으면 그대로
        if len(uniq) == 2 and ab in self.whole:
            return self._fmt(self.whole[ab][0], None, nums, lv)[0], [], 'LEX'
        # 앞에 오는 좌우
        m = re.match(r'^(left|right) (.+)$', n)
        if m and ' of ' not in n:
            r = self.resolve(m.group(2))
            if r:
                return self._side(m.group(1), r[0]), [('좌측 ' if m.group(1) == 'left' else '우측 ') + a for a in r[1]], r[2]
        # "A of B" (앞에서부터 가장 긴 A)
        for m in reversed(list(re.finditer(r' of ', n))):
            a, b = n[:m.start()], n[m.end():]
            sa = re.match(r'^(left|right) (.+)$', a)
            side_a = None
            if sa:
                side_a, a = sa.group(1), sa.group(2)
            if a.startswith('set of '):
                a = a[7:]
            if a in self.parts:
                r = self.resolve(b)
                if r:
                    ko = f'{r[0]} {self.parts[a][0]}'
                    return (self._side(side_a, ko) if side_a else ko), [], 'PART'
        if n.startswith('set of '):
            r = self.resolve(n[7:])
            if r:
                return r[0], r[1], 'PART'
        return None


def load_uberon():
    """라벨·정확 동의어(EXACT) → (UBERON id, FMA id들, 라틴 동의어)"""
    by = {}
    cur = None

    def flush():
        if cur and cur.get('id'):
            for lab in cur['labels']:
                by.setdefault(lab.lower(), cur)
    for line in open(P('raw-data', 'uberon', 'human-view.obo'), encoding='utf-8', errors='replace'):
        line = line.rstrip('\n')
        if line.startswith('['):
            flush()
            cur = {'labels': [], 'fma': [], 'latin': [], 'id': None} if line == '[Term]' else None
        elif cur is None:
            continue
        elif line.startswith('id: UBERON:'):
            cur['id'] = line[4:]
        elif line.startswith('name: '):
            cur['labels'].insert(0, line[6:])
        elif line.startswith('synonym: '):
            m = re.match(r'synonym: "(.*?)" (\w+)(.*)', line)
            if m and m.group(2) == 'EXACT':
                cur['labels'].append(m.group(1))
            if m and re.search(r'\bLATIN\b|latin', m.group(3)):
                cur['latin'].append(m.group(1))
        elif line.startswith('xref: FMA:'):
            cur['fma'].append(line[6:].split()[0])
    flush()
    return by


def load_pages(alias_by_stem):
    """쪽 단위 비공개 본문: [(별칭, 종류, 쪽, 글)]"""
    out = []
    for f in sorted(glob.glob(os.path.join(PRIV, '_text', '*.txt'))):
        stem = os.path.basename(f)[:-4]
        if any(d.replace('.txt', '') in stem for d in DUP) and not any(stem.endswith(k) for k in _SRC.get('keep_stems', [])):
            continue
        kind = 'TEXTBOOK' if any(t in stem for t in TEXTBOOK_FILES) else 'LECTURE'
        txt = open(f, encoding='utf-8', errors='replace').read()
        for i, pg in enumerate(txt.split('\f'), 1):
            if pg.strip():
                out.append((alias_by_stem.get(stem, stem), kind, i, pg))
    for f in sorted(glob.glob(os.path.join(PRIV, '_ocr', '*.jsonl'))):
        stem = re.sub(r'\.\d{4}$', '', os.path.basename(f)[:-6])
        kind = 'TEXTBOOK' if any(t in stem for t in TEXTBOOK_FILES) else 'LECTURE'
        for line in open(f, encoding='utf-8'):
            d = json.loads(line)
            if d.get('text'):
                out.append((alias_by_stem.get(stem, stem), kind, d['page'], d['text']))
    return out


PARTICLE = r'(?=$|[^가-힣]|[은는이가을를의에과와로도만]|으로|에서|이나|및)'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    A = jload(P('content', 'anatomy', 'atlas', 'structures.json'))['structures']
    by_id = {s['anatomical_id']: s for s in A}
    concepts = {}
    for f in glob.glob(P('content', 'anatomy', 'registry', 'concepts', '*.json')):
        d = jload(f)
        for c in (d.get('concepts') or d.get('structures') or []):
            concepts[c['anatomical_id']] = c
    ko_reg = jload(P('content', 'anatomy', 'registry', 'terminology', 'ko.json'))['terms']
    whole = collections.OrderedDict()
    for n in ('lexicon_vessels.txt', 'lexicon_body.txt'):
        for k, v in read_lex(n, 3).items():
            whole.setdefault(k, v)
    parts = read_lex('lexicon_parts.txt', 2)
    known = {}
    for aid, t in ko_reg.items():
        c = concepts.get(aid)
        if c:
            known.setdefault(c['name_en'].lower(), [t['ko']] + list(t.get('ko_alt') or []))
    namer = Namer(whole, parts, known)
    uber = load_uberon()

    W = jload(P('raw-data', 'wikidata', 'anatomy_terms.json'))['rows']
    wf, wu = collections.defaultdict(set), collections.defaultdict(set)
    for q, r in W.items():
        for f in r.get('fma', []):
            wf['FMA:' + re.sub(r'\D', '', f)].add(q)
        for u in r.get('uberon', []):
            wu['UBERON:' + re.sub(r'\D', '', u).zfill(7)].add(q)

    def wd(ids):
        qs = set()
        for i in ids:
            qs |= wf.get(i, set()) | wu.get(i, set())
        return qs

    alias = {}
    ap = os.path.join(PRIV, 'REF_ALIASES.json')
    if os.path.exists(ap):
        for a, v in jload(ap)['aliases'].items():
            alias[v['file'].replace('/', '__')[:-4]] = a
    pages = load_pages(alias)
    norm_pages = [(a, k, p, re.sub(r'[ \t\n\r]+', '', t)) for a, k, p, t in pages]
    print('쪽', len(pages), 'TEXTBOOK', sum(k == 'TEXTBOOK' for _, k, _, _ in pages))

    # 교재의 "English(한글)"·"한글(English)" 짝 (대소문자 무시, 정확한 영어 이름)
    pair = collections.defaultdict(lambda: collections.defaultdict(list))
    for a, k, p, t in pages:
        flat = re.sub(r'[ \t\r\n]+', ' ', t)
        for m in re.finditer(r"([A-Za-z][A-Za-z '\-]{2,50}?)\s*[\(（]\s*([가-힣][가-힣 ]{0,18}[가-힣]|[가-힣])\s*[\)）]", flat):
            en = re.sub(r'\s+', ' ', m.group(1)).strip().lower()
            pair[en][m.group(2).replace(' ', '')].append((a, k, p))
        for m in re.finditer(r"([가-힣]{1,14}(?: [가-힣]{1,8})?)\s*[\(（]\s*([A-Za-z][A-Za-z '\-]{2,50}?)\s*[\)）,]", flat):
            en = re.sub(r'\s+', ' ', m.group(2)).strip().lower()
            pair[en][m.group(1).replace(' ', '')].append((a, k, p))

    def scan(term):
        """한글 용어가 낱말로 나오는 쪽 (띄어쓰기 무시)"""
        t = term.replace(' ', '')
        if len(t) < 2 or not re.fullmatch(r'[가-힣]+', t):
            return []
        rx = re.compile(r'(?<![가-힣])' + re.escape(t) + PARTICLE)
        hits = []
        for (a, k, p, raw), (_, _, _, nt) in zip(pages, norm_pages):
            if t in nt and (rx.search(raw) or rx.search(re.sub(r'\s+', ' ', raw))):
                hits.append((a, k, p))
        return hits
    scan_cache = {}

    def base_names(s):
        en = re.sub(r' \(composite surface\)$', '', s['name_en'].lower())
        out = [strip_sides(en)]
        u = uber.get(out[0])
        if u:
            out += [x.lower() for x in u['labels'][:6]]
        c = concepts.get(s['anatomical_id'])
        if c:
            out += [strip_sides(x.lower()) for x in (c.get('synonyms_en') or [])[:6]]
        out += [re.sub(r' (muscle|bone)$', '', x) for x in list(out)] + [x + ' muscle' for x in out[:1] if s['anatomical_group'] == 'muscular']
        return list(dict.fromkeys(out))

    terms = {}
    private = {}
    conflicts = []
    unresolved = []
    for s in A:
        aid = s['anatomical_id']
        en = s['name_en']
        comp = en.endswith(' (composite surface)')
        en0 = re.sub(r' \(composite surface\)$', '', en)
        side = {'LEFT': 'left', 'RIGHT': 'right'}.get(s.get('laterality')) if re.search(r'\b(left|right)\b', en0.lower()) else None
        status = []
        std = text = clin = None
        legacy = []
        src = []
        had = s['name_ko_status'] != 'TRANSLATION_NEEDED'
        if had:
            std = s['name_ko'].replace(' (복합 표면)', '')
            legacy = [a for a in s['aliases'] if re.search('[가-힣]', a)]
            method = 'KNOWN'
        else:
            r = namer.resolve(en0)
            if r:
                std, legacy, method = r
            else:
                method = None
        # 1) ID가 같은 외부 개념 (자기 ID → 없으면 좌우를 뺀 같은 이름의 Uberon 개념 ID)
        own = [x for x in (s.get('fma_id'), s.get('uberon_id')) if x]
        qs = wd(own)
        basis = 'OWN_ID'
        b = strip_sides(en0.lower())
        u = uber.get(b)
        if not any('ko' in W[q] or 'ta98_latin' in W[q] for q in qs) and u and (b != en0.lower() or u['id'] == s.get('uberon_id')):
            qs2 = wd([u['id']] + u['fma'])
            if qs2:
                qs, basis = qs2, 'UNSIDED_UBERON_ID'
        wko = sorted({W[q]['ko'] for q in qs if 'ko' in W[q]})
        walt = sorted({a for q in qs for a in W[q].get('ko_alt', [])})
        latin = []
        ta98 = None
        for q in sorted(qs):
            for x in W[q].get('ta98_latin', []):
                if x not in latin:
                    latin.append(x)
            ta98 = ta98 or W[q].get('ta98_id')
        # 한 개념에 라틴어가 여러 개(단수·복수·옛 이름)면 모두 검색용으로 둔다. Uberon의 LATIN 동의어는 보조
        lat_src = 'WIKIDATA_TA98' if latin else None
        if not latin and u and u['latin'] and (u['id'] == s.get('uberon_id') or b != en0.lower()):
            latin, lat_src = u['latin'][:2], 'UBERON_LATIN_SYNONYM'
        sq = lambda x: re.sub(r'[\s·\-]', '', x or '')
        strip_ko = lambda x: re.sub(r'^(왼쪽 |오른쪽 |왼|오른|좌측 |우측 )', '', x or '')
        mine = [sq(strip_ko(x)) for x in [std] + legacy if x]
        wd_names = [x for x in wko + walt if re.search('[가-힣]', x)]
        ext = [x for x in wd_names if sq(strip_ko(x)) in mine]
        cf = {sq(strip_ko(x)) for x in ext}
        if ext:
            status.append('EXTERNAL_REFERENCE_CONFIRMED')
            src.append(f'Wikidata {basis}')
        elif wko and std:
            conflicts.append({'anatomical_id': aid, 'name_en': en, 'current': std, 'other': wko, 'basis': basis, 'kind': 'EXTERNAL_DIFFERS'})
            status.append('CONFLICT_PENDING')
        elif wko and not std:
            legacy = wko
            status.append('CONFLICT_PENDING')
        # 2) 교재·강의 짝
        ev = []
        for bn in base_names(s):
            for k, hits in pair.get(bn, {}).items():
                if any(k == m or k.endswith(m) and len(m) >= 2 for m in mine):
                    ev += [(h, next(m for m in mine if k == m or k.endswith(m))) for h in hits]
        cf |= {m for _, m in ev}
        for (a, k, p), m in ev:
            st = 'TEXTBOOK_CONFIRMED' if k == 'TEXTBOOK' else 'LECTURE_CONFIRMED'
            if st not in status:
                status.append(st)
        # 교재가 쓰는 이름(가장 많이 나온 것) → textbook 이름
        if ev:
            cnt = collections.Counter(m for (h, m) in ev if h[1] == 'TEXTBOOK') or collections.Counter(m for (h, m) in ev)
            top = cnt.most_common(1)[0][0]
            for x in [std] + legacy:
                if x and sq(strip_ko(x)) == top:
                    text = x
                    break
            src += sorted({f'{a} p{p}' for (a, k, p), m in ev if a.startswith('R.')})[:4]
        # 3) 용어만 나온 것(약한 근거)
        seen = {}
        for x in [std] + legacy:
            t = strip_ko(x) if x else None
            if not t:
                continue
            if t not in scan_cache:
                scan_cache[t] = scan(t)
            if scan_cache[t]:
                seen[t] = len(scan_cache[t])
        if seen:
            status.append('TERM_SEEN_IN_TEXTBOOK' if any(h[1] == 'TEXTBOOK' for t in seen for h in scan_cache[t]) else 'TERM_SEEN_IN_LECTURE')
            if not text:
                # 교재에 더 자주 나오는 쪽을 교재 용어로
                best = max(seen, key=lambda t: sum(h[1] == 'TEXTBOOK' for h in scan_cache[t]) * 100 + seen[t])
                text = next((x for x in [std] + legacy if x and strip_ko(x) == best), None)
        # 기존 Registry 근거
        reg_id = aid if aid in ko_reg else s.get('side_of') if s.get('side_of') in ko_reg else None
        c = concepts.get(aid) or {}
        if not reg_id:
            for pid in c.get('is_a_ids') or []:
                if pid in ko_reg and (concepts.get(pid, {}).get('name_en') or '').lower() == b:
                    reg_id = pid
        if reg_id and ko_reg[reg_id]['status'] == 'TEXTBOOK_TERM' and 'TEXTBOOK_CONFIRMED' not in status:
            status.append('TEXTBOOK_CONFIRMED')
            src += ko_reg[reg_id].get('evidence', [])[:2]
            cf.add(sq(strip_ko(ko_reg[reg_id]['ko'])))
        conf = [x for x in status if x in CONFIRMED]
        if not std:
            status.append('UNRESOLVED')
            unresolved.append(s)
        elif not conf:
            status.append('TRANSLATION_CANDIDATE' if method in ('LEX', 'KNOWN') else 'COMPOSITIONAL_CANDIDATE')
        if 'CONFLICT_PENDING' in status and conf:
            status.remove('CONFLICT_PENDING')
        # 구조가 아닌 묶음 이름
        if re.match(r'^(content of|wall of|.* tree$|.*\bsystem$|set of|human body|.* vasculature|vasculature)', en0.lower()) or en0.lower() in ('mammalian', 'chordate pharynx'):
            status.append('GROUPING_CONCEPT')
        clin = next((x for x in legacy if x and x != std), None)
        private[aid] = {'pairs': sorted({f'{a} p{p}' for (a, k, p), m in ev}), 'seen': {t: [f'{a} p{p}' for a, k, p in scan_cache[t]][:8] for t in seen}}
        u_syn = [x for x in (c.get('synonyms_en') or [])[:5]]
        terms[aid] = {'s': std, 't': text if text != std else None, 'c': clin, 'l': [x for x in legacy if x not in (std,)][:5],
                      'cf': [x for x in [std] + legacy if x and sq(strip_ko(x)) in cf], 'x': [x for x in wd_names if x not in legacy and x != std][:3], 'la': latin[:3], 'las': lat_src, 'ta98': ta98, 'se': u_syn,
                      'st': sorted(set(status)), 'src': src[:5], 'm': method, 'had': had, 'comp': comp}
    # ---------- 집계 ----------
    n = len(A)
    cnt = collections.Counter(x for t in terms.values() for x in t['st'])
    conf_ids = [a for a, t in terms.items() if any(x in CONFIRMED for x in t['st'])]
    seen_ids = [a for a, t in terms.items() if a not in set(conf_ids) and any(x.startswith('TERM_SEEN') for x in t['st'])]
    disp = [a for a, t in terms.items() if t['s']]
    old = [a for a, t in terms.items() if t['had']]
    stat = {'structures': n, 'surveyed': n, 'old_registered': len(old), 'old_with_evidence': sum(a in set(conf_ids) for a in old), 'old_seen_only': sum(a in set(seen_ids) for a in old),
            'displayable': len(disp), 'confirmed': len(conf_ids), 'standard_name_itself_confirmed': sum(bool(t['s']) and t['s'] in t['cf'] for t in terms.values()), 'newly_confirmed': sum(a not in set(old) for a in conf_ids), 'term_seen_only': len(seen_ids),
            'candidate_only': len(disp) - len(conf_ids) - len(seen_ids), 'unresolved': n - len(disp), 'conflict_pending': cnt['CONFLICT_PENDING'], 'latin': sum(bool(t['la']) for t in terms.values()),
            'grouping': cnt['GROUPING_CONCEPT'], 'expert_reviewed': 0, 'by_status': dict(cnt), 'pages_scanned': len(pages), 'pages_textbook': sum(k == 'TEXTBOOK' for _, k, _, _ in pages)}
    os.makedirs(P('content', 'anatomy', 'terminology'), exist_ok=True)
    # 공개 데이터(화면용): 빈 값은 뺀다
    pub = {}
    for a, t in terms.items():
        o = {k: v for k, v in t.items() if v not in (None, [], False, '') and k not in ('had', 'comp', 'm', 'src')}
        if t['src']:
            o['src'] = [x for x in t['src'] if x.startswith('R.') or x.startswith('Wikidata')][:3]
        pub[a] = o
    meta = {'version': 1, 'generated_by': 'tools/anatomy/make_terminology.py', 'date': '2026-11-30',
            'note': 's 표준 한글(st에 확정 상태가 없으면 후보) · t 교재 용어 · c 임상·옛 용어 · l 옛 용어 · x 외부(Wikidata) · la 라틴어 · st 상태. 검색용이며 학습 정답 허용과 다르다. 전문가 검토 0.',
            'license': '한글 초안·구성: 프로젝트 제작(CC BY 4.0). 라틴어·외부 이름: Wikidata CC0, Uberon CC BY 3.0. KMA·KMLE·FIPAT 자료는 복제하지 않음.',
            'confirmed_statuses': CONFIRMED, 'stats': stat, 'terms': pub}
    json.dump(meta, open(P('content', 'anatomy', 'terminology', 'atlas-terms.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'note': '비공개. 쪽 번호만(문장 없음).', 'evidence': private}, open(os.path.join(PRIV, 'TERMINOLOGY_EVIDENCE_PRIVATE.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    # ---------- 문서 ----------
    json.dump({'note': '해부학 용어 요약(공개). 화면용 데이터는 content/anatomy/terminology/atlas-terms.json', 'stats': stat,
               'terms': [{'anatomical_id': a, 'name_en': by_id[a]['name_en'], 'name_ko_standard': t['s'], 'name_ko_textbook': t['t'], 'name_ko_clinical': t['c'], 'name_ko_legacy': t['l'], 'name_latin': t['la'][:1] or None,
                          'synonyms_ko': t['x'], 'synonyms_en': t['se'], 'synonyms_latin': t['la'][1:], 'abbreviations': [], 'fma_id': by_id[a].get('fma_id'), 'uberon_id': by_id[a].get('uberon_id'), 'fipat_id': t['ta98'],
                          'source_reference_ids': [x for x in t['src'] if x.startswith('R.')], 'terminology_status': t['st'],
                          'answer_aliases': [x for x in [t['s']] + t['l'] if x] if any(x in CONFIRMED for x in t['st']) else [], 'unresolved_conflicts': 'CONFLICT_PENDING' in t['st']} for a, t in terms.items()]},
              open(os.path.join(DOCS, 'KOREAN_ANATOMY_TERMINOLOGY.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))

    def wcsv(name, head, rows):
        with open(os.path.join(DOCS, name), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows(rows)
    wcsv('ANATOMY_TERMINOLOGY_MAPPING.csv', ['anatomical_id', 'name_en', 'name_ko_standard', 'name_ko_textbook', 'name_ko_clinical', 'status', 'method', 'previously_registered'],
         [[a, by_id[a]['name_en'], t['s'], t['t'], t['c'], ' '.join(t['st']), t['m'], 'Y' if t['had'] else ''] for a, t in terms.items()])
    wcsv('LATIN_TERMINOLOGY_MAPPING.csv', ['anatomical_id', 'name_en', 'latin', 'ta98_id', 'source'], [[a, by_id[a]['name_en'], ' | '.join(t['la']), t['ta98'], t['las']] for a, t in terms.items() if t['la']])
    wcsv('UNRESOLVED_TERMINOLOGY.csv', ['anatomical_id', 'name_en', 'name_ko_candidate', 'status', 'cause'],
         [[a, by_id[a]['name_en'], t['s'], ' '.join(t['st']), '이름 후보 없음' if not t['s'] else '외부 이름과 다름' if 'CONFLICT_PENDING' in t['st'] else '용어는 자료에 나오나 영어 개념과의 짝을 확인 못 함' if a in set(seen_ids) else '자료·공개 DB에서 찾지 못함']
          for a, t in terms.items() if a not in set(conf_ids)])
    json.dump({'note': '용어 근거(공개: 자료 별칭과 쪽만). 별칭이 없는 자료의 쪽은 비공개 파일에만 둔다.', 'policy': {'TEXTBOOK_CONFIRMED': '교재 한 쪽 안에 영어 이름과 한글 이름이 짝으로 있음', 'LECTURE_CONFIRMED': '강의자료에 짝으로 있음',
               'EXTERNAL_REFERENCE_CONFIRMED': 'FMA·Uberon ID가 같은 Wikidata 항목의 한글 이름과 일치', 'TERM_SEEN_IN_*': '한글 용어만 나옴(개념 짝 미확인) → 확정 아님', 'STANDARD_TERM_CONFIRMED': '공식 용어집 대조 0건(KMA 재배포 불가·대량 조회하지 않음)'},
               'items': {a: t['src'] for a, t in terms.items() if t['src']}}, open(os.path.join(DOCS, 'TERMINOLOGY_EVIDENCE_REGISTRY.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
    with open(os.path.join(DOCS, 'TERMINOLOGY_CONFLICT_REPORT.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('# 용어 충돌 보고 (STEP 05-G)\n\nID가 같은 Wikidata 한글 이름과 우리 이름(표준·옛 용어)이 하나도 맞지 않은 항목이다. 어느 쪽이 맞는지 정하지 않았다. 교재·강의 짝으로 확인된 항목은 교재 이름을 쓴다.\n\n| 영어 | 우리 이름 | 외부 이름 | 처리 |\n|---|---|---|---|\n')
        for c in conflicts:
            st = terms[c['anatomical_id']]['st']
            f.write(f"| {c['name_en']} | {c['current']} | {', '.join(c['other'])} | {'교재·강의 확인 이름 유지' if any(x in CONFIRMED for x in st) else 'CONFLICT_PENDING'} |\n")
    print(json.dumps(stat, ensure_ascii=False, indent=1))
    print('미해결', [s['name_en'] for s in unresolved][:60])


if __name__ == '__main__':
    main()
