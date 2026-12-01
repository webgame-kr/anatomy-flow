// 정답 가리기(암기·추론): 지금 문제의 정답 낱말이 해설·제목·이름표·경로·미니 정보 글자에 나오면 ○○로 바꿔 보인다.
// - 화면 글자만 바꾼다. 원래 글은 기억해 두었다가 다음 문제나 완료에서 되돌린다. 판정·데이터는 바꾸지 않는다.
// - 보기가 화면에 있는 문제(선택·순서)와 문제 문장에 이미 나온 낱말, 방향을 나타내는 일반 낱말은 가리지 않는다.
const GENERIC = /^(감소|증가|상승|하강|수축|이완|확장|높다|낮다|예|아니오)$/;
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

export function secretWords(game, mode) {
  if (mode.id === 'guide' || !game.view || !game.lesson || ['completed', 'ready', 'loading'].includes(game.state)) return [];
  const out = new Set(); let asked = '';
  for (const c of game.view.candidates || []) {
    const kind = (c.question && c.question.input) || 'typing';
    asked += ` ${c.prompt || ''} ${c.reason_prompt || ''}`;
    if (['choice', 'multi', 'order'].includes(kind) || (mode.isRevealed && mode.isRevealed(c.node))) continue;
    for (const n of [c.ko, c.en, ...(c.answers || [])]) if (n && String(n).trim().length >= 2 && !GENERIC.test(n)) out.add(String(n).trim());
  }
  const low = asked.toLowerCase();
  return [...out].filter((n) => !low.includes(n.toLowerCase())).sort((a, b) => b.length - a.length);
}
export const matcher = (words) => (words.length ? new RegExp(words.map((w) => (/^[\x20-\x7e]+$/.test(w) ? `(?<![A-Za-z0-9.])${esc(w)}(?![A-Za-z0-9])` : esc(w))).join('|'), 'gi') : null);

export function createAnswerMask({ game, mode, roots }) {
  let re = null; let key = '';
  const ATTR = ['title', 'aria-label'];
  const swap = (src) => (re ? src.replace(re, '○○') : src);
  function one(root) {
    const it = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = it.nextNode(); n; n = it.nextNode()) {
      const src = n.__shown !== undefined && n.data === n.__shown ? n.__src : n.data;
      const t = swap(src); n.__src = src; n.__shown = t;
      if (n.data !== t) n.data = t;
    }
    for (const el of [root, ...root.querySelectorAll('[title],[aria-label]')]) for (const a of ATTR) {
      const v = el.getAttribute(a); if (v === null) continue;
      const m = el.__mask || (el.__mask = {}); const src = m[a] && v === m[a].shown ? m[a].src : v; const t = swap(src);
      m[a] = { src, shown: t }; if (v !== t) el.setAttribute(a, t);
    }
  }
  const obs = new MutationObserver((list) => { if (!re) return; run(new Set(list.map((m) => roots.find((r) => r.contains(m.target))).filter(Boolean))); });
  const watch = () => { for (const r of roots) obs.observe(r, { childList: true, characterData: true, subtree: true, attributes: true, attributeFilter: ATTR }); };
  function run(set) { obs.disconnect(); for (const r of set) one(r); watch(); }
  function refresh() {
    const w = secretWords(game, mode); const k = w.join('|');
    if (k === key) return;
    key = k; re = matcher(w); run(roots);
  }
  watch();
  return { refresh, words: () => secretWords(game, mode) };
}
