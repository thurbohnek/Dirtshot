"""buildings, part b: towers, domes, industry, ferris wheel, skyscraper strips, foundation and rubble"""
from bld_a import *
def lattice(w,h,k,n,m1,m2,d=.55,lw=.7,bw=.42,y0=5.):
    """tapering four-legged mast; k = how much narrower at the top"""
    X=lambda f:w/2*(1-f*k)-lw/2; Y=lambda f:y0*(1-f*k)
    for sy in(1,-1):
        for s in(-1,1): ibeam((s*X(0),sy*Y(0),0),(s*X(1),sy*Y(1),h),lw,m1)
        for i in range(n):
            a,b=i/n,(i+1)/n
            for s in(-1,1): ibeam((s*X(a),sy*Y(a),a*h),(-s*X(b),sy*Y(b),b*h),bw,m2)
            ibeam((-X(b),sy*Y(b),b*h),(X(b),sy*Y(b),b*h),bw,m2)
            if sy>0:
                for s in(-1,1): ibeam((s*X(b),-Y(b),b*h),(s*X(b),Y(b),b*h),bw*.9,m2)
    return X,Y
def wtow(v=0):
    leg=paint('leg',(.20,.23,.27),.6,.4,.5,.2,rust=.45); st=paint('tk',(.38,.47,.52),.5,.55,.42,.25,rust=.35) if v==0 else planks('wd',(.40,.23,.12),.52,True,.45); rf=paint('rf',(.50,.09,.04) if v==0 else (.20,.22,.24),.5,.4,.45,.1,rust=.3); con=rough_('con',(.30,.29,.27),(.52,.50,.46),1.,.4)
    for sy in(1,-1):
        for s in(-1,1): ibeam((s*5.1,sy*4.4,0),(s*3.5,sy*3.2,23.6),.75,leg); box('ft',(1.8,1.8,.9),(s*5.1,sy*4.4,.1),(0,0,0),con,.08)
        for a,b in((0,.33),(.33,.66),(.66,1)):
            f=lambda q:5.1-1.6*q; g=lambda q:4.4-1.2*q
            for s in(-1,1): ibeam((s*f(a),sy*g(a),a*23.6),(-s*f(b),sy*g(b),b*23.6),.42,leg)
            ibeam((-f(b),sy*g(b),b*23.6),(f(b),sy*g(b),b*23.6),.5,leg)
    cyl(.55,23,(0,0,11.5),leg,seg=24); cyl(5.35,.45,(0,0,23.6),leg,seg=64); [tube([(5.2*math.cos(a),5.2*math.sin(a),z) for a in np.linspace(0,6.283,49)],.07,.07,leg) for z in(24.6,25.2)]; [tube([(5.2*math.cos(a),5.2*math.sin(a),23.7),(5.2*math.cos(a),5.2*math.sin(a),25.2)],.06,.06,leg) for a in np.arange(18)*math.pi/9]
    cyl(4.55,10.6,(0,0,29.1),st,seg=96); hp=bl.mat('hp',(.10,.10,.105),.45,.6)
    for z in((24.6,27.6,30.6,33.6) if v==0 else(24.8,26.3,28.2,30.4,32.4,34)): cyl(4.63,.26,(0,0,z),hp if v else st,seg=96,bev=.04)
    if v==0:
        for z in(27.6,30.6): bolts_(4.6,z+.4,18,st)
    cyl(5.15,3.9,(0,0,36.3),rf,r2=.5,seg=64); cyl(5.2,.25,(0,0,34.35),rf,seg=64); cyl(.5,.8,(0,0,38.6),rf,seg=20); cyl(.8,.4,(0,0,39.1),rf,r2=.05,seg=20); ladder(3.0,-4.9,24,34.5,leg,.8); tube([(0,-4.6,27),(0,-5.3,26.5),(0,-5.3,23)],.22,.22,leg)
    out(f'wtow_{v}',110,380,-4.4)
def bolts_(r,z,n,mt,rb=.10):
    for k in range(n):
        a=math.pi+math.pi*(k+.5)/n; bpy.ops.mesh.primitive_uv_sphere_add(segments=6,ring_count=4,radius=rb,location=(r*math.cos(a),r*math.sin(a),z)); bpy.context.object.data.materials.append(mt)
def wtow_0(): wtow(0)
def wtow_1(): wtow(1)
def derr():
    m=paint('dk',(.075,.08,.09),.7,.4,.45,.4,(.45,.44,.42),.45); y=paint('y',(.85,.47,.03),.7,.4,.42,0,(.3,.29,.28),.2); con=rough_('con',(.30,.27,.22),(.55,.50,.42),1.,.4); wd=planks('wd',(.36,.22,.12),.5,True,.4); st=steel()
    X,Y=lattice(15,46,.84,8,m,m,lw=.75,bw=.44); box('cr',(4.6,3.4,1.0),(0,0,46.5),(0,0,0),y,.1); cyl(.85,.5,(-.2,-.6,47.4),st,(D(90),0,0),32,bev=.05); [beam((s*.9,0,47),(s*.2,0,47.95),.22,y) for s in(-1,1)]; rail(-2.3,2.3,-1.8,47,y,.9,1.1)
    ladder(-4.0,-5.2,1,26,m,.8); tube([(0,0,1),(0,0,46)],.26,.26,st); tube([(.4,0,33),(.4,0,46)],.07,.07,m); box('blk',(1.6,1.2,2.6),(0,-.2,31.5),(0,0,0),y,.2); cyl(.7,1.3,(0,-.5,29.5),st,(D(90),0,0),32)
    box('fl',(14.4,10,.7),(0,0,2.6),(0,0,0),wd,.05); [box('ft',(2.2,2.2,1.2),(s*7,-4.8,.1),(0,0,0),con,.1) for s in(-1,1)]; box('mud',(4.2,3.,3.2),(-3.6,-3.8,4.5),(0,0,0),paint('g',(.10,.22,.16),.6,.5,rust=.35),.12); box('en',(3.6,2.4,2.2),(3.8,-3.8,4.0),(0,0,0),y,.15); cyl(.3,2.2,(4.6,-3.6,6),m,seg=16); cyl(1.0,.5,(3.3,-5.1,4),m,(D(90),0,0),32)
    [cyl(.62,1.7,(x,-5.0,1.1),paint(f'b{x}',c,.6,.4,rust=.4),seg=28,bev=.05) for x,c in((-1.2,(.05,.16,.32)),(.3,(.5,.06,.03)),(1.8,(.05,.16,.32)))]; out('derr',150,460,-5.)
