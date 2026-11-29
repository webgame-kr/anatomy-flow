// Graphics Quality Manager (STEP 04-D): 그래픽 품질(Low·Medium·High·Ultra·Auto)을 한곳에서 정하고 각 모듈에 알린다.
// - 바꾸는 것: 배경 입자 수·최대 인스턴스, 픽셀 비율, LOD 전환 거리, 그림자·후처리(현재 엔진에 없음 → 항상 꺼짐),
//   모델 동시 로딩 수, 장식용 애니메이션, 라벨 표시 밀도.
// - 바꾸지 않는 것: 학습에 필요한 해부학 구조, Hero Actor, 핵심 설명, Python 생리·학습 상태.
// - Auto: 실제 프레임 간격을 2초 단위로 모아 판단한다. 내려갈 때는 빠르게(2구간), 올라갈 때는 느리게(5구간) 바꾸고
//   바꾼 뒤 4초는 다시 바꾸지 않는다. 올렸다가 곧 내려가면 60초 동안 올리지 않는다(왕복 방지).
//   창이 숨겨져 있으면(document.hidden) 브라우저가 프레임을 늦추므로 판단하지 않는다.
//   프레임 간격이 길어도 처리 시간이 짧고 간격이 고르면(예: 브라우저·창이 30 FPS로 묶음) 성능 문제가 아니므로 내리지 않는다.
//   (GPU가 느린 경우는 CPU 처리 시간에 드러나지 않을 수 있다 → 간격이 들쭉날쭉하면 느린 것으로 본다)

export const QUALITY_LEVELS = ['low', 'medium', 'high', 'ultra'];
export const QUALITY_PRESETS = {
  low: { pixelRatio: 1, particleDensity: 0.25, maxParticles: 800, lodDistanceScale: 0.6, shadows: false, postprocessing: false, loadConcurrency: 1, decorativeAnimation: false, labelDensity: 0.5 },
  medium: { pixelRatio: 1.25, particleDensity: 0.5, maxParticles: 2000, lodDistanceScale: 0.8, shadows: false, postprocessing: false, loadConcurrency: 2, decorativeAnimation: true, labelDensity: 0.75 },
  high: { pixelRatio: 1.5, particleDensity: 1, maxParticles: 5000, lodDistanceScale: 1, shadows: false, postprocessing: false, loadConcurrency: 3, decorativeAnimation: true, labelDensity: 1 },
  ultra: { pixelRatio: 2, particleDensity: 1.5, maxParticles: 10000, lodDistanceScale: 1.4, shadows: false, postprocessing: false, loadConcurrency: 4, decorativeAnimation: true, labelDensity: 1 },
};

export function isMobileLike() {
  const coarse = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches;
  const narrow = typeof window !== 'undefined' && Math.min(window.innerWidth, window.innerHeight) < 600;
  return coarse || narrow;
}

export function createQualityManager({ initial = 'auto', storageKey = 'nf3d.quality', targetFps = null } = {}) {
  const listeners = new Set();
  let mode = initial;
  let level = 'high';
  let lockUpUntil = 0;
  let lastChange = 0;
  let lastUp = -1e9;
  let windowStart = 0;
  let sum = 0;
  let n = 0;
  let slowWindows = 0;
  let fastWindows = 0;
  const history = [];          // Auto 판단 기록 (최근 20개)
  let lastWhy = '';
  const mobile = isMobileLike();
  const target = targetFps || (mobile ? 30 : 60);
  const budgetMs = 1000 / target;

  try { const saved = localStorage.getItem(storageKey); if (saved && (saved === 'auto' || QUALITY_LEVELS.includes(saved))) mode = saved; } catch (_) { /* 저장소 없음 */ }
  if (mode === 'auto') level = mobile ? 'medium' : 'high';
  else level = mode;

  function settings() { return { mode, level, ...QUALITY_PRESETS[level], targetFps: target }; }
  function notify(reason) { const s = settings(); for (const fn of listeners) fn(s, reason); }

  function setMode(m) {
    if (m !== 'auto' && !QUALITY_LEVELS.includes(m)) return false;
    mode = m;
    try { localStorage.setItem(storageKey, m); } catch (_) { /* 저장 실패해도 동작 */ }
    if (m !== 'auto') level = m;
    slowWindows = 0; fastWindows = 0; sum = 0; n = 0;
    lastChange = performance.now();
    notify('mode');
    return true;
  }

  function stepTo(next, why, now) {
    if (next === level) return;
    const up = QUALITY_LEVELS.indexOf(next) > QUALITY_LEVELS.indexOf(level);
    if (!up && now - lastUp < 20000) lockUpUntil = now + 60000;   // 올렸다가 곧 다시 내려감 → 한동안 올리지 않음
    if (up) lastUp = now;
    history.push({ t: Math.round(now), from: level, to: next, why });
    lastWhy = why;
    if (history.length > 20) history.shift();
    level = next;
    lastChange = now;
    slowWindows = 0; fastWindows = 0;
    notify('auto');
  }

  // 매 프레임: 실제 프레임 간격(초), 처리 시간(ms). 화면 주사율에 묶이면 간격만으로는 여유를 알 수 없어 처리 시간도 본다
  let wsum = 0;
  let sq = 0;
  function feed(intervalSec, workMs = 0) {
    if (mode !== 'auto') return;
    if (typeof document !== 'undefined' && document.hidden) { sum = 0; sq = 0; wsum = 0; n = 0; return; }
    const now = performance.now();
    if (!windowStart) windowStart = now;
    if (intervalSec > 0 && intervalSec < 1) { sum += intervalSec * 1000; sq += (intervalSec * 1000) ** 2; wsum += workMs; n += 1; }
    if (now - windowStart < 2000) return;
    const avg = n ? sum / n : 0;
    const wavg = n ? wsum / n : 0;
    const cv = n && avg ? Math.sqrt(Math.max(0, sq / n - avg * avg)) / avg : 0;   // 간격의 변동 계수
    windowStart = now; sum = 0; sq = 0; wsum = 0; n = 0;
    if (!avg || now - lastChange < 4000) return;
    const i = QUALITY_LEVELS.indexOf(level);
    const slow = avg > budgetMs * 1.3 && (wavg > budgetMs * 0.5 || cv > 0.25);
    if (slow) { slowWindows += 1; fastWindows = 0; } else if (avg < budgetMs * 1.08 && wavg < budgetMs * 0.6) { fastWindows += 1; slowWindows = 0; } else { slowWindows = 0; fastWindows = 0; }
    if (slowWindows >= 2 && i > 0) stepTo(QUALITY_LEVELS[i - 1], `평균 ${avg.toFixed(1)}ms > 목표 ${budgetMs.toFixed(1)}ms×1.3`, now);
    else if (fastWindows >= 5 && i < QUALITY_LEVELS.length - 2 && now > lockUpUntil) stepTo(QUALITY_LEVELS[i + 1], `평균 ${avg.toFixed(1)}ms로 여유`, now);
    // Auto는 Ultra까지 올리지 않는다(사용자가 직접 고를 때만)
  }

  return {
    get mode() { return mode; },
    get level() { return level; },
    get targetFps() { return target; },
    get mobile() { return mobile; },
    settings,
    setMode,
    feed,
    history: () => history.slice(),
    onChange(fn) { listeners.add(fn); return () => listeners.delete(fn); },
    apply() { notify('apply'); },
  };
}
