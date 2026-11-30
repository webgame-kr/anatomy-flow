// STEP 06 화면 확인용(play.html 안): n단계까지 풀고 멈춘다. (await import('/tests/lesson-goto.js')).go({ n: 4, mode: 'memory' })
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 30000) => { const t = performance.now(); while (performance.now() - t < ms) { if (fn()) return true; await sleep(40); } return false; };

export async function go({ n = 3, mode = 'guide', wrong = null, speed = 4 } = {}) {
  await until(() => window.__play && window.__play.game.state === 'ready', 60000);
  const { game } = window.__play;
  for (const k of ['cameraSpeed', 'actorSpeed']) game.setOption(k, speed);
  document.getElementById('ov-start').hidden = true;
  await game.start(mode);
  const waiting = () => ['waiting_input', 'waiting_choice', 'completed'].includes(game.state);
  for (let i = 0; i < n; i += 1) {
    await until(waiting);
    const before = game.view.completed.length;
    await game.submit(game.view.candidates[0].answers[0]);
    await until(() => waiting() && game.view.completed.length !== before);
  }
  await until(waiting);
  if (wrong) await game.submit(wrong);
  await sleep(1500);
  return { state: game.state, node: game.view.current, next: game.view.candidates.map((c) => c.node), feedback: game.feedback && game.feedback.text };
}
