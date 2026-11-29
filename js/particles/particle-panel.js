// Sandbox 입자·스트리밍 패널 (STEP 04-D, 개발자 화면)
// - 입자 장면: Emitter 목록(상태·개수)과 장면 데이터의 particle_actions 버튼. 버튼 명령은 Python(scene_commands.build)이 검사한 뒤 실행한다.
//   Python이 준비되지 않았으면 JS 검사(command-runner)만 거쳐 실행한다.
// - 스트리밍 장면: 계통·구조별 지연 로딩, LOD, 캐시 상태, 미리 불러오기, 해제.

function el(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text !== undefined) n.textContent = text;
  return n;
}
function button(label, fn, cls = '') {
  const b = el('button', cls, label);
  b.type = 'button';
  b.addEventListener('click', fn);
  return b;
}
const kb = (n) => (n === null || n === undefined ? '-' : n >= 1048576 ? `${(n / 1048576).toFixed(1)} MB` : `${Math.round(n / 1024)} KB`);

export function createParticlePanel({ container, particles, runCommands, streaming = null, cache = null, lod = null, log = () => {} }) {
  let timer = null;

  function render(sceneDef) {
    if (timer) clearInterval(timer);
    container.innerHTML = '';
    const hasParticles = !!sceneDef.particles;
    const hasStreaming = !!sceneDef.streaming && streaming;
    if (!hasParticles && !hasStreaming) {
      container.append(el('p', 'muted', '입자 장면(PA~PD)과 스트리밍 장면(PS)에서 쓸 수 있습니다. 다른 장면에서도 입자 명령은 command-runner로 실행됩니다.'));
      return;
    }
    if (hasParticles) {
      container.append(el('p', 'muted', '배경 입자는 화면 표현입니다. 학습 상태·Checkpoint와 연결되지 않습니다. 입자 수는 실제 세포 수·농도가 아닙니다.'));
      const acts = el('div', 'row');
      for (const a of sceneDef.particle_actions || []) acts.append(button(a.label, () => runCommands(a.commands, a.label), a.primary ? 'primary' : ''));
      container.append(acts);
      const table = el('pre', 'perf-pre');
      container.append(table);
      timer = setInterval(() => {
        if (!container.isConnected) { clearInterval(timer); return; }
        const st = particles.stats();
        const lines = [`활성 ${st.active} / 풀 ${st.capacity} (재사용 ${st.reused}) · 그룹 ${st.groups} · 결합 ${st.bound} · 품질 배율 ${st.density} · 최대 ${st.maxParticles} · 갱신 ${st.updateMs} ms`];
        for (const id of particles.emitterIds()) {
          const e = particles.emitter(id);
          lines.push(`${id.padEnd(14)} ${e.state.padEnd(8)} ${String(e.alive).padStart(5)}개 · 배율 ${e.rateScale} · ${e.particle_type}`);
        }
        table.textContent = lines.join('\n');
      }, 400);
    }
    if (hasStreaming) renderStreaming(sceneDef);
  }

  function renderStreaming() {
    const m = streaming.manifest;
    container.append(el('p', 'muted', `매니페스트: 자산 ${m.assets.length}개 · LOD 그룹 ${Object.keys(m.lod_groups).length}개. 처음에는 아무것도 불러오지 않습니다.`));
    const sys = el('div', 'row');
    for (const s of m.systems) {
      const b = button(`${s.name_ko} ${s.assets.length}`, async () => {
        const ids = streaming.query.bySystem(s.id).map((a) => a.asset_id);
        const t0 = performance.now();
        const res = await streaming.request(ids);
        log(`계통 로딩 ${s.id}: ${res.filter(Boolean).length}개 · ${Math.round(performance.now() - t0)} ms (캐시 ${res.filter((r) => r && r.fromCache).length}개)`);
      });
      b.disabled = s.assets.length === 0;
      if (!s.assets.length) b.title = '배포 가능한 모델 없음 (ANATOMY_COVERAGE.md)';
      sys.append(b);
    }
    container.append(el('h3', '', '계통별 로딩'), sys);
    // 구조별
    const ids = [...new Set(m.assets.flatMap((a) => a.anatomical_ids))].sort();
    const sel = el('select');
    sel.setAttribute('aria-label', '해부학 구조');
    for (const id of ids) { const o = el('option', '', id); o.value = id; sel.append(o); }
    const row = el('div', 'row');
    row.append(sel, button('구조의 모델 불러오기', async () => {
      const list = streaming.query.byStructure(sel.value).map((a) => a.asset_id);
      const res = await streaming.request(list);
      log(`구조 ${sel.value} → 모델 ${list.join(', ')} (${res.filter(Boolean).length}개)`);
    }));
    container.append(el('h3', '', '구조별 로딩 (해부학 ID → 자산 ID)'), row);
    // LOD
    const lodRow = el('div', 'row');
    for (const g of Object.keys(m.lod_groups)) {
      lodRow.append(button(`${g} 불러오기 (LOD 자동)`, async () => {
        const start = streaming.query.lodLevels(g).slice(-1)[0];   // 가장 가벼운 수준부터
        const [r] = await streaming.request([start.asset_id]);
        if (r && lod) lod.track(g, start.asset_id);
      }));
      for (const l of m.lod_groups[g]) lodRow.append(button(`L${l}`, () => lod && lod.swap(g, l, 'manual')));
      lodRow.append(button('고해상도 고정', () => lod && lod.pin(g, 'manual')), button('고정 해제', () => lod && lod.unpin(g, 'manual')));
    }
    container.append(el('h3', '', 'LOD (실제로 있는 수준만)'), lodRow);
    const misc = el('div', 'row');
    misc.append(
      button('심혈관 미리 불러오기(장면에 넣지 않음)', async () => { const r = await streaming.preload(streaming.query.bySystem('cardiovascular').map((a) => a.asset_id)); log(`미리 불러오기 ${r.filter(Boolean).length}개`); }),
      button('모두 내리기', () => { streaming.unloadAll(); if (lod) lod.clear(); }),
      button('캐시 비우기(사용 안 하는 것)', () => log(`캐시에서 내보냄: ${cache.clearUnused()}개`)),
    );
    container.append(misc);
    const pre = el('pre', 'perf-pre');
    container.append(pre);
    const t = setInterval(() => {
      if (!container.isConnected) { clearInterval(t); return; }
      const c = cache.stats();
      const lines = [`장면에 놓인 자산 ${streaming.placedIds().length} · 대기 ${streaming.pending} · 세션 ${streaming.session}`,
        `캐시 ${c.entries}개(준비 ${c.ready}, 로딩 ${c.loading}) · 참조 ${c.refs} · ${kb(c.bytes)} / 예산 ${kb(c.budget)} · hit ${c.hits} miss ${c.misses} 공유 ${c.shared} 내보냄 ${c.evictions} 무시 ${c.stale}`];
      if (lod) for (const g of lod.groupIds()) { const s = lod.current(g); lines.push(`LOD ${g}: L${s.level} (${s.asset_id})${s.pinned ? ' 고정' : ''}${s.busy ? ' 바꾸는 중' : ''}`); }
      const tm = streaming.timings().slice(-4).map((x) => `${x.asset_id} ${x.ms}ms${x.fromCache ? '(캐시)' : ''}`);
      if (tm.length) lines.push(`최근: ${tm.join(' · ')}`);
      pre.textContent = lines.join('\n');
    }, 500);
  }

  return { render };
}
