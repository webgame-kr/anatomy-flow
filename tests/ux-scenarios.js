// STEP 07-B 사용성 시나리오 A~G: 같은 출처 iframe에서 일반 사용자 화면을 연다. 평가 모드(?eval=1)를 써서 실제 기록을 건드리지 않는다.
// (await import('/tests/ux-scenarios.js')).run()  |  run({ only: 'ABC' })  |  leaks()
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 40000) => { const t = performance.now(); while (performance.now() - t < ms) { try { const v = fn(); if (v) return v; } catch (e) { /* 준비 중 */ } await sleep(50); } return false; };
const ROOT = new URL('..', import.meta.url).href;

export async function run({ only = 'ABCDEFGHI', onStep = null } = {}) {
  const out = { pass: 0, total: 0, fails: [], times: {}, notes: [] };
  const errs = [];
  let f = null; let tag = '';
  const ok = (name, v, info = '') => { out.total += 1; if (v) out.pass += 1; else out.fails.push(`${tag} ${name} ${info}`); if (onStep) onStep(`${v ? 'PASS' : 'FAIL'} ${tag} ${name} ${v ? '' : info}`); };
  const w = () => f.contentWindow; const d = () => f.contentDocument; const $ = (id) => d().getElementById(id);
  const open = async (url, W = 1280, H = 800) => {
    if (f) f.remove();
    f = document.createElement('iframe'); f.style.cssText = `position:fixed;left:0;top:0;width:${W}px;height:${H}px;z-index:9999;border:0;background:#fff`;
    const u = new URL(url, ROOT); u.searchParams.set('eval', '1'); f.src = u.href; document.body.append(f);
    await until(() => w().location.href !== 'about:blank' && d().readyState === 'complete');
    w().addEventListener('error', (e) => errs.push(`${tag} ${e.message}`)); w().addEventListener('unhandledrejection', (e) => errs.push(`${tag} ${e.reason}`));
    await until(() => w().nfEval, 15000);
  };
  const click = (s) => { const n = typeof s === 'string' ? d().querySelector(s) : s; if (!n) throw new Error(`없음: ${s}`); n.click(); };
  const loaded = async (re) => { await until(() => re.test(w().location.href) && d().readyState === 'complete' && d().body, 15000); w().addEventListener('error', (e) => errs.push(`${tag} ${e.message}`)); await until(() => w().nfEval, 20000); };
  const G = () => w().__play.game;
  const waiting = () => w().__play && ['waiting_input', 'waiting_choice'].includes(G().state);
  const T = {
    async A() {
      await open('index.html?reset=1#/home');
      ok('첫 방문 시작점 세 가지', await until(() => d().querySelectorAll('.v3-home .h-pri, .v3-home .h-sec, .v3-home .h-atlas').length === 3, 8000));   // V3: 시작하기 · 기전 목록 · Atlas
      click([...d().querySelectorAll('.h-subs a')].find((a) => a.textContent.includes('생리학')));
      // 기대 수는 공개 목록(index.json)에서 센다. 콘텐츠가 늘어도 시험을 고치지 않는다.
      const phys = (await (await fetch('content/lessons/index.json')).json()).lessons.filter((l) => !l.id.startsWith('test.') && l.playable !== false && (l.subjects || []).includes('생리학')).length;
      ok('과목 목록', phys > 0 && await until(() => d().querySelectorAll('#ls .item').length === phys, 6000), d().querySelectorAll('#ls .item').length + '/' + phys);
      ok('장면 종류 표시', d().querySelectorAll('#ls .sc-body').length >= 4 && d().querySelectorAll('#ls .sc-models').length >= 1);
      click([...d().querySelectorAll('#ls .item')].find((a) => a.textContent.includes('압력수용체')));
      ok('상세', await until(() => d().querySelector('#go'), 8000));
      click('#go input[value=memory]'); const t = performance.now(); d().querySelector('#go').requestSubmit();
      await loaded(/play\.html/);
      ok('학습이 바로 시작', await until(waiting, 60000)); out.times.start_to_input_ms = Math.round(performance.now() - t);
      ok('고른 모드', w().__play.mode.id === 'memory');
      ok('입력창 초점', d().activeElement === $('answer') || !w().matchMedia('(pointer: fine)').matches);
      ok('나가기 → 상세', $('pl-back').getAttribute('href').includes('cv.baroreflex'));
      click('#pl-back'); await loaded(/index\.html/); await until(() => d().querySelector('.d-crumb a'));
      click('.d-crumb a'); ok('목록으로 돌아오면 고른 과목이 남음', await until(() => d().querySelector('.l-chips [role=tab][aria-selected=true]') && d().querySelector('.l-chips [role=tab][aria-selected=true]').textContent === '생리학', 6000));
    },
    async B() {
      await open('explorer.html'); ok('Atlas 준비', await until(() => d().body.dataset.ready === '1', 90000));
      ok('고르기 전에는 정보 칸이 접힘', d().body.classList.contains('right-off'));
      const cam0 = w().__nfx.viewport.camera.position.clone();
      const inp = $('search'); inp.focus(); inp.value = '콩팥'; const t = performance.now(); inp.dispatchEvent(new Event('input', { bubbles: true }));
      ok('검색 결과', await until(() => d().querySelectorAll('#search-results button').length, 8000)); out.times.search_ms = Math.round(performance.now() - t);
      click([...d().querySelectorAll('#search-results button')].find((b) => /^콩팥\(신장\)/.test(b.textContent)) || d().querySelector('#search-results button'));
      ok('실제 모형 선택', await until(() => w().__nfx.manager.selected, 8000), w().__nfx.manager.selected);
      await until(() => !$('at-back').hidden, 8000); await sleep(1800);
      ok('자동 확대', w().__nfx.viewport.camera.position.distanceTo(cam0) > 0.3);
      ok('주변 투명', w().__nfx.registry.allMeshes().filter((m) => [].concat(m.material)[0].opacity < 0.06).length > 100);
      ok('정보 칸이 열림', !d().body.classList.contains('right-off') && $('info').textContent.includes('콩팥'));
      const sid = w().__nfx.manager.selected; const kids = w().__nfx.anatomy.get(sid).children || [];
      ok('내부·하위 구조 목록', kids.length > 0 || /미세 구조/.test($('info').textContent));
      click('#at-back'); await sleep(1800);
      ok('이전 위치', w().__nfx.viewport.camera.position.distanceTo(cam0) < 0.25, w().__nfx.viewport.camera.position.distanceTo(cam0).toFixed(3));
      const c = w().__nfx.viewport.renderer.domElement.getBoundingClientRect(); w().__nfx.shell.menuAt(c.left + c.width / 2, c.top + c.height * 0.4);
      ok('문맥 메뉴', d().querySelectorAll('.nf-menu button').length >= 6); d().querySelector('.nf-menu').dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); ok('Esc로 닫힘', !d().querySelector('.nf-menu'));
      click('.at-fold.left'); ok('왼쪽 칸 접기', $('ex-left').getBoundingClientRect().width < 5); click('.at-fold.left');
      d().dispatchEvent(new KeyboardEvent('keydown', { key: 'k', ctrlKey: true, bubbles: true }));
      ok('Atlas에서 전역 검색', await until(() => d().querySelector('.nf-pal:not([hidden])'), 5000));
      const pi = d().querySelector('.nf-pal input'); pi.value = 'ren'; pi.dispatchEvent(new Event('input', { bubbles: true })); ok('라틴어·영어 검색', await until(() => d().querySelectorAll('.nf-pal li[data-i]').length > 0, 6000));
      pi.value = 'RAAS'; pi.dispatchEvent(new Event('input', { bubbles: true })); ok('구조와 기전을 구분', [...d().querySelectorAll('.nf-pal .k')].some((x) => x.textContent === '기전'));
    },
    async C() {
      await open('play.html?lesson=cv.raas&mode=guide&pace=full&autostart=1');
      ok('시작', await until(waiting, 60000)); const e = w().__play.engine;
      ok('실제 모형(개념 장기 0)', e.sceneInfo && !/physiology-concept/.test(JSON.stringify(e.sceneInfo)));
      await until(() => e.director.mode === 'ORGAN_FOCUS' || /콩팥/.test($('cine-crumb').textContent), 15000);
      ok('콩팥으로 이동', /콩팥/.test($('cine-crumb').textContent), $('cine-crumb').textContent);
      ok('위쪽 HUD에 지금 위치', /콩팥/.test($('pl-loc').textContent), $('pl-loc').textContent);
      const loc = $('cine-crumb').textContent; G().setOption('actorSpeed', 4);
      const n0 = G().view.completed.length; await w().nfEval.answer(w().nfEval.answers()[0].accepted[0]);
      ok('정답 → 다음 반응', G().view.completed.length > n0);
      await sleep(400); await w().nfEval.answer('틀린 답');
      ok('오답이 남고 입력이 지워지지 않음', $('answer').value === '틀린 답' && G().view.wrong === 1);
      ok('입력판이 흔들리지 않음', w().getComputedStyle(d().querySelector('.pl-typing')).animationName === 'none');
      click('#btn-settings'); const r = d().querySelector('#settings select'); r.focus(); G().hint(); await sleep(400);
      ok('설정을 쓰는 동안 초점을 빼앗지 않음', d().activeElement === r);
      w().dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' })); ok('Esc로 설정 닫기', $('settings').hidden);
      out.notes.push(`C 위치 ${loc}`);
    },
    async D() {
      await open('play.html?lesson=cv.blood_circulation&mode=guide&pace=simple&autostart=1');
      ok('시작', await until(waiting, 60000)); w().nfEval.speed(6);
      const seen = new Set(); let moved = false; const pos = () => { const a = w().__play.engine.kit.actors.list()[0]; return a && a.object3D ? a.object3D.position.clone() : null; };
      const p0 = pos();
      for (let k = 0; k < 40 && G().state !== 'completed'; k += 1) { await until(() => waiting() || G().state === 'completed'); if (G().state === 'completed') break; seen.add(w().__play.engine.scale.current); const a = w().nfEval.answers()[0]; const n = G().view.steps; const m = G().view.completed.length; G().submit(a.accepted[0]); await until(() => G().state === 'completed' || (waiting() && (G().view.steps !== n || G().view.completed.length !== m)), 60000); if (p0 && pos() && pos().distanceTo(p0) > 0.02) moved = true; }
      ok('완주', G().state === 'completed', G().state); ok('미세 구조 전환', [...seen].some((s) => /micro/.test(s)), [...seen].join()); ok('물질 이동', moved || !p0);
      await until(() => !$('ov-done').hidden); click([...$('done-btns').querySelectorAll('button')].find((b) => b.textContent === '3D 자유 탐색')); await sleep(2500);
      ok('전신 복귀', /전신|WHOLE|BODY/.test(`${w().__play.engine.director.mode} ${$('cine-crumb').textContent}`), w().__play.engine.director.mode);
    },
    async E() {
      await open('play.html?lesson=mx.lymph&mode=guide&pace=simple&autostart=1&reset=1'); await until(waiting, 60000); w().nfEval.speed(6);
      await w().nfEval.answer('틀린 답'); await w().nfEval.finish();
      ok('결과', await until(() => !$('ov-done').hidden)); const txt = $('ov-done').innerText;
      ok('실제 기록(오답 1)', /오답\s*1\s*회/.test(txt), txt.slice(0, 120));
      ok('핵심 행동', /오답만 다시 풀기/.test(txt) && /콘텐츠 목록/.test(txt) && /처음부터 다시/.test(txt));
      click([...$('ov-done').querySelectorAll('button')].find((b) => /오답만 다시/.test(b.textContent)));
      ok('오답 복습', await until(() => !$('ov-review').hidden, 8000));
      await open('index.html#/wrong'); ok('오답 노트', await until(() => d().querySelector('#app input[type=checkbox]'), 8000));
      await open('index.html#/lesson/cv.raas'); const a = await until(() => d().querySelector('.d-chips a'), 8000); ok('관련 구조 링크', !!a); click(a); await loaded(/explorer/); ok('구조 보기', await until(() => d().body.dataset.ready === '1' && w().__nfx.manager.selected, 90000));
    },
    async F() {
      await open('index.html#/library', 390, 844); await until(() => d().querySelector('#ls .item'));
      ok('가로 넘침 없음', d().documentElement.scrollWidth <= 391, d().documentElement.scrollWidth); ok('아래 메뉴', w().getComputedStyle($('nf-bottom')).display !== 'none');
      click([...d().querySelectorAll('#ls .item')].find((x) => x.textContent.includes('림프순환'))); await until(() => d().querySelector('#go')); d().querySelector('#go').requestSubmit(); await loaded(/play\.html/);
      ok('학습 시작', await until(waiting, 60000));
      const bar = [...d().querySelectorAll('.pl-top button, .pl-top a')].filter((x) => x.getClientRects().length && !x.closest('#settings')).map((x) => x.getBoundingClientRect()); const prog = d().querySelector('.pl-prog').getBoundingClientRect();
      ok('위 HUD가 겹치지 않음', bar.every((r, i) => bar.every((s, j) => i === j || r.right <= s.left + 1 || s.right <= r.left + 1)) && bar.every((r) => prog.right <= r.left + 1 || prog.left >= r.right - 1) && bar.every((r) => r.right <= 391), JSON.stringify(bar.map((r) => [Math.round(r.left), Math.round(r.right)])));
      const c = d().querySelector('#viewport canvas:not(.minimap)').getBoundingClientRect(); ok('3D가 화면 전체', c.width >= 389 && c.height >= 840, `${c.width}x${c.height}`);
      const i = $('answer'); const cs = (t) => i.dispatchEvent(new (w().CompositionEvent)(t, { bubbles: true, data: '' }));
      const ans = w().nfEval.answers()[0].accepted[0]; const n = G().view.completed.length; cs('compositionstart'); i.value = ans; i.dispatchEvent(new (w().KeyboardEvent)('keydown', { key: 'Enter', isComposing: true, bubbles: true })); await sleep(200); ok('조합 중 Enter는 기다림(흉내)', G().view.wrong === 0 && G().view.completed.length === n); cs('compositionend');
      ok('조합이 끝나면 한 번 제출', await until(() => G().view.completed.length === n + 1, 20000), G().view.completed.length);
      d().body.style.setProperty('--kb', '300px'); await sleep(50); const b = d().querySelector('.pl-typing').getBoundingClientRect(); ok('키보드 자리만큼 입력판이 올라감(흉내)', b.bottom <= 844 - 300 + 2 && b.top > 40, `${Math.round(b.top)}-${Math.round(b.bottom)}`); d().body.style.removeProperty('--kb');
      w().nfEval.speed(6); await w().nfEval.finish(); ok('완료', await until(() => !$('ov-done').hidden));
      ok('결과 가로 넘침 없음', $('ov-done').scrollWidth <= 391);
    },
    async G() {
      await open('index.html?reset=1#/settings'); await until(() => $('s-theme')); const set = (id, v) => { const n = $(id); if (n.type === 'checkbox') n.checked = v; else n.value = v; n.dispatchEvent(new Event('change', { bubbles: true })); };
      set('s-theme', 'dark'); set('s-q', 'medium'); set('s-pace', 'simple'); set('s-red', true); ok('알림', await until(() => d().querySelector('.nf-toast.on'), 2000));
      await open('explorer.html'); await until(() => d().body.dataset.ready === '1', 90000); ok('Atlas 어둡게', d().documentElement.dataset.theme === 'dark'); ok('Atlas 움직임 줄이기', $('set-reduced').checked);
      await open('play.html?lesson=mx.lymph'); await until(() => w().__play && G().state === 'ready', 60000); ok('학습 화면 방식', $('sel-pace').value === 'simple'); ok('학습 움직임 줄이기', $('opt-reduced').checked); ok('품질', w().localStorage.getItem('nf3d.quality') === 'medium');
      w().__nfKeepAll = true; const s = $('opt-camspeed'); s.value = '1.5'; s.dispatchEvent(new Event('change', { bubbles: true }));
      await open('play.html?lesson=mx.lymph'); await until(() => w().__play && G().state === 'ready', 60000); ok('카메라 속도 유지', $('opt-camspeed').value === '1.5', $('opt-camspeed').value);
      await open('index.html#/settings'); await until(() => $('s-theme')); ok('설정 화면에 같은 값', $('s-theme').value === 'dark' && $('s-red').checked && $('s-q').value === 'medium');
      w().localStorage.clear();
    },
    // STEP 07 FINAL: 생리 콘텐츠 이어하기 · 복습 이력 · 즐겨찾기 · 검색 종류
    async H() {
      await open('play.html?reset=1&lesson=cv.baroreflex&mode=guide&pace=simple&autostart=1'); await until(waiting, 60000); w().nfEval.speed(6);
      for (let k = 0; k < 3; k += 1) await w().nfEval.answer(w().nfEval.answers()[0].accepted[0]);
      const lv = () => JSON.stringify(G().physiology.vars.map((v) => [v.variable_id, v.level])); const before = lv(); const n = G().view.completed.length;
      await open('index.html#/home'); const a = await until(() => [...d().querySelectorAll('a')].find((x) => /resume=1/.test(x.href)), 8000); ok('생리 콘텐츠도 이어하기', !!a); click(a); await loaded(/play/); await until(waiting, 60000);
      ok('같은 자리', G().view.completed.length === n); ok('같은 생리 상태', lv() === before, lv().slice(0, 80));
      w().nfEval.speed(6); await w().nfEval.answer('틀린 답'); await w().nfEval.finish(); ok('이어서 완주', G().state === 'completed');
      const id = JSON.parse(w().localStorage.getItem('nurseflow.records.v2')).at(-1).attempted_answers.find((x) => x.result === 'wrong').nodes[0];
      await open(`play.html?lesson=cv.baroreflex&review=${id}`); await until(() => w().__play && !$('ov-review').hidden, 60000);
      const put = async (t) => { const i = $('rv-input'); i.value = t; i.dispatchEvent(new Event('input', { bubbles: true })); await sleep(250); click('#rv-submit'); await sleep(700); };
      await put('또 틀림'); await put(G().nodeOf(id).accepted_answers[0]);
      const r = JSON.parse(w().localStorage.getItem('nurseflow.review.v1'))[`cv.baroreflex|${id}`]; ok('복습 이력(틀림·맞힘)', r && r.log.length === 2 && !r.log[0].ok && r.log[1].ok && r.t > 0, JSON.stringify(r));
      await open('index.html#/wrong'); ok('맞힌 문제는 이력으로 남음', await until(() => $('ok') && /맞힘/.test($('ok').textContent), 8000)); ok('기록은 그대로', JSON.parse(w().localStorage.getItem('nurseflow.records.v2')).length >= 1);
      await open('index.html#/library'); await until(() => d().querySelector('[data-fav]')); click('[data-fav="cv.raas"]'); const sel = d().querySelector('select[data-k=fav]'); sel.value = 'y'; sel.dispatchEvent(new Event('change', { bubbles: true })); ok('즐겨찾기만 보기', d().querySelectorAll('#ls .item').length === 1); sel.value = ''; sel.dispatchEvent(new Event('change', { bubbles: true }));
      d().dispatchEvent(new KeyboardEvent('keydown', { key: 'k', ctrlKey: true, bubbles: true })); await until(() => d().querySelectorAll('.nf-pal li').length > 3, 8000); const q = async (t) => { const i = d().querySelector('.nf-pal input'); i.value = t; i.dispatchEvent(new Event('input', { bubbles: true })); await sleep(200); return [...d().querySelectorAll('.nf-pal .k')].map((x) => x.textContent); };
      ok('검색: 즐겨찾기 기전', (await q('RAAS'))[0] === '★ 기전'); ok('검색: 과목', (await q('약리학')).includes('과목')); ok('검색: 화면 이동', (await q('설정')).includes('이동')); await q('olfactory epithelium'); ok('검색: 모형이 없는 구조 구분', await until(() => [...d().querySelectorAll('.nf-pal .k')].some((x) => x.textContent === '모형 없음'), 12000));
    },
    // 기전별 HUD와 오류 화면
    async I() {
      const hud = (await (await fetch(new URL('content/hud/lessons.json', ROOT))).json()).lessons; ok('콘텐츠마다 HUD', Object.keys(hud).length >= 24);
      for (const [id, t] of [['cv.baroreflex', '되먹임'], ['mx.wound_healing', '단계'], ['mx.inflammation', '함께'], ['mx.muscle_contraction', '분자'], ['cl.urinary_catheter', '간호'], ['mx.atherosclerosis', '병태']]) { await open(`play.html?lesson=${id}&mode=memory&pace=simple&autostart=1&quality=low`); await until(waiting, 60000); ok(`HUD ${t}`, !$('mech-hud').hidden && $('mech-hud').textContent.includes(t), $('mech-hud').textContent.slice(0, 60)); }
      await open('play.html?lesson=none.such&autostart=1'); ok('없는 콘텐츠', await until(() => /없는 콘텐츠/.test($('fatal').textContent), 20000));
      await open('play.html?lesson=mx.lymph&autostart=1&fail=content'); ok('깨진 콘텐츠', await until(() => !$('ov-error').hidden && /콘텐츠 파일/.test($('err-text').textContent), 30000));
      await open('play.html?lesson=mx.lymph&autostart=1&fail=python'); ok('Python 실패', await until(() => !$('ov-error').hidden && /학습 엔진/.test($('err-text').textContent), 40000), $('err-text').textContent);
      await open('index.html?reset=1#/home'); for (const k of ['nurseflow.records.v2', 'nurseflow.progress.v1', 'nurseflow.review.v1', 'nurseflow.atlas.v1', 'nurseflow.app.v1']) w().localStorage.setItem(k, '{깨짐'); for (const s of ['library', 'wrong', 'records', 'settings', 'home']) { w().location.hash = `#/${s}`; ok(`깨진 기록에서 ${s}`, await until(() => $('app').querySelector('h1'), 4000)); await sleep(150); } w().localStorage.clear();
    },
  };
  for (const k of only) { tag = k; try { await T[k](); } catch (e) { ok('예외', false, e.stack); } }
  tag = '-'; ok('스크립트 오류 없음', !errs.length, errs.slice(0, 4).join(' | '));
  if (f) { try { w().sessionStorage.removeItem('nf.eval'); } catch (e) { /* 없음 */ } f.remove(); }
  return out;
}

