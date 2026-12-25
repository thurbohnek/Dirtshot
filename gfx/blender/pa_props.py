"""Ember and Titan: things standing on the ground (Blender). python3 pa_props.py [e0 .. t5]"""
from plants import *
from mats import stone
from PIL import Image
import tempfile; TMP=tempfile.mkdtemp()
def shot(name,wid,hei,px,up=(.95,.85,.80),mid=(.75,.62,.55),low=(.24,.15,.11),sun=(1,.90,.74),st=.7,con=1.1,sat=1.06,gain=1.05):
    studio(up=up,mid=mid,low=low,strength=st); bl.sun((D(50),0,D(-40)),4.4,.06,sun); bl.sun((D(72),0,D(60)),.8,.5,(1,.75,.6)); w=max(wid,hei); W,H=(px,int(px*hei/wid)) if wid>=hei else (int(px*wid/hei),px)
    bl.ortho(w,rot=(D(86),0,0),loc=(0,-50*math.cos(D(4)),hei/2-.06*w+50*math.sin(D(4)))); f=TMP+'/'+name+'.png'; bl.render(f,W,H); im=grade(Image.open(f),con,sat,50,gain); a=np.asarray(im.getchannel('A')); ys,xs=np.where(a>20); im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); im.save(OUT+name+'.png'); print('PROP',name,im.size,flush=True)
TT=dict(up=(1.,.88,.66),mid=(.85,.66,.42),low=(.26,.17,.09),sun=(1,.88,.68))
def rk(name,a,b,rough=.9,sc=2.2,bump=.6,top=None,emit=None,bands=None):
    """rock: two tones, light dust or frost on faces that look up, glowing cracks"""
    g=N(name); p=g.obj(); f=g.noise(sc,9,.68,p); c=g.mix(g.ramp(f,.33,.68),L(a),L(b))
    if bands: z=g.n('SeparateXYZ',2,i0=p); w=g.ma('ADD',g.ma('MULTIPLY',z,bands[1]),g.ma('MULTIPLY',g.noise(.8,3,.5,p),.9)); s=g.ma('PINGPONG',w,1.); c=g.mix(g.ramp(s,.35,.65),c,L(bands[0]))
    if top: up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); c=g.mix(g.ramp(g.ma('ADD',up,g.ma('MULTIPLY',g.ma('SUBTRACT',g.noise(2.4,5,.6,p),.5),1.2)),.45,.75),c,L(top))
    g.bs(Base_Color=c,Roughness=rough); g.bump(f,bump,.2)
    if emit: v=g.n('TexVoronoi',_p=dict(feature='DISTANCE_TO_EDGE'),Vector=g.n('VectorMath',0,_p=dict(operation='ADD'),i0=p,i1=g.n('VectorMath',0,_p=dict(operation='SCALE'),i0=g.n('TexNoise',1,Scale=2.,Detail=4.),Scale=.35)),Scale=emit); k=g.ma('MULTIPLY',g.ma('SUBTRACT',1.,g.ramp(v,.012,.05)),g.ramp(g.noise(.9,2,.5,p),.42,.55)); g.bs(Emission_Color=g.mix(k,(.8,.06,.004),(1.,.36,.05)),Emission_Strength=g.ma('MULTIPLY',k,2.2))
    return g.m
def L(h): return lin(h)
def bld(seed,mt,s,loc,flat=1.,ang=.6,rot=None):
    o=stone(seed,mt,.9,ang,5); o.scale=(s,s*.9,s*flat); o.location=loc; o.rotation_euler=rot or (0,0,seed*1.3); return o
def rubble(mt,n,x,seed,s=(.08,.25),y=(-1.4,.4)):
    r=np.random.default_rng(seed); ps=[stone(seed+i,mt,.8,.6,3) for i in range(3)]
    for _ in range(n): q=r.uniform(*s); inst(ps[r.integers(3)],(r.normal(0,x*.45),r.uniform(*y),q*.3),(r.random(),r.random(),r.random()*6),(q,q,q*.8))
def lathed(prof,mt,seed,amp=.18,fr=.7,seg=90,rows=90,lean=(0,0)):
    """weathered pillar: radius profile [(z,r)] with erosion noise"""
    from mathutils import noise as mn
    p=np.array(prof,float); z=np.linspace(p[0,0],p[-1,0],rows); rr=np.interp(z,p[:,0],p[:,1]); th=np.linspace(0,2*np.pi,seg,endpoint=False); v=[]
    for a,b in zip(z,rr):
        for t in th: n=mn.fractal(Vector((math.cos(t)*b*fr+seed*3,math.sin(t)*b*fr,a*fr*1.5)),.8,2.1,5); q=b*(1+amp*n); k=(a/p[-1,0])**1.5; v.append((q*math.cos(t)+lean[0]*k,q*math.sin(t)+lean[1]*k,a))
    return mesh('lt',v,gridf(rows,seg,True)[:,::-1],mt)
