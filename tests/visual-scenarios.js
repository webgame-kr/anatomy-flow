// STEP 05-F 시각 시스템 시험. explorer.html 안에서: (await import('/tests/visual-scenarios.js')).run('V1')
const $ = (id) => document.getElementById(id);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 20000) => { const t = performance.now(); while (performance.now() - t < ms) { if (fn()) return true; await sleep(60); } return false; };
const E = () => window.__nfx;
const frames = (n = 3) => new Promise((r) => { const f = () => (n-- > 0 ? requestAnimationFrame(f) : r()); f(); });
const mem = () => { const i = E().viewport.renderer.info.memory; return [i.geometries, i.textures]; };

export async function run(which) {
  let passed = 0; let total = 0; const fails = []; const notes = [];
  const check = (n, ok, d = '') => { total += 1; if (ok) passed += 1; else fails.push(`${n}${d !== '' ? ` — ${d}` : ''}`); };
  const e = E();
  const T = {
    async V1() {   // 재질·Preset·품질·선택·고스트·단면 복구
      const use = e.visual.materialsInUse();
      check('전신 재질이 모두 조직 재질', use.length > 20 && e.registry.allMeshes().filter((m) => m.name && !(Array.isArray(m.material) ? m.material[0] : m.material).isMedicalMaterial).length === 0, e.registry.allMeshes().filter((m) => !(Array.isArray(m.material) ? m.material[0] : m.material).isMedicalMaterial).length);
      check('금속성 재질 없음', e.registry.allMeshes().every((m) => [].concat(m.material).every((k) => k.metalness === 0)));
      check('심방·심실 내강은 근육이 아닌 빈 공간으로 칠함', ['cv.left_ventricle.cavity', 'cv.right_ventricle.cavity', 'cv.left_atrium.cavity', 'cv.right_atrium.cavity'].every((id) => e.anatomy.meshesOf(id).length && e.anatomy.meshesOf(id).every((m) => m.material.med.tissue === 'heart_cavity' && m.material.medU.uCapMode.value === 2)) && e.anatomy.meshesOf('ana.heart_ventricle_wall').every((m) => m.material.med.tissue === 'cardiac_muscle'));
      notes.push(`조직 종류 ${new Set(use.map((u) => u.tissue)).size} · 재질 ${use.length}`);
      const liver = e.anatomy.meshesOf('ana.liver')[0];
      const orig = liver.material;
      const c0 = orig.color.getHexString();
      e.manager.select('ana.liver'); await frames();
      check('선택: 복제본 사용(원본 그대로)', liver.material !== orig && orig.color.getHexString() === c0 && orig.medU.uRim.value === 0 && liver.material.medU.uRim.value > 0);
      check('선택 외곽선', e.visual.post.state.outline === true);
      e.manager.select(null); await frames();
      check('해제하면 원본 재질 객체로 복구', liver.material === orig);
      e.manager.ghostOthers('cv.heart'); await frames();
      check('고스트: 원본은 그대로, 복제본만', liver.material.medU.uGhost.value === 1 && orig.medU.uGhost.value === 0 && liver.material.depthWrite === false);
      check('고스트: 남긴 구조는 불투명', e.anatomy.meshesOf('cv.heart').every((m) => m.material.opacity === 1));
      e.manager.restoreAll(); await frames();
      check('고스트 해제 복구', liver.material === orig);
      e.manager.select('ana.liver'); e.manager.ghostOthers('cv.heart'); e.clipping.set({ enabled: true, scope: 'all', multi: [{ axis: 'z', t: 0.5, flip: false }], showHelper: false });
      await frames();
      check('선택+고스트+단면 동시 적용', liver.material.clippingPlanes.length === 1 && liver.material.medU.uGhost.value === 1);
      e.clipping.reset(); e.manager.restoreAll(); e.manager.select(null); await frames();
      check('모두 해제 뒤 원본', liver.material === orig && !liver.material.clippingPlanes?.length);
      const ids = e.anatomy.list().length; const snap = JSON.stringify(e.manager.snapshot());
      const before = orig.color.getHexString();
      for (const p of e.visual.presets) { check(`Preset ${p.id}`, e.visual.setPreset(p.id) && e.visual.lighting === p.lighting); await frames(); }
      check('Preset이 구조·레이어 상태를 바꾸지 않음', e.anatomy.list().length === ids && JSON.stringify(e.manager.snapshot()) === snap);
      e.visual.setPreset('educational'); await frames();
      check('교육용 색으로 바뀜', orig.color.getHexString() !== before);
      e.manager.select('ana.liver'); await frames(); e.visual.setPreset('realistic'); await frames();
      check('선택 중 Preset 전환도 색 반영', liver.material.color.getHexString() === before, liver.material.color.getHexString());
      e.manager.select(null); e.visual.setPreset('없는것');
      check('없는 Preset은 무시', e.visual.preset === 'realistic');
      for (const q of ['low', 'medium', 'high', 'ultra', 'high']) { e.quality.setMode(q); await sleep(300); await frames(); check(`품질 ${q}`, e.visual.quality.post === (q === 'high' || q === 'ultra') && e.viewport.renderer.shadowMap.enabled === (q === 'ultra')); }
      const pick = (() => { const c = e.viewport.renderer.domElement.getBoundingClientRect(); return e.selection.pick(c.left + c.width / 2, c.top + c.height / 2); })();
      check('재질 변경 뒤 3D 선택 동작', !!pick);
      await e.manager.focus('cv.heart'); await sleep(900);
      e.manager.select('ana.liver'); await frames(4); e.manager.select(null); await frames(2);      // 외곽선 마스크는 처음 쓸 때 GPU에 올라간다
      const m0 = mem();
      for (let i = 0; i < 12; i += 1) { e.manager.select('ana.liver'); e.manager.ghostOthers('cv.heart'); await frames(2); e.manager.restoreAll(); e.manager.select(null); e.visual.setPreset(i % 2 ? 'realistic' : 'section'); await frames(2); }
      check('반복 뒤 GPU 자원 증가 없음', mem()[0] <= m0[0] && mem()[1] <= m0[1], `${m0} → ${mem()}`);
      for (let i = 0; i < 4; i += 1) { e.quality.setMode('low'); await frames(3); e.quality.setMode('high'); await frames(3); }
      check('품질 반복 전환 뒤 자원 증가 없음', mem()[0] <= m0[0] + 1 && mem()[1] <= m0[1], `${m0} → ${mem()}`);
      // Auto 품질
      e.quality.setMode('auto'); check('Auto는 Ultra로 시작하지 않음', e.quality.level !== 'ultra');
      e.quality.setMode('high');
    },
    async V2() {   // 움직임 시연(전신)
      await e.demos.load();
      const list = e.demos.available();
      check('전신 시연 3개', list.length === 3, list.map((d) => d.id).join());
      for (const d of list) {
        const r = await e.demos.start(d.id);
        check(`${d.id} 시작`, r.ok, r.message || r.effects);
        notes.push(`${d.id}: 효과 ${r.effects}/${d.effects.length}`);
        await sleep(1200);
        e.demos.stop(); await frames();
        check(`${d.id} 멈추면 원본 재질`, e.registry.allMeshes().every((m) => !([].concat(m.material)[0].medMotion)));
      }
      const pos = e.anatomy.meshesOf('cv.heart').map((m) => m.position.toArray().join() + m.scale.toArray().join()).join();
      await e.demos.start('heart_beat'); await sleep(500);
      check('장기 전체 크기·위치를 바꾸지 않음(부위별 변형)', e.anatomy.meshesOf('cv.heart').map((m) => m.position.toArray().join() + m.scale.toArray().join()).join() === pos);
      e.manager.select('cv.heart'); await frames(4);
      check('움직이는 중 선택해도 함께 움직임', e.anatomy.meshesOf('ana.heart_ventricle_wall').every((m) => m.material.medMotion));
      e.manager.select(null);
      e.demos.stop();
      e.exploded.set('cv.heart', 0.8);
      const r = await e.demos.start('heart_beat');
      check('분해 중에는 시작하지 않음', r.ok === false);
      e.exploded.restore();
      const m0 = mem();
      for (let i = 0; i < 5; i += 1) { await e.demos.start('heart_beat'); await frames(3); e.demos.stop(); await frames(2); }
      check('반복 재생 뒤 자원 증가 없음', mem()[0] <= m0[0] && mem()[1] <= m0[1], `${m0} → ${mem()}`);
      document.querySelector('#toolbar [data-tool="motion"]').click();
      check('움직임 패널', await until(() => document.querySelectorAll('[data-demo]').length === 3, 4000));
      document.querySelector('[data-demo="breathing"]').click();
      check('버튼으로 재생', await until(() => e.demos.active === 'breathing', 15000));
      document.querySelector('#toolbar [data-tool="reset"]').click();
      check('초기화하면 멈춤', await until(() => !e.demos.active, 8000));
    },
    async V3() {   // 미세 장면 시연
      await e.demos.load();
      const list = e.demos.available();
      check('시연 있음', list.length > 0);
      for (const d of list) {
        const r = await e.demos.start(d.id);
        check(`${d.id}: 모든 효과 실행`, r.ok && r.effects === d.effects.length, `${r.effects}/${d.effects.length} ${r.message || ''}`);
        await sleep(1500);
        const n = e.viewport.scene.children.filter((o) => o.name.startsWith('demo:')).length;
        e.demos.stop(); await frames();
        check(`${d.id}: 멈추면 입자·재질 정리`, e.viewport.scene.children.filter((o) => o.name.startsWith('demo:')).length === 0 && e.registry.allMeshes().every((m) => !([].concat(m.material)[0].medMotion)), String(n));
      }
    },
  };
  try { await T[which](); } catch (err) { total += 1; fails.push(`예외: ${err.message} @ ${(err.stack || '').split('\n')[1] || ''}`); }
  return { which, passed, total, fails, notes };
}
