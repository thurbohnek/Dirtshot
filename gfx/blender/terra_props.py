"""Terra props per biome: 10-14 desert, 20-24 tundra, 30-34 volcano, vc = volcano crater rim.  python3 terra_props.py 10 11 ..."""
from plants import *
from mats import stone,rockmat
from PIL import Image
TMP=os.environ.get('GFXTMP','/tmp/tr/r')+'/'; os.makedirs(TMP,exist_ok=True)
LOW={1:(.40,.28,.15),2:(.50,.60,.72),3:(.26,.17,.13)}
def shot(name,b,wid,hei,px,gain=1.05,sun=4.6):
    s=bpy.context.scene; studio(up=(.75,.95,1.3),mid=(.75,.80,.85),low=LOW[b],strength=.75); bl.sun((D(48),0,D(-38)),sun,.06,(1,.94,.82)); bl.sun((D(70),0,D(60)),.7,.5,(.8,.9,1)); w=max(wid,hei); W,H=(px,int(px*hei/wid)) if wid>=hei else (int(px*wid/hei),px)
    bl.ortho(w,rot=(D(86),0,0),loc=(0,-50*math.cos(D(4)),hei/2-.06*w+50*math.sin(D(4)))); f=TMP+f'{name}.png'; bl.render(f,W,H); im=grade(Image.open(f),1.12,1.10,60,gain); a=np.asarray(im.getchannel('A')); ys,xs=np.where(a>20); im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); im.save(OUT+f'terra_{name}.png'); print('PROP',name,im.size,flush=True)
DRY=('#8a7434','#b59a4c','#d8bf74','#efdca0')
def dry(seed,n,x,h,cols=DRY,w=.05): grassblades(n,(-x,x),(-1.2,.6),h,np.random.default_rng(seed),leafmat('dg',.3),cols,w=w,lean=.7)
def snowmat(sub=.3):
    g=N('snow'); p=g.pos(); g.bs(Base_Color=lin('#f4f8fc'),Roughness=.6,Subsurface_Weight=sub,Subsurface_Scale=.3); g.b.inputs['Subsurface Radius'].default_value=(.5,.8,1.); g.bump(g.noise(3.5,5,.6,p),.18,.12); return g.m
def drift(x,y,sx,sy,h,mt,seed=0):
    """low heap on the ground: snow, sand or ash"""
    from mathutils import noise as mn
    n=60; u=np.linspace(-1,1,n); X,Y=np.meshgrid(u,u); R=np.hypot(X,Y); Z=np.clip(1-R**2,0,1)**1.3; Z*=1+.35*np.array([mn.noise(Vector((a*1.9+seed,b*1.9,seed*.7))) for a,b in zip(X.ravel(),Y.ravel())]).reshape(X.shape); return mesh('drift',np.stack([x+X*sx,y+Y*sy,Z*h-.12-np.clip(R-.97,0,1)*6],-1).reshape(-1,3),gridf(n,n)[:,::-1],mt)
def dead(seed,h,mt,lev=3,spread=1.,lean=0.,thin=1.):
    r=np.random.default_rng(seed)
    def br(p,d,l,rad,v):
        pts=[p]; q=np.array(p,float); d=np.array(d,float)
        for k in range(7): d+=r.normal(0,.13,3); d[2]+=.02; d/=np.linalg.norm(d); q=q+d*l/7; pts.append(tuple(q))
        tube(pts,rad,rad*.5 if v else rad*.15,mt)
        if v==0 or l<.35: return
        for k in range(r.integers(3,5)):
            a=r.random()*6.283; t=r.uniform(.35,.95); e=d*(.5+.5*t)+np.array([math.cos(a),math.sin(a)*.8,r.uniform(.0,.5)])*spread*(1.1-.35*t); br(pts[int(3+t*4)],e/np.linalg.norm(e),l*r.uniform(.45,.68),rad*.5,v-1)
    br((0,0,-.3),(lean,0,1),h*.5,h*.045*thin,lev)
# ---- desert
def cactusmat():
    g=N('cac'); t=g.n('Attribute',2,_p=dict(attribute_name='r')); p=g.pos(); n=g.noise(1.3,5,.6,p); c=g.mix(t,lin('#28452a'),lin('#6f8f58')); c=g.mix(g.ramp(n,.55,.8),c,lin('#9a9a50')); g.bs(Base_Color=c,Roughness=.6); g.bump(g.noise(14,3,.7,p),.25,.06); return g.m
