# underground finds, bomb, repair kit, crystals, stones -> ug_*.png   python3 ug_items.py [names]
from plants import *
from PIL import Image
import bmesh
R0=np.random.default_rng
def cyl(r,d,loc,mt,rot=(D(90),0,0),v=64,bev=.03,r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc,rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r2,depth=d,location=loc,rotation=rot)
    o=bpy.context.object; o.data.materials.append(mt); o.data.set_sharp_from_angle(angle=.6); [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.set_sharp_from_angle(angle=.6)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=3; m.limit_method='ANGLE'
    return o
def sph(r,loc,mt,sc=(1,1,1),rot=(0,0,0),seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=loc,rotation=rot); o=bpy.context.object; o.scale=sc; bpy.ops.object.shade_smooth(); o.data.materials.append(mt); return o
def tor(R,r,loc,mt,rot=(D(90),0,0),sc=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=72,minor_segments=16,location=loc,rotation=rot); o=bpy.context.object; o.scale=sc; bpy.ops.object.shade_smooth(); o.data.materials.append(mt); return o
def hull(pts,mt,bev=.02,seg=2,smooth=False):
    b=bmesh.new(); [b.verts.new(p) for p in pts]; bmesh.ops.convex_hull(b,input=b.verts); bmesh.ops.dissolve_limit(b,angle_limit=.03,verts=b.verts,edges=b.edges); me=bpy.data.meshes.new('g'); b.to_mesh(me); b.free(); o=bpy.data.objects.new('g',me); me.materials.append(mt); bpy.context.collection.objects.link(o)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=seg
    return o
def plate(poly,th,mt,y=0,bev=.04):
    """flat shape in the picture plane [(x,z)] with thickness"""
    b=bmesh.new(); vs=[b.verts.new((p[0],y-th/2,p[1])) for p in poly]; f=b.faces.new(vs); r=bmesh.ops.extrude_face_region(b,geom=[f]); bmesh.ops.translate(b,vec=(0,th,0),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b,faces=b.faces); me=bpy.data.meshes.new('p'); b.to_mesh(me); b.free(); o=bpy.data.objects.new('p',me); me.materials.append(mt); bpy.context.collection.objects.link(o)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=.4
    return o
def met(n,col,rough=.28,wear=.12,metal=1):
    g=N(n); f=g.noise(5,6,.65,g.pos()); g.bs(Base_Color=g.mix(g.ramp(f,.35,.7),lin(col),tuple(k*(1-wear*4) for k in lin(col))),Metallic=metal,Roughness=g.ma('ADD',rough,g.ma('MULTIPLY',f,.18))); g.bump(f,.12,.05); return g.m
gold=lambda:met('gold','#ffc02e',.2); 
def stone(n,a,b,sc=3,bmp=.5,rough=.85):
    g=N(n); p=g.pos(); f=g.noise(sc,8,.65,p); f2=g.noise(sc*4,6,.7,p); g.bs(Base_Color=g.mix(g.ramp(f,.35,.68),lin(a),lin(b)),Roughness=rough); g.bump(g.ma('ADD',f,g.ma('MULTIPLY',f2,.45)),bmp,.25); return g.m
def tb(pts,r0,r1,mt): return tube([tuple(p) for p in pts],r0,r1,mt)
# ---- fossils: relief on a broken stone slab
def seg(px,pz,pts):
    d=np.full(px.shape,9.); 
    for (ax,az),(bx,bz) in zip(pts,pts[1:]):
        dx,dz=bx-ax,bz-az; t=np.clip(((px-ax)*dx+(pz-az)*dz)/(dx*dx+dz*dz+1e-9),0,1); d=np.minimum(d,np.hypot(px-ax-t*dx,pz-az-t*dz))
    return d
def slab(relief,seed,bone='#5d4527',st=('#c9a873','#8f6d40')):
    n=300; u=np.linspace(-1.1,1.1,n); X,Z=np.meshgrid(u,u,indexing='ij'); a=np.arctan2(Z,X); r=R0(seed); k=r.random(6)*6
    R=.98+.05*np.sin(3*a+k[0])+.045*np.sin(5*a+k[1])+.03*np.sin(9*a+k[2]); R=np.minimum(R,.96/np.maximum(.2,np.abs(np.cos(a*2.5+k[3]))**.02)); q=np.hypot(X,Z*1.12)/R
    B=np.zeros_like(X); 
    for pts,w,h in relief(): B=np.maximum(B,h*np.sqrt(np.clip(1-(seg(X,Z,pts)/w)**2,0,1)))
    base=.34*np.clip((1-q)/.16,0,1)**.5; H=base+B*1.25*(q<.95); m=q<1.
    idx=-np.ones(n*n,int); ok=m.ravel(); idx[ok]=np.arange(ok.sum()); V=np.stack([X.ravel(),-H.ravel(),Z.ravel()],-1)[ok]; F=gridf(n,n); F=idx[F]; F=F[(F>=0).all(1)]
    g=N('slab'); p=g.pos(); f=g.noise(3.2,8,.65,p); f2=g.noise(16,5,.7,p); b=g.n('Attribute',2,_p=dict(attribute_name='bone')); c=g.mix(g.ramp(f,.35,.68),lin(st[0]),lin(st[1])); g.bs(Base_Color=g.mix(b,c,g.mix(g.ramp(f2,.3,.7),lin(bone),tuple(v*1.9 for v in lin(bone)))),Roughness=g.ma('SUBTRACT',.88,g.ma('MULTIPLY',b,.45))); g.bump(g.ma('ADD',f,g.ma('MULTIPLY',f2,.5)),.45,.12)
    o=mesh('slab',V,F,g.m); attr(o,'bone',np.clip(B.ravel()[ok]/.05,0,1)); o.rotation_euler=(D(-8),0,D(8)); return o
ln=lambda *p:list(p)
def arc(cx,cz,rx,rz,a,b,n=14): return [(cx+rx*math.cos(t),cz+rz*math.sin(t)) for t in np.linspace(a,b,n)]
def r_ammonite():
    o=[]; T=np.linspace(0,15.5,150); f=lambda t:.052*t*math.exp(.0*t); P=[(f(t)*math.cos(t),f(t)*math.sin(t)) for t in T]
    for i in range(2,149,2): o.append((P[i-1:i+2],.025+.0098*T[i],.03+.0125*T[i]))
    for i in range(24,149,3): 
        t=T[i]; r=f(t); w=.022+.0092*t; o.append(([((r-w)*math.cos(t),(r-w)*math.sin(t)),((r+w)*math.cos(t+.1),(r+w)*math.sin(t+.1))],.022,.05+.0135*t))
    return o
def r_trilo():
    o=[(arc(0,.45,.34,.20,0,math.pi),.16,.17),(ln((0,.5),(0,.42)),.17,.22)]
    for i in range(9): z=.28-i*.115; w=.46-.032*i; o+=[(ln((0,z),(0,z-.01)),.13-.006*i,.2),(ln((-.13,z),(-w*.8,z-.02),(-w-.06,z-.12)),.045,.13),(ln((.13,z),(w*.8,z-.02),(w+.06,z-.12)),.045,.13)]
    o.append((ln((0,-.72),(0,-.78)),.1,.13)); o+=[(ln((s*.22,.55),(s*.24,.5)),.06,.27) for s in(-1,1)]; return o
def r_fern():
    S=[(-.10+.18*math.sin(t*1.6),-.85+1.65*t) for t in np.linspace(0,1,20)]; o=[(S,.03,.07)]
    for i in range(1,18,2):
        x,z=S[i]; L=.62*(1-i/19)**.8*(.55+.45*min(1,i/4))
        for s in(-1,1):
            e=(x+s*L,z+.34*L+.05); o.append((ln((x,z),e),.016,.05))
            for k in np.linspace(.2,1,int(3+4.5*L)): px,pz=x+s*L*k,z+(.34*L+.05)*k; l=.085*(1.15-k*.7); o+=[(ln((px,pz),(px+s*l*.5,pz+l)),.026,.055),(ln((px,pz),(px+s*l*.9,pz-l*.6)),.026,.055)]
    return o
def r_fish():
    o=[(ln((-.52,.02),(.42,.0)),.035,.10),(arc(.52,0,.24,.24,.3,2*math.pi-.3),.05,.12),(ln((.42,.05),(.47,.05)),.05,.16),(ln((.74,.05),(.56,-.03)),.03,.1)]
    for i in range(12): x=.27-i*.066; h=.36*math.sin(math.pi*(i+2.2)/14.5); o+=[(ln((x,0),(x-.05,h*.6),(x-.12,h)),.019,.075),(ln((x,0),(x-.05,-h*.6),(x-.12,-h)),.019,.075)]
    for k in np.linspace(-1,1,9): o.append((ln((-.5,.02),(-.84,k*.38)),.022,.07))
    for k in range(6): o.append((ln((.1-.06*k,.38-.014*k*k),(-.0-.08*k,.56-.02*k*k)),.016,.055)); 
    return o
def r_skull():
    o=[(ln((-.55,.18),(-.25,.32),(.1,.26)),.2,.24),(ln((.1,.2),(.45,.08),(.72,-.02)),.15,.2),(ln((-.6,.0),(-.3,.02),(.1,.02),(.65,-.1)),.09,.2),(ln((-.68,.1),(-.62,-.2),(-.5,-.34)),.09,.16),(ln((-.5,-.36),(-.1,-.42),(.6,-.4)),.075,.18)]
    for i in range(9): x=-.12+i*.093; o+=[(ln((x,-.1),(x-.012,-.27+.03*(i%2))),.028,.17)]; 
    for i in range(8): x=-.07+i*.093; o.append((ln((x,-.36),(x+.01,-.25)),.022,.15))
    return o
def r_acorn():
    o=[(ln((0,.02),(0,-.22)),.40,.36),(ln((0,-.42),(0,-.56)),.17,.27),(ln((0,-.6),(0,-.82)),.05,.2),(ln((-.24,.34),(.24,.34)),.25,.40),(ln((-.40,.18),(.40,.18)),.10,.44),(ln((0,.56),(.05,.72),(.16,.84)),.07,.24)]
    for k in range(-5,6): o+=[(ln((k*.10-.10,.18),(k*.10+.14,.56)),.022,.45-.035*abs(k)),(ln((k*.10+.10,.18),(k*.10-.14,.56)),.022,.45-.035*abs(k))]
    return o
def bent(P,w0,w1,h): n=len(P)-1; return [(P[i:i+2],w0+(w1-w0)*i/n,h*(.35+.65*(1-i/n))) for i in range(n)]
def bez(a,b,c,n=22): return [tuple((1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c)) for t in np.linspace(0,1,n)]
def r_claw(): return bent(bez((-.42,-.55),(-.5,.62),(.66,.52),26),.26,.02,.36)
def r_tusk(): return bent(bez((-.62,-.42),(.62,-.78),(.52,.66),30),.19,.03,.32)
def hollow(o,x,z,r): pass
def i_ammonite(): slab(r_ammonite,1,'#6b4a26')
def i_trilo(): slab(r_trilo,2,'#3d3327')
def i_fern(): slab(r_fern,3,'#2f2a1e',('#cdb287','#9a7d52'))
def i_fish(): slab(r_fish,4,'#54381c')
def i_skull():
    slab(r_skull,5,'#a58d63',('#8d7350','#5c472e')); k=bl.mat('k',(.02,.013,.008),.9); sph(.085,(-.18,-.60,.27),k,(1,.5,.9)); sph(.055,(.42,-.52,.12),k,(1.4,.5,.7))
def i_acorn(): slab(r_acorn,6,'#7a6a50',('#a99b84','#77694f'))
def i_claw(): slab(r_claw,7,'#6f5836',('#c98d58','#8e5530'))
def i_tusk(): slab(r_tusk,8,'#b9a47c',('#7f8a94','#525c66'))
def i_amber():
    g=N('amb'); p=g.pos(); f=g.noise(2.2,4,.5,p); g.bs(Base_Color=g.mix(g.ramp(f,.3,.7),lin('#ff9a10'),lin('#d85a04')),Transmission_Weight=.72,Roughness=.06,IOR=1.35,Emission_Color=lin('#ff8a08'),Emission_Strength=.28,Coat_Weight=.6)
    o=sph(.86,(0,0,0),g.m,(1.02,.42,.84),(0,D(-24),0)); m=o.modifiers.new('d','DISPLACE'); t=bpy.data.textures.new('c','CLOUDS'); t.noise_scale=.9; m.texture=t; m.strength=.22
    k=bl.mat('bug',(.018,.008,.003),.4); sph(.19,(0,-.44,-.02),k,(1.25,.4,.8),(0,D(-30),0)); sph(.12,(.24,-.44,.13),k,(1,.5,1)); sph(.13,(-.2,-.43,-.14),k,(1.3,.4,.8),(0,D(-30),0))
    for s in(-1,1):
        for q in range(3): x=.12-.15*q; z=.05-.09*q; tb([(x,-.45,z),(x-s*.10,-.46,z+s*.2),(x-s*.07,-.45,z+s*.36)],.022,.012,k)
def i_egg():
    g=N('egg'); p=g.pos(); v=g.n('TexVoronoi',0,_p=dict(feature='DISTANCE_TO_EDGE'),Vector=p,Scale=4.6); c=g.ramp(v,.0,.09); g.bs(Base_Color=g.mix(c,lin('#1c0710'),lin('#8c2a4c')),Roughness=.32,Emission_Color=lin('#ff5a10'),Emission_Strength=g.ma('MULTIPLY',g.ma('SUBTRACT',1.,g.ramp(v,.0,.05)),4.)); g.bump(c,.8,.1)
    v=[];n=48
    for i in range(n+1):
        t=math.pi*i/n; r=math.sin(t)*(.72-.13*math.cos(t)); v.append((-math.cos(t)*.98,max(r,.001)))
    o=lathe('egg',v,g.m,64,False); o.rotation_euler=(0,D(-90),D(0)); o.rotation_euler=(0,D(-102),0)
def i_meteor():
    g=N('met'); p=g.pos(); f=g.noise(2.5,8,.65,p); g.bs(Base_Color=g.mix(g.ramp(f,.35,.65),lin('#3d3a40'),lin('#8a6b52')),Metallic=.55,Roughness=.42); v=g.n('TexVoronoi',0,_p=dict(feature='SMOOTH_F1'),Vector=p,Scale=3.4); g.bump(g.ma('ADD',v,g.ma('MULTIPLY',f,.5)),.9,.3)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=.86); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(g.m); o.scale=(1.1,.9,.86); t=bpy.data.textures.new('c','VORONOI'); t.noise_scale=.62; m=o.modifiers.new('d','DISPLACE'); m.texture=t; m.strength=.55; m.mid_level=.35
