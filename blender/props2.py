# second prop atlas: new hazards, pickups, kitchen-specific pans and the things frozen inside the collectable cubes
import math, sys
import numpy as np
from kit import Kit, rotm
import bake
from bake import *
import props   # registers hot_iron, coil_el, sear, char
MAT.update(butter=((.88,.62,.16),0,.28,None,0), butter2=((.80,.50,.08),0,.12,None,0), pop_blue=((.10,.46,.78),0,.16,'noise',0), pop_ice=((.62,.84,.94),0,.18,'noise',0), stick=((.62,.42,.20),0,.6,'wood',0), caramel=((.42,.13,.015),0,.06,'noise',0), blade=((.60,.60,.60),1,.16,'smudge',0), edge=((.92,.92,.92),1,.08,None,0),
 lemon_flesh=((.86,.64,.10),0,.3,'speck',0), lemon_rind=((.86,.52,.02),0,.4,None,0), pith=((.86,.80,.62),0,.6,None,0), leaf_b=((.05,.30,.06),0,.35,'noise',0), stem=((.12,.20,.03),0,.5,None,0), berry=((.045,.05,.22),0,.45,'speck',0), straw=((.72,.02,.02),0,.22,None,0), seed=((.80,.55,.12),0,.5,None,0), olive=((.20,.25,.03),0,.2,'noise',0), rose=((.62,.015,.05),0,.4,None,0),
 duck=((.92,.62,.02),0,.25,None,0), beak=((.90,.22,.01),0,.3,None,0), eye=((.01,.01,.012),0,.08,None,0), gold=((.95,.62,.18),1,.12,None,0), gemst=((.10,.62,.80),0,.03,None,0), fish=((.90,.26,.02),0,.2,'speck',0), fishw=((.88,.80,.70),0,.25,None,0), fur=((.20,.085,.035),0,.9,'noise',0), fur2=((.30,.14,.06),0,.9,'noise',0), tusk=((.86,.80,.66),0,.25,None,0),
 star_glow=((1,1,1),0,.5,None,(1.0,.62,.12,3.2)), coal=((.05,.03,.025),0,.9,'ember',(1.0,.22,.03,6.0)))
bake.HEAT.update(caramel=.55)
def ell(k,c,r,mat,rot=(0,0,0),seg=16,n=10):
    P=[];F=[]
    for i in range(n+1):
        a=math.pi*i/n
        for j in range(seg): b=2*math.pi*j/seg; P.append((r[0]*math.sin(a)*math.cos(b),r[1]*math.sin(a)*math.sin(b),-r[2]*math.cos(a)))
    for i in range(n):
        for j in range(seg): q=(j+1)%seg; F.append([i*seg+j,i*seg+q,(i+1)*seg+q,(i+1)*seg+j])
    k.add(np.array(P)@rotm(*rot).T+np.array(c),F,mat)
# ---- hazards and pickups (origin on the counter, forward = +y)
def cleaver(k,o):   # blade spans x -.85..+.85, edge at z=0, handle to +x
    x,y,z=o; e=.30; t=.045
    k.add([(x-.85,y-t,z+e),(x+.85,y-t,z+e),(x+.85,y-t,z+1.22),(x-.85,y-t,z+1.30),(x-.85,y+t,z+e),(x+.85,y+t,z+e),(x+.85,y+t,z+1.22),(x-.85,y+t,z+1.30)],[[0,1,2,3],[7,6,5,4],[3,2,6,7],[0,3,7,4],[1,5,6,2]],'blade')
    k.add([(x-.85,y-t,z+e),(x+.85,y-t,z+e),(x+.83,y,z),(x-.83,y,z),(x-.85,y+t,z+e),(x+.85,y+t,z+e)],[[0,3,2,1],[4,5,2,3],[0,4,3],[1,2,5]],'edge')
    k.lathe([(.09,-t*1.2),(.09,t*1.2)],(x-.66,y,z+1.08),'soot',16,rot=(math.pi/2,0,0))
    k.box((x+.92,y,z+1.0),(.16,.15,.36),'brass',.03); k.tube([(x+.95,y,z+1.02),(x+1.4,y,z+1.05),(x+2.0,y,z+1.0),(x+2.25,y,z+.93)],[.13,.145,.13,.16],'wood_dark',12)
    for i in range(3): k.lathe([(.04,-.15),(.04,.15)],(x+1.25+i*.35,y,z+1.04),'brass',9,rot=(math.pi/2,0,0))