def rig():
    m=paint('lg',(.17,.13,.115),.7,.5,.5,.35,(.42,.36,.32),.75); o_=paint('o',(.62,.21,.035),.8,.45,.45,.05,(.3,.27,.25),.45); st=steel('s',.35,.5); con=rough_('con',(.24,.22,.21),(.44,.41,.38),1.,.4); y=paint('y',(.80,.45,.04),.7,.5,.45,0,rust=.3); gl=glass()
    lattice(17,47,.78,7,m,m,lw=.95,bw=.5); box('cr',(6.2,4,1.4),(0,0,47.4),(0,0,0),o_,.15); cyl(1.35,.5,(1.2,-1.6,47.9),st,(D(90),0,0),40,bev=.05); cyl(.3,.8,(1.2,-1.8,47.9),y,(D(90),0,0),16); rail(-3,-.2,-2,48.1,y,.8,.9)
    tube([(0,0,0),(0,0,47)],.33,.33,st); [cyl(.5,.8,(0,0,z),st,seg=24,bev=.06) for z in np.arange(8,46,6)]; box('dr',(2.6,2.2,3.4),(0,-.6,24),(0,0,0),o_,.25); cyl(.8,1.6,(0,-.6,21.6),st,seg=32,r2=.5); [tube([(s*1.0,-.6,25.5),(s*.4,-.6,46.6)],.08,.08,m) for s in(-1,1)]; tube([(-1.2,-1.,24)]+[(-3.4+1.2*math.cos(a),-1.2,18+6*math.sin(a)-6*(a/3)) for a in np.linspace(1.4,3.0,9)],.2,.2,m)
    box('fl',(16.6,11,.8),(0,0,4.6),(0,0,0),m,.05); box('ed',(16.8,.2,.8),(0,-5.6,4.6),(0,0,0),hazard(),0); rail(-8.2,8.2,-5.4,5.,y,1.7,1.65); [ibeam((x,-5,0),(x,-5,4.4),.8,m) for x in(-7.6,-2.6,2.6,7.6)]
    box('cb',(5.0,4,4.4),(-5.0,-2.8,7.2),(0,0,0),o_,.15); box('cr',(5.4,4.4,.35),(-5,-2.8,9.55),(0,0,0),m,.05); window(-5,7.8,3.,1.6,-4.82,m,gl,False,(1,0)); box('en',(4.4,3,3),(5.2,-3,6.5),(0,0,0),y,.2); [box('v',(3.4,.1,.16),(5.2,-4.55,5.7+.45*k),(0,0,0),m,0) for k in range(5)]; cyl(.32,3,(6.4,-2.6,9.4),m,seg=20)
    [box('ft',(2.6,2.4,1.),(s*7.8,-5,.1),(0,0,0),con,.1) for s in(-1,1)]; tube([(-1.8,-4.6,0),(-1.8,-4.6,3),(1.8,-4.6,3),(1.8,-4.6,0)],.35,.35,st); out('rig',170,470,-5.2)
def adobe(v=0):
    ad=rough_('ad',(.44,.235,.105) if v==0 else (.44,.34,.23),(.68,.42,.22) if v==0 else (.60,.50,.36),.7,.6,.95,dirt=.35); wd=rough_('wd',(.16,.09,.05),(.32,.19,.11),2.,.4,.8,(1,1,.4)); gl=glass(); bl_=planks('bd',(.03,.22,.26) if v==0 else (.30,.12,.05),.42,True,.3)
    def blk(sx,sy,sz,x,y):
        o=box('ad',(sx,sy,sz),(x,y,sz/2),(0,0,0),ad,.55); o.modifiers['b'].segments=5; o.modifiers['b'].width=.5; bpy.ops.object.select_all(action='DESELECT'); return o
    blk(18,12,10.4,0,0); blk(8.2,11,12.1,-4.7,.3); blk(18.2,.9,1.0,0,-6.1) 
    for k in range(6): cyl(.30,1.6,(-7.8+.0+k*3.15,-6.4,9.1 if k>2 else 10.3),wd,(D(90),0,0),14)
    window(-4.8,6.2,2.4,2.8,-6.,bl_,gl); window(6.8,5.8,1.9,2.2,-6.,bl_,gl,True,(0,1)); door(2.4,2.5,5.3,-6.,bl_,wd); beam((.6,-6.3,5.9),(4.2,-6.3,5.9),.6,wd)
    pt=[rough_('pt',(.42,.15,.06),(.60,.26,.12),2.,.2),rough_('pt2',(.25,.12,.08),(.42,.22,.14),2.,.2)]
    for x,s,k in((5.0,1.,0),(-7.6,1.25,1),(-6.0,.8,0)):
        o=lathe('p',[(0,.42*s),(.2*s,.6*s),(.8*s,.85*s),(1.3*s,.72*s),(1.55*s,.45*s),(1.75*s,.55*s)],pt[k],32); o.rotation_euler=(0,D(-90),0); o.location=(x,-7.0,0)
    for k in range(9): beam((8.0,-6.5-.9*0,.2),(8.0,-6.5,1),.1,wd) if 0 else None
    for s in(-.42,.42): beam((-2.0+s,-7.2,0),(-1.4+s,-5.9,11.6),.18,wd)
    for k in range(9): f=(k+.7)/10; beam((-2.5+.6*f,-7.25+1.3*f,11.6*f),(-1.5+.6*f,-7.25+1.3*f,11.6*f),.13,wd)
    out(f'adobe_{v}',180,120,-6.4)
