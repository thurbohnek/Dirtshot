from common import *
S0,TURN,X0,X1=2,2.3,8.5,46.
def bitR(x):
    t=np.clip((x-X0)/(X1-X0),0,1); return 15.9*(1-t)**.74+.25
def mats():
    M={}
    def worn(name,col,dark,rough=.38,wear=1.,hazard=False):
        g=N(name); p=g.obj(); big=g.noise(.16,5,.65,p); fine=g.noise(1.1,6,.7,p); scr=g.noise(.9,5,.75,g.n('Mapping',Vector=p,Scale=(.18,1.6,1.6)))
        c=g.mix(g.ramp(big,.35,.7),col,dark)
        if hazard:
            s=g.n('SeparateXYZ',i0=p); x=s.node.outputs[0]; ang=g.ma('ARCTAN2',s.node.outputs[2],g.ma('MULTIPLY',s.node.outputs[1],-1.))
            f=g.ma('FRACT',g.ma('ADD',g.ma('MULTIPLY',x,.085),g.ma('MULTIPLY',ang,14/6.28318))); st=g.ma('GREATER_THAN',f,.5); c=g.mix(st,c,(.012,.012,.014))
        ed=g.edge(.7); m=g.ma('ADD',g.ma('MULTIPLY',ed,9.*wear),g.ma('MULTIPLY',g.ma('SUBTRACT',fine,.475),3.6*wear)); m=g.ramp(m,.42,.56)
        sc=g.ramp(scr,.60,.63); m=g.ma('MAXIMUM',m,g.ma('MULTIPLY',sc,.75*wear),clamp=True)
        ao=g.n('AmbientOcclusion',1,_p=dict(samples=6),Distance=3.); dirt=g.ramp(ao,.25,.85)
        c=g.mix(m,c,(.50,.48,.46)); c=g.mix(g.ma('MULTIPLY',g.ma('SUBTRACT',1.,dirt),.8),c,(.03,.02,.014))
        g.bs(Base_Color=c,Metallic=g.ma('MULTIPLY',m,.9),Roughness=g.ma('ADD',rough,g.ma('MULTIPLY',fine,.15)),Coat_Weight=.35,Coat_Roughness=.18); g.bump(g.ma('SUBTRACT',g.ma('MULTIPLY',fine,.4),m),.25,.15); M[name]=g.m
    worn('orange',(1.0,.27,.012),(.80,.15,.008)); worn('hazard',(1.0,.48,.02),(.85,.36,.015),hazard=True); worn('dark',(.075,.082,.10),(.045,.05,.062),.36,.9)
    g=N('steel'); p=g.obj(); f=g.noise(.8,6,.7,p); g.bs(Base_Color=g.mix(g.ramp(f,.35,.7),(.62,.62,.64),(.38,.37,.38)),Metallic=1.,Roughness=g.ma('ADD',.2,g.ma('MULTIPLY',f,.2))); g.bump(f,.12,.2); M['steel']=g.m
    g=N('bit'); p=g.obj(); h=g.n('Attribute',2,_p=dict(attribute_name='h')); f=g.noise(1.2,5,.7,p); q=g.ramp(g.ma('ADD',h,g.ma('MULTIPLY',g.ma('SUBTRACT',f,.5),.5)),.25,.75)
    g.bs(Base_Color=g.mix(q,(.27,.27,.30),(1.,1.,1.)),Metallic=1.,Roughness=g.ma('SUBTRACT',.42,g.ma('MULTIPLY',q,.2))); g.bump(f,.1,.2); M['bit']=g.m
    M['carbide']=bl.mat('carbide',(.98,.90,.70),.16,1); M['bolt']=bl.mat('bolt',(.75,.74,.72),.25,1)
    g=N('nozzle'); s=g.n('SeparateXYZ',i0=g.obj()); r=g.n('ValToRGB',Fac=g.ramp(s,-46.,-36.)); e=r.node.color_ramp.elements; e[0].color=(.24,.19,.17,1); e[1].color=(.55,.53,.52,1)
    for pp,c in ((.2,(.22,.27,.55)),(.42,(.55,.28,.42)),(.62,(.80,.46,.17))): q=e.new(pp); q.color=(*c,1)
    g.bs(Base_Color=r,Metallic=1.,Roughness=.3); M['nozzle']=g.m
    g=N('glass'); g.bs(Base_Color=(.01,.16,.24),Roughness=.04,Coat_Weight=1.,Emission_Color=(.02,.35,.5),Emission_Strength=.35); M['glass']=g.m
    return M