def i_coin():
    m=gold(); o=cyl(.9,.16,(0,0,0),m,(D(90),0,0),96); a=[o,tor(.76,.045,(0,-.09,0),m)]
    a.append(plate([(math.cos(t+math.pi/2)*(.50 if k%2==0 else .21),math.sin(t+math.pi/2)*(.50 if k%2==0 else .21)) for k,t in enumerate(np.linspace(0,2*math.pi,11)[:-1])],.12,m,-.09,.03)); a+=[cyl(.03,.06,(.86*math.cos(t),-.07,.86*math.sin(t)),m,v=8,bev=0) for t in np.linspace(0,6.2832,49)[:-1]]
    par(a,(D(12),0,D(22)))
def par(a,rot,loc=(0,0,0)):
    e=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(e)
    for o in a: o.parent=e
    e.rotation_euler=rot; e.location=loc
def i_watch():
    m=gold(); w=bl.mat('face',(.86,.80,.66),.35); k=bl.mat('k',(.02,.02,.025),.4); a=[cyl(.74,.26,(0,0,-.12),m,v=96,bev=.08),tor(.65,.07,(0,-.14,-.12),m),cyl(.6,.02,(0,-.145,-.12),w,bev=0),cyl(.1,.2,(0,0,.68),m,(0,0,0)),tor(.17,.045,(0,0,.88),m)]
    for h in range(12):
        t=h*math.pi/6; a.append(box('t',(.045 if h%3 else .07,.02,.10 if h%3 else .16),(.49*math.sin(t),-.17,-.12+.49*math.cos(t)),(0,t,0),k,0))
    for t,L,wd in((D(-52),.33,.07),(D(38),.45,.05)): a.append(box('h',(wd,.02,L),(L/2*math.sin(t),-.20,-.12+L/2*math.cos(t)),(0,t,0),k,0))
    a.append(cyl(.05,.05,(0,-.2,-.12),m,bev=0)); par(a,(D(8),0,D(14)))
