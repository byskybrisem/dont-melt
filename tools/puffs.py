# steam puffs: numeric volume with light baked from left / top / right, plus a tileable 2D noise
import numpy as np, sys
from PIL import Image
OUT=sys.argv[1]; N=160; r=np.random.RandomState(3)
f=np.fft.fftfreq(N)*N; FZ,FY,FX=np.meshgrid(f,f,f,indexing='ij'); R=np.sqrt(FX**2+FY**2+FZ**2); R[0,0,0]=1
def n3(beta,lo=1): 
    a=R**(-beta/2)*(R>=lo); a[0,0,0]=0; n=np.fft.ifftn(np.fft.fftn(r.randn(N,N,N))*a).real; return n/n.std()
g=(np.arange(N)+.5)/N*2-1; Z,Y,X=np.meshgrid(g,g,g,indexing='ij'); out=np.zeros((2*N,2*N,4))
for i in range(4):
    b=n3(3.4,2); d=n3(2.9,5); rad=np.sqrt(X**2+Y**2+Z**2)*1.32+.20*b+.09*d; den=np.clip((.86-rad)*5,0,1)*np.clip(.55+.35*d,0.05,1.5); k=7./N*2
    def sh(ax,rev): 
        q=np.flip(den,ax) if rev else den; c=np.exp(-np.cumsum(q,ax)*k*1.1); return np.flip(c,ax) if rev else c
    L,T,Rt=sh(2,False),sh(1,False),sh(2,True); a=1-np.exp(-den*k*1.25); tr=np.concatenate([np.ones((1,N,N)),np.cumprod(1-a,0)[:-1]],0); w=tr*a; A=w.sum(0)
    o=np.stack([(w*q).sum(0)/np.maximum(A,1e-4) for q in(L,T,Rt)]+[A],-1); out[(i//2)*N:(i//2+1)*N,(i%2)*N:(i%2+1)*N]=o
print(out[...,3].max(),out[...,:3].max()); Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).resize((512,512),Image.LANCZOS).save(OUT+'/puffs.png',optimize=True)
M=512; f=np.fft.fftfreq(M)*M; FX,FY=np.meshgrid(f,f); q=np.sqrt(FX**2+FY**2); q[0,0]=1; ch=[]
for beta,lo in((3.0,2),(2.2,3),(2.6,3)):
    a=q**(-beta/2)*(q>=lo); a[0,0]=0; n=np.fft.ifft2(np.fft.fft2(r.randn(M,M))*a).real; ch.append(np.clip(n/n.std()*.19+.5,0,1))
Image.fromarray((np.stack(ch,-1)*255).astype(np.uint8)).save(OUT+'/noise2.png')
