// STEP 08-R 기전 탐험(FLOW) 화면
// - 한 Timeline(content/mechanisms/*.json)을 관찰·가이드·추론·실험 네 방식으로 본다.
// - 생리 상태는 Python(py/mechanism.py → 생리 엔진)이 계산한다. 이 파일은 보여 주기와 입력만 맡는다.
// - 정상/약물 조건은 실제 상태 변수(생리 엔진)와 애니메이션(심장 박동·기전 무대)을 함께 바꾼다.
import * as THREE from 'three';
import { checkWebGL, createPlayEngine } from '../play/play-engine.js';
import { createMolecularStage } from './molecular-stage.js';

const $ = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);
const SCALES = [['BODY', '전신'], ['ORGAN', '장기'], ['TISSUE', '조직'], ['CELL', '세포'], ['MEMBRANE', '세포막'], ['RECEPTOR', '수용체·운반체'], ['MOLECULE', '분자']];
const LABEL = { BASELINE: '기준', INCREASED: '증가 ↑', DECREASED: '감소 ↓', MARKEDLY_INCREASED: '크게 증가 ↑↑', MARKEDLY_DECREASED: '크게 감소 ↓↓', MIXED: '방향 혼합', UNKNOWN: '알 수 없음' };
const DWELL = { observe: 7000, lab: 0, guided: 7000, memory: 7000, reason: 7000 };
// 가이드·암기는 QUIZ와 같은 뜻: 가이드 = 정답을 보면서 입력(입력과 맞는 글자 강조), 암기 = 정답을 숨기고 입력
const MODE_KO = { observe: '관찰', guided: '가이드', memory: '암기', reason: '추론', lab: '실험' };
const TYPING = (m) => m === 'guided' || m === 'memory';
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// 오류 값이 Error가 아니어도(Python 준비 실패 {kind, detail} 등) 읽을 수 있는 글로 바꾼다
const why = (err) => (err && err.message) || (err && err.detail ? `Python 준비 실패(${err.kind || '?'}): ${err.detail}` : (typeof err === 'object' ? JSON.stringify(err) : String(err)));
const logs = [];
const log = (m, level = 'info') => { logs.push({ t: Math.round(performance.now()), level, m: String(m) }); if (level === 'error') console.error(m); };

const S = {
  doc: null, drug: 0, i: 0, mode: params.get('mode') || 'observe', playing: false, forced: null, override: null,
  token: 0, timer: null, panel: null, solved: new Set(), predicted: {}, view: null, values: {}, physio: false, ready: false,
  where: 'none',      // 지금 보이는 장면: body | stage | none
};
window.__flow = S;    // 시험·디버그용 읽기 전용 노출(정답 판정은 Python)

function fatal(msg) {
  $('fx-ready').hidden = true;
  const f = $('fx-fatal');
  f.hidden = false;
  f.innerHTML = `<h2>기전 탐험을 시작하지 못했습니다</h2><p>${esc(msg)}</p><p><button type="button" onclick="location.reload()">다시 시도</button> <a class="btn" href="index.html#/library/%EC%95%BD%EB%A6%AC%ED%95%99">약리학 목록으로</a></p>`;
}

let engine = null; let stage = null; let world = null;

const drugOf = () => S.doc.drugs[S.drug];
const stepOf = (i = S.i) => S.doc.steps[i];
// 이 단계에서 보일 조건: 사용자가 이 단계에서 바꾼 것 → 정상/약물 재생 → 단계 기본값
const condOf = (i = S.i) => (i === S.i && S.override) || S.forced || stepOf(i).default || 'normal';

function stepOps() {
  const d = drugOf();
  return S.doc.steps.map((s, i) => {
    const o = s.ops || {};
    const drugOps = [...(i === 0 ? d.ops || [] : []), ...(o.drug || [])];
    return { normal: [...(o.normal || [])], drug: drugOps };
  });
}