def board(k,o):
    x,y,z=o; k.box((x,y,z+.05),(1.95,1.0,.10),'wood_board',.04)
    for i in range(5): k.lathe([(0,0),(.17,0),(.18,.02),(.18,.07),(0,.075)],(x-.7+i*.33,y-.28+.07*(i%2),z+.10),'tomato' if i%2 else 'leaf_b',14)
def kettle(k,o):   # spout tip over the origin at z=2.6, body to +x
    x,y,z=o; c=(x+1.15,y,z+2.35); k.lathe([(0,0),(.62,0),(.78,.12),(.80,.35),(.66,.72),(.40,.92),(.34,.95),(.34,1.0),(0,1.08)],c,'copper',30); k.lathe([(.08,1.05),(.06,1.12),(.13,1.2),(0,1.28)],c,'brass',12)
    k.tube([(x+.50,y,z+2.62),(x+.25,y,z+2.86),(x+.10,y,z+2.98),(x+.0,y,z+2.90)],[.17,.12,.09,.10],'copper',12)
    k.tube([(x+.55,y,z+2.95),(x+.62,y,z+3.7),(x+1.15,y,z+3.95),(x+1.68,y,z+3.7),(x+1.75,y,z+2.95)],.055,'brass',9); k.tube([(x+1.15,y,z+3.9),(x+1.15,y,z+5.0)],.045,'steel',7); k.box((x+1.15,y,z+5.05),(.5,.42,.22),'steel_dark',.04)
def crane(k,o):
    x,y,z=o
    for s in(-1,1): k.box((x+s*2.95,y,z+.06),(.5,.6,.12),'steel_dark',.03); k.box((x+s*2.95,y,z+2.6),(.17,.17,5.2),'steel',.03)
    k.box((x,y,z+5.26),(6.4,.24,.24),'steel_brushed',.04)
def butter(k,o):
    x,y,z=o; k.lathe([(.92,0),(.86,.025),(.5,.035),(0,.035)],o,'butter2',26); k.box((x,y,z+.17),(.80,.58,.30),'butter',.09,.25); k.box((x-.44,y-.32,z+.10),(.12,.50,.17),'butter',.05,.55); k.box((x+.36,y-.40,z+.07),(.30,.09,.10),'butter',.04,.1)
def popsicle(k,o):
    x,y,z=o; k.box((x,y,z+.92),(.62,.27,1.05),'pop_blue',.13); k.box((x,y,z+1.30),(.60,.25,.34),'pop_ice',.12); k.box((x,y,z+.22),(.17,.07,.46),'stick',.03)
    for s in(-1,1): k.box((x+s*.14,y-.125,z+.86),(.075,.06,.62),'pop_ice',.03)
def caramel(k,o):   # patisserie version of the skillet
    x,y,z=o; k.lathe([(0,0),(.80,0),(.88,.04),(.92,.40),(.95,.44),(.90,.44),(.86,.38),(.84,.20)],o,'enamel_pink',40); k.lathe([(.845,.24),(.5,.25),(0,.25)],o,'caramel',36)
    for i in range(9): a=i*2.4; r=.15+.55*math.sqrt(i/9); ell(k,(x+r*math.cos(a),y+r*math.sin(a),z+.25),(.09+.03*(i%3),)*2+(.05,),'caramel',seg=10,n=6)
    for s in(-1,1): k.tube([(x+s*.88,y-.22,z+.34),(x+s*1.12,y-.18,z+.38),(x+s*1.12,y+.18,z+.38),(x+s*.88,y+.22,z+.34)],.055,'brass',8)
def teppan(k,o):   # night market version: iron plate with dumpling balls
    x,y,z=o; k.lathe([(0,0),(.84,0),(.92,.05),(.92,.22),(.86,.25),(.84,.17)],o,'castiron',40); k.lathe([(.845,.17),(0,.17)],o,'hot_iron',36)
    for i in range(12):
        r,n,q=((.62,8,i) if i<8 else (.27,4,i-8)); a=2*math.pi*q/n+.3; ell(k,(x+r*math.cos(a),y+r*math.sin(a),z+.25),(.155,.155,.15),'sear2' if i%3 else 'pastry',seg=12,n=8)
    k.tube([(x+.62,y+.62,z+.18),(x+1.0,y+1.05,z+.3),(x+1.35,y+1.45,z+.34)],[.09,.07,.09],'wood_dark',9)
