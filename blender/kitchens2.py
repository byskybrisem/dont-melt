# Two more kitchens: D = patisserie (cream, pink, mint, brass), E = night market (lanterns, coloured tubes, lacquer).
# All shapes are generated here; signs are abstract strokes, no real lettering or brands.
import math
import numpy as np
from kit import Kit, rotm
import modules as M
from modules import L, WARM, LED, base, shelf, strip_props, range_line
PINK=(1.0,.22,.50); CYAN=(.16,.80,1.0); AMBER=(1.0,.55,.16); RED=(1.0,.20,.08); DAY=(1.0,.86,.70)

# ---------- patisserie props
def cake(k,x,y,z,r=.62,layers=2,body='cream',top='frost_pink',stand=True,w=None):
    if stand:
        k.lathe([(0,0),(.34,0),(.32,.05),(.09,.14),(.08,.42),(.16,.5),(r*1.25,.54),(r*1.28,.60),(0,.60)],(x,y,z),'ceramic_white',16,w=w); z+=.60
    h=.27
    for i in range(layers):
        k.lathe([(0,0),(r,0),(r,h),(0,h)],(x,y,z+i*(h+.05)),body,18,w=w); k.lathe([(r*.985,h),(r*.985,h+.05)],(x,y,z+i*(h+.05)),'choco',18,w=w)
    t=z+layers*(h+.05); k.lathe([(r*1.02,-.10),(r*1.04,0),(r*.98,.05),(0,.07)],(x,y,t),top,18,w=w)
    for i in range(7): a=i*2*math.pi/7; k.lathe([(.11,0),(.08,.09),(0,.17)],(x+r*.80*math.cos(a),y+r*.80*math.sin(a),t+.04),'cream',5,w=w)
    k.ball(x,y,t+.05,.13,'cherry',.95,7,w)
    for i in range(3): a=i*2.1; k.ball(x+r*.36*math.cos(a),y+r*.36*math.sin(a),t+.05,.10,'cherry',.95,6,w)
def macaron(k,x,y,z,r,mat,w=None):
    k.lathe([(r*.85,0),(r,.07),(r*.99,.125),(r*.92,.155),(r*.99,.185),(r,.25),(r*.72,.31),(0,.32)],(x,y,z),mat,8,w=w)
MAC=['mac_pink','mac_mint','mac_lemon','mac_lilac','mac_choc']
def macaron_tower(k,x,y,z,n=6,w=None):
    R=k.rng
    k.lathe([(0,0),(.62,0),(.62,.06),(0,.06)],(x,y,z),'brass',22,w=w); z+=.06
    for j in range(n):
        r=.50*(1-j/(n+.6)); m=max(1,int(round(2*math.pi*r/.26))) if r>.12 else 1
        for i in range(m): a=2*math.pi*(i+.5*(j%2))/m; rr=r if m>1 else 0; macaron(k,x+rr*math.cos(a),y+rr*math.sin(a),z+j*.27,.15,MAC[(i+j*2)%5],w)
def cupcake(k,x,y,z,top='frost_pink',w=None):
    k.lathe([(0,0),(.15,0),(.21,.22),(0,.22)],(x,y,z),'choco',9,w=w); k.lathe([(.22,.20),(.23,.28),(.17,.36),(.18,.40),(.10,.50),(0,.60)],(x,y,z),top,8,w=w); k.ball(x,y,z+.56,.06,'cherry',1,5,w)
def croissant(k,x,y,z,a,s=1,w=None):
    p=[];r=[]
    for i in range(9): t=(i/8-.5)*2.5; p.append((x+s*.34*(math.cos(a)*math.sin(t)-math.sin(a)*(1-math.cos(t))),y+s*.34*(math.sin(a)*math.sin(t)+math.cos(a)*(1-math.cos(t))),z+.12*s)); r.append(s*(.045+.105*math.cos(t*.62)**2)*(1+.12*(i%2)))
    k.tube(p,r,'pastry',9,w=w)
