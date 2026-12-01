// STEP 07-A 통합 화면 시험(같은 출처 iframe으로 실제 페이지를 연다): (await import('/tests/app-scenarios.js')).run()
// 주의: 학습 저장을 시험값으로 바꿨다가 끝나면 되돌린다.
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 30000) => { const t = performance.now(); while (performance.now() - t < ms) { try { const v = fn(); if (v) return v; } catch (e) { /* 준비 중 */ } await sleep(60); } return false; };
const KEYS = ['nurseflow.records.v2', 'nurseflow.progress.v1', 'nurseflow.atlas.v1', 'nurseflow.app.v1', 'nurseflow.review.v1', 'nurseflow.play.pace'];
const idOf = (c) => (typeof c === 'string' ? c : c && (c.node || c.node_id || c.id || c.to));

export async function run() {
  const out = { pass: 0, total: 0, fails: [] };
  const ok = (name, v, info = '') => { out.total += 1; if (v) out.pass += 1; else out.fails.push(`${name} ${info}`); };
  const saved = KEYS.map((k) => [k, localStorage.getItem(k)]);
  const errs = [];
  let f = null;
  const open = async (url, w = 1280, h = 800) => {
    if (f) f.remove();
    f = document.createElement('iframe');
    f.style.cssText = `position:fixed;left:0;top:0;width:${w}px;height:${h}px;z-index:9999;border:0;background:#fff`;
    f.src = url; document.body.append(f);
    await until(() => f.contentWindow.location.href !== 'about:blank' && f.contentDocument.body);
    f.contentWindow.addEventListener('error', (e) => errs.push(e.message));
    f.contentWindow.addEventListener('unhandledrejection', (e) => errs.push(String(e.reason)));
    await until(() => f.contentDocument.readyState === 'complete');
    return f.contentWindow;
  };
  const d = () => f.contentDocument;
  const app = () => d().querySelector('#app');
  const game = () => f.contentWindow.__play.game;
  const waiting = () => ['waiting_input', 'waiting_choice'].includes(game().state);
  const fast = () => { for (const k of ['cameraSpeed', 'actorSpeed']) game().setOption(k, 4); };
  const target = () => idOf((game().view.candidates || [])[0]);
  const answer = async () => {
    const g = game(); const n0 = g.view.completed.length; const n = g.nodeOf(target());
    g.submit((n.accepted_answers || [n.name_ko])[0]);
    await until(() => g.state === 'completed' || (g.view.completed.length > n0 && waiting()), 30000);
  };
  try {
    KEYS.forEach((k) => localStorage.removeItem(k));
    sessionStorage.removeItem('nurseflow.library');      // 탐색 조건(탭에서 기억)을 물려받지 않게
    // 1 빈 저장: 가짜 기록이 없다
    await open('/index.html#/home');
    ok('홈이 그려짐', await until(() => app().querySelector('h1') && app().innerText.length > 40, 8000));
    ok('빈 저장에 정답률 없음', !/\d%/.test(app().innerText));
    for (const [s, word] of [['library', '기전 학습'], ['wrong', '오답'], ['records', '학습 기록'], ['settings', '설정'], ['lesson/cv.raas', 'RAAS']]) {
      f.contentWindow.location.hash = `#/${s}`;
      ok(`화면 ${s}`, await until(() => app().querySelector('h1') && app().innerText.includes(word), 8000));
      ok(`가로 넘침 없음 ${s}`, d().documentElement.scrollWidth <= d().documentElement.clientWidth + 1);
    }
    f.contentWindow.location.hash = '#/library';
    await until(() => app().querySelectorAll('a[href*="#/lesson/"]').length > 5, 8000);
    const links = new Set([...app().querySelectorAll('a[href*="#/lesson/"]')].map((a) => a.getAttribute('href')));
    ok('공개 콘텐츠 24개가 모두 탐색에 있음', links.size === 24, String(links.size));
    // 2 테마
    f.contentWindow.nfApp.set('theme', 'dark'); await sleep(100);
    ok('어둡게', d().documentElement.dataset.theme === 'dark');
    f.contentWindow.nfApp.set('theme', 'light');
    // 3 모바일 폭
    await open('/index.html#/lesson/cv.raas', 390, 800); await until(() => app().querySelector('h1'));
    ok('모바일 가로 넘침 없음', d().documentElement.scrollWidth <= 391, d().documentElement.scrollWidth);
    ok('모바일 아래 메뉴', d().querySelector('#nf-bottom') && f.contentWindow.getComputedStyle(d().querySelector('#nf-bottom')).display !== 'none');
    // 4 상세에서 바로 시작 + 진행 저장 → 이어하기
    await open('/play.html?lesson=mx.lymph&mode=guide&pace=simple&autostart=1');
    ok('자동 시작', await until(waiting, 60000) && d().getElementById('ov-start').hidden);
    ok('화면 방식 반영', d().getElementById('sel-pace').value === 'simple', d().getElementById('sel-pace').value);
    ok('나가기 링크', d().getElementById('pl-back').getAttribute('href') === 'index.html#/lesson/mx.lymph');
    fast();
    const wid = target();
    const i0 = d().getElementById('answer'); i0.value = '틀린답'; i0.dispatchEvent(new Event('input', { bubbles: true })); d().getElementById('btn-submit').click(); await sleep(600);
    await answer(); await answer();
    const done2 = game().view.completed.length;
    const w = parseFloat(d().getElementById('pl-prog').style.width);
    ok('진행 표시', w > 0 && w <= 100, String(w));
    ok('진행 저장', !!localStorage.getItem('nurseflow.progress.v1'));
    await open('/index.html#/home');
    const ra = await until(() => [...d().querySelectorAll('a')].find((a) => /resume=1/.test(a.href)), 8000);
    ok('홈에 이어하기', !!ra, app().innerText.slice(0, 80));
    await open(ra ? ra.href : '/play.html?lesson=mx.lymph&mode=guide&resume=1');
    ok('이어하기 시작', await until(waiting, 60000));
    ok('앞 단계가 이어짐', game().view.completed.length === done2, `${game().view.completed.length}/${done2}`);
    // 5 끝까지 → 결과 화면
    fast();
    for (let k = 0; k < 20 && game().state !== 'completed'; k += 1) await answer();
    ok('완주', game().state === 'completed', game().state);
    ok('결과 화면', await until(() => !d().getElementById('ov-done').hidden, 30000));
    const txt = d().getElementById('done-btns').innerText;
    ok('결과 단추(홈·다시)', /홈으로/.test(txt) && /다시/.test(txt), txt);
    // 6 오답만 풀기 → 맞히면 오답 노트에서 빠짐
    ok('오답이 기록됨', /틀린답/.test(localStorage.getItem('nurseflow.records.v2') || ''));
    await open('/index.html#/wrong'); await until(() => app().querySelectorAll('input[type=checkbox]').length, 8000);
    const before = app().querySelectorAll('input[type=checkbox]').length;
    ok('오답 노트 항목', before >= 1, String(before));
    await open(`/play.html?lesson=mx.lymph&review=${encodeURIComponent(wid)}`);
    ok('복습 시작', await until(() => f.contentWindow.__play && !d().getElementById('ov-review').hidden, 60000));
    const n = game().nodeOf(wid); const box = d().getElementById('ov-review');
    ok('복습 화면에 정답 없음', !box.innerText.includes(n.name_ko), n.name_ko);
    const inp = box.querySelector('input'); inp.value = (n.accepted_answers || [n.name_ko])[0]; inp.dispatchEvent(new Event('input', { bubbles: true }));
    (box.querySelector('button.primary') || box.querySelector('button')).click();
    ok('복습 표시 저장', await until(() => (localStorage.getItem('nurseflow.review.v1') || '').includes(`mx.lymph|${wid}`), 10000));
    await open('/index.html#/wrong'); await until(() => app().querySelector('h1'), 8000); await sleep(800);
    ok('오답 노트에서 빠짐', app().querySelectorAll('input[type=checkbox]').length < before);
    // 7 주소 호환
    await open('/index.html?scene=A');
    ok('옛 Sandbox 주소', await until(() => /sandbox\.html/.test(f.contentWindow.location.href), 8000));
    // 8 상세의 관련 구조 → Atlas
    await open('/index.html#/lesson/cv.raas');
    const at = await until(() => app().querySelector('a[href*="explorer.html"][href*="focus="]'), 8000);
    ok('관련 구조 링크', !!at);
    await open(at ? at.href : '/explorer.html');
    ok('Atlas 열림', await until(() => d().body.dataset.ready === '1', 60000));
    ok('오류 없음', !errs.length, errs.join('|'));
  } catch (e) { out.fails.push(`예외 ${e.stack}`); out.total += 1; }
  if (f) f.remove();
  saved.forEach(([k, v]) => { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); });
  return out;
}
