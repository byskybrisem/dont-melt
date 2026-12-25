import bpy, sys, os, math, struct, json, time
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modules import ALL, L
import kitchens2
OUT=os.environ.get('OUT','out'); os.makedirs(OUT,exist_ok=True)
# name: (albedo, metal, rough, tex, emission(rgb*strength))
MAT=dict(
 brick=((.20,.085,.05),0,.85,'brick',0), brick_arch=((.26,.12,.07),0,.8,'noise',0), tile_cream=((.52,.44,.33),0,.18,'tile',0), tile_black=((.028,.03,.032),0,.12,'tile2',0),
 wood_panel=((.13,.06,.028),0,.45,'wood',0), steel_wall=((.36,.34,.32),1,.38,'panel',0), steel_brushed=((.52,.50,.48),1,.33,'smudge',0), steel=((.66,.64,.61),1,.18,'smudge',0), steel_dark=((.16,.155,.15),1,.42,'noise',0),
 black_steel=((.035,.034,.034),0,.4,'smudge',0), castiron=((.03,.028,.027),0,.5,'noise',0), copper=((.78,.36,.19),1,.22,'patina',0), copper_pipe=((.62,.30,.17),1,.35,'patina',0), brass=((.72,.50,.22),1,.26,'smudge',0),
 pipe=((.34,.33,.31),1,.45,'noise',0), pipe_red=((.30,.035,.025),0,.45,'noise',0), duct=((.30,.30,.30),1,.45,'noise',0), soot=((.03,.026,.024),0,.9,'noise',0), stone=((.24,.225,.21),0,.7,'noise',0), slate=((.035,.038,.04),0,.75,'chalk',0),
 ash=((.16,.15,.14),0,.95,'noise',0), glass_brown=((.075,.022,.008),0,.05,None,0), glass_green=((.02,.05,.018),0,.05,None,0), glass_black=((.012,.012,.014),0,.05,None,0), glass_oil=((.42,.27,.04),0,.05,None,0),
 jar_glass=((.33,.36,.35),0,.06,None,0), jar_amber=((.40,.17,.03),0,.06,'noise',0), jar_pasta=((.58,.42,.18),0,.1,'grain',0), ceramic_white=((.74,.70,.64),0,.16,None,0), ceramic_dark=((.05,.055,.06),0,.2,'noise',0), ceramic_blue=((.05,.10,.19),0,.16,'noise',0), ceramic_sand=((.50,.39,.27),0,.3,'speck',0),
 enamel_red=((.42,.03,.018),0,.14,None,0), enamel_green=((.03,.11,.075),0,.16,None,0), black_shade=((.02,.02,.02),0,.35,None,0), brass_shade=((.72,.50,.22),1,.3,'smudge',0), shade_in=((.8,.74,.62),0,.6,None,0),
 label=((.70,.62,.47),0,.7,'label',0), label2=((.09,.08,.07),0,.6,'label2',0), cork=((.42,.27,.15),0,.9,'noise',0), black=((.015,.015,.016),0,.35,None,0), dial=((.72,.70,.64),0,.3,'dial',0), valve_red=((.45,.03,.02),0,.35,None,0),
 wood_dark=((.10,.045,.02),0,.45,'wood',0), wood_raw=((.42,.26,.13),0,.65,'wood',0), wood_board=((.46,.25,.11),0,.45,'wood',0), paper=((.74,.70,.60),0,.9,'print',0), cloth=((.60,.56,.49),0,.95,'cloth',0), cloth_blue=((.10,.15,.22),0,.95,'cloth',0),
 tomato=((.55,.035,.012),0,.18,'speck',0), lemon=((.78,.52,.04),0,.35,'speck',0), garlic=((.72,.66,.56),0,.5,'speck',0), leaf=((.07,.16,.025),0,.45,'noise',0), chili=((.50,.02,.01),0,.16,None,0), bread=((.48,.25,.09),0,.8,'noise',0),
 tin_red=((.42,.05,.03),0,.3,'label3',0), tin_blue=((.05,.13,.25),0,.3,'label3',0), tin_gold=((.6,.42,.16),1,.3,'label3',0), display=((.02,.02,.02),0,.2,None,(.1,.9,1.0,1.2)),
 bulb=((1,1,1),0,.5,None,(1.0,.66,.34,14)), led=((1,1,1),0,.5,None,(1.0,.72,.42,7)), led_cold=((1,1,1),0,.5,None,(.55,.82,1.0,8)), flame_blue=((.1,.2,.8),0,.5,None,(.16,.38,1.0,3.2)), ember=((.3,.08,.03),0,.9,'ember',(1.0,.27,.04,5)),
 panel_frost=((.50,.58,.64),0,.42,'frost',0), steel_frost=((.55,.62,.68),0,.35,'frost',0), ice_prop=((.60,.78,.88),0,.10,'frost',0), box_white=((.62,.66,.70),0,.6,'label3',0), box_blue=((.10,.24,.42),0,.5,'label3',0), card=((.36,.26,.16),0,.85,'noise',0),
)
MAT.update(kitchens2.MATS)
EV=1.0; HEAT={}; KEEP_X=1e9
def mk_mat(name, target=None, bake=True):
    c,metal,rough,tex,em=MAT[name]; m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear(); K=nt.links.new
    out=N.new('ShaderNodeOutputMaterial')
    geo=N.new('ShaderNodeNewGeometry'); P=geo.outputs['Position']; col=None; bump=None
    def noise(sc,det=5,ro=.6,src=None,scale=(1,1,1)):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; K(src or P,mp.inputs['Vector']); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=ro; K(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    def ramp(v,stops):
        r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,cc) in zip(e,stops): q.position=p; q.color=(*cc,1)
        K(v,r.inputs[0]); return r.outputs[0]
    def mul(f): return tuple(min(1,a*f) for a in c)
    def mix(a,b,f,mode='MIX'):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode; 
        if isinstance(f,(int,float)): x.inputs[0].default_value=f
        else: K(f,x.inputs[0])
        for i,q in((6,a),(7,b)):
            if isinstance(q,tuple): x.inputs[i].default_value=(*q,1)
            else: K(q,x.inputs[i])
        return x.outputs[2]
    if tex in('noise','smudge','patina','panel','ember','chalk'):
        sc={'noise':2.2,'smudge':1.1,'patina':1.6,'panel':.5,'ember':3,'chalk':1.2}[tex]; lo,hi={'noise':(.55,1.35),'smudge':(.72,1.12),'patina':(.45,1.12),'panel':(.6,1.15),'ember':(.2,1.6),'chalk':(.8,1.6)}[tex]
        col=ramp(noise(sc,7,.65),[(.3,mul(lo)),(.7,mul(hi))])
        if tex=='smudge': 
            st=ramp(noise(3,4,.6,scale=(1,1,.06) if name!='steel' else (.2,.2,1)),[(.35,(.82,.82,.82)),(.65,(1,1,1))]); col=mix(col,st,1.0,'MULTIPLY')
        if tex=='panel':
            b=N.new('ShaderNodeTexBrick'); sw=N.new('ShaderNodeSeparateXYZ'); K(P,sw.inputs[0]); cb=N.new('ShaderNodeCombineXYZ'); K(sw.outputs[1],cb.inputs[0]); K(sw.outputs[2],cb.inputs[1]); K(cb.outputs[0],b.inputs[0])
            b.offset=0; b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=4; b.inputs['Row Height'].default_value=3; b.inputs['Mortar Size'].default_value=.035
            b.inputs['Color1'].default_value=(1,1,1,1); b.inputs['Color2'].default_value=(.8,.8,.8,1); b.inputs['Mortar'].default_value=(.1,.09,.08,1); col=mix(col,b.outputs[0],1.0,'MULTIPLY')
    elif tex in('brick','tile','tile2'):
        sw=N.new('ShaderNodeSeparateXYZ'); K(P,sw.inputs[0]); cb=N.new('ShaderNodeCombineXYZ'); K(sw.outputs[1],cb.inputs[0]); K(sw.outputs[2],cb.inputs[1])
        b=N.new('ShaderNodeTexBrick'); K(cb.outputs[0],b.inputs[0]); w,h,mo={'brick':(1.5,.5,.045),'tile':(.98,.98,.03),'tile2':(1.9,.62,.03)}[tex]
        b.offset=0 if tex=='tile' else .5
        b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=w; b.inputs['Row Height'].default_value=h; b.inputs['Mortar Size'].default_value=mo; b.inputs['Mortar Smooth'].default_value=.3; b.inputs['Bias'].default_value=-.1
        lo,hi={'brick':(.45,1.5),'tile':(.72,1.12),'tile2':(.6,2.2)}[tex]
        b.inputs['Color1'].default_value=(*mul(lo),1); b.inputs['Color2'].default_value=(*mul(hi),1); b.inputs['Mortar'].default_value=(*{'brick':(.13,.11,.09),'tile':(.12,.10,.08),'tile2':(.09,.085,.08)}[tex],1)
        col=mix(b.outputs[0],ramp(noise(1.3,8,.7),[(.3,(.5,.47,.43)),(.65,(1,1,1))]),.8,'MULTIPLY')
        if tex=='brick': col=mix(col,ramp(noise(9,5,.7),[(.3,(.55,.55,.55)),(.7,(1.0,1.0,1.0))]),.8,'MULTIPLY')
        bump=(b.outputs[1],-.6 if tex=='brick' else -.35)
    elif tex=='wood':
        g=noise(1.6,8,.65,scale=(6,.55,6)); col=ramp(g,[(.28,mul(.42)),(.5,mul(.95)),(.72,mul(1.45))])
    elif tex=='speck2': col=ramp(noise(7,3,.6),[(.3,mul(.86)),(.6,mul(1.05))])
    elif tex=='marble':
        v=N.new('ShaderNodeMath'); v.operation='SUBTRACT'; v.inputs[1].default_value=.5; K(noise(.9,8,.62,scale=(1,.6,1)),v.inputs[0]); a=N.new('ShaderNodeMath'); a.operation='ABSOLUTE'; K(v.outputs[0],a.inputs[0]); col=ramp(a.outputs[0],[(0,mul(.42)),(.022,mul(.82)),(.09,mul(1.06))])
    elif tex=='speck': col=ramp(noise(9,3,.6),[(.3,mul(.72)),(.6,mul(1.1))])
    elif tex=='grain': col=ramp(noise(3.5,3,.7,scale=(5,5,.6)),[(.35,mul(.35)),(.6,mul(1.2))])
    elif tex=='cloth': col=ramp(noise(26,2,.5),[(.35,mul(.75)),(.65,mul(1.1))])
    elif tex=='frost': col=ramp(noise(.9,9,.72),[(.3,mul(.55)),(.52,mul(1.0)),(.72,(.88,.94,.98))])
    elif tex in('label','label2','label3','print','dial'):
        # abstract unbranded print: bands and blocks
        sw=N.new('ShaderNodeSeparateXYZ'); K(P,sw.inputs[0]); wv=N.new('ShaderNodeMath'); wv.operation='SINE'; ml=N.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value={'label':13,'label2':10,'label3':9,'print':40,'dial':0}[tex]; K(sw.outputs[2],ml.inputs[0]); K(ml.outputs[0],wv.inputs[0])
        n=noise(7 if tex!='print' else 14,2,.5,scale=(1,1,.25))
        a=N.new('ShaderNodeMath'); a.operation='MULTIPLY'; K(wv.outputs[0],a.inputs[0]); K(n,a.inputs[1])
        ink={'label':(.10,.04,.03),'label2':(.62,.46,.2),'label3':(.75,.66,.5),'print':(.12,.11,.10),'dial':(.1,.1,.1)}[tex]
        col=ramp(a.outputs[0],[(.36 if tex!='print' else .28,c),(.42 if tex!='print' else .33,ink)]) if tex!='dial' else None
    if col is None: 
        r=N.new('ShaderNodeRGB'); r.outputs[0].default_value=(*c,1); col=r.outputs[0]
    if bake or not metal:
        d=N.new('ShaderNodeBsdfDiffuse'); K(col,d.inputs[0])
        if bump:
            bn=N.new('ShaderNodeBump'); bn.inputs['Strength'].default_value=abs(bump[1]); bn.invert=bump[1]<0; bn.inputs['Distance'].default_value=.05; K(bump[0],bn.inputs['Height']); K(bn.outputs[0],d.inputs['Normal'])
        sh=d.outputs[0]
        if not bake:
            g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=rough; f=N.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.45; x=N.new('ShaderNodeMixShader'); K(f.outputs[0],x.inputs[0]); K(sh,x.inputs[1]); K(g.outputs[0],x.inputs[2]); sh=x.outputs[0]
    else:
        g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=rough; K(col,g.inputs[0]); sh=g.outputs[0]
    if em:
        e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*em[:3],1); e.inputs[1].default_value=em[3]
        if tex=='ember': K(mix((.05,.01,0),tuple(em[:3]),ramp(noise(3.3,4,.6),[(.42,(0,0,0)),(.62,(1,1,1))])),e.inputs[0])
        sh=e.outputs[0]
    K(sh,out.inputs[0])
    if target:
        t=N.new('ShaderNodeTexImage'); t.image=target; N.active=t; t.select=True
    return m