def mixer(k,x,y,z,mat='enamel_pink',side=1,w=None):
    k.box((x,y,z+.1),(1.0,1.9,.2),mat,.09,w=w); k.box((x,y+.62,z+.95),(.62,.6,1.6),mat,.2,w=w); k.box((x,y-.05,z+1.9),(.72,2.0,.66),mat,.28,w=w)
    k.lathe([(.0,0),(.35,0),(.56,.2),(.66,.72),(.69,.75),(.63,.75),(.5,.2),(0,.1)],(x,y-.5,z+.2),'steel',26,w=w); k.tube([(x,y-.5,z+1.6),(x,y-.5,z+.55)],.05,'steel',8,w=w); k.lathe([(.38,0),(.38,.06)],(x-.0,y-1.05,z+1.9),'brass',18,rot=(math.pi/2,0,0),w=w)
def dome(k,x,y,z,r=.6,w=None):   # brass cloche, reads better than glass once baked
    k.lathe([(r*1.1,0),(r*1.1,.05),(r,.06),(r*.97,.4),(r*.75,.72),(r*.35,.90),(.06,.94),(.06,1.0),(.10,1.06),(0,1.12)],(x,y,z),'brass',28,w=w)
def rolling_pin(k,x,y,z,a,w=None):
    d=np.array([math.cos(a),math.sin(a),0]); c=np.array([x,y,z+.13]); k.tube([c-d*.75,c+d*.75],.13,'wood_board',14,w=w)
    for s in(-1,1): k.tube([c+s*d*.75,c+s*d*.80,c+s*d*1.05],[.05,.06,.045],'wood_dark',8,w=w)
def tray(k,side,y,kind,w):
    c=side*3.72; k.box((c,y+.95,.05),(1.35,1.9,.07),'brass' if kind!='croissant' else 'steel_dark',.03,w=w)
    for i in range(3):
        for j in range(4):
            X=c+(i-1)*.42; Y=y+.28+j*.45
            if kind=='cupcake': cupcake(k,X,Y,.09,['frost_pink','cream','frost_mint'][(i+j)%3],w)
            elif kind=='macaron': macaron(k,X,Y,.09,.17,MAC[(i*2+j)%5],w)
            elif i<2 and j<3: croissant(k,c+(i-.5)*.62,y+.35+j*.58,.09,.4+.2*i,1.05,w)
def pastry_strip(k,side,kinds,y0=.7,y1=L-.8):
    R=k.rng; y=y0; w=3.0; q=0
    while y<y1:
        t=kinds[q%len(kinds)]; q+=1; x=side*R.uniform(3.6,3.8)
        if t=='cake': cake(k,x,y+.85,0,R.uniform(.52,.62),R.choice([2,3]),R.choice(['cream','choco','sponge']),R.choice(['frost_pink','cream','frost_mint','choco']),True,w); y+=2.0
        elif t=='tower': macaron_tower(k,x,y+.7,0,6,w); y+=1.7
        elif t in('cupcake','macaron','croissant'): tray(k,side,y,t,w); y+=2.25
        elif t=='mixer': mixer(k,x,y+1.1,0,R.choice(['enamel_pink','enamel_mint']),side,w); y+=2.5
        elif t=='dome': k.lathe([(0,0),(.75,0),(.78,.06),(0,.07)],(x,y+.8,0),'marble',24,w=w); dome(k,x,y+.8,.07,.6,w); y+=1.9
        elif t=='pin':
            k.box((x,y+1.0,.05),(1.4,1.8,.1),'marble',.04,w=w); rolling_pin(k,x-.1*side,y+1.0,.1,1.2,w); k.ball(x+.3*side,y+1.45,.1,.26,'dough',.75,14,w); y+=2.2
        elif t=='eggs':
            k.bowl(x,y+.7,0,.72,.45,'ceramic_blue',w)
            for i in range(7): k.ball(x+R.uniform(-.33,.33),y+.7+R.uniform(-.33,.33),.17+.1*(i%3),.17,'egg',1.25,11,w)
            y+=1.7
        elif t=='jars':
            for i in range(3): k.jar(side*(3.45+.3*(i%2)),y+.4+i*.7,0,R.uniform(1.0,1.5),.33,['jar_pink','jar_pasta','jar_mint'][i%3],'brass',w)
            y+=2.3
        y+=R.uniform(.25,.7)
