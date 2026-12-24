import * as THREE from '../lib/three.module.min.js';
import { COMMON } from './glsl.js';
export { THREE };
export const V3 = THREE.Vector3, V4 = THREE.Vector4;
// frame-wide uniforms shared by reference
export const G = {
  uTime: { value: 0 }, uCam: { value: new V3() }, uSeen: { value: new V4(0, .6, 0, 0) }, uClip: { value: 0 }, uFogA: { value: new THREE.Color(.012, .008, .006) }, uFogB: { value: new THREE.Color(.10, .055, .028) }, uFogD: { value: .0165 },
  uHot: { value: Array.from({ length: 6 }, () => new V4(0, -50, 0, 1)) }, uHotC: { value: Array.from({ length: 6 }, () => new V3()) }, uFlick: { value: 1 },
};
export function mat(vs, fs, uniforms, opt = {}) {
  return new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: 'precision highp float;\nuniform mat4 modelMatrix,viewMatrix,projectionMatrix;\n' + vs, fragmentShader: COMMON + 'layout(location=0) out vec4 o;\n' + fs, uniforms: { ...G, ...uniforms }, ...opt });
}
export function parseMesh(j) { // see tools/meshpack.py
  const s = atob(j.b), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); const n = j.v, ni = j.i; let p = 0; const pos = new Int16Array(u.buffer, 0, n * 3), uv = new Uint16Array(u.buffer, n * 6, n * 2), oct = new Int8Array(u.buffer, n * 10, n * 2), pi = u.subarray(n * 12, n * 13); p = n * 13;
  const nr = new Int8Array(n * 4), pr = new Uint8Array(n * 4), p4 = new Int16Array(n * 4); for (let i = 0; i < n; i++) { let x = oct[i * 2] / 127, y = oct[i * 2 + 1] / 127, z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const a = x; x = (1 - Math.abs(y)) * (a >= 0 ? 1 : -1); y = (1 - Math.abs(a)) * (y >= 0 ? 1 : -1); } const l = 127 / Math.hypot(x, y, z); nr[i * 4] = x * l; nr[i * 4 + 1] = y * l; nr[i * 4 + 2] = z * l; for (let k = 0; k < 4; k++) pr[i * 4 + k] = j.pal[pi[i] * 4 + k]; for (let k = 0; k < 3; k++) p4[i * 4 + k] = pos[i * 3 + k]; }
  const ix = n < 65536 ? new Uint16Array(ni) : new Uint32Array(ni); let c = 0; for (let i = 0; i < ni; i++) { let q = 0, sh = 0, b; do { b = u[p++]; q |= (b & 127) << sh; sh += 7; } while (b & 128); c += q & 1 ? -((q + 1) >> 1) : q >> 1; ix[i] = c; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p4, 4)); g.setAttribute('normal', new THREE.BufferAttribute(nr, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2, true)); g.setAttribute('prm', new THREE.BufferAttribute(pr, 4, true)); g.setIndex(new THREE.BufferAttribute(ix, 1)); g.boundingSphere = new THREE.Sphere(new V3(), 1e9); return g;
}
export function fsTri() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); return g; }
export const FSV = 'in vec3 position; out vec2 v; void main(){ v=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }';
export function tex(t, { repeat = false, mip = true, aniso = 1, srgb = false } = {}) {
  t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = mip; t.anisotropy = aniso; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true; return t;
}
// tileable 3D noise: r = fbm, g = billow, b = fine, a = cells
export function noise3D(N = 48) {
  const d = new Uint8Array(N * N * N * 4); let s = 1234567; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const lat = {}; const L = p => lat[p] || (lat[p] = Float32Array.from({ length: p * p * p }, rnd)); const sm = t => t * t * (3 - 2 * t);
  const vn = (x, y, z, p) => { const a = L(p); const X = x * p, Y = y * p, Z = z * p, i = X | 0, j = Y | 0, k = Z | 0, u = sm(X - i), v = sm(Y - j), w = sm(Z - k), q = (a_, b, c) => a[(a_ % p) + (b % p) * p + (c % p) * p * p]; const m = (A, B, t) => A + (B - A) * t; return m(m(m(q(i, j, k), q(i + 1, j, k), u), m(q(i, j + 1, k), q(i + 1, j + 1, k), u), v), m(m(q(i, j, k + 1), q(i + 1, j, k + 1), u), m(q(i, j + 1, k + 1), q(i + 1, j + 1, k + 1), u), v), w); };
  const pts = Array.from({ length: 60 }, () => [rnd(), rnd(), rnd()]);
  let o = 0; for (let z = 0; z < N; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const a = x / N, b = y / N, c = z / N; const n1 = vn(a, b, c, 4), n2 = vn(a, b, c, 8), n3 = vn(a, b, c, 16), n4 = vn(a, b, c, 24);
    let m = 9; for (const p of pts) { let dx = Math.abs(a - p[0]), dy = Math.abs(b - p[1]), dz = Math.abs(c - p[2]); dx = Math.min(dx, 1 - dx); dy = Math.min(dy, 1 - dy); dz = Math.min(dz, 1 - dz); const q = dx * dx + dy * dy + dz * dz; if (q < m) m = q; }
    d[o++] = 255 * (n1 * .5 + n2 * .28 + n3 * .22); d[o++] = 255 * (Math.abs(n1 * 2 - 1) * .5 + Math.abs(n2 * 2 - 1) * .3 + Math.abs(n3 * 2 - 1) * .2); d[o++] = 255 * (n3 * .5 + n4 * .5); d[o++] = 255 * Math.min(1, Math.sqrt(m) * 3.2); }
  const t = new THREE.Data3DTexture(d, N, N, N); t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.format = THREE.RGBAFormat; t.unpackAlignment = 4; t.needsUpdate = true; return t;
}