def build(name):
    k=ALL[name](); V=np.concatenate(k.V)
    mats=sorted(set(k.M)); mi={m:i for i,m in enumerate(mats)}
    F=k.F; M=np.array([mi[m] for m in k.M]); W=np.array(k.W)
    # visibility cull: camera is always behind (smaller y)
    keep=[]
    cams=[(x,dy,z) for x in(-3,0,3) for dy in(3,8,18,45) for z in(-3.2,1.2,3.6)]
    C=np.array([[x,-dy,z] for x,dy,z in cams])
    for f in F:
        p=V[f]; c=p.mean(0); n=np.zeros(3)
        for i in range(1,len(p)-1): n+=np.cross(p[i]-p[0],p[i+1]-p[0])
        l=np.linalg.norm(n)
        if l<1e-9: keep.append(False); continue
        q=C.copy(); q[:,1]+=c[1]; d=(q-c)@n/l
        keep.append(bool((d>1e-3).any()) or name=='F' and c[1]>10 or name=='Q' and c[0]>KEEP_X)
    keep=np.array(keep); 
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],[F[i] for i in np.nonzero(keep)[0]]); me.update()
    me.polygons.foreach_set('material_index',M[keep]); me.attributes.new('w','FLOAT','FACE').data.foreach_set('value',W[keep].astype(np.float32))
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.set_sharp_from_angle(angle=math.radians(38))
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    # shadow-only copy with culled faces so light does not leak
    rest=bpy.data.meshes.new(name+'_r'); ids=np.nonzero(~keep)[0]; rest.from_pydata(V.tolist(),[],[F[i] for i in ids]); rest.polygons.foreach_set('material_index',M[ids]); ro=bpy.data.objects.new(name+'_r',rest); bpy.context.collection.objects.link(ro)
    print(name,'faces',len(F),'kept',int(keep.sum()))
    return k,ob,ro,mats

