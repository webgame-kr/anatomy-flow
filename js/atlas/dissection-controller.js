// STEP 05-E Virtual Dissection — 원본 모델을 지우지 않고 "보이기 상태"만 바꾼다.
// - 클릭해서 벗기기(구조 숨김), 레이어 벗기기, 영역 해부(선택 영역 안의 지정 레이어만 숨김), 선택 구조만 남기기.
// - 모든 동작 전에 매니저 스냅샷을 Undo 스택에 쌓는다 → Undo·Redo·처음 상태 복원.
// - 자동 해부 순서는 만들지 않는다: 구조별 실제 층 관계(근막·지방 등)를 확인하지 못했다. 레이어 단위 순서는 사용자가 고른다.
// - 수술 절차·수술 훈련이 아니다(화면에 표시).
import * as THREE from 'three';

export function createDissection({ manager, anatomy, state }) {
  let base = null;           // 해부를 시작할 때의 스냅샷(전체 초기화용)
  const listeners = new Set();
  const emit = () => { for (const fn of listeners) fn(); };

  function begin() { if (!base) base = manager.snapshot(); }
  function record() { begin(); state.pushUndo(manager.snapshot()); }

  function removeStructure(id) {
    if (!id || !anatomy.has(id)) return false;
    record();
    manager.setStructureVisible(id, false);
    emit();
    return true;
  }

  async function peelLayer(layerId) {
    record();
    await manager.setLayerVisible(layerId, false);
    emit();
  }

  // 영역 해부: box(Box3, 장면 좌표) 안에 중심이 있는 구조 중 layerIds에 속한 것만 숨긴다
  function dissectRegion(box, layerIds) {
    const want = new Set(layerIds);
    const ids = [];
    const c = new THREE.Vector3();
    for (const s of anatomy.list()) {
      if (s.kind === 'group' || !s.box) continue;
      if (!manager.layersOf(s.anatomical_id).some((l) => want.has(l))) continue;
      c.set((s.box[0][0] + s.box[1][0]) / 2, (s.box[0][1] + s.box[1][1]) / 2, (s.box[0][2] + s.box[1][2]) / 2);
      if (box.containsPoint(c)) ids.push(s.anatomical_id);
    }
    if (!ids.length) return 0;
    record();
    manager.setStructuresVisible(ids, false);
    emit();
    return ids.length;
  }

  // 선택 구조(와 하위 구조)만 남기기 — 켜진 레이어의 나머지 구조를 숨긴다
  function keepOnly(id) {
    const keep = new Set([id]);
    const stack = [id];
    while (stack.length) {
      const s = anatomy.get(stack.pop());
      for (const k of (s && s.children) || []) if (!keep.has(k)) { keep.add(k); stack.push(k); }
    }
    let cur = anatomy.get(id);
    while (cur && cur.parent_id) { keep.add(cur.parent_id); cur = anatomy.get(cur.parent_id); }
    const hide = anatomy.list().filter((s) => s.kind !== 'group' && !keep.has(s.anatomical_id)).map((s) => s.anatomical_id);
    record();
    manager.setStructuresVisible(hide, false);
    emit();
    return hide.length;
  }

  async function undo() {
    const prev = state.popUndo(manager.snapshot());
    if (!prev) return false;
    await manager.restoreSnapshot(prev);
    emit();
    return true;
  }
  async function redo() {
    const next = state.popRedo(manager.snapshot());
    if (!next) return false;
    await manager.restoreSnapshot(next);
    emit();
    return true;
  }
  async function resetAll() {
    if (base) await manager.restoreSnapshot(base);
    base = null;
    state.clearHistory();
    emit();
  }

  return {
    removeStructure, peelLayer, dissectRegion, keepOnly, undo, redo, resetAll,
    onChange(fn) { listeners.add(fn); },
    get canUndo() { return state.canUndo; },
    get canRedo() { return state.canRedo; },
    get started() { return !!base; },
  };
}
