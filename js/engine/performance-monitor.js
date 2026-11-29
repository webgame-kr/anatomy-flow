// Performance Monitor (STEP 04-D): 프레임 간격·처리 시간 분포, Draw Call, 자원 수, 입자·모델 상태를 모은다.
// - 측정값만 보여 준다. GPU 메모리 사용량은 브라우저에서 정확히 알 수 없어 표시하지 않는다(Geometry·Texture 개수만).
// - 처리 시간은 onFrame + render 호출의 CPU 시간이다(GPU 완료까지 기다리지 않음).
// - 창이 숨겨져 있으면 브라우저가 프레임을 늦춘다 → 그때의 FPS는 성능 값이 아니다(hidden 표시).
// - 개발자 화면(Sandbox)에서만 패널을 붙인다. Play는 기본으로 숨긴다(?perf=1일 때만).

const RING = 600;

function percentile(sorted, p) {
  if (!sorted.length) return 0;
  const i = Math.min(sorted.length - 1, Math.max(0, Math.ceil((p / 100) * sorted.length) - 1));
  return sorted[i];
}

export function createPerformanceMonitor({ renderer, scene, providers = {} } = {}) {
  const interval = new Float32Array(RING);   // ms
  const work = new Float32Array(RING);       // ms
  let head = 0;
  let filled = 0;
  let longFrames = 0;           // 처리 시간 50 ms 이상
  let lastCalls = 0;
  let lastTriangles = 0;
  const python = [];            // 최근 Python 왕복 시간(ms)
  const samples = [];           // 0.5초마다 요약 (내보내기용)
  let recording = false;
  let lastSample = 0;
  let meshCount = 0;
  let meshCountAt = 0;

  function frame(intervalSec, workMs, info) {
    interval[head] = intervalSec * 1000;
    work[head] = workMs;
    head = (head + 1) % RING;
    if (filled < RING) filled += 1;
    if (workMs >= 50) longFrames += 1;
    if (info) { lastCalls = info.calls; lastTriangles = info.triangles; }
    const now = performance.now();
    if (recording && now - lastSample >= 500) { lastSample = now; samples.push(summary()); if (samples.length > 2000) samples.shift(); }
  }

  function recordPython(ms) { python.push(ms); if (python.length > 50) python.shift(); }

  function countMeshes() {
    const now = performance.now();
    if (now - meshCountAt < 1000 || !scene) return meshCount;
    meshCountAt = now;
    let c = 0;
    scene.traverseVisible((o) => { if (o.isMesh || o.isPoints) c += 1; });
    meshCount = c;
    return c;
  }

  function stats(arr) {
    const n = filled;
    if (!n) return { avg: 0, p50: 0, p95: 0, p99: 0, max: 0 };
    const list = Array.from(arr.subarray(0, n)).sort((a, b) => a - b);
    let s = 0;
    for (const v of list) s += v;
    return { avg: s / n, p50: percentile(list, 50), p95: percentile(list, 95), p99: percentile(list, 99), max: list[n - 1] };
  }

  const round = (v, k = 2) => Math.round(v * 10 ** k) / 10 ** k;

  function summary() {
    const iv = stats(interval);
    const wk = stats(work);
    const mem = renderer ? renderer.info.memory : { geometries: 0, textures: 0 };
    const p = {};
    for (const [k, fn] of Object.entries(providers)) { try { p[k] = fn(); } catch (_) { p[k] = null; } }
    const py = python.length ? python.reduce((a, b) => a + b, 0) / python.length : null;
    return {
      t: Math.round(performance.now()),
      hidden: typeof document !== 'undefined' ? document.hidden : false,
      fps: iv.avg > 0 ? round(1000 / iv.avg, 1) : 0,
      frame_interval_ms: { avg: round(iv.avg), p50: round(iv.p50), p95: round(iv.p95), p99: round(iv.p99), max: round(iv.max) },
      frame_work_ms: { avg: round(wk.avg, 3), p50: round(wk.p50, 3), p95: round(wk.p95, 3), p99: round(wk.p99, 3), max: round(wk.max, 3) },
      long_frames_50ms: longFrames,
      draw_calls: lastCalls,
      triangles: lastTriangles,
      geometries: mem.geometries,
      textures: mem.textures,
      visible_meshes: countMeshes(),
      python_rtt_ms: py === null ? null : round(py, 1),
      samples: filled,
      ...p,
    };
  }

  function reset() { head = 0; filled = 0; longFrames = 0; python.length = 0; }

  function toCsv(rows) {
    const flat = rows.map((r) => {
      const o = {};
      for (const [k, v] of Object.entries(r)) {
        if (v && typeof v === 'object' && !Array.isArray(v)) for (const [k2, v2] of Object.entries(v)) o[`${k}.${k2}`] = typeof v2 === 'object' ? JSON.stringify(v2) : v2;
        else o[k] = v;
      }
      return o;
    });
    const cols = [...new Set(flat.flatMap((o) => Object.keys(o)))];
    const esc = (v) => (v === null || v === undefined ? '' : (/[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v)));
    return [cols.join(','), ...flat.map((o) => cols.map((c) => esc(o[c])).join(','))].join('\n');
  }

  function download(name, text, type) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], { type }));
    a.download = name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  // 간단한 패널 (Sandbox)
  function mount(container, { quality = null } = {}) {
    container.innerHTML = '';
    const pre = document.createElement('pre');
    pre.className = 'perf-pre';
    const row = document.createElement('div');
    row.className = 'row';
    const btn = (label, fn) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.addEventListener('click', fn); row.appendChild(b); return b; };
    let sel = null;
    if (quality) {
      sel = document.createElement('select');
      sel.setAttribute('aria-label', '그래픽 품질');
      for (const m of ['auto', 'low', 'medium', 'high', 'ultra']) { const o = document.createElement('option'); o.value = m; o.textContent = m === 'auto' ? 'Auto' : m[0].toUpperCase() + m.slice(1); sel.appendChild(o); }
      sel.value = quality.mode;
      sel.addEventListener('change', () => quality.setMode(sel.value));
      row.appendChild(sel);
    }
    const rec = btn('기록 시작', () => { recording = !recording; rec.textContent = recording ? '기록 중지' : '기록 시작'; if (recording) samples.length = 0; });
    btn('초기화', reset);
    btn('JSON', () => download(`perf-${Date.now()}.json`, JSON.stringify(samples.length ? samples : [summary()], null, 1), 'application/json'));
    btn('CSV', () => download(`perf-${Date.now()}.csv`, toCsv(samples.length ? samples : [summary()]), 'text/csv'));
    container.append(row, pre);
    const timer = setInterval(() => {
      if (!container.isConnected) { clearInterval(timer); return; }
      const s = summary();
      if (sel && quality) sel.value = quality.mode;
      const q = quality ? `${quality.mode}${quality.mode === 'auto' ? ` → ${quality.level}` : ''}` : '-';
      pre.textContent = [
        `FPS ${s.fps}${s.hidden ? ' (창 숨김: 성능 값 아님)' : ''} · 품질 ${q}`,
        `프레임 간격 ms  평균 ${s.frame_interval_ms.avg} · p95 ${s.frame_interval_ms.p95} · p99 ${s.frame_interval_ms.p99}`,
        `처리 시간 ms    평균 ${s.frame_work_ms.avg} · p95 ${s.frame_work_ms.p95} · 최대 ${s.frame_work_ms.max} · 50ms 이상 ${s.long_frames_50ms}회`,
        `Draw Call ${s.draw_calls} · 삼각형 ${s.triangles.toLocaleString()} · 보이는 Mesh ${s.visible_meshes}`,
        `Geometry ${s.geometries} · Texture ${s.textures} (GPU 메모리 용량은 측정하지 않음)`,
        ...Object.entries(providers).map(([k]) => `${k}: ${fmt(s[k])}`),
        `Python 왕복 ms ${s.python_rtt_ms === null ? '-' : s.python_rtt_ms}${recording ? ` · 기록 ${samples.length}개` : ''}`,
      ].join('\n');
    }, 500);
    return { destroy() { clearInterval(timer); container.innerHTML = ''; } };
  }

  function fmt(v) {
    if (v === null || v === undefined) return '-';
    if (typeof v === 'object') return Object.entries(v).map(([k, x]) => `${k} ${typeof x === 'object' ? JSON.stringify(x) : x}`).join(' · ');
    return String(v);
  }

  return {
    frame,
    recordPython,
    summary,
    reset,
    mount,
    toCsv,
    startRecording() { recording = true; samples.length = 0; lastSample = 0; },
    stopRecording() { recording = false; return samples.slice(); },
    get samples() { return samples.slice(); },
  };
}
