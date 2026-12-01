// 질문이 보이는 때와 장면·카메라가 바뀌는 때를 기록한다(play.html 안에서): (await import('/tests/cue-trace.js')).trace({ steps: 5 })
// 실제 입력창·제출 단추를 쓴다. rows = { t, question, crumb, mode, cue, phase, scene, arrived }
const $ = (id) => document.getElementById(id);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 40000) => { const t = performance.now(); while (performance.now() - t < ms) { try { const v = fn(); if (v) return v; } catch (e) { /* 준비 중 */ } await sleep(30); } return false; };

export async function trace({ steps = 5, settle = 4500, wrongAt = -1, answers = null } = {}) {
  const { game, engine } = window.__play;
  await until(() => ['waiting_input', 'waiting_choice'].includes(game.state), 60000);
  const t0 = performance.now(); const rows = []; let last = '';
  const snap = () => {
    const r = { question: [...document.querySelectorAll('#q-lines li')].map((x) => x.firstChild ? x.firstChild.textContent : '').join(' / ').slice(0, 60), cue: ($('q-cue') || { textContent: '' }).textContent, crumb: $('cine-crumb').textContent, mode: engine.director.mode, phase: game.phase || '', scene: engine.scale.current, state: game.state, done: game.view ? game.view.completed.at(-1) || '' : '' };
    const k = JSON.stringify(r); if (k !== last) { last = k; rows.push({ t: Math.round(performance.now() - t0), ...r }); }
  };
  const id = setInterval(snap, 50);
  const out = { steps: [], rows };
  for (let k = 0; k < steps && game.state !== 'completed'; k += 1) {
    await until(() => ['waiting_input', 'waiting_choice'].includes(game.state));
    await sleep(settle);
    const c = game.view.candidates[0];
    const step = { next: c.node, answer: c.ko, question: (document.querySelector('#q-lines li') || { textContent: '' }).textContent.slice(0, 70), atQuestion: { crumb: $('cine-crumb').textContent, cue: ($('q-cue') || { textContent: '' }).textContent, mode: engine.director.mode, scene: engine.scale.current } };
    const put = async (txt) => { const i = $('answer'); i.focus(); i.value = ''; for (const ch of txt) { i.value += ch; i.dispatchEvent(new Event('input', { bubbles: true })); await sleep(25); } $('btn-submit').click(); };
    if (k === wrongAt) { const w0 = game.view.wrong; await put('틀린 답'); await until(() => game.view.wrong > w0); step.wrongKept = $('answer').value === '틀린 답'; await sleep(250); }
    const n = game.view.completed.length; const s = game.view.steps;
    await put((answers && answers[k]) || c.answers[0]);
    await until(() => game.state === 'completed' || (['waiting_input', 'waiting_choice'].includes(game.state) && (game.view.completed.length !== n || game.view.steps !== s)), 60000);
    step.atArrival = { crumb: $('cine-crumb').textContent, question: (document.querySelector('#q-lines li') || { textContent: '' }).textContent.slice(0, 50), phase: game.phase || '' };
    out.steps.push(step);
  }
  clearInterval(id); snap();
  return out;
}
