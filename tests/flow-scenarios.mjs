// STEP 08-R 기전 탐험 화면 시험 (헤드리스 Edge, tools/validation/cdp-shot.mjs로 실행)
// 사용: node tests/flow-scenarios.mjs > <jobs.json>  →  node tools/validation/cdp-shot.mjs <jobs.json> <out>
// 각 작업: 실험(lab) 방식으로 단계를 열고, 정상 → 약물로 바꾼 뒤 상태(생리 값·박동 속도·무대 상태)를 읽는다.
const B = process.argv[2] || 'http://127.0.0.1:8771/';
const waitView = (n) => `await (async()=>{for(let k=0;k<240;k++){ if(__flow.lastView && __flow.lastView.n>=${n}) return; await new Promise(r=>setTimeout(r,250)); }})();`;
const read = `(()=>{ const e=__flow.engine; const a=e.anim&&e.anim.anim&&e.anim.anim.state('phy.beat.lv'); const v=__flow.view?Object.fromEntries(__flow.view.vars.filter(x=>['heart_rate','contractility','cardiac_output','mean_arterial_pressure','renin_activity','blood_volume','sodium_reabsorption'].includes(x.variable_id)).map(x=>[x.variable_id,x.label])):null; return {view:__flow.lastView, beat:a?+a.speed.toFixed(2):null, vars:v, stage:__flow.stage.state, text:document.getElementById('fx-text').textContent}; })()`;
const scen = (cond) => `(async()=>{ ${waitView(1)} const a=${read}; document.getElementById('${cond}').click(); ${waitView(2)} await new Promise(r=>setTimeout(r,2500)); const b=${read}; return {before:a, after:b}; })()`;
const job = (name, m, step, extra = '') => ({ name, url: `${B}flow.html?m=${m}&mode=lab&step=${step}${extra}`, width: 1280, height: 800, wait_ms: 500, eval: scen('fx-drugon'), after_eval_ms: 600 });
const jobs = [
  { name: 'warm', url: `${B}flow.html?m=beta_lactam&mode=lab&step=2`, width: 800, height: 600, wait_ms: 300 },
  job('A-heart', 'beta_blocker', 2), job('A-receptor', 'beta_blocker', 6), job('A-camp', 'beta_blocker', 8), job('A-renin', 'beta_blocker', 14),
  job('B-receptor', 'atropine', 3), job('B-organs', 'atropine', 7),
  job('C-nephron', 'loop_diuretic', 3), job('C-nkcc2', 'loop_diuretic', 5), job('C-volume', 'loop_diuretic', 8),
  job('D-cell', 'beta_lactam', 1), job('D-apply', 'beta_lactam', 5), job('D-gramneg', 'beta_lactam', 8), job('D-gramneg-amox', 'beta_lactam', 8, '&drug=amoxicillin'),
  job('A-mobile', 'beta_blocker', 6),
];
jobs[jobs.length - 1].width = 390; jobs[jobs.length - 1].height = 844; jobs[jobs.length - 1].mobile = true;
console.log(JSON.stringify(jobs, null, 1));