# ---------- Ember ----------
def e0(): # charred tree
    r=np.random.default_rng(5); g=N('char'); p=g.obj(); f=g.noise(2.,8,.7,g.n('Mapping',Vector=p,Scale=(2.,2.,.4))); g.bs(Base_Color=g.mix(g.ramp(f,.35,.7),(.012,.010,.010),(.12,.085,.075)),Roughness=.85,Emission_Color=(1.,.18,.02),Emission_Strength=g.ma('MULTIPLY',g.ramp(f,.70,.76),1.2)); g.bump(f,.9,.12)
    def br(p,d,l,rad,lev):
        pts=[p]; q=np.array(p,float); d=np.array(d,float)
        for k in range(7): d+=r.normal(0,.16,3); d[2]+=.02; d/=np.linalg.norm(d); q=q+d*l/7; pts.append(tuple(q))
        tube(pts,rad,rad*(.5 if lev else .15),g.m)
        if lev:
            for k in range(r.integers(2,4)): a=r.random()*6.283; e=d*.55+np.array([math.cos(a),math.sin(a)*.6,r.uniform(.1,.6)]); br(pts[r.integers(3,8)],e/np.linalg.norm(e),l*r.uniform(.5,.75),rad*.5,lev-1)
    br((0,0,-.3),(.12,0,1),4.6,.34,3); m=rk('a','#2e2627','#5a4b48'); rubble(m,34,1.3,3,(.07,.2)); shot('ember_prop_0',8,8.6,420)
def e1(): # basalt columns
    r=np.random.default_rng(3); m=rk('bas','#2b2628','#6a5a55',.8,1.6,.5,top='#8a7468')
    for i in range(-5,6):
        for j in range(-2,3):
            x=i*.62+(j%2)*.31; y=j*.54; h=max(.35,3.9*math.exp(-((x-.3)/1.5)**2)*(1-.10*abs(j))+r.normal(0,.35))
            if abs(x)>2.9-.3*abs(j): continue
            bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.355,depth=h+.6,location=(x,y,h/2-.3),rotation=(r.normal(0,.012),r.normal(0,.012)+x*.03,D(30))); o=bpy.context.object; o.data.materials.append(m); b=o.modifiers.new('b','BEVEL'); b.width=.035; b.segments=2
    rubble(m,26,2.7,6,(.1,.32)); shot('ember_prop_1',7.4,5.4,380)
def e2(): # cracked lava boulders
    m=rk('lb','#241d1f','#5a4742',.85,2.,.7,emit=1.15); bld(3,m,1.6,(-.3,0,.8),.85); bld(6,m,.95,(1.7,-.3,.45),.85); n=rk('lr','#2b2325','#5b4a46'); bld(8,n,.55,(-2.,-.5,.25),.8); rubble(n,26,2.2,4,(.08,.24)); shot('ember_prop_2',6.4,3.6,340)
def e3(): # red rock arch / hoodoo
    m=rk('red','#8a3b24','#c4714a',.95,1.6,.7,bands=('#a34d30',1.6)); lathed([(-.2,1.25),(.5,1.0),(1.6,.62),(2.6,.55),(3.1,.72),(3.5,.98),(3.95,.92),(4.3,.45),(4.4,.05)],m,2,.22,.8,lean=(.25,0)); lathed([(-.2,.9),(.4,.65),(1.2,.42),(1.7,.50),(2.05,.62),(2.35,.4),(2.45,.05)],m,5,.22,.9,lean=(-.1,0)).location=(1.9,.3,0); rubble(m,40,2.0,7,(.08,.28)); shot('ember_prop_3',6.,5.2,380)
def e4(): # fumarole: small spatter cone with a hot throat
    m=rk('sp','#2a2122','#6a4c42',.9,1.8,.9,top='#7d5f4e'); lathed([(-.2,2.0),(.3,1.6),(1.0,.95),(1.7,.58),(2.1,.55),(2.12,.36),(1.7,.3)][:5]+[(2.18,.42)],m,4,.24,1.); g=N('hot'); g.bs(Base_Color=(.2,.02,0),Emission_Color=(1.,.30,.04),Emission_Strength=3.); bpy.ops.mesh.primitive_uv_sphere_add(radius=.42,location=(0,0,2.12)); o=bpy.context.object; o.scale=(1,1,.25); o.data.materials.append(g.m)
    r=np.random.default_rng(2)
    for a in(): tube([(math.cos(a)*q,math.sin(a)*q,z) for q,z in((.50,2.12),(.68,1.75),(1.0,1.15),(1.45,.62),(1.95,.2))],.10,.05,g.m)
    rubble(m,30,2.4,9,(.08,.3)); shot('ember_prop_4',5.6,3.,340)