def uv(ob):
    bpy.context.view_layer.objects.active=ob; ob.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=0.0); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    me=ob.data; n=len(me.loops); u=np.zeros(n*2,np.float32); me.uv_layers.active.data.foreach_get('uv',u); u=u.reshape(-1,2)
    w=np.zeros(len(me.polygons),np.float32); me.attributes['w'].data.foreach_get('value',w); lt=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',lt)
    u*=np.repeat(w,lt)[:,None]; me.uv_layers.active.data.foreach_set('uv',u.ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0012,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')

def lights(k):
    objs=[]
    for l in k.lights:
        t=l['t']
        if t=='spot':
            d=bpy.data.lights.new('s','SPOT'); d.energy=1700*l['e']*EV; d.color=l.get('c',(1,.62,.32)); d.spot_size=1.6; d.spot_blend=.9; d.shadow_soft_size=l['r']; o=bpy.data.objects.new('s',d); o.location=l['p']
            d2=bpy.data.lights.new('p','POINT'); d2.energy=90*l['e']; d2.color=l.get('c',(1,.62,.32)); d2.shadow_soft_size=.3; o2=bpy.data.objects.new('p',d2); o2.location=(l['p'][0],l['p'][1],l['p'][2]-.5); bpy.context.collection.objects.link(o2); objs.append(o2)
        elif t=='area':
            d=bpy.data.lights.new('a','AREA'); d.shape='RECTANGLE'; d.size=l['sx']; d.size_y=l['sy']; d.energy=26*l['e']*max(l['sy'],1)*EV; d.color=l['c']; o=bpy.data.objects.new('a',d); o.location=l['p']
        else:
            d=bpy.data.lights.new('p','POINT'); d.energy=420*l['e']*EV; d.color=l['c']; d.shadow_soft_size=l['r']; o=bpy.data.objects.new('p',d); o.location=l['p']
        bpy.context.collection.objects.link(o); objs.append(o)
    return objs

def setup(spp):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=False; c.max_bounces=5; c.diffuse_bounces=4; c.glossy_bounces=3; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.use_adaptive_sampling=False
    s.view_settings.view_transform='Raw' if False else 'Standard'
    w=s.world or bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(.75,.6,.5,1); b.inputs[1].default_value=.02
    return s

def img(n,w,h):
    i=bpy.data.images.new(n,w,h,float_buffer=True,alpha=True); i.colorspace_settings.name='Non-Color'; return i
def px(i):
    a=np.zeros(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1],i.size[0],4)

