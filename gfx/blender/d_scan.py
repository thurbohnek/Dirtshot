"""Prospector: green/cream survey drill, radar dome, green scanner lights, step bit. Also holds the helpers that d_magnet, d_glider and d_comet import."""
from d_std import *
from mathutils import noise as mno
def worn(M,name,col,dark,rough=.38,wear=1.,dirt=.8):
    g=N(name); p=g.obj(); big=g.noise(.16,5,.65,p); fine=g.noise(1.1,6,.7,p); scr=g.noise(.9,5,.75,g.n('Mapping',Vector=p,Scale=(.18,1.6,1.6)))
    c=g.mix(g.ramp(big,.35,.7),col,dark); ed=g.edge(.7); m=g.ma('ADD',g.ma('MULTIPLY',ed,9.*wear),g.ma('MULTIPLY',g.ma('SUBTRACT',fine,.475),3.6*wear)); m=g.ramp(m,.42,.56)
    m=g.ma('MAXIMUM',m,g.ma('MULTIPLY',g.ramp(scr,.60,.63),.75*wear),clamp=True); ao=g.n('AmbientOcclusion',1,_p=dict(samples=6),Distance=3.); dd=g.ramp(ao,.25,.85)
    c=g.mix(m,c,(.50,.48,.46)); c=g.mix(g.ma('MULTIPLY',g.ma('SUBTRACT',1.,dd),dirt),c,(.03,.02,.014))
    g.bs(Base_Color=c,Metallic=g.ma('MULTIPLY',m,.9),Roughness=g.ma('ADD',rough,g.ma('MULTIPLY',fine,.15)),Coat_Weight=.35,Coat_Roughness=.18); g.bump(g.ma('SUBTRACT',g.ma('MULTIPLY',fine,.4),m),.25,.15); M[name]=g.m
def glow(M,name,edge,mid,s):
    """lit glass: bright in the middle, deeper colour at the rim"""
    g=N(name); f=g.n('LayerWeight',1,Blend=.4); g.bs(Base_Color=[q*.25 for q in edge],Roughness=.12,Coat_Weight=1.,Emission_Color=g.mix(f,mid,edge),Emission_Strength=s); M[name]=g.m
def smooth(o,ang=.6): o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=ang); return o
def cyl(r,p0,p1,mt,bev=.3,r2=None,seg=40):
    p0,p1=Vector(p0),Vector(p1); d=p1-p0
    bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(p0+p1)/2,rotation=d.to_track_quat('Z','Y').to_euler()); o=bpy.context.object; o.data.materials.append(mt)
    smooth(o)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2
    return o
def ball(r,loc,mt,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=r,location=loc); o=bpy.context.object; o.scale=sc; o.data.materials.append(mt); return smooth(o,3)
def boltkit(M):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=8,radius=1,location=(0,0,900)); b=bpy.context.object; b.data.materials.append(M['bolt']); smooth(b,3)
    def ring(x,r,n,s,off=0):
        for k in range(n): a=2*math.pi*(k+off)/n; inst(b,(x,-r*math.cos(a),r*math.sin(a)),(0,0,0),s)
    return b,ring
def group(name,before):
    new=[o for o in bpy.data.objects if o not in before]; E=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(E)
    for o in new:
        if o.parent is None: o.parent=E
    return E
def surf(name,X0,X1,fn,mt,nx=480,nt=240,sharp=40):
    """turned surface: fn(X,T,t)->(R,h)"""
    x=np.linspace(X0,X1,nx); th=np.linspace(0,2*np.pi,nt,endpoint=False); X,T=np.meshgrid(x,th,indexing='ij'); R,h=fn(X,T,(X-X0)/(X1-X0))
    o=mesh(name,np.stack([X,-R*np.cos(T),R*np.sin(T)],-1).reshape(-1,3),gridf(nx,nt,True),mt); attr(o,'h',h.ravel()); o.data.set_sharp_from_angle(angle=D(sharp)); return o