def shelf_pastry(k,x,y,z):
    R=k.rng; t=R.random(); w=1.5
    if t<.30: cake(k,x,y+.5,z,.46,2,R.choice(['cream','choco','sponge']),R.choice(['frost_pink','cream','frost_mint']),True,w); return 1.6
    if t<.48: macaron_tower(k,x,y+.5,z,4,w); return 1.6
    if t<.66:
        for i in range(3): k.jar(x,y+i*.66,z,R.uniform(.9,1.4),.29,R.choice(['jar_pink','jar_pasta','jar_mint','jar_amber']),'brass',w)
        return 2.1
    if t<.82: k.plates(x,y+.4,z,R.randint(5,10),.66,'ceramic_white',w); return 1.6
    for i in range(3): cupcake(k,x,y+i*.5,z,R.choice(['frost_pink','cream','frost_mint']),w)
    return 1.7
def D1():
    k=Kit(101); base(k,'brass','tile_pink','tile_cream',splash='marble',pend='enamel_pink',pe=.8)
    shelf(k,4.2,items=shelf_pastry,led=1.25,mat='marble'); shelf(k,7.5,items=shelf_pastry,led=.9,mat='marble')
    pastry_strip(k,-1,['cake','jars','tower','pin','cupcake','dome']); pastry_strip(k,1,['macaron','cake','eggs','croissant','cake','cupcake'])
    # lit display case along the right
    k.box((6.95,L/2,-.55),(4.4,L,.9),'marble',.05,w=1.3); k.box((8.6,L/2,3.0),(.16,L,6.2),'mirror_dark',.0,w=.8)
    for z in(1.5,3.3,5.1):
        k.box((7.2,L/2,z),(2.6,L,.09),'marble',.02,w=1.3); k.box((5.96,L/2,z-.07),(.07,L-.3,.05),'led',.0,w=.5)
        k.lights.append(dict(t='area',p=(6.4,L/2,z-.12),sx=.3,sy=L-.5,e=.75,c=DAY)); y=.9
        while y<L-1: y+=shelf_pastry(k,6.7,y,z+.05)
    k.box((7.2,L/2,6.7),(3.2,L,.35),'enamel_pink',.08,w=1.2); k.tube([(5.75,.1,6.5),(5.75,L-.1,6.5)],.06,'brass',8,w=1.4)
    return k
def D2():
    k=Kit(102); base(k,'brass','tile_mint','tile_cream',splash='marble',pend='enamel_mint',px=(1.3,-1.3),pe=.75)
    # tall arched windows with morning light on the left
    for c in(5.5,17.5):
        n=20; pts=[]
        for i in range(n+1): a=math.pi*i/n; pts.append((c+1.9*math.cos(a),5.6+1.9*math.sin(a)))
        pts=[(c+1.9,2.9)]+pts+[(c-1.9,2.9)]
        k.add([(-5.38,py,pz) for py,pz in pts],[list(range(len(pts)))[::-1]],'daylight',.7)
        k.tube([(-5.32,py,pz) for py,pz in pts],.10,'white_wood',7,w=1.6); k.box((-5.28,c,2.85),(.5,4.3,.14),'marble',.03,w=1.8)
        k.box((-5.33,c,5.2),(.08,.09,4.6),'white_wood',.01,w=1.4)
        for z in(4.2,5.6): k.box((-5.33,c,z),(.08,3.75,.08),'white_wood',.01,w=1.4)
        k.lights.append(dict(t='area',p=(-5.0,c,5.0),sx=.5,sy=3.6,e=5.2,c=DAY))
        for i in range(3): k.lathe([(0,0),(.2,0),(.27,.45),(.25,.45),(0,.4)],(-5.1,c-1.2+i*1.2,2.93),'terracotta',14,w=2); [k.ball(-5.1+.12*math.cos(a),c-1.2+i*1.2+.12*math.sin(a),3.35+.08*j,.17,'leaf',1,8,1.8) for j,a in enumerate((0,1.6,3.1,4.7))]
    shelf(k,8.0,items=shelf_pastry,led=1.1,mat='marble')
    pastry_strip(k,-1,['mixer','eggs','croissant','jars','cake']); pastry_strip(k,1,['tower','cupcake','cake','dome','pin','macaron'],1.0)
    # copper kettles and a cooling rack on the right
    k.box((6.95,L/2,-.55),(4.4,L,.9),'marble',.05,w=1.3); k.box((9.1,L/2,2.4),(.12,L,5.4),'tile_mint',.0)
    for z in(4.0,): shelf(k,z,x0=7.4,d=1.6,items=None,led=0,mat='marble')
    y=1.2
    while y<L-1.4: k.pot(6.7,y+.4,-.1,k.rng.uniform(.8,1.05),k.rng.uniform(1.0,1.6),'copper',True,True,1.6,math.pi/2); y+=2.7
    y=1.0
    while y<L-1: y+=shelf_pastry(k,8.1,y,4.07)
    k.lights.append(dict(t='area',p=(7.2,L/2,7.0),sx=.6,sy=L-1,e=2.0,c=DAY)); k.box((7.2,L/2,7.15),(1.0,L,.16),'white_wood',.03); k.tube([(5.05,.2,7.1),(5.05,L-.2,7.1)],.05,'brass',7)
    y=1.
    while y<L-1.5: (k.hangpan(5.05,y+.5,7.05,k.rng.uniform(.6,.85),'copper',k.rng.uniform(-.5,.5),1.6) if int(y)%2 else k.ladle(5.05,y+.4,7.05,2.0,'brass',.26,1.5)); y+=1.9
    return k