def i_helmet():
    m=met('iron','#a9b0b8',.34,.16); b=met('br','#c98a34',.3); h=N('horn'); h.bs(Base_Color=h.mix(h.ramp(h.n('SeparateXYZ',2,Vector=h.pos()),.1,.75),lin('#e9d9b4'),lin('#5a4028')),Roughness=.4); a=[sph(.60,(0,0,-.12),m,(1,1,1.02))]
    a.append(cyl(.64,.17,(0,0,-.2),b,(0,0,0),bev=.03)); a.append(box('n',(.13,.12,.46),(0,-.62,-.42),(0,0,0),b,.04)); a.append(box('r',(.12,1.26,.05),(0,0,-.1),(0,0,0),b,.02)); a[-1].hide_render=True
    for t in np.linspace(-1.2,1.2,7): a.append(sph(.04,(.65*math.sin(t),-.65*math.cos(t),-.2),m,seg=12))
    tor(.61,.05,(0,0,-.12),b,(D(90),0,D(90)))
    for s in(-1,1): tb([(s*x,y,z) for x,y,z in((.50,0,-.05),(.72,0,.02),(.90,0,.18),(.98,0,.44),(.93,0,.72),(.84,0,.90))],.17,.02,h.m)
    bpy.ops.mesh.primitive_cube_add(size=3,location=(0,0,-1.78)); c=bpy.context.object; c.hide_render=True; q=a[0].modifiers.new('b','BOOLEAN'); q.object=c; q.operation='DIFFERENCE'