def arm(pts,rad,mt,ribs=13,seed=0,spine=None):
    """ribbed column along a smooth path"""
    P=np.array(pts,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L_=t[-1]; m=90; s=np.linspace(0,L_,m); from_=[np.interp(s,t,P[:,k]) for k in range(3)]; Q=np.stack(from_,-1)
    for _ in range(26): Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); ny=np.tile([0,1.,0],(m,1)); ny-=T*(ny*T).sum(1,keepdims=True); ny/=np.linalg.norm(ny,axis=1,keepdims=True); nx_=np.cross(ny,T); k=ribs*10; th=np.linspace(0,2*np.pi,k,endpoint=False); rb=np.abs(np.cos(th*ribs/2))**.7; R=rad*(.80+.22*rb); end=np.sqrt(np.clip(1-np.clip((s-(L_-rad*1.1))/(rad*1.1),0,1)**2,0,1))*(1-.10*np.cos(s*1.1+seed)*.5); end[-1]=.001
    v=Q[:,None]+((nx_[:,None]*np.cos(th)[None,:,None]+ny[:,None]*np.sin(th)[None,:,None])*(R[None,:]*end[:,None])[...,None]); o=mesh('arm',v.reshape(-1,3),gridf(m,k,True),mt); attr(o,'r',np.tile(rb**2,m)); r=np.random.default_rng(seed); sp=spine or bl.mat('sp',lin('#e9dfb8'),.6); V=[];F=[]
    for i in range(3,m-1,2):
        for q in range(ribs):
            j=q*20//2; c=v[i,j]; d=(c-Q[i]); d/=max(np.linalg.norm(d),1e-6)
            for _ in range(2):
                e=d+r.normal(0,.5,3); e/=np.linalg.norm(e); w=np.cross(e,[0,.3,1]); w/=np.linalg.norm(w)+1e-9; b=len(V); V+=[c-w*.010,c+w*.010,c+e*rad*.30]; F.append([b,b+1,b+2])
    mesh('spines',V,F,sp,False)
def flower(p,rad,col='#f6e7ef'):
    m=bl.mat('fl',lin(col),.6); y=bl.mat('fy',lin('#f3b52a'),.6); bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=rad*.4,location=p); bpy.context.object.data.materials.append(y)
    for k in range(9): a=k*.698; bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=5,radius=rad*.5,location=(p[0]+rad*.7*math.cos(a),p[1]+rad*.7*math.sin(a),p[2]+rad*.1)); o=bpy.context.object; o.scale=(1,1,.4); o.data.materials.append(m)
def sandst(name='ss'):
    g=N(name); p=g.pos(); z=g.n('SeparateXYZ',2,i0=p); w=g.noise(.5,4,.6,p); s=g.n('Combine'+'XYZ',Z=g.ma('ADD',g.ma('MULTIPLY',z,1.),g.ma('MULTIPLY',w,.9))); f=g.noise(3.2,5,.7,g.n('Mapping',Vector=s,Scale=(0,0,1.))); c=g.mix(g.ramp(f,.35,.65),lin('#9c4f2c'),lin('#e3a468')); c=g.mix(g.ma('MULTIPLY',g.ramp(g.noise(5,7,.7,p),.4,.7),.35),c,lin('#c98a56')); g.bs(Base_Color=c,Roughness=.92); g.bump(g.ma('ADD',f,g.ma('MULTIPLY',g.noise(5,7,.7,p),.5)),.55,.16); return g.m
def hood(prof,mt,seed,ang=.0,seg=120):
    """layered sandstone: a turned shape made irregular. prof = [(z,r)]"""
    from mathutils import noise as mn
    p=np.array(prof,float); z=np.linspace(p[0,0],p[-1,0],110); rr=np.interp(z,p[:,0],p[:,1]); 
    for _ in range(3): rr[1:-1]=(rr[:-2]+2*rr[1:-1]+rr[2:])/4
    th=np.linspace(0,2*np.pi,seg,endpoint=False); V=[]
    lay=np.array([mn.noise(Vector((seed,q*2.3,0))) for q in z]);
    for i,q in enumerate(z):
        for t in th: c,s=math.cos(t),math.sin(t); n=mn.fractal(Vector((c*1.1+seed,s*1.1,q*.55)),.8,2.,5); k=rr[i]*(1+.24*n+.13*lay[i]); V.append((k*c+ang*q,k*s*.8,q))
    V+= [(ang*z[-1],0,z[-1]+.02)]; n=len(z); F=gridf(n,seg,True); o=mesh('hood',V[:-1],F,mt); b=(n-1)*seg; mesh('cap',V,[[b+i,b+(i+1)%seg,n*seg] for i in range(seg)],mt); return o