def adobe_0(): adobe(0)
def adobe_1(): adobe(1)
def igloo():
    v=lambda g,x,y,z:g.n('CombineXYZ',i0=g.ma('MULTIPLY',g.ma('ARCTAN2',x,g.ma('MULTIPLY',y,-1.)),7.),i1=z,i2=0.); ic=bricks('ice',(.34,.47,.62),(.52,.62,.72),(.13,.25,.40),2.3,1.28,v,.07,1.,.45); sn=snowm()
    n=60; pr=[(8.0*math.sin(a),7.5*math.cos(a)) for a in np.linspace(0,math.pi/2,28)]; o=lathe('ig',pr,ic,128,False); o.rotation_euler=(0,D(-90),0)
    th=np.linspace(0,math.pi,40); 
    for r0,y0,y1,z in((2.9,-9.,-3,3.0),): V=[(3.4+r0*math.cos(a),y,z*1.12*math.sin(a)) for y in(y0,y1) for a in th]; o=mesh('en',V,gridf(2,40),ic); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.65; m.offset=-1
    V=[(3.4,-8.6,0)]+[(3.4+2.4*math.cos(a),-8.6,2.9*math.sin(a)) for a in th]; me=bpy.data.meshes.new('h'); me.from_pydata(V,[],[(0,k,k+1) for k in range(1,40)]); me.materials.append(bl.mat('in',(.012,.03,.055),.8)); bpy.context.collection.objects.link(bpy.data.objects.new('h',me))
    r=np.random.default_rng(2)
    for k in range(22):
        a=r.uniform(-math.pi,0); x=8.0*math.cos(a)*.97; 
        if .5<x<6.5: continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r.uniform(.5,1.0),location=(np.clip(x,-7.8,7.8),7.8*math.sin(a),.05)); o=bpy.context.object; o.scale=(1.3,1,.6); o.data.materials.append(sn); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
    wd=paint('w',(.30,.16,.07),.3,.3,.6); tube([(-6.6,-6.5,0),(-7.0,-6.2,6.3)],.13,.1,wd); box('sh',(1.0,.12,1.4),(-6.58,-6.55,.6),(0,D(-3),0),steel(),.05); lt=bl.mat('l',(1,.7,.3),.5,0,(1,.55,.15),2.); box('ln',(.5,.4,.7),(6.7,-8.6,1.0),(0,0,0),lt,.08); tube([(6.7,-8.6,0),(6.7,-8.6,.7)],.1,.1,wd); out('igloo',150,80,-8.8)
def dome(r,z,mt,seg=96,a0=0): o=lathe('do',[(r*math.sin(a),r*math.cos(a)) for a in np.linspace(a0,math.pi/2,40)],mt,seg,False); o.rotation_euler=(0,D(-90),0); o.location=(0,0,z); return o
def radar():
    con=rough_('con',(.36,.37,.39),(.58,.59,.60),.9,.3,.85,dirt=.5); wh=paint('wh',(.50,.52,.54),.2,.35,.4,0,(.40,.41,.43)); dk=paint('dk',(.09,.10,.12),.5,.3,.45,.3); st=steel(); gl=glass(); rd=paint('rd',(.68,.07,.03),.5,.3); y=paint('y',(.85,.48,.03),.6,.3)
    box('b',(11.4,11,10),(0,0,5),(0,0,0),con,.15); [box('p',(.8,.5,10),(x,-5.6,5),(0,0,0),con,.06) for x in(-5.5,-1.8,1.8,5.5)]; box('cap',(12.4,12,.8),(0,0,10.2),(0,0,0),dk,.08); rail(-6.0,6.0,-5.8,10.6,y,1.1,1.5)
    cyl(6.1,1.2,(0,0,11),st,seg=96,bev=.08); dome(6.4,11.2,wh)
    # panel seams of the radome (geodesic)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=6.52,location=(0,0,11.2),rotation=(.3,.2,.4)); o=bpy.context.object; m=o.modifiers.new('w','WIREFRAME'); m.thickness=.10; o.data.materials.append(paint('sm',(.42,.46,.50),.2,.2)); 
    door(-3.65,2.2,4.2,-5.5,paint('dr',(.06,.16,.26),.5,.4),dk); window(3.65,6.6,2.3,1.5,-5.5,dk,gl); window(0,6.6,2.3,1.5,-5.5,dk,gl); box('ac',(2.4,1.4,1.7),(3.65,-6.2,1.3),(0,0,0),wh,.1); cyl(.6,.1,(3.65,-6.95,1.35),dk,(D(90),0,0),24)
    tube([(0,0,17.4),(0,0,21.6)],.22,.12,rd); [tube([(-.7,0,z),(.7,0,z)],.06,.06,rd) for z in(19,20)]; bpy.ops.mesh.primitive_uv_sphere_add(radius=.35,location=(0,0,21.7)); bpy.context.object.data.materials.append(bl.mat('rl',(1,.1,.05),.3,0,(1,.06,.03),1.5))
    cyl(2.0,.35,(-4.1,-3.6,13.0),wh,(D(68),0,D(-30)),40,2.5); tube([(-4,-3,10.6),(-4.0,-3.2,12.8)],.2,.2,st); out('radar',150,260,-5.8)