def rubym(n,c,e=.35): g=N(n); g.bs(Base_Color=lin(c),Roughness=.06,Coat_Weight=.7,Emission_Color=lin(c),Emission_Strength=e); return g.m
def brill(mt,s,loc,rot=(0,0,0)):
    f=lambda n,r,z,o=0:[(s*r*math.cos(2*math.pi*(k+o)/n),s*r*math.sin(2*math.pi*(k+o)/n),s*z) for k in range(n)]
    o=hull(f(8,.62,.5)+f(8,1.,.12,.5)+f(8,1.,.05,.5)+[(0,0,-.75*s)],mt,.012*s); o.location=loc; o.rotation_euler=rot; return o
def i_ring():
    m=gold(); tor(.56,.12,(0,0,-.3),m,(D(80),0,D(18))); cyl(.26,.2,(0,-.02,.32),m,(0,0,0),r2=.36); brill(rubym('ruby','#ff1236'),.42,(0,-.05,.60),(D(24),0,D(10)))
    for t in range(4): sph(.065,(.33*math.cos(t*1.57+.8),-.05+.33*math.sin(t*1.57+.8),.50),m,seg=16)
def woodm(a='#6b3a18',b='#2f170a'):
    g=N('wood'); p=g.n('Mapping',Vector=g.obj(),Scale=(1.2,6.,6.)); f=g.noise(2.4,8,.7,p); g.bs(Base_Color=g.mix(g.ramp(f,.32,.68),lin(a),lin(b)),Roughness=.55); g.bump(f,.5,.08); return g.m
