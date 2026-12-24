// hit / lose / win close-ups. node tests/scenes.mjs <outPrefix> hit|lose|win [dpr]
import { boot, shot, play, advance } from './harness.mjs'; import { DT } from '../src/core/sim.js'; import { DOOR } from '../src/core/config.js'; const [, , out, what, dpr = 1] = process.argv; const c = await boot(440, 956, +dpr), v = c.view; const g = play(c, what === 'win' ? 8 : 5), s = g.sim; let k = 0;
const roll = async (n, marks) => { for (let i = 0; i < n; i++) { s.step(DT); s.step(DT); for (const e of s.events) v.event(e, s); s.events.length = 0; g.time += 1 / 60; v.update(s, 1 / 60, g.time); if (marks.includes(i)) await shot(c, `${out}_${what}${k++}.jpg`); } };
if (what === 'hit') { const e = s.level.find(q => q.t === 'pan'); advance(c, g, e.z - 7); s.steerTo(e.x + .3); await roll(70, [48, 56, 66]); }
if (what === 'lose') { advance(c, g, 176); s.m = .06; v.vm = .1; s.level.filter(q => q.z > s.d).forEach(q => { if (q.t === 'vent') s.steerTo(q.x); }); s.m = .004; await roll(170, [4, 60, 165]); }
if (what === 'win') { advance(c, g, DOOR - 34); await shot(c, `${out}_${what}${k++}.jpg`); advance(c, g, DOOR - 6); await shot(c, `${out}_${what}${k++}.jpg`); advance(c, g, DOOR + .1); await roll(330, [110, 325]); }
process.exit(0);
