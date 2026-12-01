// STEP 06-C 실제 전신 연출 시험 (play.html 안에서): (await import('/tests/body-scenarios.js')).run()
// 개념 구체 장기가 없는지, 실제 모형·좌표·투명화·카메라·상세 전환·오답·재시작·정답 노출·모델 실패를 확인한다.
import * as THREE from 'three';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 20000) => { const t = performance.now(); while (performance.now() - t < ms) { if (fn()) return true; await sleep(40); } return false; };

export async function run() {
  await until(() => window.__play && ['ready', 'error'].includes(window.__play.game.state), 60000);
  const { game, engine, mode } = window.__play;
  const D = engine.director;
  let pass = 0; const fails = []; const notes = [];
  const ok = (n, c, d = '') => { if (c) pass += 1; else fails.push(`${n}${d ? ` — ${d}` : ''}`); };
  const idx = (await (await fetch('content/lessons/index.json')).json()).lessons;
  const url = (id) => idx.find((l) => l.id === id).url;
  const waiting = () => ['waiting_input', 'waiting_choice'].includes(game.state);
  const start = async (id, m = 'guide') => { await game.loadLesson(url(id)); await D.ready(); document.getElementById('ov-start').hidden = true; await game.start(m); };
  const answer = async () => { await until(() => (waiting() && game.view.candidates.length) || game.state === 'completed'); if (game.state === 'completed') return true; if (!game.view.candidates.length) { notes.push(JSON.stringify([(window.__play.logs || []).slice(-3).map((x) => x.text || x.msg || x), game.state, game.view.current, game.view.phase, game.view.completed.length])); return false; } const n = game.view.steps; await game.submit(game.view.candidates[0].answers[0]); return until(() => game.state === 'completed' || (waiting() && game.view.steps !== n), 25000); };
  const box = (id) => engine.anatomy.worldBox(id);
  const looking = (id, k = 1.2) => { const b = box(id); const t = engine.viewport.controls.target; return b.expandByScalar(b.getSize(new THREE.Vector3()).length() * (k - 1) + 0.03).containsPoint(t); };
  const w = (id) => { const s = D.state().cine; const o = engine.anatomy.objectIdsOf(id)[0]; return s[o]; };

  const FAKE = ['phy.kidney', 'phy.liver', 'phy.lung', 'phy.adrenal', 'phy.medulla', 'phy.pituitary', 'phy.blood_pool', 'cc.lv', 'cc.rv', 'phy.nerve_symp'];
  for (const id of ['cv.raas', 'cv.baroreflex', 'cv.hemodynamics', 'cv.cardiac_cycle']) {
    await start(id);
    ok(`${id}: 개념 구체·원통 장기가 없다`, !FAKE.some((x) => engine.registry.has(x)), FAKE.filter((x) => engine.registry.has(x)).join(','));
    ok(`${id}: 전신 연출`, D.config && D.config.kind === 'body');
    ok(`${id}: 전신 무대 표시`, engine.stage.visible);
    ok(`${id}: 실제 심장 모형`, engine.registry.has('bp3d-cv-heart') && !box('cv.heart').isEmpty());
    ok(`${id}: 출처 표시`, /BodyParts3D/.test(document.getElementById('credits').textContent));
  }
  // ---- 위치 관계 (환자 왼쪽 = +x)
  await start('cv.raas');
  const c = (id) => box(id).getCenter(new THREE.Vector3());
  ok('왼콩팥이 환자 왼쪽, 오른콩팥이 오른쪽', c('reg.left_kidney').x > 0 && c('reg.right_kidney').x < 0);
  ok('부신은 콩팥 위', c('reg.left_adrenal_gland').y > c('reg.left_kidney').y && c('reg.right_adrenal_gland').y > c('reg.right_kidney').y);
  ok('간은 오른쪽 위, 콩팥보다 앞', c('ana.liver').x < 0 && c('ana.liver').y > c('reg.right_kidney').y && c('ana.liver').z > c('reg.right_kidney').z);
  ok('숨뇌·뇌하수체는 머리', c('reg.medulla_oblongata').y > 1.45 && c('ana.pituitary_gland').y > 1.5);
  ok('피부 안에 장기', engine.stage.bodyBox().containsBox(box('ana.liver')));
  // ---- 시작: 전신 → 콩팥
  await until(() => D.mode === 'ORGAN_FOCUS' && !engine.camera.animating, 12000);
  ok('전신에서 콩팥으로 다가간다', looking('ana.kidney', 1.6));
  // ---- 정답: 콩팥 → 콩팥소체 → 콩팥정맥
  const st0 = game.view.steps;
  await game.submit('틀린답');
  ok('오답: 단계·장면 그대로', game.view.steps === st0 && D.bodyDetail === null);
  const p = game.submit('레닌'); game.submit('레닌'); await p;
  ok('연속 제출해도 한 번', game.view.completed.filter((x) => x === 'n.ra.renin').length <= 1);
  await until(() => waiting() && game.view.current === 'n.ra.renin');
  ok('콩팥 강조, 허파 투명', w('reg.left_kidney') > 0.9 && w('ana.upper_lobe_of_left_lung') < 0.2, `${w('reg.left_kidney')}/${w('ana.upper_lobe_of_left_lung')}`);
  ok('콩팥소체(사구체옆세포) 확대', await until(() => D.bodyDetail === 'fu.renal_corpuscle', 6000));
  ok('상세 모형일 때 몸은 숨긴다', !engine.registry.get('bp3d-cv-heart').object3D.visible);
  ok('다시 전신 좌표로 복귀', await until(() => D.bodyDetail === null && engine.registry.get('bp3d-cv-heart').object3D.visible, 8000));
  // ---- 다음: 간 → 혈액. 확대 중 다음 정답을 내도 안전
  await game.submit(game.view.candidates[0].answers[0]);
  await until(() => waiting() && game.view.current === 'n.ra.ang1', 20000);
  ok('간으로 이동', looking('ana.liver', 1.5) || D.mode === 'MECHANISM_OVERVIEW');
  ok('신호 빛이 남지 않는다', await until(() => engine.pulse.count === 0, 4000));
  await answer(); await answer();
  ok('세동맥은 개념 모형으로 표시', await until(() => D.bodyDetail === 'detail.arteriole', 12000));
  await answer();
  ok('상세 화면에서 바로 정답 → 부신으로', looking('ana.adrenal_gland', 2.4) || D.bodyDetail === 'fu.adrenal_cortex');
  ok('부신겉질 확대', await until(() => D.bodyDetail === 'fu.adrenal_cortex', 6000));
  // ---- 재시작: 이전 연출이 끼어들지 않는다
  await game.restart(); await sleep(3200);
  ok('재시작: 상세 모형이 사라지고 전신', D.bodyDetail === null && engine.stage.visible && game.view.completed.length === 0, JSON.stringify([D.bodyDetail, engine.stage.visible, game.view.completed, game.state, D.mode]));
  // ---- 끝까지
  let guard = 0; while (game.state !== 'completed' && guard < 14) { await answer(); guard += 1; }
  ok('RAAS 완주', game.state === 'completed', game.state);
  ok('끝나면 전신', await until(() => D.mode === 'BODY_OVERVIEW' || D.mode === 'RETURN_TO_BODY', 7000));
  document.getElementById('ov-done').hidden = true;
  // ---- 압력수용체 반사: 신경 위의 빛, 경로 Actor 없음
  await start('cv.baroreflex'); await sleep(4000);
  await answer();
  let peak = 0; const iv = setInterval(() => { peak = Math.max(peak, engine.pulse.count); }, 30);
  await answer(); await answer(); clearInterval(iv);
  ok('신경 신호가 실제 신경 위의 빛', peak > 0, String(peak));
  ok('숨뇌로 카메라', looking('reg.medulla_oblongata', 2.6));
  // ---- 정답 노출: 암기 모드 첫 화면
  await start('cv.baroreflex', 'memory'); await sleep(4500);
  const text = [...document.querySelectorAll('.a-label')].filter((e) => !e.hidden).map((e) => e.textContent).join(' ') + document.getElementById('cine-crumb').textContent;
  ok('암기: 다음 정답 이름이 화면에 없다', !game.view.candidates.some((x) => x.answers.some((a) => a.length > 1 && text.includes(a))), text);
  // ---- 이름표 겹침 없음
  await start('cv.raas'); await sleep(5200);
  const rs = [...document.querySelectorAll('.a-label')].filter((e) => !e.hidden).map((e) => e.getBoundingClientRect());
  ok('이름표가 겹치지 않는다', !rs.some((a, i) => rs.some((b, j) => j > i && a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom)));
  // ---- 움직임 줄이기
  game.setOption('reducedMotion', true); await start('cv.raas'); await sleep(900);
  ok('움직임 줄이기: 바로 콩팥', looking('ana.kidney', 1.8)); game.setOption('reducedMotion', false);
  // ---- 모델 로딩 실패: 가짜 장기로 바꾸지 않는다
  const f0 = window.fetch; const lu = engine.loader.loadUrl;
  engine.loader.loadUrl = async (u, l) => { if (/urinary-whole/.test(u) && !String(l).startsWith('stage')) throw new Error('시험: 모델 없음'); return lu(u, l); };
  let failed = false;
  await game.loadLesson(url('cv.raas')); failed = game.state === 'error' || engine.anatomy.status('reg.left_kidney') === 'MISSING' || box('reg.left_kidney').isEmpty();
  ok('모델 실패: 가짜 구체로 대체하지 않고 알림', failed && !engine.registry.has('phy.kidney'), game.state);
  engine.loader.loadUrl = lu; window.fetch = f0;
  ok('다시 불러오면 정상', await game.loadLesson(url('cv.raas')) === true);
  return { pass, fails, notes };
}
