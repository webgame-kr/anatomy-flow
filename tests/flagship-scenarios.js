// STEP 07 대표 콘텐츠 시험(play.html?lesson=cv.blood_circulation 안): (await import('/tests/flagship-scenarios.js')).run()
// 전체 순환(다리·팔) · 세 모드 · 판막 · 미세 장면 · 이어서 학습 · 장면으로 · 오답 복습 · 필수 오류 시험
const $ = (id) => document.getElementById(id);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 30000) => { const t = performance.now(); while (performance.now() - t < ms) { try { if (fn()) return true; } catch (e) { /* 준비 중 */ } await sleep(25); } return false; };
const URL = 'content/lessons/cardiovascular/blood-circulation.json';

export async function run() {
  await until(() => window.__play && ['ready', 'error'].includes(window.__play.game.state), 90000);
  const { game, engine, mode, session, journey } = window.__play;
  const out = { pass: 0, fails: [] };
  const ok = (name, cond, note = '') => { if (cond) out.pass += 1; else out.fails.push(`${name} ${note}`); };
  const waiting = () => ['waiting_input', 'waiting_choice'].includes(game.state);
  const actor = () => engine.kit.actors.get(game.lesson.actor_id).object3D;
  const valve = () => engine.anim.visual.snapshot();
  for (const k of ['cameraSpeed', 'actorSpeed']) game.setOption(k, 4);
  game.setOption('cinematic', 'simple'); game.setOption('cameraMode', 'auto'); game.setOption('reducedMotion', false);
  $('ov-start').hidden = true;
  const start = async (m) => { $('ov-done').hidden = true; if (!['ready', 'completed', 'error'].includes(game.state)) await game.end(); $('ov-done').hidden = true; await game.start(m); await until(waiting); };
  const step = async (text) => { const n = game.view.completed.length; game.submit(text || game.view.candidates[0].answers[0]); await until(() => (waiting() || game.state === 'completed') && game.view.completed.length !== n); };
  const to = async (id) => { let k = 0; while (!game.view.completed.includes(id) && k < 40 && game.state !== 'completed') { await step(); k += 1; } };
  const play = async (m, branch) => {
    await start(m);
    const seen = { kinds: {}, scales: new Set(), gates: [] };
    let k = 0;
    while (game.state !== 'completed' && k < 40) {
      const cs = game.view.candidates;
      const c = cs.length > 1 ? cs[Math.min(branch, cs.length - 1)] : cs[0];
      const q = c.question; const kind = q ? q.input : 'typing'; seen.kinds[kind] = (seen.kinds[kind] || 0) + 1;
      await step(c.answers[0]);
      seen.scales.add(engine.scale.current);
      k += 1;
    }
    await until(() => !$('ov-done').hidden, 15000);
    return { k, seen, view: game.view };
  };
  try {
    // ---- 전체 순환
    let r = await play('guide', 0);
    ok('다리 순환 완주', game.state === 'completed' && r.k === 24 && r.view.completed.includes('n.leg_artery') && r.view.completed.includes('n.ivc_return') && !r.view.completed.includes('n.arm_artery'), `${r.k}`);
    ok('폐·호흡막·조직 장면을 지남', ['micro.pulmonary', 'micro.membrane', 'micro.systemic'].every((s) => r.seen.scales.has(s)), [...r.seen.scales].join());
    ok('한 바퀴 완료', r.view.vars.completed_cycles === 1);
    r = await play('guide', 1);
    ok('팔 순환 완주(상대정맥으로 돌아옴)', game.state === 'completed' && r.view.completed.includes('n.arm_artery') && r.view.completed.includes('n.svc_return') && !r.view.completed.includes('n.ivc_return'));
    // ---- 모드 차이
    const g = r.seen.kinds;
    const rm = await play('memory', 0);
    ok('암기: 순서 회상 문제가 있다', (rm.seen.kinds.order || 0) >= 4 && game.state === 'completed', JSON.stringify(rm.seen.kinds));
    const rr = await play('reasoning', 0);
    ok('추론: 선택·여러 개·예측 문제가 있다', (rr.seen.kinds.choice || 0) >= 8 && (rr.seen.kinds.multi || 0) >= 2 && game.state === 'completed', JSON.stringify(rr.seen.kinds));
    ok('세 모드의 문제 구성이 다르다', JSON.stringify(g) !== JSON.stringify(rm.seen.kinds) && JSON.stringify(rm.seen.kinds) !== JSON.stringify(rr.seen.kinds));
    // ---- 판막
    await start('guide'); await to('n.tricuspid');
    ok('삼첨판에서 방실판막 열림·반달판막 닫힘', valve()['valve.tricuspid'] === 'OPEN' && valve()['valve.mitral'] === 'OPEN' && valve()['valve.pulmonary'] === 'CLOSED' && valve()['valve.aortic'] === 'CLOSED', JSON.stringify(valve()));
    ok('HUD(가이드)에 심장주기 표시', !$('hud').hidden && $('hud').textContent.includes('심실 충만기'), $('hud').textContent.slice(0, 60));
    const rig = engine.registry.meshesOf('bp3d-cv-heart-v2-valves-rig/heart_leaflet_tv_anterior')[0];
    ok('실제 첨판 모형이 움직였다', rig && rig.morphTargetInfluences[0] > 0.9, rig && String(rig.morphTargetInfluences[0]));
    await to('n.pulm_valve');
    ok('박출: 반달판막 열림·방실판막 닫힘', valve()['valve.pulmonary'] === 'OPEN' && valve()['valve.tricuspid'] === 'CLOSED');
    const wall = engine.registry.meshesOf('bp3d-cv-heart-v2-regions/heart_wall_rv_free')[0];
    ok('우심실 벽 수축(교육용 근사)', wall && wall.morphTargetInfluences[0] > 0.9);
    await to('n.pt');
    ok('이완: 폐동맥판 닫힘·벽 이완', valve()['valve.pulmonary'] === 'CLOSED' && wall.morphTargetInfluences[0] < 0.05);
    // ---- 산소화·미세 장면
    await to('n.rpa'); ok('폐포 앞: 산소가 적음', game.view.vars.oxygenation === 'deoxygenated');
    await to('n.gas');
    ok('기체 교환 뒤: 산소가 많음', game.view.vars.oxygenation === 'oxygenated' && engine.scale.current === 'micro.membrane');
    const m0 = engine.micro.find((m) => m.def.scene_id === 'micro.membrane').root.position;
    const y = actor().position.y - m0.y;
    ok('적혈구는 혈액 공간 안(폐포 공기로 나가지 않음)', y < -0.05 && y > -0.85, y.toFixed(3));
    let top = -9; const iv = setInterval(() => { if (engine.scale.current === 'micro.membrane') top = Math.max(top, actor().position.y - m0.y); }, 15);
    await step(); clearInterval(iv);
    ok('나가는 동안에도 혈액 공간', top < -0.05, top.toFixed(3));
    ok('좌심장 쪽 실제 좌표로 복귀', engine.scale.current === engine.organSceneId());
    await to('n.systemic');
    ok('조직: 산소를 내줌', game.view.vars.oxygenation === 'deoxygenated' && engine.scale.current === 'micro.systemic');
    const sys = engine.micro.find((m) => m.def.scene_id === 'micro.systemic');
    const c0 = engine.kit.paths.findCheckpoint('cp.scap_exchange');
    ok('적혈구는 모세혈관 안', actor().position.distanceTo(engine.kit.paths.pointAt(c0.pathId, c0.cp.distance)) < 0.02);
    ok('세동맥·내피가 그려짐', sys.root.children.some((x) => x.name === 'smooth_muscle') && sys.root.children.some((x) => x.name === 'endothelium'));
    // ---- 오류 시험
    await start('guide'); await to('n.ra');
    const a0 = actor().position.clone(); const n0 = game.view.completed.length;
    await game.submit('틀린답'); await sleep(200);
    ok('오답: 이동하지 않음', actor().position.distanceTo(a0) < 1e-6 && game.view.completed.length === n0);
    const s0 = game.view.correct;
    const j = [game.submit('삼첨판'), game.submit('삼첨판'), game.submit('삼첨판')]; await Promise.all(j); await until(() => waiting() && game.view.completed.includes('n.tricuspid'));
    ok('연속 제출해도 한 번만 이동', game.view.correct === s0 + 1 && game.view.visits['n.tricuspid'] === 1, `${game.view.correct - s0}`);
    game.setOption('actorSpeed', 0.5);
    let p = game.submit('우심실'); await until(() => game.state === 'transitioning'); const h0 = actor().position.clone(); await until(() => actor().position.distanceTo(h0) > 0.001, 8000);
    game.pause(); await sleep(150); const pp = actor().position.clone(); await sleep(400);
    ok('이동 중 일시정지', game.state === 'paused' && actor().position.distanceTo(pp) < 1e-4);
    game.resume(); await sleep(100); const no = session.no;
    const rs = game.restart(); await rs; await until(waiting);
    await p; await sleep(600);
    ok('이동 중 재시작: 처음으로, 이전 세션 결과 무시', session.no > no && game.view.completed.length === 0 && waiting());
    game.setOption('actorSpeed', 4);
    await step(); await step();
    p = game.submit('우심방'); await until(() => game.state === 'transitioning'); { const q0 = actor().position.clone(); await until(() => actor().position.distanceTo(q0) > 0.002, 8000); } engine.kit.motion.cancelAll('시험'); await p;
    {
      ok('이동 취소: 진행하지 않음', game.view.completed.length === 2);
      await game.recover(); await until(waiting);
      ok('복구 뒤 다시 풀 수 있음', game.view.completed.length === 2);
    }
    // 판막이 닫혀 있으면 지나가지 않는다: 열림 타임라인이 실패하면 진행하지 않음
    await start('guide'); await to('n.ra');
    const tp = engine.anim.timeline.play; const c1 = game.view.completed.length; const v0 = actor().position.clone();
    engine.anim.timeline.play = (id, o) => (id === 'fl.fill' ? { result: { status: 'failed', reason: '시험' } } : tp(id, o));
    await game.submit('삼첨판'); await until(() => game.state === 'error', 8000);
    ok('판막이 열리지 않으면 지나가지 않음', game.state === 'error' && game.view.completed.length === c1 && actor().position.distanceTo(v0) < 0.002, `${game.state} ${actor().position.distanceTo(v0).toFixed(4)}`);
    engine.anim.timeline.play = tp; await game.recover(); await until(waiting); await step('삼첨판');
    ok('다시 열리면 지나감', game.view.completed.includes('n.tricuspid'));
    // 미세 장면 전환 실패 → 진행하지 않고 복구
    await game.loadLesson(URL); await start('guide'); await to('n.rpa');
    const ch = engine.scale.get('micro.pulmonary'); const ent = ch.enter; ch.enter = () => { throw new Error('시험'); };
    const c2 = game.view.completed.length; await game.submit('폐 모세혈관'); await until(() => game.state === 'error', 15000);
    ok('미세 장면 전환 실패: 진행하지 않음', game.state === 'error' && game.view.completed.length === c2, game.state);
    ch.enter = ent; await game.recover(); await until(waiting); await step();
    ok('복구 뒤 전환 성공', game.view.completed.includes('n.pulm_cap'));
    // 모델 로딩 실패: 전신 무대 조각이 없어도 학습 가능
    const f0 = engine.loader.loadUrl; engine.loader.loadUrl = (u, l) => (String(l).startsWith('stage:') ? Promise.reject(new Error('404')) : f0(u, l));
    await game.loadLesson('content/lessons/flow/lymph/lesson.json'); await game.start('guide'); await until(waiting); await step();
    ok('무대 모델 로딩 실패에도 학습 진행', game.view.completed.length === 1); engine.loader.loadUrl = f0;
    // 경로 누락은 불러올 때 막는다
    const L = await (await fetch(URL)).json(); const bad = JSON.parse(JSON.stringify(L)); bad.edges[3].path_id = 'cv.none';
    const of = window.fetch; window.fetch = (u, o) => (String(u).includes('blood-circulation') ? Promise.resolve(new Response(JSON.stringify(bad))) : of(u, o));
    const lr = await game.loadLesson(URL); window.fetch = of;
    ok('혈관 경로 누락: 시작하지 않고 알림', lr === false && game.state === 'error' && /Path/.test(game.feedback.text), game.feedback && game.feedback.text.slice(0, 80));
    await game.loadLesson(URL); ok('다시 불러오면 정상', game.state === 'ready');
    // ---- 이어서 학습
    await start('memory'); await to('n.pt'); await game.submit('틀림'); await until(waiting);
    const saved = session.loadProgress('cv.blood_circulation').find((x) => x.mode === 'memory');
    ok('진행이 저장됨', saved && saved.route.includes('n.pt') && saved.version === '1.0.0');
    await game.loadLesson(URL); journey.renderResume();
    ok('시작 화면에 이어서 학습', !$('resume-box').hidden && $('resume-box').textContent.includes('암기'));
    ok('이어서 시작', await game.resumeLesson(saved) === true && game.view.current === 'n.pt' && mode.id === 'memory');
    await sleep(300);
    const cp = engine.kit.paths.findCheckpoint('cp.pt');
    ok('물질이 그 자리에', actor().position.distanceTo(engine.kit.paths.pointAt(cp.pathId, cp.cp.distance)) < 0.003);
    ok('통계 유지', game.view.correct === saved.stats.correct, `${game.view.correct}/${saved.stats.correct}`);
    await step(); ok('이어서 진행', game.view.completed.includes('n.rpa'));
    localStorage.setItem('nurseflow.progress.v1', '{깨진'); ok('깨진 저장 데이터 무시', session.loadProgress('cv.blood_circulation').length === 0); await step();
    ok('깨진 뒤에도 다시 저장', session.loadProgress('cv.blood_circulation').length === 1);
    // ---- 장면으로 돌아가기
    ok('기체 교환 장면으로', await game.jumpTo('n.gas', 'guide') === true && game.view.candidates[0].node === 'n.gas' && engine.scale.current === 'micro.pulmonary', engine.scale.current);
    await step(); ok('그 장면에서 진행', game.view.current === 'n.gas');
    ok('판막 장면으로', await game.jumpTo('n.aortic_valve', 'guide') === true && game.view.candidates[0].node === 'n.aortic_valve' && engine.scale.current === engine.organSceneId());
    // ---- 오답 복습
    await start('reasoning');
    await step(); await step();
    await sleep(300); await until(waiting); const q = game.view.candidates[0]; const wr = await game.submit('전혀 아님'); ok('오답 처리', wr === 'wrong', `${wr} ${game.state}`); await until(waiting); await step();
    await to('n.ra_return'); await until(() => !$('ov-done').hidden, 15000);
    ok('결과에 오답 복습 단추', !$('btn-review').hidden, $('btn-review').textContent);
    $('btn-review').click(); await until(() => !$('ov-review').hidden);
    ok('복습 문제는 틀린 문제', journey.review && journey.review.item.node === q.node, JSON.stringify(journey.review && journey.review.item.node));
    ok('복습: 답하기 전 다음 단추·설명 숨김', getComputedStyle(document.getElementById('rv-next')).display === 'none' && getComputedStyle(document.getElementById('vp-right')).display === 'none');
    const opt = [...document.querySelectorAll('#rv-choices .opt')]; const good = q.question.choices.filter((x) => x.correct).map((x) => x.text);
    opt.filter((b) => good.includes(b.dataset.t)).forEach((b) => b.click()); document.querySelector('#rv-choices .primary').click();
    await until(() => !$('rv-next').hidden, 5000);
    ok('복습 정답 처리', $('rv-feed').textContent.startsWith('정답'));
    $('rv-next').click(); await sleep(100); ok('결과로 돌아옴', !$('ov-done').hidden && $('ov-review').hidden);
    const look = document.querySelector('#done-review .look'); look.click(); await sleep(300); ok('구조 다시 보기', !$('look-bar').hidden && $('ov-done').hidden); $('look-back').click(); ok('결과로 돌아가기', !$('ov-done').hidden);
    ok('장면으로 돌아가기 단추', document.querySelectorAll('#done-scenes button').length === 7);
    // ---- 정답 노출
    await start('memory'); await sleep(200);
    const body = document.querySelector('#viewport').innerText;
    ok('암기 모드 화면에 첫 정답이 없음', !body.includes('정맥 환류 ·') && $('hud').hidden, body.slice(0, 120));
    await to('n.pulm_cap'); await sleep(400);
    ok('암기 모드 미세 장면: 구조 이름표 숨김', [...document.querySelectorAll('.micro-label')].filter((x) => x.offsetParent && !x.hidden).every((x) => /O₂|CO₂/.test(x.textContent)), [...document.querySelectorAll('.micro-label')].filter((x) => x.offsetParent && !x.hidden).map((x) => x.textContent).join());
    ok('미니맵·구간 표시', !$('minimap').hidden && document.querySelectorAll('#journey .jp').length === 5);
    ok('구간: 폐순환', document.querySelector('#journey .jp.on').textContent === '폐순환');
  } catch (err) { out.fails.push(`예외 ${err.stack}`); }
  return out;
}
