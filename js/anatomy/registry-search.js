// 전신 해부학 Registry 검색 (STEP 05-A)
// - content/anatomy/registry/search-index/meta.json을 먼저 읽고, 필요한 계통 조각만 불러온다(전체 DB를 처음에 읽지 않음).
// - 조각을 조금씩 훑으며(약 8 ms마다 양보) 메인 스레드를 오래 멈추지 않는다.
// - 3D 모델이 없는 구조도 결과에 나온다(모델 상태를 함께 돌려준다). 검색용 동의어는 학습 정답과 다르다.
// 검색 대상: 한글·한글 동의어·영문·영문 동의어·약어·anatomical_id·FMA·UBERON·CL. 필터: 계통, 영역, 좌우, 규모, 모델 상태, 상위 구조(id)

const norm = (t) => String(t || '').toLowerCase().replace(/[\s_\-·.,()'’:]/g, '');
export const MODEL_KO = {
  INTEGRATED: '엔진 연결', CONVERTED: '변환됨', CONCEPTUAL: '교육용 개념 모델', SOURCE_DOWNLOADED: '원본 있음(미변환)', SOURCE_AVAILABLE: '원본 확인(미다운로드)',
  CONVERSION_PENDING: '변환 대기', MISSING: '모델 없음', UNKNOWN: '조사 전',
};
export const LEVEL_KO = { BODY: '전신·계통', REGION: '부위', ORGAN: '장기', ORGAN_PART: '장기 부분', TISSUE: '조직', FUNCTIONAL_UNIT: '기능 단위', CELL: '세포', ORGANELLE: '세포 소기관', MOLECULAR: '분자', UNKNOWN: '미분류' };
export const LAT_KO = { LEFT: '왼쪽', RIGHT: '오른쪽', BILATERAL: '양쪽(일반)', MIDLINE: '가운데', NOT_APPLICABLE: '해당 없음', UNKNOWN: '미확인' };
export const REGION_KO = { whole_body: '전신', head: '머리', face: '얼굴', neck: '목', chest: '가슴', abdomen: '복부', pelvis: '골반', back: '등', vertebral_column: '척주',
  shoulder: '어깨', upper_arm: '위팔', forearm: '아래팔', hand: '손', hip: '엉덩이', thigh: '넓적다리', lower_leg: '종아리', foot: '발' };

export function createRegistrySearch({ base = 'content/anatomy/registry/search-index/' } = {}) {
  let meta = null;
  let verified = {};
  const shards = new Map();      // system → { rows, norm: [...] }
  const loading = new Map();
  const timings = [];

  async function loadMeta() {
    if (meta) return meta;
    meta = await (await fetch(base + 'meta.json', { cache: 'no-cache' })).json();
    // STEP 06-C: 새로 확인된 한글 이름(검색·표시용)
    try { const r = await fetch('content/anatomy/terminology/registry-terms.json', { cache: 'no-cache' }); verified = r.ok ? (await r.json()).terms : {}; } catch (err) { verified = {}; }
    return meta;
  }

  async function loadShard(system) {
    if (shards.has(system)) return shards.get(system);
    if (loading.has(system)) return loading.get(system);
    const info = meta.shards.find((s) => s.system === system);
    if (!info) return null;
    const p = (async () => {
      const t0 = performance.now();
      const doc = await (await fetch(base + info.file, { cache: 'no-cache' })).json();
      const F = meta.fields;
      const ix = Object.fromEntries(F.map((f, i) => [f, i]));
      // 미리 정규화한 검색 문자열 (한 번만)
      const keys = doc.rows.map((r) => [norm(r[ix.ko] || (verified[r[ix.id]] ? verified[r[ix.id]].cf.join(" ") : "")), norm(r[ix.ko_alt]), norm(r[ix.en]), norm(r[ix.en_alt]), norm(r[ix.id]), norm(r[ix.fma]), norm(r[ix.uberon]), norm(r[ix.cl])]);
      const s = { rows: doc.rows, keys, ix, ms: performance.now() - t0, bytes: info.bytes };
      shards.set(system, s);
      return s;
    })();
    loading.set(system, p);
    return p;
  }

  function toObj(r, ix) {
    const vf = verified[r[ix.id]];
    return {
      id: r[ix.id], name_ko: r[ix.ko] || (vf ? vf.cf[0] : null), ko_alt: r[ix.ko_alt] ? r[ix.ko_alt].split('|') : [], name_en: r[ix.en], en_alt: r[ix.en_alt] ? r[ix.en_alt].split('|') : [],
      fma_id: r[ix.fma] || null, uberon_id: r[ix.uberon] || null, cl_id: r[ix.cl] || null, systems: r[ix.systems] ? r[ix.systems].split('|') : [],
      regions: r[ix.regions] ? r[ix.regions].split('|') : [], level: r[ix.level], laterality: r[ix.lat], sex: r[ix.sex], model_status: r[ix.model],
      parent_id: r[ix.parent] || null, parent_en: r[ix.parent_en] || null, assets: r[ix.assets] ? r[ix.assets].split('|') : [],
    };
  }

  // query: 문자열(비어도 됨: 필터만), filters: {systems:[], region, laterality, level, model, parent}
  async function search(query, filters = {}, { limit = 60, onProgress = null } = {}) {
    await loadMeta();
    const t0 = performance.now();
    const q = norm(query);
    const want = filters.systems && filters.systems.length ? filters.systems : meta.shards.map((s) => s.system);
    const out = [];
    let scanned = 0;
    for (const sys of want) {
      const sh = await loadShard(sys);
      if (!sh) continue;
      const { rows, keys, ix } = sh;
      let slice = performance.now();
      for (let i = 0; i < rows.length; i += 1) {
        if (performance.now() - slice > 8) { await new Promise((r) => setTimeout(r, 0)); slice = performance.now(); }   // 양보
        const r = rows[i];
        scanned += 1;
        if (filters.region && !(`|${r[ix.regions]}|`).includes(`|${filters.region}|`)) continue;
        if (filters.laterality && r[ix.lat] !== filters.laterality) continue;
        if (filters.level && r[ix.level] !== filters.level) continue;
        if (filters.model && r[ix.model] !== filters.model) continue;
        if (filters.parent && r[ix.parent] !== filters.parent) continue;
        if (filters.systemAll && !(`|${r[ix.systems]}|`).includes(`|${filters.systemAll}|`)) continue;
        let score = q ? 0 : 1;
        let matched = null;
        if (q) {
          const k = keys[i];
          const kinds = ['ko', 'ko_alt', 'en', 'en_alt', 'id', 'fma', 'uberon', 'cl'];
          for (let j = 0; j < k.length; j += 1) {
            const t = k[j];
            if (!t) continue;
            let s = 0;
            if (t === q) s = 100;
            else if (j === 1 || j === 3 ? (`|${t}|`).includes(q) : t.startsWith(q)) s = 70;
            else if (t.includes(q)) s = 40;
            if (s && (j === 1 || j === 3)) s -= 5;
            if (s > score) { score = s; matched = kinds[j]; }
          }
        }
        if (!score) continue;
        if (r[ix.model] === 'INTEGRATED') score += 3;     // 같은 점수면 모델 있는 구조를 앞에
        if (r[ix.ko]) score += 1;
        out.push({ ...toObj(r, ix), score, matched });
      }
      if (onProgress) onProgress({ system: sys, scanned, found: out.length });
    }
    out.sort((a, b) => b.score - a.score || a.name_en.length - b.name_en.length);
    const ms = performance.now() - t0;
    timings.push({ q: query, ms: Math.round(ms * 10) / 10, scanned, found: out.length });
    if (timings.length > 30) timings.shift();
    return { results: out.slice(0, limit), total: out.length, scanned, ms };
  }

  async function get(id) {
    await loadMeta();
    for (const s of meta.shards) {
      const sh = await loadShard(s.system);
      const i = sh.rows.findIndex((r) => r[sh.ix.id] === id);
      if (i >= 0) return toObj(sh.rows[i], sh.ix);
    }
    return null;
  }

  return {
    loadMeta, loadShard, search, get,
    loaded: () => [...shards.keys()],
    stats: () => ({ shards: [...shards.entries()].map(([k, v]) => ({ system: k, rows: v.rows.length, bytes: v.bytes, load_ms: Math.round(v.ms) })), timings: timings.slice() }),
    get meta() { return meta; },
  };
}
