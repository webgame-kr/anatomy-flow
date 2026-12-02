// 앱 셸: 공통 왼쪽 메뉴(접기·펼치기), 스마트폰 아래 메뉴. 홈(index.html)과 Atlas(explorer.html)가 함께 쓴다.
// 기전 학습(play.html)에서는 쓰지 않는다(3D가 화면 전체).
const I = {
  home: '<path d="M4 11l8-7 8 7v9H4z"/>', atlas: '<circle cx="12" cy="5.5" r="2.5"/><path d="M12 8v7m-5-4h10M12 15l-3 6m3-6l3 6"/>', library: '<path d="M4 5h6v14H4zM14 5h6v14h-6z"/>',
  quiz: '<path d="M5 4h14v16H5z"/><path d="M9.5 9.2a2.5 2.5 0 1 1 3.6 2.2c-.8.4-1.1.9-1.1 1.8M12 16.6v.1"/>', wrong: '<path d="M6 4h9l4 4v12H6z"/><path d="M10 12l4 4m0-4l-4 4"/>',
  records: '<path d="M5 20V11m7 9V5m7 15v-6"/>', settings: '<circle cx="12" cy="12" r="3"/><path d="M12 3v3m0 12v3M3 12h3m12 0h3M5.6 5.6l2.1 2.1m8.6 8.6l2.1 2.1m0-12.8l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
  find: '<circle cx="11" cy="11" r="6"/><path d="M16 16l4 4"/>', fold: '<path d="M4 5h16v14H4zM10 5v14"/>',
};
export const MARK = '<svg class="nf-mark" viewBox="0 0 64 64" aria-hidden="true"><path d="M16 50V24c0-9 11-10 14-1l5 18c3 9 13 8 13-1V14"/><circle cx="32" cy="32" r="6"/></svg>';
const svg = (k) => `<svg viewBox="0 0 24 24" aria-hidden="true">${I[k]}</svg>`;
export const NAV = [['home', '홈', 'index.html#/home'], ['atlas', '해부학 Atlas', 'explorer.html'], ['library', '기전 학습', 'index.html#/library'], ['quiz', '문제 풀이', 'explorer.html?quiz=1'], ['wrong', '오답 노트', 'index.html#/wrong'], ['records', '학습 기록', 'index.html#/records'], ['settings', '설정', 'index.html#/settings']];
const BOTTOM = ['home', 'library', 'atlas', 'wrong', 'records'];

export function mountShell({ current, onSearch = null }) {
  let rail = document.getElementById('nf-rail');
  if (!rail) {
    rail = document.createElement('nav'); rail.id = 'nf-rail'; rail.className = 'nf-rail'; rail.setAttribute('aria-label', '주 메뉴');
    const bottom = document.createElement('nav'); bottom.id = 'nf-bottom'; bottom.className = 'nf-bottom'; bottom.setAttribute('aria-label', '아래 메뉴');
    document.body.prepend(rail); document.body.append(bottom);
    // V3: 로고(NF, 누르면 펼치기) · 검색 · 구분선 · 홈 · Atlas · 기전 학습 · 문제 풀이 · 오답 노트 · 학습 기록 · (아래) 설정
    const short = (n) => n.replace('해부학 ', '');
    const link = ([k, n, h]) => `<a data-k="${k}" href="${h}" title="${n}">${svg(k)}<span>${short(n)}</span></a>`;
    rail.innerHTML = `<button class="nf-fold" type="button" aria-label="메뉴 펼치기" aria-expanded="false"><span class="nf-logo" aria-hidden="true">NF</span><span class="nf-name">NURSE FLOW</span></button><button class="nf-find" type="button">${svg('find')}<span>검색</span><kbd>Ctrl K</kbd></button><span class="nf-sep" aria-hidden="true"></span>${NAV.filter((x) => x[0] !== 'settings').map(link).join('')}<span class="nf-grow" aria-hidden="true"></span>${link(NAV.find((x) => x[0] === 'settings'))}`;
    bottom.innerHTML = BOTTOM.map((k) => { const x = NAV.find((y) => y[0] === k); return `<a data-k="${k}" href="${x[2]}">${svg(k)}<span>${x[1].replace('해부학 ', '').replace('기전 ', '').replace('학습 기록', '기록').replace(' 노트', '')}</span></a>`; }).join('');
    const fold = rail.querySelector('.nf-fold');
    const open = (on) => { document.body.classList.toggle('rail-open', on); fold.setAttribute('aria-expanded', String(on)); fold.setAttribute('aria-label', on ? '메뉴 접기' : '메뉴 펼치기'); window.dispatchEvent(new Event('resize')); };
    fold.addEventListener('click', () => { const on = !document.body.classList.contains('rail-open'); open(on); window.nfApp.set('rail', on ? 'open' : 'fold'); });
    if (window.nfApp && window.nfApp.get('rail') === 'open' && window.innerWidth > 1100) open(true);
    document.body.classList.add('has-rail');
  }
  const find = rail.querySelector('.nf-find');
  find.hidden = !onSearch; find.onclick = onSearch;
  for (const a of document.querySelectorAll('#nf-rail a, #nf-bottom a')) { if (a.dataset.k === current) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); }
}
