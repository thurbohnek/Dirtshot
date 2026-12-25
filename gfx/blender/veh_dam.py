"""dam (whole / broken), buried drill wreck, loose debris. python3 veh_dam.py dam damb wreck bits"""
from veh_kit import *
from mats import stone
def conc():
    g=N('conc'); p=g.pos(); s=g.n('SeparateXYZ',i0=p); Z=s.node.outputs[2]; f=g.noise(.05,7,.62,p); fi=g.noise(.6,6,.7,p); st=g.noise(1.,5,.65,g.n('Mapping',Vector=p,Scale=(.16,.16,.012)))
    c=g.mix(g.ramp(f,.32,.7),(.40,.385,.355),(.60,.58,.53)); c=g.mix(g.ma('MULTIPLY',g.ramp(st,.52,.72),.55),c,(.20,.195,.18)); jl=g.ma('LESS_THAN',g.ma('PINGPONG',g.ma('ADD',Z,1000.),20.),.55); c=g.mix(g.ma('MULTIPLY',jl,.6),c,(.16,.155,.145)); ms=g.ma('MULTIPLY',g.ramp(Z,46.,0.),g.ramp(fi,.36,.6)); c=g.mix(g.ma('MULTIPLY',ms,.65),c,(.14,.18,.09))
    g.bs(Base_Color=c,Roughness=.86); g.bump(g.ma('SUBTRACT',fi,g.ma('MULTIPLY',jl,.8)),.45,1.); return g.m
def wall(m,co):
    o=prism('w',[(-80,-22),(-34,240),(34,240),(80,-22)],-30,30,co,2.); 
    for s in(-1,1): prism('bt',[(s*82,-22),(s*37,225),(s*22,225),(s*52,-22)],-42,-28,co,1.6)
    prism('bm',[(-9,-22),(-9,214),(9,214),(9,-22)],-40,-28,co,1.6); return o
def top(m,co):
    prism('dk',[(-42,238),(-42,247),(42,247),(42,238)],-46,40,co,1.4); [prism('cb',[(x-4,226),(x-4,239),(x+4,239),(x+4,226)],-44,-30,co,1.) for x in(-28,0,28)]
    for z in(251.5,256): rod('rl',(-41,-44,z),(41,-44,z),.8,m['grey'],bev=0)
    for x in range(-40,41,10): rod('rp',(x,-44,246),(x,-44,256),.8,m['grey'],bev=0)
    y=bl.mat('yel',(.95,.55,.03),.4); prism('gh',[(-12,246),(-12,266),(12,266),(12,246)],-20,20,y,1.); prism('gr',[(-15,265.4),(-13,269),(13,269),(15,265.4)],-23,23,m['dark'],.8); prism('gw',[(-8,252),(-8,262),(3,262),(3,252)],-20.6,20.6,m['glass'],.5)
    rod('lp',(9,-16,268),(9,-16,273),.7,m['grey'],bev=0); rod('lp2',(9,-16,272),(9,-16,276.5),2.2,glow('rl',(.9,.05,.02),(1,.05,.02),.9))
def sluice(m,xs=(-27,27)):
    for x in xs: lathe('pp',[(0,8.6),(6,8.6),(6,6.4),(0,6.4)],m['dark'],40).rotation_euler=(0,0,-math.pi/2); o=bpy.context.collection.objects[-1]; o.location=(x,-30,34); prism('pg',[(x-7,96),(x-7,112),(x+7,112),(x+7,96)],-31,-29,m['dark'],.6); [rod('gb',(x+q,-32,96),(x+q,-32,112),.7,m['grey'],bev=0) for q in(-4,0,4)]
