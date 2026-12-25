// baked kitchen modules and the counter surface
import { THREE, mat, G, parseMesh } from './gfx.js'; import { ENV, HOT, FOG, BLACKBODY } from './glsl.js'; import { MODULE_LEN } from '../core/config.js'; import { SURFACE, kitchenKeys } from '../assets.js';
export const BAKED_VS = `in vec4 position; in vec4 normal; in vec2 uv; in vec4 prm; out vec3 P; out vec3 N; out vec2 U; out vec4 Q; out vec3 LP;
void main(){ LP=position.xyz*.001; vec4 w=modelMatrix*vec4(LP,1.); P=w.xyz; N=normalize(mat3(modelMatrix)*normal.xyz); U=uv; Q=prm; gl_Position=projectionMatrix*viewMatrix*w; }`;
export const BAKED_FS = `in vec3 P; in vec3 N; in vec2 U; in vec4 Q; in vec3 LP;
uniform sampler2D tMap,tEnv; uniform float uAvg,uClip,uFlick,uTime,uMir; ` + ENV + HOT + FOG;
export const BAKED_BODY = `
 vec3 base=dec(texture(tMap,U).rgb,6.); vec3 n=normalize(N); vec3 V=normalize(uCam-P); if(dot(n,V)<0.) n=-n; vec3 R=reflect(-V,n);
 // parallax-corrected lookup: intersect the kitchen volume, then look back from the capture point
 vec3 bmin=vec3(uMir>0.?-5.4:-9.2,-.02,P.z-13.),bmax=vec3(uMir>0.?9.2:5.4,16.,P.z+13.); vec3 iv=1./(R+vec3(1e-4)); vec3 t1=(bmin-P)*iv,t2=(bmax-P)*iv; vec3 tm=max(t1,t2); float tb=clamp(min(min(tm.x,tm.y),tm.z),0.,30.); float zc=(floor(P.z/24.)+.5)*24.; vec3 D=P+R*tb-vec3(0.,1.3,mix(P.z,zc,.5)); D.x*=uMir;
 vec3 e=env(tEnv,normalize(D),Q.g*mix(1.,.62,Q.r)); float nv=max(dot(n,V),0.); float F=.04+.96*pow(1.-nv,5.)*(1.-Q.g*.75); float occ=mix(.25,1.,sat(lum(base)*7.));
 vec3 bw=mix(base,vec3(lum(base))*vec3(1.06,.98,.90),.42*step(abs(base.r-base.b)/(base.r+.001),.93)); vec3 met=bw*(.13+.97*pow(e/uAvg,vec3(1.12))); vec3 die=base+e*F*occ; vec3 c=mix(die,met,Q.r); c+=hotLight(P,n)*(.05+.25*sat(lum(base)*3.)); `;
