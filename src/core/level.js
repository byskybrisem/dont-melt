// Course generation: hand-authored patterns, chosen by a seeded shuffle, each course proven passable by the solver below.
import { HALF_W, MODULE_LEN, KITCHENS, CLASSIC, doorAt, REST, speedAt, iceRadius } from './config.js';
export function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const pan = (x, z, k = 'skillet') => ({ t: 'pan', x, z, r: k === 'fire' ? 0.98 : 0.92, kind: k });
const fire = (x, z) => pan(x, z, 'fire');
const slide = (z, a, k, ph, c = 0) => ({ t: 'slide', x: c, z, r: 0.9, a, k, ph, kind: 'skillet' });    // x = c + a*sin(ph + k*dz)
const coil = (x, z, r = 1.05) => ({ t: 'coil', x, z, r });
const jet = (side, z, reach) => ({ t: 'jet', side, z, reach, h: 0.5 });                                  // side -1 blows from the left
const vent = (x, z) => ({ t: 'vent', x, z, r: 0.72 });
const wave = (z, gap, w = 2.0, a = 0, k = 0, ph = 0) => ({ t: 'wave', z, gap, w, a, k, ph, h: 0.42 });
const knife = (x, z) => ({ t: 'knife', x, z, hw: .85, h: .2, side: x < 0 ? -1 : 1 });                    // a cleaver chopping across part of the lane
const pour = (z, a, k, ph, c = 0) => ({ t: 'pour', x: c, z, r: 0.5, a, k, ph });                         // boiling water from a swinging kettle
const ice = (x, z) => ({ t: 'ice', x, z, r: 0.75 });
const butter = (x, z) => ({ t: 'butter', x, z, r: 0.72 });
const shield = (x, z) => ({ t: 'shield', x, z, r: 0.7 });
const gem = (x, z) => ({ t: 'gem', x, z, r: 0.5 });
const gems = (x0, z0, x1, z1, n) => Array.from({ length: n }, (_, i) => gem(x0 + (x1 - x0) * i / (n - 1), z0 + (z1 - z0) * i / (n - 1)));
// name: [tier, length, entities]
export const PATTERNS = {
  open:      [1, 13, [pan(0, 6)]],
  offset:    [1, 15, [pan(-1.45, 4), pan(1.45, 11), ice(1.5, 4)]],
  coilIntro: [1, 15, [coil(-1.2, 4), coil(1.2, 11), ice(-1.3, 11)]],
  single:    [1, 11, [pan(-1.1, 5), ice(1.2, 6)]],
  coilPair:  [2, 13, [coil(-1.78, 5, 0.95), coil(1.78, 5, 0.95), ice(0, 9.5)]],
  sideJet:   [2, 16, [jet(-1, 4.5, 3.1), jet(1, 12, 3.1)]],
  panGate:   [2, 12, [pan(-1.75, 5), pan(1.75, 5), ice(0, 5)]],
  slowSlide: [2, 13, [slide(6, 1.45, 0.16, 0)]],
  fireIntro: [2, 15, [fire(-0.9, 4), fire(1.3, 11.5), ice(1.6, 4.5)]],
  ventIntro: [2, 13, [vent(-1.1, 5), vent(1.2, 10.5), ice(1.2, 5)]],
  knifeOne:  [2, 12, [knife(-1.25, 5.5), ice(1.4, 6)]],
  pourOne:   [2, 13, [pour(6, 1.35, 0.15, 0.3)]],
  butterRun: [2, 21, [butter(0, 2.5), ...gems(0, 5, 0, 12.5, 6), pan(-1.5, 17.5), ice(1.4, 17.5)]],
  slalom:    [3, 24, [pan(-1.1, 4), pan(1.1, 11), pan(-1.1, 18), ice(1.5, 18)]],
  waveIntro: [2, 13, [wave(6, -1.0, 2.1)]],
  ventRow:   [3, 14, [vent(-1.6, 5), vent(0.1, 5), vent(1.0, 11.5), ice(-1.2, 11)]],
  jetPan:    [3, 17, [jet(1, 4.5, 3.0), fire(-1.2, 11.5), ice(1.5, 12.5)]],
  jetCoil:   [3, 17, [jet(-1, 4.5, 3.0), coil(1.2, 11.5), ice(-1.4, 12)]],
  coilSnake: [3, 22, [coil(-1.5, 3.5), coil(-0.2, 4.4), coil(1.5, 11), coil(0.2, 11.9), coil(-1.4, 18.5)]],
  knifeWalk: [3, 23, [knife(-1.4, 4.5), knife(1.4, 11.5), knife(-1.4, 18.5), ice(1.5, 18.5)]],
  shieldDash:[3, 22, [shield(0, 2.5), coil(-0.7, 9.5, 1.15), coil(-0.7, 13, 1.15), ...gems(-0.7, 8, -0.7, 14.5, 6), ice(-0.7, 17.5)]],
  pourPan:   [3, 20, [pour(5, 1.3, 0.14, 1.1), pan(-1.7, 14), pan(1.7, 14), ice(0, 14)]],
  waveTwo:   [4, 20, [wave(5, 1.1, 1.95), wave(13.5, -1.0, 1.95), ice(-1.0, 16.5)]],
  slideTwo:  [4, 20, [slide(5, 1.4, 0.18, 0.4), slide(13.5, 1.4, -0.18, 2.4)]],
  jetTrio:   [4, 24, [jet(-1, 4, 3.0), jet(1, 11, 3.0), jet(-1, 18, 3.0), ice(1.7, 18)]],
  waveMove:  [4, 14, [wave(7, 0, 2.0, 1.1, 0.13, 0.6)]],
  furnace:   [4, 22, [coil(0, 4, 1.15), fire(-1.82, 10.5), fire(1.82, 10.5), ice(0, 10.5), vent(1.7, 17), vent(0.1, 17)]],
  knifeGate: [4, 20, [knife(-1.72, 5), knife(1.72, 5), knife(0, 13.5), ice(1.75, 14)]],
  pourTwo:   [4, 20, [pour(5, 1.35, 0.17, 0.2), pour(13, 1.35, -0.17, 1.9), ice(0, 17)]],
  butterGate:[4, 24, [butter(0, 2.5), ...gems(0, 5, 0, 10.5, 5), pan(-1.78, 14.5), pan(1.78, 14.5), ice(0, 18.5)]],
  crossfire: [5, 24, [jet(-1, 4, 3.1), pan(1.2, 10.5), jet(1, 16.5, 3.1), ice(-1.6, 11.5)]],
  slideCoil: [5, 22, [slide(5, 1.35, 0.2, 1.2), coil(-1.75, 12.5, 0.95), coil(1.75, 12.5, 0.95), slide(18.5, 1.35, -0.18, 0.2)]],
  waveSlide: [5, 22, [wave(5, 1.0, 1.9, 0.5, 0.12, 0), slide(13.5, 1.35, 0.18, 2.0), ice(0, 18.5)]],
  gauntlet:  [5, 27, [fire(-1.82, 4), fire(1.82, 4), wave(12, 1.1, 1.9), wave(20, -1.1, 1.9), ice(-1.1, 23)]],
  chopLine:  [5, 27, [knife(-1.3, 4), pour(11, 1.3, 0.17, 2.2), knife(1.3, 18.5), ice(-1.4, 19)]],
  hellGate:  [5, 25, [pour(4.5, 1.3, 0.18, 0), fire(-1.8, 12), fire(1.8, 12), knife(-1.1, 19.5), ice(0, 12)]],
};
const KIND = e => e.t === 'pan' && e.kind === 'fire' ? 'fire' : e.t;
const NEEDS = Object.fromEntries(Object.entries(PATTERNS).map(([k, p]) => [k, [...new Set(p[2].map(KIND))].filter(t => t !== 'ice' && t !== 'gem')]));
export const kindsOf = key => NEEDS[key];
const flip = e => { const q = { ...e }; if ('x' in q) q.x = -q.x; if (q.side) q.side = -q.side; if (q.t === 'slide' || q.t === 'pour') q.a = -q.a; if (q.t === 'wave') { q.gap = -q.gap; q.a = -q.a; } return q; };
// lateral state of an entity when the player is dz before it
export const slideX = (e, dz) => e.x + e.a * Math.sin(e.ph + e.k * dz);
export const waveGap = (e, dz) => e.gap + e.a * Math.sin(e.ph + e.k * dz);