def p10(): # tall cactus
    m=cactusmat(); arm([(0,0,-.3),(0,0,3),(.05,0,6),(0,0,9.2)],.78,m,15,1); arm([(.3,0,3.2),(1.3,-.1,3.25),(2.0,-.1,3.5),(2.15,-.1,4.6),(2.15,-.1,6.7)],.50,m,12,2); arm([(-.3,0,4.3),(-1.2,-.1,4.3),(-1.85,-.1,4.6),(-1.95,-.1,5.5),(-1.95,-.1,7.3)],.47,m,12,3); arm([(.2,-.3,5.6),(.7,-.9,5.7),(.95,-1.1,6.2),(.95,-1.1,7.2)],.36,m,11,4)
    for q in((0,-.25,9.25),(.3,-.5,9.05),(-.35,-.4,9.0),(2.15,-.3,6.75),(-1.95,-.35,7.32)): flower(q,.17)
    dry(1,150,1.4,.9); mt=rockmat('r',lin('#a8784a'),lin('#e0b98a')); boulder(3,mt,.42,(1.2,-.8,.12),.8); boulder(5,mt,.28,(-1.0,-1.,.08),.8); shot('prop_10',1,7,11.6,440,1.0,4.2)
def p11(): # prickly pear, barrel cactus, stones
    r=np.random.default_rng(4); m=cactusmat(); g=N('pad'); p=g.obj(); n=g.noise(2.,4,.6,p); g.bs(Base_Color=g.mix(g.ramp(n,.35,.7),lin('#486a42'),lin('#8a9f66')),Roughness=.55); v=g.n('TexVoronoi',Vector=p,Scale=5.); g.bump(g.ramp(v,.0,.22),.5,.08); pad=g.m; sp=bl.mat('sp',lin('#f0e6c0'),.6)
    def pr(p0,a,s,lev,ya):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,radius=1); o=bpy.context.object; o.scale=(s*.72,s*.17,s); d=np.array([math.sin(a),0,math.cos(a)]); c=np.array(p0)+d*s*.93; o.location=c; o.rotation_euler=(0,a,ya); o.data.materials.append(pad); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); tp=np.array(p0)+d*s*1.8; V=[];F=[]
        for _ in range(60):
            u,w=r.uniform(-.65,.65)*s,r.uniform(-.85,.85)*s; q=c+np.array([math.cos(a)*u+math.sin(a)*w,-.17*s,-math.sin(a)*u+math.cos(a)*w]); 
            if (u/.72)**2+w**2>s*s*.8: continue
            e=r.normal(0,.5,3)+[0,-1,.2]; b=len(V); V+=[q-[.012,0,0],q+[.012,0,0],q+e*.13]; F.append([b,b+1,b+2])
        mesh('sp',V,F,sp,False)
        if lev==0:
            for k in range(r.integers(1,4)): b_=a+r.uniform(-.6,.6); q=c+np.array([math.sin(b_)*s*.86,-.05,math.cos(b_)*s*1.0]); bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=8,radius=.13,location=q); f=bpy.context.object; f.scale=(1,1,1.5); f.data.materials.append(fr)
            return
        for k in range(2 if lev>1 or r.random()<.7 else 1): b_=a+(-.55 if k==0 else .55)*r.uniform(.6,1.2); pr(c+np.array([math.sin(b_)*s*.72,r.uniform(-.1,.1),math.cos(b_)*s*.9]),b_,s*r.uniform(.72,.88),lev-1,ya+r.uniform(-.4,.4))
    fr=bl.mat('fr',lin('#c8264a'),.35); pr((-.9,0,-.15),-.25,.85,2,.1); pr((-.3,.4,-.15),.5,.75,2,-.2); arm([(1.75,-.4,-.4),(1.75,-.4,.4),(1.75,-.4,1.35)],.80,m,19,7); flower((1.75,-.65,1.38),.2,'#f0a030'); flower((1.5,-.6,1.33),.16,'#f0a030')
    mt=rockmat('r',lin('#a8784a'),lin('#e0b98a')); boulder(8,mt,.4,(.75,-1.0,.12),.8); boulder(9,mt,.25,(2.75,-.8,.08),.8); dry(2,170,2.8,.7); shot('prop_11',1,7.8,5.8,380,1.0,4.2)
