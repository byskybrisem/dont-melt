# Kitchen module layouts. x: lateral, y: forward (0..24), z: up. counter top z=0
import math, random
import numpy as np
from kit import Kit, rotm
L=24.0
WARM=(1.0,.62,.30); LED=(1.0,.72,.42); COLD=(.45,.75,1.0); FIRE=(1.0,.36,.08)

def base(k, lip='steel', left_wall='brick', right_wall='tile_black', splash='steel_brushed', ceil=True, pend='copper', px=(-1.3,1.3), pe=1.0):
    k.w=2.0
    for x in(-2.62,2.62): k.box((x,L/2,.05),(.17,L-.02,.26),lip,.045)
    for x in(-2.62,2.62):
        for y in np.arange(1,L,2): k.lathe([(.045,0),(.045,.02),(0,.03)],(x,y,.18),'steel_dark',8)
    k.w=1.0
    k.box((-5.25,L/2,-.3),(1.12,L,.56),splash,.0,w=1.2)
    if left_wall:
        k.box((-5.55,L/2,7.2),(.3,L,9.2),left_wall,.0)
        k.box((-5.45,L/2,1.3),(.2,L,2.6),splash,.0,w=1.3)
        k.box((-5.36,L/2,2.63),(.16,L,.1),lip,.03,w=1.2)
    if right_wall: k.box((9.3,L/2,5),(.3,L,14),right_wall,.0)
    if ceil:
        k.w=.35
        k.box((1.5,L/2,17),(18,L,.3),'soot',.0)
        for y in(0.01,8,16): k.box((1.5,y+.5,16.2),(18,.7,1.2),'steel_dark',.05)
        k.pipe([(3.1,0,14.2),(3.1,L,14.2)],1.05,'duct',18,[((3.1,y,14.2),'y') for y in(2,8,14,20)],w=.45)
        k.pipe([(-3.6,0,13),(-3.6,L,13)],.28,'pipe',10,[((-3.6,y,13),'y') for y in(4,12,20)],w=.5)
        k.pipe([(-4.4,0,12.4),(-4.4,L,12.4)],.18,'pipe_red',10,[((-4.4,y,12.4),'y') for y in(7,17)],w=.5)
        k.box((-2.2,L/2,13.4),(.5,L,.12),'steel_dark',.02,w=.4)
    k.w=1.0
    if pend:
        for i,y in enumerate((6,18)): k.pendant(px[i],y,7.4,1.15,pend,17,w=1.6,light=pe)

def shelf(k, z, x0=-5.4, d=1.55, mat='steel_brushed', y0=.0, y1=L, led=1.0, items=None, rail=False):
    x=x0+d/2
    k.box((x,(y0+y1)/2,z),(d,y1-y0,.13),mat,.03,w=1.5)
    for y in np.arange(y0+1.5,y1,5.2):
        k.add([(x0,y-.05,z-.06),(x0+d*.9,y-.05,z-.06),(x0,y-.05,z-1.1),(x0,y+.05,z-.06),(x0+d*.9,y+.05,z-.06),(x0,y+.05,z-1.1)],[[0,2,1],[3,4,5],[1,2,5,4]],'steel_dark')
    if led:
        k.box((x0+d-.28,(y0+y1)/2,z-.1),(.1,y1-y0-.2,.05),'led',.0,w=.6)
        k.lights.append(dict(t='area',p=(x0+d-.3,(y0+y1)/2,z-.16),sx=.15,sy=y1-y0-.3,e=led,c=LED))
    if rail: k.tube([(x0+d-.1,y0+.3,z-.25),(x0+d-.1,y1-.3,z-.25)],.04,'steel',7)
    if items:
        y=y0+.9
        while y<y1-.9:
            y+=items(k,x0+d*.52,y,z+.065)

