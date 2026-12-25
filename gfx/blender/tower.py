"""launch tower (top, body, stump), its falling pieces, drop rocket"""
from bld_lib import *
def mats():
    return dict(leg=paint('leg',(.17,.20,.25),.8,.4,.4,.2,(.55,.55,.56),.35),br=paint('br',(.34,.37,.41),.6,.4,.42,.4,(.6,.6,.6),.4),red=paint('red',(.72,.085,.03),.7,.45,.38,0,(.45,.44,.43),.12),wh=paint('wh',(.56,.54,.50),.5,.5,.45,0,(.4,.38,.36),.2),
      yel=paint('yel',(.90,.50,.03),.8,.35,.4,0,(.3,.29,.28),.15),dk=paint('dk',(.055,.06,.07),.7,.3,.45,.3,(.45,.45,.45)),st=steel('st',.50,.12,.30),con=rough_('con',(.30,.29,.27),(.52,.50,.46),1.,.4),hz=hazard(),gl=glass(),grate=paint('gr',(.25,.26,.28),.6,.4,.5,.5,rust=.4))
def bolts(r,z,n,mt,y0=0,rb=.13):
    for k in range(n):
        a=math.pi+math.pi*(k+.5)/n; bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=5,radius=rb,location=(r*math.cos(a),y0+r*math.sin(a),z)); bpy.context.object.data.materials.append(mt)
def barrel(M,z0,z1,slot=None):
    R=4.4
    def shell(a,b,t0=0,t1=2*math.pi,r=R,mt=None):
        n=72; th=np.linspace(t0,t1,n); P=[(r*math.cos(t),r*math.sin(t),z) for z in(a,b) for t in th]; o=mesh('sh',P,[[k,k+1,k+1+n,k+n] for k in range(n-1)],mt or M['st'],True); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.35; m.offset=-1; return o
    if slot:
        s0,s1=slot; shell(z0,s0); shell(s1,z1); g=math.asin(.70); shell(s0,s1,-math.pi/2+g,1.5*math.pi-g); dk=bl.mat('in',(.012,.016,.022),.6,.3); shell(s0-.5,s1+.5,.05,math.pi-.05,3.9,dk)
        for z in(s0,s1): box('sf',(7.2,.9,.5),(0,-3.6,z),(0,0,0),M['yel'],.08)
        for s in(-1,1): box('sf',(.42,.5,s1-s0),(s*3.25,-3.2,(s0+s1)/2),(0,0,0),M['dk'],.06); box('lamp',(.14,.1,s1-s0-1.6),(s*2.75,-2.4,(s0+s1)/2),(0,0,0),bl.mat('l',(1,.8,.5),.5,0,(1,.72,.35),2.2),0)
    else: shell(z0,z1)
    z=z0+2.5; k=0
    while z<z1-1:
        if not slot or z<slot[0]-1.5 or z>slot[1]+1: 
            if k%3==1: cyl(R+.55,.95,(0,0,z),M['yel'],seg=72,bev=.08); bolts(R+.55,z,12,M['dk'])
            else: cyl(R+.16,.34,(0,0,z),M['st'],seg=72,bev=.05); bolts(R+.02,z+.55,14,M['st'],rb=.10)
        z+=4; k+=1
def foot(M,x,y):
    box('ft',(4.6,4.2,1.6),(x,y,-.1),(0,0,0),M['con'],.15); box('ft',(3.0,2.8,.35),(x,y,.8),(0,0,0),M['leg'],.06); [cyl(.18,.4,(x+a,y+b,1.1),M['st'],seg=8) for a in(-1.2,1.2) for b in(-1.1,1.1)]
