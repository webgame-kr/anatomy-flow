// STEP 06 공통 이벤트 17종 실제 실행 시험(play.html 안): (await import('/tests/event-scenarios.js')).run()
// 콘텐츠를 이어서 불러오며 GPU 자원 수가 계속 늘지 않는지도 잰다: (await import('/tests/event-scenarios.js')).chain(3)
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 30000) => { const t = performance.now(); while (performance.now() - t < ms) { try { if (fn()) return true; } catch (e) { /* 준비 중 */ } await sleep(30); } return false; };
const U = {
  infl: 'content/lessons/flow/inflammation/lesson.json', cath: 'content/lessons/flow/urinary_catheter/lesson.json', rx: 'content/lessons/flow/antihypertensive/lesson.json',
  circ: 'content/lessons/cardiovascular/blood-circulation.json', baro: 'content/lessons/baroreceptor-reflex/baroreceptor-reflex.json', glu: 'content/lessons/flow/glucose_absorption/lesson.json',
};

export async function run() {
  await until(() => window.__play && ['ready', 'error'].includes(window.__play.game.state), 60000);
  const { game, engine } = window.__play;
  const out = { pass: 0, fails: [], done: {} };
  const ok = (ev, cond, note = '') => { if (cond) { out.pass += 1; out.done[ev] = (out.done[ev] || 0) + 1; } else out.fails.push(`${ev} ${note}`); };
  for (const k of ['cameraSpeed', 'actorSpeed']) game.setOption(k, 4);
  game.setOption('cinematic', 'simple');
  document.getElementById('ov-start').hidden = true;
  const waiting = () => ['waiting_input', 'waiting_choice'].includes(game.state);
  const open = async (u, mode = 'guide') => {
    document.getElementById('ov-done').hidden = true;
    if (!['ready', 'completed', 'error', 'loading'].includes(game.state)) await game.end();
    const r = await game.loadLesson(u);
    await game.start(mode);
    await until(waiting);
    return r;
  };
  const step = async (text) => {
    const n = game.view.completed.length;
    const v = game.view.steps;
    await game.submit(text || game.view.candidates[0].answers[0]);
    await until(() => (waiting() || game.state === 'completed') && (game.view.completed.length !== n || game.view.steps !== v));
  };
  const cmds = [];
  const run0 = engine.runner.run.bind(engine.runner);
  engine.runner.run = (list) => { for (const c of list) cmds.push(c); return run0(list); };
  try {
    // 병렬·조건·이동·애니메이션
    ok('LOAD_SCENE', await open(U.infl) === true && engine.anatomy.has('cell.macrophage.vesicles'));
    await step();
    const ids = game.view.candidates.map((c) => c.node);
    ok('START_PARALLEL', ids.length === 3, JSON.stringify(ids));
    ok('WAIT_FOR_CONDITION', !ids.includes('n.inflammation.5'));
    const actor = engine.kit.actors.get(game.lesson.actor_id).object3D;
    const p0 = actor.position.clone();
    await step('혈관확장');
    ok('MOVE_ACTOR', actor.position.distanceTo(p0) > 0.01);
    ok('PLAY_ANIMATION', cmds.some((c) => c.action === 'timeline_play' && c.target === 'tl.inflammation.2'), '타임라인');
    const tl = (await (await fetch(game.lesson.scene.animations)).json()).timelines.find((t) => t.timeline_id === 'tl.inflammation.2');
    ok('START_PARALLEL', tl.steps[0].type === 'parallel' && tl.steps[0].steps.length === 2, '타임라인 병렬');
    await step('중성구');
    ok('WAIT_FOR_CONDITION', !game.view.candidates.some((c) => c.node === 'n.inflammation.5'), '한 갈래 남았을 때');
    await step('투과성');
    ok('END_PARALLEL', game.view.candidates.length === 1 && game.view.candidates[0].node === 'n.inflammation.5');
    ok('CHANGE_STATE', game.view.vars.fluid === '조직으로 빠져나감' && game.view.vars.cell === '조직으로 이동');
    // 이동 실패 → 진행하지 않음 → 복구
    const n0 = game.view.completed.length;
    game.setOption('actorSpeed', 0.5);
    const job = game.submit('포식작용');
    await until(() => game.state === 'transitioning', 4000);
    const here = actor.position.clone();
    await until(() => actor.position.distanceTo(here) > 0.01, 5000);      // 이동 앞 카메라 연출이 끝나고 실제로 움직일 때
    engine.kit.motion.cancelAll('시험');
    await job;
    ok('CHECKPOINT', game.state === 'error' && game.view.completed.length === n0, `실패 ${game.state}`);
    await game.recover();
    await until(waiting);
    game.setOption('actorSpeed', 4);
    ok('CHECKPOINT', waiting() && game.view.completed.length === n0, '복구');
    await step('포식작용');
    ok('CHECKPOINT', game.view.completed.length === n0 + 1, '복구 뒤 진행');
    while (game.state !== 'completed') await step();
    ok('COMPLETE_LESSON', game.state === 'completed');
    // 문제 종류·구조 이벤트
    await open(U.cath);
    ok('ASK_QUESTION', document.querySelectorAll('#q-panel button.opt').length === 4, '여러 개 고르기');
    const sid = 'fu.female_sagittal.urethra';
    const obj = engine.registry.get(engine.anatomy.objectIdsOf(sid)[0]).object3D;
    const cam = () => engine.camera.camera || (engine.viewport && engine.viewport.camera);
    const c0 = cam() ? cam().position.clone() : null;
    let r = await engine.runner.run([{ action: 'camera_focus', target: sid, duration: 200, wait: true }]);
    await sleep(350);
    ok('FOCUS_STRUCTURE', !r.failed && c0 && cam().position.distanceTo(c0) > 0.01, `${JSON.stringify(r.errors)} 카메라 ${!!c0}`);
    r = await engine.runner.run([{ action: 'highlight', target: sid, value: true }]);
    ok('HIGHLIGHT_STRUCTURE', !r.failed, JSON.stringify(r.errors));
    r = await engine.runner.run([{ action: 'set_visibility', target: sid, value: false }]);
    await sleep(60);
    ok('HIDE_STRUCTURE', !r.failed && obj.visible === false, JSON.stringify(r.errors));
    r = await engine.runner.run([{ action: 'set_visibility', target: sid, value: true }]);
    await sleep(60);
    ok('SHOW_STRUCTURE', !r.failed && obj.visible === true, JSON.stringify(r.errors));
    cmds.length = 0;
    for (let i = 0; i < 4; i += 1) await step();
    ok('FOCUS_STRUCTURE', cmds.some((c) => c.action === 'camera_focus'), '콘텐츠 안 이벤트');
    ok('ASK_QUESTION', document.querySelectorAll('#q-panel button.opt').length === 4, '순서');
    // 생리 상태
    await open(U.rx);
    await step();
    await step('감소');
    const snap = JSON.stringify(game.physiology || {});
    out.physiology_keys = Object.keys(game.physiology || {});
    const hr = game.physiology.vars.find((v) => v.variable_id === 'heart_rate');
    ok('CHANGE_STATE', hr && hr.level === -1, snap.slice(0, 200));
    // 신호
    cmds.length = 0;
    await open(U.baro);
    while (game.state !== 'completed') await step();
    ok('EMIT_SIGNAL', cmds.some((c) => c.action === 'signal_emit'), '신호 명령');
    // 물질 이동
    await open(U.glu);
    const a = engine.kit.actors.get(game.lesson.actor_id).object3D;
    const g0 = a.position.clone();
    await step(); await step(); await step();
    ok('TRANSFER_SUBSTANCE', a.position.distanceTo(g0) > 0.05);
    // 스케일 전환
    await open(U.circ);
    const s0 = engine.scale.current;
    let changed = false;
    for (let i = 0; i < 14 && !changed && game.state !== 'completed'; i += 1) { await step(); changed = engine.scale.current !== s0; }
    ok('SWITCH_SCALE', changed);
  } catch (err) { out.fails.push(`예외 ${err.message}`); }
  engine.runner.run = run0;
  out.events = Object.keys(out.done).length;
  return out;
}