# ---- things frozen in ice: centred on the origin, inside a radius of about .40
def i_lemon(k,o):
    x,y,z=o; R=rotm(.35,0,.5); 
    def A(v,f,m): k.add(np.array(v)@R.T+np.array(o),f,m)
    n=30; t=.075
    def ring(r,yy): return [(r*math.cos(2*math.pi*i/n),yy,r*math.sin(2*math.pi*i/n)) for i in range(n)]
    V=ring(.38,-t)+ring(.38,t)+ring(.335,-t)+ring(.335,t); F=[]
    for i in range(n): j=(i+1)%n; F+= [[i,j,n+j,n+i][::-1],[i,2*n+i,2*n+j,j][::-1],[n+i,n+j,3*n+j,3*n+i][::-1]]
    A(V,F,'lemon_rind'); A(ring(.336,-t*.9)+ring(.336,t*.9),[list(range(n)),list(range(n,2*n))[::-1]],'pith')
    for s in range(8):
        a0=2*math.pi*s/8+.05; a1=2*math.pi*(s+1)/8-.05; am=(a0+a1)/2
        pts=[(.05*math.cos(am),.05*math.sin(am))]+[(.31*math.cos(a0+(a1-a0)*i/6),.31*math.sin(a0+(a1-a0)*i/6)) for i in range(7)]
        for yy,rv in((-t*1.02,False),(t*1.02,True)): f=list(range(8)); A([(p,yy,q) for p,q in pts],[f[::-1] if rv else f],'lemon_flesh')
def i_cherry(k,o):
    x,y,z=o; ell(k,(x-.17,y,z-.12),(.19,.19,.18),'cherry'); ell(k,(x+.17,y+.04,z-.17),(.18,.18,.17),'cherry'); k.tube([(x-.17,y,z+.03),(x-.12,y,z+.2),(x+.05,y,z+.36)],.018,'stem',6); k.tube([(x+.17,y+.04,z-.02),(x+.15,y,z+.2),(x+.05,y,z+.36)],.018,'stem',6); ell(k,(x+.17,y,z+.34),(.14,.03,.06),'leaf_b',(0,-.4,0))
def leafm(k,o,d,s,tilt):
    R=rotm(tilt,0,d); k.sheet(lambda u,v: np.array(o)+R@np.array([(u-.5)*s*.62*math.sin(math.pi*min(1,v*.93+.05))**.8, s*v, .10*s*abs(u-.5)*2-.18*s*v*v+.015*math.sin(v*40)*abs(u-.5)]),6,12,'leaf_b')
def i_mint(k,o):
    x,y,z=o; k.tube([(x,y,z-.34),(x+.02,y,z-.05),(x,y,z+.12)],.02,'stem',6)
    for i,(d,s,t) in enumerate(((0.3,.36,.5),(1.9,.36,.4),(3.5,.35,.5),(5.0,.36,.4),(1.0,.24,.95),(4.1,.24,.95))): leafm(k,(x,y,z+.02+.02*i),d,s,t)
def i_berry(k,o):
    x,y,z=o
    for c,r in(((-.17,.02,-.15),.17),((.17,-.03,-.16),.16),((0,.16,-.10),.15),((.0,-.02,.10),.17),((-.02,-.20,-.17),.13)):
        ell(k,(x+c[0],y+c[1],z+c[2]),(r,r,r*.92),'berry'); k.lathe([(r*.42,0),(r*.46,.03),(r*.30,.0),(0,-.01)],(x+c[0],y+c[1],z+c[2]+r*.86),'eye',8)
def i_olive(k,o):
    x,y,z=o; R=(0,-.7,0)
    for i,m in enumerate(('olive','olive')): s=(i-.5)*.42; ell(k,(x+s*.77,y,z+s*.64),(.17,.16,.20),'olive',(0,.87,0)); ell(k,(x+s*.77-.115,y,z+s*.64-.095),(.06,.06,.06),'straw')
    k.tube([(x-.36,y,z-.30),(x+.36,y,z+.30)],.014,'brass',6); ell(k,(x+.36,y,z+.30),(.04,.04,.04),'brass',seg=9,n=6)
