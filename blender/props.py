# hazards and small game objects, one shared atlas. forward = +y, origin at the centre of each object on the counter
import math, sys, os
import numpy as np
from kit import Kit, rotm
import bake
from bake import *
MAT.update(hot_iron=((.055,.045,.04),0,.5,'noise',0), coil_el=((.09,.08,.075),0,.55,'noise',0), ir_tube=((.35,.30,.26),0,.5,None,0), sear=((.14,.055,.025),0,.45,'noise',0), char=((.03,.02,.015),0,.7,'noise',0))
bake.HEAT.update(hot_iron=.75,coil_el=1.0,ir_tube=1.0,char=.35)
def skillet(k,o):
    k.lathe([(0,0),(.72,0),(.77,.03),(.92,.33),(.92,.37),(.88,.37),(.86,.33),(.75,.09)],o,'castiron',40); k.lathe([(.755,.092),(.70,.07),(.35,.066),(0,.065)],o,'hot_iron',40)
    x,y,z=o; k.tube([(x+.25,y+.82,z+.33),(x+.36,y+1.15,z+.42),(x+.55,y+1.75,z+.50),(x+.66,y+2.1,z+.5)],[.11,.085,.10,.12],'castiron',10); k.lathe([(.05,0),(.13,.0),(.13,.05),(.05,.05)],(x+.665,y+2.13,z+.5),'castiron',14)
    k.lathe([(.05,0),(.12,-.02),(.14,.0),(.12,.02),(.05,0)],(x-.92,y+.05,z+.35),'castiron',10)
def firepan(k,o):
    x,y,z=o; k.lathe([(0,0),(.86,0),(.92,.05),(.98,.52),(1.0,.56),(.95,.56),(.93,.5),(.88,.10)],o,'copper',44); k.lathe([(.885,.102),(.5,.09),(0,.09)],o,'char',36)
    k.tube([(x-.3,y+.92,z+.45),(x-.42,y+1.35,z+.6),(x-.62,y+2.2,z+.72)],[.09,.07,.095],'brass',10)
    for i in range(3):
        a=-.5+i*.5; k.ball(x-.34+.04*math.sin(i),y+.96+.03*i,z+.38+i*.05,.035,'brass',1,8)
    R=k.rng
    for i in range(7):
        a=i*.9; r=.2+.5*(i%3)/2; k.box((x+r*math.cos(a*1.3),y+r*math.sin(a*1.3),z+.2),(.42,.3,.2),'sear',.07,a)
def coil(k,o):
    x,y,z=o; k.lathe([(1.06,0),(1.06,.05),(1.0,.075),(.95,.03),(.6,.012),(0,.01)],o,'steel',48)
    pts=[]; T=4.6
    for i in range(int(T*30)+1):
        a=i/30*2*math.pi; r=.13+.155*(a/(2*math.pi))*1.08; pts.append((x+r*math.cos(a),y+r*math.sin(a),z+.10))
    k.tube(pts,.056,'coil_el',8)
    for i in range(3):
        a=i*2*math.pi/3+.4; k.box((x+.5*math.cos(a),y+.5*math.sin(a),z+.045),(.95,.05,.06),'steel_dark',.01,a)
def nozzle(k,o):
    """stands left of the lane (origin on the lane edge, y=0), blows towards +x"""
    x,y,z=o; k.lathe([(0,0),(.34,0),(.34,.1),(.27,.16),(0,.16)],(x-.42,y,z),'brass',20)
    for i in range(6): a=i*math.pi/3; k.lathe([(.04,0),(.04,.05),(0,.06)],(x-.42+.28*math.cos(a),y+.28*math.sin(a),z+.1),'steel',7)
    k.tube([(x-.42,y,z+.1),(x-.42,y,z+.55),(x-.40,y,z+.68),(x-.32,y,z+.76),(x-.18,y,z+.78)],.13,'copper',14); k.lathe([(.17,-.07),(.19,-.05),(.19,.05),(.17,.07)],(x-.42,y,z+.36),'brass',16)
    k.lathe([(.13,0),(.2,.02),(.2,.12),(.15,.16),(.11,.42),(.13,.44),(.09,.44),(.07,.2)],(x-.22,y,z+.78),'brass',18,rot=(0,math.pi/2,0))
    k.tube([(x-.42,y,z+.6),(x-.42,y,z+1.25)],.05,'steel',8); k.lathe([(.27,-.03),(.31,0),(.27,.03),(.24,0),(.27,-.03)],(x-.42,y,z+1.22),'valve_red',22)
    for i in range(3): a=i*math.pi/3; k.box((x-.42,y,z+1.22),(.52,.05,.035),'valve_red',.01,a)
    k.lathe([(.12,0),(.12,.12),(.09,.15),(0,.15)],(x-.75,y-.18,z+.0),'black',14)
