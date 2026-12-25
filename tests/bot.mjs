// plays a course with the shipped simulation: err = sideways wobble of a human hand, lag = reaction delay
import { Sim, DT } from '../src/core/sim.js'; import { safeLine } from '../src/core/level.js';
export function playBot(course, { err = 0, lag = 0, seed = 1, line = safeLine(course.list, { course }), maxT = 90 } = {}) {
  const s = new Sim(course); let nx = 0, t = 0; if (!line) return null; let p = seed * 7.7;
  while (s.state === 'run' && s.t < maxT) { if (!err) s.steerTo(line(s.d + s.v * .12)); else if (s.t >= t) { t = s.t + .22; p += 1.9; nx = line(s.d + s.v * (.22 - lag)) + Math.sin(p * 12.9) * err; s.steerTo(nx); } s.step(DT); s.events.length = 0; } return s;
}