STARTS=2
def anim(t): bpy.data.materials['lamp'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.1+.4*math.cos(2*math.pi*t)
def build():
    M=mats(); worn(M,'green',(.008,.30,.095),(.005,.20,.06)); worn(M,'cream',(.90,.80,.56),(.78,.66,.42),wear=.8); worn(M,'dome',(.95,.95,.93),(.82,.84,.84),.3,.35,.5); glow(M,'lamp',(.02,.50,.02),(.20,1.,.10),1.15)
    be=set(bpy.data.objects)
    lathe('nozz',[(-36,6),(-39,6.2),(-41,7),(-46,9.6),(-46.3,9.3),(-46,8.6),(-41,5.6),(-40,.01)],M['nozzle'])
    lathe('neck',[(-40,.01),(-39.8,8),(-39.2,8.6),(-37.6,8.6),(-37.4,7.8),(-36,7.8)],M['dark'])
    lathe('tail',[(-37,6),(-37,8.4),(-35.6,9.7),(-32,11.3),(-27.5,12.4),(-27.3,11)],M['cream'])
    lathe('s0',[(-27.4,11),(-27.4,13),(-27,13.3),(-25,13.3),(-24.6,13),(-24.6,11)],M['dark'])
    lathe('mid',[(-24.7,12),(-24.7,12.6),(-18,13.1),(-10,13.2),(-5.2,13),(-5.2,12)],M['green'])
    lathe('b0',[(-5.3,11),(-5.3,13.6),(-4.8,14),(-3.6,14),(-3.2,13.6),(-3.2,12)],M['steel'])
    lathe('lamp',[(-3.3,12),(-3.3,13),(-2.4,13.5),(-.2,13.5),(.6,13),(.6,12)],M['lamp'])
    lathe('b1',[(.5,12),(.5,13.6),(.9,14),(2.1,14),(2.6,13.6),(2.6,12)],M['steel'])
    lathe('nose',[(2.5,12),(2.5,13.2),(6,12.9),(9.2,11.9),(9.6,11),(9.7,.01)],M['cream'])
    b,ring=boltkit(M); ring(-26,13.2,16,.6,.5); ring(-35,9.9,14,.42,.5); ring(4,13,18,.45,.5); ring(-23.6,12.7,18,.42,.5); ring(-6.3,13,18,.42,.5)
    for k in range(6): a=k*math.pi/3; o=box('cage',(4.6,1.5,1.2),(-1.35,-13.6*math.cos(a+.52),13.6*math.sin(a+.52)),(0,0,0),M['steel'],.3); o.rotation_euler=(-a-.52,0,0)
    # radar dome on a turntable ring, low antenna
    cyl(9,(-15,0,8),(-15,0,12.6),M['dark'],.5); cyl(8.3,(-15,0,12),(-15,0,13.2),M['steel'],.4); ball(7.7,(-15,0,12.0),M['dome'],(1,1,.64))
    for k in range(12): a=k*math.pi/6; inst(b,(-15+8.6*math.cos(a),8.6*math.sin(a),12.7),(0,0,0),.42)
    cyl(1.1,(-30.5,0,10.5),(-30.5,0,13.6),M['dark'],.25); cyl(.42,(-30.5,0,13),(-45,0,15.8),M['steel'],0,.28,12); ball(.95,(-45,0,15.8),M['lamp'])
    # ground sensor sled under the belly
    box('sled',(17,9,4),(-15,0,-13.4),(0,0,0),M['dark'],1.1)
    for x in (-20.4,-15,-9.6): cyl(1.9,(x,0,-14),(x,0,-16.2),M['steel'],.3); ball(1.6,(x,0,-15.9),M['lamp'],(1,1,.5))
    for s in (1,-1): # big scanner eye on both sides
        cyl(6.2,(-15,-s*10.5,0),(-15,-s*13.9,0),M['cream'],.5); cyl(4.9,(-15,-s*13,0),(-15,-s*14.7,0),M['steel'],.5); cyl(3.9,(-15,-s*14,0),(-15,-s*14.9,0),M['dark'],.2); ball(3.6,(-15,-s*14.6,0),M['lamp'],(1,.5,1))
        for k in range(8): a=k*math.pi/4+.39; inst(b,(-15+5.55*math.cos(a),-s*13.9,5.55*math.sin(a)),(0,0,0),.42)
        for z in (-4.4,4.4): cyl(.75,(-35,-s*9.4,z*.8),(-26,-s*12.4,z),M['steel'],.2)
    H=group('H',be); be=set(bpy.data.objects)
    # step bit: five tiers, two flutes
    def fn(X,T,t):
        R=np.zeros_like(X); edges=[(10.4,14.2),(17.6,11.6),(24.4,9.),(30.8,6.5),(36.6,4.1)]; h=np.full_like(X,.55)
        for i,(x,r) in enumerate(edges):
            nx=edges[i+1][0] if i<4 else 41.; nr=edges[i+1][1] if i<4 else 3.6; q=np.clip((X-(nx-2.2))/2.2,0,1); m=(X>=x)&(X<=nx); R[m]=(r+(nr-r)*q)[m]; h[m]=np.where(q>0,1.,.5)[m]
        m=X>41.; R[m]=(3.6*(46.2-X)/5.2+.05)[m]; h[m]=1
        ph=(2*(T/(2*np.pi)-.55*t))%1.; d=np.abs(ph-.5); cut=np.clip((.14-d)/.03,0,1)*np.clip((44-X)/3,0,1); return R*(1-.34*cut),h*(1-cut)
    o=surf('step',10.4,46.1,fn,M['bit'],sharp=24)
    for (x,r) in ((16.4,13.2),(23.2,10.6),(29.6,8.),(35.4,5.5)):
        for s in range(2):
            t=(x-10.4)/35.7; a=2*math.pi*(.55*t+(s+.68)/2); c=box('ins',(2.6,1.5,2.2),(x-.9,-(r+.05)*math.cos(a),(r+.05)*math.sin(a)),(-a,0,0),M['carbide'],.3)
    lathe('back',[(9.75,.01),(9.75,11.6),(10.1,12.9),(10.6,13.3),(11.2,13.)],M['steel'])   # closes the bit behind
    return H,group('B',be)
