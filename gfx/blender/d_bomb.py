"""Bomber: rounded charcoal mining blaster, belt of red charge canisters, red blinking lamp, stubby button bit.
Also holds the small part helpers that d_twin.py and d_split.py import by name."""
from d_std import *
STARTS=4
def worn(name,col,dark,rough=.36,wear=.8,hazard=0):
    """painted worn steel as in d_std.mats(), any colour; hazard=n gives n yellow/black slanted stripes round the hull"""
    g=N(name); p=g.obj(); big=g.noise(.16,5,.65,p); fine=g.noise(1.1,6,.7,p); scr=g.noise(.9,5,.75,g.n('Mapping',Vector=p,Scale=(.18,1.6,1.6)))
    c=g.mix(g.ramp(big,.35,.7),col,dark)
    if hazard:
        s=g.n('SeparateXYZ',i0=p); ang=g.ma('ARCTAN2',s.node.outputs[2],g.ma('MULTIPLY',s.node.outputs[1],-1.))
        f=g.ma('FRACT',g.ma('ADD',g.ma('MULTIPLY',s.node.outputs[0],.085),g.ma('MULTIPLY',ang,hazard/6.28318))); c=g.mix(g.ma('GREATER_THAN',f,.5),c,(.012,.012,.014))
    ed=g.edge(.7); m=g.ramp(g.ma('ADD',g.ma('MULTIPLY',ed,9.*wear),g.ma('MULTIPLY',g.ma('SUBTRACT',fine,.475),3.6*wear)),.42,.56)
    m=g.ma('MAXIMUM',m,g.ma('MULTIPLY',g.ramp(scr,.60,.63),.75*wear),clamp=True)
    dirt=g.ramp(g.n('AmbientOcclusion',1,_p=dict(samples=6),Distance=3.),.25,.85)
    c=g.mix(m,c,(.50,.48,.46)); c=g.mix(g.ma('MULTIPLY',g.ma('SUBTRACT',1.,dirt),.8),c,(.03,.02,.014))
    g.bs(Base_Color=c,Metallic=g.ma('MULTIPLY',m,.9),Roughness=g.ma('ADD',rough,g.ma('MULTIPLY',fine,.15)),Coat_Weight=.35,Coat_Roughness=.18); g.bump(g.ma('SUBTRACT',g.ma('MULTIPLY',fine,.4),m),.25,.15); return g.m
def glow(name,col,em,strength):
    g=N(name); g.bs(Base_Color=col,Roughness=.08,Coat_Weight=1.,Emission_Color=em,Emission_Strength=strength); return g.m
def setglow(m,v): next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=v
def empty(name,loc=(0,0,0),parent=None):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e); e.location=loc; e.parent=parent; return e
def turned(name,prof,mt,loc=(0,0,0),parent=None,seg=40):
    """lathe with its own axis through loc"""
    o=lathe(name,prof,mt,seg); o.location=loc; o.parent=parent; return o
def loft(name,prof,mt,ex=3.,seg=128):
    """profile [(x,ry,rz)]: rounded-box cross sections (superellipse, exponent ex)"""
    p=np.array(prof,float); th=np.linspace(0,2*np.pi,seg,endpoint=False); c,s=np.cos(th),np.sin(th)
    cy=np.sign(c)*abs(c)**(2/ex); cz=np.sign(s)*abs(s)**(2/ex)
    v=np.stack([np.repeat(p[:,0:1],seg,1),p[:,1:2]*cy,p[:,2:3]*cz],-1).reshape(-1,3)
    o=mesh(name,v,gridf(len(p),seg,True)[:,::-1],mt); o.data.set_sharp_from_angle(angle=D(28)); return o