def obs(v=0):
    con=rough_('con',(.36,.32,.26),(.54,.50,.42),.9,.3,.85,dirt=.45) if v==0 else bricks('bk',(.34,.12,.06),(.46,.19,.10)); wt=paint('t',WH,.4,.3); mt=paint('dm',(.42,.45,.49),.4,.5,.36,.5,(.75,.75,.75)) if v==0 else paint('cu',(.16,.42,.36),.3,.6,.45,.4,(.4,.3,.2)); dk=bl.mat('in',(.012,.015,.025),.8); st=steel(); gl=glass(); wh=paint('tl',(.82,.80,.76),.3,.3); br=paint('br',(.55,.33,.08),.4,.3,.3,.8)
    box('b',(20.4,13,9.4),(0,0,4.7),(0,0,0),con,.1); box('pl',(21,13.6,1.2),(0,0,.6),(0,0,0),con,.08); box('cn',(21.2,14,.7),(0,0,9.5),(0,0,0),wt,.08); [box('p',(.9,.6,8.2),(x,-6.6,5.1),(0,0,0),wt,.06) for x in(-9.7,-3.4,3.4,9.7)]
    cyl(8.2,1.3,(0,0,10.3),con,seg=96); cyl(8.55,.5,(0,0,11.),st,seg=96,bev=.06); o=dome(8.3,11.2,mt)
    for k in range(-5,6):   # ribs
        a=k*math.pi/11; 
        if k in(1,2): continue
        tube([(8.36*math.sin(a)*math.cos(e),-8.36*math.cos(a)*math.cos(e),11.2+8.36*math.sin(e)) for e in np.linspace(0,1.5,16)],.09,.05,mt)
    az=D(24); S=lambda q,e,r=8.42:(r*math.cos(e)*math.sin(az)+q*math.cos(az),-r*math.cos(e)*math.cos(az)+q*math.sin(az),11.2+r*math.sin(e)); E=np.linspace(.10,1.42,20)
    mesh('sl',[S(q,e) for e in E for q in(-1.35,1.35)],gridf(20,2)[:,::-1],dk); [tube([S(q,e,8.5) for e in E],.24,.24,wt) for q in(-1.5,1.5)]; [tube([S(-1.5,e,8.5),S(1.5,e,8.5)],.2,.2,wt) for e in(.1,1.42)]
    e=.66; a=Vector(S(0,e,6.)); d=(Vector(S(0,e,10))-a).normalized(); q=d.to_track_quat('Z','Y').to_euler(); c=a+d*3.0; cyl(.95,6,c,wh,q,40,bev=.05); [cyl(1.05,.35,a+d*k,br,q,40,bev=.04) for k in(3.6,5.9)]; cyl(.8,.05,a+d*6.12,glass('ln',(.02,.05,.12)),q,40)
    door(0,2.8,5.6,-6.5,planks('dr',(.24,.11,.05),.45),wt,0,gl); [window(x,5.2,2.1,3.0,-6.5,wt,gl) for x in(-6.6,6.6)]; box('s',(4.8,1.5,.6),(0,-7.4,.3),(0,0,0),con,.06); [box('l',(.4,.3,.7),(s*2.4,-6.8,4.8),(0,0,0),bl.mat('lm',(1,.8,.5),.4,0,(1,.65,.25),1.5),.05) for s in(-1,1)]
    out(f'obs_{v}',210,220,-7.)
def obs_0(): obs(0)
def obs_1(): obs(1)
def corr(name,col,rust,w=.42):
    g=N(name); p=g.pos(); x=g.n('SeparateXYZ',0,i0=p); y=g.n('SeparateXYZ',1,i0=p); f=g.noise(.8,8,.72,p); s=g.noise(1.,6,.7,g.n('Mapping',Vector=p,Scale=(3.,3.,.18))); h=g.ma('SINE',g.ma('MULTIPLY',g.ma('ADD',x,y),6.283/w)); k=g.ma('MULTIPLY',g.ramp(g.ma('ADD',f,g.ma('MULTIPLY',g.ma('SUBTRACT',s,.5),.9)),.44,.60),rust); c=g.mix(k,g.mix(f,[q*.8 for q in col],[q*1.2 for q in col]),g.mix(s,(.10,.035,.015),(.40,.15,.05))); c=g.mix(g.ma('MULTIPLY',g.ramp(h,-1.,-.2),1.),g.mix(.5,c,(.01,.01,.01)),c); g.bs(Base_Color=c,Roughness=.6,Metallic=.25); g.bump(h,.8,.08); return g.m
