// asset loading: a small base set first, then one kitchen at a time. The headless harness supplies its own decode functions.
import { THREE, tex } from './render/gfx.js';
export const PROPS = ['skillet', 'firepan', 'coil', 'nozzle', 'vent', 'gantry', 'rails'];                                  // atlas P
export const PROPS2 = ['cleaver', 'board', 'kettle', 'crane', 'butter', 'popsicle', 'caramel', 'teppan'];                   // atlas Q
export const INSIDE = ['lemon', 'cherry', 'mint', 'berry', 'olive', 'straw', 'chili', 'rose', 'duck', 'ring', 'star', 'ember', 'fish', 'mammoth', 'crown', 'rocket', 'dino', 'astro'];
export const SURFACE = { A: 'wood', B: 'steel', C: 'stone', D: 'marble', E: 'lacquer', F: 'frost' };
const run = (jobs, onProgress) => { const n = jobs.length; let done = 0; return Promise.all(jobs.map(j => j.then(() => onProgress(++done / n)))); };
function moduleJobs(io, A, m, aniso) { const T = (key, file, o) => io.image(file).then(t => { A.tex[key] = tex(t, o); }); return [T(m, m + '.webp', { aniso }), T(m + '_t', m + '_t.webp', { aniso: 2 }), T(m + '_e', m + '_e.webp', { mip: false }).then(() => { A.tex[m + '_e'].wrapS = THREE.RepeatWrapping; }), io.json(m + '.json').then(b => { A.bin[m] = b; })]; }
const surfaceJobs = (io, A, s, aniso) => [io.image(s + '_a.jpg').then(t => { A.tex[s + '_a'] = tex(t, { repeat: true, aniso }); }), io.image(s + '_n.jpg').then(t => { A.tex[s + '_n'] = tex(t, { repeat: true, aniso: Math.min(4, aniso) }); })];
export async function loadBase(io, onProgress = () => {}, aniso = 8) {
  const A = { tex: {}, bin: {}, meta: await io.json('meta.json'), aniso, io, ready: {} }, T = (key, file, o) => io.image(file).then(t => { A.tex[key] = tex(t, o); });
  await run([...moduleJobs(io, A, 'F', aniso), ...surfaceJobs(io, A, 'frost', aniso), ...[...PROPS, ...PROPS2, ...INSIDE.map(n => 'i_' + n)].map(p => io.json('p_' + p + '.json').then(b => { A.bin['p_' + p] = b; })), T('P', 'P.webp', { aniso: 4 }), T('Q', 'Q.webp', { aniso: 4 }), T('puffs', 'puffs.png', {}), T('noise2', 'noise2.png', { repeat: true })], onProgress); return A;
}
/** Loads one kitchen once; later calls return the same promise. A failed download can be tried again. */
export function loadKitchen(A, k, onProgress = () => {}) {
  return A.ready[k] ||= run([...moduleJobs(A.io, A, k + '1', A.aniso), ...moduleJobs(A.io, A, k + '2', A.aniso), ...surfaceJobs(A.io, A, SURFACE[k], A.aniso)], onProgress).catch(e => { delete A.ready[k]; throw e; });
}
export const kitchenKeys = k => [k + '1', k + '1_t', k + '1_e', k + '2', k + '2_t', k + '2_e', SURFACE[k] + '_a', SURFACE[k] + '_n'];
