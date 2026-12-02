// 기전별 HUD (STEP 07 FINAL): 이동 경로·원인과 결과·단계·분자·병렬·되먹임·병태·간호 과정·변수 — 학습 목적에 맞는 한 가지 모양만 보인다.
// 데이터는 content/hud/lessons.json(없으면 콘텐츠의 flow_types). 콘텐츠 이름·정답을 모른다. 이미 맞힌 이름만 보이고, 지금 문제의 이름은 보이지 않는다.
const $ = (id) => document.getElementById(id);
const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };

export function createMechanismHud({ game, engine, mode }) {
  let data = null;
  const box = el('section', 'mech-hud'); box.id = 'mech-hud'; box.hidden = true; box.setAttribute('aria-label', '기전 진행');
  const head = el('button', 'mh-h'); head.type = 'button'; head.setAttribute('aria-expanded', 'true');
  const body = el('div', 'mh-b');
  box.append(head, body);
  $('vp-right').prepend(box);
  let open = !window.matchMedia('(max-width: 860px)').matches;
  head.addEventListener('click', () => { open = !open; render(); });
  const ready = fetch('content/hud/lessons.json', { cache: 'no-cache' }).then((r) => r.json()).then((d) => { data = d; render(); }).catch(() => { data = { lessons: {}, type_ko: {} }; });

  const name = (id) => { const n = game.nodeOf(id); return n ? n.name_ko || n.ko : ''; };
  const arrow = (a, b, cls = '') => { const r = el('div', `mh-chain ${cls}`); r.append(el('span', 'mh-n', a || '시작'), el('i', '', '→'), el('span', 'mh-n next', b)); return r; };

  // V3: 위 막대의 단계형 진행(단계마다 칸, 폭 = 문제 수 비율). 단계 정보가 없으면 한 줄 막대를 그대로 쓴다
  function segs(h, v) {
    const box = $('pl-segs'); if (!box) return;
    const on = !!(h && h.groups.length && v);
    box.hidden = !on; box.parentElement.classList.toggle('seg-on', on);
    if (!on) return;
    const done = new Set(v.completed);
    box.innerHTML = h.groups.map((g) => { const n = g.nodes.filter((x) => done.has(x)).length; return `<span style="flex:${g.nodes.length}"><i style="width:${(n / g.nodes.length) * 100}%"></i></span>`; }).join('');
  }
  function render() {
    const L = game.lesson; const v = game.view;
    const h = data && L ? data.lessons[L.id] : null;
    segs(h, v);
    box.hidden = !h || !v || ['ready', 'loading', 'error'].includes(game.state) || (h.type === 'ROUTE' && !h.groups.length);
    if (box.hidden) return;
    head.textContent = h.title; head.setAttribute('aria-expanded', String(open)); head.classList.toggle('closed', !open);
    body.hidden = !open;
    body.innerHTML = '';
    const done = new Set(v.completed); const next = new Set((v.candidates || []).map((c) => c.node));
    const last = v.completed[v.completed.length - 1];
    if (h.groups.length) {
      const row = el('ol', `mh-g t-${h.type}`);
      for (const g of h.groups) {
        const n = g.nodes.filter((x) => done.has(x)).length; const here = g.nodes.some((x) => next.has(x));
        const li = el('li', `${here ? 'on' : ''} ${n === g.nodes.length ? 'done' : ''}`);
        if (here) li.setAttribute('aria-current', 'step');
        const dot = el('span', 'mh-dot'); if (n === g.nodes.length) dot.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
        li.append(dot, el('span', 'mh-g-n', g.name), el('span', 'mh-g-c', `${n}/${g.nodes.length}`));
        row.append(li);
      }
      body.append(row);
    }
    // 방금 일어난 일 → 지금 묻는 것
    if (last && game.state !== 'completed') {
      const kind = { CAUSAL: '원인', FEEDBACK: '앞 반응', MOLECULAR: '앞 반응', PARALLEL: '앞 반응', PATHOLOGY: '앞 변화', STATE: '앞 단계', CLINICAL: '앞 단계', ROUTE: '지나온 곳', INTERACTIVE_SIMULATION: '앞 변수' }[h.type];
      body.append(el('p', 'mh-k', kind), arrow(name(last), mode.id === 'guide' && next.size === 1 ? name([...next][0]) : '지금 문제'));
    }
    if (h.type === 'PARALLEL' && next.size > 1) body.append(el('p', 'mh-k', `함께 갈 수 있는 길 ${next.size}개`));
    if (h.note) body.append(el('small', '', h.note));
  }
  game.onChange(render);
  return { render, ready, setOpen(v) { open = !!v; render(); } };
}
