import { THREE, mat, fsTri, FSV } from './gfx.js';
export class Post {
  constructor(R, hf) {
    this.R = R; this.hf = hf; this.scene = new THREE.Scene(); this.cam = new THREE.Camera(); this.q = new THREE.Mesh(fsTri()); this.q.frustumCulled = false; this.scene.add(this.q); const o = { depthTest: false, depthWrite: false };
    this.down = mat(FSV, `in vec2 v; uniform sampler2D t; uniform vec2 px; void main(){ vec3 s=vec3(0.); float w=0.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec3 c=min(texture(t,v+vec2(x,y)*px*1.4).rgb,vec3(14.)); float k=1./(1.+dot(c,vec3(.25))); s+=c*k; w+=k; } s/=w; float l=max(s.r,max(s.g,s.b)); o=vec4(s*smoothstep(.35,1.5,l),1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() } }, o);
    this.fin = mat(FSV, `in vec2 v; uniform sampler2D t,tB,tN; uniform vec2 uRes; uniform vec4 uHz[4]; uniform float uTime,uExp,uCold,uHurt,uFade,uGrain,uAb,uSq; 
vec3 tent(float l){ vec2 p=exp2(l)/vec2(textureSize(tB,0)); vec3 s=vec3(0.); for(int i=0;i<4;i++){ vec2 q=vec2(i<2?-.5:.5,(i%2)==0?-.5:.5); s+=textureLod(tB,v+q*p,l).rgb; } return s*.25; }
vec3 aces(vec3 x){ x=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777)*x; vec3 a=x*(x+.0245786)-.000090537,b=x*(.983729*x+.4329510)+.238081; x=a/b; return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*x,0.,1.); }
void main(){ vec2 u=v; float asp=uRes.y/uRes.x; for(int i=0;i<4;i++){ vec4 h=uHz[i]; if(h.w<.001) continue; vec2 d=(v-h.xy)*vec2(1.,asp)/h.z; float m=exp(-dot(d,d)*1.3)*h.w; vec2 n=textureLod(tN,v*vec2(1.6,.9*asp)+vec2(0.,-uTime*.33),3.6).rg-.5; u+=n*m*vec2(.016,.010); }
 vec2 c=v-.5; float r2=dot(c*vec2(1.,.8),c*vec2(1.,.8)); vec3 s; float ab=.0012+uAb; s.r=texture(t,u+c*r2*ab*6.).r; s.g=texture(t,u).g; s.b=texture(t,u-c*r2*ab*6.).b;
 vec3 b=tent(0.)*.20+tent(1.)*.22+tent(2.)*.22+tent(3.)*.20+tent(4.)*.16; s+=b*.42; s*=uExp;
 s*=vec3(.93,1.,1.15); s=mix(s,s*vec3(.86,1.0,1.16),uCold); s=mix(s,s*vec3(1.25,.72,.55),uHurt*(.25+r2*2.2)); s*=1.-smoothstep(.10,.62,r2)*.72; 
 vec3 k=aces(s*1.55); k=mix(vec3(dot(k,vec3(.3,.59,.11))),k,1.02); k+=vec3(-.004,.001,.007)*(1.-k)*(1.-k); k=pow(max(k,0.),vec3(1./2.2)); float g=fract(sin(dot(gl_FragCoord.xy+fract(uTime)*61.,vec2(12.9898,78.233)))*43758.5453)-.5; k+=g*uGrain; o=vec4(k*uFade,1.); }`, { t: { value: null }, tB: { value: null }, tN: { value: null }, uRes: { value: new THREE.Vector2() }, uHz: { value: [0, 1, 2, 3].map(() => new THREE.Vector4(0, 0, 1, 0)) }, uExp: { value: 1 }, uCold: { value: 0 }, uHurt: { value: 0 }, uFade: { value: 1 }, uGrain: { value: .035 }, uAb: { value: 0 }, uSq: { value: 0 } }, o);
  }
  size(w, h) { this.b?.dispose(); this.b = new THREE.WebGLRenderTarget(Math.max(32, w >> 2), Math.max(32, h >> 2), { ...this.hf, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.fin.uniforms.uRes.value.set(w, h); this.down.uniforms.px.value.set(1 / w, 1 / h); }
  render(src, out = null) { const R = this.R; this.q.material = this.down; this.down.uniforms.t.value = src; R.setRenderTarget(this.b); R.render(this.scene, this.cam); this.q.material = this.fin; this.fin.uniforms.t.value = src; this.fin.uniforms.tB.value = this.b.texture; R.setRenderTarget(out); R.render(this.scene, this.cam); }
}
