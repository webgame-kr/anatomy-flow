// STEP 07-B Atlas 화면 조작: 옆 칸 접기·너비 조절, 오른쪽 클릭(길게 누르기) 메뉴, 이전 위치, 전역 검색(Ctrl+K)
// 3D·선택·가상 해부 기능은 기존 manager·atlas-ui를 그대로 부른다(같은 기능을 새로 만들지 않는다).
import { load, palette } from '../app/data.js';
import { contextMenu, toast } from '../app/toast.js';

const $ = (id) => document.getElementById(id);
const wide = () => window.matchMedia('(min-width: 901px)').matches;

export function createAtlasShell({ E }) {
  const work = document.querySelector('.ex-work');
  const view = $('viewport');
  const saved = (window.nfApp && window.nfApp.get('atlas', {})) || {};
  const save = (k, v) => { saved[k] = v; if (window.nfApp) window.nfApp.set('atlas', saved); };
  const resized = () => window.dispatchEvent(new Event('resize'));

  // ---------- 옆 칸 ----------
  // 오른쪽 정보 칸은 구조를 고르거나 퀴즈를 열 때 나타난다. 사용자가 접으면 다시 펼칠 때까지 접어 둔다.
  const side = {};
  for (const [k, id, label] of [['left', 'ex-left', '목록'], ['right', 'ex-right', '정보']]) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = `at-fold ${k}`; b.setAttribute('aria-controls', id);
    view.appendChild(b);
    side[k] = { b, off: k === 'left' ? saved.left === 'off' : true, user: false };
    const paint = () => {
      const off = side[k].off;
      document.body.classList.toggle(`${k}-off`, off);
      b.textContent = (k === 'left') === off ? '›' : '‹';
      b.setAttribute('aria-expanded', String(!off)); b.setAttribute('aria-label', `${label} ${off ? '펼치기' : '접기'}`); b.title = b.getAttribute('aria-label');
    };
    side[k].paint = paint;
    b.addEventListener('click', () => { side[k].off = !side[k].off; side[k].user = side[k].off; if (k === 'left') save('left', side[k].off ? 'off' : 'on'); paint(); resized(); });
    paint();
    const g = document.createElement('div');
    g.className = `at-grip ${k}`; g.setAttribute('role', 'separator'); g.setAttribute('aria-orientation', 'vertical'); g.setAttribute('aria-label', `${label} 칸 너비`); g.tabIndex = 0;
    view.appendChild(g);
    const [min, max] = [220, 460];
    const setW = (w, keep) => { const v = Math.round(Math.max(min, Math.min(max, w))); work.style.setProperty(`--${k[0]}w`, `${v}px`); g.setAttribute('aria-valuenow', String(v)); if (keep) { save(`${k[0]}w`, v); } resized(); return v; };
    g.setAttribute('aria-valuemin', String(min)); g.setAttribute('aria-valuemax', String(max));
    if (saved[`${k[0]}w`]) setW(saved[`${k[0]}w`], false);
    const cur = () => $(id).getBoundingClientRect().width;
    g.addEventListener('pointerdown', (ev) => {
      ev.preventDefault(); g.setPointerCapture(ev.pointerId);
      const x0 = ev.clientX; const w0 = cur(); let w = w0;
      const mv = (e) => { w = w0 + (k === 'left' ? 1 : -1) * (e.clientX - x0); setW(w, false); };
      const up = () => { g.removeEventListener('pointermove', mv); setW(w, true); };
      g.addEventListener('pointermove', mv); g.addEventListener('pointerup', up, { once: true }); g.addEventListener('pointercancel', up, { once: true });
    });
    g.addEventListener('keydown', (ev) => { const s = { ArrowLeft: -16, ArrowRight: 16 }[ev.key]; if (!s) return; ev.preventDefault(); setW(cur() + (k === 'left' ? s : -s), true); });
    g.addEventListener('dblclick', () => setW(k === 'left' ? 290 : 340, true));
  }
  const openInfo = () => { if (!side.right.off || side.right.user) return; side.right.off = false; side.right.paint(); resized(); };
  const prevOpen = E.openRight;
  E.openRight = () => { if (prevOpen) prevOpen(); side.right.user = false; openInfo(); };
  E.manager.onChange((kind, data) => { if (kind === 'select' && data && (data.id || typeof data === 'string')) openInfo(); });
  if (E.manager.selected) openInfo();
  resized();

  // 휴대전화 시트: 손잡이를 누르면 크게 · 작게
  for (const el of document.querySelectorAll('.sheet-handle')) {
    const sd = el.closest('.ex-side'); el.removeAttribute('aria-hidden'); el.setAttribute('role', 'button'); el.tabIndex = 0; el.setAttribute('aria-label', '시트 크기 바꾸기');
    const f = () => { sd.classList.toggle('tall'); resized(); }; el.addEventListener('click', f); el.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); f(); } });
  }
  // ---------- 이전 위치 ----------
  const back = document.createElement('button');
  back.type = 'button'; back.id = 'at-back'; back.className = 'at-back'; back.innerHTML = '<svg class="ui-ic s15" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>이전 위치'; back.hidden = true;
  document.getElementById('ex-right').prepend(back);   // V3: 정보 패널 맨 위
  back.addEventListener('click', () => E.atlas.back());
  const paintBack = () => { const n = E.state.navCount(); back.hidden = !n || !!(E.quiz && E.quiz.active); };
  E.state.onNav(paintBack);

  // ---------- 오른쪽 클릭 · 길게 누르기 ----------
  function menuAt(x, y) {
    if (E.quiz && E.quiz.active) return;
    const oid = E.selection.pick(x, y);
    const sid = oid ? E.anatomy.structureForObject(oid) : null;
    const items = [];
    let title = '';
    if (sid) {
      const s = E.anatomy.get(sid); title = `${s.name_ko}${s.name_pending ? '†' : ''}`;
      const pick = () => { if (E.manager.selected !== sid) E.manager.select(sid); };
      items.push({ label: '확대해서 보기', run: () => { pick(); E.atlas.pushNav(); E.manager.focus(sid); } },
        { label: '장기 집중(주변 투명)', run: () => { pick(); E.atlas.organFocus(sid); } },
        { label: '이 구조만 보기', run: () => { pick(); E.atlas.pushNav(); E.manager.isolate(sid); } },
        { label: '숨기기', run: () => { E.manager.setStructureVisible(sid, false); toast(`${title} 숨김`, { action: { label: '되돌리기', run: () => E.manager.setStructureVisible(sid, true) } }); } },
        { label: '반투명', run: () => { pick(); E.manager.setStructureOpacity(sid, 0.35); } },
        { label: E.manager.isMulti(sid) ? '함께 선택에서 빼기' : '함께 선택에 더하기', run: () => E.manager.toggleMulti(sid) }, '-');
      const up = s.parent_id && E.anatomy.get(s.parent_id);
      if (up) items.push({ label: `상위 구조: ${up.name_ko}`, run: () => { E.manager.select(up.anatomical_id); E.atlas.pushNav(); E.manager.focus(up.anatomical_id); } });
      items.push({ label: '정보 보기', run: () => { pick(); E.openRight(); } }, '-');
    }
    items.push({ label: '이전 위치', disabled: !E.state.navCount(), run: () => E.atlas.back() }, { label: '전체 복원', run: () => { E.atlas.clearOrganFocus(); E.manager.restoreAll(); } });
    contextMenu(x, y, title || '화면', items);
  }
  let rd = null;
  const dom = E.viewport.renderer.domElement;
  dom.addEventListener('pointerdown', (e) => {
    rd = { x: e.clientX, y: e.clientY, moved: false, btn: e.button };
    if (e.pointerType === 'touch' && e.isPrimary) { clearTimeout(rd.t); const p = rd; rd.t = setTimeout(() => { if (p === rd && !p.moved) { menuAt(p.x, p.y); p.moved = true; } }, 550); } else if (rd.t) clearTimeout(rd.t);
  });
  dom.addEventListener('pointermove', (e) => { if (rd && Math.abs(e.clientX - rd.x) + Math.abs(e.clientY - rd.y) > 8) { rd.moved = true; clearTimeout(rd.t); } });
  for (const k of ['pointerup', 'pointercancel']) dom.addEventListener(k, () => { if (rd) clearTimeout(rd.t); });
  dom.addEventListener('contextmenu', (e) => { e.preventDefault(); if (rd && (rd.moved || rd.btn !== 2)) return; menuAt(e.clientX, e.clientY); });
  // 키보드: 선택한 구조에서 메뉴(Shift+F10 · 메뉴 키)
  window.addEventListener('keydown', (e) => { if (/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) return; if (e.key === 'ContextMenu' || (e.shiftKey && e.key === 'F10')) { e.preventDefault(); const r = dom.getBoundingClientRect(); menuAt(r.left + r.width / 2, r.top + r.height / 2); } });

  // ---------- 전역 검색 ----------
  let pal = null;
  async function openSearch() {
    if (E.quiz && E.quiz.active) return;       // 퀴즈 중에는 이름을 찾을 수 없다
    if (!pal) {
      let data; try { data = await load(); } catch (e) { $('search').focus(); return; }
      pal = palette(data, { onPick: (x) => {
        if (x.kind.endsWith('기전')) { location.href = `index.html#/lesson/${encodeURIComponent(x.id)}`; return; }
        if (E.anatomy.has(x.id)) E.atlas.visit(x.id); else location.href = `explorer.html?scene=atlas&focus=${encodeURIComponent(x.id)}&mode=ghost`;
      }, hotkey: false });
    }
    pal.open();
  }
  document.addEventListener('keydown', (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); if (pal && pal.isOpen()) pal.close(); else openSearch(); } });
  return { openSearch, menuAt, paintBack, get infoOpen() { return !side.right.off; } };
}