def p12(): # dry thorn bush
    m=barkmat((.22,.15,.09),(.55,.43,.30))
    for k,(a,b) in enumerate(((-.9,3),(-.35,4),(.15,5),(.6,8),(1.,9))): dead(b,4.6,m,3,.9,a,.42)
    P=np.random.default_rng(3); n=500; u=P.standard_normal((n,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); q=u*P.random((n,1))**.4*[2.4,1.2,1.5]+[0,0,2.0]; leaves(q[q[:,2]>.6],.17,('#8a8440','#b4a75a','#d6c87e'),P,leafmat('l',.3),u[q[:,2]>.6]); dry(4,320,1.6,.9); shot('prop_12',1,7.4,6.,340)
def p13(): # balanced sandstone tower
    m=sandst(); hood([(-.4,1.75),(.3,1.6),(1.2,1.25),(2.6,1.05),(4.2,.92),(5.2,.62),(5.7,.52),(6.0,.9),(6.5,1.45),(7.4,1.55),(8.0,1.25),(8.4,.5)],m,2.3,.03); hood([(-.4,1.1),(.5,1.),(1.8,.7),(2.5,.42),(2.7,.62),(3.4,.7),(3.8,.3)],m,7.1).location=(2.3,.3,0); hood([(-.4,1.2),(.3,1.05),(.9,.7),(1.2,.2)],m,4.4).location=(-1.9,-.3,0)
    boulder(3,m,.45,(1.1,-1.5,.15),.8); boulder(6,m,.3,(-.7,-1.6,.1),.8); dry(5,150,3.2,.6); shot('prop_13',1,7.6,10.6,420,.97,4.2)
def p14(): # sandstone arch
    from mathutils import noise as mn
    m=sandst(); n,k=150,64; t=np.linspace(0,1,n); a=np.pi*(1-t); th=np.linspace(0,2*np.pi,k,endpoint=False); V=[]
    for i in range(n):
        cx=4.1*math.copysign(abs(math.cos(a[i]))**.72,math.cos(a[i]))-.35*t[i]; cz=5.0*math.sin(a[i])**.8-.4; tx,tz=-math.sin(a[i])*4.1,-math.cos(a[i])*5.; tx,tz=4.1*math.sin(a[i]),-5*-math.cos(a[i]); l=math.hypot(tx,tz); nx_,nz=-tz/l,tx/l; R=1.55-.75*math.sin(a[i])**1.3+(.45 if t[i]<.5 else 0)*(1-math.sin(a[i]))
        for q in th: c,s=math.cos(q),math.sin(q); px,pz=cx+nx_*c*R,cz+nz*c*R; f=1+.30*mn.fractal(Vector((px*.45+5,s*.9,pz*.45)),.8,2.,5)+.10*mn.noise(Vector((3,0,pz*2.6))); V.append((cx+nx_*c*R*f,s*R*.85*f,cz+nz*c*R*f))
    mesh('arch',V,gridf(n,k,True),m); [boulder(i,m,s,(x,-1.7,s*.3),.8) for i,s,x in((3,.6,-2.1),(5,.4,1.7),(8,.32,2.5),(9,.25,-1.1))]; dry(6,260,5.2,.7); shot('prop_14',1,14,8.2,440,.97,4.2)
# ---- tundra
def snowify(o,thr,amt,seed=0,col='#f6fafe'):
    n=len(o.data.vertices); v=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,4,3); nr=np.cross(v[:,2]-v[:,0],v[:,3]-v[:,1]); nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9; r=np.random.default_rng(seed); w=(np.abs(nr[:,2])+r.normal(0,.12,len(nr))>thr)&(r.random(len(nr))<amt); at=o.data.attributes['c']; c=np.empty(n*4,np.float32); at.data.foreach_get('color',c); c=c.reshape(-1,4,4); c[w,:,:3]=np.array(lin(col))*r.uniform(.85,1.,(w.sum(),1,1)); at.data.foreach_set('color',c.ravel())
