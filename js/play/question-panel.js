// 문제 입력판 (STEP 06): 하나 고르기·여러 개 고르기·순서 정하기·3D 구조 찾기
// 여기에는 판정이 없다. 고른 것을 글자로 바꿔 game.submit에 넘기고, 맞고 틀림은 Python(허용 정답 비교)이 정한다.
// 입력창 타이핑도 그대로 쓸 수 있다(선택지 문장을 치거나 번호 1·2·3을 친다).

const SEP = ' | ';
const ARROW = ' > ';

// 문제·학습 세션마다 같은 순서로 섞는다(다시 그려도 자리가 바뀌지 않게)
function shuffled(list, seed) {
  let h = 2166136261;
  for (const ch of seed) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
  const out = list.map((x, i) => ({ x, i }));
  for (let i = out.length - 1; i > 0; i -= 1) {
    h = Math.imul(h ^ (h >>> 13), 1540483477);
    const j = Math.abs(h) % (i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

// 오답 때: 고른 선택지의 까닭 (여러 개 고르기는 잘못 고른 것과 빠진 개수)
export function whyOf(candidates, value) {
  for (const c of candidates || []) {
    const q = c.question;
    const v = String(value).trim();
    if (q.input === 'choice') {
      const hit = q.choices.find((x) => x.text === v);
      if (hit && !hit.correct) return hit.why;
    }
    if (q.input === 'multi') {
      const picked = v.split('|').map((s) => s.trim()).filter(Boolean);
      const bad = q.choices.filter((x) => picked.includes(x.text) && !x.correct);
      if (bad.length) return bad.map((x) => `${x.text}: ${x.why}`).join(' / ');
      const miss = q.choices.filter((x) => x.correct && !picked.includes(x.text)).length;
      if (picked.length && miss && picked.every((x) => q.choices.some((c) => c.text === x))) return `고른 것은 맞지만 ${miss}개가 빠졌습니다.`;
    }
    if (q.input === 'order' && v.includes('>')) {
      const got = v.split('>').map((s) => s.trim());
      const at = q.items.findIndex((x, i) => x !== got[i]);
      if (at >= 0) return `${at + 1}번째부터 순서가 다릅니다.${q.why && q.why[at] ? ` ${q.why[at]}` : ''}`;
    }
    if (q.input === 'pick' && q.wrong && q.wrong[v]) return q.wrong[v];
  }
  return '';
}

export function choiceReasons(q) {
  if (!q) return [];
  if (q.choices) return q.choices;
  if (q.input === 'order' && q.why) return q.items.map((t, i) => ({ text: `${i + 1}. ${t}`, why: q.why[i] || '', correct: true })).filter((x) => x.why);
  return [];
}

// 번호 입력(1, 2, 1 3 …) → 선택지 글자. 번호가 아니면 그대로
export function expandNumbers(candidates, value, seed) {
  const c = (candidates || []).length === 1 ? candidates[0] : null;
  const q = c && c.question;
  if (!q || !/^[\d\s,]+$/.test(value)) return value;
  const nums = value.split(/[\s,]+/).filter(Boolean).map(Number);
  if (q.input === 'choice' || q.input === 'multi') {
    const list = shuffled(q.choices, seed + c.node);
    const picked = nums.map((n) => list[n - 1]).filter(Boolean);
    if (picked.length !== nums.length) return value;
    return picked.sort((a, b) => a.i - b.i).map((o) => o.x.text).join(SEP);
  }
  if (q.input === 'order') {
    const list = shuffled(q.items, seed + c.node);
    const picked = nums.map((n) => list[n - 1]).filter(Boolean);
    return picked.length === q.items.length ? picked.map((o) => o.x).join(ARROW) : value;
  }
  return value;
}

export function createQuestionPanel({ host, game, engine }) {
  let key = '';
  let cand = null;
  let picked = [];
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };
  const seed = () => game.lesson.id;
  const can = () => ['waiting_input', 'waiting_choice'].includes(game.state);

  // 3D에서 구조를 누르면 그 구조 ID를 낸다 (구조 찾기 문제일 때만)
  engine.selection.onSelect((oid) => {
    if (!cand || cand.question.input !== 'pick' || !oid || !can()) return;
    const sid = engine.anatomy.structureForObject(oid);
    if (sid) game.submit(sid);
  });

  // 객관식·여러 개·순서 문제는 버튼만 보인다. 같은 문제에 타이핑 입력창을 함께 띄우지 않는다(STEP 08 REBUILD).
  function typingRow(on) {
    for (const id of ['answer', 'btn-submit', 'btn-clear']) { const n = document.getElementById(id); if (n) n.hidden = !on; }
  }
  function clear() { key = ''; cand = null; picked = []; host.hidden = true; host.innerHTML = ''; typingRow(true); }

  function render(candidates) {
    const c = candidates.length === 1 && candidates[0].question && candidates[0].question.input !== 'typing' ? candidates[0] : null;
    if (!c) { clear(); return; }
    const k = `${c.node}/${game.view.steps}`;
    if (k !== key) { key = k; picked = []; }
    cand = c;
    host.hidden = false;
    host.innerHTML = '';
    const q = c.question;
    const off = !can();
    const button = (text, fn, cls) => { const b = el('button', cls, text); b.type = 'button'; b.disabled = off; b.addEventListener('click', fn); host.appendChild(b); return b; };
    typingRow(q.input === 'pick');
    if (q.input === 'pick') { host.append(el('div', 'picked', '3D 화면에서 구조를 누르세요. 이름을 입력해도 됩니다.')); return; }
    const list = shuffled(q.input === 'order' ? q.items : q.choices, seed() + c.node);
    list.forEach(({ x, i }, n) => {
      const text = q.input === 'order' ? x : x.text;
      const at = picked.indexOf(i);
      const label = q.input === 'order' && at >= 0 ? `${at + 1}. ${text}` : `${n + 1}) ${text}`;
      const b = button(label, () => {
        if (q.input === 'choice') { game.submit(text); return; }
        if (at >= 0) picked.splice(at, 1); else picked.push(i);
        render(game.view.candidates);
      }, 'opt');
      if (q.input !== 'choice') b.setAttribute('aria-pressed', String(at >= 0));
    });
    if (q.input === 'choice') return;
    host.append(el('div', 'picked', q.input === 'multi' ? `맞는 것을 모두 고르세요 (${picked.length}개 선택)` : `순서대로 누르세요 (${picked.length}/${q.items.length})`));
    const go = button('고른 답 제출', () => {
      const text = q.input === 'order' ? picked.map((i) => q.items[i]).join(ARROW) : [...picked].sort((a, b) => a - b).map((i) => q.choices[i].text).join(SEP);
      game.submit(text);
    }, 'go primary');
    go.disabled = off || (q.input === 'order' ? picked.length !== q.items.length : picked.length === 0);
    button('선택 취소', () => { picked = []; render(game.view.candidates); }, 'go');
  }

  return { render, clear };
}
