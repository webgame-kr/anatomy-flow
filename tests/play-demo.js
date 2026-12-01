// STEP 06-B 녹화·확인용(play.html 안): 사람처럼 입력창에 한 글자씩 치며 끝까지 진행한다.
// (await import('/tests/play-demo.js')).demo({ mode: 'guide', cps: 12, pause: 600, max: 99 })
// marks = 단계마다 시각(ms)과 카메라·규모·상태 → 화면 검토에 쓴다.
const $ = (id) => document.getElementById(id);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 60000) => { const t = performance.now(); while (performance.now() - t < ms) { if (fn()) return true; await sleep(30); } return false; };

export async function demo({ mode = 'guide', cps = 14, pause = 1500, max = 99, options = {} } = {}) {
  await until(() => window.__play && window.__play.game.state === 'ready');
  const { game, engine } = window.__play;
  for (const [k, v] of Object.entries(options)) game.setOption(k, v);
  const radio = document.querySelector(`#sel-mode input[value="${mode}"]`);
  if (radio) radio.checked = true;
  const t0 = performance.now();
  $('btn-start').click();
  const waiting = () => ['waiting_input', 'waiting_choice'].includes(game.state);
  const marks = [];
  for (let k = 0; k < max && game.state !== 'completed'; k += 1) {
    if (!await until(() => waiting() || game.state === 'completed', 60000)) break;
    if (game.state === 'completed') break;
    if (k === 0) await until(() => !engine.director || !engine.director.active || ['ORGAN_FOCUS', 'INTERNAL_VIEW'].includes(engine.director.mode) && !engine.camera.animating, 14000);
    await sleep(pause);
    const c = game.view.candidates[0];
    marks.push({ t: Math.round(performance.now() - t0), next: c.ko, scale: engine.scale.current, cam: engine.director ? engine.director.mode : engine.camera.mode });
    const input = $('answer');
    input.focus();
    for (const ch of c.answers[0]) { input.value += ch; input.dispatchEvent(new Event('input', { bubbles: true })); await sleep(1000 / cps); }
    const n = game.view.completed.length;
    const v = game.view.steps;
    $('btn-submit').click();
    await until(() => game.state === 'completed' || (waiting() && (game.view.completed.length !== n || game.view.steps !== v)), 60000);
  }
  await sleep(2500);
  return { ok: game.state === 'completed', seconds: +((performance.now() - t0) / 1000).toFixed(1), marks };
}
