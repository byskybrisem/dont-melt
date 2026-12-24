// Course generation: hand-authored patterns, chosen by a seeded shuffle, each proven passable by the solver below.
import { HALF_W, DOOR, speedAt, iceRadius } from './config.js';
export function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const pan = (x, z, k = 'skillet') => ({ t: 'pan', x, z, r: k === 'fire' ? 0.98 : 0.92, kind: k });
const slide = (z, a, k, ph, c = 0) => ({ t: 'slide', x: c, z, r: 0.9, a, k, ph, kind: 'skillet' });   // x = c + a*sin(ph + k*dz)
const coil = (x, z, r = 1.05) => ({ t: 'coil', x, z, r });
const jet = (side, z, reach) => ({ t: 'jet', side, z, reach, h: 0.5 });                                 // side -1 blows from the left
const vent = (x, z) => ({ t: 'vent', x, z, r: 0.72 });
const wave = (z, gap, w = 2.0, a = 0, k = 0, ph = 0) => ({ t: 'wave', z, gap, w, a, k, ph, h: 0.42 });
const ice = (x, z) => ({ t: 'ice', x, z, r: 0.75 });
// [tier, zones, length, entities]
export const PATTERNS = {
  open:      [1, 'A', 13, [pan(0, 6)]],
  offset:    [1, 'A', 15, [pan(-1.45, 4), pan(1.45, 11), ice(1.5, 4)]],
  coilIntro: [1, 'A', 15, [coil(-1.2, 4), coil(1.2, 11), ice(-1.3, 11)]],
  coilPair:  [2, 'AB', 13, [coil(-1.78, 5, 0.95), coil(1.78, 5, 0.95), ice(0, 9.5)]],
  sideJet:   [2, 'A', 16, [jet(-1, 4.5, 3.1), jet(1, 12, 3.1)]],
  panGate:   [2, 'ABC', 12, [pan(-1.75, 5), pan(1.75, 5), ice(0, 5)]],
  slowSlide: [2, 'AB', 13, [slide(6, 1.45, 0.16, 0)]],
  fireIntro: [2, 'AB', 15, [pan(-0.9, 4, 'fire'), pan(1.3, 11.5, 'fire'), ice(1.6, 4.5)]],
  slalom:    [3, 'BC', 24, [pan(-1.1, 4), pan(1.1, 11), pan(-1.1, 18), ice(1.5, 18)]],
  waveIntro: [3, 'B', 13, [wave(6, -1.0, 2.1)]],
  ventRow:   [3, 'BC', 14, [vent(-1.6, 5), vent(0.1, 5), vent(1.0, 11.5), ice(-1.2, 11)]],
  jetPan:    [3, 'BC', 17, [jet(1, 4.5, 3.0), pan(-1.2, 11.5, 'fire'), ice(1.5, 12.5)]],
  coilSnake: [3, 'BC', 22, [coil(-1.5, 3.5), coil(-0.2, 4.4), coil(1.5, 11), coil(0.2, 11.9), coil(-1.4, 18.5)]],
  waveTwo:   [4, 'BC', 20, [wave(5, 1.1, 1.95), wave(13.5, -1.0, 1.95), ice(-1.0, 16.5)]],
  slideTwo:  [4, 'BC', 20, [slide(5, 1.4, 0.18, 0.4), slide(13.5, 1.4, -0.18, 2.4)]],
  jetTrio:   [4, 'BC', 24, [jet(-1, 4, 3.0), jet(1, 11, 3.0), jet(-1, 18, 3.0), ice(1.7, 11 + 7)]],
  waveMove:  [4, 'BC', 14, [wave(7, 0, 2.0, 1.1, 0.13, 0.6)]],
  furnace:   [4, 'B', 22, [coil(0, 4, 1.15), pan(-1.82, 10.5, 'fire'), pan(1.82, 10.5, 'fire'), ice(0, 10.5), vent(1.7, 17), vent(0.1, 17)]],
  crossfire: [5, 'C', 24, [jet(-1, 4, 3.1), pan(1.2, 10.5), jet(1, 16.5, 3.1), ice(-1.6, 11.5)]],
  slideCoil: [5, 'C', 22, [slide(5, 1.35, 0.2, 1.2), coil(-1.75, 12.5, 0.95), coil(1.75, 12.5, 0.95), slide(18.5, 1.35, -0.18, 0.2)]],
  waveSlide: [5, 'C', 22, [wave(5, 1.0, 1.9, 0.5, 0.12, 0), slide(13.5, 1.35, 0.18, 2.0), ice(0, 18.5)]],
  gauntlet:  [5, 'C', 27, [pan(-1.82, 4, 'fire'), pan(1.82, 4, 'fire'), wave(12, 1.1, 1.9), wave(20, -1.1, 1.9), ice(-1.1, 23)]],
};
const flip = e => { const q = { ...e }; if ('x' in q) q.x = -q.x; if (q.t === 'jet') q.side = -q.side; if (q.t === 'slide') q.a = -q.a; if (q.t === 'wave') { q.gap = -q.gap; q.a = -q.a; } return q; };
// lateral state of an entity when the player is dz before it
export const slideX = (e, dz) => e.x + e.a * Math.sin(e.ph + e.k * dz);
export const waveGap = (e, dz) => e.gap + e.a * Math.sin(e.ph + e.k * dz);
const ORDER = [['open', 1], ['T', 1], ['T', 1], ['T', 2], ['T', 2], ['T', 2], ['T', 2], ['T', 3], ['T', 3], ['T', 3], ['T', 4], ['T', 3], ['T', 4], ['T', 4], ['T', 5], ['T', 4], ['T', 5], ['T', 5], ['T', 5]];
const zoneOf = z => z < 118 ? 'A' : z < 262 ? 'B' : 'C';
export function makeLevel(seed) {
  const R = rng(seed), out = []; let z = 20, i = 0, last = '', id = 0; const used = {};
  while (true) {
    const [n, tier] = ORDER[Math.min(i, ORDER.length - 1)], zone = zoneOf(z);
    let pool = Object.keys(PATTERNS).filter(k => k !== 'open' && PATTERNS[k][1].includes(zone) && k !== last);
    let want = pool.filter(k => PATTERNS[k][0] === tier); if (!want.length) want = pool.filter(k => Math.abs(PATTERNS[k][0] - tier) <= 1); if (!want.length) want = pool;
    const min = Math.min(...want.map(k => used[k] || 0)); want = want.filter(k => (used[k] || 0) === min);
    const key = n === 'open' ? 'open' : want[Math.floor(R() * want.length)], p = PATTERNS[key], m = R() < 0.5;
    if (z + p[2] > DOOR - 9) break;
    for (const e of p[3]) { const q = m ? flip(e) : { ...e }; q.z = e.z + z; q.id = id++; q.pattern = key; out.push(q); }
    z += p[2] + 3.4 + (1 - Math.min(1, i / 8)) * 1.6; last = key; used[key] = (used[key] || 0) + 1; i++;
  }
  return out;
}
// is lateral position x free at forward position d for an ice of radius r?
export function blocked(e, x, d, r) {
  const dz = e.z - d;
  switch (e.t) {
    case 'pan': case 'coil': case 'vent': { const q = e.r + r, dx = x - e.x; return dx * dx + dz * dz < q * q; }
    case 'slide': { const q = e.r + r, dx = x - slideX(e, dz); return dx * dx + dz * dz < q * q; }
    case 'jet': return Math.abs(dz) < e.h + r * 0.8 && (e.side < 0 ? x - r < -HALF_W + e.reach : x + r > HALF_W - e.reach);
    case 'wave': return Math.abs(dz) < e.h + r * 0.6 && Math.abs(x - waveGap(e, dz)) > e.w / 2 - r * 0.85;
  }
  return false;
}
// reachability solver: which lateral cells can still be alive, with a cautious steering speed
export function solve(level, { mass = 1, latSpeed = 4.6, margin = 0.07, from = 0, to = DOOR, step = 0.1, cell = 0.05 } = {}) {
  const r = iceRadius(mass) + margin, lim = HALF_W - iceRadius(mass), n = Math.floor(2 * lim / cell) + 1; let ok = new Uint8Array(n).fill(1), min = n, minAt = 0;
  const hz = level.filter(e => e.t !== 'ice').sort((a, b) => a.z - b.z); let lo = 0; const path = [];
  for (let d = from; d < to; d += step) {
    const reach = Math.floor(latSpeed / speedAt(d) * step / cell + (((d / step) | 0) % 2 ? 0.5 : 0)), nx = new Uint8Array(n);
    let c = 0; while (lo < hz.length && hz[lo].z < d - 3) lo++;
    const near = []; for (let i = lo; i < hz.length && hz[i].z < d + 3; i++) near.push(hz[i]);
    for (let i = 0; i < n; i++) {
      let a = 0; for (let j = Math.max(0, i - reach); j <= Math.min(n - 1, i + reach); j++) if (ok[j]) { a = 1; break; }
      if (a) { const x = -lim + i * cell; for (const e of near) if (blocked(e, x, d, r)) { a = 0; break; } }
      nx[i] = a; c += a;
    }
    if (!c) return { ok: false, at: d, near: near.map(e => e.pattern) };
    if (c < min) { min = c; minAt = d; } ok = nx; path.push(ok);
  }
  return { ok: true, tightest: min * cell, at: minAt, path, cell, lim, step, from };
}
// one safe line through the course (used by the test bot and the attract mode)
export function safeLine(level, opt = {}) {
  const s = solve(level, opt); if (!s.ok) return null; const { path, cell, lim } = s, N = path.length, n = path[0].length; const xs = new Float32Array(N);
  // clearance-aware backward walk
  let i = (n - 1) >> 1, best = -1; for (let j = 0; j < n; j++) if (path[N - 1][j] && (best < 0 || Math.abs(j - i) < Math.abs(best - i))) best = j; i = best;
  for (let k = N - 1; k >= 0; k--) {
    const d = s.from + k * s.step, reach = Math.floor((opt.latSpeed || 4.6) / speedAt(d) * s.step / cell + (((d / s.step) | 0) % 2 ? 0.5 : 0)), g = path[k]; let b = -1, bs = -1e9;
    for (let j = Math.max(0, i - reach); j <= Math.min(n - 1, i + reach); j++) if (g[j]) { let l = 0, q = 0; while (l < 14 && g[j - l]) l++; while (q < 14 && g[j + q]) q++; const sc = Math.min(l, q) - Math.abs(j - i) * 0.2 - Math.abs(j - (n >> 1)) * 0.02; if (sc > bs) { bs = sc; b = j; } }
    if (b < 0) b = i; i = b; xs[k] = -lim + i * cell;
  }
  return d => xs[Math.max(0, Math.min(N - 1, Math.round((d - s.from) / s.step)))];
}