# ---------- night market props
def lantern(k,x,y,z,r=.62,mat='lantern_red',e=.9,c=RED,top=17,w=None):
    n=9; prof=[(r*.45,-r*1.15)]+[(r*(.45+.55*math.sin(math.pi*(i+.5)/n))*(1.0 if i%2 else .955),-r*1.1+2.2*r*(i+.5)/n) for i in range(n)]+[(r*.45,r*1.15)]
    k.lathe(prof,(x,y,z),mat,22,w=w)
    for s in(-1,1): k.lathe([(0,s*r*1.12-.05),(r*.5,s*r*1.12-.05),(r*.5,s*r*1.12+.07),(0,s*r*1.12+.07)],(x,y,z),'black',16,w=w)
    k.tube([(x,y,z+r*1.2),(x,y,top)],.03,'black',4,w=.3); k.tube([(x,y,z-r*1.2),(x,y,z-r*1.75)],[.05,.03],'cloth_red',5,w=w)
    k.lights.append(dict(t='spot',p=(x,y,z-r*1.9),e=e*.42,c=c,r=.5,size=1.9))
def tube_sign(k,x,y,z,s,col,side=-1,w=None):
    """abstract glowing strokes on a dark board; shape picked by seed"""
    R=k.rng; k.box((x,y,z),(.12,s*1.5,s*1.9),'black',.04,w=1.2); X=x+(.14 if side<0 else -.14); t=R.randint(0,4); m='neon_'+col
    P=lambda pts,r=.05: k.tube([(X,y+a*s,z+b*s) for a,b in pts],r,m,7,w=w)
    circ=lambda cy,cz,r,a0=0,a1=6.2832,n=22: [(cy+r*math.cos(a0+(a1-a0)*i/n),cz+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
    if t==0: P(circ(0,.1,.5)); P([(-.3,.1),(.3,.1)]); P([(-.42,-.72),(.42,-.72)])
    elif t==1: P([(-.5,.2),(.5,.2)]); P(circ(0,.2,.5,math.pi,2*math.pi,14)); [P([(a,.4),(a+.08,.55),(a-.04,.68),(a+.05,.82)],.04) for a in(-.25,0,.25)]; P([(-.25,-.4),(.25,-.4)])
    elif t==2: P([(-.45,-.6),(0,.65),(.45,-.6)]); P([(-.28,-.1),(.28,-.1)]); P(circ(0,.75,.09,n=10),.04)
    elif t==3: P(circ(0,.35,.34)); P([(0,0),(0,-.8)]); P([(-.35,-.35),(.35,-.35)])
    else: [P([(-.45+.08*i,.6-.32*i),(.45-.08*i,.6-.32*i)]) for i in range(5)]
    c={'pink':PINK,'cyan':CYAN,'amber':AMBER}[col]; k.lights.append(dict(t='point',p=(x+(.9 if side<0 else -.9),y,z),e=1.0*s,c=c,r=.5))
def noren(k,x,y0,y1,z,mat='cloth_indigo',n=4,h=1.5,w=None):
    k.tube([(x,y0-.1,z),(x,y1+.1,z)],.05,'wood_dark',7,w=w); d=(y1-y0)/n
    for i in range(n):
        ph=k.rng.uniform(0,6); k.sheet(lambda u,v,i=i,ph=ph:np.array([x+.06*math.sin(u*7+ph)*(.2+v),y0+d*(i+.04+.92*u),z-h*v]),8,6,mat,w)
def steamer(k,x,y,z,r=.75,n=3,w=None):
    for i in range(n): k.lathe([(0,0),(r,0),(r*1.03,.03),(r*1.03,.09),(r,.11),(r,.30),(r*1.03,.32),(r*1.03,.38),(0,.38)],(x,y,z+i*.39),'bamboo',26,w=w)
    k.lathe([(r*1.02,0),(r,.08),(r*.6,.2),(0,.25)],(x,y,z+n*.39),'bamboo',26,w=w); k.tube([(x-.15,y,z+n*.39+.22),(x,y,z+n*.39+.36),(x+.15,y,z+n*.39+.22)],.035,'bamboo',6,w=w)
def skewers(k,side,y,w):
    c=side*3.7; k.box((c,y+.9,.06),(1.3,1.8,.10),'lacquer_black',.04,w=w)
    for i in range(5):
        Y=y+.25+i*.34; k.tube([(c-.62,Y,.2),(c+.6,Y,.2)],.022,'bamboo',5,w=w)
        for j in range(3): k.ball(c-.34+j*.29,Y,.10,.135,[['mac_pink','cream','frost_mint'],['sear2','sear2','sear2']][i%2][j],.95,10,w)
def ramen(k,x,y,z,w):
    k.bowl(x,y,z,.72,.55,'lacquer_red',w); k.lathe([(.66,.44),(0,.45)],(x,y,z),'broth',24,w=w); k.ball(x-.2,y+.1,z+.36,.19,'egg',.7,10,w); k.ball(x-.2,y+.1,z+.41,.10,'yolk',.8,8,w)
    for i in range(3): k.lathe([(.12,.45),(.12,.48),(0,.485)],(x+.2+.05*i,y-.22+.16*i,z),'leaf',9,w=w)
    k.tube([(x+.2,y-.6,z+.58),(x+.5,y+.75,z+.66)],.025,'wood_dark',5,w=w); k.tube([(x+.3,y-.6,z+.58),(x+.6,y+.72,z+.66)],.025,'wood_dark',5,w=w)
def market_strip(k,side,kinds,y0=.7,y1=L-.8):
    R=k.rng; y=y0; w=3.0; q=0
    while y<y1:
        t=kinds[q%len(kinds)]; q+=1; x=side*R.uniform(3.6,3.8)
        if t=='steamer': steamer(k,x,y+.85,0,.72,R.randint(2,4),w); y+=1.95
        elif t=='ramen': ramen(k,x,y+.8,0,w); y+=1.8
        elif t=='skewers': skewers(k,side,y,w); y+=2.05
        elif t=='bottles':
            for i in range(4): k.bottle(side*(3.35+.62*(i%2)),y+.35+.5*i,0,R.uniform(1.9,2.7),.25,R.choice(['glass_green','glass_blue','glass_brown']),R.choice(['label','label_red']),w)
            y+=2.4
        elif t=='pot': k.pot(side*3.75,y+.95,0,.82,1.2,'castiron',True,True,w,math.pi/2); y+=2.1
        elif t=='orange':
            k.bowl(x,y+.7,0,.78,.5,'lacquer_black',w)
            for i in range(8): k.ball(x+R.uniform(-.36,.36),y+.7+R.uniform(-.36,.36),.2+.14*(i%3),.21,'orange',.9,11,w,'leaf' if i%3==0 else None)
            y+=1.9
        elif t=='bowls': k.bowls(x,y+.7,0,R.randint(3,6),.68,R.choice(['lacquer_red','ceramic_blue','lacquer_black']),w); y+=1.8
        elif t=='box': [k.box((x,y+.75,.18+.34*j),(1.05-.02*j,1.15,.32),['lacquer_red','lacquer_black'][j%2],.05,w=w) for j in range(3)]; y+=1.8
        y+=R.uniform(.25,.75)
def shelf_market(k,x,y,z):
    R=k.rng; t=R.random(); w=1.5
    if t<.42: 
        for i in range(3): k.bottle(x+R.uniform(-.12,.12),y+i*.6,z,R.uniform(1.8,2.4),.24,R.choice(['glass_green','glass_blue','glass_brown']),R.choice(['label','label_red','label2']),w)
        return 1.95
    if t<.6: k.bowls(x,y+.2,z,R.randint(3,6),.6,R.choice(['lacquer_red','ceramic_blue','ceramic_sand']),w); return 1.55
    if t<.75: steamer(k,x,y+.3,z,.6,2,w); return 1.6
    if t<.9:
        for i in range(3): k.jar(x,y+i*.64,z,R.uniform(.9,1.3),.28,R.choice(['jar_amber','ceramic_dark','jar_pink']),'wood_dark',w)
        return 2.0
    for i in range(3): k.tin(x,y+i*.56,z,.24,R.uniform(.6,.9),R.choice(['tin_red','tin_blue','tin_gold']),w)
    return 1.8
def alley(k,seed_cols):
    """right side: a narrow street at night"""
    R=k.rng; k.box((6.95,L/2,-.55),(4.4,L,.9),'lacquer_black',.05,w=1.2); y=0; q=0
    while y<L-.1:
        d=min(R.uniform(4.5,6.5),L-y); d=L-y if L-y-d<2.5 else d; k.box((9.5,y+d/2,7),(1.0,d-.06,16),['wall_indigo','brick','wood_panel','wall_plum'][q%4],.0,w=.9)
        for z in(3.6,7.0,10.4):
            for j in range(max(1,int(d//2.4))):
                yy=y+(j+.5)*d/max(1,int(d//2.4)); lit=R.random()<.62; k.box((8.96,yy,z),(.12,1.5,1.9),R.choice(['window_warm','window_warm','window_cool']) if lit else 'black',.02,w=.7)
                for a in(-.75,0,.75): k.box((8.86,yy+a,z),(.08,.08,2.0),'wood_dark',.01,w=.6)
                if lit and z<4: k.lights.append(dict(t='area',p=(8.6,yy,z),sx=1.0,sy=1.4,e=1.6,c=WARM))
        k.box((8.4,y+d/2,5.5),(1.6,d-.3,.12),'wood_dark',.03,w=.8); y+=d; q+=1
    for i,c in enumerate(seed_cols): tube_sign(k,8.0,2.2+i*L/len(seed_cols),5.2+.9*(i%2),1.15,c,1,1.6)
def string_lights(k,x0,x1,z,w=.8):
    for y in(4,12,20):
        p=[(x0+(x1-x0)*t,y+.6*math.sin(t*3),z-1.1*math.sin(math.pi*t)) for t in np.linspace(0,1,15)]; k.tube(p,.022,'black',4,w=.4)
        for q in p[1:-1:2]: k.ball(q[0],q[1],q[2]-.2,.10,'bulb',1,7,w)
def tint(k,n,c):
    for l in k.lights[-n:]: l['c']=c
def E1():
    k=Kit(201); base(k,'lacquer_red','wall_indigo',None,splash='lacquer_black',ceil=False,pend=None)
    k.box((1.5,L/2,19),(22,L,.3),'night',.0,w=.2)
    for i,y in enumerate((2,6,10,14,18,22)): lantern(k,(-2.9 if i%2 else 2.9),y,8.6+.5*(i%3),.74,'lantern_red' if i%3!=1 else 'lantern_white',2.6,RED if i%3!=1 else WARM,19,1.4)
    shelf(k,4.2,items=shelf_market,led=1.0,mat='wood_dark'); tint(k,1,(1.0,.42,.20))
    for i,c in enumerate(('pink','amber','cyan')): tube_sign(k,-5.3,3.6+i*8,7.4,1.35,c,-1,1.8)
    for a in(6.0,14.0): noren(k,-4.0,a,a+3.6,8.6,'cloth_red',4,1.7,1.5)
    market_strip(k,-1,['steamer','ramen','orange','bottles','skewers']); market_strip(k,1,['ramen','box','skewers','steamer','bowls','bottles'])
    alley(k,['cyan','pink','amber']); string_lights(k,-5.2,8.6,12.5)
    return k
def E2():
    k=Kit(202); base(k,'lacquer_red','wall_plum',None,splash='lacquer_black',ceil=False,pend=None)
    k.box((1.5,L/2,19),(22,L,.3),'night',.0,w=.2)
    # back-lit bottle wall
    for y in np.arange(1.5,L,3): k.box((-5.34,y,6.0),(.06,2.7,5.4),'panel_glow',.0,w=.7)
    k.lights.append(dict(t='area',p=(-4.9,L/2,6),sx=.4,sy=L-1,e=2.0,c=(.55,.35,1.0)))
    for z in(3.6,5.5,7.4): shelf(k,z,d=1.2,items=shelf_market if z!=5.5 else M.shelf_wine,led=.5,mat='lacquer_black'); tint(k,1,{3.6:(1.0,.40,.30),5.5:(.75,.35,1.0),7.4:(.30,.55,1.0)}[z])
    for i,y in enumerate((3,9,15,21)): lantern(k,(1.9 if i%2 else -1.9),y,9.0,.9,'lantern_white',3.0,WARM,19,1.4)
    market_strip(k,-1,['box','bottles','pot','ramen','orange']); market_strip(k,1,['skewers','pot','ramen','bowls','orange'])
    alley(k,['amber','pink','cyan','pink'])
    for a in(1.0,9.0,17.0): noren(k,4.95,a,a+5.0,8.2,'cloth_red',5,1.4,1.3)
    return k
MATS=dict(
 cream=((.80,.72,.58),0,.5,'speck2',0), sponge=((.62,.40,.18),0,.85,'speck2',0), frost_pink=((.82,.30,.36),0,.35,None,0), frost_mint=((.36,.66,.52),0,.35,None,0), choco=((.10,.042,.02),0,.25,None,0), cherry=((.50,.012,.02),0,.08,None,0),
 mac_pink=((.80,.30,.38),0,.6,None,0), mac_mint=((.38,.66,.48),0,.6,None,0), mac_lemon=((.82,.66,.26),0,.6,None,0), mac_lilac=((.48,.36,.66),0,.6,None,0), mac_choc=((.22,.10,.05),0,.6,None,0), pastry=((.60,.30,.09),0,.45,'noise',0), dough=((.78,.68,.50),0,.7,None,0), egg=((.80,.66,.50),0,.4,'speck2',0),
 marble=((.70,.67,.63),0,.14,'marble',0), tile_pink=((.60,.27,.26),0,.16,'tile',0), tile_mint=((.24,.44,.36),0,.16,'tile',0), enamel_pink=((.72,.24,.26),0,.14,None,0), enamel_mint=((.26,.52,.42),0,.14,None,0), jar_pink=((.62,.20,.24),0,.08,'noise',0), jar_mint=((.24,.48,.38),0,.08,'noise',0), white_wood=((.72,.68,.61),0,.45,None,0), terracotta=((.46,.17,.08),0,.7,'noise',0), mirror_dark=((.30,.24,.20),1,.2,'smudge',0), daylight=((1,1,1),0,.5,None,(1.0,.86,.68,4.2)),
 lantern_red=((1,1,1),0,.6,None,(1.0,.075,.02,1.5)), lantern_white=((1,1,1),0,.6,None,(1.0,.50,.18,1.6)), neon_pink=((1,1,1),0,.5,None,(1.0,.08,.36,5)), neon_cyan=((1,1,1),0,.5,None,(.06,.62,1.0,4.5)), neon_amber=((1,1,1),0,.5,None,(1.0,.36,.04,5)),
 lacquer_red=((.36,.018,.012),0,.10,None,0), lacquer_black=((.016,.014,.017),0,.10,'smudge',0), bamboo=((.52,.34,.14),0,.55,'wood',0), cloth_red=((.42,.03,.025),0,.95,'cloth',0), cloth_indigo=((.03,.05,.16),0,.95,'cloth',0), wall_indigo=((.022,.028,.075),0,.8,'noise',0), wall_plum=((.055,.016,.045),0,.7,'noise',0), night=((.008,.009,.018),0,.9,None,0),
 broth=((.40,.17,.04),0,.06,'noise',0), yolk=((.85,.36,.03),0,.3,None,0), sear2=((.26,.10,.04),0,.4,'noise',0), orange=((.80,.27,.02),0,.4,'speck',0), glass_blue=((.012,.05,.14),0,.05,None,0), label_red=((.45,.03,.02),0,.6,'label3',0), window_warm=((1,1,1),0,.5,None,(1.0,.55,.20,1.3)), window_cool=((1,1,1),0,.5,None,(.35,.62,1.0,.9)), panel_glow=((1,1,1),0,.5,None,(.50,.22,.95,.8)),
)
M.ALL.update(D1=D1,D2=D2,E1=E1,E2=E2)
