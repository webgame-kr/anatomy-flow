// Anatomy Labels: 3D 좌표에 연결된 HTML 라벨 (CSS2DRenderer 대신 같은 원리의 가벼운 오버레이)
// - 기준점: 구조의 보이는 Mesh 경계 상자 중심(월드 좌표). 카메라가 움직이면 매 프레임 다시 투영한다.
// - 카메라 뒤(투영 z > 1), 화면 밖, 숨겨진 구조의 라벨은 숨긴다.
// - 겹침: 우선순위(선택 > hover > 가까운 것) 순으로 놓고, 이미 놓인 라벨과 겹치면 건너뛴다.

import * as THREE from 'three';

export function createAnatomyLabels({ container, camera, anatomy }) {
  const layer = document.createElement('div');
  layer.className = 'label-layer';
  container.appendChild(layer);
  const els = new Map();        // anatomical_id → { el, w, h }
  let mode = 'both';            // ko | en | both
  let scope = 'major';          // all | major | selected | off | system(현재 계통 주요 구조) | custom(사용자 지정)
  let major = new Set();
  // STEP 05-E 학습자 라벨: 사용자 지정·현재 계통 목록·퀴즈 숨김(정답 라벨)·가림 판정·작은 구조 생략
  let custom = new Set();
  let systemList = () => [];
  let quizHidden = new Set();
  let occlusion = null;          // (id, Vector3 world) → true면 다른 구조 뒤에 가려짐
  const occluded = new Set();
  let occAt = 0;
  let occIx = 0;
  let minPx = 10;
  let selected = null;
  let hover = null;
  // V3 Atlas: 선택 구조는 원(점선 아님)·점·꺾인 지시선 + 이름표(이름 + 영문). setPin(true)일 때만(Play는 쓰지 않음)
  let pinMode = false;
  let pinEl = null;
  const v = new THREE.Vector3();
  const camPos = new THREE.Vector3();
  const sz = new THREE.Vector3();

  function text(s) {
    if (mode === 'en' || s.name_ko === s.name_en) return s.name_en;
    if (mode === 'ko') return s.name_ko + (s.name_pending ? '†' : '');
    return `${s.name_ko}${s.name_pending ? '†' : ''} · ${s.name_en}`;
  }

  function element(id) {
    let item = els.get(id);
    if (!item) {
      const el = document.createElement('div');
      el.className = 'a-label';
      el.dataset.id = id;
      layer.appendChild(el);
      item = { el, w: 0, h: 0, text: '' };
      els.set(id, item);
    }
    const s = anatomy.get(id);
    const t = text(s);
    if (item.text !== t) {
      if (pinMode && t.includes(' · ')) { const [a, ...b] = t.split(' · '); item.el.textContent = ''; const x = document.createElement('b'); x.textContent = a; const y = document.createElement('i'); y.textContent = b.join(' · '); item.el.append(x, y); } else item.el.textContent = t;
      item.text = t;
      item.w = item.el.offsetWidth;
      item.h = item.el.offsetHeight;
    }
    return item;
  }

  function wanted() {
    if (scope === 'off') return [];
    if (scope === 'selected') return [selected, hover].filter(Boolean);
    const base = scope === 'all' ? anatomy.list().map((s) => s.anatomical_id)
      : scope === 'custom' ? [...custom] : scope === 'system' ? systemList() : [...major];
    const set = new Set(base);
    if (selected) set.add(selected);
    if (hover) set.add(hover);
    return [...set];
  }

  // 매 프레임: 투영, 숨김 판정, 겹침 피하기
  function update() {
    const rect = container.getBoundingClientRect();
    const W = rect.width;
    const H = rect.height;
    camera.getWorldPosition(camPos);
    const items = [];
    const now = performance.now();
    // 가림 검사는 광선을 쏘므로 120ms마다 라벨 하나씩만 돌아가며 한다
    const recheck = occlusion && now - occAt > 120;
    let checkId = null;
    if (recheck) { occAt = now; const ids = [...els.keys()].filter((k) => !els.get(k).el.hidden); checkId = ids.length ? ids[occIx++ % ids.length] : null; }
    for (const id of wanted()) {
      if (quizHidden.has(id)) continue;
      if (!anatomy.isVisible(id)) continue;
      const box = anatomy.worldBox(id, true);
      if (box.isEmpty()) continue;
      box.getCenter(v);
      if (id === checkId) { if (occlusion(id, v.clone())) occluded.add(id); else occluded.delete(id); }
      // 화면에서 아주 작게 보이는 구조(먼 거리)는 주요 라벨이어도 생략(선택·hover는 항상)
      if (id !== selected && id !== hover && minPx > 0) {
        const r = box.getSize(sz).length() / 2;
        const px = (r / Math.max(v.distanceTo(camPos), 1e-6)) * (H / 2) / Math.tan((camera.fov * Math.PI) / 360);
        if (px < minPx) continue;
      }
      const dist = v.distanceTo(camPos);
      v.project(camera);
      if (v.z > 1 || v.z < -1) continue;                         // 카메라 뒤 또는 시야 밖(깊이)
      const x = (v.x + 1) / 2 * W;
      const y = (1 - v.y) / 2 * H;
      if (x < 0 || x > W || y < 0 || y > H) continue;           // 화면 밖
      const pri = id === selected ? 0 : (id === hover ? 1 : 2);
      items.push({ id, x, y, dist, pri });
    }
    items.sort((a, b) => a.pri - b.pri || a.dist - b.dist);
    const placed = [];
    const shown = new Set();
    for (const it of items) {
      const item = element(it.id);
      const pin = pinMode && it.id === selected;
      const r = pin ? { x: it.x + 70, y: it.y - 80 - item.h / 2, w: item.w, h: item.h } : { x: it.x - item.w / 2, y: it.y - item.h - 6, w: item.w, h: item.h };
      if (pin && r.x + r.w > W - 2) r.x = it.x - 70 - r.w;
      if (pin && r.y < 2) r.y = 2;
      if (r.x < 2) r.x = 2;
      if (r.x + r.w > W - 2) r.x = W - 2 - r.w;
      const hit = placed.some((p) => r.x < p.x + p.w + 4 && r.x + r.w + 4 > p.x && r.y < p.y + p.h + 2 && r.y + r.h + 2 > p.y);
      if (hit && it.pri === 2) continue;
      placed.push(r);
      shown.add(it.id);
      item.el.style.transform = `translate(${Math.round(r.x)}px, ${Math.round(r.y)}px)`;
      item.el.classList.toggle('sel', it.id === selected);
      item.el.classList.toggle('pinned', pin);
      if (pin) placePin(it.x, it.y, r);
      item.el.classList.toggle('hov', it.id === hover && it.id !== selected);
      item.el.classList.toggle('occ', occluded.has(it.id) && it.id !== selected);
    }
    for (const [id, item] of els) item.el.hidden = !shown.has(id);
    if (pinEl) pinEl.hidden = !(pinMode && selected && shown.has(selected));
    return shown.size;
  }

  function placePin(x, y, r) {
    if (!pinEl) { pinEl = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); pinEl.setAttribute('class', 'a-pin'); pinEl.setAttribute('aria-hidden', 'true'); pinEl.innerHTML = '<circle class="ring" r="13"/><circle class="core" r="4"/><path/>'; layer.prepend(pinEl); }
    const lx = r.x > x ? r.x : r.x + r.w; const ly = r.y + r.h / 2; const kx = r.x > x ? lx - 22 : lx + 22;
    pinEl.style.transform = `translate(${Math.round(x)}px, ${Math.round(y)}px)`;
    const dx = kx - x; const dy = ly - y; const L = Math.hypot(dx, dy) || 1;
    pinEl.querySelector('path').setAttribute('d', `M${(dx / L) * 14} ${(dy / L) * 14} L${dx} ${dy} H${lx - x}`);
  }

  return {
    update,
    setPin(on) { pinMode = !!on; for (const item of els.values()) item.text = ''; },
    setMode(m) { mode = m; },
    setScope(s) { scope = s; },
    setMajor(list) { major = new Set(list || []); },
    setSelected(id) { selected = id; },
    setHover(id) { hover = id; },
    setVisible(on) { layer.hidden = !on; },
    setCustom(list) { custom = new Set(list || []); },
    toggleCustom(id) { if (custom.has(id)) custom.delete(id); else custom.add(id); return custom.has(id); },
    get custom() { return [...custom]; },
    setSystemList(fn) { systemList = fn; },
    setQuizHidden(list) { quizHidden = new Set(list || []); },
    setOcclusion(fn) { occlusion = fn; occluded.clear(); },
    setMinPixels(px) { minPx = px; },
    clear() { for (const item of els.values()) item.el.remove(); els.clear(); },
    get count() { return [...els.values()].filter((i) => !i.el.hidden).length; },
    get mode() { return mode; },
    get scope() { return scope; },
  };
}
