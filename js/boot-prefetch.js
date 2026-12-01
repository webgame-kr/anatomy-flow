// 학습 준비물 미리 받기 (STEP 07 FINAL): 화면 코드가 준비되는 동안 모형·전신 무대·Python을 함께 받아 HTTP 캐시에 둔다.
// 실패해도 아무 영향이 없다(실제 불러오기는 각 엔진이 다시 한다). 화면·학습 상태를 바꾸지 않는다.
(() => {
  const id = new URLSearchParams(location.search).get('lesson');
  const seen = new Set();
  const get = (u, o) => fetch(u, o).catch(() => null);
  const json = (u) => get(u, { cache: 'no-cache' }).then((r) => (r && r.ok ? r.json() : null)).catch(() => null);
  // 큰 파일은 한꺼번에 6개까지만
  const queue = []; let on = 0;
  const pump = () => { while (on < 6 && queue.length) { const u = queue.shift(); on += 1; get(u).then((r) => (r ? r.arrayBuffer() : null)).catch(() => null).then(() => { on -= 1; pump(); }); } };
  const want = (u) => { if (u && !seen.has(u)) { seen.add(u); queue.push(u); pump(); } };
  // Python(Pyodide): Worker가 쓰는 주소와 같아야 캐시가 맞는다. 버전은 py-client.js에서 읽는다
  fetch('js/python/py-client.js').then((r) => r.text()).then((t) => {
    const v = (t.match(/PYODIDE_VERSION = '([\d.]+)'/) || [])[1]; if (!v) return;
    const base = `https://cdn.jsdelivr.net/pyodide/v${v}/full/`;
    for (const f of ['pyodide.js', 'pyodide.asm.js']) { const l = document.createElement('link'); l.rel = 'prefetch'; l.href = base + f; document.head.append(l); }
    for (const f of ['pyodide.asm.wasm', 'python_stdlib.zip', 'pyodide-lock.json']) get(base + f).then((r) => (r ? r.arrayBuffer() : null)).catch(() => null);
  }).catch(() => null);
  (async () => {
    const idx = await json('content/lessons/index.json'); if (!idx) return;
    const l = idx.lessons.find((x) => x.id === id) || idx.lessons[0];
    const [doc, cine, stage] = await Promise.all([json(l.url), json('content/cinema/lessons.json'), json('content/cinema/body-stage.json')]);
    const sc = doc && doc.scene; if (!sc) return;
    const def = sc.type === 'anatomy' ? await json(sc.url) : null;
    if (def) {
      const layerOn = new Set((def.layers || []).filter((x) => x.visible !== false && !x.kind).map((x) => x.layer_id || x.id));
      for (const a of def.assets || []) { const ls = a.layers || []; if (a.load !== 'lazy' || !ls.length || ls.some((x) => layerOn.has(x))) want(a.url); }
    }
    const L = cine && cine.lessons[l.id];
    if (L && stage) {
      const owned = new Set((def && def.body_owned) || []);
      const keys = ['skin', ...(L.system || []), L.start].filter((k) => k && !owned.has(k) && !(k === 'heart' && L.kind !== 'models'));
      for (const k of keys) { const g = stage.groups.find((x) => x.id === k); if (g) g.assets.forEach(want); else if (stage.organs[k]) stage.organs[k].parts.forEach((p) => want(typeof p === 'string' ? p : p.url)); }
    }
  })();
})();
