// 불러오는 상태 안내: 지금 단계 · 실제로 받은 모형 수, 느리면 고를 수 있는 행동. 화면을 막지 않는다(뒤로 가기·메뉴는 그대로 된다).
import { CODE_KO } from '../engine/scene-status.js';

export function createLoadNotice({ status, loader, home, host = document.body, slowMs = 8000, onRetry = () => location.reload() }) {
  const box = document.createElement('div'); box.className = 'load-notice'; box.setAttribute('role', 'status'); box.hidden = true;
  const text = document.createElement('span'); const acts = document.createElement('span'); acts.className = 'ln-a';
  const btn = (t, f) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = f; acts.append(b); return b; };
  const retry = btn('다시 시도', () => onRetry()); const wait = btn('계속 기다리기', () => { quietUntil = performance.now() + slowMs * 2; paint(); });
  const back = document.createElement('a'); back.className = 'btn'; back.href = home; back.textContent = '나가기'; acts.append(back);
  box.append(text, acts); host.append(box);
  let quietUntil = 0; let message = null;
  function paint() {
    const r = status.current(); const s = loader ? loader.stats : null; const now = performance.now();
    if (message) { box.hidden = false; box.dataset.kind = 'error'; text.textContent = message; retry.hidden = false; wait.hidden = true; return; }
    if (!r) { box.hidden = true; return; }
    const slow = now - r.at > slowMs && now > quietUntil;
    box.hidden = !slow; if (!slow) return;
    box.dataset.kind = 'slow'; wait.hidden = false; retry.hidden = false;
    const n = s && s.want ? ` · 모형 ${s.done}/${s.want}개 받음` : '';
    text.textContent = `연결이 느립니다. 3D 장면을 ${r.stage === 'request' ? '내려받는' : '준비하는'} 중${n}`;
  }
  const id = setInterval(paint, 500);
  status.onChange(paint);
  return { paint, error(code, extra = '') { message = `${CODE_KO[code] || CODE_KO.UNKNOWN}${extra ? ` ${extra}` : ''}`; paint(); }, clear() { message = null; paint(); }, stop() { clearInterval(id); box.remove(); }, get visible() { return !box.hidden; } };
}
