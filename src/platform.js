// Everything that depends on the shell: graphics start-up with fallbacks, storage, haptics, thermal and memory limits.
// In a browser globalThis.DM_NATIVE is absent and each call falls back to the web version.
import * as THREE from './lib/three.module.min.js';
const N = globalThis.DM_NATIVE || null; export const native = !!N;
export const post = (type, data = {}) => { try { globalThis.webkit?.messageHandlers?.dm?.postMessage({ type, ...data }); } catch { } };
// ---- storage: the app keeps a copy in UserDefaults, because iOS may clear web storage
export const store = {
  get(k, d) { if (N?.store && k in N.store) { try { return JSON.parse(N.store[k]) ?? d; } catch { } } try { return JSON.parse(localStorage.getItem('dontmelt.' + k)) ?? d; } catch { return d; } },
  set(k, v) { const s = JSON.stringify(v); try { localStorage.setItem('dontmelt.' + k, s); } catch { } if (N) { (N.store ||= {})[k] = s; post('store', { key: k, value: s }); } },
};
// ---- haptics
const WEB = { tap: 0, gem: 6, hit: 35, soft: 12, lose: [30, 60, 60], win: [20, 40, 20] };
export function haptic(kind) { if (N) post('haptic', { kind }); else if (WEB[kind]) try { navigator.vibrate?.(WEB[kind]); } catch { } }
// ---- graphics
export class GfxError extends Error { constructor(code, detail) { super(`${code}: ${detail}`); this.code = code; } }
export function makeRenderer(canvas) {
  if (typeof globalThis.WebGL2RenderingContext === 'undefined' && !canvas.__headless) throw new GfxError('no-webgl2', 'WebGL2RenderingContext missing');
  let why = ''; const onErr = e => { why = e.statusMessage || why; }; canvas.addEventListener?.('webglcontextcreationerror', onErr);
  const base = { alpha: false, antialias: false, depth: false, stencil: false }; let gl = null;
  for (const a of [{ ...base, powerPreference: 'high-performance' }, base, undefined]) { try { gl = canvas.getContext('webgl2', a); } catch (e) { why = String(e.message || e); } if (gl) break; }
  canvas.removeEventListener?.('webglcontextcreationerror', onErr);
  if (!gl) throw new GfxError('no-context', why || 'getContext returned null'); if (gl.isContextLost?.()) throw new GfxError('context-lost', 'lost at start');
  const R = new THREE.WebGLRenderer({ canvas, context: gl, ...base }); R.outputColorSpace = THREE.LinearSRGBColorSpace;
  // an advertised extension is not proof: draw into each candidate format and read the framebuffer status
  const caps = { hdr: false, msaa: 0, gpu: '', maxTex: R.capabilities.maxTextureSize };
  const works = (fmt, samples) => { while (gl.getError()) { /* drop old errors */ } const fb = gl.createFramebuffer(), rb = gl.createRenderbuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.bindRenderbuffer(gl.RENDERBUFFER, rb); if (samples) gl.renderbufferStorageMultisample(gl.RENDERBUFFER, samples, fmt, 16, 16); else gl.renderbufferStorage(gl.RENDERBUFFER, fmt, 16, 16); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, rb); const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE && !gl.getError(); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindRenderbuffer(gl.RENDERBUFFER, null); gl.deleteFramebuffer(fb); gl.deleteRenderbuffer(rb); return ok; };
  const f = gl.getExtension('EXT_color_buffer_float'), h = gl.getExtension('EXT_color_buffer_half_float'); caps.hdr = !!(f || h) && works(gl.RGBA16F, 0); const fmt = caps.hdr ? gl.RGBA16F : gl.RGBA8; caps.msaa = [4, 2].find(s => s <= gl.getParameter(gl.MAX_SAMPLES) && works(fmt, s)) || 0;
  const q = new URLSearchParams(globalThis.location?.search || ''); if (q.has('ldr')) caps.hdr = false; if (q.has('nomsaa')) caps.msaa = 0;
  const i = gl.getExtension('WEBGL_debug_renderer_info'); caps.gpu = String(gl.getParameter(i ? i.UNMASKED_RENDERER_WEBGL : gl.RENDERER)); R.resetState(); return { R, gl, caps };
}
