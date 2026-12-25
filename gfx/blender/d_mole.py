"""Mole: teardrop hull in overlapping copper heat tiles, a digging paw on each flank, broad cutter disc with roller discs and a crown of curved claws."""
from d_heavy import *
from d_heavy import paint,glow,around,cyl,tube,plate,octa,ball,group
STARTS=3; CLAWS=6
HX=np.array([-41,-38,-34,-28,-20,-10,0,8,14,17.]); HR=np.array([7.2,9.2,11.3,13.4,14.9,15.6,15.4,14.6,13.6,13.])
def hullR(x):
    c=np.polyfit(HX,HR,5); return np.polyval(c,x)
def horn(pts,w,t,mt,side,n=40,m=20,h=None,name='horn'):
    """curved tapered claw along pts (bezier control points); w/t = half width/thickness at root, side = width direction"""
    P=[np.array(p,float) for p in pts]; u=np.linspace(0,1,n)[:,None]
    C=(1-u)**3*P[0]+3*u*(1-u)**2*P[1]+3*u*u*(1-u)*P[2]+u**3*P[3]; T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    S=np.array(side,float)[None]; S=S-(T*S).sum(1)[:,None]*T; S/=np.linalg.norm(S,axis=1)[:,None]; Nn=np.cross(T,S); a=np.linspace(0,2*np.pi,m,endpoint=False)
    k=(1-u**1.7)**.8+.035; co=np.sign(np.cos(a))*np.abs(np.cos(a))**.75; si=np.sin(a)
    V=C[:,None]+S[:,None]*(w*k*co)[...,None]+Nn[:,None]*(t*k*si)[...,None]; V=np.concatenate([np.repeat(C[:1],m,0)[None],V,np.repeat(C[-1:],m,0)[None]])
    o=mesh(name,V.reshape(-1,3),gridf(n+2,m,True),mt); attr(o,'h',np.repeat(np.r_[0,np.linspace(.45,1.05,n),1],m)); o.data.set_sharp_from_angle(angle=D(50)); return o
def tiles(M,names,rng):
    """overlapping curved scales; every front row covers the start of the row behind it"""
    rows=np.arange(5.5,-37,-5.6); out={n:([],[]) for n in names}; nu,nv=8,11
    for i,x1 in enumerate(rows):
        n=16 if x1>-31 else 12; L=8.2
        for k in range(n):
            c=2*np.pi*(k+.5*(i%2))/n; key=rng.choices(names,(5,3,2))[0]; u=np.linspace(0,1,nu)[:,None]; v=np.linspace(-1,1,nv)[None]
            x=x1-u*(L-2.9*np.abs(v)**2.4); x=np.maximum(x,-40.5); a=c+v*np.pi/n*.955*np.ones_like(u); lift=.15+1.0*u+rng.uniform(-.08,.12); top=hullR(x)+lift; bot=top-1.1
            def ring(g): return np.r_[g[0,:],g[1:,-1],g[-1,-2::-1],g[-2:0:-1,0]]
            def pt(r): return np.stack([x,-r*np.cos(a),r*np.sin(a)],-1)
            A,Bm=pt(top),pt(bot); V=np.concatenate([A.reshape(-1,3),Bm.reshape(-1,3)]); idx=np.arange(nu*nv).reshape(nu,nv); F=gridf(nu,nv)[:,::-1]; e=ring(idx); e2=np.roll(e,-1); W=np.stack([e,e2,e2+nu*nv,e+nu*nv],-1)
            vs,fs=out[key]; off=sum(len(q) for q in vs); vs.append(V); fs.append(np.concatenate([F,W])+off)
    for key,(vs,fs) in out.items():
        o=mesh('tiles',np.concatenate(vs),np.concatenate(fs),M[key]); o.data.set_sharp_from_angle(angle=D(40))
        import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
        m=o.modifiers.new('b','BEVEL'); m.width=.28; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=D(50)