def mstat():
    w=corr('w',(.26,.25,.23),.95); rf=corr('rf',(.16,.13,.12),.8); dk=paint('dk',(.09,.085,.085),.6,.4,.5,.35,(.4,.36,.33),.6); m=paint('m',(.24,.15,.11),.6,.5,.5,.3,rust=.8); bk=bricks('bk',(.20,.085,.055),(.31,.14,.09),(.20,.17,.15)); gl=glass('g',(.02,.03,.035)); hot=bl.mat('hot',(1,.4,.1),.5,0,(1,.30,.05),1.8); con=rough_('con',(.22,.20,.19),(.40,.37,.35)); st=steel('s',.3,.7)
    box('sh',(16.4,12,11.2),(-5.2,0,5.6),(0,0,0),w,0); [box('p',(.55,.5,11.2),(x,-6.1,5.6),(0,0,0),dk,.04) for x in(-13.2,-8.,-2.6,2.8)]; v=[(x,y,z) for y,z in((-7,11.0),(0,13.4),(7,11.0)) for x in(-14.2,3.8)]; o=mesh('rf',v,[[0,1,3,2],[2,3,5,4]],rf,False); mm=o.modifiers.new('s','SOLIDIFY'); mm.thickness=.3; box('fa',(18,.2,.5),(-5.2,-7,10.9),(0,0,0),dk,.03)
    for k in range(5): 
        x=-11.9+k*3.0; box('w',(1.9,.14,1.7),(x,-6.05,7.8),(0,0,0),hot if k in(1,3) else gl,0); [box('f',(.12,.25,1.9),(x+q,-6.1,7.8),(0,0,0),dk,0) for q in(-1,0,1)]; [box('f',(2.1,.25,.12),(x,-6.1,7.8+q),(0,0,0),dk,0) for q in(-.9,0,.9)]
    box('dr',(5.4,.2,5.4),(-9.9,-6.12,2.7),(0,0,0),dk,.04); [box('sl',(5.2,.2,.14),(-9.9,-6.25,.5+k*.62),(0,0,0),m,.02) for k in range(8)]; box('hz',(6.2,.3,.5),(-9.9,-6.25,5.6),(0,0,0),hazard(),.03); [cyl(.5,1.5,(x,-1,13.4),dk,seg=24) for x in(-10,-6.5)]; [cyl(.8,.5,(x,-1,14.3),dk,r2=.2,seg=24) for x in(-10,-6.5)]; box('mn',(2.4,1.8,2.4),(-2.6,-6.6,1.4),(0,0,0),m,.12); tube([(-1.2,-6.6,2),(.6,-6.6,2),(.6,-6.6,9),(2.6,-6.6,9)],.32,.32,st)
    cyl(1.75,21,(9.7,0,10.5),bk,seg=64,r2=1.3); [cyl(1.45+q,.35,(9.7,0,z),dk,seg=64) for z,q in((21,.12),(19.8,.0),(12,.2),(5.5,.28))]; cyl(2.3,2,(9.7,0,1),con,seg=48); ladder(9.7,-1.8,2,20,dk,.7)
    # conveyor from the shed up to the stack hopper
    a=Vector((3.0,-1.5,8.8)); b=Vector((8.6,-1.5,17.4)); d=(b-a).normalized(); n=Vector((-d.z,0,d.x))
    for q in(0,1.5): ibeam(a+n*q,b+n*q,.42,dk)
    for k in range(6): f=k/6; g_=(k+1)/6; ibeam(a+(b-a)*f+n*(1.5*(k%2)),a+(b-a)*g_+n*(1.5*(1-k%2)),.28,m)
    beam(a+n*1.9,b+n*1.9,2.4,bl.mat('bt',(.03,.03,.032),.8),.35); ibeam((5.4,-1.5,0),(5.4,-1.5,12.2),.6,dk); ibeam((7.4,-1.5,0),(5.4,-1.5,12),.45,dk)
    r=np.random.default_rng(2); from_=__import__('mats'); rk=from_.rockmat('ore',(.10,.07,.06),(.26,.18,.14)); [boulder(int(k),rk,r.uniform(.5,1.1),(r.uniform(3.6,7.6),r.uniform(-5.5,-4),.3)) for k in range(9)]; out('mstat',270,210,-6.2)
def silo():
    w=corr('w',(.36,.33,.30),.85,.5); m=paint('m',(.12,.10,.10),.6,.5,.5,.35,rust=.7); rf=paint('rf',(.30,.17,.12),.5,.5,.5,.3,rust=.7); con=rough_('con',(.24,.22,.21),(.44,.41,.38)); y=paint('y',(.80,.45,.04),.7,.5,rust=.4)
    cyl(5.75,31.5,(0,0,16.4),w,seg=128); [cyl(5.85,.34,(0,0,z),m,seg=96,bev=.05) for z in np.arange(2.5,32.6,3.75)]; cyl(5.95,1.6,(0,0,.6),con,seg=96); cyl(6.1,3.6,(0,0,33.9),rf,r2=1.4,seg=96); cyl(6.15,.3,(0,0,32.15),m,seg=96); cyl(1.4,1.6,(0,0,36.3),m,seg=40); cyl(1.7,.9,(0,0,37.5),rf,r2=.3,seg=40)
    ladder(4.0,-4.9,0,33,m,.9); [tube([(4.0+.75*math.cos(a),-4.9-.9*abs(math.sin(a)),z) for a in np.linspace(math.pi,2*math.pi,10)],.05,.05,m) for z in np.arange(4,33,1.6)]; [tube([(4.0+q,-5.7,4),(4.0+q,-5.7,32)],.04,.04,m) for q in(-.4,.4)]
    box('d',(2.4,.5,4.2),(-1.6,-5.7,2.3),(0,0,0),m,.08); box('hz',(3,.3,.45),(-1.6,-5.95,4.7),(0,0,0),hazard(),.03); tube([(-5.2,-2.9,1),(-5.2,-2.9,34.6),(-3,-1.6,36.2),(-.6,-.6,36.4)],.42,.42,m); box('pn',(1.6,.4,1.9),(1.3,-5.75,2.6),(0,0,0),y,.08); out('silo',120,380,-5.8)