def dam(): m=M(); co=conc(); wall(m,co); sluice(m); top(m,co); shoot('veh_dam',-92,92,-22,280,1.7,tint=False,tilt=3,yref=-34)
def damb():
    m=M(); co=conc(); o=[wall(m,co)]; r=np.random.default_rng(5); sluice(m,(27,))
    n=60; X=np.linspace(-120,120,n); q=np.interp(X,[-84,-70,-52,-34,-20,-4,6,22,40,58,74,86],[52,66,58,34,38,26,44,84,72,50,40,30])+r.normal(0,4.2,n); prof=list(zip(X,q)); c=prism('cut',[(-120,330)]+prof+[(120,330)],-90,90,bl.mat('brk',(.55,.52,.46),.95),0); t=c.data; c.hide_render=True
    for a in list(bpy.data.objects):
        if a.name.split('.')[0] in('w','bt','bm','pg','gb'):
            if a.name.startswith(('pg','gb')): bpy.data.objects.remove(a); continue
            d=a.modifiers.new('c','BOOLEAN'); d.object=c; d.operation='DIFFERENCE'; d.solver='EXACT'
    ru=bl.mat('rust',(.30,.11,.04),.7,.4)
    for k in range(16): x=r.uniform(-60,66); z=float(np.interp(x,X,q)); a=r.uniform(-.7,.7); rod('rb',(x,-22,z-4),(x+a*12,-24-r.uniform(0,6),z+r.uniform(7,17)),.75,ru,bev=0)
    P=[stone(40+k,co,.85,.4,4) for k in range(4)]
    for k in range(34): x=r.uniform(-88,88); s=2.5+9*r.random()**2.; inst(P[k%4],(x,-46-r.uniform(0,10),s*.3-3),(r.random()*6,r.random()*6,r.random()*6),s)
    for x,s in((-46,12),(30,14),(62,10)): inst(P[1],(x,-48,s*.4),(x,1,s),s)
    shoot('veh_damb',-92,92,-22,110,1.7,tint=False,tilt=3,yref=-34)
