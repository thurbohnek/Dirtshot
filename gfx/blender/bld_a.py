"""buildings for bldSprite: every picture covers x +-(w/2+pad), up h+pad, bottom edge = ground line (pad 20, mill 175)"""
from bld_lib import *
WH=(.78,.75,.68)
def out(n,w,h,yf,s=1.5,pad=20,**k): shotbox('bld_'+n,-w/2-pad,w/2+pad,h+pad,0,s,yf,**k)
def tiles(name,a,b,sl,bw=.9,bh=.62,rough=.75): return bricks(name,a,b,[q*.18 for q in a],bw,bh,lambda g,x,y,z:g.n('CombineXYZ',i0=x,i1=g.ma('DIVIDE',z,math.sin(sl)),i2=0.),.035,1.,rough)
def sideroof(X,Y,z0,z1,mt,ov=.0,th=.35,snow=None):
    """ridge along x; eaves at y=+-Y height z0, ridge z1"""
    v=[(s*X,y,z) for y,z in((-Y,z0),(0,z1),(Y,z0)) for s in(-1,1)]; o=mesh('rf',v,[[0,1,3,2],[2,3,5,4]],mt,False); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=th; m.offset=1; return o
def gableprism(X,Y,z0,z1,mt): 
    o=mesh('gp',[(-X,-Y,z0),(X,-Y,z0),(0,-Y,z1),(-X,Y,z0),(X,Y,z0),(0,Y,z1)],[[0,1,2],[3,5,4]],mt,False); return o
def frontroof(X,Y0,Y1,z0,z1,mt,trim,th=.4,bw=.75):
    """gable towards the viewer: planes seen from the edge, with barge boards"""
    v=[(x,y,z) for x,z in((-X,z0),(0,z1),(X,z0)) for y in(Y0,Y1)]; o=mesh('fr',v,[[0,2,3,1],[2,4,5,3]],mt,False); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=th; m.offset=0
    for s in(-1,1): beam((s*(X+.05),Y0-.1,z0-.2),(0,Y0-.1,z1-.12),bw,trim,.25,.04)
def door(x,w,h,y,mt,fr,z0=0,pane=None):
    box('d',(w,.2,h),(x,y-.05,z0+h/2),(0,0,0),mt,.04); [box('df',(.24,.45,h+.24),(x+s*(w/2+.12),y-.12,z0+h/2+.12),(0,0,0),fr,.03) for s in(-1,1)]; box('df',(w+.6,.5,.26),(x,y-.13,z0+h+.13),(0,0,0),fr,.03)
    for z in(.28,.70): box('p',(w*.62,.12,h*.30),(x,y-.17,z0+h*z),(0,0,0),pane if pane and z>.5 else mt,.05)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.13,location=(x+w*.36,y-.3,z0+h*.48)); bpy.context.object.data.materials.append(bl.mat('kn',(.7,.5,.2),.25,1))
