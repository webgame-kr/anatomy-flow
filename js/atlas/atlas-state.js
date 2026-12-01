// STEP 05-E Atlas 상태 관리
// - 관찰(시각) 상태와 학습 기록을 한곳에서 다룬다. 생리 상태(Python Biological State)와 섞지 않는다:
//   가상 해부로 숨긴 장기는 화면에서만 숨긴 것이며 생리 계산에서 빠진 것이 아니다.
// - 저장: LocalStorage 'nurseflow.atlas.v1' (즐겨찾기·최근 구조·최근 검색·사용자 Preset·퀴즈 기록·설정).
//   기존 학습 기록 키(nurseflow.records.v2, flowengine.records.v1)는 읽기만 하고 바꾸지 않는다.
// - 저장소가 막힌 환경(사생활 보호 모드 등)에서는 메모리에만 두고 화면은 그대로 동작한다.

export const STORE_KEY = 'nurseflow.atlas.v1';
const VERSION = 1;
const LIMITS = { recent: 30, searches: 20, quiz: 200, presets: 20, viewed: 3000 };

export function emptyStore() {
  return {
    version: VERSION, favorites: [], recent: [], searches: [], presets: [], viewed: {},
    quiz: [], wrong: {}, mechanisms: {}, settings: { labelScope: 'major', labelMode: 'both', reducedMotion: null, autoRotate: false, quality: 'auto' },
  };
}

// 이전 형식이나 깨진 값을 받아도 기본값으로 맞춘다(명시적 Migration)
export function migrate(raw) {
  const base = emptyStore();
  if (!raw || typeof raw !== 'object') return base;
  const out = { ...base, ...raw, settings: { ...base.settings, ...(raw.settings || {}) } };
  for (const k of ['favorites', 'recent', 'searches', 'presets', 'quiz']) if (!Array.isArray(out[k])) out[k] = [];
  for (const k of ['viewed', 'wrong', 'mechanisms']) if (!out[k] || typeof out[k] !== 'object' || Array.isArray(out[k])) out[k] = {};
  out.version = VERSION;
  return out;
}

export function createAtlasState({ storage = safeStorage() } = {}) {
  let data = load();
  const listeners = new Set();
  // 관찰 상태(저장하지 않는 현재 화면 상태)
  const view = {
    scene: null, level: 'BODY', selected: null, multi: new Set(), mode: 'explore', // explore | dissect | quiz | route | compare
    section: null, exploded: 0, pathology: null, network: null, mechanism: null,
  };
  // 가상 해부 Undo·Redo (매니저 스냅샷을 쌓는다)
  const undo = [];
  const redo = [];
  // 탐색 이력(선택·카메라) — 이전 관찰 위치 복원
  const nav = [];
  const navFns = new Set();

  function load() {
    try {
      const t = storage.getItem(STORE_KEY);
      return migrate(t ? JSON.parse(t) : null);
    } catch (_) { return emptyStore(); }
  }
  function save() {
    try { storage.setItem(STORE_KEY, JSON.stringify(data)); return true; } catch (_) { return false; }
  }
  function emit(kind) { for (const fn of listeners) fn(kind, data); }
  const pushFront = (arr, item, key, max) => { const i = arr.findIndex((x) => x[key] === item[key]); if (i >= 0) arr.splice(i, 1); arr.unshift(item); if (arr.length > max) arr.length = max; };

  return {
    view,
    get data() { return data; },
    onChange(fn) { listeners.add(fn); return () => listeners.delete(fn); },
    reload() { data = load(); emit('reload'); },
    // 즐겨찾기
    isFavorite: (id) => data.favorites.some((f) => f.id === id),
    toggleFavorite(id, name) {
      const i = data.favorites.findIndex((f) => f.id === id);
      if (i >= 0) data.favorites.splice(i, 1); else data.favorites.unshift({ id, name, at: Date.now() });
      save(); emit('favorites');
      return i < 0;
    },
    // 관찰 기록: 최근 구조·관찰한 구조(계통별 진행률에 씀)
    visit(id, name, system) {
      pushFront(data.recent, { id, name, at: Date.now() }, 'id', LIMITS.recent);
      const v = data.viewed[id] || { n: 0, system: system || null };
      v.n += 1; v.last = Date.now(); if (system) v.system = system;
      data.viewed[id] = v;
      const keys = Object.keys(data.viewed);
      if (keys.length > LIMITS.viewed) delete data.viewed[keys[0]];
      save(); emit('recent');
    },
    addSearch(q) {
      q = String(q || '').trim();
      if (!q) return;
      pushFront(data.searches, { q, at: Date.now() }, 'q', LIMITS.searches);
      save(); emit('searches');
    },
    // 사용자 Preset(레이어·투명도·숨김·카메라)
    savePreset(name, snap, camera) {
      pushFront(data.presets, { name, snap, camera, at: Date.now() }, 'name', LIMITS.presets);
      save(); emit('presets');
    },
    deletePreset(name) { data.presets = data.presets.filter((p) => p.name !== name); save(); emit('presets'); },
    // 퀴즈 기록: 오답 구조는 다시 풀기 범위로 쓴다
    addQuizResult(res) {
      data.quiz.push(res);
      if (data.quiz.length > LIMITS.quiz) data.quiz.splice(0, data.quiz.length - LIMITS.quiz);
      for (const q of res.items || []) {
        if (!q.target) continue;
        const w = data.wrong[q.target] || { wrong: 0, right: 0, name: q.name };
        if (q.correct) w.right += 1; else w.wrong += 1;
        data.wrong[q.target] = w;
      }
      const ok = save();
      emit('quiz');
      return ok;
    },
    wrongIds: () => Object.entries(data.wrong).filter(([, w]) => w.wrong > w.right).map(([id]) => id),
    markMechanism(id, how) { data.mechanisms[id] = { how, at: Date.now() }; save(); emit('mechanisms'); },
    setSetting(k, v) { data.settings[k] = v; save(); emit('settings'); },
    // 가상 해부 Undo·Redo
    pushUndo(snap) { undo.push(snap); if (undo.length > 50) undo.shift(); redo.length = 0; },
    popUndo(current) { if (!undo.length) return null; redo.push(current); return undo.pop(); },
    popRedo(current) { if (!redo.length) return null; undo.push(current); return redo.pop(); },
    get canUndo() { return undo.length > 0; },
    get canRedo() { return redo.length > 0; },
    clearHistory() { undo.length = 0; redo.length = 0; },
    // 탐색 이력
    pushNav(entry) { nav.push(entry); if (nav.length > 30) nav.shift(); for (const f of navFns) f(); },
    popNav() { const n = nav.pop() || null; for (const f of navFns) f(); return n; },
    navCount: () => nav.length,
    onNav(f) { navFns.add(f); },
    get navDepth() { return nav.length; },
    // 계통별 관찰 진행률 — 분모는 "그 계통에서 모델이 있는 구조 수"(호출 쪽이 넘긴다). 모델 확보율과 다르다.
    progress(totalsBySystem) {
      const seen = {};
      for (const v of Object.values(data.viewed)) if (v.system) seen[v.system] = (seen[v.system] || 0) + 1;
      return Object.entries(totalsBySystem).map(([sys, total]) => ({ system: sys, viewed: Math.min(seen[sys] || 0, total), total }));
    },
    save,
  };
}

function safeStorage() {
  try {
    const k = '__nf_probe';
    window.localStorage.setItem(k, '1');
    window.localStorage.removeItem(k);
    return window.localStorage;
  } catch (_) {
    const mem = new Map();
    return { getItem: (k) => (mem.has(k) ? mem.get(k) : null), setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) };
  }
}
