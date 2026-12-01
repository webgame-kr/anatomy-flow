// 테마·앱 설정 (모든 화면 공통, 화면이 그려지기 전에 실행). 저장: LocalStorage 'nurseflow.app.v1' { theme, rail, mode }
(() => {
  const KEY = 'nurseflow.app.v1';
  const read = () => { try { const v = JSON.parse(localStorage.getItem(KEY) || '{}'); return v && typeof v === 'object' && !Array.isArray(v) ? v : {}; } catch (e) { return {}; } };
  const mq = window.matchMedia('(prefers-color-scheme: dark)');
  function apply() {
    const t = read().theme || 'light';
    try { const a = JSON.parse(localStorage.getItem('nurseflow.atlas.v1') || '{}'); if (a && a.settings && a.settings.reducedMotion) document.documentElement.dataset.motion = 'reduce'; } catch (e) { /* 없음 */ }
    document.documentElement.dataset.theme = t === 'system' ? (mq.matches ? 'dark' : 'light') : t === 'dark' ? 'dark' : 'light';
  }
  window.nfApp = {
    get: (k, d) => { const v = read()[k]; return v === undefined ? d : v; },
    set(k, v) { const o = read(); o[k] = v; try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) { /* 저장 못 해도 됨 */ } if (k === 'theme') apply(); },
  };
  apply();
  mq.addEventListener('change', apply);
  window.addEventListener('storage', (e) => { if (e.key === KEY) apply(); });
})();