def vent(k,o):
    x,y,z=o; k.lathe([(.80,0),(.80,.03),(.74,.06),(.70,.055),(.69,-.0)],o,'brass',44); k.lathe([(.69,.004),(0,.004)],o,'soot',36)
    for r in(.18,.34,.50): k.lathe([(r-.035,.02),(r-.035,.055),(r+.035,.055),(r+.035,.02)],o,'brass',36)
    for i in range(6): a=i*math.pi/3; k.box((x+.38*math.cos(a),y+.38*math.sin(a),z+.035),(.68,.07,.05),'brass',.012,a)
    k.lathe([(.1,0),(.1,.07),(0,.075)],o,'brass',16)
def gantry(k,o):
    x,y,z=o
    for s in(-1,1):
        k.box((x+s*2.95,y,z+.06),(.5,.6,.12),'steel_dark',.03); k.box((x+s*2.95,y,z+2.5),(.2,.2,5.0),'steel',.03); k.tube([(x+s*3.12,y+.02,z+.1),(x+s*3.12,y+.02,z+4.9)],.045,'copper',8); k.lathe([(.12,-.06),(.14,0),(.12,.06)],(x+s*3.12,y+.02,z+2.0),'brass',12)
    k.box((x,y+.12,z+5.12),(6.3,.5,.5),'steel_brushed',.06); k.box((x,y-.16,z+5.36),(6.3,.2,.08),'steel',.02); k.box((x,y-.16,z+4.88),(6.3,.2,.08),'steel',.02)
    k.box((x,y-.13,z+5.12),(5.5,.06,.36),'steel',.0)
    for dz in(-.1,.1): k.tube([(x-2.6+i*.1,y-.22,z+5.12+dz) for i in range(53)],.055,'ir_tube',8)
def rails(k,o):
    x,y,z=o
    for s in(-1,1): k.tube([(x-2.52,y+s*.42,z+.02),(x+2.52,y+s*.42,z+.02)],.05,'steel',8); 
    for s in(-1,1): k.box((x+s*2.5,y,z+.06),(.1,1.1,.14),'steel_dark',.02)
def cubes(k,o):
    x,y,z=o; R=k.rng
    for i in range(1): k.box((x,y,z+.15),(.3,.3,.3),'ice_prop',.05)
LIST=[('skillet',skillet),('firepan',firepan),('coil',coil),('nozzle',nozzle),('vent',vent),('gantry',gantry),('rails',rails)]
def run_props(res=1536,spp=48):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=setup(spp); s.world.node_tree.nodes.get('Background').inputs[1].default_value=.05
    k=Kit(5); GAP=16; rng=[]
    for i,(n,f) in enumerate(LIST): a=len(k.F); k.w={'gantry':.55,'rails':.5}.get(n,1.0); f(k,(i*GAP,0,0)); rng+= [i]*(len(k.F)-a)
    bake.ALL['P']=lambda:k
    kk,ob,ro,mats=build('P'); A=img('atlas',res,res)
    for m in mats: mm=mk_mat(m,A); ob.data.materials.append(mm); ro.data.materials.append(mm)
    me=bpy.data.meshes.new('fl'); X=len(LIST)*GAP; me.from_pydata([(-GAP,-20,-.002),(X,-20,-.002),(X,20,-.002),(-GAP,20,-.002)],[],[[0,1,2,3]]); fl=bpy.data.objects.new('fl',me); bpy.context.collection.objects.link(fl); me.materials.append(mk_mat('wood_dark'))
    for i in range(len(LIST)):
        for (dx,dy,e) in((-1.2,-5,1.0),(1.4,7,1.0)): k.lights.append(dict(t='spot',p=(i*GAP+dx,dy,7.4),e=e*1.25,size=1.9,r=.3))
        k.lights.append(dict(t='area',p=(i*GAP-4.3,0,4),sx=.3,sy=12,e=.8,c=(1,.72,.42)))
    lights(k); uv(ob)
    s.cycles.bake_type='COMBINED'; b=s.render.bake; b.margin=4; b.use_pass_glossy=False; b.use_pass_transmission=False
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.object.bake(type='COMBINED'); C0=px(A); s.cycles.samples=2; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); AL=px(A)
    np.save(f'{OUT}/P_atlas.npy',denoise(C0,AL).astype(np.float16))
    # split into named meshes
    full=ob.data; full.update()
    import bmesh
    for i,(n,f) in enumerate(LIST):
        m2=full.copy(); bm=bmesh.new(); bm.from_mesh(m2); bmesh.ops.delete(bm,geom=[fc for fc in bm.faces if round(fc.calc_center_median().x/GAP)!=i],context='FACES'); bmesh.ops.translate(bm,verts=bm.verts,vec=(-i*GAP,0,0)); bm.to_mesh(m2); bm.free(); o2=bpy.data.objects.new(n,m2); bpy.context.collection.objects.link(o2); export(o2,mats,f'{OUT}/p_{n}.dmm')
if __name__=='__main__': run_props(int(sys.argv[1]),int(sys.argv[2]))