def wheel():
    st=paint('st',(.52,.54,.57),.5,.4,.42,.3,rust=.15); rd=paint('rd',(.62,.06,.035),.6,.4); con=rough_('con',(.32,.31,.29),(.54,.52,.48)); y=paint('y',(.85,.48,.03),.6,.35); H=33; gl=glass(); wt=paint('w',WH,.4,.3); bu=paint('bu',(.04,.18,.36),.4,.3)
    for sy in(4,-3):
        for s in(-1,1): ibeam((s*15.4,sy,0),(s*.6,sy,H),1.7,st); box('ft',(4,3,1.6),(s*15.4,sy,.2),(0,0,0),con,.1)
        for z in(9,19): f=1-z/H; ibeam((-15*f-.4,sy,z),(15*f+.4,sy,z),.8,rd)
    for s in(-1,1):
        for a,b in((0,9),(9,19)): ibeam((s*(15.4*(1-a/H)),-3,a),(s*(15*(1-b/H)-3),-3,b),.5,st)
    cyl(1.9,9,(0,.5,H),rd,(D(90),0,0),48,bev=.1)
    box('dk',(24,5,1.3),(0,-5,1.1),(0,0,0),planks('d',(.36,.24,.15),.6),.05); box('ds',(24.2,.2,1.1),(0,-7.6,.9),(0,0,0),rd,.03); rail(-11.8,-3,-7.2,1.7,y,1.7,1.45); rail(3,11.8,-7.2,1.7,y,1.7,1.45)
    box('bt',(4.6,3.4,4.6),(17.9+1.6,-5,2.3),(0,0,0),bu,.1); box('btt',(4.4,.2,1.8),(19.5,-6.75,3.2),(0,0,0),gl,0); [box('bs',(.92,1.3,.18),(17.2+k*.92,-7.2,4.75),(D(-24),0,0),rd if k%2==0 else wt,.02) for k in range(6)]; box('br',(5.2,4,.5),(19.5,-5,5.0),(0,0,0),rd,.1)
    out('wheel',520,600,-7.2,1.0)
def rim():
    import bld_lib; st=paint('st',(.66,.68,.72),.4,.3,.38,.3); rd=paint('rd',(.66,.07,.04),.5,.35); y=paint('y',(.90,.52,.04),.4,.3); R=27.
    C=lambda r,yy,mt,q:tube([(r*math.cos(a),yy,r*math.sin(a)) for a in np.linspace(0,2*math.pi,181)],q,q,mt)
    for yy in(-1.6,1.6): C(R-.45,yy,st,.36); C(R-3.2,yy,st,.24); C(9,yy,st,.2)
    for k in range(24):
        a=k*math.pi/12; b=(k+.5)*math.pi/12; c=(k+1)*math.pi/12; p=lambda r,t,yy=-1.6:(r*math.cos(t),yy,r*math.sin(t)); beam(p(R-.5,a),p(R-3.2,b),.3,st,.3,0); beam(p(R-3.2,b),p(R-.5,c),.3,st,.3,0)
        if k%2==0: [beam(p(1.6,a,yy),p(R-.4,a,yy),.42,rd if yy<0 else st,.42,0) for yy in(1.4,-1.6)]; beam(p(9,a),p(9,a+math.pi/6),.26,st,.26,0); bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.62,location=p(R-.5,a,-1.9)); bpy.context.object.data.materials.append(y)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=.30,location=p(R-1.9,b,-1.8)); bpy.context.object.data.materials.append(bl.mat('b',(1,.8,.4),.3,0,(1,.75,.35),1.2))
    cyl(2.6,4.6,(0,0,0),rd,(D(90),0,0),64,bev=.15); cyl(1.7,5.2,(0,0,0),y,(D(90),0,0),64,bev=.12); cyl(.8,5.7,(0,0,0),st,(D(90),0,0),32,bev=.1)
    t=bld_lib.T; bld_lib.T=0.; shotbox('bld_wheel_rim',-272,272,272,272,.94,0.); bld_lib.T=t
def gond():
    st=paint('st',(.45,.47,.50),.4,.3,.4,.4); wt=paint('w',WH,.3,.3); gl=bl.mat('in',(.03,.045,.06),.25)
    for k,c in enumerate(((.70,.055,.03),(.88,.50,.03),(.03,.25,.55),(.07,.38,.09))):
        x=-9+6*k; m=paint(f'c{k}',c,.4,.3,.32); 
        lathe('g',[(-2.6,.9),(-2.4,1.35),(-1.9,1.55),(-1.05,1.62)],m,48).rotation_euler=(0,D(-90),0); o=bpy.context.collection.objects[-1]; o.location=(x,0,0); cyl(1.68,.16,(x,0,-1.05),wt,seg=48,bev=.04); cyl(1.35,1.5,(x,0,-.6),gl,seg=32); [tube([(x+1.4*math.cos(a),1.4*math.sin(a),-1.05),(x+1.3*math.cos(a),1.3*math.sin(a),.25)],.09,.09,st) for a in np.arange(6)*math.pi/3+.26]
        o=lathe('r',[(.2,1.85),(.3,1.85),(.75,1.2),(1.05,.3),(1.1,.02)],m,48); o.rotation_euler=(0,D(-90),0); o.location=(x,0,0); cyl(1.88,.14,(x,0,.2),wt,seg=48); tube([(x,0,1.),(x,0,1.5)],.16,.16,st)
    shotbox('bld_gond',-120,120,18,28,1.5,0.)
