// Forty levels in five kitchens. Shape and difficulty come from the rules here; seeds and star targets are picked
// by tools/levels.mjs, which plays every level with a careful and a human-like bot, and are stored in campaign-data.js.
import { makeCourse } from './level.js'; import { DATA } from './campaign-data.js';
export const PER = 8, CHAPTERS = [
  { id: 'A', need: 0 }, { id: 'B', need: 10 }, { id: 'C', need: 24 }, { id: 'D', need: 40 }, { id: 'E', need: 58 }];
export const LEVELS = CHAPTERS.length * PER;
// a hazard appears from this level on; its first level shows it often
export const DEBUT = { pan: 1, coil: 2, jet: 4, slide: 6, fire: 9, vent: 11, wave: 13, knife: 17, butter: 19, shield: 22, pour: 25 };
export const debut = n => Object.keys(DEBUT).find(k => DEBUT[k] === n) || null;
const SIZE = [6, 7, 8, 9, 9, 10, 11, 14];
export function spec(n) { // n = 1..40
  const c = Math.floor((n - 1) / PER), k = (n - 1) % PER, hard = c * .75 + k * .38; const modules = SIZE[k] + (n === 1 ? -1 : 0), v0 = 5.9 + c * .28 + k * .05, v1 = v0 + 1.5 + c * .16 + k * .07, T = (modules * 24 + 10) / ((v0 + v1) / 2);
  const burn = .60 + .025 * c + .012 * k; // share of the ice that melts by itself on a clean run
  return { id: n, mode: 'level', kitchen: CHAPTERS[c].id, modules, v0, v1, melt0: burn / T * .74, melt1: burn / T * 1.28, limit: Math.min(60, Math.ceil((T + 7 + modules * .25) / 5) * 5), kinds: Object.keys(DEBUT).filter(t => DEBUT[t] <= n), star: debut(n), lead: n === 1 ? 26 : 19, first: n === 1 ? 'open' : null,
    tier: i => Math.max(1, Math.min(5, Math.round(1 + Math.min(1.4, i * .22) + hard * .5 - (k === 0 ? .4 : 0)))) };
}
export function levelCourse(n) { const [seed, ice, gems] = DATA[n - 1]; const c = makeCourse({ ...spec(n), seed }); c.goalIce = ice; c.goalGems = gems; return c; }
export const chapterOf = n => Math.floor((n - 1) / PER);