def shelf_kitchen(k,x,y,z):
    r=k.rng.random(); w=1.5; R=k.rng
    if r<.18: k.plates(x,y+.3,z,R.randint(6,12),.72,R.choice(['ceramic_white','ceramic_dark','ceramic_blue']),w); return 1.75
    if r<.34: k.bowls(x,y+.2,z,R.randint(3,6),.66,R.choice(['ceramic_white','ceramic_sand','ceramic_blue']),w); return 1.6
    if r<.5: k.pot(x,y+.35,z,.7,R.uniform(.8,1.3),R.choice(['copper','steel','enamel_red']),True,True,w,math.pi/2); return 2.2
    if r<.68:
        for i in range(3): k.jar(x+R.uniform(-.15,.15),y+i*.68-.2,z,R.uniform(.9,1.4),.3,R.choice(['jar_glass','ceramic_dark','jar_amber','jar_pasta']),R.choice(['brass','steel','cork']),w)
        return 2.2
    if r<.86:
        for i in range(R.randint(3,4)): k.bottle(x+R.uniform(-.2,.2),y+i*.55-.2,z,R.uniform(1.7,2.3),.24,R.choice(['glass_brown','glass_green','glass_oil']),R.choice(['label','label2',None]),w)
        return 2.3
    for i in range(3): k.tin(x+R.uniform(-.1,.1),y+i*.6-.2,z,.26,R.uniform(.6,.85),R.choice(['tin_red','tin_blue','tin_gold']),w)
    return 1.9
def shelf_wine(k,x,y,z):
    R=k.rng; k.bottle(x+R.uniform(-.25,.25),y,z,R.uniform(2.3,2.75),.29,R.choice(['glass_green','glass_brown','glass_black']),R.choice(['label','label2','label']),1.5); return .68
def shelf_dish(k,x,y,z):
    R=k.rng
    if R.random()<.6: k.plates(x,y+.3,z,R.randint(8,16),.74,'ceramic_white',1.5)
    else: k.bowls(x,y+.3,z,R.randint(4,8),.7,'ceramic_white',1.5)
    return 1.8
def shelf_pans(k,x,y,z):
    R=k.rng
    if R.random()<.5: k.pot(x,y+.45,z,R.uniform(.68,.76),R.uniform(1.1,1.9),R.choice(['steel','copper']),True,True,1.5,math.pi/2); return 2.4
    k.saucepan(x,y+.4,z,.66,.7,R.choice(['copper','steel']),R.uniform(-.7,.7),1.5); return 1.9

def flame(k,x,y,z,r=.75):
    n=18
    for i in range(n):
        a=2*math.pi*i/n; c,s=math.cos(a),math.sin(a)
        k.lathe([(.055,0),(.075,.06),(.04,.2),(0,.34)],(x+r*c,y+r*s,z),'flame_blue',5,w=.7)
    k.lights.append(dict(t='point',p=(x,y,z+.12),e=.10,c=(.3,.5,1.0),r=.4))
def burner(k,x,y,z):
    k.lathe([(.95,0),(.95,.06),(.6,.1),(.6,.2),(.45,.24),(0,.24)],(x,y,z),'castiron',20)
    for i in range(4):
        a=math.pi/4+i*math.pi/2; c,s=math.cos(a),math.sin(a); k.box((x+.95*c,y+.95*s,z+.36),(1.15,.1,.13),'castiron',.02,a)
    for (dx,dy,sx,sy) in((0,-1.45,3,.12),(0,1.45,3,.12),(-1.45,0,.12,3),(1.45,0,.12,3)): k.box((x+dx,y+dy,z+.32),(sx,sy,.18),'castiron',.03)
def range_line(k, pots=True, hood=True, flames=True, x0=4.75, back='steel_brushed'):
    k.box((6.95,L/2,-.62),(4.4,L,1.0),'black_steel',.05,w=1.2)
    k.box((4.72,L/2,-.25),(.12,L,.5),'steel',.04,w=1.6)
    R=k.rng
    for i,y in enumerate(np.arange(2.2,L,3.93)):
        for x in(6.35,):
            burner(k,x,y,-.1)
            if flames and R.random()<.85: flame(k,x,y,.12)
            if pots:
                t=R.random()
                if t<.42: k.pot(x+.1,y,.36,R.uniform(1.15,1.5),R.uniform(1.6,2.6),R.choice(['steel','copper','steel']),R.random()<.7,True,1.6,math.pi/2)
                elif t<.7: k.saucepan(x,y,.36,1.05,1.0,'copper',R.uniform(2.6,3.7),1.6)
                elif t<.9: k.pot(x,y,.36,1.25,1.3,R.choice(['enamel_red','castiron']),True,True,1.6,math.pi/2)
        k.lathe([(.17,0),(.17,.16),(.12,.2),(0,.2)],(4.68,y,-.25),'black',14,rot=(0,-math.pi/2,0),w=2)
    k.box((9.1,L/2,1.6),(.12,L,4),back,.0)
    if hood:
        k.add([(9.1,0,9.6),(5.0,0,8.0),(5.0,0,7.3),(9.1,0,7.3),(9.1,L,9.6),(5.0,L,8.0),(5.0,L,7.3),(9.1,L,7.3)],[[0,1,5,4],[1,2,6,5],[2,3,7,6]],'steel_brushed',1.2)
        for y in np.arange(.6,L,1.2): k.box((7.0,y,7.27),(3.6,.12,.1),'steel_dark',.02,w=.6)
        for y in(4,12,20):
            k.box((6.2,y,7.22),(1.0,2.6,.08),'led',.0,w=.4); k.lights.append(dict(t='area',p=(6.2,y,7.1),sx=1.0,sy=2.6,e=1.6,c=WARM))
        k.tube([(5.05,.2,7.05),(5.05,L-.2,7.05)],.05,'steel',7,w=1.4)
        y=.9
        while y<L-1:
            t=R.random()
            if t<.35: k.hangpan(5.05,y+.5,7.0,R.uniform(.62,.9),R.choice(['copper','castiron','copper']),R.uniform(-.5,.5),1.6); y+=2.2
            elif t<.6: k.ladle(5.05,y,7.0,R.uniform(1.6,2.4),'steel',.26,1.5); y+=.75
            else: y+=.8