def denoise(col, alb=None):
    """Intel OIDN (shipped inside the bpy wheel) through ctypes."""
    import ctypes as C, glob
    o=C.CDLL(glob.glob(sys.prefix+'/lib/python3*/site-packages/bpy/lib/libOpenImageDenoise.so.2')[0])
    for f,r,a in(('oidnNewDevice',C.c_void_p,[C.c_int]),('oidnCommitDevice',None,[C.c_void_p]),('oidnNewFilter',C.c_void_p,[C.c_void_p,C.c_char_p]),('oidnSetSharedFilterImage',None,[C.c_void_p,C.c_char_p,C.c_void_p,C.c_int]+[C.c_size_t]*5),('oidnSetFilterBool',None,[C.c_void_p,C.c_char_p,C.c_bool]),('oidnCommitFilter',None,[C.c_void_p]),('oidnExecuteFilter',None,[C.c_void_p]),('oidnGetDeviceError',C.c_int,[C.c_void_p,C.POINTER(C.c_char_p)])):
        g=getattr(o,f); g.restype=r; g.argtypes=a
    dev=o.oidnNewDevice(0); o.oidnCommitDevice(dev); f=o.oidnNewFilter(dev,b'RT'); h,w=col.shape[:2]
    col=np.ascontiguousarray(col[:,:,:3],np.float32); out=np.zeros_like(col)
    def im(n,a): o.oidnSetSharedFilterImage(f,n,a.ctypes.data,3,w,h,0,0,0)
    im(b'color',col); im(b'output',out)
    if alb is not None: alb=np.ascontiguousarray(alb[:,:,:3],np.float32); im(b'albedo',alb); 
    o.oidnSetFilterBool(f,b'hdr',True); 
    o.oidnCommitFilter(f); o.oidnExecuteFilter(f); e=C.c_char_p(); c=o.oidnGetDeviceError(dev,C.byref(e))
    if c: print('OIDN',c,e.value)
    return out