def e5(): # obsidian shards
    g=N('obs'); f=g.noise(1.4,4,.5,g.obj()); g.bs(Base_Color=g.mix(f,(.012,.010,.016),(.05,.035,.055)),Roughness=.12,Coat_Weight=.5); r=np.random.default_rng(4)
    for k in range(9):
        a=(k-4)*.16+r.normal(0,.05); h=r.uniform(1.6,3.3)*(1-.10*abs(k-4)); w=r.uniform(.26,.44); v=[]
        for z,q in((-.4,.8),(h*.35,1.),(h*.75,.6),(h,.02)): v+=[(q*w*math.cos(t*1.2566+k),q*w*.7*math.sin(t*1.2566+k),z) for t in range(5)]
        o=mesh('sh',v,gridf(4,5,True)[:,::-1],g.m,False); o.location=((k-4)*.30,r.uniform(-.5,.5),0); o.rotation_euler=(r.normal(0,.12),a*1.3,0); b=o.modifiers.new('b','BEVEL'); b.width=.02
    m=rk('ob','#2c2426','#584642'); rubble(m,34,1.7,5,(.08,.3)); shot('ember_prop_5',4.8,3.8,320)
# ---------- Titan ----------
def t0(): # wind-carved tholin pillars
    m=rk('th','#8a5626','#cf9850',.95,1.5,.6,bands=('#a86c34',2.)); lathed([(-.2,1.1),(.4,.75),(1.2,.44),(1.9,.40),(2.4,.75),(2.8,1.15),(3.15,1.2),(3.45,.8),(3.6,.05)],m,3,.2,.8,lean=(.35,0)); lathed([(-.2,.8),(.3,.5),(.9,.3),(1.25,.5),(1.5,.7),(1.75,.5),(1.85,.05)],m,8,.2,.9,lean=(.2,0)).location=(-1.9,.2,0); rubble(m,30,2.2,3,(.07,.24)); shot('titan_prop_0',6,4.3,360,**TT)
def icemat(name='ice',dust='#c08c54'):
    g=N(name); p=g.obj(); f=g.noise(1.3,7,.6,p); c=g.mix(g.ramp(f,.35,.65),L('#86a6b4'),L('#e4eef0')); up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); c=g.mix(g.ma('MULTIPLY',g.ramp(g.ma('ADD',up,g.ma('MULTIPLY',g.ma('SUBTRACT',g.noise(1.8,5,.6,p),.5),1.4)),.55,.85),.75),c,L(dust)); g.bs(Base_Color=c,Roughness=.28,Subsurface_Weight=.25,Subsurface_Scale=.4); g.b.inputs['Subsurface Radius'].default_value=(.3,.6,.8); g.bump(f,.35,.15); return g.m
def spikes(m,spec,seed):
    r=np.random.default_rng(seed)
    for x,y,h,w,ln in spec:
        n=6; v=[]; ph=r.random()*6
        for z,q in((-.4,1.05),(h*.3,.92),(h*.62,.62),(h*.86,.30),(h,.02)): v+=[(q*w*math.cos(t*2*math.pi/n+ph)*(1+r.normal(0,.10)),q*w*math.sin(t*2*math.pi/n+ph),z*(1+r.normal(0,.02))) for t in range(n)]
        o=mesh('sp',v,gridf(5,n,True)[:,::-1],m,False); o.location=(x,y,0); o.rotation_euler=(r.normal(0,.06),ln,0); b=o.modifiers.new('b','BEVEL'); b.width=.05; b.segments=2
def t1(): # ice spires
    m=icemat(); spikes(m,[(0,0,4.6,.72,.05),(-1.0,.1,3.2,.58,-.16),(1.05,-.1,3.4,.60,.20),(-1.85,-.2,1.9,.45,-.30),(1.95,.1,1.9,.45,.34),(.45,-.7,1.7,.42,.10),(-.6,-.7,1.3,.38,-.12)],3); rubble(m,34,2.3,4,(.08,.3)); shot('titan_prop_1',6.4,5.1,380,**TT)
def t2(): # ice boulders half under orange dust
    m=icemat(dust='#b87c40'); bld(4,m,1.45,(-.4,0,.6),.8); bld(7,m,.9,(1.5,-.3,.35),.8); bld(9,m,.5,(-2.0,-.5,.2),.8); rubble(m,24,2.3,5,(.08,.22)); shot('titan_prop_2',6.4,3.2,330,**TT)
