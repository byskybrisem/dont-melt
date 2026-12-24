// Every pattern (both mirror states, every ice size, slowest and fastest speed) and thousands of full courses must be passable.
import { PATTERNS, makeLevel, solve, safeLine } from '../src/core/level.js'; import { Sim, DT } from '../src/core/sim.js'; import { DOOR } from '../src/core/config.js';
let bad = 0, rows = [];
for (const [k, p] of Object.entries(PATTERNS)) { const at = { A: 40, B: 180, C: 340 }[p[1].at(-1)]; let t = 9;
  for (const f of [1, -1]) for (const mass of [1, .6, .2]) { const lv = p[3].map((e, i) => { const q = { ...e, z: e.z + at, id: i, pattern: k }; if (f < 0) { if ('x' in q) q.x *= -1; if (q.side) q.side *= -1; if (q.a) q.a *= -1; if ('gap' in q) q.gap *= -1; } return q; });
    const s = solve(lv, { mass, from: at - 14, to: at + p[2] + 4 }); if (!s.ok) { bad++; console.log('IMPASSABLE', k, f, mass, s.at - at); } else t = Math.min(t, s.tightest); } rows.push([k, p[0], t.toFixed(2)]); }
console.log(rows.map(r => r.join(':')).join('  '));
const N = +(process.argv[2] || 3000); let n = 0, tight = 9, cnt = [];
for (let i = 0; i < N; i++) { const lv = makeLevel(i * 7919 + 1), s = solve(lv, { step: 0.2 }); cnt.push(lv.filter(e => e.t !== 'ice').length); if (!s.ok) { bad++; if (n++ < 5) console.log('course', i, s.at, s.near); } else tight = Math.min(tight, s.tightest); }
console.log(`courses ${N}, impassable ${n}, tightest corridor ${tight.toFixed(2)}, hazards ${Math.min(...cnt)}..${Math.max(...cnt)}`);
// bots
const run = (seed, bot) => { const lv = makeLevel(seed), s = new Sim(lv), b = bot(lv); while (s.state === 'run') { s.steerTo(b(s)); s.step(DT); } return s; };
const perfect = lv => { const l = safeLine(lv); return s => l(s.d + s.v * 0.12); }, idle = () => () => 0;
const sloppy = lv => { const l = safeLine(lv); let nx = 0, t = 0; return s => { if (s.t > t) { t = s.t + .25; nx = l(s.d + s.v * .22) + (Math.sin(s.t * 12.9) * .55); } return nx; }; };
for (const [n, b] of Object.entries({ perfect, sloppy, idle })) { const q = [...Array(60)].map((_, i) => run(i + 5, b)); const w = q.filter(s => s.state === 'win'), av = a => a.reduce((x, y) => x + y, 0) / (a.length || 1);
  console.log(n, 'wins', w.length + '/60', 'left%', (100 * av(w.map(s => s.m))).toFixed(1), 'time', av(w.map(s => s.t)).toFixed(1), 'hits', av(q.map(s => s.hits)).toFixed(1), 'near', av(q.map(s => s.near)).toFixed(1), 'dist', av(q.map(s => s.d)).toFixed(0)); if (n === 'perfect' && w.length < 60) bad++; }
process.exit(bad ? 1 : 0);