def chimney(x,y,z0,z1,mt,cap): box('ch',(1.7,1.7,z1-z0),(x,y,(z0+z1)/2),(0,0,0),mt,.05); box('cc',(2.1,2.1,.35),(x,y,z1),(0,0,0),cap,.05); [cyl(.3,.7,(x+q,y,z1+.4),cap,seg=16) for q in(-.4,.4)]
def ridge(X,z,mt): box('rg',(2*X,.6,.35),(0,0,z+.2),(0,0,0),mt,.1)
def shrubs(xs,y,seed=3,s=1.):
    r=np.random.default_rng(seed); lm=leafmat('lf',.25); P=[];O=[]
    for x in xs:
        n=700; u=r.standard_normal((n,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); R=s*r.uniform(.8,1.2); P.append(u*R*r.random((n,1))**.25*[1.15,.8,.9]+[x,y,R*.62]); O.append(u)
    P=np.vstack(P); m=P[:,2]>0; leaves(P[m],.30,('#2c5a1c','#4c8a28','#76ab38'),r,lm,np.vstack(O)[m])
def house_0():  # red clapboard, slate roof across, little front gable
    w=17; Y=6; wall=planks('w',(.50,.045,.03),.55,False,.15); wt=paint('t',WH,.4,.3,.55); gl=glass(); sl=math.atan2(6,7.2); rf=tiles('r',(.10,.11,.13),(.17,.18,.20),sl); st=bricks('st',(.30,.29,.28),(.42,.40,.37)); br=bricks('br',(.36,.10,.05),(.48,.17,.09))
    box('b',(16.4,12,8.6),(0,0,4.9),(0,0,0),wall,0); box('pl',(16.8,12.4,1.0),(0,0,.5),(0,0,0),st,.05); sideroof(9.7,7.3,8.2,14.2,rf); box('fa',(19.4,.25,.55),(0,-7.35,8.25),(0,0,0),wt,.04); ridge(9.7,14.25,rf)
    [box('co',(.6,.6,8),(s*8.1,-6,5),(0,0,0),wt,.04) for s in(-1,1)]; chimney(5.2,1.2,11,14.4,br,st)
    gm=planks('w2',(.50,.045,.03),.55,False,.15); box('g',(5.6,3,9.5),(0,-5.6,5.6),(0,0,0),gm,0); gableprism(2.8,7.1,10.2,13.2,gm); frontroof(3.6,-7.9,0,9.7,13.6,rf,wt,.3,.5); [box('co',(.45,.5,9.6),(s*2.7,-7.1,5.2),(0,0,0),wt,.04) for s in(-1,1)]
    window(0,9.3,1.7,1.7,-7.1,wt,gl); door(0,2.1,4.4,-7.1,planks('dr',(.05,.16,.17),.4),wt,.9,gl); box('stp',(3.4,1.6,.9),(0,-7.6,.45),(0,0,0),st,.06)
    [window(x,5.2,2.4,2.8,-6.,wt,gl) for x in(-5.4,5.4)]; shrubs((-6.6,-4.6,4.4,6.8),-6.8); out('house_0',170,150,-7.)
def house_1():  # cream plaster, terracotta roof, gable to the front, shutters
    pl=rough_('pl',(.62,.50,.33),(.80,.69,.50),1.,.25,.9,dirt=.35); tr=paint('t',(.33,.17,.085),.3,.3,.6); gl=glass(); sl=math.atan2(5.8,9.6); rf=tiles('r',(.42,.12,.05),(.60,.22,.10),sl); st=bricks('st',(.34,.30,.25),(.50,.45,.38),bw=1.3,bh=.55); sh=planks('sh',(.06,.20,.13),.35,False,.1)
    box('b',(15.6,12,9),(0,0,4.5),(0,0,0),pl,0); gableprism(7.8,6.,9,14.,pl); box('pl',(16.2,12.5,1.5),(0,0,.75),(0,0,0),st,.05); [box('q',(.9+.5*(k%2),.5,.62),(s*(7.5-.25*(k%2)),-5.95,1.9+k*.72),(0,0,0),st,.06) for s in(-1,1) for k in range(10)]
    frontroof(9.7,-7.1,6.6,7.9,14.6,rf,tr,.45,.62)
    n=26   # tile ends along the edge
    for s in(-1,1):
        for k in range(n): f=(k+.5)/n; cyl(.22,.5,(s*9.8*(1-f),-7.15,8.15+6.75*f),rf,(D(90),0,0),10)
    chimney(-4.6,2,10,14.6,pl,rf)
    [ (window(x,4.6,2.2,2.9,-6.,tr,gl), [box('sh',(1.15,.16,3.1),(x+s*1.95,-6.15,4.6),(0,0,0),sh,.04) for s in(-1,1)]) for x in(-4.6,4.6)]; window(0,10.6,1.8,1.9,-6.,tr,gl); door(0,2.3,4.7,-6.,planks('dr',(.28,.13,.06),.42),tr,.6,gl)
    beam((-1.9,-7.4,6.4),(1.9,-7.4,6.4),.3,tr); o=mesh('aw',[(-2.2,-7.8,6.1),(2.2,-7.8,6.1),(2.2,-6,7.2),(-2.2,-6,7.2)],[[0,1,2,3]],rf,False); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.25; box('stp',(3.2,1.2,.6),(0,-6.6,.3),(0,0,0),st,.06)
    [box('fb',(2.6,.6,.5),(x,-6.6,2.55),(0,0,0),tr,.05) for x in(-4.6,4.6)]; r=np.random.default_rng(1); [ (bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=6,radius=r.uniform(.14,.24),location=(x+r.uniform(-1.2,1.2),-6.7,2.95+r.uniform(0,.25))),bpy.context.object.data.materials.append(m_)) for x in(-4.6,4.6) for k in range(9) for m_ in[bl.mat('fl',[(.75,.05,.06),(.85,.45,.04),(.10,.28,.05)][k%3],.6)]]
    out('house_1',170,150,-6.2)
