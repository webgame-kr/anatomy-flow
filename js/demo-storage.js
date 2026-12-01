// 저장 분리: 시안 미리보기(?demo=1)와 평가 모드(?eval=1)에서는 저장 키 앞에 demo. / eval.을 붙여 실제 학습 기록과 섞이지 않게 한다.
// 평가 모드는 이 탭에서 화면을 옮겨 다녀도 이어지고, ?eval=0 으로 끈다. 평소에는 아무 일도 하지 않는다.
(() => {
  const q = new URLSearchParams(location.search);
  let ev = false;
  try { if (q.get('eval') === '1') sessionStorage.setItem('nf.eval', '1'); else if (q.get('eval') === '0') sessionStorage.removeItem('nf.eval'); ev = sessionStorage.getItem('nf.eval') === '1'; } catch (e) { ev = q.get('eval') === '1'; }
  const demo = q.get('demo') === '1';
  if (!demo && !ev) return;
  const root = document.documentElement;
  let real; try { real = window.localStorage; } catch (e) { real = null; }
  if (real) {
    const P = demo ? 'demo.' : 'eval.';
    const shim = { getItem: (k) => real.getItem(P + k), setItem: (k, v) => real.setItem(P + k, v), removeItem: (k) => real.removeItem(P + k), clear() { for (const k of Object.keys(real)) if (k.startsWith(P)) real.removeItem(k); }, key: (i) => Object.keys(real).filter((k) => k.startsWith(P))[i] || null, get length() { return Object.keys(real).filter((k) => k.startsWith(P)).length; } };
    try {
      Object.defineProperty(window, 'localStorage', { value: shim, configurable: true });
      if (ev && q.get('reset') === '1') shim.clear();
      if (ev && ['low', 'medium', 'high', 'auto'].includes(q.get('quality'))) shim.setItem('nf3d.quality', q.get('quality'));
    } catch (e) { /* 막히면 원래대로 */ }
  }
  if (demo) { root.dataset.demo = '1'; return; }
  root.dataset.eval = '1';
  // 오류 화면 시험: WebGL 없음, 모형 내려받기 실패
  if (q.get('nowebgl') === '1') { const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (t, ...a) { return /webgl/.test(t) ? null : g.call(this, t, ...a); }; }
  if (q.get('fail') === 'models') { const f = window.fetch; window.fetch = (u, ...a) => (/\.glb(\?|$)/.test(String(u && u.url || u)) ? Promise.reject(new TypeError('평가 모드: 모형 내려받기 실패')) : f.call(window, u, ...a)); }
  if (q.get('fail') === 'parse') { const f = window.fetch; window.fetch = (u, ...a) => (/\.glb(\?|$)/.test(String(u && u.url || u)) ? Promise.resolve(new Response(new Uint8Array(64), { status: 200 })) : f.call(window, u, ...a)); }
  if (Number(q.get('slow')) > 0) { const f = window.fetch; const ms = Math.min(60000, Number(q.get('slow'))); window.fetch = (u, ...a) => (/\.glb(\?|$)/.test(String(u && u.url || u)) ? new Promise((r) => setTimeout(r, ms)).then(() => f.call(window, u, ...a)) : f.call(window, u, ...a)); }
  if (q.get('fail') === 'context') { const back = Number(q.get('restore')) || 0; setTimeout(() => { const x = [...document.querySelectorAll('#viewport canvas')].filter((c) => !/minimap|frame-hold/.test(c.className)).map((c) => c.getContext('webgl2') || c.getContext('webgl')).map((g) => g && g.getExtension('WEBGL_lose_context')).find(Boolean); if (x) { x.loseContext(); if (back) setTimeout(() => x.restoreContext(), back); } }, 9000); }
  if (q.get('fail') === 'python') { const W = window.Worker; window.Worker = new Proxy(W, { construct(t, a) { if (String(a[0]).includes('py-worker')) throw new Error('평가 모드: Python 실행 환경 시작 실패'); return new t(...a); } }); }
  if (q.get('fail') === 'content') { const f = window.fetch; window.fetch = (u, ...a) => (/content\/lessons\/(?!index|runs).+\.json/.test(String(u && u.url || u)) ? Promise.resolve(new Response('{깨진', { status: 200 })) : f.call(window, u, ...a)); }
  const here = document.currentScript ? document.currentScript.src : location.href;
  document.addEventListener('DOMContentLoaded', () => { import(new URL('./eval/eval-mode.js', here).href).catch((e) => console.warn('평가 모드를 열지 못했습니다', e)); });
})();