async function loadPhysiology() {
  const ph = S.doc.physiology;
  if (!ph) { S.physio = false; return; }
  const model = await (await fetch(ph.model, { cache: 'no-cache' })).json();
  if (Array.isArray(ph.visual_bindings)) { const keep = new Set(ph.visual_bindings); model.visual_bindings = model.visual_bindings.filter((b) => keep.has(b.binding_id)); }
  S.model = model;
  const r = await engine.client.call('mechanism.load', model, ph.scenario || 'sc.baseline', stepOps());
  if (!r.ok) throw new Error(`생리 모델: ${(r.errors || []).join(', ')}`);
  S.physio = true;
}

// ---------- 장면 ----------
function showWorld(on) {
  if (world) world.visible = on;
  if (engine.director && engine.director.stage) engine.director.stage.show(on);
  if (!on && engine.pulse) engine.pulse.cancelAll();
  if (on) stage.hide();
}
function stageCond(cond, cmds) {
  const d = drugOf();
  let rate = cond === 'drug' ? 0.8 : 1;
  const beat = (cmds || []).find((c) => c.action === 'animation_play' && /beat/.test(c.target || ''));
  if (beat && beat.speed) rate = beat.speed;
  return { drug: cond === 'drug', block: d.block === undefined ? 0.9 : d.block, rate, force: cond === 'drug' ? 1.1 : 0.7 };
}
function stageParams(spec) { return { ...(spec.params || {}), ...(drugOf().stage_params || {}) }; }

// Scene Readiness Gate: 보일 것이 실제로 있는지 확인한 뒤에만 막을 걷는다
function frameOk(box) {
  if (!box || box.isEmpty()) return false;
  const s = box.getSize(new THREE.Vector3());
  return Number.isFinite(s.x) && s.length() > 1e-6;
}

async function showView(step, cond, cmds, my) {
  const v = step.view || {};
  if (v.intro || v.shot) {
    if (!S.doc.scene) return { ok: false, why: '이 기전에는 전신 장면이 없음' };
    const from = S.where;
    if (from === 'stage') await engine.veil(true, 260);
    if (my !== S.token) return { ok: false, why: 'cancelled' };
    showWorld(true);
    S.where = 'body';
    let ok;
    if (v.intro) ok = await engine.director.intro(null); else ok = await engine.director.show(v.shot);
    if (from === 'stage') engine.veil(false, 320);
    const vis = engine.registry.roots().some((id) => engine.registry.get(id).object3D.visible);
    return { ok: ok !== false && vis, why: vis ? (ok === false ? '연출 취소' : '') : '보이는 모형이 없음' };
  }
  if (v.stage || v.model) {
    const changed = S.where !== 'stage';
    if (changed) await engine.veil(true, 260);
    if (my !== S.token) return { ok: false, why: 'cancelled' };
    if (S.doc.scene) showWorld(false);
    S.where = 'stage';
    let ok = false;
    try {
      ok = v.model ? await stage.show({ model: v.model }, stageCond(cond, cmds)) : await stage.show({ ...v.stage, params: stageParams(v.stage) }, stageCond(cond, cmds));
    } catch (err) { log(`기전 무대 실패: ${err.message}`, 'error'); ok = false; }
    if (v.stage) stage.set(v.stage.phase || 0, stageCond(cond, cmds));
    const box = stage.box(v.stage ? (S.focus || v.stage.focus) : 'all');
    const good = ok && frameOk(box);
    if (good) {
      const dir = new THREE.Vector3(...((v.stage && v.stage.dir) || [0.3, 0.05, 1])).normalize();   // 막 위·아래가 함께 보이게 거의 옆에서
      if (changed) { engine.camera.focusBox(box.clone().expandByScalar(box.getSize(new THREE.Vector3()).length() * 0.08), { duration: 0, direction: dir }); engine.veil(false, 320); } else await engine.camera.focusBox(box.clone().expandByScalar(box.getSize(new THREE.Vector3()).length() * 0.08), { duration: 900, direction: dir });
    } else if (changed) engine.veil(false, 200);
    return { ok: good, why: good ? '' : '기전 무대의 모형이 비어 있음' };
  }
  return { ok: false, why: '장면 정의 없음' };
}

