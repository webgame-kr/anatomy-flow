// STEP 05-G 해부학 용어 표시: 교재 · 표준 · 임상 · 한영 병기 · 영어 모드
// - 데이터: content/anatomy/terminology/atlas-terms.json (tools/anatomy/make_terminology.py). 장면 데이터(structures.json)는 바꾸지 않는다.
// - 구조 객체의 name_ko를 모드에 맞는 표시 이름으로 바꿔 모든 화면(라벨·트리·검색·정보·경로·퀴즈 정답 표시)이 같은 이름을 쓰게 한다.
//   원래 이름은 s.name_ko0에 둔다. 확정 상태가 없는 이름은 s.name_pending = true(화면에 † 표시).
// - 검색용 동의어와 학습 정답 허용 동의어는 다르다(정답은 콘텐츠의 accepted_answers와 퀴즈 answers만).
export const TERM_MODES = [
  ['both', '한영 병기 (권장)'], ['textbook', '교재 용어'], ['standard', '표준 해부학 용어'], ['clinical', '임상 의학용어'], ['english', '영어'],
];
const URL_TERMS = 'content/anatomy/terminology/atlas-terms.json';
// STEP 06-C: 매핑 검증으로 새로 확인된 이름(교재·강의 짝, 같은 ID의 외부 이름). 후보(미검증)는 이 파일에 없다
const URL_MORE = 'content/anatomy/terminology/registry-terms.json';
const CONFIRMED = ['TEXTBOOK_CONFIRMED', 'LECTURE_CONFIRMED', 'STANDARD_TERM_CONFIRMED', 'EXTERNAL_REFERENCE_CONFIRMED'];
export const STATUS_KO = {
  TEXTBOOK_CONFIRMED: '교재에서 영어·한글 짝 확인', LECTURE_CONFIRMED: '강의자료에서 짝 확인', STANDARD_TERM_CONFIRMED: '공식 용어 확인', EXTERNAL_REFERENCE_CONFIRMED: '공개 DB(같은 개념 ID) 확인',
  TERM_SEEN_IN_TEXTBOOK: '교재에 낱말로 나옴(짝 미확인)', TERM_SEEN_IN_LECTURE: '강의자료에 낱말로 나옴(짝 미확인)',
  COMPOSITIONAL_CANDIDATE: '구성 후보(검토 대기)', TRANSLATION_CANDIDATE: '번역 후보(검토 대기)', CONFLICT_PENDING: '자료끼리 이름이 다름', UNRESOLVED: '이름 없음', GROUPING_CONCEPT: '묶음 개념',
};

export function createTerminology() {
  let data = null;
  let more = {};
  let p = null;
  let mode = 'both';
  let anatomy = null;
  const listeners = new Set();

  function load() {
    if (!p) p = Promise.all([URL_TERMS, URL_MORE].map((u) => fetch(u, { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : null)).catch(() => null))).then(([d, m]) => { data = d; more = m && m.terms ? m.terms : {}; return d; });
    return p;
  }
  const get = (id) => (data ? data.terms[id] || null : null);
  const isConfirmed = (t) => !!t && (t.st || []).some((x) => CONFIRMED.includes(x));

  function pick(t, s) {
    if (mode === 'english') return s.name_en0;
    const std = t.s || s.name_ko0;
    const other = (t.t && t.t !== std ? t.t : null) || t.c || null;
    if (mode === 'textbook') return t.t || std;
    if (mode === 'clinical') return t.c || std;
    if (mode === 'standard') return std;
    return other && other !== std && !other.includes(std) ? `${std}(${other.replace(/^(좌측|우측) /, '')})` : std;
  }
  function apply(an) {
    if (an) anatomy = an;
    if (!anatomy) return;
    for (const s of anatomy.list()) {
      if (s.name_ko0 === undefined) { s.name_ko0 = s.name_ko; s.name_en0 = s.name_en; }
      const t = get(s.anatomical_id);
      const x = more[s.anatomical_id];
      if (!t && x) {
        s.term = { s: x.cf[0], cf: x.cf, st: x.st };
        s.name_ko = mode === 'english' ? s.name_en0 : /[가-힣]/.test(s.name_ko0) && s.name_ko0 !== s.name_en0 ? s.name_ko0 : x.cf[0];
        s.name_pending = false;
        continue;
      }
      if (!t) {
        // 용어 DB에 없는 구조(미세 장면 등): 영어 모드에서만 바꾼다
        s.name_ko = mode === 'english' ? s.name_en0 : s.name_ko0;
        s.name_pending = false;
        continue;
      }
      s.term = t;
      s.name_ko = pick(t, s) + (/\(복합 표면\)$/.test(s.name_ko0) && mode !== 'english' ? ' (복합 표면)' : '');
      s.name_pending = mode !== 'english' && !isConfirmed(t) && !(x && x.cf.includes(t.s));
    }
    for (const fn of listeners) fn(mode);
  }
  function setMode(m) { if (!TERM_MODES.some((x) => x[0] === m)) return false; mode = m; apply(); return true; }

  // 검색 문자열: 라틴어는 발음 구별 기호를 빼고 비교한다(좌우·단수 복수는 그대로 둔다)
  const words = (s) => {
    const t = s.term;
    if (!t) return [];
    const out = [];
    for (const [k, v] of [['ko', t.s], ['textbook', t.t], ['clinical', t.c]]) if (v) out.push({ kind: k, text: v });
    for (const v of [...(t.l || []), ...(t.x || [])]) out.push({ kind: 'alias', text: v });
    for (const v of t.la || []) out.push({ kind: 'latin', text: v });
    for (const v of t.se || []) out.push({ kind: 'alias', text: v });
    if (t.ta98) out.push({ kind: 'id', text: t.ta98 });
    return out;
  };
  return { verified: (id) => (more[id] ? more[id].cf : []), load, apply, setMode, get, words, isConfirmed, onChange(fn) { listeners.add(fn); }, get mode() { return mode; }, get stats() { return data && data.stats; }, get ready() { return !!data; } };
}