def i_straw(k,o):
    x,y,z=o; prof=[(0,-.34),(.09,-.31),(.20,-.18),(.27,.0),(.27,.12),(.18,.21),(0,.22)]; k.lathe(prof,o,'straw',22)
    for j in range(6):
        h=-.25+j*.085; r=float(np.interp(h,[p[1] for p in prof],[p[0] for p in prof]))
        for i in range(9): a=2*math.pi*(i+.5*(j%2))/9; ell(k,(x+r*math.cos(a),y+r*math.sin(a),z+h),(.012,.012,.020),'seed',seg=5,n=4)
    for i in range(7): a=i*.9; k.tube([(x,y,z+.21),(x+.13*math.cos(a),y+.13*math.sin(a),z+.25),(x+.24*math.cos(a),y+.24*math.sin(a),z+.19)],[.035,.045,.008],'leaf_b',5)
    k.tube([(x,y,z+.2),(x+.02,y,z+.36)],.022,'stem',6)
def i_chili(k,o):
    x,y,z=o; k.tube([(x-.22,y,z+.26),(x-.10,y,z+.20),(x+.05,y,z+.06),(x+.14,y,z-.12),(x+.12,y,z-.28),(x+.03,y,z-.38)],[.085,.105,.10,.085,.055,.008],'chili',12); k.lathe([(.10,0),(.08,.05),(0,.06)],(x-.22,y,z+.25),'leaf_b',10,rot=(0,-.9,0)); k.tube([(x-.24,y,z+.28),(x-.32,y,z+.36)],[.03,.022],'stem',6)
def i_rose(k,o):
    x,y,z=o; k.tube([(x,y,z-.38),(x,y,z-.02)],.022,'stem',6); leafm(k,(x,y,z-.26),.6,.24,.3); leafm(k,(x,y,z-.18),3.6,.22,.3)
    for ring,(n,r,h,op) in enumerate(((3,.05,.24,.0),(4,.10,.235,.06),(5,.16,.22,.16),(7,.215,.19,.34))):
        for i in range(n):
            a=2*math.pi*(i+.37*ring)/n; wd=3.4/n+.75
            k.sheet(lambda u,v,a=a,r=r,h=h,op=op,wd=wd: np.array([x,y,z-.02])+np.array([(r*(.35+.65*math.sin(min(1,v*1.1)*1.57))+op*.16*v**3)*math.cos(a+(u-.5)*wd*(1-.15*v)),(r*(.35+.65*math.sin(min(1,v*1.1)*1.57))+op*.16*v**3)*math.sin(a+(u-.5)*wd*(1-.15*v)),h*1.35*v*(1-.35*op*v*v)-.02*abs(u-.5)]),7,7,'rose')
def i_duck(k,o):
    x,y,z=o; ell(k,(x+.03,y,z-.13),(.29,.21,.17),'duck'); ell(k,(x+.27,y,z-.05),(.10,.09,.10),'duck',(0,.5,0)); ell(k,(x-.13,y,z+.14),(.165,.155,.16),'duck'); ell(k,(x-.31,y,z+.10),(.085,.075,.030),'beak')
    for s in(-1,1): ell(k,(x-.23,y+s*.105,z+.19),(.028,.02,.034),'eye',seg=9,n=6); ell(k,(x+.08,y+s*.19,z-.10),(.15,.045,.09),'duck',(0,.25,0))
def i_ring(k,o):
    x,y,z=o; n=40; k.tube([(x+.24*math.cos(2*math.pi*i/n),y+.05*math.sin(2*math.pi*i/n)*0,z-.08+.24*math.sin(2*math.pi*i/n)) for i in range(n+1)],.034,'gold',10); k.lathe([(.05,0),(.10,.07),(.09,.09),(0,.05)],(x,y,z+.16),'gold',6)
    k.lathe([(0,-.12),(.15,.03),(.15,.055),(.095,.10),(0,.10)],(x,y,z+.27),'gemst',8)
