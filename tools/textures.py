# original tileable surface textures (albedo + normal/roughness), spectral noise, no external sources
import numpy as np, sys, os
from PIL import Image
N=1024; OUT=sys.argv[1]; rs=np.random.RandomState(7)
fx=np.fft.fftfreq(N)*N; FX,FY=np.meshgrid(fx,fx)
def noise(beta=2.0, ax=1.0, ay=1.0, lo=1, hi=N, seed=None):
    r=np.random.RandomState(seed) if seed is not None else rs
    f=np.sqrt((FX*ax)**2+(FY*ay)**2); f[0,0]=1; a=f**(-beta/2)*(f>=lo)*(f<=hi); a[0,0]=0
    n=np.fft.ifft2(np.fft.fft2(r.randn(N,N))*a).real; return (n-n.mean())/n.std()
def warp(img,dx,dy):
    y,x=np.mgrid[0:N,0:N].astype(float); x=(x+dx)%N; y=(y+dy)%N; x0=x.astype(int);y0=y.astype(int);fx_=x-x0;fy_=y-y0;x1=(x0+1)%N;y1=(y0+1)%N
    g=lambda a,b:img[a,b]
    if img.ndim==3: fx_=fx_[...,None]; fy_=fy_[...,None]
    return (g(y0,x0)*(1-fx_)+g(y0,x1)*fx_)*(1-fy_)+(g(y1,x0)*(1-fx_)+g(y1,x1)*fx_)*fy_
