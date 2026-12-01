// 렌더 시간 재기(개발용): GPU가 끝날 때까지 기다려 한 장면을 그리는 시간을 잰다. 화면 주사율 제한의 영향을 받지 않는다.
// (await import('/tests/play-perf.js')).render()
export async function render() {
  const { game, engine } = window.__play; const s = (m) => new Promise((r) => setTimeout(r, m));
  while (game.state !== 'ready') await s(50);
  const vp = engine.viewport; const R = vp.renderer; const gl = R.getContext(); const px = new Uint8Array(4);
  const raf = () => new Promise((res) => { const ts = []; const f = (t) => { ts.push(t); if (ts.length < 41) requestAnimationFrame(f); else res(+((ts[40] - ts[0]) / 40).toFixed(1)); }; requestAnimationFrame(f); });
  const one = async () => { const ts = []; for (let i = 0; i < 25; i += 1) { gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const t = performance.now(); R.render(vp.scene, vp.camera); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); ts.push(performance.now() - t); await s(5); } ts.sort((a, b) => a - b); return { ms: +ts[12].toFixed(2), calls: R.info.render.calls, tri: R.info.render.triangles, frame: await raf() }; };
  document.getElementById('ov-start').hidden = true; await engine.director.ready();
  const out = { body: await one() };
  await game.start('guide'); await s(8000); out.organ = await one();
  return out;
}