def spruce(seed,h,loc=(0,0,0),snow=.75):
    a=set(bpy.data.objects); o=conifer(seed,h,('#12301f','#1f4a34','#37664a','#5d8a66')); snowify(o,.42,snow,seed); r=np.random.default_rng(seed+50); sm_=snowmat(.0); pr=[stone(i,sm_,.8,0,3) for i in range(3)]; z=h*.12
    while z<h*.95:
        t=z/h; L_=h*.25*(1-t)**.9+.1
        for k in range(int(9*(1-t)+3)): b=r.random()*6.283; l=L_*r.uniform(.45,.86); q=inst(pr[r.integers(3)],(l*math.cos(b),l*math.sin(b),z-l*.30),(r.normal(0,.2),r.uniform(.2,.5),b),(L_*.24,L_*.13,L_*.075))
        z+=h*.062
    for q in set(bpy.data.objects)-a:
        if q.location.y<400: q.location=q.location+Vector(loc)
def p20(): sm_=snowmat(); spruce(2,13); drift(0,-.6,2.6,1.4,.75,sm_,1); shot('prop_20',2,7.8,15.6,450,1.0,3.0)
def p21(): sm_=snowmat(); spruce(5,8.2,(-1.2,.6,0)); spruce(8,5.4,(1.7,-.4,0)); drift(0,-.8,3.6,1.5,.7,sm_,3); shot('prop_21',2,8.4,10.4,400,1.0,3.0)
def icemat():
    g=N('ice'); p=g.obj(); f=g.noise(1.4,6,.65,p); c=g.mix(g.ramp(f,.35,.7),lin('#5fb0dc'),lin('#d3eefa')); up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); c=g.mix(g.ramp(g.ma('ADD',up,g.ma('MULTIPLY',g.ma('SUBTRACT',g.noise(1.8,4,.6,p),.5),.9)),.62,.78),c,lin('#f8fbff')); g.bs(Base_Color=c,Roughness=.16,Subsurface_Weight=.45,Subsurface_Scale=.5); g.b.inputs['Subsurface Radius'].default_value=(.25,.7,1.); g.bump(f,.35,.15); return g.m
def p22(): # ice blocks
    m=icemat(); sm_=snowmat(); from mats import stone as st
    for i,(sd,x,y,z,s) in enumerate(((3,-.6,.2,1.1,1.75),(11,1.5,-.2,.75,1.2),(7,-2.4,-.3,.5,.95),(14,.6,-1.3,.25,.6),(17,2.8,-.6,.25,.55))): o=st(sd,m,.9,1.3,5); o.scale=(s*.92,s*.85,s*1.15); o.location=(x,y,z); o.rotation_euler=(.2*i,.25*(-1)**i,sd)
    drift(0,-.9,3.7,1.3,.5,sm_,5); shot('prop_22',2,8.2,5.4,360,.97,2.9)
def p23(): # snow covered boulders
    g=N('sr'); p=g.obj(); f=g.noise(2.2,9,.68,p); up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); s=g.ramp(g.ma('ADD',up,g.ma('MULTIPLY',g.ma('SUBTRACT',g.noise(2.,4,.6,p),.5),.7)),.38,.50); g.bs(Base_Color=g.mix(s,g.mix(g.ramp(f,.35,.68),(.13,.145,.17),(.42,.44,.47)),lin('#f6fafe')),Roughness=.8); g.bump(g.ma('MULTIPLY',f,g.ma('SUBTRACT',1.1,s)),.7,.2); m=g.m; sm_=snowmat()
    boulder(3,m,1.6,(-.4,0,.8),.9); boulder(5,m,1.,(1.7,-.4,.42),.85); boulder(8,m,.65,(-2.2,-.6,.25),.85); drift(.3,-1.,3.7,1.3,.55,sm_,8); drift(1.2,-.4,1.7,1.,.75,sm_,9); dry(8,46,2.4,1.2,('#7a6a4a','#a08a5c','#c9b688','#eee6d2')); shot('prop_23',2,8.2,4.9,350,.97,2.9)