def normal(h,s):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s; l=np.sqrt(dx*dx+dy*dy+1); return -dx/l,-dy/l
def save(name,alb,h,rough,ns):
    alb=np.clip(alb,0,1); Image.fromarray((np.where(alb<=.0031308,alb*12.92,1.055*alb**(1/2.4)-.055)*255+.5).astype(np.uint8)).save(f'{OUT}/{name}_a.jpg',quality=88)
    nx,ny=normal(h,ns); Image.fromarray((np.clip(np.stack([nx*.5+.5,ny*.5+.5,rough],-1),0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/{name}_n.jpg',quality=90)
y,x=np.mgrid[0:N,0:N]; S=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
# --- butcher block: 10 staves across, random end joints, run along y
k=10; w=N/k; sx=(x/w).astype(int); u=(x/w)%1; tone=np.zeros((N,N)); off=np.zeros((N,N)); jd=np.full((N,N),99.)
grain=noise(1.9,.045,1); fine=noise(1.2,.02,1,lo=4); rings=noise(2.6,.09,1)
gx=np.zeros((N,N),int)
for i in range(k):
    m=sx==i; cuts=np.sort((rs.uniform(0,N)+np.array([0,.37+rs.uniform(-.1,.1),.70+rs.uniform(-.07,.07)])*N)%N); idx=np.searchsorted(cuts,y[m][()].astype(float))%3; tone[m]=rs.uniform(-1,1,3)[idx]; gx[m]=rs.randint(0,N,3)[idx]
    d=np.min(np.stack([np.abs((y-c+N/2)%N-N/2) for c in cuts]),0); jd[m]=d[m]
sh=(x+gx)%N; sy=(y+gx*3)%N; g=grain[sy,sh]; f=fine[sy,sh]; r=rings[sy,sh]
band=.5+.5*np.sin(r*5.5+g*.6); seam=np.minimum(np.minimum(u,1-u)*w,jd); sm=S(.4,2.6,seam)
A=np.array([.30,.150,.066]); B=np.array([.105,.044,.017]); C=np.array([.42,.235,.115])
t=np.clip(.42+.20*tone+.10*g+.22*(band-.5),0,1)[...,None]; alb=B*(1-t)+A*t; q=S(.6,1.0,t[...,0])[...,None]; alb=alb*(1-q)+C*q
pores=S(1.1,2.2,f); alb*=(1-.45*pores)[...,None]; alb*=(.28+.72*sm)[...,None]
cut=np.zeros((N,N))
for _ in range(150):        # knife marks
    a=rs.uniform(-.5,.5)+(rs.rand()<.25)*1.57; L=rs.uniform(40,260); cx,cy=rs.uniform(0,N,2); n=int(L*2); s=np.linspace(-.5,.5,n); px=((cx+s*L*np.cos(a))%N).astype(int); py=((cy+s*L*np.sin(a)+s*s*rs.uniform(-12,12))%N).astype(int); cut[py,px]=np.maximum(cut[py,px],rs.uniform(.3,1)*(1-4*s*s))
cb=(cut+np.roll(cut,1,0)+np.roll(cut,1,1))/2; alb*=(1-.28*np.clip(cb,0,1))[...,None]
stain=S(.5,1.8,noise(2.6)); alb*=(1-.22*stain)[...,None]; wear=noise(2.2)
save('wood',alb,sm*1.4+g*.10-pores*.35-cb*.8+wear*.12,np.clip(.34+.10*wear*.5+.12*pores+.1*stain+.25*(1-sm)+.03*f,.12,.8),.9)
# --- brushed, well used steel
br=noise(.7,.012,1,lo=.2); br2=noise(.4,.004,1,lo=.5); cl=noise(2.5); sc=np.zeros((N,N))
for _ in range(260):
    a=rs.normal(0,1)*.9+1.57*(rs.rand()<.5); L=rs.uniform(20,300); cx,cy=rs.uniform(0,N,2); n=int(L*2); s=np.linspace(-.5,.5,n); k2=rs.uniform(-60,60); px=((cx+s*L*np.cos(a)+s*s*k2)%N).astype(int); py=((cy+s*L*np.sin(a)-s*s*k2)%N).astype(int); sc[py,px]=np.maximum(sc[py,px],rs.uniform(.15,1)*(1-4*s*s))
alb=np.array([.50,.485,.465])*(1+.05*br+.05*br2+.05*cl)[...,None]; blot=S(.7,2.0,noise(2.3)); alb*=(1-.30*blot)[...,None]*np.array([1,.97,.92]); alb+=.10*sc[...,None]
save('steel',alb,br*.28+br2*.22-sc*.5+cl*.05,np.clip(.30+.055*br+.05*cl+.12*blot-.05*sc,.1,.7),.5)
# --- dark honed soapstone with veins
b=noise(2.4); m=noise(1.5); v=noise(4.2,lo=2); v2=noise(4.0,lo=3,seed=5); sp=noise(.3,lo=120)
vein=np.exp(-(np.abs(warp(v,b*22,m*18))/.045)**1.0)*S(-.8,.6,b)+.5*np.exp(-(np.abs(warp(v2,m*14,b*14))/.05))*S(-.5,1.0,noise(2.4,seed=9))
base=np.array([.030,.032,.034])*(1+.22*b+.14*m+.10*sp)[...,None]; alb=base*(1-vein[...,None])+np.array([.30,.285,.26])*vein[...,None]; fleck=S(2.3,3.2,sp); alb+=.10*fleck[...,None]
save('stone',alb,m*.10+sp*.05-vein*.12,np.clip(.20+.06*m+.05*b+.10*vein+.05*sp,.06,.6),.5)
# --- frost: crystals over pale steel
c1=noise(1.7); c2=noise(1.0,lo=20); fe=np.abs(warp(noise(3.6,lo=5),c1*20,c2*5)); cr=np.exp(-fe/.12); alb=(np.array([.50,.60,.68])*(1+.10*c1)[...,None])*(1-cr[...,None]*.8)*.8+np.array([.92,.97,1.0])*cr[...,None]*.8
save('frost',alb,cr*1.1+c2*.18+c1*.2,np.clip(.42+.22*cr+.08*c1,.1,.9),.8)
# --- patisserie marble: pale, thin grey-gold veins, polished
b=noise(2.4,seed=21); wa,wb=noise(3.3,lo=2,seed=26),noise(3.3,lo=2,seed=27); m=noise(1.5,seed=22); v=noise(4.3,lo=1.5,seed=23); v2=noise(4.0,lo=3,seed=24)
vein=.85*np.exp(-(np.abs(warp(v,wa*34,wb*34))/(.018+.035*S(-.5,1.5,wb))))*S(-1.6,.3,wa)+.45*np.exp(-(np.abs(warp(v2,wb*22,wa*22))/.03))*S(-.6,.8,noise(3.0,seed=25)); vein=np.clip(vein,0,1)
base=np.array([.60,.565,.53])*(1+.045*b+.02*m)[...,None]; alb=base*(1-vein[...,None])+np.array([.25,.205,.165])*vein[...,None]
save('marble',alb,m*.04-vein*.06,np.clip(.10+.03*m+.03*b+.06*vein,.04,.4),.3)
# --- night market counter: dark lacquered planks, worn and glossy
k=6; w=N/k; sx=(x/w).astype(int); u=(x/w)%1; g=noise(1.9,.05,1,seed=31); f=noise(1.2,.03,1,lo=4,seed=32); wr=noise(2.3,seed=33); seam=np.minimum(u,1-u)*w; sm=S(.6,3.4,seam); tone=np.random.RandomState(5).uniform(-1,1,k)[sx]
alb=np.array([.052,.024,.030])*(1+.22*tone+.20*g+.10*f)[...,None]; rub=S(.7,2.2,wr+.35*g); alb=alb*(1-.6*rub[...,None])+np.array([.13,.055,.040])*.6*rub[...,None]; alb*=(.25+.75*sm)[...,None]
save('lacquer',alb,sm*1.1+g*.05-rub*.08,np.clip(.09+.02*wr+.14*rub+.3*(1-sm)+.02*f,.05,.7),.6)
