# bake outputs (.npy, linear HDR) -> compact web textures. encode: c = (v/M)^(1/2.4)
import numpy as np, sys, os
from PIL import Image
SRC,DST=sys.argv[1:3]; names=sys.argv[3:]
def enc(a,M): return (np.clip(a/M,0,1)**(1/2.4)*255+.5).astype(np.uint8)
def rs(a,w,h): return np.stack([np.asarray(Image.fromarray(a[:,:,c].astype(np.float32)).resize((w,h),Image.BICUBIC)) for c in range(3)],-1).clip(0)
def env(a):
    a=a.astype(np.float32)[::-1]  # top row = up
    a=np.minimum(a,40); H,W=128,256; a=rs(a,W,H); out=[a]
    s=rs(a,128,64); th=(np.arange(64)+.5)/64*np.pi; ph=(np.arange(128)+.5)/128*2*np.pi; T,P=np.meshgrid(th,ph,indexing='ij'); D=np.stack([np.sin(T)*np.cos(P),np.sin(T)*np.sin(P),np.cos(T)],-1).reshape(-1,3); sa=np.sin(T).reshape(-1); L=s.reshape(-1,3)
    o=rs(a,64,32); th2=(np.arange(32)+.5)/32*np.pi; ph2=(np.arange(64)+.5)/64*2*np.pi; T2,P2=np.meshgrid(th2,ph2,indexing='ij'); D2=np.stack([np.sin(T2)*np.cos(P2),np.sin(T2)*np.sin(P2),np.cos(T2)],-1).reshape(-1,3); c=D2@D.T
    for p in(220,60,18,6,1.5):
        w=np.maximum(c,0)**p*sa; w/=w.sum(1,keepdims=True); out.append(rs((w@L).reshape(32,64,3),W,H))
    avg=float((L.mean(1)*sa).sum()/sa.sum()); return np.concatenate(out,0),avg
import json; meta=json.load(open(DST+'/meta.json')) if os.path.exists(DST+'/meta.json') else {}
for n in names:
    a=np.load(f'{SRC}/{n}_atlas.npy').astype(np.float32)[::-1]; Image.fromarray(enc(a,6)).save(f'{DST}/{n}.webp',quality=86,method=5)
    if n not in('P','Q'):
        t=np.load(f'{SRC}/{n}_trk.npy').astype(np.float32)[::-1]; Image.fromarray(enc(t,6)).save(f'{DST}/{n}_t.webp',quality=92)
        e,avg=env(np.load(f'{SRC}/{n}_env.npy')); Image.fromarray(enc(e,16)).save(f'{DST}/{n}_e.webp',quality=92); meta[n]=dict(avg=avg); print(n,'env avg',avg,'atlas mean',a[a.sum(-1)>0].mean(),'p99',np.percentile(a,99),'trk',t.mean(),t.max())
json.dump(meta,open(DST+'/meta.json','w'))