// ---------- 단계 표시 ----------
async function go(i, { replay = false } = {}) {
  if (i < 0 || i >= S.doc.steps.length) return;
  const my = (S.token += 1);
  clearTimeout(S.timer);
  clearInterval(S.alt); clearInterval(S.live);
  if (i !== S.i || !replay) { S.override = null; S.focus = null; }
  S.i = i;
  const step = stepOf();
  let cond = condOf();
  // 추론: 예측 전에는 정상 상태를 보여 주고 결과(약물)를 가린다
  const needPredict = S.mode === 'reason' && step.reason && !(step.id in S.predicted);
  if (needPredict && !S.override) cond = 'normal';
  renderHead(step, cond);
  let r = { commands: [], view: null, changes: [] };
  if (S.physio) {
    r = await engine.client.call('mechanism.at', i, cond);
    if (my !== S.token) return;
    if (!r.ok) log(`생리 단계 오류: ${(r.errors || []).join(', ')}`, 'warn');
    if (S.doc.scene && r.commands && r.commands.length) engine.runner.run(r.commands.map((c) => ({ ...c }))).then((s) => { if (s && s.failed) log(`장면 명령 ${s.failed}개 실패(장식)`, 'warn'); });
    S.view = r.view;
  }
  const shown = await showView(step, cond, r.commands, my);
  if (my !== S.token) return;
  S.ready = shown.ok;
  S.lastView = { i, id: step.id, cond, ok: shown.ok, why: shown.why, where: S.where, n: (S.lastView ? S.lastView.n : 0) + 1 };
  if (!shown.ok && shown.why !== 'cancelled') { engine.status.warn(step.id, 'SCENE_NOT_READY', shown.why); log(`장면 준비 안 됨(${step.id}): ${shown.why}`, 'warn'); }
  $('fx-ready').hidden = true;
  renderBody(step, cond);
  if (S.panel) renderPanel();
  startLive(step, my);
  // 비교 단계: 사용자가 조건을 고르지 않았으면 같은 장면에서 정상 ↔ 약물을 번갈아 보여 준다(같은 카메라·같은 무대)
  if (step.alternate && !S.override && S.mode !== 'reason' && (step.view || {}).stage) {
    let c = cond;
    S.alt = setInterval(() => {
      if (my !== S.token) { clearInterval(S.alt); return; }
      c = c === 'drug' ? 'normal' : 'drug';
      stage.set(step.view.stage.phase || 0, stageCond(c));
      renderHead(step, c); renderBody(step, c);
    }, 3200);
  }
  // 할 일(타이핑·예측)
  const task = await taskFor(step, cond, my);
  if (my !== S.token) return;
  if (task === 'stop') { setPlaying(false); return; }
  if (S.playing) {
    const wait = DWELL[S.mode] || 7000;
    S.timer = setTimeout(() => { if (my === S.token && S.playing) { if (S.i < S.doc.steps.length - 1) go(S.i + 1); else setPlaying(false); } }, wait);
  }
}

// 무대에서 센 값(예: 새 교차결합 수, 펩타이드 길이)을 숫자로 보여 준다. 판정에는 쓰지 않는다.
function startLive(step, my) {
  const el = $('fx-live');
  if (!el) return;
  const spec = step.live;
  el.hidden = !spec;
  if (!spec) return;
  const draw = () => {
    if (my !== S.token) { clearInterval(S.live); return; }
    const v = stage.values();
    el.textContent = spec.map((x) => `${x.label} ${v[x.key] === undefined ? '-' : v[x.key]}${x.of ? ` / ${typeof x.of === 'number' ? x.of : v[x.of]}` : ''}`).join(' · ');
  };
  draw();
  S.live = setInterval(draw, 400);
}

