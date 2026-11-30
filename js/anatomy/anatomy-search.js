// Anatomy Search: 한글·영문·동의어·해부학 ID·FMA ID 검색 (부분 일치, 영문 대소문자 무시)

function norm(text) {
  // 발음 구별 기호는 떼고 비교한다(라틴어). 좌우·단수 복수는 건드리지 않는다
  return String(text || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFC').toLowerCase().replace(/[\s_\-·.,()’'†]/g, '');
}

export function createAnatomySearch({ anatomy, terms = null }) {
  const cache = new Map();          // anatomical_id → 정규화한 검색 문자열(검색 색인, 프레임마다 만들지 않는다)
  let cacheKey = null;
  function index() {
    const key = `${anatomy.list().length}|${terms ? terms.mode : ''}|${anatomy.list()[0] ? anatomy.list()[0].anatomical_id : ''}`;
    if (key === cacheKey) return cache;
    cacheKey = key; cache.clear();
    for (const s of anatomy.list()) cache.set(s, fields(s).map((f) => ({ kind: f.kind, text: f.text, n: norm(f.text) })).filter((f) => f.n));
    return cache;
  }
  function fields(s) {
    return [
      { kind: 'ko', text: s.name_ko },
      { kind: 'ko', text: s.name_ko0 || '' },
      { kind: 'en', text: s.name_en },
      ...(terms ? terms.words(s) : []),
      ...s.aliases.map((a) => ({ kind: 'alias', text: a })),
      { kind: 'id', text: s.anatomical_id },
      { kind: 'fma', text: s.fma_id || '' },
    ];
  }

  function search(query, limit = 30) {
    const q = norm(query);
    if (!q) return [];
    const results = [];
    for (const [s, fs] of index()) {
      let best = 0;
      let matched = null;
      for (const f of fs) {
        const t = f.n;
        let score = 0;
        if (t === q) score = 100;
        else if (t.startsWith(q)) score = 70;
        else if (t.includes(q)) score = 40;
        if (score && f.kind === 'alias') score -= 5;
        if (score > best) { best = score; matched = f; }
      }
      if (best) {
        results.push({ id: s.anatomical_id, score: best, matched: matched.kind, matchedText: matched.text,
          name_ko: s.name_ko, name_en: s.name_en, status: anatomy.status(s.anatomical_id) });
      }
    }
    results.sort((a, b) => b.score - a.score || a.name_ko.length - b.name_ko.length);
    return results.slice(0, limit);
  }

  return { search, norm };
}
