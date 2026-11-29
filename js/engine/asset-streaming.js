// Asset Streaming (STEP 04-D): 공통 매니페스트(content/assets/manifest.json)를 보고 필요한 모델만 나눠 불러온다.
// - 계통별, 장기(해부학 구조)별, 규모별, LOD 그룹별, 콘텐츠(자산 목록)별 요청을 지원한다.
// - 처음에 모든 모델을 불러오지 않는다. 요청은 우선순위 큐에 넣고 동시 로딩 수(품질 설정)만큼 처리한다.
// - 세션: 장면이 바뀌면 nextSession()을 부른다. 이전 세션의 대기 요청은 버리고, 도착한 결과는 장면에 넣지 않는다.
// - 장면에 넣기·빼기는 addModel / removeModel 콜백(Scene Manager)이 한다. 레지스트리 해제 뒤 캐시 참조를 돌려준다.

export async function loadManifest(url = 'content/assets/manifest.json') {
  const res = await fetch(url, { cache: 'no-cache' });
  if (!res.ok) throw new Error(`매니페스트를 읽지 못했습니다: ${url} (${res.status})`);
  return res.json();
}

export function createAssetStreaming({ manifest, cache, addModel, removeModel, log = () => {}, concurrency = 2 }) {
  const byId = new Map(manifest.assets.map((a) => [a.asset_id, a]));
  const queue = [];               // { asset, priority, session, resolve, reject, placement }
  const placed = new Map();       // 장면에 넣은 asset_id → { registryId, asset }
  let running = 0;
  let session = 1;
  let limit = concurrency;
  const listeners = new Set();
  const timings = [];             // { asset_id, ms, fromCache }

  function emit(kind, data) { for (const fn of listeners) fn(kind, data); }

  // ---------- 조회 ----------
  const query = {
    bySystem: (sys) => manifest.assets.filter((a) => a.anatomical_system.includes(sys) && a.lod_level === 0),
    byStructure: (anatomicalId) => manifest.assets.filter((a) => a.anatomical_ids.includes(anatomicalId) && a.lod_level === 0),
    byScale: (level) => manifest.assets.filter((a) => a.scale_level === level && a.lod_level === 0),
    lodLevels: (group) => manifest.assets.filter((a) => a.lod_group === group).sort((x, y) => x.lod_level - y.lod_level),
    get: (id) => byId.get(id) || null,
  };

  function pump() {
    while (running < limit && queue.length) {
      queue.sort((a, b) => a.priority - b.priority);
      const job = queue.shift();
      if (job.session !== session) { job.resolve(null); continue; }
      running += 1;
      const my = job.session;
      const t0 = performance.now();
      emit('loading', { asset_id: job.asset.asset_id });
      const wasCached = cache.has(job.asset.asset_id);
      cache.acquire(job.asset.asset_id, { url: job.asset.url, bytes: job.asset.file_size, priority: job.priority, isCurrent: () => my === session })
        .then((res) => {
          if (!res) { job.resolve(null); return; }       // 세션이 바뀜
          const ms = performance.now() - t0;
          timings.push({ asset_id: job.asset.asset_id, ms: Math.round(ms * 10) / 10, fromCache: wasCached });
          if (timings.length > 100) timings.shift();
          if (job.placement === false) { cache.release(job.asset.asset_id); job.resolve({ asset_id: job.asset.asset_id, preloaded: true }); return; }
          // LOD 파일은 그룹 ID로 등록한다 → 어느 수준이든 레지스트리 ID·노드 ID(anatomical 연결)가 같다
          const registryId = addModel(res, job.asset.lod_group || job.asset.asset_id, job.placement || {});
          placed.set(job.asset.asset_id, { registryId, asset: job.asset });
          emit('placed', { asset_id: job.asset.asset_id, registryId, ms });
          job.resolve({ asset_id: job.asset.asset_id, registryId, ms, fromCache: wasCached });
        }, (err) => { log(`모델 로딩 실패 (${job.asset.asset_id}): ${err.message}`, 'error'); job.resolve(null); })
        .finally(() => { running -= 1; emit('idle', {}); pump(); });
    }
  }

  // 자산 요청 (이미 장면에 있으면 다시 넣지 않는다)
  function request(assetIds, { priority = null, placement = undefined } = {}) {
    const jobs = [];
    for (const id of assetIds) {
      const asset = byId.get(id);
      if (!asset) { log(`매니페스트에 없는 자산: ${id}`, 'error'); continue; }
      if (placed.has(id)) { jobs.push(Promise.resolve({ asset_id: id, registryId: placed.get(id).registryId, already: true })); continue; }
      jobs.push(new Promise((resolve, reject) => {
        queue.push({ asset, priority: priority ?? asset.load_priority ?? 3, session, resolve, reject, placement });
      }));
    }
    pump();
    return Promise.all(jobs);
  }

  const preload = (ids) => request(ids, { priority: 9, placement: false });

  function unload(assetId) {
    const p = placed.get(assetId);
    if (!p) return false;
    removeModel(p.registryId);
    placed.delete(assetId);
    cache.release(assetId);
    emit('removed', { asset_id: assetId });
    return true;
  }

  function unloadAll() { for (const id of [...placed.keys()]) unload(id); }

  // 장면 전환: 대기 요청을 버리고, 도착할 결과를 무시한다 (장면 객체는 Scene Manager가 지운다 → 캐시 참조만 돌려준다)
  function nextSession({ keepPlaced = false } = {}) {
    session += 1;
    for (const job of queue.splice(0)) job.resolve(null);
    if (!keepPlaced) { for (const id of [...placed.keys()]) { placed.delete(id); cache.release(id); } }
    return session;
  }

  return {
    query,
    request,
    preload,
    unload,
    unloadAll,
    nextSession,
    setConcurrency(n) { if (n >= 1) { limit = n; pump(); } },
    isPlaced: (id) => placed.has(id),
    placedIds: () => [...placed.keys()],
    registryIdOf: (id) => (placed.has(id) ? placed.get(id).registryId : null),
    replacePlaced(oldId, newId, registryId) { const p = placed.get(oldId); placed.delete(oldId); placed.set(newId, { registryId, asset: byId.get(newId) }); return !!p; },
    get session() { return session; },
    get pending() { return queue.length + running; },
    timings: () => timings.slice(),
    onChange(fn) { listeners.add(fn); return () => listeners.delete(fn); },
    manifest,
  };
}
