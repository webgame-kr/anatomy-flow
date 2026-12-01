// STEP 06-B 연출 시험(play.html 안): (await import('/tests/cinema-scenarios.js')).run()
// 완료 기준 17가지를 실제 게임 화면에서 잰다. leak()은 콘텐츠를 이어서 실행한 뒤 GPU 자원이 늘지 않는지 본다.
const $ = (id) => document.getElementById(id);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 30000) => { const t = performance.now(); while (performance.now() - t < ms) { try { if (fn()) return true; } catch (e) { /* 준비 중 */ } await sleep(25); } return false; };

export async function run() {
  await until(() => window.__play && ['ready', 'error'].includes(window.__play.game.state), 90000);
  const { game, engine, session } = window.__play;
  const d = engine.director;
  const cam = engine.viewport.camera;
  const out = { pass: 0, fails: [], notes: [] };
  const ok = (name, cond, note = '') => { if (cond) out.pass += 1; else out.fails.push(`${name} ${note}`); };
  const waiting = () => ['waiting_input', 'waiting_choice'].includes(game.state);
  const dist = () => cam.position.distanceTo(engine.viewport.controls.target);
  const step = async (text) => { const n = game.view.completed.length; const v = game.view.steps; const j = game.submit(text || game.view.candidates[0].answers[0]); await until(() => (waiting() || game.state === 'completed') && (game.view.completed.length !== n || game.view.steps !== v)); return j; };
  const open = async (url, mode = 'guide') => { $('ov-done').hidden = true; if (!['ready', 'completed', 'error', 'loading'].includes(game.state)) await game.end(); await game.loadLesson(url); await game.start(mode); await until(waiting); };
  $('ov-start').hidden = true;
  game.setOption('cameraMode', 'auto'); game.setOption('cinematic', 'full'); game.setOption('reducedMotion', false);
  try {
    const records = JSON.parse(localStorage.getItem('nurseflow.records.v2') || '[]').length;
    await d.ready();
    // 1 전신에서 시작
    await open('content/lessons/cardiovascular/blood-circulation.json');
    await sleep(250);
    ok('1 전신에서 시작', d.mode === 'BODY_OVERVIEW' && d.stage.visible && dist() > 1.2, `${d.mode} ${dist().toFixed(2)}`);
    await sleep(900);
    const L0 = d.stage.levels();
    ok('1 피부·혈관이 보인다', L0.skin[0] > 0.6 && engine.anatomy.objectIdsOf('cv.right_femoral_artery').length > 0, JSON.stringify(L0));
    ok('첫 문제를 바로 풀 수 있다', waiting() && !$('answer').disabled);
    // 2·3 강조, 점진적 투명화, 4·5 접근·확대
    let maxStep = 0; let prev = L0.skin[0]; const ds = [dist()]; let jump = 0; let last = cam.position.clone();
    const iv = setInterval(() => { const s = d.stage.levels().skin[0]; maxStep = Math.max(maxStep, Math.abs(s - prev)); prev = s; const r = cam.position.distanceTo(last) / Math.max(0.01, dist()); jump = Math.max(jump, r); last = cam.position.clone(); ds.push(dist()); }, 33);
    await until(() => d.mode === 'ORGAN_FOCUS' && !engine.camera.animating, 12000);
    clearInterval(iv);
    const L1 = d.stage.levels();
    ok('3 피부가 서서히 옅어진다', L1.skin[0] < 0.2 && maxStep < 0.35, `${L1.skin[0]} 최대 변화 ${maxStep.toFixed(2)}`);
    ok('4·5 심장으로 접근', dist() < 0.6 && ds[0] > 1.2, dist().toFixed(3));
    ok('순간이동 없음', jump < 0.45, `한 번에 ${jump.toFixed(2)}`);
    // 오답이면 움직이지 않는다
    const actor = () => engine.kit.actors.get(game.lesson.actor_id).object3D;
    const a0 = actor().position.clone();
    await game.submit('틀린답xyz'); await sleep(300);
    ok('오답이면 물질·상태 그대로', actor().position.distanceTo(a0) < 1e-6 && game.view.completed.length === 0);
    await step(); await step();       // 정맥 환류 → 상대정맥
    await sleep(1500);
    // 6·7 이동과 추적
    const p0 = actor().position.clone();
    const job = game.submit('우심방');
    let followed = 0; let frames = 0; let far = 0;
    const w = setInterval(() => { if (game.state !== 'transitioning') return; frames += 1; if (engine.camera.mode === 'follow') followed += 1; far = Math.max(far, engine.viewport.controls.target.distanceTo(actor().position)); }, 30);
    await until(() => game.view.completed.includes('n.ra'), 20000); clearInterval(w); await job;
    ok('6 타이핑으로 물질 이동', actor().position.distanceTo(p0) > 0.01);
    ok('7 카메라 추적', followed > 10, `${followed}/${frames}`);
    ok('7 물질이 화면 가운데 근처', far < 0.2, far.toFixed(3));
    await sleep(1400);
    // 8 내부 관찰
    ok('8 내부 관찰', d.mode === 'INTERNAL_VIEW' && engine.viewState().applied === 'dynamic' && d.stage.levels().skin[0] < 0.08, `${d.mode} ${engine.viewState().applied}`);
    const cine = d.state().cine;
    ok('2 관련 없는 구조가 옅어진다', Object.values(cine).some((x) => x < 0.6) && Object.values(cine).some((x) => x > 0.9));
    // 13 자동 해제·재개
    engine.viewport.renderer.domElement.dispatchEvent(new WheelEvent('wheel', { deltaY: 30, bubbles: true, cancelable: true })); await sleep(60);
    ok('13 직접 돌리면 자동 카메라가 쉰다', d.userTook && !$('cine-resume').hidden);
    const c1 = cam.position.clone(); await sleep(400);
    ok('13 쉬는 동안 카메라가 멋대로 움직이지 않는다', cam.position.distanceTo(c1) < 0.002, cam.position.distanceTo(c1).toFixed(4));
    $('cine-resume').click(); await sleep(60);
    ok('13 다시 시작', !d.userTook && $('cine-resume').hidden);
    game.setOption('cameraMode', 'free');
    const f0 = cam.position.clone(); await step(); await sleep(300);
    ok('13 자유 보기에서는 카메라 고정, 학습은 진행', cam.position.distanceTo(f0) < 0.002 && game.view.completed.includes('n.tricuspid'), cam.position.distanceTo(f0).toFixed(4));
    game.setOption('cameraMode', 'auto'); game.resumeCamera();
    await step(); await step(); await step(); await step();        // 우심실 → 폐동맥판 → 폐동맥줄기 → 오른폐동맥
    // 9 규모 전환
    const cr = $('cine-crumb').textContent;
    await step();
    ok('9 규모 전환', engine.scale.current === 'micro.pulmonary' && $('cine-crumb').textContent !== cr && !d.stage.visible, engine.scale.current);
    await step();      // 호흡막
    ok('9 호흡막으로 더 확대', engine.scale.current === 'micro.membrane', engine.scale.current);
    await step();
    ok('10 전신 좌표로 이어서 복귀', engine.scale.current === engine.organSceneId() && d.stage.visible);
    while (game.state !== 'completed') { await step(); if (!['waiting_input', 'waiting_choice', 'completed'].includes(game.state)) break; }
    await until(() => !$('ov-done').hidden, 12000);
    ok('12 전신으로 복귀', ['BODY_OVERVIEW', 'RETURN_TO_BODY'].includes(d.mode) && dist() > 1.2, `${d.mode} ${dist().toFixed(2)}`);
    ok('14 기록 저장', JSON.parse(localStorage.getItem('nurseflow.records.v2') || '[]').length > records || records >= 500);
    // 확대 모형: 전신 → 콩팥 → 네프론
    await open('content/lessons/flow/urine_formation/lesson.json');
    await sleep(300);
    const roots = () => game.lesson.required_models.map((m) => engine.registry.get(engine.anatomy.get(m).asset_ids[0]).object3D.visible);
    ok('전신에서 시작(확대 모형 콘텐츠)', d.stage.visible && roots().every((v) => !v));
    await until(() => !d.stage.visible, 12000); await sleep(400);
    ok('전신 → 콩팥 → 네프론', roots().filter(Boolean).length === 1 && d.shownModel === 'fu.renal_corpuscle', `${d.shownModel} ${roots()}`);
    for (let i = 0; i < 4; i += 1) await step();
    ok('다른 모형으로 이어짐', d.shownModel === 'fu.nephron' && roots().filter(Boolean).length === 1, d.shownModel);
    // 다른 장기로: 전신으로 물러났다 다가간다
    await open('content/lessons/flow/glucose_absorption/lesson.json');
    await until(() => !d.stage.visible, 12000);
    let sawBody = false; const g = setInterval(() => { if (d.stage.visible && d.mode === 'PATH_FOLLOW') sawBody = true; }, 25);
    const first = d.shownModel; while (d.shownModel === first && game.state !== 'completed') await step();
    clearInterval(g);
    ok('10 장기 → 장기는 전신을 거쳐 이동', sawBody, `${first} → ${d.shownModel}`);
    // RAAS: 이동 경로가 없는 기전은 장기 관찰을 끼운다
    await open('content/lessons/raas/raas.json');
    // STEP 06-C: RAAS는 실제 전신 장면이다(개념 장면 없음)
    await until(() => d.mode === 'ORGAN_FOCUS', 12000);
    ok('이동 없는 기전: 실제 전신에서 콩팥', d.config.kind === 'body' && d.stage.visible && !engine.registry.has('phy.kidney'));
    await step(); ok('콩팥소체 확대', await until(() => d.bodyDetail === 'fu.renal_corpuscle', 6000));
    ok('다시 전신으로', await until(() => d.bodyDetail === null && d.stage.visible, 8000));
    // 멀미 방지
    game.setOption('reducedMotion', true);
    await open('content/lessons/cardiovascular/blood-circulation.json');
    await sleep(700);
    ok('움직임 줄이기: 이동 없이 바로 장기', !engine.camera.animating);
    await step(); await step();
    const r0 = engine.camera.mode; const jb = game.submit('우심방'); await sleep(250);
    ok('움직임 줄이기: 추적 없음', engine.camera.mode !== 'follow', r0);
    await jb; await until(waiting);
    game.setOption('reducedMotion', false);
    // 연출이 실패해도 학습은 진행
    const keep = engine.camera.flyToBox; engine.camera.flyToBox = () => { throw new Error('시험'); };
    const n = game.view.completed.length; await step(); engine.camera.flyToBox = keep;
    ok('연출 실패에도 학습 진행', game.view.completed.length === n + 1);
    // 재시작·일시정지
    game.pause(); await sleep(100); ok('일시정지', game.state === 'paused'); game.resume();
    await game.restart(); await until(waiting);
    ok('재시작', game.view.completed.length === 0 && d.stage.visible);
    // IME: 조합 중 Enter는 제출하지 않는다
    const input = $('answer'); await until(waiting); await sleep(100);
    const tries = () => game.view.correct + game.view.wrong; const t0 = tries();
    input.value = '정맥 환류';
    input.dispatchEvent(new CompositionEvent('compositionstart'));
    input.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', isComposing: true, bubbles: true, cancelable: true }));
    await sleep(250); ok('IME 조합 중 제출 안 함', tries() === t0);
    input.dispatchEvent(new CompositionEvent('compositionend', { data: '류' }));
    await until(() => tries() !== t0, 3000);
    ok('IME 조합이 끝나면 한 번 제출', tries() === t0 + 1);
    // 이름 숨김: 암기 모드 시작 길 안내에 장기 이름이 나오지 않는다
    await open('content/lessons/flow/urine_formation/lesson.json', 'memory'); window.__play.mode.set('memory');
    await sleep(400);
    ok('암기 모드 길 안내에 이름을 숨긴다', !$('cine-crumb').textContent.includes('콩팥'), $('cine-crumb').textContent);
    out.session = session.no;
  } catch (err) { out.fails.push(`예외 ${err.stack}`); }
  return out;
}