// ---- one pattern after another, so that finite and endless courses share the same rules
class Builder {
  constructor(course) { this.c = course; this.R = rng(course.seed); this.out = []; this.z = course.lead ?? 20; this.i = 0; this.last = ''; this.id = 0; this.used = {}; }
  pick() {
    const { c, R } = this, tier = c.tier(this.i, this.z), ok = Object.keys(PATTERNS).filter(k => k !== 'open' && k !== this.last && NEEDS[k].every(t => c.kinds.includes(t)));
    if (this.i === 0 && c.first) return c.first;
    if (c.star && this.i % 3 === 1) { const s = ok.filter(k => NEEDS[k].includes(c.star) && PATTERNS[k][0] <= tier + 1); if (s.length) return s[Math.floor(R() * s.length)]; }
    let want = []; for (let g = 0; g < 5 && !want.length; g++) want = ok.filter(k => Math.abs(PATTERNS[k][0] - tier) <= g); if (!want.length) want = ['single'];
    const min = Math.min(...want.map(k => this.used[k] || 0)); want = want.filter(k => (this.used[k] || 0) === min); return want[Math.floor(R() * want.length)];
  }
  next(limit = Infinity) {
    const key = this.pick(), p = PATTERNS[key], m = this.R() < .5; if (this.z + p[1] > limit) return false;
    for (const e of p[2]) { const q = m ? flip(e) : { ...e }; q.z = e.z + this.z; q.id = this.id++; q.pattern = key; this.out.push(q); }
    if (this.c.localGems && !p[2].some(e => e.t === 'gem') && this.R() < .72) for (const g of patternGems(key)) { const q = m ? flip(g) : { ...g }; q.z = g.z + this.z; q.id = this.id++; q.pattern = key; this.out.push(q); }
    this.z += p[1] + (this.c.rest ?? 3.4) + (1 - Math.min(1, this.i / 8)) * 1.6; this.last = key; this.used[key] = (this.used[key] || 0) + 1; this.i++; return true;
  }
}
// crystals of an endless pattern lie on the safe line of that pattern alone
const GEMS = {}; function patternGems(key) {
  if (GEMS[key]) return GEMS[key]; const p = PATTERNS[key], line = safeLine(p[2], { from: 0, to: p[1], v: 8.5 }), out = []; if (!line) return GEMS[key] = out;
  const hz = p[2].filter(e => !SOFT.has(e.t)), z0 = Math.max(.8, hz[0].z - 1.8); for (let i = 0; i < 5; i++) out.push(gem(line(z0 + i * 1.5), z0 + i * 1.5)); return GEMS[key] = out;
}
const SOFT = new Set(['ice', 'gem', 'butter', 'shield']); export const isHazard = e => !SOFT.has(e.t);
const byZ = (a, b) => a.z - b.z;