def i_star(k,o):
    x,y,z=o; P=[(0,-.09,0),(0,.09,0)]; n=10
    for i in range(n): r=.36 if i%2==0 else .16; a=math.pi/2+2*math.pi*i/n; P.append((r*math.cos(a),0,r*math.sin(a)))
    k.add(np.array(P)+np.array(o),[[0,2+i,2+(i+1)%n] for i in range(n)]+[[1,2+(i+1)%n,2+i] for i in range(n)],'star_glow')
def i_ember(k,o):
    x,y,z=o; R=np.random.RandomState(3)
    for i in range(6): k.box((x+R.uniform(-.13,.13),y+R.uniform(-.13,.13),z+R.uniform(-.16,.14)),(R.uniform(.2,.32),R.uniform(.2,.3),R.uniform(.18,.28)),'coal',.05,R.uniform(0,3),tilt=(R.uniform(-.5,.5),R.uniform(-.5,.5),0))
def i_fish(k,o):
    x,y,z=o; ell(k,(x-.04,y,z),(.27,.10,.16),'fish',seg=18,n=12); ell(k,(x+.02,y,z-.03),(.18,.103,.12),'fishw')
    fin=lambda p,mt='fishw': k.add(np.concatenate([np.array(p)+np.array([0,-.008,0]),np.array(p)+np.array([0,.008,0])])+np.array(o),[list(range(len(p))),list(range(len(p),2*len(p)))[::-1]],mt)
    fin([(.18,0,0),(.42,0,-.20),(.36,0,-.03),(.36,0,.03),(.42,0,.21)],'fish'); fin([(-.12,0,.12),(.0,0,.29),(.14,0,.23),(.12,0,.10)],'fish'); fin([(-.05,0,-.13),(.06,0,-.26),(.10,0,-.11)],'fish')
    for s in(-1,1): ell(k,(x-.215,y+s*.062,z+.04),(.032,.02,.032),'eye',seg=10,n=7)
def i_mammoth(k,o):
    x,y,z=o; ell(k,(x+.09,y,z+.0),(.25,.17,.19),'fur',seg=20,n=12); ell(k,(x+.0,y,z+.12),(.14,.13,.13),'fur2'); ell(k,(x-.19,y,z+.12),(.14,.13,.155),'fur2'); ell(k,(x-.17,y,z+.25),(.08,.08,.08),'fur')
    for sx in(-.05,.22):
        for s in(-1,1): k.tube([(x+sx,y+s*.09,z-.05),(x+sx,y+s*.10,z-.34)],[.075,.062],'fur',10); k.lathe([(.066,0),(.07,.03),(0,.035)],(x+sx,y+s*.10,z-.355),'tusk',10)
    k.tube([(x-.29,y,z+.10),(x-.36,y,z-.02),(x-.36,y,z-.17),(x-.30,y,z-.26),(x-.24,y,z-.25)],[.062,.052,.040,.032,.026],'fur2',10)
    for s in(-1,1):
        k.tube([(x-.27,y+s*.075,z+.03),(x-.34,y+s*.13,z-.10),(x-.42,y+s*.13,z-.16),(x-.47,y+s*.09,z-.08)],[.030,.028,.020,.005],'tusk',8); ell(k,(x-.14,y+s*.14,z+.12),(.055,.02,.075),'fur'); ell(k,(x-.285,y+s*.085,z+.16),(.017,.012,.02),'eye',seg=8,n=6)
        for i in range(6): k.tube([(x-.02+i*.055,y+s*.155,z-.02),(x-.02+i*.055+.01,y+s*.17,z-.17-.02*(i%2))],[.035,.006],'fur2',5)
    k.tube([(x+.33,y,z+.03),(x+.38,y,z-.06),(x+.37,y,z-.14)],[.02,.014,.02],'fur',6)