function renderHead(step, cond) {
  const d = drugOf();
  $('fx-drug').textContent = `${S.doc.title} · ${d.name}`;
  // 위 줄: QUIZ와 같게 '방식 모드 · 단계/전체 · 규모'. 단계 이름은 설명판 머리에 둔다
  const sc = (SCALES.find(([k]) => k === step.scale) || [])[1] || '';
  $('fx-step').textContent = `${MODE_KO[S.mode] || ''} 모드 · ${S.i + 1} / ${S.doc.steps.length}${sc ? ` · ${sc}` : ''}`;
  $('fx-sname').textContent = `${step.title}${step.branch ? ' (갈래)' : ''}`;
  $('fx-prog').style.width = `${Math.round(((S.i + 1) / S.doc.steps.length) * 100)}%`;
  $('fx-count').textContent = `${S.i + 1}/${S.doc.steps.length}`;
  const at = SCALES.findIndex(([k]) => k === step.scale);
  $('fx-scale').innerHTML = SCALES.map(([k, t], n) => `<li class="${n === at ? 'on' : n < at ? 'past' : ''}" data-k="${k}">${t}</li>`).join('');
  $('fx-normal').setAttribute('aria-pressed', String(cond === 'normal'));
  $('fx-drugon').setAttribute('aria-pressed', String(cond === 'drug'));
  document.body.dataset.cond = cond;
  $('fx-cond-tag').textContent = cond === 'drug' ? `약물: ${d.name}` : '정상';
  $('fx-drugon').textContent = matchMedia('(max-width: 760px)').matches ? d.name : `${d.name} 적용`;
  $('fx-prev').disabled = S.i === 0;
  $('fx-next').disabled = S.i === S.doc.steps.length - 1;
}

function varChips(ids) {
  if (!S.physio || !S.view || !ids || !ids.length) return '';
  const by = new Map(S.view.vars.map((v) => [v.variable_id, v]));
  return ids.filter((k) => by.has(k)).map((k) => { const v = by.get(k); const lab = v.label || 'BASELINE'; return `<span class="chip lv-${lab.toLowerCase()}"><i>${esc(v.name_ko || k)}</i><b>${esc(LABEL[lab] || lab)}</b></span>`; }).join('');
}

function renderBody(step, cond) {
  const side = step[cond] || step.normal;
  $('fx-text').textContent = side.text;
  const tags = [];
  if (step.effect === 'direct') tags.push('<span class="tag direct">직접 효과</span>');
  if (step.effect === 'secondary') tags.push('<span class="tag secondary">2차 효과</span>');
  if (step.supplementary) tags.push(`<span class="tag supp" title="${esc(step.supplementary)}">보충 설명(강의 외)</span>`);
  if (step.unverified) tags.push(`<span class="tag unv" title="${esc(step.unverified)}">강의자료 미확인</span>`);
  if (step.evidence) tags.push(`<span class="tag ev">근거 ${esc(step.evidence.join(', '))}</span>`);
  if ((step.view || {}).stage || (step.view || {}).model) tags.push('<span class="tag concept">개념 모형</span>');
  $('fx-tags').innerHTML = tags.join('');
  $('fx-chips').innerHTML = varChips(step.vars || []);
  // 장기 선택 비교
  const fc = step.focus_choices;
  $('fx-focus').hidden = !fc;
  if (fc) {
    $('fx-focus').innerHTML = fc.map((c) => `<button type="button" data-f="${c.id}" aria-pressed="${(S.focus || 'all') === c.id}">${esc(c.text)}</button>`).join('') + (S.focus && step.facts && step.facts[S.focus] && cond === 'drug' ? `<span class="fact">${esc(step.facts[S.focus])}</span>` : '');
  }
}