def p24(): # bare frosted birch
    g=N('birch'); p=g.pos(); f=g.noise(2.2,5,.75,g.n('Mapping',Vector=p,Scale=(.6,.6,3.5))); up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); c=g.mix(g.ramp(f,.60,.66),lin('#c4bcb0'),lin('#2a2422')); c=g.mix(g.ramp(up,.45,.75),c,lin('#f8fbff')); g.bs(Base_Color=c,Roughness=.8); dead(12,11,g.m,4,.8,.04,.62); drift(0,-.6,2.1,1.2,.6,snowmat(),4); shot('prop_24',2,9.6,11.6,410,.95,2.7)
# ---- volcano
def basalt(a='#1a1719',b='#514649'): return rockmat('bs',lin(a),lin(b),.8)
def lavarock():
    g=N('lr'); p=g.obj(); v=g.n('TexVoronoi',Vector=g.n('VectorMath',0,_p=dict(operation='ADD'),i0=p,i1=g.n('VectorMath',0,_p=dict(operation='SCALE'),i0=g.n('TexNoise',1,Scale=2.),Scale=.35)),Scale=1.5); v.node.feature='DISTANCE_TO_EDGE'; f=g.noise(3.,8,.7,p); v=v.node.outputs['Distance']; e=g.ramp(v,.032,.0); mk=g.ramp(g.noise(.9,3,.6,p),.53,.68); g.bs(Base_Color=g.mix(g.ramp(f,.35,.7),lin('#171315'),lin('#4a3f42')),Roughness=.8); g.set(g.b.inputs['Emission Color'],lin('#ff5210')); g.set(g.b.inputs['Emission Strength'],g.ma('MULTIPLY',g.ma('MULTIPLY',e,mk),6.)); g.bump(g.ma('ADD',f,g.ma('MULTIPLY',e,-.6)),.7,.2); return g.m
def ash(seed,n,xw,m=None):
    r=np.random.default_rng(seed); m=m or basalt(); pr=[stone(i+2,m,.8,.7,3) for i in range(4)]
    for _ in range(n): s=r.uniform(.08,.26); inst(pr[r.integers(4)],(r.uniform(-xw,xw),r.uniform(-1.6,-.4),s*.3),(r.random()*6,r.random()*6,0),s)
def p30(): # charred tree
    g=N('ch'); p=g.pos(); f=g.noise(3.,7,.7,g.n('Mapping',Vector=p,Scale=(2.,2.,.4))); em=g.ramp(g.noise(1.6,4,.7,p),.64,.70); g.bs(Base_Color=g.mix(g.ramp(f,.35,.7),(.012,.010,.010),(.085,.07,.065)),Roughness=.75); g.set(g.b.inputs['Emission Color'],lin('#ff5a14')); z=g.n('SeparateXYZ',2,i0=p); g.set(g.b.inputs['Emission Strength'],g.ma('MULTIPLY',g.ma('MULTIPLY',em,g.ramp(z,6.,1.)),3.)); g.bump(f,.9,.12); dead(21,11.5,g.m,3,.8,.10,.95); ash(3,26,1.6); shot('prop_30',3,13,13,420,1.15)
def p31(): # basalt columns
    r=np.random.default_rng(5); m=basalt('#1d1a1e','#635a60')
    for i in range(-5,6):
        for j in range(4):
            x=i*.80+(j%2)*.40; y=j*.69; h=(5.6*math.exp(-((x+.5)/2.2)**2)+.7+.35*j)*r.uniform(.78,1.12); 
            if abs(x)>3.7: h*=.5
            bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.455,depth=h+.6,location=(x,y-.4,h/2-.3),rotation=(r.normal(0,.012),r.normal(0,.012),D(30))); o=bpy.context.object; o.data.materials.append(m); b=o.modifiers.new('b','BEVEL'); b.width=.045; b.segments=2
    ash(5,60,4.3); shot('prop_31',3,10.4,8.6,390,1.12)