// 암기·추론 모드에서 화면 글자·aria·title에 정답이 있는지: 콘텐츠마다 앞 문제 몇 개(시작 장면 포함)
export async function leaks({ steps = 4, ids = null, onStep = null } = {}) {
  const idx = await (await fetch(new URL('content/lessons/index.json', ROOT))).json();
  const list = ids || idx.lessons.filter((l) => !l.id.startsWith('test.')).map((l) => l.id);
  const out = { checked: 0, questions: 0, leaks: [], fails: [] };
  for (const id of list) for (const mode of ['memory', 'reasoning']) {
    const f = document.createElement('iframe'); f.style.cssText = 'position:fixed;left:0;top:0;width:1280px;height:800px;border:0;z-index:9999';
    f.src = new URL(`play.html?lesson=${id}&mode=${mode}&pace=simple&autostart=1&eval=1&quality=low`, ROOT).href; document.body.append(f);
    const w = f.contentWindow; const ready = () => w.__play && w.nfEval && ['waiting_input', 'waiting_choice'].includes(w.__play.game.state);
    if (!await until(ready, 60000)) { out.fails.push(`${id}|${mode}`); f.remove(); continue; }
    w.nfEval.speed(6); await sleep(900);
    for (let k = 0; k < steps; k += 1) {
      // 도착 장면과 질문 장면(단서 줄·카메라가 바뀐 뒤) 두 때를 모두 본다
      for (const x of w.nfEval.leaks()) out.leaks.push(`${id}|${mode}|${k} ${x.name} @${x.where}: ${x.text}`);
      w.__play.game.showQuestion(); await sleep(750);
      for (const x of w.nfEval.leaks()) out.leaks.push(`${id}|${mode}|${k}q ${x.name} @${x.where}: ${x.text}`);
      out.questions += 1;
      const g = w.__play.game; const n = g.view.completed.length; const s = g.view.steps; const a = w.nfEval.answers()[0]; if (!a) break;
      g.submit(a.accepted[0]); await until(() => g.state === 'completed' || (ready() && (g.view.completed.length !== n || g.view.steps !== s)), 40000); if (g.state === 'completed') break; await sleep(350);
    }
    out.checked += 1; if (onStep) onStep(`${id} ${mode} 누출 ${out.leaks.length}`); f.remove();
  }
  sessionStorage.removeItem('nf.eval');
  return out;
}