// ---------- 타이핑 Checkpoint · 추론 ----------
function hideTask() { $('fx-task').hidden = true; $('fx-type').hidden = true; $('fx-ans').hidden = true; $('fx-choices').hidden = true; $('fx-task-msg').textContent = ''; }
function taskFor(step, cond, my) {
  hideTask();
  if (TYPING(S.mode) && step.checkpoint && !S.solved.has(step.id)) return askTyping(step, my);
  if (S.mode === 'reason' && step.reason && !(step.id in S.predicted)) return askReason(step, my);
  if (S.mode === 'reason' && step.reason && step.id in S.predicted) showReasonResult(step);
  return Promise.resolve('ok');
}
function askTyping(step, my) {
  const cp = step.checkpoint;
  $('fx-task').hidden = false; $('fx-type').hidden = false;
  $('fx-task-q').textContent = cp.prompt;
  const input = $('fx-answer'); input.value = ''; input.disabled = false;
  // 가이드 모드에서만 답 줄을 보이고 입력과 맞는 글자를 강조한다(QUIZ 가이드와 같음). 암기 모드는 숨긴다
  const full = cp.answers[0]; const ans = $('fx-ans');
  const showAns = () => {
    const typed = input.value.trim().toLowerCase(); const on = !!typed && full.toLowerCase().startsWith(typed);
    ans.innerHTML = `<span class="k">${on ? '입력과 일치' : '답'}</span><span class="v">${on ? `<mark>${esc(full.slice(0, typed.length))}</mark>${esc(full.slice(typed.length))}` : esc(full)}</span>`;
  };
  ans.hidden = S.mode !== 'guided'; if (!ans.hidden) showAns();
  setTimeout(() => input.focus({ preventScroll: true }), 50);
  let wrong = 0;
  return new Promise((resolve) => {
    const submit = async () => {
      const text = input.value;
      if (!text.trim()) return;
      const ok = await engine.client.call('mechanism.check', text, cp.answers);
      if (my !== S.token) { cleanup(); resolve('cancel'); return; }
      if (ok) {
        S.solved.add(step.id);
        $('fx-task-msg').textContent = `정답: ${cp.answers[0]}`;
        $('fx-task-msg').className = 'fx-task-msg ok';
        input.disabled = true; cleanup();
        setTimeout(() => { if (my === S.token) hideTask(); }, 1600);
        resolve('ok');
      } else {
        wrong += 1;
        $('fx-task-msg').className = 'fx-task-msg bad';
        $('fx-task-msg').textContent = wrong >= 2 ? `다시 입력해 보세요. 힌트: ${cp.hint || ''}` : '다시 입력해 보세요.';
        input.select();
      }
    };
    const onKey = (ev) => { if (ev.key === 'Enter' && !ev.isComposing) { ev.preventDefault(); submit(); } };
    const onHint = () => { $('fx-task-msg').className = 'fx-task-msg'; $('fx-task-msg').textContent = `힌트: ${cp.hint || '-'}`; };
    const onInput = () => { if (!ans.hidden) showAns(); };
    const cleanup = () => { input.removeEventListener('input', onInput); input.removeEventListener('keydown', onKey); $('fx-submit').removeEventListener('click', submit); $('fx-hint').removeEventListener('click', onHint); };
    input.addEventListener('input', onInput); input.addEventListener('keydown', onKey); $('fx-submit').addEventListener('click', submit); $('fx-hint').addEventListener('click', onHint);
    S.cancelTask = () => { cleanup(); resolve('cancel'); };
  });
}
function askReason(step, my) {
  const rs = step.reason;
  $('fx-task').hidden = false; $('fx-choices').hidden = false;
  $('fx-task-q').textContent = `예측: ${rs.prompt}`;
  $('fx-choices').innerHTML = rs.choices.map((c) => `<button type="button" data-c="${c.id}">${esc(c.text)}</button>`).join('');
  return new Promise((resolve) => {
    const onClick = (ev) => {
      const b = ev.target.closest('button[data-c]'); if (!b) return;
      $('fx-choices').removeEventListener('click', onClick);
      S.predicted[step.id] = b.dataset.c;
      if (my !== S.token) { resolve('cancel'); return; }
      // 예측 뒤: 같은 단계를 약물 조건으로 다시 보여 주고 결과와 비교
      S.override = 'drug';
      go(S.i, { replay: true });
      resolve('stop-quiet');
    };
    $('fx-choices').addEventListener('click', onClick);
    S.cancelTask = () => { $('fx-choices').removeEventListener('click', onClick); resolve('cancel'); };
  });
}
function answerOf(rs) { return (rs.answer_by_drug && rs.answer_by_drug[drugOf().id]) || rs.answer; }
function showReasonResult(step) {
  const rs = step.reason;
  const ans = answerOf(rs);
  const mine = S.predicted[step.id];
  const txt = (id) => (rs.choices.find((c) => c.id === id) || { text: LABEL[id] || id }).text;
  $('fx-task').hidden = false;
  $('fx-task-q').textContent = `예측: ${rs.prompt}`;
  $('fx-task-msg').className = `fx-task-msg ${mine === ans ? 'ok' : 'bad'}`;
  $('fx-task-msg').textContent = `내 예측 ${txt(mine)} · 결과 ${txt(ans)} — ${rs.why}`;
}

