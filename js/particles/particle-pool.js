// Particle Pool (STEP 04-D): 입자 상태를 TypedArray(구조체 배열 대신 속성별 배열)로 미리 할당해 재사용한다.
// - 프레임마다 객체(Vector3·배열)를 만들지 않는다. 활성·비활성은 슬롯 번호로만 바꾼다.
// - 용량은 처음에 정하고, 늘릴 때만(드물게) 새 배열로 복사한다. 숨기기만 하며 메모리가 늘어나지 않는다.
// - 입자 하나 = 슬롯 하나. particle_id는 serial(생성 순번)로 만들며, 이름 붙인 입자만 Map에 넣는다.

export const MODE = {
  path: 1, directional: 2, wander: 3, seek: 4, diffuse: 5, disperse: 6, still: 7,
};
export const MODE_NAMES = Object.fromEntries(Object.entries(MODE).map(([k, v]) => [v, k]));
export const END = { die: 0, stop: 1, loop: 2, branch: 3, bind: 4 };   // 경로 끝·목표 도착 뒤 동작

const FIELDS3 = ['pos', 'vel', 'off', 'target', 'color', 'bmin', 'bmax'];
const FIELDS1F = ['age', 'life', 'speed', 'dist', 'scale', 'jitter', 'fade'];
const FIELDS1I = ['serial', 'emitter', 'path'];
const FIELDS1U = ['active', 'type', 'mode', 'end', 'state', 'dir', 'bound'];

export function createParticlePool(capacity = 1024) {
  const p = { capacity: 0, activeCount: 0, serialNext: 1 };
  let free = null;      // 빈 슬롯 스택
  let freeTop = 0;
  let activeList = null;   // 활성 슬롯 목록 (빠른 순회용, 순서는 바뀔 수 있음)
  let where = null;        // 슬롯 → activeList 위치
  const named = new Map(); // particle_id → slot (이름 붙인 입자만)
  const nameOf = new Map();

  function alloc(n) {
    const old = p.capacity ? { ...p } : null;
    for (const f of FIELDS3) p[f] = new Float32Array(n * 3);
    p.quat = new Float32Array(n * 4);
    for (const f of FIELDS1F) p[f] = new Float32Array(n);
    for (const f of FIELDS1I) p[f] = new Int32Array(n);
    for (const f of FIELDS1U) p[f] = new Uint8Array(n);
    if (old) {
      for (const f of [...FIELDS3, 'quat', ...FIELDS1F, ...FIELDS1I, ...FIELDS1U]) p[f].set(old[f]);
    }
    const nextFree = new Int32Array(n);
    let top = 0;
    // 기존 빈 슬롯 + 새 슬롯 (낮은 번호부터 쓰도록 거꾸로 넣는다)
    for (let i = n - 1; i >= p.capacity; i -= 1) nextFree[top++] = i;
    if (free) { for (let k = freeTop - 1; k >= 0; k -= 1) nextFree[top++] = free[k]; }
    // 위 순서로는 기존 빈 슬롯이 먼저 나온다(재사용 우선)
    free = nextFree;
    freeTop = top;
    const nextActive = new Int32Array(n);
    const nextWhere = new Int32Array(n).fill(-1);
    if (activeList) { nextActive.set(activeList.subarray(0, p.activeCount)); nextWhere.set(where); }
    activeList = nextActive;
    where = nextWhere;
    p.capacity = n;
  }
  alloc(Math.max(16, capacity | 0));

  // 슬롯 하나 꺼내기. 꽉 차면 -1 (호출한 쪽이 생성을 건너뛴다)
  function acquire() {
    if (freeTop === 0) return -1;
    const s = free[--freeTop];
    p.active[s] = 1;
    p.serial[s] = p.serialNext++;
    p.age[s] = 0;
    p.bound[s] = 0;
    p.fade[s] = 1;
    where[s] = p.activeCount;
    activeList[p.activeCount++] = s;
    return s;
  }

  function release(s) {
    if (s < 0 || s >= p.capacity || !p.active[s]) return false;
    p.active[s] = 0;
    // activeList에서 마지막 항목과 바꿔 지운다 (O(1))
    const i = where[s];
    const lastSlot = activeList[--p.activeCount];
    activeList[i] = lastSlot;
    where[lastSlot] = i;
    where[s] = -1;
    free[freeTop++] = s;
    if (nameOf.has(s)) { named.delete(nameOf.get(s)); nameOf.delete(s); }
    return true;
  }

  function clear() {
    while (p.activeCount > 0) release(activeList[p.activeCount - 1]);
    named.clear();
    nameOf.clear();
  }

  // 용량 늘리기 (줄이지는 않는다: 줄이면 활성 입자를 먼저 정리해야 한다)
  function grow(n) {
    if (n > p.capacity) alloc(n);
    return p.capacity;
  }

  function setName(s, id) { named.set(id, s); nameOf.set(s, id); }

  return {
    data: p,
    acquire,
    release,
    clear,
    grow,
    setName,
    slotOf: (id) => (named.has(id) ? named.get(id) : -1),
    nameOf: (s) => nameOf.get(s) || null,
    get active() { return activeList; },
    get count() { return p.activeCount; },
    get capacity() { return p.capacity; },
    get freeCount() { return freeTop; },
  };
}

// 재현 가능한 난수 (mulberry32). seed가 같으면 같은 순서를 낸다
export function createRng(seed = 1) {
  let a = seed >>> 0;
  function next() {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  return {
    next,
    range: (lo, hi) => lo + (hi - lo) * next(),
    reseed(s) { a = s >>> 0; },
  };
}