def wreck():
    """the standard drill after a crash: bent, dented, burnt, plates torn open"""
    import d_std
    H,B=d_std.build(); bpy.context.view_layer.update(); from mathutils import noise as mn
    char=bl.mat('char',(.012,.011,.011),.95); lathe('in',[(-37,.01),(-37,8),(-20,11.4),(4,11.4),(5,.01)],char,48); hot=glow('hot',(.9,.2,.02),(1,.22,.02),1.6)
    def f(p):
        x,y,z=p; q=Vector((x*.09,y*.09,z*.09)); d=mn.noise(q)*1.0; k=math.exp(-((x+8)/9)**2-((z-13)/8)**2)*7+math.exp(-((x+30)/7)**2-((z+9)/7)**2)*6+math.exp(-((x-4)/5)**2-((z+11)/6)**2)*4   # dents
        R=math.hypot(y,z)+1e-6; s=1+(d*2.2-k)/max(R,6); y*=s; z*=max(s,.35); a=.0055*(x+6) if x>-6 else .0025*(x+6); z+=-(x+6)*a*.9 if x>-6 else (x+6)*a; x+=z*a*.6; return Vector((x,y,z))
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.location.z>800: continue
        if o.modifiers: dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear()
        else: me=o.data.copy()
        mw=o.matrix_world.copy(); o.parent=None; o.data=me; o.matrix_world=Matrix.Identity(4); nm=o.name.split('.')[0]
        for v in me.vertices: v.co=f(mw@v.co)
        if nm in('barrel','cap0','hz','fins','strap0','strap1','ring','nozz'):   # torn holes
            b=bmesh.new(); b.from_mesh(me); 
            if nm in('barrel','cap0','hz'): bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=3,use_grid_fill=True)
            kill=[fc for fc in b.faces if (lambda c: mn.noise(Vector((c.x*.13+9,c.y*.13,c.z*.13)))+.35*mn.noise(c*.5)>(.23 if nm in('barrel','cap0','hz') else .47))(fc.calc_center_median())]; bmesh.ops.delete(b,geom=kill,context='FACES'); b.to_mesh(me); b.free(); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.5
        elif nm.startswith(('Sphere','Cylinder','Cone')) and mn.noise(f(mw.translation)*.2)>.12: o.hide_render=True
    for q in list(bpy.data.materials):   # rust, soot and scorched paint over everything
        if q.name in('char','hot') or not q.node_tree: continue
        g=N.__new__(N); g.m=q; g.t=q.node_tree; g.b=next((n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not g.b: continue
        i=g.b.inputs['Base Color']; old=i.links[0].from_socket if i.links else tuple(i.default_value)[:3]; p=g.pos(); a=g.noise(.10,7,.68,p); e=g.noise(.32,7,.7,p); c=g.mix(g.ma('MULTIPLY',g.ramp(e,.44,.58),.85),old,g.mix(g.ramp(g.noise(1.3,4,.6,p),.35,.65),(.20,.065,.02),(.42,.17,.055))); c=g.mix(g.ma('MULTIPLY',g.ramp(a,.42,.62),.86),c,(.022,.018,.016)); g.bs(Base_Color=c,Roughness=.72,Coat_Weight=0.); 
        i=g.b.inputs['Metallic']; [g.t.links.remove(l) for l in list(i.links)]; i.default_value=.35 if q.name in('steel','bit','carbide','bolt','nozzle') else .05; g.b.inputs['Emission Strength'].default_value=0
    r=random.Random(2); 
    for k in range(5): x=r.uniform(-24,2); z=r.uniform(-8,10); rod('wire',(x,-13,z),(x+r.uniform(-6,6),-19,z+r.uniform(-7,7)),.45,bl.mat('wr%d'%k,((.6,.03,.02),(.03,.1,.4),(.03,.03,.03))[k%3],.5),bev=0)
    shoot('veh_wreck',-50,50,-24,24,3.0,tint=False,tilt=0,gain=1.1)
def bits():
    """loose parts, 64x64 each: car door, bent panel, wheel, two lumps of concrete, bent girder"""
    W=Image.new('RGBA',(64*6,128))
    def one(i,fn,half,tint=False):
        bl.reset(24); light(); fn(M()); shoot('_b',-half,half,-half,half,32/half,tint=tint,tilt=0); im=Image.open(OUT+'_b.png'); W.paste(im,(64*i,0)); 
    from mathutils import noise as mn
    def crump(o,a=2.2):
        for _ in(0,): b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b,faces=b.faces[:]); bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=5,use_grid_fill=True); b.to_mesh(o.data); b.free()
        o.modifiers.clear()
        for v in o.data.vertices: q=v.co*.13; v.co+=Vector((mn.noise(q+Vector((3,0,0))),mn.noise(q)*2.4,mn.noise(q+Vector((0,7,0)))))*a
        o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.6
    def b0(m): crump(prism('p',[(-14,-11),(-14,1),(-9,12),(9,12),(14,2),(13,-11)],-.6,.6,paint(),0),1.6); prism('w',[(-10.4,2),(-7.4,9.6),(7,9.6),(10.4,2)],-2.4,2.4,m['glass'],.3); box('h',(4.4,1,1.2),(8,-3,-2.4),(0,0,0),m['chrome'],.3)
    def b1(m): crump(prism('p',[(-15,-6),(-13,7),(2,10),(15,4),(12,-8),(0,-5)],-.6,.6,paint(),0),3.4)
    def b2(m): wheel(m,0,-.01,12,7,z=0)
    def b3(m): o=stone(3,conc(),.9,.6,4); o.location=(0,0,0); o.scale=(13.5,)*3
    def b4(m): o=stone(8,conc(),.9,.8,4); o.location=(0,0,0); o.scale=(14,)*3; o.rotation_euler=(1,.4,0); ru=bl.mat('r',(.30,.11,.04),.7,.4); rod('r',(-4,-6,4),(-11,-9,14),.7,ru,bev=0); rod('r',(4,-6,5),(9,-9,15),.7,ru,bev=0)
    def b5(m):
        for z in(-3.4,3.4): crump(prism('p',[(-15,z-.7),(-15,z+.7),(15,z+.7),(15,z-.7)],-4,4,m['grey'],0),1.1)
        crump(prism('p',[(-15,-3),(-15,3),(15,3),(15,-3)],-.6,.6,m['grey'],0),1.1)
    for i,(fn,t) in enumerate(((b0,1),(b1,1),(b2,0),(b3,0),(b4,0),(b5,0))): one(i,fn,17,bool(t))
    W.save(OUT+'veh_bits.png'); print('bits')
if __name__=='__main__':
    for n in sys.argv[1:]:
        bl.reset(32); light()
        try: globals()[n]()
        except Exception: import traceback; traceback.print_exc()
