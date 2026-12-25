"""Magnet: red horseshoe magnet with silver poles round a copper-wound core, blunt button bit."""
from d_std import *
from d_scan import worn,glow,smooth,cyl,ball,boltkit,group,surf
STARTS=3
def horseshoe(M,b):
    """rounded bar bent to a U in the XZ plane, open forwards"""
    zc,xc,w,d=12.9,-19.,3.8,6.; sec=[]
    for (u,v) in ((1,1),(-1,1),(-1,-1),(1,-1)):
        c=1.3; a0={(1,1):0,(-1,1):90,(-1,-1):180,(1,-1):270}[(u,v)]
        for k in range(6): a=D(a0+18*k); sec.append((u*(w-c)+c*math.cos(a),v*(d-c)+c*math.sin(a)))
    def part(name,pts,mt):
        v=[]; n=len(sec)
        for (px,pz,nx,nz) in pts: v+=[(px+nx*u,q,pz+nz*u) for u,q in sec]
        o=mesh(name,v,gridf(len(pts),n,True),mt); m=o.data; bm=__import__('bmesh').new(); bm.from_mesh(m); bm.verts.ensure_lookup_table()
        for e in (0,len(pts)-1): bm.faces.new([bm.verts[e*n+i] for i in range(n)])
        __import__('bmesh').ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(m); bm.free(); smooth(o,.5); q=o.modifiers.new('b','BEVEL'); q.width=.45; q.segments=2; q.limit_method='ANGLE'; q.angle_limit=.9; return o
    arc=[(xc+zc*math.cos(a),zc*math.sin(a),math.cos(a),math.sin(a)) for a in np.linspace(math.pi/2,1.5*math.pi,48)]
    part('u',[(1.5,zc,0,1)]+arc+[(1.5,-zc,0,-1)],M['red'])
    for s in (1,-1):
        part('pole',[(2.2,s*zc,0,s),(12.2,s*zc,0,s)],M['pole'])
        box('clamp',(1.8,13,8.6),(1.6,0,s*zc),(0,0,0),M['dark'],.5)
        box('cl2',(3.4,13,8.6),(-17,0,s*zc),(0,0,0),M['dark'],.6)
        for q in (1,-1):
            for z in (-2.3,2.3): inst(b,(-17,-q*6.5,s*zc+z),(0,0,0),.75)
def build():
    M=mats(); worn(M,'red',(.86,.022,.018),(.62,.012,.012)); g=N('pole'); f=g.noise(.7,6,.7,g.obj()); g.bs(Base_Color=g.mix(g.ramp(f,.35,.7),(.93,.94,.97),(.72,.73,.77)),Metallic=.85,Roughness=.3); g.bump(f,.1,.2); M['pole']=g.m
    g=N('copper'); f=g.noise(.5,5,.7,g.obj()); ao=g.n('AmbientOcclusion',1,_p=dict(samples=6),Distance=1.2); g.bs(Base_Color=g.mix(g.ramp(ao,.3,.9),(.20,.045,.012),g.mix(g.ramp(f,.35,.7),(1.,.40,.13),(.85,.27,.08))),Metallic=.9,Roughness=.27); M['copper']=g.m
    glow(M,'blue',(.0,.16,.9),(.10,.55,1.),1.1); be=set(bpy.data.objects); b,ring=boltkit(M); horseshoe(M,b)
    lathe('nozz',[(-34,7),(-38,7.4),(-41,8.6),(-46,11.6),(-46.3,11.2),(-46,10.4),(-41,6.6),(-40,.01)],M['nozzle'])
    lathe('neck',[(-41,.01),(-41,9),(-40.4,9.8),(-38.4,9.8),(-37.9,9.2),(-37.8,8),(-30,8)],M['dark']); ring(-39.4,9.8,12,.5)
    lathe('core',[(-31,7),(-24,8.4),(-18,8.8),(-17.9,10.2),(-17.4,10.9),(-15.2,10.9),(-14.6,10.2),(-14.6,8)],M['dark'])
    # copper windings
    pr=[(-14.7,8.)]
    for i in range(9):
        for a in np.linspace(math.pi,0,9): pr.append((-13.5+i*1.95+.97*math.cos(a),10.9+.97*math.sin(a)))
    lathe('wind',pr+[(3.2,8)],M['copper'],128,False)
    lathe('fl',[(2.9,8),(2.9,10.9),(3.5,11.6),(5.6,11.6),(6.2,11),(6.3,8.4),(12.4,8.2),(12.6,.01)],M['steel']); ring(4.5,11.4,16,.55,.5)
    for s in (1,-1): # terminal box and cable on both sides
        box('term',(8.5,3.4,6.5),(-5.7,-s*11.7,0),(0,0,0),M['dark'],.7); ball(2.1,(-5.7,-s*13.3,0),M['blue'],(1,.5,1)); cyl(2.7,(-5.7,-s*13,0),(-5.7,-s*13.7,0),M['steel'],.2)
        for z in (-3.6,3.6): cyl(1.,(-30,-s*7.6,z),(-16,-s*9.4,z),M['copper'],.2)
        for x in (-8.9,-2.5):
            for z in (-2.3,2.3): inst(b,(x,-s*13.4,z),(0,0,0),.45)
        ball(1.5,(-28,-s*6,12.4),M['blue'],(1,.5,1)); ball(1.5,(-28,-s*6,-12.4),M['blue'],(1,.5,1))
    H=group('H',be); be=set(bpy.data.objects); X0,X1,TW=13.2,44.5,.62
    env=lambda t:15.3*(1-np.clip(t,0,1)**2.1)**.62+.05
    def fn(X,T,t):
        ph=(3*(T/(2*np.pi)-TW*t))%1.; d=np.abs(ph-.5); p=np.clip((d-.09)/.09,0,1); p=p*p*(3-2*p); q=np.clip(t/.05,0,1); return env(t)*(.68+.32*p)*(.86+.14*q),p*.8
    surf('head',X0,X1,fn,M['bit'],sharp=50); bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,radius=1,location=(0,0,900)); t0=bpy.context.object; t0.data.materials.append(M['carbide']); smooth(t0,3)
    for s in range(3):
        for (off,n) in ((-.23,6),(.02,6),(.25,6)):
            for k in range(n):
                t=.05+(k+(.5 if off>.1 or off<-.1 else 0))/6.4*.86; a=2*math.pi*(TW*t+(s+off)/3); r=float(env(t)); inst(t0,(X0+t*(X1-X0),-(r-.15)*math.cos(a),(r-.15)*math.sin(a)),(0,0,0),2.-.8*t)
    cyl(2.2,(43.2,0,0),(46.4,0,0),M['carbide'],0,.3,10); lathe('sh',[(12,.01),(12,8.8),(12.5,9.4),(12.6,11.6),(13,12.5),(13.6,12.5)],M['dark'])
    return H,group('B',be)
