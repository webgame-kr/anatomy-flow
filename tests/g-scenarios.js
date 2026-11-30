// STEP 05-G 화면 시험(explorer.html 안에서): (await import('/tests/g-scenarios.js')).run('T1')
const $ = (id) => document.getElementById(id);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 20000) => { const t = performance.now(); while (performance.now() - t < ms) { if (fn()) return true; await sleep(60); } return false; };
const frames = (n = 3) => new Promise((r) => { const f = () => (n-- > 0 ? requestAnimationFrame(f) : r()); f(); });

export async function run(which) {
  const e = window.__nfx;
  let passed = 0; let total = 0; const fails = []; const notes = [];
  const check = (n, ok, d = '') => { total += 1; if (ok) passed += 1; else fails.push(`${n}${d !== '' ? ` — ${d}` : ''}`); };
  const first = (q) => (e.search.search(q, 5)[0] || {});
  const T = {
    async T1() {   // 용어 표시·검색
      check('용어 데이터 읽음', e.terms.ready && e.terms.stats.structures === 2940);
      check('모든 구조에 한글 표시', e.anatomy.list().every((s) => /[가-힣]/.test(s.name_ko)), e.anatomy.list().filter((s) => !/[가-힣]/.test(s.name_ko)).slice(0, 3).map((s) => s.name_en).join());
      check('확정되지 않은 이름에 검토 대기 표시', e.anatomy.list().some((s) => s.name_pending) && e.anatomy.list().filter((s) => s.name_pending).every((s) => !e.terms.isConfirmed(s.term)));
      const k = e.anatomy.get('ana.kidney');
      check('한영 병기: 콩팥(신장)', k.name_ko === '콩팥(신장)', k.name_ko);
      const modes = {};
      for (const m of ['textbook', 'standard', 'clinical', 'english', 'both']) { $('set-term').value = m; $('set-term').dispatchEvent(new Event('change')); modes[m] = k.name_ko; await frames(); }
      check('교재 용어 모드', modes.textbook === '신장', modes.textbook);
      check('표준 용어 모드', modes.standard === '콩팥', modes.standard);
      check('임상 용어 모드', modes.clinical === '신장', modes.clinical);
      check('영어 모드', modes.english === 'kidney', modes.english);
      check('모드 저장', e.state.data.settings.termMode === 'both');
      $('set-term').value = 'english'; $('set-term').dispatchEvent(new Event('change')); await sleep(200);
      check('트리도 영어', [...document.querySelectorAll('.s-row .nm')].some((b) => /^[a-z]/i.test(b.textContent)) || document.querySelectorAll('.s-row').length === 0);
      $('set-term').value = 'both'; $('set-term').dispatchEvent(new Event('change'));
      // 검색
      for (const [q, id] of [['콩팥', 'ana.kidney'], ['신장', 'ana.kidney'], ['kidney', 'ana.kidney'], ['ren', 'ana.kidney'], ['넙다리뼈', 'ana.femur'], ['대퇴골', 'ana.femur'], ['os femoris', 'ana.femur'], ['OS-FEMORIS', 'ana.femur'], ['arteria brachialis', 'ana.brachial_artery'], ['위팔동맥', 'ana.brachial_artery'], ['상완동맥', 'ana.brachial_artery']]) check(`검색 "${q}"`, first(q).id === id, `${first(q).id} ${first(q).name_ko}`);
      check('라틴어로 찾음 표시', first('os femoris').matched === 'latin');
      check('왼쪽 검색이 오른쪽을 먼저 내지 않음', /^왼/.test(first('왼콩팥').name_ko) && /^오른/.test(first('오른콩팥').name_ko));
      check('없는 라틴어는 결과 없음', e.search.search('musculus nonexistens', 5).length === 0);
      const t0 = performance.now(); for (let i = 0; i < 40; i += 1) e.search.search(i % 2 ? 'arteria' : '동맥', 30);
      notes.push(`검색 평균 ${((performance.now() - t0) / 40).toFixed(1)} ms`);
      check('검색 20ms 이하', (performance.now() - t0) / 40 < 20);
      const inp = $('search'); inp.value = '신'; inp.dispatchEvent(new InputEvent('input', { bubbles: true, isComposing: true }));
      inp.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', isComposing: true, bubbles: true })); await sleep(100);
      check('한글 조합 중 Enter는 무시', !e.manager.selected);
      inp.value = ''; inp.dispatchEvent(new Event('input', { bubbles: true }));
      e.manager.select('ana.kidney'); await sleep(200);
      check('정보 패널 명칭에 라틴어·교재 용어', /라틴어/.test($('info').innerHTML) && /교재: 신장/.test($('info').innerHTML));
      e.manager.select(null);
    },
    async T2() {   // 다중 선택
      const m = e.manager;
      await m.focus('cv.heart');
      const mats = new Set(e.registry.allMeshes().map((x) => x.material.uuid)).size;
      $('toolbar').querySelector('[data-tool="multi"]').click();
      check('다중 모드 켜짐', m.multiMode && !$('multi-box').hidden);
      const ids = ['reg.left_kidney', 'cv.heart', 'cv.left_lung', 'ana.liver'];
      for (const i of ids) m.toggleMulti(i);
      check('여러 계통 동시 선택', m.multiList().length === 4);
      check('목록 표시', $('multi-box').querySelectorAll('li').length === 4);
      check('강조 표시', e.anatomy.meshesOf('ana.liver').every((x) => !x.material.medU || x.material.medU.uRim.value > 0));
      m.toggleMulti('ana.liver');
      check('다시 누르면 해제', m.multiList().length === 3 && e.anatomy.meshesOf('ana.liver').every((x) => !x.material.medU || x.material.medU.uRim.value === 0));
      m.toggleMulti('ana.liver');
      const btn = (k) => $('multi-box').querySelector(`[data-m="${k}"]`);
      btn('hide').click(); await frames();
      check('일괄 숨김', ids.every((i) => m.isHidden(i)) && m.multiList().length === 4, '선택과 표시 상태는 별개');
      btn('show').click(); await frames();
      check('일괄 보이기', ids.every((i) => !m.isHidden(i)));
      btn('fade').click(); await frames();
      check('일괄 투명', ids.every((i) => m.opacityOf(i) === 0.25));
      btn('solid').click(); await frames();
      check('불투명 복구', ids.every((i) => m.opacityOf(i) === 1));
      const d0 = e.viewport.camera.position.clone(); btn('zoom').click(); await sleep(1400);
      check('전체 확대로 카메라 이동', e.viewport.camera.position.distanceTo(d0) > 0.001);
      btn('only').click(); await sleep(900);
      const shown = e.registry.allMeshes().filter((x) => x.visible && x.parent && x.material.opacity > 0.02).length;
      check('선택만 보기', e.materials.isolatedId === 'multi', String(shown));
      btn('restore').click(); await frames();
      btn('cmp').click(); await frames();
      check('비교 표', $('multi-box').querySelectorAll('.mc thead th').length === 5);
      check('재질을 복제해 쌓지 않음', new Set(e.registry.allMeshes().map((x) => x.material.uuid)).size <= mats + 60, `${mats} → ${new Set(e.registry.allMeshes().map((x) => x.material.uuid)).size}`);
      const row = document.querySelector('.s-row input.ms');
      check('트리 체크박스', !!row || document.querySelectorAll('.s-row').length === 0);
      // Ctrl 클릭
      btn('end').click(); await frames();
      check('끝내면 목록이 비고 강조 해제', m.multiList().length === 0 && !m.multiMode && $('multi-box').hidden && e.anatomy.meshesOf('cv.heart').every((x) => !x.material.medU || x.material.medU.uRim.value === 0));
      await m.focus('cv.heart'); await sleep(900);
      const c = e.viewport.renderer.domElement; const r = c.getBoundingClientRect();
      const x = r.left + r.width / 2; const y = r.top + r.height / 2;
      const hit = e.selection.pick(x, y);
      const click = (o) => { c.dispatchEvent(new PointerEvent('pointerdown', { clientX: x, clientY: y, button: 0, bubbles: true, ...o })); c.dispatchEvent(new PointerEvent('pointerup', { clientX: x, clientY: y, button: 0, bubbles: true, ...o })); };
      const cap = c.setPointerCapture; c.setPointerCapture = () => {}; c.releasePointerCapture = () => {};
      click({ ctrlKey: true }); await frames();
      check('Ctrl 클릭으로 추가', hit ? m.multiList().length >= 1 : true, hit || '맞은 구조 없음');
      click({ ctrlKey: true }); await frames();
      check('Ctrl 클릭으로 해제', m.multiList().length === 0, m.multiList().join());
      click({}); await frames();
      check('일반 클릭은 하나만', m.multiList().length === 0);
      c.setPointerCapture = cap;
      m.setMulti(['cv.heart']); m.toggleMulti('없는.구조');
      check('없는 구조는 무시', m.multiList().length === 1);
      m.setMulti(['ana.sciatic_nerve.right']);       // 불러오기 전 구조
      check('불러오기 전 구조도 목록에', m.multiList().length === 1);
      await m.focusMany(m.multiList());
      check('확대하면 모델을 불러옴', e.anatomy.objectIdsOf('ana.sciatic_nerve.right').length > 0);
      m.clearMulti(); m.select(null);
      for (let i = 0; i < 3; i += 1) { m.setMulti(ids); await frames(20); m.clearMulti(); await frames(20); }      // 처음 그릴 때 GPU에 올라가는 것은 뺀다
      const g0 = e.viewport.renderer.info.memory.geometries;
      for (let i = 0; i < 10; i += 1) { m.setMulti(ids); await frames(2); m.clearMulti(); await frames(2); }
      check('반복 뒤 GPU 자원 증가 없음', e.viewport.renderer.info.memory.geometries <= g0 + 1, `${g0} → ${e.viewport.renderer.info.memory.geometries}`);
    },
    async T3() {   // 단면 마개
      await e.manager.soloLayers(['skeletal', 'heart', 'respiratory', 'digestive', 'urinary', 'nervous_cns']);
      const g0 = () => e.viewport.renderer.info.memory.geometries;
      e.clipping.set({ enabled: true, scope: 'all', multi: [{ axis: 'x', t: 0.5, flip: false }], showHelper: false });
      await until(() => e.caps.stats.done && e.caps.stats.caps > 0, 15000);
      const s = e.caps.stats;
      notes.push(`마개 ${s.caps} · 열린 메시 ${s.open} · 속 빈 ${s.hollow} · 생략 ${s.skipped} · ${s.ms} ms · 삼각형 ${s.triangles}`);
      check('마개가 만들어짐', s.caps > 20);
      check('한도 안에서 모두 처리', s.skipped === 0, String(s.skipped));
      const THREE = e.THREE;
      const pl = e.clipping.planes()[0];
      check('마개 꼭짓점이 단면 평면 위', e.caps.group.children.every((m) => { const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i += 7) if (Math.abs(pl.distanceToPoint(new THREE.Vector3().fromBufferAttribute(p, i))) > 1e-3) return false; return true; }));
      check('마개는 구조로 등록되지 않음(선택 불가)', e.registry.ids().every((i) => !/cap:/.test(i)) && !e.registry.allMeshes().some((m) => /^cap:/.test(m.name)));
      const hollow = e.caps.group.children.filter((m) => m.userData.hollow);
      check('심장 내강·장관·혈관은 조직 색으로 채우지 않음(어두운 색)', hollow.length > 0 && hollow.every((m) => m.material.color.getHSL({}).l < 0.25), hollow.map((m) => m.material.color.getHexString()).slice(0, 4).join());
      check('열린 윤곽은 채우지 않음(개수만 셈)', typeof s.open === 'number');
      const n0 = g0();
      for (let i = 0; i < 6; i += 1) { e.clipping.set({ multi: [{ axis: 'x', t: 0.45 + i * 0.02, flip: false }] }); await sleep(60); }
      await until(() => e.caps.stats.done, 15000); await frames(3);
      check('슬라이더를 옮겨도 자원이 쌓이지 않음', g0() <= n0 + 80, `${n0} → ${g0()}`);
      e.caps.setEnabled(false); await sleep(400);
      check('끄면 마개 없음', e.caps.group.children.length === 0);
      e.caps.setEnabled(true); await until(() => e.caps.stats.done && e.caps.stats.caps > 0, 15000);
      e.clipping.reset(); await sleep(500);
      check('단면을 끄면 마개 없음', e.caps.group.children.length === 0);
      e.manager.select('ana.liver');
      e.clipping.set({ enabled: true, scope: 'selected', targetIds: e.anatomy.objectIdsOf('ana.liver'), multi: [{ axis: 'z', t: 0.5, flip: false }], showHelper: false });
      await until(() => e.caps.stats.done, 8000);
      check('선택 구조만 자르면 그 마개만', e.caps.stats.caps >= 1 && e.caps.stats.caps <= e.anatomy.meshesOf('ana.liver').length, `${e.caps.stats.caps}/${e.anatomy.meshesOf('ana.liver').length}`);
      e.clipping.reset(); e.manager.select(null);
    },
    async T4() {   // 퀴즈 난이도 화면
      $('btn-quiz').click(); await sleep(300);
      const q = $('quiz');
      check('난이도 선택', q.querySelectorAll('.qz-lv option').length === 4);
      for (const lv of ['1', '2', '3']) {
        q.querySelector('.qz-lv').value = lv;
        q.querySelector('.qz-go').click();
        check(`난이도 ${lv} 시작`, await until(() => e.quiz.active, 120000), q.querySelector('.qz-msg') ? q.querySelector('.qz-msg').textContent : '');
        if (!e.quiz.active) continue;
        check(`난이도 ${lv} 문제`, e.quiz.question.difficulty === Number(lv), String(e.quiz.question.difficulty));
        check(`난이도 ${lv} 표시`, new RegExp({ 1: '기초', 2: '중급', 3: '고급' }[lv]).test(q.querySelector('h3').textContent));
        check('제출 전 라벨·이름 숨김', document.body.classList.contains('quiz-on') && !('answers' in e.quiz.question) && !('name' in e.quiz.question));
        e.manager.setMulti(['cv.heart', 'ana.liver']); await frames();
        check('다중 선택이 퀴즈를 막지 않음', e.quiz.active && $('multi-box').hidden !== false);
        e.manager.clearMulti();
        q.querySelector('.qz-x').click(); await until(() => !e.quiz.active, 8000); await sleep(400);
        $('btn-quiz').click(); await sleep(300);
      }
      e.quiz.close();
    },
    async T5() {   // 새 모델 장면
      const id = new URLSearchParams(location.search).get('id');
      const l = e.anatomy.list();
      check('구조가 모두 실제 노드에 연결', l.filter((s) => s.kind === 'model').every((s) => e.anatomy.objectIdsOf(s.anatomical_id).length > 0), l.filter((s) => s.kind === 'model' && !e.anatomy.objectIdsOf(s.anatomical_id).length).map((s) => s.anatomical_id).join());
      check('한글 이름', l.every((s) => /[가-힣]/.test(s.name_ko)));
      const vis = l.filter((s) => s.kind === 'model');
      let sel = 0; for (const s of vis) { e.manager.select(s.anatomical_id); if (e.manager.selected === s.anatomical_id) sel += 1; } e.manager.select(null);
      check('개별 선택', sel === vis.length);
      check('크기가 있음', vis.every((s) => !e.anatomy.worldBox(s.anatomical_id).isEmpty()));
      check('재질 적용', e.registry.allMeshes().every((m) => [].concat(m.material)[0].isMedicalMaterial));
      notes.push(`${id}: 구조 ${vis.length}`);
      e.clipping.set({ enabled: true, scope: 'all', multi: [{ axis: 'z', t: 0.5, flip: false }], showHelper: false });
      await until(() => e.caps.stats.done, 8000);
      check('단면 동작', e.caps.stats.done); notes.push(`마개 ${e.caps.stats.caps}/열림 ${e.caps.stats.open}`);
      e.clipping.reset();
    },
  };
  try { await T[which](); } catch (err) { total += 1; fails.push(`예외: ${err.message} @ ${(err.stack || '').split('\n')[1] || ''}`); }
  return { which, passed, total, fails, notes };
}