def house_2():  # blue-grey boards, porch with posts, dormer
    wall=planks('w',(.10,.21,.31),.5,False,.12); wt=paint('t',WH,.4,.3,.55); gl=glass(); sl=math.atan2(5.4,7.4); rf=tiles('r',(.17,.11,.08),(.27,.19,.14),sl); st=bricks('st',(.33,.30,.27),(.45,.42,.37)); fl=planks('fl',(.40,.28,.17),.5)
    box('b',(16.2,12,8.4),(0,0,4.9),(0,0,0),wall,0); sideroof(9.5,7.6,8.6,14.0,rf); ridge(9.5,14.05,rf); box('fa',(19,.25,.5),(0,-7.65,8.65),(0,0,0),wt,.04); chimney(-6,1.2,11,14.4,st,wt)
    box('d',(4.4,4,3),(2.6,-3.2,11.2),(0,0,0),wall,0); 
    for q in(0,): 
        v=[(2.6+x,y,z) for x,z in((-3.0,11.9),(0,14.2),(3.0,11.9)) for y in(-5.8,0)]; o=mesh('dr',v,[[0,2,3,1],[2,4,5,3]],rf,False); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.25; o=mesh('gp',[(0.4,-5.2,12.6),(4.8,-5.2,12.6),(2.6,-5.2,14.)],[[0,1,2]],wall,False); [beam((2.6+s*3.0,-5.9,11.8),(2.6,-5.9,14.1),.4,wt,.2) for s in(-1,1)]
    window(2.6,11.4,2.2,1.7,-5.2,wt,gl)
    box('po',(17.4,3.4,.9),(0,-7.6,.45),(0,0,0),fl,.04); o=mesh('pr',[(-9,-9.6,6.0),(9,-9.6,6.0),(8.6,-6,7.9),(-8.6,-6,7.9)],[[0,1,2,3]],rf,False); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.28; box('fa',(18,.25,.45),(0,-9.6,5.85),(0,0,0),wt,.04)
    for x in(-8.2,-3.2,3.2,8.2): box('ps',(.45,.45,5.0),(x,-9.,3.3),(0,0,0),wt,.05)
    for a,b in((-8.2,-3.2),(3.2,8.2)): [box('rl',(b-a,.16,.16),((a+b)/2,-9.,z),(0,0,0),wt,.02) for z in(1.3,2.6)]; [box('rl',(.13,.13,1.3),(a+(b-a)*k/9,-9.,1.95),(0,0,0),wt,0) for k in range(1,9)]
    door(0,2.2,4.3,-6.,planks('dr',(.45,.10,.04),.4),wt,.9,gl); [window(x,3.9,2.3,2.5,-6.,wt,gl) for x in(-5.4,5.4)]; box('stp',(4,1.4,.45),(0,-9.6,.22),(0,0,0),st,.05); out('house_2',170,150,-9.2)
