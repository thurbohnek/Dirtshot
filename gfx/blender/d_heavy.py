"""Heavy: olive armoured tank, crawler tracks top and bottom, stepped tunnel-boring head with toothed roller cones, twin exhausts.
Also holds the small helpers that d_mole.py and d_scrap.py import."""
from d_std import *
STARTS=5
def paint(M,name,col,dark,rough=.42,wear=1.,rust=0.,bare=(.50,.48,.46),metal=0.):
    """worn paint: scratches and bare edges, optional rust blooms (0..1)"""
    g=N(name); p=g.obj(); big=g.noise(.16,5,.65,p); fine=g.noise(1.1,6,.7,p); scr=g.noise(.9,5,.75,g.n('Mapping',Vector=p,Scale=(.18,1.6,1.6)))
    c=g.mix(g.ramp(big,.35,.7),col,dark)
    m=g.ma('ADD',g.ma('MULTIPLY',g.edge(.7),9.*wear),g.ma('MULTIPLY',g.ma('SUBTRACT',fine,.475),3.6*wear)); m=g.ramp(m,.42,.56)
    m=g.ma('MAXIMUM',m,g.ma('MULTIPLY',g.ramp(scr,.60,.63),.75*wear),clamp=True)
    dirt=g.ramp(g.n('AmbientOcclusion',1,_p=dict(samples=6),Distance=3.),.25,.85); c=g.mix(m,c,bare); mt=g.ma('MULTIPLY',m,.9); ro=g.ma('ADD',rough,g.ma('MULTIPLY',fine,.15))
    if metal: mt=g.ma('MAXIMUM',mt,metal)
    if rust:
        rn=g.noise(.33,7,.72,p); r=g.ramp(rn,.66-.24*rust,.70-.24*rust); rc=g.mix(g.ramp(fine,.35,.65),(.13,.035,.012),(.50,.17,.04)); c=g.mix(r,c,rc); mt=g.ma('MULTIPLY',mt,g.ma('SUBTRACT',1.,r)); ro=g.ma('ADD',ro,g.ma('MULTIPLY',r,.3))
    c=g.mix(g.ma('MULTIPLY',g.ma('SUBTRACT',1.,dirt),.8),c,(.03,.02,.014))
    g.bs(Base_Color=c,Metallic=mt,Roughness=ro,Coat_Weight=0. if rust else .25,Coat_Roughness=.2); g.bump(g.ma('SUBTRACT',g.ma('MULTIPLY',fine,.4),m),.25,.15); M[name]=g.m; return g.m
def glow(M,name,col,st=3.):
    g=N(name); g.bs(Base_Color=col,Emission_Color=col,Emission_Strength=st,Roughness=.2); M[name]=g.m; return g.m
def around(o,a):
    """turn an object made at the -Y side to angle a around the hull (a=0 -Y, 90deg = top)"""
    bpy.context.view_layer.update(); o.matrix_world=Matrix.Rotation(-a,4,'X')@o.matrix_world; return o
def cyl(p0,p1,r,mt,bev=.3,seg=32,r2=None):
    p0,p1=Vector(p0),Vector(p1); d=p1-p0
    bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(p0+p1)/2,rotation=d.to_track_quat('Z','Y').to_euler()); o=bpy.context.object; o.data.materials.append(mt)
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=.6)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2
    return o
