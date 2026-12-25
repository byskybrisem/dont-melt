// Deterministic game simulation, fixed step. Emits events; knows nothing about rendering.
import { HALF_W, speedAt, meltAt, iceRadius, iceSize, HURT, PICKUP_GAIN, NEAR_GAIN, SHIELD_TIME, BOOST_TIME, BOOST } from './config.js';
import { blocked, slideX, waveGap } from './level.js';
export const DT = 1 / 120;
const RATE = { coil: HURT.coil, wave: HURT.wave, pour: HURT.pour, jet: HURT.steam, vent: HURT.steam };
export class Sim {
  constructor(course) { this.reset(course); }
  reset(course) {
    this.course = course; for (const e of course.list) { e.taken = false; e.off = false; } this.level = course.list; this.state = 'run'; this.t = 0; this.d = 0; this.x = 0; this.vx = 0; this.target = 0; this.m = 1; this.slow = 1; this.inv = 0; this.heat = 0;
    this.kick = 0; this.hits = 0; this.near = 0; this.streak = 0; this.topStreak = 0; this.picked = 0; this.gems = 0; this.chain = 0; this.lastGem = -9; this.shield = 0; this.boost = 0; this.butters = 0; this.shields = 0; this.revived = 0; this.v = 0; this.cur = 0; this.endT = 0; this.events = []; this.loss = { ambient: 0, hazards: 0 }; this.seen = new Map(); this.cause = '';
  }
  emit(type, data) { this.events.push({ type, ...data }); }
  steerTo(x) { const l = HALF_W - iceRadius(this.m); this.target = Math.max(-l, Math.min(l, x)); }
  melt(a, hazard) { if (hazard && this.shield > 0) return; const b = this.m; this.m = Math.max(0, this.m - a); this.loss[hazard ? 'hazards' : 'ambient'] += b - this.m; }
  gain(a) { this.m = Math.min(1, this.m + a); }
  get left() { return Math.max(0, this.course.limit - this.t); }
  /** Second chance: some ice comes back, and the next stretch is empty. */
  revive() { if (this.state !== 'lose' || this.cause !== 'melt') return false; this.state = 'run'; this.revived++; this.m = .4; this.endT = 0; this.inv = 1.5; this.shield = 2.2; this.slow = .5; this.kick = 0; this.vx = 0; this.heat = 0; this.cause = ''; for (const e of this.level) if (e.t !== 'ice' && e.t !== 'gem' && e.z > this.d - 3 && e.z < this.d + 13) e.off = true; this.emit('revive', {}); return true; }
  step(dt = DT) {
    const C = this.course;
    if (this.state === 'win') { this.endT += dt; const s = Math.max(0, C.end - this.d); this.v = Math.min(this.v, s * 2.2 + 0.05); this.d = Math.min(C.end, this.d + this.v * dt); this.x += (0 - this.x) * Math.min(1, dt * 2.5); return; }
    if (this.state === 'lose') { this.endT += dt; this.v *= Math.exp(-dt * 3.2); this.d += this.v * dt; return; }
    this.t += dt; this.slow += (1 - this.slow) * Math.min(1, dt * 2.6); this.inv = Math.max(0, this.inv - dt); this.heat = Math.max(0, this.heat - dt * 1.7); if (this.shield > 0 && (this.shield -= dt) <= 0) { this.shield = 0; this.emit('unshield', {}); } this.boost = Math.max(0, this.boost - dt);
    const start = Math.min(1, 0.55 + this.t * 0.6), fast = 1 + (BOOST - 1) * Math.min(1, this.boost * 2.5); this.v = speedAt(this.d, C) * this.slow * start * fast; this.d += this.v * dt;
    // slippery but obedient steering: critically damped spring with capped speed
    const w = 17; let ax = (this.target - this.x) * w * w - this.vx * 2 * w; this.vx += ax * dt; this.kick *= Math.exp(-dt * 7); this.vx = Math.max(-13, Math.min(13, this.vx));
    this.x += (this.vx + this.kick) * dt; const lim = HALF_W - iceRadius(this.m); if (Math.abs(this.x) > lim) { this.x = Math.sign(this.x) * lim; if (this.vx * this.x > 0) this.vx *= -0.15; }
    this.melt(meltAt(this.d, C) * dt, false); if (C.extend && this.d > (C.grown || 0)) { C.grown = this.d + 40; C.extend(this.d + 220); }
    const r = iceRadius(this.m); let hot = 0;
    while (this.cur < this.level.length && this.level[this.cur].z < this.d - 6) this.cur++;
    for (let i = this.cur; i < this.level.length; i++) {
      const e = this.level[i], dz = e.z - this.d; if (dz > 6) { if (dz > 30) break; continue; } if (e.off) continue;
      if (e.t === 'ice' || e.t === 'gem' || e.t === 'butter' || e.t === 'shield') { if (!e.taken) { const dx = this.x - e.x, q = e.r + r; if (dx * dx + dz * dz < q * q) this.take(e); } continue; }
      const in_ = blocked(e, this.x, this.d, r); let s = this.seen.get(e.id); if (!s) this.seen.set(e.id, s = { hit: false, gap: 9, done: false });
      if (in_ && this.shield > 0) { if (!s.hit) this.emit('block', { kind: e.t, x: this.x, z: e.z }); s.hit = true; hot = 0; }
      else if (in_) {
        if (e.t === 'pan' || e.t === 'slide') {
          const ex = e.t === 'slide' ? slideX(e, dz) : e.x, dx = this.x - ex, side = Math.sign(dx || (ex > 0 ? -1 : 1)), room = side > 0 ? HALF_W - ex : HALF_W + ex, dir = room > e.r + r * 2 ? side : -side, q = e.r + r, need = Math.sqrt(Math.max(0, q * q - dz * dz));
          this.x += (ex + dir * need - this.x) * Math.min(1, dt * 30);
          if (!s.hit && this.inv <= 0) { this.kick = dir * 7; this.slow = 0.35; this.hit(e, e.kind === 'fire' ? HURT.fire : HURT.pan, ex); } this.melt(0.05 * dt, true); hot = 1;
        } else if (e.t === 'knife') { // one clean cut: a chip flies off and the ice is shoved towards the open side
          if (!s.hit && this.inv <= 0) { const open = e.x > .3 ? -1 : e.x < -.3 ? 1 : Math.sign(this.x || 1); this.kick = open * 6; this.slow = 0.4; this.hit(e, HURT.knife, e.x); }
        } else { if (!s.hit) { this.hit(e, HURT.minHit, this.x, true); this.slow = Math.min(this.slow, 0.8); } this.melt(RATE[e.t] * dt, true); hot = 1; }
        s.hit = true;
      } else if (Math.abs(dz) < 1.6) { let g = 9; // clearance for near misses
        for (const k of [0.16, 0.32]) if (blocked(e, this.x, this.d, r + k)) { g = k; break; } s.gap = Math.min(s.gap, g); }
      if (!s.done && dz < -1.7) { s.done = true; if (!s.hit && s.gap <= 0.32 && e.t !== 'wave') { this.near++; this.streak++; this.topStreak = Math.max(this.topStreak, this.streak); this.gain(NEAR_GAIN); this.emit('near', { x: this.x, streak: this.streak, id: e.id }); } }
    }
    if (hot) this.heat = Math.min(1, this.heat + dt * 9);
    if (this.m <= 0) { this.state = 'lose'; this.cause = 'melt'; this.emit('lose', { cause: 'melt' }); }
    else if (this.t >= C.limit && this.d < C.door) { this.state = 'lose'; this.cause = 'time'; this.emit('lose', { cause: 'time' }); }
    else if (this.d >= C.door) { this.state = 'win'; this.emit('win', { left: this.m }); }
  }
  take(e) {
    e.taken = true; const at = { x: e.x, z: e.z };
    if (e.t === 'ice') { this.gain(PICKUP_GAIN); this.picked++; this.emit('pickup', at); }
    else if (e.t === 'gem') { this.chain = this.t - this.lastGem < .7 ? this.chain + 1 : 1; this.lastGem = this.t; this.gems++; this.emit('gem', { ...at, chain: this.chain }); }
    else if (e.t === 'butter') { this.boost = BOOST_TIME; this.butters++; this.emit('butter', at); }
    else { this.shield = SHIELD_TIME; this.shields++; this.emit('shield', at); }
  }
  hit(e, dmg, x, soft = false) { this.melt(dmg, true); this.hits++; this.streak = 0; this.inv = 0.5; this.heat = 1; this.emit('hit', { kind: e.t, sub: e.kind, x, z: e.z, soft }); }
  get size() { return iceSize(this.m); }
}
export { slideX, waveGap };
