// offline frame grabber: runs the real game code on ANGLE without a browser (dev tool)
import createContext from 'gl'; import sharp from 'sharp'; import fs from 'fs'; import { THREE } from '../src/render/gfx.js'; import { loadAssets } from '../src/assets.js'; import { View } from '../src/render/view.js'; import { Sim, DT } from '../src/core/sim.js'; import { makeLevel, safeLine } from '../src/core/level.js';
const dir = new URL('../public/assets/', import.meta.url).pathname, ph = process.env.DM_PLACEHOLDER || dir;
const alt = f => { if (fs.existsSync(dir + f)) return dir + f; return ph + f.replace(/^[ABCF][12]?(?=[._])/, 'A1'); };
export const io = { json: async f => { if (f !== 'meta.json') return JSON.parse(fs.readFileSync(alt(f))); const m = fs.existsSync(dir + f) ? JSON.parse(fs.readFileSync(dir + f)) : {}; const p = { A1: m.A1 }; for (const k of ['A1', 'A2', 'B1', 'B2', 'C1', 'C2', 'F']) m[k] ||= p.A1; return m; },
  image: async f => { const { data, info } = await sharp(alt(f)).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); const t = new THREE.DataTexture(new Uint8Array(data), info.width, info.height, THREE.RGBAFormat); t.flipY = true; return t; } };
export async function boot(w, h, dpr, quality = 2) {
  const W = Math.round(w * dpr), H = Math.round(h * dpr); const gl = createContext(W, H, { antialias: false }, { contextType: 'webgl2' }); const canvas = { width: W, height: H, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => gl };
  const R = new THREE.WebGLRenderer({ canvas, context: gl, antialias: false }); R.outputColorSpace = THREE.LinearSRGBColorSpace; R.debug.onShaderError = (g, p, v, f) => { for (const s of [v, f]) if (!g.getShaderParameter(s, g.COMPILE_STATUS)) { const src = g.getShaderSource(s).split('\n'), log = g.getShaderInfoLog(s); console.log(log); const m = /ERROR: \d+:(\d+)/.exec(log); if (m) console.log(src[m[1] - 1].slice(0, 600)); } console.log(g.getProgramInfoLog(p)); process.exit(1); };
  const A = await loadAssets(io, () => {}, 4); const view = new View(R, A, { quality }); view.resize(w, h, dpr); return { gl, R, view, W, H };
}
export async function shot(ctx, file) { const { gl, view, W, H } = ctx; view.render(null); const b = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, b); await sharp(b, { raw: { width: W, height: H, channels: 4 } }).flip().removeAlpha().jpeg({ quality: 90 }).toFile(file); }
export function play(ctx, seed) { const lv = makeLevel(seed), sim = new Sim(lv), line = safeLine(lv); ctx.view.reset(seed); return { sim, line, time: 3 }; }
export function advance(ctx, g, toD, { hitAt = null, warm = 90 } = {}) { // fast-forward logic, then run visuals for the last stretch so particles and trail exist
  const { sim, line } = g, v = ctx.view; let n = 0; const st = sim.state; const go = () => { const off = hitAt ? hitAt(sim) : null; sim.steerTo(off ?? line(sim.d + sim.v * .12)); sim.step(DT); };
  while (sim.d < toD - sim.v * warm / 60 && sim.state === 'run') { go(); sim.events.length = 0; } v.mode = 'run'; v.snap = true; v.ld = sim.d; v.vm = sim.m; v.ice.u.uCrack.value = Math.min(1, .16 + sim.hits * .17);
  while (sim.d < toD && sim.state === 'run' && n++ < 2000) { go(); go(); for (const e of sim.events) v.event(e, sim); sim.events.length = 0; g.time += 1 / 60; v.update(sim, 1 / 60, g.time); }
}