def t3(): # tar seep: black glossy mound with bubbles
    g=N('tar'); f=g.noise(1.2,4,.5,g.obj()); g.bs(Base_Color=g.mix(f,(.010,.007,.006),(.035,.022,.014)),Roughness=.10,Coat_Weight=.6); g.bump(g.noise(2.,3,.5,g.obj()),.25,.2); lathed([(-.2,2.3),(.12,2.0),(.45,1.3),(.72,.8),(.85,.35),(.88,.05)],g.m,6,.25,.8); r=np.random.default_rng(2)
    for x,z,q in((-.35,.78,.42),(.45,.72,.30),(1.2,.36,.24),(-1.25,.40,.28),(.08,.95,.18)): bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=q,location=(x,-.55,z)); bpy.context.object.data.materials.append(g.m); bpy.ops.object.shade_smooth()
    m=rk('tr','#4a382c','#8a6a4a'); rubble(m,26,2.8,8,(.08,.26)); shot('titan_prop_3',5.8,1.9,320,**TT)
def t4(): # cryo vent: frosted chimney
    m=rk('cv','#4e3f38','#8f7862',.9,1.8,.8,top='#e6eeee'); lathed([(-.2,1.7),(.4,1.25),(1.3,.78),(2.3,.55),(2.9,.60),(3.05,.45)],m,9,.24,.9,lean=(.2,0)); lathed([(-.2,.9),(.3,.65),(.9,.42),(1.35,.44),(1.45,.3)],m,4,.24,1.).location=(1.7,-.2,0); w=icemat('fr','#e8dcc8'); bpy.ops.mesh.primitive_uv_sphere_add(radius=.44,location=(.2,0,3.02)); o=bpy.context.object; o.scale=(1,1,.3); o.data.materials.append(w); rubble(w,30,2.2,2,(.08,.26)); shot('titan_prop_4',5.6,3.9,350,**TT)
def t5(): # old lander, long dead, half buried
    me=bl.mat('mt',(.42,.38,.33),.45,.7); fo=N('foil'); f=fo.noise(3.,6,.6,fo.obj()); fo.bs(Base_Color=fo.mix(f,(.55,.30,.08),(.85,.58,.22)),Metallic=.85,Roughness=.38); fo.bump(f,.6,.1); fo=fo.m; dk=bl.mat('dk',(.03,.028,.025),.5); du=rk('du','#8a5a2a','#c08a48')
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=1.25,depth=.85,location=(0,0,1.35)); o=bpy.context.object; o.data.materials.append(fo); b=o.modifiers.new('b','BEVEL'); b.width=.06; bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=1.32,depth=.12,location=(0,0,1.82)); bpy.context.object.data.materials.append(me); bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.62,depth=.5,location=(-.2,0,2.08)); bpy.context.object.data.materials.append(me)
    bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=.5,radius2=.28,depth=.5,location=(0,0,.75)); bpy.context.object.data.materials.append(dk)
    for a in(-2.6,-.55,.9,2.2): c,s=math.cos(a),math.sin(a); tube([(c*1.1,s*1.1,1.55),(c*2.1,s*1.6,.12)],.07,.07,me); tube([(c*1.05,s*1.05,1.0),(c*2.05,s*1.55,.2)],.045,.045,me); bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.34,depth=.1,location=(c*2.12,s*1.62,.06)); bpy.context.object.data.materials.append(me)
    tube([(.55,0,1.9),(.75,0,3.5)],.045,.03,me); n=24; v=[(math.cos(t)*q*.75,0,math.sin(t)*q*.75) for q in(0.02,.35,.7,1.) for t in np.linspace(0,6.2832,n,endpoint=False)]; v=[(x,-.35*((x*x+z*z)/.56),z) for x,_,z in v]; o=mesh('dish',v,gridf(4,n,True),me); o.location=(.72,-.1,3.45); o.rotation_euler=(D(18),0,D(-24)); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.04
    box('pan',(1.5,.06,.8),(-1.75,-.2,2.15),(D(20),D(-24),0),bl.mat('pn',(.03,.05,.10),.2,.3),.02); tube([(-.9,-.1,1.85),(-1.5,-.2,2.1)],.05,.05,me); bpy.context.scene.objects
    for o in list(bpy.context.scene.objects): o.rotation_mode='XYZ'
    p=bpy.data.objects.new('p',None); bpy.context.collection.objects.link(p); [setattr(o,'parent',p) for o in list(bpy.context.scene.objects) if o is not p]; p.rotation_euler=(0,D(7),0); p.location=(0,0,-.12); bld(3,du,1.5,(1.8,.4,-.35),.55); bld(5,du,1.1,(-2.3,-.2,-.35),.5); rubble(du,40,2.6,6,(.06,.2)); shot('titan_prop_5',6.6,4.8,380,**TT)
if __name__=='__main__':
    for n in sys.argv[1:] or [a+str(i) for a in 'et' for i in range(6)]:
        bl.reset(32)
        try: globals()[n]()
        except Exception: import traceback; traceback.print_exc()
