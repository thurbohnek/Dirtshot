"""Light: slim white/turquoise racing machine. Also holds small helpers that d_rail and d_laser import."""
from d_std import *
def paint(name,col,dark,rough=.36,wear=.7,coat=.5):
    """worn paint over metal, same recipe as the standard drill"""
    g=N(name); p=g.obj(); big=g.noise(.16,5,.65,p); fine=g.noise(1.1,6,.7,p); scr=g.noise(.9,5,.75,g.n('Mapping',Vector=p,Scale=(.18,1.6,1.6)))
    c=g.mix(g.ramp(big,.35,.7),col,dark); ed=g.edge(.6)
    m=g.ramp(g.ma('ADD',g.ma('MULTIPLY',ed,9.*wear),g.ma('MULTIPLY',g.ma('SUBTRACT',fine,.475),3.4*wear)),.42,.56)
    m=g.ma('MAXIMUM',m,g.ma('MULTIPLY',g.ramp(scr,.60,.63),.75*wear),clamp=True)
    ao=g.n('AmbientOcclusion',1,_p=dict(samples=6),Distance=3.); dirt=g.ramp(ao,.25,.85)
    c=g.mix(m,c,(.50,.49,.48)); c=g.mix(g.ma('MULTIPLY',g.ma('SUBTRACT',1.,dirt),.75),c,(.03,.025,.022))
    g.bs(Base_Color=c,Metallic=g.ma('MULTIPLY',m,.9),Roughness=g.ma('ADD',rough,g.ma('MULTIPLY',fine,.15)),Coat_Weight=coat,Coat_Roughness=.12)
    g.bump(g.ma('SUBTRACT',g.ma('MULTIPLY',fine,.3),m),.2,.12); return g.m
def metal(name,a,b,rough=.22):
    g=N(name); f=g.noise(.8,6,.7,g.obj()); g.bs(Base_Color=g.mix(g.ramp(f,.35,.7),a,b),Metallic=1.,Roughness=g.ma('ADD',rough,g.ma('MULTIPLY',f,.18))); g.bump(f,.1,.15); return g.m
def glow(name,col,s): return bl.mat(name,tuple(c*.3 for c in col),.3,0,col,s)
def rad(a,r=1.,x=0.): return Vector((x,-r*math.cos(a),r*math.sin(a)))
def smooth(o,ang=.6): o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=ang)
def cyl(p0,p1,r,mt,r2=None,seg=20,bev=0):
    p0,p1=Vector(p0),Vector(p1); d=p1-p0
    bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(p0+p1)/2,rotation=d.to_track_quat('Z','Y').to_euler())
    o=bpy.context.object; o.data.materials.append(mt); smooth(o)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2
    return o
def plate(pts,a,h,mt,bev=.3):
    """flat plate standing out from the X axis at angle a (0 = towards camera, 90 deg = up); pts [(x,r)], h half thickness"""
    n=len(pts); R=rad(a); T=Vector((0,math.sin(a),math.cos(a))); v=[Vector((x,0,0))+R*r+T*s*h for s in (-1,1) for x,r in pts]
    f=[list(range(n)),list(range(2*n-1,n-1,-1))]+[[i,i+n,(i+1)%n+n,(i+1)%n] for i in range(n)]
    me=bpy.data.meshes.new('plate'); me.from_pydata(v,[],f); me.materials.append(mt); o=bpy.data.objects.new('plate',me); bpy.context.collection.objects.link(o)
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2
    return o