# --- skyscrapers: 240 wide, 80 street level + 10 floors of 34, 130 above the roof. index.html repeats floors 3..8 and stretches bay by bay
def sky(v):
    c0=1/math.cos(D(T)); FH=3.4*c0; G=8.*c0; NF=10; top=G+NF*FH; r=np.random.default_rng(10+v); gl=[glass(f'g{k}',c) for k,c in enumerate([[(.020,.085,.15),(.03,.12,.20),(.015,.06,.11)],[(.03,.05,.065),(.05,.075,.09),(.02,.035,.05)],[(.015,.09,.10),(.03,.14,.15),(.012,.06,.075)]][v])]; bd=bl.mat('bd',(.42,.38,.31),.9); dk=paint('dk',(.06,.065,.075),.4,.3,.4,.4); st=steel('st',.45,.1); con=rough_('con',(.33,.32,.30),(.50,.48,.45),.8,.25)
    body=[paint('b0',(.23,.30,.38),.2,.25,.35,.5),rough_('b1',(.46,.38,.28),(.62,.54,.42),.8,.2,.85,dirt=.3),paint('b2',(.12,.17,.18),.3,.3,.4,.4)][v]; ac=[st,rough_('b1b',(.38,.31,.23),(.54,.46,.35),.8,.2),paint('b2b',(.50,.47,.41),.3,.3,.6)][v]
    box('core',(23.6,12,top),(0,.4,top/2),(0,0,0),body,0); X0=-11.2; bw=2.8
    def pane(x,z,w,h,y,m,t=(5,13)):
        o=box('pn',(w,.10,h),(x,y,z),(-D(r.uniform(*t)),0,D(r.uniform(-1.5,1.5))),m,0)
    for f in range(NF):
        z=G+f*FH
        for b in range(8):
            x=X0+bw*(b+.5); m=gl[r.choice(3,p=(.55,.25,.20))]
            if v==0: pane(x,z+1.75,2.55,2.7,-5.85,m); (r.random()<.18) and box('bl',(2.4,.05,1.0),(x,-6.05,z+2.55),(0,0,0),bd,0)
            if v==1: [pane(x+q,z+1.75,.88,2.1,-5.72,m,(3,5)) for q in(-.48,.48)]; box('sl',(2.2,.5,.2),(x,-5.9,z+.6),(0,0,0),ac,.03); box('sp',(2.3,.2,.75),(x,-5.75,z+.15),(0,0,0),ac,.04); (r.random()<.25) and box('bl',(1.9,.05,.8),(x,-5.85,z+2.4),(0,0,0),bd,0)
            if v==2: pane(x,z+1.85,2.7,1.9,-5.75,m); (r.random()<.2) and box('bl',(1.2,.05,1.7),(x+.6,-5.95,z+1.85),(0,0,0),bd,0)
        if v==0: box('sp',(23.0,.3,.5),(0,-5.95,z+.05),(0,0,0),body,.03)
        if v==2: box('sp',(23.8,1.1,1.05),(0,-6.0,z+.2),(0,0,0),ac,.06)
    for b in range(9):
        x=X0+bw*b
        if v==0: box('mu',(.22,.55,NF*FH),(x,-6.05,G+NF*FH/2),(0,0,0),st,.03)
        if v==1: box('mu',(.82,1.1,NF*FH+1),(x,-6.0,G+NF*FH/2),(0,0,0),body,.08)
        if v==2: box('mu',(.16,.3,NF*FH),(x,-5.85,G+NF*FH/2),(0,0,0),dk,0)
    for s in(-1,1): box('ed',(.85,1.4,top),(s*11.6,-5.7,top/2),(0,0,0),body if v!=2 else ac,.08)
    # street level
    box('gb',(24,1.8,1.6),(0,-6,G-.6),(0,0,0),ac if v!=1 else body,.1); 
    for b in range(8):
        x=X0+bw*(b+.5); 
        if b not in(3,4): box('sg',(2.45,.1,4.6),(x,-6.0,3.6),(-D(6),0,0),gl[b%2],0)
        box('sp',(.34,.7,6.6),(X0+bw*b,-6.2,3.6),(0,0,0),dk if v!=1 else body,.04)
    box('sp',(.34,.7,6.6),(X0+bw*8,-6.2,3.6),(0,0,0),dk if v!=1 else body,.04); box('bs',(24.2,1.2,1.2),(0,-6.4,.6),(0,0,0),con,.06); box('en',(5.3,.3,5.4),(0,-6.1,2.8),(0,0,0),bl.mat('lo',(.9,.6,.3),.4,0,(.95,.55,.20),.55),0); [box('ef',(.16,.4,5.4),(x,-6.4,2.8),(0,0,0),st,.02) for x in(-2.6,-1.3,0,1.3,2.6)]; box('cn',(7.2,3.2,.45),(0,-7.6,5.9),(0,0,0),[st,dk,ac][v],.08); [tube([(x,-9,6),(x*.8,-6.4,7.6)],.07,.07,st) for x in(-3.2,3.2)]
    # roof
    box('pa',(24.6,13,1.1),(0,0,top+.1),(0,0,0),dk if v!=1 else body,.1); 
    if v==0:
        box('ph',(11,7,3.0),(0,1,top+2),(0,0,0),body,.1); [box('v',(.12,.1,2.4),(-5+k*.62,-2.55,top+2.),(0,0,0),st,0) for k in range(17)]; [tube([(0,0,top+3+a),(0,0,top+3+b)],q,q,mm) for a,b,q,mm in((0,2.6,.34,st),(2.6,5.2,.24,st),(5.2,7.6,.13,dk))]; [beam((s*1.6,0,top+3.4),(0,0,top+6.6),.14,st) for s in(-1,1)]; bpy.ops.mesh.primitive_uv_sphere_add(radius=.42,location=(0,0,top+10.7)); bpy.context.object.data.materials.append(bl.mat('rl',(1,.1,.05),.3,0,(1,.05,.03),1.6)); [box('ac',(2.4,2.2,1.6),(x,-2,top+1.3),(0,0,0),st,.1) for x in(-8.8,8.2)]
    if v==1:
        for w,h,z in((17,3.0,0),(11,3.0,3.),(5.5,2.6,6.)): box('stp',(w,8,h),(0,0,top+.6+z+h/2),(0,0,0),body,.1); box('cp',(w+.6,8.6,.4),(0,0,top+.6+z+h),(0,0,0),ac,.06); n=int(w/1.4); [box('nw',(.5,.2,h*.6),(-w/2+w*(k+.5)/n,-4.02,top+.6+z+h/2),(0,0,0),gl[0],0) for k in range(n)]
        cyl(.5,3.2,(0,0,top+10.7),ac,r2=.06,seg=20)
    if v==2:
        rail(-11.8,11.8,-6,top+.6,st,1.1,1.5); wd=planks('wd',(.36,.20,.11),.4); cyl(2.3,3.6,(-5.6,0,top+4.6),wd,seg=48); cyl(2.6,1.5,(-5.6,0,top+7.1),dk,r2=.1,seg=48); [cyl(2.36,.14,(-5.6,0,top+z),dk,seg=48) for z in(3.4,4.6,5.8)]; [tube([(-5.6+a,b,top+.5),(-5.6+a,b,top+2.9)],.14,.14,dk) for a in(-1.6,1.6) for b in(-1.4,1.4)]; box('ph',(6.5,6,3.2),(4.6,1,top+2.1),(0,0,0),ac,.1); box('dr',(1.3,.2,2.3),(3.6,-2.05,top+1.7),(0,0,0),dk,.03); cyl(1.0,.3,(8.6,-3,top+2.2),st,(D(60),0,D(-30)),32,1.35); tube([(8.6,-2.6,top+.6),(8.6,-2.8,top+2.2)],.12,.12,st); cyl(.6,.2,(6.4,-2.1,top+2.4),dk,(D(90),0,0),24)
    shotbox(f'bld_sky_{v}',-140,140,550,0,1.0,-6.6)