H=90.; lz=lambda f:f*(H-4); lx=lambda f:17-10*f; ly=lambda f:9-3*f
def tower():
    M=mats()
    for sy in(1,-1):
        for sx in(-1,1):
            ibeam((sx*lx(0),sy*ly(0),0),(sx*lx(1),sy*ly(1),H-3),1.35,M['leg']); foot(M,sx*17,sy*9)
    lv=[i/8 for i in range(9)]
    for a,b in zip(lv,lv[1:]):
        w=.55; y=ly(a)-.2; y2=ly(b)-.2
        for s in(-1,1): ibeam((s*lx(a),y,lz(a)),(-s*lx(b),y2,lz(b)),w,M['br'])
        ibeam((-lx(b),y2,lz(b)),(lx(b),y2,lz(b)),.7,M['br'])
        for sx in(-1,1):
            ibeam((sx*lx(a),-ly(a),lz(a)),(sx*lx(b),ly(b),lz(b)),.5,M['br']); ibeam((sx*lx(b),-ly(b),lz(b)),(sx*lx(b),ly(b),lz(b)),.6,M['br'])
            for sy in(-1,1): box('gus',(2.0,.22,2.2),(sx*(lx(b)-.5),sy*ly(b)-.75,lz(b)),(0,D(sx*-6),0),M['leg'],.05); [cyl(.13,.2,(sx*(lx(b)-.5)+p,sy*ly(b)-.9,lz(b)+q),M['st'],(D(90),0,0),8) for p in(-.6,.6) for q in(-.7,.7)]
        # tie from the front legs to the barrel
        for sx in(-1,1): ibeam((sx*lx(b),-ly(b),lz(b)),(sx*4.2,-1.5,lz(b)),.55,M['br'])
    for f in(2/8,5/8):   # service platforms with rails, in front of the legs
        z=lz(f)+.5; x=lx(f)+1.6; y=-ly(f)-1.2; box('pl',(2*x,2.6,.3),(0,y,z),(0,0,0),M['grate'],.04); box('pl',(2*x,.14,.55),(0,y-1.35,z-.1),(0,0,0),M['yel'],.03); rail(-x,x,y-1.2,z+.15,M['yel'],2.0,2.2)
        tube([(x-1.2,y-1.2,z+2.2),(x-1.2,y-1.2,z+3.6)],.06,.06,M['dk'])
    ladder(-6.1,-2.2,1,lz(1)-3,M["br"],1.1)
    barrel(M,-.3,H-2,(H-17,H-2.6))
    cyl(5.8,2.4,(0,0,1.0),M['dk'],seg=72,bev=.15); bolts(5.8,1.4,14,M['st'],rb=.16)
    # pipes along the barrel
    for x,r,m in((5.2,.28,'st'),(5.9,.2,'red')): tube([(x,-1.4,1),(x,-1.4,H-3)],r,r,M[m])
    # head cabin: red house with white cap band, windows, catwalk
    c=H; box('cab',(21,12,4.0),(0,0,c+.9),(0,0,0),M['red'],.25); box('cap',(22,13,.8),(0,0,c+3.0),(0,0,0),M['wh'],.15); box('hz',(21.2,12.2,.9),(0,0,c-1.2),(0,0,0),M['hz'],.08)
    for s in(-1,1):
        for q in(0,1): window(s*(4.6+q*3.0),c+1.25,2.1,1.5,-6.02,M['dk'],M['gl'],False,(0,0))
        tube([(s*10.2,-5,c+3.4),(s*10.2,-5,c+5.2)],.08,.08,M['dk']); 
        box('fl',(1.5,.7,1.0),(s*9.6,-6.0,c+4.1),(D(-20),0,0),M['dk'],.08); box('fl',(1.2,.05,.75),(s*9.6,-6.38,c+4.0),(D(-20),0,0),bl.mat('l',(1,1,.9),.3,0,(1,.92,.7),1.6),0)
    rail(-10.6,10.6,-6.2,c+3.4,M['yel'],1.3,2.65)
    box('mb',(3.2,3.0,1.4),(0,0,c+4.0),(0,0,0),M['dk'],.15)
    for s in(-1,1): tube([(s*.7,-.4,c+4.4),(0,-.0,c+7.2)],.13,.1,M['leg'])
    tube([(0,0,c+4),(0,0,c+7.3)],.16,.12,M['leg']); [tube([(-.8+.15*k,0,c+5+.7*k),(.8-.15*k,0,c+5+.7*k)],.07,.07,M['leg']) for k in range(3)]
    cyl(.55,.3,(0,0,c+7.2),M['dk'])
    cyl(1.0,.35,(4.4,-1,c+5.4),M['wh'],(D(62),0,D(38)),32,1.25); tube([(4.2,0,c+3.6),(4.3,-.7,c+5.3)],.12,.12,M['leg'])