export async function leak(rounds = 2) {
  await until(() => window.__play && ['ready', 'error'].includes(window.__play.game.state), 90000);
  const { game, engine } = window.__play;
  $('ov-start').hidden = true;
  const idx = (await (await fetch('content/lessons/index.json')).json()).lessons.filter((l) => !l.id.startsWith('test.'));
  const rows = [];
  for (let r = 0; r < rounds; r += 1) for (const l of idx) {
    const t = performance.now();
    const good = await game.loadLesson(l.url); const ms = Math.round(performance.now() - t);
    await engine.director.ready(); await game.start('guide'); await sleep(500); await game.submit(game.view.candidates[0].answers[0]); await sleep(500);
    const m = engine.viewport.renderer.info; rows.push({ id: l.id, ok: good === true, ms, geo: m.memory.geometries, tex: m.memory.textures, calls: m.render.calls, tri: m.render.triangles, q: engine.quality.settings().level });
  }
  const n = idx.length; const a = rows.slice(-n); const b = rows.slice(-2 * n, -n);
  return { ok: rows.filter((x) => x.ok).length, total: rows.length, grow: a.map((x, i) => [x.id, x.geo - b[i].geo, x.tex - b[i].tex, x.q === b[i].q]).filter((x) => x[3]).filter((x) => Math.abs(x[1]) > 2 || Math.abs(x[2]) > 2), ms: rows.map((x) => x.ms).sort((x, y) => x - y)[Math.floor(rows.length / 2)], heap: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1e6) : null, stage: engine.stage.keys().length, series: ['cv.cardiac_cycle', 'mx.urine_formation'].map((id) => rows.filter((x) => x.id === id).map((x) => `${x.q}:${x.geo}/${x.tex}`)), last: rows[rows.length - 1] };
}