def i_chest():
    w=woodm('#9a5626','#4a240e'); m=gold(); a=[box('b',(1.55,.95,.72),(0,0,-.35),(0,0,0),w,.03)]; bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.5,depth=1.55,rotation=(0,D(90),0),location=(0,0,.02)); o=bpy.context.object; o.scale=(.95,.95,1); o.data.materials.append(w); a.append(o)
    for x in(-.52,.52,): a+=[box('s',(.14,1.0,.74),(x,0,-.35),(0,0,0),m,.02)]; bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.52,depth=.14,rotation=(0,D(90),0),location=(x,0,.03)); o=bpy.context.object; o.data.materials.append(m); o.scale=(.96,.96,1); a.append(o)
    a+=[box('r',(1.6,1.0,.1),(0,0,.02),(0,0,0),m,.02),box('r',(1.6,1.0,.09),(0,0,-.68),(0,0,0),m,.02),box('l',(.3,.1,.36),(0,-.52,-.03),(0,0,0),m,.04),box('k',(.06,.04,.14),(0,-.58,-.06),(0,0,0),bl.mat('k',(.02,.01,.01),.8),0)]; par(a,(D(16),0,D(-24)))
def i_axe():
    w=woodm('#8a5a30','#3d2412'); m=met('bron','#c9803a',.3,.17); tb([(-.62,0,-.82),(-.18,0,-.12),(.34,0,.72)],.085,.075,w); 
    o=plate([(.02,.50),(.30,.78),(.62,.98),(.90,.62),(.98,.18),(.62,.24),(.30,.18),(.12,.22)],.17,m,-.0,.07); 
    st=bl.mat('strap',(.10,.045,.02),.8); d=np.array([.52,0,.84]); d/=np.linalg.norm(d)
    for k in range(4): p=np.array([.13,0,.36])+d*(k*.09-.05); tor(.10,.03,tuple(p),st,(0,D(32),0))
    for k in range(5): p=np.array([-.52,0,-.66])+d*(k*.07); tor(.092,.025,tuple(p),st,(0,D(32),0))
def i_scarab():
    m=gold(); t=met('teal','#12b8a8',.18,.05,.35); sph(.52,(0,0,-.12),t,(.92,.5,1.15)); sph(.36,(0,-.02,.42),m,(1.1,.55,.6)); sph(.2,(0,-.02,.70),m,(1,.6,.7)); tb([(0,-.27,.32),(0,-.30,-.1),(0,-.2,-.68)],.035,.03,m); tor(.54,.05,(0,0,-.12),m,(D(90),0,0),(.9,1.14,1)); 
    for s in(-1,1):
        for q,(z,zz) in enumerate(((.34,.62),(.0,.06),(-.34,-.66))): tb([(s*.42,0,z),(s*.72,0,(z+zz)/2+.06),(s*.84,0,zz)],.06,.035,m)
        tb([(s*.10,0,.82),(s*.2,0,.98)],.035,.02,m)
def i_mask():
    m=gold(); k=bl.mat('k',(.03,.015,.005),.7)
    for q in range(16):
        t=q*math.pi/8; L=.98 if q%2==0 else .8; plate([(.5*math.cos(t-.17),.5*math.sin(t-.17)),(L*math.cos(t),L*math.sin(t)),(.5*math.cos(t+.17),.5*math.sin(t+.17))],.09,m,.02,.02)
    sph(.58,(0,0,0),m,(1,.42,1)); tor(.56,.055,(0,-.05,0),m); tq=met('tq','#14b0a0',.25,.05,.2)
    for s in(-1,1): sph(.12,(s*.21,-.22,.12),k,(1.2,.35,.55)); tb([(s*.06,-.26,.26),(s*.2,-.25,.30),(s*.36,-.2,.23)],.035,.025,m); sph(.06,(s*.36,-.2,-.12),tq,(1,.6,1),seg=16)
    tb([(0,-.25,.2),(0,-.33,-.08)],.045,.07,m); sph(.15,(0,-.215,-.28),k,(1.2,.35,.35)); sph(.075,(0,-.24,.40),tq,(1,.6,1),seg=16)
def i_horn():
    g=N('ice'); f=g.n('SeparateXYZ',0,Vector=g.pos()); g.bs(Base_Color=g.mix(g.ramp(f,-.6,.8),lin('#d9f1ff'),lin('#4aa4e8')),Roughness=.12,Coat_Weight=.6,Emission_Color=lin('#5ab4ff'),Emission_Strength=.18); m=gold(); P=bez((-.66,-.52),(-.42,.72),(.84,.62),26); tb([(p[0],0,p[1]) for p in P],.27,.03,g.m)
    for q in(1,7,13): p=P[q]; d=np.array(P[q+1])-np.array(P[q]); tor(.27-.0095*q,.035,(p[0],0,p[1]),m,(0,math.atan2(d[0],d[1]),0))