def pipe(pts,r,mt):
    c=bpy.data.curves.new('pipe','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; c.use_fill_caps=True; s=c.splines.new('NURBS'); s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts): q.co=(*p,1)
    s.use_endpoint_u=True; s.order_u=3; c.materials.append(mt); o=bpy.data.objects.new('pipe',c); bpy.context.collection.objects.link(o); return o
def ball(mt,r=1.,loc=(0,0,900),sc=(1,1,1),seg=14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=max(8,seg//2),radius=r,location=loc); o=bpy.context.object; o.scale=sc; o.data.materials.append(mt); smooth(o,3); return o
def bolts(b,x,r,n,s,off=0.):
    for k in range(n): inst(b,rad(2*math.pi*(k+off)/n,r,x),(0,0,0),s)
def empty(name): o=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(o); return o
def hullof(before):
    H=empty('H')
    for o in list(bpy.data.objects):
        if o not in before and o is not H and o.parent is None: o.parent=H
    return H
def auger(B,x0,x1,rf,mt,starts=2,turn=3.,core=.6,nt=160,teeth=None,nteeth=10,ts=.7):
    nx=560; x=np.linspace(x0,x1,nx); th=np.linspace(0,2*np.pi,nt,endpoint=False); X,T=np.meshgrid(x,th,indexing='ij'); tt=(X-x0)/(x1-x0)
    ph=(starts*(T/(2*np.pi)-turn*tt**.94))%1.; prof=np.where(ph<.62,(ph/.62)**1.7,np.where(ph<.70,1,np.clip(1-(ph-.70)/.10,0,1)))
    R=rf(tt)*(core+(1-core)*prof); v=np.stack([X,-R*np.cos(T),R*np.sin(T)],-1).reshape(-1,3)
    o=mesh('auger',v,gridf(nx,nt,True),mt); attr(o,'h',prof.ravel()); o.data.set_sharp_from_angle(angle=D(40)); o.parent=B
    if teeth:
        bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=1.35,radius2=.5,depth=2.3); t=bpy.context.object; t.data.materials.append(teeth); t.location=(0,0,900); t.parent=B
        for s in range(starts):
            for k in range(nteeth):
                q=.03+k/nteeth*.86; a=2*math.pi*(turn*q**.94+(s+.67)/starts); d=(rad(a)+Vector((.75,0,0))).normalized()
                inst(t,rad(a,float(rf(np.array(q)))-.15,x0+q*(x1-x0)+.2),d.to_track_quat('Z','Y').to_euler(),ts*(1-.45*q),B)
    return o
STARTS=2
def build():
    M=mats(); M['white']=paint('white',(.86,.89,.90),(.70,.75,.78),.3,.45,.7); M['turq']=paint('turq',(.0,.50,.56),(.0,.36,.43),.3,.55,.7)
    M['ti']=metal('ti',(.86,.82,.76),(.66,.63,.60),.26); M['cy']=glow('cy',(.03,.80,1.),2.3); before=set(bpy.data.objects)
    # slender engine core, visible between the cowls
    lathe('core',[(-36,.01),(-36,5.4),(-33,6),(-14,6.6),(-10,6.6),(-10,.01)],M['dark'])
    for x in (-29.5,-26.7,-23.9,-21.1,-18.3): lathe('cr',[(x,5.8),(x,7.1),(x+.3,7.4),(x+1,7.4),(x+1.3,7.1),(x+1.3,5.8)],M['steel'])
    # white teardrop nose cowl with turquoise lip
    lathe('cowl',[(-15.4,7.5),(-15.2,10.0),(-14.6,10.6),(-11,11.0),(-7,10.9),(-2,9.9),(3.4,8.1),(3.4,7)],M['white'])
    lathe('lip',[(3.3,7),(3.3,8.3),(3.7,8.5),(6.0,7.6),(6.4,7.2),(6.4,6)],M['turq'])
    lathe('gl',[(6.3,6),(6.3,6.8),(7.3,6.6),(7.3,6.)],M['cy'])
    lathe('coll',[(7.2,6),(7.2,7.0),(7.6,7.2),(8.8,6.9),(9.2,6.4),(9.3,.01)],M['ti'])
    # turquoise tail cone, small hot nozzle
    lathe('tail',[(-30.8,5),(-30.8,8.4),(-31.3,8.9),(-34,8.6),(-39,6.9),(-41,6.0),(-41,4)],M['turq'])
    lathe('tring',[(-31.0,8),(-31.0,9.3),(-30.6,9.6),(-29.6,9.6),(-29.2,9.3),(-29.2,5)],M['ti'])
    lathe('noz',[(-40.5,5),(-42,5.2),(-46,6.9),(-46.3,6.7),(-46,6.2),(-42,4.2),(-41,.01)],M['nozzle']); lathe('hot',[(-42.6,4.2),(-42.5,.01)],M['cy'])
    # exposed titanium space frame: 4 longerons and zig-zag bracing
    A=[math.pi/4+k*math.pi/2 for k in range(4)]
    for k in range(8):
        a=k*math.pi/4; cyl(rad(a,9.2,-30.5),rad(a,10.2,-14.6),.72,M['ti'])
    for k in range(8):
        a,b=k*math.pi/4,(k+1)*math.pi/4; s=1 if k%2 else -1
        for i in range(2):
            x0,x1=-30.2+i*7.8,-22.4+i*7.8; f=(i+k)%2; cyl(rad(a if f else b,9.3+i*.4,x0),rad(b if f else a,9.7+i*.4,x1),.42,M['ti'],seg=12)
    n=ball(M['ti'])
    for k in range(8): inst(n,rad(k*math.pi/4,9.7,-22.4),(0,0,0),1.05)
    # sleek swept fins, tip lights
    for a in A:
        plate([(-28,8.2),(-34.5,8.2),(-45,14.0),(-41.5,14.4),(-37,12.6)],a,.45,M['white'],.25)
        cyl(rad(a,14.3,-45.6),rad(a,14.5,-39.6),.75,M['turq'],.45); 
    for a in (math.pi/2,-math.pi/2): plate([(-29,8.8),(-36,7.6),(-45.5,13.6),(-42,14.0)],a,.6,M['turq'],.25)
    # glowing strip + intake on both flanks, canopy glass
    b=ball(M['bolt'])
    for a in (0,math.pi):
        s=1 if a==0 else -1
        for z in (4.9,-4.9): box('strip',(13.5,.7,1.25),(-7.4,-s*9.6,z),(0,0,0),M['cy'],.25)
        for z in (4.9,-4.9): box('strf',(15.0,.7,2.3),(-7.4,-s*9.35,z),(0,0,0),M['dark'],.3)
        ball(M['ti'],1,(-6.6,-s*10.1,0),(5.9,1.4,2.7),40); ball(M['glass'],1,(-6.4,-s*10.5,0),(5.1,1.5,2.0),40)
    for a in (math.pi/2,-math.pi/2):
        s=1 if a>0 else -1; plate([(-14.8,10),(3.2,7.5),(3.2,8.5),(-2,10.3),(-7,11.3),(-11,11.4),(-14.8,10.9)],a,2.2,M['turq'],.2)
    bolts(b,-14.0,10.6,16,.42,.5); bolts(b,-30.1,9.6,16,.4,.5); bolts(b,8.1,7.0,12,.36)
    H=hullof(before); B=empty('B')
    auger(B,8.7,45.,lambda t:6.3*(1-np.clip(t,0,1))**.6+.2,M['bit'],2,3.6,.58,teeth=M['carbide'],nteeth=11,ts=.62)
    cyl((42.4,0,0),(46.4,0,0),1.0,M['carbide'],.08,8).parent=B
    return H,B
