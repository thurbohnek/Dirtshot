"""Scrap drill: dented oil drum and odd panels welded together, bent stove pipe, gas bottle, chain, headlamp and a lumpy patched bit that wobbles."""
from d_heavy import *
from d_heavy import paint,glow,around,cyl,tube,plate,octa,ball,group
STARTS=1
DENTS=[(-28,.15,5,.5,1.8),(-17,-.75,4,.35,1.3),(-24,2.4,6,.5,2.),(2,.6,4,.35,1.2),(-2,-1.0,4,.4,1.),(4,3.4,5,.5,1.7),(-32,-1.9,4,.6,1.5),(-20,4.0,5,.4,1.5)]
def R(x,a):
    """hull radius: narrow drum behind, wider mismatched section in front, dents everywhere"""
    x,a=np.broadcast_arrays(np.asarray(x,float),np.asarray(a,float)); r=np.interp(x,[-36,-13.2,-12.2,9,10],[11.3,11.6,14.1,14.6,14.]); 
    for c in (-28.5,-20.5): r=r+.75*np.exp(-((x-c)/.75)**2)
    for dx,da,sx,sa,d in DENTS: q=(a-da+np.pi)%(2*np.pi)-np.pi; r=r-d*np.exp(-((x-dx)/sx)**2-(q/sa)**2)
    return r+.13*np.sin(3*a+x*.4)+.1*np.sin(5*a-x*.7)
def P(x,a,up=0.): r=R(x,a)+up; return np.stack([np.broadcast_to(x,r.shape),-r*np.cos(a),r*np.sin(a)],-1)
def anim(t): pass
def bead(pts,mt,rng,r=.38,closed=True):
    """lumpy weld seam along a polyline"""
    p=np.array(pts,float); 
    if closed: p=np.r_[p,p[:1]]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; n=max(8,int(d[-1]/.32)); s=np.linspace(0,d[-1],n); c=np.stack([np.interp(s,d,p[:,i]) for i in range(3)],-1)
    T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; o=c*[0,1,1]; o/=np.linalg.norm(o,axis=1)[:,None]+1e-9; S=np.cross(T,o); m=8; a=np.linspace(0,2*np.pi,m,endpoint=False)
    w=r*(1+.17*np.where(np.arange(n)%3==0,1,-.4)+np.array([rng.uniform(-.15,.2) for _ in range(n)])); V=c[:,None]+w[:,None,None]*(S[:,None]*np.cos(a)[None,:,None]*1.25+o[:,None]*np.sin(a)[None,:,None]*.85)
    return mesh('bead',V.reshape(-1,3),gridf(n,m,True),mt)
def patch(M,x0,x1,a0,a1,mt,rng,up=.55,skew=0.,bolts=0,bolt=None,weld=True):
    """curved sheet that follows the dented hull, with thickness and a weld round it"""
    nu,nv=26,26; u=np.linspace(0,1,nu)[:,None]; v=np.linspace(0,1,nv)[None]; x=x0+(x1-x0)*u+skew*(v-.5); a=a0+(a1-a0)*v+.05*skew*(u-.5)
    A=P(x,a,up); C=P(x,a,-.6); idx=np.arange(nu*nv).reshape(nu,nv); e=np.r_[idx[0,:],idx[1:,-1],idx[-1,-2::-1],idx[-2:0:-1,0]]; e2=np.roll(e,-1); q=nu*nv
    o=mesh('patch',np.concatenate([A.reshape(-1,3),C.reshape(-1,3)]),np.concatenate([gridf(nu,nv)[:,::-1],np.stack([e,e2,e2+q,e+q],-1)]),mt)
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); o.data.set_sharp_from_angle(angle=D(40))
    if weld: bead(P(x,a,.3).reshape(-1,3)[e],M['weld'],rng)
    if bolts:
        for uu in (.12,.88):
            for vv in np.linspace(.12,.88,bolts): xx=x0+(x1-x0)*uu+skew*(vv-.5); inst(bolt,P(xx,a0+(a1-a0)*vv,up+.1),(0,0,0),rng.uniform(.55,.85))
    return o
def chain(M,pts,n):
    p=np.array(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; s=np.linspace(0,d[-1],n+1); c=np.stack([np.interp(s,d,p[:,i]) for i in range(3)],-1); L=d[-1]/n
    bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.3,major_segments=20,minor_segments=8,location=(0,0,900)); t=bpy.context.object; t.data.materials.append(M['steel']); t.data.polygons.foreach_set('use_smooth',[True]*len(t.data.polygons))
    for i in range(n):
        q=(c[i]+c[i+1])/2; dr=Vector(c[i+1]-c[i]); ro=dr.to_track_quat('X','Y').to_matrix().to_4x4()@Matrix.Rotation(math.pi/2*(i%2)+.5,4,'X'); inst(t,q,ro.to_euler(),(L*.78,L*.5,L*.62))