def anim(t): pass
def build():
    M=mats(); before=set(bpy.data.objects); rng=random.Random(4)
    paint(M,'cop1',(.36,.115,.062),(.25,.075,.04),.48,.7,bare=(.85,.47,.32),metal=.35); paint(M,'cop2',(.52,.20,.12),(.38,.13,.075),.46,.7,bare=(.9,.55,.38),metal=.35); paint(M,'cop3',(.17,.058,.036),(.11,.036,.024),.5,.7,bare=(.7,.36,.24),metal=.3)
    paint(M,'brown',(.20,.085,.04),(.13,.052,.026),.45,.9); glow(M,'ember',(1.,.16,.01),1.6); glow(M,'lamp',(1.,.36,.03),1.)
    xs=np.linspace(-41,16.6,40); lathe('hull',[(-41,.01)]+[(float(x),float(hullR(x))) for x in xs]+[(16.6,.01)],M['brown'],sharp=False)
    tiles(M,['cop1','cop2','cop3'],rng)
    # front collar with bolts
    lathe('collar',[(5.2,13),(5.2,16.0),(5.8,16.5),(8.6,16.4),(9.2,15.9),(9.2,13)],M['steel']); lathe('neck',[(15.5,12),(15.5,14.6),(16,15),(17.6,15),(18,14.5),(18,9)],M['dark']); bolt=ball(1,M['bolt'])
    for k in range(20): a=2*math.pi*(k+.5)/20; inst(bolt,(7.2,-16.3*math.cos(a),16.3*math.sin(a)),(0,0,0),.65)
    for k in range(24): a=2*math.pi*k/24; around(box('rib',(6.4,1.2,1.7),(12.4,-13.9,0),(0,0,0),M['cop3'],.35),a)
    # digging paws: palm, wrist and four claws, one paw per flank
    for a in (0,math.pi):
        P=[cyl((-7.5,-15.6,0),(1,-16.,0),2.6,M['dark'],.6),ball(1,M['cop2'],(2.6,-15.4,0),(5.6,2.1,6.),40),cyl((-7.5,-16.2,0),(-7.5,-14,0),3.8,M['steel'],.5)]
        for z,sp in ((-4.3,-7.2),(-1.5,-2.5),(1.5,2.5),(4.3,7.2)): P.append(horn([(4.2,-15.8,z),(9,-17.8,z*1.15),(13,-17.2,sp*1.05),(17.4,-14.9,sp*1.02)],1.5,1.15,M['bit'],(0,0,1)))
        for z in (-4,0,4): P.append(inst(bolt,(1.2,-17.2+.035*z*z,z),(0,0,0),.6))
        for o in P: around(o,a)
        around(cyl((-20,-14.6,0),(-20,-17.0,0),4.4,M['steel'],.5,40),a); around(ball(1,M['lamp'],(-20,-16.7,0),(3.3,1.3,3.3),32),a)
        for k in range(8): q=k*math.pi/4+.39; around(inst(bolt,(-20+3.8*math.cos(q),-17.1,3.8*math.sin(q)),(0,0,0),.4),a)
    # tail: glowing cooling gaps and one stubby nozzle
    lathe('em',[(-42.6,.01),(-42.6,6.6),(-39.5,7.4),(-39,.01)],M['ember'])
    for x,r in ((-40.6,8.4),(-42.2,7.7)): lathe('fin',[(x-.45,5),(x-.45,r),(x,r+.3),(x+.45,r),(x+.45,5)],M['dark'])
    lathe('nozz',[(-42,5),(-43,6.2),(-46,8.4),(-46.4,8.1),(-46.2,7.4),(-43,4.8),(-42.8,.01)],M['nozzle'])
    H=group(before,'H')
    # broad cutter disc
    before=set(bpy.data.objects)|{H}
    def hd(o,v): attr(o,'h',np.full(len(o.data.vertices),v)); return o
    hd(lathe('disc',[(17.4,.01),(17.4,15.6),(18.2,16.4),(22.6,16.4),(23.6,15.8),(28,14.2),(32.4,11.6),(36.6,8.2),(39.6,4.6),(40.4,.01)],M['bit']),.12)
    lathe('rim',[(19,15.8),(19,16.5),(19.4,16.7),(21.4,16.7),(21.8,16.5),(21.8,15.8)],M['cop1'])
    wheel=lathe('wheel',[(-.95,.01),(-.95,2.6),(-.55,3.2),(-.12,4.),(.12,4.),(.55,3.2),(.95,2.6),(.95,.01)],M['bit'],48); attr(wheel,'h',np.full(len(wheel.data.vertices),1.)); wheel.location=(0,0,900)
    cb=ball(1,M['carbide']); n=CLAWS
    for k in range(n):
        a=2*math.pi*k/n; c,s=math.cos(a),math.sin(a)
        def P(x,r,off=0.): q=a+off; return (x,-r*math.cos(q),r*math.sin(q))
        horn([P(20.5,13.8),P(29,16.6,.03),P(37,17.0,.14),P(42.6,11.8,.34)],3.3,1.6,M['bit'],(0,s,c))
        # roller discs between the claws, rolling along the circle
        for r,x,o2,sc in ((13.2,32.8,.56,1.05),(6.4,39.8,.1 if k%2 else None,.9)):
            if o2 is None: continue
            q=a+o2*2*math.pi/n; rad=Vector((0,-math.cos(q),math.sin(q))); tl=D(48 if r>8 else 30); ax=(rad*math.cos(tl)-Vector((1,0,0))*math.sin(tl)).normalized()
            inst(wheel,Vector((x,0,0))+rad*r,ax.to_track_quat('X','Z').to_euler(),sc); b=box('sad',(3.2,3.,8.),Vector((x-1.6,0,0))+rad*(r-.8),(0,0,0),M['dark'],.5); b.rotation_euler=ax.to_track_quat('X','Z').to_euler()
        inst(cb,P(20.4,16.3,math.pi/n),(0,0,0),.95)
    hd(cyl((38,0,0),(44,0,0),2.4,M['bit'],.3,8,1.),1.); cyl((43.6,0,0),(46.2,0,0),1.2,M['carbide'],0,8,.2)
    return H,group(before,'B')