def instance_neighbours(obs):
    col=bpy.data.collections.new('mod')
    for o in obs: col.objects.link(o)
    for dy in(-L,L):
        e=bpy.data.objects.new('n%d'%dy,None); e.instance_type='COLLECTION'; e.instance_collection=col; e.location=(0,dy,0); bpy.context.collection.objects.link(e)

def track(k,name,target):
    me=bpy.data.meshes.new('track'); x=4.75; y1=L if name!='F' else 27
    me.from_pydata([(-x,0,0),(x,0,0),(x,L,0),(-x,L,0)],[],[[0,1,2,3]]); l=me.uv_layers.new(name='uv'); 
    for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)]): l.data[i].uv=q
    o=bpy.data.objects.new('track',me); bpy.context.collection.objects.link(o)
    m=bpy.data.materials.new('trk'); m.use_nodes=True; N=m.node_tree.nodes; N.clear(); d=N.new('ShaderNodeBsdfDiffuse'); al={'A':(.30,.17,.09),'B':(.3,.29,.28),'C':(.07,.07,.075),'F':(.4,.45,.5),'D':(.55,.52,.48),'E':(.05,.045,.06)}[name[0]]; d.inputs[0].default_value=(*al,1); out=N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(d.outputs[0],out.inputs[0]); t=N.new('ShaderNodeTexImage'); t.image=target; N.active=t; me.materials.append(m)
    return o