def build():
    M=mats(); before=set(bpy.data.objects); rng=random.Random(11)
    paint(M,'teal',(.06,.30,.31),(.04,.20,.215),.5,1.1,.32); paint(M,'cream',(.60,.52,.35),(.45,.38,.24),.5,1.1,.35); paint(M,'red',(.42,.055,.035),(.29,.04,.028),.5,1.1,.3); paint(M,'yellow',(.68,.38,.05),(.50,.27,.035),.5,1.1,.3); paint(M,'blue',(.10,.17,.36),(.07,.12,.25),.5,1.1,.35); paint(M,'rust',(.30,.10,.035),(.17,.055,.02),.7,.5,.6,bare=(.45,.25,.14))
    glow(M,'lamp',(1.,.48,.10),.9); bl_l=next(n for n in M['lamp'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'); bl_l.inputs['Base Color'].default_value=(.25,.16,.07,1); M['weld']=bl.mat('weld',(.40,.39,.41),.42,1); M['rubber']=bl.mat('rubber',(.03,.03,.035),.5,0); M['wire']=bl.mat('wire',(.62,.03,.02),.35,0)
    bolt=ball(1,M['bolt'])
    # rear drum and front section
    a=np.linspace(0,2*np.pi,144,endpoint=False)[None]
    def shell(x0,x1,n,mt,cap0,cap1):
        x=np.linspace(x0,x1,n)[:,None]; V=P(x,a); V=np.concatenate([[V[0]*[1,cap0,cap0]],V,[V[-1]*[1,cap1,cap1]]]); o=mesh('shell',V.reshape(-1,3),gridf(n+2,144,True)[:,::-1],mt); o.data.set_sharp_from_angle(angle=D(40)); return o
    shell(-36,-12.6,90,M['teal'],0,0); shell(-12.4,10,70,M['cream'],0,0)
    bead(P(np.full(120,-12.5),np.linspace(0,2*np.pi,120,endpoint=False),.0)*[1,.965,.965],M['weld'],rng,.75)
    lathe('lip',[(-36.6,10),(-36.6,11.9),(-36,12.3),(-35.3,11.9),(-35.3,10.5)],M['rust'])
    # odd panels, each in the paint of whatever it was cut from
    patch(M,-11.,-1.8,-.62,.42,M['red'],rng,.6,.9,3,bolt); patch(M,-.6,8.6,-.95,.12,M['yellow'],rng,.5,-.8); patch(M,-11.4,8.2,.62,1.35,M['teal'],rng,.55,.8,4,bolt); patch(M,-18.8,-13.9,-.45,.35,M['cream'],rng,.5,-.7,2,bolt); patch(M,-34,-29.8,-.7,.15,M['yellow'],rng,.45,.6)
    patch(M,-11,3,1.55,2.3,M['blue'],rng,.5,-.7,3,bolt); patch(M,-10,7.6,2.5,3.5,M['yellow'],rng,.6,.9,4,bolt); patch(M,-9,6,3.75,4.6,M['rust'],rng,.5,.7); patch(M,-10.5,6,4.8,5.45,M['blue'],rng,.5,.6,3,bolt); patch(M,-33,-22,2.7,3.5,M['red'],rng,.5,.7,3,bolt); patch(M,-27,-21.8,.45,1.0,M['rust'],rng,.45,.5)
    # crooked front ring with uneven bolts
    o=lathe('ring',[(8.6,12),(8.6,15.2),(9.1,15.7),(12.2,15.7),(12.7,15.2),(12.9,12.4),(14.6,11.6),(14.8,.01)],M['rust']); o.rotation_euler=(0,D(1.6),D(-1.4))
    for k in range(13): q=2*math.pi*(k+rng.uniform(-.16,.16))/13; inst(bolt,(10.6,-15.5*math.cos(q),15.5*math.sin(q)),(0,0,0),rng.uniform(.75,1.25))
    # car headlamp, a little askew
    def lampset(x,ang,r,mt,tilt):
        y=-float(R(x,ang)); E=[cyl((x,y+1.5,0),(x,y-1.6,0),r*1.05,M['dark'],.4,40),cyl((x,y-1.2,0),(x,y-2.1,0),r*1.18,M['steel'],.4,40),ball(1,mt,(x,y-1.9,0),(r*.95,1.0,r*.95),32)]
        for e in E: around(e,ang)
    lampset(4.2,.62,3.5,M['lamp'],0); lampset(-24.4,-.02,3.2,M['glass'],0); lampset(-1.,3.05,4.2,M['glass'],0); lampset(4.6,2.2,2.7,M['lamp'],0)
    # bent stove pipe on the roof
    for mt,r,pts in (('rust',1.6,[(-14.6,-1,10),(-15.6,-1.2,13.2),(-20,-1.8,15.),(-26.5,-2.6,13.3),(-33,-1.6,13.),(-40,-.6,14.9)]),):
        tube(pts,r,M[mt]); q0,q1=Vector(pts[-2]),Vector(pts[-1]); d=(q1-q0).normalized(); cyl(q1-d*2.2,q1+d*.5,2.1,M['rust'],.3,28); cyl(q1+d*.3,q1+d*.62,1.6,M['rubber'],0,28)
        for i in (2,3): p=Vector(pts[i]); d=(Vector(pts[i+1])-Vector(pts[i-1])).normalized(); cyl(p-d*.8,p+d*.8,2.,M['steel'],.3,28)
    # gas bottle strapped underneath
    lathe('bot',[(-33,.01),(-33,2.6),(-32.4,3.3),(-18.5,3.3),(-16.6,2.7),(-15.6,1.2),(-14.6,1.1),(-14.4,.01)],M['red'],48).location=(0,-3.2,-12.6)
    for x in (-29.6,-20.2): o=lathe('st',[(x-.8,3.2),(x-.8,3.75),(x+.8,3.75),(x+.8,3.2)],M['steel'],48); o.location=(0,-3.2,-12.6)
    tube([(-14.6,-3.2,-12.6),(-12.6,-4.4,-14.),(-9.5,-6.4,-14.2),(-7.5,-7.4,-12.2)],.6,M['rubber'])
    # chain on both flanks, loose wire
    for s,xa,xb in ((0,-33.5,-13.5),(math.pi,-32,-14)):
        u=np.linspace(0,1,40); an=s+(.62-.62*(1-(2*u-1)**2)*1.35-.25*u if s==0 else -.55*(1-(2*u-1)**2)*1.2+.5); xs=xa+(xb-xa)*u
        chain(M,P(xs,an,1.3),15); 
        for i in (0,-1): inst(bolt,P(xs[i],an[i],.6),(0,0,0),1.35)
    tube([tuple(P(x,q,h)) for x,q,h in ((-13.5,.95,.3),(-9,.60,1.4),(-4,.52,1.5),(1.2,.66,.7))],.42,M['wire'])
    # corrugated elbow and a dented bucket as nozzle
    for i in range(3): o=lathe('cor',[(-.8,7),(-.8,8.4),(-.3,9.),(.3,9.),(.8,8.4),(.8,7)],M['steel'],64); o.location=(-37.4-1.5*i,0,-.25*i)
    o=lathe('buck',[(3.2,.01),(3.2,7.4),(2.6,8.3),(-4.2,11.4),(-4.7,11.9),(-5.1,11.4),(-4.6,10.7),(1.6,7.2),(1.8,.01)],M['nozzle'],96); co=np.array([v.co[:] for v in o.data.vertices]); q=np.arctan2(co[:,2],co[:,1]); k=1-.10*np.exp(-((q-2.3)/.35)**2)*(co[:,0]<1)-.08*np.exp(-((q+2.5)/.3)**2)*(co[:,0]<1); co[:,1:]*=k[:,None]; co[:,0]-=41.4; o.data.vertices.foreach_set('co',co.astype(np.float32).ravel()); o.data.update(); o.location=(0,0,-.6)
    H=group(before,'H')
    # the bit: two unequal flights, lumpy, slightly bent, patched
    before=set(bpy.data.objects)|{H}
    g=N('sbit'); p=g.obj(); h=g.n('Attribute',2,_p=dict(attribute_name='h')); f=g.noise(1.2,5,.7,p); ru=g.noise(.28,6,.7,p); q=g.ramp(g.ma('ADD',h,g.ma('MULTIPLY',g.ma('SUBTRACT',f,.5),.5)),.2,.7); rr=g.ma('MULTIPLY',g.ramp(ru,.54,.60),g.ma('SUBTRACT',1.,g.ma('MULTIPLY',q,.75)))
    c=g.mix(rr,g.mix(q,(.30,.29,.30),(1.,.98,.95)),g.mix(f,(.30,.09,.03),(.62,.24,.08))); g.bs(Base_Color=c,Metallic=g.ma('SUBTRACT',1.,g.ma('MULTIPLY',rr,.85)),Roughness=g.ma('ADD',.26,g.ma('MULTIPLY',rr,.4))); g.bump(f,.2,.3); M['sbit']=g.m
    X0,X1,TU=13.5,45.4,1.75; nx,nt=480,220; x=np.linspace(X0,X1,nx); th=np.linspace(0,2*np.pi,nt,endpoint=False); X,T=np.meshgrid(x,th,indexing='ij')
    def cen(x): t=(x-X0)/(X1-X0); return .9*np.sin(t*5.)*t,1.5*t**2-.3*np.sin(t*7)*t
    def env(x,s): t=np.clip((x-X0)/(X1-X0),0,1); return (15.6*(1-t)**.66+.3)*(1-.05*np.sin(t*17+s*2)-(.07 if s else 0))
    def flight(x,T):
        t=(x-X0)/(X1-X0); ph=(2*(T/(2*np.pi)-TU*t**.95+.012*np.sin(t*23)))%2.; s=(ph>=1).astype(float); f=ph%1.; pr=np.where(f<.60,(f/.60)**1.6,np.where(f<.72,1,np.clip(1-(f-.72)/.10,0,1))); return t,s,pr
    t,s,pr=flight(X,T); e=np.where(s>0,env(X,1),env(X,0)); chip=np.ones_like(X)
    for ct,ca,cw,cd in ((.22,1.2,.35,.16),(.47,4.1,.4,.2),(.63,2.2,.5,.18),(.1,5.1,.3,.12)): dq=(T-ca+np.pi)%(2*np.pi)-np.pi; chip-=cd*np.exp(-((t-ct)/.05)**2-(dq/cw)**2)
    core=.62-.1*t; Rr=e*(core+(1-core)*pr*chip)*(1+.012*np.sin(5*T+X)); cy,cz=cen(X); o=mesh('auger',np.stack([X,-Rr*np.cos(T)+cy,Rr*np.sin(T)+cz],-1).reshape(-1,3),gridf(nx,nt,True),M['sbit']); attr(o,'h',(pr*np.clip(chip,.4,1)).ravel()); o.data.set_sharp_from_angle(angle=D(40))
    def on(xx,ph,up=0.):   # point on a flight; ph = phase 0..2
        tt=(xx-X0)/(X1-X0); q=2*math.pi*(ph/2+TU*tt**.95-.012*math.sin(tt*23)); f=ph%1; pp=(f/.6)**1.6 if f<.6 else 1.; c=.62-.1*tt; r=env(xx,int(ph>=1))*(c+(1-c)*pp)+up; y,z=cen(xx); return Vector((xx,-r*math.cos(q)+y,r*math.sin(q)+z)),Vector((0,-math.cos(q),math.sin(q)))
    bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=1.5,radius2=.6,depth=2.7,location=(0,0,900)); tooth=bpy.context.object; tooth.data.materials.append(M['carbide'])
    for w in (0,1):
        for k in range(9):
            if (w,k) in ((0,3),(1,1),(1,6)): continue
            xx=X0+(X1-X0)*(.05+k*.098); p,rad=on(xx,w+.66); d=(rad+Vector((.7+rng.uniform(-.3,.3),0,0))+Vector((0,rng.uniform(-.2,.2),rng.uniform(-.2,.2)))).normalized(); inst(tooth,p+rad*.1,d.to_track_quat('Z','Y').to_euler(),rng.uniform(.85,1.3)*(1.1-.045*k))
    # patches welded onto the flights
    for ph0,x0,x1,mt in ((.14,18.5,23.5,'yellow'),(1.12,24,29,'teal'),(.16,30.5,34.5,'red'),(1.16,15.5,18.8,'red')):
        nu=nv=12; V=[]; 
        for up in (.45,-.5):
            for i in range(nu):
                for j in range(nv): V.append(on(x0+(x1-x0)*i/(nu-1),ph0+.42*j/(nv-1),up)[0][:])
        idx=np.arange(nu*nv).reshape(nu,nv); ed=np.r_[idx[0,:],idx[1:,-1],idx[-1,-2::-1],idx[-2:0:-1,0]]; e2=np.roll(ed,-1); o=mesh('bp',V,np.concatenate([gridf(nu,nv)[:,::-1],np.stack([ed,e2,e2+nu*nv,ed+nu*nv],-1)]),M[mt]); o.data.set_sharp_from_angle(angle=D(40)); bead(np.array(V)[ed],M['weld'],rng,.34)
        for i,j in ((2,2),(2,9),(9,2),(9,9)): inst(bolt,V[i*nv+j],(0,0,0),.6)
    y,z=cen(44.); cyl((42.6,y*.95,z*.92),(46.3,float(cen(45.4)[0]),float(cen(45.4)[1])+.2),1.8,M['carbide'],0,7,.15)
    return H,group(before,'B')
