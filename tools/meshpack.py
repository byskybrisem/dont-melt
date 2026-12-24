# .dmm (raw) -> .json holding a compact base64 mesh: positions int16x3, octahedral normals int8x2, uv uint16x2, material id uint8, zigzag-varint index deltas
import struct, sys, json, base64, os, numpy as np
SRC,DST=sys.argv[1:3]
for n in sys.argv[3:]:
    d=open(f'{SRC}/{n}.dmm','rb').read(); _,nv,ni,_=struct.unpack('<4sIII',d[:16]); p=16
    pos=np.frombuffer(d,np.int16,nv*4,p).reshape(-1,4)[:,:3]; p+=nv*8; nr=np.frombuffer(d,np.int8,nv*4,p).reshape(-1,4)[:,:3].astype(np.float32); p+=nv*4; uv=np.frombuffer(d,np.uint16,nv*2,p).reshape(-1,2); p+=nv*4; pr=np.frombuffer(d,np.uint8,nv*4,p).reshape(-1,4); p+=nv*4; ix=np.frombuffer(d,np.uint32,ni,p)
    # drop degenerate triangles, renumber vertices in first-use order
    t=ix.reshape(-1,3); t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; ix=t.ravel(); u,first=np.unique(ix,return_index=True); order=u[np.argsort(first)]; mp=np.zeros(nv,np.int64); mp[order]=np.arange(len(order)); ix=mp[ix]
    pos,nr,uv,pr=pos[order],nr[order],uv[order],pr[order]; nr/=np.abs(nr).sum(1,keepdims=True)+1e-9; o=nr[:,:2].copy(); neg=nr[:,2]<0; sg=np.where(o>=0,1,-1); o[neg]=((1-np.abs(nr[:,[1,0]]))*sg)[neg]; o=np.round(o*127).astype(np.int8)
    pal,pi=np.unique(pr,axis=0,return_inverse=True); dl=np.diff(np.concatenate([[0],ix])); z=np.where(dl>=0,dl*2,-dl*2-1); b=bytearray()
    for q in z.tolist():
        while q>127: b.append(q&127|128); q>>=7
        b.append(q)
    raw=pos.astype('<i2').tobytes()+uv.astype('<u2').tobytes()+o.tobytes()+pi.ravel().astype(np.uint8).tobytes()+bytes(b)
    json.dump(dict(v=len(order),i=len(ix),pal=pal.ravel().tolist(),b=base64.b64encode(raw).decode()),open(f'{DST}/{n}.json','w'),separators=(',',':')); print(n,len(order),len(ix)//3,len(d)//1024,'KB ->',os.path.getsize(f'{DST}/{n}.json')//1024,'KB')
