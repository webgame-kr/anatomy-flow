// Asset Cache (STEP 04-D): 불러온 GLB를 원본(template)으로 보관하고, 장면에는 복제본을 넘긴다.
// - 같은 모델을 두 번 내려받지 않는다: 진행 중인 요청은 Promise를 공유한다(model-loader도 같은 URL을 공유).
// - 복제본은 Geometry·Material을 원본과 공유한다(SkeletonUtils.clone: 뼈대가 있으면 뼈대도 복제).
// - 참조 수: cache가 원본에 1, 장면에 넣은 복제본마다 Resource Tracker가 +1. 장면에서 빼면 -1, 캐시에서 내보내면 원본 -1.
//   → 다른 장면이 쓰는 공유 자원은 참조가 남아 있으므로 해제되지 않는다.
// - 예산: 파일 크기 합(budgetBytes)과 개수(maxEntries). 넘으면 참조 0인 것부터, 우선순위가 낮은(숫자가 큰) 것, 오래 안 쓴 것 순서로 내보낸다.
// - 취소: 네트워크 요청 자체는 멈출 수 없어서(GLTFLoader), 결과가 오면 쓰지 않고 바로 해제한다. isCurrent()가 false면 복제하지 않는다.
// - GPU 메모리 사용량은 브라우저에서 정확히 알 수 없다. 여기서 세는 bytes는 GLB 파일 크기(또는 버퍼 크기 추정)다.

import { clone as skeletonClone } from 'three/addons/utils/SkeletonUtils.js';

function bufferBytes(root) {
  let b = 0;
  const seen = new Set();
  root.traverse((o) => {
    const g = o.geometry;
    if (!g || seen.has(g)) return;
    seen.add(g);
    for (const a of Object.values(g.attributes)) b += a.array.byteLength;
    if (g.index) b += g.index.array.byteLength;
  });
  return b;
}

export function createAssetCache({ loader, tracker, budgetBytes = 96 * 1024 * 1024, maxEntries = 48, log = () => {} }) {
  const entries = new Map();   // asset_id → entry
  const counters = { hits: 0, misses: 0, shared: 0, evictions: 0, cancelled: 0, stale: 0 };
  let budget = budgetBytes;

  function makeClone(e) {
    const t = e.template;
    let hasSkin = false;
    t.root.traverse((o) => { if (o.isSkinnedMesh) hasSkin = true; });
    const root = hasSkin ? skeletonClone(t.root) : t.root.clone(true);
    root.name = t.root.name;
    return { key: t.key, label: t.label, root, animations: t.animations, report: t.report, fromCache: true };
  }

  // asset_id 하나 얻기. opts: { url, bytes, priority, isCurrent }
  async function acquire(assetId, { url, bytes = null, priority = 3, isCurrent = () => true } = {}) {
    let e = entries.get(assetId);
    if (e && e.state === 'error') { entries.delete(assetId); e = null; }
    if (e && e.state === 'ready') counters.hits += 1;
    else if (e && e.state === 'loading') counters.shared += 1;
    if (!e) {
      if (!url) throw new Error(`캐시에 없는 자산이고 URL도 없습니다: ${assetId}`);
      counters.misses += 1;
      e = { assetId, url, state: 'loading', refs: 0, lastUsed: performance.now(), priority, bytes, template: null, cancelled: false, promise: null };
      entries.set(assetId, e);
      e.promise = loader.loadUrl(url, assetId).then((res) => {
        e.template = res;
        tracker.retain(res.root);            // 캐시가 원본을 가진다
        e.bytes = e.bytes || bufferBytes(res.root);
        e.state = 'ready';
        if (e.cancelled && e.refs === 0) { evict(assetId); counters.cancelled += 1; }
        else enforce();
        return e;
      }, (err) => { e.state = 'error'; e.error = err; throw err; });
    }
    e.priority = Math.min(e.priority, priority);
    e.refs += 1;
    e.cancelled = false;
    try {
      await e.promise;
    } catch (err) {
      e.refs -= 1;
      throw err;
    }
    if (!isCurrent()) {        // 기다리는 사이 장면·세션이 바뀜 → 쓰지 않는다
      counters.stale += 1;
      release(assetId);
      return null;
    }
    e.lastUsed = performance.now();
    return makeClone(e);
  }

  // 복제본을 다 쓴 뒤(장면에서 뺀 뒤) 부른다
  function release(assetId) {
    const e = entries.get(assetId);
    if (!e) return false;
    e.refs = Math.max(0, e.refs - 1);
    e.lastUsed = performance.now();
    enforce();
    return true;
  }

  // 미리 불러오기: 원본만 캐시에 둔다(장면에는 넣지 않음)
  async function preload(assetId, opts = {}) {
    const r = await acquire(assetId, { ...opts, priority: opts.priority ?? 5 });
    if (r) release(assetId);
    return !!r;
  }

  // 진행 중인 로딩을 더 기다리지 않는다(결과가 오면 바로 해제)
  function cancel(assetId) {
    const e = entries.get(assetId);
    if (!e || e.state !== 'loading') return false;
    e.cancelled = true;
    return true;
  }

  function evict(assetId) {
    const e = entries.get(assetId);
    if (!e || e.refs > 0 || e.state === 'loading') return false;
    if (e.template) tracker.release(e.template.root);   // 다른 곳에서 쓰는 Geometry·Material은 참조가 남아 해제되지 않는다
    entries.delete(assetId);
    counters.evictions += 1;
    return true;
  }

  function totalBytes() { let b = 0; for (const e of entries.values()) if (e.state === 'ready') b += e.bytes || 0; return b; }

  function enforce() {
    let guard = 0;
    while ((totalBytes() > budget || entries.size > maxEntries) && guard < 200) {
      guard += 1;
      const idle = [...entries.values()].filter((e) => e.refs === 0 && e.state === 'ready');
      if (!idle.length) break;
      idle.sort((a, b) => (b.priority - a.priority) || (a.lastUsed - b.lastUsed));
      evict(idle[0].assetId);
    }
  }

  function clearUnused() {
    let n = 0;
    for (const id of [...entries.keys()]) if (evict(id)) n += 1;
    return n;
  }

  return {
    acquire,
    release,
    preload,
    cancel,
    evict,
    clearUnused,
    setBudget(bytes) { budget = bytes; enforce(); },
    has: (id) => entries.has(id) && entries.get(id).state === 'ready',
    state: (id) => (entries.has(id) ? entries.get(id).state : 'none'),
    refs: (id) => (entries.has(id) ? entries.get(id).refs : 0),
    list: () => [...entries.values()].map((e) => ({ asset_id: e.assetId, state: e.state, refs: e.refs, bytes: e.bytes, priority: e.priority })),
    stats: () => {
      let loading = 0; let ready = 0; let refs = 0;
      for (const e of entries.values()) { if (e.state === 'loading') loading += 1; if (e.state === 'ready') ready += 1; refs += e.refs; }
      return { entries: entries.size, ready, loading, refs, bytes: totalBytes(), budget, ...counters };
    },
  };
}
