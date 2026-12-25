"""shared by bld_*.py and tower.py: 1 blender unit = 10 game units, front faces -Y, ground z=0; shotbox() renders exactly a box given in game units"""
from plants import *
from PIL import Image
T=5.   # camera looks down by T degrees
def paint(name,col,wear=.5,dirt=.35,rough=.42,metal=.0,under=(.30,.29,.28),rust=0.,er=.12,sc=1.):
    g=N(name); p=g.obj(); p=g.pos(); f=g.noise(.9*sc,8,.68,p); f2=g.noise(5.*sc,4,.6,p); c=g.mix(g.ramp(f,.3,.75),[q*.80 for q in col],[min(1,q*1.12) for q in col])
    e=g.ramp(g.ma('ADD',g.edge(er,4),g.ma('MULTIPLY',g.ma('SUBTRACT',f2,.5),.25)),.10,.28); c=g.mix(g.ma('MULTIPLY',e,wear),c,under)
    st=g.noise(1.,6,.7,g.n('Mapping',Vector=p,Scale=(3.,3.,.22))); c=g.mix(g.ma('MULTIPLY',g.ramp(st,.45,.75),dirt),c,[q*.35 for q in col])
    if rust: c=g.mix(g.ma('MULTIPLY',g.ramp(g.ma('ADD',f,g.ma('MULTIPLY',g.ma('SUBTRACT',st,.5),.8)),.50,.62),rust),c,g.mix(f2,(.16,.045,.015),(.42,.15,.045)))
    g.bs(Base_Color=c,Roughness=g.ma('ADD',rough,g.ma('MULTIPLY',st,.25)),Metallic=metal); g.bump(f2,.12,.04); return g.m
def steel(name='steel',a=.42,rust=.25,rough=.34): return paint(name,(a*.97,a,a*1.05),.5,.35,rough,.75,(.7,.7,.7),rust)
def rough_(name,a,b,sc=1.,bump=.5,rough=.9,vec=(1,1,1),dirt=.4):
    g=N(name); p=g.n('Mapping',Vector=g.pos(),Scale=vec); f=g.noise(1.6*sc,9,.7,p); s=g.noise(.8,5,.65,g.n('Mapping',Vector=g.pos(),Scale=(2.,2.,.2))); c=g.mix(g.ramp(f,.3,.7),a,b); c=g.mix(g.ma('MULTIPLY',g.ramp(s,.5,.8),dirt),c,[q*.4 for q in a]); g.bs(Base_Color=c,Roughness=rough); g.bump(f,bump,.08); return g.m
def planks(name,col,w=.55,vert=True,wear=.35,gap=.05,rough=.7):
    """siding as a flat material: boards with dark gaps and tone changes"""
    g=N(name); p=g.pos(); xyz=[g.n('SeparateXYZ',k,i0=p) for k in(0,1,2)]; q=g.ma('ADD',xyz[0],xyz[1]) if vert else xyz[2]; u=g.ma('DIVIDE',q,w); fr=g.ma('FRACT',u); i=g.ma('FLOOR',u); rn=g.n('TexWhiteNoise',0,_p=dict(noise_dimensions='1D'),W=i)
    f=g.noise(2.,8,.7,g.n('Mapping',Vector=p,Scale=(4.,4.,.4) if vert else (.4,.4,5.))); c=g.mix(g.ma('ADD',g.ma('MULTIPLY',rn,.6),g.ma('MULTIPLY',f,.4)),[k*.72 for k in col],[min(1,k*1.15) for k in col]); c=g.mix(g.ma('MULTIPLY',g.ramp(f,.56,.70),wear),c,(.42,.35,.28))
    ed=g.ma('MINIMUM',fr,g.ma('SUBTRACT',1.,fr)); h=g.ramp(ed,0.,gap) if vert else g.ma('MULTIPLY',g.ma('SUBTRACT',1.,fr),g.ramp(fr,0.,.10)) ; dk=g.ramp(ed,0.,gap) if vert else g.ramp(g.ma('SUBTRACT',1.,fr),.0,.14)
    c=g.mix(dk,[k*.22 for k in col],c); g.bs(Base_Color=c,Roughness=rough); g.bump(g.ma('ADD',h,g.ma('MULTIPLY',f,.15)),.7,.10); return g.m