def p32(): # fumarole: spatter cone with a glowing throat
    m=lavarock(); hood([(-.3,2.9),(.3,2.4),(1.1,1.7),(2.1,1.12),(2.9,.86),(3.25,.80)],m,3.7); g=bl.mat('gl',(1,.25,.04),.9,0,lin('#ff8a26'),7.); bpy.ops.mesh.primitive_uv_sphere_add(radius=.72,location=(0,0,3.16)); o=bpy.context.object; o.scale=(1,.8,.30); o.data.materials.append(g); r=np.random.default_rng(3); pr=[stone(i+3,m,.8,.6,4) for i in range(4)]
    for k in range(26): a=k*.2417+r.normal(0,.05); inst(pr[k%4],(.86*math.cos(a),.70*math.sin(a),3.18+r.normal(0,.08)),(r.random()*6,r.random()*6,0),r.uniform(.20,.34))
    hood([(-.3,1.),(.4,.72),(1.1,.42),(1.3,.36)],m,6.2).location=(2.6,-.4,0); ash(7,44,3.6); shot('prop_32',3,7.6,4.6,370,1.12)
def p33(): m=lavarock(); boulder(3,m,1.5,(-.3,0,.75),.85); boulder(5,m,1.05,(1.65,-.4,.46),.8); boulder(8,m,.65,(-2.,-.6,.25),.8); boulder(12,m,.36,(.75,-1.3,.12)); ash(9,36,2.9); shot('prop_33',3,6.6,3.6,320,1.12)
def p34(): # obsidian spikes
    r=np.random.default_rng(12); g=N('ob'); f=g.noise(1.2,5,.6,g.obj()); g.bs(Base_Color=g.mix(g.ramp(f,.4,.65),(.006,.006,.008),(.030,.027,.032)),Roughness=.12); g.b.inputs['Specular IOR Level'].default_value=.8; g.bump(f,.15,.1); m=g.m
    for x,h,l,w in((0,5.6,.06,.85),(-1.1,4.0,-.22,.7),(1.2,4.3,.26,.72),(-2.0,2.4,-.42,.5),(2.2,2.6,.45,.55),(.5,2.9,.10,.6),(-.5,2.6,-.10,.55)):
        n=6; th=np.sort(np.arange(n)*2*np.pi/n+r.uniform(-.25,.25,n)); rr=w*r.uniform(.75,1.1,n); y=r.uniform(-.8,.4); V=[(x+k*c_*math.cos(t)+l*z,y+k*c_*math.sin(t),z) for z,c_ in((-.3,1.),(h*r.uniform(.45,.8),.70)) for k,t in zip(rr,th)]+[(x+l*h+r.normal(0,.15),y,h)]
        mesh('s',V[:12],[[i,(i+1)%6,6+(i+1)%6,6+i] for i in range(6)],m,False); mesh('t',V,[[6+i,6+(i+1)%6,12] for i in range(6)],m,False)
    ash(11,50,2.9); shot('prop_34',3,6.6,6.4,360,1.2)
def pvc(): # rim of the big volcano, lava pool in the middle (drawn on the flat top of the cone)
    m=lavarock(); r=np.random.default_rng(8); g=N('lava'); p=g.pos(); f=g.noise(1.1,6,.65,p); c=g.mix(g.ramp(f,.38,.62),lin('#ff4a08'),lin('#ffd060')); g.bs(Base_Color=(.02,.01,.01)); g.set(g.b.inputs['Emission Color'],c); g.set(g.b.inputs['Emission Strength'],g.ma('MULTIPLY',g.ramp(f,.28,.48),2.2)); bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=1,depth=.1,location=(0,0,.75)); o=bpy.context.object; o.scale=(5.2,2.6,1); o.data.materials.append(g.m); pr=[stone(i+3,m,.8,.7,4) for i in range(6)]
    for k in range(150):
        a=r.random()*6.283; w=r.normal(1.06,.05); s=r.uniform(.35,.85); fr=math.sin(a)<0; inst(pr[k%6],(5.4*w*math.cos(a),2.8*w*math.sin(a),(.30 if fr else .95)+r.normal(0,.15)+(.75 if abs(math.cos(a))>.86 else 0)*.5),(r.random()*6,r.random()*6,0),s*(.8 if fr else 1.))
    shot('crater',3,13.6,3.6,400,1.1)
if __name__=='__main__':
    for n in sys.argv[1:]:
        bl.reset(32)
        try: globals()['p'+n]()
        except Exception: import traceback; traceback.print_exc()