def export(ob,mats,path):
    me=ob.data; me.calc_loop_triangles(); nl=len(me.loops)
    co=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    vi=np.zeros(nl,np.int32); me.loops.foreach_get('vertex_index',vi); no=np.zeros(nl*3,np.float32); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3)
    u=np.zeros(nl*2,np.float32); me.uv_layers.active.data.foreach_get('uv',u); u=u.reshape(-1,2)
    nt=len(me.loop_triangles); tri=np.zeros(nt*3,np.int32); me.loop_triangles.foreach_get('loops',tri); tm=np.zeros(nt,np.int32); me.loop_triangles.foreach_get('material_index',tm)
    lm=np.zeros(nl,np.int32); lm[tri]=np.repeat(tm,3)
    P=np.array([[MAT[m][1],MAT[m][2],1.0 if MAT[m][4] else 0.0,HEAT.get(m,0)] for m in mats])[lm]
    p=co[vi]; pos=np.stack([p[:,0],p[:,2],-p[:,1]],1); nn=np.stack([no[:,0],no[:,2],-no[:,1]],1)
    key=np.concatenate([np.round(pos*512).astype(np.int64),np.round(nn*100).astype(np.int64),np.round(u*8192).astype(np.int64),np.round(P*255).astype(np.int64)],1)
    _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); idx=inv[tri].astype(np.uint32)
    pos=np.round(pos[ix]*1000).astype(np.int16); nn=np.round(np.clip(nn[ix],-1,1)*127).astype(np.int8); uu=np.round(np.clip(u[ix],0,1)*65535).astype(np.uint16); aa=np.round(P[ix]*255).astype(np.uint8)
    n=len(ix); nn4=np.zeros((n,4),np.int8); nn4[:,:3]=nn; pos4=np.zeros((n,4),np.int16); pos4[:,:3]=pos
    with open(path,'wb') as f: f.write(struct.pack('<4sIII',b'DMM1',n,len(idx),0)); f.write(pos4.tobytes()); f.write(nn4.tobytes()); f.write(uu.tobytes()); f.write(aa.tobytes()); f.write(idx.tobytes())
    print('export',path,n,len(idx)//3)

def run(name, res=2048, spp=48, preview=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=setup(spp); t0=time.time()
    k,ob,ro,mats=build(name); A=img('atlas',res,res); T=img('trk',320,800)
    for m in mats:
        mm=mk_mat(m,A,bake=not preview); ob.data.materials.append(mm); ro.data.materials.append(mm)
    tr=track(k,name,T); ls=lights(k)
    if name!='F': instance_neighbours([ob,ro,tr]+ls)
    if preview:
        cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); co.location=(0,-14,3.0); co.rotation_euler=(math.radians(82),0,0); cam.sensor_fit='VERTICAL'; cam.angle=math.radians(58); s.camera=co
        s.render.resolution_x=440; s.render.resolution_y=956; s.cycles.use_denoising=True; s.render.filepath=f'{OUT}/prev_{name}.png'; bpy.ops.render.render(write_still=True); print('t',time.time()-t0); return
    uv(ob); export(ob,mats,f'{OUT}/{name}.dmm'); print('uv',time.time()-t0,flush=True)
    s.cycles.bake_type='COMBINED'; b=s.render.bake; b.margin=4; b.use_pass_glossy=False; b.use_pass_transmission=False; b.use_pass_emit=True; b.use_pass_diffuse=True; b.use_pass_direct=True; b.use_pass_indirect=True; b.use_clear=True
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.object.bake(type='COMBINED'); C0=px(A); s.cycles.samples=2; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); AL=px(A); s.cycles.samples=spp; np.save(f'{OUT}/{name}_atlas.npy',denoise(C0,AL).astype(np.float16)); np.save(f'{OUT}/{name}_alb.npy',(np.clip(AL[:,:,:3],0,1)*255).astype(np.uint8)); print('atlas',time.time()-t0,flush=True)
    ob.select_set(False); tr.select_set(True); bpy.context.view_layer.objects.active=tr; b.use_pass_color=False; s.cycles.samples=spp*4; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); np.save(f'{OUT}/{name}_trk.npy',denoise(px(T)).astype(np.float16)); print('trk',time.time()-t0,flush=True)
    # environment panorama
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); co.location=(0,12 if name!='F' else 14.5,1.3); co.rotation_euler=(math.radians(90),0,0); cam.type='PANO'
    try: cam.panorama_type='EQUIRECTANGULAR'
    except Exception: cam.cycles.panorama_type='EQUIRECTANGULAR'
    s.camera=co; s.render.resolution_x=512; s.render.resolution_y=256; s.cycles.samples=64; s.cycles.use_denoising=True; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='16'; s.render.filepath=f'{OUT}/{name}_env.exr'; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(f'{OUT}/{name}_env.exr'); im.colorspace_settings.name='Non-Color'; np.save(f'{OUT}/{name}_env.npy',px(im)[:,:,:3].astype(np.float16)); print('done',name,time.time()-t0,flush=True)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='prev': 
        for n in a[2:]: run(n,preview=True,spp=int(a[1]))
    else:
        for n in a[2:]: run(n,res=int(a[0]),spp=int(a[1]))
