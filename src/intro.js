// the opening: home, the wrong place, the long way back. About eleven seconds, skippable at any moment.
const smooth = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
export const INTRO_LEN = 11.2;
export class Intro {
  constructor(view, course) { this.v = view; this.c = course; this.t = 0; this.cap = -1; this.shot = 0; this.landed = false; this.sim = { course, level: course.list, d: course.end, x: 0, m: 1, v: 0, vx: 0, state: 'idle', heat: 0, shield: 0, boost: 0, hits: 0 }; view.setCourse(course); view.reset(7); view.mode = 'cine'; view.frost = .5; view.cine = { p: [0, 2, 0], l: [0, 0, 0], fov: 50 }; }
  /** Moves the scene on by dt; returns the caption that should show (0..3 or -1), or null at the end. */
  step(dt) {
    const v = this.v, s = this.sim, t = this.t += dt, C = v.cine, end = this.c.end, HOME = 9; v.fade = 1; v.hideIce = false; let cap = -1; const set = (p, l, fov) => { C.p = p; C.l = l; C.fov = fov; };
    if (t < 2.9) { s.d = end; const k = smooth(0, 2.9, t), a = mix(.95, .35, k), r = mix(6.6, 4.6, k); set([Math.sin(a) * r, mix(2.0, 1.35, k), -end + Math.cos(a) * r], [0, .30, -end], 46); v.fade = smooth(0, .5, t) * smooth(2.9, 2.72, t); cap = t > .45 && t < 2.6 ? 0 : -1; v.frost = .6; }
    else if (t < 6.1) { // it lands on a hot, dark counter
      const q = t - 2.9; if (this.shot < 1) { this.shot = 1; v.reset(7); v.frost = 0; v.mode = 'cine'; v.look.exp = 1; } s.d = HOME; const T = .95, fall = Math.max(0, q - .25), g = 14, hit = Math.sqrt(2 * 6 / g); v.lift = fall < hit ? 6 - .5 * g * fall * fall : 0; v.turn = fall < hit ? 1.4 - fall * 1.2 : .34;
      if (fall >= hit && !this.landed) { this.landed = true; v.event({ type: 'unshield' }, s); v.shake = .32; v.wv += 5.5; for (let i = 0; i < 8; i++) v.trail.splat((Math.random() - .5) * 1.6, HOME + (Math.random() - .5) * 1.6, .3, .3, .8); this.onLand?.(); }
      const k = smooth(0, 3.2, q); set([mix(3.0, 2.1, k), mix(.80, 1.15, k), -HOME + mix(5.0, 4.5, k)], [.0, mix(1.5, .42, smooth(0, 1, q)), -HOME], 50); v.fade = smooth(0, .14, q) * smooth(3.2, 3.05, q); cap = q > 1.45 && q < 3.0 ? 1 : -1; }
    else if (t < 9.4) { const q = (t - 6.1) / 3.3, k = q < .5 ? 4 * q * q * q : 1 - Math.pow(-2 * q + 2, 3) / 2; v.turn = null; v.hideIce = true; s.d = mix(HOME + 2, this.c.door - 13, k); s.v = 20; set([Math.sin(q * 5) * .7, mix(1.5, 2.3, k), -s.d + 4], [Math.sin(q * 5 + .6) * .35, mix(.9, 1.7, k), -s.d - 8], mix(54, 66, Math.sin(Math.PI * q))); v.fade = smooth(0, .12, t - 6.1) * smooth(9.4, 9.25, t); cap = q > .28 && q < .97 ? 2 : -1; }
    else if (t < INTRO_LEN) { const q = t - 9.4; if (this.shot < 2) { this.shot = 2; s.v = 0; v.reset(7); v.mode = 'cine'; v.wv += 4; } s.d = HOME; v.turn = .34; if (q > .7 && this.shot < 3) { this.shot = 3; v.wv += 3; } const k = smooth(0, 1.8, q); set([mix(1.7, 1.3, k), mix(1.0, 1.15, k), -HOME + mix(4.6, 3.9, k)], [0, .40, -HOME], 48); v.fade = smooth(0, .12, q) * smooth(1.8, 1.6, q); cap = q > .15 && q < 1.55 ? 3 : -1; }
    else { this.finish(); return null; } return cap;
  }
  finish() { const v = this.v; v.fade = 1; v.lift = 0; v.turn = null; v.hideIce = false; v.frost = 0; v.cine = null; }
}
