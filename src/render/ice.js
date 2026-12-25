// the hero: a melting block of ice. Geometry is a cube-sphere morphed in the vertex shader, shading ray-traces the
// inside analytically (entry refraction -> cloudy core, bubbles, fracture planes -> exit refraction -> scene behind).
import { THREE, mat, parseMesh } from './gfx.js'; import { ENV, HOT, FOG } from './glsl.js'; import { BAKED_VS, BAKED_FS, BAKED_BODY } from './world.js';
const SHAPE = /* glsl */`
uniform float uMelt,uSize,uPud,uTime,uSeed,uWob; uniform vec4 uBite[4]; uniform mediump sampler3D tNoise; uniform vec3 uSkew;
vec3 ext(){ float h=mix(1.,.80,uMelt)*(1.-uPud*.93); float w=1.+uPud*1.25; return vec3(.5*w,.5*h,.5*w)*uSize; }
vec3 shape(vec3 c){
  float k=mix(.17,.80,pow(uMelt,.75)); k=mix(k,1.,uPud); vec3 q=clamp(c,-(1.-k),1.-k); vec3 p=q+k*normalize(c-q);
  vec3 nz=textureLod(tNoise,p*.21+uSeed,0.).rgb-.5; vec3 n2=textureLod(tNoise,p*.52+uSeed*2.3,0.).rgb-.5;
  vec3 dir=normalize(p); p+=dir*(nz.r*mix(.10,.62,uMelt)+n2.g*mix(.03,.16,uMelt))*(1.-uPud*.7);
  float h=p.y*.5+.5; float foot=1.+uMelt*.30*(1.-h)*(1.-h)-uMelt*.16*h; p.xz*=foot; p.x+=uMelt*.12*sin(h*3.+uSeed*9.)*h; p.z+=uMelt*.10*cos(h*4.+uSeed*5.)*h;
  for(int i=0;i<4;i++){ vec3 d=p-uBite[i].xyz; float r=uBite[i].w; if(r>.01){ float l=length(d); float a=smoothstep(r,r*.2,l); p-=uBite[i].xyz*a*r*.75; } }
  p.y=max(p.y,-1.); p*=ext(); p.y+=ext().y; p.xz+=uSkew.xz*p.y*p.y/uSize; p.xz+=vec2(sin(p.y*7.+uTime*19.),cos(p.y*6.+uTime*17.))*uWob*p.y; return p; }
`;
const VS = 'precision highp sampler3D;in vec3 position; in vec3 tanA; in vec3 tanB; out vec3 P; out vec3 N; out vec3 LP; out vec4 S;' + SHAPE + `
void main(){ vec3 a=shape(position),b=shape(position+tanA*.03),c=shape(position+tanB*.03); vec3 n=normalize(cross(b-a,c-a)); LP=a; vec4 w=modelMatrix*vec4(a,1.); P=w.xyz; N=mat3(modelMatrix)*n; S=projectionMatrix*viewMatrix*w; gl_Position=S; }`;
const FS = 'uniform float uClip;in vec3 P; in vec3 N; in vec3 LP; in vec4 S; uniform mat4 viewMatrix,projectionMatrix,modelMatrix; uniform sampler2D tScene,tEnvA,tEnvB; uniform float uEnvK,uAvg,uFrost,uCrack,uSimple; uniform vec4 uCr[7]; uniform float uHeat,uLine,uCoreOn; uniform vec3 uLineC,uTint,uCoreC,uCoreX,uCoreY; uniform float uCoreE; uniform sampler2D tCore;' + SHAPE.replace(/vec3 shape[\s\S]*/, '') + ENV + HOT + FOG + /* glsl */`
vec3 E(vec3 d,float r){ return mix(env(tEnvA,d,r),env(tEnvB,d,r),uEnvK); }
vec3 behind(vec3 p,vec3 d,float lod){   // where does the refracted ray land? counter plane or far scene, read from the opaque pass
  float t=d.y<-.02?min(-p.y/d.y,30.):30.; vec3 h=p+d*max(t,0.); vec4 c=projectionMatrix*viewMatrix*vec4(h,1.); vec2 u=c.xy/max(c.w,.01)*.5+.5;
  float inb=c.w>.1?smoothstep(0.,.06,min(min(u.x,1.-u.x),min(u.y,1.-u.y))):0.; vec3 s=textureLod(tScene,clamp(u,.002,.998),lod).rgb; return mix(E(d,.12)*.8,s,inb); }
// crisp streaks of the shelf LEDs and lamp bulbs that the soft environment map cannot hold
vec3 lines(vec3 p,vec3 r){ float s=0.; for(int i=0;i<2;i++){ float X=i==0?-4.13:4.13; float t=(X-p.x)/r.x; if(t>0.&&t<26.){ float y=p.y+r.y*t; s+=smoothstep(.16,.03,abs(y-4.0))*.8+smoothstep(.16,.03,abs(y-7.3))*.5; } } float tl=(7.5-p.y)/max(r.y,.001); vec2 q=p.xz+r.xz*tl; float k=floor((-q.y)/12.)*12.+6.; for(int i=0;i<2;i++){ vec2 c=vec2(i==0?-1.3:1.3,-k); s+=smoothstep(1.05,.75,length(q-c))*.55*step(0.,r.y); } return uLineC*s*uLine; }
float gg(vec3 n,vec3 h,float r){ float a=r*r,d=max(dot(n,h),0.); d=d*d*(a*a-1.)+1.; return a*a/(PI*d*d); }
void main(){
 if(uClip>.5&&P.y<0.) discard; vec3 V=normalize(uCam-P), n=normalize(N),n0=n; mat3 M=mat3(modelMatrix); vec3 lp=LP/uSize;
 // running melt water: fine ripples sliding down
 vec3 rp=lp*1.15; rp.y+=uTime*.10; vec3 rn=texture(tNoise,rp).rgb; vec3 r2=texture(tNoise,lp*2.9+vec3(0.,uTime*.16,0.)).rgb; vec3 bump=(rn.rbg-.5)*mix(.13,.34,uMelt)+(r2.brg-.5)*mix(.07,.16,uMelt)*(1.-uFrost*.4); n=normalize(n+M*bump*(1.-.92*uPud)); if(dot(n,V)<.02) n=normalize(n+V*(.04-dot(n,V)));
 float nv=max(dot(n,V),0.); float F=.045+.955*pow(1.-nv,4.5);
 vec3 R=reflect(-V,n); vec3 refl=min(E(R,.03+uFrost*.25)*1.5,vec3(3.2))+lines(P,R)*3.2;
 vec3 spec=vec3(0.); for(int i=0;i<NH;i++){ vec3 L=uHot[i].xyz-P; float d2=dot(L,L); vec3 h=normalize(normalize(L)+V); spec+=uHotC[i]*gg(n,h,.16)*.05/(1.+d2/(uHot[i].w*uHot[i].w)); }
 if(uSimple>.5){ vec3 d=refract(-V,n,.76); vec3 c=mix(E(d,.2)*vec3(.80,.94,1.),vec3(.7,.85,.95)*E(vec3(0.,1.,0.),1.),.35); o=vec4(fog(mix(c,refl,F)+spec,P),1.); return; }
 // --- inside, in object space
 vec3 di=normalize(transpose(M)*refract(-V,n,1./1.31)); vec3 e=ext(); vec3 po=LP-vec3(0.,e.y,0.);
 vec3 inv=1./(di+sign(di)*1e-4); vec3 t2=(sign(di)*e*.98-po)*inv; float tx=max(min(min(t2.x,t2.y),t2.z),.02*uSize); vec3 xb=po+di*tx; vec3 q=xb/e; vec3 an=pow(abs(q),vec3(mix(14.,3.,uMelt)))*sign(q); vec3 xn=normalize(an+.0001); xn=normalize(xn+(texture(tNoise,xb/uSize*.55+uSeed).rgb-.5)*mix(.28,.95,uMelt));
 // march the core
 float cl=0.,bub=0.; vec3 tr=vec3(1.); const int ST=9; float ds=tx/float(ST); float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.23)))*43758.5); 
 for(int i=0;i<ST;i++){ vec3 s=(po+di*ds*(float(i)+j))/uSize; vec4 nz=texture(tNoise,s*vec3(.62,.34,.62)+uSeed); float core=exp(-dot(s*vec3(1.,.72,1.),s*vec3(1.,.72,1.))*mix(13.,20.,uMelt)); cl+=smoothstep(.53,.70,nz.r*.8+nz.b*.2+.13*core)*core*2.6+uFrost*.06; vec4 b=texture(tNoise,s*vec3(1.9,.62,1.9)+uSeed*1.7); bub+=smoothstep(.17,.06,b.a)*(core+.25)*.9; }
 cl*=ds/uSize; bub*=ds/uSize*(1.-uPud); cl*=1.-uPud;
 vec3 amb0=vec3(.80,1.,1.18)*lum(E(vec3(0.,1.,0.),1.))*1.3;
 // fracture planes: thin, wavy, catch light like foil
 vec3 crack=vec3(0.); float cs=0.,ka=0.; vec3 dc=normalize(transpose(M)*refract(-V,normalize(mix(n0,n,.12)),1./1.31)); for(int i=0;i<7;i++){ float a=uCr[i].w; float on=sat(uCrack*5.6-float(i)); if(on<=0.) continue; vec3 pn=normalize(uCr[i].xyz); vec3 nq=texture(tNoise,(po+dc*tx*.4)/uSize*.35+float(i)*.37).rgb-.5; vec3 pn2=normalize(pn+nq*.5); float dn=dot(dc,pn2); float tt=(a*uSize-dot(po,pn2))/(abs(dn)<.03?.03:dn); if(tt>0.&&tt<tx){ vec3 hp=(po+dc*tt)/uSize; float m=texture(tNoise,hp*1.35+float(i)*.31).r; float edge=smoothstep(.40+.16*on,.34+.16*on,m*(.55+1.0*length(hp))); float fe=texture(tNoise,hp*4.1).b; float st=edge*(.25+.75*smoothstep(.35,.75,fe)); vec3 rr=reflect(dc,normalize(pn2+(texture(tNoise,hp*2.3).rgb-.5)*.8)); vec3 wr=M*rr; crack+=(E(wr,.10)*1.2+amb0*.45)*st; cs+=st*.42; { float rimc=smoothstep(.45,.0,abs(edge-.5)); crack+=amb0*rimc*.9; cs+=rimc*.30; } } }
 cs=min(cs,.58);
 // exit, slight dispersion
 vec3 xw=(modelMatrix*vec4(xb+vec3(0.,e.y,0.),1.)).xyz; vec3 dw=M*di, nw=-(M*xn); float lod=.4+uFrost*3.; vec3 thr;
 vec3 dr=refract(dw,nw,1.29),dg=refract(dw,nw,1.31),db=refract(dw,nw,1.335); vec3 tir=E(reflect(dw,nw),.08)*1.25+lines(xw,reflect(dw,nw))*1.1;
 thr.r=dot(dr,dr)>.1?behind(xw,dr,lod).r:tir.r; thr.g=dot(dg,dg)>.1?behind(xw,dg,lod).g:tir.g; thr.b=dot(db,db)>.1?behind(xw,db,lod).b:tir.b;
 float len=tx/1.22; vec3 ab=exp(-len*vec3(.72,.20,.08))*mix(vec3(1.),uTint,1.-exp(-len*2.2)); vec3 up=E(vec3(0.,1.,0.),1.), sd=E(-V*vec3(1.,0.,1.)+vec3(0.,.2,0.),1.); vec3 hot=hotLight(P,n); vec3 amb=(up*.62+sd*.5+vec3(uAvg)*.55+hot*1.1)*vec3(.80,.97,1.12); amb/=1.+lum(amb)*1.1; amb=mix(amb,lum(amb)*vec3(.74,1.0,1.22)*1.12,.72);
 float mk=1.-exp(-cl*5.); vec3 c=thr*ab*1.18;
 // the thing frozen inside: drawn on its own by an orthographic camera, looked up where the refracted ray passes the centre
 if(uCoreOn>.5){ float tc=dot(uCoreC-P,dw); vec3 h=P+dw*max(tc,0.)-uCoreC; h+=M*((texture(tNoise,xb/uSize*.8+uSeed).rgb-.5)*.05*uSize); vec2 cu=vec2(dot(h,uCoreX),dot(h,uCoreY))/uCoreE*.5+.5; vec4 k=texture(tCore,clamp(cu,0.,1.))*step(0.,tc); vec3 kc=k.rgb/max(k.a,.001); kc=max(mix(vec3(lum(kc)),kc,1.28),0.); c=mix(c,kc*(ab*.35+.65)*(1.+.5*lum(amb)),clamp(k.a,0.,1.)*.96); ka=clamp(k.a,0.,1.); mk*=1.-.8*ka; bub*=1.-.85*ka; cs*=1.-.72*ka; }
 c=mix(c,amb*mix(vec3(1.),uTint,.5)*1.8,mk*.34); c+=amb*bub*1.5; vec3 al=abs(po/e); float s2=max(min(al.x,max(al.y,al.z)),min(al.y,al.z)); float edge=smoothstep(.74,.99,s2)*(.4+.9*texture(tNoise,lp*2.3).b); c+=amb*edge*mix(.70,.14,uMelt); c=mix(c,crack*vec3(.9,1.,1.06)*1.2+amb*.22,cs);
 c+=hot*vec3(.75,.8,.85)*.22*(1.-ab);                      // glow soaking into the block
 float rim=pow(1.-nv,2.2); c+=amb*rim*.13; 
 float fr=uFrost*smoothstep(.25,.7,texture(tNoise,lp*1.9).r+.25*rim); c=mix(c,amb*1.25,fr*.75);
 c=mix(c,refl,F)+spec*(1.-fr); o=vec4(fog(c,P),1.); }`;