def cabin():
    lg=planks('lg',(.27,.13,.06),.5,False,.25); lm=rough_('log',(.17,.08,.035),(.42,.23,.11),1.5,.5,.8,(.35,1,3.)); en=rough_('end',(.42,.27,.14),(.62,.43,.25),3.,.3); sn=snowm(); tr=paint('t',(.45,.11,.05),.3,.3,.6); gl=glass(); st=bricks('st',(.30,.29,.28),(.44,.43,.41),bw=1.2,bh=.6); r=np.random.default_rng(3)
    box('core',(12.6,11,7.6),(0,.4,3.8),(0,0,0),bl.mat('c',(.10,.05,.03),.9),0)
    for k in range(8): z=.52+k*1.0; o=cyl(.54,15.2-.4*(k%2),(r.uniform(-.1,.1),-5.4,z),lm,(0,D(90),0),20); [cyl(.5,.12,(s*(7.6-.2*(k%2)),-5.4,z),en,(0,D(90),0),20) for s in(-1,1)]; [cyl(.5,2.4,(s*6.6,-5.6,z+.5),en,(D(90),0,0),20) for s in(-1,1) if k<7]
    gableprism(7.,5.6,8.4,12.2,planks('gb',(.30,.15,.07),.6)); X=8.7; frontroof(X,-7.2,6,7.6,12.3,tr,tr,.3,.5)
    # thick snow with soft edge
    n=80; a=np.linspace(-1,1,n); V=[]; 
    for y,ex in((-7.55,0.),(-7.3,.35),(-6.6,.5),(5,.5)): V+=[(q*(X+.35),y,8.0+(12.75-8.0)*(1-abs(q)**1.08)+(1.0+.22*math.sin(q*9+1)+.15*math.sin(q*23))*(ex/.5)*min(1,(1.001-abs(q))*9)**.5) for q in a]
    mesh('sn',V,gridf(4,n)[:,::-1],sn); V=[]; 
    for f in(0,1): V+=[(q*(X+.35),-7.55,8.0+4.75*(1-abs(q)**1.08)-f*(.38+.18*math.sin(q*17)+.12*math.sin(q*41))) for q in a]
    mesh('sn',V,gridf(2,n),sn)
    chimney(3.9,1,9,12.6,st,st); box('sn',(2.2,2.2,.5),(3.9,1,12.9),(0,0,0),sn,.2)
    door(1.6,2.3,4.6,-5.9,planks('dr',(.36,.17,.07),.45),tr,.4,gl); window(-3.7,4.2,2.6,2.3,-5.9,tr,gl); box('ss',(3.4,.7,.3),(-3.7,-6.3,2.95),(0,0,0),sn,.12); window(0,10.2,1.5,1.3,-5.65,tr,gl,False)
    for k in range(5): cyl(.42,1.9,(5.1+.86*(k%3)-(.0 if k<3 else -.43),-6.6,.45+(.74 if k>2 else 0)),lm,(D(90),0,0),16); cyl(.36,.1,(5.1+.86*(k%3)-(.0 if k<3 else -.43),-7.6,.45+(.74 if k>2 else 0)),en,(D(90),0,0),16)
    out('cabin',150,130,-6.2)
