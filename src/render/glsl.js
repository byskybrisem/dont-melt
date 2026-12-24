// shared shader chunks. All baked data is linear HDR stored as (v/M)^(1/2.4).
export const COMMON = /* glsl */`
precision highp float; precision highp sampler3D;
#define PI 3.14159265
vec3 dec(vec3 c,float M){ return pow(c,vec3(2.4))*M; }
float sat(float x){ return clamp(x,0.,1.); }
float lum(vec3 c){ return dot(c,vec3(.3,.59,.11)); }
`;
// equirect environment, 6 roughness rows stacked vertically (row 0 on top of the image)
export const ENV = /* glsl */`
vec3 envRow(sampler2D t,vec2 uv,float row){ float v=(clamp(1.-uv.y,.006,.994)+row)/6.; return dec(textureLod(t,vec2(uv.x,1.-v),0.).rgb,16.); }
vec3 env(sampler2D t,vec3 d,float rough){ vec2 uv=vec2(atan(d.x,-d.z)/(2.*PI)+.5, asin(clamp(d.y,-1.,1.))/PI+.5); float r=clamp(rough*1.9,0.,1.)*5.; float i=floor(r); return mix(envRow(t,uv,i),envRow(t,uv,min(i+1.,5.)),r-i); }
`;
export const HOT = /* glsl */`
#define NH 6
uniform vec4 uHot[NH]; uniform vec3 uHotC[NH];
vec3 hotLight(vec3 P,vec3 N){ vec3 s=vec3(0.); for(int i=0;i<NH;i++){ vec3 L=uHot[i].xyz-P; float d2=dot(L,L),r=uHot[i].w; float a=1./(1.+d2/(r*r)); s+=uHotC[i]*a*a*(.35+.65*max(dot(N,L)/sqrt(d2+.05),0.)); } return s; }
`;
export const FOG = /* glsl */`
uniform vec3 uFogA,uFogB; uniform float uFogD; uniform vec3 uCam; uniform vec4 uSeen;
// steam between the camera and the ice thins out, so the player always sees where they are
float seeIce(vec3 P){ vec3 a=uSeen.xyz-uCam; float D=length(a); a/=D; vec3 q=P-uCam; float t=dot(q,a); float r=length(q-a*t)*D/max(t,.4); return 1.-uSeen.w*.86*smoothstep(2.3,.7,r)*smoothstep(D-.3,D-1.5,t); }
vec3 fog(vec3 c,vec3 P){ vec3 v=P-uCam; float d=length(v); float f=1.-exp(-pow(d*uFogD,1.7)); vec3 dir=v/d; float g=exp(-14.*dot(vec2(dir.x,dir.y-.015),vec2(dir.x,(dir.y-.015)*1.6))); return mix(c,mix(uFogA,uFogB,g),f); }
`;
export const BLACKBODY = /* glsl */`
vec3 ember(float t){ t=clamp(t,0.,1.3); return vec3(2.6*smoothstep(.12,.75,t)+1.8*smoothstep(.7,1.2,t), 1.05*pow(max(t-.22,0.),1.7), .30*pow(max(t-.5,0.),2.2)); }
`;
