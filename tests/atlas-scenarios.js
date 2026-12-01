// STEP 05-E 실제 화면 시나리오(A–I)와 필수 오류 테스트. explorer.html 안에서 실행한다:
//   const m = await import('/tests/atlas-scenarios.js'); await m.run('A')
// 버튼·체크박스·입력창·캔버스에 이벤트를 보내 사용자가 하는 조작을 그대로 거친다. 결과: { passed, total, fails, notes }
const $ = (id) => document.getElementById(id);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 20000) => { const t = performance.now(); while (performance.now() - t < ms) { if (fn()) return true; await sleep(60); } return false; };
const E = () => window.__nfx;
const toolBtn = (id) => document.querySelector(`#toolbar [data-tool="${id}"]`);
const vis = (id) => E().anatomy.isVisible(id);

async function settle() { await until(() => E().manager.loadingAssets().length === 0, 60000); await until(() => !E().viewport || true); await sleep(900); }
function clickCanvas(x, y) {
  const c = E().viewport.renderer.domElement;
  const r = c.getBoundingClientRect();
  const o = { clientX: r.left + x, clientY: r.top + y, button: 0, pointerId: 1, pointerType: 'mouse', bubbles: true };
  c.dispatchEvent(new PointerEvent('pointerdown', o));
  c.dispatchEvent(new PointerEvent('pointerup', o));
}
// 구조가 화면에서 실제로 집히는 점을 찾는다(투영한 경계 상자 안을 훑음)
function pickPoint(id) {
  const e = E();
  const c = e.viewport.renderer.domElement.getBoundingClientRect();
  const want = new Set(e.anatomy.objectIdsOf(id));
  for (let i = 1; i < 24; i += 1) for (let j = 1; j < 24; j += 1) {
    const x = c.width * i / 24; const y = c.height * j / 24;
    if (document.elementFromPoint(c.left + x, c.top + y) !== e.viewport.renderer.domElement) continue;
    if (want.has(e.selection.pick(c.left + x, c.top + y))) return [x, y];
  }
  return null;
}
async function search(q) {
  const i = $('search');
  i.focus();
  i.value = q;
  $('search-results').innerHTML = '';
  i.dispatchEvent(new Event('input', { bubbles: true }));
  await until(() => document.querySelectorAll('#search-results button').length > 0, 6000);
  await until(() => ![...document.querySelectorAll('#search-results .sr-group')].some((g) => g.textContent.includes('찾는 중')), 20000);
  return [...document.querySelectorAll('#search-results button')].map((b) => b.innerText);
}
const key = (el, k, extra = {}) => el.dispatchEvent(new KeyboardEvent('keydown', { key: k, bubbles: true, cancelable: true, ...extra }));