def barn(v=0):
    col=[(.44,.035,.025),(.30,.24,.18),(.085,.17,.12)][v]; wall=planks('w',col,.72,True,.3 if v!=1 else .6); wt=paint('t',WH if v!=1 else (.50,.43,.34),.5,.4,.6); g=N('roof'); p=g.pos(); f=g.noise(.8,7,.7,p); g.bs(Base_Color=g.mix(g.ramp(f,.42,.60),(.30,.32,.34),(.26,.10,.04)),Metallic=.4,Roughness=.45); rf=g.m; st=bricks('st',(.32,.30,.28),(.46,.43,.39),bw=1.4,bh=.6); gl=glass()
    P=[(-12,0),(-12,10.4),(-7.2,16.1),(0,19),(7.2,16.1),(12,10.4),(12,0)]; plate(P,-7,.3,wall,0); box('co',(23.4,13,10),(0,0,5),(0,0,0),wall,0); box('pl',(24.3,14.4,1.1),(0,0,.55),(0,0,0),st,.05)
    Q=[(-12.9,9.6),(-7.5,16.5),(0,19.6),(7.5,16.5),(12.9,9.6)]; v_=[(x,y,z) for x,z in Q for y in(-8.2,7)]; o=mesh('rf',v_,[[2*k,2*k+2,2*k+3,2*k+1] for k in range(4)],rf,False); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.3
    for a,b in zip(Q,Q[1:]): beam((a[0],-8.3,a[1]-.2),(b[0],-8.3,b[1]-.2),.75,wt,.25)
    for a,b in(((-12,.8),(-12,10)),((12,.8),(12,10))): beam((a[0]*.98,-7.2,a[1]),(b[0]*.98,-7.2,b[1]),.7,wt,.35)
    box('bb',(23.4,.35,.6),(0,-7.25,11.2),(0,0,0),wt,.04)
    dm=planks('dm',[q*.85 for q in col],.6,True,.35)
    for s in(-1,1):
        x=s*2.45; box('d',(4.7,.3,9.6),(x,-7.35,5.2),(0,0,0),dm,.04); [box('t',(4.7,.25,.62),(x,-7.6,z),(0,0,0),wt,.04) for z in(.75,5.2,9.7)]; [box('t',(.62,.25,9.5),(x+q*2.05,-7.6,5.2),(0,0,0),wt,.04) for q in(-1,1)]; beam((x-s*1.8,-7.62,1.1),(x+s*1.8,-7.62,4.9),.5,wt,.2); beam((x-s*1.8,-7.62,9.4),(x+s*1.8,-7.62,5.5),.5,wt,.2)
    box('rl',(11.6,.3,.35),(0,-7.6,10.35),(0,0,0),bl.mat('ir',(.06,.06,.065),.5,.6),.04)
    box('lo',(3.0,.25,3.0),(0,-7.3,14.0),(0,0,0),dm if v!=0 else dm,.04); [box('t',(3.5,.3,.45),(0,-7.45,14.0+q*1.55),(0,0,0),wt,.04) for q in(-1,1)]; [box('t',(.45,.3,3.4),(q*1.6,-7.45,14.0),(0,0,0),wt,.04) for q in(-1,1)]; beam((-1.4,-7.5,12.7),(1.4,-7.5,15.3),.35,wt,.15); beam((-1.4,-7.5,15.3),(1.4,-7.5,12.7),.35,wt,.15); beam((0,-10,17.6),(0,-7,17.6),.4,wt)
    [window(x,6.4,2.3,2.6,-7.05,wt,gl) for x in(-8.4,8.4)]; cu=cyl(.9,1.4,(0,0,20.),rf,seg=24); cyl(1.2,.8,(0,0,21.),rf,r2=.05,seg=24)
    r=np.random.default_rng(5); hay=rough_('hay',(.55,.36,.10),(.82,.62,.24),3.,.8,.95,(1,1,2)); [box('hb',(2.5,1.8,1.5),(x,-8.0,z),(0,D(a),0),hay,.15) for x,z,a in((8.2,.8,0),(10.6,.8,2),(9.3,2.3,-3))]
    out(f'barn_{v}',240,190,-7.4)
