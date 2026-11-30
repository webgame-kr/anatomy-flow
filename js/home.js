// STEP 05-E 홈: 시작 링크, 기전 학습 목록, 최근·즐겨찾기, 이 브라우저의 학습 기록(읽기만)
import { createAtlasState } from './atlas/atlas-state.js';

const $ = (id) => document.getElementById(id);
const st = createAtlasState();
function links(ul, rows, empty) {
  ul.innerHTML = '';
  if (!rows.length) { const li = document.createElement('li'); li.innerHTML = '<span class="muted"></span>'; li.firstChild.textContent = empty; ul.appendChild(li); return; }
  for (const [text, href, sub] of rows) {
    const li = document.createElement('li');
    const a = document.createElement('a');
    a.href = href;
    a.textContent = text;
    if (sub) { const s = document.createElement('span'); s.className = 'muted'; s.textContent = sub; a.appendChild(s); }
    li.appendChild(a);
    ul.appendChild(li);
  }
}
const go = (x) => [x.name || x.id, `explorer.html?scene=atlas&focus=${encodeURIComponent(x.id)}`];
links($('hm-recent'), st.data.recent.slice(0, 6).map(go), '아직 없습니다. Atlas에서 구조를 골라 보세요.');
links($('hm-fav'), st.data.favorites.slice(0, 6).map(go), '정보 패널의 ☆로 추가합니다.');

// 기존 Play 기록(형식을 바꾸지 않고 읽기만)
function read(key) { try { const v = JSON.parse(localStorage.getItem(key) || '[]'); return Array.isArray(v) ? v : []; } catch (_) { return []; } }
const recs = [...read('flowengine.records.v1'), ...read('nurseflow.records.v2')];
const done = new Set(recs.map((r) => r.content_id || r.content).filter(Boolean));
const quiz = st.data.quiz;
const total = quiz.reduce((s, q) => s + (q.total || 0), 0);
const right = quiz.reduce((s, q) => s + (q.right || 0), 0);
$('hm-stats').innerHTML = '<dl class="hm-stats"></dl>';
for (const [k, v] of [['관찰한 구조', `${Object.keys(st.data.viewed).length}개`], ['퀴즈', total ? `${right} / ${total} (${Math.round(right / total * 1000) / 10}%)` : '아직 없음'],
  ['다시 볼 오답 구조', `${st.wrongIds().length}개`], ['기전 학습 기록', `${recs.length}회 · 콘텐츠 ${done.size}개`]]) {
  const dt = document.createElement('dt'); dt.textContent = k;
  const dd = document.createElement('dd'); dd.textContent = v;
  $('hm-stats').firstChild.append(dt, dd);
}
fetch('content/lessons/index.json', { cache: 'no-cache' }).then((r) => r.json()).then((d) => {
  links($('hm-lessons'), d.lessons.filter((l) => !l.id.startsWith('test.') && l.playable !== false).map((l) => [l.title, `play.html?lesson=${encodeURIComponent(l.id)}`, l.system]), '학습 콘텐츠가 없습니다.');
}).catch(() => links($('hm-lessons'), [], '학습 목록을 불러오지 못했습니다. 새로고침해 주세요.'));
