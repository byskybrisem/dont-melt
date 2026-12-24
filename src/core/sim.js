// Deterministic game simulation, fixed step. Emits events; knows nothing about rendering.
import { HALF_W, DOOR, END, TIME_LIMIT, speedAt, iceRadius, iceSize, MELT, PICKUP_GAIN, NEAR_GAIN } from './config.js';
import { blocked, slideX, waveGap } from './level.js';
export const DT = 1 / 120;
export class Sim {
  constructor(level) { this.reset(level); }
  reset(level) {
    this.level = level; this.state = 'run'; this.t = 0; this.d = 0; this.x = 0; this.vx = 0; this.target = 0; this.m = 1; this.slow = 1; this.inv = 0; this.heat = 0;
    this.kick = 0; this.hits = 0; this.near = 0; this.streak = 0; this.picked = 0; this.v = 0; this.cur = 0; this.endT = 0; this.events = []; this.loss = { ambient: 0, hazards: 0 }; this.seen = new Map(); this.cause = '';
  }
  emit(type, data) { this.events.push({ type, ...data }); }
  steerTo(x) { const l = HALF_W - iceRadius(this.m); this.target = Math.max(-l, Math.min(l, x)); }
  melt(a, hazard) { const b = this.m; this.m = Math.max(0, this.m - a); this.loss[hazard ? 'hazards' : 'ambient'] += b - this.m; }
  step(dt = DT) {
    if (this.state === 'win') { this.endT += dt; const s = Math.max(0, END - this.d); this.v = Math.min(this.v, s * 2.2 + 0.05); this.d = Math.min(END, this.d + this.v * dt); this.x += (0 - this.x) * Math.min(1, dt * 2.5); return; }
    if (this.state === 'lose') { this.endT += dt; this.v *= Math.exp(-dt * 3.2); this.d += this.v * dt; return; }
    this.t += dt; this.slow += (1 - this.slow) * Math.min(1, dt * 2.6); this.inv = Math.max(0, this.inv - dt); this.heat = Math.max(0, this.heat - dt * 1.7);
    const start = Math.min(1, 0.55 + this.t * 0.6); this.v = speedAt(this.d) * this.slow * start; this.d += this.v * dt;
    // slippery but obedient steering: critically damped spring with capped speed
    const w = 17; let ax = (this.target - this.x) * w * w - this.vx * 2 * w; this.vx += ax * dt; this.kick *= Math.exp(-dt * 7); this.vx = Math.max(-13, Math.min(13, this.vx));
    this.x += (this.vx + this.kick) * dt; const lim = HALF_W - iceRadius(this.m); if (Math.abs(this.x) > lim) { this.x = Math.sign(this.x) * lim; if (this.vx * this.x > 0) this.vx *= -0.15; }
    const p = this.d / DOOR; this.melt((MELT.base0 + (MELT.base1 - MELT.base0) * p) * dt, false);
    const r = iceRadius(this.m); let hot = 0;
    while (this.cur < this.level.length && this.level[this.cur].z < this.d - 6) this.cur++;
    for (let i = this.cur; i < this.level.length; i++) {
      const e = this.level[i], dz = e.z - this.d; if (dz > 6) { if (dz > 30) break; continue; }
      if (e.t === 'ice') { if (!e.taken) { const dx = this.x - e.x, q = e.r + r; if (dx * dx + dz * dz < q * q) { e.taken = true; this.m = Math.min(1, this.m + PICKUP_GAIN); this.picked++; this.emit('pickup', { x: e.x, z: e.z }); } } continue; }
      const in_ = blocked(e, this.x, this.d, r); let s = this.seen.get(e.id); if (!s) this.seen.set(e.id, s = { hit: false, gap: 9, done: false });
      if (in_) {
        const solid = e.t === 'pan' || e.t === 'slide';
        if (solid) {
          const ex = e.t === 'slide' ? slideX(e, dz) : e.x, dx = this.x - ex, side = Math.sign(dx || (ex > 0 ? -1 : 1)), room = side > 0 ? HALF_W - ex : HALF_W + ex, dir = room > e.r + r * 2 ? side : -side, q = e.r + r, need = Math.sqrt(Math.max(0, q * q - dz * dz));
          this.x += (ex + dir * need - this.x) * Math.min(1, dt * 30);
          if (!s.hit && this.inv <= 0) { this.kick = dir * 7; this.slow = 0.35; this.hit(e, e.kind === 'fire' ? MELT.fire : MELT.pan, ex); } this.melt(0.05 * dt, true); hot = 1;
        } else {
          const rate = e.t === 'coil' ? MELT.coil : e.t === 'wave' ? MELT.wave : MELT.steam; if (!s.hit) { this.hit(e, MELT.minHit, this.x, true); this.slow = Math.min(this.slow, 0.8); } this.melt(rate * dt, true); hot = 1;
        }
        s.hit = true;
      } else if (Math.abs(dz) < 1.6) { let g = 9; // clearance for near misses
        for (const k of [0.16, 0.32]) if (blocked(e, this.x, this.d, r + k)) { g = k; break; } s.gap = Math.min(s.gap, g); }
      if (!s.done && dz < -1.7) { s.done = true; if (!s.hit && s.gap <= 0.32 && e.t !== 'wave') { this.near++; this.streak++; this.m = Math.min(1, this.m + NEAR_GAIN); this.emit('near', { x: this.x, streak: this.streak, id: e.id }); } }
    }
    if (hot) this.heat = Math.min(1, this.heat + dt * 9);
    if (this.m <= 0) { this.state = 'lose'; this.cause = 'melt'; this.emit('lose', { cause: 'melt' }); }
    else if (this.t >= TIME_LIMIT && this.d < DOOR) { this.state = 'lose'; this.cause = 'time'; this.emit('lose', { cause: 'time' }); }
    else if (this.d >= DOOR) { this.state = 'win'; this.emit('win', { left: this.m }); }
  }
  hit(e, dmg, x, soft = false) { this.melt(dmg, true); this.hits++; this.streak = 0; this.inv = 0.5; this.heat = 1; this.emit('hit', { kind: e.t, sub: e.kind, x, z: e.z, soft }); }
  get size() { return iceSize(this.m); }
}
export { slideX, waveGap };