def sky_0(): sky(0)
def sky_1(): sky(1)
def sky_2(): sky(2)
def fnd():   # foundation wall 24 x 19.2 units, seamless left-right is made in the finishing step
    c=rough_('con',(.23,.215,.195),(.40,.38,.345),.8,.35,.92,dirt=.6); w=bricks('b',(.25,.235,.215),(.37,.35,.32),(.13,.12,.11),3.2,1.6,None,.06,1.,.92)
    box('w',(30,2,22),(0,1,-9),(0,0,0),w,0); box('top',(30,2.6,1.3),(0,.7,-.65),(0,0,0),c,.12); shotbox('fnd_raw',-120,120,0,192,1.0,0.,g=(1.1,1.05,40,1.0))
def chunk():  # eight grey pieces for rubble: 4 lumps, 2 slabs, 2 splinters; tinted in the game
    from mats import stone; g=N("ch"); p=g.obj(); f=g.noise(2.6,8,.7,p); g.bs(Base_Color=g.mix(g.ramp(f,.3,.7),(.38,.38,.38),(.78,.78,.78)),Roughness=.85); g.bump(f,.5,.12); r=np.random.default_rng(7)
    for k in range(8):
        x=-21+6*k; o=stone(30+k,g.m,.9,.9,3); o.location=(x,0,0); o.rotation_euler=(.2,.3 if k<4 else 0,0); sc=[(2.5,2,1.75),(2.4,2,1.6),(2.2,2,1.9),(2.6,2,1.5),(2.7,1.5,1.25),(2.7,1.5,1.2),(2.75,1,.75),(2.75,1,.7)][k]; o.scale=sc
        if k>=4: me=o.data; v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=np.sign(v)*np.abs(v)**.55*.95; me.vertices.foreach_set('co',v.astype(np.float32)); me.update()
    shotbox('bld_chunk',-240,240,20,20,1.0667,0.)
if __name__=='__main__': run(globals(),['wtow_0','wtow_1','derr','rig','adobe_0','adobe_1','igloo','radar','obs_0','obs_1','mstat','silo','wheel','rim','gond','sky_0','sky_1','sky_2','fnd','chunk'],32)