// ---------- 재생 ----------
function setPlaying(on) {
  S.playing = on;
  $('fx-toggle').textContent = on ? '❚❚ 일시정지' : '▶ 재생';
  $('fx-toggle').setAttribute('aria-label', on ? '일시정지' : '재생');
  clearTimeout(S.timer);
  if (on) { const my = S.token; S.timer = setTimeout(() => { if (my === S.token && S.playing && $('fx-task').hidden) { if (S.i < S.doc.steps.length - 1) go(S.i + 1); else setPlaying(false); } }, 1200); }
}
function cancelTask() { if (S.cancelTask) { S.cancelTask(); S.cancelTask = null; } hideTask(); }

async function setDrug(k) {
  if (k === S.drug) return;
  S.drug = k;
  if (S.physio) { const r = await engine.client.call('mechanism.load', S.model, S.doc.physiology.scenario || 'sc.baseline', stepOps()); if (!r.ok) log(`약물 바꾸기 실패: ${r.errors}`, 'error'); }
  stage.hide(); S.where = S.doc.scene ? 'body' : 'none';
  if (S.doc.scene) showWorld(true);
  go(S.i, { replay: true });
}

// ---------- 패널(하나만) ----------
async function compareRows() {
  if (!S.physio) return null;
  const ids = (stepOf().vars && stepOf().vars.length ? stepOf().vars : S.doc.vars);
  const n = await engine.client.call('mechanism.at', S.i, 'normal'); const nv = await engine.client.call('mechanism.values', ids);
  const d = await engine.client.call('mechanism.at', S.i, 'drug'); const dv = await engine.client.call('mechanism.values', ids);
  const cur = await engine.client.call('mechanism.at', S.i, condOf());          // 화면 상태로 되돌린다
  S.view = cur.view;
  void n; void d;
  return ids.filter((k) => nv[k]).map((k) => ({ k, name: nv[k].name_ko || k, n: nv[k].label, d: dv[k].label }));
}
async function renderPanel() {
  const p = S.panel; const body = $('fx-side-body');
  $('fx-side').hidden = !p;
  document.querySelectorAll('.fx-panels button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.panel === p)));
  if (!p) return;
  const titles = { list: '기전 흐름', compare: '정상 · 약물 비교', vars: '상태 변수', info: '근거와 한계' };
  $('fx-side-title').textContent = titles[p];
  if (p === 'list') {
    body.innerHTML = `<ol class="fx-list">${S.doc.steps.map((s, i) => `<li><button type="button" data-step="${i}" class="${i === S.i ? 'on' : ''}"><span class="sc">${esc((SCALES.find(([k]) => k === s.scale) || ['', s.scale])[1])}</span>${esc(s.title)}${s.apply ? ' <b class="ap">약물</b>' : ''}${s.checkpoint && TYPING(S.mode) ? (S.solved.has(s.id) ? ' ✓' : ' ⌨') : ''}</button></li>`).join('')}</ol>`;
  } else if (p === 'compare') {
    const rows = await compareRows();
    const drugs = S.doc.drugs.map((d, k) => `<li class="${k === S.drug ? 'on' : ''}"><button type="button" data-drug="${k}">${esc(d.name)}</button><span>${esc(d.class)}</span><p>${esc(d.note)}</p></li>`).join('');
    body.innerHTML = (rows ? `<table class="fx-cmp"><thead><tr><th>변수(이 단계)</th><th>정상</th><th>${esc(drugOf().name)}</th></tr></thead><tbody>${rows.map((r) => `<tr><td>${esc(r.name)}</td><td class="lv-${r.n.toLowerCase()}">${esc(LABEL[r.n] || r.n)}</td><td class="lv-${r.d.toLowerCase()}">${esc(LABEL[r.d] || r.d)}</td></tr>`).join('')}</tbody></table>` : '<p class="muted">이 기전은 생리 모델 변수가 없습니다. 화면의 정상 · 약물 버튼으로 모습을 비교합니다.</p>') + `<h4>약물 비교</h4><ul class="fx-drugs">${drugs}</ul>`;
  } else if (p === 'vars') {
    body.innerHTML = S.physio && S.view ? `<div class="fx-chips col">${varChips(S.doc.vars)}</div><p class="muted">값은 방향(증가·감소)만 보이는 교육용 단순화 모델입니다.</p>` : '<p class="muted">이 기전은 생리 모델 변수가 없습니다.</p>';
  } else if (p === 'info') {
    const st = stepOf();
    body.innerHTML = `<p><b>이 단계</b>: ${st.evidence ? `근거 ${esc(st.evidence.join(', '))}` : ''}${st.unverified ? `<br><span class="tag unv">${esc(st.unverified)}</span>` : ''}${st.supplementary ? `<br><span class="tag supp">보충 설명: ${esc(st.supplementary)}</span>` : ''}${!st.evidence && !st.unverified ? '연결 설명 단계' : ''}</p><h4>한계</h4><ul>${S.doc.limitations.map((l) => `<li>${esc(l)}</li>`).join('')}</ul><p class="muted">${esc(S.doc.note)}</p><p class="muted">근거 표기는 받은 강의자료의 별칭과 쪽 번호입니다(원문은 공개하지 않음).</p>`;
  }
}

function bind() {
  $('fx-prev').addEventListener('click', () => { cancelTask(); go(S.i - 1); });
  $('fx-next').addEventListener('click', () => { cancelTask(); go(S.i + 1); });
  $('fx-repeat').addEventListener('click', () => { cancelTask(); stage.kit && stage.kit.reset && stage.kit.reset(); go(S.i, { replay: true }); });
  $('fx-toggle').addEventListener('click', () => setPlaying(!S.playing));
  $('fx-normal').addEventListener('click', () => { cancelTask(); S.override = 'normal'; go(S.i, { replay: true }); });
  $('fx-drugon').addEventListener('click', () => { cancelTask(); S.override = 'drug'; go(S.i, { replay: true }); });
  $('fx-play-normal').addEventListener('click', () => { cancelTask(); S.forced = 'normal'; S.override = null; go(0); setPlaying(true); });
  $('fx-play-drug').addEventListener('click', () => { cancelTask(); S.forced = 'drug'; S.override = null; go(0); setPlaying(true); });
  $('fx-drugsel').addEventListener('change', (ev) => { cancelTask(); setDrug(Number(ev.target.value)); });
  document.querySelectorAll('.fx-modes button').forEach((b) => b.addEventListener('click', () => setMode(b.dataset.mode)));
  document.querySelectorAll('.fx-panels button').forEach((b) => b.addEventListener('click', () => { S.panel = S.panel === b.dataset.panel ? null : b.dataset.panel; renderPanel(); }));
  $('fx-side-close').addEventListener('click', () => { S.panel = null; renderPanel(); });
  $('fx-side-body').addEventListener('click', (ev) => {
    const s = ev.target.closest('[data-step]'); if (s) { cancelTask(); go(Number(s.dataset.step)); return; }
    const d = ev.target.closest('[data-drug]'); if (d) { $('fx-drugsel').value = d.dataset.drug; setDrug(Number(d.dataset.drug)); }
  });
  $('fx-focus').addEventListener('click', (ev) => {
    const b = ev.target.closest('[data-f]'); if (!b) return;
    S.focus = b.dataset.f;
    const box = stage.box(S.focus);
    if (frameOk(box)) engine.camera.focusBox(box.clone().expandByScalar(box.getSize(new THREE.Vector3()).length() * 0.1), { duration: 800, direction: new THREE.Vector3(0, 0.1, 1).normalize() });
    renderBody(stepOf(), condOf());
  });
  document.addEventListener('keydown', (ev) => {
    if (ev.target && ev.target.closest && ev.target.closest('input, select, textarea')) return;
    if (ev.key === 'ArrowRight') $('fx-next').click();
    else if (ev.key === 'ArrowLeft') $('fx-prev').click();
    else if (ev.key === ' ') { ev.preventDefault(); $('fx-toggle').click(); }
  });
}
function setMode(m) {
  if (!['observe', 'guided', 'memory', 'reason', 'lab'].includes(m)) m = 'observe';
  S.mode = m;
  document.body.dataset.mode = m;
  document.querySelectorAll('.fx-modes button').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.mode === m)));
  const u = new URL(location.href); u.searchParams.set('mode', m); history.replaceState(null, '', u);
  cancelTask();
  if (m === 'lab') { setPlaying(false); S.panel = 'compare'; } else if (S.panel === 'compare') S.panel = null;
  if (S.doc) go(S.i, { replay: true });
}