const M_FS = BAKED_FS + `void main(){ if(uClip>.5&&P.y<-.004) discard; ` + BAKED_BODY + ` if(Q.b>.5) c=base*uFlick; o=vec4(fog(c,P),1.); }`;
const T_VS = `in vec3 position; out vec3 P; out vec2 U; out vec4 S; void main(){ U=vec2(position.x/9.5+.5,-position.z/24.); vec4 w=modelMatrix*vec4(position,1.); P=w.xyz; S=projectionMatrix*viewMatrix*w; gl_Position=S; }`;
const T_FS = `in vec3 P; in vec2 U; in vec4 S;
uniform sampler2D tEnv,tA,tN,tL,tRefl,tWet,tFrA,tFrN; uniform float uMir,uMetal,uTile,uLite,uTime,uZ0,uFrost,uGlow; uniform vec4 uIce; uniform vec3 uIceT; uniform vec2 uWetS; uniform vec4 uShad[8]; uniform float uSeam;` + ENV + HOT + FOG + `
void main(){
 vec2 w=vec2(P.x,-P.z); vec2 uv=w/uTile; vec3 V=normalize(uCam-P); float dist=length(uCam-P);
 vec3 a=texture(tA,uv).rgb; a*=a*(a*.305306+.682171)+.012522; vec4 nr=texture(tN,uv); vec2 nxy=(nr.xy*2.-1.); float rough=nr.b;
 float mac=texture(tA,uv*.137+.31).g; a*=.72+.55*smoothstep(.2,.75,mac/(.0001+textureLod(tA,vec2(.5),9.).g)*.5);
 // frost creeping in near the freezer
 float fz=0.; if(uFrost>0.){ vec2 fu=w/4.2; vec3 fa=texture(tFrA,fu).rgb; vec4 fn=texture(tFrN,fu); fz=smoothstep(.0,.35,uFrost*1.5*smoothstep(uGlow-26.,uGlow+3.,w.y)-(1.-fa.r)*.9-.12*texture(tFrA,fu*.23).b); fa*=fa; a=mix(a,fa*.8,fz*.85); nxy=mix(nxy,fn.xy*2.-1.,fz*.8); rough=mix(rough,fn.b,fz); }
 float metal=uMetal*(1.-fz);
 // wet trail
 vec2 wu=vec2(P.x/uWetS.x+.5,w.y/uWetS.y); vec3 wt=texture(tWet,wu).rgb; vec2 px=vec2(1.)/vec2(textureSize(tWet,0)); float wx=texture(tWet,wu+vec2(px.x,0.)).r-texture(tWet,wu-vec2(px.x,0.)).r, wy=texture(tWet,wu+vec2(0.,px.y)).r-texture(tWet,wu-vec2(0.,px.y)).r;
 float wet=smoothstep(.10,.38,wt.r+.10*(texture(tN,uv*2.3).b-.4))*step(abs(P.x),2.56)*step(w.y,uIce.y+10.); vec2 wn=-vec2(wx,wy)*1.5; nxy=mix(nxy*.5,wn+nxy*.05,wet); rough=mix(rough,.03,wet); a*=1.-.45*wet*(1.-metal);
 vec3 n=normalize(vec3(nxy.x*.55,1.,-nxy.y*.55));
 vec3 L=dec(texture(tL,vec2(uMir>0.?U.x:1.-U.x,U.y)).rgb,6.)*uLite;
 // contact shadow, light focused through the ice
 vec2 id=vec2(P.x-uIce.x,w.y-uIce.y)/uIce.z; float r2=dot(id,id); float bx=max(max(abs(id.x),abs(id.y)),length(id)*.80); float ao=(1.-.52*exp(-pow(bx*1.72,8.)))*(1.-.58*exp(-pow(max(bx-.30,0.)*2.3,1.4))); vec2 cd=(id-vec2(-.05,.95))*vec2(1.2,.85); float ca=exp(-dot(cd,cd)*2.4); float cn=texture(tWet,wu).g; float caus=ca*(.5+.9*pow(texture(tFrN,id*.13+uTime*.004).b*1.45,5.));
 float sh=1.; for(int i=0;i<8;i++){ vec2 q=(vec2(P.x,w.y)-uShad[i].xy)/max(uShad[i].z,.01); sh*=1.-uShad[i].w*exp(-pow(length(q)*1.02,6.)); sh*=1.-.45*uShad[i].w*exp(-dot(q,q)*.75); }
 vec3 hot=hotLight(P+vec3(0.,.02,0.),n); L=L*ao*sh+hot; L+=uIceT*caus*(.35+lum(L)*2.2)*uIce.w;
 // planar reflection
 vec2 su=S.xy/S.w*.5+.5; float gloss=1.-rough; vec2 off=vec2(n.x,-n.z)*(.16+.22*wet)/(1.+dist*.05); float lod=clamp(rough*7.-.2,0.,5.); 
 vec3 rf=vec3(0.); float st=.0025*(1.+lod*lod*.9); for(int i=0;i<4;i++){ float k=float(i)-1.5; rf+=textureLod(tRefl,su+off+vec2(k*st*.6*(fract(k*.5)>.5?1.:-1.),k*st*1.6),lod).rgb; } rf*=.25;
 vec3 R=reflect(-V,n); float nv=max(V.y,0.02); float F=.055+.945*pow(1.-nv,4.2); F*=mix(1.15,.5,smoothstep(.2,.7,rough));
 vec3 c; vec3 dif=a*L; float sao=mix(1.,ao,.6)*mix(1.,sh,.5);
 c=mix(dif+rf*F*sao, a*L*.17+rf*a*(.95+F*.5)*sao, metal); c+=rf*wet*(.17+.8*F)*sao; c+=vec3(1.,.8,.6)*wet*pow(sat(length(wn)*1.6),2.)*lum(L)*.10; { vec3 ev=env(tEnv,vec3(R.x*uMir,R.yz),.02); c+=ev*wet*(.03+.5*F)*sao; }
 c+=vec3(.55,.75,.9)*wt.b*(.03+L*.25)*(.4+.6*texture(tN,uv*3.1).b);
 c*=1.-.75*uSeam*(1.-smoothstep(.02,.05,min(U.y,1.-U.y)*24.));
 o=vec4(fog(c,P),1.); }`;
const COAT = { wood: [0, 4.8, 1], steel: [1, 6.4, 1], stone: [0, 6.4, 1], marble: [0, 5.4, .62], lacquer: [0, 4.8, 1.5], frost: [0, 4.2, 1] };   // metal, tile size, light gain
/** Mood of each kitchen: fog colour near and towards the vanishing point, exposure, colour of the light streaks on the ice. */
export const LOOK = {
  A: { a: [.013, .0085, .006], b: [.150, .076, .034], exp: 1, line: [1, .74, .46] }, B: { a: [.012, .0085, .007], b: [.150, .070, .032], exp: 1, line: [1, .74, .46] }, C: { a: [.010, .0085, .008], b: [.135, .080, .042], exp: 1.05, line: [1, .78, .50] },
  D: { a: [.040, .026, .022], b: [.340, .200, .150], exp: .80, line: [1, .86, .72] }, E: { a: [.010, .007, .020], b: [.130, .036, .120], exp: 1.12, line: [1, .36, .62] }, F: { a: [.013, .0085, .006], b: [.150, .076, .034], exp: 1, line: [1, .74, .46] } };
