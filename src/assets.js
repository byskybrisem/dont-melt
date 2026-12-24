// asset list + browser loader. The headless harness supplies its own decode functions.
import { THREE, tex } from './render/gfx.js';
export const MODULES = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2', 'F'], PROPS = ['skillet', 'firepan', 'coil', 'nozzle', 'vent', 'gantry', 'rails'];
export async function loadAssets(io, onProgress = () => {}, aniso = 8) {
  const A = { tex: {}, bin: {}, meta: await io.json('meta.json') }; const jobs = []; let done = 0;
  const T = (key, file, o) => jobs.push(io.image(file).then(t => { A.tex[key] = tex(t, o); }));
  for (const m of MODULES) { T(m, m + '.webp', { aniso }); T(m + '_t', m + '_t.webp', { aniso: 2 }); T(m + '_e', m + '_e.webp', { mip: false, wrapU: true }); jobs.push(io.json(m + '.json').then(b => { A.bin[m] = b; })); }
  for (const p of PROPS) jobs.push(io.json('p_' + p + '.json').then(b => { A.bin['p_' + p] = b; })); T('P', 'P.webp', { aniso: 4 });
  for (const s of ['wood', 'steel', 'stone', 'frost']) { T(s + '_a', s + '_a.jpg', { repeat: true, aniso }); T(s + '_n', s + '_n.jpg', { repeat: true, aniso: Math.min(4, aniso) }); }
  T('puffs', 'puffs.png', {}); T('noise2', 'noise2.png', { repeat: true });
  const n = jobs.length; await Promise.all(jobs.map(j => j.then(() => onProgress(++done / n)))); for (const m of MODULES) A.tex[m + '_e'].wrapS = THREE.RepeatWrapping; return A;
}