export async function chain(rounds = 2) {
  await until(() => window.__play && ['ready', 'error'].includes(window.__play.game.state), 60000);
  const { game, engine } = window.__play;
  const idx = (await (await fetch('content/lessons/index.json')).json()).lessons.filter((l) => !l.id.startsWith('test.'));
  const info = () => (engine.renderer || engine.viewport.renderer).info.memory;
  const rows = [];
  for (let r = 0; r < rounds; r += 1) {
    for (const l of idx) {
      const t = performance.now();
      const good = await game.loadLesson(l.url);
      const ms = Math.round(performance.now() - t);
      await sleep(150);
      const m = info();
      rows.push({ id: l.id, ok: good === true, why: good === true ? '' : (game.feedback && game.feedback.text), ms, geo: m.geometries, tex: m.textures });
    }
  }
  const n = idx.length;
  const last = rows.slice(-n);
  const prev = rows.slice(-2 * n, -n);
  const grow = rounds > 1 ? last.map((x, i) => [x.id, x.geo - prev[i].geo, x.tex - prev[i].tex]).filter((g) => g[1] !== 0 || g[2] !== 0) : [];
  const ms = rows.map((x) => x.ms).sort((p, q) => p - q);
  return { loaded: rows.filter((x) => x.ok).length, total: rows.length, grow, ms_max: ms[ms.length - 1], ms_median: ms[Math.floor(ms.length / 2)], heap_mb: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1e6) : null, bad: rows.map((x, i) => [i, x.id, x.why]).filter((x) => x[2]),
    steps: rows.slice(n, 2 * n).map((x, i) => [x.id, x.tex - rows[i].tex, x.geo - rows[i].geo]), geo: last.map((x) => x.geo) };
}