// 화면마다 프레임 시간 (헤드리스 개발 PC 값, 모바일 성능 아님)
export async function perf() {
  await until(() => window.__play && window.__play.game.state === 'ready', 90000);
  const { game, engine } = window.__play; $('ov-start').hidden = true; await engine.director.ready();
  const measure = (ms) => new Promise((res) => { const ts = []; const end = performance.now() + ms; const f = (t) => { ts.push(t); if (t < end) requestAnimationFrame(f); else { const g = ts.slice(1).map((x, i) => x - ts[i]).sort((x, y) => x - y); const i = engine.viewport.renderer.info; res({ ms_avg: +(g.reduce((x, y) => x + y, 0) / g.length).toFixed(1), ms_p95: +g[Math.floor(g.length * 0.95)].toFixed(1), calls: i.render.calls, tri: i.render.triangles }); } }; requestAnimationFrame(f); });
  const out = {};
  await game.start('guide'); await sleep(300); out.body = await measure(1200);
  await until(() => engine.director.mode === 'ORGAN_FOCUS' && !engine.camera.animating, 12000); out.organ = await measure(1500);
  for (let i = 0; i < 3; i += 1) { await game.submit(game.view.candidates[0].answers[0]); await until(() => ['waiting_input', 'waiting_choice'].includes(game.state)); await sleep(1200); }
  out.inside = await measure(1500);
  return out;
}