/** Fills course.list. A finite course also gets its trail of crystals; an endless one grows with extend(). */
export function build(course) {
  const b = new Builder(course); if (course.door === Infinity) { course.b = b; course.list = b.out; course.extend = to => { while (b.z < to) b.next(); }; course.extend(260); return course; }
  while (b.next(course.door - 9)); course.list = b.out.sort(byZ);
  // a trail of crystals along the safe line: it teaches the way through and rewards a clean line
  const line = safeLine(course.list, { course }); if (line) { const step = 1.5, groups = {}; for (const e of course.list) if (isHazard(e)) (groups[e.pattern + '@' + Math.floor(e.z / 11)] ||= []).push(e.z);
    let last = -9, n = 0; const R = rng(course.seed ^ 0x5bd1); for (const zs of Object.values(groups)) { if (course.list.some(e => e.t === 'gem' && Math.abs(e.z - zs[0]) < 9)) continue; const z0 = Math.max(last + step * 2, Math.min(...zs) - 2.2), k = R() < .3 ? 0 : 4; for (let i = 0; i < k; i++) { const z = z0 + i * step; if (z > course.door - 12) break; course.list.push({ ...gem(line(z), z), id: 100000 + n++ }); last = z; } } }
  course.list.sort(byZ); course.gems = course.list.filter(e => e.t === 'gem').length; return course;
}
const seqOf = (mods, n) => Array.from({ length: n }, (_, i) => mods[Math.floor(i * mods.length / n)]);
const cycle = k => [k + '1', k + '2', k + '1-', k + '2-'];
const strip = (list, n, off = 0) => i => i >= n ? 'F' : list[(i + off + 400) % list.length];
export function makeCourse(o) { // o: {id, mode, seed, kitchen(s), modules, v0, v1, melt0, melt1, limit, kinds, tier, star}
  const n = o.modules, ks = o.kitchens || [o.kitchen]; const c = { rest: 3.4, ...o, door: n === Infinity ? Infinity : doorAt(n) }; c.end = c.door + REST; c.kitchens = ks;
  if (n === Infinity) c.module = strip(cycle(ks[0]), Infinity); else if (ks.length === 1) c.module = strip(cycle(ks[0]), n, o.seed % 4); else { const per = seqOf(ks, n); c.module = i => i >= n ? 'F' : cycle(per[Math.max(0, i)])[(i + 400) % 4]; }
  c.last = n; return build(c);
}
const ALL = ['pan', 'coil', 'jet', 'slide', 'fire', 'vent', 'wave', 'knife', 'pour', 'butter', 'shield'];
const TIERS = [1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 3, 4, 4, 5, 4, 5, 5, 5];
export const classicCourse = (seed, kitchens = ['A', 'B', 'C'], o = {}) => makeCourse({ mode: 'daily', seed, kitchens, ...CLASSIC, kinds: ALL, tier: i => TIERS[Math.min(i, TIERS.length - 1)], first: 'open', ...o });
export const endlessCourse = (seed, kitchen) => makeCourse({ mode: 'endless', seed, kitchen, modules: Infinity, v0: 6.4, v1: 11.2, reach: 900, melt0: .012, melt1: .034, limit: Infinity, kinds: ALL, localGems: true, rest: 3.6, first: 'open', tier: (i, z) => z < 90 ? 1 : z < 200 ? 2 : [3, 2, 4, 3, 5, 3, 4, 2, 5][i % 9] - (z < 420 ? 1 : 0) });
/** Same course for everyone on one date (local calendar day). */
export function dailyCourse(day) { let h = 2166136261; for (const ch of String(day)) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); const R = rng(h >>> 0), ks = [...KITCHENS]; for (let i = 4; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [ks[i], ks[j]] = [ks[j], ks[i]]; } let c, seed = (h >>> 0) % 1e9; for (let t = 0; t < 12; t++) { c = classicCourse(seed + t, ks.slice(0, 3), { id: day }); if (solve(c.list, { course: c }).ok) break; } return c; }