def full(): tower(); shotbox('tower_top',-125,125,990,-700,2.0,-9.); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in('CAMERA','LIGHT')]; shotbox('tower_body',-195,195,702,16,1.15,-9.)
def test(): tower(); shotbox('tw_test',-200,200,1000,20,.6,-9.,save=True)
def stump():
    M=mats(); r=np.random.default_rng(4)
    for sy in(1,-1):
        for sx,h in((-1,19.6 if sy<0 else 15),(1,18.4 if sy<0 else 13)):
            f=h/86; p=[(sx*lx(q),sy*ly(q),lz(q)) for q in(0,f*.72)]; ibeam(*p,1.35,M['leg']); e=Vector(p[1]); d=Vector((sx*(1.0 if sy<0 else -1.2),0,h*.28)); ibeam(e-Vector((0,0,.1)),e+d*.55,1.33,M['leg']); ibeam(e+d*.54,e+d*.8+Vector((sx*.9,0,0)),1.3,M['leg']); foot(M,sx*17,sy*9)
    y=ly(0)-.2
    for s in(-1,1): ibeam((s*17,y,0),(s*4,y,7.6 if s>0 else 5.),.55,M['br']); ibeam((s*4,y,7.6 if s>0 else 5.),(s*2.,y-1,7.4 if s>0 else 6.8),.55,M['br'])
    # torn barrel: jagged edge, dark inside
    n=120; th=np.linspace(0,2*np.pi,n+1); top=11.6+1.0*np.sin(th*3+1)+np.abs(((th*5.1/np.pi)%1)-.5)*3+r.normal(0,.22,n+1); top[-1]=top[0]; V=[]; 
    zs=np.linspace(0,1,9)
    for q in zs: rr=4.4+(.55*max(0,q-.72)/.28)*(1+.8*np.sin(th*4)); V+=[(a*math.cos(t),a*math.sin(t),-.3+(z+.3)*q) for a,t,z in zip(rr if np.ndim(rr) else [rr]*(n+1),th,top)]
    o=mesh('torn',V,gridf(9,n+1)[:,::-1],M['st']); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.3
    cyl(4.95,.95,(0,0,6.2),M['yel'],seg=72,bev=.08); bolts(4.95,6.2,12,M['dk']); cyl(5.8,2.4,(0,0,1.0),M['dk'],seg=72,bev=.15); bolts(5.8,1.4,14,M['st'],rb=.16)
    for x,y,s in((-9,-6,1.),(8.5,-7,.8),(11,-5,.6),(-11.5,-8,.5)): box('jk',(2.6*s,1.4*s,.5*s),(x,y,.4*s),r.uniform(-.4,.4,3),M['leg'],.05)
    shotbox('tower_stump',-205,205,210,16,1.15,-9.)
def pieces():
    """lying pieces, one sheet: each row cropped below"""
    M=mats(); ibeam((-11,0,40),(11,0,40),1.5,M['leg']); [box('g',(1.8,.2,1.9),(x,-.8,40),(0,0,0),M['leg'],.05) for x in(-10,10)]; [cyl(.14,.2,(x+a,-.95,40+b),M['st'],(D(90),0,0),8) for x in(-10,10) for a in(-.5,.5) for b in(-.5,.5)]
    ibeam((-12,0,36),(12,0,36),.85,M['br'])
    n0=set(bpy.data.objects); R=3.4
    o=lathe('tb',[(-6.5,R),(6.5,R)],M['st'],72); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.4; o.location=(0,0,30)
    for x in(-3.6,3.6): cyl(R+.4,.9,(x,0,30),M['yel'],(0,D(90),0),72,bev=.08); [cyl(.14,.3,(x,(R+.4)*-math.cos(a),30+(R+.4)*math.sin(a)),M['dk'],(0,0,0),8) for a in np.linspace(-1.2,1.2,7)]
    cyl(3.0,.3,(6.4,0,30),bl.mat('in',(.01,.01,.012),.9),(0,D(90),0)); 
    c=22; box('cab',(21,8,4.0),(0,0,c),(0,0,0),M['red'],.25); box('cap',(22,9,.8),(0,0,c+2.1),(0,0,0),M['wh'],.15); box('hz',(21.2,8.2,.8),(0,0,c-2.1),(0,0,0),M['hz'],.08)
    for x in(-7.6,-4.6,4.6,7.6): window(x,c+.3,2.1,1.5,-4.02,M['dk'],M['gl'],False,(0,0))
    beam((-2.1,0,17),(2.1,0,17),.7,M['dk']); [beam((x,0,16),(x,0,18),.3,M['leg']) for x in(-1.4,0,1.4)]
    im=shotbox('pcs',-125,125,430,-140,1.15,0,save=False)
    for nm,z,hh,hw in(('leg',40,1.0,11.2),('brace',36,.55,12),('tube',30,4.1,6.7),('cab',22,2.8,11.2),('mast',17,1.2,2.3)):
        y=(43-z)*11.5; x=12.5*11.5; q=im.crop((int(x-hw*11.5),int(y-hh*11.5),int(x+hw*11.5),int(y+hh*11.5))); q.save(OUT+f'tower_pc_{nm}.png'); print(nm,q.size)
