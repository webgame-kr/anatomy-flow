// STEP 05-G 학습 완주 시험(play.html 안에서): (await import('/tests/lesson-bot.js')).run()
// 실제 입력창·제출 버튼을 쓴다. 문제마다 오답 1회(상태가 그대로인지), 중간에 일시정지·계속, 끝까지 진행, 기록 저장, 재시작, 다른 모드 시작을 확인한다.
const $ = (id) => document.getElementById(id);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 20000) => { const t = performance.now(); while (performance.now() - t < ms) { try { if (fn()) return true; } catch (e) { /* 준비 중 */ } await sleep(40); } return false; };

export async function run({ speed = 4, full = true, maxSteps = 60 } = {}) {
  const out = { id: null, steps: 0, total: 0, moved: 0, animated: 0, wrongOk: 0, fails: [], notes: [] };
  const fail = (t) => out.fails.push(t);
  if (!await until(() => window.__play && ['ready', 'error'].includes(window.__play.game.state), 90000)) { fail('준비 시간 초과'); return out; }
  const { game, engine } = window.__play;
  out.id = game.lesson && game.lesson.id;
  if (game.state === 'error') { fail(`콘텐츠 오류: ${JSON.stringify(window.__play.logs.slice(-3))}`); return out; }
  out.total = game.lesson.nodes.length;
  const before = JSON.parse(localStorage.getItem('nurseflow.records.v2') || '[]').length;
  for (const k of ['cameraSpeed', 'actorSpeed']) game.setOption(k, speed);
  game.setOption('cinematic', 'simple');
  $('ov-start').hidden = true;
  await game.start('guide');
  const nid = (n) => n.node_id || n.id;
  // 첫 문제는 입력창·버튼으로, 나머지는 같은 제출 함수(game.submit)로 낸다(버튼 연타 방지 시간에 걸리지 않게)
  let typed = 0;
  const type = async (v) => { if (typed < 2) { typed += 1; const i = $('answer'); i.value = v; i.dispatchEvent(new Event('input', { bubbles: true })); $('btn-submit').click(); await sleep(450); return; } game.submit(v); await sleep(20); };
  const waiting = () => ['waiting_input', 'waiting_choice'].includes(game.state);
  let paused = false;
  for (let k = 0; k < maxSteps && game.state !== 'completed'; k += 1) {
    if (!await until(() => waiting() || game.state === 'completed', 30000)) { fail(`${k + 1}단계 대기 실패: ${game.state} ${JSON.stringify(game.failure || '')}`); break; }
    if (game.state === 'completed') break;
    const c = game.view.candidates || [];
    const cand = c[0] && (typeof c[0] === 'string' ? c[0] : c[0].node || c[0].node_id || c[0].id || c[0].to);
    const node = game.lesson.nodes.find((n) => nid(n) === cand);
    if (!node) { fail(`후보 노드를 찾지 못함: ${JSON.stringify(c).slice(0, 160)}`); break; }
    const snap = () => JSON.stringify([game.view.current, game.view.vars || game.view.variables, (game.view.completed || []).length]);
    const s0 = snap();
    await type('틀린답xyz');
    await sleep(60); await until(() => waiting(), 8000);
    if (snap() === s0 && waiting()) out.wrongOk += 1; else fail(`${k + 1}단계 오답 뒤 상태가 바뀜`);
    const a = engine.kit.actors.get(game.lesson.actor_id);
    const p0 = a ? a.object3D.position.clone() : null;
    const q = node.question;
    const list = node.accepted_answers || node.answers;
    if (q && q.input !== 'typing' && (game.view.candidates || []).length === 1) {
      // STEP 06: 실제 문제판 버튼(선택·여러 개·순서)과 3D 구조 선택으로 답한다
      out.panel = out.panel || {};
      const btn = (text) => [...$('q-panel').querySelectorAll('button.opt')].find((b) => b.textContent.replace(/^\d+[).] /, '') === text);
      const go = () => [...$('q-panel').querySelectorAll('button.go')][0].click();
      const wrongChoice = q.input === 'choice' && q.choices.find((c) => !c.correct);
      if (wrongChoice) {
        btn(wrongChoice.text).click();
        await sleep(60); await until(() => waiting(), 8000);
        if (snap() !== s0 || !game.feedback.text.includes(wrongChoice.why)) fail(`${k + 1}단계 틀린 선택지의 까닭이 나오지 않음`);
      }
      if (q.input === 'choice') btn(q.choices.find((c) => c.correct).text).click();
      if (q.input === 'multi') { for (const c of q.choices.filter((x) => x.correct)) btn(c.text).click(); go(); }
      if (q.input === 'order') {
        [...q.items].reverse().forEach((t) => btn(t).click()); go();
        await sleep(60); await until(() => waiting(), 8000);
        if (snap() !== s0) fail(`${k + 1}단계 거꾸로 낸 순서를 맞다고 함`);
        [...$('q-panel').querySelectorAll('button.go')][1].click();
        q.items.forEach((t) => btn(t).click()); go();
      }
      if (q.input === 'pick') {
        const oidOf = (sid) => engine.anatomy.objectIdsOf(sid).find((o) => engine.anatomy.structureForObject(o) === sid);
        const bad = Object.keys(q.wrong || {})[0];
        if (bad) { engine.selection.select(oidOf(bad)); await sleep(60); await until(() => waiting(), 8000); if (snap() !== s0 || !game.feedback.text.includes(q.wrong[bad])) fail(`${k + 1}단계 틀린 구조의 설명이 나오지 않음: ${game.feedback.text}`); }
        engine.selection.select(oidOf(node.anatomical_id));
      }
      out.panel[q.input] = (out.panel[q.input] || 0) + 1;
    } else {
      await type(list[k % list.length]);      // 동의어도 번갈아 시험
    }
    await sleep(30);
    if (full && !paused && k === 2 && await until(() => game.state === 'transitioning', 1500)) {
      game.pause(); await sleep(250);
      const pp = a.object3D.position.clone(); await sleep(400);
      if (game.state !== 'paused') fail('일시정지 안 됨');
      else if (a.object3D.position.distanceTo(pp) > 1e-4) fail('일시정지 중 이동함');
      game.resume(); paused = true;
    }
    if (!await until(() => game.state === 'completed' || (waiting() && snap() !== s0), 30000)) { fail(`${k + 1}단계(${node.name_ko}) 진행 안 됨: ${game.state} ${game.feedback ? game.feedback.text : ''}`); break; }
    out.steps += 1;
    if (a && p0 && a.object3D.position.distanceTo(p0) > 1e-3) out.moved += 1;
  }
  if (game.state !== 'completed') fail(`완료되지 않음 ${out.steps}/${out.total} (${game.state})`);
  await sleep(400);
  const recs = JSON.parse(localStorage.getItem('nurseflow.records.v2') || '[]');
  const rec = recs[recs.length - 1] || {};
  if (recs.length <= before && recs.length < 500) fail('기록이 저장되지 않음'); else out.notes.push(`기록 ${rec.content_id} ${rec.completion_status} 정답 ${rec.correct_count} 오답 ${rec.wrong_count}`);
  if (rec.content_id && rec.content_id !== out.id) fail(`기록 콘텐츠가 다름 ${rec.content_id}`);
  if (full) {
    for (const m of ['memory', 'reasoning']) {
      const ov = $('ov-done'); if (ov) ov.hidden = true;
      if (game.state !== 'completed') { await game.end(); await sleep(200); }
      await game.start(m);
      if (!await until(() => waiting(), 15000)) fail(`${m} 모드 시작 실패 (${game.state})`);
      else if (window.__play.mode.id !== m) fail(`${m} 모드가 아님 ${window.__play.mode.id}`);
    }
    if (await game.restart() === false) fail('재시작 실패');
    await until(() => waiting(), 15000);
    if (!waiting()) fail(`재시작 뒤 상태 ${game.state}`);
  }
  out.ok = out.fails.length === 0;
  return out;
}