def barn_0(): barn(0)
def barn_1(): barn(1)
def mill(): 
    pl=rough_('pl',(.60,.57,.50),(.82,.79,.72),.8,.3,.9,dirt=.5); st=bricks('st',(.32,.29,.25),(.50,.46,.40),bw=1.1,bh=.5); wd=planks('cap',(.38,.10,.045),.4,True,.3); tr=paint('t',(.20,.10,.05),.3,.3,.6); gl=glass(); wt=paint('w',WH,.3,.3,.6)
    cyl(3.5,40,(0,0,20),pl,r2=1.92,seg=72); cyl(3.65,5.5,(0,0,2.75),st,r2=3.42,seg=72); cyl(3.5,.35,(0,0,5.6),wt,seg=72)
    for k in range(24): a=k*math.pi/12; beam((3.1*math.cos(a),3.1*math.sin(a),12.6),(4.6*math.cos(a),4.6*math.sin(a),14.0),.2,tr); tube([(4.9*math.cos(a),4.9*math.sin(a),14.2),(4.9*math.cos(a),4.9*math.sin(a),15.5)],.07,.07,tr)
    cyl(5.1,.35,(0,0,14.1),planks('gl',(.36,.24,.15),.5),seg=48); [tube([(4.9*math.cos(a),4.9*math.sin(a),z) for a in np.linspace(0,6.283,49)],.07,.07,tr) for z in(14.9,15.5)]
    lathe('c',[(0,2.5),(.5,2.5),(1.2,2.3),(2.2,1.6),(2.9,.6),(3.1,.02)],wd,64).rotation_euler=(0,D(-90),0); bpy.context.collection.objects[-1].location=(0,0,39.2); cyl(2.6,.4,(0,0,39.2),wt,seg=64)
    cyl(.75,3,(0,-2.4,40),tr,(D(90),0,0),24)
    r=lambda z:3.5-(3.5-1.92)*z/40
    for z in(9.5,20,29.5): window(0,z,1.3,1.9,-r(z)-.02,wt,gl)
    door(0,1.9,3.9,-3.55,planks('dr',(.10,.22,.14),.35),wt,0,gl); shotbox('bld_mill',-210,210,575,0,1.15,-3.5)
def rotor():
    wd=paint('wd',(.30,.17,.09),.3,.3,.6); lt=paint('lt',(.62,.55,.45),.3,.3,.6); cv=rough_('cv',(.66,.60,.48),(.86,.81,.70),1.,.35,.95,dirt=.3); ir=steel('ir',.2,.3)
    for k in range(4):
        q=Matrix.Rotation(k*math.pi/2,4,'Y'); T0=lambda x,y,z:q@Vector((x,y,z)); beam(T0(0,0,0),T0(0,0,15.4),.5,wd)
        for z in np.arange(3.2,15.4,1.05): beam(T0(-.35,-.1,z),T0(2.0,-.25,z),.15,lt,.12,0)
        for x in(.75,1.95): beam(T0(x,-.2,3.0),T0(x,-.35,15.3),.17,lt,.12,0)
        beam(T0(-.75,-.1,3.0),T0(-.75,-.1,15.3),.16,lt,.12,0); [beam(T0(-.8,-.1,z),T0(0,-.1,z),.15,lt,.12,0) for z in np.arange(3.2,15.4,1.05)]
        n=9; m_=26; V=[T0(.1+1.85*a/(n-1),.02-.28*math.sin(math.pi*a/(n-1))-.10*math.sin(b*1.3),4.2+10.6*b/(m_-1)) for a in range(n) for b in range(m_)]; mesh('cv',V,gridf(n,m_),cv)
    cyl(1.05,.9,(0,-.3,0),ir,(D(90),0,0),40,bev=.1); cyl(.5,1.4,(0,-.4,0),wd,(D(90),0,0),24)
    light(); global_T=bl; import bld_lib; t=bld_lib.T; bld_lib.T=0.; shotbox('bld_mill_rotor',-165,165,165,165,1.15,0.,lit=False); bld_lib.T=t
if __name__=='__main__': run(globals(),['house_0','house_1','house_2','cabin','barn_0','barn_1','mill','rotor'],32)
