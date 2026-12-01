// 좁은 화면(860px 이하)의 상세 패널 정리: 기전·해설·상태를 탭 하나에 모으고 한 번에 하나만 연다.
// 열기 = 탭, 닫기 = 같은 탭 · ✕ · Esc · 입력 시작. 서랍(순서·정보)·설정을 열면 함께 닫힌다. 넓은 화면에서는 아무 일도 하지 않는다.
import { contextMenu } from '../app/toast.js';

const $ = (id) => document.getElementById(id);
const TABS = [['mech', '기전', ['mech-hud']], ['explain', '해설', ['explain']], ['state', '상태', ['ph-panel', 'cc-panel', 'hud']]];

export function createPanelDock({ mechHud }) {
  const small = window.matchMedia('(max-width: 860px)');
  const bar = document.createElement('div'); bar.id = 'panel-tabs'; bar.className = 'pd-tabs'; bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', '상세 패널');
  const btns = {};
  for (const [k, name] of TABS) { const b = document.createElement('button'); b.type = 'button'; b.textContent = name; b.setAttribute('aria-expanded', 'false'); b.addEventListener('click', () => open(now === k ? '' : k)); bar.append(b); btns[k] = b; }
  const x = document.createElement('button'); x.type = 'button'; x.className = 'pd-x'; x.textContent = '✕'; x.setAttribute('aria-label', '패널 닫기'); x.addEventListener('click', () => open('')); bar.append(x);
  $('viewport').append(bar);
  let now = '';
  const has = (ids) => ids.some((id) => $(id) && !$(id).hidden);
  function paint() { for (const [k, , ids] of TABS) { btns[k].hidden = !has(ids); btns[k].setAttribute('aria-expanded', String(now === k)); } x.hidden = !now; if (now && !has(TABS.find((t) => t[0] === now)[2])) open(''); }
  function open(k) {
    now = small.matches ? k : '';
    document.body.dataset.pd = now;
    if (now) { closeDrawers(); if (now === 'mech' && mechHud) mechHud.setOpen(true); if (now === 'explain') $('explain').classList.remove('fold'); if (now === 'state') for (const id of ['ph-panel', 'cc-panel']) { const p = $(id); if (p && !p.hidden && p.classList.contains('collapsed')) { const h = p.querySelector('button'); if (h) h.click(); p.classList.remove('collapsed'); } } }
    paint();
  }
  function closeDrawers() { for (const [b, d] of [['tg-flow', 'pl-flow'], ['tg-stats', 'pl-stats']]) if ($(d).classList.contains('open')) $(b).click(); if (!$('settings').hidden) $('btn-settings').click(); }
  for (const id of ['tg-flow', 'tg-stats', 'btn-settings']) $(id).addEventListener('click', () => { if (now) open(''); if (small.matches && id === 'btn-settings' && !$('settings').hidden) for (const [b, d] of [['tg-flow', 'pl-flow'], ['tg-stats', 'pl-stats']]) if ($(d).classList.contains('open')) $(b).click(); });
  $('answer').addEventListener('input', () => { if (now) open(''); });
  window.addEventListener('keydown', (e) => { if (e.key === 'Escape' && now) open(''); });
  const obs = new MutationObserver(paint);
  for (const id of ['mech-hud', 'explain', 'ph-panel', 'cc-panel', 'hud']) if ($(id)) obs.observe($(id), { attributes: true, attributeFilter: ['hidden'] });
  small.addEventListener('change', () => open(''));

  // 입력판 높이: 왼쪽 아래 안내와 미니맵이 입력판에 가리지 않게 그 위에 놓는다
  const typing = document.querySelector('.pl-typing'); new ResizeObserver(() => document.body.style.setProperty('--dock-h', `${Math.round(typing.getBoundingClientRect().height)}px`)).observe(typing);
  // 더 보기(⋯): 좁은 화면에서 위 HUD를 줄인다
  const more = document.createElement('button'); more.type = 'button'; more.id = 'btn-more'; more.textContent = '⋯'; more.setAttribute('aria-label', '더 보기'); more.setAttribute('aria-haspopup', 'menu');
  document.querySelector('.pl-actions').append(more);
  more.addEventListener('click', () => { const r = more.getBoundingClientRect(); contextMenu(r.right - 200, r.bottom + 4, '', [{ label: '기전 순서', run: () => $('tg-flow').click() }, { label: '학습 정보', run: () => $('tg-stats').click() }, { label: '설정', run: () => $('btn-settings').click() }, '-', { label: '학습 종료', disabled: $('btn-end').disabled, run: () => $('btn-end').click() }]); });
  paint();
  return { open, paint, get now() { return now; } };
}