def i_compass():
    m=met('br','#c08a40',.28,.14); w=bl.mat('f',(.80,.72,.55),.5); k=bl.mat('k',(.03,.03,.04),.4); r=rubym('red','#f01818',.25); a=[cyl(.86,.28,(0,0,0),m,v=96,bev=.08),tor(.74,.07,(0,-.15,0),m),cyl(.70,.02,(0,-.155,0),w,bev=0)]
    for h in range(24): t=h*math.pi/12; L=.14 if h%6==0 else .06; a.append(box('t',(.03,.02,L),((.63-L/2)*math.sin(t),-.17,(.63-L/2)*math.cos(t)),(0,t,0),k,0))
    e=D(28); P=lambda x,z:(x*math.cos(e)+z*math.sin(e),-x*math.sin(e)+z*math.cos(e)); a+=[plate([P(-.12,0),P(0,.52),P(.12,0)],.05,r,-.21,.01),plate([P(.12,0),P(0,-.52),P(-.12,0)],.05,k,-.21,.01),cyl(.07,.08,(0,-.24,0),m,bev=.01)]; par(a,(D(12),0,D(18)))
def i_blade():
    g=N('obs'); f=g.noise(3.2,2,.4,g.pos()); g.bs(Base_Color=lin('#2a1d42'),Roughness=.08,Coat_Weight=1.,Emission_Color=lin('#5a30b8'),Emission_Strength=.12); g.bump(f,.9,.5); m=gold(); a=[hull([(-.02,0,1.05),(.02,0,1.05),(.24,0,.55),(.20,0,-.22),(-.20,0,-.22),(-.24,0,.40),(0,-.11,.3),(0,.11,.3),(0,-.11,-.22)],g.m,.012),box('g',(.72,.2,.13),(0,0,-.28),(0,0,0),m,.05),cyl(.095,.42,(0,0,-.55),woodm('#6a3218','#2a1208'),(0,0,0)),sph(.13,(0,0,-.82),m)]
    a+=[tor(.10,.02,(0,0,-.42-.09*k),m,(0,0,0)) for k in range(4)]; par(a,(D(6),D(30),D(16)))
def i_crown():
    m=gold(); n=96; prof=[]; v=[]; r=.74
    for i in range(n):
        t=2*math.pi*i/n; q=abs(((i/n*8)%1)-.5)*2; h=.0+.72*q**1.3; v+=[(r*math.cos(t),r*math.sin(t),-.55),((r+.10)*math.cos(t),(r+.10)*math.sin(t),-.1+h)]
    o=mesh('c',v,gridf(n,2,False) if 0 else [[2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1] for i in range(n)],m); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.07; a=[o,tor(.76,.06,(0,0,-.52),m,(0,0,0)),tor(.78,.04,(0,0,-.2),m,(0,0,0))]
    rb=rubym('r','#ff3a10',.6); 
    for i in range(8):
        t=2*math.pi*i/8; a.append(sph(.075,((r+.11)*math.cos(t),(r+.11)*math.sin(t),.66),m,seg=16)); u=t+math.pi/8; a.append(sph(.105,(.79*math.cos(u),.79*math.sin(u),-.36),rb,(1,1,1.1),seg=20))
    par(a,(D(20),0,D(11)),(0,0,-.02))
def i_probe():
    f=met('foil','#e0a030',.25,.1); w=met('w','#d4d8de',.35,.08,.5); g=N('sol'); p=g.obj(); b=g.n('TexBrick',0,Vector=g.n('Mapping',Vector=p,Rotation=(D(90),0,0)),Scale=7.,Color1=lin('#1a4ab8'),Color2=lin('#12389a'),Mortar=lin('#a8c0e8')); g.bs(Base_Color=b,Metallic=.3,Roughness=.18); a=[box('b',(.46,.42,.52),(0,0,0),(0,0,0),f,.03)]
    for s in(-1,1): a+=[box('p',(.60,.04,.40),(s*.66,0,0),(0,0,0),g.m,0),box('pf',(.64,.03,.44),(s*.66,.02,0),(0,0,0),w,.01),cyl(.03,.3,(s*.3,0,0),w,(0,D(90),0),bev=0)]
    prof=[(.0,.02),(.03,.16),(.09,.28),(.16,.36)]; d=lathe('d',prof,w,48,False); d.rotation_euler=(0,D(-90),0); d.location=(0,0,.36); s=d.modifiers.new('s','SOLIDIFY'); s.thickness=.02; a+=[d]; tb([(0,0,.35),(0,0,.78)],.02,.015,w); sph(.04,(0,0,.80),rubym('r','#ff2020',1),seg=12); tb([(0,0,-.2),(.1,0,-.8)],.02,.015,w); par(a,(D(18),D(-18),D(24)))
def i_star():
    g=rubym('st','#7fe6ff',.45); P=[]; 
    for k in range(5): t=math.pi/2+k*2*math.pi/5; u=lambda q,r:(r*math.cos(t+q),0,r*math.sin(t+q)); hull([u(0,1.02),u(.63,.42),u(-.63,.42),(0,-.30,0),(0,.3,0)],g,.012)
    par([o for o in bpy.data.objects if o.type=='MESH'],(D(6),D(12),D(10)))