// is lateral position x free at forward position d for an ice of radius r?
export function blocked(e, x, d, r) {
  const dz = e.z - d;
  switch (e.t) {
    case 'pan': case 'coil': case 'vent': { const q = e.r + r, dx = x - e.x; return dx * dx + dz * dz < q * q; }
    case 'slide': case 'pour': { const q = e.r + r, dx = x - slideX(e, dz); return dx * dx + dz * dz < q * q; }
    case 'jet': return Math.abs(dz) < e.h + r * 0.8 && (e.side < 0 ? x - r < -HALF_W + e.reach : x + r > HALF_W - e.reach);
    case 'wave': return Math.abs(dz) < e.h + r * 0.6 && Math.abs(x - waveGap(e, dz)) > e.w / 2 - r * 0.85;
    case 'knife': return Math.abs(dz) < e.h + r * 0.6 && Math.abs(x - e.x) < e.hw + r * 0.8;
  }
  return false;
}
// reachability solver: which lateral cells can still be alive, with a cautious steering speed
export function solve(list, { course = null, v = 0, mass = 1, latSpeed = 4.6, margin = 0.07, from = 0, to = course?.door, step = 0.1, cell = 0.05 } = {}) {
  const r = iceRadius(mass) + margin, lim = HALF_W - iceRadius(mass), n = Math.floor(2 * lim / cell) + 1, sp = d => v || speedAt(d, course); let ok = new Uint8Array(n).fill(1), min = n, minAt = 0;
  const hz = list.filter(isHazard).sort(byZ); let lo = 0; const path = [];
  for (let d = from; d < to; d += step) {
    const reach = Math.floor(latSpeed / sp(d) * step / cell + (((d / step) | 0) % 2 ? 0.5 : 0)), nx = new Uint8Array(n);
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
  return { ok: true, tightest: min * cell, at: minAt, path, cell, lim, step, from, sp };
}
// one safe line through the course (crystal trails, the test bot)
export function safeLine(list, opt = {}) {
  const s = solve(list, opt); if (!s.ok) return null; const { path, cell, lim } = s, N = path.length, n = path[0].length; const xs = new Float32Array(N);
  // clearance-aware backward walk
  let i = (n - 1) >> 1, best = -1; for (let j = 0; j < n; j++) if (path[N - 1][j] && (best < 0 || Math.abs(j - i) < Math.abs(best - i))) best = j; i = best;
  for (let k = N - 1; k >= 0; k--) {
    const d = s.from + k * s.step, reach = Math.floor((opt.latSpeed || 4.6) / s.sp(d) * s.step / cell + (((d / s.step) | 0) % 2 ? 0.5 : 0)), g = path[k]; let b = -1, bs = -1e9;
    for (let j = Math.max(0, i - reach); j <= Math.min(n - 1, i + reach); j++) if (g[j]) { let l = 0, q = 0; while (l < 14 && g[j - l]) l++; while (q < 14 && g[j + q]) q++; const sc = Math.min(l, q) - Math.abs(j - i) * 0.2 - Math.abs(j - (n >> 1)) * 0.02; if (sc > bs) { bs = sc; b = j; } }
    if (b < 0) b = i; i = b; xs[k] = -lim + i * cell;
  }
  return d => xs[Math.max(0, Math.min(N - 1, Math.round((d - s.from) / s.step)))];
}