// 좁은 화면: 조건 전환을 설명판 머리로, 패널 버튼을 3D 위쪽 줄로 옮긴다(이벤트는 그대로). 위·아래 막대 높이를 CSS 변수로 둔다.
function phoneLayout() {
  const mq = matchMedia('(max-width: 760px)');
  const cond = document.querySelector('.fx-cond'); const panels = document.querySelector('.fx-panels'); const bar = document.querySelector('.fx-bar');
  const place = () => {
    if (mq.matches) { $('fx-caption').prepend(cond); document.body.append(panels); } else { bar.insertBefore(cond, bar.children[1] || null); bar.append(panels); }
    if (S.doc) renderHead(stepOf(), condOf());
  };
  const measure = () => { const st = document.body.style; st.setProperty('--fx-top-h', `${document.querySelector('.fx-top').offsetHeight}px`); st.setProperty('--fx-bar-h', `${bar.offsetHeight}px`); };
  new ResizeObserver(measure).observe(document.querySelector('.fx-top')); new ResizeObserver(measure).observe(bar);
  mq.addEventListener('change', place); place(); measure();
}

async function boot() {
  const id = (params.get('m') || 'beta_blocker').replace(/[^a-z0-9_]/g, '');
  $('fx-ready').hidden = false;
  if (!checkWebGL()) { fatal('이 브라우저에서 WebGL(3D)을 쓸 수 없습니다.'); return; }
  const res = await fetch(`content/mechanisms/${id}.json`, { cache: 'no-cache' });
  if (!res.ok) { fatal(`기전 콘텐츠를 찾지 못했습니다: ${id}`); return; }
  S.doc = await res.json();
  document.title = `NURSE FLOW · ${S.doc.title} 기전 탐험`;
  $('fx-back').href = `index.html#/flow/${id}`;   // 나가면 FLOW 상세(방식 고르기)로
  phoneLayout();
  $('fx-drugsel').innerHTML = S.doc.drugs.map((d, k) => `<option value="${k}">${esc(d.name)}</option>`).join('');
  const want = params.get('drug'); const k = S.doc.drugs.findIndex((d) => d.id === want); if (k > 0) { S.drug = k; $('fx-drugsel').value = String(k); }
  engine = createPlayEngine({ container: $('viewport'), labelContainer: $('viewport'), log, onPythonStatus: (st, text) => { if (st === 'error') log(`Python: ${text}`, 'error'); } });
  world = engine.viewport.scene.getObjectByName('world');
  stage = createMolecularStage({ scene: engine.viewport.scene, camera: engine.viewport.camera, container: $('viewport'), loader: engine.loader, log });
  stage.root.scale.setScalar(0.1); stage.root.position.set(8, 1, 0);
  engine.tickers.push((dt) => stage.tick(dt));
  S.stage = stage; S.engine = engine;
  const py = engine.client.start();
  try {
    if (S.doc.scene) {
      $('fx-ready-msg').textContent = '전신 3D 모형을 불러오는 중';
      await engine.loadAnatomy(S.doc.scene.url, { animations: S.doc.scene.animations });
      await engine.director.load({ id: `mech.${S.doc.mechanism_id}` }, { quality: engine.quality.settings().level, config: S.doc.cinema });
      if (engine.labels) engine.labels.setVisible(false);
    }
    $('fx-ready-msg').textContent = 'Python 생리 엔진을 준비하는 중';
    await py;
    await loadPhysiology();
  } catch (err) { log(why(err), 'error'); fatal(why(err)); return; }
  bind();
  const st = Number(params.get('step'));
  S.i = Number.isInteger(st) && st > 0 && st <= S.doc.steps.length ? st - 1 : 0;
  setMode(S.mode);
  if (S.mode === 'observe' && params.get('autoplay') !== '0') setPlaying(true);
  document.body.dataset.ready = '1';
}

boot().catch((err) => { log((err && err.stack) || why(err), 'error'); fatal(why(err)); });