# ---- others
def i_kit():
    g=met('grn','#19c257',.35,.06,.1); d=met('dg','#0d6b30',.4,.06,.1); w=N('w'); w.bs(Base_Color=(1,1,1),Emission_Color=(1,1,1),Emission_Strength=.45); st=met('s','#c8ccd2',.3); a=[box('b',(1.72,.7,1.24),(0,0,-.06),(0,0,0),g,.14),box('b',(1.76,.74,.10),(0,0,.16),(0,0,0),d,.03),box('c',(.26,.1,.80),(0,-.36,-.08),(0,0,0),w.m,.03),box('c',(.80,.1,.26),(0,-.36,-.08),(0,0,0),w.m,.03)]
    for s in(-1,1): a+=[box('l',(.16,.1,.28),(s*.62,-.36,.14),(0,0,0),st,.03),box('cn',(.18,.76,.18),(s*.8,0,-.6),(0,0,0),d,.05)]
    a.append(tb([(-.34,0,.52),(-.32,0,.80),(.32,0,.80),(.34,0,.52)],.065,.065,st)); par([o for o in a if o],(D(12),0,D(-14)))
def i_bomb():
    g=N('ol'); p=g.pos(); f=g.noise(2.4,8,.7,p); f2=g.noise(6,5,.7,p); r=g.ramp(f,.50,.62); g.bs(Base_Color=g.mix(r,g.mix(f2,lin('#5e6a38'),lin('#454f2a')),g.mix(f2,lin('#8a4218'),lin('#4a200c'))),Metallic=g.ma('MULTIPLY',g.ma('SUBTRACT',1.,r),.35),Roughness=g.ma('ADD',.38,g.ma('MULTIPLY',r,.4))); g.bump(g.ma('ADD',f2,r),.35,.06); o=g.m
    y=met('y','#f2b81a',.45,.12,.1); k=met('k','#23221f',.5,.1,.4); rd=rubym('red','#ff2408',3.2)
    P=[(-1.42,.30)]+[(-1.42+.1*i,.30+.33*math.sin(i/9*math.pi/2)) for i in range(1,10)]+[(.35,.66)]+[(.35+1.05*math.sin(t),.10+.56*math.cos(t)) for t in np.linspace(0,1.5,14)]+[(1.42,.001)]
    lathe('b',P,o,96); [lathe('r',[(x-w,.60),(x-w,q+.035),(x+w,q+.035),(x+w,.60)],m,96) for x,w,q,m in((-.62,.05,.63,k),(.12,.13,.66,y),(.42,.04,.655,k))]; lathe('n',[(1.30,.0),(1.30,.17),(1.52,.15),(1.56,.08),(1.56,0)],k,48); lathe('t',[(-1.95,.28),(-1.95,.34),(-1.42,.34),(-1.38,.28)],k,48)
    for q in range(4):
        t=q*math.pi/2+D(38); v=[(-1.2,.42),(-1.62,.86),(-2.12,.90),(-2.12,.62),(-1.8,.30)]; vv=[(x,rr*math.cos(t),rr*math.sin(t)) for x,rr in v]; m=mesh('f',vv,[[0,1,2,3],[0,3,4,4]] if 0 else [[0,1,2,3]],o,False); s=m.modifiers.new('s','SOLIDIFY'); s.thickness=.06; m2=mesh('f',[vv[0],vv[3],vv[4]],[[0,1,2]],o,False); s=m2.modifiers.new('s','SOLIDIFY'); s.thickness=.06
    lathe('ring',[(-2.14,.84),(-2.14,.92),(-1.9,.92),(-1.9,.84)],k,64); sph(.15,(-.24,-.60,.16),rd,(1,.6,1),seg=20); tor(.17,.04,(-.24,-.59,.16),k)