def tube(pts,r,mt,cyclic=False):
    """smooth bent pipe through the points"""
    c=bpy.data.curves.new('tube','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.resolution_u=10; c.use_fill_caps=True; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_cyclic_u=cyclic
    for b,p in zip(s.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    c.materials.append(mt); o=bpy.data.objects.new('tube',c); bpy.context.collection.objects.link(o); return o
def plate(pts,y0,y1,mt,bev=.4):
    """flat plate: outline in (x,z), from y0 to y1"""
    n=len(pts); v=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts]; me=bpy.data.meshes.new('plate')
    me.from_pydata(v,[],[list(range(n)),list(range(2*n-1,n-1,-1))]+[[i,i+n,(i+1)%n+n,(i+1)%n] for i in range(n)]); me.materials.append(mt)
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    o=bpy.data.objects.new('plate',me); bpy.context.collection.objects.link(o)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2
    return o
def octa(x0,x1,z,c):
    return [(x0+c,-z),(x1-c,-z),(x1,-z+c),(x1,z-c),(x1-c,z),(x0+c,z),(x0,z-c),(x0,-z+c)]
def ball(r,mt,loc=(0,0,900),sc=(1,1,1),seg=14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=max(8,seg//2),radius=r,location=loc); b=bpy.context.object; b.scale=sc; b.data.materials.append(mt); b.data.polygons.foreach_set('use_smooth',[True]*len(b.data.polygons)); return b
def group(before,name,parent_only_free=True):
    E=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(E)
    for o in list(bpy.data.objects):
        if o not in before and o is not E and o.parent is None: o.parent=E
    return E
def roller(mt,L=6.,r0=3.1,r1=1.7,rows=3,teeth=10,nx=90,nt=160):
    """toothed cone cutter about its own Z axis, wide end at +Z"""
    u=np.linspace(0,1,nx); th=np.linspace(0,2*np.pi,nt,endpoint=False); U,T=np.meshgrid(u,th,indexing='ij')
    base=r1+(r0-r1)*U; row=np.clip(1.5-np.abs(((U*rows)%1.)-.5)*4.2,0,1); k=np.floor(np.clip(U*rows,0,rows-1e-3))
    tt=np.clip(1.6*np.cos(teeth*T+k*np.pi)-.1,0,1); h=row*tt; R=base*(.78+.34*h); R[0]=R[-1]=.01; Z=L*(U-.5); Z[0]=Z[1]; Z[-1]=Z[-2]
    o=mesh('roller',np.stack([R*np.cos(T),R*np.sin(T),Z],-1).reshape(-1,3),gridf(nx,nt,True),mt); attr(o,'h',(.35+.65*h).ravel()); o.data.set_sharp_from_angle(angle=D(35)); return o
ROLL=[]; PADS=[]; PITCH=4.0
def anim(t):
    for o,m,n in ROLL: o.matrix_basis=m@Matrix.Rotation(2*math.pi/n*t,4,'Z')
    for o,x,s in PADS:   # links dip into the hull at both ends, so the loop has no jump
        x-=PITCH*t; o.location.x=x; o.location.z=s*(15.75-3.*float(np.clip(max((x-2.2)/3.6,(-25.4-x)/3.6),0,1)))
def build():
    ROLL.clear(); PADS.clear(); M=mats(); paint(M,'olive',(.135,.175,.032),(.085,.12,.022)); paint(M,'olive2',(.215,.245,.052),(.14,.17,.034)); glow(M,'amber',(1.,.24,.01),1.25)
    before=set(bpy.data.objects); bolt=ball(1,M['bolt'])
    def oct_l(name,prof,mt):
        o=lathe(name,prof,mt,8); o.rotation_euler=(math.pi/8,0,0); return o
    # eight-sided hull core + armour belts
    oct_l('core',[(-36,.01),(-36,11),(-33,14.2),(8,14.2),(11,13),(11,.01)],M['dark'])
    for x0,x1 in ((-33.5,-30.5),(6.5,10)): oct_l('belt',[(x0,13),(x0,15.6),(x0+.4,16),(x1-.4,16),(x1,15.6),(x1,13)],M['steel'])
    lathe('collar',[(9.5,12),(9.5,15.2),(10.2,15.9),(14,15.9),(14.6,15.3),(14.8,12.5),(16,12),(16,.01)],M['dark'])
    for k in range(16): a=2*math.pi*(k+.5)/16; inst(bolt,(12.1,-15.8*math.cos(a),15.8*math.sin(a)),(0,0,0),.75)
    # thick bolted plates on both flanks and on the four slanted sides
    for a in (0,math.pi):
        around(plate(octa(-30,-13.4,6.6,2.2),-15.6,-12.5,M['olive'],.55),a); around(plate(octa(-12.6,6.2,6.6,2.2),-16.4,-12.5,M['olive2'],.6),a)
        for x,z,y in [(x,z,-15.7) for x in (-27.6,-21.7,-15.8) for z in (-4.9,4.9)]+[(x,z,-16.5) for x in (-10.2,3.8) for z in (-4.7,4.7)]: around(inst(bolt,(x,y,z),(0,0,0),.72),a)
        around(box('visor',(12.4,1.6,4.6),(-3.2,-16.5,0),(0,0,0),M['dark'],.6),a); around(box('slit',(9.4,.5,1.7),(-3.2,-17.2,0),(0,0,0),M['amber'],.2),a)
        for z in (-2.2,0,2.2): around(box('vent',(8.5,.9,1.),(-21.7,-15.8,z),(D(25),0,0),M['dark'],.25),a)
    for q in (45,135,225,315):
        a=D(q); around(plate(octa(-30,-11,4.6,1.4),-15.3,-12.4,M['olive2'],.55),a); around(plate(octa(-10,6.2,4.6,1.4),-15.3,-12.4,M['olive'],.55),a)
        for x in (-27.8,-13.2,-7.8,4.): 
            for z in (-3.2,3.2): around(inst(bolt,(x,-15.4,z),(0,0,0),.6),a)
    # crawler tracks, top and bottom
    for s in (1,-1):
        z=s*13.2; pts=[(-29.5,z-s*2.6),(4.5,z-s*2.6),(6,z),(3.4,z+s*2.2),(-28.4,z+s*2.2),(-31,z)]
        plate(pts,-5.2,5.2,M['dark'],.6)
        for x in np.arange(-26.2,7.,PITCH):
            o=box('pad',(3.,11.4,2.3),(float(x)+1,0,s*15.55),(0,0,0),M['steel'],.35); PADS.append((o,float(x)+1,s))
        for x in np.linspace(-25,1.5,5): cyl((x,-6.,z),(x,6.,z),1.8,M['steel'],.3,20)
        for x in (-29.5,4.6): plate([(x-1.9,z-s*2),(x+1.9,z-s*2),(x+1.4,z+s*3.3),(x-1.4,z+s*3.3)],-6.4,6.4,M['olive'],.5)
    # engine block and twin exhausts one above the other
    oct_l('eng',[(-39,.01),(-39,11.5),(-38.2,12.6),(-36.4,12.6),(-35.8,12)],M['steel'])
    for s in (1,-1):
        L=[(-38,5),(-40.2,5.2),(-40.8,5.7),(-45.6,6.9),(-46.2,6.7),(-46,6.),(-41,4),(-40.6,.01)]
        o=lathe('pipe',L,M['nozzle'],64); o.location=(0,0,s*7.2); o=lathe('clamp',[(-41.7,5),(-41.7,6.9),(-40.2,6.9),(-40.2,5)],M['olive'],48); o.location=(0,0,s*7.2)
    for y in (-9,9): cyl((-43,y,0),(-37,y,0),2.,M['dark'],.5)
    H=group(before,'H')
    # stepped cutter head
    before=set(bpy.data.objects)|{H}; n=STARTS
    def hd(o,v=.8): attr(o,'h',np.full(len(o.data.vertices),v)); return o
    hd(lathe('st1',[(15.4,.01),(15.4,14.2),(16.2,15.3),(24.6,15.3),(25.6,14.4),(25.8,9)],M['bit'])); hd(lathe('st2',[(25,9),(25.4,10.8),(32.4,10.6),(33.3,9.8),(33.5,5)],M['bit'])); hd(lathe('st3',[(33,5),(33.2,6.8),(38.6,6.5),(39.4,5.8),(39.8,3.4),(42.4,2.8),(42.6,.01)],M['bit']))
    for (x,r,w) in ((16.2,15.3,1.6),(26.4,10.8,1.2),(34,6.8,.9)): lathe('band',[(x,r-.5),(x,r+.5),(x+w,r+.5),(x+w,r-.5)],M['dark'])
    cb=ball(1,M['carbide']); rl=[roller(M['bit'],7.4,4.1,2.3,3,9),roller(M['bit'],5.8,3.4,1.7,2,8),roller(M['bit'],4.4,2.5,1.1,2,6)]
    for o in rl: o.location=(0,0,900)
    for j,(x,r,tilt,nt,off) in enumerate(((27.2,12.0,66,9,0),(35.2,7.7,60,8,.5),(41.,3.3,42,6,0))):
        for k in range(n):
            a=2*math.pi*(k+off)/n; rad=Vector((0,-math.cos(a),math.sin(a))); d=(rad*math.sin(D(tilt))-Vector((1,0,0))*math.cos(D(tilt))).normalized()
            m=Matrix.Translation(Vector((x,0,0))+rad*r)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); c=inst(rl[j],(0,0,0)); c.matrix_basis=m; ROLL.append((c,m,nt))
    for (x,r,m,s) in ((21.,15.3,15,1.1),(30.,10.7,10,1.)):
        for k in range(m): a=2*math.pi*(k+(.5 if x==22.8 else 0))/m; inst(cb,(x,-r*math.cos(a),r*math.sin(a)),(0,0,0),s)
    cyl((41.5,0,0),(45.8,0,0),2.3,M['carbide'],.3,8,1.1)
    for k in range(n):   # dark muck slots through the wide step
        a=2*math.pi*(k+.5)/n; around(box('slot',(7.4,1.6,3.),(21.4,-15.0,0),(0,0,0),M['dark'],.5),a)
    return H,group(before,'B')