const SLOTS = 7;
export class World {
  constructor(A) {
    this.A = A; this.group = new THREE.Group(); this.sky = new THREE.Mesh(new THREE.SphereGeometry(180, 24, 16), mat(`in vec3 position; uniform vec3 uCamO; out vec3 P; void main(){ P=position+uCamO; gl_Position=projectionMatrix*viewMatrix*vec4(P,1.); }`, `in vec3 P; ` + FOG + `void main(){ o=vec4(fog(vec3(0.),P),1.); }`, { uCamO: { value: new THREE.Vector3() } }, { side: THREE.BackSide, depthWrite: false })); this.sky.frustumCulled = false; this.sky.renderOrder = -10; this.group.add(this.sky);
    this.tg = new THREE.PlaneGeometry(9.5, MODULE_LEN, 1, 12); this.tg.rotateX(-Math.PI / 2); this.tg.translate(0, 0, -MODULE_LEN / 2); this.geo = {}; this.mats = {};
    this.trackU = { tRefl: { value: null }, tWet: { value: null }, uIce: { value: new THREE.Vector4(0, 0, 1, 1) }, uIceT: { value: new THREE.Vector3(.8, 1, 1.1) }, uWetS: { value: new THREE.Vector2(5.4, 27) }, uShad: { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, -99, 1, 0)) }, uGlow: { value: 1e6 }, tFrA: { value: A.tex.frost_a }, tFrN: { value: A.tex.frost_n } };
    this.mods = Array.from({ length: SLOTS }, () => { const m = new THREE.Mesh(), t = new THREE.Mesh(this.tg); for (const o of [m, t]) { o.frustumCulled = false; o.visible = false; this.group.add(o); } return { m, t, i: null }; });
  }
  setCourse(c) { this.course = c; this.trackU.uGlow.value = Math.min(1e6, c.door); for (const q of this.mods) { q.i = null; q.m.visible = q.t.visible = false; } }
  geometry(n) { return this.geo[n] ||= parseMesh(this.A.bin[n]); }
  material(key, frost) { // key: module name with an optional '-' for the mirrored version
    const id = key + (frost ? '*' : ''); if (this.mats[id]) return this.mats[id]; const A = this.A, n = key.slice(0, 2).replace('-', ''), mir = key.endsWith('-') ? -1 : 1, s = SURFACE[n[0]], q = COAT[s];
    return this.mats[id] = { n, mir, m: mat(BAKED_VS, M_FS, { tMap: { value: A.tex[n] }, tEnv: { value: A.tex[n + '_e'] }, uAvg: { value: Math.max(.03, A.meta[n].avg) }, uMir: { value: mir } }, { side: THREE.DoubleSide }),
      t: mat(T_VS, T_FS, { ...this.trackU, tA: { value: A.tex[s + '_a'] }, tN: { value: A.tex[s + '_n'] }, tL: { value: A.tex[n + '_t'] }, tEnv: { value: A.tex[n + '_e'] }, uMir: { value: mir }, uMetal: { value: q[0] }, uTile: { value: q[1] }, uLite: { value: q[2] }, uFrost: { value: frost ? 1 : 0 }, uSeam: { value: .22 } }) };
  }
  /** Frees the textures, meshes and materials of a kitchen that is no longer needed. */
  drop(k) { const A = this.A; for (const id of Object.keys(this.mats)) if (id[0] === k) { this.mats[id].m.dispose(); this.mats[id].t.dispose(); delete this.mats[id]; } for (const n of [k + '1', k + '2']) { this.geo[n]?.dispose(); delete this.geo[n]; delete A.bin[n]; } for (const t of kitchenKeys(k)) { A.tex[t]?.dispose(); A.tex[t]?.source?.data?.close?.(); delete A.tex[t]; } delete A.ready[k]; for (const q of this.mods) q.i = null; }
  assign(q, i) { const c = this.course, key = c.module(i), M = this.material(key, i >= c.last - 1); q.i = i; q.n = M.n; q.m.geometry = this.geometry(M.n); q.m.material = M.m; q.t.material = M.t; q.m.scale.x = M.mir; q.m.position.z = q.t.position.z = -i * MODULE_LEN; }
  // only the modules in view exist; further ones are swallowed by fog
  update(d, reflecting) {
    this.sky.material.uniforms.uCamO.value.set(0, 1.5, -d); const c = this.course, lo = Math.max(-1, Math.floor((d - 8) / MODULE_LEN)), hi = Math.min(c.last, Math.floor((d + 100) / MODULE_LEN)); for (const q of this.mods) q.on = false;
    for (let i = lo; i <= hi; i++) { const q = this.mods[(i + SLOTS) % SLOTS]; if (q.i !== i) this.assign(q, i); q.on = true; q.z0 = i * MODULE_LEN; } for (const q of this.mods) { q.m.visible = q.on && !(reflecting && q.z0 > d + 60); q.t.visible = q.on && !reflecting; }
  }
  envAt(d) { const c = this.course; return c.module(Math.min(c.last, Math.max(-1, Math.floor(d / MODULE_LEN)))).slice(0, 2).replace('-', ''); }
}