def ball(name,mt,seg=32):
    """unit sphere kept out of sight, to be placed with inst()"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1,location=(0,0,900)); o=bpy.context.object; o.name=name; o.data.materials.append(mt); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); return o
def rod(name,a,b,r,mt,parent=None,seg=20,bev=.25):
    a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=(b-a).length,location=(a+b)/2,rotation=(b-a).to_track_quat('Z','Y').to_euler()); o=bpy.context.object; o.name=name; o.data.materials.append(mt)
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=.6)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2
    o.parent=parent; return o
def boltring(b,x,r,n,s,off=0):
    for k in range(n): a=2*math.pi*(k+off)/n; inst(b,(x,-r*math.cos(a),r*math.sin(a)),(0,0,0),s)
def auger(name,x0,x1,rf,mt,parent,starts=2,turn=2.3,core=(.66,.52),hand=1,nx=360,nt=180,ex=.92):
    """cutter like the standard one; hand=-1 mirrors it (for a bit that turns the other way)"""
    x=np.linspace(x0,x1,nx); th=np.linspace(0,2*np.pi,nt,endpoint=False); X,T=np.meshgrid(x,th,indexing='ij'); tt=(X-x0)/(x1-x0)
    ph=(starts*(hand*T/(2*np.pi)-turn*tt**ex))%1.; prof=np.where(ph<.62,(ph/.62)**1.7,np.clip(1-(ph-.70)/.10,0,1)); prof=np.where((ph>=.62)&(ph<.70),1,prof)
    co=core[0]+(core[1]-core[0])*tt; R=rf(tt)*(co+(1-co)*prof); v=np.stack([X,-R*np.cos(T),R*np.sin(T)],-1).reshape(-1,3)
    o=mesh(name,v,gridf(nx,nt,True),mt); attr(o,'h',prof.ravel()); o.data.set_sharp_from_angle(angle=D(40)); o.parent=parent
    def at(q,s): a=hand*2*math.pi*(turn*q**ex+(s+.67)/starts); return Vector((x0+q*(x1-x0),0,0)),Vector((0,-math.cos(a),math.sin(a))),float(rf(np.float64(q)))
    return o,at
def teeth(at,mt,parent,starts,n,size,q0=.04,q1=.92):
    bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=1.35,radius2=.6,depth=2.3,location=(0,0,900)); t=bpy.context.object; t.data.materials.append(mt)
    for s in range(starts):
        for k in range(n):
            q=q0+(q1-q0)*k/n; c,rad,r=at(q,s); d=(rad+Vector((.75,0,0))).normalized(); inst(t,c+rad*(r-.2*size),d.to_track_quat('Z','Y').to_euler(),size*(1.05-.5*q),parent)
def tip(x,r,l,mt,parent):
    bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=r,radius2=.1,depth=l,location=(x,0,0),rotation=(0,math.pi/2,0)); c=bpy.context.object; c.data.materials.append(mt); c.parent=parent
def adopt(before):
    """all new loose parts under one hull empty"""
    new=[o for o in bpy.data.objects if o not in before and o.parent is None]; H=empty('H')
    for o in new: o.parent=H
    return H
LAMP=None
def build():
    global LAMP
    M=mats(); before=set(bpy.data.objects)
    coal=worn('coal',(.105,.115,.135),(.06,.066,.08),.34,.6); yel=worn('yel',(1.,.56,.01),(.85,.42,.01)); haz=worn('haz2',(1.,.56,.01),(.88,.44,.01),hazard=12); red=worn('red',(.80,.028,.014),(.55,.016,.01),.32,.55)
    LAMP=glow('lamp',(.20,.004,.002),(1.,.012,.004),1.)
    lathe('nozz',[(-36,6),(-39,6.6),(-41,8),(-43.5,10),(-45.6,11),(-46.2,10.8),(-46,9.9),(-43.4,8.7),(-40,5.6),(-39,.01)],M['nozzle'])
    lathe('tailring',[(-38.6,6),(-38.6,8.6),(-37.8,9.3),(-35.6,9.3),(-35,8.6),(-35,6)],M['steel'])
    q=np.linspace(0,1,14)
    lathe('aft',[(-36,.01),(-36,8)]+[(-36+15*a,8+7.6*math.sin(a*math.pi/2)**.9) for a in q]+[(-15.8,15.7),(-15.2,15.2),(-15.2,9)],coal)
    lathe('aftband',[(-26,13),(-26,14.6),(-25.5,15.2),(-21.5,16.1),(-20.9,15.8),(-20.9,14)],haz)
    lathe('core',[(-16,10),(5,10)],M['dark'])
    lathe('fore',[(4.2,9),(4.2,15.2),(4.8,15.8),(6,15.9),(12,15.8)]+[(12+8*a,15.8-2.6*a**2) for a in q[1:]]+[(20.2,9)],coal)
    lathe('foreband',[(6.4,14),(6.4,16.2),(6.8,16.5),(12.4,16.4),(12.8,16.1),(12.8,14)],haz)
    lathe('collar',[(19.4,10),(19.4,13.9),(20,14.5),(22,14.5),(22.6,13.9),(22.8,9),(22.8,.01)],M['steel'])
    n=10   # charge canisters
    for k in range(n):
        a=2*math.pi*(k+.5)/n; c=(0,-12.3*math.cos(a),12.3*math.sin(a))
        turned('can',[(-14.4,.01),(-14.4,2.7),(-13.7,3.4),(2.6,3.4),(3.3,2.7),(3.3,.01)],red,c)
        for x in (-14.9,1.7): turned('cap',[(x,.01),(x,2.7),(x+.4,3.1),(x+.4,3.55),(x+1.9,3.55),(x+2.3,3.1),(x+2.3,.01)],M['steel'],c)
    for x in (-11.4,-1.6): lathe('strap',[(x,14),(x,15.9),(x+.4,16.2),(x+1.9,16.2),(x+2.3,15.9),(x+2.3,14)],yel)
    b=ball('bolt',M['bolt'],14); boltring(b,-18.2,15.6,20,.6); boltring(b,-31.5,11.9,12,.6); boltring(b,15.6,15.1,18,.6); boltring(b,21,14.4,18,.7,.5); boltring(b,-10.2,16.1,10,.55); boltring(b,-.4,16.1,10,.55)
    L=ball('lampball',LAMP)
    for y in (-1,1):   # side lamps in a caged steel socket
        rod('sock',(-5.4,y*11,0),(-5.4,y*15.6,0),5.6,M['dark'],seg=40,bev=.6); rod('sock2',(-5.4,y*15,0),(-5.4,y*16.1,0),4.7,M['steel'],seg=40,bev=.4); inst(L,(-5.4,y*15.7,0),(0,0,0),(3.7,1.9,3.7))
        for k in range(8): a=k*math.pi/4+.39; inst(b,(-5.4+4.9*math.cos(a),y*15.7,4.9*math.sin(a)),(0,0,0),.5)
    for z in (-1,1):   # beacons on the shoulder of the tail
        rod('bs',(-31,0,z*9),(-31,0,z*13.4),2.9,M['steel'],seg=28); inst(L,(-31,0,z*13.4),(0,0,0),(2.2,2.2,3.2))
    H=adopt(before); B=empty('B')
    rf=lambda t:14.3*np.clip(1-np.clip(t,0,1)**1.7,0,1)**.62+.9*(1-np.clip(t,0,1))+.2
    o,at=auger('head',22.6,45.4,rf,M['bit'],B,4,.34,(.80,.74))
    bt=ball('button',M['carbide'],20)
    for s in range(4):
        for k in range(7): q=.05+k*.13; c,rad,r=at(q,s); inst(bt,c+rad*(r-.1),(0,0,0),1.7-.5*q,B)
        for k in range(4): q=.1+k*.19; c,rad,r=at(q,s-.42); inst(bt,c+rad*r*.85,(0,0,0),1.2,B)
    inst(bt,(44.6,0,0),(0,0,0),(1.8,2.4,2.4),B)
    return H,B
def anim(t): setglow(LAMP,.12+2.6*max(0,math.cos(2*math.pi*(t-.08)))**1.3)
