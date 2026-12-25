"""Comet core: dark cosmic rock with glowing ice cracks, frosted iron bands, cyan crystals, ice bit with a bright core."""
from d_std import *
from d_scan import worn,glow,smooth,cyl,ball,boltkit,group,surf,mno
STARTS=2
def crystal(mt):
    """six-sided, length 1, slightly uneven, origin at the base"""
    v=[]; rr=(1.,.86,1.08,.92,1.,.82)
    for (z,k) in ((0,.72),(.62,1.),(.8,.78)): v+=[(k*rr[i]*math.cos(i*math.pi/3),k*rr[i]*math.sin(i*math.pi/3),z+(.05*rr[i]*(i%3-1) if z>.5 else 0)) for i in range(6)]
    v.append((.12,.06,1.)); f=[(j*6+i,j*6+(i+1)%6,(j+1)*6+(i+1)%6,(j+1)*6+i) for j in range(2) for i in range(6)]+[(12+i,12+(i+1)%6,18) for i in range(6)]
    me=bpy.data.meshes.new('cr'); me.from_pydata(v,[],f); me.materials.append(mt); o=bpy.data.objects.new('cr',me); bpy.context.collection.objects.link(o); o.location=(0,0,900); return o
def build():
    M=mats(); rnd=random.Random(5)
    g=N('rock'); p=g.obj(); f=g.noise(.5,8,.72,p); w=g.n('VectorMath',_p=dict(operation='ADD'),i0=p,i1=g.n('TexNoise',1,Vector=p,Scale=.35,Detail=3.))
    vo=g.n('TexVoronoi',_p=dict(feature='DISTANCE_TO_EDGE'),Vector=w,Scale=.115); cr=g.ma('SUBTRACT',1.,g.ramp(vo,.008,.03)); ha=g.ma('SUBTRACT',1.,g.ramp(vo,.0,.16)); up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); fr=g.ramp(g.ma('ADD',g.ma('MULTIPLY',up,.35),f),.66,.86)
    c=g.mix(g.ramp(f,.35,.68),(.045,.040,.085),(.20,.18,.29)); c=g.mix(g.ma('MULTIPLY',fr,.75),c,(.62,.82,.95))
    g.bs(Base_Color=c,Roughness=.55,Metallic=.25,Emission_Color=g.mix(cr,(.0,.22,.55),(.25,.95,1.)),Emission_Strength=g.ma('ADD',g.ma('MULTIPLY',cr,1.15),g.ma('MULTIPLY',ha,.28))); g.bump(g.ma('SUBTRACT',f,g.ma('MULTIPLY',cr,.4)),.7,.7); M['rock']=g.m
    g=N('frost'); p=g.obj(); f=g.noise(.7,7,.72,p); up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); fr=g.ramp(g.ma('ADD',g.ma('MULTIPLY',up,.2),f),.5,.66); g.bs(Base_Color=g.mix(fr,(.30,.33,.42),(.85,.95,1.)),Metallic=g.ma('SUBTRACT',1.,g.ma('MULTIPLY',fr,.85)),Roughness=g.ma('ADD',.28,g.ma('MULTIPLY',fr,.35))); g.bump(f,.35,.3); M['frost']=g.m
    g=N('cryst'); z=g.n('SeparateXYZ',2,i0=g.obj()); fa=g.n('LayerWeight',1,Blend=.35); n=g.noise(3.,3,.6,g.obj()); c=g.mix(g.ramp(z,.0,.95),(.0,.10,.50),(.05,.62,.95)); c=g.mix(g.ma('MULTIPLY',fa,.65),c,(.45,.95,1.)); g.bs(Base_Color=(.04,.32,.55),Roughness=.07,Coat_Weight=1.,Emission_Color=c,Emission_Strength=g.ma('ADD',.30,g.ma('MULTIPLY',n,.55))); M['cryst']=g.m
    g=N('ice'); h=g.n('Attribute',2,_p=dict(attribute_name='h')); f=g.noise(.45,6,.7,g.obj()); q=g.ramp(g.ma('ADD',h,g.ma('MULTIPLY',g.ma('SUBTRACT',f,.5),.7)),.05,.85); fa=g.n('LayerWeight',1,Blend=.3)
    r=g.n('ValToRGB',Fac=q); e=r.node.color_ramp.elements; e[0].color=(.75,1,1,1); e[1].color=(.55,.95,1,1)
    for pp,cc in ((.16,(.12,.75,1.)),(.36,(.0,.14,.50)),(.80,(.02,.36,.75))): k=e.new(pp); k.color=(*cc,1)
    c=r; g.bs(Base_Color=(.02,.13,.26),Roughness=.1,Coat_Weight=1.,Emission_Color=g.mix(g.ma('MULTIPLY',fa,.3),c,(.25,.8,1.)),Emission_Strength=g.ma('SUBTRACT',1.15,g.ma('MULTIPLY',q,.45))); g.bump(f,.35,.4); M['ice']=g.m
    glow(M,'core',(.05,.6,1.),(.85,1.,1.),1.9); be=set(bpy.data.objects); b,ring=boltkit(M); cry=crystal(M['cryst'])
    def rock(name,x0,x1,prof):
        nx,nt=170,200; x=np.linspace(x0,x1,nx); th=np.linspace(0,2*np.pi,nt,endpoint=False); v=[]
        for X in x:
            r=np.interp(X,[a for a,_ in prof],[c for _,c in prof])
            for t in th:
                P=Vector((X,-r*math.cos(t),r*math.sin(t))); d,_=mno.voronoi(P*.17); k=(d[1]-d[0]); e=1.9*min(k,.55)-2.6*max(0,.32-d[0])+1.1*mno.fractal(P*.3,1.,2.,4); rr=max(.02,r+(e-.9)*min(1,r/6)); v.append((X,-rr*math.cos(t),rr*math.sin(t)))
        return mesh(name,v,gridf(nx,nt,True),M['rock'])
    rock('r0',-41.,-27.,[(-41,0.),(-40.6,6),(-38,8.4),(-33,10.6),(-27,11.7)]); rock('r1',-27.,8.,[(-27,11.7),(-18,12.5),(-8,12.6),(0,12.2),(8,11.4)])
    def band(x,w,r): lathe('band',[(x-w,r-3),(x-w,r-.5),(x-w+.5,r),(x+w-.5,r),(x+w,r-.5),(x+w,r-3)],M['frost'])
    band(-28.6,1.6,13.2); ring(-28.6,13.1,14,.7,.5); band(-3.4,1.6,14.2); ring(-3.4,14.1,16,.7,.5)
    lathe('col',[(5.6,9),(5.6,13.6),(6.1,14.2),(8.4,14.2),(9,13.6),(9.2,11),(9.4,.01)],M['frost']); ring(7.3,14.1,16,.6,.5)
    # iron claws that hold the core together
    for k in range(4):
        a=k*math.pi/2+.79
        for (x0,x1,r0,r1) in ((-27.5,-4.,13.2,13.9),(-39,-29,9.2,12.4)):
            o=box('claw',(x1-x0,2.6,1.7),((x0+x1)/2,-(r0+r1)/2*math.cos(a),(r0+r1)/2*math.sin(a)),(0,0,0),M['frost'],.5); o.rotation_euler=(Matrix.Rotation(math.pi/2-a,4,'X')@Matrix.Rotation(-math.atan2(r1-r0,x1-x0),4,'Y')).to_euler()
    # crystals: clusters swept back like a comet's tail
    def put(x,a,r,L,w,back,twist=0.):
        rad=Vector((0,-math.cos(a),math.sin(a))); tan=Vector((0,math.sin(a),math.cos(a))); d=(rad+Vector((-back,0,0))+tan*twist).normalized(); L=min(L,(16.6-r)*math.sqrt(1+back*back+twist*twist)); inst(cry,Vector((x,0,0))+rad*r,d.to_track_quat('Z','Y').to_euler(),(w,w,L))
    top=math.pi/2
    for (x,a0,L) in ((-11,top,11),(-12,-top,10),(-14,.12,8.5),(-15,math.pi+.1,8.5),(-9,top+1.05,8),(-18,-top-.95,8),(-10,-.75,6),(-20,.85,7)):
        r=9.6; L*=1.22; put(x,a0,r,L,2.5,1.15)
        for j in range(5): put(x+rnd.uniform(-4.5,4.),a0+rnd.uniform(-.34,.34),r,L*rnd.uniform(.5,.8),rnd.uniform(1.1,1.8),rnd.uniform(.7,1.6),rnd.uniform(-.4,.4))
    for k in range(9): a=k*2*math.pi/9+.2; put(-35.5,a,8.2,(13.5,10,11.5)[k%3],1.9,2.6,rnd.uniform(-.1,.1)); put(-37.5,a+.35,5.6,(8.5,9.5,7.5)[k%3],1.3,4.)
    ball(5.2,(-39.6,0,0),M['core'],(.5,1,1))
    H=group('H',be); be=set(bpy.data.objects); X0,X1,TU=9.6,45.6,1.35; env=lambda t:15.2*(1-t)**.80+.2
    def fn(X,T,t):
        ph=(2*(T/(2*np.pi)-TU*t**.9))%1.; p=np.where(ph<.6,ph/.6,np.clip(1-(ph-.64)/.16,0,1)); p=np.where((ph>=.6)&(ph<.64),1,p)
        n=np.array([mno.noise(Vector((x*.22,math.cos(a)*3*(1-q)+9,math.sin(a)*3*(1-q)))) for x,a,q in zip(X.ravel(),T.ravel(),t.ravel())]).reshape(X.shape); p2=np.round(p*4)/4*.35+p*.65; return env(t)*(.50+.50*p2)*(1+.09*n),p
    surf('ice',X0,X1,fn,M['ice'],300,120,14)
    for s in range(2):
        for k in range(9):
            t=.05+k/9*.78; a=2*math.pi*(TU*t**.9+(s+.62)/2); r=float(env(t)); rad=Vector((0,-math.cos(a),math.sin(a))); d=(rad+Vector((1.5,0,0))).normalized(); inst(cry,Vector((X0+t*(X1-X0),0,0))+rad*(r-1.2),d.to_track_quat('Z','Y').to_euler(),(1.25-.6*t,1.25-.6*t,5.-2.4*t),)
    cyl(1.8,(42.,0,0),(46.4,0,0),M['core'],0,.1,6)
    return H,group('B',be)