def strip_props(k, side, kinds, y0=.8, y1=L-.8):
    R=k.rng; y=y0; w=3.0
    while y<y1:
        t=R.choice(kinds); x=side*R.uniform(3.35,3.95)
        if t=='bottles':
            for i in range(R.randint(2,3)): k.bottle(side*R.uniform(3.2,4.3),y+i*.75,0,R.uniform(2.4,3.4),R.uniform(.28,.38),R.choice(['glass_brown','glass_green','glass_oil']),R.choice(['label','label2',None]),w)
            y+=2.6
        elif t=='tomato':
            k.box((side*3.75,y+.9,.07),(1.5,2.2,.14),'wood_board',.04,R.uniform(-.2,.2),w=w)
            for i in range(R.randint(4,6)): k.ball(side*3.75+R.uniform(-.5,.5),y+.9+R.uniform(-.8,.8),.14,R.uniform(.2,.28),'tomato',.88,14,w,'leaf')
            y+=2.7
        elif t=='lemon':
            k.bowl(x,y+.7,0,.85,.55,'ceramic_dark',w)
            for i in range(7): k.ball(x+R.uniform(-.42,.42),y+.7+R.uniform(-.42,.42),.22+.13*(i%3),.23,'lemon',.9,12,w)
            y+=2.1
        elif t=='garlic':
            for i in range(5): k.ball(side*3.7+R.uniform(-.5,.5),y+.5+R.uniform(-.4,.5),0,R.uniform(.17,.24),'garlic',.85,12,w,'garlic')
            y+=1.6
        elif t=='mill': k.mill(x,y+.4,0,R.uniform(1.8,2.5),R.choice(['wood_dark','black','wood_raw']),w); k.tin(x+side*.5,y+1.1,0,.24,.5,'steel',w); y+=1.8
        elif t=='bowls': k.bowls(x,y+.8,0,R.randint(3,5),.82,R.choice(['ceramic_white','ceramic_sand','ceramic_blue']),w); y+=2.1
        elif t=='plates': k.plates(x+side*.1,y+.9,0,R.randint(6,14),.95,'ceramic_white',w); y+=2.3
        elif t=='jars':
            for i in range(3): k.jar(side*R.uniform(3.3,4.2),y+i*.8,0,R.uniform(1.1,1.7),.36,R.choice(['jar_glass','jar_amber','ceramic_dark','jar_pasta']),R.choice(['brass','cork','steel']),w)
            y+=2.7
        elif t=='saucepan': k.saucepan(side*3.7,y+1,0,.78,.8,R.choice(['copper','steel']),R.uniform(1.2,1.9),w); y+=2.6
        elif t=='pot': k.pot(side*3.75,y+1,0,.84,1.35,R.choice(['copper','steel','enamel_red']),True,True,w,math.pi/2); y+=2.5
        elif t=='tins':
            for i in range(4): k.tin(side*R.uniform(3.2,4.2),y+i*.55,0,.27,R.uniform(.5,.95),R.choice(['tin_red','tin_blue','tin_gold','steel']),w)
            y+=2.5
        elif t=='towel':
            c=side*3.75; ph=R.uniform(0,6)
            for j in range(4): k.box((c,y+.8,.06+.11*j),(1.35-.04*j,1.15-.03*j,.1),['cloth','cloth_blue'][j%2],.045,.06*math.sin(j*3+ph),w=w)
            y+=2.0
        elif t=='mortar':
            k.lathe([(0,0),(.4,0),(.36,.12),(.55,.4),(.6,.85),(.5,.85),(.42,.4),(0,.25)],(x,y+.6,0),'stone',20,w=w); k.tube([(x,y+.6,.4),(x+.45,y+.4,1.35)],[.14,.09],'stone',9,w=w); y+=1.7
        elif t=='boards':
            for j in range(3): k.box((side*(4.35-.17*j),y+1,.95-.05*j),(.12,1.7+.2*j,1.9-.2*j),['wood_board','wood_dark','wood_raw'][j],.04,tilt=(0,side*.14,0),w=w)
            y+=2.6
        elif t=='chili':
            k.box((side*3.7,y+.5,.05),(1.1,1.1,.1),'wood_dark',.03,w=w)
            for i in range(7):
                a=R.uniform(0,6.28);px,py=side*3.7+R.uniform(-.3,.3),y+.5+R.uniform(-.3,.3); d=np.array([math.cos(a),math.sin(a),0])
                k.tube([np.array([px,py,.16])+d*t2*.7+np.array([0,0,.04*math.sin(t2*5)]) for t2 in(0,.3,.6,1)],[.075,.08,.06,.015],'chili',7,w=w); k.tube([np.array([px,py,.16]),np.array([px,py,.2])-d*.2],.025,'leaf',5,w=w)
            y+=1.6
        elif t=='plated':
            k.plates(side*3.7,y+.95,0,1,.92,'ceramic_dark',w)
            for i in range(3): k.ball(side*3.7+R.uniform(-.25,.25),y+.95+R.uniform(-.25,.25),.08,.2,R.choice(['tomato','lemon','leaf']),.8,12,w)
            y+=2.2
        elif t=='glasses':
            for i in range(4):
                X,Y=side*(3.4+.62*(i%2)),y+.5+.62*(i//2); k.lathe([(0,0),(.25,0),(.27,.05),(.3,.95),(.27,.95),(.24,.1),(0,.09)],(X,Y,0),'jar_glass',16,w=w)
            y+=1.8
        y+=R.uniform(.35,1.2)

def rail_utensils(k,z,x=-3.95):
    R=k.rng; y=.8
    while y<L-1:
        t=R.random()
        if t<.55: k.ladle(x,y,z,R.uniform(.9,1.4),R.choice(['steel','steel','copper']),.2,2); y+=.62
        elif t<.7: k.ticket(x,y+.3,z,1.1,.6,R.uniform(-.2,.2),2); y+=.8
        else: y+=.9

def A1():
    k=Kit(11); base(k,'steel','brick','tile_cream')
    shelf(k,4.1,items=shelf_kitchen,rail=True,led=1.0); shelf(k,7.4,items=shelf_pans,led=.6,mat='wood_dark')
    rail_utensils(k,3.85)
    strip_props(k,-1,['tomato','bottles','lemon','mill','garlic','boards','jars','towel']); strip_props(k,1,['bowls','chili','tins','mill','tomato','pot'])
    range_line(k)
    return k
def A2():
    k=Kit(22); base(k,'steel','tile_cream','brick',pend='enamel_green',px=(1.3,-1.3))
    # knife strip + tickets on the left wall
    k.box((-5.32,8,5.0),(.12,11,.34),'wood_dark',.03,w=2)
    for i in range(12): k.knife(-5.22,3.0+i*.86,3.25+.2*math.sin(i*2),1.35+.35*math.cos(i*1.7),.34,2.2)
    shelf(k,8.0,items=shelf_kitchen,led=1.0,mat='wood_dark')
    k.box((-5.3,19,5.6),(.1,6,3.2),'slate',.03,w=2)
    for i in range(8): k.ticket(-5.2,16.6+i*.72,7.0-.5*(i%2),1.2,.6,math.pi/2,2)
    strip_props(k,-1,['tomato','garlic','boards','lemon','chili','bowls','mortar']); strip_props(k,1,['plates','bowls','glasses','towel','jars'])
    # sink line at right
    k.box((6.95,L/2,-.55),(4.4,L,.9),'steel_brushed',.05,w=1.4)
    for y in(6,17):
        k.box((6.6,y,-.08),(2.9,5.2,.1),'steel_dark',.02,w=1.4)
        p=[(8.6,y,0),(8.6,y,3.2)]+[(8.6-1.1*(1-math.cos(a)),y,3.2+1.1*math.sin(a)) for a in np.linspace(.3,math.pi,8)]+[(6.4,y,2.7)]
        k.tube(p,.13,'steel',10,w=1.6); k.lathe([(.3,0),(.3,.1),(.18,.2),(.18,.7),(0,.7)],(8.6,y,0),'steel',14,w=1.6)
        for j in range(5): k.lathe([(0,0),(.85,0),(.9,.05),(0,.09)],(5.7,y+3.0+j*.32,.95),'ceramic_white',22,rot=(math.pi/2-.2,0,0),w=1.8)
    k.lights.append(dict(t='area',p=(8.6,L/2,7.4),sx=.2,sy=L-1,e=1.3,c=WARM)); k.box((8.5,L/2,7.5),(1.2,L,.14),'wood_dark',.03)
    y=1
    while y<L-1: y+=shelf_dish(k,8.4,y,7.58)
    k.tube([(5.05,.2,7.2),(5.05,L-.2,7.2)],.05,'steel_dark',7); 
    y=1
    while y<L-1.5: k.hangpan(5.05,y+.5,7.15,k.rng.uniform(.6,.9),k.rng.choice(['copper','copper','castiron']),k.rng.uniform(-.5,.5),1.6); y+=2.3
    return k
def B1():
    k=Kit(33); base(k,'steel_dark','steel_wall','steel_wall',pend='black_shade',px=(-1.3,1.3),pe=1.05)
    # steam pipework on the left wall
    for z,r in((3.6,.2),(4.5,.28),(5.6,.16)): k.pipe([(-5.0,0,z),(-5.0,L,z)],r,['copper_pipe','pipe','pipe_red'][int(z)%3],12,[((-5.0,y,z),'y') for y in np.arange(2,L,5)],w=1.5)
    for y in(3,9.5,15,21):
        k.pipe([(-5,y,3.6),(-5,y,2.2),(-4.6,y,1.9)],.13,'copper_pipe',10,w=1.8); k.gauge(-4.72,y+.9,4.5,.42,(math.pi/2,0,.75),2.4)
        k.lathe([(.55,-.05),(.62,0),(.55,.05),(.48,0),(.55,-.05)],(-4.55,y+2.2,4.5),'valve_red',18,rot=(math.pi/2,0,.5),w=2); k.tube([(-5,y+2.2,4.5),(-4.5,y+2.2,4.5)],.06,'steel',7,w=1.6)
    shelf(k,7.6,items=shelf_pans,led=1.2)
    strip_props(k,-1,['saucepan','tins','pot','towel','bottles'],1.2); strip_props(k,1,['pot','saucepan','tins','mill','bottles'],1.6)
    range_line(k,back='steel_wall')
    return k
def B2():
    k=Kit(44); base(k,'steel_dark',None,'tile_black',pend='copper',px=(1.3,-1.3))
    # brick wall with two wood-fired oven mouths
    segs=[(0,3.4),(8.6,15.4),(20.6,24)]
    for a,b in segs: k.box((-5.55,(a+b)/2,5.9),(.6,b-a,11.8),'brick',.0,w=1.2)
    for c in(6,18):
        k.box((-5.55,c,8.9),(.6,5.2,5.8),'brick',.0,w=1.2); 
        k.box((-5.6,c,.7),(.7,5.2,1.4),'stone',.02,w=1.3)
        n=14   # arch
        for i in range(n):
            a=math.pi*(i+.5)/n; k.box((-5.3,c+2.35*math.cos(a),2.4+2.9*math.sin(a)*1.05),(.95,.52,.78),'brick_arch',.04,tilt=(a-math.pi/2,0,0),w=1.6)
        pts=[(-6.0,c+2.6*math.cos(a),2.4+3.6*math.sin(a)) for a in np.linspace(0,math.pi,12)]
        k.sheet(lambda u,v,c=c:(-5.6-3.6*v,c+(2.5-1.0*v)*math.cos(math.pi*u),1.4+(4.2-1.4*v)*math.sin(math.pi*u)**.7),14,5,'soot',.8)
        k.box((-7.4,c,1.0),(3.9,5.2,.8),'ash',.0,w=.9); k.box((-9.1,c,3),(.1,5,4),'soot',.0,w=.5)
        for i in range(9): 
            y=c+k.rng.uniform(-1.3,1.3); k.tube([(-7.6+k.rng.uniform(-.5,.7),y-.7,1.55+.1*i%.4),(-7.4+k.rng.uniform(-.5,.7),y+.7,1.6+.16*(i%4))],k.rng.uniform(.13,.2),'ember',7)
        k.lights.append(dict(t='point',p=(-7.0,c,2.6),e=3.2,c=FIRE,r=.6))
    strip_props(k,-1,['boards','towel','bowls','tins'],.6,2.6); strip_props(k,-1,['tomato','garlic','jars','chili','bottles'],9.3,14); strip_props(k,-1,['mill','lemon'],21,22.4)
    strip_props(k,1,['pot','jars','saucepan','garlic','bottles','lemon'])
    range_line(k)
    return k
def C1():
    k=Kit(55); base(k,'brass','tile_black',None,splash='tile_black',pend='brass_shade')
    shelf(k,4.3,items=shelf_wine,led=1.1,mat='wood_dark'); shelf(k,7.6,items=shelf_wine,led=.8,mat='wood_dark')
    strip_props(k,-1,['plated','glasses','plates','mortar','plated']); strip_props(k,1,['plates','plated','bowls','glasses','lemon'])
    # tall steel fridges right
    k.box((7.0,L/2,-.5),(4.5,L,.9),'black_steel',.03)
    for i in range(5):
        y=2.4+i*4.8
        k.box((8.1,y,4.6),(5.4,4.72,9.0),'steel_brushed',.07,w=1.2)
        for s in(-1,1): k.box((5.36,y+s*1.18,4.6),(.12,2.26,8.7),'steel_brushed',.06,w=1.5); k.tube([(5.2,y+s*.25,3.2),(5.1,y+s*.25,3.4),(5.1,y+s*.25,6.4),(5.2,y+s*.25,6.6)],.06,'steel',7,w=1.6)
        k.box((5.33,y,9.0),(.1,1.2,.4),'display',.02,w=2)
    k.box((5.6,L/2,9.6),(1.0,L,.2),'steel_dark',.02); k.box((5.25,L/2,9.46),(.12,L-.4,.05),'led',.0,w=.5); k.lights.append(dict(t='area',p=(5.1,L/2,9.4),sx=.2,sy=L-1,e=1.3,c=LED))
    return k
def C2():
    k=Kit(66); base(k,'brass','wood_panel','tile_black',splash='tile_black',pend='brass_shade',px=(1.3,-1.3))
    shelf(k,4.2,items=shelf_dish,led=1.1,mat='steel_brushed',rail=True); shelf(k,7.4,items=shelf_kitchen,led=.8,mat='steel_brushed')
    y=1.0
    while y<L-1: k.ticket(-3.95,y,3.95,1.2,.62,k.rng.uniform(-.15,.15),2.2); y+=k.rng.uniform(.75,1.5)
    strip_props(k,-1,['plated','plates','bowls','mill']); strip_props(k,1,['plated','glasses','bottles','plates','plated'])
    k.box((6.95,L/2,-.55),(4.4,L,.9),'black_steel',.05,w=1.3)
    # plating pass with low heat lamps
    k.box((7.0,L/2,3.4),(2.6,L,.14),'steel_brushed',.03,w=1.4)
    y=1.0
    while y<L-1: y+=shelf_dish(k,6.6,y,3.47)
    for y in np.arange(2,L,4):
        k.pendant(6.4,y,6.4,.62,'copper',17,w=1.5,light=.35); k.plates(6.2,y,-.1,1,1.0,'ceramic_white',2); k.ball(6.2,y,.05,.35,k.rng.choice(['tomato','leaf','bread']),.6,14,2)
        k.box((5.9,y+2,1.6),(.14,.14,3.6),'brass',.03)
    return k
def F():
    """freezer: warm vestibule to frosted walk-in chamber. door plane y=10"""
    k=Kit(77); W='panel_frost'
    k.w=1.4
    for x in(-2.62,2.62): k.box((x,5,.05),(.17,10,.26),'steel_frost',.045,w=2)
    k.box((-5.55,5,8),(.3,10,18),'steel_brushed',.0); k.box((9.3,5,8),(.3,10,18),'steel_brushed',.0,w=.8)
    k.box((1.5,5,17),(18,10,.3),'soot',.0,w=.4)
    k.box((7,5,-.55),(4.5,10,.9),'black_steel',.05)
    k.box((-5.25,5,-.3),(1.12,10,.56),'steel_frost',.0)
    # door wall
    k.box((-6.0,10.2,8),(4.8,.8,18),W,.05,w=1.5); k.box((8.0,10.2,8),(8.8,.8,18),W,.05,w=1.5); k.box((0,10.2,12.8),(7.6,.8,8.6),W,.05,w=1.5)
    for x in(-3.75,3.75): k.box((x,9.75,4.2),(.5,.35,8.9),'steel_frost',.08,w=2.4)
    k.box((0,9.75,8.55),(8.0,.35,.55),'steel_frost',.08,w=2.4)
    for x in(-3.45,3.45): k.box((x,9.55,4.0),(.07,.06,7.9),'led_cold',.0,w=1)
    k.box((0,9.55,8.22),(6.8,.06,.07),'led_cold',.0,w=1)
    # icicles and frost lumps on the frame
    for i in range(46):
        x=k.rng.uniform(-3.4,3.4); h=k.rng.uniform(.15,.95)*(1.2-.6*abs(math.sin(x*2))); k.lathe([(0,-h),(.02,-h*.8),(.05+.03*h,-h*.2),(.09,0),(0,.02)],(x,9.7+k.rng.uniform(-.1,.12),8.3),'ice_prop',7,w=1.6)
    # open door leaf, left
    k.box((-4.6,7.2,4.2),(.55,5.0,8.6),W,.12,w=1.6); k.box((-4.28,5.2,4.2),(.12,.35,2.2),'steel',.05,w=2)
    # chamber
    for x in(-6.2,6.2): k.box((x,19,6),(.3,17,13),W,.0,w=1.1)
    k.box((0,27.2,6),(12.6,.3,13),W,.0,w=1.3); k.box((0,19,12.2),(12.6,17,.3),W,.0,w=.7)
    for x in(-5.2,5.2):
        for z in(2.6,5.6,8.6):
            k.box((x,19,z),(1.9,15.5,.12),'steel_frost',.03,w=1.4)
            y=12.4
            while y<26:
                h=k.rng.uniform(.8,1.8); d=k.rng.uniform(1.0,1.9); k.box((x+k.rng.uniform(-.1,.1),y+d/2,z+.06+h/2),(1.4,d,h),k.rng.choice(['box_white','box_blue','ice_prop','card']),.06,k.rng.uniform(-.06,.06),w=1.5); y+=d+k.rng.uniform(.15,.7)
        for y in(11.8,16.5,21.5,26.4): k.box((x*.83,y,4.6),(.14,.14,9.3),'steel_frost',.03)
    # evaporator fans on the back wall
    k.box((0,26.4,9.4),(7.5,1.4,2.8),'steel_frost',.1,w=1.6)
    for x in(-2.4,0,2.4):
        k.lathe([(1.02,0),(1.1,.1),(.98,.16),(.9,.05)],(x,25.7,9.4),'steel_dark',24,rot=(math.pi/2,0,0),w=1.6)
        for a in range(5): k.box((x+.42*math.cos(a*1.257),25.72,9.4+.42*math.sin(a*1.257)),(.8,.05,.34),'black',.01,tilt=(0,-a*1.257,0),w=1.4)
    for x in(-3,3): k.box((x,19,11.95),(.5,13,.1),'led_cold',.0,w=.5); k.lights.append(dict(t='area',p=(x,19,11.8),sx=.6,sy=13,e=3.0,c=COLD))
    # ice blocks heaps
    for i in range(16):
        s=k.rng.uniform(.4,.9); sg=k.rng.choice((-1,1)); k.round_box((sg*k.rng.uniform(3.0,3.9),k.rng.uniform(12,24),s/2),(s,s,s),'ice_prop',s*.17,k.rng.uniform(0,3),w=2,wob=.03)
    k.pendant(-1.3,3.2,7.4,1.15,'copper',17,w=1.6,light=.75)
    return k
ALL=dict(A1=A1,A2=A2,B1=B1,B2=B2,C1=C1,C2=C2,F=F)
if __name__=='__main__':
    for n,f in ALL.items():
        k=f(); print(n,'verts',k.n,'faces',len(k.F),'lights',len(k.lights))
