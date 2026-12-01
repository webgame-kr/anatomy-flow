// 짧은 알림(토스트)과 문맥 메뉴. 화면을 가리지 않고, 화면 읽기 프로그램에도 알린다.
let box = null; let timer = null;
export function toast(text, { ms = 2200, action = null } = {}) {
  if (!box) { box = document.createElement('div'); box.className = 'nf-toast'; box.setAttribute('role', 'status'); box.setAttribute('aria-live', 'polite'); document.body.append(box); }
  box.textContent = text;
  if (action) { const b = document.createElement('button'); b.type = 'button'; b.textContent = action.label; b.onclick = () => { box.classList.remove('on'); action.run(); }; box.append(b); }
  box.classList.add('on');
  clearTimeout(timer); timer = setTimeout(() => box.classList.remove('on'), action ? 6000 : ms);
}

// items: [{label, run, disabled, note}] 또는 '-'
export function contextMenu(x, y, title, items) {
  closeMenu();
  const m = document.createElement('div'); m.className = 'nf-menu'; m.setAttribute('role', 'menu'); m.setAttribute('aria-label', title);
  if (title) { const h = document.createElement('p'); h.textContent = title; m.append(h); }
  for (const it of items) {
    if (it === '-') { m.append(document.createElement('hr')); continue; }
    const b = document.createElement('button'); b.type = 'button'; b.setAttribute('role', 'menuitem'); b.textContent = it.label; b.disabled = !!it.disabled; if (it.note) b.title = it.note;
    b.onclick = () => { closeMenu(); it.run(); };
    m.append(b);
  }
  document.body.append(m);
  const r = m.getBoundingClientRect();
  m.style.left = `${Math.max(6, Math.min(x, window.innerWidth - r.width - 6))}px`; m.style.top = `${Math.max(6, Math.min(y, window.innerHeight - r.height - 6))}px`;
  const last = document.activeElement;
  const bs = [...m.querySelectorAll('button:not(:disabled)')]; if (bs[0]) bs[0].focus({ preventScroll: true });
  m.addEventListener('keydown', (e) => { const i = bs.indexOf(document.activeElement); if (e.key === 'ArrowDown') { bs[(i + 1) % bs.length].focus(); e.preventDefault(); } else if (e.key === 'ArrowUp') { bs[(i + bs.length - 1) % bs.length].focus(); e.preventDefault(); } else if (e.key === 'Escape' || e.key === 'Tab') { closeMenu(); if (last && last.focus) last.focus(); e.preventDefault(); } e.stopPropagation(); });
  setTimeout(() => { document.addEventListener('pointerdown', outside, true); window.addEventListener('blur', closeMenu, { once: true }); }, 0);
  return m;
}
const outside = (e) => { if (!e.target.closest('.nf-menu')) closeMenu(); };
export function closeMenu() { document.removeEventListener('pointerdown', outside, true); for (const m of document.querySelectorAll('.nf-menu')) m.remove(); }