export async function run(which) {
  let passed = 0; let total = 0;
  const fails = []; const notes = [];
  const check = (n, ok, d = '') => { total += 1; if (ok) passed += 1; else fails.push(`${n}${d ? ` — ${d}` : ''}`); };
  const e = E();
  const T = {
    async A() {
      const layer = (id) => document.querySelector(`.layer[data-layer="${id}"] input[type=checkbox]`);
      layer('muscular').click(); await settle();
      check('근육계 켜기 → 보임', e.manager.layerState('muscular').visible && vis('reg.diaphragm'));
      layer('skeletal').click(); await settle();
      check('골격계 끄기 → 안 보임', !e.manager.layerState('skeletal').visible && !vis('ana.right_femur'));
      $('lt-presets').click();
      check('관찰 조합 12개', document.querySelectorAll('#preset-list button').length === 12);
      [...document.querySelectorAll('#preset-list button')].find((b) => b.textContent.includes('내부 장기')).click(); await settle();
      check('내부 장기: 장기 보이고 피부·근육 숨김', vis('ana.liver') && !e.manager.layerState('skin').visible && !e.manager.layerState('muscular').visible);
      [...document.querySelectorAll('#preset-list button')].find((b) => b.textContent.startsWith('골격')).click(); await settle();
      check('골격 조합', vis('ana.right_femur') && !vis('cv.heart'));
      $('preset-name').value = '시험 조합'; $('preset-save').click();
      check('내 조합 저장', e.state.data.presets.some((p) => p.name === '시험 조합'));
      toolBtn('reset').click(); await settle();
      [...document.querySelectorAll('#preset-mine .go')].find((b) => b.textContent === '시험 조합').click(); await settle();
      check('내 조합 다시 불러오기', e.manager.layerState('skeletal').visible && !e.manager.layerState('heart').visible);
      e.state.deletePreset('시험 조합');
      for (const d of ['front', 'back', 'left', 'right', 'top', 'bottom']) { e.manager.direction(d); await sleep(800); }
      const v = e.viewport.camera.position.clone().sub(e.viewport.controls.target).normalize();
      check('아래쪽 시점', v.y < -0.9, `y=${v.y.toFixed(2)}`);
    },
    async B() {
      const r = await search('허파');
      check('한글 검색 "허파"', r.some((t) => t.includes('허파')), r.slice(0, 2).join('|'));
      check('결과에 계통·모델 상태 표시', r[0].includes('모델'));
      key($('search'), 'ArrowDown'); key($('search'), 'Enter');
      check('Enter로 선택', await until(() => e.manager.selected, 5000), e.manager.selected);
      await settle();
      for (const id of ['cv.right_lung', 'cv.left_lung']) { e.manager.select(id); await e.manager.focus(id); await sleep(300); check(`${id} 선택`, e.manager.selected === id && e.anatomy.meshesOf(id).length > 0); }
      const kids = (x) => (e.anatomy.get(x).children || []).map((c) => e.anatomy.get(c));
      const lobes = [...kids('cv.right_lung'), ...kids('cv.left_lung')].filter((s) => /lobe/i.test(s.name_en) || /엽/.test(s.name_ko));
      notes.push(`폐엽: ${lobes.map((s) => s.name_ko).join(', ')}`);
      check('폐엽 5개 선택 가능', lobes.filter((s) => s.objects.length).length >= 5, String(lobes.length));
      const bron = e.anatomy.list().filter((s) => /bronchus/i.test(s.name_en) && s.objects.length);
      notes.push(`기관지 구조 ${bron.length}개`);
      check('기관지 선택', bron.length > 0);
      e.manager.select('ana.lung'); await sleep(300);
      check('미세 확대 링크(허파꽈리)', !!document.querySelector('#info a[href*="fu.alveolar_acinus"]'));
      for (const q of ['femur', 'FMA7088', 'UBERON:0002113', '사구체', '헤모글로빈', 'cor', 'GFR']) { const x = await search(q); notes.push(`검색 ${q}: ${x.length}건${x[0] ? ' · ' + x[0].replace(/\n/g, ' / ') : ''}`); if (!['cor', 'GFR'].includes(q)) check(`검색 ${q}`, x.length > 0); }
      $('search').value = ''; $('search').blur();
    },
    async C() {
      await e.manager.focus('cv.heart'); e.manager.select('cv.heart'); await settle();
      const desc = [];
      const walk = (id, d = 0) => { for (const c of (e.anatomy.get(id) || { children: [] }).children || []) { if (d < 6 && !desc.includes(c)) { desc.push(c); walk(c, d + 1); } } };
      walk('cv.heart');
      const ko = desc.map((d) => e.anatomy.get(d)).filter(Boolean);
      notes.push(`심장 하위 구조 ${ko.length}: ${ko.map((s) => s.name_ko).slice(0, 20).join(', ')}`);
      check('심장 내부 구조(심방·심실 내강)', ko.some((s) => /심실|ventricle/.test(s.name_ko + s.name_en)) && ko.some((s) => /심방|atrium/.test(s.name_ko + s.name_en)));
      const valves = e.anatomy.list().filter((s) => /valve/i.test(s.name_en) && s.objects.length);
      notes.push(`Atlas 판막 구조: ${valves.map((s) => s.name_ko).join(', ') || '없음'}`);
      const play = document.querySelector('#info a[href*="play.html?lesson=cv.blood_circulation"]');
      check('혈액순환 학습 시작 링크(Atlas 정보 전달)', !!play && /from=atlas/.test(play.href) && /anatomical_id=cv\.heart/.test(play.href) && /return=/.test(play.href));
      $('a-organ').click(); await settle(); await sleep(1500);
      check('장기 집중: 나머지 흐림', !!e.materials.ghostId);
      notes.push(`장기 집중 안내: ${$('mode-banner').textContent}`);
      $('a-restore').click();
      check('전체 복원', !e.materials.ghostId && $('mode-banner').hidden);
    },
    async D() {
      await e.manager.focus('reg.right_kidney'); e.manager.select('ana.kidney'); await settle();
      check('콩팥 교재 요약·근거', /네프론/.test($('info').innerText) && /배뇨요구/.test($('info').textContent));
      check('콩팥단위 확대 링크', !!document.querySelector('#info a[href*="fu.nephron"]'));
      check('내부 구조 없음 한계 표시', /겉표면만/.test($('info').textContent));
      const byId = new Map(e.microIndex.models.map((m) => [m.id, m]));
      const nephronKids = (byId.get('fu.nephron').children || []);
      notes.push(`네프론 하위: ${nephronKids.map((k) => (byId.get(k) || {}).ko).join(', ')}`);
      check('네프론 → 사구체(콩팥소체) → 족세포 이어짐', nephronKids.some((k) => /renal_corpuscle/.test(k)) && (byId.get('fu.renal_corpuscle').children || []).includes('cell.podocyte'));
    },
    async E() {
      const rel = await e.network.net.ensureRelations();
      const has = (id, t) => (rel.relations[id] || []).some((r) => t.includes(r[0]));
      const m = e.anatomy.list().find((s) => s.anatomical_group === 'muscular' && has(s.anatomical_id, ['INNERVATES']) && has(s.anatomical_id, ['ORIGIN_ATTACHMENT', 'INSERTION_ATTACHMENT']));
      check('신경 지배·부착이 모두 있는 근육', !!m, m && m.name_en);
      if (!m) return;
      await e.manager.focus(m.anatomical_id); e.manager.select(m.anatomical_id); await settle();
      const d = document.querySelector('#info .net-panel');
      d.open = true; d.dispatchEvent(new Event('toggle'));
      await until(() => document.querySelectorAll('#info .net-group').length > 0, 8000);
      const g = [...document.querySelectorAll('#info .net-group b')].map((b) => b.textContent);
      notes.push(`${m.name_en}: ${g.join(' · ')}`);
      check('정보 패널에 신경 지배·근골격 부착 표시', g.some((x) => x.includes('신경')) && g.some((x) => x.includes('근골격')));
      check('근골격 공통 설명임을 표시', /공통 설명/.test($('info').textContent));
    },
    async F() {
      const c = e.manager.scene.compare;
      check('비교 장면(정상+병태 자산)', !!c && c.asset_ids.every((a) => e.registry.has(a)));
      const THREE = e.THREE;
      const left = new THREE.Box3(); const right = new THREE.Box3();
      for (const a of e.manager.scene.assets) (a.compare ? right : left).expandByObject(e.registry.get(a.asset_id).object3D);
      check('좌우로 나란히(겹치지 않음)', left.max.x < right.min.x, `${left.max.x.toFixed(2)} < ${right.min.x.toFixed(2)}`);
      notes.push(`배율 맞춤 ×${c.scale_ratio}`);
      check('설명·근거 표시', /근거/.test($('info').textContent) && /병태/.test($('info').textContent));
      const id = c.def.micro.id;
      const s = e.anatomy.list().find((x) => x.anatomical_id.startsWith(id + '.'));
      e.manager.select(s.anatomical_id); await sleep(300);
      check('병태 부품 선택 시 병태 표시', /병태 모델/.test($('info').textContent), s.name_ko);
      const l = e.manager.layersList().find((x) => x.id.startsWith('cmp.'));
      await e.manager.setLayerVisible(l.id, false);
      check('병태 레이어만 끄기(정상 유지)', !vis(e.anatomy.list().find((x) => (x.layer_groups || []).includes(l.groups[0]) && x.objects.length === 1 && x.kind === 'model').anatomical_id) && e.manager.layersList().filter((x) => !x.id.startsWith('cmp.') && x.visible).length > 0);
      toolBtn('reset').click(); await settle();
      check('초기화 뒤에도 좌우 배치 유지', new THREE.Box3().expandByObject(e.registry.get(c.asset_ids[0]).object3D).min.x > left.max.x - 1e-6);
    },
    async G() {
      const before = JSON.stringify(localStorage.getItem('nurseflow.records.v2'));
      const L = e.learning.quiz;
      const answersOf = (id) => L.structures.find((s) => s.id === id).answers[0];
      const startQuiz = async (type, n = '5') => {
        $('btn-quiz').click(); await sleep(150);
        document.querySelectorAll('#quiz fieldset input').forEach((c) => { if (c.checked !== (c.value === type)) c.click(); });
        $('quiz').querySelector('.qz-n').value = n;
        $('quiz').querySelector('.qz-go').click();
        return until(() => e.quiz.active, 120000);
      };
      check('이름 쓰기 시작', await startQuiz('identify'));
      await sleep(1500);
      const lab = document.querySelector('.label-layer');
      check('정답 노출 없음: 라벨·정보·경로 이름·hover 숨김', lab.hidden && getComputedStyle($('info')).display === 'none' && !e.manager.selected && $('hover-tip').hidden);
      const q1 = e.quiz.question;
      const f = $('quiz').querySelector('.qz-f input');
      f.value = answersOf(q1.target).slice(0, 1);
      let sub = 0; const form = $('quiz').querySelector('.qz-f'); form.addEventListener('submit', () => { sub += 1; });
      const ev = new KeyboardEvent('keydown', { key: 'Enter', isComposing: true, bubbles: true, cancelable: true });
      f.dispatchEvent(ev);
      check('한글 조합 중 Enter는 제출되지 않음', ev.defaultPrevented && sub === 0);
      f.value = answersOf(q1.target);
      form.requestSubmit();
      check('정답 판정(Python)', await until(() => $('quiz').querySelector('.fb.ok'), 10000), $('quiz').innerText.slice(0, 80));
      $('quiz').querySelector('.qz-next').click(); await sleep(1200);
      $('quiz').querySelector('.qz-f input').value = '틀린답'; $('quiz').querySelector('.qz-f').requestSubmit();
      check('오답 판정 + 정답·해설', await until(() => $('quiz').querySelector('.fb.no'), 10000));
      for (let i = 0; i < 4 && e.quiz.active; i += 1) {
        $('quiz').querySelector('.qz-next').click(); await sleep(900);
        if (!e.quiz.active || !$('quiz').querySelector('.qz-f')) break;
        $('quiz').querySelector('.qz-f input').value = answersOf(e.quiz.question.target); $('quiz').querySelector('.qz-f').requestSubmit();
        await until(() => $('quiz').querySelector('.fb'), 10000);
      }
      const nx = $('quiz').querySelector('.qz-next'); if (nx) nx.click();
      check('결과 화면·점수', await until(() => /\/ 5/.test($('quiz').innerText) && /80%|4 \/ 5/.test($('quiz').innerText), 15000), $('quiz').innerText.slice(0, 60));
      check('오답 구조 저장', e.state.wrongIds().length >= 1 && e.state.data.quiz.length >= 1);
      check('라벨 복구', !lab.hidden && !document.body.classList.contains('quiz-on'));
      check('기존 학습 기록(v2) 그대로', JSON.stringify(localStorage.getItem('nurseflow.records.v2')) === before);
      $('quiz').querySelector('.qz-x').click(); await sleep(400);
      check('3D에서 찾기 시작', await startQuiz('locate'));
      await settle();
      const m = await (async () => { const t = L.structures.find((s) => e.quiz.question.text.includes(`[${s.name_ko}]`)); return t; })();
      const tid = m.id;
      await e.manager.focus(tid); await settle();
      e.materials.isolateSet(e.anatomy.meshesOf(tid), 'test'); await sleep(900);
      const p = pickPoint(tid);
      check('캔버스에서 정답 구조를 집을 수 있음', !!p, m.name_ko);
      if (p) { clickCanvas(...p); check('3D 클릭으로 정답', await until(() => $('quiz').querySelector('.fb'), 10000) && !!$('quiz').querySelector('.fb.ok'), $('quiz').innerText.slice(0, 80)); }
      e.materials.clearIsolation();
      $('quiz').querySelector('.qz-x').click(); await sleep(600);
      check('그만두기 → 화면 복구', !e.quiz.active && $('quiz').hidden && !e.materials.ghostId);
      for (const t of ['relation', 'function', 'pathology', 'choice']) {
        check(`${t} 시작`, await startQuiz(t)); await sleep(700);
        check(`${t}: 선지 4개`, $('quiz').querySelectorAll('.choices button').length === 4);
        $('quiz').querySelector('.choices button').click();
        check(`${t}: 채점·정답 표시`, await until(() => $('quiz').querySelector('.fb') && $('quiz').querySelector('.choices .right'), 10000));
        $('quiz').querySelector('.qz-x').click(); await sleep(500);
      }
      check('이동 순서 시작', await startQuiz('sequence')); await sleep(500);
      check('이동 순서: 앞 순서 표시', /다음에 오는 구조/.test($('quiz').innerText));
      $('quiz').querySelector('.qz-x').click(); await sleep(400);
    },
    async H() {
      await e.manager.view('whole'); await settle();
      const snap0 = JSON.stringify(e.manager.snapshot());
      toolBtn('dissect').click(); await sleep(150);
      document.querySelector('[data-peel="skin"]').click(); await settle();
      check('표층(피부) 벗기기', !e.manager.layerState('skin').visible);
      $('tp-dc').click();
      const c = e.viewport.renderer.domElement.getBoundingClientRect();
      let hit = null;
      for (let i = 3; i < 21 && !hit; i += 1) { const x = c.width / 2 + 4; const y = c.height * i / 24; if (document.elementFromPoint(c.left + x, c.top + y) !== e.viewport.renderer.domElement) continue; const o = e.selection.pick(c.left + x, c.top + y); if (o) hit = [x, y, e.anatomy.structureForObject(o)]; }
      const n0 = e.manager.hiddenList().length;
      clickCanvas(hit[0], hit[1]); await sleep(500);
      check('클릭한 구조만 숨김', e.manager.hiddenList().length === n0 + 1 && e.manager.isHidden(hit[2]), hit[2]);
      const o2 = e.selection.pick(c.left + hit[0], c.top + hit[1]);
      check('숨긴 구조는 다시 집히지 않음', !o2 || e.anatomy.structureForObject(o2) !== hit[2]);
      $('tp-du').click(); await settle();
      check('되돌리기', !e.manager.isHidden(hit[2]));
      $('tp-dr').click(); await settle();
      check('다시', e.manager.isHidden(hit[2]));
      $('tp-dreg').value = 'thorax'; document.querySelector('[data-dl="skeletal"]').checked = true; $('tp-dgo').click(); await settle();
      check('영역 해부: 가슴 뼈만 숨김(다리뼈 유지)', e.manager.hiddenList().length > n0 + 10 && vis('ana.right_femur'));
      $('tp-dz').click(); await settle();
      check('처음 상태 = 시작 전과 같음', JSON.stringify(e.manager.snapshot()) === snap0);
      toolBtn('dissect').click(); await sleep(200);
      check('패널 닫으면 벗기기 모드 꺼짐', !e.atlas.dissectClick);
    },
    async I() {
      await e.manager.focus('cv.heart'); e.manager.select('cv.heart'); await settle();
      toolBtn('section').click(); await sleep(150);
      [...document.querySelectorAll('[name=tp-sc]')].find((r) => r.value === 'selected').click(); await sleep(150);
      check('선택 구조 단면(1평면)', e.clipping.state.enabled && e.clipping.state.multi.length === 1 && e.clipping.appliedCount === e.anatomy.meshesOf('cv.heart').length, `${e.clipping.appliedCount}`);
      document.querySelector('[data-pl="z"]').click(); document.querySelector('[data-pl="y"]').click(); await sleep(150);
      check('3평면 조합', e.clipping.planes().length === 3);
      $('tp-sc-custom').click(); await sleep(100);
      check('현재 시점으로 자르기', !!e.clipping.state.custom);
      $('tp-sc-reset').click(); await sleep(150);
      check('단면 초기화(재질 복구)', e.anatomy.meshesOf('cv.heart').every((m) => !(m.material.clippingPlanes && m.material.clippingPlanes.length)));
      const ids = e.anatomy.objectIdsOf('cv.heart');
      const pos0 = JSON.stringify(ids.map((o) => e.registry.get(o).object3D.position.toArray()));
      toolBtn('explode').click(); await sleep(150);
      const r = $('tp-ex'); r.value = '100'; r.dispatchEvent(new Event('input')); await sleep(200);
      check('분해: 구성 요소가 움직임', e.exploded.isActive && JSON.stringify(ids.map((o) => e.registry.get(o).object3D.position.toArray())) !== pos0);
      e.routeUI.play();
      toolBtn('route').click(); await sleep(200);
      const res = await e.routeUI.find('cv.left_ventricle', 'ana.glomerular_capillary', 'blood');
      e.routeUI.play();
      check('분해 중 경로 재생 막힘', !!(res && res.ok) && !e.routeUI.playing, res && res.message);
      toolBtn('explode').click(); await sleep(150);
      $('tp-exr').click(); await sleep(150);
      check('원래 위치로 정확히 복원', JSON.stringify(ids.map((o) => e.registry.get(o).object3D.position.toArray())) === pos0 && !e.exploded.isActive);
      for (const [id, n] of [['ana.vertebral_column', '척주'], ['ana.eye', '눈'], ['ana.ear', '귀']]) { for (const a of e.anatomy.get(id).asset_ids) await e.manager.ensureAsset(a); check(`분해 가능: ${n}`, e.exploded.canExplode(id)); }
      e.atlas.openPanel('explode'); await until(() => document.querySelector('[data-set="set.skull"]'), 8000); document.querySelector('[data-set="set.skull"]').click();
      await until(() => /머리뼈/.test($('tool-panel').innerText) && $('tp-ex'), 20000);
      const nSkull = e.exploded.parts('set.skull').length; notes.push(`머리뼈 묶음 구성 ${nSkull}`);
      $('tp-ex').value = '80'; $('tp-ex').dispatchEvent(new Event('input')); await sleep(200);
      check('머리뼈 분해', nSkull > 20 && e.exploded.isActive);
      $('tp-ex').dispatchEvent(new Event('change')); await sleep(1200);
      const bb = e.exploded.bounds(); const fr = new e.THREE.Frustum().setFromProjectionMatrix(new e.THREE.Matrix4().multiplyMatrices(e.viewport.camera.projectionMatrix, e.viewport.camera.matrixWorldInverse));
      check('분해한 전체가 화면 안', fr.containsPoint(bb.min) && fr.containsPoint(bb.max));
      e.atlas.openPanel(null); await sleep(200);
      check('패널 닫으면 머리뼈 원래 위치', !e.exploded.isActive && !e.materials.isolatedId);
      toolBtn('route').click(); await sleep(150);
      e.routeUI.play(); await sleep(400);
      check('경로 재생', e.routeUI.playing && e.routeUI.step === 0);
      document.querySelector('.rx-play').click();
      check('일시정지', !e.routeUI.playing);
      const k = e.routeUI.result.edges.findIndex((x) => x.path_id && e.tracedPaths[x.path_id]);
      if (k >= 0) { e.routeUI.go(k + 1); check('3D 경로 구간은 표식이 선을 따라감', e.routeUI.marker.visible); }
      const g = e.routeUI.result.edges.findIndex((x) => !x.path_id);
      e.routeUI.go(g + 1);
      check('논리 구간은 움직임을 만들지 않음', !e.routeUI.marker.visible && /논리 구간/.test(document.querySelector('.rx-now').textContent));
      document.querySelector('.rx-clear').click();
      check('경로 지우기', !e.viewport.scene.getObjectByName('route-overlay'));
    },
    async ERR() {
      // 모델 없는 구조
      const x = await search('olfactory glomerul');
      const b = [...document.querySelectorAll('#search-results button')].find((k) => /모델 없음|조사 전|원본/.test(k.innerText));
      notes.push(`모델 없는 검색 결과: ${b ? b.innerText.replace(/\n/g, ' / ') : x.slice(0, 2).join(' | ')}`);
      if (b) { b.click(); await sleep(300); check('모델 없는 구조: 설명만, 화면 유지', /3D 모델이 없습니다/.test($('info').textContent)); } else check('모델 없는 구조도 검색 결과에 나옴', false);
      // 다운로드 실패 → 다시 시도 (망가뜨린 fetch로 실제 오류 경로를 탄다)
      const asset = e.manager.scene.assets.find((a) => !e.registry.has(a.asset_id) && a.layers.includes('lymph_nodes')) || e.manager.scene.assets.find((a) => !e.registry.has(a.asset_id));
      const of = window.fetch;
      let calls = 0;
      window.fetch = (u, o) => { const url = String(u.url || u); if (url.includes(asset.url)) { calls += 1; return Promise.reject(new TypeError('Failed to fetch (test)')); } return of(u, o); };
      const ok1 = await e.manager.ensureAsset(asset.asset_id);
      check('모델 다운로드 실패를 실패로 돌려줌', ok1 === false && e.manager.failedAssets()[0].kind === 'NETWORK');
      check('실패 안내와 다시 시도 버튼', !$('asset-status').hidden && !!$('as-retry') && /다운로드 실패/.test($('asset-status').textContent));
      window.fetch = (u, o) => { const url = String(u.url || u); if (url.includes(asset.url)) calls += 1; return of(u, o); };
      calls = 0;
      $('as-retry').click();
      check('다시 시도로 복구', await until(() => e.registry.has(asset.asset_id) && e.manager.failedAssets().length === 0, 30000));
      check('실패 안내 사라짐', await until(() => $('asset-status').hidden, 4000));
      // 파일 손상
      const bad = e.manager.scene.assets.find((a) => !e.registry.has(a.asset_id));
      if (bad) {
        window.fetch = (u, o) => (String(u.url || u).includes(bad.url) ? Promise.resolve(new Response(new Uint8Array([1, 2, 3, 4, 5, 6, 7, 8]))) : of(u, o));
        await e.manager.ensureAsset(bad.asset_id);
        check('파일 손상 구분', e.manager.failedAssets().some((f) => f.asset_id === bad.asset_id && f.kind === 'CORRUPT'), JSON.stringify(e.manager.failedAssets()));
        window.fetch = of;
        await e.manager.retryFailed();
      }
      window.fetch = of;
      // 중복 로딩
      const dup = e.manager.scene.assets.find((a) => !e.registry.has(a.asset_id));
      let n = 0;
      window.fetch = (u, o) => { if (String(u.url || u).includes(dup.url)) n += 1; return of(u, o); };
      await Promise.all([e.manager.ensureAsset(dup.asset_id), e.manager.ensureAsset(dup.asset_id), e.manager.ensureAsset(dup.asset_id)]);
      window.fetch = of;
      check('같은 모델을 동시에 요청해도 한 번만 받음', n === 1, `요청 ${n}`);
      // 빠른 계통 전환
      const p1 = e.manager.soloLayers(['muscular']); const p2 = e.manager.soloLayers(['nervous_pns']); const p3 = e.manager.soloLayers(['skeletal']);
      await Promise.all([p1, p2, p3]); await settle();
      check('빠른 계통 전환: 마지막 선택만 보임', e.manager.layersList().filter((l) => !l.kind && l.visible).map((l) => l.id).join() === 'skeletal' && !vis('reg.diaphragm') && vis('ana.right_femur'));
      // 로딩 중 선택 변경
      e.manager.select('ana.stomach'); const f1 = e.manager.focus('ana.stomach'); e.manager.select('ana.right_femur'); const f2 = e.manager.focus('ana.right_femur');
      await Promise.all([f1, f2]); await sleep(1200);
      const box = e.anatomy.worldBox('ana.right_femur');
      check('늦게 끝난 이전 초점 이동은 버림', box.containsPoint(e.viewport.controls.target), e.manager.selected);
      // 투명 객체 선택
      toolBtn('reset').click(); await settle();
      await e.manager.setLayerVisible('skin', true); e.manager.setLayerOpacity('skin', 0.15);
      await e.manager.focus('ana.liver'); e.manager.setStructureVisible('x', true); await settle();
      const c = e.viewport.renderer.domElement.getBoundingClientRect();
      const oid = e.selection.pick(c.left + c.width / 2, c.top + c.height / 2);
      const sid = oid && e.anatomy.structureForObject(oid);
      check('반투명 피부 뒤 구조가 선택됨', !!sid && e.anatomy.get(sid).anatomical_group !== 'skin', sid);
      // 단축키와 한글 조합
      e.manager.select('ana.liver');
      key(window, 'Escape', { isComposing: true });
      check('조합 중 Escape는 선택을 풀지 않음', e.manager.selected === 'ana.liver');
      $('search').focus(); key($('search'), 'f');
      check('입력창에서 f는 단축키가 아님', document.activeElement === $('search'));
      $('search').blur(); key(window, 'Escape'); key(window, 'Escape');
      check('Escape로 선택 해제', e.manager.selected === null);
      // 이전 세션 이벤트: 퀴즈 시작 직후 닫기
      $('btn-quiz').click(); await sleep(100); $('quiz').querySelector('.qz-go').click(); $('quiz').querySelector('.qz-x').click();
      await sleep(4000);
      check('닫은 퀴즈의 늦은 응답은 무시', !e.quiz.active && $('quiz').hidden && !document.body.classList.contains('quiz-on'));
      // 경로 세션
      const r1 = e.network.net.route('cv.left_ventricle', 'ana.glomerular_capillary', { entity: 'blood' }); const r2 = e.network.net.route('cv.right_ventricle', 'cv.left_atrium', { entity: 'blood' });
      const [a1, a2] = await Promise.all([r1, r2]);
      check('이전 경로 탐색 응답은 버림', a1.stale === true && !a2.stale);
      // 선택 강조 후 재질 복구
      const mesh = e.anatomy.meshesOf('ana.liver')[0]; e.manager.select(null); e.manager.setLayerOpacity('digestive', 1); await sleep(100);
      const col = mesh.material.color.getHexString(); const em = mesh.material.emissive.getHexString();
      e.manager.select('ana.liver'); await sleep(50); e.manager.select(null); await sleep(50);
      check('선택 해제 후 원본 재질 복구', mesh.material.color.getHexString() === col && mesh.material.emissive.getHexString() === em);
      // 저장 기록 손상
      const { migrate } = await import('../js/atlas/atlas-state.js');
      const mg = migrate({ favorites: 'x', viewed: [], settings: null, wrong: 3 });
      check('깨진 기록은 기본값으로 복구', Array.isArray(mg.favorites) && typeof mg.viewed === 'object' && !Array.isArray(mg.viewed) && mg.settings.labelScope === 'major');
      const { createAtlasState } = await import('../js/atlas/atlas-state.js');
      const full = createAtlasState({ storage: { getItem: () => { throw new Error('x'); }, setItem: () => { throw new Error('x'); } } });
      check('저장소가 막혀도 동작', full.toggleFavorite('a', 'A') === true && full.isFavorite('a') && full.addQuizResult({ items: [], total: 0, right: 0 }) === false);
      // 자원: 반복 전환 후 증가 없음
      const mem = () => { const i = e.viewport.renderer.info.memory; return [i.geometries, i.textures]; };
      for (const l of ['skeletal', 'digestive', 'heart']) { await e.manager.soloLayers([l]); await settle(); }
      const m0 = mem();
      for (let k = 0; k < 6; k += 1) for (const l of ['skeletal', 'digestive', 'heart']) { await e.manager.soloLayers([l]); e.manager.select('cv.heart'); e.manager.select(null); await sleep(120); }
      const m1 = mem();
      notes.push(`GPU geo/tex 반복 전환 전 ${m0} → 후 ${m1}`);
      check('반복 전환 후 GPU geometry·texture 증가 없음', m1[0] <= m0[0] && m1[1] <= m0[1], `${m0} → ${m1}`);
      toolBtn('reset').click(); await settle();
    },
    async K() {   // 미세 구조(세포소기관·근절) 분해 + 관찰 수준 경로
      const id = e.manager.scene.micro.id;
      check('관찰 수준 경로와 논리적 확대 표시', /논리적 확대/.test($('crumbs').textContent) && document.querySelectorAll('#crumbs a').length >= 1, $('crumbs').textContent);
      notes.push(`${id}: ${$('crumbs').textContent}`);
      e.manager.select(id); await sleep(300);
      const n = e.exploded.parts(id).length;
      check('미세 구조 분해 가능', n >= 2, String(n));
      const ids = e.anatomy.objectIdsOf(id);
      const p0 = JSON.stringify(ids.map((o) => e.registry.get(o).object3D.position.toArray()));
      e.exploded.set(id, 1); check('분해됨', e.exploded.isActive);
      e.exploded.restore(); check('복원', JSON.stringify(ids.map((o) => e.registry.get(o).object3D.position.toArray())) === p0);
      check('상위 장기로 돌아가는 링크', [...document.querySelectorAll('#crumbs a')].some((a) => /scene=atlas/.test(a.href)));
    },
    async J() {
      const w = document.documentElement;
      check('가로 스크롤 없음', w.scrollWidth <= window.innerWidth + 1, `${w.scrollWidth}/${window.innerWidth}`);
      const r = await search('심장');
      check('모바일 검색', r.length > 0);
      const rs = $('search-results').getBoundingClientRect();
      { const r0 = $('search-results').querySelector('button').getBoundingClientRect(); check('검색 결과가 라벨·3D에 가리지 않음', !!document.elementFromPoint(r0.left + 20, r0.top + r0.height / 2).closest('#search-results')); }
      check('검색 결과가 화면 안', rs.left >= -1 && rs.right <= window.innerWidth + 1, `${rs.left}-${rs.right}`);
      key($('search'), 'Enter'); await settle(); await sleep(800);
      check('선택 → 정보 시트 열림', $('ex-right').classList.contains('open') && e.manager.selected);
      const sh = $('ex-right').getBoundingClientRect();
      // STEP 07-A: 휴대전화 폭에서는 공통 아래 메뉴 위에 놓인다
      const nav = $('nf-bottom') ? $('nf-bottom').getBoundingClientRect().top : window.innerHeight;
      check('시트가 아래 메뉴와 겹치지 않음', sh.bottom <= nav + 2, `${Math.round(sh.bottom)}/${Math.round(nav)}`);
      check('아래쪽 시트', sh.bottom >= nav - 2 && sh.top > 80, `${Math.round(sh.top)}-${Math.round(sh.bottom)}`);
      check('시트가 도구 막대에 가리지 않음', document.elementFromPoint(window.innerWidth / 2, nav - 30).closest('#ex-right') !== null);
      $('tg-right').click(); await sleep(500);
      check('시트 닫기', !$('ex-right').classList.contains('open'));
      const bts = [...document.querySelectorAll('#toolbar button')].filter((b) => b.offsetParent);
      check('도구 버튼 크기 44px 이상', bts.every((b) => b.getBoundingClientRect().height >= 44 && b.getBoundingClientRect().width >= 44), bts.map((b) => Math.round(b.getBoundingClientRect().width)).join());
      const cv = e.viewport.renderer.domElement;
      const cam0 = e.viewport.camera.position.clone();
      const rect = cv.getBoundingClientRect();
      const pe = (t, id, x, y) => cv.dispatchEvent(new PointerEvent(t, { pointerId: id, pointerType: 'touch', isPrimary: id === 11, clientX: rect.left + x, clientY: rect.top + y, button: 0, buttons: 1, bubbles: true }));
      const cap = cv.setPointerCapture; cv.setPointerCapture = () => {}; cv.releasePointerCapture = () => {};
      pe('pointerdown', 11, 150, 300); for (let k = 1; k < 10; k += 1) { pe('pointermove', 11, 150 + k * 8, 300); await sleep(16); } pe('pointerup', 11, 230, 300); await sleep(500);
      check('한 손가락 회전', e.viewport.camera.position.distanceTo(cam0) > 0.01);
      const d0 = e.viewport.camera.position.distanceTo(e.viewport.controls.target);
      pe('pointerdown', 11, 150, 300); pe('pointerdown', 12, 190, 300); for (let k = 1; k < 10; k += 1) { pe('pointermove', 11, 150 - k * 6, 300); pe('pointermove', 12, 190 + k * 6, 300); await sleep(16); } pe('pointerup', 11, 96, 300); pe('pointerup', 12, 244, 300); await sleep(500);
      check('두 손가락 확대', e.viewport.camera.position.distanceTo(e.viewport.controls.target) < d0 * 0.97, `${d0.toFixed(2)} → ${e.viewport.camera.position.distanceTo(e.viewport.controls.target).toFixed(2)}`);
      cv.setPointerCapture = cap;
      $('btn-quiz').click(); await sleep(200);
      document.querySelectorAll('#quiz fieldset input').forEach((c) => { if (c.checked !== (c.value === 'identify')) c.click(); });
      $('quiz').querySelector('.qz-go').click();
      check('모바일 퀴즈 시작', await until(() => e.quiz.active, 120000)); await sleep(1500);
      const where = () => {      // 낱개 구조를 읽고 카메라가 옮겨 가는 시간은 문제·캐시마다 다르다 → 자리 잡을 때까지 기다린다(최대 10초)
        const cvr = e.viewport.renderer.domElement.getBoundingClientRect();
        const t = e.anatomy.worldBox(e.quiz.question.target).getCenter(new e.THREE.Vector3()).project(e.viewport.camera);
        const ty = cvr.top + (1 - t.y) / 2 * cvr.height;
        const sheet = $('ex-right').getBoundingClientRect().top;
        return { ok: cvr.top >= 40 && cvr.height > 200 && Math.abs(t.x) < 1 && ty > cvr.top && ty < sheet, d: `canvas ${Math.round(cvr.top)}+${Math.round(cvr.height)} target ${Math.round(ty)} sheet ${Math.round(sheet)} ${e.quiz.question.target}` };
      };
      const t0 = performance.now();
      await until(() => where().ok, 10000); await sleep(1000);
      const pos = where();
      notes.push(`문제 구조가 자리 잡은 시간 ${Math.round(performance.now() - t0 - 1000)} ms, ${pos.d}`);
      check('퀴즈 중 3D 화면이 보이고 강조 구조가 시트 위에 있음', pos.ok, pos.d);
      const inp = $('quiz').querySelector('.qz-f input').getBoundingClientRect();
      check('입력창이 화면 안', inp.top >= 0 && inp.bottom <= window.innerHeight, `${Math.round(inp.top)}-${Math.round(inp.bottom)}`);
      $('quiz').querySelector('.qz-f input').value = e.learning.quiz.structures.find((s) => s.id === e.quiz.question.target).answers[0];
      $('quiz').querySelector('.qz-f').requestSubmit();
      check('모바일 타이핑 정답', await until(() => $('quiz').querySelector('.fb.ok'), 10000));
    },
  };
  try { await T[which](); } catch (err) { total += 1; fails.push(`예외: ${err.message} @ ${(err.stack || '').split('\n')[1] || ''}`); }
  return { which, passed, total, fails, notes };
}