function cubeSphere(n) {
  const p = [], ta = [], tb = [], ix = []; const F = [[[1, 0, 0], [0, 0, -1], [0, 1, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[0, 1, 0], [1, 0, 0], [0, 0, -1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [-1, 0, 0], [0, 1, 0]]];
  const w = t => { const s = Math.sign(t), a = Math.abs(t); return s * (1 - Math.pow(1 - a, 1.55)); };       // denser near edges
  for (const [f, u, v] of F) { const b = p.length / 3; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const a = w(i / n * 2 - 1), c = w(j / n * 2 - 1); for (let k = 0; k < 3; k++) p.push(f[k] + u[k] * a + v[k] * c); ta.push(...u); tb.push(...v); if (i < n && j < n) { const q = b + j * (n + 1) + i; ix.push(q, q + 1, q + n + 2, q, q + n + 2, q + n + 1); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p), 3)); g.setAttribute('tanA', new THREE.BufferAttribute(new Float32Array(ta), 3)); g.setAttribute('tanB', new THREE.BufferAttribute(new Float32Array(tb), 3)); g.setIndex(ix); return g;
}
export class Ice {
  constructor(A, noise) {
    const u = this.u = { uMelt: { value: 0 }, uSize: { value: 1.2 }, uPud: { value: 0 }, uSeed: { value: .37 }, uWob: { value: 0 }, uBite: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) }, tNoise: { value: noise }, uSkew: { value: new THREE.Vector3() }, tScene: { value: null }, tEnvA: { value: null }, tEnvB: { value: null }, uEnvK: { value: 0 }, uAvg: { value: .1 }, uFrost: { value: 0 }, uCrack: { value: .15 }, uSimple: { value: 0 }, uHeat: { value: 0 }, uLine: { value: 1 }, uLineC: { value: new THREE.Vector3(1, .74, .46) }, uTint: { value: new THREE.Vector3(1, 1, 1) }, uCoreOn: { value: 0 }, uCoreC: { value: new THREE.Vector3() }, uCoreX: { value: new THREE.Vector3(1, 0, 0) }, uCoreY: { value: new THREE.Vector3(0, 1, 0) }, uCoreE: { value: 1 }, tCore: { value: null }, uCr: { value: [[.8, .3, .4, .05], [-.5, .5, .8, -.12], [.2, .9, -.35, .14], [-.9, .1, .3, .2], [.4, -.4, .9, -.2], [.1, .7, .7, -.05], [.7, -.6, -.2, .1]].map(a => new THREE.Vector4(...a)) } };
    this.mesh = new THREE.Mesh(cubeSphere(26), mat(VS, FS, u, { side: THREE.DoubleSide })); this.mesh.frustumCulled = false; this.nb = 0;
  }
  // ---- the frozen object. It is drawn into a small target of its own, and into the scene once the ice is gone.
  initCore(A, envU, hf) {
    this.A = A; this.geoC = {}; this.rt = new THREE.WebGLRenderTarget(288, 288, { ...hf, minFilter: THREE.LinearFilter }); this.u.tCore.value = this.rt.texture; this.scene = new THREE.Scene(); this.ortho = new THREE.OrthographicCamera(-1, 1, 1, -1, .05, 8);
    this.coreMat = mat(BAKED_VS, BAKED_FS + `uniform float uGain; void main(){ ` + BAKED_BODY + ` c=mix(die,base*.35+met*.65,Q.r); if(Q.b>.5) c=base*1.25; else c=c*uGain+hotLight(P,n)*base*.5; o=vec4(c,1.); }`, { tMap: { value: A.tex.Q }, tEnv: envU, uAvg: this.u.uAvg, uMir: { value: 1 }, uGain: { value: 1.6 } }, { side: THREE.DoubleSide });
    this.core = new THREE.Mesh(undefined, this.coreMat); this.core.frustumCulled = false; this.core.visible = false; this.scene.add(this.core); this.inside = null;
  }
  setInside(name, tint) { this.inside = name || null; this.u.uTint.value.set(...(tint || [1, 1, 1])); if (name) this.core.geometry = this.geoC[name] ||= parseMesh(this.A.bin['p_i_' + name]); this.u.uCoreOn.value = 0; }
  /** Size and place of the object for this frame; free: the ice has melted around it. */
  placeCore(s, free, time, spin) { if (!this.inside) { this.core.visible = false; return; } const I = this.mesh, k = this.coreS = free ? Math.max(.62, this.coreS || .62) : Math.max(.50, s * .86); this.core.visible = true; this.core.scale.setScalar(k); this.core.position.set(I.position.x, I.position.y + (free ? .40 * k : Math.max(.40 * k, s * .47)), I.position.z); this.core.rotation.set(0, I.rotation.y + spin, free ? 0 : Math.sin(time * .8) * .06); }
  renderCore(R, cam) {
    const on = this.inside && this.mesh.visible; this.u.uCoreOn.value = on ? 1 : 0; if (!on) return; const c = this.core.position, o = this.ortho, e = this.core.scale.x * .52, u = this.u; o.left = o.bottom = -e; o.right = o.top = e; o.updateProjectionMatrix(); o.position.copy(cam.position).sub(c).normalize().multiplyScalar(3).add(c); o.up.set(0, 1, 0); o.lookAt(c); o.updateMatrixWorld(); u.uCoreC.value.copy(c); u.uCoreE.value = e; u.uCoreX.value.setFromMatrixColumn(o.matrixWorld, 0); u.uCoreY.value.setFromMatrixColumn(o.matrixWorld, 1);
    const old = this.core.parent; this.scene.add(this.core); R.setRenderTarget(this.rt); R.setClearColor(0, 0); R.clear(); R.render(this.scene, o); if (old && old !== this.scene) old.add(this.core); R.setClearColor(0x050302, 1);
  }
  bite(x, y, z, r) { this.u.uBite.value[this.nb++ % 4].set(x, y, z, r); }
  reset(seed) { for (const b of this.u.uBite.value) b.set(0, 0, 0, 0); this.nb = 0; this.u.uSeed.value = .1 + (seed % 97) / 97; this.u.uCrack.value = .16; this.u.uPud.value = 0; this.u.uFrost.value = .12; }
}