def bricks(name,a,b,mortar=(.45,.42,.38),bw=.95,bh=.36,vec=None,ms=.045,bump=.8,rough=.85):
    g=N(name); p=g.pos(); x,y,z=[g.n('SeparateXYZ',k,i0=p) for k in(0,1,2)]; v=vec(g,x,y,z) if vec else g.n('CombineXYZ',i0=g.ma('ADD',x,y),i1=z,i2=0.)
    n=g.t.nodes.new('ShaderNodeTexBrick'); g.t.links.new(v,n.inputs['Vector']); n.inputs['Scale'].default_value=1; n.inputs['Mortar Size'].default_value=ms; n.inputs['Mortar Smooth'].default_value=.3; n.inputs['Brick Width'].default_value=bw; n.inputs['Row Height'].default_value=bh
    n.inputs['Color1'].default_value=(*a,1); n.inputs['Color2'].default_value=(*b,1); n.inputs['Mortar'].default_value=(*mortar,1); f=g.noise(2.5,7,.7,p); c=g.mix(g.ma('MULTIPLY',g.ramp(f,.4,.75),.45),n.outputs[0],[q*.45 for q in a]); g.bs(Base_Color=c,Roughness=rough); g.bump(g.ma('ADD',g.ma('SUBTRACT',1.,n.outputs[1]),g.ma('MULTIPLY',f,.3)),bump,.08); return g.m
def glass(name='gl',c=(.03,.07,.11),em=None):
    g=N(name); z=g.n('SeparateXYZ',2,i0=g.obj()); p=g.pos(); f=g.noise(.35,3,.5,p); g.bs(Base_Color=g.mix(g.ramp(f,.35,.65),c,[q*2.6 for q in c]),Roughness=.07); g.b.inputs['Specular IOR Level'].default_value=.9
    if em: g.bs(Emission_Color=em,Emission_Strength=1.)
    return g.m
def snowm():
    g=N('snow'); f=g.noise(1.2,7,.6,g.pos()); g.bs(Base_Color=g.mix(g.ramp(f,.3,.7),(.46,.54,.64),(.60,.65,.71)),Roughness=.6); g.b.inputs['Subsurface Weight'].default_value=.15; g.bump(f,.4,.15); return g.m
def hazard(name='hz',w=1.1):
    g=N(name); p=g.pos(); x,y,z=[g.n('SeparateXYZ',k,i0=p) for k in(0,1,2)]; fr=g.ma('FRACT',g.ma('DIVIDE',g.ma('ADD',x,z),w)); s=g.ramp(g.ma('ABSOLUTE',g.ma('SUBTRACT',fr,.5)),.24,.26); f=g.noise(2.5,8,.7,p); c=g.mix(s,(.86,.50,.03),(.03,.03,.032)); c=g.mix(g.ma('MULTIPLY',g.ramp(f,.58,.66),.7),c,(.35,.33,.31)); g.bs(Base_Color=c,Roughness=.45); return g.m
def cyl(r,h,loc,mt,rot=(0,0,0),seg=48,r2=None,bev=0):
    bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r if r2 is None else r2,depth=h,location=loc,rotation=rot); o=bpy.context.object; o.data.materials.append(mt); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); o.data.set_sharp_from_angle(angle=D(35))
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2; m.limit_method='ANGLE'
    return o
def beam(a,b,w,mt,d=None,bev=.04):
    a,b=Vector(a),Vector(b); v=b-a; e=v.to_track_quat('Z','Y').to_euler(); return box('beam',(w,d or w,v.length),(a+b)/2,e,mt,bev)
def ibeam(a,b,w,mt):
    """I/H profile, web visible from the front"""
    a,b=Vector(a),Vector(b); v=b-a; q=v.to_track_quat('Z','Y'); L=v.length; hw=w/2; t=w*.16; pr=[(-hw,-hw),(-hw+t*1.3,-hw),(-hw+t*1.3,-t/2),(hw-t*1.3,-t/2),(hw-t*1.3,-hw),(hw,-hw),(hw,hw),(hw-t*1.3,hw),(hw-t*1.3,t/2),(-hw+t*1.3,t/2),(-hw+t*1.3,hw),(-hw,hw)]
    n=len(pr); V=[(a+q@Vector((x,y,z))) for z in(0,L) for x,y in pr]; o=mesh('ib',V,[[k,(k+1)%n,(k+1)%n+n,k+n] for k in range(n)],mt,False); return o