def xt(seed,n):
    r=R0(seed); g=N('x'); z=g.n('SeparateXYZ',2,Vector=g.pos()); q=g.ramp(z,-1.,1.); f=g.noise(1.8,4,.5,g.pos()); d=g.n('VectorMath',1,_p=dict(operation='DOT_PRODUCT'),i0=g.n('NewGeometry',1),i1=(-.55,-.60,.58)); t=g.ma('MULTIPLY',g.ramp(d,-.1,.95),g.ma('ADD',.45,g.ma('MULTIPLY',q,.55))); c=g.mix(t,(.015,.05,.08),(.30,.52,.58)); g.bs(Base_Color=c,Roughness=.07,Coat_Weight=.6,Emission_Color=(.3,.8,1.),Emission_Strength=g.ma('MULTIPLY',g.ma('POWER',t,2.),.30)); g.bump(f,.12,.2)
    for i in range(n):
        a=0 if i==0 else (i%2*2-1)*(.20+.17*(i//2)+r.uniform(-.05,.05)); L=(1.95 if i==0 else r.uniform(.85,1.5)); w=(.27 if i==0 else r.uniform(.13,.21)); P=[]
        for k in range(6): t=k*math.pi/3+r.uniform(-.1,.1); P+=[(w*math.cos(t),w*math.sin(t),0),(w*.92*math.cos(t),w*.92*math.sin(t),L*.80)]
        P+=[(r.uniform(-.05,.05),-.02,L),(r.uniform(-.05,.05),.03,L*.99)]; o=hull(P,g.m,.012); o.rotation_euler=(r.uniform(-.1,.25),a,r.uniform(0,1)); o.location=((0 if i==0 else math.copysign(.10+.12*(i//2),a)),(-.12 if i else 0)+r.uniform(-.1,.05),-1.02)
def i_xt0(): xt(3,5)
def i_xt1(): xt(11,3)
def i_xt2(): xt(24,7)
def i_moon():
    g=N('mo'); f=g.noise(2,5,.6,g.pos()); d=g.n('VectorMath',1,_p=dict(operation='DOT_PRODUCT'),i0=g.n('NewGeometry',1),i1=(-.55,-.60,.58)); g.bs(Base_Color=g.mix(g.ramp(d,-.1,.95),(.03,.03,.03),(.42,.42,.42)),Roughness=.1,Coat_Weight=.5); r=R0(7); u=r.standard_normal((60,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); hull([tuple(p*(.86,.7,.8)) for p in u],g.m,.03)
def rk(seed):
    r=R0(seed); g=N('rk'); p=g.pos(); f=g.noise(2.6,8,.65,p); g.bs(Base_Color=g.mix(g.ramp(f,.3,.7),(.30,.30,.30),(.13,.13,.13)),Roughness=.85); g.bump(f,.6,.25); u=r.standard_normal((22,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); hull([tuple(p*(.98,.85,.86)*r.uniform(.86,1)) for p in u],g.m,.07,3)
def i_rock0(): rk(1)
def i_rock1(): rk(8)
def i_rock2(): rk(15)
def stal(seed,n,up=False):
    r=R0(seed); g=N('st'); p=g.pos(); f=g.noise(3.,8,.65,g.n('Mapping',Vector=p,Scale=(1.,1.,.35))); g.bs(Base_Color=g.mix(g.ramp(f,.3,.7),(.34,.34,.34),(.13,.13,.13)),Roughness=.5); g.bump(f,.7,.2)
    for i in range(n):
        x=0 if i==0 else (i%2*2-1)*(.28+.17*(i//2)); L=(1.95 if i==0 else r.uniform(.6,1.3)); w=(.34 if i==0 else r.uniform(.17,.27))*(1.25 if up else 1); m=26; k=r.random(4)*6
        prof=[(t*L,max(.004,w*((1-t)**(1.5 if not up else .8)*.86+.14*(1-t))*(1+.10*math.sin(t*L*9+k[0])+.05*math.sin(t*L*21+k[1])))) for t in np.linspace(0,1,m)]; o=lathe('s',[(-.12,w*1.5)]+prof,g.m,40,False); o.rotation_euler=(0,D(-90 if up else 90),0); o.location=(x,r.uniform(-.1,.1),(-1.02 if up else 1.02))
def i_stal0(): stal(2,5)
def i_stal1(): stal(9,3)
def i_mite0(): stal(4,4,True)
IT='ammonite trilo fern fish skull coin watch helmet ring chest amber acorn axe claw scarab mask tusk horn compass egg blade crown meteor probe star'.split()
def go(n):
    bl.reset(40); s=bpy.context.scene; s.cycles.max_bounces=8; globals()['i_'+n](); big=n in IT; W=H=128; ow=2.3
    if n=='bomb': W,H,ow=256,120,4.15
    if n in('kit',): ow=2.2
    if n[:2]=='xt': W,H=144,160
    if n[:4] in('stal','mite'): W,H=112,160
    if n in('rock0','rock1','rock2'): W=H=64
    neu=n[:4] in('rock','stal','mite') or n=='moon'
    if neu: studio(up=(.8,.8,.8),mid=(.35,.35,.35),low=(.25,.25,.25))
    else: studio(up=(.95,1.,1.1),mid=(.36,.37,.42),low=(.40,.33,.27))
    bl.ortho(ow if n[:2]!='xt' and n[:4] not in('stal','mite') else 2.25,loc=(-.32 if n=='bomb' else 0,-50,0)); w=(1,1,1) if neu else (1,.93,.82); bl.sun((D(50),0,D(-35)),4.4,.08,w); bl.sun((D(80),0,D(62)),1.1,.4,(1,1,1) if neu else (.75,.86,1))
    k=2 if W<200 else 1.5; f=f'/tmp/ug/r_{n}.png'; bl.render(f,int(W*k),int(H*k)); im=grade(Image.open(f).resize((W,H),Image.LANCZOS),1.2,1.18 if not neu else 0,60,1.12 if not neu else 1.05); im.save(OUT+('ug_it_'+n if big else 'ug_'+n)+'.png')
if __name__=='__main__':
    for n in (sys.argv[1:] or IT+'kit bomb xt0 xt1 xt2 moon rock0 rock1 rock2 stal0 stal1 mite0'.split()):
        try: go(n); print('OK',n,flush=True)
        except Exception: import traceback; traceback.print_exc()