def build(M=None):
    """returns (hull empty, bit empty)"""
    M=M or mats(); before=set(bpy.data.objects)
    lathe('nozz',[(-37,7),(-39,7.4),(-40.5,8.6),(-43,11.4),(-46,13.2),(-46.4,13),(-46.3,12),(-43,9.6),(-40,7),(-39,3),(-39,0.01)],M['nozzle'])
    for k in range(12):
        a=k*math.pi/6; box('rib',(6.4,1.4,1.5),(-41.8,-9.6*math.cos(a),9.6*math.sin(a)),(0,0,0),M['steel'],.3).rotation_euler=(-a,0,0)
    pr=[(-37.6,.01),(-37.6,9)]
    for i in range(3): x=-37.4+i*2.6; pr+=[(x,12.6),(x+.35,13.1),(x+1.3,13.1),(x+1.65,12.6),(x+1.7,10.4),(x+2.5,10.4)]
    lathe('fins',pr+[(-29.4,10.4)],M['dark'])
    lathe('cap0',[(-30,10),(-30,13.2),(-29.2,14),(-26.6,15),(-26.4,14.6)],M['orange'])
    lathe('strap0',[(-26.5,14),(-26.5,15.7),(-26.1,16),(-22.7,16),(-22.3,15.7),(-22.3,14)],M['dark'])
    lathe('barrel',[(-22.4,14.5),(-22.4,15.0),(-18,15.4),(-12,15.5),(-6,15.3),(-4,15.0),(-4,14.5)],M['orange'])
    lathe('strap1',[(-4.2,14),(-4.2,15.7),(-3.8,16),(-2.4,16),(-2,15.7),(-2,14)],M['dark'])
    lathe('hz',[(-2.1,14.6),(-2.1,15.2),(4.0,14.7),(4.0,13)],M['hazard'])
    lathe('ring',[(3.9,12),(3.9,15.2),(4.4,15.7),(6.6,15.7),(7.1,15.2),(7.2,13),(8.4,12.6),(8.6,.01)],M['steel'])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=8,radius=1); b=bpy.context.object; b.data.materials.append(M['bolt']); b.data.polygons.foreach_set('use_smooth',[True]*len(b.data.polygons)); b.location=(0,0,900)
    def ring(x,r,n,s,off=0):
        for k in range(n): a=2*math.pi*(k+off)/n; inst(b,(x,-r*math.cos(a),r*math.sin(a)),(0,0,0),s)
    ring(-24.4,15.8,16,.85,.5); ring(-28.1,14.3,16,.55); ring(5.5,15.6,18,.8,.5); ring(-20.8,15.0,20,.5); ring(-5.6,15.1,20,.5)
    # panel seams + skid rails + armoured side pod
    for a in (0,math.pi/2,-math.pi/2,math.pi):
        if a in (math.pi/2,-math.pi/2):
            s=1 if a>0 else -1; box('rail',(15.5,6.4,3.4),(-13.2,0,s*15.0),(0,0,0),M['dark'],.7)
            for x in (-18.5,-13.2,-7.9): inst(b,(x,-2.6,s*15.1),(0,0,0),.6)
    for s in (1,-1):   # hydraulic cylinders along the side
        for (x0,x1,r,mm) in ((-20,-11,1.5,'dark'),(-11,-4.4,.8,'steel')):
            bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=x1-x0,location=((x0+x1)/2,-13.9,s*7.6),rotation=(0,math.pi/2,0)); o=bpy.context.object; o.data.materials.append(M[mm]); m=o.modifiers.new('b','BEVEL'); m.width=.3; m.segments=2; o.data.set_sharp_from_angle(angle=.6)
            o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=.6)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=3.5,location=(-13.2,-15.6,0)); o=bpy.context.object; o.scale=(1,.55,1); o.data.materials.append(M['glass']); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    for (r,d,mm,y) in ((4.6,1.6,'steel',-15.4),):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=(-13.2,y,0),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(M[mm]); m=o.modifiers.new('b','BEVEL'); m.width=.5; m.segments=3
    for k in range(8): a=k*math.pi/4+.39; inst(b,(-13.2+3.95*math.cos(a),-16.2,3.95*math.sin(a)),(0,0,0),.42)
    hull=[o for o in bpy.data.objects if o not in before]; H=bpy.data.objects.new('H',None); bpy.context.collection.objects.link(H)
    for o in hull: o.parent=H
    # the cutter: two-start auger with a sharp leading edge and carbide teeth
    nx,nt=520,220; x=np.linspace(X0,X1,nx); th=np.linspace(0,2*np.pi,nt,endpoint=False); X,T=np.meshgrid(x,th,indexing='ij')
    tt=(X-X0)/(X1-X0); tw=TURN*(tt**.92); ph=(S0*(T/(2*np.pi)-tw))%1.
    prof=np.where(ph<.62,(ph/.62)**1.7,np.clip(1-(ph-.70)/.10,0,1)); prof=np.where((ph>=.62)&(ph<.70),1,prof)
    core=.66-.14*tt; R=bitR(X)*(core+(1-core)*prof); v=np.stack([X,-R*np.cos(T),R*np.sin(T)],-1).reshape(-1,3)
    o=mesh('auger',v,gridf(nx,nt,True),M['bit']); attr(o,'h',prof.ravel()); o.data.set_sharp_from_angle(angle=D(40)); B=bpy.data.objects.new('B',None); bpy.context.collection.objects.link(B); o.parent=B
    bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=1.35,radius2=.6,depth=2.3); tooth=bpy.context.object; tooth.data.materials.append(M['carbide']); tooth.location=(0,0,900)
    for s in range(S0):
        for k in range(15):
            q=.03+k/15*.88; xx=X0+q*(X1-X0); a=2*math.pi*(TURN*q**.92+(s+.67)/S0); r=float(bitR(xx)); rad=Vector((0,-math.cos(a),math.sin(a))); d=(rad+Vector((.75,0,0))).normalized()
            c=inst(tooth,Vector((xx+.3,0,0))+rad*(r-.2),d.to_track_quat('Z','Y').to_euler(),1.05-.5*q,B)
    bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=1.7,radius2=.1,depth=5,location=(44.6,0,0),rotation=(0,math.pi/2,0)); c=bpy.context.object; c.data.materials.append(M['carbide']); c.parent=B
    return H,B