def plate(pts,y,th,mt,bev=.03):
    """flat polygon in the xz plane, front at y, thickness th"""
    n=len(pts); me=bpy.data.meshes.new('pl'); me.from_pydata([(x,y,z) for x,z in pts]+[(x,y+th,z) for x,z in pts],[],[list(range(n)),list(range(2*n-1,n-1,-1))]+[[k,k+n,(k+1)%n+n,(k+1)%n] for k in range(n)]); 
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(mt); o=bpy.data.objects.new('pl',me); bpy.context.collection.objects.link(o)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=1
    return o
def rail(x0,x1,y,z,mt,h=1.0,st=1.2):
    n=max(1,round(abs(x1-x0)/st)); [tube([(x0+(x1-x0)*k/n,y,z),(x0+(x1-x0)*k/n,y,z+h)],.05,.05,mt) for k in range(n+1)]; [tube([(x0,y,z+q),(x1,y,z+q)],.05,.05,mt) for q in(h*.55,h)]
def ladder(x,y,z0,z1,mt,w=.8):
    for s in(-1,1): tube([(x+s*w/2,y,z0),(x+s*w/2,y,z1)],.07,.07,mt)
    z=z0
    while z<z1: tube([(x-w/2,y,z),(x+w/2,y,z)],.045,.045,mt); z+=.55
WIN=[]
def window(x,z,w,h,y,fr,gl,sill=True,bars=(1,1),fw=.18,log=True):
    box('gl',(w,.12,h),(x,y-.02,z),(0,0,0),gl,0); k=.14
    for s in(-1,1): box('f',(fw,.32,h+fw*2),(x+s*(w+fw)/2,y-k,z),(0,0,0),fr,.03); box('f',(w+fw*2,.32,fw),(x,y-k,z+s*(h+fw)/2),(0,0,0),fr,.03)
    for i in range(bars[0]): box('f',(.10,.2,h),(x-w/2+w*(i+1)/(bars[0]+1),y-.1,z),(0,0,0),fr,0)
    for i in range(bars[1]): box('f',(w,.2,.10),(x,y-.1,z-h/2+h*(i+1)/(bars[1]+1)),(0,0,0),fr,0)
    if sill: box('s',(w+fw*3.4,.55,.16),(x,y-.25,z-h/2-fw),(0,0,0),fr,.03)
    if log: WIN.append([round(q*10,1) for q in(x-w/2,-(z+h/2),w,h)])
def light(sun=4.4,fill=.75,strength=.85): studio(up=(.72,.92,1.25),mid=(.70,.75,.82),low=(.30,.26,.20),strength=strength); bl.sun((D(48),0,D(-38)),sun,.05,(1,.94,.82)); bl.sun((D(72),0,D(62)),fill,.5,(.75,.87,1))
def shotbox(name,x0,x1,up,down,scale,yf=0.,g=(1.14,1.12,55,1.03),lit=True,save=True,holdout=False):
    """x0..x1, up = game units above the ground line, down = below; yf = y (blender units) of the front foot, which lands on the ground line"""
    if lit: light()
    w=(x1-x0)/10; h=(up+down)/10; W,H=round((x1-x0)*scale),round((up+down)*scale); t=D(T); cz=((up-down)/20)/math.cos(t); off=yf*math.sin(t)
    # point (y,z) projects to z*cos+y*sin; wanted: centre = (up-down)/20 + yf*sin
    bl.ortho(max(w,h),rot=(D(90)-t,0,0),loc=((x0+x1)/20,-80*math.cos(t),cz+off/math.cos(t)+80*math.sin(t)))
    c=bpy.context.scene.camera.data; c.clip_end=400; f=OUT+'raw_'+name+'.png'; bl.render(f,W,H); im=grade(Image.open(f),*g); 
    if save: im.save(OUT+name+'.png')
    print('SHOT',name,im.size,'WIN',WIN,flush=True); return im
def run(fs,default,samples=32):
    for n in sys.argv[1:] or default:
        random.seed(1); bl.reset(samples); WIN.clear()
        try: fs[n]()
        except Exception: import traceback; traceback.print_exc()