def rocket():
    """drop rocket: nose up, classic outline 20 wide each side, y -60..44, scale 3.2 -> units /10"""
    k=.32; M=mats(); wh=paint('hull',(.80,.79,.76),.35,.4,.35,.1,(.5,.5,.5),.05,sc=.8); prof=[(-4.0,1.55),(-4.0,1.9),(-3.0,2.0),(0,2.0),(1.2,1.96),(2.4,1.78),(3.4,1.45)]; nose=[(3.4,1.47),(4.2,1.12),(5.0,.68),(5.7,.25),(6.0,.03)]
    def lz_(p,mt): o=lathe('l',[(a*10*k,b*10*k) for a,b in p],mt,96); o.rotation_euler=(0,D(-90),0); return o
    lz_(prof,wh); lz_(nose,M['red']); s=10*k; ring=lambda z,r,h,m: cyl(r*s,h*s,(0,0,z*s),M[m],seg=96,bev=.06)
    ring(3.36,1.50,.16,'dk'); ring(-.05,2.04,.10,'st'); ring(-3.1,2.05,.28,'st'); ring(-3.72,2.02,.2,'red')
    for z in(1.0,-3.35): bolts(2.0*s,z*s,16,M['st'],rb=.11)
    lz_([(-4.0,1.3),(-4.35,1.0),(-4.9,1.45),(-5.15,1.55)],M['st'])
    for a in(0,math.pi):   # swept fins
        sx=math.cos(a); o=plate([(sx*1.9*s,-1.6*s),(sx*2.6*s,-2.6*s),(sx*3.35*s,-4.45*s),(sx*3.3*s,-4.75*s),(sx*2.4*s,-4.15*s),(sx*1.9*s,-3.9*s)],-.35,.7,M['red'],.1)
    o=plate([(-.35,-3.25*s),(.35,-3.25*s),(.35,-4.5*s),(-.35,-4.7*s)],-3.2*s,2.0*s,M['red'],.1)
    cyl(.78*s,.8,(0,-1.92*s,1.25*s),M['dk'],(D(90),0,0),48,bev=.06); cyl(.60*s,.95,(0,-1.92*s,1.25*s),bl.mat('pg',(.03,.22,.32),.05),(D(90),0,0),48); [cyl(.11,.98,(.69*s*math.cos(a),-1.94*s,1.25*s+.69*s*math.sin(a)),M['st'],(D(90),0,0),8) for a in np.arange(8)*math.pi/4]
    # open drop hatch
    box('ho',(2.75*s,.6,2.3*s),(0,-2.0*s,-2.05*s),(0,0,0),M['hz'],.08); box('hi',(2.35*s,.7,1.9*s),(0,-2.02*s,-2.05*s),(0,0,0),bl.mat('in',(.010,.009,.010),.9),0); 
    for x in(-1.05*s,1.05*s): box('hr',(.22,.8,1.9*s),(x,-2.04*s,-2.05*s),(0,0,0),M['st'],.04)
    shotbox('tower_rocket',-3.6*32,3.6*32,6.2*32,5.3*32,1.15,-2.*s)
run(globals(),['full','stump','pieces','rocket'],32)
