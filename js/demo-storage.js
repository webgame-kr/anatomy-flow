// 시안 미리보기(?demo=1)에서는 저장 키 앞에 demo.을 붙여 실제 학습 기록과 섞이지 않게 한다. 평소에는 아무 일도 하지 않는다.
(() => {
  if (!/[?&]demo=1(&|$)/.test(location.search)) return;
  let real; try { real = window.localStorage; } catch (e) { return; }
  const P = 'demo.';
  const shim = { getItem: (k) => real.getItem(P + k), setItem: (k, v) => real.setItem(P + k, v), removeItem: (k) => real.removeItem(P + k), clear() { for (const k of Object.keys(real)) if (k.startsWith(P)) real.removeItem(k); }, key: (i) => Object.keys(real).filter((k) => k.startsWith(P))[i] || null, get length() { return Object.keys(real).filter((k) => k.startsWith(P)).length; } };
  try { Object.defineProperty(window, 'localStorage', { value: shim, configurable: true }); } catch (e) { /* 막히면 원래대로 */ }
  document.documentElement.dataset.demo = '1';
})();