HAZ=[('cleaver',cleaver),('board',board),('kettle',kettle),('crane',crane),('butter',butter),('popsicle',popsicle),('caramel',caramel),('teppan',teppan)]
INS=[('i_lemon',i_lemon),('i_cherry',i_cherry),('i_mint',i_mint),('i_berry',i_berry),('i_olive',i_olive),('i_straw',i_straw),('i_chili',i_chili),('i_rose',i_rose),('i_duck',i_duck),('i_ring',i_ring),('i_star',i_star),('i_ember',i_ember),('i_fish',i_fish),('i_mammoth',i_mammoth)]
props.LIST=HAZ+INS
def run(res=1536,spp=64,preview=False):
    import bmesh
    LIST=props.LIST; bpy.ops.wm.read_factory_settings(use_empty=True); s=setup(spp); GAP=16; k=Kit(8)
    for i,(n,f) in enumerate(LIST):
        ins=n.startswith('i_'); k.w={'crane':.5}.get(n,2.4 if ins else 1.0); f(k,(i*GAP,0,1.4 if ins else 0))
    ALL['Q']=lambda:k; bake.KEEP_X=len(HAZ)*GAP-GAP/2; kk,ob,ro,mats=build('Q'); A=img('atlas',res,res)
    for m in mats: mm=mk_mat(m,A,bake=not preview); ob.data.materials.append(mm); ro.data.materials.append(mm)
    X=len(LIST)*GAP; me=bpy.data.meshes.new('fl'); a=len(HAZ)*GAP-GAP/2; me.from_pydata([(-GAP,-20,-.002),(a,-20,-.002),(a,20,-.002),(-GAP,20,-.002)],[],[[0,1,2,3]]); fl=bpy.data.objects.new('fl',me); bpy.context.collection.objects.link(fl); me.materials.append(mk_mat('wood_dark'))
    for i,(n,f) in enumerate(LIST):
        if n.startswith('i_'):
            for (dx,dy,dz,e) in((-3,-4,3,30),(3.5,-3,2,22),(0,4,4,24),(0,0,-4,8)):
                k.lights.append(dict(t='ptn',p=(i*GAP+dx,dy,1.4+dz),e=e))
        else:
            for (dx,dy,e) in((-1.2,-5,1.0),(1.4,7,1.0)): k.lights.append(dict(t='spot',p=(i*GAP+dx,dy,7.4),e=e*1.25,size=1.9,r=.3))
            k.lights.append(dict(t='area',p=(i*GAP-4.3,0,4),sx=.3,sy=12,e=.8,c=(1,.72,.42)))
    pt=[l for l in k.lights if l['t']=='ptn']; k.lights=[l for l in k.lights if l['t']!='ptn']; lights(k)
    for l in pt: d=bpy.data.lights.new('p','POINT'); d.energy=l['e']*14; d.color=(1,.97,.93); d.shadow_soft_size=1.0; o=bpy.data.objects.new('p',d); o.location=l['p']; bpy.context.collection.objects.link(o)
    if preview:
        cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); s.camera=co; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=300
        for i,(n,f) in enumerate(LIST):
            ins=n.startswith('i_'); D=1.7 if ins else 6.5; H=1.4+.5 if ins else 3.4; co.location=(i*GAP+(-.5 if ins else 0),-D,H); d=np.array([i*GAP,0,1.4 if ins else (1.0 if n not in('kettle','crane') else 2.4)])-np.array(co.location); co.rotation_euler=(math.atan2(math.hypot(d[0],d[1]),-d[2]),0,math.atan2(-d[0],d[1])); cam.angle=.72 if n not in('kettle','crane') else 1.1; s.render.filepath=f'{OUT}/q_{i:02d}.png'; bpy.ops.render.render(write_still=True)
        return
    uv(ob); s.cycles.bake_type='COMBINED'; b=s.render.bake; b.margin=4; b.use_pass_glossy=False; b.use_pass_transmission=False
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.object.bake(type='COMBINED'); C0=px(A); s.cycles.samples=2; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); AL=px(A); np.save(f'{OUT}/Q_atlas.npy',denoise(C0,AL).astype(np.float16))
    full=ob.data; full.update()
    for i,(n,f) in enumerate(LIST):
        m2=full.copy(); bm=bmesh.new(); bm.from_mesh(m2); bmesh.ops.delete(bm,geom=[fc for fc in bm.faces if round(fc.calc_center_median().x/GAP)!=i],context='FACES'); bmesh.ops.translate(bm,verts=bm.verts,vec=(-i*GAP,0,-1.4 if n.startswith('i_') else 0)); bm.to_mesh(m2); bm.free(); o2=bpy.data.objects.new(n,m2); bpy.context.collection.objects.link(o2); export(o2,mats,f'{OUT}/p_{n}.dmm')
if __name__=='__main__': run(int(sys.argv[2]),int(sys.argv[3]),sys.argv[1]=='prev')
